"""Generate wired Virtuoso schematics (+symbols) from the SAME subcircuit text that was simulated,
then netlist them back with OCEAN and compare device by device."""
import re, os, subprocess
from g90 import *
import sro, div, idac, tdc

LIB = 'SRO_TDC_FLL_G90'
TEXT = sro.sro_v() + div.div2() + idac.core().replace('r=rbias', 'r=15000') + tdc.cells()
DIVTOP = ('subckt div32 (ck fdiv vdd)\nD0 (ck c2 vdd) tspc2\nD1 (c2 c4 vdd) tspc2\nD2 (c4 c8 vdd) tspc2\n'
          'D3 (c8 c16 vdd) tspc2\nD4 (c16 fdiv vdd) tspc2\nends div32\n')
TEXT += DIVTOP
import extra
TEXT += extra.CELLS


def parse_cells(text):
    cells, cur = [], None
    for line in text.split('\n'):
        w = line.split()
        if not w:
            continue
        if w[0] == 'subckt':
            cur = dict(name=w[1], pins=re.search(r'\((.*)\)', line).group(1).split(), inst=[])
        elif w[0] == 'ends':
            cells.append(cur)
        else:
            m = re.match(r'(\S+) \((.*?)\) (\S+)(.*)', line)
            cur['inst'].append(dict(name=m.group(1), nodes=m.group(2).split(), master=m.group(3),
                                    par=dict(kv.split('=') for kv in m.group(4).split())))
    return cells


def net(x):
    return 'gnd!' if x == '0' else x


PRIM = {'resistor': ('res', 'r', ['PLUS', 'MINUS']), 'capacitor': ('cap', 'c', ['PLUS', 'MINUS']),
        'isource': ('idc', 'idc', ['PLUS', 'MINUS'])}


