"""Wired Virtuoso schematics for the new diagram blocks (new cells only), netlisted back and compared,
then captured. Uses the same router as gen_neat.py."""
import json, os, subprocess
from g90 import *
import gen_neat as G
import check_sch
from gen_sch import parse_cells, skill
import diag
import sro
from gen_sch import TEXT as OLD

CL2 = json.load(open(os.path.join(ROOT, 'results', 'vco2.json')))['load_fF'] * 1e-15
cpg = json.load(open(os.path.join(ROOT, 'results', 'diag_pd.json')))['pg']['delay_cap_fF'] * 1e-15


def two_stage_vco():
    """The 2-stage VCO of vco2.py as schematic cells stage2 and sro_v2."""
    keep = sro.S['r']
    sro.S['r'] = 0.6
    st = sro.stage().replace('subckt stage ', 'subckt stage2 ')
    body = sro.sro_v()
    sro.S['r'] = keep
    body = body[body.index('subckt sro_v '):]
    two = 'S1 (n2 p2 p1 n1 x vdd 0) stage2\nS2 (p1 n1 p2 n2 x vdd 0) stage2\n'
    two += ''.join('CL%s (%s 0) capacitor c=%g\n' % (x, x, CL2) for x in ('p1', 'n1', 'p2', 'n2'))
    body = body.replace(sro.RING, two).replace('subckt sro_v ', 'subckt sro_v2 ').replace('ckn p2 p4 x vdd)', 'ckn x vdd)')
    body = '\n'.join(s for s in body.split('\n') if not s.startswith(('TB4 ', 'TB5 ', 'TB6 ', 'TB7 ')))
    body = body.replace('(p3 ap) capacitor', '(p2 ap) capacitor').replace('(n3 an) capacitor', '(n2 an) capacitor')
    return st + body


TEXT = (diag.ref_buf() + diag.sspd_iq() + diag.pg().replace('c=cpg', 'c=%.4g' % cpg) + diag.vic() + diag.s_idac()
        + two_stage_vco())
CELLS = parse_cells(TEXT)
CELLS += [c for c in parse_cells(OLD) if c['name'] in ('inv', 'tapinv')]   # used by sro_v2, already drawn
BY = {c['name']: c for c in CELLS}

INV = {'a': (0, 0, 'L'), 'y': (24, 0, 'R'), 'vdd': (12, 12, 'T')}
for name in ('rb_a', 'rb_b', 'rb_c', 'pg_inv', 'pg_dly'):
    G.SYM[name] = INV
OUT = {'ref_buf': {'ck'}, 'sspd_iq': {'sp', 'sn', 'sqp', 'sqn'}, 'pg': {'pul', 'pulb'}, 'vic': {'iout'}, 's_idac': set()}
IN = {'ref_buf': {'vs'}, 'sspd_iq': {'ip', 'in', 'qp', 'qn', 'ck', 'ckb'}, 'pg': {'ck'},
      'vic': {'inp', 'inn', 'pul', 'pulb', 'ibias', 'vmid'}, 's_idac': {'en', 'enb'}}
old = G.direction


def direction(cell, pin):
    if cell in G.SYM and G.SYM[cell] is INV:
        return {'a': 'input', 'y': 'output'}.get(pin, 'inputOutput')
    if cell in OUT:
        return 'output' if pin in OUT[cell] else 'input' if pin in IN[cell] else 'inputOutput'
    return old(cell, pin)


G.direction = direction
G.SYM['stage2'] = G.SYM['stage']
base = G.layouts()
L = {}
L['stage2'] = base['stage']
v2 = {k: v for k, v in base['sro_v'][0].items() if k not in ('S3', 'S4', 'TB4', 'TB5', 'TB6', 'TB7')}
v2.update({'CLp1': (2.4, -2.2), 'CLn1': (3.6, -2.2), 'CLp2': (5.6, -2.2), 'CLn2': (6.8, -2.2)})
L['sro_v2'] = (v2, base['sro_v'][1], base['sro_v'][2])
for name in ('rb_a', 'rb_b', 'rb_c', 'pg_inv'):
    L[name] = ({'MP': (0, 1), 'MN': (0, -1)}, ['vdd'], ['gnd!'])
