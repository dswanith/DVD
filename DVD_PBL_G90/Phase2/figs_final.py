"""Figures of the final DAC for the Phase 2 slides and report -> Phase2/final_fig/."""
import json, os, shutil, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, 'final_fig'); os.makedirs(OUT, exist_ok=True)
R = lambda f: os.path.join(ROOT, 'results', f)
csv = lambda f: np.loadtxt(R(f), delimiter=',', skiprows=1)
C = (('TT', 'typical', '#1f5fbf'), ('SS', 'slow', '#c0392b'), ('FF', 'fast', '#2e8b57'))
plt.rcParams.update({'font.size': 9, 'axes.grid': True, 'grid.alpha': .3})


def save(f, n):
    f.tight_layout(); f.savefig(os.path.join(OUT, n), dpi=170); plt.close(f)


# transfer, step error, straight-line error (same definition as idac2_char: best-fit line of each polarity)
f, a = plt.subplots(1, 3, figsize=(11, 3.4)); chk = json.load(open(R('idac2_dc.json')))
for c, n, k in C:
    d = csv('idac2_codes_%s.csv' % c); x, y = d[:, 0], d[:, 1]
    a[0].plot(x, y / 1000, color=k, label=n)
    for s in (1, -1):
        m = x * s >= 0; o = np.argsort(np.abs(x[m])); q = np.abs(x[m][o]); i = np.abs(y[m][o] - y[x == 0][0])
        lsb = (q * i).sum() / (q * q).sum(); e = (i[1:] - np.polyval(np.polyfit(q[1:], i[1:], 1), q[1:])) / lsb
        a[1].plot(q[1:] * s, np.diff(i) / lsb - 1, color=k); a[2].plot(q[1:] * s, e, color=k)
        w = chk[c]['source' if s > 0 else 'sink']
        print(c, s, 'lsb %.2f (%.2f) dnl %.4f (%.4f) inl %.4f (%.4f)' % (lsb, w['lsb_uA'], abs(np.diff(i) / lsb - 1).max(), w['dnl'], abs(e).max(), w['inl']))
a[0].set(xlabel='code', ylabel='output current (mA)', title='Transfer'); a[0].legend()
a[1].set(xlabel='code', ylabel='LSB', title='Step error (DNL)'); a[2].set(xlabel='code', ylabel='LSB', title='Straight-line error (INL)')
save(f, 'transfer.png')

# current against output voltage, source and sink
f, a = plt.subplots(1, 2, figsize=(10, 3.5))
for c, n, k in C:
    d = csv('idac2_range_%s.csv' % c)
    for j, col in ((0, 1), (1, 5)):
        a[j].plot(d[:, 0], 100 * (d[:, col] / np.interp(d[-1, 0] / 2, d[:, 0], d[:, col]) - 1), color=k, label=n)
for x, s in zip(a, ('Source, code +31', 'Sink, code -31')):
    x.axvspan(.3, .9, color='k', alpha=.06); x.axhline(-10, color='k', lw=.7, ls=':'); x.axhline(10, color='k', lw=.7, ls=':')
    x.set(xlim=(.1, 1.1), ylim=(-25, 15), xlabel='output voltage (V)', ylabel='change of current (%)', title=s); x.legend(fontsize=8)
save(f, 'compliance.png')

for s, d in (('figures/idac2_steps.png', 'steps.png'), ('figures/idac2_mc.png', 'mc.png'), ('figures/closed_loop.png', 'closed_loop.png'),
             ('schematics/sch_idac_bit.png', 'sch_bit.png'), ('schematics/sch_idac_bias.png', 'sch_bias.png'), ('schematics/sch_idac_top.png', 'sch_top.png'),
             ('screenshots/lay_idac_top_wide.png', 'lay_top.png'), ('screenshots/lay_idac_top_zoom.png', 'lay_zoom.png'),
             ('openroad/results/idac_ctrl/final_routing.webp.png', 'routing.png'),
             ('IDAC_report/fig/f1_context.png', 'context.png'), ('IDAC_report/fig/f2_ctrl.png', 'ctrl.png'), ('IDAC_report/fig/f3_core.png', 'core.png')):
    shutil.copyfile(os.path.join(ROOT, s), os.path.join(OUT, d))
