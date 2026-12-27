"""Drawings of the other analog blocks, flat to transistors: oscillator, divider, TDC ring, flip-flop, loop filter,
phase detector, pulse generator, V-to-I, reference buffer, switches."""
import json, os
from draft import Sheet
from sheets_idac import inverter
from g90 import ROOT
import sro, diag

I, O, B = 'input', 'output', 'inputOutput'


def tg(D, x, y, names, top, bot, gp, gn, wp, wn, l=0.1):
    """Transmission gate: PMOS left (gate on the left), NMOS right (gate on the right), ends joined above and below."""
    D.mos(names[0], 'p', x, y, bot, gp, top, wp, l)
    D.mos(names[1], 'n', x + 24, y, top, gn, bot, wn, l, flip=True)
    for net, k in ((top, 3), (bot, -3)):
        D.wire(net, (x + 4, y + k), (x + 4, y + 2 * k))
        D.wire(net, (x + 20, y + k), (x + 20, y + 2 * k))
        D.wire(net, (x + 4, y + 2 * k), (x + 12, y + 2 * k))
        D.wire(net, (x + 12, y + 2 * k), (x + 20, y + 2 * k))
    return x + 12, y + 6, y - 6


def inv_cell(name, wp, wn):
    D = Sheet(name, dict(a=I, y=O, vdd=B, vss=B))
    D.mos('MP', 'p', 0, 5, 'y', 'a', 'vdd', wp)
    D.mos('MN', 'n', 0, -5, 'y', 'a', 'vss', wn, bulk='vss')
    D.wire('a', (0, 5), (0, -5)); D.wire('a', (-8, 0), (0, 0))
    D.wire('y', (4, 2), (4, -2)); D.wire('y', (4, 0), (16, 0))
    D.wire('vdd', (-8, 12), (4, 12), (4, 8)); D.wire('vss', (-8, -12), (4, -12), (4, -8))
    D.pin('a', -8, 0); D.pin('y', 16, 0); D.pin('vdd', -8, 12); D.pin('vss', -8, -12)
    return D.check()


# ---- oscillator --------------------------------------------------------------------------------------------------
def delay_cell(D, x, pre, n, xrail, gnd='gnd!', low=None):
    """Two main inverters outside, the cross-coupled latch in the middle. n: inp inn outp outn x. Inputs come in at
    y = 0 and -14 on the left; outputs leave at the same heights at x + 108."""
    s = sro.S
    wp, wn, r = s['wp'], s['wn'], s['r']
    bn = dict(bulk=gnd)
    P = lambda nm, X, d, g, w, f=False: D.mos(pre + nm, 'p', X, 5, d, g, n['x'], w, flip=f)
    N = lambda nm, X, d, g, w, f=False: D.mos(pre + nm, 'n', X, -5, d, g, gnd, w, flip=f, **bn)
    P('MPP', x, n['outp'], n['inp'], wp); N('MNP', x, n['outp'], n['inp'], wn)
    P('MPLP', x + 40, n['outp'], n['outn'], wp * r, True); N('MNLP', x + 40, n['outp'], n['outn'], wn * r, True)
    P('MPLN', x + 48, n['outn'], n['outp'], wp * r); N('MNLN', x + 48, n['outn'], n['outp'], wn * r)
    P('MPN', x + 88, n['outn'], n['inn'], wp, True); N('MNN', x + 88, n['outn'], n['inn'], wn, True)
    for X in (x + 4, x + 36, x + 52, x + 84):
        D.wire(n['x'], (X, 8), (X, xrail))
        if low is None:
            D.gnd(X, -8)
        else:
            D.wire(gnd, (X, -8), (X, low))
    for net, a, b in ((n['outp'], x + 4, x + 36), (n['outn'], x + 52, x + 84)):
        D.wire(net, (a, 2), (a, 0)); D.wire(net, (a, 0), (a, -2)); D.wire(net, (a, 0), (b, 0))
        D.wire(net, (b, 2), (b, 0)); D.wire(net, (b, 0), (b, -2))
    D.wire(n['inp'], (x, 5), (x, -5)); D.wire(n['inp'], (x - 6, 0), (x, 0))
    D.wire(n['outn'], (x + 40, 5), (x + 40, -5)); D.wire(n['outn'], (x + 40, 1), (x + 52, 1))
    D.wire(n['outp'], (x + 48, 5), (x + 48, -5)); D.wire(n['outp'], (x + 36, -1), (x + 48, -1))
    D.wire(n['inn'], (x - 6, -14), (x + 92, -14), (x + 92, 0), (x + 88, 0)); D.wire(n['inn'], (x + 88, 5), (x + 88, -5))
    D.wire(n['outp'], (x + 14, 0), (x + 14, -12), (x + 98, -12), (x + 98, 0), (x + 108, 0))
    D.wire(n['outn'], (x + 84, -1), (x + 102, -1), (x + 102, -14), (x + 108, -14))


