#!/bin/bash
# usage (WSL): dsim.sh top log file.v...   -- iverilog run of files from rtl/
cd "$(dirname "$0")/../rtl"; export PATH=/opt/eda/oss-cad-suite/bin:$PATH
top=$1; log=$2; shift 2; W=/tmp/dsim; mkdir -p $W; for f in "$@"; do tr -d '\r' < $f > $W/$f; done
(cd $W && iverilog -g2012 -s $top -o $top.vvp "$@" && vvp -n $top.vvp) | grep RESULT | tee ../logs/$log
