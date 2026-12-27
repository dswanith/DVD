# Current DAC (IDAC) and IDAC controller: final team report

TDC-assisted frequency-locked loop, Team 1. Final version, 27 December 2026.
DAC: GPDK090, 1.2 V, Virtuoso, Spectre and Assura. Controller: Verilog, RTL Compiler, Encounter and Incisive with Cadence's 45 nm cell library gsclib045.
Every number comes from a run saved in `results/`, `logs/`, `layout/reports_final/`, `cadence_digital/results/` or `openroad/results/`.

## 1. What the two blocks do
Every 53.3 ns the TDC gives a 10-bit code. The controller subtracts the target (533 at 2.4 GHz), applies a dead zone and a gain, and sets a 5-bit magnitude with a sign: `up[4:0]` or `dn[4:0]`, never both. The DAC turns that into up to +/-31 steps of 60 uA. The current moves the control voltage on the 76.5 pF loop capacitor, and so the oscillator frequency.

## 2. What changed from the first version
| Item | First version | Final | Limit |
|---|---|---|---|
| Source current drift at the slow corner, 0.3 to 0.9 V | 15.2 % | **7.1 %** | 10 % |
| Leakage at code 0, typical / slow / fast (nA) | 670 / 2008 / 171 | **3.9 / 40 / 0.3** | 5 typical |
| 15 to 16 glitch on 76.5 pF, typical / slow / fast (mV) | 33 / 93 / 15 | 16 / 44 / 7 | 4 |
| 0 to 31 step, charge error (mV) | 290 / 163 / 330 | 98 / 59 / 109 | - |
| Step mismatch, sigma, source / sink (uA) | 3.1 / 2.1 | 2.2 / 2.5 | - |
| Reference currents | three ideal sources | one 15 uA pin | one pin |
| Enable pin, input pull-downs | none | built and simulated | needed |
| Layout | four small cells | complete DAC, DRC clean, LVS matched | - |
| Controller guard test | 1 failure | 0 failures | 0 |
| Controller at 150 MHz, routed | missed by 1.42 ns (sky130) | met, +0.088 ns (Cadence, gsclib045) | 150 MHz |

What made the difference:
- **High-threshold cascode switches**, with the same device in the bias, cut the leakage about 170 times.
- **Shorter, wider mirrors** (5/0.5 um and 10/0.4 um) keep their current closer to the supply and have less gate area to disturb.
- **Separate bias branches** for source and sink, three times stronger, so a code step does not reach the reference.

## 3. The current DAC
### One bit
![One bit of the DAC. Left: input pull-down and drivers. Right: mirror, cascode switch, output, cascode switch, mirror](../schematics/sch_idac_bit.png)

A driver gives its switch exactly the cascode voltage (on) or the supply rail (off). Bit k uses 2^k units of four fingers.

### Bias
![Bias. Left to right: enable, reference branch, cascode voltages, source branch, sink branch](../schematics/sch_idac_bias.png)

`iref` sets the reference branch. A diode and a 15 kohm resistor make each cascode voltage. With `vcasn` at zero, `iref` lifts `vbr`, and that turns the `vcasn` branch on, so the bias has no stuck state. With `en` low every bias line goes to its off rail.

### Complete DAC
![Complete DAC, 110 parts, transistor level (zoom in; one bit and the bias are shown larger above)](../schematics/sch_idac_top.png)

### Why these sizes
| Choice | How it was made | Why |
|---|---|---|
| High-Vt switch, 1.2 and 5 um, 0.15 um long | five sizing rounds, `idac2_size.py` | leakage under 5 nA with the drift still inside its limit |
| Mirrors 5/0.5 and 10/0.4 um | compared 10/1, 8/0.5, 7/0.7, 5/0.5, 4/0.4 | long mirrors match better, but their gate charge upset the bias line for 50 ns |
| Bias branches of three fingers | compared one and three | same sizes also halve the mismatch of the bias itself |
| 15 kohm | compared 9, 10, 12 and 15 | least drift |