def stage():
    D = Sheet('stage', dict(inp=I, inn=I, outp=O, outn=O, x=B, vdd=B, vss=B))
    delay_cell(D, 0, '', {k: k for k in ('inp', 'inn', 'outp', 'outn', 'x')}, 14, 'vss', -20)
    D.wire('x', (-6, 14), (84, 14)); D.wire('vss', (-6, -20), (84, -20))
    D.pin('inp', -6, 0); D.pin('inn', -6, -14); D.pin('outp', 108, 0); D.pin('outn', 108, -14)
    D.pin('x', -6, 14); D.pin('vss', -6, -20)
    D.wire('vdd', (-6, 20), (4, 20)); D.pin('vdd', -6, 20)      # n-well tie (bulk of the PMOS)
    return D.check()


def sro_v():
    s = sro.S
    pins = dict(vctrl=I, iref=B, ckp=O, ckn=O, p2=O, p4=O, x=B, vdd=B)
    pins.update({'cb%d' % k: I for k in range(5)})
    D = Sheet('sro_v', pins)
    XR, V, PM = 16, 52, 47                                       # ring supply, vdd rail, mirror row
    L = 114
    for i in range(4):
        a, b = (str(i) if i else '4'), str(i + 1)
        inp, inn = ('n4', 'p4') if i == 0 else ('p' + a, 'n' + a)
        delay_cell(D, L * i, 'S%d_' % (i + 1), dict(inp=inp, inn=inn, outp='p' + b, outn='n' + b, x='x'), XR)
        D.tag('p' + b, L * i + 104, 0); D.tag('n' + b, L * i + 104, -14)
    e = 3 * L + 108
    # the last stage returns to the first with the wires swapped, which gives the odd inversion the ring needs
    D.wire('p4', (e, 0), (e + 6, 0), (e + 6, -20), (-12, -20), (-12, -14), (-6, -14))
    D.wire('n4', (e, -14), (e + 2, -14), (e + 2, -24), (-16, -24), (-16, 0), (-6, 0))
    D.wire('x', (-20, XR), (3 * L + 84, XR)); D.pin('x', -20, XR)
    # current sources: reference, base current, five switched bands
    D.wire('vdd', (-32, V), (246, V)); D.pin('vdd', -32, V)
    D.mos('MBIAS0', 'p', 8, PM, 'iref', 'iref', 'vdd', s['wu'], 0.5, flip=True)
    D.wire('vdd', (4, PM + 3), (4, V)); D.wire('iref', (4, PM - 3), (4, 38)); D.wire('iref', (4, 38), (4, 28), (-20, 28)); D.pin('iref', -20, 28)
    D.wire('iref', (4, 38), (14, 38), (14, PM)); D.wire('iref', (8, PM), (14, PM))
    D.mos('MPB', 'p', 24, PM, 'x', 'iref', 'vdd', s['wu'], 0.5, s['mbase'])
    D.wire('iref', (14, PM), (24, PM)); D.wire('vdd', (28, PM + 3), (28, V)); D.wire('x', (28, PM - 3), (28, XR))
    D.wire('iref', (18, PM), (18, 56), (46 + 4 * 30 - 3, 56))
    for k in range(5):
        X = 46 + 30 * k
        D.mos('MPC%d' % k, 'p', X, PM, 'nc%d' % k, 'iref', 'vdd', s['wband'] * s['wu'] / 1.2, 0.5, 2 ** k)
        D.wire('vdd', (X + 4, PM + 3), (X + 4, V)); D.wire('iref', (X, PM), (X - 3, PM), (X - 3, 56))
        D.mos('MSC%d' % k, 'p', X, 34, 'x', 'cb%d' % k, 'nc%d' % k, s['msw'] * 2 ** k)
        D.wire('nc%d' % k, (X + 4, PM - 3), (X + 4, 37)); D.wire('x', (X + 4, 31), (X + 4, XR))
        D.wire('cb%d' % k, (X - 12, 34), (X, 34)); D.pin('cb%d' % k, X - 12, 34)
    # fine control: vctrl -> degenerated NMOS -> PMOS mirror into x
    F = 230
    D.mos('MPF0', 'p', F, PM, 'nf', 'nf', 'vdd', s['wf'], 0.5, flip=True)
    D.wire('vdd', (F - 4, PM + 3), (F - 4, V)); D.wire('nf', (F - 4, PM - 3), (F - 4, 41)); D.wire('nf', (F - 4, 41), (F - 4, 37))
    D.wire('nf', (F - 4, 41), (F + 5, 41), (F + 5, PM)); D.wire('nf', (F, PM), (F + 5, PM)); D.wire('nf', (F + 5, PM), (F + 12, PM))
    D.mos('MPF', 'p', F + 12, PM, 'x', 'nf', 'vdd', s['wf'], 0.5)
    D.wire('vdd', (F + 16, PM + 3), (F + 16, V)); D.wire('x', (F + 16, PM - 3), (F + 16, XR))
    D.mos('MNF', 'n', F - 8, 34, 'nf', 'vctrl', 'nr', s['wnf'], 0.5)
    D.wire('vctrl', (F - 20, 34), (F - 8, 34)); D.pin('vctrl', F - 20, 34)
    D.part('RDEG', 'res', F - 4, 28, 'nr', 'gnd!', s['rdeg']); D.wire('nr', (F - 4, 31), (F - 4, 28)); D.gnd(F - 4, 22)
    D.part('CX', 'cap', 282, 30, 'x', 'gnd!', s['cx']); D.wire('x', (282, 30), (278, 30), (278, XR)); D.gnd(282, 24)
    # one identical buffer on every ring node; the p3 and n3 signals also go to the output buffers
    TY, TV = -46, -32
    for i in range(4):
        for q, (side, off) in enumerate((('p', 0), ('n', 40))):
            net, X = side + str(i + 1), L * i + 18 + off
            nm = 'TB%d_' % (2 * i + q)
            tap = {'p': (L * i + 106, 0), 'n': (L * i + 104, -14)}[side]
            lane = -27 if side == 'p' else -29
            if side == 'p':
                D.wire(net, (tap[0], 0), (tap[0], lane - 2 * 0), (X - 5, lane), (X - 5, TY), (X, TY))
            else:
                D.wire(net, (tap[0], -14), (tap[0], lane), (X - 5, lane), (X - 5, TY), (X, TY))
            inverter(D, X, TY, (nm + 'MP', nm + 'MN'), net, 'tb%d' % (2 * i + q), TV, 0.5, 0.25)
            D.wire('tb%d' % (2 * i + q), (X + 4, TY), (X + 14, TY))
    D.wire('vdd', (-26, TV), (3 * L + 62, TV)); D.wire('vdd', (-26, V), (-26, TV))
    for net, x0 in (('p2', L + 13), ('p4', 3 * L + 13)):
        D.wire(net, (x0, TY), (x0, -62), (x0 + 6, -62)); D.pin(net, x0 + 6, -62)
    for side, y, net, x0 in (('p', -74, 'p3', 2 * L + 13), ('n', -104, 'n3', 2 * L + 53)):
        D.wire(net, (x0, TY), (x0, -64 if side == 'p' else -66), (10 if side == 'p' else 4, -64 if side == 'p' else -66),
               (10 if side == 'p' else 4, y))
        X = 10 if side == 'p' else 4
        a, b, c = 'a' + side, 'b' + side, 'c' + side
        D.part('CC' + side, 'cap', X, y, net, a, 2e-14)
        D.wire(a, (X, y - 6), (X, y - 10), (30, y - 10))
        V2 = y + 4
        D.wire('vdd', (-26, V2), (94, V2)); D.wire('vdd', (-26, TV if side == 'p' else -70), (-26, V2))
        inverter(D, 30, y - 10, ('B1%s_MP' % side, 'B1%s_MN' % side), a, b, V2, 1.0, 0.5)
        D.wire(b, (34, y - 10), (60, y - 10))
        inverter(D, 60, y - 10, ('B2%s_MP' % side, 'B2%s_MN' % side), b, c, V2, 1.0, 0.5)
        D.wire(c, (64, y - 10), (90, y - 10))
        inverter(D, 90, y - 10, ('B3%s_MP' % side, 'B3%s_MN' % side), c, 'ck' + side, V2, 1.0, 0.5)
        D.wire('ck' + side, (94, y - 10), (108, y - 10)); D.pin('ck' + side, 108, y - 10)
        # self-bias resistor across the first inverter
        D.wire(a, (22, y - 10), (22, y - 15)); D.part('RF' + side, 'res', 22, y - 15, a, b, 5e4)
        D.wire(b, (22, y - 21), (22, y - 23), (50, y - 23), (50, y - 10))
    return D.check()


