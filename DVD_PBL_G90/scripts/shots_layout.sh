#!/bin/bash
# real Virtuoso captures of the layouts (runs on the VM)
cd /home/buet/dvd_pbl_g90
for c in inv tapinv stage tspc2 saff unit_n unit_p drv_n drv_p div32; do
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
ls -la lay_*.png
