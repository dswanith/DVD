#!/bin/bash
# real ViVA captures for the diagram blocks, and Virtuoso captures of the two new layouts (runs on the VM)
source ~/.bashrc >/dev/null 2>&1
mkdir -p /home/buet/dvd_pbl_g90/wave && cd /home/buet/dvd_pbl_g90/wave
plot() {  # shot-name netlist analysis "signals" [xlimit]
  spectre /dev/shm/dvd_pbl_g90/wavesrc/$2.scs -raw /dev/shm/dvd_pbl_g90/wavesrc/$2.raw =log /dev/shm/dvd_pbl_g90/wavesrc/$2.log >/dev/null 2>&1 || { echo "$2 simulation failed"; return; }
  {
    echo "openResults(\"/dev/shm/dvd_pbl_g90/wavesrc/$2.raw\")"
    echo "selectResult('$3)"
    args=""
    for s in $4; do args="$args getData(\"$s\")"; done
    echo "plot($args)"
    echo "awvSetDisplayMode(awvGetCurrentWindow() \"strip\")"
    if [ -n "$5" ]; then echo "xLimit($5)"; fi
    echo 'printf("SHOT%s\n" "READY")'
  } > $2.il
  bash ../shot.sh $1 "visualization" /home/buet/dvd_pbl_g90/wave/$2.il 2>/dev/null
  rm -rf /dev/shm/dvd_pbl_g90/wavesrc/$2.raw $2.il
}
plot wave_ref_buf diag_ref_TT_5 tran "sin ck" "list(400n 500n)"
plot wave_div4 diag_div4_TT tran "ck c2 upd" "list(100n 260n)"
plot wave_pg diag_pg_final tran "ck pul" "list(10n 18n)"
plot wave_sspd diag_sspd tran "sip12 sin12 sqp12 com0 com12" "list(0 48n)"
plot wave_loopfilter_1k9 diag_lf_TT tran "vctrl"
plot wave_sidac diag_sidac_TT dc "a vctrl"
plot wave_vco2 vco2_TT_8_60_12 tran "ckp X1.p1" "list(30n 33n)"
cd /home/buet/dvd_pbl_g90
for c in vic s_idac; do
  cat > l_$c.il <<IL
w = geOpen(?lib "SRO_TDC_FLL_G90" ?cell "$c" ?view "layout" ?mode "r")
hiResizeWindow(w list(10:40 1270:720))
bb = w~>cellView~>bBox
m = 0.18 * (yCoord(cadr(bb)) - yCoord(car(bb)))
hiZoomIn(w list(xCoord(car(bb))-m:yCoord(car(bb))-m xCoord(cadr(bb))+m:yCoord(cadr(bb))+m))
hiRedraw()
printf("SHOT%s\n" "READY")
IL
  bash shot.sh lay_$c "$c layout" /home/buet/dvd_pbl_g90/l_$c.il 2>/dev/null
  rm -f l_$c.il dvdshot_lay_$c.log* dvdshot_lay_$c.out
done
ls wave_*.png lay_*.png wave/wave_*.png 2>/dev/null
