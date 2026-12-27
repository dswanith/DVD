"""Create library DVD_PBL_FINAL from the drafted sheets, netlist every cell back with OCEAN and compare it with the
simulated circuit. usage: build_final.py"""
import re, os, subprocess, sys
import sheets_all, sheets_gates, sheets_idac as si, idac2
from draft import expected
from g90 import *

LIB = 'DVD_PBL_FINAL'
D = '/dev/shm/dvd_pbl_g90/final'
HEAD = '''lib = "%s"
unless(ddGetObj(lib) ddCreateLib(lib "/home/buet/cds_work/%s") techBindTechFile(ddGetObj(lib) "gpdk090"))
procedure(setP(inst name val) let((p) p = get(cdfGetInstCDF(inst) concat(name))
  if(p then p~>value = val else printf("NOCDF %%s on %%s\\n" name inst~>name))))
procedure(wire(cv pts) car(schCreateWire(cv "draw" "full" pts 0.0625 0.0625 0.0)))
''' % (LIB, LIB)


def ship(files, cmd):
    """One login: files go in as a tar on stdin, then the command runs."""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w') as tf:
        for name, text in files.items():
            m = tarfile.TarInfo(name)
            m.size = len(text.encode())
            tf.addfile(m, io.BytesIO(text.encode()))
    return subprocess.run(['ssh'] + OPT + [VM, 'mkdir -p %s; cd %s; tar xf -; source ~/.bashrc >/dev/null 2>&1; %s' % (D, D, cmd)],
                          input=buf.getvalue(), capture_output=True).stdout.decode(errors='replace')


def netlist_devices(text):
    """Devices of a flat Spectre netlist written by the schematic netlister, in the canonical form of draft.py."""
    text = text.replace(chr(92) + '\n', ' ')
    out = []
    u = lambda v: float(re.match(r'[-\d.eE]+', v)[0]) * {'n': 1, 'u': 1000, 'p': 1e-3}.get(v[-1], 1e9)
    for line in text.split('\n'):
        m = re.match(r'\s*(\S+) \((.*?)\) (gpdk090_[np]mos1v(?:_hvt)?|resistor|capacitor)(.*)', line)
        if not m:
            continue
        net = ['gnd!' if x == '0' else x.replace(chr(92), '') for x in m[2].split()]
        par = dict(kv.split('=', 1) for kv in m[4].split() if '=' in kv)
        val = lambda s: s.strip('()').split(')*(')
        if 'mos' in m[3]:
            mm = 1
            for q in val(par.get('m', '1')):
                mm *= int(float(q))
            out.append((m[3][8:].replace('mos1v', 'mos'), tuple(sorted((net[0], net[2]))), net[1], net[3], round(u(par['w'].strip('()'))), round(u(par['l'].strip('()'))), mm))
        else:
            v = par['r' if m[3] == 'resistor' else 'c']
            x = re.match(r'([-\d.eE+]+)([fpnumKk]?)', v)
            out.append(('res' if m[3] == 'resistor' else 'cap', tuple(sorted(net[:2])), '', '',
                        '%.4g' % (float(x[1]) * {'': 1, 'f': 1e-15, 'p': 1e-12, 'n': 1e-9, 'u': 1e-6, 'm': 1e-3, 'K': 1e3, 'k': 1e3}[x[2]]), '', 1))
    return sorted(out, key=str)


def main():
    text = sheets_all.text() + idac2.core()
    sheets = [f() for f in sheets_all.SHEETS + [si.idac_bias, si.idac_top, si.idac_bit] + sheets_gates.GATES]
    il = HEAD + ''.join(s.skill() for s in sheets) + 'exit()\n'
    ocn = "simulator('spectre)\n" + ''.join('design("%s" "%s" "schematic")\nprintf("NETLIST %s %%s\\n" createNetlist(?recreateAll t ?display nil))\n' % (LIB, s.name, s.name) for s in sheets) + 'exit()\n'
    r = ship({'build.il': il, 'net.ocn': ocn},
             'cd ~/cds_work; virtuoso -nograph -replay %s/build.il -log %s/build.log >/dev/null 2>&1; grep -E "^.o (CELL|NOCDF)|Error" %s/build.log; '
             'ocean -nograph < %s/net.ocn > %s/net.out 2>&1; grep NETLIST %s/net.out | grep -o "NETLIST .*" | while read k c f; do echo "@@ $c"; cat "$(dirname $f)/netlist"; done; '
             'du -sh ~/cds_work/%s; df -h / | tail -1' % (D, D, D, D, D, D, LIB))
    head, *parts = r.split('@@ ')
    print(head)
    ok = 0
    for part in parts:
        cell, body = part.split('\n', 1)
        got = netlist_devices(body)
        sheet = [s for s in sheets if s.name == cell][0]
        want = sheet.devices()
        extra, miss = [x for x in got if got.count(x) > want.count(x)], [x for x in want if want.count(x) > got.count(x)]
        ok += not (extra or miss)
        print('%-12s %3d devices from Cadence: %s' % (cell, len(got), 'MATCH' if not (extra or miss) else 'MISMATCH %s | %s' % (extra[:2], miss[:2])))
    print('%d of %d cells match; library %s' % (ok, len(sheets), parts[-1].strip().split('\n')[-2:] if parts else ''))


if __name__ == '__main__':
    main()
