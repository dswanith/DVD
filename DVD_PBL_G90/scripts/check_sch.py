"""Netlist the Virtuoso schematics with OCEAN and compare every device with the simulated subcircuits."""
import re, os, subprocess
from g90 import *
from gen_sch import TEXT, LIB, parse_cells

TOPS = ['sro_v', 'idac_core', 'div32', 'ring7', 'saff', 'loop_filter', 'sspd']
SUF = {'f': 1e-15, 'p': 1e-12, 'n': 1e-9, 'u': 1e-6, 'm': 1e-3, 'K': 1e3, 'k': 1e3, '': 1.0}


def val(s):
    if re.match(r'^\([\d.]+\)\*\([\d.]+\)$', s):
        return float(eval(s))
    m = re.match(r'^\(?([-\d.eE+]+)([fpnumKk]?)\)?$', s)
    return float(m.group(1)) * SUF[m.group(2)] if m else s


PORTS = {}


def cells_of(text):
    text = text.replace(chr(92) + chr(10), ' ')
    out, cur = {}, None
    for line in text.split('\n'):
        line = line.strip()
        m = re.match(r'(?:inline )?subckt (\S+) ?\(?([^)]*)\)?', line)
        if m:
            if m.group(2).split():
                PORTS[m.group(1)] = m.group(2).split()
            cur = out.setdefault(m.group(1), {})
            continue
        if line.startswith('ends'):
            cur = None
            continue
        m = re.match(r'(\S+) \((.*?)\) (\S+)(.*)', line)
        if m and cur is not None:
            name, nodes, master, rest = m.groups()
            par = dict(kv.split('=', 1) for kv in rest.split() if '=' in kv)
            nm = name.replace(chr(92), '')
            cur[nm] = (master, [x.replace(chr(92), '') for x in nodes.split()], par)
    return out


def main():
    ocn = 'simulator(\'spectre)\n'
    for c in TOPS:
        ocn += 'design("%s" "%s" "schematic")\nn = createNetlist(?recreateAll t ?display nil)\nprintf("NETLIST %s %%s\n" n)\n' % (LIB, c, c)
    path = os.path.join(ROOT, 'scripts', 'netlist.ocn')
    open(path, 'w', newline='\n').write(ocn + 'exit()\n')
    subprocess.run(['scp', '-O', '-q'] + OPT + [path, VM + ':dvd_pbl_g90/netlist.ocn'], check=True)
    r = ssh('source ~/.bashrc >/dev/null 2>&1; cd cds_work; ocean -nograph < ~/dvd_pbl_g90/netlist.ocn 2>&1')
    files = dict(re.findall(r'NETLIST (\w+) (/\S+)', r.stdout))
    if not files:
        print(r.stdout[-3000:])
    want = {c['name']: c for c in parse_cells(TEXT)}
    allbad, checked = [], set()
    for top, f in files.items():
        got = cells_of(ssh('cat "$(dirname %s)/input.scs" 2>/dev/null || cat %s' % (f, f)).stdout)
        # the top cell is netlisted flat (not as a subckt)
        raw = ssh('cat "$(dirname %s)/netlist" 2>/dev/null' % f).stdout
        got[top] = cells_of('subckt %s ()\n%s\nends' % (top, re.sub(r'(?ms)^(inline )?subckt .*?^ends[^\n]*$', '', raw or ssh('cat %s' % f).stdout)))[top]
        for name, c in want.items():
            if name not in got or name in checked:
                continue
            checked.add(name)
            bad, seen = [], got[name]
            for i in c['inst']:
                m = int(float(i['par'].get('m', 1)))
                subinst = not i['master'].startswith('gpdk090_') and i['master'] not in ('resistor', 'capacitor', 'isource')
                names = ['%s_%d_' % (i['name'], k) for k in range(m)] if subinst and m > 1 else [i['name']]
                found = [seen.get(x) for x in names]
                if any(x is None for x in found):
                    # iterated instance names differ between netlisters: count by prefix
                    found = [v for k, v in seen.items() if re.match(re.escape(i['name']) + r'\D', k)]
                    if len(found) != m:
                        bad.append('%s missing' % i['name'])
                        continue
                for master, nodes, par in found:
                    exp = ['0' if x == '0' else x for x in i['nodes']]
                    if subinst:
                        pins = want[i['master']]['pins']
                        bymap = dict(zip(PORTS.get(master, pins), nodes))
                        nodes = [bymap.get(x) for x in pins]
                    if master != i['master'] or nodes != exp:
                        bad.append('%s %s %s != %s %s' % (i['name'], master, nodes, i['master'], exp))
                    for key in ('w', 'l', 'm', 'r', 'c', 'dc'):
                        if key in i['par'] and not subinst:
                            a, b = val(i['par'][key]), val(par.get(key, '1' if key == 'm' else 'x'))
                            if not isinstance(b, float) or abs(a - b) > 1e-6 * abs(a):
                                bad.append('%s %s=%s, schematic has %s' % (i['name'], key, i['par'][key], par.get(key)))
            print('%-10s %3d instances: %s' % (name, len(c['inst']), 'MATCH' if not bad else 'MISMATCH %s' % bad[:4]))
            allbad += bad
    print('cells checked: %d of %d, mismatches: %d' % (len(checked), len(want), len(allbad)))


if __name__ == '__main__':
    main()
