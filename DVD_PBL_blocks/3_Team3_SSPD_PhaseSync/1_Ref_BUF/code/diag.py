"""The analog blocks of the team diagram that were missing or different, each simulated on its own.
usage: diag.py ref|pd|lf|sidac|div4|ring2     (results/diag_<name>.json, figures/diag_<name>.png)"""
import json, os, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import g90
from g90 import *
import div, extra

g90.REMOTE = '/dev/shm/dvd_pbl_g90'
CN = ('TT', 'SS', 'FF')


def inv_(name, wn, wp):
    return ('subckt %s (a y vdd)\n' % name + n('MN', 'y', 'a', '0', '0', wn) + p('MP', 'y', 'a', 'vdd', 'vdd', wp)
            + 'ends %s\n' % name)


def ref_buf():
    t = inv_('rb_a', 2, 4) + inv_('rb_b', 4, 8) + inv_('rb_c', 8, 16)
    t += 'subckt ref_buf (vs ck vdd)\nCC (vs a) capacitor c=2e-12\nRF (a b) resistor r=100000\n'
    return t + 'I1 (a b vdd) rb_a\nI2 (b c vdd) rb_a\nI3 (c d vdd) rb_b\nI4 (d ck vdd) rb_c\nends ref_buf\n'


def sspd_iq():
    t = 'subckt sspd_iq (ip in qp qn ck ckb sp sn sqp sqn vdd)\n'
    for a, v, s in (('IP', 'ip', 'sp'), ('IN', 'in', 'sn'), ('QP', 'qp', 'sqp'), ('QN', 'qn', 'sqn')):
        t += n('MN' + a, s, 'ck', v, '0', 4) + p('MP' + a, s, 'ckb', v, 'vdd', 8)
        t += 'C%s (%s 0) capacitor c=1e-13\n' % (a, s)
    return t + 'ends sspd_iq\n'


def pg():
    """Pulse of about 2 ns starting at the reference falling (sampling) edge."""
    t = inv_('pg_inv', 0.3, 0.6)
    t += 'subckt pg_dly (a y vdd)\nI1 (a m vdd) pg_inv\nC1 (m 0) capacitor c=cpg\nI2 (m y vdd) pg_inv\nends pg_dly\n'
    t += 'subckt pg (ck pul pulb vdd)\nI0 (ck ckn vdd) pg_inv\n'
    t += 'D1 (ck d1 vdd) pg_dly\nD2 (d1 d2 vdd) pg_dly\nD3 (d2 d3 vdd) pg_dly\nD4 (d3 d4 vdd) pg_dly\n'
    # pulse = (not ck) and (delayed ck)
    t += p('MPA', 'nd', 'ckn', 'vdd', 'vdd', 1) + p('MPB', 'nd', 'd4', 'vdd', 'vdd', 1)
    t += n('MNA', 'nd', 'ckn', 'm', '0', 1) + n('MNB', 'm', 'd4', '0', '0', 1)
    return t + 'I5 (nd pul vdd) pg_inv\nI6 (pul pulb vdd) pg_inv\nends pg\n'


def vic():
    """Differential V-to-I; the output goes to VCTRL during the pulse and to a dummy node otherwise."""
    t = 'subckt vic (inp inn pul pulb ibias iout vmid vdd)\n'
    t += n('MB0', 'ibias', 'ibias', '0', '0', 2, 0.5) + n('MT', 'tail', 'ibias', '0', '0', 8, 0.5)
    t += n('MIP', 'd1', 'inp', 'tail', '0', 4, 0.2) + n('MIN', 'gmo', 'inn', 'tail', '0', 4, 0.2)
    t += p('ML1', 'd1', 'd1', 'vdd', 'vdd', 4, 0.5) + p('ML2', 'gmo', 'd1', 'vdd', 'vdd', 4, 0.5)
    t += n('MSVN', 'gmo', 'pul', 'iout', '0', 1) + p('MSVP', 'gmo', 'pulb', 'iout', 'vdd', 2)
    t += n('MSDN', 'gmo', 'pulb', 'vmid', '0', 1) + p('MSDP', 'gmo', 'pul', 'vmid', 'vdd', 2)
    return t + 'ends vic\n'


