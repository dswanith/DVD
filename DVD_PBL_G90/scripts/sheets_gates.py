"""Transistor schematics (GPDK090) of the gates the controller drawing uses, each proved by simulating its function."""
import os, sys
import numpy as np
from draft import Sheet, um
from sheets_idac import inverter
from sheets_all import tg
from g90 import *

I, O, B = 'input', 'output', 'inputOutput'
WP, WN, V = 1.0, 0.5, 14


def rail(D, x0, x1, y=V):
    D.wire('vdd', (x0, y), (x1, y)); D.pin('vdd', x0, y)


def inv1():
    D = Sheet('g_inv', dict(a=I, y=O, vdd=B))
    inverter(D, 0, 0, ('MP', 'MN'), 'a', 'y', V, WP, WN)
    D.wire('a', (-10, 0), (0, 0)); D.pin('a', -10, 0); D.wire('y', (4, 0), (16, 0)); D.pin('y', 16, 0); rail(D, -10, 4)
    return D.check()


def nand_at(D, x, n, a, b, y, ya=0):
    """a on the line y = ya at the gate column; b enters below at y = ya - 14."""
    D.mos(n + 'PA', 'p', x, ya + 6, y, a, 'vdd', WP); D.mos(n + 'PB', 'p', x + 18, ya + 6, y, b, 'vdd', WP)
    D.mos(n + 'NA', 'n', x, ya - 6, y, a, n + 'm', 2 * WN); D.mos(n + 'NB', 'n', x, ya - 16, n + 'm', b, 'gnd!', 2 * WN); D.gnd(x + 4, ya - 19)
    for X in (x + 4, x + 22):
        D.wire('vdd', (X, ya + 9), (X, ya + V))
    D.wire(a, (x, ya + 6), (x, ya - 6)); D.wire(n + 'm', (x + 4, ya - 9), (x + 4, ya - 13))
    D.wire(y, (x + 4, ya + 3), (x + 4, ya)); D.wire(y, (x + 4, ya), (x + 4, ya - 3)); D.wire(y, (x + 4, ya), (x + 22, ya)); D.wire(y, (x + 22, ya + 3), (x + 22, ya))
    D.wire(b, (x - 5, ya - 16), (x, ya - 16)); D.wire(b, (x - 5, ya - 16), (x - 5, ya + V + 4), (x + 15, ya + V + 4), (x + 15, ya + 6), (x + 18, ya + 6))


def nand2():
    D = Sheet('g_nand2', dict(a=I, b=I, y=O, vdd=B))
    nand_at(D, 0, '', 'a', 'b', 'y')
    D.wire('a', (-14, 0), (0, 0)); D.pin('a', -14, 0); D.wire('b', (-14, -16), (-5, -16)); D.pin('b', -14, -16)
    D.wire('y', (22, 0), (34, 0)); D.pin('y', 34, 0); rail(D, -14, 22)
    return D.check()


def nor2():
    D = Sheet('g_nor2', dict(a=I, b=I, y=O, vdd=B))
    D.mos('PA', 'p', 0, 16, 'm', 'a', 'vdd', 2 * WP); D.mos('PB', 'p', 0, 6, 'y', 'b', 'm', 2 * WP)
    D.mos('NB', 'n', 0, -6, 'y', 'b', 'gnd!', WN); D.mos('NA', 'n', 18, -6, 'y', 'a', 'gnd!', WN); D.gnd(4, -9); D.gnd(22, -9)
    D.wire('vdd', (4, 19), (4, 24)); D.wire('m', (4, 13), (4, 9)); D.wire('y', (4, 3), (4, 0)); D.wire('y', (4, 0), (4, -3)); D.wire('y', (4, 0), (22, 0)); D.wire('y', (22, 0), (22, -3))
    D.wire('b', (0, 6), (0, -6)); D.wire('b', (-14, 0), (0, 0)); D.pin('b', -14, 0)
    D.wire('a', (-14, 16), (-5, 16)); D.wire('a', (-5, 16), (0, 16)); D.pin('a', -14, 16); D.wire('a', (-5, 16), (-5, -16), (15, -16), (15, -6), (18, -6))
    D.wire('y', (22, 0), (34, 0)); D.pin('y', 34, 0); rail(D, -14, 4, 24)
    return D.check()


