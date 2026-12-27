"""Logic drawings of idac_ctrl.v and idac_err_dec.v, drawn from the Verilog: controller, error decoder, one-bit slices.
Every symbol used has a transistor schematic (sheets_gates.py) or a slice drawn here from those gates."""
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from g90 import ROOT

plt.rcParams['font.family'] = 'Arial'
OUT = os.path.join(ROOT, 'schematics')


class L:
    def __init__(self, w, h, title):
        self.f, self.a = plt.subplots(figsize=(w / 10, h / 10))
        self.a.set(xlim=(0, w), ylim=(0, h), aspect='equal')
        self.a.axis('off')
        self.a.text(1, h - 2.5, title, fontsize=11, weight='bold')

    def line(self, *p, bus=None, c='k'):
        self.a.plot([q[0] for q in p], [q[1] for q in p], color=c, lw=2.0 if bus else 1.0, solid_capstyle='projecting', solid_joinstyle='miter')
        if bus:
            (x0, y0), (x1, y1) = max(zip(p, p[1:]), key=lambda s: abs(s[0][0] - s[1][0]) + abs(s[0][1] - s[1][1]))
            x, y = (x0 + x1) / 2, (y0 + y1) / 2
            self.a.plot([x - .6, x + .6], [y - .9, y + .9], 'k', lw=0.9)
            self.a.text(x + .7, y + .7, str(bus), fontsize=6.5)

    def dot(self, *q):
        for x, y in q:
            self.a.plot(x, y, 'ko', ms=3.2)

    def t(self, x, y, s, fs=7.5, ha='left', **k):
        self.a.text(x, y, s, fontsize=fs, ha=ha, va='center', **k)

    def pin(self, x, y, s, out=False):
        k = 1 if out else -1
        self.a.add_patch(plt.Polygon([(x, y - .7), (x + 1.6 * k * (1 if out else 1), y - .7), (x + 2.4 * k, y), (x + 1.6 * k, y + .7), (x, y + .7)] if out else
                                     [(x - 2.4, y - .7), (x - .8, y - .7), (x, y), (x - .8, y + .7), (x - 2.4, y + .7)], fc='#c00000', ec='#c00000'))
        self.t(x + (3 if out else -3), y, s, ha='left' if out else 'right', color='#c00000')

    def ff(self, x, y, name, n=None, en=False):
        """Flip-flop, D at (x, y), Q at (x + 6, y); clock mark at the bottom; reset bubble below."""
        self.a.add_patch(plt.Rectangle((x, y - 5), 6, 7, fill=False, lw=1.1))
        self.a.plot([x, x + 1, x], [y - 3.8, y - 3.1, y - 2.4], 'k', lw=.9)
        self.t(x + .5, y, 'D', 6.5); self.t(x + 5.5, y, 'Q', 6.5, 'right')
        self.a.add_patch(plt.Circle((x + 3, y - 5.4), .4, fill=False, lw=.9)); self.t(x + 3, y - 4.2, 'R', 6, 'center')
        self.t(x + 3, y + 3, name, 6.8, 'center', color='#1a4f8a')
        if en:
            self.t(x + .5, y - 1.5, 'E', 6)
        if n:
            self.t(x + 3, y - 1.5, 'x%d' % n, 6, 'center')

    def gate(self, kind, x, y, inv=False, h=4.0):
        """Two-input gate: inputs at (x, y +/- 1), output returned."""
        s, w = h / 4, 4.4
        th = np.linspace(-np.pi / 2, np.pi / 2, 40)
        if kind == 'and':
            X = [x, x + 2.2 * s] + list(x + 2.2 * s + 2 * s * np.cos(th)) + [x]
            Y = [y - 2 * s, y - 2 * s] + list(y + 2 * s * np.sin(th)) + [y + 2 * s]
            self.a.plot(X + [x], Y + [y - 2 * s], 'k', lw=1.1); e = x + 4.2 * s
        else:
            u = np.linspace(-1, 1, 40)
            self.a.plot(x + .9 * s * (1 - u ** 2) - .3, y + 2 * s * u, 'k', lw=1.1)
            if kind == 'xor':
                self.a.plot(x - .8 + .9 * s * (1 - u ** 2) - .3, y + 2 * s * u, 'k', lw=1.1)
            q = np.linspace(0, 1, 40)
            for k in (1, -1):
                self.a.plot(x - .3 + 4.6 * s * q, y + k * 2 * s * (1 - q ** 2.4), 'k', lw=1.1)
            e = x + 4.3 * s
        if inv:
            self.a.add_patch(plt.Circle((e + .45, y), .45, fill=False, lw=1)); e += .9
        return e

    def inv(self, x, y):
        self.a.plot([x, x, x + 3, x], [y - 1.6, y + 1.6, y, y - 1.6], 'k', lw=1.1)
        self.a.add_patch(plt.Circle((x + 3.45, y), .45, fill=False, lw=1))
        return x + 3.9

    def mux(self, x, y, h=8, labels=('1', '0'), sel=None):
        self.a.plot([x, x, x + 3, x + 3, x], [y - h / 2, y + h / 2, y + h / 2 - 1.3, y - h / 2 + 1.3, y - h / 2], 'k', lw=1.1)
        n = len(labels)
        ys = [y + h / 2 - h * (i + .5) / n for i in range(n)]
        for q, s in zip(ys, labels):
            self.t(x + .4, q, s, 6)
        if sel:
            self.line((x + 1.5, y - h / 2 + .6), (x + 1.5, y - h / 2 - 1.6)); self.t(x + 1.5, y - h / 2 - 2.6, sel, 6.5, 'center')
        return x + 3, ys

    def unit(self, x, y, w, h, s, sub=None):
        """Datapath unit; its one-bit slice is on the slice sheet."""
        self.a.add_patch(plt.Rectangle((x, y - h / 2), w, h, fill=False, lw=1.1))
        self.t(x + w / 2, y + (.9 if sub else 0), s, 8, 'center')
        if sub:
            self.t(x + w / 2, y - 1.3, sub, 6, 'center', color='#1a4f8a')

    def save(self, name):
        self.f.savefig(os.path.join(OUT, name), dpi=170, bbox_inches='tight', facecolor='white')
        plt.close(self.f)