def s_idac():
    t = 'subckt s_idac (iin vctrl en enb vdd)\n'
    t += n('MN', 'iin', 'en', 'vctrl', '0', 10) + p('MP', 'iin', 'enb', 'vctrl', 'vdd', 20)
    return t + 'ends s_idac\n'


def save(name, res, fig=None):
    json.dump(res, open(os.path.join(ROOT, 'results', 'diag_%s.json' % name), 'w'), indent=1)
    if fig:
        fig.tight_layout()
        fig.savefig(os.path.join(ROOT, 'figures', 'diag_%s.png' % name), dpi=130)
    print(name, json.dumps(res, indent=1))


def do_ref():
    res, (fig, ax) = {}, plt.subplots(figsize=(7, 3.5))
    for c in CN:
        for amp in (0.2, 0.5):
            t = header(c) + ref_buf() + 'VDD (vdd 0) vsource dc=vsup\nVS (sin 0) vsource type=sine ampl=%g freq=40M\n' % amp
            t += 'X1 (sin ck vdd) ref_buf\nCL (ck 0) capacitor c=5e-14\nsave sin ck\ntr tran stop=600n maxstep=100p\n'
            pl = run('diag_ref_%s_%d' % (c, amp * 10), t)[0]
            v = CORNERS[c][2] * VDD
            tm, o = pl['time'], pl['ck']
            r = crossings(tm, o, v / 2, 300e-9)
            f = crossings(tm, -o, -v / 2, 300e-9)
            duty = float(np.mean([f[f > x][0] - x for x in r[:-1]]) * 40e6)
            t10, t90 = crossings(tm, o, 0.1 * v, 300e-9)[0], crossings(tm, o, 0.9 * v, 300e-9)[0]
            res['%s ampl %.1f V' % (c, amp)] = dict(f_MHz=freq(pl, 'ck', 300e-9) / 1e6, duty_pct=100 * duty,
                                                   rise_ps=abs(t90 - t10) * 1e12)
            if amp == 0.5 and c == 'TT':
                k = (tm > 400e-9) & (tm < 475e-9)
                ax.plot(tm[k] * 1e9, pl['sin'][k], label='sine in')
                ax.plot(tm[k] * 1e9, o[k], label='square out')
    ax.set(xlabel='time (ns)', ylabel='V', title='Reference buffer, typical')
    ax.legend()
    save('ref', res, fig)


