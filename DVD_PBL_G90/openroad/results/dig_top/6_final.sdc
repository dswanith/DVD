###############################################################################
# Created by write_sdc
###############################################################################
current_design dig_top
###############################################################################
# Timing Constraints
###############################################################################
create_clock -name fdiv -period 13.3330 [get_ports {fdiv}]
set_propagated_clock [get_clocks {fdiv}]
create_clock -name ref_clk -period 25.0000 [get_ports {ref_clk}]
set_propagated_clock [get_clocks {ref_clk}]
create_clock -name strobe_d -period 53.3330 [get_ports {strobe_d}]
set_propagated_clock [get_clocks {strobe_d}]
set_clock_groups -name group1 -asynchronous \
 -group [get_clocks {fdiv}]\
 -group [get_clocks {ref_clk}]\
 -group [get_clocks {strobe_d}]
###############################################################################
# Environment
###############################################################################
###############################################################################
# Design Rules
###############################################################################