# ---- divider ------------------------------------------------------------------------------------------------------
def tspc(D, x, pre, ck, out, vd=34):
    q = lambda s: pre + s
    m1, a, b, qb, m2, m3 = (q(s) for s in ('m1', 'a', 'b', 'qb', 'm2', 'm3'))
    M = lambda nm, k, X, y, d, g, s, w: D.mos(q(nm), k, x + X, y, d, g, s, w)
    W = lambda net, *p: D.wire(net, *[(x + u, v) for u, v in p])
    M('P1', 'p', 0, 26, m1, qb, 'vdd', 2.4); M('P2', 'p', 0, 18, a, ck, m1, 2.4); M('N1', 'n', 0, -10, a, qb, 'gnd!', 0.6)
    M('P3', 'p', 26, 22, b, ck, 'vdd', 1.6); M('N2', 'n', 26, -2, b, a, m2, 1.2); M('N3', 'n', 26, -10, m2, ck, 'gnd!', 1.2)
    M('P4', 'p', 52, 22, qb, b, 'vdd', 1.6); M('N4', 'n', 52, -2, qb, ck, m3, 1.2); M('N5', 'n', 52, -10, m3, b, 'gnd!', 1.2)
    inverter(D, x + 78, 8, (q('P5'), q('N6')), qb, out, vd, 1.6, 0.8)
    for X, y in ((4, 29), (30, 25), (56, 25)):
        W('vdd', (X, y), (X, vd))
    for X in (4, 30, 56):
        D.gnd(x + X, -13)
    W(m1, (4, 23), (4, 21)); W(a, (4, 15), (4, 4)); W(a, (4, 4), (4, -7)); W(a, (4, 4), (18, 4), (18, -2), (26, -2))
    W(b, (30, 19), (30, 8)); W(b, (30, 8), (30, 1)); W(m2, (30, -5), (30, -7))
    W(b, (30, 8), (42, 8)); W(b, (42, 8), (42, 22), (52, 22)); W(b, (42, 8), (42, -10), (52, -10))
    W(qb, (56, 19), (56, 8)); W(qb, (56, 8), (56, 1)); W(m3, (56, -5), (56, -7)); W(qb, (56, 8), (78, 8))
    W(qb, (68, 8), (68, -24), (-5, -24), (-5, -10)); W(qb, (-5, -10), (0, -10)); W(qb, (-5, -10), (-5, 26), (0, 26))
    W(ck, (-10, 8), (-10, 39), (22, 39), (22, 22), (26, 22)); W(ck, (0, 18), (-2.5, 18), (-2.5, 39))
    W(ck, (-10, 8), (-10, -20), (22, -20)); W(ck, (22, -20), (22, -10), (26, -10)); W(ck, (22, -20), (47, -20), (47, -2), (52, -2))


