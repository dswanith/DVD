# Layout pictures from Encounter (needs the VM display)
restoreDesign idac_final.enc.dat idac_ctrl
win
setDrawView place
fit
redraw
dumpToGIF place.gif
setDrawView fplan
fit
dumpToGIF fplan.gif
puts "SHOTS DONE"
exit