L['pg_dly'] = ({'I1': (0, 0), 'C1': (1.8, -1), 'I2': (3, 0)}, ['vdd'], ['gnd!'])
L['ref_buf'] = ({'CC': (0, 0), 'RF': (2.2, 1.6), 'I1': (2, 0), 'I2': (4.2, 0), 'I3': (6.4, 0), 'I4': (8.6, 0)}, ['vdd'], [])
d = {}
for k, a in enumerate(('IP', 'IN', 'QP', 'QN')):
    d.update({'MP' + a: (3.2 * k, 1), 'MN' + a: (3.2 * k, -.4), 'C' + a: (3.2 * k + 1.6, -1)})
L['sspd_iq'] = (d, ['vdd'], ['gnd!'])
d = {'I0': (0, -2.2), 'MPA': (10, 1.6), 'MPB': (11.4, 1.6), 'MNA': (10.6, 0), 'MNB': (10.6, -1.4), 'I5': (13, 0), 'I6': (15, 0)}
d.update({'D%d' % k: (2 * k, 0) for k in range(1, 5)})
L['pg'] = (d, ['vdd'], ['gnd!'])
L['vic'] = ({'MB0': (0, -2), 'MT': (2, -2), 'MIP': (1.4, -.4), 'MIN': (3, -.4), 'ML1': (1.4, 1.6), 'ML2': (3, 1.6),
             'MSVP': (4.8, 1.2), 'MSVN': (4.8, -.2), 'MSDP': (6.4, 1.2), 'MSDN': (6.4, -.2)}, ['vdd'], ['gnd!'])
L['s_idac'] = ({'MP': (0, .9), 'MN': (0, -.9)}, ['vdd'], [])

ORDER = ['rb_a', 'rb_b', 'rb_c', 'pg_inv', 'pg_dly', 'ref_buf', 'sspd_iq', 'pg', 'vic', 's_idac', 'stage2', 'sro_v2']
text = skill([]).replace('exit()\n', '') + G.PROC
for name in ORDER:
    text += G.cell_skill(BY[name], CELLS, *L[name])
    print('routed', name, flush=True)
il = os.path.join(ROOT, 'scripts', 'build_diag.il')
open(il, 'w', newline='\n').write(text + 'exit()\n')
subprocess.run(['scp', '-O', '-q'] + OPT + [il, VM + ':dvd_pbl_g90/build_diag.il'], check=True)
r = ssh('source ~/.bashrc >/dev/null 2>&1; cd cds_work; virtuoso -nograph -replay ~/dvd_pbl_g90/build_diag.il '
        '-log ~/dvd_pbl_g90/build.log >/dev/null 2>&1; grep -E "^.o CELL|Error" ~/dvd_pbl_g90/build.log')
print(r.stdout[-3000:])

check_sch.TEXT = TEXT + OLD     # sro_v2 uses the already drawn inv and tapinv
check_sch.TOPS = ['ref_buf', 'sspd_iq', 'pg', 'vic', 's_idac', 'sro_v2']
try:
    check_sch.main()
except Exception as e:                                   # report, do not hide
    print('netlist-back check did not run:', repr(e))

sh = '#!/bin/bash\ncd /home/buet/dvd_pbl_g90\nfor c in ref_buf sspd_iq pg vic s_idac stage2 sro_v2; do\n' + '''  cat > s_$c.il <<IL
w = geOpen(?lib "SRO_TDC_FLL_G90" ?cell "$c" ?view "schematic" ?mode "r")
hiResizeWindow(w list(10:40 1270:720))
schZoomFit(1.0 0.95)
hiRedraw()
printf("SHOT%s\\n" "READY")
IL
  bash shot.sh sch_$c "$c schematic" /home/buet/dvd_pbl_g90/s_$c.il 2>/dev/null
  rm -f s_$c.il dvdshot_sch_$c.log* dvdshot_sch_$c.out
done
'''
p = os.path.join(ROOT, 'raw_tmp', 'shots_diag.sh')
open(p, 'w', newline='\n').write(sh)
subprocess.run(['scp', '-O', '-q'] + OPT + ['shots_diag.sh', VM + ':dvd_pbl_g90/'], check=True, cwd=os.path.dirname(p))
subprocess.run(['scp', '-O', '-q'] + OPT + [os.path.join(ROOT, 'scripts', 'shot.sh'), VM + ':dvd_pbl_g90/shot.sh'])
print(ssh('cd dvd_pbl_g90; ls grab.py fitwin.py; bash shots_diag.sh').stdout)
subprocess.run('scp -O -q -o BatchMode=yes "%s:dvd_pbl_g90/sch_*.png" .' % VM, shell=True, cwd=os.path.join(ROOT, 'screenshots'))
ssh('rm -f dvd_pbl_g90/sch_*.png')
