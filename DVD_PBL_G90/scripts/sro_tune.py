"""Second sizing pass: more fine gain (K_VCO) and more speed at the slow corner (lighter ring load)."""
import sro
from sro import *
base_inv = sro.inv


def lighter(name='inv', wn=0.5, wp=1.0):
    # tap buffers only (the default 'inv' cell) are halved; other inverters unchanged
    return base_inv(name, wn * 0.5, wp * 0.5) if name == 'inv' else base_inv(name, wn, wp)


sro.inv = lighter
sro.S.update(r=0.25, rdeg=30e3, wnf=4.0, mbase=14, wband=1.2)
for cn, code, vc in (('TT', 12, 0.3), ('TT', 12, 0.9), ('TT', 8, 0.6), ('SS', 31, 0.54), ('SS', 31, 0.81), ('FF', 0, 0.66), ('FF', 0, 0.385)):
    r = point(cn, code, vc, 'sro_tune_%s_%d_%d' % (cn, code, vc * 100))
    print('%s code=%2d vc=%.2f f=%.3f GHz ck=%.3f duty=%.3f swing=%.2f' % (cn, code, vc, r['f'] / 1e9, r['fck'] / 1e9, r['duty'], r['swing']), flush=True)
