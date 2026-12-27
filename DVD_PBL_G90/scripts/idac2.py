"""Loop current DAC, final version (GPDK090, 1.2 V): 5 bit + sign, 60 uA per step.
One 15 uA reference pin, enable, weak pull-downs on the inputs, wide-swing bias, cascode used as the switch.
Sizes are in S. Every device is written out, so the same text feeds Spectre, the schematics and the layouts."""
from g90 import *

# mirror finger 15 uA (a unit is 4 fingers); switch = cascode, high-Vt for low leakage; chosen with idac2_size.py
S = dict(wn=5.0, ln=0.5, wp=10.0, lp=0.4, wns=1.2, wps=5.0, lsw=0.15, sw='_hvt', r=15e3, mb=3)


def hv(line):
    return line.replace('mos1v ', 'mos1v%s ' % S['sw'])


def cells():
    s = S
    t = 'subckt idac_unit_n (iout vbn gn)\n' + n('MCS', 'x', 'vbn', '0', '0', s['wn'], s['ln'], 4)
    t += hv(n('MSW', 'iout', 'gn', 'x', '0', s['wns'], s['lsw'], 4)) + 'ends idac_unit_n\n'
    t += 'subckt idac_unit_p (iout vbp gp vdd)\n' + p('MCS', 'x', 'vbp', 'vdd', 'vdd', s['wp'], s['lp'], 4)
    t += hv(p('MSW', 'iout', 'gp', 'x', 'vdd', s['wps'], s['lsw'], 4)) + 'ends idac_unit_p\n'
    # sink driver: out = vcasn when in = 1, else ground
    t += ('subckt idac_drv_n (in out vcasn vdd)\n' + p('P1', 'ib', 'in', 'vdd', 'vdd', 0.48) + n('N1', 'ib', 'in', '0', '0', 0.24)
          + p('P2', 'out', 'ib', 'vcasn', 'vdd', 1.0) + n('N2', 'out', 'ib', '0', '0', 0.5) + 'ends idac_drv_n\n')
    # source driver: out = vcasp when in = 1, else vdd
    t += ('subckt idac_drv_p (in out vcasp vdd)\n' + p('P1', 'ib', 'in', 'vdd', 'vdd', 0.48) + n('N1', 'ib', 'in', '0', '0', 0.24)
          + p('P0', 'i2', 'ib', 'vdd', 'vdd', 0.48) + n('N0', 'i2', 'ib', '0', '0', 0.24)
          + p('P2', 'out', 'i2', 'vdd', 'vdd', 1.0) + n('N2', 'out', 'i2', 'vcasp', '0', 0.5) + 'ends idac_drv_p\n')
    t += 'subckt idac_pd (in vdd)\n' + n('MPD', 'in', 'vdd', '0', '0', 0.12, 10).replace('mos1v ', 'mos1v_hvt ') + 'ends idac_pd\n'
    return t + bias()