def do_pd():
    """SSPD+QSSPD transfer and region comparator, pulse generator, then V-to-I gain set to 15.48 uA/rad."""
    res = {}
    phases = list(range(-180, 181, 15))
    t = header('TT') + sspd_iq() + extra.saff_cell() + 'VDD (vdd 0) vsource dc=vsup\n'
    t += 'VCK (ck 0) vsource type=pulse val0=vsup val1=0 delay=12.5n period=25n width=12.4n rise=30p fall=30p\n'
    t += 'VCKB (ckb 0) vsource type=pulse val0=0 val1=vsup delay=12.5n period=25n width=12.4n rise=30p fall=30p\n'
    t += 'VCC (ckc 0) vsource type=pulse val0=0 val1=vsup delay=15n period=25n width=8n rise=30p fall=30p\n'
    saves = []
    for k, ph in enumerate(phases):
        for node, off in (('ip', 0), ('in', 180), ('qp', 90), ('qn', 270)):
            t += 'V%s%d (v%s%d 0) vsource type=sine sinedc=0.55 ampl=0.3 freq=2.4G sinephase=%d\n' % (node, k, node, k, ph + off)
            t += 'R%s%d (v%s%d %s%d) resistor r=200\n' % (node, k, node, k, node, k)
        t += 'X%d (ip%d in%d qp%d qn%d ck ckb sip%d sin%d sqp%d sqn%d vdd) sspd_iq\n' % ((k,) * 9)
        # Com = 1 when the 90 degree sample is below the 270 degree one, i.e. |phase| > 90 degrees
        t += 'C%d (sqn%d sqp%d ckc com%d comb%d vdd) saff\n' % ((k,) * 5)
        saves += ['sip%d' % k, 'sin%d' % k, 'sqp%d' % k, 'sqn%d' % k, 'com%d' % k]
    t += 'save %s\ntr tran stop=48n maxstep=10p\n' % ' '.join(saves)
    pl = run('diag_sspd', t)[0]
    at = lambda s, x: float(np.interp(x, pl['time'], pl[s]))
    di = [at('sip%d' % k, 45e-9) - at('sin%d' % k, 45e-9) for k in range(len(phases))]
    dq = [at('sqp%d' % k, 45e-9) - at('sqn%d' % k, 45e-9) for k in range(len(phases))]
    com = [int(at('com%d' % k, 46e-9) > 0.6) for k in range(len(phases))]
    ph = np.array(phases)
    # zero-phase point of the I sample (switch and source delay) and its slope there
    z = ph[np.argmax(np.gradient(np.array(di)))]
    near = np.abs(ph - z) <= 30
    slope = float(np.polyfit(np.radians(ph[near]), np.array(di)[near], 1)[0])
    rel = (ph - z + 180) % 360 - 180
    right = [c == int(abs(r) > 90) for c, r in zip(com, rel) if abs(abs(r) - 90) > 20]
    res['sspd'] = dict(slope_V_per_rad=slope, peak_diff_V=float(max(np.abs(di))), lock_phase_offset_deg=int(z),
                       comparator_correct='%d of %d phases' % (sum(right), len(right)))
    fig, ax = plt.subplots(1, 3, figsize=(13, 3.6))
    o = np.argsort(rel)
    ax[0].plot(rel[o], np.array(di)[o], label='I sample')
    ax[0].plot(rel[o], np.array(dq)[o], label='Q sample')
    ax[0].step(rel[o], 0.4 * np.array(com)[o], where='mid', label='Com (scaled)')
    ax[0].set(xlabel='phase error (deg)', ylabel='V', title='SSPD + QSSPD, 100 fF')
    ax[0].legend(fontsize=8)

    # pulse generator: choose the delay capacitor for 2 ns
    def width(c, cpg):
        s = header(c) + 'parameters cpg=%g\n' % cpg + pg() + 'VDD (vdd 0) vsource dc=vsup\n'
        s += 'VCK (ck 0) vsource type=pulse val0=vsup val1=0 delay=12.5n period=25n width=12.4n rise=30p fall=30p\n'
        s += 'X1 (ck pul pulb vdd) pg\nsave ck pul\ntr tran stop=40n maxstep=10p\n'
        q = run('diag_pg_%s_%d' % (c, cpg * 1e16), s)[0]
        v = CORNERS[c][2] * VDD / 2
        a = crossings(q['time'], q['pul'], v, 10e-9)[0]
        return float(crossings(q['time'], -q['pul'], -v, a)[0] - a), q
    caps = [5e-14, 1.5e-13, 4e-13]
    w = [width('TT', c)[0] for c in caps]
    if not w[0] <= 2e-9 <= w[-1]:
        raise RuntimeError('2 ns is outside the swept pulse widths %s' % w)
    cpg = float(np.interp(2e-9, w, caps))
    res['pg'] = dict(delay_cap_fF=cpg * 1e15, sweep_cap_fF_vs_width_ns=[(c * 1e15, x * 1e9) for c, x in zip(caps, w)])
    for c in CN:
        wd, q = width(c, cpg)
        res['pg']['width_ns_' + c] = wd * 1e9
        if c == 'TT':
            k = (q['time'] > 10e-9) & (q['time'] < 18e-9)
            ax[1].plot(q['time'][k] * 1e9, q['ck'][k], label='REF')
            ax[1].plot(q['time'][k] * 1e9, q['pul'][k], label='pulse')
    ax[1].set(xlabel='time (ns)', title='Pulse generator')
    ax[1].legend(fontsize=8)

    # V-to-I gain: average current into VCTRL per volt of input, times the SSPD slope
    def gain(c, ibs, tag):
        s = header(c) + 'parameters cpg=%g\n' % cpg + pg() + vic() + 'VDD (vdd 0) vsource dc=vsup\nVMID (vmid 0) vsource dc=0.6\n'
        s += 'VCK (ck 0) vsource type=pulse val0=vsup val1=0 delay=12.5n period=25n width=12.4n rise=30p fall=30p\n'
        s += 'X0 (ck pul pulb vdd) pg\n'
        k = 0
        for ib in ibs:
            for dv in (-0.02, 0.02):
                s += 'VP%d (ip%d 0) vsource dc=%g\nVN%d (in%d 0) vsource dc=%g\n' % (k, k, 0.55 + dv / 2, k, k, 0.55 - dv / 2)
                s += 'IB%d (vdd ib%d) isource dc=%g\nVO%d (out%d 0) vsource dc=0.6\n' % (k, k, ib, k, k)
                s += 'X%d (ip%d in%d pul pulb ib%d out%d vmid vdd) vic\n' % (k + 1, k, k, k, k)
                k += 1
        s += 'save %s\ntr tran stop=87.5n maxstep=20p\n' % ' '.join('VO%d:p' % i for i in range(k))
        q = run('diag_vic_' + tag, s)[0]
        sel = (q['time'] >= 37.5e-9) & (q['time'] <= 87.5e-9)
        avg_i = [np.trapezoid(q['VO%d:p' % i][sel], q['time'][sel]) / 50e-9 for i in range(k)]
        return [(abs(avg_i[2 * j + 1] - avg_i[2 * j]) / 0.04 * slope * 1e6, (avg_i[2 * j + 1] + avg_i[2 * j]) / 2 * 1e6)
                for j in range(len(ibs))]
    ibs = [5e-6, 1e-5, 2e-5, 4e-5, 8e-5]
    g = gain('TT', ibs, 'sweep')
    ib = float(np.interp(15.48, [x[0] for x in g], ibs))
    res['vic'] = dict(sweep_ibias_uA_vs_uA_per_rad=[(i * 1e6, x[0]) for i, x in zip(ibs, g)], chosen_ibias_uA=ib * 1e6,
                      max_reached_uA_per_rad=max(x[0] for x in g))
    for c in CN:
        k, off = gain(c, [ib], 'chk_' + c)[0]
        res['vic']['gain_uA_per_rad_' + c] = k
        res['vic']['offset_uA_' + c] = off
    ax[2].plot([i * 1e6 for i in ibs], [x[0] for x in g], 'o-')
    ax[2].axhline(15.48, ls='--', color='k')
    ax[2].set(xlabel='bias current (uA)', ylabel='uA/rad', title='PG + V-to-I gain')
    save('pd', res, fig)


