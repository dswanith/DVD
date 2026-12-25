create_clock -name clk -period 13.333 [get_ports clk]
set_input_delay  [expr {0.2*13.333}] -clock clk [lsearch -inline -all -not -exact [all_inputs] [get_ports clk]]
set_output_delay [expr {0.2*13.333}] -clock clk [all_outputs]
