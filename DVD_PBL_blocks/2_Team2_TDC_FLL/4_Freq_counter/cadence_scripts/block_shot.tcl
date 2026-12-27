# Layout picture of one routed block (environment: TOP; needs the VM display)
restoreDesign final.enc.dat $env(TOP)
win
setDrawView place
fit
redraw
dumpToGIF place.gif
puts "SHOT DONE"
exit
