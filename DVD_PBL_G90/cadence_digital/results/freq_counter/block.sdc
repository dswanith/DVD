create_clock -name fdiv -period 6.667 [get_ports fdiv]
create_clock -name ref -period 25 [get_ports ref_clk]
set_clock_groups -asynchronous -group fdiv -group ref
set_clock_uncertainty 0.1 [all_clocks]
set_input_delay  5.0 -clock ref [remove_from_collection [all_inputs] [get_ports {ref_clk fdiv}]]
set_output_delay 5.0 -clock ref [all_outputs]
set_input_transition 0.1 [all_inputs]
set_load 0.02 [all_outputs]
