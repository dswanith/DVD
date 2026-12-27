"""Extra figures for the revised phase 2 deck -> Phase2/img/"""
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'img')
os.makedirs(OUT, exist_ok=True)
NAVY, RED, GREY = '#002060', '#C00000', '#555B66'


def canvas(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis('off')
    return fig, ax


def box(ax, x, y, w, h, text, fc='#ffffff', ec='#555555', lw=1.2, fs=9, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.02,rounding_size=0.08', fc=fc, ec=ec, lw=lw))
    ax.text(x + w / 2, y + h / 2, text, ha='center', va='center', fontsize=fs, fontweight='bold' if bold else 'normal')


def arrow(ax, p, q, text='', color='#333333', dashed=False, fs=8, dx=0.0, dy=0.12, ha='center'):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle='-|>', mutation_scale=11, color=color, lw=1.2,
                                 linestyle='--' if dashed else '-'))
    if text:
        ax.text((p[0] + q[0]) / 2 + dx, (p[1] + q[1]) / 2 + dy, text, ha=ha, fontsize=fs, color=color)


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=170, bbox_inches='tight', facecolor='white')
    plt.close(fig)


# ---- 1. normal PLL against SS-PLL + FLL ----
fig, ax = canvas(11, 4.6)
ax.text(2.6, 4.35, 'Normal (charge-pump) PLL', ha='center', fontsize=11, fontweight='bold', color=NAVY)
ax.text(8.0, 4.35, 'Sub-sampling PLL + FLL (this project)', ha='center', fontsize=11, fontweight='bold', color=NAVY)
box(ax, 0.1, 2.9, 0.9, 0.7, 'Ref', fs=8)
box(ax, 1.3, 2.9, 0.9, 0.7, 'PFD', fs=8)
box(ax, 2.5, 2.9, 0.9, 0.7, 'Charge\npump', fs=8)
box(ax, 3.7, 2.9, 0.9, 0.7, 'Loop\nfilter', fs=8)
box(ax, 4.9, 2.9, 0.8, 0.7, 'VCO', fs=8)
box(ax, 2.3, 1.2, 1.3, 0.7, 'divide by N\n(in the loop)', fc='#fdf1e3', fs=8)
for a, b in ((1.0, 1.3), (2.2, 2.5), (3.4, 3.7), (4.6, 4.9)):
    arrow(ax, (a, 3.25), (b, 3.25))
ax.plot([5.3, 5.3, 3.6], [2.9, 1.55, 1.55], color='#333', lw=1.2)
arrow(ax, (2.3, 1.55), (1.75, 1.55))
ax.plot([1.75, 1.75], [1.55, 2.9], color='#333', lw=1.2)
arrow(ax, (1.75, 2.6), (1.75, 2.9))
ax.text(0.1, 0.55, 'One loop. The divider is inside it,\nso detector and charge-pump noise\nis multiplied by N squared.', fontsize=8.5, color=GREY, va='center')
box(ax, 6.7, 3.0, 0.8, 0.6, 'Ref', fs=8)
box(ax, 7.7, 3.0, 1.0, 0.6, 'Sub-sampling\ndetector', fs=7.5)
box(ax, 8.9, 3.0, 0.8, 0.6, 'CP', fs=8)
box(ax, 9.9, 3.0, 0.9, 0.6, 'VCO', fs=8)
for a, b in ((7.5, 7.7), (8.7, 8.9), (9.7, 9.9)):
    arrow(ax, (a, 3.3), (b, 3.3))
ax.plot([10.35, 10.35, 7.9], [3.0, 2.75, 2.75], color='#333', lw=1.2)
arrow(ax, (7.9, 2.75), (7.9, 3.0))
ax.text(9.1, 2.52, 'VCO sampled directly (no divider)', fontsize=7, color=GREY, ha='center')
box(ax, 6.7, 1.0, 1.4, 0.8, 'divider + TDC', fc='#fdf1e3', fs=8)
box(ax, 8.4, 1.0, 1.5, 0.8, 'IDAC controller\n+ IDAC', fc='#fde8e8', ec=RED, lw=2, fs=8, bold=True)
ax.plot([10.6, 10.6, 7.4], [3.0, 2.3, 2.3], color='#333', lw=1.2)
arrow(ax, (7.4, 2.3), (7.4, 1.8))
arrow(ax, (8.1, 1.4), (8.4, 1.4))
arrow(ax, (9.15, 1.8), (9.15, 3.0), 'IOUT', dx=0.35, dy=0.0, ha='left')
ax.text(8.5, 0.35, 'Second loop (frequency) runs first, then steps aside.\nThe detector no longer sees the divider.', fontsize=8.5, color=GREY, va='center')
ax.plot([5.95, 5.95], [0.2, 4.1], color='#bbbbbb', lw=1, ls=':')
save(fig, 'normal_vs_ss.png')

