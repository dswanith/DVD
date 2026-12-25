create_clock -name ref_clk -period 25 [get_ports ref_clk]
set_input_delay  [expr {0.2*25}] -clock ref_clk [lsearch -inline -all -not -exact [all_inputs] [get_ports ref_clk]]
set_output_delay [expr {0.2*25}] -clock ref_clk [all_outputs]
