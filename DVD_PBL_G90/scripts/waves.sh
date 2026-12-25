#!/bin/bash
# simulate five testbenches in PSF and capture the waveforms in ViVA
source ~/.bashrc >/dev/null 2>&1
cd /home/buet/dvd_pbl_g90/wave
plot() {  # name analysis "signals"
  spectre $1.scs -raw $1.raw =log $1.log >/dev/null 2>&1 || { echo "$1 simulation failed"; return; }
  {
    echo "openResults(\"/home/buet/dvd_pbl_g90/wave/$1.raw\")"
    echo "selectResult('$2)"
    args=""
    for s in $3; do args="$args getData(\"$s\")"; done
    echo "plot($args)"
    if [ -n "$4" ]; then echo "awvSetDisplayMode(awvGetCurrentWindow() \"strip\")"; echo "xLimit($4)"; fi
    true
    echo 'printf("SHOTREADY
")'
  } > $1.il
  bash ../shot.sh wave_$1 "visualization" /home/buet/dvd_pbl_g90/wave/$1.il 2>/dev/null
  rm -rf $1.raw
}
plot osc tran "ckp p2 p4" "list(2n 5n)"
plot div32 tran "c2 c4 fdiv" "list(0 40n)"
plot saff tran "ck d q" "list(0 20n)"
plot loopfilter tran "vctrl"
plot idac dc "VOUT:p"
