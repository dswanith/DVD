"""Remaining analog blocks: sense-amplifier flip-flop, loop filter with switches, placeholder sub-sampling
phase detector; plus TDC code at the corners and oscillator phase noise. usage: extra.py blocks|tdc|pn"""
import json, os, sys
import numpy as np
from g90 import *

res = lambda f: os.path.join(ROOT, "results", f)
NLJ = chr(10)


def saff_cell():
    t = 'subckt saff (d db ck q qb vdd)\n'
    t += n('M1', 'tail', 'ck', '0', '0', 2) + n('M2', 'x1', 'd', 'tail', '0', 1) + n('M3', 'x2', 'db', 'tail', '0', 1)
    t += n('M4', 'o1', 'o2', 'x1', '0', 0.5) + n('M5', 'o2', 'o1', 'x2', '0', 0.5)
    t += p('M6', 'o1', 'o2', 'vdd', 'vdd', 1) + p('M7', 'o2', 'o1', 'vdd', 'vdd', 1)
    for i, node in enumerate(['o1', 'o2', 'x1', 'x2']):
        t += p('MR%d' % i, node, 'ck', 'vdd', 'vdd', 0.5)
    for name, a, b, y in (('G1', 'o1', 'qb', 'q'), ('G2', 'o2', 'q', 'qb')):
        t += p(name + 'PA', y, a, 'vdd', 'vdd', 0.8) + p(name + 'PB', y, b, 'vdd', 'vdd', 0.8)
        t += n(name + 'NA', y, a, name + 'm', '0', 0.8) + n(name + 'NB', name + 'm', b, '0', '0', 0.8)
    return t + 'ends saff\n'


def lf_cell():
    """R1 (bypassed by a transmission gate during the FLL), C1 + C2 = 76.5 pF, mid-rail preset switch."""
    t = 'subckt loop_filter (vctrl byp bypb pre preb vmid vdd)\n'
    t += 'R1 (vctrl a) resistor r=2000\nC1 (a 0) capacitor c=7.2e-11\nC2 (vctrl 0) capacitor c=4.5e-12\n'
    t += n('MBN', 'vctrl', 'byp', 'a', '0', 20) + p('MBP', 'vctrl', 'bypb', 'a', 'vdd', 40)
    t += n('MPN', 'vctrl', 'pre', 'vmid', '0', 4) + p('MPP', 'vctrl', 'preb', 'vmid', 'vdd', 8)
    return t + 'ends loop_filter\n'


def sspd_cell():
    """Placeholder SSPD: differential sampling gates on the oscillator, then an enabled transconductor."""
    t = 'subckt sspd (vp vn ck ckb en ibias iout vdd)\n'
    for side, v in (('p', 'vp'), ('n', 'vn')):
        t += n('SN' + side, 's' + side, 'ck', v, '0', 4) + p('SP' + side, 's' + side, 'ckb', v, 'vdd', 8)
        t += 'CS%s (s%s 0) capacitor c=2e-14\n' % (side, side)
    t += n('MB0', 'ibias', 'ibias', '0', '0', 2, 0.5) + n('MEN', 'tail', 'en', 't2', '0', 8)
    t += n('MT', 't2', 'ibias', '0', '0', 8, 0.5)
    t += n('MIP', 'd1', 'sp', 'tail', '0', 4, 0.2) + n('MIN', 'iout', 'sn', 'tail', '0', 4, 0.2)
    t += p('ML1', 'd1', 'd1', 'vdd', 'vdd', 4, 0.5) + p('ML2', 'iout', 'd1', 'vdd', 'vdd', 4, 0.5)
    return t + 'ends sspd\n'


CELLS = saff_cell() + lf_cell() + sspd_cell()


