# DVD_PBL: TDC-assisted FLL and SSPLL handover controller

Analog blocks: GPDK090, Cadence Spectre and Virtuoso on the VM. Digital blocks: Verilog, simulated in
Cadence Incisive, synthesised with RTL Compiler and placed and routed with Encounter (Cadence gsclib045 cells). The assembled
digital top is built with OpenROAD in sky130. Date: 27 Dec 2026.

Every number below comes from a run. The files are in `results/`, `logs/`, `cadence_digital/results/` and `openroad/results/`.

## 1. What is complete and what is not

| Block | State |
|---|---|
| 1 Oscillator (SRO-V) | Designed, simulated at 3 corners, phase noise, schematic |
| 2 TDC (SRO ring, flip-flop, readout, calibration) | Designed and simulated; ring bias currents are ideal sources |
| 3 FLL (divider, current DAC, loop filter, controllers) | Designed and simulated |
| 4 Handover (FSM) | Verilog done and simulated |
| Sub-sampling loop (Team 3) | Our own working version (section 6). It is **not Team 3's design** |
| Whole system | Verilog with behavioural analog; plus a transistor-level closed loop with behavioural digital (section 6) |
| GDS, gate-level simulation | Done (section 7) |
| Monte Carlo | Device mismatch, typical corner (section 8) |
| Analog layout, DRC, LVS | 10 transistor-only cells (section 9). **No layout** of the blocks containing resistors/capacitors, and no top level |
| Not done | Full transistor-level run including calibration and coarse search, post-layout extraction and re-simulation, process (non-mismatch) Monte Carlo, DRC/LVS of the digital GDS |

## 2. Results by block

### Feasibility (why 2.4 GHz and not 21.8-41.6 GHz)
| Fastest ring | Typical | Slow | Fast |
|---|---|---|---|
| 3-stage minimum inverter | 9.61 GHz | 4.26 | 16.53 |
| 4-stage differential | 6.82 GHz | 3.14 | 11.26 |

### Block 1: oscillator
| Metric | Target | Typical | Slow (125 C, -10 % VDD) | Fast (-40 C, +10 %) |
|---|---|---|---|---|
| Range, band 0 to 31 (GHz) | must contain 2.4 | 1.87 - 3.92 | 1.45 - 2.48 | 2.16 - 4.83 |
| Fine gain K_VCO (MHz/V) | 150 +/- 30 % | 168 | **26 (fails)** | 253 (**fails**) |
| Band step near 2.4 GHz (MHz) | 30 - 60 | **78 (fails)** | - | - |
| Duty after buffer | 50 +/- 2 % | 49.9 - 51.3 % | 49.5 - 50.3 % | 50.5 - 51.2 % |
| Phase noise at 2.46 GHz | report | -75.0 dBc/Hz @ 1 MHz, -96.4 @ 10 MHz | - | - |

### Block 2: TDC
| Metric | Target | Typical | Slow | Fast |
|---|---|---|---|---|
| Code at 416.67 ps | 533 | 534.4 | 534.0 | 534.2 |
| LSB (ps of oscillator period) | 0.782 | 0.780 | 0.780 | 0.780 |
| Ring currents used, I_L / dI (uA) | - | 23.3 / 33.6 | 28.1 / 49.1 | 22.3 / 28.9 |
| Sense-amplifier flip-flop | correct | 9/9 edges, 76 ps | - | - |

The slow-corner currents need more than the planned +/-40 % trim on dI (+46 %). Widen the trim range.

### Block 3: FLL
| Metric | Target | Typical | Slow | Fast |
|---|---|---|---|---|
| Divider ratio at 1.6, 2.4, 3.4 GHz | 32 | 32 | 32 | 32 |
| IDAC step, source / sink (uA) | 60 +/- 5 % | 61.0 / 60.4 | 62.2 / 60.8 | 61.4 / 60.6 |
| IDAC DNL / INL (LSB) | < 0.5 | 0.002 / 0.008 | 0.005 / 0.013 | 0.003 / 0.011 |
| IDAC drift over 0.3-0.9 V | < 10 % | 2.2 % | **15.2 % (fails above 0.8 V)** | 1.2 % |
| Loop filter capacitance | 76.5 pF | 76.6 pF | - | - |
| VCTRL preset to mid-rail | - | 60 ns | - | - |

