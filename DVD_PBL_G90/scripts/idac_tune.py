"""SS-corner compliance versus cascode-bias resistor."""
import numpy as np
from idac import *
for rb in (9e3, 11e3, 15e3, 17e3):
    worst = []
    for code in (31, 1, -1, -31):
        pl = run('idac_tune_%d_%d' % (rb / 1e3, code + 40), tb('SS', rb, 'sw dc param=vout start=0.2 stop=1.0 step=0.05\n', code))[0]
        x = [k for k in pl if k != 'VOUT:p'][0]
        v, cur = pl[x], np.abs(pl['VOUT:p'])
        vo = 0.54          # mid-rail of the 1.08 V slow supply
        mid = np.interp(vo, v, cur)
        sel = (v > 0.299) & (v < 0.81)
        worst.append((code, round(float(np.abs(cur / mid - 1)[sel].max() * 100), 1), round(float(mid * 1e6 / abs(code)), 1)))
    print('rbias=%gk (code, worst %% in 0.3-0.8 V, uA/LSB):' % (rb / 1e3), worst, flush=True)
