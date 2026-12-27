"""Closed loop at transistor level: SRO-V + divide-by-32 + IDAC + loop filter + sub-sampling detector.
The FLL arithmetic, TDC and timing are the Verilog-A model fll_beh.va. usage: loop.py TT|SS|FF [stop_us]"""
import json, os, re, subprocess, sys
import numpy as np
import g90
from g90 import *
import sro, div, idac2, extra

g90.REMOTE = '/dev/shm/dvd_pbl_g90'
g90.SPECTRE = '/dev/shm/dvd_pbl_g90/mm/tools/bin/spectre'
# coarse band set by hand (the coarse search is not part of this run). SS is 25, not the 26 of the behavioural
# system test: the transistor oscillator is 12 MHz above the interpolated table there
IPD = os.environ.get('IPD', '30u')      # phase-detector bias current
TAG = os.environ.get('TAG', '')
BAND = {'TT': 6, 'SS': 25, 'FF': 2}


def netlist(corner, stop):
    code = BAND[corner]
    # sample the (so far unused) tap-buffer outputs of stage 3, so the sampler does not load the ring
    vco = sro.sro_v().replace('p2 p4 x vdd)', 'p2 p4 x vdd tb4 tb5)')
    pd = extra.sspd_cell()
    for old, new in ((' w=4u l=0.1u', ' w=1u l=0.1u'), (' w=8u l=0.1u', ' w=2u l=0.1u'), ('c=2e-14', 'c=1e-14')):
        pd = '\n'.join(s.replace(old, new) if s.startswith(('SN', 'SP', 'CS')) else s for s in pd.split('\n'))
    core = idac2.core()
    t = header(corner) + 'ahdl_include "%s/fll_beh.va"\n' % g90.REMOTE
    # Pulsing the tail current left the mirror output sourcing after every pulse (a constant offset that kept
    # the loop from locking). So the transconductor now stays on and its OUTPUT is steered: to VCTRL during
    # the pulse, to a dummy mid-rail node otherwise.
    t += vco + div.div2() + core + extra.lf_cell() + pd
    t += n('MIVN', 'enb', 'en', '0', '0', 0.5) + p('MIVP', 'enb', 'en', 'vdd', 'vdd', 1.0)
    t += n('MSVN', 'gmo', 'en', 'vctrl', '0', 1.0) + p('MSVP', 'gmo', 'enb', 'vctrl', 'vdd', 2.0)
    t += n('MSDN', 'gmo', 'enb', 'vmid', '0', 1.0) + p('MSDP', 'gmo', 'en', 'vmid', 'vdd', 2.0)
    t += 'VDD (vdd 0) vsource dc=vsup\nVMID (vmid 0) vsource dc=0.6\nVPRE (pre 0) vsource dc=0\nVPREB (preb 0) vsource dc=vsup\n'
    for k in range(5):
        t += 'VB%d (cb%d 0) vsource dc=%s\n' % (k, k, '0' if code >> k & 1 else 'vsup')
    t += 'IREF (iref 0) isource dc=10u\n'
    t += 'X1 (vctrl cb4 cb3 cb2 cb1 cb0 iref ckp ckn p2 p4 x vdd tb4 tb5) sro_v\n'
    nodes = ['ckp', 'c2', 'c4', 'c8', 'c16', 'fdiv']
    for i in range(5):
        t += 'D%d (%s %s vdd) tspc2\n' % (i, nodes[i], nodes[i + 1])
    t += 'IDREF (vdd idref) isource dc=15u\nXDAC (up4 up3 up2 up1 up0 dn4 dn3 dn2 dn1 dn0 vdd idref vctrl vdd) idac_top\n'
    t += 'XLF (vctrl byp bypb pre preb vmid vdd) loop_filter\n'
    t += 'IBS (vdd ibs) isource dc=%s\n' % IPD + 'XPD (ina inb ck ckb vdd ibs gmo vdd) sspd\n'
    # AC coupling: the tap buffers swing around 0.8-1 V, too high for the NMOS input pair
    t += ('VBS (vbs 0) vsource dc=0.55\nCCA (tb4 ina) capacitor c=5e-14\nCCB (tb5 inb) capacitor c=5e-14\n'
          'RBA (ina vbs) resistor r=100000\nRBB (inb vbs) resistor r=100000\n')
    t += 'XB (fdiv up0 up1 up2 up3 up4 dn0 dn1 dn2 dn3 dn4 byp bypb ck ckb en ssl vdd) fll_beh\n'
    t += 'ic X1.p1=0 X1.n1=0.6 vctrl=0.6 XLF.a=0.6\n'
    t += 'save ckp vctrl ssl\ntr tran stop=%g maxstep=5p errpreset=moderate\n' % stop
    return t


