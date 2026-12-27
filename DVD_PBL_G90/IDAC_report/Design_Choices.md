# Design choices: what was chosen, why, and how

**Note, 27 December 2026.** The current DAC sections and the DAC figures in the list of misses describe the first DAC. It has been replaced: see `IDAC_Report.pdf`, sections 2 and 3, for the final sizes, reasons and results. The controller is now revision 3 and has also been built with RTL Compiler and Encounter, which are installed on the Cadence machine (section 6 below says they were not available; that was wrong), and the phase detector bias in the closed loop is 30 uA.

Scope: the current DAC (IDAC), its controller, the digital implementation, and how the GDS files were made. Section 7 lists the choices made for the other blocks of the project, in short. Where a number was given to us (the runbook, the plan files) and not chosen by us, this document says so.

## 1. How to read this document

Three kinds of numbers appear:
- **Given:** taken from the project documents. The 60 uA step, the 76.5 pF loop capacitor, the 15 uA reference, the controller Verilog and the starting sizes of the transistors came this way.
- **Derived:** calculated by us from given numbers (shown with the formula).
- **Measured:** a result of a Spectre or simulation run (the file is named).

Our own work on the IDAC was: re-deriving the sizes, porting them from 45 nm to 90 nm, sweeping the bias resistor, checking everything over three corners, mismatch and in the loop. Where an estimate is only an estimate, it says so.

## 2. Method used for every analog choice

1. Write the circuit as a Spectre netlist first (`scripts/idac.py`); one text file is the single source for the simulation, the Virtuoso schematic and the layout checks.
2. Run at three corners: typical (27 C, 1.2 V), slow (125 C, 1.08 V), fast (-40 C, 1.32 V).
3. Sweep one parameter at a time and keep the value that gives the best worst-corner result.
4. Check the final circuit in the loop and with Monte Carlo mismatch.

## 3. The current DAC

### 3.1 Why this topology
| Choice | Reason |
|---|---|
| A current DAC that pushes and pulls (source array and sink array) | The loop must raise and lower VCTRL by charging and discharging a capacitor; a current is the natural way and it integrates on the 76.5 pF |
| Binary weights 1, 2, 4, 8, 16 | The controller output bits then drive the branches directly; no thermometer decoder or extra logic stage in the loop |
| Identical unit cells, repeated | Matching is set by repetition: every branch is a whole number of the same cell, so the ratios hold even if the absolute size varies |
| Mirror plus cascode, and the cascode is also the switch | Two stacked devices fit in 1.2 V. The mirror stays biased all the time, so switching on is fast; the cascode keeps the current steady while the output voltage moves; no extra series switch costs headroom |
| One 15 uA reference | One reference copied to every cell by finger count keeps ratios exact |

### 3.2 The step size and the number of fingers
The step is 60 uA (given). It comes from the loop: one step changes VCTRL by
`dV = I_LSB * T_upd / C = 60 uA * 53.3 ns / 76.5 pF = 42 mV`,
which moves the oscillator by about 6 MHz (150 MHz/V), about 1.4 TDC codes per step. That is a loop gain near 1.4 per update, which is stable with a margin and removes an error of a few codes in a few updates.

One 60 uA unit is **four fingers of 15 uA**. Reason: the reference (15 uA) is small and cheap, and each finger can then be an exact copy of the bias device, so currents match by construction.

### 3.3 Why these transistor sizes (W and L)
Hand estimate, square-law, with k' = 300 uA/V2 (NMOS) and 120 uA/V2 (PMOS) from the runbook; the numbers were then checked in Spectre.

| Device | W / L per finger | Current | Overdrive from `Id = 0.5 k' (W/L) Vov^2` | Why |
|---|---|---|---|---|
| NMOS mirror | 3 / 0.5 um (W/L = 6) | 15 uA | 0.13 V | Long L (0.5 um) for high output resistance and good matching; Vov near 0.13 V leaves room for the cascode in 1.2 V |
| PMOS mirror | 7.5 / 0.5 um (W/L = 15) | 15 uA | 0.13 V | PMOS is about 2.5 times weaker, so 2.5 times wider gives the same overdrive |
| NMOS cascode switch | 2 / 0.15 um (W/L = 13) | 15 uA | 0.09 V | Short L so the on-resistance and the voltage lost in the switch are small; Vov of 0.09 V or less keeps both devices saturated |
| PMOS cascode switch | 5 / 0.15 um (W/L = 33) | 15 uA | 0.09 V | Same, 2.5 times wider |