### Block 4: whole system (behavioural analog)
| Test | Typical | Slow | Fast |
|---|---|---|---|
| Power-up: calibrate, lock, hand over | 26.1 us, 2400.0 MHz | 26.3 us, 2400.0 MHz | 26.2 us, 2400.0 MHz |
| -30 MHz disturbance | recovers 2.1 us | recovers 3.4 us | recovers 2.2 us |
| +45 MHz disturbance | recovers 2.1 us | recovers 3.4 us | recovers 2.3 us |
| -150 MHz disturbance | recovers 3.1 us | **fails**: needs 2.55 GHz, maximum is 2.49 | recovers 3.5 us |

At the slow corner VCTRL settles at 0.14-0.23 V, below the 0.35-0.85 V window the plan asks for.

### Synthesis and place-and-route
Every digital block was built in Cadence. Setup is checked at the slow corner and hold at the fast corner, with extracted wiring.

| Block | Clock | Setup slack (ns) | Hold slack (ns) | Cell area (um2) | Chip area (um2) | Power (mW) |
|---|---|---|---|---|---|---|
| idac_ctrl | 150 MHz | 0.088 | 0.020 | 1,404 | 3,675 | 0.259 |
| tdc_readout | 150 MHz | 0.126 | 0.024 | 751 | 2,948 | 0.229 |
| fll_ctrl | 150 MHz | 3.352 | 0.020 | 636 | 1,835 | 0.100 |
| tdc_slot | 150 MHz | 1.113 | 0.028 | 66 | 786 | 0.014 |
| freq_counter | 150 and 40 MHz | 4.477 | 0.020 | 1,140 | 2,837 | 0.130 |
| tdc_cal | 40 MHz | 15.639 | 0.020 | 1,782 | 4,199 | 0.100 |
| handover_fsm | 40 MHz | 17.541 | 0.020 | 956 | 2,561 | 0.039 |
| coarse_sar | 40 MHz | 17.277 | 0.025 | 446 | 1,470 | 0.030 |

All have 0 geometry, connectivity and antenna violations. Power is an estimate at the slow corner with default activity.

The assembled top, `dig_top`, is built with OpenROAD in sky130: 19,685 um2 of cells, worst slack 5.42 ns at 75 MHz, 0 routing
violations. Earlier sky130 runs of the single blocks are kept in `openroad/results`; there `idac_ctrl` missed 150 MHz by 1.42 ns
and `tdc_readout` by 3.02 ns.

## 3. Decisions: what was chosen, why, and how

| Decision | How it was decided | Why |
|---|---|---|
| 2.4 GHz, not mm-wave | Simulated the fastest possible rings | 9.6 GHz typical is far below 21.8 GHz; matches the plan's option A |
| 4-stage pseudo-differential ring | The plan, file 01 | Even stage count gives quadrature taps |
| Latch ratio 0.25 (plan 0.35) | Compared simulations | Less load, so more speed; ring still started in every run |
| Tap buffers halved | Compared simulations | Together with the latch change, about +26 % frequency |
| Fine-gain resistor 30 k (plan 60 k) | 60 k gave 63 MHz/V, 18 k gave 255, 30 k gave about 165 | Target is 150 MHz/V |
| Band currents (base 15, unit 1.3) | First sizing could not reach 2.4 GHz slow; the next one could not go low enough fast | Cover 2.4 GHz at all corners |
| Wider current sources (2.4 um) | Slow corner went 2.38 to 2.48 GHz; a wider ring added only 12 MHz more | The sources were running out of voltage; the wider ring was rejected |
| IDAC cascode resistor 15 k (plan 13 k) | Swept 9, 11, 13, 15, 17 k at the slow corner | Least drift with the step still close to 60 uA |
| IDAC topology | Runbook, unchanged | Already specified; only resized |
| TDC ring currents 23.3 / 33.6 uA | Measured f against current, then interpolated to 634.5 and 1269 MHz | Gives code 533 at 2.4 GHz |
| Gain x0.5 in the system | The plan's finding, confirmed: every closed-loop case locked in 8-10 updates at x0.5, up to 51 at x1.0 | Less overshoot at the dead zone |
| LOCK_M = 4 | Plan recommendation | Faster lock |
| Clock from F_DIV with an update pulse | Plan decision D3 | Needed for the fast handover |
| 150 MHz target for the F_DIV blocks, 75 MHz for the top | The plan's limit; F_DIV itself runs at 75 MHz | All blocks meet 150 MHz in Cadence |
| 45 nm cells for the blocks, sky130 for the top | The Cadence machine has no 90 nm standard cells, and OpenROAD has no 90 nm platform | Closest ready library in each tool |
| Schematics drawn by script | Placement chosen by hand per cell, wires routed by program | Checked by netlisting back: all 15 cells match |

