"""Full check of the final DAC at three corners: codes, output range, enable off, floating inputs, steps, skew, kick,
start-up, input capacitance. All netlists go to the VM in one batch. usage: idac2_char.py dc|tran|mc"""
import json, os, re, sys
import numpy as np
import idac2
from g90 import *

C = ('TT', 'SS', 'FF')
VS = {c: CORNERS[c][2] * VDD for c in C}
CLOAD = 76.5e-12


def head(c):
    return header(c) + 'parameters vout=vsup/2 code=0\n' + idac2.core() + 'VDD (vdd 0) vsource dc=vsup\n'


def drive(tag, a, b, t0=300e-9, skew=0.0, en='dc=vsup'):
    """Inputs step from code a to code b at t0; the falling side is late by `skew`."""
    t = 'IR%s (vdd ir%s) isource dc=15u\nVE%s (en%s 0) vsource %s\n' % ((tag,) * 4 + (en,))
    bits = []
    for side, s in (('up', 1), ('dn', -1)):
        for k in range(4, -1, -1):
            net = '%s%d%s' % (side, k, tag)
            v0, v1 = (int(x * s > 0 and abs(x) >> k & 1) for x in (a, b))
            d = t0 + (skew if v0 > v1 else 0)
            t += 'V%s (%s 0) vsource type=pwl wave=[0 vsup*%d %g vsup*%d %g vsup*%d]\n' % (net, net, v0, d, v0, d + 50e-12, v1)
            bits.append(net)
    return t + 'X%s (%s en%s ir%s o%s vdd) idac_top\n' % (tag, ' '.join(bits), tag, tag, tag)


def numbers(text, c):
    """Spectre accepts only plain numbers inside wave=[...]."""
    v = '%g' % VS[c]
    return '\n'.join(s.replace('vsup*0', '0').replace('vsup*1', v).replace('vsup', v) if 'wave=[' in s else s for s in text.split('\n'))


def save(name, new):
    path = os.path.join(ROOT, 'results', name)
    json.dump(new, open(path, 'w'), indent=1)
    print(name, json.dumps(new, indent=1))


def dc():
    jobs = {}
    for c in C:
        jobs['id2_codes_' + c] = head(c) + idac2.copy('a', 'code', 'oa') + ('VO (oa 0) vsource dc=vout\nsave VO:p VDD:p\n'
                                 'sw dc param=code start=-31 stop=31 step=1\n')
        t, sv = head(c), []
        for tag, code in (('a', 31), ('b', 1), ('c', 0), ('d', -1), ('e', -31)):
            t += idac2.copy(tag, str(code), 'o' + tag) + 'VO%s (o%s 0) vsource dc=vout\n' % (tag, tag)
            sv.append('VO%s:p' % tag)
        jobs['id2_range_' + c] = t + 'save %s\nsw dc param=vout start=0 stop=%g step=%g\n' % (' '.join(sv), VS[c], VS[c] / 48)
        # supply current: enabled at code 0; disabled; and with every input left floating (1 Tohm for a DC path)
        t = header(c) + 'parameters vout=vsup/2 code=0\n' + idac2.core()
        t += 'VA (vdd 0) vsource dc=vsup\n' + idac2.copy('a', '0', 'oa') + 'VOa (oa 0) vsource dc=vout\n'
        off = idac2.copy('b', '0', 'ob', '0').replace(' vdd) idac_top', ' vddb) idac_top').replace('IRb (vdd ', 'IRb (irx ')
        t += 'VB (vddb 0) vsource dc=vsup\nVX (irx 0) vsource dc=vsup\nRX (irb 0) resistor r=1M\n' + off + 'VOb (ob 0) vsource dc=vout\n'
        pins = ['f%d' % k for k in range(11)]
        t += 'VC (vddc 0) vsource dc=vsup\n' + ''.join('R%s (%s 0) resistor r=1T\n' % (x, x) for x in pins)
        t += 'Xc (%s irc oc vddc) idac_top\nRIC (irc 0) resistor r=1M\nVOc (oc 0) vsource dc=vout\n' % ' '.join(pins)
        jobs['id2_off_' + c] = t + 'save VA:p VB:p VC:p VOb:p VOc:p f0 f10\nsw dc param=vout start=0.3 stop=0.9 step=0.1\n'
    r = run_many(jobs)
    out = {}
    from idac import metrics
    for c in C:
        pl = r['id2_codes_' + c][0]
        x = [k for k in pl if ':p' not in k][0]
        m = metrics(pl[x], pl['VO:p'])
        pl = r['id2_range_' + c][0]
        x = [k for k in pl if ':p' not in k][0]
        v = pl[x]
        w = (v > 0.299) & (v < 0.901)
        i = {k: pl['VO%s:p' % t] for k, t in ((31, 'a'), (1, 'b'), (0, 'c'), (-1, 'd'), (-31, 'e'))}
        mid = lambda q: float(np.interp(VS[c] / 2, v, q))
        m['drift_pct'] = {str(k): float(np.abs(i[k][w] / mid(i[k]) - 1).max() * 100) for k in (31, 1, -1, -31)}
        m['leak_mid_nA'], m['leak_max_nA'] = abs(mid(i[0])) * 1e9, float(np.abs(i[0][w]).max() * 1e9)
        m['wrong_sign_uA'] = float(max(0, *[(-i[k] * np.sign(k)).max() * 1e6 for k in (31, 1, -1, -31)]))
        pl = r['id2_off_' + c][0]
        m['idd_on_uA'] = float(-pl['VA:p'].mean() * 1e6)
        m['idd_off_nA'] = float(-pl['VB:p'].mean() * 1e9)
        m['idd_float_nA'] = float(-pl['VC:p'].mean() * 1e9)
        m['leak_off_nA'] = float(np.abs(pl['VOb:p']).max() * 1e9)
        m['leak_float_nA'] = float(np.abs(pl['VOc:p']).max() * 1e9)
        m['float_pin_mV'] = float(pl['f0'].max() * 1e3)
        out[c] = m
        np.savetxt(os.path.join(ROOT, 'results', 'idac2_range_%s.csv' % c), np.c_[v, i[31] * 1e6, i[1] * 1e6, i[0] * 1e6, i[-1] * 1e6, i[-31] * 1e6],
                   delimiter=',', header='vout_V,code31_uA,code1,code0,code-1,code-31', comments='')
        pl = r['id2_codes_' + c][0]
        np.savetxt(os.path.join(ROOT, 'results', 'idac2_codes_%s.csv' % c), np.c_[pl[[k for k in pl if ':p' not in k][0]], pl['VO:p'] * 1e6],
                   delimiter=',', header='code,current_uA', comments='')
    save('idac2_dc.json', out)


