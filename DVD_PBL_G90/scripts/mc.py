"""Monte Carlo (device mismatch only, TT, 27 C) on IDAC, TDC ring, sense-amp flip-flop and oscillator.
usage: mc.py idac|tdc|saff|osc [runs]"""
import json, os, re, sys
import numpy as np
import g90
from g90 import *
import idac, tdc, sro, extra

g90.REMOTE = '/dev/shm/dvd_pbl_g90'     # the VM disk is nearly full; use its RAM disk


def with_simm(netlist):
    """gpdk090 scales mismatch with simM, not with m: give every transistor its real finger count."""
    out = []
    for line in netlist.split('\n'):
        if re.search(r' gpdk090_[np]mos1v ', line):
            line += ' simM=%s' % re.search(r' m=(\S+)', line)[1]
        out.append(line)
    return '\n'.join(out)


def montecarlo(name, netlist, analysis, runs):
    t = with_simm(netlist) + ('mc montecarlo numruns=%d seed=2026 variations=mismatch savefamilyplots=yes '
                              'donominal=no {\n%s}\n' % (runs, analysis))
    return g90.run(name, t)


def stats(x):
    x = np.asarray(x, float)
    return dict(n=len(x), mean=float(x.mean()), sigma=float(x.std(ddof=1)), min=float(x.min()), max=float(x.max()))


def do_idac(runs):
    t = idac.tb('TT', 15e3, '')
    # unit cells are placed 2^k times: pass that count into the transistor mismatch too
    for u in ('unit_n', 'unit_p'):
        t = t.replace('subckt %s (' % u, 'subckt %s (' % u, 1)
    lines, inside = [], False
    for line in with_simm(t).split('\n'):
        if line.startswith(('subckt unit_n ', 'subckt unit_p ')):
            lines += [line, 'parameters mm=1']
            inside = True
            continue
        if line.startswith('ends unit_'):
            inside = False
        if inside:
            line = re.sub(r'simM=(\S+)', r'simM=\1*mm', line)
        line = re.sub(r'^(U[NP]\d .*) m=(\d+)$', r'\1 m=\2 mm=\2', line)
        lines.append(line)
    t = '\n'.join(lines)
    t += ('mc montecarlo numruns=%d seed=2026 variations=mismatch savefamilyplots=yes donominal=no {\n'
          'sw dc param=code start=-31 stop=31 step=1\n}\n' % runs)
    res = []
    for pl in g90.run('mc_idac', t):
        if 'VOUT:p' not in pl or len(pl['VOUT:p']) != 63:
            continue
        x = [k for k in pl if k != 'VOUT:p'][0]
        res.append(idac.metrics(pl[x], pl['VOUT:p']))
    out = {}
    for side in ('source', 'sink'):
        for k in ('lsb_uA', 'dnl', 'inl'):
            out['%s_%s' % (side, k)] = stats([r[side][k] for r in res])
        out[side + '_monotonic_pct'] = 100.0 * np.mean([r[side]['monotonic'] for r in res])
    out['raw'] = {s + '_' + k: [r[s][k] for r in res] for s in ('source', 'sink') for k in ('lsb_uA', 'dnl', 'inl')}
    out['mismatch_pct'] = stats([200 * (r['source']['lsb_uA'] - r['sink']['lsb_uA']) /
                                 (r['source']['lsb_uA'] + r['sink']['lsb_uA']) for r in res])
    return out


def do_tdc(runs):
    d = json.load(open(os.path.join(ROOT, 'results', 'tdc.json')))
    il = d['trim']['il_uA'] * 1e-6
    ih = il + d['trim']['di_uA'] * 1e-6
    out = {}
    for label, cur in (('f_low', il), ('f_high', ih)):
        t = header('TT') + tdc.cells() + 'VDD (vdd 0) vsource dc=vsup\n'
        t += 'I0 (vdd xt) isource dc=%g\nX0 (xt %s vdd) ring7\nic X0.r1=0\nsave t1\n' % (cur, tdc.TAPS)
        pls = montecarlo('mc_' + label, t, 'tr tran stop=40n maxstep=5p errpreset=moderate\n', runs)
        f = [freq(pl, 't1', 15e-9, 0.6) / 1e6 for pl in pls if 't1' in pl]
        out[label + '_MHz'] = stats(f)
        out[label + '_dead'] = int(sum(v == 0 for v in f))
    return out


def do_saff(runs):
    t = header('TT') + 'VDD (vdd 0) vsource dc=vsup\n' + extra.saff_cell()
    t += 'VCK (ck 0) vsource type=pulse val0=0 val1=vsup delay=1n period=4n width=1.98n rise=20p fall=20p\n'
    t += 'VD (d 0) vsource type=pulse val0=0 val1=vsup period=8n width=3.98n rise=20p fall=20p\n'
    t += 'VDB (db 0) vsource type=pulse val0=vsup val1=0 period=8n width=3.98n rise=20p fall=20p\n'
    t += 'X1 (d db ck q qb vdd) saff\nsave d ck q\n'
    ok, delay = [], []
    for pl in montecarlo('mc_saff', t, 'tr tran stop=34n maxstep=5p\n', runs):
        if 'q' not in pl:
            continue
        tm, good, worst = pl['time'], True, 0.0
        for edge in crossings(tm, pl['ck'], 0.6):
            if edge < 2e-9:
                continue
            want = np.interp(edge - 0.1e-9, tm, pl['d']) > 0.6
            good &= bool((np.interp(edge + 1.5e-9, tm, pl['q']) > 0.6) == want)
            hit = np.where((tm > edge) & (tm < edge + 1.5e-9) & ((pl['q'] > 0.6) == want))[0]
            if len(hit):
                worst = max(worst, (tm[hit[0]] - edge) * 1e12)
        ok.append(good)
        delay.append(worst)
    return dict(pass_pct=100.0 * np.mean(ok), ck_to_q_ps=stats(delay))


def do_osc(runs):
    t = sro.tb('TT', 7, 0.6)
    t = t[:t.index('save ckp')] + 'save p2 ckp\n'
    pls = montecarlo('mc_osc', t, 'tr tran stop=40n maxstep=4p errpreset=moderate\n', runs)
    f = [freq(pl, 'p2', 20e-9) / 1e9 for pl in pls if 'p2' in pl]
    ck = [freq(pl, 'ckp', 20e-9) / 1e9 for pl in pls if 'ckp' in pl]
    return dict(f_GHz=stats(f), dead=int(sum(v == 0 for v in f)), buffer_fail=int(sum(abs(a - b) > 0.02 for a, b in zip(f, ck))))


if __name__ == '__main__':
    what, runs = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 100
    r = {'idac': do_idac, 'tdc': do_tdc, 'saff': do_saff, 'osc': do_osc}[what](runs)
    print(what, json.dumps(r, indent=1))
    json.dump(r, open(os.path.join(ROOT, 'results', 'mc_%s.json' % what), 'w'), indent=1)