def skill(cells):
    s = '''lib = "%s"
unless(ddGetObj(lib) ddCreateLib(lib "/home/buet/cds_work/%s") techBindTechFile(ddGetObj(lib) "gpdk090"))
procedure(setP(inst name val) let((p) p = get(cdfGetInstCDF(inst) concat(name))
  if(p then p~>value = val else printf("WARNING no CDF %%s on %%s\n" name inst~>name))))
procedure(pinPt(inst tname) let((tm bb) tm = car(setof(x inst~>master~>terminals x~>name == tname))
  bb = car(tm~>pins)~>fig~>bBox
  dbTransformPoint(list((xCoord(car(bb))+xCoord(cadr(bb)))/2.0 (yCoord(car(bb))+yCoord(cadr(bb)))/2.0) inst~>transform)))
procedure(stub(cv inst tname net @optional horiz) let((p c q w dx dy bb)
  p = pinPt(inst tname) bb = inst~>bBox
  c = list((xCoord(car(bb))+xCoord(cadr(bb)))/2.0 (yCoord(car(bb))+yCoord(cadr(bb)))/2.0)
  dx = xCoord(p)-xCoord(c) dy = yCoord(p)-yCoord(c)
  if(horiz || abs(dx) > abs(dy) then dy = 0.0 dx = if(dx > 0 0.25 -0.25) else dx = 0.0 dy = if(dy > 0 0.25 -0.25))
  q = list(xCoord(p)+dx yCoord(p)+dy)
  w = car(schCreateWire(cv "draw" "full" list(p q) 0.0625 0.0625 0.0))
  schCreateWireLabel(cv w q net "lowerLeft" "R0" "stick" 0.0625 nil)))
procedure(mkSym(cell pins) let((cv y net fig k)
  cv = dbOpenCellViewByType(lib cell "symbol" "schematicSymbol" "w") k = 0
  foreach(name pins
    y = -0.5*k
    net = dbCreateNet(cv name) dbCreateTerm(net name "inputOutput")
    fig = dbCreateRect(cv list("pin" "drawing") list(list(-0.025 y-0.025) list(0.025 y+0.025)))
    dbCreatePin(net fig)
    dbCreateLabel(cv list("pin" "label") list(0.1 y) name "centerLeft" "R0" "stick" 0.0625)
    k = k+1)
  dbCreateRect(cv list("device" "drawing") list(list(0.05 -0.5*k) list(2.0 0.3)))
  dbCreateRect(cv list("instance" "drawing") list(list(0.0 -0.5*k) list(2.0 0.3)))
  dbSave(cv) dbClose(cv)))
''' % (LIB, LIB)
    for c in cells:
        s += '\ncv = dbOpenCellViewByType(lib "%s" "schematic" "schematic" "w")\n' % c['name']
        for k, i in enumerate(c['inst']):
            nprim = sum(1 for z in c['inst'] if z['master'].startswith('gpdk090_') or z['master'] in PRIM)
            ncol = max(2, int((nprim * 1.4) ** 0.5 + 0.99))
            x, y = 2.5 * (k % ncol), -2.2 * (k // ncol)
            par, m = i['par'], int(float(i['par'].get('m', 1)))
            if i['master'].startswith('gpdk090_'):
                cell = i['master'][8:]
                s += 'i = schCreateInst(cv dbOpenCellViewByType("gpdk090" "%s" "symbol" "" "r") "%s" list(%g %g) "R0")\n' % (cell, i['name'], x, y)
                for nm, val in (('w', par['w']), ('fw', par['w']), ('l', par['l']), ('m', str(m))):
                    s += 'setP(i "%s" "%s")\n' % (nm, val)
                terms = ['D', 'G', 'S', 'B']
            elif i['master'] in PRIM:
                cell, prm, terms = PRIM[i['master']]
                s += 'i = schCreateInst(cv dbOpenCellViewByType("analogLib" "%s" "symbol" "" "r") "%s" list(%g %g) "R0")\n' % (cell, i['name'], x, y)
                s += 'setP(i "%s" "%s")\n' % (prm, par[prm if prm != 'idc' else 'dc'] if prm != 'idc' else par['dc'])
            else:
                sub = [z for z in cells if z['name'] == i['master']][0]
                name = '%s<%d:0>' % (i['name'], m - 1) if m > 1 else i['name']
                s += 'i = schCreateInst(cv dbOpenCellViewByType(lib "%s" "symbol" "" "r") "%s" list(%g %g) "R0")\n' % (i['master'], name, (2.5 * ncol + 1.5 if nprim else 0.0) + 8.0 * ((k - nprim) % 3), -7.0 * ((k - nprim) // 3))
                terms = sub['pins']
            for t, node in zip(terms, i['nodes']):
                sub_inst = not (i['master'].startswith('gpdk090_') or i['master'] in PRIM)
                s += 'stub(cv i "%s" "%s"%s)\n' % (t, net(node), ' t' if sub_inst else '')
        for k, pin in enumerate(c['pins']):
            s += ('p = schCreatePin(cv dbOpenCellViewByType("basic" "iopin" "symbol" "" "r") "%s" "inputOutput" nil list(-3.5 %g) "R0")\n'
                  % (pin, -0.75 * k))
            s += 'w = car(schCreateWire(cv "draw" "full" list(list(-3.5 %g) list(-3.0 %g)) 0.0625 0.0625 0.0))\n' % (-0.75 * k, -0.75 * k)
            s += 'schCreateWireLabel(cv w list(-3.0 %g) "%s" "lowerLeft" "R0" "stick" 0.0625 nil)\n' % (-0.75 * k, pin)
        s += 'r = schCheck(cv)\ndbSave(cv)\nprintf("CELL %s instances=%%d check=%%L\n" length(cv~>instances) r)\ndbClose(cv)\n' % c['name']
        s += 'mkSym("%s" list(%s))\n' % (c['name'], ' '.join('"%s"' % x for x in c['pins']))
    return s + 'exit()\n'


if __name__ == '__main__':
    cells = parse_cells(TEXT)
    il = os.path.join(ROOT, 'scripts', 'build_sch.il')
    open(il, 'w', newline='\n').write(skill(cells))
    subprocess.run(['scp', '-O', '-q'] + OPT + [il, VM + ':dvd_pbl_g90/build_sch.il'], check=True)
    r = ssh('source ~/.bashrc >/dev/null 2>&1; cd cds_work; [ -f cds.lib.bak-dvdpbl ] || cp cds.lib cds.lib.bak-dvdpbl; '
            'virtuoso -nograph -replay ~/dvd_pbl_g90/build_sch.il -log ~/dvd_pbl_g90/build.log >/dev/null 2>&1; '
            'grep -E "CELL|WARNING|Error|ERROR" ~/dvd_pbl_g90/build.log')
    print(r.stdout[-6000:])