def tspc2():
    D = Sheet('tspc2', dict(ck=I, out=O, vdd=B))
    tspc(D, 0, '', 'ck', 'out')
    D.wire('vdd', (-16, 34), (82, 34)); D.pin('vdd', -16, 34); D.wire('ck', (-16, 8), (-10, 8)); D.pin('ck', -16, 8)
    D.wire('out', (82, 8), (94, 8)); D.pin('out', 94, 8)
    return D.check()


def div32():
    D = Sheet('div32', dict(ck=I, fdiv=O, vdd=B))
    nets = ['ck', 'c2', 'c4', 'c8', 'c16', 'fdiv']
    for i in range(5):
        x = 104 * i
        tspc(D, x, 'D%d_' % i, nets[i], nets[i + 1])
        D.wire(nets[i + 1], (x + 82, 8), (x + 94, 8))
        if i < 4:
            D.tag(nets[i + 1], x + 84, 8)
    D.wire('vdd', (-16, 34), (498, 34)); D.pin('vdd', -16, 34); D.wire('ck', (-16, 8), (-10, 8)); D.pin('ck', -16, 8)
    D.pin('fdiv', 510, 8)
    return D.check()


# ---- TDC ----------------------------------------------------------------------------------------------------------
def ring7():
    pins = {'t%d' % i: O for i in range(1, 8)}
    pins.update(xt=B, vdd=B)
    D = Sheet('ring7', pins)
    L = 58
    for i in range(1, 8):
        x, a, y = L * (i - 1), 'r%d' % (i - 1 if i > 1 else 7), 'r%d' % i
        inverter(D, x, 0, ('MP%d' % i, 'MN%d' % i), a, y, 14, 1.2, 0.6, pup='xt')
        if i < 7:
            D.wire(y, (x + 4, 0), (x + L, 0))
        D.tag(y, x + 14, 0)
        D.wire(y, (x + 11, 0), (x + 11, -32), (x + 16, -32))
        inverter(D, x + 16, -32, ('RP%d' % i, 'RN%d' % i), y, 'u%d' % i, -19, 0.4, 0.8)
        D.wire('u%d' % i, (x + 20, -32), (x + 34, -32))
        inverter(D, x + 34, -32, ('BP%d' % i, 'BN%d' % i), 'u%d' % i, 't%d' % i, -19, 0.8, 0.4)
        D.wire('t%d' % i, (x + 38, -32), (x + 48, -32)); D.pin('t%d' % i, x + 48, -32)
    e = 6 * L
    D.wire('r7', (e + 4, 0), (e + 22, 0), (e + 22, 19), (-6, 19), (-6, 0), (0, 0))
    D.wire('xt', (-12, 14), (e + 34, 14)); D.pin('xt', -12, 14)
    D.part('CX', 'cap', e + 34, 10, 'xt', 'gnd!', 5e-14); D.wire('xt', (e + 34, 14), (e + 34, 10)); D.gnd(e + 34, 4)
    D.wire('vdd', (-12, -19), (e + 38, -19)); D.pin('vdd', -12, -19)
    return D.check()


def nand(D, x, y, n, a, b, q, bx, up):
    """Two-input NAND. a arrives at (x, y + 2); b runs up the line x = bx on the left."""
    D.mos(n + 'PA', 'p', x, y + 8, q, a, 'vdd', 0.8); D.mos(n + 'PB', 'p', x + 16, y + 8, q, b, 'vdd', 0.8)
    D.mos(n + 'NA', 'n', x, y - 4, q, a, n + 'm', 0.8); D.mos(n + 'NB', 'n', x, y - 12, n + 'm', b, 'gnd!', 0.8)
    D.wire('vdd', (x + 4, y + 11), (x + 4, up)); D.wire('vdd', (x + 20, y + 11), (x + 20, up))
    D.wire(a, (x, y + 8), (x, y - 4)); D.wire(n + 'm', (x + 4, y - 7), (x + 4, y - 9)); D.gnd(x + 4, y - 15)
    D.wire(q, (x + 4, y + 5), (x + 4, y + 2)); D.wire(q, (x + 4, y + 2), (x + 4, y - 1))
    D.wire(q, (x + 4, y + 2), (x + 20, y + 2)); D.wire(q, (x + 20, y + 5), (x + 20, y + 2))
    D.wire(b, (x, y - 12), (bx, y - 12)); D.wire(b, (bx, y - 12), (bx, y + 14), (x + 13, y + 14), (x + 13, y + 8), (x + 16, y + 8))


