"""Export every schematic of DVD_PBL_FINAL from Virtuoso as a white-background picture (Cadence hiExportImage)."""
import io, os, subprocess, sys, tarfile
from PIL import Image
from g90 import *
CELLS = 'idac_bit idac_bias idac_top stage sro_v tspc2 div32 ring7 saff loop_filter s_idac sspd_iq vic ref_buf pg g_inv g_nand2 g_nor2 g_xor2 g_mux2 g_dffr'.split()
BIG = {'idac_top': 3.0, 'sro_v': 2.2, 'div32': 2.6, 'ring7': 2.4, 'pg': 2.4, 'idac_bias': 2.0, 'saff': 2.0, 'sspd_iq': 2.0, 'g_dffr': 2.2}
F = '/dev/shm/dvd_pbl_g90/final'
if __name__ == '__main__':
    cells = sys.argv[1:] or CELLS
    il = ''
    for c in cells:
        il += ('w = geOpen(?lib "DVD_PBL_FINAL" ?cell "%s" ?view "schematic" ?mode "r")\nhiResizeWindow(w list(10:40 1270:720))\nschZoomFit(1.0 0.98)\n'
               'hiExportImage(?window w ?fileName "%s/sch_%s.png" ?fileType "png" ?exportRegion \'entireDesign ?scaleFactor %g ?bgColor "white" ?bgType \'solid)\n'
               'hiExportImage(?window w ?fileName "%s/bw_%s.png" ?fileType "png" ?exportRegion \'entireDesign ?scaleFactor %g ?bgColor "white" ?bgType \'solid ?colorType \'biColor ?fgColor "black")\n'
               'hiCloseWindow(w)\n') % (c, F, c, BIG.get(c, 1.6), F, c, BIG.get(c, 1.6))
    il += 'w = geOpen(?lib "DVD_PBL_FINAL" ?cell "stage" ?view "schematic" ?mode "r")\nprintf("SHOT%s\\n" "READY")\n'
    r = subprocess.run(['ssh'] + OPT + [VM, 'cat > %s/exp.il; rm -f %s/*.png; cd ~/dvd_pbl_g90; bash shot.sh exp "stage schematic" %s/exp.il >/dev/null 2>&1; '
                       'grep "^.e" dvdshot_exp.log >&2; cd %s; tar cf - *.png' % (F, F, F, F)], input=il.encode(), capture_output=True)
    print(r.stderr.decode()[-600:])
    out = os.path.join(ROOT, 'schematics')
    os.makedirs(out, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(r.stdout)) as tf:
        for m in tf.getmembers():
            im = Image.open(io.BytesIO(tf.extractfile(m).read())).convert('RGB')
            # the tool's yellow, orange and cyan text is unreadable on white: darken those colours, nothing else
            A = np.asarray(im).copy()
            for lo, hi, new in (((200, 200, 0), (256, 256, 130), (120, 105, 0)), ((200, 100, 0), (256, 200, 100), (165, 75, 0)),
                                ((0, 140, 200), (120, 230, 256), (0, 80, 170)), ((0, 150, 0), (90, 256, 150), (0, 110, 40))):
                k = ((A >= lo) & (A < hi)).all(axis=2)
                A[k] = new
            im = Image.fromarray(A)
            im.save(os.path.join(out, m.name))
            print(m.name, im.size)
