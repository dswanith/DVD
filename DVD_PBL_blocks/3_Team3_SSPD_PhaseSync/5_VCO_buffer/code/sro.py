"""Block 1: ring_limit (SV0) and the SRO-V oscillator. usage: sro.py limit|quick|sweep"""
import sys, json, os
from g90 import *

# sizes in um (single source of truth for SRO-V)
S = dict(wn=1.0, wp=2.0, r=0.25, mbase=15, wband=1.3, rdeg=30e3, wf=4.0, wnf=4.0, cx=1e-12, wu=2.4, msw=2.0)


def stage():
    s = S
    t = 'subckt stage (inp inn outp outn x vdd vss)\n'
    for a, inn, o, other in (('P', 'inp', 'outp', 'outn'), ('N', 'inn', 'outn', 'outp')):
        t += n('MN' + a, o, inn, 'vss', 'vss', s['wn']) + p('MP' + a, o, inn, 'x', 'vdd', s['wp'])
        t += n('MNL' + a, o, other, 'vss', 'vss', s['wn'] * s['r']) + p('MPL' + a, o, other, 'x', 'vdd', s['wp'] * s['r'])
    return t + 'ends stage\n'


def inv(name='inv', wn=0.5, wp=1.0):
    return ('subckt %s (a y vdd vss)\n' % name + n('MN', 'y', 'a', 'vss', 'vss', wn)
            + p('MP', 'y', 'a', 'vdd', 'vdd', wp) + 'ends %s\n' % name)


RING = ('S1 (n4 p4 p1 n1 x vdd 0) stage\nS2 (p1 n1 p2 n2 x vdd 0) stage\n'
        'S3 (p2 n2 p3 n3 x vdd 0) stage\nS4 (p3 n3 p4 n4 x vdd 0) stage\n')


def limit(corner):
    t = header(corner) + stage() + inv('invmin', 0.2, 0.4) + 'VDD (vdd 0) vsource dc=vsup\n'
    t += 'I1 (o3 o1 vdd 0) invmin\nI2 (o1 o2 vdd 0) invmin\nI3 (o2 o3 vdd 0) invmin\n'
    t += RING.replace(' x vdd 0)', ' vdd vdd 0)')
    t += 'ic o1=0 p1=0 n1=vsup\nsave o1 p1\ntr tran stop=10n maxstep=0.5p errpreset=moderate\n'
    pl = run('ring_limit_' + corner, t)[0]
    return freq(pl, 'o1', 3e-9), freq(pl, 'p1', 3e-9)


def sro_v():
    s = S
    t = stage() + inv() + inv('tapinv', 0.25, 0.5)
    t += 'subckt sro_v (vctrl cb4 cb3 cb2 cb1 cb0 iref ckp ckn p2 p4 x vdd)\n' + RING
    t += p('MBIAS0', 'iref', 'iref', 'vdd', 'vdd', s['wu'], 0.5)
    t += p('MPB', 'x', 'iref', 'vdd', 'vdd', s['wu'], 0.5, s['mbase'])
    for k in range(5):
        t += p('MPC%d' % k, 'nc%d' % k, 'iref', 'vdd', 'vdd', s['wband'] * s['wu'] / 1.2, 0.5, 2 ** k)
        t += p('MSC%d' % k, 'x', 'cb%d' % k, 'nc%d' % k, 'vdd', s['msw'] * 2 ** k)
    t += n('MNF', 'nf', 'vctrl', 'nr', '0', s['wnf'], 0.5) + 'RDEG (nr 0) resistor r=%g\n' % s['rdeg']
    t += p('MPF0', 'nf', 'nf', 'vdd', 'vdd', s['wf'], 0.5) + p('MPF', 'x', 'nf', 'vdd', 'vdd', s['wf'], 0.5)
    t += 'CX (x 0) capacitor c=%g\n' % s['cx']
    # one identical tap buffer on every ring node (equal load)
    for i, node in enumerate(['p1', 'n1', 'p2', 'n2', 'p3', 'n3', 'p4', 'n4']):
        t += 'TB%d (%s tb%d vdd 0) tapinv\n' % (i, node, i)
    for side, node in (('p', 'p3'), ('n', 'n3')):
        t += 'CC%s (%s a%s) capacitor c=20f\n' % (side, node, side)
        t += 'RF%s (a%s b%s) resistor r=50k\n' % (side, side, side)
        t += 'B1%s (a%s b%s vdd 0) inv\nB2%s (b%s c%s vdd 0) inv\nB3%s (c%s ck%s vdd 0) inv\n' % ((side,) * 9)
    return t + 'ends sro_v\n'


