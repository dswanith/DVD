"""Figures for the IDAC and IDAC-controller team report -> IDAC_report/fig/."""
import json, os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from g90 import ROOT

R = lambda f: os.path.join(ROOT, 'results', f)
OUT = os.path.join(ROOT, 'IDAC_report', 'fig')
os.makedirs(OUT, exist_ok=True)
COL = {'TT': 'tab:blue', 'SS': 'tab:red', 'FF': 'tab:green'}
NAME = {'TT': 'typical', 'SS': 'slow', 'FF': 'fast'}


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=140, bbox_inches='tight')
    plt.close(fig)
    print('fig/' + name)


def box(ax, x, y, w, h, text, fc='#ffffff', ec='#555555', lw=1.2, fs=9, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.02,rounding_size=0.08', fc=fc, ec=ec, lw=lw))
    ax.text(x + w / 2, y + h / 2, text, ha='center', va='center', fontsize=fs, fontweight='bold' if bold else 'normal')


def arrow(ax, p, q, text='', color='#333333', style='-|>', dashed=False, fs=8, dy=0.12, ha='center'):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=11, color=color, lw=1.2,
                                 linestyle='--' if dashed else '-'))
    if text:
        ax.text((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + dy, text, ha=ha, fontsize=fs, color=color)


def canvas(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis('off')
    return fig, ax


# ---- 1. where the two blocks sit ----
fig, ax = canvas(12.4, 4.4)
box(ax, 0.2, 2.8, 1.8, 1.0, 'SRO TDC\n+ readout', fs=9)
box(ax, 2.8, 2.7, 2.4, 1.2, 'idac_ctrl\n(digital, Verilog)', '#dde8fa', '#1f5fbf', 2, 10, True)
box(ax, 6.2, 2.7, 2.4, 1.2, 'idac_core\n(analog, 90 nm)\n+/-31 x 60 uA', '#dff1e3', '#1d7a35', 2, 10, True)
box(ax, 9.3, 2.8, 1.4, 1.0, 'loop filter\n76.5 pF', fs=9)
box(ax, 11.0, 2.8, 1.2, 1.0, 'VCO\n2.4 GHz', fs=9)
box(ax, 2.8, 0.8, 2.4, 0.9, 'handover FSM\n+ lock detect', fs=9)
box(ax, 11.0, 0.8, 1.2, 0.9, 'divide\nby 32', fs=9)
arrow(ax, (2.0, 3.3), (2.8, 3.3), 'code,\nvalid', dy=0.1)
arrow(ax, (5.2, 3.3), (6.2, 3.3), 'up, dn\nidac_en', dy=0.1)
arrow(ax, (8.6, 3.3), (9.3, 3.3), 'IOUT', dy=0.1)
arrow(ax, (10.7, 3.3), (11.0, 3.3), '', dy=0.1)
ax.text(10.0, 4.0, 'VCTRL', ha='center', fontsize=8)
arrow(ax, (11.6, 2.8), (11.6, 1.7), '')
ax.plot([11.0, 1.1, 1.1], [1.25, 1.25, 2.8], color='#333333', lw=1.2)
arrow(ax, (1.1, 2.4), (1.1, 2.8), '')
ax.text(6.0, 0.5,'F_DIV = 75 MHz clocks the whole digital side; one update every 4 periods (53.3 ns)', ha='center', fontsize=8, color='#444')
arrow(ax, (3.2, 1.7), (3.2, 2.7), '', '#1f5fbf', dashed=True)
arrow(ax, (4.6, 2.7), (4.6, 1.7), '', '#1f5fbf', dashed=True)
ax.text(3.1, 2.1, 'fll_en,\nbias_on', ha='right', fontsize=8, color='#1f5fbf')
ax.text(4.7, 2.1, 'idle, status', ha='left', fontsize=8, color='#1f5fbf')
ax.set_title('Figure 1. Where the two blocks sit in the frequency-locked loop', fontsize=10)
save(fig, 'f1_context.png')

# ---- 2. inside idac_ctrl ----
fig, ax = canvas(10.5, 5.0)
ax.add_patch(FancyBboxPatch((0.1, 0.1), 10.3, 4.6, boxstyle='round,pad=0.02,rounding_size=0.1', fc='none', ec='#1f5fbf', ls='--'))
ax.text(0.3, 4.4, 'idac_ctrl.v', color='#1f5fbf', fontweight='bold')
box(ax, 0.4, 3.1, 2.2, 0.8, 'reset synchroniser\nasync assert, release on clk', fs=8)
box(ax, 0.4, 2.0, 2.2, 0.8, '2-flop synchronisers\nfll_en, bias_on, force', fs=8)
box(ax, 0.4, 0.9, 2.2, 0.8, 'configuration copies\nfrozen while running', fs=8)
box(ax, 3.2, 0.5, 2.6, 1.5, 'idac_err_dec\n(no registers)\nerr = code - fcw\ndead zone, gain, clip 31\nsign -> up or dn', '#fdf1e3', '#555555', 1.2, 8, True)
box(ax, 3.2, 3.1, 2.6, 0.8, 'bias sequencer\nidac_en, bias_rdy (32 updates)', '#f3ecfa', fs=8)
box(ax, 3.2, 2.2, 2.6, 0.7, 'activation: skip counter,\nforce priority', '#f3ecfa', fs=8)
box(ax, 6.4, 1.5, 2.0, 1.8, 'OUTPUT REGISTER\nup[4:0] dn[4:0]\nthe only pipeline stage\nloads on update edge', '#dff1e3', '#1d7a35', 2, 8, True)
box(ax, 6.4, 0.4, 2.0, 0.8, 'status + stuck detector\nst_*, idle, active', fs=8)
for y in (3.5, 2.4, 1.3):
    arrow(ax, (2.6, y), (3.2, y if y > 2 else 1.3))
arrow(ax, (5.8, 1.25), (6.4, 2.0))
arrow(ax, (5.8, 3.5), (6.4, 3.0))
arrow(ax, (5.8, 2.55), (6.4, 2.5))
arrow(ax, (5.8, 0.8), (6.4, 0.8))
arrow(ax, (8.4, 2.4), (9.6, 2.4), 'to idac_core', dy=0.12)
arrow(ax, (8.4, 0.8), (9.6, 0.8), 'to FSM', dy=0.12)
ax.text(0.4, 0.2, 'inputs: code, code_vld, upd (from the TDC side); fcw, gain_sel, dz_lsb, pol_inv (settings)', fontsize=8, color='#444')
ax.set_title('Figure 2. Structure of the controller', fontsize=10)
save(fig, 'f2_ctrl.png')

# ---- 3. inside idac_core ----
fig, ax = canvas(10.5, 4.6)
box(ax, 0.2, 1.7, 1.8, 1.3, 'from idac_ctrl\nup[4:0]\ndn[4:0]', '#dde8fa', '#1f5fbf', 1.5, 9, True)
box(ax, 2.6, 3.3, 2.2, 0.8, 'drv_p x5\nswitch drivers', '#fdf1e3', fs=9)
box(ax, 2.6, 0.5, 2.2, 0.8, 'drv_n x5\nswitch drivers', '#fdf1e3', fs=9)
box(ax, 5.4, 3.1, 2.8, 1.2, 'unit_p arrays\nweights 1 2 4 8 16\n(PMOS source, 60 uA each)', '#dff1e3', fs=9)
box(ax, 5.4, 0.3, 2.8, 1.2, 'unit_n arrays\nweights 1 2 4 8 16\n(NMOS sink, 60 uA each)', '#dff1e3', fs=9)
box(ax, 2.6, 1.8, 2.2, 1.2, 'bias network\n15 uA references\nVBN VCASN VBP VCASP', '#f3ecfa', fs=9)
arrow(ax, (2.0, 2.6), (2.6, 3.7))
arrow(ax, (2.0, 2.1), (2.6, 0.9))
arrow(ax, (4.8, 3.7), (5.4, 3.7))
arrow(ax, (4.8, 0.9), (5.4, 0.9))
arrow(ax, (4.8, 2.6), (5.4, 3.3))
arrow(ax, (4.8, 2.0), (5.4, 1.2))
ax.plot([8.2, 8.7, 8.7, 8.2], [3.7, 3.7, 0.9, 0.9], color='#333333', lw=1.2)
arrow(ax, (8.7, 2.3), (9.8, 2.3), 'IOUT\n(to VCTRL)', dy=0.1)
ax.text(2.6, 4.45, 'each unit = long-channel current mirror in series with a cascode used as the switch', fontsize=8, color='#444')
ax.set_title('Figure 3. Structure of the current DAC', fontsize=10)
save(fig, 'f3_core.png')

# ---- 4. timing of one update ----
fig, ax = plt.subplots(figsize=(10.5, 3.2))
ax.axis('off')
ax.set_xlim(0, 10.5)
ax.set_ylim(0, 3.2)
for k in range(4):
    x0 = 1.6 + k * 2.0
    ax.plot([x0, x0, x0 + 1.0, x0 + 1.0, x0 + 2.0], [2.5, 2.9, 2.9, 2.5, 2.5], color='k', lw=1.2)
    ax.text(x0 + 0.5, 3.05, 'slot %d' % k, ha='center', fontsize=8)
ax.text(0.1, 2.55, 'F_DIV', fontsize=9)
ax.add_patch(plt.Rectangle((7.6, 2.0), 1.0, 0.3, fc='#fde9c8', ec='#c77700'))
ax.text(8.1, 2.12, 'measured', ha='center', fontsize=8)
ax.text(0.1, 1.35, 'TDC code', fontsize=9)
ax.add_patch(plt.Rectangle((8.6, 1.2), 1.7, 0.3, fc='#dde8fa', ec='#1f5fbf'))
ax.text(9.45, 1.28, 'valid before the edge', ha='center', fontsize=8)
ax.text(0.1, 0.55, 'up / dn', fontsize=9)
ax.add_patch(plt.Rectangle((1.6, 0.4), 7.0, 0.3, fc='#eeeeee', ec='#999999'))
ax.text(5.1, 0.48, 'previous code (steady current)', ha='center', fontsize=8)
ax.add_patch(plt.Rectangle((8.6, 0.4), 1.7, 0.3, fc='#dff1e3', ec='#1d7a35'))
ax.text(9.45, 0.48, 'new code', ha='center', fontsize=8)
ax.axvline(8.6, color='#cc0000', ls='--', lw=1)
ax.text(8.65, 1.85, 'update edge', color='#cc0000', fontsize=8)
ax.set_title('Figure 4. One update period (53.3 ns): measure in slot 3, load the single output register at the next update edge', fontsize=10)
save(fig, 'f4_timing.png')

# ---- 5. controller transfer law ----
sys_ = lambda m, g: {0: m, 1: m - m // 4, 2: (m + 1) // 2, 3: m + m // 4}[g]
fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.6))
m = np.arange(0, 45)
for g, lab in ((0, 'x1.00'), (1, 'x0.75'), (2, 'x0.50'), (3, 'x1.25')):
    ax[0].step(m, [min(31, sys_(int(v), g)) if v > 1 else 0 for v in m], where='post', label=lab)
ax[0].set(xlabel='|TDC code - FCW|  (about 4.5 MHz each)', ylabel='IDAC magnitude (60 uA steps)',
          title='Dead zone 1, four gain settings')
ax[0].legend(fontsize=8)
ax[0].grid(alpha=.3)
for dz in (0, 1, 2, 3):
    ax[1].step(m[:12], [0 if v <= dz else min(31, v) for v in m[:12]], where='post', label='dead zone %d' % dz)
ax[1].set(xlabel='|TDC code - FCW|', ylabel='IDAC magnitude', title='Dead zone setting (gain x1.00)')
ax[1].legend(fontsize=8)
ax[1].grid(alpha=.3)
fig.suptitle('Figure 5. What the controller computes (sign decides up or dn)', fontsize=10)
save(fig, 'f5_law.png')

# ---- 6. DAC transfer, DNL and INL ----
fig, ax = plt.subplots(1, 3, figsize=(11, 3.4))
for cn in COL:
    d = np.loadtxt(R('idac_codes_%s.csv' % cn), delimiter=',', skiprows=1)
    c, i = d[:, 0], d[:, 1]
    ax[0].plot(c, i / 1000, color=COL[cn], label=NAME[cn])
    for sel, ls in ((c > 0, '-'), (c < 0, '--')):
        cc, ii = np.abs(c[sel]), np.abs(i[sel] - i[c == 0][0])
        o = np.argsort(cc)
        cc, ii = cc[o], ii[o]
        lsb = (cc * ii).sum() / (cc * cc).sum()
        step = np.diff(np.concatenate([[0], ii]))
        ax[1].plot(cc, step / lsb - 1, color=COL[cn], ls=ls, lw=1)
        fit = np.polyfit(cc, ii, 1)
        ax[2].plot(cc, (ii - np.polyval(fit, cc)) / lsb, color=COL[cn], ls=ls, lw=1)
ax[0].set(xlabel='code', ylabel='output current (mA)', title='Current against code')
ax[1].set(xlabel='|code|', ylabel='DNL (LSB)', title='Step error (solid: source, dashed: sink)')
ax[2].set(xlabel='|code|', ylabel='INL (LSB)', title='Straight-line error')
for a in ax:
    a.grid(alpha=.3)
ax[0].legend(fontsize=8)
fig.suptitle('Figure 6. DC transfer of the current DAC (output held at half supply)', fontsize=10)
fig.tight_layout()
save(fig, 'f6_transfer.png')

# ---- 7. step responses ----
fig, ax = plt.subplots(1, 3, figsize=(11, 3.3))
for k, (lab, title) in enumerate((('0_to_31', 'code 0 to +31'), ('15_to_16', 'code +15 to +16 (all bits change)'),
                                  ('31_to_m31', 'code +31 to -31'))):
    for cn in COL:
        d = np.loadtxt(R('idac_step_%s_%s.csv' % (cn, lab)), delimiter=',', skiprows=1)
        ax[k].plot(d[:, 0] - 20, d[:, 1], color=COL[cn], lw=1, label=NAME[cn])
    ax[k].set(xlabel='time after the code change (ns)', title=title, xlim=(-2, 30))
    ax[k].grid(alpha=.3)
ax[0].set_ylabel('output current (uA)')
ax[0].legend(fontsize=8)
fig.suptitle('Figure 7. Current after a code change (output held at half supply)', fontsize=10)
fig.tight_layout()
save(fig, 'f7_steps.png')

# ---- 8. Monte Carlo (only if the per-run data was saved) ----
mc = json.load(open(R('mc_idac.json')))
if 'raw' in mc:
    fig, ax = plt.subplots(1, 3, figsize=(11, 3.2))
    for s, c in (('source', 'tab:blue'), ('sink', 'tab:orange')):
        ax[0].hist(mc['raw'][s + '_lsb_uA'], bins=14, alpha=.6, color=c, label=s)
        ax[1].hist(mc['raw'][s + '_dnl'], bins=14, alpha=.6, color=c, label=s)
        ax[2].hist(mc['raw'][s + '_inl'], bins=14, alpha=.6, color=c, label=s)
    ax[0].axvspan(57, 63, color='k', alpha=.08)
    ax[0].set(xlabel='LSB current (uA), grey: 60 +/- 5 %', ylabel='runs')
    ax[1].set(xlabel='worst DNL (LSB)')
    ax[2].set(xlabel='worst INL (LSB)')
    ax[0].legend(fontsize=8)
    fig.suptitle('Figure 8. Monte Carlo, 100 runs of device mismatch, typical corner', fontsize=10)
    fig.tight_layout()
    save(fig, 'f8_mc.png')