## 4. What is ideal or assumed
- Reference currents are ideal sources (oscillator 10 uA, IDAC 15 uA, TDC ring, phase detector).
- Resistors and capacitors are `analogLib` ideal parts.
- Calibration and coarse search were verified on models only. In section 6 the TDC, FLL arithmetic and pulse
  timing are a Verilog-A model, and the coarse band is set by hand.
- `idac_ctrl` and `idac_err_dec` come from the project runbook. The other Verilog was written for this project from the plans.
  Read it before presenting it.

## 5. Where things are
| Folder | Content |
|---|---|
| `blocks/` | The same material sorted by block |
| `screenshots/` | 15 schematics and the waveform plots, captured from Virtuoso |
| `rtl/` | Verilog and testbenches |
| `openroad/` | Install and flow scripts, layout pictures, netlists, DEF, reports |
| `scripts/` | Everything needed to rerun (`sro.py`, `idac.py`, `tdc.py`, `div.py`, `extra.py`, `system.py`, `gen_neat.py`, `check_sch.py`) |
| VM | Library `SRO_TDC_FLL_G90` in `~/cds_work` (`cds.lib` backup: `cds.lib.bak-dvdpbl`) |

## 6. Sub-sampling loop and transistor-level closed loop (`scripts/loop.py`)
Transistors: oscillator, divide-by-32, current DAC, loop filter, phase detector. Behavioural (`scripts/fll_beh.va`):
TDC, fine FLL arithmetic, handover decision and reference pulse timing.

| Corner | Coarse band | Handover | Final frequency | Phase spread, last 0.5 us | VCTRL |
|---|---|---|---|---|---|
| Typical | 6 | 0.37 us | 2400.020 MHz | 0.1 deg (locked) | 0.666 V |
| Fast | 2 | 1.07 us | 2400.015 MHz | 0.4 deg (locked) | 0.697 V |
| Slow | 25 | 0.48 us | 2400.032 MHz | 1.3 deg (locked, after about 4 us) | 0.375 V |

What it took to make the detector lock, starting from the placeholder:

| Problem found in simulation | Fix |
|---|---|
| Sampling the ring nodes dragged the oscillator from 2.38 to 1.83 GHz | Sample the unused tap-buffer outputs with 4x smaller switches |
| Pulsing the tail current left the output sourcing after each pulse (constant offset) | Keep the amplifier on; switch its output to VCTRL or to a dummy node |
| Inputs sat near 1 V, so the NMOS pair could not sink current | AC-couple and re-bias at 0.55 V (offset then about 0.1 uA) |
| Capture range (about 1 MHz) smaller than the FLL dead zone (+/-4.5 MHz) | Bias 12 uA and a 6.5 ns connection pulse |

The schematic view `sspd` in the library is still the first placeholder; the working circuit is the netlist
`netlists/loop_TT.scs`. At the slow corner the oscillator's fine gain is 26 MHz/V, which weakens this loop 6 times, so it takes about 4 us to settle instead of under 1 us.