# ---- 2. blocks in the loop, no numbers of the other teams, with the phase input ----
fig, ax = canvas(11, 4.5)
ax.add_patch(FancyBboxPatch((0.1, 2.85), 10.8, 1.45, boxstyle='round,pad=0.02,rounding_size=0.1', fc='#f3f9f4', ec='#4a9a5a', lw=1, ls='--'))
ax.text(0.25, 4.08, 'Phase side: sub-sampling loop and handover', fontsize=8.5, color='#2f7a40', fontweight='bold')
for x, w, t in ((0.4, 1.4, 'Reference\nbuffer'), (2.1, 1.7, 'Sub-sampling\ndetector'), (4.1, 1.4, 'Pulse gen\n+ V-to-I'),
                (5.8, 1.3, 'Loop\nfilter'), (7.4, 1.3, 'VCO'), (9.0, 1.7, 'Handover\ncontroller')):
    box(ax, x, 3.1, w, 0.75, t, fc='#ffffff', ec='#4a9a5a', fs=8.5)
for a, b in ((1.8, 2.1), (3.8, 4.1), (5.5, 5.8), (7.1, 7.4)):
    arrow(ax, (a, 3.47), (b, 3.47))
ax.add_patch(FancyBboxPatch((0.1, 1.25), 10.8, 1.2, boxstyle='round,pad=0.02,rounding_size=0.1', fc='#f3f6fb', ec='#4a6fa8', lw=1, ls='--'))
ax.text(0.25, 1.5, 'This block (our team):\ncurrent DAC and its controller', fontsize=8.5, color='#2f4f88', fontweight='bold', va='center')
box(ax, 3.4, 1.45, 2.4, 0.7, 'IDAC controller', fc='#fde8e8', ec=RED, lw=2.2, fs=9.5, bold=True)
box(ax, 6.6, 1.45, 2.0, 0.7, 'IDAC', fc='#fde8e8', ec=RED, lw=2.2, fs=9.5, bold=True)
arrow(ax, (5.8, 1.8), (6.6, 1.8), 'up / dn')
arrow(ax, (7.6, 2.15), (6.45, 3.1), 'IOUT to loop filter', dx=1.35, dy=-0.15, fs=8)
ax.add_patch(FancyBboxPatch((0.1, 0.05), 10.8, 1.0, boxstyle='round,pad=0.02,rounding_size=0.1', fc='#fdf7f0', ec='#c9803a', lw=1, ls='--'))
ax.text(0.25, 0.83, 'Frequency side: measurement', fontsize=8.5, color='#a8651f', fontweight='bold')
for x, w, t in ((0.5, 1.8, 'Divider'), (2.7, 1.8, 'Divide by 2, 2'), (4.9, 1.8, 'TDC'), (7.1, 2.0, 'Coarse band search')):
    box(ax, x, 0.12, w, 0.55, t, fc='#ffffff', ec='#c9803a', fs=8.5)
arrow(ax, (5.8, 0.67), (4.6, 1.45), 'code', dx=-0.4, dy=0.0, fs=8)
arrow(ax, (9.85, 3.1), (5.2, 2.15), 'fll_en, status', dx=1.6, dy=0.12, fs=8)
arrow(ax, (3.1, 3.1), (3.9, 2.15), color=RED, dashed=True)
ax.text(2.0, 2.6, 'phase flag\n(proposed direct input)', fontsize=8, color=RED, ha='center')
save(fig, 'blocks_loop.png')

