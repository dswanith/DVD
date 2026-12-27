"""Current DAC drawings, all transistors and wires: one bit (idac_bit), the bias (idac_bias) and the full DAC (idac_top)."""
import idac2
from draft import Sheet

S = idac2.S
UW = dict(wn=S['wn'], ln=S['ln'], wp=S['wp'], lp=S['lp'])
VDD, VDD2 = 36, -8          # upper supply rail, and the supply line of the sink drivers
VBP, VCP, IOUT, VCN, VBN = 40, 6, 0, -4, -40


def inverter(D, x, y, names, a, q, up, wp, wn, pdn='gnd!', pup='vdd', low=None):
    """PMOS over NMOS, gates joined, input on the gate line, output at mid height. up/low: y of the supply connections."""
    D.mos(names[0], 'p', x, y + 6, q, a, pup, wp)
    D.mos(names[1], 'n', x, y - 6, q, a, pdn, wn)
    D.wire(a, (x, y + 6), (x, y - 6))
    D.wire(q, (x + 4, y + 3), (x + 4, y - 3))
    D.wire(pup, (x + 4, y + 9), (x + 4, up))
    if pdn == 'gnd!':
        D.gnd(x + 4, y - 9)
    else:
        D.wire(pdn, (x + 4, y - 9), (x + 4, low))


def bit(D, x, k):
    """One bit: source driver and unit above, sink driver and unit below, sharing the output wire."""
    u, d, gp, gn = 'up%d' % k, 'dn%d' % k, 'gp%d' % k, 'gn%d' % k
    n1, n2, n3 = 'DP%d_ib' % k, 'DP%d_i2' % k, 'DN%d_ib' % k
    m = 4 * 2 ** k
    yu, yd = 21, -21
    # source side: up -> inverter -> inverter -> last stage between vdd and vcasp
    D.wire(u, (x - 6, yu), (x + 14, yu))
    D.mos('MPU%d' % k, 'n', x, yu - 7, u, 'vdd', 'gnd!', 0.12, 10, hvt=True)
    D.wire(u, (x + 4, yu - 4), (x + 4, yu))
    D.wire('vdd', (x, yu - 7), (x - 3, yu - 7), (x - 3, VDD))
    D.gnd(x + 4, yu - 10)
    inverter(D, x + 14, yu, ('P1U%d' % k, 'N1U%d' % k), u, n1, VDD, 0.48, 0.24)
    D.wire(n1, (x + 18, yu), (x + 30, yu))
    inverter(D, x + 30, yu, ('P2U%d' % k, 'N2U%d' % k), n1, n2, VDD, 0.48, 0.24)
    D.wire(n2, (x + 34, yu), (x + 46, yu))
    inverter(D, x + 46, yu, ('P3U%d' % k, 'N3U%d' % k), n2, gp, VDD, 1.0, 0.5, pdn='vcasp', low=VCP)
    D.wire(gp, (x + 50, yu), (x + 64, yu))
    # sink side: dn -> inverter -> last stage between vcasn and ground
    D.wire(d, (x - 6, yd), (x + 30, yd))
    D.mos('MPD%d' % k, 'n', x, yd - 7, d, 'vdd', 'gnd!', 0.12, 10, hvt=True)
    D.wire(d, (x + 4, yd - 4), (x + 4, yd))
    D.wire('vdd', (x, yd - 7), (x - 3, yd - 7), (x - 3, VDD2))
    D.gnd(x + 4, yd - 10)
    inverter(D, x + 30, yd, ('P1D%d' % k, 'N1D%d' % k), d, n3, VDD2, 0.48, 0.24)
    D.wire(n3, (x + 34, yd), (x + 46, yd))
    inverter(D, x + 46, yd, ('P2D%d' % k, 'N2D%d' % k), n3, gn, VCN, 1.0, 0.5, pup='vcasn')
    D.wire(gn, (x + 50, yd), (x + 64, yd))
    # output stack: mirror, cascode switch, output, cascode switch, mirror
    X = x + 64
    xp, xn = 'UP%d_x' % k, 'UN%d_x' % k
    D.mos('MSP%d' % k, 'p', X, VDD - 5, xp, 'vbp', 'vdd', UW['wp'], UW['lp'], m)
    D.wire('vdd', (X + 4, VDD - 2), (X + 4, VDD))
    D.wire('vbp', (X, VDD - 5), (X - 3, VDD - 5), (X - 3, VBP))
    D.mos('MCP%d' % k, 'p', X, yu, 'iout', gp, xp, S['wps'], S['lsw'], m, hvt=True)
    D.wire(xp, (X + 4, VDD - 8), (X + 4, yu + 3))
    D.wire('iout', (X + 4, yu - 3), (X + 4, IOUT))
    D.wire('iout', (X + 7, IOUT), (X + 7, -2), (X + 4, -2), (X + 4, yd + 3))
    D.mos('MCN%d' % k, 'n', X, yd, 'iout', gn, xn, S['wns'], S['lsw'], m, hvt=True)
    D.wire(xn, (X + 4, yd - 3), (X + 4, -VDD + 8))
    D.mos('MSN%d' % k, 'n', X, -VDD + 5, xn, 'vbn', 'gnd!', UW['wn'], UW['ln'], m)
    D.gnd(X + 4, -VDD + 2)
    D.wire('vbn', (X, -VDD + 5), (X - 3, -VDD + 5), (X - 3, VBN))


