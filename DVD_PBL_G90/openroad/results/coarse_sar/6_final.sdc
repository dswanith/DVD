###############################################################################
# Created by write_sdc
###############################################################################
current_design coarse_sar
###############################################################################
# Timing Constraints
###############################################################################
create_clock -name ref_clk -period 25.0000 [get_ports {ref_clk}]
set_propagated_clock [get_clocks {ref_clk}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {cnt_done}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {count[0]}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {count[10]}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {count[11]}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {count[1]}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {count[2]}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {count[3]}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {count[4]}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {count[5]}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {count[6]}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {count[7]}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {count[8]}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {count[9]}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {rst_n}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {start}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {band[0]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {band[1]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {band[2]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {band[3]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {band[4]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {busy}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {cnt_start}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {done}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {ok}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {wsel[0]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {wsel[1]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {wsel[2]}]
###############################################################################
# Environment
###############################################################################
###############################################################################
# Design Rules
###############################################################################
