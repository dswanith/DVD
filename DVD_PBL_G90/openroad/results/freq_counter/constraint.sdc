create_clock -name fdiv    -period 13.333 [get_ports fdiv]
create_clock -name ref_clk -period 25     [get_ports ref_clk]
set_clock_groups -asynchronous -group {fdiv} -group {ref_clk}
