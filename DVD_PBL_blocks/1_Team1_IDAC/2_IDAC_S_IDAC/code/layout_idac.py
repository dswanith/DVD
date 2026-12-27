"""Layout of the final current DAC (GPDK090) and its Assura DRC / LVS.
Cells: idac_unit_n, idac_unit_p (one 60 uA unit each), idac_drv_n, idac_drv_p, idac_pd, idac_bias_mos, and idac_top: 31 sink units in
the lower row and 31 source units in the upper row, bits interleaved about the centre, drivers and bias at the left, one
routing channel in between. The two resistors and two capacitors are ideal parts in the simulation, so they stay outside:
their nets (r1, r2, vcasn, vcasp) are pins of the layout.
usage: layout_idac.py [cell ...]"""
import io, os, re, subprocess, sys, tarfile
import idac2
from draft import expected
from g90 import *

LIB = 'DVD_PBL_FINAL'
W2 = '/dev/shm/dvd_pbl_g90/pv2'
PDK = '/home/buet/cadence/gpdk090_v4.6/assura'
TEXT = idac2.core()
snap = lambda v: round(v / 0.005) * 0.005


def subckt(name):
    """Devices of one leaf cell: (name, type, hvt, d, g, s, w, l, m); resistors and capacitors are left out."""
    out, on, pins = [], False, []
    for line in TEXT.split('\n'):
        w = line.split()
        if line.startswith('subckt %s ' % name):
            on, pins = True, re.search(r'\((.*)\)', line)[1].split()
        elif line.startswith('ends'):
            on = False
        elif on and 'mos1v' in line:
            m = re.match(r'(\S+) \((\S+) (\S+) (\S+) (\S+)\) (\S+) w=(\S+)u l=(\S+)u m=(\d+)', line)
            fix = lambda x: 'gnd!' if x == '0' else x
            out.append(dict(name=m[1], kind='n' if 'nmos' in m[6] else 'p', hvt='hvt' in m[6], d=fix(m[2]), g=fix(m[3]), s=fix(m[4]),
                            w=float(m[7]), l=float(m[8]), m=int(m[9])))
    return out, pins


class Cell:
    def __init__(self):
        self.r, self.tracks, self.w, self.h = [], {}, 0, 0

    def box(self, layer, x1, y1, x2, y2):
        self.r.append((layer, snap(min(x1, x2)), snap(min(y1, y2)), snap(max(x1, x2)), snap(max(y1, y2))))

    def sq(self, layer, x, y, s):
        self.box(layer, x - s / 2, y - s / 2, x + s / 2, y + s / 2)


