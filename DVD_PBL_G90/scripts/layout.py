"""Draw layouts of the transistor-only cells (GPDK090) and check them with Assura DRC and LVS on the VM.
Style: NMOS row below, PMOS row above, one M3 track per net in the channel between, M2 drops, tap strips.
LVS compares each layout with a CDL netlist made from the same subcircuit text that was simulated.
usage: layout.py [cell ...]"""
import math, os, re, subprocess, sys
from g90 import *
from gen_sch import TEXT, LIB, parse_cells

CELLS = ['inv', 'tapinv', 'stage', 'tspc2', 'saff', 'unit_n', 'unit_p', 'drv_n', 'drv_p', 'div32']
ALL = {c['name']: c for c in parse_cells(TEXT)}
W2 = '/dev/shm/dvd_pbl_g90/pv'
PDK = '/home/buet/cadence/gpdk090_v4.6/assura'


def um(s):
    return float(s.rstrip('u'))


def flat(name, prefix='', conn=None):
    c = ALL[name]
    conn = conn or {p: p for p in c['pins']}
    out = []
    for i in c['inst']:
        nodes = [x if x == '0' else conn.get(x, prefix + x) for x in i['nodes']]
        if i['master'] in ALL:
            out += flat(i['master'], prefix + i['name'] + '_', dict(zip(ALL[i['master']]['pins'], nodes)))
        else:
            out.append(dict(name=prefix + i['name'], type='n' if 'nmos' in i['master'] else 'p',
                            nodes=['gnd!' if x == '0' else x for x in nodes],
                            w=um(i['par']['w']), l=um(i['par']['l']), m=int(float(i['par'].get('m', 1)))))
    return out


