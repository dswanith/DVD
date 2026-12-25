"""Phase 2 deck: starts from the phase 1 file (keeps the college background and look), replaces its content."""
import copy, io, os
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = r'C:\Users\Swanith D\Documents\DVD_PBL\DVD_PBL_G90'
SRC = os.path.join(ROOT, 'Phase2', 'phase1_copy.pptx')
OUT = os.path.join(ROOT, 'Phase2', 'IDAC_PBL_Phase2.pptx')
FIG = os.path.join(ROOT, 'IDAC_report', 'fig')
RED, GREY, INK, NAVY = RGBColor(0xC0, 0, 0), RGBColor(0x55, 0x5B, 0x66), RGBColor(0x1A, 0x1A, 0x1A), RGBColor(0x00, 0x20, 0x60)

prs = Presentation(SRC)
bg_blob = [s for s in prs.slides[0].shapes if s.name == 'Picture 1'][0].image.blob
blank = prs.slides[0].slide_layout

# keep slide 1 (title), drop the rest
ids = prs.slides._sldIdLst
for sid in list(ids)[1:]:
    prs.part.drop_rel(sid.rId)
    ids.remove(sid)

title_slide = prs.slides[0]
for sh in title_slide.shapes:
    if sh.name == 'TextBox 4':
        sh.text_frame.paragraphs[0].runs[0].text = 'Digital VLSI Design  |  Project Based Learning  |  Phase 2: Implementation and Results'
        for r in sh.text_frame.paragraphs[0].runs[1:]:
            r.text = ''
notes = title_slide.notes_slide.notes_text_frame
notes.text = ('Good morning. In Phase 1 we showed what the IDAC and its controller are and how we planned to build them. '
              'This is Phase 2: what we actually built, how we checked it, and what the numbers are.')

state = {'n': 1}


def new_slide(title, note):
    s = prs.slides.add_slide(blank)
    state['n'] += 1
    s.shapes.add_picture(io.BytesIO(bg_blob), 0, 0, prs.slide_width, prs.slide_height)
    tb = s.shapes.add_textbox(Inches(1.94), Inches(0.39), Inches(5.56), Inches(0.67))
    tb.name = 'Title'
    tf = tb.text_frame
    tf.margin_left = tf.margin_right = 0
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = title
    r.font.name, r.font.size, r.font.bold, r.font.color.rgb = 'Calibri', Pt(30), True, RED
    n = s.shapes.add_textbox(Inches(9.0), Inches(5.15), Inches(0.5), Inches(0.29))
    n.name = 'Slide number'
    q = n.text_frame.paragraphs[0]
    q.alignment = PP_ALIGN.RIGHT
    rr = q.add_run()
    rr.text = str(state['n'])
    rr.font.name, rr.font.size, rr.font.color.rgb = 'Calibri', Pt(11), GREY
    s.notes_slide.notes_text_frame.text = note
    return s


def text(s, x, y, w, h, paras, size=14, name='Text'):
    """paras: list of (heading or None, body) pairs or plain strings; heading is bold."""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    first = True
    for item in paras:
        head, body = item if isinstance(item, tuple) else (None, item)
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_after = Pt(5)
        if head:
            r = p.add_run()
            r.text = head + ' '
            r.font.name, r.font.size, r.font.bold, r.font.color.rgb = 'Times New Roman', Pt(size), True, INK
        r = p.add_run()
        r.text = body
        r.font.name, r.font.size, r.font.color.rgb = 'Times New Roman', Pt(size), INK
    return tb


def caption(s, x, y, w, t):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(0.25))
    tb.name = 'Caption'
    p = tb.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = t
    r.font.name, r.font.size, r.font.italic, r.font.color.rgb = 'Arial', Pt(10), True, GREY


def pic(s, rel, x, y, w=None, h=None, root=ROOT):
    path = rel if os.path.isabs(rel) else os.path.join(root, rel)
    return s.shapes.add_picture(path, Inches(x), Inches(y), Inches(w) if w else None, Inches(h) if h else None)


