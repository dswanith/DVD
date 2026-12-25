#!/bin/bash
# RTL -> GDS of the three Verilog blocks with OpenROAD-flow-scripts (sky130hd). Run inside WSL as root.
set -o pipefail
SRC="$(cd "$(dirname "$0")/.." && pwd)"
W=/opt/eda/pbl
mkdir -p $W/src && for f in freq_counter coarse_sar idac_ctrl idac_err_dec tdc_readout handover_fsm fll_ctrl tdc_cal tdc_slot dig_top; do tr -d '\r' < "$SRC/rtl/$f.v" | sed -E 's/\bsigned +\[/[/g' > $W/src/$f.v; done   # this OpenROAD cannot read "signed" nets
export PATH=$PATH:/opt/eda/oss-cad-suite/bin
export QT_QPA_PLATFORM=offscreen
export YOSYS_EXE=/opt/eda/oss-cad-suite/bin/yosys OPENROAD_EXE=/usr/bin/openroad
STA=$(command -v sta); [ -n "$STA" ] && export OPENSTA_EXE=$STA
cfg() {  # name period_ns clock_port files...
  local d=$1 per=$2 clk=$3; shift 3
  mkdir -p $W/$d
  cat > $W/$d/constraint.sdc <<SDC
create_clock -name $clk -period $per [get_ports $clk]
set_input_delay  [expr {0.2*$per}] -clock $clk [remove_from_collection [all_inputs] [get_ports $clk]]
set_output_delay [expr {0.2*$per}] -clock $clk [all_outputs]
SDC
  sed -i 's/\[remove_from_collection \[all_inputs\] \[get_ports [a-z_]*\]\]/[lsearch -inline -all -not -exact [all_inputs] [get_ports '$clk']]/' $W/$d/constraint.sdc
  cat > $W/$d/config.mk <<MK
export DESIGN_NAME = $d
export PLATFORM    = sky130hd
export VERILOG_FILES = $(for f in "$@"; do printf '%s ' $W/src/$f.v; done)
export SDC_FILE    = $W/$d/constraint.sdc
export DIE_AREA    = 0 0 120 120
export CORE_AREA   = 5 5 115 115
export PLACE_DENSITY = 0.6
MK
}
cfg idac_ctrl    13.333 clk     idac_ctrl idac_err_dec
cfg freq_counter 13.333 fdiv    freq_counter
cfg coarse_sar   25     ref_clk coarse_sar
cfg tdc_readout  13.333 clk     tdc_readout
cfg handover_fsm 25    ref_clk handover_fsm
cfg fll_ctrl     13.333 clk     fll_ctrl
cfg tdc_cal      25    ref_clk tdc_cal
cfg tdc_slot     13.333 fdiv    tdc_slot
cfg dig_top      13.333 fdiv    dig_top tdc_slot tdc_cal tdc_readout fll_ctrl idac_ctrl idac_err_dec handover_fsm
cat > $W/freq_counter/constraint.sdc <<SDC
create_clock -name fdiv    -period 13.333 [get_ports fdiv]
create_clock -name ref_clk -period 25     [get_ports ref_clk]
set_clock_groups -asynchronous -group {fdiv} -group {ref_clk}
SDC
sed -i "s/^export DIE_AREA .*/export DIE_AREA    = 0 0 160 160/; s/^export CORE_AREA .*/export CORE_AREA   = 10 10 150 150/" $W/freq_counter/config.mk
# the complete digital part has three unrelated clocks and needs a bigger die
cat > $W/dig_top/constraint.sdc <<SDC
create_clock -name fdiv     -period 13.333 [get_ports fdiv]
create_clock -name ref_clk  -period 25     [get_ports ref_clk]
create_clock -name strobe_d -period 53.333 [get_ports strobe_d]
set_clock_groups -asynchronous -group {fdiv} -group {ref_clk} -group {strobe_d}
SDC
sed -i 's/^export DIE_AREA .*/export DIE_AREA    = 0 0 300 300/; s/^export CORE_AREA .*/export CORE_AREA   = 10 10 290 290/' $W/dig_top/config.mk
sed -i "s/^export DIE_AREA .*/export DIE_AREA    = 0 0 220 220/; s/^export CORE_AREA .*/export CORE_AREA   = 10 10 210 210/" $W/tdc_cal/config.mk
cd /opt/eda/ORFS/flow
for d in ${@:-idac_ctrl tdc_readout handover_fsm fll_ctrl tdc_cal tdc_slot dig_top}; do
  rm -rf results/sky130hd/$d logs/sky130hd/$d reports/sky130hd/$d objects/sky130hd/$d
  echo "=== $d"
  make DESIGN_CONFIG=$W/$d/config.mk > $W/$d/make.log 2>&1 && echo "$d: RTL to GDS complete" || { [ -f results/sky130hd/$d/base/6_final.def ] && echo "$d: synthesis and place-and-route complete; GDS merge failed" || { echo "$d FLOW FAILED"; tail -5 $W/$d/make.log; continue; }; }
  out="$SRC/openroad/results/$d"; mkdir -p "$out"
  cp results/sky130hd/$d/base/6_final.{gds,def,v,sdc} "$out/" 2>/dev/null
  cp reports/sky130hd/$d/base/{6_finish.rpt,synth_stat.txt,5_route_drc.rpt} "$out/" 2>/dev/null
  cp reports/sky130hd/$d/base/*.webp reports/sky130hd/$d/base/*.png "$out/" 2>/dev/null
  cp logs/sky130hd/$d/base/{5_2_route.log,6_report.log} "$out/" 2>/dev/null
  cp $W/$d/config.mk $W/$d/constraint.sdc "$out/"
  ls "$out" | tr '\n' ' '; echo
done
