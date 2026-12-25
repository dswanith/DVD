# Current DAC (IDAC) and IDAC controller: team report

Project DVD_PBL, TDC-assisted frequency-locked loop. Our part: the loop current DAC `idac_core` (analog, GPDK090, Spectre/Virtuoso) and its digital controller `idac_ctrl` + `idac_err_dec` (Verilog). Date: 9 Dec 2026.

Every number comes from a run; files are in `results/`, `logs/`, `openroad/`, `rtl/`, `scripts/`.

## 1. What these two blocks do

Each update (every 4 periods of F_DIV, 53.3 ns) the TDC gives a code. The controller subtracts the target (FCW, 533 at 2.4 GHz), applies a dead zone and a gain, and sets 5-bit magnitude plus sign (`up[4:0]` or `dn[4:0]`). The DAC turns that into a current of up to +/-31 x 60 uA into the 76.5 pF loop capacitor, which moves VCTRL and so the oscillator frequency. When the error is inside the dead zone the output is zero and the handover FSM can switch to the phase loop.

![](fig/f1_context.png)

![](fig/f4_timing.png)

## 2. The controller (`idac_ctrl`, `idac_err_dec`)

### What it is
Synthesizable Verilog. The code comes from the project's runbook (Appendix D); we used it unchanged. Its design points:
- **One register stage only**, at the output, so the analog switches are driven straight from flip-flops (no glitches) and the latency is one update edge.
- `idac_err_dec` is purely combinational: error = code - FCW (11-bit signed), dead zone on |error| (0 to 3 codes), gain on the magnitude (x1, x0.75, x0.5, x1.25), clip at 31, then the sign picks `up` or `dn`.
- `idac_ctrl` adds: reset synchroniser, 2-flop synchronisers for the asynchronous FSM inputs, configuration copies frozen while the loop runs, bias power-up sequencing (32 updates before any current), skip of the first update after start, a force-test mode, a stuck-loop detector (8 same-direction updates) and status outputs for the FSM.

![](fig/f2_ctrl.png)

![](fig/f5_law.png)

### How we checked it (our runs)
| Check | Result |
|---|---|
| Error decoder against an independent reference, 20,000 random vectors (Incisive) | 0 errors; same on the post-route netlist |
| Closed loop with a behavioural TDC/DAC/VCO, 6 start errors x 2 gains | all 12 lock, 0 fail (x0.5 gain locks in 8-10 updates, x1.0 up to 51) |
| New random test `tb_idac_guard.v`, 200,000 cycles x 2 clocking styles, exact reference decode on about 59,000 (style B) and 143,000 (style A) updates | decode, "never both up and dn", output holds between updates, zero when inactive/disabled/in dead zone/invalid: **all pass**, on RTL and on the post-route netlist (identical counts) |
| Asynchronous reset with the clock stopped | clears the outputs |

**Finding.** The random test found one corner case: a one-cycle force-test pulse arriving just as the bias is switching off makes the outputs non-zero for one cycle while `bias_rdy` is low (breaks runbook guarantee G5). It affects only the test mode, which `dig_top` ties off. A one-line change (`frc_act = frc_s & bias_rdy & idac_en`) removes it in simulation (0 failures, both styles). We did **not** edit the original file; the decision is the team's.

### Synthesis and place-and-route (OpenROAD, sky130, 130 nm; no 90 nm cells exist here)
| Item | Value |
|---|---|
| Cell area / design area | 5,649 / 6,696 um2 (39 % flip-flops) |
| Worst slack at 75 MHz (13.33 ns) | +2.75 ns, timing met |
| At the runbook's 150 MHz | **fails by 1.42 ns** |
| Routing violations | 0 |
| Power estimate | 1.17 mW (tool default activity) |
| Files | `openroad/results/idac_ctrl/` (netlist, DEF, GDS, reports, pictures) |

![](../openroad/results/idac_ctrl/final_routing.webp.png)

## 3. The current DAC (`idac_core`)

### Design
Port of the runbook's design to GPDK090 (1.2 V). Binary-weighted arrays of identical unit cells, 31 units per side: a long-channel mirror plus a cascode used as the switch (two devices stacked), driven by `drv_p`/`drv_n` stages that give exactly "bias" or "off". One 15 uA reference sets every 60 uA unit (4 fingers each). Bias cell: self-biased branches with a 15 k resistor, 20 pF decoupling.

![](fig/f3_core.png)

