"""2-stage version of the SRO-V (team diagram): same bias/tuning circuit, two delay cells with a stronger latch.
Picks the load capacitor, then sweeps bands and fine tuning at three corners. Runs points in parallel."""
import json, os
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import g90
from g90 import *
import sro

g90.REMOTE = '/dev/shm/dvd_pbl_g90'
R = 0.6


def netlist(corner, code, vc, cl):
    sro.S['r'] = R
    four = sro.RING
    body = sro.sro_v()
    two = 'S1 (n2 p2 p1 n1 x vdd 0) stage\nS2 (p1 n1 p2 n2 x vdd 0) stage\n'
    if cl:
        two += ''.join('CL%s (%s 0) capacitor c=%g\n' % (x, x, cl) for x in ('p1', 'n1', 'p2', 'n2'))
    body = body.replace(four, two)
    # only four ring nodes exist now: drop the other tap buffers, take the output from stage 2
    body = '\n'.join(s for s in body.split('\n') if not s.startswith(('TB4 ', 'TB5 ', 'TB6 ', 'TB7 ')))
    body = body.replace('(p3 ap) capacitor', '(p2 ap) capacitor').replace('(n3 an) capacitor', '(n2 an) capacitor')
    body = body.replace('p2 p4 x vdd)', 'p2o p4o x vdd)')
    t = header(corner) + body + 'VDD (vdd 0) vsource dc=vsup\nVC (vc 0) vsource dc=%g\n' % vc
    for k in range(5):
        t += 'VB%d (cb%d 0) vsource dc=%s\n' % (k, k, '0' if code >> k & 1 else 'vsup')
    t += 'IREF (iref 0) isource dc=10u\nX1 (vc cb4 cb3 cb2 cb1 cb0 iref ckp ckn q2 q4 x vdd) sro_v\n'
    t += 'ic X1.p1=0 X1.n1=0.6 X1.p2=0.1 X1.n2=0.5\nsave ckp X1.p1\ntr tran stop=40n maxstep=4p errpreset=moderate\n'
    return t


def point(a):
    corner, code, vc, cl = a
    pl = run('vco2_%s_%d_%d_%d' % (corner, code, vc * 100, cl * 1e15), netlist(corner, code, vc, cl))[0]
    f, fck = freq(pl, 'X1.p1', 20e-9) / 1e9, freq(pl, 'ckp', 20e-9) / 1e9
    k = pl['time'] > 20e-9
    return dict(corner=corner, code=code, vc=round(vc, 3), cl_fF=cl * 1e15, f_GHz=f, buffer_ok=bool(abs(f - fck) < 0.02),
                swing_V=float(pl['X1.p1'][k].max() - pl['X1.p1'][k].min()))


with ThreadPoolExecutor(4) as pool:
    # first sweep: 20 fF gave 2.06 GHz at TT but only 1.99 GHz maximum at SS, so a lighter load is used
    caps = (1.2e-14,)
    pick = list(pool.map(point, [('TT', 8, 0.6, c) for c in caps]))
    for r in pick:
        print(r, flush=True)
    good = [r for r in pick if r['f_GHz'] > 0]
    best = min(good, key=lambda r: abs(r['f_GHz'] - 2.5))
    cl = best['cl_fF'] * 1e-15
    jobs = [(c, code, 0.6 * CORNERS[c][2], cl) for c in ('TT', 'SS', 'FF') for code in (0, 8, 16, 24, 31)]
    jobs += [(c, 16, v * CORNERS[c][2], cl) for c in ('TT', 'SS', 'FF') for v in (0.35, 0.85)]
    rows = list(pool.map(point, jobs))
out = dict(latch_ratio=R, load_fF=cl * 1e15, selection=pick, sweep=rows)
fig, ax = plt.subplots(figsize=(6, 3.8))
for c, col in (('TT', 'tab:blue'), ('SS', 'tab:red'), ('FF', 'tab:green')):
    mid = round(0.6 * CORNERS[c][2], 3)
    pts = sorted((r['code'], r['f_GHz']) for r in rows if r['corner'] == c and r['vc'] == mid)
    lo, hi = [r['f_GHz'] for r in rows if r['corner'] == c and r['code'] == 16 and r['vc'] != mid]
    out['kvco_MHz_per_V_' + c] = (hi - lo) * 1000 / (0.5 * CORNERS[c][2])
    out['range_GHz_' + c] = (pts[0][1], pts[-1][1])
    ax.plot(*zip(*pts), 'o-', color=col, label=c)
    print(c, 'range %.2f-%.2f GHz, Kvco %.0f MHz/V' % (pts[0][1], pts[-1][1], out['kvco_MHz_per_V_' + c]))
ax.axhline(2.4, ls='--', color='k', lw=0.8)
ax.set(xlabel='coarse code', ylabel='GHz', title='2-stage SRO-V, %.0f fF load' % (cl * 1e15))
ax.legend()
ax.grid(alpha=.3)
fig.tight_layout()
fig.savefig(os.path.join(ROOT, 'figures', 'vco2_tuning.png'), dpi=130)
json.dump(out, open(os.path.join(ROOT, 'results', 'vco2.json'), 'w'), indent=1)
