#!/usr/bin/env python3
"""Routed DEF + sky130 standard-cell GDS -> final GDS (run in WSL). Replaces the ORFS merge step,
which segfaults the old KLayout installed there. Standard library only."""
import os, re, struct, sys

PLAT = '/opt/eda/ORFS/flow/platforms/sky130hd'
HERE = os.path.dirname(os.path.abspath(__file__))
LAYER = {'li1': 67, 'mcon': 67, 'met1': 68, 'via': 68, 'met2': 69, 'via2': 69, 'met3': 70,
         'via3': 70, 'met4': 71, 'via4': 71, 'met5': 72}
CUTS = ('mcon', 'via', 'via2', 'via3', 'via4')


def ld(name):
    return LAYER[name], 44 if name in CUTS else 20


def rec(rt, dt, data=b''):
    return struct.pack('>HBB', len(data) + 4, rt, dt) + data


def text(s):
    b = s.encode()
    return b + b'\0' * (len(b) % 2)


def real8(v):
    if v == 0:
        return b'\0' * 8
    sign, v, e = (0x80 if v < 0 else 0), abs(v), 64
    while v >= 1:
        v, e = v / 16.0, e + 1
    while v < 1 / 16.0:
        v, e = v * 16.0, e - 1
    return bytes([sign | e]) + int(v * 2 ** 56).to_bytes(7, 'big')


def box(name, x1, y1, x2, y2):
    l, d = ld(name)
    pts = [x1, y1, x2, y1, x2, y2, x1, y2, x1, y1]
    return (rec(0x08, 0) + rec(0x0D, 2, struct.pack('>h', l)) + rec(0x0E, 2, struct.pack('>h', d)) +
            rec(0x10, 3, struct.pack('>10i', *pts)) + rec(0x11, 0))


def label(name, s, x, y):
    return (rec(0x0C, 0) + rec(0x0D, 2, struct.pack('>h', LAYER[name])) + rec(0x16, 2, struct.pack('>h', 5)) +
            rec(0x10, 3, struct.pack('>2i', x, y)) + rec(0x19, 6, text(s)) + rec(0x11, 0))


def sref(cell, x, y, mirror=False, angle=0):
    out = rec(0x0A, 0) + rec(0x12, 6, text(cell))
    if mirror or angle:
        out += rec(0x1A, 1, struct.pack('>H', 0x8000 if mirror else 0)) + rec(0x1C, 5, real8(angle))
    return out + rec(0x10, 3, struct.pack('>2i', x, y)) + rec(0x11, 0)


def read_cells(path):
    data, i, cells, units, start, name = open(path, 'rb').read(), 0, {}, None, None, None
    while i < len(data):
        n, rt, _ = struct.unpack('>HBB', data[i:i + 4])
        if n < 4:
            break
        body = data[i + 4:i + n]
        if rt == 0x03:
            units = data[i:i + n]
        elif rt == 0x05:
            start = i
        elif rt == 0x06:
            name = body.rstrip(b'\0').decode()
        elif rt == 0x07:
            cells[name] = data[start:i + n]
        i += n
    return units, cells


def refs(struct_bytes):
    i, out = 0, []
    while i < len(struct_bytes):
        n, rt, _ = struct.unpack('>HBB', struct_bytes[i:i + 4])
        if rt == 0x12:
            out.append(struct_bytes[i + 4:i + n].rstrip(b'\0').decode())
        i += n
    return out


