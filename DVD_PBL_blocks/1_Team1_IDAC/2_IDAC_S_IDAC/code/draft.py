"""Schematic drafting: every transistor and wire is placed by explicit coordinates (grid 0.0625, no router).
check() proves the wires join exactly the intended nets before anything goes to Virtuoso; preview() draws a quick
picture; skill() writes the Virtuoso cell. Transistors are the PDK's 3-terminal symbols, bulk set as a property."""
import re
from collections import defaultdict

G = 0.0625


def um(v):
    return ('%gu' % v) if v >= 1 else ('%gn' % round(v * 1000, 3))


class Sheet:
    def __init__(self, name, pins):
        self.name, self.pins = name, pins            # pins: {net: 'input'|'output'|'inputOutput'}
        self.dev, self.wires, self.ports, self.gnds, self.tags, self.notes = [], [], {}, [], [], []

    # ---- parts -------------------------------------------------------------------------------------------------
    def mos(self, name, kind, x, y, d, g, s, w, l=0.1, m=1, flip=False, bulk=None, hvt=False):
        """kind 'n' or 'p'; (x, y) is the gate. Drain/source sit 4 to the right (left if flipped), 3 up and down."""
        k = -4 if flip else 4
        hi, lo = (d, s) if kind == 'n' else (s, d)
        self.dev.append(dict(name=name, kind=kind, x=x, y=y, flip=flip, w=w, l=l, m=m, hvt=hvt,
                             bulk=bulk or ('gnd!' if kind == 'n' else 'vdd'), nets=(d, g, s),
                             pins=[((x, y), g), ((x + k, y + 3), hi), ((x + k, y - 3), lo)]))

    def part(self, name, kind, x, y, a, b, value):
        """res or cap, vertical: terminal a at (x, y), b six below."""
        self.dev.append(dict(name=name, kind=kind, x=x, y=y, value=value, nets=(a, b), pins=[((x, y), a), ((x, y - 6), b)]))

    def wire(self, net, *pts):
        for a, b in zip(pts, pts[1:]):
            assert a[0] == b[0] or a[1] == b[1], 'slanted wire %s %s %s' % (net, a, b)
            assert a != b, 'zero wire %s %s' % (net, a)
        self.wires.append((net, list(pts)))

    def gnd(self, x, y):
        self.gnds.append((x, y))

    def pin(self, net, x, y, side=None):
        self.ports[net] = (x, y, side or {'output': 'R'}.get(self.pins[net], 'L'))

    def tag(self, net, x, y):
        """Name printed on a wire (for reading; the net is still drawn as a wire)."""
        self.tags.append((net, x, y))

    def note(self, text, x, y, h=2):
        self.notes.append((text, x, y, h))

    # ---- proof -------------------------------------------------------------------------------------------------
    def check(self):
        seg = [(n, a, b) for n, p in self.wires for a, b in zip(p, p[1:])]
        pts = [(q, n, 'pin of ' + d['name']) for d in self.dev for q, n in d['pins']]
        pts += [((x, y), 'gnd!', 'ground') for x, y in self.gnds] + [((x, y), n, 'port') for n, (x, y, _) in self.ports.items()]
        on = lambda q, a, b: min(a[0], b[0]) <= q[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= q[1] <= max(a[1], b[1])
        err = []
        for q, n, what in pts:
            for sn, a, b in seg:
                if sn != n and on(q, a, b):
                    err.append('%s (%s) at %s touched by wire %s' % (what, n, q, sn))
        for i, (n1, a, b) in enumerate(seg):
            for n2, c, d in seg[i + 1:]:
                if n1 != n2:
                    same = (a[0] == b[0]) == (c[0] == d[0])
                    if any(on(q, c, d) for q in (a, b)) or any(on(q, a, b) for q in (c, d)) or (
                            same and (a[0] == c[0] if a[0] == b[0] else a[1] == c[1]) and
                            (max(min(a[1], b[1]), min(c[1], d[1])) < min(max(a[1], b[1]), max(c[1], d[1])) if a[0] == b[0]
                             else max(min(a[0], b[0]), min(c[0], d[0])) < min(max(a[0], b[0]), max(c[0], d[0])))):
                        err.append('wires %s %s-%s and %s %s-%s touch' % (n1, a, b, n2, c, d))
        # every net must be one connected drawing (ground symbols join by name)
        for net in {n for _, n, _ in pts}:
            nodes = [q for q, n, _ in pts if n == net]
            segs = [(a, b) for n, a, b in seg if n == net]
            parent = list(range(len(nodes) + len(segs)))

            def find(i):
                while parent[i] != i:
                    i = parent[i]
                return i
            for i, q in enumerate(nodes):
                for j, (a, b) in enumerate(segs):
                    if on(q, a, b):
                        parent[find(i)] = find(len(nodes) + j)
                for j in range(i):
                    if nodes[j] == q:
                        parent[find(i)] = find(j)
            for i, (a, b) in enumerate(segs):
                for j, (c, d) in enumerate(segs[:i]):
                    if any(on(q, c, d) for q in (a, b)) or any(on(q, a, b) for q in (c, d)):
                        parent[find(len(nodes) + i)] = find(len(nodes) + j)
            groups = {find(i) for i in range(len(parent))}
            if net == 'gnd!':
                g = {find(nodes.index(q)) for q in self.gnds}
                groups -= g
            elif len(groups) == 1:
                groups = set()
            if groups:
                err.append('net %s is drawn in %d separate pieces: %s' % (net, len(groups) + (net != 'gnd!') * 0, nodes[:6]))
        # Virtuoso does not join a four-way crossing: every junction must be a T
        for q in {q for _, p in self.wires for q in p}:
            for net in {n for n, a, b in seg if on(q, a, b)}:
                ways = set()
                for n, a, b in seg:
                    if n == net and on(q, a, b):
                        for e in (a, b):
                            if e != q:
                                ways.add(((e[0] > q[0]) - (e[0] < q[0]), (e[1] > q[1]) - (e[1] < q[1])))
                if len(ways) == 4:
                    err.append('four-way junction of %s at %s' % (net, q))
        if err:
            raise AssertionError('%s:\n  %s' % (self.name, '\n  '.join(err[:14])))
        return self

    def devices(self):
        """Canonical device list, to compare with the simulated netlist."""
        out = []
        for d in self.dev:
            if d['kind'] in 'np':
                a, g, s = d['nets']
                out.append(('%smos%s' % (d['kind'], '_hvt' if d['hvt'] else ''), tuple(sorted((a, s))), g, d['bulk'],
                            round(d['w'] * 1000), round(d['l'] * 1000), d['m']))
            else:
                out.append((d['kind'], tuple(sorted(d['nets'])), '', '', '%.4g' % d['value'], '', 1))
        return sorted(out, key=str)

    def dots(self):
        """T-junctions: a wire end or pin on another segment of the same net."""
        ends = defaultdict(int)
        for n, p in self.wires:
            ends[(p[0], n)] += 1
            ends[(p[-1], n)] += 1
            for q in p[1:-1]:
                ends[(q, n)] += 2
        for d in self.dev:
            for q, n in d['pins']:
                ends[(q, n)] += 1
        for n, p in self.wires:
            for a, b in zip(p, p[1:]):
                for (q, m) in list(ends):
                    if m == n and q not in (a, b) and min(a[0], b[0]) <= q[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= q[1] <= max(a[1], b[1]):
                        ends[(q, m)] += 2
        return [q for (q, n), c in ends.items() if c > 2]

    # ---- output ------------------------------------------------------------------------------------------------
    def preview(self, path, scale=9):
        from PIL import Image, ImageDraw, ImageFont
        xs = [q[0] for d in self.dev for q, _ in d['pins']] + [q[0] for _, p in self.wires for q in p] + [p[0] for p in self.ports.values()]
        ys = [q[1] for d in self.dev for q, _ in d['pins']] + [q[1] for _, p in self.wires for q in p]
        x0, y1 = min(xs) - 10, max(ys) + 6
        W, H = (max(xs) + 14 - x0) * scale, (y1 - min(ys) + 6) * scale
        im = Image.new('RGB', (int(W), int(H)), 'white')
        dr = ImageDraw.Draw(im)
        f = ImageFont.truetype('arial.ttf', int(scale * 0.95))
        P = lambda x, y: ((x - x0) * scale, (y1 - y) * scale)
        ln = lambda c, *p, w=2: dr.line([P(*q) for q in p], fill=c, width=w)
        for n, p in self.wires:
            ln('#1f5fbf', *p)
        for d in self.dev:
            x, y = d['x'], d['y']
            if d['kind'] in 'np':
                k = -1 if d['flip'] else 1
                ln('#0a7a2f', (x, y), (x + k * 1.6, y)); ln('#0a7a2f', (x + k * 1.6, y - 1.6), (x + k * 1.6, y + 1.6), w=3)
                ln('#0a7a2f', (x + k * 2.2, y - 2), (x + k * 2.2, y + 2), w=3)
                for q in (-1, 1):
                    ln('#0a7a2f', (x + k * 2.2, y + 1.5 * q), (x + k * 4, y + 1.5 * q), (x + k * 4, y + 3 * q))
                a = y + (1.5 if d['kind'] == 'p' else -1.5)
                cx, cy = P(x + k * 3.2, a); r = scale * 0.45
                dr.polygon([(cx - r, cy - r), (cx - r, cy + r), (cx + r, cy)] if (d['kind'] == 'n') == (k == 1) else [(cx + r, cy - r), (cx + r, cy + r), (cx - r, cy)], fill='#0a7a2f')
                txt = '%s\n%s/%s%s%s' % (d['name'], um(d['w']), um(d['l']), ' m=%d' % d['m'] if d['m'] > 1 else '', ' hvt' if d['hvt'] else '')
                if d['flip']:
                    wd = dr.multiline_textbbox((0, 0), txt, font=f)[2]
                    dr.multiline_text((P(x - 4.6, y + 1.2)[0] - wd, P(0, y + 1.2)[1]), txt, font=f, fill='#a03020', align='right')
                else:
                    dr.multiline_text(P(x + 4.6, y + 1.2), txt, font=f, fill='#a03020')
            else:
                if d['kind'] == 'res':
                    z = [(x, y), (x, y - 1.2)] + [(x + (0.8 if i % 2 else -0.8), y - 1.5 - 0.5 * i) for i in range(6)] + [(x, y - 4.6), (x, y - 6)]
                    ln('#0a7a2f', *z)
                else:
                    ln('#0a7a2f', (x, y), (x, y - 2.6)); ln('#0a7a2f', (x - 1.5, y - 2.6), (x + 1.5, y - 2.6), w=3)
                    ln('#0a7a2f', (x - 1.5, y - 3.4), (x + 1.5, y - 3.4), w=3); ln('#0a7a2f', (x, y - 3.4), (x, y - 6))
                dr.text(P(x + 1.8, y - 2.3), '%s %.3g' % (d['name'], d['value']), font=f, fill='#a03020')
        for x, y in self.gnds:
            ln('#0a7a2f', (x, y), (x, y - 1))
            for i in range(3):
                ln('#0a7a2f', (x - 1.2 + 0.4 * i, y - 1 - 0.45 * i), (x + 1.2 - 0.4 * i, y - 1 - 0.45 * i))
        for q in self.dots():
            cx, cy = P(*q); r = scale * 0.32
            dr.ellipse((cx - r, cy - r, cx + r, cy + r), fill='#1f5fbf')
        for n, (x, y, s) in self.ports.items():
            cx, cy = P(x, y)
            wd = dr.textlength(n, font=f)
            dr.rectangle((cx - 4, cy - 4, cx + 4, cy + 4), fill='#c00000')
            dr.text((cx - wd - 8 if s == 'L' else cx + 8, cy - scale * .6), n, font=f, fill='#c00000')
        for n, x, y in self.tags:
            dr.text(P(x, y + 1.1), n, font=f, fill='#1f5fbf')
        for t, x, y, h in self.notes:
            dr.text(P(x, y), t, font=ImageFont.truetype('arial.ttf', int(scale * h)), fill='#444444')
        im.save(path)
        return im.size

    def skill(self, lib='lib'):
        pt = lambda x, y: '%.5f:%.5f' % (x * G, y * G)
        s = ['cv = dbOpenCellViewByType(%s "%s" "schematic" "schematic" "w")' % (lib, self.name)]
        for d in self.dev:
            if d['kind'] in 'np':
                cell = '%smos1v%s_3' % (d['kind'], '_hvt' if d['hvt'] else '')
                s.append('i = schCreateInst(cv dbOpenCellViewByType("gpdk090" "%s" "symbol" "" "r") "%s" %s "%s")'
                         % (cell, d['name'], pt(d['x'], d['y']), 'MY' if d['flip'] else 'R0'))
                for k, v in (('w', um(d['w'])), ('fw', um(d['w'])), ('l', um(d['l'])), ('m', str(d['m'])),
                             ('bulkn' if d['kind'] == 'n' else 'bulkp', d['bulk'])):
                    s.append('setP(i "%s" "%s")' % (k, v))
            else:
                s.append('i = schCreateInst(cv dbOpenCellViewByType("analogLib" "%s" "symbol" "" "r") "%s" %s "R0")'
                         % (d['kind'], d['name'], pt(d['x'], d['y'])))
                s.append('setP(i "%s" "%g")' % ('r' if d['kind'] == 'res' else 'c', d['value']))
        for k, (x, y) in enumerate(self.gnds):
            s.append('schCreateInst(cv dbOpenCellViewByType("analogLib" "gnd" "symbol" "" "r") "G%d" %s "R0")' % (k, pt(x, y)))
        named = set(self.ports)
        tags = {}
        for n, x, y in self.tags:
            tags.setdefault(n, []).append((x, y))
        for n, p in self.wires:
            s.append('w = wire(cv list(%s))' % ' '.join(pt(*q) for q in p))
            if n not in named and n != 'gnd!' and n not in tags:
                tags[n] = []
                named.add(n)
                a, b = max(zip(p, p[1:]), key=lambda t: (t[0][1] == t[1][1], abs(t[0][0] - t[1][0]) + abs(t[0][1] - t[1][1])))
                at = (min(a[0], b[0]) + 1, a[1] + 0.4) if a[1] == b[1] else (a[0] + 0.4, (a[1] + b[1]) / 2)
                s.append('schCreateWireLabel(cv w %s "%s" "lowerLeft" "R0" "stick" 0.0625 nil)' % (pt(*at), n))
            for x, y in tags.get(n, []):
                if any(min(a[0], b[0]) <= x <= max(a[0], b[0]) and min(a[1], b[1]) <= y <= max(a[1], b[1]) for a, b in zip(p, p[1:])):
                    s.append('schCreateWireLabel(cv w %s "%s" "lowerLeft" "R0" "stick" 0.0625 nil)' % (pt(x + .3, y + .4), n))
                    named.add(n)
        for n, (x, y, side) in self.ports.items():
            sym = {'input': 'ipin', 'output': 'opin'}.get(self.pins[n], 'iopin')
            s.append('schCreatePin(cv dbOpenCellViewByType("basic" "%s" "symbol" "" "r") "%s" "%s" nil %s "R0")' % (sym, n, self.pins[n], pt(x, y)))
        for t, x, y, h in self.notes:
            s.append('schCreateNoteLabel(cv %s "%s" "lowerLeft" "R0" "stick" %g)' % (pt(x, y - h), t, h * G))
        s += ['r = schCheck(cv)', 'dbSave(cv)', 'printf("CELL %s check=%%L\\n" r)' % self.name, 'dbClose(cv)']
        return '\n'.join(s) + '\n'


def num(v):
    return float(v[:-1]) * {'f': 1e-15, 'p': 1e-12, 'n': 1e-9, 'u': 1e-6, 'k': 1e3}[v[-1]] if v[-1] in 'fpnuk' else float(v)


def expected(text, top, stop=()):
    """Flatten the simulated subcircuits to the same canonical device list."""
    subs, cur = {}, None
    for line in text.split('\n'):
        w = line.split()
        if not w:
            continue
        if w[0] == 'subckt':
            cur = w[1]
            subs[cur] = (re.search(r'\((.*)\)', line)[1].split(), [])
        elif w[0] == 'ends':
            cur = None
        elif cur:
            m = re.match(r'(\S+) \((.*?)\) (\S+)(.*)', line)
            subs[cur][1].append((m[1], m[2].split(), m[3], dict(kv.split('=') for kv in m[4].split())))
    out = []
    names = []

    def go(cell, prefix, conn, mult):
        for name, nodes, master, par in subs[cell][1]:
            net = ['gnd!' if x == '0' else conn.get(x, prefix + x) for x in nodes]
            mm = mult * int(float(par.get('m', 1)))
            if master in subs:
                go(master, prefix + name + '_', dict(zip(subs[master][0], net)), mm)
            elif 'mos1v' in master:
                u = lambda v: round(float(v.rstrip('u')) * 1000)
                k = 'nmos' if 'nmos' in master else 'pmos'
                out.append((k + ('_hvt' if 'hvt' in master else ''), tuple(sorted((net[0], net[2]))), net[1], net[3], u(par['w']), u(par['l']), mm))
            else:
                k = {'resistor': 'res', 'capacitor': 'cap', 'isource': 'idc'}[master]
                out.append((k, tuple(sorted(net[:2])), '', '', '%.4g' % num(par.get('r', par.get('c', par.get('dc', '0')))), '', 1))
            names.append(prefix + name)
    go(top, '', {}, 1)
    return sorted(out, key=str)


def same(sheet, text, top):
    a, b = sheet.devices(), expected(text, top)
    extra, missing = [x for x in a if a.count(x) > b.count(x)], [x for x in b if b.count(x) > a.count(x)]
    if extra or missing:
        raise AssertionError('%s differs from the simulated circuit\n drawn only: %s\n simulated only: %s' % (sheet.name, extra[:8], missing[:8]))
    return len(a)