def leaf(name, order=None):
    """NMOS row at the bottom, PMOS row at the top, one Metal3 track per net between them, Metal2 drops, tap strips."""
    devs, pins = subckt(name)
    c = Cell()
    nmos, pmos = [d for d in devs if d['kind'] == 'n'], [d for d in devs if d['kind'] == 'p']
    nets = sorted({x for d in devs for x in (d['d'], d['g'], d['s'])} | ({'gnd!'} if nmos else set()) | ({'vdd'} if pmos else set()),
                  key=lambda x: (x != 'gnd!', x == 'vdd', x))
    drops = {}
    hmax = lambda q: max([max(d['w'], 0.46) for d in q] or [0])
    hn, hp = hmax(nmos), hmax(pmos)
    ntop = hn + 0.5 if nmos else -0.5
    track = {n: snap(ntop + 0.45 + 0.42 * i) for i, n in enumerate(nets)}
    p0 = snap(track[nets[-1]] + 0.45 + 0.50 + hp) if pmos else 0
    x = 0.0
    # Metal2 drops of the two rows share the channel, so every device gets its own x range (order as in the netlist)
    for d in devs:
        up = d['kind'] == 'n'
        yy = (lambda y: y) if up else (lambda y: p0 - y)
        w, L, h = d['w'], d['l'], max(d['w'], 0.46)
        pitch = L + 0.56
        ox0, gates = x, []
        cols = [(x + 0.12 + pitch * k, d['s'] if k % 2 == 0 else d['d']) for k in range(d['m'] + 1)]
        ox1 = cols[-1][0] + 0.12
        R = lambda layer, x1, y1, x2, y2: c.box(layer, x1, yy(y1), x2, yy(y2))
        if w >= 0.24:
            R('Oxide', ox0, 0, ox1, w)
        else:                                            # narrow device: full-size contact pads joined by the thin channel
            R('Oxide', cols[0][0] + 0.12, 0.12 - w / 2, cols[-1][0] - 0.12, 0.12 + w / 2)
            for cx, _ in cols:
                R('Oxide', cx - 0.12, 0, cx + 0.12, 0.24)
        if d['hvt']:
            if w >= 0.24:
                R('Nhvt' if up else 'Phvt', ox0, 0, ox1, w)
            else:
                R('Nhvt', cols[0][0] + 0.12, 0.12 - w / 2, cols[-1][0] - 0.12, 0.12 + w / 2)
                for cx, _ in cols:
                    R('Nhvt', cx - 0.12, 0, cx + 0.12, 0.24)
        ww = max(w, 0.24)
        ncut = max(1, int((ww - 0.12 + 0.16 + 1e-9) / 0.28))
        first = ww / 2 - (ncut - 1) * 0.14
        for cx, net in cols:
            for k in range(ncut):
                R('Cont', cx - 0.06, first + 0.28 * k - 0.06, cx + 0.06, first + 0.28 * k + 0.06)
            R('Metal1', cx - 0.08, 0, cx + 0.08, h)
            drops.setdefault(net, []).append((cx, yy(h / 2)))
        py = h + 0.30
        for k in range(d['m']):
            gl = cols[k][0] + 0.28
            gx = gl + L / 2
            gates.append(gx)
            pw = max(0.24, L)
            R('Poly', gl, -0.20, gl + L, py)
            R('Poly', gx - pw / 2, py - 0.12, gx + pw / 2, py + 0.12)
            R('Cont', gx - 0.06, py - 0.06, gx + 0.06, py + 0.06)
        if d['m'] > 1:
            R('Metal1', gates[0] - 0.13, py - 0.08, gates[-1] + 0.13, py + 0.08)
        R('Metal1', gates[0] - 0.08, py - 0.23, gates[0] + 0.08, py + 0.23)
        drops.setdefault(d['g'], []).append((gates[0], yy(py)))
        x = ox1 + 0.50
    xmax = x - 0.50
    xl = -0.80

    def tap(y1, net, implant, a, b):
        c.box('Oxide', xl, y1, xmax, y1 + 0.24)
        c.box(implant, xl - 0.2, a, xmax + 0.2, b)
        k = xl + 0.10
        while k + 0.12 <= xmax - 0.06:
            c.box('Cont', k, y1 + 0.06, k + 0.12, y1 + 0.18)
            k += 0.40
        c.box('Metal1', xl, y1 + 0.02, xmax, y1 + 0.22)
        drops.setdefault(net, []).append((-0.50, y1 + 0.12))
    if nmos:
        c.box('Nimp', -0.2, -0.26, xmax + 0.2, ntop + 0.12)
        tap(-0.90, 'gnd!', 'Pimp', -1.06, -0.48)
    if pmos:
        pbot = p0 - (hp + 0.50)
        c.box('Pimp', -0.2, pbot - 0.12, xmax + 0.2, p0 + 0.26)
        tap(p0 + 0.66, 'vdd', 'Nimp', p0 + 0.48, p0 + 1.06)
        c.box('Nwell', xl - 0.4, pbot - 0.15, xmax + 0.45, p0 + 1.25)
    for net in nets:
        y, xs = track[net], [q[0] for q in drops[net]]
        c.box('Metal3', min(xs) - 0.2, y - 0.10, max(max(xs) + 0.2, min(xs) + 0.6), y + 0.10)
        for cx, cy in drops[net]:
            c.sq('Via1', cx, cy, 0.14)
            c.box('Metal2', cx - 0.08, min(cy, y) - 0.14, cx + 0.08, max(cy, y) + 0.14)
            c.box('Metal1', cx - 0.08, cy - 0.23, cx + 0.08, cy + 0.23)
            c.sq('Via2', cx, y, 0.14)
        c.tracks[net] = (min(xs) - 0.2, max(max(xs) + 0.2, min(xs) + 0.6), y)
    c.xl, c.xr = xl - 0.4, xmax + 0.45
    ys = [v for q in c.r for v in (q[2], q[4])]
    c.yb, c.yt = min(ys), max(ys)
    c.pins = pins + ([] if 'gnd!' not in nets else ['gnd!'])
    c.nets = nets
    return c


