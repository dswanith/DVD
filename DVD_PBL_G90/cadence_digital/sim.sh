#!/bin/bash
# Cadence Incisive: the two testbenches on the Verilog and on the routed netlists (runs on the VM)
source ~/.bashrc >/dev/null 2>&1; cd /dev/shm/dvd_pbl_g90/dig; rm -rf sim; mkdir sim; cd sim
S=../src
one() {  # name top mode files...
  local n=$1 top=$2 m=$3; shift 3; mkdir $n; cd $n
  irun -64bit -sv -timescale 1ns/1ps -nclibdirname lib -top $top ${m:+-defparam $top.MODE_A=$m} "$@" -l irun.log </dev/null >/dev/null 2>&1 ||
  irun -sv -timescale 1ns/1ps -nclibdirname lib -top $top ${m:+-defparam $top.MODE_A=$m} "$@" -l irun.log </dev/null >/dev/null 2>&1
  { echo "== $n"; grep -E "RESULT|FAIL|\*E" irun.log | head -16; } > out; cd ..
}
R="../$S/idac_ctrl.v ../$S/idac_err_dec.v"
{ one rtl_guard_pulsed tb_idac_guard 0 ../$S/tb_idac_guard.v $R; one rtl_guard_always tb_idac_guard 1 ../$S/tb_idac_guard.v $R; one rtl_loop tb_idac "" ../$S/tb_idac.v $R; } &
for d in m75 m150; do { G="../$S/gsclib045_models.v ../../$d/idac_final.v"
  one ${d}_guard_pulsed tb_idac_guard 0 ../$S/tb_idac_guard.v $G; one ${d}_guard_always tb_idac_guard 1 ../$S/tb_idac_guard.v $G; one ${d}_loop tb_idac "" ../$S/tb_idac.v ../$S/dec_wrap.v $G; } & done; wait
irun -version; cat */out