def xor2():
    """y = b when a = 0, not b when a = 1."""
    D = Sheet('g_xor2', dict(a=I, b=I, y=O, vdd=B))
    inverter(D, 0, 0, ('P1', 'N1'), 'a', 'ab', V, WP, WN); inverter(D, 0, -40, ('P2', 'N2'), 'b', 'bb', V - 40, WP, WN)
    D.wire('a', (-14, 0), (-6, 0)); D.wire('a', (-6, 0), (0, 0)); D.pin('a', -14, 0); D.wire('b', (-14, -40), (-8, -40)); D.wire('b', (-8, -40), (0, -40)); D.pin('b', -14, -40)
    c, t, b = tg(D, 34, 0, ('P3', 'N3'), 'b', 'y', 'a', 'ab', WP, WN)
    c2, t2, b2 = tg(D, 34, -40, ('P4', 'N4'), 'bb', 'y', 'ab', 'a', WP, WN)
    D.wire('b', (-8, -40), (-8, 22), (c, 22), (c, t)); D.wire('bb', (4, -40), (20, -40), (20, -28), (c2, -28), (c2, t2))
    D.wire('a', (-6, 0), (-6, -19)); D.wire('a', (-6, -19), (28, -19)); D.wire('a', (28, -19), (28, 0), (34, 0)); D.wire('a', (-6, -19), (-6, -56), (66, -56), (66, -40), (58, -40))
    D.wire('ab', (4, 0), (16, 0)); D.wire('ab', (16, 0), (16, -24), (24, -24)); D.wire('ab', (24, -24), (24, -40), (34, -40)); D.wire('ab', (24, -24), (62, -24), (62, 0), (58, 0))
    D.wire('y', (c, b), (c, -12), (74, -12)); D.wire('y', (c2, b2), (c2, -50), (74, -50), (74, -12)); D.wire('y', (74, -12), (84, -12)); D.pin('y', 84, -12)
    D.wire('vdd', (-14, V), (4, V)); D.pin('vdd', -14, V); D.wire('vdd', (-11, V), (-11, V - 40), (4, V - 40))
    return D.check()


def mux2():
    D = Sheet('g_mux2', dict(d0=I, d1=I, s=I, y=O, vdd=B))
    inverter(D, 0, -20, ('P1', 'N1'), 's', 'sb', V - 20, WP, WN); D.wire('s', (-14, -20), (0, -20)); D.pin('s', -14, -20)
    c, t, b = tg(D, 34, 0, ('P2', 'N2'), 'd0', 'y', 's', 'sb', WP, WN); c2, t2, b2 = tg(D, 34, -40, ('P3', 'N3'), 'd1', 'y', 'sb', 's', WP, WN)
    D.wire('d0', (-14, 12), (c, 12), (c, t)); D.pin('d0', -14, 12); D.wire('d1', (-14, -48), (20, -48), (20, -28), (c2, -28), (c2, t2)); D.pin('d1', -14, -48)
    D.wire('s', (-6, -20), (-6, 0), (34, 0)); D.wire('s', (-10, -20), (-10, -56), (66, -56), (66, -40), (58, -40))
    D.wire('sb', (4, -20), (26, -20)); D.wire('sb', (26, -20), (26, -40), (34, -40)); D.wire('sb', (26, -20), (62, -20), (62, 0), (58, 0))
    D.wire('y', (c, b), (c, -12), (74, -12)); D.wire('y', (c2, b2), (c2, -50), (74, -50), (74, -12)); D.wire('y', (74, -12), (84, -12)); D.pin('y', 84, -12)
    D.wire('vdd', (-14, -6), (4, -6)); D.pin('vdd', -14, -6)
    return D.check()