def blocks():
    out = {}
    # loop filter: R1 bypass on-resistance and preset time
    t = header('TT') + lf_cell() + 'VDD (vdd 0) vsource dc=vsup\nVM (vmid 0) vsource dc=0.6\n'
    t += 'VB (byp 0) vsource dc=vsup\nVBB (bypb 0) vsource dc=0\n'
    t += 'VP (pre 0) vsource type=pulse val0=vsup val1=0 delay=200n rise=100p width=1\n'
    t += 'VPB (preb 0) vsource type=pulse val0=0 val1=vsup delay=200n rise=100p width=1\n'
    t += 'IINJ (0 vctrl) isource type=pulse val0=0 val1=60u delay=250n rise=100p width=1\n'
    t += 'X1 (vctrl byp bypb pre preb vmid vdd) loop_filter\nsave vctrl X1.a\nic vctrl=0 X1.a=0\ntr tran stop=600n maxstep=200p\n'
    pl = run('blk_loop_filter', t)[0]
    tm, v = pl['time'], pl['vctrl']
    preset = float(tm[np.argmax(np.abs(v - 0.6) < 0.006)])
    slope = float((np.interp(590e-9, tm, v) - np.interp(300e-9, tm, v)) / 290e-9)
    out['loop_filter'] = dict(preset_to_1pct_ns=preset * 1e9, slope_V_per_us=slope * 1e-6,
                              C_effective_pF=60e-6 / slope * 1e12)
    print('loop filter', out['loop_filter'], flush=True)
    # SSPD transfer: sample a 2.4 GHz differential sine at different phases of the 40 MHz reference
    rows = []
    for ph in range(0, 361, 45):
        t = header('TT') + sspd_cell() + 'VDD (vdd 0) vsource dc=vsup\n'
        t += 'VP (vp 0) vsource type=sine sinedc=0.45 ampl=0.3 freq=2.4G sinephase=%d\n' % ph
        t += 'VN (vn 0) vsource type=sine sinedc=0.45 ampl=0.3 freq=2.4G sinephase=%d\n' % (ph + 180)
        t += 'VCK (ck 0) vsource type=pulse val0=vsup val1=0 delay=12.5n period=25n width=12.4n rise=20p fall=20p\n'
        t += 'VCKB (ckb 0) vsource type=pulse val0=0 val1=vsup delay=12.5n period=25n width=12.4n rise=20p fall=20p\n'
        t += 'VEN (en 0) vsource dc=vsup\nIB (vdd ibias) isource dc=20u\nVO (iout 0) vsource dc=0.6\n'
        t += 'X1 (vp vn ck ckb en ibias iout vdd) sspd\nsave X1.sp X1.sn VO:p\ntr tran stop=50n maxstep=10p\n'
        pl = run('blk_sspd_%d' % ph, t)[0]
        at = 45e-9
        rows.append((ph, float(np.interp(at, pl['time'], pl['X1.sp']) - np.interp(at, pl['time'], pl['X1.sn'])),
                     float(np.interp(at, pl['time'], pl['VO:p']))))
        print('sspd phase %3d deg: sampled diff %.3f V, out %.1f uA' % (rows[-1][0], rows[-1][1], rows[-1][2] * 1e6), flush=True)
    out['sspd'] = rows
    json.dump(out, open(res('extra_blocks.json'), 'w'), indent=1)


def tdc_corners():
    import tdc
    d = json.load(open(res('tdc.json')))
    out = {}
    for cn in ('SS', 'FF'):
        cur = np.array([r[0] for r in d['fi_' + cn]]); f = np.array([r[1] for r in d['fi_' + cn]])
        il, ih = np.interp(634.5e6, f, cur), np.interp(1269e6, f, cur)
        r = tdc.switched(cn, il, ih - il, [408e-12, 416.667e-12, 425e-12])
        slope = (r[-1]['mean'] - r[0]['mean']) / 17.0
        out[cn] = dict(il_uA=il * 1e6, di_uA=(ih - il) * 1e6, rows=r, lsb_ps=1 / slope)
        print(cn, 'I_L=%.1f dI=%.1f uA, codes %s, LSB %.3f ps' % (il * 1e6, (ih - il) * 1e6, [x['mean'] for x in r], 1 / slope), flush=True)
    json.dump(out, open(res('tdc_corners.json'), 'w'), indent=1)


def phase_noise():
    import sro
    t = sro.tb('TT', 7, 0.6)
    t = t[:t.index('ic X1.p1')]
    t += NLJ.join(['ic X1.p1=0 X1.n1=0.6', 'save X1.p2 X1.n2',
                   'ps (X1.p2 X1.n2) pss fund=2.45G harms=15 tstab=150n maxstep=3p errpreset=moderate',
                   'pn (X1.p2 X1.n2) pnoise sweeptype=relative relharmnum=1 start=10k stop=100M dec=5 maxsideband=10', ''])
    pl = run('pnoise_TT', t)
    td = [q for q in pl if 'time' in q and 'X1.p2' in q][-1]
    tm, v = td['time'], td['X1.p2'] - td['X1.n2']
    f0 = 1.0 / (tm[-1] - tm[0])
    amp = 2 * abs(np.trapezoid(v * np.exp(-2j * np.pi * f0 * tm), tm)) * f0
    nz = [q for q in pl if 'out' in q][-1]
    x = [k for k in nz if k.lower().startswith(('freq', 'relative', 'rf'))][0]
    fo, out = np.real(nz[x]), np.abs(nz['out'])
    L = 10 * np.log10(out ** 2 / (amp ** 2 / 2))
    r = dict(f0_GHz=f0 / 1e9, amplitude_V=float(amp), offsets_Hz=fo.tolist(), L_dBc_Hz=L.tolist(),
             L_1MHz=float(np.interp(6, np.log10(fo), L)), L_10MHz=float(np.interp(7, np.log10(fo), L)))
    print('f0=%.3f GHz  L(1 MHz)=%.1f dBc/Hz  L(10 MHz)=%.1f dBc/Hz' % (r['f0_GHz'], r['L_1MHz'], r['L_10MHz']))
    json.dump(r, open(res('pnoise.json'), 'w'), indent=1)


if __name__ == '__main__':
    {'blocks': blocks, 'tdc': tdc_corners, 'pn': phase_noise}[sys.argv[1]]()