### Results (Spectre, mid-supply output)
| Measurement | Limit | Typical | Slow | Fast |
|---|---|---|---|---|
| Step, source / sink (uA) | 60 +/- 5 % typical, 15 % corners | 61.3 / 62.1 | 61.7 / 62.9 | 62.3 / 63.9 |
| Worst DNL, INL (LSB) | 0.5 | below 0.02 | below 0.02 | below 0.02 |
| Drift 0.3 to 0.9 V, source / sink (%) | 10 | 0.6 / 0.8 | 7.1 / 2.3 | 0.7 / 1.2 |
| Leakage at code 0 (nA) | 5 typical | 3.9 | 40 | 0.3 |
| Leakage, all inputs floating (nA) | 5 | 9 | 78 | 2.7 |
| Supply, enabled, code 0 (uA) | 150 | **160** | **157** | **168** |
| Supply, disabled (uA) | 1 | **1.5** | 1.0 | **3.4** |
| Start-up to 1 % (ns) | 1000 | 149 | 430 | 97 |
| Kick when disabled (mV) | 1 | 0.02 | 0.12 | 0.003 |
| Bias line movement on a full step (mV) | 30 | **34** | **34** | **34** |
| Input capacitance (fF) | report | 9.1 | 8.7 | 9.8 |

Bold values miss the runbook limit. The runbook wrote its limits for a 1.0 V, 45 nm design. Floating-input leakage is the largest value over 0.3 to 0.9 V.

![Transfer, and source current against output voltage](../figures/idac2_static.png)

![Code steps. Right: the full step against the first version](../figures/idac2_steps.png)

![Monte Carlo, device mismatch, 200 runs, typical corner. Shaded: 60 uA +/- 5 %](../figures/idac2_mc.png)

Mismatch over 200 runs: source 61.5 +/- 2.2 uA, sink 62.4 +/- 2.5 uA, always monotonic, worst DNL 0.27 LSB. Source and sink differ by 1.4 % on average with 2.0 % sigma.

### Layout
![Complete DAC, 460 x 56 um. Upper row: source units. Lower row: sink units. Left: drivers and bias](../screenshots/lay_idac_top_wide.png)

![Part of the layout: bias, first units and the routing channel](../screenshots/lay_idac_top_zoom.png)

The 31 units of each row are interleaved symmetrically about the centre (bit order 4 3 4 2 4 3 4 1 4 3 4 2 4 3 4 0 and back), so a gradient along the row affects every bit alike.

| Cell | DRC | LVS |
|---|---|---|
| idac_top (complete DAC) | clean | matched |
| idac_bias, idac_drv_n, idac_drv_p, idac_unit_n, idac_pd | clean | matched |
| idac_unit_p alone | one flag: no ground tie inside this PMOS-only cell | matched |

The two resistors and two 20 pF capacitors are not in the layout; their nets come out as pins.

## 4. The controller
![Controller, register level](../schematics/logic_idac_ctrl.png)

![Error decoder](../schematics/logic_idac_err_dec.png)

![One-bit slices](../schematics/logic_idac_slices.png)

![Counter, comparator and stuck detector](../schematics/logic_idac_counters.png)

### The gates in transistors
![Reset flip-flop: transmission-gate master and slave](../schematics/sch_g_dffr.png)

![XOR](../schematics/sch_g_xor2.png)

![Multiplexer](../schematics/sch_g_mux2.png)

![NAND](../schematics/sch_g_nand2.png)

![NOR](../schematics/sch_g_nor2.png)

![Inverter](../schematics/sch_g_inv.png)

Each gate was simulated for every input combination at three corners, all correct. They show how the logic is built from transistors in 90 nm. The placed-and-routed controller below uses ready-made library cells instead, because there is no 90 nm cell library on the machine.

### The fix (revision 3)
A force-test request that arrived in the same cycle as the bias switching off left a non-zero output for one cycle. The force path now also needs `idac_en`. The Verilog otherwise follows the project runbook.

### Checks
| Check | Result |
|---|---|
| Error decoder, 20,000 random cases | 0 errors |
| Closed loop with a model, 6 start errors x 2 gains | 12 of 12 lock |
| Random guard test, 200,000 cycles in each of 2 clocking styles | 0 failures, Verilog and routed netlist |

