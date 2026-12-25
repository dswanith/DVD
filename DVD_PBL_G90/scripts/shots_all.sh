#!/bin/bash
cd /home/buet/dvd_pbl_g90
for c in stage inv tapinv sro_v tspc2 div32 unit_n unit_p drv_n drv_p idac_core ring7 saff loop_filter sspd; do
  cat > s_$c.il <<IL
w = geOpen(?lib "SRO_TDC_FLL_G90" ?cell "$c" ?view "schematic" ?mode "r")
hiResizeWindow(w list(10:40 1270:720))
schZoomFit(1.0 0.95)
hiRedraw()
printf("SHOT%s\n" "READY")
IL
  bash shot.sh sch_$c "$c schematic" /home/buet/dvd_pbl_g90/s_$c.il 2>/dev/null
  rm -f s_$c.il dvdshot_sch_$c.log* dvdshot_sch_$c.out
done
