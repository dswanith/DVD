"""Bring the user's Phase 2 deck to the final IDAC and controller (reads first_version/, writes IDAC_PBL_Phase2.pptx)."""
import os
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR
from pptx.util import Inches, Pt
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); FIG = os.path.join(HERE, 'final_fig')
RED, INK, NAVY = RGBColor(0xC0, 0, 0), RGBColor(0x1A, 0x1A, 0x1A), RGBColor(0, 0x20, 0x60)
prs = Presentation(os.path.join(HERE, 'first_version', 'IDAC_PBL_Phase2.pptx')); S = [None] + list(prs.slides)


def shape(s, i): return [x for x in S[s].shapes if x.shape_id == i][0]
def drop(s, i): e = shape(s, i)._element; e.getparent().remove(e)
def note(s, t): S[s].notes_slide.notes_text_frame.text = t


def runs(p, t):
    p.runs[0].text = t
    for r in p.runs[1:]: r._r.getparent().remove(r._r)


def cell(s, i, r, c, t): runs(shape(s, i).table.cell(r, c).text_frame.paragraphs[0], t)


def pic(s, i, f, x, y, w, h):
    if i: drop(s, i)
    path = os.path.join(FIG, f) if os.path.exists(os.path.join(FIG, f)) else os.path.join(HERE, 'img', f)
    a, b = Image.open(path).size; k = min(w / a, h / b)
    S[s].shapes.add_picture(path, Inches(x + (w - a * k) / 2), Inches(y + (h - b * k) / 2), Inches(a * k), Inches(b * k))


def table(s, i, x, y, rows, widths, size=12, h=.3, bad=()):
    if i: drop(s, i)
    g = S[s].shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(sum(widths)), Inches(h * len(rows))); g.name = 'Table'; t = g.table
    for j, w in enumerate(widths): t.columns[j].width = Inches(w)
    for a, row in enumerate(rows):
        t.rows[a].height = Inches(h)
        for j, v in enumerate(row):
            c = t.cell(a, j); c.margin_top = c.margin_bottom = Inches(.03); c.vertical_anchor = MSO_ANCHOR.MIDDLE; c.fill.solid()
            c.fill.fore_color.rgb = NAVY if a == 0 else RGBColor(0xF2, 0xF2, 0xF2) if a % 2 else RGBColor(255, 255, 255)
            r = c.text_frame.paragraphs[0].add_run(); r.text = v; r.font.name, r.font.size = 'Arial', Pt(size); r.font.bold = a == 0 or j == 0
            r.font.color.rgb = RGBColor(255, 255, 255) if a == 0 else RED if (a, j) in bad else INK


def text(s, i, paras, size=None, box=None):
    """Rewrite a 'Head: body' text box, keeping its fonts."""
    b = shape(s, i); tf = b.text_frame; ps = list(tf.paragraphs)
    size = size or (ps[0].runs[-1].font.size.pt if ps[0].runs[-1].font.size else 13)
    for p in ps[1:]: p._p.getparent().remove(p._p)
    for r in list(ps[0].runs): r._r.getparent().remove(r._r)
    for k, (h, t) in enumerate(paras):
        p = ps[0] if k == 0 else tf.add_paragraph(); p.space_after = Pt(5)
        for v, bold in ((h + ' ' if h else '', True), (t, False)):
            if v: r = p.add_run(); r.text = v; r.font.name, r.font.size, r.font.bold, r.font.color.rgb = 'Times New Roman', Pt(size), bold, INK
    if box: b.left, b.top, b.width, b.height = [Inches(v) for v in box]


cell(2, 5, 4, 2, 'All run; some targets still missed (slides 14 to 17, 22)')
cell(2, 5, 6, 2, '21 transistor-level sheets; each matches its simulated circuit')
cell(2, 5, 7, 1, 'Done'); cell(2, 5, 7, 2, 'Full DAC: DRC clean, LVS matched (R and C kept outside)')
for c in range(3):
    for r in shape(2, 5).table.cell(7, c).text_frame.paragraphs[0].runs: r.font.color.rgb = INK
