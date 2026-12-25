"""Draw the schematics with real wires: one horizontal track per net, one vertical drop per terminal.
Crossing wires do not connect; check_sch.py proves the connectivity afterwards."""
import os, subprocess
from g90 import *
from gen_sch import TEXT, LIB, PRIM, parse_cells, net, skill

PROC = r'''
procedure(wire(cv pts) car(schCreateWire(cv "draw" "full" pts 0.0625 0.0625 0.0)))
; route one terminal: out of the pin, across to its own column, down to the net's track
procedure(tap(cv inst tname ty sub) let((p bb dx dy xc pts side)
  p = pinPt(inst tname) bb = inst~>bBox
  dx = xCoord(p) - (xCoord(car(bb))+xCoord(cadr(bb)))/2.0
  dy = yCoord(p) - (yCoord(car(bb))+yCoord(cadr(bb)))/2.0
  if(sub || (abs(dx) > abs(dy) && dx < 0) then
    nl = nl+1 xc = xleft - 0.25*nl pts = list(p list(xc yCoord(p)) list(xc ty))
  else if(abs(dx) > abs(dy) then
    nr = nr+1 xc = xright + 0.25*nr pts = list(p list(xc yCoord(p)) list(xc ty))
  else
    nr = nr+1 xc = xright + 0.25*nr
    side = if(dy > 0 0.25 -0.25)
    pts = list(p list(xCoord(p) yCoord(p)+side) list(xc yCoord(p)+side) list(xc ty))))
  wire(cv pts)
  xc))
'''
NL = chr(10)


def cell_skill(c, cells):
    nets = []
    for node in c['pins'] + [x for i in c['inst'] for x in i['nodes']]:
        if net(node) not in nets:
            nets.append(net(node))
    isprim = lambda i: i['master'].startswith('gpdk090_') or i['master'] in PRIM
    deep = max([len(i['nodes']) for i in c['inst'] if not isprim(i)] or [0])
    top = -max(3.0, 0.5 * deep + 1.5)
    ty = {n: top - 0.5 * k for k, n in enumerate(nets)}
    s = ['xs%d = nil' % k for k in range(len(nets))]
    s.append('cv = dbOpenCellViewByType(lib "%s" "schematic" "schematic" "w")' % c['name'])
    x = 0.0
    for i in c['inst']:
        par, m, name = i['par'], int(float(i['par'].get('m', 1))), i['name']
        if i['master'].startswith('gpdk090_'):
            lib, cell, terms = '"gpdk090"', i['master'][8:], ['D', 'G', 'S', 'B']
        elif i['master'] in PRIM:
            cell, prm, terms = PRIM[i['master']]
            lib = '"analogLib"'
        else:
            lib, cell = 'lib', i['master']
            name = '%s<%d:0>' % (i['name'], m - 1) if m > 1 else i['name']
            terms = [z for z in cells if z['name'] == i['master']][0]['pins']
        x += 2.0 if isprim(i) else 0.25 * len(terms) + 1.0
        s.append('i = schCreateInst(cv dbOpenCellViewByType(%s "%s" "symbol" "" "r") "%s" list(%g 0.0) "R0")' % (lib, cell, name, x))
        if i['master'].startswith('gpdk090_'):
            s += ['setP(i "%s" "%s")' % kv for kv in (('w', par['w']), ('fw', par['w']), ('l', par['l']), ('m', str(m)))]
        elif i['master'] in PRIM:
            s.append('setP(i "%s" "%s")' % (prm, par['dc'] if prm == 'idc' else par[prm]))
        # columns are measured from the pins, not from the symbol's text labels
        s.append("px = mapcar(lambda((tn) xCoord(pinPt(i tn))) list(%s))" % ' '.join('"%s"' % t for t in terms))
        s.append("xleft = apply('min px) xright = apply('max px) nl = 0 nr = 0")
        for t, node in zip(terms, i['nodes']):
            k = nets.index(net(node))
            s.append('xs%d = cons(tap(cv i "%s" %g %s) xs%d)' % (k, t, ty[net(node)], 'nil' if isprim(i) else 't', k))
        x += 2.0 if isprim(i) else 2.5
    for k, n in enumerate(nets):
        y = ty[n]
        if n in c['pins']:
            s.append('schCreatePin(cv dbOpenCellViewByType("basic" "iopin" "symbol" "" "r") "%s" "inputOutput" nil list(-1.0 %g) "R0")' % (n, y))
            s.append('xs%d = cons(-1.0 xs%d)' % (k, k))
        s.append("w = wire(cv list(list(apply('min xs%d) %g) list(apply('max xs%d) %g)))" % (k, y, k, y))
        s.append('schCreateWireLabel(cv w list(apply(\'min xs%d) %g) "%s" "lowerLeft" "R0" "stick" 0.125 nil)' % (k, y, n))
    s.append('r = schCheck(cv)')
    s.append('dbSave(cv)')
    s.append('printf("CELL %s instances=%%d check=%%L%s" length(cv~>instances) r)' % (c['name'], chr(92) + 'n'))
    s.append('dbClose(cv)')
    s.append('mkSym("%s" list(%s))' % (c['name'], ' '.join('"%s"' % p for p in c['pins'])))
    return NL.join(s) + NL


if __name__ == '__main__':
    cells = parse_cells(TEXT)
    head = skill([]).replace('exit()' + NL, '')
    il = os.path.join(ROOT, 'scripts', 'build_wires.il')
    open(il, 'w', newline=NL).write(head + PROC + ''.join(cell_skill(c, cells) for c in cells) + 'exit()' + NL)
    subprocess.run(['scp', '-O', '-q'] + OPT + [il, VM + ':dvd_pbl_g90/build_sch.il'], check=True)
    r = ssh('source ~/.bashrc >/dev/null 2>&1; cd cds_work; '
            'virtuoso -nograph -replay ~/dvd_pbl_g90/build_sch.il -log ~/dvd_pbl_g90/build.log >/dev/null 2>&1; '
            'grep -E "^.t CELL|Error" ~/dvd_pbl_g90/build.log')
    print(r.stdout[-5000:])
