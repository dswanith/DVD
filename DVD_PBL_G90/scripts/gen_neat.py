"""Conventional schematics: supply rail on top, ground at the bottom, PMOS above NMOS, signal left to right,
drawn wires with junction rules (crossing wires never connect) and named nets.
check_sch.py netlists the result and compares it with the simulated circuit."""
import heapq, os, random, subprocess, sys
from g90 import *
from gen_sch import TEXT, LIB, PRIM, parse_cells, net, skill

U = 16                       # grid points per schematic unit (0.0625)
NL = chr(10)
OFF = {                      # pin offsets in grid points, from the library symbols
    'nmos1v': {'D': (4, 3), 'G': (0, 0), 'S': (4, -3), 'B': (4, 0)},
    'pmos1v': {'S': (4, 3), 'G': (0, 0), 'D': (4, -3), 'B': (4, 0)},
    'res': {'PLUS': (0, 0), 'MINUS': (0, -6)},
    'cap': {'PLUS': (0, 0), 'MINUS': (0, -6)},
    'idc': {'PLUS': (0, 0), 'MINUS': (0, -6)},
}
# sub-block symbols: pin positions (grid points) and side
SYM = {
    'inv': {'a': (0, 0, 'L'), 'y': (24, 0, 'R'), 'vdd': (12, 12, 'T'), 'vss': (12, -12, 'B')},
    'stage': {'inp': (0, 8, 'L'), 'inn': (0, -8, 'L'), 'outp': (32, 8, 'R'), 'outn': (32, -8, 'R'),
              'x': (12, 20, 'T'), 'vdd': (24, 20, 'T'), 'vss': (16, -20, 'B')},
    'tspc2': {'ck': (0, 0, 'L'), 'out': (28, 0, 'R'), 'vdd': (14, 14, 'T')},
    'unit_n': {'gn': (0, 8, 'L'), 'vbn': (0, -8, 'L'), 'iout': (12, 20, 'T'), },
    'unit_p': {'vbp': (0, 8, 'L'), 'gp': (0, -8, 'L'), 'iout': (12, -20, 'B'), 'vdd': (12, 20, 'T')},
    'drv_n': {'in': (0, 0, 'L'), 'out': (28, 0, 'R'), 'vcasn': (8, 16, 'T'), 'vdd': (20, 16, 'T')},
    'drv_p': {'in': (0, 0, 'L'), 'out': (28, 0, 'R'), 'vdd': (14, 16, 'T'), 'vcasp': (14, -16, 'B')},
}
SYM['tapinv'] = SYM['inv']
INPUTS = {'a', 'inp', 'inn', 'ck', 'gn', 'gp', 'in', 'vctrl', 'cb0', 'cb1', 'cb2', 'cb3', 'cb4', 'iref',
          'vbn', 'vbp', 'd', 'db', 'ckb', 'vp', 'vn', 'en', 'ibias', 'byp', 'bypb', 'pre', 'preb', 'vmid'} | {'up%d' % k for k in range(5)} | {'dn%d' % k for k in range(5)}
OUTPUTS = {'q', 'qb', 'y', 'outp', 'outn', 'out', 'ckp', 'ckn', 'p2', 'p4', 'fdiv', 'iout'} | {'t%d' % k for k in range(1, 8)}


def direction(cell, pin):
    if cell in ('unit_n', 'unit_p') and pin == 'iout':
        return 'inputOutput'
    return 'input' if pin in INPUTS else 'output' if pin in OUTPUTS else 'inputOutput'


