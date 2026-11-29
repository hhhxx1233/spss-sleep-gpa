# -*- coding: utf-8 -*-
"""Markdown -> DOCX（面向中文报告排版）"""
import re, sys
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BODY_FONT = "微软雅黑"
CODE_FONT = "Consolas"
DARK = RGBColor(0x1A, 0x1A, 0x2E)
ACCENT = RGBColor(0x1F, 0x4E, 0x79)
GRAY = RGBColor(0x66, 0x66, 0x66)
CODEBG = "F2F4F7"
HEADBG = "1F4E79"


def set_font(run, name=BODY_FONT, size=10.5, bold=False, color=None, italic=False):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:eastAsia"), name)
    rFonts.set(qn("w:ascii"), name)
    rFonts.set(qn("w:hAnsi"), name)


def shade(el, color):
    tcPr = el.get_or_add_tcPr() if hasattr(el, "get_or_add_tcPr") else el
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tcPr.append(shd)


def para_shade(p, color):
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    pPr.append(shd)


def add_hyperlink_style_border(p, color="1F4E79", size=12):
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    left = OxmlElement("w:left")
    left.set(qn("w:val"), "single")
    left.set(qn("w:sz"), str(size))
    left.set(qn("w:space"), "8")
    left.set(qn("w:color"), color)
    pbdr.append(left)
    pPr.append(pbdr)