def read_lef():
    sizes, widths, vias = {}, {}, {}
    t = open(PLAT + '/lef/sky130_fd_sc_hd.tlef').read()
    for m in re.finditer(r'^LAYER (\S+)(.*?)^END \1', t, re.M | re.S):
        w = re.search(r'^\s*WIDTH ([\d.]+)', m[2], re.M)
        if w:
            widths[m[1]] = round(float(w[1]) * 1000)
    for m in re.finditer(r'^VIA (\S+)[^\n]*\n(.*?)^END \1', t, re.M | re.S):
        shapes, layer = [], None
        for line in m[2].split('\n'):
            p = line.split()
            if p[:1] == ['LAYER']:
                layer = p[1]
            elif p[:1] == ['RECT']:
                shapes.append((layer, [round(float(v) * 1000) for v in p[1:5]]))
        vias[m[1]] = shapes
    for m in re.finditer(r'^MACRO (\S+)[ \t]*$(.*?)^END \1[ \t]*$',open(PLAT + '/lef/sky130_fd_sc_hd_merged.lef').read(), re.M | re.S):
        s = re.search(r'SIZE\s+([\d.]+)\s+BY\s+([\d.]+)', m[2])
        sizes[m[1]] = (round(float(s[1]) * 1000), round(float(s[2]) * 1000))
    return sizes, widths, vias


def section(t, name):
    m = re.search(r'^%s \d+ ;(.*?)^END %s' % (name, name), t, re.M | re.S)
    return [s.strip() for s in re.split(r'^\s*- ', m[1], flags=re.M)[1:]] if m else []


def def_vias(t):
    vias = {}
    for s in section(t, 'VIAS'):
        name = s.split()[0]
        shapes = [(m[1], [int(v) for v in m.groups()[1:]]) for m in
                  re.finditer(r'\+ RECT (\S+) \( (-?\d+) (-?\d+) \) \( (-?\d+) (-?\d+) \)', s)]
        if 'VIARULE' in s:
            def nums(key, default=None):
                m = re.search(r'\+ %s((?: -?\d+)+)' % key, s)
                return [int(v) for v in m[1].split()] if m else default
            bot, cut, top = re.search(r'\+ LAYERS (\S+) (\S+) (\S+)', s).groups()
            (cw, ch), (sx, sy), enc = nums('CUTSIZE'), nums('CUTSPACING'), nums('ENCLOSURE')
            rows, cols = nums('ROWCOL', [1, 1])
            ox, oy = nums('ORIGIN', [0, 0])
            off = nums('OFFSET', [0, 0, 0, 0])
            w, h = cols * cw + (cols - 1) * sx, rows * ch + (rows - 1) * sy
            x0, y0 = ox - w // 2, oy - h // 2
            for r in range(rows):
                for c in range(cols):
                    x, y = x0 + c * (cw + sx), y0 + r * (ch + sy)
                    shapes.append((cut, [x, y, x + cw, y + ch]))
            for layer, ex, ey, dx, dy in ((bot, enc[0], enc[1], off[0], off[1]), (top, enc[2], enc[3], off[2], off[3])):
                shapes.append((layer, [x0 - ex + dx, y0 - ey + dy, x0 + w + ex + dx, y0 + h + ey + dy]))
        vias[name] = shapes
    return vias