def do_lf():
    t = header('TT') + 'IAC (0 v) isource mag=1\nR1 (v a) resistor r=1900\nC1 (a 0) capacitor c=7.2e-11\n'
    t += 'C2 (v 0) capacitor c=4.5e-12\nRDC (v 0) resistor r=1e12\nsave v\nac ac start=1k stop=100M dec=50\n'
    s = t
    s = s.replace('save v\n', 'save v\n')
    g90.run  # complex AC output: parse() keeps the real part only, so compute the impedance analytically too
    f = np.logspace(3, 8, 600)
    w = 2j * np.pi * f
    z = 1 / (w * 4.5e-12 + 1 / (1900 + 1 / (w * 7.2e-11)))
    kpd, kv = 15.48e-6, 168e6
    g = kpd * z * 2 * np.pi * kv / w
    k = np.argmin(np.abs(np.abs(g) - 1))
    res = dict(R1_ohm=1900, C_total_pF=76.5, zero_MHz=1 / (2 * np.pi * 1900 * 7.2e-11) / 1e6,
               pole_MHz=(7.2e-11 + 4.5e-12) / (2 * np.pi * 1900 * 7.2e-11 * 4.5e-12) / 1e6,
               loop_bandwidth_MHz=float(f[k] / 1e6), phase_margin_deg=float(180 + np.degrees(np.angle(g[k]))),
               assumed_Kpd_uA_per_rad=15.48, assumed_Kvco_MHz_per_V=168)
    # bypass switch and preset in Spectre, three corners
    for c in CN:
        s = header(c) + extra.lf_cell().replace('r=2000', 'r=1900') + 'VDD (vdd 0) vsource dc=vsup\nVM (vmid 0) vsource dc=0.6\n'
        s += 'VB (byp 0) vsource dc=vsup\nVBB (bypb 0) vsource dc=0\n'
        s += 'VP (pre 0) vsource type=pulse val0=vsup val1=0 delay=200n rise=100p width=1\n'
        s += 'VPB (preb 0) vsource type=pulse val0=0 val1=vsup delay=200n rise=100p width=1\n'
        s += 'IINJ (0 vctrl) isource type=pulse val0=0 val1=60u delay=250n rise=100p width=1\n'
        s += 'X1 (vctrl byp bypb pre preb vmid vdd) loop_filter\nsave vctrl\nic vctrl=0 X1.a=0\ntr tran stop=600n maxstep=200p\n'
        q = run('diag_lf_' + c, s)[0]
        tm, v = q['time'], q['vctrl']
        res['preset_ns_' + c] = float(tm[np.argmax(np.abs(v - 0.6) < 0.006)] * 1e9)
        res['C_measured_pF_' + c] = float(60e-6 / ((np.interp(590e-9, tm, v) - np.interp(300e-9, tm, v)) / 290e-9) * 1e12)
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.5))
    ax[0].loglog(f, np.abs(z))
    ax[0].set(title='Loop filter |Z|', xlabel='Hz', ylabel='ohm')
    ax[1].semilogx(f, 20 * np.log10(np.abs(g)))
    ax[1].axhline(0, color='k', lw=0.8)
    ax[1].set(title='Open loop: BW %.2f MHz, PM %.0f deg' % (res['loop_bandwidth_MHz'], res['phase_margin_deg']), xlabel='Hz', ylabel='dB')
    for a in ax:
        a.grid(alpha=.3, which='both')
    save('lf', res, fig)