if __name__ == '__main__':
    corner = sys.argv[1]
    stop = float(sys.argv[2]) * 1e-6 if len(sys.argv) > 2 else 3.5e-6
    g90.ssh('mkdir -p ' + g90.REMOTE)
    subprocess.run(['scp', '-O', '-q'] + g90.OPT + ['fll_beh.va', '%s:%s/fll_beh.va' % (g90.VM, g90.REMOTE)],
                   check=True, cwd=os.path.dirname(os.path.abspath(__file__)))
    pl = g90.run('loop_' + corner + TAG, netlist(corner, stop))[0]
    t, v = pl['time'], pl['vctrl']
    c = crossings(t, pl['ckp'], VDD * CORNERS[corner][2] / 2)
    win = 100e-9
    trace = []
    for a in np.arange(win, t[-1] - win / 2, win):
        s = c[(c >= a) & (c < a + win)]
        trace.append((float((a + win / 2) * 1e6), float((len(s) - 1) / (s[-1] - s[0]) / 1e6) if len(s) > 2 else 0.0,
                      float(np.interp(a + win / 2, t, v))))
    ssl_on = t[np.argmax(pl['ssl'] > 0.5)] if (pl['ssl'] > 0.5).any() else None
    last = c[c > t[-1] - 0.5e-6]
    f_end = (len(last) - 1) / (last[-1] - last[0]) / 1e6
    # phase of the oscillator at the sampling instants (12.5 ns + k*25 ns), in degrees
    samples = np.arange(12.5e-9, t[-1], 25e-9)
    samples = samples[(samples > c[0]) & (samples < c[-1])]
    ph = []
    for s in samples:
        i = np.searchsorted(c, s) - 1
        ph.append(360.0 * (s - c[i]) / (c[i + 1] - c[i]))
    ph = np.degrees(np.unwrap(np.radians(ph)))
    tail = ph[samples > t[-1] - 0.5e-6]
    out = dict(corner=corner, handover_us=None if ssl_on is None else float(ssl_on * 1e6), f_final_MHz=float(f_end),
               phase_ripple_deg=float(tail.max() - tail.min()), vctrl_final=float(v[-1]), trace=trace)
    json.dump(out, open(os.path.join(ROOT, 'results', 'loop_%s.json' % (corner + TAG)), 'w'), indent=1)
    keep = slice(None, None, max(1, len(t) // 4000))
    np.savetxt(os.path.join(ROOT, 'results', 'loop_%s_vctrl.csv' % (corner + TAG)), np.c_[t[keep] * 1e6, v[keep]],
               delimiter=',', header='time_us,vctrl_V', comments='')
    print(corner, 'handover at', out['handover_us'], 'us; final f = %.3f MHz; phase spread (last 0.5 us) = %.1f deg; vctrl %.3f'
          % (f_end, out['phase_ripple_deg'], v[-1]))
    for row in trace[::2]:
        print('  t=%.2f us f=%.1f MHz vctrl=%.3f' % row)
    log = open(os.path.join(ROOT, 'logs', 'loop_%s.log' % (corner + TAG)), errors='replace').read()
    print('\n'.join(re.findall(r'(?:FLL|HANDOVER) t=.*', log)[:30]))