def err_dec():
    s = L(150, 62, 'idac_err_dec: error decoder (combinational)')
    s.pin(6, 44, 'code[9:0]'); s.pin(6, 36, 'fcw[9:0]')
    s.line((6, 44), (14, 44), bus=10); s.line((6, 36), (14, 36), bus=10)
    s.unit(14, 40, 10, 14, 'A - B', 'slice 1')
    s.line((24, 40), (36, 40), bus=11); s.t(25, 42, 'err')
    s.line((30, 40), (30, 57), (136, 57), bus=11); s.pin(136, 57, 'err[10:0]', True); s.dot((30, 40))
    s.line((33, 40), (33, 29), (118, 29)); s.dot((33, 40)); s.t(35, 30.3, 'sign = err[10]  (1 = VCO fast)', 6.5)
    s.line((41, 29), (41, 33)); s.dot((41, 29))
    s.unit(36, 40, 10, 14, '| err |', 'slice 2')
    s.line((46, 40), (56, 40), bus=10); s.t(47, 42, 'mag')
    # gain: x1, x0.75, x0.5, x1.25
    s.dot((56, 40)); s.line((56, 40), (56, 51), (74, 51)); s.line((56, 49), (62, 49)) if False else None
    s.unit(61, 45.5, 8, 3.4, 'm - m/4'); s.unit(61, 40, 8, 3.4, '(m+1)/2'); s.unit(61, 34.5, 8, 3.4, 'm + m/4')
    s.line((56, 45.5), (61, 45.5)); s.dot((56, 45.5)); s.line((56, 40), (61, 40)); s.line((56, 40), (56, 34.5), (61, 34.5))
    x, ys = s.mux(74, 42.75, 22, ('0', '1', '2', '3'))
    for yy, u in zip(ys, (51, 45.5, 40, 34.5)):
        s.line((69 if u != 51 else 72, u), (74, u))
    s.line((75.5, 32.4), (75.5, 24)); s.pin(6, 24, 'gain_sel[1:0]'); s.line((6, 24), (75.5, 24), bus=2)
    s.line((77, 42.75), (86, 42.75), bus=11); s.t(78, 44.7, 'sm')
    # clip at 31
    s.unit(86, 47, 9, 5, '> 31', 'OR of sm[10:5]'); s.dot((82, 42.75)); s.line((82, 42.75), (82, 47), (86, 47))
    x, ys = s.mux(100, 40.75, 8, ('1', '0'))
    s.t(97.6, 45.2, '31', 7, 'right'); s.line((98, 42.75), (100, 42.75)); s.line((98, 42.75), (98, 45.2)); s.line((86, 42.75), (92, 42.75), (92, 38.75), (100, 38.75), bus=5)
    s.line((95, 47), (101.5, 47), (101.5, 44.2)); s.line((101.5, 47), (101.5, 51), (136, 51)); s.dot((101.5, 47)); s.pin(136, 51, 'clip', True)
    # dead zone
    s.dot((52, 40)); s.line((52, 40), (52, 17), (60, 17), bus=10); s.pin(6, 13, 'dz_lsb[1:0]'); s.line((6, 13), (60, 13), bus=2)
    s.unit(60, 15, 10, 8, 'A <= B', 'compare'); s.line((70, 15), (136, 15)); s.t(72, 16.6, 'in_dz'); s.pin(136, 15, 'in_dz', True)
    e = s.gate('and', 108, 39.75)
    s.line((103, 40.75), (108, 40.75), bus=5); s.line((106, 38.75), (108, 38.75)); s.a.add_patch(plt.Circle((107.5, 38.75), .4, fc='w', ec='k', zorder=5)); s.line((106, 38.75), (106, 15)); s.dot((106, 15)); s.t(107.4, 42.8, 'x5', 6)
    # polarity
    s.pin(6, 6, 'pol_inv'); s.line((6, 6), (112, 6), (112, 27), (118, 27)); e2 = s.gate('xor', 118, 28)
    s.line((e, 39.75), (128, 39.75), bus=5); s.dot((116, 39.75)); s.t(e + .5, 41.4, 'm_out')
    g = s.gate('and', 128, 40.75); s.line((e2, 28), (125, 28)); s.line((125, 28), (125, 41.75), (128, 41.75)); s.a.add_patch(plt.Circle((127.5, 41.75), .4, fc='w', ec='k', zorder=5))
    s.line((g, 40.75), (140, 40.75), bus=5); s.pin(140, 40.75, 'up_mag[4:0]', True); s.t(128, 43.8, 'x5', 6)
    g = s.gate('and', 128, 27); s.dot((125, 28)); s.line((125, 28), (128, 28)); s.line((116, 39.75), (116, 23), (127, 23), (127, 26), (128, 26), bus=5)
    s.line((g, 27), (140, 27), bus=5); s.pin(140, 27, 'dn_mag[4:0]', True); s.t(128, 30.2, 'x5', 6)
    s.save('logic_idac_err_dec.png')