The plan was Vdsat of 0.12 to 0.15 V for the mirrors and 0.10 V or less for the cascodes; the sizes meet it. Matching estimate from the foundry mismatch model: sigma(Vt) = 4 mV um x 0.707 / sqrt(W L); for a 60 uA unit (area 6 um2) that is about 1.2 mV, which with gm/Id near 15 per volt is about 1.8 % current spread. The measured spread of 5 % in the Monte Carlo is larger because every unit copies one small bias mirror (one finger, 1.5 um2 area, about 3.6 % by the same formula): that single error scales all steps together. A larger bias device would reduce it (an estimate, not yet simulated).

### 3.4 The switch drivers
Each branch has a driver made of two inverters. The first stage is a full-rail inverter with N/P = 0.24/0.48 um (P twice the N so that rise and fall times are about equal). The second stage (N 0.5, P 1.0 um) swings its output between the cascode bias (on) and the supply rail (off). Reason: this gives exactly two levels at the cascode gate with no analog multiplexer, and an edge faster than about 100 ps (runbook target).

The measured price: when all bits change together (code 15 to 16) the old branches switch off before the new ones are on, and the current dips to about zero for a few ns (33 mV of VCTRL error on 76.5 pF at typical, 93 mV slow). This is a real weakness of the driver timing, not of the sizes.

### 3.5 The bias network, the 15 k resistor and 20 pF
- Each side has a self-biased branch: a reference device and a diode-connected device in series with a resistor R. The cascode gate voltage is `Vgs + R * 15 uA`. The aim is a mirror drain voltage a little above its Vdsat, i.e. about 0.2 V of headroom, so R is about `0.2 V / 15 uA = 13 k`.
- **Why 15 k and not 13 k.** We swept R at the slow corner (9, 11, 13, 15, 17 k) looking for the least change of output current with output voltage while the step stays near 60 uA. Saved results for the two values we kept: 13 k gives 16.3 % drift, 15 k gives 15.2 %; the step moved from 60.6 to 61.2 uA (sink) and the other points of the sweep lay on the same trend. So 15 k was chosen as the best of the sweep. It still does not meet the 10 % target: at 1.08 V supply and 125 C there is not enough headroom above 0.8 V for mirror and cascode together.
- **20 pF on both bias lines** keeps the bias voltages steady while up to ten drivers switch together (runbook: a dip near 20 mV on a full-scale step). The price is the slow tail after a large step (time constant of about 15 k x 20 pF = 0.3 us).

### 3.6 Why three corners and why the mismatch scaling
The corners cover process, temperature and supply together. The foundry model scales mismatch with the device-count parameter `simM`, not with the multiplier `m`, so in the Monte Carlo we gave every transistor its real finger count; without it the spread would be overstated.

## 4. The controller (`idac_err_dec`, `idac_ctrl`)
The Verilog was given (runbook Appendix D). We did not redesign it; the choices below are the ones we made or confirmed.

| Choice | Reason |
|---|---|
| One register stage, at the output | The analog switches are driven by flip-flops directly (no glitches), and the delay is one update; a second stage costs a full 53 ns update and the loop model did not lock |
| 10-bit code, 11-bit signed error | 533 +/- the largest possible error never overflows |
| Gain on the magnitude, then the sign | Positive and negative errors then round the same way (shifting a signed value rounds toward minus infinity) |
| Clip at 31 | The DAC has only 5 bits |
| Dead zone in codes | Zero output inside the zone stops hunting around lock and lets the FSM hand over; one code is about 4.5 MHz |
| Gain x0.5 in the system | In the closed loop every case locked in 8 to 10 updates at x0.5 against up to 51 at x1.0 |
| Dead zone 2 (system) | Chosen with the lock count of 8 in the handover logic: with 1 code and 8 updates the fast corner never locked |
| Bias powered 32 updates before any current | The bias must settle (about 1 us) before it is used |
| 2-flop synchronisers on the FSM signals | They come from another clock |
| Stuck flag at 8 same-direction updates | A good lock never needs more than 4; a wrong sign or unreachable target needs 18 or more |
| Phase information | The controller sees frequency only. The phase flag reaches it through the handover FSM; a direct phase input is a proposed change, not implemented |

How it was checked, and what was added: the decoder against an independent reference (20,000 random vectors); a closed loop with models; and a random test of 200,000 cycles x 2 clocking styles with an exact reference, run on the RTL and on the post-route netlist. It found one test-mode corner case; the one-line fix is in the report.

