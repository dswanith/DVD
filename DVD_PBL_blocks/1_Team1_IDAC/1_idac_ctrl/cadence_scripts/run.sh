#!/bin/bash
# usage on the VM: run.sh <name> <period_ns> [low|medium extraction]
source ~/.bashrc >/dev/null 2>&1
W=/dev/shm/dvd_pbl_g90/dig/$1; export PER=$2; mkdir -p $W; cd $W; cp ../src/* .
cat > idac.sdc <<S
create_clock -name clk -period $PER [get_ports clk]
set_clock_uncertainty 0.1 [get_clocks clk]
set_input_delay  [expr 0.2*$PER] -clock clk [remove_from_collection [all_inputs] [get_ports clk]]
set_output_delay [expr 0.2*$PER] -clock clk [all_outputs]
set_input_transition 0.1 [all_inputs]
set_load 0.02 [all_outputs]
S
export EFFORT=${3:-medium}
sed "s/uncertainty 0.1/uncertainty $(echo "0.1+0.08*$PER" | bc)/" idac.sdc > idac_tight.sdc   # margin for the wires, synthesis only
rc -f synth.tcl -log rc_log </dev/null > rc.out 2>&1
grep -q "SYNTH DONE" rc.out || { echo "$1: synthesis stopped"; grep -iE "error" rc.out | head; tail -5 rc.out; exit 1; }
encounter -nowin -init pnr.tcl -log enc_log </dev/null > enc.out 2>&1
grep -q "PNR DONE" enc.out && echo "$1: complete" || { echo "$1: P&R stopped"; grep -E "ERROR" enc.out | head; tail -8 enc.out; }