def fit(s, rel, x, y, w, h, root=ROOT):
    from PIL import Image
    path = rel if os.path.isabs(rel) else os.path.join(root, rel)
    iw, ih = Image.open(path).size
    k = min(w / iw, h / ih)
    pw, ph = iw * k, ih * k
    return s.shapes.add_picture(path, Inches(x + (w - pw) / 2), Inches(y + (h - ph) / 2), Inches(pw), Inches(ph))


def table(s, x, y, w, rows, widths, size=12, row_h=0.3, bad=()):
    gt = s.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(row_h * len(rows)))
    gt.name = 'Table'
    t = gt.table
    for j, cw in enumerate(widths):
        t.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        t.rows[i].height = Inches(row_h)
        for j, val in enumerate(row):
            c = t.cell(i, j)
            c.margin_top = c.margin_bottom = Inches(0.03)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.fill.solid()
            c.fill.fore_color.rgb = NAVY if i == 0 else (RGBColor(0xF2, 0xF2, 0xF2) if i % 2 else RGBColor(0xFF, 0xFF, 0xFF))
            p = c.text_frame.paragraphs[0]
            r = p.add_run()
            r.text = val
            r.font.name, r.font.size = 'Arial', Pt(size)
            r.font.bold = i == 0 or j == 0
            r.font.color.rgb = RGBColor(255, 255, 255) if i == 0 else (RED if (i, j) in bad else INK)
    return gt


# ---------------------------------------------------------------- 2
s = new_slide('What Phase 2 Covers',
              'In Phase 1 we planned ten weeks of work. This table is the plan against what is finished. Everything in the first '
              'five rows is done. The last row, the full layout of the DAC, is the one thing we did not finish.')
table(s, 0.5, 1.3, 9.0, [
    ['Phase 1 plan', 'State', 'What was produced'],
    ['Model the loop first', 'Done', 'Loop model; closed loop re-run with transistors'],
    ['Design the IDAC circuit', 'Done', 'Bias, unit cells, switch drivers, full 5-bit + sign DAC'],
    ['Write the controller', 'Done', 'Verilog controller and error decoder, one register stage'],
    ['Test: codes, glitch, leakage, corners, Monte Carlo', 'Done', 'All run; some targets missed (slides 8 to 11)'],
    ['Close the loop and check lock', 'Done', 'Locks at all three corners with the transistor DAC'],
    ['Virtuoso schematics, hand-over', 'Done', '5 schematics drawn with wires; checked by netlisting back'],
    ['Layout of the full DAC', 'Not done', '4 DAC cells laid out; bias part and top level not'],
], [3.3, 1.0, 4.7], size=12, row_h=0.4, bad=((7, 1),))

# ---------------------------------------------------------------- 3
s = new_slide('Changes from Phase 1',
              'Two things changed from the Phase 1 plan. The lab computer has the 90 nanometre kit, not the 45 nanometre one, so '
              'everything was redone in 90 nanometres at 1.2 volts. The controller code was taken as given, so our work on it was '
              'checking it and fitting it into the full chip flow.')
table(s, 0.5, 1.3, 9.0, [
    ['Item', 'Phase 1', 'Phase 2 (what we did)'],
    ['Technology', 'gpdk045, 1.0 V', 'gpdk090 (90 nm), 1.2 V, three corners'],
    ['Tools', 'Spectre, Virtuoso, Xcelium', 'Spectre, Virtuoso, Incisive, Assura; OpenROAD'],
    ['Digital flow', 'Genus synthesis', 'OpenROAD with sky130 (no 90 nm cells here)'],
    ['Controller', 'To be written', 'Given Verilog, verified and fitted by us'],
    ['Compliance window', '0.25 to 0.75 V', '0.3 to 0.9 V (25 to 75 % of 1.2 V)'],
    ['Reference currents', 'Not decided', 'Ideal 15 uA sources (not yet a circuit)'],
], [2.3, 2.7, 4.0], size=12, row_h=0.42)
text(s, 0.5, 4.4, 9.0, 0.6, [('Corners used:', 'typical (27 C, 1.2 V), slow (125 C, 1.08 V), fast (-40 C, 1.32 V).')], size=14)

