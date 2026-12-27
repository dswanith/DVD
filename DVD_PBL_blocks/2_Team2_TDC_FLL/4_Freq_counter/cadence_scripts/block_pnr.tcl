# Any block (environment: TOP, SIZE = core width and height in um, empty for automatic). Encounter: floorplan, power, placement, clock tree, routing, checks
set LIBS /home/buet/cadence/EDI/share/FoundationFlows/EXAMPLES/EDI/DESIGN/GPDK/LIBS/GPDK045
set init_verilog syn.v
set init_top_cell $env(TOP)
set init_lef_file $LIBS/gsclib045.lef
set init_mmmc_file block_mmmc.tcl
set init_pwr_net VDD
set init_gnd_net VSS
init_design
setDesignMode -process 45
setExtractRCMode -engine preRoute
globalNetConnect VDD -type pgpin -pin VDD -all
globalNetConnect VSS -type pgpin -pin VSS -all
globalNetConnect VDD -type tiehi
globalNetConnect VSS -type tielo
if {$env(SIZE) != ""} { floorPlan -site CoreSite -s $env(SIZE) $env(SIZE) 6 6 6 6 } else { floorPlan -site CoreSite -r 1.0 0.60 6 6 6 6 }
addRing -nets {VDD VSS} -type core_rings -layer {top Metal5 bottom Metal5 left Metal6 right Metal6} -width 1.2 -spacing 0.8 -offset 1.0
addStripe -nets {VDD VSS} -layer Metal6 -direction vertical -width 0.8 -spacing 0.8 -set_to_set_distance 20 -start_from left -xleft_offset 8
sroute -connect corePin -nets {VDD VSS}
setPinAssignMode -pinEditInBatch true
setPlaceMode -fp false -placeIOPins true
placeDesign -inPlaceOpt
setTieHiLoMode -cell {TIEHI TIELO}
addTieHiLo
optDesign -preCTS
createClockTreeSpec -bufferList {CLKBUFX2 CLKBUFX3 CLKBUFX4 CLKBUFX6 CLKBUFX8 CLKINVX2 CLKINVX4} -file cts.spec
clockDesign -specFile cts.spec -outDir cts_rpt
set_interactive_constraint_modes func
set_propagated_clock [all_clocks]
optDesign -postCTS
optDesign -postCTS -hold
setNanoRouteMode -routeWithTimingDriven true
routeDesign
setExtractRCMode -engine postRoute -effortLevel $env(EFFORT) -coupled true
setAnalysisMode -analysisType onChipVariation -cppr both
setOptMode -holdTargetSlack 0.02 -setupTargetSlack 0.05
optDesign -postRoute
optDesign -postRoute -hold
optDesign -postRoute
optDesign -postRoute -hold
addFiller -cell {FILL64 FILL32 FILL16 FILL8 FILL4 FILL2 FILL1} -prefix FILL
ecoRoute
timeDesign -postRoute -outDir setup_rpt -prefix final
timeDesign -postRoute -hold -outDir hold_rpt -prefix final
report_timing -late -max_paths 3 > final_setup.rpt
report_timing -early -max_paths 3 > final_hold.rpt
verifyGeometry -report geometry.rpt
verifyConnectivity -type all -report connect.rpt
verifyProcessAntenna -reportfile antenna.rpt
report_power -outfile power.rpt
summaryReport -noHtml -outfile summary.rpt
saveNetlist final.v
defOut -floorplan -netlist -routing final.def
write_sdf -view v_slow slow.sdf
saveDesign final.enc
puts "PNR DONE"
exit
