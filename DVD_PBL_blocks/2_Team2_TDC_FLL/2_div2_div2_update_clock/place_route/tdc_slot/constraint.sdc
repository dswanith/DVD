create_clock -name fdiv -period 13.333 [get_ports fdiv]
set_input_delay  [expr {0.2*13.333}] -clock fdiv [lsearch -inline -all -not -exact [all_inputs] [get_ports fdiv]]
set_output_delay [expr {0.2*13.333}] -clock fdiv [all_outputs]
