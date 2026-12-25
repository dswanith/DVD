"""Further IDAC checks: off-state leakage, supply current, sign over the whole output range, step settling and
glitch on the 76.5 pF loop capacitance. Writes results/idac_extra.json."""
import json, os
import numpy as np
import g90
from g90 import *
import idac

g90.REMOTE = '/dev/shm/dvd_pbl_g90'
CORN = ('TT', 'SS', 'FF')


def dc(corner, code, name):
    """Output current and supply current against output voltage (0 to the supply)."""
    t = idac.tb(corner, 15e3, '', code).replace('save VOUT:p\n', 'save VOUT:p VDD:p\n')
    t += 'sw dc param=vout start=0 stop=%g step=%g\n' % (CORNERS[corner][2] * VDD, CORNERS[corner][2] * VDD / 24)
    pl = run(name, t)[0]
    x = [k for k in pl if k not in ('VOUT:p', 'VDD:p')][0]
    return pl[x], pl['VOUT:p'], -pl['VDD:p']


def transient(corner, a, b, skew, name):
    """Step from signed code a to code b at 20 ns; output held at half supply by a source."""
    t = idac.tb(corner, 15e3, '', 0)
    lines = [s for s in t.split('\n') if not s.startswith(('VU', 'VD0', 'VD1', 'VD2', 'VD3', 'VD4'))]
    t = '\n'.join(lines)
    for k in range(5):
        for side, sign, delay in (('up', 1, 0.0), ('dn', -1, skew)):
            v0 = 1 if a * sign > 0 and abs(a) >> k & 1 else 0
            v1 = 1 if b * sign > 0 and abs(b) >> k & 1 else 0
            vs = CORNERS[corner][2] * VDD
            t += 'V%s%d (%s%d 0) vsource type=pwl wave=[0 %g %g %g %g %g]\n' % (
                side, k, side, k, v0 * vs, 20e-9 + delay, v0 * vs, 20e-9 + delay + 50e-12, v1 * vs)
    t += 'save VOUT:p\ntr tran stop=80n maxstep=20p errpreset=moderate\n'
    pl = run(name, t)[0]
    return pl['time'], pl['VOUT:p']


out = {}
for cn in CORN:
    r = out[cn] = {}
    v, i0, idd0 = dc(cn, 0, 'idx_%s_z' % cn)
    mid = CORNERS[cn][2] * VDD / 2
    win = (v >= 0.3) & (v <= 0.9)
    r['leak_nA_mid'] = float(abs(np.interp(mid, v, i0)) * 1e9)
    r['leak_nA_max_window'] = float(np.abs(i0[win]).max() * 1e9)
    r['idd_code0_uA'] = float(np.interp(mid, v, idd0) * 1e6)
    wrong = []
    for code in (31, 1, -1, -31):
        v, i, idd = dc(cn, code, 'idx_%s_%d' % (cn, code + 40))
        # a source must never sink and a sink must never source, beyond the leakage
        wrong.append(float(max(0.0, (-i if code > 0 else i).max()) * 1e6))
        if abs(code) == 31:
            r['idd_code%+d_uA' % code] = float(np.interp(mid, v, idd) * 1e6)
    r['worst_wrong_sign_uA'] = max(wrong)
    lsb = json.load(open(os.path.join(ROOT, 'results', 'idac.json')))[cn]
    dc_i = lambda code: code * (lsb['source']['lsb_uA'] if code > 0 else lsb['sink']['lsb_uA']) * 1e-6
    for label, a, b in (('0_to_31', 0, 31), ('15_to_16', 15, 16), ('31_to_m31', 31, -31)):
        tm, i = transient(cn, a, b, 0.0, 'idt_%s_%s' % (cn, label))
        np.savetxt(os.path.join(ROOT, 'results', 'idac_step_%s_%s.csv' % (cn, label)), np.c_[tm * 1e9, i * 1e6],
                   delimiter=',', header='time_ns,current_uA', comments='')
        tgt0, tgt = dc_i(a), dc_i(b)
        k = tm >= 20e-9
        sgn = 1 if tgt > tgt0 else -1
        hit = np.where(k & (sgn * (i - tgt0) >= 0.9 * sgn * (tgt - tgt0)))[0]
        r['step_' + label] = dict(
            rise90_ns=float(tm[hit[0]] * 1e9 - 20) if len(hit) else None,
            peak_overshoot_pct=float(max(0.0, sgn * (i[k] - tgt).max()) / abs(tgt - tgt0) * 100) if abs(b - a) > 1 else None,
            err_after_one_update_pct=float((np.interp(20e-9 + 53.33e-9, tm, i) - tgt) / abs(tgt) * 100),
            dip_charge_mV=None)
        if abs(b - a) == 1:
            ideal = np.where(tm < 20e-9, tgt0, tgt)
            s = (tm >= 19.5e-9) & (tm < 40e-9)
            r['step_' + label]['dip_charge_mV'] = float(abs(np.trapezoid((i - ideal)[s], tm[s])) / 76.5e-12 * 1e3)
    print(cn, json.dumps(r), flush=True)
    json.dump(out, open(os.path.join(ROOT, 'results', 'idac_extra.json'), 'w'), indent=1)
