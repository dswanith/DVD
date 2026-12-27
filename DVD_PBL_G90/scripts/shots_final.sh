#!/bin/bash
# Virtuoso captures of the final DAC layouts (runs on the VM)
cd /home/buet/dvd_pbl_g90
for c in idac_unit_n idac_unit_p idac_drv_n idac_drv_p idac_pd idac_bias idac_top; do
  cat > l_$c.il <<IL
w = geOpen(?lib "DVD_PBL_FINAL" ?cell "$c" ?view "layout" ?mode "r")
hiResizeWindow(w list(10:40 1270:720))
bb = w~>cellView~>bBox
m = 0.06 * (xCoord(cadr(bb)) - xCoord(car(bb)))
hiZoomIn(w list(xCoord(car(bb))-m:yCoord(car(bb))-m xCoord(cadr(bb))+m:yCoord(cadr(bb))+m))
hiRedraw()
IL
  [ $c = idac_top ] && cat >> l_$c.il <<IL
hiExportImage(?window w ?fileName "/home/buet/dvd_pbl_g90/lay_idac_top_wide.png" ?fileType "png" ?exportRegion 'entireDesign ?scaleFactor 3.0)
hiZoomIn(w list(95:-2 175:58))
hiExportImage(?window w ?fileName "/home/buet/dvd_pbl_g90/lay_idac_top_zoom.png" ?fileType "png" ?scaleFactor 2.0)
hiZoomIn(w list(xCoord(car(bb))-m:yCoord(car(bb))-m xCoord(cadr(bb))+m:yCoord(cadr(bb))+m))
IL
  echo 'printf("SHOT%s\n" "READY")' >> l_$c.il
  bash shot.sh lay_$c "$c layout" /home/buet/dvd_pbl_g90/l_$c.il >/dev/null 2>&1
  rm -f l_$c.il dvdshot_lay_$c.log* dvdshot_lay_$c.out
done
tar cf - lay_*.png; rm -f lay_*.png
