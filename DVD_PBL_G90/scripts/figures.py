"""Result plots (from the saved simulation results only) into figures/."""
import json, os, re
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from g90 import ROOT

R = lambda f: os.path.join(ROOT, 'results', f)
OUT = os.path.join(ROOT, 'figures')
os.makedirs(OUT, exist_ok=True)
COL = {'TT': 'tab:blue', 'SS': 'tab:red', 'FF': 'tab:green'}
NAME = {'TT': 'typical', 'SS': 'slow', 'FF': 'fast'}


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, name), dpi=130)
    plt.close(fig)
    print('figures/' + name)


rows = [(m[1], int(m[2]), float(m[3]), float(m[4])) for m in
        re.finditer(r'^(\w\w) code=\s*(\d+) vc=([\d.]+) f=([\d.]+)', open(R('sro_sweep.txt')).read(), re.M)]
fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
MID = {'TT': 0.6, 'SS': 0.54, 'FF': 0.66}   # half of each corner's supply
for c in COL:
    band = sorted((r[1], r[3]) for r in rows if r[0] == c and abs(r[2] - MID[c]) < 1e-6)
    ax[0].plot(*zip(*band), 'o-', color=COL[c], label=NAME[c])
    codes = [r[1] for r in rows if r[0] == c and abs(r[2] - MID[c]) > 1e-6]
    if codes:
        k = max(set(codes), key=codes.count)
        fine = sorted((r[2], r[3] * 1000) for r in rows if r[0] == c and r[1] == k)
        v, f = map(np.array, zip(*fine))
        ax[1].plot(v, f - np.interp(MID[c], v, f), 'o-', color=COL[c], label='%s, band %d' % (NAME[c], k))
ax[0].axhline(2.4, ls='--', color='k', lw=0.8)
ax[0].set(xlabel='coarse code', ylabel='frequency (GHz)', title='Oscillator bands (VCTRL = half supply)')
ax[1].set(xlabel='VCTRL (V)', ylabel='change from mid-supply (MHz)', title='Fine tuning')
for a in ax:
    a.grid(alpha=.3)
    a.legend(fontsize=8)
save(fig, 'osc_tuning.png')

p = json.load(open(R('pnoise.json')))
fig, ax = plt.subplots(figsize=(5.5, 3.5))
ax.semilogx(p['offsets_Hz'], p['L_dBc_Hz'])
ax.set(xlabel='offset (Hz)', ylabel='L (dBc/Hz)', title='Phase noise at %.2f GHz, typical' % p['f0_GHz'])
ax.grid(alpha=.3, which='both')
save(fig, 'osc_phase_noise.png')

t = json.load(open(R('tdc.json')))
fig, ax = plt.subplots(figsize=(5.5, 3.5))
for c in COL:
    cur, f, _ = zip(*t['fi_' + c])
    ax.plot(np.array(cur) * 1e6, np.array(f) / 1e6, 'o-', color=COL[c], label=NAME[c])
for y in (634.5, 1269):
    ax.axhline(y, ls='--', color='k', lw=0.8)
ax.set(xlabel='ring current (uA)', ylabel='frequency (MHz)', title='TDC ring (dashed: the two target frequencies)')
ax.grid(alpha=.3)
ax.legend(fontsize=8)
save(fig, 'tdc_ring.png')

d = json.load(open(R('idac.json')))
fig, ax = plt.subplots(1, 2, figsize=(10, 3.5), sharey=True)
for a, code, title in ((ax[0], '31', 'source, code +31'), (ax[1], '-31', 'sink, code -31')):
    for c in COL:
        q = d[c]['compliance'][code]
        a.plot(q['v'], q['i_uA'], color=COL[c], label=NAME[c])
    a.axvspan(0.3, 0.9, color='k', alpha=.06)
    a.set(xlabel='output voltage (V)', title='IDAC ' + title)
    a.grid(alpha=.3)
ax[0].set_ylabel('current (uA)')
ax[0].legend(fontsize=8)
save(fig, 'idac_compliance.png')

fig, ax = plt.subplots(2, 3, figsize=(11, 5.5), sharex='col')
for k, c in enumerate(('TT', 'SS', 'FF')):
    L = json.load(open(R('loop_%s.json' % c)))
    tr = np.array(L['trace'])
    v = np.loadtxt(R('loop_%s_vctrl.csv' % c), delimiter=',', skiprows=1)
    ax[0, k].plot(tr[:, 0], tr[:, 1], color=COL[c])
    ax[0, k].axhline(2400, ls='--', color='k', lw=0.8)
    ax[0, k].set(title='%s corner' % NAME[c], ylim=(2380, 2420))
    ax[1, k].plot(v[:, 0], v[:, 1], color=COL[c], lw=0.8)
    ax[1, k].set(xlabel='time (us)', ylim=(0, 0.9))
    for a in ax[:, k]:
        a.grid(alpha=.3)
        if L['handover_us']:
            a.axvline(L['handover_us'], color='grey', ls=':')
ax[0, 0].set_ylabel('frequency (MHz)')
ax[1, 0].set_ylabel('VCTRL (V)')
fig.suptitle('Transistor-level closed loop: frequency lock, handover (dotted), sub-sampling lock')
save(fig, 'closed_loop.png')