def single(name):
    c = leaf(name)
    pins = []
    for net in c.nets:
        if net in c.pins or net in ('r1', 'r2'):
            x1, x2, y = c.tracks[net]
            c.box('Metal3', -1.6, y - 0.10, x1 + 0.05, y + 0.10)
            pins.append((net, -1.6, y - 0.10, -1.4, y + 0.10, 'Metal3'))
    return c.r, pins


def sequence():
    """31 units, bit k placed 2^k times, symmetric about the centre (16 on odd places, 8 on every second remaining, ...)."""
    seq = []
    for i in range(1, 32):
        z = 0
        while i % 2 == 0:
            i //= 2
            z += 1
        seq.append(4 - z)
    return seq


def top():
    """Two rows facing one channel. Metal4 drops from each cell, Metal5 tracks, one per net."""
    seq = sequence()
    N, P = [], []                                           # (cell, {cell net: top net})
    bias = {k: k for k in ('iref', 'en', 'vbn', 'vcasn', 'vbp', 'vcasp', 'vdd', 'gnd!')}
    for k in range(5):
        N.append(('idac_drv_n', {'in': 'dn%d' % k, 'out': 'gn%d' % k, 'vcasn': 'vcasn', 'vdd': 'vdd', 'gnd!': 'gnd!'}))
        N.append(('idac_pd', {'in': 'dn%d' % k, 'vdd': 'vdd', 'gnd!': 'gnd!'}))
        P.append(('idac_drv_p', {'in': 'up%d' % k, 'out': 'gp%d' % k, 'vcasp': 'vcasp', 'vdd': 'vdd', 'gnd!': 'gnd!'}))
        P.append(('idac_pd', {'in': 'up%d' % k, 'vdd': 'vdd', 'gnd!': 'gnd!'}))
    N.append(('idac_pd', {'in': 'en', 'vdd': 'vdd', 'gnd!': 'gnd!'}))
    P.append(('idac_bias', dict(bias, r1='r1', r2='r2')))
    for b in seq:
        N.append(('idac_unit_n', {'iout': 'iout', 'vbn': 'vbn', 'gn': 'gn%d' % b, 'gnd!': 'gnd!'}))
        P.append(('idac_unit_p', {'iout': 'iout', 'vbp': 'vbp', 'gp': 'gp%d' % b, 'vdd': 'vdd'}))
    cells = {n: leaf(n) for n in {q[0] for q in N + P}}
    c = Cell()
    order = ['gnd!', 'vbn', 'vcasn'] + ['gn%d' % k for k in range(5)] + ['dn%d' % k for k in range(5)] + ['iout', 'en', 'iref', 'r1', 'r2'] + \
            ['up%d' % k for k in range(5)] + ['gp%d' % k for k in range(5)] + ['vcasp', 'vbp', 'vdd']
    wide = {'gnd!': 1.0, 'vdd': 1.0, 'iout': 1.0}
    rowh = max(cells[n].yt for n, _ in N)
    y, tr = rowh + 0.8, {}
    for net in order:
        hw = wide.get(net, 0.24) / 2
        y += hw
        tr[net] = snap(y)
        y += hw + 0.34
    ytop = y + 0.6
    span = {net: [] for net in order}
    right = 0
    for row, flip in ((N, False), (P, False)):
        x = 0.0
        for name, conn in row:
            q = cells[name]
            dx = snap(x - q.xl)
            # both rows stand upright; the upper one starts above the channel
            dy = snap(-q.yb if row is N else ytop - q.yb)
            for layer, x1, y1, x2, y2 in q.r:
                c.box(layer, x1 + dx, y1 + dy, x2 + dx, y2 + dy)
            used = [n for n in q.nets if n in conn]
            # spread the Metal4 drops over the cell, clear of each other
            # columns lie on a 0.9 um grid; the upper row is offset by half a step, so the two rows never meet in the channel
            off = 0.0 if row is N else 0.45
            col0 = int((q.xl + dx + 0.5 - off) / 0.9) + 1
            for i, n in enumerate(used):
                t1, t2, ty = q.tracks[n]
                mx = snap(off + 0.9 * (col0 + i))
                a, b = min(t1 + dx, mx - 0.2), max(t2 + dx, mx + 0.2)
                c.box('Metal3', a, ty + dy - 0.10, b, ty + dy + 0.10)
                c.sq('Via3', mx, ty + dy, 0.14)
                yt_ = tr[conn[n]]
                c.box('Metal4', mx - 0.10, min(ty + dy, yt_) - 0.15, mx + 0.10, max(ty + dy, yt_) + 0.15)
                if conn[n] in wide:                          # wide lines need two vias
                    c.sq('Via4', mx, yt_ - 0.15, 0.14)
                    c.sq('Via4', mx, yt_ + 0.15, 0.14)
                    c.box('Metal4', mx - 0.10, yt_ - 0.30, mx + 0.10, yt_ + 0.30)
                else:
                    c.sq('Via4', mx, yt_, 0.14)
                span[conn[n]].append(mx)
            x = dx + q.xr + (1.5 if name == 'idac_bias' else 0)
        right = max(right, x)
    pins = []
    for net in order:
        hw, y, xs = wide.get(net, 0.24) / 2, tr[net], span[net]
        ext = net in idac2.PINS.split() + ['r1', 'r2', 'vcasn', 'vcasp', 'gnd!']
        a = -3.0 if ext and net != 'iout' else min(xs) - 0.3
        b = max(xs) + 0.3 if net != 'iout' else right + 3.0
        c.box('Metal5', a, y - hw, b, y + hw)
        if ext:
            pins.append((net, a, y - hw, a + 0.3, y + hw, 'Metal5') if net != 'iout' else (net, b - 0.3, y - hw, b, y + hw, 'Metal5'))
    return c.r, pins


