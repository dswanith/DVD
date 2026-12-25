"""Apply the requested changes to the user's edited deck, in place (a copy is kept as user_v2.pptx)."""
import io, os
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, 'IDAC_PBL_Phase2.pptx')
IMG = os.path.join(HERE, 'img')
RED, GREY, INK, NAVY = RGBColor(0xC0, 0, 0), RGBColor(0x55, 0x5B, 0x66), RGBColor(0x1A, 0x1A, 0x1A), RGBColor(0x00, 0x20, 0x60)

prs = Presentation(PATH)
bg_blob = [s for s in prs.slides[0].shapes if s.name == 'Picture 1'][0].image.blob
blank = prs.slides[0].slide_layout
orig = list(prs.slides)          # slides 1..18 as the user left them


MISSING_NOTES = []


def set_notes(s, note):
    nf = s.notes_slide.notes_text_frame
    if nf is None:
        MISSING_NOTES.append(1)
        return
    nf.text = note


def new_slide(title, note):
    s = prs.slides.add_slide(blank)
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
    rr.text = '0'
    rr.font.name, rr.font.size, rr.font.color.rgb = 'Calibri', Pt(11), GREY
    set_notes(s, note)
    return s


def text(s, x, y, w, h, paras, size=14):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for k, item in enumerate(paras):
        head, body = item if isinstance(item, tuple) else (None, item)
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p.space_after = Pt(5)
        if head:
            r = p.add_run()
            r.text = head + ' '
            r.font.name, r.font.size, r.font.bold, r.font.color.rgb = 'Times New Roman', Pt(size), True, INK
        r = p.add_run()
        r.text = body
        r.font.name, r.font.size, r.font.color.rgb = 'Times New Roman', Pt(size), INK
    return tb


def fit(s, name, x, y, w, h):
    path = os.path.join(IMG, name)
    iw, ih = Image.open(path).size
    k = min(w / iw, h / ih)
    return s.shapes.add_picture(path, Inches(x + (w - iw * k) / 2), Inches(y + (h - ih * k) / 2), Inches(iw * k), Inches(ih * k))


def table(s, x, y, w, rows, widths, size=12, row_h=0.3, bad=()):
    gt = s.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(row_h * len(rows)))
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
            r = c.text_frame.paragraphs[0].add_run()
            r.text = val
            r.font.name, r.font.size = 'Arial', Pt(size)
            r.font.bold = i == 0 or j == 0
            r.font.color.rgb = RGBColor(255, 255, 255) if i == 0 else (RED if (i, j) in bad else INK)


# ---------------- slide 4: replace the other teams' diagram (their specifications) ----------------
s4 = orig[3]
for sh in list(s4.shapes):
    if sh.shape_type == 13 and sh.name != 'Picture 1':
        sh._element.getparent().remove(sh._element)
for sh in list(s4.shapes):      # old text boxes (they carried other teams' numbers)
    if sh.has_text_frame and sh.text_frame.text.strip() and not (sh.left / 914400 > 8.9 and sh.top / 914400 > 5.0) and sh.name != 'Title' and abs(sh.top / 914400 - 0.39) > 0.2:
        sh._element.getparent().remove(sh._element)
fit(s4, 'blocks_loop.png', 0.4, 1.15, 9.2, 3.3)
text(s4, 0.5, 4.5, 9.0, 0.6, [('Phase input:', 'today the phase flag reaches our controller only through the handover controller. '
                                'A direct phase input (red dashed arrow) is proposed, not yet in the Verilog.')], size=13)
nf = s4.notes_slide.notes_text_frame
if nf is not None:
    nf.text = (
        'The loop has two sides. The frequency side measures the oscillator and gives our controller a code. The phase side is the '
        'sub-sampling loop and the handover controller. Our block is in the middle: the controller and the current DAC. The numbers '
        'that belong to the other teams are left out here. The red dashed arrow is the phase input we propose to add.')

# ---------------- new slides ----------------
A = new_slide('Idea: A Normal PLL',
              'A normal PLL has one loop. A phase detector compares the reference with the divided oscillator, a charge pump and loop '
              'filter make the control voltage, and the oscillator follows. The divider is inside the loop, so the noise of the '
              'detector and charge pump is multiplied by the division ratio squared. The sub-sampling PLL on the right removes the '
              'divider from the phase loop, which is why it is quieter. That is also why it needs a second loop to start.')
fit(A, 'normal_vs_ss.png', 0.3, 1.15, 9.4, 3.2)
text(A, 0.5, 4.4, 9.0, 0.7, [('Idea:', 'a normal PLL locks phase and frequency in one loop. The sub-sampling PLL gets low noise by '
                                         'dropping the divider, and pays for it with a second (frequency) loop that we build.')], size=13)

B = new_slide('Comparison',
              'This table compares three ways of making a clock. All entries are qualitative and come from the papers we cite; we '
              'did not simulate a normal PLL. The last column is our design: the sub-sampling PLL with the frequency loop in front.')
table(B, 0.4, 1.3, 9.2, [
    ['', 'Normal PLL', 'Sub-sampling PLL alone', 'Sub-sampling PLL + FLL (ours)'],
    ['Divider in the phase loop', 'Yes', 'No', 'No (only in the frequency loop)'],
    ['Detector / charge-pump noise', 'Multiplied by N squared', 'Not multiplied', 'Not multiplied'],
    ['Capture range', 'Wide', 'Narrow: VCO must start close', 'Wide: the FLL brings it close'],
    ['Extra blocks', 'None', 'None', 'Divider, TDC, IDAC + controller, handover'],
    ['Start-up', 'Simple', 'May never lock', 'Frequency first, then phase'],
    ['Output jitter', 'Higher', 'Low', 'Low once handed over'],
], [2.2, 1.9, 2.4, 2.7], size=11, row_h=0.46)
text(B, 0.5, 4.6, 9.0, 0.5, [('Note:', 'qualitative, from the base papers; not a simulation result of this project.')], size=12)