note(2, 'In Phase 1 we planned ten weeks of work. This table is the plan against what is finished. All seven items are done. After the first version missed several targets we redesigned the DAC, and the full DAC now has a layout. The bias resistors and capacitors are not in that layout.')
cell(3, 5, 2, 2, 'Spectre, Virtuoso, Assura; RTL Compiler, Encounter, Incisive')
cell(3, 5, 3, 2, 'RTL Compiler + Encounter, 45 nm cells (no 90 nm cells)')
cell(3, 5, 4, 2, 'Given Verilog, verified by us; one fault fixed')
cell(3, 5, 6, 2, 'One 15 uA input pin; bias circuit inside the DAC')
note(3, 'Two things changed from the Phase 1 plan. The lab computer has the 90 nanometre kit, not the 45 nanometre one, so everything was redone in 90 nanometres at 1.2 volts. The controller code was given; our work was checking it, fixing one fault in its test mode, and fitting it into the chip flow. The DAC now needs only one 15 microamp reference.')
cell(7, 5, 1, 2, '60 uA +/- 5 % (15 % at the corners)')
pic(9, 5, 'size_derivation.png', .3, 1.09, 9.4, 2.12)
table(9, 6, .4, 3.4, [['Device', 'First W / L', 'Final W / L', 'Threshold'], ['NMOS mirror', '3 / 0.5 um', '5 / 0.5 um', 'standard'], ['PMOS mirror', '7.5 / 0.5 um', '10 / 0.4 um', 'standard'],
                      ['NMOS switch', '2 / 0.15 um', '1.2 / 0.15 um', 'high'], ['PMOS switch', '5 / 0.15 um', '5 / 0.15 um', 'high']], [1.5, 1.35, 1.4, 1.15], 12, .32)
text(9, 7, [('High-Vt switches', 'cut the leakage.'), ('Mirrors', 'need less voltage, so the current holds at the slow corner.'), ('Bias', 'branches are three times stronger; 15 k resistor kept.')], 13)
note(9, 'Sixty microamps is four fingers of fifteen. The first sizes came from the square-law equation. That version leaked too much and lost current at the slow corner, so we ran five sizing rounds in Spectre. The switches became high-threshold devices, the mirrors became wider or shorter so they need less voltage, and the bias branches became three times stronger.')
pic(10, 5, 'ctrl.png', .3, 1.63, 5.6, 2.85)
pic(13, 5, 'core.png', .2, 1.25, 4.9, 2.4); pic(13, 6, 'sch_bit.png', 5.3, 1.15, 4.3, 2.5)
cap = shape(13, 7); runs(cap.text_frame.paragraphs[0], 'One bit of the DAC in Virtuoso, transistor level'); cap.top = Inches(3.66)
text(13, 8, [('Unit:', '4 fingers of 15 uA = 60 uA; a mirror in series with a high-threshold cascode that is also the switch.'),
             ('Bias:', 'one 15 uA pin and an enable; 15 k resistors set the cascode levels, 20 pF on both cascode lines.')])
note(13, 'The DAC is made of identical cells, 1, 2, 4, 8 and 16 of them per bit, in a PMOS half that pushes current and an NMOS half that pulls it. Each cell is a current mirror with a cascode on top that also works as the switch. On the right is one bit from Virtuoso: the pull-down and the drivers on the left, the mirror and switch pairs on the right. The complete DAC has 110 parts and is drawn the same way.')
pic(14, 5, 'transfer.png', .78, 1.15, 8.43, 2.65)
for r, v in ((1, ('One LSB', '60 +/- 5 % (corners 15 %)', '61.3 / 62.1', '61.7 / 62.9', '62.3 / 63.9')), (2, ('Worst DNL / INL (LSB)', '< 0.5', '0.001 / 0.002', '0.015 / 0.017', '0.002 / 0.003'))):
    for c, t in enumerate(v): cell(14, 6, r, c, t)
note(14, 'The step is 61 to 64 microamps over the corners, and the steps are almost perfectly even: the worst error is under two hundredths of a step. Source and sink agree within 3 percent. The one 15 microamp reference is ideal in these runs.')
pic(15, 5, 'compliance.png', .3, 1.9, 5.9, 2.3)
for r, v in ((1, '0.8 %'), (2, '7.2 % (was 15.2 %)'), (3, '1.2 %')): cell(15, 6, r, 2, v)
for r in shape(15, 6).table.cell(2, 2).text_frame.paragraphs[0].runs: r.font.color.rgb = INK
text(15, 7, [('What fixed it:', 'wider or shorter mirrors need less voltage, so the slow corner keeps its current up to 0.9 V.')])
note(15, 'The current should not change as VCTRL moves between 0.3 and 0.9 volts. In the first version the slow corner moved 15 percent, above the 10 percent limit. With the new mirrors it moves about 7 percent, and the other corners about 1 percent, so all three now pass.')
pic(16, 5, 'steps.png', .86, 1.15, 8.29, 2.5)
table(16, 6, .5, 3.72, [['Check', 'Target', 'Typical', 'Slow', 'Fast', 'First version'], ['Error after 15 to 16 (mV on 76.5 pF)', '< 4', '16', '44', '7', '33 / 93 / 15'],
    ['Leakage, code 0 (nA)', '< 5 typical', '3.9', '40', '0.3', '670 / 2008 / 171'], ['Supply current, code 0 (uA)', '< 150', '160', '157', '168', '61 / 62 / 61 *']],
    [3.0, 1.1, 1.0, 1.0, 1.0, 1.9], 11, .3, {(1, 2), (1, 3), (1, 4), (3, 2), (3, 3), (3, 4)})
