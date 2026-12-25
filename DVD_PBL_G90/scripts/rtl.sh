#!/bin/bash
# usage (on Windows): bash rtl.sh [KVCO]   -- runs the RTL testbench in Incisive (irun) on the VM
cd "$(dirname "$0")/.."
SSH="ssh -o BatchMode=yes -o LogLevel=ERROR buet@cadvm"
$SSH 'mkdir -p dvd_pbl_g90/rtl'
scp -O -q -o BatchMode=yes rtl/*.v buet@cadvm:dvd_pbl_g90/rtl/
$SSH "source ~/.bashrc >/dev/null 2>&1; cd dvd_pbl_g90/rtl && irun -timescale 1ns/1ps ${1:+-defparam tb_idac.KVCO=$1} tb_idac.v idac_ctrl.v idac_err_dec.v 2>&1; rm -rf INCA_libs" | tee logs/rtl_irun.log