# ---------------------------------------------------------------- 4
s = new_slide('Blocks in the Loop',
              'This is where our two blocks sit. Every 53 nanoseconds the TDC gives a number. The controller turns the error into '
              'five up bits or five down bits, and the DAC pushes or pulls up to 1.9 milliamps into the 76.5 picofarad loop '
              'capacitor.')
fit(s, os.path.join(FIG, 'f1_context.png'), 0.4, 1.15, 9.2, 2.75)
text(s, 0.6, 4.0, 8.8, 1.1, [
    ('Update:', 'one every 4 periods of F_DIV (75 MHz), that is 53.3 ns; target code 533 at 2.4 GHz.'),
    ('DAC:', '5 bits + sign, 60 uA per step, up to +/-31 steps = +/-1.86 mA into 76.5 pF.'),
], size=14)

# ---------------------------------------------------------------- 5
s = new_slide('The IDAC Controller',
              'The controller is mostly small logic. The important choice is that there is only one register, at the output, so '
              'the analog switches are driven straight from flip-flops and nothing glitches. Everything else is control: '
              'synchronisers for the signals from the other blocks, a bias power-up count, and a flag if the loop gets stuck.')
fit(s, os.path.join(FIG, 'f2_ctrl.png'), 0.3, 1.2, 5.6, 3.7)
text(s, 6.05, 1.25, 3.55, 3.8, [
    ('Decoder:', 'error = code - target, dead zone, gain, clip at 31, sign picks up or down.'),
    ('One register', 'at the output: clean switching, one update of delay.'),
    ('Safe start:', 'bias is powered 32 updates before any current flows.'),
    ('Stuck flag:', 'raised after 8 corrections in the same direction.'),
    ('Test mode:', 'force any code for characterisation.'),
], size=14)

# ---------------------------------------------------------------- 6
s = new_slide('Controller Behaviour',
              'Left: the size of the error sets how many current cells turn on. Four gain settings are available. We run the system '
              'at half gain because it settled fastest in the loop tests. Right: the dead zone. Inside it the output is zero so the '
              'loop can hand over without hunting.')
fit(s, os.path.join(FIG, 'f5_law.png'), 0.4, 1.15, 9.2, 3.1)
text(s, 0.6, 4.35, 8.8, 0.8, [
    ('Used in the system:', 'gain x0.5, dead zone 2 codes (about +/-9 MHz). One code is about 4.5 MHz of VCO error.'),
], size=14)

# ---------------------------------------------------------------- 7
s = new_slide('The Current DAC',
              'The DAC is made of identical cells, one for each weight 1, 2, 4, 8 and 16, in a PMOS half that pushes current and an '
              'NMOS half that pulls it. Each cell is a long current mirror with a cascode on top that also works as the switch. '
              'On the right is the schematic from Virtuoso, drawn with real wires.')
fit(s, os.path.join(FIG, 'f3_core.png'), 0.2, 1.2, 4.9, 2.4)
fit(s, 'screenshots/sch_idac_core.png', 5.2, 1.2, 4.5, 2.4)
caption(s, 5.2, 3.62, 4.5, 'idac_core schematic in Virtuoso')
text(s, 0.5, 3.95, 9.0, 1.2, [
    ('Cell:', '4 fingers of 15 uA = 60 uA; mirror 3/0.5 um, cascode switch 2/0.15 um (PMOS 7.5/0.5 and 5/0.15).'),
    ('Bias:', 'one 15 uA reference, a 15 k resistor sets the cascode level, 20 pF decoupling on both bias lines.'),
], size=14)

# ---------------------------------------------------------------- 8
s = new_slide('Accuracy of the Steps',
              'The step size is close to 60 microamps in every corner, and the steps are almost perfectly even: the worst error is '
              'about one hundredth of a step. Source and sink agree within 3 percent. These are with ideal reference currents.')