S16 = S[16].shapes.add_textbox(Inches(.5), Inches(4.95), Inches(8.4), Inches(.28)); S16.name = 'Footnote'
r = S16.text_frame.paragraphs[0].add_run(); r.text = '* The first version used ideal references and a smaller bias.'; r.font.name, r.font.size, r.font.color.rgb = 'Times New Roman', Pt(11), INK
note(16, 'High-threshold switches brought the typical leakage from 670 nanoamps to 4, inside the limit. The glitch when all bits change, for example 15 to 16, is about half of what it was, but still above the 4 millivolt target. The stronger bias costs supply current: about 160 microamps against a limit of 150.')
pic(17, 5, 'mc.png', .63, 1.15, 8.73, 2.55)
for r, v in ((0, '200 runs, typical'), ): cell(17, 6, r, 0, v)
for r, v in ((1, ('61.5 / 62.4', '2.2 / 2.5', '56.0 - 70.3 / 55.7 - 70.0')), (2, ('0.09 / 0.06', '0.04 / 0.02', 'max 0.27 / 0.14, always monotonic'))):
    for c, t in enumerate(v): cell(17, 6, r, c + 1, t)
note(17, 'We ran 200 random draws of transistor mismatch at the typical corner. The step size spreads by about 4 percent, and the DAC stays monotonic in every run; the worst step error is 0.27 of a step. The reference current is ideal here, so its spread is not included, and the process itself was not varied.')
text(18, 6, [('Found and fixed:', 'a test-mode pulse arriving just as the bias shuts down left the outputs on for one cycle. Revision 3 of the controller also checks the enable; the random test now gives 0 failures on the Verilog and on the routed netlist.')])
note(18, 'We checked the controller three ways: a reference calculation on twenty thousand random inputs, a closed loop with a model of the VCO and TDC, and a random test of two hundred thousand cycles in each clocking style. The random test found one real corner case in the test mode. We fixed it with one line and ran the checks again.')
for r, k, v in ((1, 'Cell area', '1,404 um2 (45 nm cells)'), (2, 'Chip area, core use', '3,675 um2, 59 %'), (3, 'Setup at 150 MHz', '+0.088 ns, met (slow corner)'), (4, 'Hold', '+0.020 ns, met (fast corner)'),
                (5, 'Layout violations', '0'), (6, 'Power estimate', '0.26 mW at 150 MHz'), (7, 'Gate-level test', 'Same results as the Verilog')):
    cell(19, 5, r, 0, k); cell(19, 5, r, 1, v)
    for q in shape(19, 5).table.cell(r, 1).text_frame.paragraphs[0].runs: q.font.color.rgb = INK
runs(shape(19, 7).text_frame.paragraphs[0], 'Routed controller in Cadence Encounter')
note(19, 'The controller was turned into gates with Cadence RTL Compiler and placed and routed with Encounter. It meets the 150 megahertz target at the slow corner, with the wiring extracted. An earlier version in OpenROAD with 130 nanometre cells missed 150 megahertz by 1.4 nanoseconds. There is no 90 nanometre cell library on this machine, so we used the 45 nanometre library that comes with Encounter. That means the controller and the 90 nanometre DAC cannot go on one chip as they are.')
pic(19, 6, 'routing.png', 6.0, 1.2, 3.6, 3.6)
for i in (5, 6): drop(20, i)
pic(20, 0, 'lay_top.png', .3, 1.2, 9.4, 1.14); pic(20, 0, 'lay_zoom.png', .3, 2.7, 4.2, 2.06)
for i, t, y, w in ((7, 'Complete DAC, 460 x 56 um: source units above, sink units below', 2.36, 9.4), (8, 'Part of it: bias, first units, routing', 4.78, 4.2)):
    b = shape(20, i); runs(b.text_frame.paragraphs[0], t); b.left, b.top, b.width = Inches(.3), Inches(y), Inches(w)