def saff():
    D = Sheet('saff', dict(d=I, db=I, ck=I, q=O, qb=O, vdd=B))
    V = 22
    M = D.mos
    M('M2', 'n', 0, -14, 'x1', 'd', 'tail', 1.0); M('M3', 'n', 36, -14, 'x2', 'db', 'tail', 1.0, flip=True)
    M('M4', 'n', 8, -4, 'o1', 'o2', 'x1', 0.5, flip=True); M('M5', 'n', 28, -4, 'o2', 'o1', 'x2', 0.5)
    M('M6', 'p', 8, 14, 'o1', 'o2', 'vdd', 1.0, flip=True); M('M7', 'p', 28, 14, 'o2', 'o1', 'vdd', 1.0)
    M('M1', 'n', 14, -28, 'tail', 'ck', 'gnd!', 2.0); D.gnd(18, -31)
    for X, o, y in ((4, 'o1', 3), (32, 'o2', 7)):
        D.wire('vdd', (X, 17), (X, V)); D.wire(o, (X, 11), (X, y)); D.wire(o, (X, y), (X, -1))
    D.wire('x1', (4, -7), (4, -9)); D.wire('x1', (4, -9), (4, -11)); D.wire('x2', (32, -7), (32, -9)); D.wire('x2', (32, -9), (32, -11))
    D.wire('o2', (8, 14), (8, -4)); D.wire('o2', (8, 7), (32, 7)); D.wire('o1', (28, 14), (28, -4)); D.wire('o1', (4, 3), (28, 3))
    D.wire('tail', (4, -17), (4, -21), (18, -21)); D.wire('tail', (18, -21), (32, -21), (32, -17)); D.wire('tail', (18, -21), (18, -25))
    # precharge devices: outputs and internal nodes go to vdd while ck is low
    for nm, X, f, net, path in (('MR0', -14, False, 'o1', [(-10, 11), (-10, 1), (4, 1)]), ('MR2', -30, False, 'x1', [(-26, 11), (-26, -9), (4, -9)]),
                                ('MR1', 50, True, 'o2', [(46, 11), (46, 9), (32, 9)]), ('MR3', 66, True, 'x2', [(62, 11), (62, -9), (32, -9)])):
        M(nm, 'p', X, 14, net, 'ck', 'vdd', 0.5, flip=f)
        D.wire('vdd', (path[0][0], 17), (path[0][0], V)); D.wire(net, *path); D.wire('ck', (X, 14), (X, 27))
    D.wire('ck', (-38, 27), (66, 27)); D.wire('ck', (-38, 27), (-38, -28), (14, -28)); D.wire('ck', (-46, -28), (-38, -28)); D.pin('ck', -46, -28)
    D.wire('d', (-46, -14), (0, -14)); D.pin('d', -46, -14)
    D.wire('db', (-46, -36), (42, -36), (42, -14), (36, -14)); D.pin('db', -46, -36)
    # output latch: two cross-coupled NAND gates
    x, y1, y2 = 104, 24, -28
    U, U2 = 42, -10
    D.wire('vdd', (-46, V), (74, V)); D.pin('vdd', -46, V); D.wire('vdd', (74, V), (74, U), (x + 20, U)); D.wire('vdd', (74, V), (74, U2), (x + 20, U2))
    nand(D, x, y1, 'G1', 'o1', 'qb', 'q', x - 5, U)
    nand(D, x, y2, 'G2', 'o2', 'q', 'qb', x - 9, U2)
    D.wire('o1', (28, 14), (28, 19), (84, 19), (84, y1 + 2), (x, y1 + 2))
    D.wire('o2', (32, 5), (80, 5), (80, y2 + 2), (x, y2 + 2))
    D.wire('q', (x + 20, y1 + 2), (x + 28, y1 + 2)); D.wire('q', (x + 28, y1 + 2), (x + 28, 3), (x - 9, 3), (x - 9, y2 + 14)); D.wire('q', (x + 28, y1 + 2), (x + 42, y1 + 2)); D.pin('q', x + 42, y1 + 2)
    D.wire('qb', (x + 20, y2 + 2), (x + 34, y2 + 2)); D.wire('qb', (x + 34, y2 + 2), (x + 34, -3), (x - 5, -3), (x - 5, y1 - 12)); D.wire('qb', (x + 34, y2 + 2), (x + 42, y2 + 2)); D.pin('qb', x + 42, y2 + 2)
    return D.check()


