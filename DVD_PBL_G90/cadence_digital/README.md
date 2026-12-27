# Digital blocks in Cadence

RTL Compiler, Encounter and Incisive with the gsclib045 cell library that comes with Encounter.

| File | Use |
|---|---|
| `run_block.sh <block>` | Verilog to routed layout for one block |
| `block_synth.tcl`, `block_pnr.tcl`, `block_mmmc.tcl` | synthesis, place and route, corners |
| `sim_blocks.sh` | block and system tests, Verilog against routed netlists |
| `run.sh`, `synth.tcl`, `pnr.tcl`, `mmmc.tcl`, `sim.sh` | the same for `idac_ctrl` at 75 and 150 MHz |
| `cell_models.py` | makes the simulation models of the cells from the timing library |
| `results/<block>/` | netlist, layout (DEF), timing, area, power and check reports |

The final `idac_ctrl` is `results/m150`. The library itself and the models made from it are licensed and are not included here.
