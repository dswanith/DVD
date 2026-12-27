# Steps followed to run the simulations

**Note, 27 December 2026.** The current DAC steps describe the first DAC. The final DAC uses `scripts/idac2_size.py` (sizing), `scripts/idac2_char.py dc`, `tran` and `mc` (checks), `scripts/idac2_figs.py` (plots), `scripts/build_final.py` (schematics) and `scripts/layout_idac.py` (layout, DRC, LVS). The controller is built in Cadence with `cadence_digital/run.sh` and tested with `cadence_digital/sim.sh`. The closed loop, `scripts/loop.py`, now uses the final DAC.

How each result in the report was produced, in the order it was done. File names are in the project folder `DVD_PBL_G90`.

## 0. Set-up (done once)

1. **Cadence machine.** The tools (Spectre, Virtuoso, Incisive, Assura) run on a CentOS virtual machine. It is started with `Desktop\Cadence_Agent_Kit\scripts\cad.ps1 start` and used over SSH (`ssh buet@cadvm`). Library `SRO_TDC_FLL_G90` holds the schematics and layouts. The PDK is GPDK090 (models in `gpdk090/models/spectre`).
2. **Open-source tools** for the digital flow run in Windows Subsystem for Linux (Ubuntu): Yosys, OpenROAD (flow scripts `/opt/eda/ORFS`), Icarus Verilog.
3. **Rules followed on the VM:** no existing library or PDK file is deleted or edited; `cds.lib` was backed up before it was changed; only our own processes are stopped; simulation output goes to the RAM disk `/dev/shm` because the VM disk is almost full.
4. **Corners** used everywhere (`scripts/g90.py`): typical (model section NN, 27 C, 1.2 V), slow (SS, 125 C, 1.08 V), fast (FF, -40 C, 1.32 V).

## 1. How one Spectre run is done (every analog result)

`scripts/g90.py` does the same four steps for every simulation:

1. **Write the netlist** as text on the Windows side (header with the model file, the corner section, the supply and the temperature; the circuit; the sources; the analysis line). A copy is kept in `netlists/`.
2. **Copy it to the VM** (`scp`) into a folder on `/dev/shm`.
3. **Run Spectre** over SSH: `spectre tb.scs -format nutascii -raw tb.raw`, then compress the result.
4. **Copy the log and the raw file back**, check that the log says "completes with 0 errors", parse the numbers (arrays of time or sweep value against each saved signal) and delete the VM folder. Logs are in `logs/`.

All measurements (frequency, current, delay, step) are then calculated from these arrays in Python.

## 2. Current DAC (`scripts/idac.py`)

| Step | What is run | What is measured |
|---|---|---|
| 1 | The DAC netlist: bias, five source and five sink branches (weights 1 to 16), drivers, 15 uA references, decoupling; digital inputs from DC sources | - |
| 2 | **DC sweep of the code** from -31 to +31, output held at half supply by a voltage source, at the three corners | Step current (least-squares line), DNL, INL, monotonic or not, source against sink |
| 3 | **DC sweep of the output voltage** 0 to the supply, for code +31, +1, -1, -31 | Drift of the current over 0.3 to 0.9 V |
| 4 | **Bias resistor sweep** (9, 11, 13, 15, 17 k) at the slow corner, steps 2 and 3 repeated for each | Resistor with least drift and a step near 60 uA (15 k kept; 13 k and 15 k results are saved in `results/idac_rbias13k.*` and `results/idac.*`) |
| 5 | `scripts/idac_extra.py`: code 0 with the output swept (leakage, supply current); codes +/-1, +/-31 over the whole voltage range (wrong-sign current) | Leakage, supply current, sign errors |
| 6 | `scripts/idac_extra.py`: **transient** code changes (0 to 31, 15 to 16, 31 to -31) at 20 ns, piecewise-linear input voltages, 80 ns, output held at half supply | Rise time, overshoot, current after one 53.3 ns update, the dip charge converted to volts on 76.5 pF |
| 7 | `scripts/mc.py idac 100`: **Monte Carlo** `montecarlo numruns=100 seed=2026 variations=mismatch` with the DC code sweep inside; every transistor given its real finger count (`simM`) | Spread of the step, DNL and INL, monotonic in each run |

Outputs: `results/idac*.json`, `results/idac_codes_*.csv`, `results/idac_step_*.csv`, `results/mc_idac.json`.

## 3. Other analog blocks (short)