def draw(name):
    """Return (rectangles, pins) of one cell. Rectangles are (layer, x1, y1, x2, y2) in um."""
    devs = flat(name)
    fingers = []
    for d in devs:
        total = d['w'] * d['m']
        nf = max(1, math.ceil(total / 2.5 - 1e-9))
        for k in range(nf):
            fingers.append(dict(d, wf=round(total / nf / 0.005) * 0.005))
    # the substrate and n-well taps follow the bulk net of the cell's own transistors
    sub = next((d['nodes'][3] for d in devs if d['type'] == 'n'), None)
    well = next((d['nodes'][3] for d in devs if d['type'] == 'p'), None)
    nets = sorted({x for d in devs for x in d['nodes']}, key=lambda x: (x != sub, x == well, x))
    r, drops = [], {}
    box = lambda layer, x1, y1, x2, y2: r.append((layer, x1, y1, x2, y2))
    sq = lambda layer, x, y, s: box(layer, x - s / 2, y - s / 2, x + s / 2, y + s / 2)

    x = 0.0
    for f in fingers:
        f['x'] = x
        x += f['l'] + 0.8 + 0.45
    xmax = x - 0.45
    hn = max([max(f['wf'], 0.46) for f in fingers if f['type'] == 'n'] or [0])
    hp = max([max(f['wf'], 0.46) for f in fingers if f['type'] == 'p'] or [0])
    ntop = hn + 0.30 + 0.20                      # top of the NMOS gate pads
    track = {n: round(ntop + 0.45 + 0.42 * i, 3) for i, n in enumerate(nets)}
    p0 = round(track[nets[-1]] + 0.45 + 0.50 + hp, 3)   # top edge of the PMOS row

    for f in fingers:
        n = f['type'] == 'n'
        x0, L, w, h = f['x'], f['l'], f['wf'], max(f['wf'], 0.46)
        yy = (lambda y: y) if n else (lambda y: p0 - y)  # PMOS is mirrored: its channel side is below
        def rect(layer, x1, y1, x2, y2):
            box(layer, x1, min(yy(y1), yy(y2)), x2, max(yy(y1), yy(y2)))
        gl, gx = x0 + 0.40, x0 + 0.40 + L / 2
        sx, dx = x0 + 0.12, gl + L + 0.28
        # PMOS rows are top aligned, NMOS rows bottom aligned
        rect('Oxide', x0, 0, dx + 0.12, w)
        ncut = max(1, int((w - 0.12 + 0.16 + 1e-9) / 0.28))
        first = w / 2 - (ncut - 1) * 0.14
        for cx in (sx, dx):
            for k in range(ncut):
                rect('Cont', cx - 0.06, first + 0.28 * k - 0.06, cx + 0.06, first + 0.28 * k + 0.06)
            rect('Metal1', cx - 0.08, 0, cx + 0.08, h)
        py = h + 0.30
        rect('Poly', gl, -0.20, gl + L, py)
        pw = max(0.24, L)
        rect('Poly', gx - pw / 2, py - 0.12, gx + pw / 2, py + 0.12)
        rect('Cont', gx - 0.06, py - 0.06, gx + 0.06, py + 0.06)
        rect('Metal1', gx - 0.08, py - 0.23, gx + 0.08, py + 0.23)
        d_, g_, s_ = f['nodes'][0], f['nodes'][1], f['nodes'][2]
        for cx, cy, net in ((sx, h / 2, s_), (dx, h / 2, d_), (gx, py, g_)):
            drops.setdefault(net, []).append((cx, yy(cy)))

    # tap strips and their connection column on the left
    xtap, xl = -0.50, -0.80
    def tap(y1, net, implant, edge):
        box('Oxide', xl, y1, xmax, y1 + 0.24)
        box(implant, xl - 0.2, edge[0], xmax + 0.2, edge[1])
        k = xl + 0.10
        while k + 0.12 <= xmax - 0.06:
            box('Cont', k, y1 + 0.06, k + 0.12, y1 + 0.18)
            k += 0.40
        box('Metal1', xl, y1 + 0.02, xmax, y1 + 0.22)
        drops.setdefault(net, []).append((xtap, y1 + 0.12))
    if hn:
        box('Nimp', -0.2, -0.26, xmax + 0.2, ntop + 0.12)
        tap(-0.90, sub, 'Pimp', (-1.06, -0.48))
    if hp:
        pbot = p0 - (hp + 0.50)
        box('Pimp', -0.2, pbot - 0.12, xmax + 0.2, p0 + 0.26)
        tap(p0 + 0.66, well, 'Nimp', (p0 + 0.48, p0 + 1.06))
        box('Nwell', xl - 0.4, pbot - 0.15, xmax + 0.45, p0 + 1.25)

    pins = []
    ports = ALL[name]['pins'] + (['gnd!'] if 'gnd!' in nets else [])
    for net in nets:
        y = track[net]
        pts = drops.get(net, [])
        xs = [p[0] for p in pts]
        x1, x2 = min(xs) - 0.2, max(max(xs) + 0.2, min(xs) + 0.6)
        if net in ports:
            x1 = min(x1, -1.6)                   # bring every pin out to the left edge
        box('Metal3', x1, y - 0.10, x2, y + 0.10)
        for cx, cy in pts:
            sq('Via1', cx, cy, 0.14)
            box('Metal2', cx - 0.08, min(cy, y) - 0.14, cx + 0.08, max(cy, y) + 0.14)
            if abs(cy - 0) >= 0:                 # M1 landing under the via
                box('Metal1', cx - 0.08, cy - 0.23, cx + 0.08, cy + 0.23)
            sq('Via2', cx, y, 0.14)
        if net in ports:
            pins.append((net, x1, y - 0.10, x1 + 0.20, y + 0.10))
    return r, pins


def skill(names):
    s = ['lib = "%s"' % LIB]
    for name in names:
        rects, pins = draw(name)
        s.append('cv = dbOpenCellViewByType(lib "%s" "layout" "maskLayout" "w")' % name)
        for layer, x1, y1, x2, y2 in rects:
            s.append('dbCreateRect(cv list("%s" "drawing") list(%.3f:%.3f %.3f:%.3f))' % (layer, x1, y1, x2, y2))
        for net, x1, y1, x2, y2 in pins:
            s.append('net = dbCreateNet(cv "%s") dbCreateTerm(net "%s" "inputOutput")' % (net, net))
            s.append('fig = dbCreateRect(cv list("Metal3" "pin") list(%.3f:%.3f %.3f:%.3f)) dbCreatePin(net fig "%s")'
                     % (x1, y1, x2, y2, net))
            s.append('dbCreateLabel(cv list("Metal3" "pin") %.3f:%.3f "%s" "centerLeft" "R0" "stick" 0.15)'
                     % (x1 + 0.02, (y1 + y2) / 2, net))
        xs = [v for q in rects for v in (q[1], q[3])]
        ys = [v for q in rects for v in (q[2], q[4])]
        s.append('dbSave(cv) dbClose(cv) printf("DREW %s %.1f x %.1f um\\n")' % (name, max(xs) - min(xs), max(ys) - min(ys)))
    return '\n'.join(s) + '\nexit()\n'


