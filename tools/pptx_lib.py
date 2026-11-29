# -*- coding: utf-8 -*-
"""PPT 排版框架"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from lxml import etree

W, H = 13.333, 7.5
NAVY = RGBColor(0x0F, 0x2A, 0x44)
NAVY2 = RGBColor(0x17, 0x39, 0x5C)
BLUE = RGBColor(0x2E, 0x7D, 0xD1)
LBLUE = RGBColor(0xEA, 0xF1, 0xFA)
GOLD = RGBColor(0xC9, 0xA2, 0x27)
GRAY = RGBColor(0x6B, 0x7C, 0x8F)
LGRAY = RGBColor(0xF2, 0xF5, 0xF8)
LINE = RGBColor(0xE1, 0xE7, 0xEE)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
DARK = RGBColor(0x1A, 0x24, 0x33)
RED = RGBColor(0xC0, 0x39, 0x2B)
GREEN = RGBColor(0x2E, 0x8B, 0x57)
FONT = "微软雅黑"
MONO = "Consolas"


def _ea(run, name):
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rPr, qn(tag))
        el.set("typeface", name)


def run(p, text, size=16, bold=False, color=DARK, font=FONT):
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    r.font.name = font
    _ea(r, font)
    return r


def rect(slide, x, y, w, h, fill=None, line=None, lw=1.0, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
         adj=0.08, alpha=None):
    sh = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            sh.adjustments[0] = adj
        except Exception:
            pass
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid(); sh.fill.fore_color.rgb = fill
        if alpha is not None:
            srgb = sh.fill.fore_color._xFill.find(qn("a:srgbClr"))
            a = etree.SubElement(srgb, qn("a:alpha"))
            a.set("val", str(int(alpha * 100000)))
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(lw)
    sh.text_frame.word_wrap = True
    return sh


def txt(slide, text, x, y, w, h, size=16, bold=False, color=DARK, align=PP_ALIGN.LEFT,
        anchor=MSO_ANCHOR.TOP, font=FONT, line=1.15, space_after=0):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = 0; tf.margin_right = 0
    tf.margin_top = 0; tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line
        p.space_after = Pt(space_after)
        run(p, ln, size, bold, color, font)
    return tb


def fill_shape(sh, text, size=15, bold=False, color=WHITE, align=PP_ALIGN.CENTER,
               anchor=MSO_ANCHOR.MIDDLE, line=1.1, pad=0.06, font=FONT):
    tf = sh.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(pad); tf.margin_right = Inches(pad)
    tf.margin_top = Pt(0); tf.margin_bottom = Pt(0)
    tf.vertical_anchor = anchor
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line
        run(p, ln, size, bold, color, font)


class Deck:
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width = Inches(W)
        self.prs.slide_height = Inches(H)
        self.blank_layout = self.prs.slide_layouts[6]
        self.n = 0

    def blank(self, bg=None):
        s = self.prs.slides.add_slide(self.blank_layout)
        if bg is not None:
            bgr = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(W), Inches(H))
            bgr.fill.solid(); bgr.fill.fore_color.rgb = bg
            bgr.line.fill.background(); bgr.shadow.inherit = False
        self.n += 1
        return s

    def page(self, s, dark=False):
        c = RGBColor(0x8A, 0x9B, 0xAE) if not dark else RGBColor(0x5A, 0x77, 0x99)
        txt(s, "SPSS 八章全流程  ·  N=2000", 0.85, 7.06, 6, 0.3, 9, False, c)
        txt(s, f"{self.n:02d}", 12.0, 7.06, 0.48, 0.3, 9, True, c, PP_ALIGN.RIGHT)

    def header(self, s, tag, title, dark=False):
        tc = GOLD if not dark else RGBColor(0xD8, 0xB4, 0x4A)
        txt(s, tag, 0.85, 0.42, 8, 0.3, 11, True, tc)
        txt(s, title, 0.85, 0.78, 11.6, 0.62, 29, True, NAVY if not dark else WHITE)
        ln = s.shapes.add_connector(1, Inches(0.85), Inches(1.52), Inches(12.48), Inches(1.52))
        ln.line.color.rgb = LINE if not dark else RGBColor(0x2A, 0x4A, 0x6A)
        ln.line.width = Pt(1.0)

    def bullets(self, s, items, x=0.95, y=1.85, w=11.4, size=17, gap=0.62, color=DARK):
        for i, it in enumerate(items):
            cy = y + i * gap
            d = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(cy + 0.10),
                                   Inches(0.11), Inches(0.11))
            d.fill.solid(); d.fill.fore_color.rgb = BLUE
            d.line.fill.background(); d.shadow.inherit = False
            txt(s, it, x + 0.32, cy, w, 0.5, size, False, color)
        return y + len(items) * gap

    def table(self, s, data, x, y, w, col_w, row_h=0.42, fs=13, head_fs=None,
              head_bg=NAVY, accent_col=None, align=None, first_bold=True):
        rows, cols = len(data), len(data[0])
        total_h = row_h * rows
        tot = sum(col_w)
        col_w = [c * w / tot for c in col_w]
        shp = s.shapes.add_table(rows, cols, Inches(x), Inches(y), Inches(w), Inches(total_h))
        tb = shp.table
        tb.first_row = False
        tb.horz_banding = False
        for j, cw in enumerate(col_w):
            tb.columns[j].width = Inches(cw)
        for i in range(rows):
            tb.rows[i].height = Inches(row_h)
            for j in range(cols):
                c = tb.cell(i, j)
                c.margin_left = Inches(0.09); c.margin_right = Inches(0.06)
                c.margin_top = Inches(0.02); c.margin_bottom = Inches(0.02)
                c.vertical_anchor = MSO_ANCHOR.MIDDLE
                if i == 0:
                    c.fill.solid(); c.fill.fore_color.rgb = head_bg
                else:
                    c.fill.solid()
                    c.fill.fore_color.rgb = WHITE if i % 2 == 1 else LGRAY
                tf = c.text_frame
                tf.word_wrap = True
                p = tf.paragraphs[0]
                p.alignment = (align[j] if align else
                               (PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER))
                bold = (i == 0) or (first_bold and j == 0)
                col = WHITE if i == 0 else DARK
                if accent_col is not None and j == accent_col and i > 0:
                    col = accent_col if isinstance(accent_col, RGBColor) else BLUE
                run(p, str(data[i][j]), head_fs or fs if i == 0 else fs, bold, col)
        return shp

    def img(self, s, path, x, y, w=None, h=None):
        if w is not None:
            return s.shapes.add_picture(path, Inches(x), Inches(y), width=Inches(w))
        return s.shapes.add_picture(path, Inches(x), Inches(y), height=Inches(h))

    def notes(self, s, text):
        s.notes_slide.notes_text_frame.text = text

    def save(self, path):
        self.prs.save(path)
        print("saved", path, "slides:", len(self.prs.slides))