def tb(corner, code, vc, stop=40e-9, name='sro'):
    t = header(corner) + sro_v() + 'VDD (vdd 0) vsource dc=vsup\nVC (vc 0) vsource dc=%g\n' % vc
    for k in range(5):
        t += 'VB%d (cb%d 0) vsource dc=%s\n' % (k, k, '0' if code >> k & 1 else 'vsup')
    t += 'IREF (iref 0) isource dc=10u\n'
    t += 'X1 (vc cb4 cb3 cb2 cb1 cb0 iref ckp ckn p2 p4 x vdd) sro_v\n'
    t += 'ic X1.p1=0 X1.n1=0.6\nsave ckp p2 p4 x VDD:p\ntr tran stop=%g maxstep=4p errpreset=moderate\n' % stop
    return t


def point(corner, code, vc, name):
    pl = run(name, tb(corner, code, vc))[0]
    t = pl['time']
    k = t > 20e-9
    return dict(corner=corner, code=code, vc=round(vc, 3), f=freq(pl, 'p2', 20e-9), fck=freq(pl, 'ckp', 20e-9),
                vx=float(avg(pl, 'x', 20e-9)), swing=float(pl['p2'][k].max() - pl['p2'][k].min()),
                duty=float(avg(dict(time=t, h=(pl['ckp'] > VDD * CORNERS[corner][2] / 2).astype(float)), 'h', 20e-9)),
                idd=float(-avg(pl, 'VDD:p', 20e-9)))


if __name__ == '__main__':
    os.makedirs(os.path.join(ROOT, 'results'), exist_ok=True)
    what = sys.argv[1]
    if what == 'limit':
        res = {c: limit(c) for c in CORNERS}
        for c, (a, b) in res.items():
            print('%s 3-stage min ring %.2f GHz, 4-stage diff %.2f GHz' % (c, a / 1e9, b / 1e9))
        json.dump(res, open(os.path.join(ROOT, 'results', 'ring_limit.json'), 'w'), indent=1)
    elif what == 'quick':
        for code in (0, 16, 31):
            print(point('TT', code, 0.6, 'quick_%d' % code))
    elif what == 'sweep':
        jobs = [('TT', c, 0.6) for c in (0, 4, 8, 9, 12, 16, 24, 31)]
        jobs += [('TT', 16, v) for v in (0.0, 0.3, 0.45, 0.75, 0.9, 1.2)]
        jobs += [('TT', 8, v) for v in (0.3, 0.9)]
        for cn in ('SS', 'FF'):
            k = CORNERS[cn][2]
            jobs += [(cn, c, round(0.6 * k, 3)) for c in (0, 8, 16, 24, 31)] + [(cn, 31 if cn == 'SS' else 4, round(v * k, 3)) for v in (0.3, 0.9)]
        out = []
        for i, (cn, c, v) in enumerate(jobs):
            r = point(cn, c, v, 'sro_sweep_%d' % i)
            out.append(r)
            print('%s code=%2d vc=%.2f f=%.3f GHz ck=%.3f duty=%.3f swing=%.2f I=%.0f uA'
                  % (cn, c, v, r['f'] / 1e9, r['fck'] / 1e9, r['duty'], r['swing'], r['idd'] * 1e6))
            json.dump(out, open(os.path.join(ROOT, 'results', 'sro_sweep.json'), 'w'), indent=1)