## 7. GDS and gate-level simulation
- **GDS** for all 7 designs (`openroad/results/*/6_final.gds`). The flow's own merge step crashes the installed KLayout,
  so `openroad/def2gds.py` merges the routed DEF with the sky130 cell library. Not DRC-checked.
- **Gate-level simulation** (`openroad/gls.sh`, post-route netlists, functional with unit delay; timing is covered by
  static analysis): all block tests give the same results as the Verilog, and the system test matches at all corners.
- **It found a real bug.** To make OpenROAD read the files, our script removed the word `signed`, which made the
  "frequency error too large" comparison in `dig_top.v` always true, so the chip would keep leaving lock. The line now
  tests the sign bit; place-and-route, GDS and simulations were redone.

## 8. Monte Carlo (device mismatch, typical corner, 27 C)
| Quantity | Runs | Mean | Sigma | Range |
|---|---|---|---|---|
| IDAC step, source (uA) | 100 | 61.3 | 3.1 | 54.9 - 70.9 |
| IDAC step, sink (uA) | 100 | 60.6 | 2.1 | 56.0 - 66.1 |
| IDAC worst DNL / INL (LSB) | 100 | - | - | max 0.31 / 0.16, always monotonic |
| Source/sink mismatch (%) | 100 | 1.1 | 3.5 | -6.6 to 13.8 |
| TDC ring, low frequency (MHz) | 100 | 636.9 | 5.3 | 620 - 653 |
| TDC ring, high frequency (MHz) | 100 | 1270 | 9.7 | 1241 - 1299 |
| Flip-flop clock-to-Q (ps) | 100 | 77.9 | 2.3 | all samples correct |
| Oscillator, band 7 (GHz) | 50 | 2.443 | 0.048 | 2.354 - 2.561, all oscillate |

The IDAC step spread (5 % sigma) is wider than the 60 +/- 5 % target at more than 1 sigma; larger current-source
devices would reduce it. The reference currents are ideal here, so their spread is not included.

## 9. Analog layout, DRC and LVS (`scripts/layout.py`, Assura, GPDK090 rules)
| Cells | LVS | DRC |
|---|---|---|
| inv, tapinv, stage, tspc2, saff, unit_n, drv_n, drv_p, div32 | match | clean |
| unit_p | match | 1: floating substrate (the cell has no ground; clears when placed next to one) |

The layouts are script-generated: correct and checkable, **not area-optimised or matched** (no shared diffusion, no
common-centroid for the current DAC). Pictures: `screenshots/lay_*.png`; reports: `layout/reports/`.

## 10. One thing to know about the VM
Its Verilog-A compiler does not work (64-bit programs on a 32-bit system). `scripts/vm_va_fix.sh` builds a working
copy out of links in RAM; nothing in the Cadence installation was changed, and it disappears at reboot (rerun the script after one).

## 11. Result plots
Plotted by `scripts/figures.py` from the saved simulation results.

![Oscillator band and fine tuning at three corners](figures/osc_tuning.png)

![Oscillator phase noise](figures/osc_phase_noise.png)

![TDC ring frequency against bias current](figures/tdc_ring.png)

![Current DAC full-scale current against output voltage (shaded: required range)](figures/idac_compliance.png)

![Closed loop at transistor level, three corners](figures/closed_loop.png)

## 12. Virtuoso captures
### Waveforms
![Oscillator waveforms](screenshots/wave_osc.png)

![Sense-amplifier flip-flop](screenshots/wave_saff.png)

![Divide-by-32](screenshots/wave_div32.png)

![Current DAC](screenshots/wave_idac.png)

![Loop filter preset and charging](screenshots/wave_loopfilter.png)

### Schematics
![Oscillator delay stage](schematics/sch_stage.png)

![Oscillator SRO-V](schematics/sch_sro_v.png)

![TDC ring](schematics/sch_ring7.png)

![Sense-amplifier flip-flop](schematics/sch_saff.png)

![TSPC divide-by-2](schematics/sch_tspc2.png)

![Divide-by-32](schematics/sch_div32.png)

![Current DAC](schematics/sch_idac_top.png)

![Loop filter](schematics/sch_loop_filter.png)

![Phase detector: I and Q samplers](schematics/sch_sspd_iq.png)