def ctrl():
    s = L(178, 122, 'idac_ctrl: controller, register level (all flip-flops: clk rising edge, reset by rstn)')
    Y = 112
    # reset synchroniser
    s.t(8, Y + 2.2, '1'); s.line((8, Y), (12, Y)); s.ff(12, Y, 'rst_sy0'); s.line((18, Y), (24, Y)); s.ff(24, Y, 'rst_sy1'); s.line((30, Y), (38, Y)); s.t(39, Y, 'rstn (to every flip-flop)', 7)
    s.pin(6, 104, 'rst_n'); s.line((6, 104), (27, 104), (27, 106.2)); s.line((15, 104), (15, 106.2)); s.dot((15, 104))
    # control synchronisers
    for i, (n, q) in enumerate((('fll_en_a', 'en_sy'), ('bias_on_a', 'bias_sy'), ('force_en_a', 'frc_sy'))):
        y = 94 - 12 * i
        s.pin(6, y, n); s.line((6, y), (12, y)); s.ff(12, y, q + '0'); s.line((18, y), (24, y)); s.ff(24, y, q + '1'); s.line((30, y), (36, y))
        s.t(31, y + 1.4, ('fll_en_s', 'bias_s', 'frc_s')[i], 6.5)
    # bias request, enable, settle counter
    s.line((36, 94), (36, 86), (46, 86)); e = s.gate('or', 46, 85, h=5); s.line((36, 82), (36, 84), (46, 84)); s.line((36, 70), (40, 70), (40, 85), (46.3, 85)); s.t(46, 88.4, 'bias_req', 6.5)
    e = s.gate('or', 55, 84); s.line((51.4, 85), (55, 85)); s.t(53.6, 80.6, 'any up/dn bit', 6.2, 'right'); s.line((54, 80.6), (54, 83), (55, 83))
    s.line((e, 84), (64, 84)); s.ff(64, 84, 'idac_en'); s.line((70, 84), (112, 84)); s.pin(168, 98, 'idac_en', True); s.line((74, 84), (74, 98), (168, 98)); s.dot((74, 84))
    s.unit(80, 77, 13, 7, '8-bit counter', 'bias_cnt: +1 per upd'); s.line((74, 84), (74, 77), (80, 77)); s.line((93, 77), (97, 77)); s.unit(97, 77, 8, 5, '= 31'); s.line((105, 77), (110, 77)); s.ff(110, 77, 'bias_rdy')
    s.line((116, 77), (120, 77)); s.pin(168, 92, 'bias_rdy', True); s.line((120, 77), (120, 92), (168, 92)); s.dot((120, 77)); s.t(75, 72, 'cleared while idac_en is low', 6)
    # activation gates
    s.line((120, 77), (120, 62)); s.line((36, 70), (36, 62), (124, 62)) if False else None
    e = s.gate('and', 126, 71.2, h=5); s.line((120, 72), (126, 72)); s.dot((120, 72)); s.line((112, 84), (122, 84), (122, 71), (126, 71)); s.line((40, 70), (126, 70)); s.dot((40, 70))
    s.line((e, 71.2), (136, 71.2)); s.t(131.8, 72.6, 'frc_act', 6.5)
    s.t(126, 75, 'force only while the bias is on (Rev 3 fix)', 6.3, color='#a03020')
    e = s.gate('and', 126, 61, h=5); s.line((120, 62), (126, 62)); s.line((36, 94), (44, 94), (44, 61), (126, 61)); s.dot((36, 94)); s.line((48, 70), (48, 59.8), (125, 59.8)); s.dot((48, 70)); s.a.add_patch(plt.Circle((125.5, 59.8), .4, fc='w', ec='k', zorder=5))
    s.line((e, 61), (138, 61)); s.t(131.2, 57, 'run_req', 6.5)
    s.unit(138, 61, 11, 6, 'skip counter', 'skip_cnt >= 1'); s.line((149, 61), (152, 61)); s.t(149.3, 66, 'act_now', 6.5); s.ff(154, 61, 'active'); s.line((152, 61), (154, 61)); s.line((160, 61), (168, 61)); s.pin(168, 61, 'active', True)
    # configuration registers and decoder
    for i, (n, w) in enumerate((('fcw', 10), ('gain_sel', 2), ('dz_lsb', 2), ('pol_inv', 1))):
        y = 48 - 10 * i
        s.pin(6, y, n); s.line((6, y), (14, y), bus=w if w > 1 else None); s.ff(14, y, n.split('_')[0] + '_r', w, en=True); s.line((20, y), (34, y), bus=w if w > 1 else None)
    s.line((44, 61), (44, 55), (10, 55)); s.dot((44, 61)); s.line((10, 55), (10, 16.5)); s.t(11, 56.4, 'E = not fll_en_s: settings are frozen while the loop runs', 6.3)
    for i in range(4):
        s.line((10, 46.5 - 10 * i), (14, 46.5 - 10 * i)); s.dot((10, 46.5 - 10 * i)) if i < 3 else None
    s.pin(6, 8, 'code[9:0]'); s.line((6, 8), (38, 8), (38, 12)) ; s.t(30, 9.6, '10', 6.5)
    s.unit(34, 31, 14, 38, 'idac_err_dec', 'sheet 2')
    s.pin(58, 17, 'code_vld'); s.line((58, 17), (58, 39), (60, 39)); s.line((58, 29), (60, 29)); s.dot((58, 29))
    g1 = s.gate('and', 60, 40); g2 = s.gate('and', 60, 30); s.line((48, 41), (60, 41), bus=5); s.t(49, 43, 'd_up'); s.line((48, 31), (60, 31), bus=5); s.t(49, 33, 'd_dn'); s.t(61, 43.2, 'x5', 6); s.t(61, 33.2, 'x5', 6)
    # hold between updates, then zero at once when not active, then the force value, then the output register
    m1, y1 = s.mux(70, 38, 8, ('upd', 'hold')); m2, y2 = s.mux(70, 28, 8, ('upd', 'hold')); s.line((g1, 40), (70, 40), bus=5); s.line((g2, 30), (70, 30), bus=5)
    h1 = s.gate('and', 81, 37); h2 = s.gate('and', 81, 27); s.line((m1, 38), (81, 38), bus=5); s.line((m2, 28), (81, 28), bus=5); s.t(82, 40.2, 'x5', 6); s.t(82, 30.2, 'x5', 6)
    s.line((152, 61), (152, 20), (78, 20), (78, 36), (81, 36)); s.line((78, 26), (81, 26)); s.dot((78, 26), (152, 61)); s.t(80, 21.4, 'act_now', 6.5)
    n1, z1 = s.mux(96, 39, 8, ('1', '0')); n2, z2 = s.mux(96, 29, 8, ('1', '0'))
    s.line((h1, 37), (96, 37), bus=5); s.line((h2, 27), (96, 27), bus=5)
    s.t(94.5, 43.6, 'force value: up', 6.3, 'right'); s.line((93, 42.6), (93, z1[0]), (96, z1[0])); s.t(94.5, 33.3, 'dn', 6.3, 'right'); s.line((95, 33), (95, z2[0]), (96, z2[0]))
    s.line((136, 71.2), (136, 50), (97.5, 50), (97.5, 42.6)); s.t(100, 51.4, 'frc_act', 6.5); s.line((97.5, 35.6), (97.5, 32.6))
    s.ff(112, 39, 'up', 5); s.ff(112, 29, 'dn', 5); s.line((n1, 39), (112, 39), bus=5); s.line((n2, 29), (112, 29), bus=5)
    s.line((118, 39), (168, 39), bus=5); s.pin(168, 39, 'up[4:0]', True); s.line((118, 29), (168, 29), bus=5); s.pin(168, 29, 'dn[4:0]', True)
    s.line((124, 39), (124, 46), (67, 46), (67, y1[1]), (70, y1[1])); s.dot((124, 39)); s.line((126, 29), (126, 23), (67, 23), (67, y2[1]), (70, y2[1])); s.dot((126, 29))
    s.t(112, 14, 'up and dn go straight from flip-flops to the DAC switches', 6.5, 'center', color='#1a4f8a')
    # monitor
    s.unit(136, 12, 18, 8, 'stuck detector', '8 updates, same sign'); s.line((132, 39), (132, 13.5), (136, 13.5)); s.dot((132, 39)); s.line((130, 29), (130, 10.5), (136, 10.5)); s.dot((130, 29)); s.line((154, 12), (168, 12)); s.pin(168, 12, 'st_stuck', True)
    s.t(40, 5, 'Also registered on every update: st_err, st_dz, st_clip, st_vld, st_upd, idle (not drawn).', 6.5)
    s.save('logic_idac_ctrl.png')


