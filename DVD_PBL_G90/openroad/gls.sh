#!/bin/bash
# Re-run the testbenches on the placed-and-routed netlists (functional, flip-flops given 0.1 ns delay).
# Run in WSL. Cell models are generated from the same Liberty file used for synthesis.
cd "$(dirname "$0")/.."
SRC=$PWD
export PATH=/opt/eda/oss-cad-suite/bin:$PATH
W=/opt/eda/pbl/gls; rm -rf $W; mkdir -p $W; cd $W
LIB=/opt/eda/ORFS/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
yosys -q -p "read_liberty -ignore_miss_func $LIB; write_verilog -noattr cells_raw.v" || exit 1
python3 "$SRC/openroad/gls_prep.py" "$SRC" "$W" || exit 1
run() {  # name  testbench  netlists...
  local n=$1 tb=$2; shift 2
  iverilog -g2012 -s ${tb%%:*} -o $n.vvp cells.v ${tb#*:} "$@" 2>&1 | head -8
  echo "== $n"; vvp -n $n.vvp | grep RESULT | tee "$SRC/logs/gls_$n.log"
}
# iverilog cannot take paths with spaces: work on local copies
for d in idac_ctrl tdc_readout handover_fsm dig_top; do cp "$SRC/openroad/results/$d/6_final.v" $d.v; done
cp "$SRC/rtl/idac_err_dec.v" .
run idac   tb_idac:tb_idac.v     idac_ctrl.v idac_err_dec.v
run blocks tb_blocks:tb_blocks.v tdc_readout.v handover_fsm.v
for c in TT SS FF; do run system_$c tb_system:tb_system_$c.v dig_top.v; done