def layouts():
    """cell -> ({instance: (column, row[, 'MY'])}, [rails above (top first)], [rails below])"""
    L = {}
    pair = lambda p, n, c, my=(): {p: (c, 1) + my, n: (c, -1) + my}
    L['inv'] = L['tapinv'] = (pair('MP', 'MN', 0), ['vdd'], ['vss'])
    st = {}
    st.update(pair('MPP', 'MNP', 0)); st.update(pair('MPLP', 'MNLP', 1.2))
    st.update(pair('MPLN', 'MNLN', 3, ('MY',))); st.update(pair('MPN', 'MNN', 4.2, ('MY',)))
    L['stage'] = (st, ['vdd', 'x'], ['vss'])
    L['tspc2'] = ({'P1': (0, 2), 'P2': (0, .8), 'N1': (0, -1.2), 'P3': (1.4, 1.4), 'N2': (1.4, -.2), 'N3': (1.4, -1.4),
                   'P4': (2.8, 1.4), 'N4': (2.8, -.2), 'N5': (2.8, -1.4), 'P5': (4.2, 1), 'N6': (4.2, -1)},
                  ['vdd'], ['gnd!'])
    L['unit_n'] = ({'MSW': (0, .8), 'MCS': (0, -.8)}, [], ['gnd!'])
    L['unit_p'] = ({'MCS': (0, .8), 'MSW': (0, -.8)}, ['vdd'], [])
    d = {}
    d.update(pair('P1', 'N1', 0)); d.update(pair('P2', 'N2', 1.8))
    L['drv_n'] = (d, ['vdd', 'vcasn'], ['gnd!'])
    d = {}
    d.update(pair('P1', 'N1', 0)); d.update(pair('P0', 'N0', 1.5)); d.update(pair('P2', 'N2', 3.2))
    L['drv_p'] = (d, ['vdd'], ['vcasp', 'gnd!'])
    L['div32'] = ({'D%d' % k: (2 * k, 0) for k in range(5)}, ['vdd'], [])
    r = {}
    for i in range(1, 8):
        c = (i - 1) * 3.6
        r.update(pair('MP%d' % i, 'MN%d' % i, c)); r.update(pair('RP%d' % i, 'RN%d' % i, c + 1.1))
        r.update(pair('BP%d' % i, 'BN%d' % i, c + 2.2))
    r['CX'] = (25.4, .8)
    L['ring7'] = (r, ['vdd', 'xt'], ['gnd!'])
    s = {'MBIAS0': (0, 4), 'MPB': (1.2, 4), 'MPF0': (11, 4), 'MPF': (12.2, 4), 'MNF': (11, 2), 'RDEG': (11.2, 1),
         'CX': (13.4, 2.4)}
    for k in range(5):
        s['MPC%d' % k] = (2.6 + 1.6 * k, 4); s['MSC%d' % k] = (2.6 + 1.6 * k, 2.6)
    for k in range(4):
        s['S%d' % (k + 1)] = (1 + 3.2 * k, -.8)
    for k in range(8):
        s['TB%d' % k] = (.6 + 1.6 * k, -3.4)
    for side, row in (('p', -5.6), ('n', -7.6)):
        s['CC' + side] = (1, row + .2); s['RF' + side] = (3.4, row + 1)
        for j, nm in enumerate(('B1', 'B2', 'B3')):
            s[nm + side] = (3 + 2 * j, row)
    L['sro_v'] = (s, ['vdd'], ['gnd!'])
    b = {'IB1': (0, 3), 'BNS': (0, .4), 'BNC': (0, -1), 'IB2': (1.3, 3), 'R1': (1.3, 1.6), 'BND': (1.3, -.2),
         'BNM': (2.6, -.2), 'BNM2': (2.6, -1.6), 'BPC': (2.6, 3), 'BPS': (2.6, 1.6), 'BPD': (4, 3), 'R2': (4, 1.8),
         'IB3': (4, -.4), 'C1': (5.2, -.8), 'C2': (5.2, 3)}
    for k in range(5):
        c = 7 + 3.8 * k
        b['DP%d' % k] = (c, 2.8); b['UP%d' % k] = (c + 1.8, 1.4)
        b['DN%d' % k] = (c, -2.8); b['UN%d' % k] = (c + 1.8, -1.4)
    L['idac_core'] = (b, ['vdd'], ['gnd!'])
    s = {'M1': (2, -2.6), 'M2': (1, -1.4), 'M3': (3, -1.4, 'MY'), 'M4': (1, -.2), 'M5': (3, -.2, 'MY'), 'M6': (1, 1.4),
         'M7': (3, 1.4, 'MY'), 'MR0': (-.4, 1.4), 'MR1': (4.6, 1.4), 'MR2': (-.4, .2), 'MR3': (4.6, .2)}
    for k, g in enumerate(('G1', 'G2')):
        c = 6.4 + 3.4 * k
        s[g + 'PA'] = (c, 1.2); s[g + 'PB'] = (c + 1.4, 1.2); s[g + 'NA'] = (c + .6, -.2); s[g + 'NB'] = (c + .6, -1.4)
    L['saff'] = (s, ['vdd'], ['gnd!'])
    L['loop_filter'] = ({'C2': (0, -1), 'R1': (1.6, .4), 'C1': (1.6, -1.2), 'MBP': (3.4, 1.4), 'MBN': (3.4, -.2),
                         'MPP': (5.4, 1.4), 'MPN': (5.4, -.2)}, ['vdd'], ['gnd!'])
    L['sspd'] = ({'SPp': (0, 1.8), 'SNp': (0, .4), 'SPn': (0, -1), 'SNn': (0, -2.4), 'CSp': (1.6, .4), 'CSn': (1.6, -2.4),
                  'MB0': (3.4, -2.6), 'MEN': (5, -1.4), 'MT': (5, -2.8), 'MIP': (4.2, 0), 'MIN': (6.2, 0),
                  'ML1': (4.2, 1.8, 'MY'), 'ML2': (6.2, 1.8)}, ['vdd'], ['gnd!'])
    return L


