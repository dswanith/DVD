"""Divide-by-32: five TSPC divide-by-2 stages (GPDK090)."""
import json, os
from g90 import *


def div2():
    t = 'subckt tspc2 (ck out vdd)\n'
    # TSPC D flip-flop with D tied to its inverting output node qb
    t += p('P1', 'm1', 'qb', 'vdd', 'vdd', 2.4) + p('P2', 'a', 'ck', 'm1', 'vdd', 2.4) + n('N1', 'a', 'qb', '0', '0', 0.6)
    t += p('P3', 'b', 'ck', 'vdd', 'vdd', 1.6) + n('N2', 'b', 'a', 'm2', '0', 1.2) + n('N3', 'm2', 'ck', '0', '0', 1.2)
    t += p('P4', 'qb', 'b', 'vdd', 'vdd', 1.6) + n('N4', 'qb', 'ck', 'm3', '0', 1.2) + n('N5', 'm3', 'b', '0', '0', 1.2)
    t += p('P5', 'out', 'qb', 'vdd', 'vdd', 1.6) + n('N6', 'out', 'qb', '0', '0', 0.8)
    return t + 'ends tspc2\n'


def one(corner, fin):
    stop = 4 * 32 / fin + 10e-9
    t = header(corner) + div2() + 'VDD (vdd 0) vsource dc=vsup\n'
    t += 'VCK (ck 0) vsource type=pulse val0=0 val1=vsup period=%g width=%g rise=20p fall=20p\n' % (1 / fin, 0.5 / fin - 20e-12)
    nodes = ['ck', 'c2', 'c4', 'c8', 'c16', 'fdiv']
    for i in range(5):
        t += 'D%d (%s %s vdd) tspc2\n' % (i, nodes[i], nodes[i + 1])
    t += 'CL (fdiv 0) capacitor c=10f\nsave c2 c4 fdiv VDD:p\n'
    t += 'tr tran stop=%g maxstep=5p errpreset=moderate\n' % stop
    pl = run('div32_%s_%d' % (corner, fin / 1e6), t)[0]
    v = CORNERS[corner][2] * VDD
    t0 = 8e-9
    f2, f4, fd = (freq(pl, s, t0) for s in ('c2', 'c4', 'fdiv'))
    hi = dict(time=pl['time'], h=(pl['fdiv'] > v / 2).astype(float))
    c = crossings(pl['time'], pl['fdiv'], v / 2, t0)
    duty = float(avg(dict(time=hi['time'][hi['time'] <= c[-1]], h=hi['h'][hi['time'] <= c[-1]]), 'h', c[0])) if len(c) > 1 else 0
    return dict(corner=corner, fin=fin / 1e9, ratio=fin / fd if fd else 0, f2=f2 / 1e9, fdiv_MHz=fd / 1e6,
                duty=duty, idd_uA=float(-avg(pl, 'VDD:p', t0)) * 1e6)


if __name__ == '__main__':
    out = []
    for cn in ('TT', 'SS', 'FF'):
        for fin in (1.6e9, 2.4e9, 3.4e9):
            r = one(cn, fin)
            out.append(r)
            print(r)
            os.makedirs(os.path.join(ROOT, 'results'), exist_ok=True)
            json.dump(out, open(os.path.join(ROOT, 'results', 'div32.json'), 'w'), indent=1)