fit(s, os.path.join(FIG, 'f6_transfer.png'), 0.3, 1.15, 9.4, 2.65)
table(s, 0.5, 3.85, 9.0, [
    ['Step (uA), source / sink', 'Target', 'Typical', 'Slow', 'Fast'],
    ['One LSB', '60 +/- 5 %', '61.0 / 60.4', '62.2 / 60.8', '61.4 / 60.6'],
    ['Worst DNL / INL (LSB)', '< 0.5', '0.002 / 0.008', '0.005 / 0.013', '0.003 / 0.011'],
], [3.0, 1.5, 1.5, 1.5, 1.5], size=12, row_h=0.35)

# ---------------------------------------------------------------- 9
s = new_slide('Drift Over VCTRL',
              'The current should not change as VCTRL moves between 0.3 and 0.9 volts. At typical and fast corners it moves 1 to 2 '
              'percent. At the slow corner it moves 15 percent for the smallest codes, above the 10 percent we wanted. That is '
              'the main analog miss.')
fit(s, 'figures/idac_compliance.png', 0.3, 1.2, 5.9, 3.7)
table(s, 6.3, 1.4, 3.4, [
    ['Drift 0.3-0.9 V', 'Target', 'Result'],
    ['Typical', '< 10 %', '2.2 %'],
    ['Slow', '< 10 %', '15.2 %'],
    ['Fast', '< 10 %', '1.2 %'],
], [1.3, 1.0, 1.1], size=12, row_h=0.4, bad=((2, 2),))
text(s, 6.3, 3.2, 3.4, 1.8, [
    ('Fix tried:', 'cascode resistor swept 9 to 17 k; 15 k was best. Slow-corner headroom is the limit.'),
], size=13)

# ---------------------------------------------------------------- 10
s = new_slide('Switching and Leakage',
              'Two checks we added in Phase 2 show weaknesses. When all the bits change at once, for example code 15 to 16, '
              'the current dips to about zero for a few nanoseconds. On the loop capacitor that is a voltage error of 15 to 93 '
              'millivolts, larger than one step. Leakage with the DAC off is also higher than the 5 nanoamps we hoped for.')
fit(s, os.path.join(FIG, 'f7_steps.png'), 0.3, 1.15, 9.4, 2.5)
table(s, 0.5, 3.75, 9.0, [
    ['Check', 'Target', 'Typical', 'Slow', 'Fast'],
    ['Error after 15 to 16 (mV on 76.5 pF)', '< 4', '33', '93', '15'],
    ['Leakage, code 0 (nA)', '< 5', '670', '2008', '171'],
    ['Supply current, code 0 (uA)', '< 150', '60.8', '61.6', '61.0'],
], [3.7, 1.0, 1.4, 1.4, 1.5], size=12, row_h=0.34, bad=((1, 2), (1, 3), (1, 4), (2, 2), (2, 3), (2, 4)))

# ---------------------------------------------------------------- 11
s = new_slide('Monte Carlo',
              'We ran 100 random draws of transistor mismatch at the typical corner. The step size spreads by about 5 percent, '
              'a little wider than our goal, but the DAC stays monotonic in every run and the worst step error is 0.3 of a '
              'step. Reference currents were ideal here, so their spread is not included.')
fit(s, os.path.join(FIG, 'f8_mc.png'), 0.3, 1.15, 9.4, 2.55)
table(s, 0.5, 3.8, 9.0, [
    ['100 runs, typical', 'Mean', 'Sigma', 'Range'],
    ['LSB source / sink (uA)', '61.3 / 60.6', '3.1 / 2.1', '54.9 - 70.9 / 56.0 - 66.1'],
    ['Worst DNL / INL, sink (LSB)', '0.09 / 0.06', '0.04 / 0.03', 'max 0.31 / 0.16, always monotonic'],
], [3.0, 1.5, 1.5, 3.0], size=12, row_h=0.35)

# ---------------------------------------------------------------- 12
s = new_slide('Verifying the Controller',
              'We checked the controller three ways. A reference calculation on twenty thousand random inputs, a closed loop with '
              'a model of the VCO and TDC, and a new random test of two hundred thousand cycles that checks the guarantees from '
              'the specification. It found one real corner case in the test mode, with a one-line fix.')