def do_sidac():
    res, (fig, ax) = {}, plt.subplots(figsize=(5.5, 3.5))
    for c in CN:
        s = header(c) + 'parameters vc=0.6\n' + s_idac() + 'VDD (vdd 0) vsource dc=vsup\n'
        s += 'VC (vctrl 0) vsource dc=vc\nI1 (0 a) isource dc=61u\nX1 (a vctrl vdd 0 vdd) s_idac\n'
        s += 'VC2 (v2 0) vsource dc=vc\nVI (b 0) vsource dc=0\nX2 (b v2 0 vdd vdd) s_idac\nsave a vctrl VI:p\n'
        s += 'sw dc param=vc start=0.3 stop=0.9 step=0.05\n'
        q = run('diag_sidac_' + c, s)[0]
        x = [k for k in q if k not in ('a', 'vctrl', 'VI:p')][0]
        ron = (q['a'] - q[x]) / 61e-6
        res[c] = dict(on_resistance_max_ohm=float(ron.max()), drop_at_61uA_max_mV=float(ron.max() * 61e-3),
                      off_leakage_max_nA=float(np.abs(q['VI:p']).max() * 1e9))
        ax.plot(q[x], ron, label=c)
    ax.set(xlabel='VCTRL (V)', ylabel='ohm', title='S_IDAC switch on-resistance')
    ax.legend()
    ax.grid(alpha=.3)
    save('sidac', res, fig)