def slices():
    s = L(150, 78, 'One-bit slices, from the gates g_xor2, g_mux2, g_nand2, g_nor2, g_inv')
    # subtractor bit: a + not b + c, carry through a multiplexer
    s.t(4, 70, '1  Subtractor bit  (A - B = A + not B + 1)', 8.5, weight='bold')
    s.pin(10, 62, 'a'); s.pin(10, 56, 'b'); s.pin(10, 48, 'carry in')
    e = s.inv(14, 56); s.line((10, 56), (14, 56)); s.line((e, 56), (24, 56), (24, 60), (28, 60)); s.line((10, 62), (28, 62)); x = s.gate('xor', 28, 61)
    s.line((x, 61), (44, 61)); s.dot((38, 61)); s.t(34, 62.4, 'p', 7); y = s.gate('xor', 44, 60); s.line((44, 59), (41, 59), (41, 48)); s.dot((41, 48)); s.line((10, 48), (54, 48))
    s.line((y, 60), (64, 60)); s.pin(64, 60, 'diff', True)
    m, q = s.mux(54, 50, 8, ('0', '1')); s.line((54, q[1]), (54, 48)); s.line((20, 62), (20, q[0]), (54, q[0])); s.dot((20, 62)); s.line((38, 61), (38, 42), (55.5, 42), (55.5, 46.6)); s.line((m, 50), (64, 50)); s.pin(64, 50, 'carry out', True)
    # absolute value bit
    s.t(82, 70, '2  Absolute-value bit  (invert and add 1 when negative)', 8.5, weight='bold')
    s.pin(90, 62, 'err bit'); s.pin(90, 58, 'sign'); s.pin(90, 49, 'carry in')
    x = s.gate('xor', 100, 61); s.line((90, 62), (100, 62)); s.line((90, 58), (97, 58), (97, 60), (100, 60)); s.line((x, 61), (116, 61)); s.dot((110, 61))
    y = s.gate('xor', 116, 60); s.line((116, 59), (113, 59), (113, 49)); s.dot((113, 49)); s.line((y, 60), (132, 60)); s.pin(132, 60, 'mag bit', True)
    s.line((90, 49), (118, 49)); s.line((110, 61), (110, 51), (118, 51)); z = s.gate('and', 118, 50, inv=True); w = s.inv(125, 50); s.line((z, 50), (125, 50)); s.line((w, 50), (132, 50)); s.pin(132, 50, 'carry out', True)
    s.t(90, 45, 'first carry in = sign', 6.8)
    # gain mux bit, clip and gating
    s.t(4, 36, '3  Gain, clip and polarity for one output bit', 8.5, weight='bold')
    m, q = s.mux(20, 26, 6, ('0', '1')); s.pin(10, q[0], 'x1.00'); s.pin(10, q[1], 'x0.75'); s.line((10, q[0]), (20, q[0])); s.line((10, q[1]), (20, q[1]))
    m2, q2 = s.mux(20, 14, 6, ('0', '1')); s.pin(10, q2[0], 'x0.50'); s.pin(10, q2[1], 'x1.25'); s.line((10, q2[0]), (20, q2[0])); s.line((10, q2[1]), (20, q2[1]))
    m3, q3 = s.mux(32, 20, 6, ('0', '1')); s.line((m, 26), (28, 26), (28, q3[0]), (32, q3[0])); s.line((m2, 14), (28, 14), (28, q3[1]), (32, q3[1]))
    s.pin(10, 6, 'gain_sel[0]'); s.line((10, 6), (21.5, 6), (21.5, 11.6)); s.line((21.5, 6), (18, 6)); s.line((26, 6), (26, 21), (21.5, 21), (21.5, 23.6)); s.line((21.5, 6), (26, 6)); s.dot((21.5, 6))
    s.pin(10, 2, 'gain_sel[1]'); s.line((10, 2), (33.5, 2), (33.5, 17.6))
    s.line((m3, 20), (50, 20)); s.t(37, 21.6, 'sm bit', 6.8); g = s.gate('or', 50, 19); s.line((46, 14), (46, 18), (50, 18)); s.pin(46, 11, 'clip'); s.line((46, 11), (46, 14)); s.t(50, 23, 'any clip sets the bit to 1', 6.3)
    s.line((g, 19), (62, 19)); a = s.gate('and', 62, 18); s.line((58, 11), (58, 17), (62, 17)); s.pin(58, 11, 'not in_dz'); s.line((a, 18), (76, 18)); s.dot((72, 18)); s.t(67, 20, 'm_out bit', 6.8)
    n = s.gate('and', 82, 24, inv=True); o = s.inv(90, 24); s.line((72, 18), (72, 25), (82, 25)); s.line((n, 24), (90, 24)); s.line((o, 24), (100, 24)); s.pin(100, 24, 'up bit', True)
    n = s.gate('and', 82, 12, inv=True); o = s.inv(90, 12); s.line((76, 18), (76, 13), (82, 13)); s.line((n, 12), (90, 12)); s.line((o, 12), (100, 12)); s.pin(100, 12, 'dn bit', True)
    s.pin(66, 4, 'src'); s.line((66, 4), (79, 4), (79, 11), (82, 11)) if False else None
    s.line((66, 4), (68, 4)); v = s.inv(68, 4); s.line((v, 4), (79, 4), (79, 11), (82, 11)); s.line((67, 4), (67, 1), (81, 1), (81, 8)) if False else None
    s.line((66.5, 4), (66.5, 7.5), (80, 7.5), (80, 23), (82, 23)); s.dot((66.5, 4))
    s.t(112, 26, 'src = not (sign xor pol_inv):\n1 = source (up), 0 = sink (dn).\nOnly one of the two can be 1,\nso up and dn are never on together.', 7.2, va='center') if False else s.a.text(112, 20, 'src = not sign, xor pol_inv:\n1 = source (up), 0 = sink (dn).\nOnly one of them can be 1, so\nup and dn are never on together.', fontsize=7.2)
    s.save('logic_idac_slices.png')