## 5. Synthesis and place-and-route choices
| Choice | Reason |
|---|---|
| Open-source flow (Yosys + OpenROAD) | The licensed digital tools were not available here |
| sky130 (130 nm) library | No 90 nm standard cells exist on the machine or in OpenROAD |
| Clock 13.33 ns (75 MHz) | The divided clock of the loop; 150 MHz (runbook) fails by 1.42 ns in this library |
| Input and output delay 20 % of the period | A standard assumption when the neighbours' timing is unknown |
| 120 x 120 um die, core 110 x 110, placement density 0.6 | Gives 56 % utilisation: routable without congestion |
| Unit-delay gate-level simulation | Checks the function of the placed netlist; timing is checked by static analysis, not by simulation |

## 6. How the GDS files were made

### 6.1 Digital blocks (OpenROAD, 7 designs)
1. **Synthesis:** Yosys maps the Verilog to sky130 cells (`1_synth.v`). The word `signed` is removed from the source because this OpenROAD version cannot read it. This once broke a comparison (found by gate-level simulation); the RTL now compares on the sign bit so it does not depend on it.
2. **Floorplan, placement, clock tree, global and detailed routing:** OpenROAD, with the constraints file (clock, input and output delays). Result: `6_final.def` (placed and routed), `6_final.v`, reports.
3. **Merge to GDS:** the flow's own merge step crashes the installed KLayout (0.26). `openroad/def2gds.py` does it directly: it reads the DEF (components with their orientations, routed wires, vias, pins), the technology and cell LEF (sizes, wire widths, via shapes), and writes a GDS file that contains (a) the needed standard-cell structures copied byte for byte from the library GDS, (b) one placement reference per cell with the right rotation and mirror, (c) rectangles for every wire segment and via (layers 67 to 72), and (d) pin shapes and text labels.
4. **Sanity checks done:** every cell used exists in the library; the number of cells and nets agrees with the DEF. **Not done:** a design-rule check of the merged GDS and a layout-versus-schematic of the digital part.

### 6.2 Analog cells (Virtuoso and Assura)
The layouts were generated by script (`scripts/layout.py`) from the same circuit text that was simulated:
- NMOS row at the bottom, PMOS row on top, one metal-3 track per net in the channel between, metal-2 drops from each terminal; substrate and n-well tap strips along the rows.
- Dimensions (all above the rule minimums): contact 0.12 um, gate to contact 0.16 um, gate end-cap 0.2 um, metal-1 strip 0.16 um wide and at least 0.46 um tall (to meet the minimum area of 0.07 um2), via 0.14 um, metal-3 pitch 0.42 um, n-well 0.3 um around the PMOS.
- Wide transistors are split into fingers of at most 2.5 um; the netlist keeps the same total width, so LVS merges the parallel fingers.
- Checks: Assura DRC with the GPDK090 `drc.rul` and LVS with `extract.rul` and `compare.rul` against a netlist written from the simulated circuit. Result: all ten cells match; DRC clean except the floating-substrate flag on the PMOS-only cell.
- **Not done:** the layout is not area-optimised, matched or common-centroid; the full DAC with its bias resistor and capacitors has no layout; no analog GDS was exported.

## 7. Choices for the other blocks (short)
| Choice | How decided | Why |
|---|---|---|
| 2.4 GHz, not millimetre-wave | Simulated the fastest rings: 9.6 GHz at best | Far below 21.8 GHz; option A of the plan |
| Latch ratio 0.25, tap buffers halved | Compared simulations | Less load, about 26 % more speed |
| Fine-gain resistor 30 k | 60 k gave 63 MHz/V, 18 k gave 255, 30 k about 165 | Target 150 MHz/V |
| Band currents, 2.4 um current sources | First sizing could not reach 2.4 GHz slow; wider ring added only 12 MHz | Cover 2.4 GHz at all corners |
| TDC ring currents 23.3 and 33.6 uA | Measured frequency against current, interpolated to 634.5 and 1269 MHz | Code 533 at 2.4 GHz |
| Sub-sampling detector: AC-coupled inputs, 12 uA bias, 6.5 ns connection pulse | Four failures found one by one in simulation (loading, offset, common-mode, capture range) | It had to capture the +/-4.5 MHz left by the FLL dead zone |

## 8. What is not settled
- The reference currents are ideal sources, not a circuit.
- Slow-corner drift (15.2 %), off-state leakage (170 to 2,000 nA) and the code-change glitch (15 to 93 mV) miss their targets; the causes are in sections 3.4 and 3.5.
- Process (not only mismatch) Monte Carlo, extracted-layout simulation and an analog GDS export were not done.
