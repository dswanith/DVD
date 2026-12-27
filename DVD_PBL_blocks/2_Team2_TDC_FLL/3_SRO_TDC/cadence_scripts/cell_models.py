"""Functional models of the gsclib045 cells for the routed-netlist simulation.
Input: cells_raw.v, written by yosys from typical.lib (read_liberty; write_verilog). Adds a 20 ps delay on flip-flop outputs."""
import re, sys
c = open(sys.argv[1]).read()
c, n = re.subn(r'^(\s+[^\n=]*[^\n=<!>]) <= ([^\n]*;)$', r'\1 <= #0.02 \2', c, flags=re.M)
have = set(re.findall(r'^module (\S+?)\s*\(', c, re.M))
for m in ['FILL%d' % 2 ** k for k in range(7)] + ['ANTENNA']:
    if m not in have: c += 'module %s (); endmodule\n' % m if m != 'ANTENNA' else 'module ANTENNA (A); input A; endmodule\n'
open(sys.argv[2], 'w').write('`timescale 1ns/1ps\n' + c); print(n, 'delayed assignments,', len(have), 'cells')
