"""Plots of the final DAC from its saved results, next to the first version."""
import json, os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from g90 import ROOT
R = lambda f: os.path.join(ROOT, 'results', f)
C = (('TT', 'typical', '#1f5fbf'), ('SS', 'slow', '#c0392b'), ('FF', 'fast', '#2e8b57'))
csv = lambda f: np.loadtxt(R(f), delimiter=',', skiprows=1)
plt.rcParams.update({'font.size': 9, 'axes.grid': True, 'grid.alpha': .3})


def save(f, n):
    f.tight_layout(); f.savefig(os.path.join(ROOT, 'figures', n), dpi=150); plt.close(f)


f, a = plt.subplots(1, 2, figsize=(9.5, 3.5))
old = json.load(open(R('idac.json')))
for c, n, k in C:
    d = csv('idac2_codes_%s.csv' % c); a[0].plot(d[:, 0], d[:, 1] / 1000, color=k, label=n)
    d = csv('idac2_range_%s.csv' % c); mid = np.interp(d[-1, 0] / 2, d[:, 0], d[:, 1])
    a[1].plot(d[:, 0], 100 * (d[:, 1] / mid - 1), color=k, label=n + ', final')
    q = old[c]['compliance']['31']; v, i = np.array(q['v']), np.array(q['i_uA'])
    a[1].plot(v, 100 * (i / np.interp(.6, v, i) - 1), '--', color=k, lw=1, label=n + ', first version')
a[0].set(xlabel='code', ylabel='output current (mA)', title='Transfer, all 63 codes'); a[0].legend()
a[1].axvspan(.3, .9, color='k', alpha=.06); a[1].set(xlim=(.2, 1.0), ylim=(-25, 8), xlabel='output voltage (V)', ylabel='change of source current (%)', title='Source current against output voltage, code 31')
a[1].axhline(-10, color='k', lw=.7, ls=':'); a[1].legend(fontsize=7)
save(f, 'idac2_static.png')

f, a = plt.subplots(1, 3, figsize=(11, 3.3))
for c, n, k in C:
    d = csv('idac2_steps_%s.csv' % c)
    a[0].plot(d[:, 0], d[:, 1] / 1000, color=k, label=n); a[1].plot(d[:, 0], d[:, 2], color=k)
    o = csv('idac_step_%s_0_to_31.csv' % c); a[2].plot(o[:, 0] - 20, o[:, 1] / 1000, '--', color=k, lw=1)
    a[2].plot(d[:, 0], d[:, 1] / 1000, color=k)
a[0].set(xlim=(-3, 55), xlabel='ns', ylabel='mA', title='Code 0 to 31'); a[0].legend(); a[1].set(xlim=(-2, 20), xlabel='ns', ylabel='uA', title='Code 15 to 16')
a[2].set(xlim=(-3, 55), xlabel='ns', ylabel='mA', title='Final (solid), first version (dashed)')
save(f, 'idac2_steps.png')

f, a = plt.subplots(1, 3, figsize=(11, 3.1))
m, o = json.load(open(R('idac2_mc.json'))), json.load(open(R('mc_idac.json')))
for x, s, t in ((a[0], 'source_lsb_uA', 'source step (uA)'), (a[1], 'sink_lsb_uA', 'sink step (uA)')):
    b = np.arange(52, 73, 1.0)
    if 'raw' in o and s in o['raw']:
        x.hist(o['raw'][s], b, histtype='step', color='grey', density=True, label='first version')
    x.hist(m[s]['raw'], b, color='#1f5fbf', alpha=.75, density=True, label='final'); x.axvspan(57, 63, color='g', alpha=.08); x.set_title(t); x.legend(fontsize=7)
a[2].hist(m['sink_dnl']['raw'], 20, color='#1f5fbf'); a[2].set_title('worst DNL, sink (LSB)')
save(f, 'idac2_mc.png')