def geometry(c, cells, place):
    insts, pins, body = [], [], []
    for i in c['inst']:
        p = place[i['name']]
        x, y = int(round(p[0] * 24)), int(round(p[1] * 20))
        my = 'MY' in p[2:]
        if i['master'].startswith('gpdk090_') or i['master'] in PRIM:
            kind = i['master'][8:] if i['master'].startswith('gpdk090_') else PRIM[i['master']][0]
            terms = ['D', 'G', 'S', 'B'] if i['master'].startswith('gpdk090_') else PRIM[i['master']][2]
            for t, node in zip(terms, i['nodes']):
                dx, dy = OFF[kind][t]
                pins.append((x + (-dx if my else dx), y + dy, net(node)))
            if kind in ('nmos1v', 'pmos1v'):
                body.append((x - 4 if my else x + 1, y - 2, x - 1 if my else x + 3, y + 2))
            else:
                body.append((x - 2, y - 5, x + 2, y - 1))
        else:
            sub = [z for z in cells if z['name'] == i['master']][0]
            sym = SYM[i['master']]
            for t, node in zip(sub['pins'], i['nodes']):
                pins.append((x + sym[t][0], y + sym[t][1], net(node)))
            xs = [v[0] for v in sym.values()]; ys = [v[1] for v in sym.values()]
            body.append((x + min(xs) + 3, y + min(ys) + 3, x + max(xs) - 3, y + max(ys) - 3))
        insts.append((i, x, y, my))
    return insts, pins, body


