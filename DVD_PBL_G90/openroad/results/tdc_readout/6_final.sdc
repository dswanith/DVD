###############################################################################
# Created by write_sdc
###############################################################################
current_design tdc_readout
###############################################################################
# Timing Constraints
###############################################################################
create_clock -name clk -period 13.3330 [get_ports {clk}]
set_propagated_clock [get_clocks {clk}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {cnt_a[0]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {cnt_a[1]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {cnt_a[2]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {cnt_a[3]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {cnt_a[4]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {cnt_a[5]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {cnt_a[6]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {cnt_a[7]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {cnt_a[8]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {cnt_a[9]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {cnt_b[0]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {cnt_b[1]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {cnt_b[2]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {cnt_b[3]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {cnt_b[4]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {cnt_b[5]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {cnt_b[6]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {cnt_b[7]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {cnt_b[8]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {cnt_b[9]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {hold}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {q[0]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {q[1]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {q[2]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {q[3]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {q[4]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {q[5]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {q[6]}]
set_input_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {rst_n}]
set_output_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {code[0]}]
set_output_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {code[1]}]
set_output_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {code[2]}]
set_output_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {code[3]}]
set_output_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {code[4]}]
set_output_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {code[5]}]
set_output_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {code[6]}]
set_output_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {code[7]}]
set_output_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {code[8]}]
set_output_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {code[9]}]
set_output_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {code_vld}]
set_output_delay 2.6666 -clock [get_clocks {clk}] -add_delay [get_ports {ovf}]
###############################################################################
# Environment
###############################################################################
###############################################################################
# Design Rules
###############################################################################