def buses(D, x0, x1, first, last):
    """Supply and bias lines running through all bits; each stops at the last place it is used."""
    D.wire('vdd', (x0, VDD), (last + 68, VDD))
    D.wire('vdd', (first - 3, VDD2), (last + 34, VDD2))
    D.wire('vbp', (x0, VBP), (last + 61, VBP))
    D.wire('vbn', (x0, VBN), (last + 61, VBN))
    D.wire('vcasp', (x0, VCP), (last + 50, VCP))
    D.wire('vcasn', (x0, VCN), (last + 50, VCN))
    D.wire('iout', (first + 68, IOUT), (x1, IOUT))


def idac_bit():
    pins = dict(up0='input', dn0='input', vbp='input', vbn='input', vcasp='input', vcasn='input', vdd='inputOutput', iout='inputOutput')
    D = Sheet('idac_bit', pins)
    bit(D, 0, 0)
    buses(D, -12, 84, 0, 0)
    D.wire('vdd', (-9, VDD), (-9, VDD2), (-3, VDD2))
    for n, y in (('vdd', VDD), ('vbp', VBP), ('vbn', VBN), ('vcasp', VCP), ('vcasn', VCN)):
        D.pin(n, -12, y)
    D.pin('up0', -6, 21)
    D.pin('dn0', -6, -21)
    D.pin('iout', 84, IOUT, 'R')
    return D.check()