def counters():
    s = L(150, 80, 'Counter, comparator and stuck detector, from the same gates')
    s.t(4, 72, '4  Counter bit k  (bias counter, skip counter, stuck counter)', 8.5, weight='bold')
    s.pin(10, 60, 'count'); s.line((10, 60), (22, 60)); x = s.gate('xor', 22, 61); s.t(9, 64.6, 'q (bit k)', 6.8, 'right'); s.line((10, 64.6), (18, 64.6), (18, 62), (22, 62))
    s.line((x, 61), (32, 61)); a = s.gate('and', 32, 60); s.pin(28, 55, 'clear_n'); s.line((28, 55), (30, 55), (30, 59), (32, 59)); s.line((a, 60), (42, 60)); s.ff(42, 60, 'bit k'); s.line((48, 60), (62, 60)); s.pin(62, 60, 'q', True)
    s.dot((54, 60)); s.line((54, 60), (54, 67.5), (14, 67.5), (14, 64.6)); s.dot((14, 64.6))
    n = s.gate('and', 32, 47, inv=True); v = s.inv(40, 47); s.line((n, 47), (40, 47)); s.line((16, 60), (16, 46), (32, 46)); s.dot((16, 60)); s.line((54, 60), (54, 51.5), (28, 51.5), (28, 48), (32, 48)); s.line((v, 47), (62, 47)); s.pin(62, 47, 'count to bit k+1', True)
    s.t(4, 40, 'bit 0 counts when upd = 1 and the end value is not reached', 6.8)
    s.t(86, 72, '5  Comparator bit  (A > B, from bit 0 up)', 8.5, weight='bold')
    s.pin(96, 62, 'A bit'); s.pin(96, 56, 'B bit'); s.pin(96, 48, 'greater so far'); x = s.gate('xor', 104, 59)
    s.line((96, 62), (102, 62), (102, 60), (104, 60)); s.line((96, 56), (102, 56), (102, 58), (104, 58)); m, q = s.mux(120, 50, 8, ('1', '0'))
    s.line((99, 62), (99, 52), (120, 52)); s.dot((99, 62)); s.line((96, 48), (120, 48)); s.line((x, 59), (121.5, 59), (121.5, 53.4)); s.line((m, 50), (132, 50)); s.pin(132, 50, 'greater', True)
    s.t(86, 40, 'bits differ: A decides; equal: keep the lower result. in_dz = not (mag > dz_lsb)', 6.8)
    s.t(4, 32, '6  Stuck detector', 8.5, weight='bold')
    s.pin(14, 25, 'any up bit'); s.pin(14, 15, 'any dn bit'); s.line((14, 25), (24, 25)); s.line((14, 15), (24, 15)); s.ff(24, 25, 'last_up'); s.ff(24, 15, 'last_dn')
    a1 = s.gate('and', 40, 26, inv=True); a2 = s.gate('and', 40, 14, inv=True); s.line((30, 25), (40, 25)); s.line((20, 25), (20, 29), (37, 29), (37, 27), (40, 27)); s.dot((20, 25)); s.line((30, 15), (40, 15)); s.line((20, 15), (20, 7.5), (37, 7.5), (37, 13), (40, 13)); s.dot((20, 15))
    o = s.gate('and', 54, 20, inv=True); s.line((a1, 26), (50, 26), (50, 21), (54, 21)); s.line((a2, 14), (50, 14), (50, 19), (54, 19)); s.line((o, 20), (68, 20)); s.t(59.6, 21.8, 'same sign', 6.5)
    s.unit(68, 20, 14, 8, '8-bit counter', 'bit: drawing 4'); s.t(75, 14, 'back to 1 when the sign changes', 6.3, 'center'); s.line((82, 20), (90, 20)); s.unit(90, 20, 10, 6, '>= 8', 'NOR + INV of bits 3 to 7'); s.line((100, 20), (108, 20)); s.ff(108, 20, 'st_stuck'); s.line((114, 20), (124, 20)); s.pin(124, 20, 'st_stuck', True)
    s.save('logic_idac_counters.png')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    err_dec(); ctrl(); slices(); counters()
    print('drawn')
