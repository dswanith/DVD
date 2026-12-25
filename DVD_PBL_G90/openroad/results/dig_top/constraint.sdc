create_clock -name fdiv     -period 13.333 [get_ports fdiv]
create_clock -name ref_clk  -period 25     [get_ports ref_clk]
create_clock -name strobe_d -period 53.333 [get_ports strobe_d]
set_clock_groups -asynchronous -group {fdiv} -group {ref_clk} -group {strobe_d}
