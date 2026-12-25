"""Prepare cell models and testbench copies for gate-level simulation (called by gls.sh)."""
import glob, re, sys

src, w = sys.argv[1], sys.argv[2]
cells = open(w + '/cells_raw.v').read()
# unit delay on every sequential assignment, so clock-tree buffers cannot create zero-delay races
cells, nseq = re.subn(r'^(\s+[^\n=]*[^\n=<!>]) <= ([^\n]*;)$', r'\1 <= #0.1 \2', cells, flags=re.M)
have = set(re.findall(r'^module (\S+?)\s*\(', cells, re.M))
used = set()
for f in glob.glob(src + '/openroad/results/*/6_final.v'):
    used |= set(re.findall(r'^\s*(sky130_\w+)\s', open(f).read(), re.M))
stubs = sorted(used - {c.lstrip('\\') for c in have})
bad = [c for c in stubs if not re.search(r'__(fill|tapvpwrvgnd|decap|diode)', c)]
if bad:
    sys.exit('no model for: %s' % bad)
for c in stubs:
    ports = '(DIODE); input DIODE;' if 'diode' in c else '();'
    cells += 'module %s %s endmodule\n' % (c, ports)
open(w + '/cells.v', 'w').write('`timescale 1ns/1ps\n' + cells)
print('cell models: %d sequential assignments delayed, %d physical-only stubs' % (nseq, len(stubs)))

for tb in ['tb_idac.v', 'tb_blocks.v'] + ['tb_system_%s.v' % c for c in ('TT', 'SS', 'FF')]:
    t = open(src + '/rtl/' + tb).read()
    # internal names do not survive synthesis
    t = t.replace('dut.state, coarse', "0, coarse").replace('dut.fcw_eff', "0")
    open(w + '/' + tb, 'w').write(t)
