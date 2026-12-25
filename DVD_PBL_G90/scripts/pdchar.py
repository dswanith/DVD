"""Phase-detector transfer on the real oscillator: VCTRL held by a source slightly off 2.4 GHz, so the sampled
phase rotates; record sampled differential voltage and the charge delivered per reference period.
usage: pdchar.py [vctrl]"""
import sys
import numpy as np
import g90
from g90 import *
import loop

g90.REMOTE = '/dev/shm/dvd_pbl_g90'

vc = float(sys.argv[1]) if len(sys.argv) > 1 else 0.72
OFF = len(sys.argv) > 2
t = loop.netlist('TT', 300e-9)
t = '\n'.join(s for s in t.split('\n') if not s.startswith(('XB ', 'ahdl_include', 'XDAC', 'XLF', 'ic ', 'save ', 'tr ')))
t += '\nVCT (vctrl 0) vsource dc=%g\n' % vc
for k in range(5):
    t += 'VU%d (up%d 0) vsource dc=0\nVD%d (dn%d 0) vsource dc=0\n' % (k, k, k, k)
t += ('VCK (ck 0) vsource type=pulse val0=vsup val1=0 delay=12.5n period=25n width=12.4n rise=50p fall=50p\n'
      'VCKB (ckb 0) vsource type=pulse val0=0 val1=vsup delay=12.5n period=25n width=12.4n rise=50p fall=50p\n'
      'VEN (en 0) vsource type=pulse val0=0 val1=vsup delay=15n period=25n width=1.9n rise=100p fall=100p\n'
      'ic X1.p1=0 X1.n1=0.6\nsave XPD.sp XPD.sn VCT:p tb4 gmo en XPD.d1 XPD.tail\ntr tran stop=300n maxstep=5p errpreset=moderate\n')
if OFF:
    t = t.replace('val1=vsup delay=15n', 'val1=0 delay=15n')
pl = g90.run('pdchar', t)[0]
tm, i = pl['time'], pl['VCT:p']
for k in range(1, 11):
    a = 12.5e-9 + k * 25e-9
    s = (tm >= a) & (tm < a + 25e-9)
    d = np.interp(a + 2e-9, tm, pl['XPD.sp']) - np.interp(a + 2e-9, tm, pl['XPD.sn'])
    print('ref %2d: sampled diff %+.3f V   average current into VCTRL %+.2f uA  tail %.3f' %
          (k, d, np.trapezoid(i[s], tm[s]) / 25e-9 * 1e6, np.interp(a + 3.5e-9, tm, pl['XPD.tail'])))
