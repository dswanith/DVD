#!/bin/bash
# RTL to routed layout of one block in Cadence (on the VM): run_block.sh <block>
source ~/.bashrc >/dev/null 2>&1
export TMPDIR=/dev/shm/dvd_pbl_g90/tmp; mkdir -p $TMPDIR
export TOP=$1 EFFORT=medium SIZE=""
W=/dev/shm/dvd_pbl_g90/dig/$TOP; rm -rf $W; mkdir -p $W; cd $W; cp ../src/{$TOP.v,block_*.tcl} .
F="create_clock -name fdiv -period 6.667 [get_ports PORT]"; R="create_clock -name ref -period 25 [get_ports ref_clk]"
case $TOP in                                   # F_DIV blocks at 150 MHz (the plan's limit), reference blocks at 40 MHz
  tdc_slot)     C="${F/PORT/fdiv}"; P=6.667; K=fdiv; SIZE=16 ;;
  tdc_readout|fll_ctrl) C="${F/PORT/clk}"; P=6.667; K=clk ;;
  freq_counter) C="${F/PORT/fdiv}"$'\n'"$R"$'\n'"set_clock_groups -asynchronous -group fdiv -group ref"; P=25; K="ref_clk fdiv" ;;
  *)            C="$R"; P=25; K=ref_clk ;;
esac
N=ref; [ $P = 6.667 ] && N=fdiv
con() { echo "$C"; echo "set_clock_uncertainty $1 [all_clocks]"
  echo "set_input_delay  $(echo "0.2*$P" | bc) -clock $N [remove_from_collection [all_inputs] [get_ports {$K}]]"
  echo "set_output_delay $(echo "0.2*$P" | bc) -clock $N [all_outputs]"
  echo "set_input_transition 0.1 [all_inputs]"; echo "set_load 0.02 [all_outputs]"; }
con 0.1 > block.sdc; con 0.6 > tight.sdc         # tighter during synthesis: margin for the wires
rc -f block_synth.tcl -log rc_log </dev/null > rc.out 2>&1
grep -q "SYNTH DONE" rc.out || { echo "$TOP: synthesis stopped"; grep -iE "^Error" rc.out | head -5; tail -4 rc.out; exit; }
encounter -nowin -init block_pnr.tcl -log enc_log </dev/null > enc.out 2>&1
grep -q "PNR DONE" enc.out || { echo "$TOP: P&R stopped"; grep ERROR enc.out | grep -v OAX | head -5; tail -4 enc.out; exit; }
w() { grep -h "WNS (ns)" $1 | head -1 | cut -d'|' -f3 | tr -d ' '; }
echo "$TOP: setup $(w setup_rpt/final.summary) hold $(w "hold_rpt/final_hold.summary") cells $(grep "Subtracting Physical Cells): " summary.rpt | head -1 | grep -oE "[0-9.]+ um" | cut -d" " -f1) chip $(grep 'area of Chip' summary.rpt | grep -oE '[0-9.]+ ' | head -1 | tr -d " ") power_mW $(grep 'Total Power:' power.rpt | awk '{print $3}') | $(grep -hE 'violations were|problems or|No Violations|[1-9][0-9]* (Viols|Problem)' geometry.rpt connect.rpt antenna.rpt | tr -s ' \n' ' ')"