# ---- phase loop ---------------------------------------------------------------------------------------------------
def loop_filter():
    D = Sheet('loop_filter', dict(vctrl=B, byp=I, bypb=I, pre=I, preb=I, vmid=B, vdd=B))
    D.wire('vctrl', (-10, 12), (76, 12)); D.pin('vctrl', -10, 12)
    D.part('C2', 'cap', 0, 6, 'vctrl', 'gnd!', 4.5e-12); D.wire('vctrl', (0, 12), (0, 6)); D.gnd(0, 0)
    D.part('R1', 'res', 16, 8, 'vctrl', 'a', 1900.0); D.wire('vctrl', (16, 12), (16, 8)); D.wire('a', (16, 2), (16, -6))
    D.part('C1', 'cap', 16, -10, 'a', 'gnd!', 7.2e-11); D.wire('a', (16, -6), (16, -10)); D.gnd(16, -16)
    c, _, _ = tg(D, 30, 3, ('MBP', 'MBN'), 'vctrl', 'a', 'bypb', 'byp', 40.0, 20.0)
    D.wire('vctrl', (c, 9), (c, 12)); D.wire('a', (c, -3), (c, -6), (16, -6))
    D.wire('bypb', (30, 3), (26, 3), (26, -20), (-10, -20)); D.pin('bypb', -10, -20)
    D.wire('byp', (54, 3), (58, 3), (58, -24), (-10, -24)); D.pin('byp', -10, -24)
    c, _, _ = tg(D, 72, 3, ('MPP', 'MPN'), 'vctrl', 'vmid', 'preb', 'pre', 8.0, 4.0)
    D.wire('vctrl', (76, 12), (c, 12), (c, 9)); D.wire('vmid', (c, -3), (c, -16), (-10, -16)) if False else D.wire('vmid', (c, -3), (c, -28), (-10, -28))
    D.pin('vmid', -10, -28)
    D.wire('preb', (72, 3), (68, 3), (68, -32), (-10, -32)); D.pin('preb', -10, -32)
    D.wire('pre', (96, 3), (100, 3), (100, -36), (-10, -36)); D.pin('pre', -10, -36)
    D.wire('vdd', (-10, 18), (0, 18)); D.pin('vdd', -10, 18)
    return D.check()


def s_idac():
    D = Sheet('s_idac', dict(iin=B, vctrl=B, en=I, enb=I, vdd=B))
    c, t, b = tg(D, 0, 0, ('MP', 'MN'), 'iin', 'vctrl', 'enb', 'en', 20.0, 10.0)
    D.wire('iin', (c, t), (c, 12), (-12, 12)); D.pin('iin', -12, 12); D.wire('vctrl', (c, b), (c, -12), (36, -12)); D.pin('vctrl', 36, -12, 'R')
    D.wire('enb', (-12, 0), (0, 0)); D.pin('enb', -12, 0); D.wire('en', (24, 0), (36, 0)); D.pin('en', 36, 0, 'R')
    D.wire('vdd', (-12, 18), (0, 18)); D.pin('vdd', -12, 18)
    D.wire('gnd!', (-4, -14), (0, -14), (0, -16)); D.gnd(0, -16)          # substrate tie: bulk of the NMOS
    return D.check()


def sspd_iq():
    D = Sheet('sspd_iq', dict(ip=I, **{'in': I}, qp=I, qn=I, ck=I, ckb=I, sp=O, sn=O, sqp=O, sqn=O, vdd=B))
    for i, (nm, v, s) in enumerate((('IP', 'ip', 'sp'), ('IN', 'in', 'sn'), ('QP', 'qp', 'sqp'), ('QN', 'qn', 'sqn'))):
        x = 52 * i
        c, t, b = tg(D, x, 0, ('MP' + nm, 'MN' + nm), v, s, 'ckb', 'ck', 8.0, 4.0)
        D.wire(v, (c, t), (c, 20)); D.pin(v, c, 20)
        D.wire('ckb', (x, 0), (x - 3, 0), (x - 3, 12)); D.wire('ck', (x + 24, 0), (x + 27, 0), (x + 27, 15))
        D.wire(s, (c, b), (c, -10)); D.part('C' + nm, 'cap', c, -10, s, 'gnd!', 1e-13); D.gnd(c, -16)
        D.wire(s, (c, -8), (c + 18, -8)); D.pin(s, c + 18, -8)
    D.wire('ckb', (-14, 12), (153, 12)); D.pin('ckb', -14, 12); D.wire('ck', (-14, 15), (183, 15)); D.pin('ck', -14, 15)
    D.wire('vdd', (-14, 26), (0, 26)); D.pin('vdd', -14, 26)
    return D.check()


def gm_stage(D, x, inp, inn, ib, out, tailname, sizes, en=None):
    """NMOS pair, PMOS mirror load, mirrored tail. Output on the right at (x + 32, 6)."""
    D.mos('MIP', 'n', x, -4, 'd1', inp, tailname, 4.0, 0.2); D.mos('MIN', 'n', x + 36, -4, out, inn, tailname, 4.0, 0.2, flip=True)
    D.mos('ML1', 'p', x + 8, 16, 'd1', 'd1', 'vdd', 4.0, 0.5, flip=True); D.mos('ML2', 'p', x + 28, 16, out, 'd1', 'vdd', 4.0, 0.5)
    for X in (x + 4, x + 32):
        D.wire('vdd', (X, 19), (X, 24))
    D.wire('d1', (x + 4, 13), (x + 4, 10)); D.wire('d1', (x + 4, 10), (x + 4, -1)); D.wire('d1', (x + 4, 10), (x + 18, 10), (x + 18, 16)); D.wire('d1', (x + 8, 16), (x + 18, 16)); D.wire('d1', (x + 18, 16), (x + 28, 16))
    D.wire(out, (x + 32, 13), (x + 32, 6)); D.wire(out, (x + 32, 6), (x + 32, -1))
    D.wire(tailname, (x + 4, -7), (x + 4, -10), (x + 18, -10)); D.wire(tailname, (x + 18, -10), (x + 32, -10), (x + 32, -7))


