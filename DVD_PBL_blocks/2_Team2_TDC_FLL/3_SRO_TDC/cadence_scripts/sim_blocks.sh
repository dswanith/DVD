#!/bin/bash
# Cadence Incisive: block tests and system tests, Verilog against the routed netlists (on the VM)
source ~/.bashrc >/dev/null 2>&1; export TMPDIR=/dev/shm/dvd_pbl_g90/tmp; cd /dev/shm/dvd_pbl_g90/dig; rm -rf simb; mkdir simb; cd simb
S=$PWD/../src; D=$PWD/..; M=$S/gsclib045_models.v
one() { n=$1; top=$2; shift 2; mkdir $n; cd $n; irun -sv -timescale 1ns/1ps -nclibdirname lib -top $top "$@" -l irun.log </dev/null >/dev/null 2>&1; { echo "== $n"; grep -E "RESULT|\*E" irun.log | head -30; } > out; cd ..; }
export -f one; ALL="tdc_slot tdc_cal tdc_readout fll_ctrl handover_fsm"
rtl() { for b in "$@"; do echo -n "$S/$b.v "; done; }; net() { echo -n "$M "; for b in "$@"; do echo -n "$D/$b/final.v "; done; }
{ echo "one rtl_slot tb_slot $S/tb_slot.v $(rtl tdc_slot)"; echo "one net_slot tb_slot $S/tb_slot.v $(net tdc_slot)"
  echo "one rtl_blocks tb_blocks $S/tb_blocks.v $(rtl tdc_readout handover_fsm)"; echo "one net_blocks tb_blocks $S/tb_blocks.v $(net tdc_readout handover_fsm)"
  echo "one rtl_coarse tb_coarse $S/tb_coarse.v $(rtl freq_counter coarse_sar)"; echo "one net_coarse tb_coarse $S/tb_coarse.v $(net freq_counter coarse_sar)"
  for c in TT SS FF; do echo "one rtl_system_$c tb_system $S/tb_system_$c.v $S/dig_top.v $(rtl $ALL idac_ctrl idac_err_dec)"
    echo "one net_system_$c tb_system $S/tb_system_$c.v $S/dig_top_net.v $(net $ALL) $D/m150/idac_final.v"; done; } | xargs -P 4 -I X bash -c X
cat */out
