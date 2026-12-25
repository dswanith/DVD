###############################################################################
# Created by write_sdc
###############################################################################
current_design fll_ctrl
###############################################################################
# Timing Constraints
###############################################################################
create_clock -name clk -period 13.3330 [get_ports {clk}]
set_propagated_clock [get_clocks {clk}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {bias_rdy}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {code[0]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {code[1]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {code[2]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {code[3]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {code[4]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {code[5]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {code[6]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {code[7]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {code[8]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {code[9]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {code_vld}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {fcw[0]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {fcw[1]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {fcw[2]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {fcw[3]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {fcw[4]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {fcw[5]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {fcw[6]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {fcw[7]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {fcw[8]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {fcw[9]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {fine_only_a}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {rst_n}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {run_a}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {st_dz}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {st_stuck}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {st_upd}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {st_vld}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {upd}]
set_output_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {coarse[0]}]
set_output_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {coarse[1]}]
set_output_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {coarse[2]}]
set_output_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {coarse[3]}]
set_output_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {coarse[4]}]
set_output_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {fail}]
set_output_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {fine_en}]
set_output_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {locked}]
set_output_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {vpreset}]
###############################################################################
# Environment
###############################################################################
###############################################################################
# Design Rules
###############################################################################