def dffr():
    """Rising-edge flip-flop with asynchronous active-low reset: transmission-gate master and slave, each with a keeper."""
    D = Sheet('g_dffr', dict(d=I, ck=I, rn=I, q=O, vdd=B))
    line = {'cb': -90, 'c': -96}

    def gate(x, y, k, top, bot, gp, gn, skip=()):
        """Pass gate; its gate wires drop to the clock lines."""
        cx, a, b = tg(D, x, y, ('P' + k, 'N' + k), top, bot, gp, gn, WP, WN)
        for net, xg, xd in ((gp, x, x - 3), (gn, x + 24, x + 27)):
            if net in skip:
                D.wire(net, (xg, y), (xd, y))
            else:
                D.wire(net, (xg, y), (xd, y), (xd, line[net]))
        return cx
    # master: passes d while ck is low
    c = gate(6, 0, '3', 'd', 'm', 'c', 'cb')
    D.wire('d', (-26, 12), (c, 12), (c, 6)); D.pin('d', -26, 12)
    D.wire('m', (c, -6), (c, -12), (46, -12), (46, 0), (68, 0))
    nand_at(D, 68, 'G1', 'm', 'rn', 'x'); D.wire('x', (90, 0), (104, 0))
    inverter(D, 88, -46, ('P4', 'N4'), 'x', 'mk', -32, WP, WN)
    D.wire('x', (104, 0), (104, -64), (80, -64), (80, -46), (88, -46)); D.wire('mk', (92, -46), (98, -46), (98, -27), (52, -27), (52, -40))
    gate(40, -46, '5', 'mk', 'm', 'cb', 'c'); D.wire('m', (52, -52), (52, -68), (35, -68), (35, -12))
    # slave: passes x while ck is high
    c = gate(116, 0, '6', 'x', 's', 'cb', 'c'); D.wire('x', (104, 0), (104, 12), (c, 12), (c, 6))
    D.wire('s', (c, -6), (c, -12), (148, -12), (148, 0), (178, 0))
    inverter(D, 178, 0, ('P7', 'N7'), 's', 'q', V, WP, WN); D.wire('q', (182, 0), (242, 0)); D.pin('q', 242, 0)
    nand_at(D, 204, 'G2', 'q', 'rn', 'sk', -46); D.wire('q', (194, 0), (194, -46), (204, -46))
    gate(146, -46, '8', 's', 'sk', 'c', 'cb', skip=('c',)); D.wire('s', (158, -40), (158, 0)); D.wire('sk', (158, -52), (158, -80), (236, -80), (236, -46), (226, -46))
    # reset to both NAND gates
    D.wire('rn', (-26, -21), (63, -21)); D.pin('rn', -26, -21); D.wire('rn', (63, -21), (63, -16)); D.wire('rn', (63, -21), (110, -21), (110, -72), (199, -72), (199, -62))
    # clock and its complement
    inverter(D, 0, -118, ('P1', 'N1'), 'ck', 'cb', -104, WP, WN); inverter(D, 28, -118, ('P2', 'N2'), 'cb', 'c', -104, 2 * WP, 2 * WN)
    D.wire('ck', (-26, -118), (0, -118)); D.pin('ck', -26, -118); D.wire('cb', (4, -118), (28, -118)); D.wire('cb', (18, -118), (18, line['cb']))
    D.wire('c', (32, -118), (44, -118), (44, line['c'])); D.wire('cb', (18, -90), (173, -90)); D.wire('c', (3, -96), (143, -96))
    rail(D, -26, 182); D.wire('vdd', (-20, V), (-20, -32)); D.wire('vdd', (-20, -32), (226, -32)); D.wire('vdd', (-20, -32), (-20, -104), (32, -104))
    return D.check()


GATES = [inv1, nand2, nor2, xor2, mux2, dffr]