def bias(D, x, pre=''):
    """Bias: enable, reference branch, the two cascode voltages, source branch, sink branch. Leaves vbp, vcasp, vcasn, vbn
    on their bus heights at the right edge; returns that x."""
    N = lambda q: pre + q
    wn, ln, wp, lp, wns, wps, lsw, mb = S['wn'], S['ln'], S['wp'], S['lp'], S['wns'], S['wps'], S['lsw'], S['mb']
    yT, yC, yB = VDD - 5, 22, -26          # mirror PMOS, cascode PMOS, mirror NMOS rows
    yc = -14                               # cascode NMOS row
    EN, ENB, VBR = 46, -46, -35            # enable lines and the reference gate line
    CP, CN = 26, -19                       # cascode gate lines
    enb, vbr, pr = N('enb'), N('vbr'), N('pr')
    gnd = lambda X, y: D.gnd(X, y)
    # enable inverter
    inverter(D, x, 0, ('MIP', 'MIN'), 'en', enb, VDD, 0.96, 0.48)
    D.wire('en', (x - 8, 0), (x, 0))
    D.wire('en', (x - 4, 0), (x - 4, EN), (x + 78 + 66 + 44, EN))
    D.wire(enb, (x + 4, 0), (x + 8, 0), (x + 8, ENB), (x + 230, ENB))
    # reference branch: iref -> enable switch -> cascode -> mirror diode
    a = x + 20
    D.wire('iref', (x - 8, 12), (a + 4, 12), (a + 4, 7))
    D.mos('MEN', 'n', a, 4, 'iref', 'en', vbr, 4.0)
    D.wire('en', (a, 4), (a - 3, 4), (a - 3, EN))
    D.mos('BRS', 'n', a, yc, vbr, 'vcasn', N('xr'), wns, lsw, 1, hvt=True)
    D.wire(vbr, (a + 4, 1), (a + 4, yc + 3))
    D.mos('BRC', 'n', a, yB, N('xr'), vbr, 'gnd!', wn, ln, 1)
    D.wire(N('xr'), (a + 4, yc - 3), (a + 4, yB + 3))
    gnd(a + 4, yB - 3)
    D.wire(vbr, (a + 4, -5), (a - 5, -5), (a - 5, yB), (a, yB))
    D.wire(vbr, (a - 5, yB), (a - 5, VBR), (x + 100, VBR))
    D.wire('vcasn', (a, yc), (a, CN))
    # pull vbr down when disabled
    b = a + 24
    D.mos('MD1', 'n', b, yB, vbr, enb, 'gnd!', 1.0)
    D.wire(vbr, (b + 4, yB + 3), (b + 4, -3), (a + 4, -3))
    gnd(b + 4, yB - 3)
    D.wire(enb, (b, yB), (b, ENB))
    # mirror pair that feeds vcasn = resistor + diode
    c = x + 78
    D.mos('MU1', 'p', c - 26, yT, pr, 'en', 'vdd', 1.0)
    D.wire('en', (c - 26, yT), (c - 26, EN))
    D.wire('vdd', (c - 22, VDD - 2), (c - 22, VDD))
    D.mos('MQ0', 'p', c + 4, yT, pr, pr, 'vdd', wp, lp, 1, flip=True)
    D.wire('vdd', (c, VDD - 2), (c, VDD))
    D.mos('MQ1', 'p', c + 18, yT, 'vcasn', pr, 'vdd', wp, lp, 1)
    D.wire('vdd', (c + 22, VDD - 2), (c + 22, VDD))
    D.wire(pr, (c + 4, yT), (c + 18, yT))
    D.wire(pr, (c + 7, yT), (c + 7, yT - 5), (c, yT - 5))
    D.wire(pr, (c, yT - 7), (c - 22, yT - 7), (c - 22, yT - 3))
    D.wire(pr, (c, yT - 3), (c, yB + 3))
    D.mos('MR1', 'n', c - 4, yB, pr, vbr, 'gnd!', wn, ln, 1)
    gnd(c, yB - 3)
    D.wire(vbr, (c - 4, yB), (c - 4, VBR))
    D.wire('vcasn', (c + 22, yT - 3), (c + 22, -8))
    D.part('R1', 'res', c + 22, -8, 'vcasn', N('r1'), S['r'])
    D.mos('BND', 'n', c + 18, yB, N('r1'), N('r1'), 'gnd!', wns, lsw, 1, hvt=True)
    D.wire(N('r1'), (c + 22, -14), (c + 22, yB + 3))
    D.wire(N('r1'), (c + 22, -21), (c + 18, -21), (c + 18, yB))
    gnd(c + 22, yB - 3)
    # vcasn line, its decoupling and its switch-off device
    e = c + 42
    D.wire('vcasn', (c + 22, VCN), (x + 230, VCN))
    D.wire('vcasn', (a, CN), (c + 28, CN), (c + 28, VCN))
    D.part('C1', 'cap', e - 4, -10, 'vcasn', 'gnd!', 2e-11)
    D.wire('vcasn', (e - 4, VCN), (e - 4, -10))
    gnd(e - 4, -16)
    D.mos('MD3', 'n', e - 2, yB, 'vcasn', enb, 'gnd!', 1.0)
    D.wire('vcasn', (e + 2, yB + 3), (e + 2, VCN))
    gnd(e + 2, yB - 3)
    D.wire(enb, (e - 2, yB), (e - 2, ENB))
    # vcasp = vdd - diode - resistor
    f = c + 66
    D.mos('BPD', 'p', f, yT, N('r2'), N('r2'), 'vdd', wps, lsw, 1, hvt=True)
    D.wire('vdd', (f + 4, VDD - 2), (f + 4, VDD))
    D.wire(N('r2'), (f + 4, yT - 3), (f + 4, 20))
    D.wire(N('r2'), (f, yT), (f, 25), (f + 4, 25))
    D.part('R2', 'res', f + 4, 20, N('r2'), 'vcasp', S['r'])
    D.wire('vcasp', (f + 4, 14), (f + 4, VCP))
    D.wire('vcasp', (f + 4, VCP), (f + 4, yB + 3))
    D.mos('MR2', 'n', f, yB, 'vcasp', vbr, 'gnd!', wn, ln, 1)
    gnd(f + 4, yB - 3)
    D.wire(vbr, (f, yB), (f, VBR))
    D.wire('vcasp', (f + 4, VCP), (x + 230, VCP))
    D.part('C2', 'cap', f - 14, 18, 'vdd', 'vcasp', 2e-11)
    D.wire('vdd', (f - 14, 18), (f - 14, VDD))
    D.wire('vcasp', (f - 14, 12), (f - 14, 9), (f + 4, 9))
    D.mos('MU3', 'p', f + 18, yT, 'vcasp', 'en', 'vdd', 1.0)
    D.wire('vdd', (f + 22, VDD - 2), (f + 22, VDD))
    D.wire('vcasp', (f + 22, yT - 3), (f + 22, VCP))
    D.wire('en', (f + 18, yT), (f + 18, EN))
    # source branch
    g = f + 44
    D.mos('MU2', 'p', g, yT, 'vbp', 'en', 'vdd', 1.0)
    D.wire('vdd', (g + 4, VDD - 2), (g + 4, VDD))
    D.wire('en', (g, yT), (g, EN))
    h = g + 26
    D.mos('BPC', 'p', h, yT, N('xp'), 'vbp', 'vdd', wp, lp, mb)
    D.wire('vdd', (h + 4, VDD - 2), (h + 4, VDD))
    D.mos('BPS', 'p', h, 18, 'vbp', 'vcasp', N('xp'), wps, lsw, mb, hvt=True)
    D.wire(N('xp'), (h + 4, yT - 3), (h + 4, 21))
    D.wire('vcasp', (h, 18), (h - 2, 18), (h - 2, VCP))
    D.wire('vbp', (h + 4, 15), (h + 4, yc + 3))
    D.wire('vbp', (h + 4, 11), (g + 4, 11), (g + 4, yT - 3))
    D.wire('vbp', (h - 6, 11), (h - 6, VBP))
    D.wire('vbp', (h - 6, yT), (h, yT))
    D.mos('BNM', 'n', h, yc, 'vbp', 'vcasn', N('xm'), wns, lsw, mb, hvt=True)
    D.wire(N('xm'), (h + 4, yc - 3), (h + 4, yB + 3))
    D.mos('BNC', 'n', h, yB, N('xm'), vbr, 'gnd!', wn, ln, mb)
    gnd(h + 4, yB - 3)
    D.wire(vbr, (x + 100, VBR), (h, VBR), (h, yB))
    D.wire('vcasn', (h, yc), (h - 2, yc), (h - 2, VCN))
    # sink branch
    j = h + 28
    D.mos('BQC', 'p', j, yT, N('xq'), 'vbp', 'vdd', wp, lp, mb)
    D.wire('vdd', (j + 4, VDD - 2), (j + 4, VDD))
    D.wire('vbp', (j, yT), (j - 3, yT), (j - 3, VBP))
    D.mos('BQS', 'p', j, 18, 'vbn', 'vcasp', N('xq'), wps, lsw, mb, hvt=True)
    D.wire(N('xq'), (j + 4, yT - 3), (j + 4, 21))
    D.wire('vcasp', (j, 18), (j - 2, 18), (j - 2, VCP))
    D.wire('vbn', (j + 4, 15), (j + 4, yc + 3))
    D.mos('BNS', 'n', j, yc, 'vbn', 'vcasn', N('xn'), wns, lsw, mb, hvt=True)
    D.wire('vcasn', (j, yc), (j - 2, yc), (j - 2, VCN))
    D.wire(N('xn'), (j + 4, yc - 3), (j + 4, yB + 3))
    D.mos('BNO', 'n', j, yB, N('xn'), 'vbn', 'gnd!', wn, ln, mb)
    gnd(j + 4, yB - 3)
    D.wire('vbn', (j + 4, -8), (j - 6, -8), (j - 6, yB), (j, yB))
    D.wire('vbn', (j - 6, yB), (j - 6, VBN))
    q = j + 26
    D.mos('MD2', 'n', q, yB, 'vbn', enb, 'gnd!', 1.0)
    D.wire('vbn', (q + 4, yB + 3), (q + 4, -6), (j + 4, -6))
    gnd(q + 4, yB - 3)
    D.wire(enb, (x + 230, ENB), (q, ENB), (q, yB))
    D.wire('vdd', (x + 4, VDD), (j + 4, VDD))
    D.wire('vbp', (h - 6, VBP), (j + 38, VBP))
    D.wire('vbn', (j - 6, VBN), (j + 38, VBN))
    D.wire('vcasp', (x + 230, VCP), (j + 38, VCP))
    D.wire('vcasn', (x + 230, VCN), (j + 38, VCN))
    return j + 38