table(20, 9, 4.75, 2.85, [['Cell', 'LVS', 'DRC'], ['Complete DAC (idac_top)', 'Match', 'Clean'], ['Bias, drivers, NMOS unit, pull-down', 'Match', 'Clean'], ['PMOS unit alone', 'Match', '1 flag: no ground tie in the cell']], [2.2, .8, 1.9], 11, .42)
note(20, 'This is the layout of the complete DAC, drawn by script and checked with the foundry rules in Assura. It is clean and matches its schematic. The units of each bit are spread evenly around the centre, so a gradient along the row affects every bit alike. The bias resistors and capacitors are not in the layout, and we have not simulated extracted parasitics.')
pic(21, 5, 'closed_loop.png', 1.7, 1.15, 6.6, 3.3)
text(21, 6, [('Result:', 'locks at 2400 MHz in all corners, phase spread 0.2 deg (typical), 4.0 deg (slow), 0.3 deg (fast). The phase detector bias was raised from 12 to 30 uA. The TDC and controller are behavioural models in this run.')])
note(21, 'Finally the new transistor DAC was put in the loop with the oscillator, divider, loop filter and phase detector. All three corners lock at 2.4 gigahertz; the slow corner takes about 3.3 microseconds. With the first bias of the phase detector the slow corner did not lock, because the leakage of the old DAC had been helping it. Raising that bias from 12 to 30 microamps fixed it.')
rows = [['Item', 'Target', 'First version', 'Final', 'Met?'], ['Step size', '60 uA +/- 5 %, corners 15 %', '60.4 to 62.2 uA', '61.3 to 63.9 uA', 'Yes'], ['DNL / INL, worst (MC)', '< 0.5 LSB', '0.31 / 0.16', '0.27 / 0.14', 'Yes'],
    ['Drift 0.3 to 0.9 V', '< 10 %', '2.2 / 15.2 / 1.2 %', '0.8 / 7.2 / 1.2 %', 'Yes'], ['Leakage when off', '< 5 nA typical', '670 / 2008 / 171 nA', '3.9 / 40 / 0.3 nA', 'Yes (typical)'],
    ['Glitch on a code change', '< 4 mV', '33 / 93 / 15 mV', '16 / 44 / 7 mV', 'No'], ['Supply current', '< 150 uA', '61 to 62 uA', '157 to 168 uA', 'No'], ['Controller test', '0 failures', '1 case failed', '0 failures', 'Yes'],
    ['Controller timing', '150 MHz', '75 MHz met', '150 MHz met', 'Yes'], ['Closed-loop lock', 'All corners', 'All three', 'All three', 'Yes']]
table(22, 5, .4, 1.22, rows, [2.1, 2.2, 1.85, 1.85, 1.2], 11, .375, {(5, 4), (6, 4)})
note(22, 'Here is the honest summary; where there are three numbers they are typical, slow and fast. The redesign fixed the slow-corner drift, brought the typical leakage inside its limit and halved the glitch. The controller now meets 150 megahertz. Still open are the glitch and the supply current, which is about 10 microamps too high at the typical corner.')
text(23, 5, [('Done.', 'A 5-bit + sign current DAC in 90 nm, redesigned once, verified over three corners and Monte Carlo, with all its transistors laid out, and shown to lock the loop at transistor level.'),
             ('Controller.', 'Exact in every test after one fix; routed in Encounter, 150 MHz met.'), ('Honest limits.', 'The code-change glitch and the supply current still miss their targets; the resistors and capacitors are not laid out.')])
text(23, 6, [('Next steps.', ''), ('1.', 'Overlap timing or dummy devices on the drivers to cut the glitch.'), ('2.', 'Trim the bias current to get under 150 uA.'), ('3.', 'Add the resistors and capacitors to the layout, then extract and re-simulate.'),
             ('4.', 'Monte Carlo with process variation, not only mismatch.'), ('5.', 'Full run with the real TDC and controller instead of models.')])
note(23, 'To wrap up: the DAC and its controller work and lock the loop in all corners. The redesign fixed drift and leakage, and the whole DAC now has a layout. What remains is the switching glitch, a slightly high supply current, and a simulation with layout parasitics.')
import copy
q = shape(24, 5).text_frame.paragraphs[-1]; e = copy.deepcopy(q._p); q._p.addnext(e); runs(shape(24, 5).text_frame.paragraphs[-1], '[7] Cadence Design Systems, gsclib045 standard-cell library, supplied with Encounter Digital Implementation 13.1.')
import re
for title, words in re.findall(r"^ '([^']+)' = '((?:[^']|'')*)'", open(os.path.join(HERE, 'add_notes.ps1'), encoding='utf-8-sig').read(), re.M):
    for i in range(1, len(S)):
        if any(h.has_text_frame and h.text_frame.text.strip() == title for h in S[i].shapes) and not S[i].notes_slide.notes_text_frame.text.strip(): note(i, words.replace("''", "'"))
prs.save(os.path.join(HERE, 'IDAC_PBL_Phase2.pptx')); print('saved', len(S) - 1, 'slides')