table(s, 0.4, 1.3, 9.2, [
    ['Check', 'Result'],
    ['Decoder against an independent reference, 20,000 random inputs', '0 errors (RTL and post-route netlist)'],
    ['Closed loop, 6 start errors x 2 gains', 'All 12 lock (gain x0.5: 8 to 10 updates)'],
    ['Random test, 200,000 cycles x 2 clocking styles', 'Exact output on 59,160 and 143,359 updates; never both up and down; holds between updates; zero when off, in the dead zone or with an invalid code'],
    ['Asynchronous reset with the clock stopped', 'Outputs cleared'],
], [4.2, 5.0], size=12, row_h=0.55)
text(s, 0.5, 4.1, 9.0, 1.0, [
    ('Finding:', 'a one-cycle test-mode pulse just as the bias shuts down turns the outputs on for one cycle with the bias not ready. '
                 'Test mode is unused in the system; a one-line change removes it in simulation.'),
], size=14)

# ---------------------------------------------------------------- 13
s = new_slide('Synthesis and P&R',
              'The controller was turned into gates and routed with the open-source OpenROAD flow. We used the 130 nanometre '
              'sky130 library because there are no 90 nanometre standard cells on this machine. It meets timing at 75 MHz with '
              'no routing errors. At 150 MHz it misses by 1.4 nanoseconds.')
table(s, 0.4, 1.35, 5.3, [
    ['Item', 'Value'],
    ['Cell area', '5,649 um2 (39 % flip-flops)'],
    ['Design area, utilisation', '6,696 um2, 56 %'],
    ['Slack at 75 MHz', '+2.75 ns, met'],
    ['At 150 MHz', '-1.42 ns, not met'],
    ['Routing violations', '0'],
    ['Power estimate', '1.17 mW'],
    ['Gate-level test', 'Same results as the Verilog'],
], [2.2, 3.1], size=12, row_h=0.4, bad=((4, 1),))
fit(s, 'openroad/results/idac_ctrl/final_routing.webp.png', 6.0, 1.2, 3.6, 3.6)
caption(s, 6.0, 4.8, 3.6, 'Routed controller (sky130)')

# ---------------------------------------------------------------- 14
s = new_slide('Layout, DRC and LVS',
              'We drew the layouts by script and checked them with the foundry rules in Assura. Every cell matches its '
              'schematic. The only design-rule flag is on the PMOS unit, which has no ground connection in that cell. The full '
              'DAC, with the bias resistors and capacitors, is not laid out yet.')
fit(s, 'screenshots/lay_unit_n.png', 0.3, 1.2, 4.55, 2.55)
fit(s, 'screenshots/lay_drv_p.png', 5.15, 1.2, 4.55, 2.55)
caption(s, 0.3, 3.8, 4.55, 'NMOS unit cell layout')
caption(s, 5.15, 3.8, 4.55, 'PMOS switch-driver layout')
table(s, 0.5, 4.15, 9.0, [
    ['Cells', 'LVS', 'DRC'],
    ['unit_n, drv_n, drv_p (+ 6 other cells)', 'Match', 'Clean'],
    ['unit_p', 'Match', '1 flag: substrate not tied (no ground in the cell)'],
], [4.2, 1.2, 3.6], size=11, row_h=0.28)

# ---------------------------------------------------------------- 15
s = new_slide('In the Closed Loop',
              'Finally the transistor DAC was put in the loop with the oscillator, divider and loop filter. The frequency loop '
              'brings the VCO to 2.4 gigahertz, hands over, and the sub-sampling loop locks the phase, at all three corners. '
              'The slow corner takes about 4 microseconds.')
fit(s, 'figures/closed_loop.png', 0.3, 1.15, 9.4, 3.3)
text(s, 0.5, 4.5, 9.0, 0.7, [
    ('Result:', 'locks at 2400 MHz in all corners, phase spread 0.1 deg (typical), 1.3 deg (slow), 0.4 deg (fast). '
                'The TDC and controller are behavioural models in this run.'),
], size=13)

# ---------------------------------------------------------------- 16
s = new_slide('Results vs Targets',
              'Here is the honest summary. The step size, accuracy and monotonic behaviour are good. The things we did not '
              'meet are the slow-corner drift, leakage when off, the switching glitch, and the 150 MHz timing of the controller.')