![Phase detector: voltage-to-current stage](schematics/sch_vic.png)

### Layouts (DRC and LVS results in section 9)
![Delay stage layout](screenshots/lay_stage.png)

![TSPC divide-by-2 layout](screenshots/lay_tspc2.png)

![Divide-by-32 layout](screenshots/lay_div32.png)

![Sense-amplifier flip-flop layout](screenshots/lay_saff.png)

![Complete DAC layout, part](screenshots/lay_idac_top_zoom.png)

## 13. Assembled digital top (OpenROAD, dig_top)
![Placement](openroad/results/dig_top/final_placement.webp.png)

![Routing](openroad/results/dig_top/final_routing.webp.png)

![Clock trees](openroad/results/dig_top/final_clocks.webp.png)

## 14. Block-diagram round: each block of the three-team diagram on its own
Folder `Documents\DVD_PBL\DVD_PBL_blocks` (one folder per box; README, code, schematics, screenshots, plots, results).
Every number below comes from a run in `scripts/diag.py`, `scripts/vco2.py` or the Verilog tests.

| Box | Result |
|---|---|
| Ref BUF | 40 MHz sine to square at three corners: duty 49.9 to 51.4 %, rise 28 to 73 ps |
| SSPD + QSSPD (100 fF) | Sampled signal 0.53 V per rad slope; region comparator correct at 19 of 19 phases |
| PG + VIC | Pulse 2.00 ns (typical) but **4.0 ns slow and 1.25 ns fast** (not corner-stable); gain 15.8 / 21.1 / 12.5 uA/rad against 15.48 |
| Loop filter 1.90 kohm, 76.5 pF | Bandwidth 4.7 MHz, phase margin 63 deg (calculated); preset 60 / 170 / 26 ns |
| VCO, 2-stage ring (12 fF load) | Covers 2.4 GHz at all corners: 1.95-3.94 / 1.52-2.51 / 2.30-4.89 GHz; fine gain 138 / 57 / 191 MHz/V |
| Handover | Lock after 8 in a row, unlock after 3; needs the FLL dead zone at 2 codes (at 1 code the fast corner never locks) |
| Frequency counter + coarse SAR | Picks the best possible band at all three corners in 40.8 us (windows 16 to 1024) |
| /2 /2 update clock | 18.75 MHz at all corners, 4 to 7 uA |
| S_IDAC switch | On-resistance up to 64 / 178 / 31 ohm; off leakage up to 0.5 / 0.9 / 0.2 uA |

Layouts with DRC and LVS (clean and matched): V-to-I (`vic`) and `s_idac`.

IDAC extra checks (full report in the IDAC block folder): random test of `idac_ctrl` for 200 thousand cycles in two clocking styles passes on RTL and on the placed netlist, except one corner case (a 1-cycle force pulse during bias shutdown). Current DAC leakage is 670 / 2008 / 171 nA at TT / SS / FF against the runbook's 5 nA (**fails**); step glitch 33 / 93 / 15 mV; full-scale steps overshoot 30 to 60 %.

Limits of this round: the closed-loop run in section 6 still uses the 4-stage ring, the earlier I-only sampler and a
behavioural pulse; the new blocks were simulated on their own and not yet wired into that loop. The 2-stage ring has
no phase-noise or Monte Carlo run. Slow-corner fine gain (57 MHz/V) is still below the plan's range.

## 15. Final current DAC and controller (27 December 2026)
The current DAC was redesigned and the controller corrected. Sections 2, 3, 8, 9 and 14 describe the first DAC; the figures below replace them. Full report: `IDAC_report/IDAC_Report.pdf`.

| Item | First DAC | Final DAC |
|---|---|---|
| Slow-corner drift, 0.3 to 0.9 V | 15.2 % (failed) | 7.1 % (limit 10 %) |
| Leakage, typical | 670 nA | 3.9 nA |
| Step, typical, source / sink | 61.0 / 60.4 uA | 61.3 / 62.1 uA |
| Mismatch sigma, source / sink | 3.1 / 2.1 uA | 2.2 / 2.5 uA |
| 15 to 16 glitch, typical / slow / fast | 33 / 93 / 15 mV | 16 / 44 / 7 mV |
| References | three ideal sources | one 15 uA input |
| Layout | four small cells | complete DAC, 460 x 56 um, DRC clean, LVS matched |

