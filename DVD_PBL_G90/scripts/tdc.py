"""SRO-TDC analog front end: SRO-T ring f(I), switched-window code vs T_OUT, sense-amp flip-flop."""
import json, os
import numpy as np
from g90 import *

N = 7


def cells():
    t = 'subckt ring7 (xt t1 t2 t3 t4 t5 t6 t7 vdd)\n'
    for i in range(1, N + 1):
        a, y = 'r%d' % (i - 1 if i > 1 else N), 'r%d' % i
        t += n('MN%d' % i, y, a, '0', '0', 0.6) + p('MP%d' % i, y, a, 'xt', 'vdd', 1.2)
        # level restorer, powered from vdd, threshold skewed down for the 0..V_XT swing
        t += n('RN%d' % i, 'u%d' % i, y, '0', '0', 0.8) + p('RP%d' % i, 'u%d' % i, y, 'vdd', 'vdd', 0.4)
        t += n('BN%d' % i, 't%d' % i, 'u%d' % i, '0', '0', 0.4) + p('BP%d' % i, 't%d' % i, 'u%d' % i, 'vdd', 'vdd', 0.8)
    return t + 'CX (xt 0) capacitor c=50f\nends ring7\n'


TAPS = ' '.join('t%d' % i for i in range(1, N + 1))


def transitions(pl, pre, v, t0, t1):
    c = 0
    for i in range(1, N + 1):
        s = pl[pre + 't%d' % i]
        k = np.where((s[:-1] > v / 2) != (s[1:] > v / 2))[0]
        tc = pl['time'][k]
        c += int(((tc > t0) & (tc <= t1)).sum())
    return c


def fi(corner, currents):
    t = header(corner) + cells() + 'VDD (vdd 0) vsource dc=vsup\n'
    save = []
    for j, cur in enumerate(currents):
        taps = ' '.join('a%dt%d' % (j, i) for i in range(1, N + 1))
        t += 'I%d (vdd xt%d) isource dc=%g\nX%d (xt%d %s vdd) ring7\nic X%d.r1=0\n' % (j, j, cur, j, j, taps, j)
        save += ['a%dt1' % j, 'xt%d' % j]
    t += 'save %s\ntr tran stop=40n maxstep=5p errpreset=moderate\n' % ' '.join(save)
    pl = run('sro_t_fi_' + corner, t)[0]
    v = CORNERS[corner][2] * VDD
    return [(cur, freq(pl, 'a%dt1' % j, 15e-9, 0.5 * v), float(avg(pl, 'xt%d' % j, 15e-9))) for j, cur in enumerate(currents)]


def switched(corner, il, idel, touts, nper=6):
    t = header(corner) + cells() + 'VDD (vdd 0) vsource dc=vsup\n'
    save = []
    for j, tout in enumerate(touts):
        ts, th = 128 * tout, 16 * tout
        taps = ' '.join('a%dt%d' % (j, i) for i in range(1, N + 1))
        t += 'VIN%d (in%d 0) vsource type=pulse val0=0 val1=vsup delay=%g width=%g period=%g rise=30p fall=30p\n' % (j, j, ts / 2, th - 30e-12, ts)
        t += 'VINB%d (inb%d 0) vsource type=pulse val0=vsup val1=0 delay=%g width=%g period=%g rise=30p fall=30p\n' % (j, j, ts / 2, th - 30e-12, ts)
        t += 'IL%d (vdd xt%d) isource dc=%g\nID%d (vdd nd%d) isource dc=%g\n' % (j, j, il, j, j, idel)
        t += p('SWI%d' % j, 'xt%d' % j, 'inb%d' % j, 'nd%d' % j, 'vdd', 1.0) + p('SWD%d' % j, 'xdm%d' % j, 'in%d' % j, 'nd%d' % j, 'vdd', 1.0)
        t += 'RDM%d (xdm%d 0) resistor r=%g\nCDM%d (xdm%d 0) capacitor c=50f\n' % (j, j, 0.7 / (idel), j, j)
        t += 'X%d (xt%d %s vdd) ring7\nic X%d.r1=0\n' % (j, j, taps, j)
        save += taps.split()
    stop = max(touts) * 128 * (nper + 1)
    t += 'save %s\ntr tran stop=%g maxstep=8p errpreset=moderate\n' % (' '.join(save), stop)
    pl = run('tdc_sw_' + corner, t)[0]
    v = CORNERS[corner][2] * VDD
    out = []
    for j, tout in enumerate(touts):
        ts = 128 * tout
        d = [transitions(pl, 'a%d' % j, v, ts * k + ts / 4, ts * (k + 1) + ts / 4) for k in range(1, nper)]
        out.append(dict(tout_ps=tout * 1e12, codes=d, mean=float(np.mean(d))))
    return out