def bias():
    """iref sets a reference branch (vbr). It drives a stronger source branch (vbp) and, through a cascoded PMOS copy, a
    stronger sink branch (vbn). Only those two feed the array, so a code step disturbs neither the reference nor each
    other. vcasn and vcasp need only rough currents and come from simple mirrors.
    Start-up: with vcasn = 0 the reference branch is off, iref lifts vbr, that turns the vcasn branch on: no stuck state."""
    s = S
    mb = s['mb']
    sw_n = lambda name, d, src, m: hv(n(name, d, 'vcasn', src, '0', s['wns'], s['lsw'], m))
    cs_n = lambda name, d, g, m: n(name, d, g, '0', '0', s['wn'], s['ln'], m)
    sw_p = lambda name, d, src, m: hv(p(name, d, 'vcasp', src, 'vdd', s['wps'], s['lsw'], m))
    cs_p = lambda name, d, g, m: p(name, d, g, 'vdd', 'vdd', s['wp'], s['lp'], m)
    t = 'subckt idac_bias (iref en vbn vcasn vbp vcasp vdd)\n'
    t += p('MIP', 'enb', 'en', 'vdd', 'vdd', 0.96) + n('MIN', 'enb', 'en', '0', '0', 0.48)
    t += n('MEN', 'iref', 'en', 'vbr', '0', 4.0) + sw_n('BRS', 'vbr', 'xr', 1) + cs_n('BRC', 'xr', 'vbr', 1)
    # vcasn = diode + resistor drop
    t += cs_n('MR1', 'pr', 'vbr', 1) + cs_p('MQ0', 'pr', 'pr', 1) + cs_p('MQ1', 'vcasn', 'pr', 1)
    t += 'R1 (vcasn r1) resistor r=%g\n' % s['r'] + hv(n('BND', 'r1', 'r1', '0', '0', s['wns'], s['lsw']))
    # vcasp = vdd - diode - resistor drop
    t += hv(p('BPD', 'r2', 'r2', 'vdd', 'vdd', s['wps'], s['lsw'])) + 'R2 (r2 vcasp) resistor r=%g\n' % s['r'] + cs_n('MR2', 'vcasp', 'vbr', 1)
    # source branch, then its copy into the sink branch
    t += sw_n('BNM', 'vbp', 'xm', mb) + cs_n('BNC', 'xm', 'vbr', mb) + sw_p('BPS', 'vbp', 'xp', mb) + cs_p('BPC', 'xp', 'vbp', mb)
    t += cs_p('BQC', 'xq', 'vbp', mb) + sw_p('BQS', 'vbn', 'xq', mb) + sw_n('BNS', 'vbn', 'xn', mb) + cs_n('BNO', 'xn', 'vbn', mb)
    # disabled: every bias line goes to its off rail
    for k, x in enumerate(('vbr', 'vbn', 'vcasn')):
        t += n('MD%d' % (k + 1), x, 'enb', '0', '0', 1.0)
    for k, x in enumerate(('pr', 'vbp', 'vcasp')):
        t += p('MU%d' % (k + 1), x, 'en', 'vdd', 'vdd', 1.0)
    return t + 'C1 (vcasn 0) capacitor c=2e-11\nC2 (vcasp vdd) capacitor c=2e-11\nends idac_bias\n'


PINS = 'up4 up3 up2 up1 up0 dn4 dn3 dn2 dn1 dn0 en iref iout vdd'


def core():
    t = cells() + 'subckt idac_top (%s)\n' % PINS
    t += 'XB (iref en vbn vcasn vbp vcasp vdd) idac_bias\nPDE (en vdd) idac_pd\n'
    for k in range(5):
        t += 'PU%d (up%d vdd) idac_pd\nPN%d (dn%d vdd) idac_pd\n' % (k, k, k, k)
        t += 'DP%d (up%d gp%d vcasp vdd) idac_drv_p\nDN%d (dn%d gn%d vcasn vdd) idac_drv_n\n' % ((k,) * 6)
        t += 'UP%d (iout vbp gp%d vdd) idac_unit_p m=%d\nUN%d (iout vbn gn%d) idac_unit_n m=%d\n' % (k, k, 2 ** k, k, k, 2 ** k)
    return t + 'ends idac_top\n'


def copy(tag, code, iout, en='vsup'):
    """One DAC instance with fixed input bits; code may be a number or a Spectre parameter name."""
    t = 'IR%s (vdd ir%s) isource dc=15u\nVE%s (en%s 0) vsource dc=%s\n' % ((tag,) * 4 + (en,))
    bits = []
    for side, sign in (('up', '>'), ('dn', '<')):
        for k in range(4, -1, -1):
            net = '%s%d%s' % (side, k, tag)
            b = '((%s)%s0 ? 1 : 0)*(floor(abs(%s)/%d)-2*floor(abs(%s)/%d))' % (code, sign, code, 2 ** k, code, 2 ** (k + 1))
            t += 'V%s (%s 0) vsource dc=vsup*%s\n' % (net, net, b)
            bits.append(net)
    return t + 'X%s (%s en%s ir%s %s vdd) idac_top\n' % (tag, ' '.join(bits), tag, tag, iout)
