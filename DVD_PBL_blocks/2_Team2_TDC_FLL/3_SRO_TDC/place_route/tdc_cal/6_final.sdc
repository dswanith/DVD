###############################################################################
# Created by write_sdc
###############################################################################
current_design tdc_cal
###############################################################################
# Timing Constraints
###############################################################################
create_clock -name ref_clk -period 25.0000 [get_ports {ref_clk}]
set_propagated_clock [get_clocks {ref_clk}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {rst_n}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {start}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {states[0]}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {states[10]}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {states[11]}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {states[12]}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {states[13]}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {states[14]}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {states[15]}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {states[1]}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {states[2]}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {states[3]}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {states[4]}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {states[5]}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {states[6]}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {states[7]}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {states[8]}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {states[9]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {busy}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {done}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {fcw_eff[0]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {fcw_eff[1]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {fcw_eff[2]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {fcw_eff[3]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {fcw_eff[4]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {fcw_eff[5]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {fcw_eff[6]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {fcw_eff[7]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {fcw_eff[8]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {fcw_eff[9]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {force_in}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {trim_d[0]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {trim_d[1]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {trim_d[2]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {trim_d[3]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {trim_d[4]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {trim_l[0]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {trim_l[1]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {trim_l[2]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {trim_l[3]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {trim_l[4]}]
###############################################################################
# Environment
###############################################################################
###############################################################################
# Design Rules
###############################################################################