def spectre(D):
    t = 'subckt %s (%s)\n' % (D.name, ' '.join(D.pins))
    for d in D.dev:
        a, g, s = [('0' if x == 'gnd!' else x) for x in d['nets']]
        t += (n if d['kind'] == 'n' else p)(d['name'], a, g, s, '0' if d['kind'] == 'n' else 'vdd', d['w'], d['l'], d['m'])
    return t + 'ends %s\n' % D.name


FUNC = {'g_inv': ('a', lambda a: 1 - a), 'g_nand2': ('a b', lambda a, b: 1 - (a & b)), 'g_nor2': ('a b', lambda a, b: 1 - (a | b)),
        'g_xor2': ('a b', lambda a, b: a ^ b), 'g_mux2': ('d0 d1 s', lambda d0, d1, s: d1 if s else d0)}


def prove():
    """Drive every input combination (and a reset / clock sequence for the flip-flop) at three corners."""
    jobs = {}
    cells = ''.join(spectre(f()) for f in GATES)
    for c in ('TT', 'SS', 'FF'):
        v = CORNERS[c][2] * VDD
        t = header(c) + cells + 'VDD (vdd 0) vsource dc=vsup\n'
        for k, per in (('i0', 2), ('i1', 4), ('i2', 8)):
            t += 'V%s (%s 0) vsource type=pulse val0=0 val1=%g period=%gn width=%gn delay=%gn rise=50p fall=50p\n' % (k, k, v, per, per / 2 - .05, per / 2)
        for g, (ins, _) in FUNC.items():
            t += 'X_%s (%s o_%s vdd) %s\nC_%s (o_%s 0) capacitor c=5f\n' % (g, ' '.join('i%d' % i for i in range(len(ins.split()))), g, g, g, g)
        wave = lambda s: ' '.join('%gn %g' % q for i, b in enumerate(s) for q in ((i * 1.0 + .3 + .02 * (i > 0), v * int(b)), (i * 1.0 + 1.3, v * int(b))))
        t += 'Vd (d 0) vsource type=pwl wave=[0 0 %s]\nVr (rn 0) vsource type=pwl wave=[0 0 %s]\n' % (wave('1101001100101101'), wave('0011111110111111'))
        t += 'Vk (ck 0) vsource type=pulse val0=0 val1=%g period=1n width=0.45n delay=1n rise=50p fall=50p\n' % v
        t += 'X_ff (d ck rn q vdd) g_dffr\nC_ff (q 0) capacitor c=5f\nsave %s d rn ck q i0 i1 i2\ntr tran stop=16n maxstep=5p\n' % ' '.join('o_' + g for g in FUNC)
        jobs['gates_' + c] = t
    r, ok = run_many(jobs), True
    for c, pl in ((k[-2:], v[0]) for k, v in r.items()):
        half = CORNERS[c][2] * VDD / 2
        at = lambda s, x: int(np.interp(x, pl['time'], pl[s]) > half)
        for g, (ins, fn) in FUNC.items():
            m = len(ins.split())
            good = [at('o_' + g, x) == fn(*[at('i%d' % i, x) for i in range(m)]) for x in (np.arange(16) + 0.9) * 1e-9]
            ok &= all(good)
            print(c, g, '%d of 16 samples right' % sum(good))
        state, good = 0, []
        for x in np.arange(1.25, 15.9, 0.5) * 1e-9:
            edge = np.floor(x * 1e9) * 1e-9 + 0.025e-9            # last rising clock edge
            if at('rn', x) == 0:
                state = 0
            elif (x * 1e9) % 1 < 0.5:
                state = at('d', edge - 0.05e-9) if at('rn', edge) else 0
            good.append(at('q', x) == state)
        ok &= all(good)
        print(c, 'g_dffr %d of %d samples right' % (sum(good), len(good)))
    print('ALL GATES CORRECT' if ok else 'SOME GATE IS WRONG')


if __name__ == '__main__':
    for f in GATES:
        D = f()
        print(D.name, len(D.dev), D.preview(os.path.join(ROOT, 'raw_tmp', 'pv_%s.png' % D.name)))
    if 'sim' in sys.argv:
        prove()
