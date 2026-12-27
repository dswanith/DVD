# RTL Compiler: idac_ctrl, slow corner (1.08 V, 125 C), gsclib045. Environment: PER = clock period in ns
set per $env(PER)
set LIBS /home/buet/cadence/EDI/share/FoundationFlows/EXAMPLES/EDI/DESIGN/GPDK/LIBS/GPDK045
set_attribute lib_search_path $LIBS/timing /
set_attribute library {slow.lib} /
set_attribute lef_library $LIBS/gsclib045.lef /
set_attribute hdl_error_on_latch true /
set_attribute use_scan_seqs_for_non_dft false /
read_hdl -v2001 {idac_err_dec.v idac_ctrl.v}
elaborate idac_ctrl
check_design -unresolved
read_sdc idac_tight.sdc
synthesize -to_mapped -effort high
synthesize -incremental
report timing > syn_timing.rpt
report area   > syn_area.rpt
report gates  > syn_gates.rpt
report timing -lint > syn_lint.rpt
write_hdl > idac_syn.v
write_sdc > idac_syn.sdc
puts "SYNTH DONE"
exit