STEPS = [('full', 0, 31, 0), ('major', 15, 16, 0), ('flip', 31, -31, 0), ('flip_skew', 31, -31, 100e-12), ('off', 31, 0, 0), ('one', 0, 1, 0)]


def tran():
    jobs = {}
    for c in C:
        t = head(c)
        for tag, a, b, skew in STEPS:
            t += drive(tag, a, b, skew=skew) + 'VO%s (o%s 0) vsource dc=vsup/2\n' % (tag, tag)
        jobs['id2_step_' + c] = t + 'save %s Vup4full:p Xfull.vcasn Xfull.vcasp\ntr tran start=0 stop=420n maxstep=0.1n errpreset=moderate\n' % ' '.join('VO%s:p' % s[0] for s in STEPS)
        # enable: start-up time, then turn-off kick on the real loop capacitance
        t = head(c) + drive('s', 1, 1, en='type=pwl wave=[0 0 100n 0 100.1n vsup]') + 'VOs (os 0) vsource dc=vsup/2\n'
        t += drive('k', 0, 0, en='type=pwl wave=[0 vsup 1200n vsup 1200.1n 0]') + 'CK (ok 0) capacitor c=76.5p\n'
        t += 'ic ok=%g\nsave VOs:p ok\ntr tran stop=1400n maxstep=0.5n errpreset=moderate\n' % (VS[c] / 2)
        jobs['id2_enable_' + c] = t
    r = run_many({k: numbers(x, k[-2:]) for k, x in jobs.items()})
    out = {}
    lsb = json.load(open(os.path.join(ROOT, 'results', 'idac2_dc.json')))
    for c in C:
        pl, m = r['id2_step_' + c][0], {}
        tm = pl['time']
        k = tm > 295e-9
        cols = [tm[k] * 1e9 - 300]
        for tag, a, b, skew in STEPS:
            i = pl['VO%s:p' % tag]
            i0, i1 = float(np.interp(299e-9, tm, i)), float(np.interp(415e-9, tm, i))
            q = tm >= 300e-9
            big = max(abs(i1 - i0), 1e-9)
            late = np.where(q & (np.abs(i - i1) > 0.1 * big))[0]
            ideal = np.where(tm < 300e-9, i0, i1)
            s = (tm > 299.5e-9) & (tm < 353.3e-9)
            m[tag] = dict(settle_10pct_ns=float(tm[late[-1]] * 1e9 - 300) if len(late) else 0.0,
                          peak_over_pct=float(max(0, ((i[q] - i1) * np.sign(i1 - i0)).max()) / big * 100),
                          error_mV_on_76p5=float(np.trapezoid((i - ideal)[s], tm[s]) / CLOAD * 1e3))
            cols.append(i[k] * 1e6)
        np.savetxt(os.path.join(ROOT, 'results', 'idac2_steps_%s.csv' % c), np.column_stack(cols), delimiter=',',
                   header='time_ns,' + ','.join(s[0] for s in STEPS), comments='')
        for nm in ('vcasn', 'vcasp'):
            b = pl['Xfull.' + nm]
            m[nm + '_move_mV'] = float(np.abs(b[tm > 300e-9] - np.interp(299e-9, tm, b)).max() * 1e3)
        pl = r['id2_enable_' + c][0]
        tm, i = pl['time'], pl['VOs:p']
        end = i[-1]
        late = np.where((tm > 100e-9) & (np.abs(i / end - 1) > 0.01))[0]
        m['startup_1pct_ns'] = float(tm[late[-1]] * 1e9 - 100)
        v = pl['ok']
        drift = np.interp(1199e-9, tm, v)
        m['off_kick_mV'] = float(np.abs(v[tm > 1200e-9] - drift).max() * 1e3)
        pl = r['id2_step_' + c][0]
        tm, q = pl['time'], -pl['Vup4full:p']
        s = (tm > 299.9e-9) & (tm < 301e-9)
        static = np.interp(302e-9, tm, q)
        m['input_cap_fF'] = float(np.trapezoid((q - static)[s], tm[s]) / VS[c] * 1e15)
        out[c] = m
    save('idac2_tran.json', out)