`idac_ctrl` revision 3 fixes a one-cycle fault of the force-test mode; 200,000 random cycles now pass in both clocking styles.

All schematics were redrawn as transistor-level sheets (library `DVD_PBL_FINAL`, 21 cells). Each was netlisted back from Virtuoso and matches the simulated circuit device by device.

| Corner | Handover | Final frequency | Phase spread, last 0.5 us | Control voltage |
|---|---|---|---|---|
| Typical | 0.37 us | 2400.021 MHz | 0.2 deg | 0.665 V |
| Fast | 0.70 us | 2399.986 MHz | 0.3 deg | 0.697 V |
| Slow | 0.48 us | 2400.005 MHz | 4.0 deg, locked after about 3.3 us | 0.375 V |

![Closed loop with the final DAC at three corners](figures/closed_loop.png)

All three corners lock. This needed one change outside our blocks: the phase detector bias went from 12 to 30 uA. With 12 uA the slow corner did not lock within 5 us, because the first DAC's 2 uA leakage had been pulling the control voltage towards lock by accident. The first DAC and 12 uA are the values in the older closed-loop table.

## 16. Digital blocks built in Cadence (27 December 2026)
Flow for each block: RTL Compiler, then Encounter, then the same tests on the routed netlist in Incisive. Scripts are in `cadence_digital/`, one command per block: `run_block.sh <block>`. The numbers are in section 2.

### Tests on the routed netlists
| Test | Verilog | Routed netlists |
|---|---|---|
| idac_ctrl, 200,000 random cycles in 2 clocking styles | 0 failures | 0 failures |
| tdc_readout, 3,002 samples | 0 errors | 0 errors |
| handover_fsm, 7 handovers, 6 relocks | 0 errors | 0 errors |
| freq_counter with coarse_sar, 3 corners | bands 6, 25, 2 | bands 6, 25, 2 |
| tdc_slot, 1,000 windows | 0 short pulses | 0 short pulses |
| Whole system, 3 corners, all routed blocks in the top | 11 of 12 cases lock | same 11 of 12 cases |

The case that does not lock is the -150 MHz disturbance at the slow corner, which is outside the oscillator's range (section 2). Lock times differ by up to 0.25 us between the two columns because signals cross between unrelated clocks. The system test uses the models of the analog part.

### A fault found on the way
Encounter reported a clock-gating violation in `tdc_slot`. The window sent to the TDC was `fdiv & slot3`, and `slot3` falls just after the clock rises, so every window was followed by a false pulse of about 0.1 ns. OpenROAD's report had not shown it. The window enable is now taken on the falling clock edge. A test with 0.1 ns flip-flop delay gives 1,000 short pulses for the old code and none for the new one. `dig_top` was rebuilt with the corrected block and its tests repeated.

### Limits
- The cells are 45 nm, the analog blocks are 90 nm and the assembled top is 130 nm, so these layouts cannot be joined on one chip as they are.
- The 45 nm library has timing and outlines but no transistor layouts, so there is no complete GDS and no Assura check of these blocks.

### Layouts

![idac_ctrl, IDAC controller](screenshots/lay_idac_ctrl_encounter.png)

![tdc_readout, TDC back end](screenshots/lay_tdc_readout_encounter.png)

![tdc_cal, TDC calibration](screenshots/lay_tdc_cal_encounter.png)

![tdc_slot, slot counter](screenshots/lay_tdc_slot_encounter.png)

![fll_ctrl, FLL sequencer](screenshots/lay_fll_ctrl_encounter.png)

![handover_fsm, handover controller](screenshots/lay_handover_fsm_encounter.png)

![freq_counter, frequency counter](screenshots/lay_freq_counter_encounter.png)

![coarse_sar, coarse band search](screenshots/lay_coarse_sar_encounter.png)