def add_page_number_footer(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    set_font(run, BODY_FONT, 9, color=GRAY)
    fldChar1 = OxmlElement("w:fldChar"); fldChar1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve"); instr.text = " PAGE "
    fldChar2 = OxmlElement("w:fldChar"); fldChar2.set(qn("w:fldCharType"), "end")
    run._r.append(fldChar1); run._r.append(instr); run._r.append(fldChar2)


INLINE = re.compile(r"(\*\*.+?\*\*|`[^`]+`)")


def add_inline(p, text, size=10.5, color=None, base_bold=False):
    for ci, chunk in enumerate(str(text).split("\n")):
        if ci > 0:
            p.add_run().add_break()
        for piece in INLINE.split(chunk):
            if not piece:
                continue
            if piece.startswith("**") and piece.endswith("**") and len(piece) > 4:
                r = p.add_run(piece[2:-2]); set_font(r, BODY_FONT, size, True, color)
            elif piece.startswith("`") and piece.endswith("`") and len(piece) > 2:
                r = p.add_run(piece[1:-1])
                set_font(r, CODE_FONT, size - 0.5, False,
                         color if color is not None else ACCENT)
            else:
                r = p.add_run(piece); set_font(r, BODY_FONT, size, base_bold, color)


def col_widths(rows, total=16.2, minimum=1.5):
    n = len(rows[0])
    lens = []
    for j in range(n):
        L = max(len(str(r[j])) for r in rows)
        lens.append(max(4, min(L, 42)))
    s = sum(lens)
    ws = [total * x / s for x in lens]
    for _ in range(4):
        if min(ws) >= minimum:
            break
        ws = [max(minimum, w) for w in ws]
        over = sum(ws) - total
        idx = [i for i, w in enumerate(ws) if w > minimum + 0.05]
        if over <= 0 or not idx:
            break
        pool = sum(ws[i] - minimum for i in idx)
        for i in idx:
            ws[i] -= over * (ws[i] - minimum) / pool
    return ws


def repeat_header(table):
    tr = table.rows[0]._tr
    trPr = tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    trPr.append(el)
    for row in table.rows:
        tr = row._tr
        trPr = tr.get_or_add_trPr()
        cs = OxmlElement("w:cantSplit")
        trPr.append(cs)


def build(md_path, out_path):
    lines = open(md_path, encoding="utf-8").read().split("\n")
    doc = Document()

    sec = doc.sections[0]
    sec.page_width = Cm(21.0); sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.2); sec.bottom_margin = Cm(2.0)
    sec.left_margin = Cm(2.3); sec.right_margin = Cm(2.3)
    add_page_number_footer(sec)

    normal = doc.styles["Normal"]
    normal.font.name = BODY_FONT
    normal.font.size = Pt(10.5)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)

    i = 0
    n = len(lines)
    first_h1 = True

    while i < n:
        line = lines[i]
        s = line.strip()

        # 空行
        if not s:
            i += 1
            continue

        # 分隔线
        if re.fullmatch(r"-{3,}", s):
            i += 1
            continue

        # 代码块
        if s.startswith("```"):
            i += 1
            buf = []
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(lines[i].rstrip("\n"))
                i += 1
            i += 1
            for ln in buf:
                p = doc.add_paragraph()
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.0
                p.paragraph_format.left_indent = Cm(0.3)
                p.paragraph_format.right_indent = Cm(0.2)
                para_shade(p, CODEBG)
                r = p.add_run(ln if ln else " ")
                set_font(r, CODE_FONT, 8.5, color=RGBColor(0x22, 0x22, 0x22))
            doc.add_paragraph().paragraph_format.space_after = Pt(2)
            continue

        # 标题
        if s.startswith("# "):
            txt = s[2:].strip()
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(60 if first_h1 else 12)
            p.paragraph_format.space_after = Pt(10)
            r = p.add_run(txt); set_font(r, BODY_FONT, 24, True, DARK)
            first_h1 = False
            i += 1
            continue

        if s.startswith("## "):
            txt = s[3:].strip()
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(18)
            p.paragraph_format.space_after = Pt(8)
            p.paragraph_format.keep_with_next = True
            add_hyperlink_style_border(p)
            r = p.add_run(txt); set_font(r, BODY_FONT, 16, True, ACCENT)
            i += 1
            continue

        if s.startswith("### "):
            txt = s[4:].strip()
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(5)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(txt); set_font(r, BODY_FONT, 12.5, True, DARK)
            i += 1
            continue

        if s.startswith("#### "):
            txt = s[5:].strip()
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(4)
            r = p.add_run(txt); set_font(r, BODY_FONT, 11, True, DARK)
            i += 1
            continue

        # 表格
        if s.startswith("|"):
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                raw = lines[i].strip()
                if not re.fullmatch(r"\|[\s:\-\|]+\|", raw):
                    cells = [c.strip() for c in raw.strip("|").split("|")]
                    rows.append(cells)
                i += 1
            if not rows:
                continue
            ncol = max(len(r) for r in rows)
            rows = [r + [""] * (ncol - len(r)) for r in rows]
            table = doc.add_table(rows=len(rows), cols=ncol)
            table.style = "Table Grid"
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            table.autofit = False
            widths = col_widths(rows)
            for j, wcm in enumerate(widths):
                table.columns[j].width = Cm(wcm)
                for cell in table.columns[j].cells:
                    cell.width = Cm(wcm)
            fs = 8.0 if ncol >= 6 else 8.8
            for ri, row in enumerate(rows):
                for ci, cell in enumerate(row):
                    c = table.cell(ri, ci)
                    c.text = ""
                    p = c.paragraphs[0]
                    p.paragraph_format.space_before = Pt(1)
                    p.paragraph_format.space_after = Pt(1)
                    p.paragraph_format.line_spacing = 1.0
                    if ri == 0:
                        shade(c._tc, HEADBG)
                        add_inline(p, cell, fs, RGBColor(0xFF, 0xFF, 0xFF), True)
                    else:
                        add_inline(p, cell, fs)
            repeat_header(table)
            doc.add_paragraph().paragraph_format.space_after = Pt(2)
            continue

        # 引用块
        if s.startswith(">"):
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip().lstrip(">").strip())
                i += 1
            text = "\n".join(x for x in buf if x)
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.5)
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(6)
            add_hyperlink_style_border(p, "C9A227", 18)
            add_inline(p, text, 10, GRAY)
            continue

        # 勾选项
        m = re.match(r"- \[( |x)\] (.+)", s)
        if m:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.6)
            p.paragraph_format.first_line_indent = Cm(-0.45)
            p.paragraph_format.space_after = Pt(2)
            box = "☑ " if m.group(1) == "x" else "☐ "
            r = p.add_run(box); set_font(r, BODY_FONT, 10.5, color=ACCENT)
            add_inline(p, m.group(2))
            i += 1
            continue

        # 无序列表
        if re.match(r"^[-*+] ", s):
            txt = re.sub(r"^[-*+] ", "", s)
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.75)
            p.paragraph_format.first_line_indent = Cm(-0.4)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.4
            r = p.add_run("•  "); set_font(r, BODY_FONT, 10.5, color=ACCENT)
            add_inline(p, txt)
            i += 1
            continue

        # 有序列表
        m = re.match(r"^(\d+)[.)] (.+)", s)
        if m:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.85)
            p.paragraph_format.first_line_indent = Cm(-0.5)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.4
            r = p.add_run(f"{m.group(1)}.  "); set_font(r, BODY_FONT, 10.5, True, ACCENT)
            add_inline(p, m.group(2))
            i += 1
            continue

        # 普通段落
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.55
        p.paragraph_format.first_line_indent = Cm(0)
        add_inline(p, s)
        i += 1

    doc.save(out_path)
    print("saved:", out_path)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