C = new_slide('Specifications',
              'These are the targets for our block only: the current DAC and its controller. The specifications of the other teams '
              'are not listed here. The next slide shows where these numbers come from.')
table(C, 0.4, 1.2, 9.2, [
    ['Block', 'Specification', 'Target'],
    ['IDAC', 'Step current', '60 uA +/- 5 %'],
    ['IDAC', 'Range', '5 bits + sign, +/-31 steps (+/-1.86 mA)'],
    ['IDAC', 'DNL, INL; source against sink', '< 0.5 LSB, monotonic; within 5 %'],
    ['IDAC', 'Current drift over 0.3 to 0.9 V', '< 10 %'],
    ['IDAC', 'Leakage when off; supply at code 0', '< 5 nA; < 150 uA'],
    ['IDAC', 'Control-voltage error on a code change', '< 4 mV on 76.5 pF'],
    ['Controller', 'Output', 'Exact against a reference calculation'],
    ['Controller', 'Delay; clock', 'One update; 150 MHz (75 MHz used)'],
    ['Both', 'In the loop', 'Locks and hands over at all corners'],
], [1.4, 4.2, 3.6], size=11, row_h=0.37)

D = new_slide('How We Arrived at the Specs',
              'We did not pick these numbers freely. The loop fixes them. The loop capacitor and the update time with a 60 microamp '
              'step give 42 millivolts per step, which moves the oscillator by about 6 megahertz, about 1.4 codes. A gain near 1.4 '
              'settles in a few updates, so the step size and its accuracy follow from that. The window and the dead zone come from '
              'the supply and from what the phase loop can capture.')
fit(D, 'spec_derivation.png', 0.3, 1.15, 9.4, 3.4)
text(D, 0.5, 4.6, 9.0, 0.5, [('Source:', 'the 60 uA step and the 76.5 pF capacitor come from the base design; the rest is derived from them.')], size=12)

E = new_slide('How We Arrived at the Design',
              'From the step current we worked down to the transistor sizes. Sixty microamps is four fingers of fifteen. For fifteen '
              'microamps the mirror needs about 0.13 volts of overdrive and the cascode about 0.09. The square-law equation then gives '
              'the widths and lengths. Long channels on the mirrors give good matching and output resistance. Short channels on the '
              'switches lose little voltage. The bias resistor started at 13 kilo-ohm from 0.2 volt over 15 microamps; we simulated it '
              'and kept 15 kilo-ohm.')
fit(E, 'size_derivation.png', 0.3, 1.05, 9.4, 2.2)
table(E, 0.4, 3.4, 5.4, [
    ['Device', 'W / L per finger', 'Overdrive'],
    ['NMOS mirror', '3 / 0.5 um', '0.13 V'],
    ['PMOS mirror', '7.5 / 0.5 um', '0.13 V'],
    ['NMOS cascode switch', '2 / 0.15 um', '0.09 V'],
    ['PMOS cascode switch', '5 / 0.15 um', '0.09 V'],
], [2.4, 1.7, 1.3], size=11, row_h=0.32)
text(E, 6.0, 3.4, 3.6, 1.7, [
    ('Bias resistor:', '13 k gave 16.3 % drift at the slow corner, 15 k gave 15.2 %, so 15 k was kept.'),
    ('Estimate:', 'overdrive from the square law; checked in Spectre.'),
], size=12)

F = new_slide('Phase Input to the Controller',
              'Frequency and phase are linked: frequency is how fast the phase changes. A frequency error of one code, 4.5 megahertz, '
              'moves the sampled phase by 40 degrees every reference period. Today our controller sees only frequency. The phase '
              'flag from the detector goes to the handover controller, which then switches the controller on or off. We propose to '
              'also give the controller the phase flag directly, so it can restart the correction as soon as the phase drifts out of '
              'range. This is a proposal; the Verilog does not have the port yet.')
fit(F, 'phase_vs_freq.png', 0.3, 1.1, 9.4, 2.6)
text(F, 0.5, 3.8, 9.0, 1.3, [
    ('Now:', 'phase flag to handover controller, which sets fll_en for our controller (indirect).'),
    ('Proposed:', 'the flag also goes straight into the controller, so it can re-enable the IDAC when the phase drifts out of range.'),
    ('Status:', 'proposal only; the Verilog has no phase port yet.'),
], size=13)

# ---------------- order ----------------
final = [orig[0], orig[1], orig[2], A, B, orig[3], C, D, E, orig[4], F] + orig[5:]
lst = prs.slides._sldIdLst
by_slide = {sl.slide_id: el for sl, el in zip(prs.slides, list(lst))}
els = [by_slide[sl.slide_id] for sl in final]
for el in list(lst):
    lst.remove(el)
for el in els:
    lst.append(el)

# ---------------- renumber ----------------
for i, s in enumerate(prs.slides, 1):
    for sh in s.shapes:
        if sh.has_text_frame and abs(sh.left / 914400 - 9.0) < 0.15 and abs(sh.top / 914400 - 5.15) < 0.15 and sh.text_frame.text.strip().isdigit():
            r = sh.text_frame.paragraphs[0].runs[0]
            r.text = str(i)

prs.save(PATH)
print('saved', len(prs.slides), 'slides; slides without a notes box:', len(MISSING_NOTES))