class Router:
    def __init__(self, pins, body, box):
        self.pin = {(x, y): n for x, y, n in pins}
        self.block = {(x, y) for a, b, c, d in body for x in range(a, c + 1) for y in range(b, d + 1)} - set(self.pin)
        self.h, self.v, self.box = {}, {}, box
        self.tree = {}

    def occupy(self, path, name):
        for k in range(len(path) - 1):
            (x0, y0), (x1, y1) = path[k], path[k + 1]
            occ = self.h if y0 == y1 else self.v
            for q in (path[k], path[k + 1]):
                occ[q] = name
            self.tree.setdefault(name, set()).update(path[k:k + 2])
        # corners and ends take both directions, so nothing may pass through them
        for k, q in enumerate(path):
            end = k in (0, len(path) - 1)
            turn = not end and (path[k - 1][0] == q[0]) != (path[k + 1][0] == q[0])
            if end or turn:
                self.h[q] = self.v[q] = name

    def clean(self, q, name):
        return self.h.get(q, name) == name and self.v.get(q, name) == name

    def connect(self, start, name):
        goal = self.tree[name]
        if start in goal:
            return [start]
        gx = sum(q[0] for q in goal) / len(goal)
        x0, y0, x1, y1 = self.box
        near = lambda q: 0
        best = {(start, None): 0}
        heap = [(0, 0, start, None, [start])]
        while heap:
            _, cost, q, d, path = heapq.heappop(heap)
            if cost > best.get((q, d), 1e18):
                continue
            if q in goal and q != start and self.clean(q, name):
                return path
            for nd in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if d and (nd[0], nd[1]) == (-d[0], -d[1]):
                    continue
                turn = d is not None and nd != d
                if turn and not self.clean(q, name):
                    continue
                r = (q[0] + nd[0], q[1] + nd[1])
                if not (x0 <= r[0] <= x1 and y0 <= r[1] <= y1) or r in self.block or self.pin.get(r, name) != name:
                    continue
                occ = self.h if nd[1] == 0 else self.v
                if occ.get(r, name) != name:
                    continue
                crossing = not self.clean(r, name)
                nc = cost + 1 + (6 if turn else 0) + (3 if crossing else 0)
                # keep parallel wires of different nets apart
                for off in ((nd[1], nd[0]), (-nd[1], -nd[0])):
                    if occ.get((r[0] + off[0], r[1] + off[1]), name) != name:
                        nc += 2
                if nc < best.get((r, nd), 1e18):
                    best[(r, nd)] = nc
                    h = min(abs(r[0] - g[0]) + abs(r[1] - g[1]) for g in goal) if len(goal) < 60 else 0
                    heapq.heappush(heap, (nc + h, nc, r, nd, path + [r]))
        return None


def corners(path):
    out = [path[0]]
    for k in range(1, len(path) - 1):
        a, b, c = path[k - 1], path[k], path[k + 1]
        if (a[0] == b[0]) != (b[0] == c[0]):
            out.append(b)
    return out + [path[-1]]


def route(c, cells, place, above, below, tries=12):
    insts, pins, body = geometry(c, cells, place)
    xs = [p[0] for p in pins]; ys = [p[1] for p in pins]
    left, right = min(xs) - 24, max(xs) + 24
    top, bot = max(ys) + 8, min(ys) - 8
    rails = {}
    for k, n in enumerate(reversed(above)):
        rails[n] = top + 8 * k
    for k, n in enumerate(below):
        rails[n] = bot - 8 * k
    box = (left - 8, min(ys + list(rails.values())) - 16, right + 8, max(ys + list(rails.values())) + 16)
    nets = []
    for x, y, n in pins:
        if n not in nets:
            nets.append(n)
    span = lambda n: sum(max(v) - min(v) for v in zip(*[(p[0], p[1]) for p in pins if p[2] == n]))
    order = [n for n in nets if n in rails] + sorted([n for n in nets if n not in rails], key=span)
    for attempt in range(tries):
        R = Router(pins, body, box)
        ports, wires, fail = {}, {}, None
        for n, y in rails.items():
            path = [(x, y) for x in range(left, right + 1)]
            R.occupy(path, n)
            wires[n] = [[path[0], path[-1]]]
            if n in c['pins']:
                ports[n] = path[0]
        for n in c['pins']:
            if n not in ports and n in nets:
                mine = [p for p in pins if p[2] == n]
                x = right if direction(c['name'], n) == 'output' else left
                y = mine[-1 if x == right else 0][1]
                while (x, y) in R.h or (x, y) in R.v or any(q[0] == x and abs(q[1] - y) < 6 for q in ports.values()):
                    y += 2
                ports[n] = (x, y)
                R.pin[(x, y)] = n
                # keep other wires off the pin's own graphic
                dd = direction(c['name'], n)
                xa, xb = {'input': (-6, -1), 'output': (1, 6)}.get(dd, (-3, -1))
                R.block |= {(x + i, y + j) for i in range(xa, xb + 1) for j in (-1, 0, 1)} - {(x, y)}
        for n in order:
            todo = [(p[0], p[1]) for p in pins if p[2] == n]
            if len(todo) == 1 and n not in ports and n not in rails:
                # dummy-load output: a short labelled stub keeps its net name
                x, y = todo[0]
                path = [(x + k, y) for k in range(5)]
                wires[n] = [[path[0], path[-1]]]
                R.occupy(path, n)
                continue
            if n not in R.tree:
                first = ports.get(n, todo[0])
                R.tree[n] = {first}
                R.h[first] = R.v[first] = n
            todo.sort(key=lambda q: min(abs(q[0] - g[0]) + abs(q[1] - g[1]) for g in R.tree[n]))
            for q in todo:
                path = R.connect(q, n)
                if path is None:
                    fail = n
                    break
                if len(path) > 1:
                    wires.setdefault(n, []).append(corners(path))
                    R.occupy(path, n)
            if fail:
                break
        if not fail:
            return insts, wires, ports
        print('  %s: retry, net %s blocked' % (c['name'], fail), flush=True)
        order.remove(fail)
        order.insert(len([n for n in order if n in rails]) if attempt < 6 else 0, fail)
    raise RuntimeError('could not route ' + c['name'])


