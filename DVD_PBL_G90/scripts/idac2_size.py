"""Sizing of the final DAC: step, drift, leakage at the corners for several choices of mirror and switch devices.
usage: idac2_size.py <round>"""
import sys
import numpy as np
import idac2
from g90 import *

BASE = dict(idac2.S)
ROUNDS = {
    '5': {
        'p125_05': dict(wn=5, ln=.5, wp=12.5, lp=.5), 'p10_05': dict(wn=5, ln=.5, wp=10, lp=.5),
        'p10_04': dict(wn=5, ln=.5, wp=10, lp=.4), 'p8_04': dict(wn=4, ln=.4, wp=8, lp=.4),
        'p10_05_w7': dict(wn=5, ln=.5, wp=10, lp=.5, wps=7),
    },
    '4': {
        'm10_1': {}, 'm7_07': dict(wn=7, ln=.7, wp=17.5, lp=.7), 'm5_05': dict(wn=5, ln=.5, wp=12.5, lp=.5),
        'm8_05': dict(wn=8, ln=.5, wp=20, lp=.5), 'm10_1_mb1': dict(mb=1),
    },
    '3': {
        's2_5_h15': dict(wn=10, ln=1, wp=25, lp=1, sw='_hvt', wns=2, wps=5), 's2_5_h20': dict(wn=10, ln=1, wp=25, lp=1, sw='_hvt', wns=2, wps=5, lsw=0.2),
        's15_4_h15': dict(wn=10, ln=1, wp=25, lp=1, sw='_hvt', wns=1.5, wps=4), 's15_35_h20': dict(wn=10, ln=1, wp=25, lp=1, sw='_hvt', wns=1.5, wps=3.5, lsw=0.2),
        's2_35_h15': dict(wn=10, ln=1, wp=25, lp=1, sw='_hvt', wns=2, wps=3.5), 's12_5_h15': dict(wn=10, ln=1, wp=25, lp=1, sw='_hvt', wns=1.2, wps=5),
    },
    '2': {
        'm3_h15': dict(sw='_hvt'), 'm6_h15': dict(wn=6, ln=1, wp=15, lp=1, wns=3, wps=8, sw='_hvt'),
        'm10_h15': dict(wn=10, ln=1, wp=25, lp=1, wns=4, wps=10, sw='_hvt'),
        'm10_h20': dict(wn=10, ln=1, wp=25, lp=1, wns=4, wps=10, lsw=0.2, sw='_hvt'),
        'm10_h15_r12': dict(wn=10, ln=1, wp=25, lp=1, wns=4, wps=10, sw='_hvt', r=12e3),
        'm10_h15_r10': dict(wn=10, ln=1, wp=25, lp=1, wns=4, wps=10, sw='_hvt', r=10e3),
        'm10_h20_r10': dict(wn=10, ln=1, wp=25, lp=1, wns=4, wps=10, lsw=0.2, sw='_hvt', r=10e3),
        'm14_h20_r9': dict(wn=14, ln=1, wp=35, lp=1, wns=5, wps=14, lsw=0.2, sw='_hvt', r=9e3),
    },
    '1': {
        'base': {}, 'hvt_switch': dict(sw='_hvt'), 'long_switch': dict(lsw=0.3),
        'mirror_6_1': dict(wn=6, ln=1, wp=15, lp=1, sw='_hvt'),
        'mirror_10_1': dict(wn=10, ln=1, wp=25, lp=1, wns=4, wps=10, sw='_hvt'),
        'mirror_10_1_long': dict(wn=10, ln=1, wp=25, lp=1, wns=4, wps=10, lsw=0.3),
    },
}


def netlist(corner):
    t = header(corner) + 'parameters vout=0.6\n' + idac2.core() + 'VDD (vdd 0) vsource dc=vsup\n'
    for tag, code in (('a', '31'), ('b', '-31'), ('c', '0')):
        t += idac2.copy(tag, code, 'o' + tag) + 'VO%s (o%s 0) vsource dc=vout\n' % (tag, tag)
    vs = CORNERS[corner][2] * VDD
    return t + 'save VOa:p VOb:p VOc:p Xa.vcasn Xa.vcasp Xa.vbn Xa.vbp VDD:p\nsw dc param=vout start=0 stop=%g step=%g\n' % (vs, vs / 48)


def measure(pl):
    x = [k for k in pl if ':p' not in k and '.' not in k][0]
    v, up, dn, z = pl[x], pl['VOa:p'], -pl['VOb:p'], pl['VOc:p']
    mid = v[-1] / 2
    f = lambda q, at: float(np.interp(at, v, q))
    w = (v > 0.299) & (v < 0.901)
    drift = lambda q: float(np.abs(q[w] / f(q, mid) - 1).max() * 100)
    return dict(src=f(up, mid) / 31e-6, snk=f(dn, mid) / 31e-6, dsrc=drift(up), dsnk=drift(dn),
                leak=f(z, mid) * 1e9, leakmax=float(np.abs(z[w]).max() * 1e9),
                vcn=float(pl['Xa.vcasn'][0]), vcp=float(pl['Xa.vcasp'][0]))


if __name__ == '__main__':
    jobs, key = {}, {}
    for name, ch in ROUNDS[sys.argv[1]].items():
        idac2.S.clear(); idac2.S.update(BASE); idac2.S.update(ch)
        for c in ('TT', 'SS', 'FF'):
            jobs['sz_%s_%s' % (name, c)] = netlist(c)
            key['sz_%s_%s' % (name, c)] = (name, c)
            if sys.argv[1] >= '4':
                import idac2_char as ch_
                s = ch_.head(c)
                for tag, a, b in (('full', 0, 31), ('neg', 0, -31), ('major', 15, 16)):
                    s += ch_.drive(tag, a, b) + 'VO%s (o%s 0) vsource dc=vsup/2\n' % (tag, tag)
                jobs['szt_%s_%s' % (name, c)] = ch_.numbers(s + 'save VOfull:p VOneg:p VOmajor:p\ntr tran stop=420n maxstep=0.2n errpreset=moderate\n', c)
    res = run_many(jobs)
    for j, pl in res.items():
        if j.startswith('szt_'):
            continue
        m = measure(pl[0])
        print('%-18s %s step src %5.1f snk %5.1f uA | drift src %5.1f snk %5.1f %% | leak mid %8.1f max %8.1f nA | vcasn %.2f vcasp %.2f idd %.0f'
              % (key[j] + (m['src'], m['snk'], m['dsrc'], m['dsnk'], m['leak'], m['leakmax'], m['vcn'], m['vcp'], -1e6 * float(pl[0]['VDD:p'][24]) - 1e6 * float(pl[0]['VOa:p'][24]))))
        tj = j.replace('sz_', 'szt_', 1)
        if tj in res:
            q, line = res[tj][0], []
            for tag in ('full', 'neg', 'major'):
                tm, i = q['time'], q['VO%s:p' % tag]
                i0, i1 = np.interp(299e-9, tm, i), np.interp(415e-9, tm, i)
                s = (tm > 299.5e-9) & (tm < 353.3e-9)
                late = np.where((tm > 300e-9) & (np.abs(i - i1) > 0.1 * max(abs(i1), abs(i1 - i0))))[0]
                line.append('%s %+.0f mV, 10%% in %.1f ns' % (tag, np.trapezoid((i - np.where(tm < 300e-9, i0, i1))[s], tm[s]) / 76.5e-12 * 1e3,
                                                             tm[late[-1]] * 1e9 - 300 if len(late) else 0))
            print('        ' + ' | '.join(line))