def do_div4():
    res, (fig, ax) = {}, plt.subplots(3, 1, figsize=(8, 4.5), sharex=True)
    for c in CN:
        s = header(c) + div.div2() + 'VDD (vdd 0) vsource dc=vsup\n'
        s += 'VCK (ck 0) vsource type=pulse val0=0 val1=vsup period=13.3333n width=6.62n rise=50p fall=50p\n'
        s += 'D0 (ck c2 vdd) tspc2\nD1 (c2 upd vdd) tspc2\nCL (upd 0) capacitor c=1e-14\n'
        s += 'save ck c2 upd VDD:p\ntr tran stop=400n maxstep=50p errpreset=moderate\n'
        q = run('diag_div4_' + c, s)[0]
        res[c] = dict(out_MHz=freq(q, 'upd', 100e-9) / 1e6, current_uA=float(-avg(q, 'VDD:p', 100e-9) * 1e6))
        if c == 'TT':
            k = (q['time'] > 100e-9) & (q['time'] < 260e-9)
            for a, sig, nm in zip(ax, ('ck', 'c2', 'upd'), ('F_DIV 75 MHz', '/2', '/4 = 18.75 MHz')):
                a.plot(q['time'][k] * 1e9, q[sig][k])
                a.set_ylabel(nm, fontsize=8)
    ax[-1].set_xlabel('time (ns)')
    save('div4', res, fig)


def do_ring2():
    """Does a 2-stage differential ring oscillate? Latch strength and load swept, typical corner."""
    cases = [(r, c) for r in (0.25, 0.5, 0.75, 1.0, 1.5) for c in (1e-17, 2e-14)]
    s = header('TT') + 'VDD (vdd 0) vsource dc=vsup\n'
    for i, (r, cl) in enumerate(cases):
        s += 'subckt st%d (inp inn outp outn vdd)\n' % i
        for a, x, o, other in (('P', 'inp', 'outp', 'outn'), ('N', 'inn', 'outn', 'outp')):
            s += n('MN' + a, o, x, '0', '0', 2) + p('MP' + a, o, x, 'vdd', 'vdd', 4)
            s += n('MNL' + a, o, other, '0', '0', 2 * r) + p('MPL' + a, o, other, 'vdd', 'vdd', 4 * r)
            s += 'C%s (%s 0) capacitor c=%g\n' % (a, o, cl)
        s += 'ends st%d\n' % i
        s += 'A%d (n2_%d p2_%d p1_%d n1_%d vdd) st%d\nB%d (p1_%d n1_%d p2_%d n2_%d vdd) st%d\n' % (
            i, i, i, i, i, i, i, i, i, i, i, i)
        s += 'ic p1_%d=0 n1_%d=vsup p2_%d=0.3 n2_%d=0.9\n' % ((i,) * 4)
    s += 'save %s\ntr tran stop=12n maxstep=3p errpreset=moderate\n' % ' '.join('p1_%d' % i for i in range(len(cases)))
    q = run('diag_ring2', s)[0]
    res = {}
    for i, (r, cl) in enumerate(cases):
        res['latch %.2f, load %.0f fF' % (r, cl * 1e15)] = freq(q, 'p1_%d' % i, 6e-9, 0.3) / 1e9
    save('ring2', res)


if __name__ == '__main__':
    {'ref': do_ref, 'pd': do_pd, 'lf': do_lf, 'sidac': do_sidac, 'div4': do_div4, 'ring2': do_ring2}[sys.argv[1]]()