def vic():
    D = Sheet('vic', dict(inp=I, inn=I, pul=I, pulb=I, ibias=B, iout=B, vmid=B, vdd=B))
    gm_stage(D, 0, 'inp', 'inn', 'ibias', 'gmo', 'tail', None)
    D.wire('inp', (-28, -4), (0, -4)); D.pin('inp', -28, -4); D.wire('inn', (-28, -32), (42, -32), (42, -4), (36, -4)); D.pin('inn', -28, -32)
    D.mos('MT', 'n', 14, -18, 'tail', 'ibias', 'gnd!', 8.0, 0.5); D.wire('tail', (18, -10), (18, -15)); D.gnd(18, -21)
    D.mos('MB0', 'n', -8, -18, 'ibias', 'ibias', 'gnd!', 2.0, 0.5, flip=True); D.gnd(-12, -21)
    D.wire('ibias', (-28, -12), (-12, -12)); D.pin('ibias', -28, -12); D.wire('ibias', (-12, -12), (-12, -15)); D.wire('ibias', (-12, -12), (-4, -12), (-4, -18)); D.wire('ibias', (-8, -18), (-4, -18)); D.wire('ibias', (-4, -18), (14, -18))
    D.wire('vdd', (-28, 24), (32, 24)); D.pin('vdd', -28, 24)
    # the output is steered to iout during the pulse and to the dummy node vmid otherwise
    D.wire('gmo', (32, 6), (54, 6))
    c, t, b = tg(D, 60, 14, ('MSVP', 'MSVN'), 'iout', 'gmo', 'pulb', 'pul', 2.0, 1.0)
    D.wire('gmo', (c, b), (c, 6), (54, 6)); D.wire('iout', (c, t), (c, 24), (98, 24)); D.pin('iout', 98, 24, 'R')
    c, t, b = tg(D, 60, -10, ('MSDP', 'MSDN'), 'gmo', 'vmid', 'pul', 'pulb', 2.0, 1.0)
    D.wire('gmo', (c, t), (c, 0), (54, 0), (54, 6)); D.wire('vmid', (c, b), (c, -24), (98, -24)); D.pin('vmid', 98, -24, 'R')
    D.wire('pulb', (60, 14), (50, 14), (50, -36), (-28, -36)); D.pin('pulb', -28, -36); D.wire('pulb', (84, -10), (92, -10), (92, -36), (50, -36))
    D.wire('pul', (84, 14), (88, 14), (88, -40)); D.wire('pul', (60, -10), (56, -10), (56, -40), (88, -40)); D.wire('pul', (-28, -40), (56, -40)); D.pin('pul', -28, -40)
    return D.check()


def ref_buf():
    D = Sheet('ref_buf', dict(vs=I, ck=O, vdd=B))
    D.wire('vs', (-24, 4), (-14, 4)); D.pin('vs', -24, 4); D.part('CC', 'cap', -14, 4, 'vs', 'a', 2e-12)
    D.wire('a', (-14, -2), (-14, -6), (0, -6), (0, 0)) if False else D.wire('a', (-14, -2), (-14, -4), (-6, -4), (-6, 0))
    D.wire('a', (-6, 0), (0, 0)); D.wire('a', (-6, 0), (-6, -9)) if False else None
    nets = ['a', 'b', 'c', 'd', 'ck']
    for i, (wp, wn) in enumerate(((4, 2), (4, 2), (8, 4), (16, 8))):
        x = 30 * i
        inverter(D, x, 0, ('I%d_MP' % (i + 1), 'I%d_MN' % (i + 1)), nets[i], nets[i + 1], 14, float(wp), float(wn))
        D.wire(nets[i + 1], (x + 4, 0), (x + (30 if i < 3 else 16), 0))
    D.pin('ck', 106, 0)
    D.wire('a', (-6, 0), (-6, 26), (12, 26)); D.part('RF', 'res', 12, 26, 'a', 'b', 1e5); D.wire('b', (12, 20), (12, 0))
    D.wire('vdd', (-24, 14), (94, 14)); D.pin('vdd', -24, 14)
    return D.check()


def pulse_c():
    return json.load(open(os.path.join(ROOT, 'results', 'diag_pd.json')))['pg']['delay_cap_fF'] * 1e-15


