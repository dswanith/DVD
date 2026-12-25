###############################################################################
# Created by write_sdc
###############################################################################
current_design handover_fsm
###############################################################################
# Timing Constraints
###############################################################################
create_clock -name ref_clk -period 25.0000 [get_ports {ref_clk}]
set_propagated_clock [get_clocks {ref_clk}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {cal_done}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {com_qsspd}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {enable}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {fail_a}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {fdiv_tgl_a}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {idle_a}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {locked_a}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {rst_n}]
set_input_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {ul_tdc_a}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {bias_on}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {cal_start}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {error}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {fine_only}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {fll_en}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {fll_run}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {n_handover[0]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {n_handover[1]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {n_handover[2]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {n_handover[3]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {n_handover[4]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {n_handover[5]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {n_handover[6]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {n_handover[7]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {n_relock[0]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {n_relock[1]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {n_relock[2]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {n_relock[3]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {n_relock[4]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {n_relock[5]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {n_relock[6]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {n_relock[7]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {r1_byp}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {ssl_en}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {state[0]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {state[1]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {state[2]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {state[3]}]
set_output_delay 5.0000 -clock [get_clocks {ref_clk}] -add_delay [get_ports {track}]
###############################################################################
# Environment
###############################################################################
###############################################################################
# Design Rules
###############################################################################
