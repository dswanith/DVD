"""Slow-corner headroom: wider current sources/switches (same current ratios), or a wider ring."""
import sro
from sro import *
base = dict(sro.S)
for label, upd in (('wide_sources', dict(wu=2.4, msw=2.0)), ('wide_ring', dict(wu=2.4, msw=2.0, wn=1.3, wp=2.6))):
    sro.S.clear(); sro.S.update(base); sro.S.update(upd)
    for cn, code, vc in (('SS', 31, 0.54), ('FF', 0, 0.66), ('TT', 8, 0.3), ('TT', 8, 0.9)):
        r = point(cn, code, vc, 'sro_t3_%s_%s_%d' % (label, cn, vc * 100))
        print(label, '%s code=%d vc=%.2f f=%.3f GHz duty=%.3f' % (cn, code, vc, r['f'] / 1e9, r['duty']), flush=True)