pt = lambda q: 'list(%g %g)' % (q[0] / U, q[1] / U)


def cell_skill(c, cells, place, above, below):
    insts, wires, ports = route(c, cells, place, above, below)
    s = ['cv = dbOpenCellViewByType(lib "%s" "schematic" "schematic" "w")' % c['name']]
    for i, x, y, my in insts:
        par, m, name = i['par'], int(float(i['par'].get('m', 1))), i['name']
        if i['master'].startswith('gpdk090_'):
            lib, cell = '"gpdk090"', i['master'][8:]
        elif i['master'] in PRIM:
            lib, cell = '"analogLib"', PRIM[i['master']][0]
        else:
            lib, cell = 'lib', i['master']
            name = '%s<%d:0>' % (name, m - 1) if m > 1 else name
        s.append('i = schCreateInst(cv dbOpenCellViewByType(%s "%s" "symbol" "" "r") "%s" %s "%s")'
                 % (lib, cell, name, pt((x, y)), 'MY' if my else 'R0'))
        if i['master'].startswith('gpdk090_'):
            s += ['setP(i "%s" "%s")' % kv for kv in (('w', par['w']), ('fw', par['w']), ('l', par['l']), ('m', str(m)))]
        elif i['master'] in PRIM:
            prm = PRIM[i['master']][1]
            s.append('setP(i "%s" "%s")' % (prm, par['dc'] if prm == 'idc' else par[prm]))
    for n, paths in wires.items():
        longest, wl = None, -1
        for k, path in enumerate(paths):
            s.append('w%d = wire(cv list(%s))' % (k, ' '.join(pt(q) for q in path)))
            for a, b in zip(path, path[1:]):
                length = abs(a[0] - b[0]) * 2 if a[1] == b[1] else abs(a[1] - b[1])
                if length > wl:
                    longest, wl = (k, a, b), length
        k, a, b = longest
        where = (a[0] + (6 if a[1] == b[1] else 0), a[1] + 1) if a[1] == b[1] else (a[0] + 1, (a[1] + b[1]) // 2)
        if n not in c['pins']:
            s.append('schCreateWireLabel(cv w%d %s "%s" "lowerLeft" "R0" "stick" 0.0625 nil)' % (k, pt(where), n))
    for n, q in ports.items():
        d = direction(c['name'], n)
        sym = {'input': 'ipin', 'output': 'opin'}.get(d, 'iopin')
        s.append('schCreatePin(cv dbOpenCellViewByType("basic" "%s" "symbol" "" "r") "%s" "%s" nil %s "R0")' % (sym, n, d, pt(q)))
    s += ['r = schCheck(cv)', 'dbSave(cv)',
          'printf("CELL %s check=%%L%sn" r)' % (c['name'], chr(92)), 'dbClose(cv)', symbol_skill(c)]
    return NL.join(s) + NL


def symbol_skill(c):
    """Symbol with inputs left, outputs right, supplies top/bottom; triangle for inverters."""
    name, pins = c['name'], c['pins']
    sym = SYM.get(name)
    if not sym:
        left = [p for p in pins if direction(name, p) != 'output']
        right = [p for p in pins if direction(name, p) == 'output']
        sym = {p: (0, -8 * k, 'L') for k, p in enumerate(left)}
        sym.update({p: (40, -8 * k, 'R') for k, p in enumerate(right)})
    xs = [v[0] for v in sym.values()]; ys = [v[1] for v in sym.values()]
    a, b, e, f = min(xs) + 4, min(ys) + (4 if any(v[2] == 'B' for v in sym.values()) else -6), max(xs) - 4, \
        max(ys) + (-4 if any(v[2] == 'T' for v in sym.values()) else 6)
    s = ['cv = dbOpenCellViewByType(lib "%s" "symbol" "schematicSymbol" "w")' % name]
    line = lambda p, q: 'dbCreateLine(cv list("device" "drawing") list(%s %s))' % (pt(p), pt(q))
    if name in ('inv', 'tapinv'):
        s += [line((4, 8), (4, -8)), line((4, 8), (18, 0)), line((4, -8), (18, 0)),
              'dbCreateEllipse(cv list("device" "drawing") list(%s %s))' % (pt((18, -1)), pt((20, 1))),
              line((20, 0), (24, 0)), line((0, 0), (4, 0)), line((12, 12), (12, 4)), line((12, -12), (12, -4))]
    else:
        s.append('dbCreateRect(cv list("device" "drawing") list(%s %s))' % (pt((a, b)), pt((e, f))))
        s.append('dbCreateLabel(cv list("device" "label") %s "%s" "centerCenter" "R0" "stick" 0.125)' % (pt(((a + e) // 2, (b + f) // 2)), name))
    for p in pins:
        x, y, side = sym[p]
        edge = {'L': (a, y), 'R': (e, y), 'T': (x, f), 'B': (x, b)}[side]
        if name not in ('inv', 'tapinv'):
            s.append(line((x, y), edge))
            at = {'L': (a + 1, y), 'R': (e - 1, y), 'T': (x, f - 2), 'B': (x, b + 2)}[side]
            just = {'L': 'centerLeft', 'R': 'centerRight', 'T': 'centerCenter', 'B': 'centerCenter'}[side]
            s.append('dbCreateLabel(cv list("pin" "label") %s "%s" "%s" "R0" "stick" 0.0625)' % (pt(at), p, just))
        s.append('addPin(cv "%s" "%s" %s)' % (p, direction(name, p), pt((x, y))))
    s.append('dbCreateRect(cv list("instance" "drawing") list(%s %s))' % (pt((min(xs), min(ys))), pt((max(xs), max(ys)))))
    s += ['dbSave(cv)', 'dbClose(cv)']
    return NL.join(s)


PROC = '''procedure(wire(cv pts) car(schCreateWire(cv "draw" "full" pts 0.0625 0.0625 0.0)))
procedure(addPin(cv name dir p) let((net fig)
  net = dbCreateNet(cv name) dbCreateTerm(net name dir)
  fig = dbCreateRect(cv list("pin" "drawing") list(list(xCoord(p)-0.025 yCoord(p)-0.025) list(xCoord(p)+0.025 yCoord(p)+0.025)))
  dbCreatePin(net fig)))
'''

if __name__ == '__main__':
    cells = parse_cells(TEXT)
    L = layouts()
    order = ['inv', 'tapinv', 'stage', 'tspc2', 'unit_n', 'unit_p', 'drv_n', 'drv_p', 'div32', 'sro_v', 'idac_core', 'ring7', 'saff', 'loop_filter', 'sspd']
    byname = {c['name']: c for c in cells}
    text = skill([]).replace('exit()' + NL, '') + PROC
    for n in order:
        text += cell_skill(byname[n], cells, *L[n])
        print('routed', n, flush=True)
    il = os.path.join(ROOT, 'scripts', 'build_neat.il')
    open(il, 'w', newline=NL).write(text + 'exit()' + NL)
    subprocess.run(['scp', '-O', '-q'] + OPT + [il, VM + ':dvd_pbl_g90/build_sch.il'], check=True)
    r = ssh('source ~/.bashrc >/dev/null 2>&1; cd cds_work; '
            'virtuoso -nograph -replay ~/dvd_pbl_g90/build_sch.il -log ~/dvd_pbl_g90/build.log >/dev/null 2>&1; '
            'grep -E "^.o CELL|Error" ~/dvd_pbl_g90/build.log')
    print(r.stdout[-5000:])