Same procedure, one script per block: `sro.py` (ring-oscillator limit, band and fine tuning, duty), `div.py` (divide-by-32 at three input frequencies), `tdc.py` (ring frequency against current, code against input time, flip-flop), `extra.py` (loop filter, phase detector, phase noise with periodic steady state and noise analysis), `mc.py` (oscillator, TDC ring, flip-flop). Phase noise uses `pss` and `pnoise`.

## 4. Controller simulation (Verilog)

1. **Block tests with Incisive** (`scripts/rtl.sh`): `irun -timescale 1ns/1ps tb_idac.v idac_ctrl.v idac_err_dec.v`. The bench compares the decoder with a separate reference on 20,000 random vectors and runs 12 closed-loop cases (six start errors, two gains) with behavioural TDC, DAC and oscillator models.
2. **Random guarantee test** (`rtl/tb_idac_guard.v`, run by `openroad/guard.sh` in WSL with Icarus Verilog): 200,000 cycles for each of two clocking styles (update always high; update a random pulse). On every update it compares the output exactly with a reference calculation; it also checks the guarantees (never both outputs on, holds between updates, zero when inactive, in the dead zone, invalid or disabled, cleared by asynchronous reset with the clock stopped). The configuration is changed only while the loop is disabled.
3. **Same tests on the placed netlist** (`openroad/gls.sh`, `gls_prep.py`): cell models are generated from the library's Liberty file with Yosys; flip-flops get a 0.1 ns delay so clock-tree skew does not cause zero-delay races; the post-route netlist replaces the Verilog.
4. **Whole digital part** (`rtl/tb_system_*.v`): the top-level digital design with behavioural analog (tables of oscillator, TDC and filter numbers taken from the Spectre runs) at three corners: power-up, then frequency kicks of -30, +45 and -150 MHz.

## 5. Synthesis, place-and-route and GDS (`openroad/run_flow.sh`)

1. Copy the Verilog to WSL; remove the word `signed` (this OpenROAD cannot read it).
2. Write for each design a constraint file (clock 13.33 ns, input and output delays 20 %) and a config (die size, density).
3. `make DESIGN_CONFIG=... ` in OpenROAD-flow-scripts: Yosys synthesis, floorplan, placement, clock tree, global and detailed routing, reports (area, slack, power, routing violations).
4. The flow's own GDS merge fails (KLayout crash), so `openroad/def2gds.py` merges the routed DEF with the standard-cell GDS.
5. Repeat at 6.67 ns (150 MHz) to see the limit.

## 6. Closed loop with transistors (`scripts/loop.py`, `fll_beh.va`)

1. **Make Verilog-A work on the VM.** The VM's Verilog-A compiler fails (64-bit programs on a 32-bit system). `scripts/vm_va_fix.sh` builds a working copy out of links in RAM (system Perl, the 32-bit compiler from Incisive, an empty `stubs-32.h`, link without the C library). Nothing in the Cadence installation is changed. Run it again after every VM restart.
2. Build one netlist: oscillator, divide-by-32, DAC, loop filter, sub-sampling detector (transistors) plus `fll_beh.va`, a behavioural TDC, FLL arithmetic, handover decision and reference timing.
3. Run Spectre transient (2 to 5 us, 5 ps maximum step) per corner; the coarse band is set by hand.
4. Measure the frequency in 100 ns windows and the phase at the sampling instants; check handover time, final frequency (2400 MHz) and phase spread.
5. The phase detector was first characterised alone (`scripts/pdchar.py`) with the control voltage fixed, which found its offset and input-level problems.

## 7. Layout checks (`scripts/layout.py`)

1. The script writes, for each of ten cells, a SKILL file that draws the layout in Virtuoso, a CDL netlist from the same circuit text, and Assura control files.
2. Run `virtuoso -nograph -replay draw.il` to create the layout views.
3. Run `assura <cell>_drc.rsf` (rule file `drc.rul`) and `assura <cell>_lvs.rsf` (`extract.rul`, `compare.rul`, CDL netlist).
4. Read the reports (`layout/reports/`). A real Virtuoso screenshot of each layout is captured with `scripts/shots_layout.sh`.

## 8. Plots, report and slides

`scripts/figures.py` and `scripts/idac_figs.py` draw the plots from the saved results; `scripts/make_pdf.py` builds the PDF reports; the slides are built from the same figures.

## 9. Things that went wrong and how they were handled
- Windows `scp` with absolute paths created wrongly named files: relative names are used.
- A zero-delay loop at start-up froze the system test: a guard and a global time limit were added.
- A random test failed only because the bench changed settings while the controller was still correctly using its frozen copy: changes are now allowed only after six disabled cycles.
- The VM once powered off during a long run; it was restarted with the kit script and the run repeated.