def mc():
    t = head('TT') + idac2.copy('a', 'code', 'oa') + 'VO (oa 0) vsource dc=vout\nsave VO:p\n'
    lines, inside = [], False
    for line in t.split('\n'):
        if re.search(r' gpdk090_[np]mos1v(_hvt)? ', line):
            line += ' simM=%s' % re.search(r' m=(\S+)', line)[1]      # mismatch scales with the real finger count
        if line.startswith(('subckt idac_unit_n ', 'subckt idac_unit_p ')):
            lines += [line, 'parameters mm=1']
            inside = True
            continue
        if line.startswith('ends idac_unit_'):
            inside = False
        if inside:
            line = re.sub(r'simM=(\S+)', r'simM=\1*mm', line)
        lines.append(re.sub(r'^(U[NP]\d .*) m=(\d+)$', r'\1 m=\2 mm=\2', line))
    base = '\n'.join(lines)
    jobs = {'id2_mc_%d' % s: base + ('mc montecarlo numruns=50 seed=%d variations=mismatch savefamilyplots=yes donominal=no {\n'
                                    'sw dc param=code start=-31 stop=31 step=1\n}\n' % (2026 + s)) for s in range(4)}
    from idac import metrics
    res = []
    for pls in run_many(jobs).values():
        for pl in pls:
            if 'VO:p' in pl and len(pl['VO:p']) == 63:
                res.append(metrics(pl[[k for k in pl if ':p' not in k][0]], pl['VO:p']))
    out = dict(runs=len(res))
    for side in ('source', 'sink'):
        for k in ('lsb_uA', 'dnl', 'inl'):
            x = np.array([q[side][k] for q in res])
            out['%s_%s' % (side, k)] = dict(mean=float(x.mean()), sigma=float(x.std(ddof=1)), min=float(x.min()), max=float(x.max()), raw=x.tolist())
        out[side + '_monotonic_pct'] = 100.0 * float(np.mean([q[side]['monotonic'] for q in res]))
    x = np.array([200 * (q['source']['lsb_uA'] - q['sink']['lsb_uA']) / (q['source']['lsb_uA'] + q['sink']['lsb_uA']) for q in res])
    out['mismatch_pct'] = dict(mean=float(x.mean()), sigma=float(x.std(ddof=1)), min=float(x.min()), max=float(x.max()), raw=x.tolist())
    json.dump(out, open(os.path.join(ROOT, 'results', 'idac2_mc.json'), 'w'), indent=1)
    for k, v in out.items():
        print(k, {a: round(b, 3) for a, b in v.items() if a != 'raw'} if isinstance(v, dict) else v)


if __name__ == '__main__':
    dict(dc=dc, tran=tran, mc=mc)[sys.argv[1]]()
