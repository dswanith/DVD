"""Loop IDAC (5 bit + sign, 60 uA/LSB) ported from the runbook to GPDK090. DC code and compliance sweeps."""
import json, os
import numpy as np
from g90 import *


def inv(name, hi, lo):
    return p(name + 'P', '%s', '%s', hi, 'vdd', 0.48) + n(name + 'N', '%s', '%s', lo, '0', 0.24)


def core():
    t = 'subckt unit_n (iout vbn gn)\n' + n('MCS', 'x', 'vbn', '0', '0', 3, 0.5, 4) + n('MSW', 'iout', 'gn', 'x', '0', 2, 0.15, 4) + 'ends unit_n\n'
    t += 'subckt unit_p (iout vbp gp vdd)\n' + p('MCS', 'x', 'vbp', 'vdd', 'vdd', 7.5, 0.5, 4) + p('MSW', 'iout', 'gp', 'x', 'vdd', 5, 0.15, 4) + 'ends unit_p\n'
    # drivers: N output = vcasn when in=1 else 0; P output = vcasp when in=1 else vdd
    t += ('subckt drv_n (in out vcasn vdd)\n' + p('P1', 'ib', 'in', 'vdd', 'vdd', 0.48) + n('N1', 'ib', 'in', '0', '0', 0.24)
          + p('P2', 'out', 'ib', 'vcasn', 'vdd', 1.0) + n('N2', 'out', 'ib', '0', '0', 0.5) + 'ends drv_n\n')
    t += ('subckt drv_p (in out vcasp vdd)\n' + p('P1', 'ib', 'in', 'vdd', 'vdd', 0.48) + n('N1', 'ib', 'in', '0', '0', 0.24)
          + p('P0', 'i2', 'ib', 'vdd', 'vdd', 0.48) + n('N0', 'i2', 'ib', '0', '0', 0.24)
          + p('P2', 'out', 'i2', 'vdd', 'vdd', 1.0) + n('N2', 'out', 'i2', 'vcasp', '0', 0.5) + 'ends drv_p\n')
    t += 'subckt idac_core (up4 up3 up2 up1 up0 dn4 dn3 dn2 dn1 dn0 iout vdd)\n'
    # bias: 15 uA per finger; reference currents are ideal sources in this phase
    t += 'IB1 (vdd vbn) isource dc=15u\n' + n('BNS', 'vbn', 'vcasn', 'xn', '0', 2, 0.15) + n('BNC', 'xn', 'vbn', '0', '0', 3, 0.5)
    t += 'IB2 (vdd vcasn) isource dc=15u\nR1 (vcasn r1) resistor r=rbias\n' + n('BND', 'r1', 'r1', '0', '0', 2, 0.15)
    t += n('BNM', 'vbp', 'vcasn', 'xm', '0', 2, 0.15) + n('BNM2', 'xm', 'vbn', '0', '0', 3, 0.5)
    t += p('BPC', 'xp', 'vbp', 'vdd', 'vdd', 7.5, 0.5) + p('BPS', 'vbp', 'vcasp', 'xp', 'vdd', 5, 0.15)
    t += p('BPD', 'r2', 'r2', 'vdd', 'vdd', 5, 0.15) + 'R2 (r2 vcasp) resistor r=rbias\nIB3 (vcasp 0) isource dc=15u\n'
    t += 'C1 (vcasn 0) capacitor c=20p\nC2 (vcasp vdd) capacitor c=20p\n'
    for k in range(5):
        t += 'DN%d (dn%d gn%d vcasn vdd) drv_n\nDP%d (up%d gp%d vcasp vdd) drv_p\n' % ((k,) * 6)
        t += 'UN%d (iout vbn gn%d) unit_n m=%d\nUP%d (iout vbp gp%d vdd) unit_p m=%d\n' % (k, k, 2 ** k, k, k, 2 ** k)
    return t + 'ends idac_core\n'


def tb(corner, rbias, analysis, code=None):
    t = header(corner) + 'parameters rbias=%g vout=vsup/2 code=%s\n' % (rbias, 0 if code is None else code) + core()
    t += 'VDD (vdd 0) vsource dc=vsup\nVOUT (iout 0) vsource dc=vout\n'
    t += 'parameters mag=abs(code) pos=(code>0 ? 1 : 0) neg=(code<0 ? 1 : 0)\n'
    for k in range(5):
        bit = '(floor(mag/%d)-2*floor(mag/%d))' % (2 ** k, 2 ** (k + 1))
        t += 'VU%d (up%d 0) vsource dc=vsup*pos*%s\nVD%d (dn%d 0) vsource dc=vsup*neg*%s\n' % (k, k, bit, k, k, bit)
    t += 'X1 (up4 up3 up2 up1 up0 dn4 dn3 dn2 dn1 dn0 iout vdd) idac_core\nsave VOUT:p\n' + analysis
    return t


def codes(corner, rbias, name):
    pl = run(name, tb(corner, rbias, 'sw dc param=code start=-31 stop=31 step=1\n'))[0]
    x = [k for k in pl if k != 'VOUT:p'][0]
    return pl[x], pl['VOUT:p']   # current flowing into VOUT's + terminal = current sourced by the IDAC


def metrics(c, i):
    res = {}
    for name, sel in (('source', c > 0), ('sink', c < 0)):
        mag = np.abs(c[sel]); order = np.argsort(mag); mag = mag[order]
        cur = np.abs(i[sel][order] - i[c == 0][0])
        lsb = float((mag * cur).sum() / (mag * mag).sum())
        fit = np.polyfit(mag, cur, 1)
        step = np.diff(np.concatenate([[0], cur]))
        res[name] = dict(lsb_uA=lsb * 1e6, full_uA=float(cur[-1]) * 1e6, dnl=float(np.abs(step / lsb - 1).max()),
                         inl=float(np.abs((cur - np.polyval(fit, mag)) / lsb).max()), monotonic=bool((step > 0).all()))
    return res


if __name__ == '__main__':
    os.makedirs(os.path.join(ROOT, 'results'), exist_ok=True)
    out = {}
    for cn in ('TT', 'SS', 'FF'):
        c, i = codes(cn, 15e3, 'idac_codes_' + cn)
        out[cn] = metrics(c, i)
        print(cn, out[cn])
        comp = {}
        for code in (31, 1, -1, -31):
            pl = run('idac_compl_%s_%d' % (cn, code + 40), tb(cn, 15e3, 'sw dc param=vout start=0.2 stop=1.0 step=0.05\n', code))[0]
            x = [k for k in pl if k != 'VOUT:p'][0]
            v, cur = pl[x], np.abs(pl['VOUT:p'])
            mid = np.interp(0.6, v, cur)
            comp[code] = dict(v=v.tolist(), i_uA=(cur * 1e6).tolist(),
                              dev_pct_030_090=float((np.abs(cur / mid - 1)[(v > 0.299) & (v < 0.901)]).max() * 100))
            print(cn, 'code', code, 'max deviation 0.3-0.9 V: %.1f %%' % comp[code]['dev_pct_030_090'])
        out[cn]['compliance'] = comp
        json.dump(out, open(os.path.join(ROOT, 'results', 'idac.json'), 'w'), indent=1)