All three tests were run in Cadence Incisive on the Verilog and on the routed netlists. Every count is identical.

### Built in Cadence
RTL Compiler for synthesis, Encounter for placement, clock tree and routing, with extracted wiring.

| Item | 150 MHz version | 75 MHz version |
|---|---|---|
| Setup slack, slow corner (1.08 V, 125 C) | +0.088 ns | +5.076 ns |
| Hold slack, fast corner (1.32 V, 0 C) | +0.020 ns | +0.021 ns |
| Cell area / chip area | 1,404 / 3,675 um2 | 1,385 / 3,328 um2 |
| Geometry, connectivity, antenna violations | 0 | 0 |
| Power, slow corner, default activity | 0.26 mW | 0.13 mW |

![Controller placed and routed in Encounter, 150 MHz version](../screenshots/lay_idac_ctrl_encounter.png)

The 150 MHz version is the final one; it also covers the 75 MHz used in this loop.

Limits of this result:
- The cells are 45 nm and the DAC is 90 nm, so the two layouts cannot be put on one chip as they are.
- The library here has timing and cell outlines but no transistor layouts, so there is no complete GDS and no Assura DRC or LVS of the controller. The checks above are Encounter's own.
- The netlist simulation uses simple delays; timing is checked by Encounter.

The earlier version used OpenROAD with sky130 (130 nm) cells: +2.58 ns at 75 MHz, 5,595 um2, and a miss of 1.42 ns at 150 MHz (`openroad/results/idac_ctrl`).

## 5. Both blocks in the loop
Transistor-level oscillator, divider, this DAC, loop filter and phase detector. The TDC and the loop arithmetic are a behavioural model, and the coarse band is set by hand.

| Corner | Handover | Final frequency | Phase spread, last 0.5 us | Control voltage |
|---|---|---|---|---|
| Typical | 0.37 us | 2400.021 MHz | 0.2 deg | 0.665 V |
| Fast | 0.70 us | 2399.986 MHz | 0.3 deg | 0.697 V |
| Slow | 0.48 us | 2400.005 MHz | 4.0 deg, locked after about 3.3 us | 0.375 V |

![Closed loop with the final DAC at three corners](../figures/closed_loop.png)

All three corners lock. This needed one change outside our blocks: the phase detector bias went from 12 to 30 uA. With 12 uA the slow corner did not lock within 5 us, because the first DAC's 2 uA leakage had been pulling the control voltage towards lock by accident. The first DAC and 12 uA are the values in the older closed-loop table.

## 6. What is still open
- The code-change glitch (7 to 44 mV) and the settling after a full step are better but still above the runbook's 4 mV and 2 ns.
- Supply current is about 10 uA over its limit, and disabled current 0.5 uA over at typical.
- The layout has no resistors or capacitors, and no simulation was run on extracted parasitics.
- Only device mismatch was varied in the Monte Carlo runs, not the process.
- The digital simulation of the routed netlist uses unit delays; timing is checked separately.

## 7. Files
| What | Where |
|---|---|
| Virtuoso library, 21 schematics and 7 layouts | `virtuoso_library/DVD_PBL_FINAL`, also in `~/cds_work` on the VM |
| Schematic pictures, colour and black | `schematics/` |
| DAC netlist and sizes | `scripts/idac2.py` |
| Sizing, checks, plots | `scripts/idac2_size.py`, `idac2_char.py`, `idac2_figs.py` |
| Drawings | `scripts/sheets_idac.py`, `sheets_gates.py`, `sheets_logic.py` |
| Layout and its checks | `scripts/layout_idac.py`, `layout/reports_final/` |
| Controller in Cadence: scripts, netlist, reports | `cadence_digital/` |
| Controller | `rtl/idac_ctrl.v`, `rtl/idac_err_dec.v`, `rtl/tb_idac.v`, `rtl/tb_idac_guard.v` |
| First version of this report | `IDAC_report/first_version/` |