CELLS = ['idac_pd', 'idac_drv_n', 'idac_drv_p', 'idac_unit_n', 'idac_unit_p', 'idac_bias', 'idac_top']


def make(name):
    return top() if name == 'idac_top' else single(name)


def cdl(name):
    """LVS reference: the simulated netlist, flattened, transistors only."""
    devs = [d for d in expected(TEXT, name) if 'mos' in d[0]]
    nm = lambda x: re.sub(r'^XB_(r[12])$', r'\1', x)
    ports = [q[0] for q in make(name)[1]]
    t = '.GLOBAL gnd!\n.SUBCKT %s %s\n' % (name, ' '.join(ports))
    i = 0
    for kind, ds, g, b, w, l, m in devs:
        # bit k is 2^k separate units in the simulation (subcircuit multiplier), each with its own internal node
        unit = name == 'idac_top' and any(re.match(r'U[NP]\d_x$', x) for x in ds)
        for c_ in range(m // 4 if unit else 1):
            q = [x + '_%d' % c_ if re.match(r'U[NP]\d_x$', x) and unit else nm(x) for x in ds]
            t += 'M%d %s %s %s %s %s w=%gu l=%gu m=%d\n' % (i, q[0], nm(g), q[1], b, kind.replace('mos', 'mos1v'), w / 1000, l / 1000, 4 if unit else m)
            i += 1
    return t + '.ENDS\n'


def rsf(name, kind):
    common = ('  ?inputLayout ( "df2" "%s" )\n  ?cellName "%s"\n  ?viewName "layout"\n  ?runName "%s_%s"\n  ?workingDirectory "%s/%s_%s"\n'
              '  ?technology "gpdk090"\n  ?techLib "/home/buet/cds_work/assura_tech.lib"\n  ?avrpt t\n  ?overwrite t\n') % (LIB, name, name, kind, W2, name, kind)
    if kind == 'drc':
        return 'avParameters(\n%s  ?rulesFile "%s/drc.rul"\n  ?flagOffGrid .005\n  ?userUnits "micron"\n)\n' % (common, PDK)
    return ('avParameters(\n%s  ?rulesFile "%s/extract.rul"\n)\nload("%s/compare.rul")\navCompareRules(\n  bind( net("*[*]" "*<*>") )\n'
            '  mergeSplitGate( sameOrder )\n  autoPinSwap(t 3000)\n  expandOnError((pins t) (swap t) (reduce t) (swapThres t))\n)\n'
            'avCompareRules( schematic( netlist( cdl "%s/%s.cdl" ) ) )\navLVS()\n') % (common, PDK, PDK, W2, name)


def skill(names):
    s = ['lib = "%s"' % LIB]
    for name in names:
        rects, pins = make(name)
        s.append('cv = dbOpenCellViewByType(lib "%s" "layout" "maskLayout" "w")' % name)
        s += ['dbCreateRect(cv list("%s" "drawing") list(%.3f:%.3f %.3f:%.3f))' % q for q in rects]
        for net, x1, y1, x2, y2, m in pins:
            s.append('net = dbCreateNet(cv "%s") dbCreateTerm(net "%s" "inputOutput")' % (net, net))
            s.append('fig = dbCreateRect(cv list("%s" "pin") list(%.3f:%.3f %.3f:%.3f)) dbCreatePin(net fig "%s")' % (m, x1, y1, x2, y2, net))
            s.append('dbCreateLabel(cv list("%s" "pin") %.3f:%.3f "%s" "centerLeft" "R0" "stick" %g)' % (m, x1 + 0.02, (y1 + y2) / 2, net, 0.5 if name == 'idac_top' else 0.15))
        xs, ys = [v for q in rects for v in (q[1], q[3])], [v for q in rects for v in (q[2], q[4])]
        s.append('dbSave(cv) dbClose(cv) printf("DREW %s %.1f x %.1f um, %d shapes\\n")' % (name, max(xs) - min(xs), max(ys) - min(ys), len(rects)))
    return '\n'.join(s) + '\nexit()\n'


if __name__ == '__main__':
    names = sys.argv[1:] or CELLS
    files = {'draw.il': skill(names), 'cds.lib': 'INCLUDE /home/buet/cds_work/cds.lib\nDEFINE %s /home/buet/cds_work/%s\n' % (LIB, LIB)}
    for n_ in names:
        files.update({n_ + '.cdl': cdl(n_), n_ + '_drc.rsf': rsf(n_, 'drc'), n_ + '_lvs.rsf': rsf(n_, 'lvs')})
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w') as tf:
        for f, t in files.items():
            m = tarfile.TarInfo(f); m.size = len(t.encode()); tf.addfile(m, io.BytesIO(t.encode()))
    jobs = ' '.join('%s_%s' % (n_, k) for n_ in names for k in ('drc', 'lvs'))
    cmd = ('mkdir -p %s; cd %s; tar xf -; source ~/.bashrc >/dev/null 2>&1; (cd ~/cds_work; virtuoso -nograph -replay %s/draw.il -log %s/draw.log >/dev/null 2>&1); '
           'grep -E "^.o DREW|^.e " draw.log | head -20; echo %s | tr " " "\\n" | xargs -P 4 -I X sh -c "assura X.rsf > X.out 2>&1 </dev/null"; '
           'for c in %s; do echo "== $c"; grep -A2 "^Rule No" ${c}_drc/${c}_drc.err | grep -E "Rule|Real" | head -12; [ -f ${c}_drc/${c}_drc.err ] && echo "DRC run done" || tail -5 ${c}_drc.out; '
           'sed -n 3p ${c}_lvs/${c}_lvs.csm; done' % (W2, W2, W2, W2, jobs, ' '.join(names)))
    r = subprocess.run(['ssh'] + OPT + [VM, cmd], input=buf.getvalue(), capture_output=True)
    print(r.stdout.decode(errors='replace')[-6000:])
