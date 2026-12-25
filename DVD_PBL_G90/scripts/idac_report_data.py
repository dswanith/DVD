"""Raw IDAC data for the report: current against code at three corners, and the Monte Carlo per-run values."""
import json, os, subprocess, sys
import numpy as np
import g90
from g90 import *
import idac

g90.REMOTE = '/dev/shm/dvd_pbl_g90'
for cn in ('TT', 'SS', 'FF'):
    c, i = idac.codes(cn, 15e3, 'idr_codes_' + cn)
    np.savetxt(os.path.join(ROOT, 'results', 'idac_codes_%s.csv' % cn), np.c_[c, i * 1e6], delimiter=',',
               header='code,current_uA', comments='')
    print(cn, 'codes done', flush=True)
