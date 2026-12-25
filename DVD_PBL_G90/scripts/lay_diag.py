"""Layout + Assura DRC/LVS of the new transistor-only diagram cells, using the generator in layout.py."""
import layout
from gen_sch import parse_cells
import diag

layout.ALL.update({c['name']: c for c in parse_cells(diag.vic() + diag.s_idac())})
names = ['vic', 's_idac']
layout.push(names)
print(layout.ssh('source ~/.bashrc >/dev/null 2>&1; cd cds_work; virtuoso -nograph -replay %s/draw.il -log %s/draw.log '
                 '>/dev/null 2>&1; grep -E "^.o DREW|^.e " %s/draw.log | head' % ((layout.W2,) * 3)).stdout)
for n in names:
    r = layout.ssh('source ~/.bashrc >/dev/null 2>&1; cd %s; for k in drc lvs; do assura %s_$k.rsf > %s_$k.out 2>&1; done; '
                   'echo "%s: DRC rules violated $(grep -c "^Rule No" %s_drc/%s_drc.err)"; sed -n 3,8p %s_lvs/%s_lvs.csm'
                   % (layout.W2, n, n, n, n, n, n, n))
    print(r.stdout)