# ---- 3. where the specifications come from ----
fig, ax = canvas(11, 4.3)
chain = [
    ('Loop capacitor\n76.5 pF\nUpdate 53.3 ns', '#ffffff'),
    ('Step 60 uA\n= 42 mV per step', '#e9f6ec'),
    ('42 mV x 150 MHz/V\n= 6 MHz = 1.4 codes', '#e9f6ec'),
    ('Loop gain 1.4\nper update:\nsettles in a few updates', '#e9f6ec'),
]
for i, (t, c) in enumerate(chain):
    box(ax, 0.2 + i * 2.7, 2.6, 2.3, 1.3, t, fc=c, fs=9)
    if i < 3:
        arrow(ax, (2.5 + i * 2.7, 3.25), (2.9 + i * 2.7, 3.25))
ax.text(5.5, 4.15, 'Step size', ha='center', fontsize=10, fontweight='bold', color=NAVY)
items = [
    ('+/-31 steps', '5 bits + sign:\nabout +/-190 MHz\nper update'),
    ('60 uA +/- 5 %', 'moves the loop gain;\nlocks for 0.85 to 1.15\nof nominal'),
    ('0.3 to 0.9 V window', '25 to 75 % of 1.2 V;\ngives about +/-45 MHz\nof fine range'),
    ('Dead zone 2 codes', '+/-9 MHz: a range the\nphase loop can capture,\nso the loop can hand over'),
]
for i, (h, t) in enumerate(items):
    box(ax, 0.2 + i * 2.7, 0.2, 2.3, 1.7, h + '\n\n' + t, fc='#fdf1e3', fs=8.5)
    arrow(ax, (1.35 + i * 2.7, 2.6), (1.35 + i * 2.7, 1.9))
save(fig, 'spec_derivation.png')

# ---- 4. where the sizes come from (final DAC) ----
fig, ax = canvas(11, 2.3)
steps = [
    ('60 uA per step\n(given)', '#ffffff'),
    ('4 fingers of 15 uA\n(copies of the bias)', '#e9f6ec'),
    ('First sizes by hand\n(square-law equation)', '#e9f6ec'),
    ('Five sizing rounds\nin Spectre, 3 corners', '#e9f6ec'),
    ('High-Vt switches,\nshorter mirrors,\nstronger bias', '#fdf1e3'),
]
for i, (t_, c) in enumerate(steps):
    box(ax, 0.1 + i * 2.15, 0.35, 1.9, 1.3, t_, fc=c, fs=9.5)
    if i < 4:
        arrow(ax, (2.0 + i * 2.15, 1.0), (2.25 + i * 2.15, 1.0))
ax.text(5.5, 2.05, 'From the step current to the transistor sizes', ha='center', fontsize=11, fontweight='bold', color=NAVY)
save(fig, 'size_derivation.png')

# ---- 5. phase against frequency ----
fig, ax = plt.subplots(1, 2, figsize=(11, 3.4))
t = np.arange(0, 40) * 25e-9
for df, c in ((0.0, '#2e7d32'), (1e6, '#1f5fbf'), (4.5e6, '#c77700'), (9e6, RED)):
    ph = (360 * df * t) % 360
    ax[0].plot(np.arange(40), ph, 'o-', ms=3, lw=0.8, color=c, label='%.1f MHz off' % (df / 1e6))
ax[0].set(xlabel='reference period number', ylabel='sampled phase error (deg)', title='Phase seen once per reference period')
ax[0].legend(fontsize=8)
ax[0].grid(alpha=.3)
f = np.linspace(0, 20, 200)
ax[1].plot(f, 360 * f / 40, color=NAVY)
ax[1].axvline(4.5, color='#c77700', ls=':')
ax[1].text(4.7, 40, 'one TDC code\n(4.5 MHz): 40 deg', fontsize=8)
ax[1].axvline(9, color=RED, ls=':')
ax[1].text(9.2, 150, 'dead zone edge\n(9 MHz): 81 deg', fontsize=8)
ax[1].set(xlabel='frequency error (MHz)', ylabel='phase advance per reference period (deg)', title='Frequency error = phase drift')
ax[1].grid(alpha=.3)
fig.tight_layout()
save(fig, 'phase_vs_freq.png')
print('ok')
