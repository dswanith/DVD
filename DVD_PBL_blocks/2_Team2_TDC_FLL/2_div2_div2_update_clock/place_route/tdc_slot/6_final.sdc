###############################################################################
# Created by write_sdc
###############################################################################
current_design tdc_slot
###############################################################################
# Timing Constraints
###############################################################################
create_clock -name fdiv -period 13.3330 [get_ports {fdiv}]
set_propagated_clock [get_clocks {fdiv}]
set_input_delay 2.6666 -clock [get_clocks {fdiv}] -add_delay [get_ports {rst_n}]
set_output_delay 2.6666 -clock [get_clocks {fdiv}] -add_delay [get_ports {in_win}]
set_output_delay 2.6666 -clock [get_clocks {fdiv}] -add_delay [get_ports {slot3}]
set_output_delay 2.6666 -clock [get_clocks {fdiv}] -add_delay [get_ports {slot[0]}]
set_output_delay 2.6666 -clock [get_clocks {fdiv}] -add_delay [get_ports {slot[1]}]
set_output_delay 2.6666 -clock [get_clocks {fdiv}] -add_delay [get_ports {strobe}]
set_output_delay 2.6666 -clock [get_clocks {fdiv}] -add_delay [get_ports {upd}]
###############################################################################
# Environment
###############################################################################
###############################################################################
# Design Rules
###############################################################################