def saff():
    t = header('TT') + 'VDD (vdd 0) vsource dc=vsup\n'
    t += n('M1', 'tail', 'ck', '0', '0', 2) + n('M2', 'x1', 'd', 'tail', '0', 1) + n('M3', 'x2', 'db', 'tail', '0', 1)
    t += n('M4', 'o1', 'o2', 'x1', '0', 0.5) + n('M5', 'o2', 'o1', 'x2', '0', 0.5)
    t += p('M6', 'o1', 'o2', 'vdd', 'vdd', 1) + p('M7', 'o2', 'o1', 'vdd', 'vdd', 1)
    for i, node in enumerate(['o1', 'o2', 'x1', 'x2']):
        t += p('MR%d' % i, node, 'ck', 'vdd', 'vdd', 0.5)
    for name, a, b, y in (('G1', 'o1', 'qb', 'q'), ('G2', 'o2', 'q', 'qb')):
        t += p(name + 'PA', y, a, 'vdd', 'vdd', 0.8) + p(name + 'PB', y, b, 'vdd', 'vdd', 0.8)
        t += n(name + 'NA', y, a, name + 'm', '0', 0.8) + n(name + 'NB', name + 'm', b, '0', '0', 0.8)
    t += 'VCK (ck 0) vsource type=pulse val0=0 val1=vsup delay=1n period=4n width=1.98n rise=20p fall=20p\n'
    t += 'VD (d 0) vsource type=pulse val0=0 val1=vsup period=8n width=3.98n rise=20p fall=20p\n'
    t += 'VDB (db 0) vsource type=pulse val0=vsup val1=0 period=8n width=3.98n rise=20p fall=20p\n'
    t += 'save d ck q\ntr tran stop=34n maxstep=5p\n'
    pl = run('tdc_saff_TT', t)[0]
    tm = pl['time']
    ok, delays = [], []
    for edge in crossings(tm, pl['ck'], 0.6):
        want = np.interp(edge - 0.1e-9, tm, pl['d']) > 0.6
        got = np.interp(edge + 1.5e-9, tm, pl['q']) > 0.6
        ok.append(bool(want == got))
        moved = np.where((tm > edge) & (tm < edge + 1.5e-9) & ((pl['q'] > 0.6) == want))[0]
        if len(moved):
            delays.append((tm[moved[0]] - edge) * 1e12)
    return dict(edges=len(ok), correct=sum(ok), max_ck_to_q_ps=max(delays))


if __name__ == '__main__':
    os.makedirs(os.path.join(ROOT, 'results'), exist_ok=True)
    res = {'saff': saff()}
    print('SAFF', res['saff'])
    cur = [8e-6, 14e-6, 20e-6, 28e-6, 40e-6, 56e-6, 80e-6, 112e-6]
    for cn in ('TT', 'SS', 'FF'):
        res['fi_' + cn] = fi(cn, cur)
        for c, f, vx in res['fi_' + cn]:
            print('%s I=%3.0f uA f=%.0f MHz Vxt=%.2f' % (cn, c * 1e6, f / 1e6, vx))
        json.dump(res, open(os.path.join(ROOT, 'results', 'tdc.json'), 'w'), indent=1)
    c, f = np.array([(r[0], r[1]) for r in res['fi_TT'] if r[1] > 0]).T
    il, ih = np.interp(634.5e6, f, c), np.interp(1269e6, f, c)
    print('TT trim currents: I_L=%.1f uA, dI=%.1f uA (f range %.0f..%.0f MHz)' % (il * 1e6, (ih - il) * 1e6, f.min() / 1e6, f.max() / 1e6))
    res['trim'] = dict(il_uA=il * 1e6, di_uA=(ih - il) * 1e6)
    res['switched_TT'] = switched('TT', il, ih - il, [400e-12, 408e-12, 416.667e-12, 425e-12, 434e-12])
    for r in res['switched_TT']:
        print(r)
    json.dump(res, open(os.path.join(ROOT, 'results', 'tdc.json'), 'w'), indent=1)
