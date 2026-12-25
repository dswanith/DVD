#!/bin/bash
# Run rtl/tb_idac_guard.v on the RTL and on the post-route netlist of idac_ctrl (WSL, root).
SRC="$(cd "$(dirname "$0")/.." && pwd)"
export PATH=/opt/eda/oss-cad-suite/bin:$PATH
W=/opt/eda/pbl/guard; rm -rf $W; mkdir -p $W; cd $W
LIB=/opt/eda/ORFS/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
yosys -q -p "read_liberty -ignore_miss_func $LIB; write_verilog -noattr cells_raw.v" || exit 1
python3 - <<'PY'
import re
c = open('cells_raw.v').read()
c = re.sub(r'^(\s+[^\n=]*[^\n=<!>]) <= ([^\n]*;)$', r'\1 <= #0.1 \2', c, flags=re.M)   # unit delay on flip-flops
have = set(re.findall(r'^module (\S+?)\s*\(', c, re.M))
used = set(re.findall(r'^\s*(sky130_\w+)\s', open('/dev/stdin').read() if False else open('net.v').read(), re.M)) if False else set()
open('cells.v', 'w').write('`timescale 1ns/1ps\n' + c)
PY
cp "$SRC/openroad/results/idac_ctrl/6_final.v" net.v
# physical-only cells (fill, tap, decap) need empty models
for c in $(grep -oE "sky130_fd_sc_hd__(fill|tapvpwrvgnd|decap|diode)_[0-9]+" net.v | sort -u); do
  grep -q "^module $c" cells.v || echo "module $c(); endmodule" >> cells.v
done
cp "$SRC/rtl/tb_idac_guard.v" "$SRC/rtl/idac_ctrl.v" "$SRC/rtl/idac_err_dec.v" .
{
for mode in 0 1; do
  iverilog -g2012 -P tb_idac_guard.MODE_A=$mode -s tb_idac_guard -o rtl$mode.vvp tb_idac_guard.v idac_ctrl.v idac_err_dec.v && \
    { echo "== RTL, MODE_A=$mode"; vvp -n rtl$mode.vvp | grep -E "RESULT|FAIL" | head -12; }
  iverilog -g2012 -P tb_idac_guard.MODE_A=$mode -s tb_idac_guard -o gate$mode.vvp tb_idac_guard.v cells.v net.v && \
    { echo "== post-route netlist, MODE_A=$mode"; vvp -n gate$mode.vvp | grep -E "RESULT|FAIL" | head -12; }
done
# the same test on a private copy with a one-line change: force only acts while the bias is really on
sed 's/wire frc_act = frc_s \& bias_rdy;/wire frc_act = frc_s \& bias_rdy \& idac_en;/' idac_ctrl.v > idac_ctrl_fix.v
grep -q "bias_rdy & idac_en" idac_ctrl_fix.v || echo "patch did not apply"
for mode in 0 1; do
  iverilog -g2012 -P tb_idac_guard.MODE_A=$mode -s tb_idac_guard -o fix$mode.vvp tb_idac_guard.v idac_ctrl_fix.v idac_err_dec.v &&     { echo "== RTL with the one-line fix, MODE_A=$mode"; vvp -n fix$mode.vvp | grep -E "RESULT|FAIL" | head -12; }
done
} 2>&1 | tee "$SRC/logs/idac_guard.log"