table(s, 0.5, 1.25, 9.0, [
    ['Item', 'Target', 'Result', 'Met?'],
    ['Step size', '60 uA +/- 5 %', '60.4 to 62.2 uA', 'Yes'],
    ['DNL / INL', '< 0.5 LSB', '< 0.013 LSB (corners); 0.31 / 0.16 (MC max)', 'Yes'],
    ['Source vs sink', 'within 5 %', '1 to 2.4 %; MC 3 sigma about 11 %', 'Typical yes'],
    ['Drift 0.3 to 0.9 V', '< 10 %', '2.2 / 15.2 / 1.2 %', 'No (slow)'],
    ['Leakage when off', '< 5 nA', '670 / 2008 / 171 nA', 'No'],
    ['Glitch on a code change', '< 4 mV', '33 / 93 / 15 mV', 'No'],
    ['Controller function', 'Exact', '0 errors in all checks', 'Yes'],
    ['Controller timing', '150 MHz', '75 MHz met; 150 MHz -1.42 ns', 'Partly'],
    ['Closed-loop lock', 'All corners', 'Locks at all three', 'Yes'],
], [2.6, 1.6, 3.5, 1.3], size=12, row_h=0.38, bad=((4, 3), (5, 3), (6, 3), (3, 3), (8, 3)))

# ---------------------------------------------------------------- 17
s = new_slide('Conclusion',
              'To wrap up: the DAC and its controller work and lock the loop in all corners. The gaps are known and have clear '
              'next steps: fix the switching glitch and leakage, lay out the whole DAC, and replace the ideal reference currents '
              'with a real bias circuit.')
text(s, 0.5, 1.25, 4.3, 3.8, [
    ('Done.', 'A 5-bit + sign current DAC and its controller, designed in 90 nm, verified over three corners and Monte Carlo, '
              'laid out in part, and shown to lock the loop at transistor level.'),
    ('Controller.', 'Exact in every test; routed with no violations at 75 MHz.'),
    ('Honest limits.', 'Drift at the slow corner, leakage and the switching glitch miss their targets; references are ideal.'),
], size=14)
text(s, 5.1, 1.25, 4.4, 3.8, [
    ('Next steps.', ''),
    ('1.', 'Break-before-make timing or dummy devices on the drivers to cut the glitch.'),
    ('2.', 'Longer or high-threshold cascodes to reduce leakage.'),
    ('3.', 'A real 15 uA bias circuit instead of ideal sources.'),
    ('4.', 'Layout of the full DAC with matching; extraction and re-simulation.'),
    ('5.', 'Full run with the real TDC and the phase detector from the other teams.'),
], size=14)

# ---------------------------------------------------------------- 18
s = new_slide('References',
              'The sources we used. The first two are the papers behind the loop, and the last is the kit manual for the 90 nm '
              'process we used.')
text(s, 0.6, 1.3, 8.8, 3.6, [
    '[1] Y.-M. Hong and T.-H. Lin, "A Sub-Sampling Phase-Locked Loop with a TDC-Based Frequency-Locked Loop," VLSI-TSA/VLSI-DAT, 2023.',
    '[2] X. Gao, E. Klumperink, M. Bohsali and B. Nauta, "A Low Noise Sub-Sampling PLL in Which Divider Noise is Eliminated and PD/CP Noise is Not Multiplied by N^2," IEEE JSSC, 2009.',
    '[3] B. Razavi, Design of Analog CMOS Integrated Circuits, 2nd ed. McGraw-Hill, 2017.',
    '[4] D. Johns and K. Martin, Analog Integrated Circuit Design. Wiley, 1997.',
    '[5] Cadence Design Systems, Generic Process Design Kit 90 nm (gpdk090) Reference Manual and Assura rule files.',
    '[6] The OpenROAD Project, OpenROAD-flow-scripts, with the SkyWater sky130 high-density library.',
], size=13)

prs.save(OUT)
print('saved', OUT, len(prs.slides._sldIdLst), 'slides')