def idac_bias():
    D = Sheet('idac_bias', dict(iref='inputOutput', en='input', vdd='inputOutput', vbn='output', vcasn='output', vbp='output', vcasp='output'))
    x1 = bias(D, 0)
    D.wire('vdd', (-8, VDD), (4, VDD))
    D.pin('vdd', -8, VDD); D.pin('en', -8, 0); D.pin('iref', -8, 12)
    for n, y in (('vbp', VBP), ('vcasp', VCP), ('vcasn', VCN), ('vbn', VBN)):
        D.pin(n, x1, y, 'R')
    return D.check()


def idac_top():
    pins = dict(en='input', iref='inputOutput', vdd='inputOutput', iout='inputOutput')
    pins.update({'%s%d' % (s, k): 'input' for s in ('up', 'dn') for k in range(5)})
    D = Sheet('idac_top', pins)
    x1 = bias(D, 0, 'XB_')
    # the enable input has the same weak pull-down as the code inputs
    D.mos('MPE', 'n', -26, -7, 'en', 'vdd', 'gnd!', 0.12, 10, hvt=True)
    D.wire('en', (-22, -4), (-22, 0))
    D.wire('en', (-32, 0), (-8, 0))
    D.gnd(-22, -10)
    D.wire('vdd', (-26, -7), (-29, -7), (-29, VDD))
    first, pitch = x1 + 14, 92
    for k in range(5):
        bit(D, first + pitch * k, k)
    last = first + 4 * pitch
    buses(D, x1, last + 84, first, last)
    D.wire('vdd', (-32, VDD), (x1, VDD))
    D.wire('vdd', (first - 9, VDD), (first - 9, VDD2), (first - 3, VDD2))
    D.pin('vdd', -32, VDD); D.pin('en', -32, 0); D.pin('iref', -32, 12)
    D.wire('iref', (-32, 12), (-8, 12))
    for k in range(5):
        D.pin('up%d' % k, first + pitch * k - 6, 21)
        D.pin('dn%d' % k, first + pitch * k - 6, -21)
    D.pin('iout', last + 84, IOUT, 'R')
    return D.check()


if __name__ == '__main__':
    import os
    from g90 import ROOT
    for f in (idac_bit, idac_bias, idac_top):
        D = f()
        print(D.name, len(D.dev), 'parts', D.preview(os.path.join(ROOT, 'raw_tmp', 'pv_%s.png' % D.name), 9 if f is not idac_top else 5))