def pg():
    D = Sheet('pg', dict(ck=I, pul=O, pulb=O, vdd=B))
    V, c = 14, float('%.4g' % pulse_c())
    chain = [('ck', 'D1_m', 'd1'), ('d1', 'D2_m', 'd2'), ('d2', 'D3_m', 'd3'), ('d3', 'D4_m', 'd4')]
    for i, (a, m, y) in enumerate(chain):
        x = 60 * i
        for j, (s, t) in enumerate(((a, m), (m, y))):
            inverter(D, x + 30 * j, 0, ('D%d_I%d_MP' % (i + 1, j + 1), 'D%d_I%d_MN' % (i + 1, j + 1)), s, t, V, 0.6, 0.3)
            D.wire(t, (x + 30 * j + 4, 0), (x + 30 * j + 30, 0))
        D.part('D%d_C1' % (i + 1), 'cap', x + 20, -8, m, 'gnd!', c); D.wire(m, (x + 20, 0), (x + 20, -8)); D.gnd(x + 20, -14)
    e = 240
    # ck inverted directly, on a line below the delay chain
    inverter(D, 0, -36, ('I0_MP', 'I0_MN'), 'ck', 'ckn', -22, 0.6, 0.3)
    D.wire('ck', (-18, 0), (-6, 0)); D.pin('ck', -18, 0); D.wire('ck', (-6, 0), (0, 0)); D.wire('ck', (-6, 0), (-6, -36), (0, -36))
    # pulse = (not ck) and (delayed ck)
    x = e + 10
    D.mos('MPA', 'p', x, 6, 'nd', 'ckn', 'vdd', 1.0); D.mos('MPB', 'p', x + 18, 6, 'nd', 'd4', 'vdd', 1.0)
    D.mos('MNA', 'n', x, -8, 'nd', 'ckn', 'm', 1.0); D.mos('MNB', 'n', x, -16, 'm', 'd4', 'gnd!', 1.0); D.gnd(x + 4, -19)
    D.wire('vdd', (x + 4, 9), (x + 4, V)); D.wire('vdd', (x + 22, 9), (x + 22, V)); D.wire('m', (x + 4, -11), (x + 4, -13))
    D.wire('nd', (x + 4, 3), (x + 4, -2)); D.wire('nd', (x + 4, -2), (x + 4, -5)); D.wire('nd', (x + 4, -2), (x + 22, -2)); D.wire('nd', (x + 22, 3), (x + 22, -2)); D.wire('nd', (x + 22, -2), (x + 44, -2))
    D.wire('ckn', (4, -36), (x - 4, -36), (x - 4, -8)); D.wire('ckn', (x - 4, -8), (x, -8)); D.wire('ckn', (x - 4, -8), (x - 4, 6), (x, 6))
    D.wire('d4', (e - 6, 0), (e, 0)) if False else None
    D.wire('d4', (e, 0), (e, -16), (x, -16)); D.wire('d4', (e, 0), (e, 20), (x + 14, 20), (x + 14, 6), (x + 18, 6))
    inverter(D, x + 44, -2, ('I5_MP', 'I5_MN'), 'nd', 'pul', V, 0.6, 0.3); D.wire('pul', (x + 48, -2), (x + 74, -2))
    inverter(D, x + 74, -2, ('I6_MP', 'I6_MN'), 'pul', 'pulb', V, 0.6, 0.3); D.wire('pulb', (x + 78, -2), (x + 90, -2)); D.pin('pulb', x + 90, -2)
    D.wire('pul', (x + 62, -2), (x + 62, -20), (x + 90, -20)); D.pin('pul', x + 90, -20)
    D.wire('vdd', (-18, V), (x + 78, V)); D.pin('vdd', -18, V); D.wire('vdd', (-12, V), (-12, -22), (4, -22))
    return D.check()


SHEETS = [stage, sro_v, tspc2, div32, ring7, saff, loop_filter, s_idac, sspd_iq, vic, ref_buf, pg]


def text():
    import div, tdc, extra
    return (sro.sro_v() + div.div2() + 'subckt div32 (ck fdiv vdd)\nD0 (ck c2 vdd) tspc2\nD1 (c2 c4 vdd) tspc2\nD2 (c4 c8 vdd) tspc2\n'
            'D3 (c8 c16 vdd) tspc2\nD4 (c16 fdiv vdd) tspc2\nends div32\n' + tdc.cells() + extra.saff_cell() + extra.lf_cell().replace('r=2000', 'r=1900')
            + diag.ref_buf() + diag.sspd_iq() + diag.pg().replace('c=cpg', 'c=%.4g' % pulse_c()) + diag.vic() + diag.s_idac())


if __name__ == '__main__':
    import sys
    from draft import same
    import idac2, sheets_idac as si
    T = text() + idac2.core()
    for f in SHEETS + [si.idac_bias, si.idac_top, si.idac_bit]:
        if len(sys.argv) > 1 and f.__name__ not in sys.argv[1:]:
            continue
        try:
            D = f()
            n = same(D, T, D.name) if D.name != 'idac_bit' else 'bit'
            big = D.name in ('idac_top', 'sro_v', 'div32', 'ring7', 'pg')
            print('%-12s %s devices: matches the simulated circuit' % (D.name, n), D.preview(os.path.join(ROOT, 'raw_tmp', 'pv_%s.png' % D.name), 5 if big else 9))
        except AssertionError as e:
            print('FAIL', e)