### Why we chose what we chose
| Decision | How | Why |
|---|---|---|
| Binary arrays, no thermometer decoder | runbook | the controller drives bits directly; mismatch gives small DNL (measured below) |
| Cascode resistor 15 k (runbook start: 13 k) | swept 9 to 17 k at the slow corner | least drift of the output current with voltage while the step stays near 60 uA (13 k: slow-corner drift 16.3 %, 15 k: 15.2 %) |
| Unit sizes 3/0.5 um (mirror), 2/0.15 um (switch), x4 fingers | runbook sizes re-checked in Spectre | 60 uA +/- 5 % at typical |
| Compliance window 0.3 to 0.9 V | plan, 25 to 75 % of supply | gives the fine range of about +/-45 MHz |

### Results (Spectre, GPDK090; ideal 15 uA references)
| Metric | Target | Typical | Slow | Fast |
|---|---|---|---|---|
| LSB source / sink (uA) | 60 +/- 5 % | 61.0 / 60.4 | 62.2 / 60.8 | 61.4 / 60.6 |
| DNL / INL (LSB) | < 0.5 | 0.002 / 0.008 | 0.005 / 0.013 | 0.003 / 0.011 |
| Drift over 0.3-0.9 V | < 10 % | 2.2 % | **15.2 %** | 1.2 % |
| Supply current, code 0 (uA) | < 150 | 60.8 | 61.6 | 61.0 |
| Leakage at code 0, mid-supply (nA) | < 5 (runbook) | **670** | **2,008** | 171 |
| Wrong-sign current at the voltage extremes (uA) | ~0 | 3.8 | 7.4 | 2.0 |

![](fig/f6_transfer.png)

![](fig/idac_compliance.png)

**Switching (new runs).** 15 to 16 (all bits change): the current dips to about zero before recovering, equivalent to **33 mV** of VCTRL error on 76.5 pF at typical, **93 mV** slow, 15 mV fast (runbook target 4 mV; one LSB is 42 mV). Full-scale steps reach 90 % in 3.3 ns typical (8.4 ns slow) but overshoot 30-60 % and are still 8-17 % high after one 53 ns update. The slow settling comes from the bias network (15 k with 20 pF).

![](fig/f7_steps.png)

**Monte Carlo (device mismatch, 100 runs, typical).** LSB source 61.3 +/- 3.1 uA, sink 60.6 +/- 2.1 uA; worst DNL 0.13 / 0.31 LSB, worst INL 0.07 / 0.16 LSB; always monotonic; source/sink mismatch 1.1 % mean, 3.5 % sigma (3 sigma is about 11.5 %, slightly above the 10 % goal).

![](fig/f8_mc.png)

### Schematics, waveforms and layout
Library `SRO_TDC_FLL_G90` on the VM: `idac_core`, `unit_n`, `unit_p`, `drv_n`, `drv_p`, drawn with wires and checked by netlisting back (all match). Layouts of `unit_n`, `unit_p`, `drv_n`, `drv_p` are script-generated and pass Assura LVS; DRC is clean except a floating-substrate flag on `unit_p` (no ground in that cell). **No layout of the full `idac_core`** (bias resistors and capacitors).

![](../screenshots/sch_idac_core.png)

![](../screenshots/wave_idac.png)

![](../screenshots/lay_unit_n.png)

## 4. In the loop
With the transistor DAC, divider, oscillator and loop filter and a behavioural controller (Verilog-A), the frequency loop locks at all three corners and hands over to the phase loop (2400 MHz, 0.1 to 1.3 degrees phase spread; slow corner takes about 4 us).

![](../figures/closed_loop.png)

## 5. What is not done or not met (say this plainly)
- **Not met:** slow-corner output-current drift (15.2 %, limit 10 %); off-state leakage (runbook 5 nA, measured 170 to 2,000 nA); code-change glitch (33 to 93 mV against 4 mV); settling after large steps; controller at 150 MHz in sky130.
- **Not built or tested:** the `en` pin and weak pull-downs, floating-input safety, supply mismatch, bias start-up time (runbook S16 to S20), turn-off kick; layout of the whole DAC; the runbook's own 4-build testbench and assertions (not in the files we received; our `tb_idac_guard.v` covers most guarantees, not force-mode value capture or configuration-freeze edge cases).
- The controller RTL is the runbook's, not our own design. In the system (`dig_top.v`) the dead zone is now 2 codes instead of 1, because the lock counter was raised to 8 updates and the unlock count to 3; with 1 code and 8 updates the fast corner never locked. The controller itself is unchanged.
- Gate-level simulation is functional (unit delay), not timing-annotated. References are ideal sources; process (non-mismatch) Monte Carlo was not run.

## 6. Where everything is
`rtl/idac_ctrl.v`, `rtl/idac_err_dec.v`, `rtl/tb_idac.v`, `rtl/tb_idac_guard.v`; `scripts/idac.py` (DAC netlists and sweeps), `scripts/idac_extra.py`, `scripts/mc.py`, `scripts/idac_figs.py`; `openroad/guard.sh`; results in `results/idac*.json`, `results/mc_idac.json`, `logs/idac_guard.log`.