def cdl(name):
    devs = flat(name)
    ports = ALL[name]['pins'] + (['gnd!'] if any('gnd!' in d['nodes'] for d in devs) else [])
    t = '.GLOBAL gnd!\n.SUBCKT %s %s\n' % (name, ' '.join(ports))
    for d in devs:
        t += 'M%s %s %smos1v w=%gu l=%gu m=%d\n' % (d['name'], ' '.join(d['nodes']), d['type'], d['w'], d['l'], d['m'])
    return t + '.ENDS\n'


def rsf(name, kind):
    common = ('  ?inputLayout ( "df2" "%s" )\n  ?cellName "%s"\n  ?viewName "layout"\n  ?runName "%s_%s"\n'
              '  ?workingDirectory "%s/%s_%s"\n  ?technology "gpdk090"\n  ?techLib "/home/buet/cds_work/assura_tech.lib"\n'
              '  ?avrpt t\n  ?overwrite t\n') % (LIB, name, name, kind, W2, name, kind)
    if kind == 'drc':
        return ('avParameters(\n%s  ?rulesFile "%s/drc.rul"\n  ?flagOffGrid .005\n  ?userUnits "micron"\n)\n') % (common, PDK)
    return ('avParameters(\n%s  ?rulesFile "%s/extract.rul"\n)\n'
            'load("%s/compare.rul")\n'
            'avCompareRules(\n  bind( net("*[*]" "*<*>") )\n  mergeSplitGate( sameOrder )\n  autoPinSwap(t 3000)\n'
            '  expandOnError((pins t) (swap t) (reduce t) (swapThres t))\n)\n'
            'avCompareRules( schematic( netlist( cdl "%s/%s.cdl" ) ) )\navLVS()\n') % (common, PDK, PDK, W2, name)


def push(names):
    local = os.path.join(ROOT, 'layout')
    os.makedirs(os.path.join(local, 'pv'), exist_ok=True)
    files = {'draw.il': skill(names)}
    for n_ in names:
        files[n_ + '.cdl'] = cdl(n_)
        files[n_ + '_drc.rsf'] = rsf(n_, 'drc')
        files[n_ + '_lvs.rsf'] = rsf(n_, 'lvs')
    for f, t in files.items():
        open(os.path.join(local, 'pv', f), 'w', newline='\n').write(t)
    ssh('mkdir -p %s; echo "INCLUDE /home/buet/cds_work/cds.lib" > %s/cds.lib' % (W2, W2))
    subprocess.run(['scp', '-O', '-q'] + OPT + list(files) + ['%s:%s/' % (VM, W2)], check=True,
                   cwd=os.path.join(local, 'pv'))


if __name__ == '__main__':
    names = sys.argv[1:] or CELLS
    push(names)
    r = ssh('source ~/.bashrc >/dev/null 2>&1; cd cds_work; virtuoso -nograph -replay %s/draw.il -log %s/draw.log '
            '>/dev/null 2>&1; grep -E "^.o DREW|^.e " %s/draw.log | head -30' % (W2, W2, W2))
    print(r.stdout)
    for n_ in names:
        r = ssh('source ~/.bashrc >/dev/null 2>&1; cd %s; for k in drc lvs; do assura %s_$k.rsf > %s_$k.out 2>&1; '
                'echo "== %s $k exit $?"; done' % (W2, n_, n_, n_))
        print(r.stdout, end='', flush=True)