def wires(stmt, special, widths, vias):
    """Yield boxes for the routed wiring of one net statement."""
    m = re.search(r'\+ (?:ROUTED|FIXED|COVER) (.*)', stmt, re.S)
    if not m:
        return
    for path in re.split(r'\bNEW\b|\+ (?:ROUTED|FIXED)', m[1]):
        tok = re.findall(r'\(|\)|[^\s()]+', path)
        if not tok:
            continue
        layer, i = tok[0], 1
        if special:
            width, i = int(tok[1]), 2
        else:
            width = widths[layer]
        last = None
        while i < len(tok):
            t = tok[i]
            if t == '(':
                j = tok.index(')', i)
                p = tok[i + 1:j]
                x = last[0] if p[0] == '*' else int(p[0])
                y = last[1] if p[1] == '*' else int(p[1])
                ext = int(p[2]) if len(p) > 2 else (0 if special else width // 2)
                if last:
                    h = width // 2
                    if y == last[1]:
                        (a, ea), (b, eb) = sorted([(last[0], last[2]), (x, ext)])
                        yield box(layer, a - ea, y - h, b + eb, y + h)
                    else:
                        (a, ea), (b, eb) = sorted([(last[1], last[2]), (y, ext)])
                        yield box(layer, x - h, a - ea, x + h, b + eb)
                last = (x, y, ext)
                i = j + 1
            elif t == 'RECT':
                a, b, c, d = [int(v) for v in tok[i + 2:i + 6]]
                yield box(layer, last[0] + a, last[1] + b, last[0] + c, last[1] + d)
                i += 7
            elif t in vias:
                for vl, (a, b, c, d) in vias[t]:
                    yield box(vl, last[0] + a, last[1] + b, last[0] + c, last[1] + d)
                i += 1
            elif t == '+':
                i += 3 if tok[i + 1] == 'SHAPE' else len(tok)
            elif t in ('TAPERRULE', 'STYLE'):
                i += 2
            elif t in ('TAPER', ';'):
                i += 1
            else:
                raise ValueError('unknown DEF token %r' % t)


def convert(design):
    out_dir = os.path.join(HERE, 'results', design)
    t = open(os.path.join(out_dir, '6_final.def')).read()
    sizes, widths, vias = read_lef()
    vias.update(def_vias(t))
    units, cells = read_cells(PLAT + '/gds/sky130_fd_sc_hd.gds')

    body, used, ninst, nshape = [], set(), 0, 0
    for s in section(t, 'COMPONENTS'):
        _, cell = s.split()[:2]
        x, y, o = re.search(r'\+ (?:PLACED|FIXED) \( (-?\d+) (-?\d+) \) (\S+)', s).groups()
        x, y = int(x), int(y)
        w, h = sizes[cell]
        dx, dy, mirror, angle = {'N': (0, 0, False, 0), 'S': (w, h, False, 180), 'FN': (w, 0, True, 180),
                                 'FS': (0, h, True, 0), 'W': (h, 0, False, 90), 'E': (0, w, False, 270)}[o]
        body.append(sref(cell, x + dx, y + dy, mirror, angle))
        used.add(cell)
        ninst += 1
    for name, special in (('SPECIALNETS', True), ('NETS', False)):
        for s in section(t, name):
            for shape in wires(s.rstrip().rstrip(';'), special, widths, vias):
                body.append(shape)
                nshape += 1
    npin = 0
    for s in section(t, 'PINS'):
        pin = s.split()[0]
        for port in re.split(r'\+ PORT', s):
            m = re.search(r'\+ LAYER (\S+) \( (-?\d+) (-?\d+) \) \( (-?\d+) (-?\d+) \)', port)
            p = re.search(r'\+ (?:PLACED|FIXED) \( (-?\d+) (-?\d+) \) (\S+)', port)
            if not (m and p):
                continue
            x, y = int(p[1]), int(p[2])
            a, b, c, d = [int(v) for v in m.groups()[1:]]
            a, b, c, d = {'N': (a, b, c, d), 'S': (-c, -d, -a, -b), 'W': (-d, a, -b, c), 'E': (b, -c, d, -a)}[p[3]]
            body.append(box(m[1], x + a, y + b, x + c, y + d))
            body.append(label(m[1], pin.replace('\\', ''), x, y))
            npin += 1

    need, todo = set(), list(used)
    while todo:
        c = todo.pop()
        if c not in need:
            need.add(c)
            todo += refs(cells[c])
    stamp = struct.pack('>12h', *([2026, 12, 9, 0, 0, 0] * 2))
    out = os.path.join(out_dir, '6_final.gds')
    with open(out, 'wb') as f:
        f.write(rec(0, 2, struct.pack('>h', 600)) + rec(1, 2, stamp) + rec(2, 6, text(design)) + units)
        for c in sorted(need):
            f.write(cells[c])
        f.write(rec(5, 2, stamp) + rec(6, 6, text(design)) + b''.join(body) + rec(7, 0) + rec(4, 0))
    print('%-13s %5d cells %6d wire/via shapes %4d pins %6.2f MB' %
          (design, ninst, nshape, npin, os.path.getsize(out) / 1e6))


for d in sys.argv[1:] or ['idac_ctrl', 'tdc_readout', 'handover_fsm', 'fll_ctrl', 'tdc_cal', 'tdc_slot', 'dig_top']:
    convert(d)
