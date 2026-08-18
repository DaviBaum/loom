"""Shared deck helpers — proven design system from the first deck (dark theme)."""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn

BG      = RGBColor(0x0B,0x0E,0x13)
PANEL   = RGBColor(0x12,0x18,0x22)
PANEL2  = RGBColor(0x0E,0x13,0x1B)
TEXT    = RGBColor(0xE8,0xED,0xF4)
DIM     = RGBColor(0x8B,0x97,0xA7)
YELLOW  = RGBColor(0xFF,0xD1,0x66)
GREEN   = RGBColor(0x3D,0xDC,0x84)
RED     = RGBColor(0xFF,0x59,0x64)
BLUE    = RGBColor(0x4D,0x9F,0xFF)
PURPLE  = RGBColor(0xB6,0x4D,0xFF)
ORANGE  = RGBColor(0xFF,0x9F,0x40)
GOLD    = RGBColor(0xD9,0xC2,0x6A)
CYAN    = RGBColor(0x40,0xD7,0xFF)
GRIDLN  = RGBColor(0x2A,0x33,0x40)
DARKTXT = RGBColor(0x10,0x14,0x1A)
F = "Segoe UI"; FMONO = "Consolas"

prs = Presentation()
prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SLIDE_NO = [0]
FOOTER = ["David Baum · research portfolio & mentorship proposal · 2026"]

def new_slide(kicker=None, title=None, kcolor=YELLOW, notes=None):
    s = prs.slides.add_slide(BLANK); SLIDE_NO[0] += 1
    r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    r.fill.solid(); r.fill.fore_color.rgb = BG; r.line.fill.background()
    r.shadow.inherit = False
    if kicker:
        txt(s, 0.55, 0.32, 11, 0.35, [(kicker.upper(), 12, kcolor, True)])
    if title:
        txt(s, 0.53, 0.62, 12.3, 0.95, [(title, 29, TEXT, True)])
    txt(s, 0.55, 7.08, 9, 0.3, [(FOOTER[0], 9, DIM, False)])
    txt(s, 12.35, 7.08, 0.5, 0.3, [(str(SLIDE_NO[0]), 10, DIM, False)], align=PP_ALIGN.RIGHT)
    if notes is not None:
        s.notes_slide.notes_text_frame.text = notes
    return s

def txt(s, x, y, w, h, runs, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, wrap=True, mono=False):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = wrap; tf.vertical_anchor = anchor
    tf.margin_left = 0; tf.margin_right = 0; tf.margin_top = 0; tf.margin_bottom = 0
    p = tf.paragraphs[0]; p.alignment = align
    for t,size,color,bold in runs:
        r = p.add_run(); r.text = t
        r.font.size = Pt(size); r.font.color.rgb = color; r.font.bold = bold
        r.font.name = FMONO if mono else F
    return tb

def mathbox(s, x, y, w, lines, size=14, color=None):
    panel(s, x, y, w, 0.34 + 0.34*len(lines), fill=PANEL2, line_color=GRIDLN)
    yy = y + 0.16
    for ln in lines:
        txt(s, x+0.25, yy, w-0.5, 0.34, [(ln, size, color or GREEN, True)], mono=True)
        yy += 0.34

def bullets(s, x, y, w, items, size=14, gap=6, color=TEXT, marker="—  ", mcolor=None, line_spacing=1.06):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(0.5))
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = 0; tf.margin_right = 0; tf.margin_top = 0; tf.margin_bottom = 0
    first = True
    for it in items:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_after = Pt(gap); p.line_spacing = line_spacing
        if isinstance(it, str): it = [(it, size, color, False)]
        m = p.add_run(); m.text = marker; m.font.size = Pt(it[0][1]); m.font.bold = True
        m.font.color.rgb = mcolor or YELLOW; m.font.name = F
        for t,sz,c,b in it:
            r = p.add_run(); r.text = t; r.font.size = Pt(sz); r.font.color.rgb = c
            r.font.bold = b; r.font.name = F
    return tb

def panel(s, x, y, w, h, fill=PANEL, line_color=None, radius=True):
    sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
                            Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if line_color: sh.line.color.rgb = line_color; sh.line.width = Pt(1)
    else: sh.line.fill.background()
    sh.shadow.inherit = False
    try: sh.adjustments[0] = 0.06
    except Exception: pass
    return sh

def box(s, x, y, w, h, fill, label=None, tsize=13, tcolor=None, bold=True, line_color=None):
    sh = panel(s, x, y, w, h, fill=fill, line_color=line_color)
    if label:
        tf = sh.text_frame; tf.word_wrap = True
        tf.margin_left = Pt(6); tf.margin_right = Pt(6); tf.margin_top = Pt(3); tf.margin_bottom = Pt(3)
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = label; r.font.size = Pt(tsize); r.font.bold = bold; r.font.name = F
        r.font.color.rgb = tcolor if tcolor else DARKTXT
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    return sh

def line(s, x1, y1, x2, y2, color, width=2.0, dash=False, arrow=False):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color; c.line.width = Pt(width)
    c.shadow.inherit = False
    ln = c.line._get_or_add_ln()
    if dash:
        d = ln.makeelement(qn('a:prstDash'), {'val':'dash'}); ln.append(d)
    if arrow:
        te = ln.makeelement(qn('a:tailEnd'), {'type':'triangle','w':'med','len':'med'}); ln.append(te)
    return c

def dot(s, x, y, d, color, line_color=None):
    sh = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x-d/2), Inches(y-d/2), Inches(d), Inches(d))
    sh.fill.solid(); sh.fill.fore_color.rgb = color
    if line_color: sh.line.color.rgb = line_color; sh.line.width = Pt(0.75)
    else: sh.line.fill.background()
    sh.shadow.inherit = False
    return sh

def polyline(s, pts, color, width=2.5):
    for i in range(len(pts)-1):
        line(s, pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1], color, width)

def table(s, x, y, w, rows, col_w, header_fill=PANEL, sizes=(11,11), row_h=0.32):
    n, m = len(rows), len(rows[0])
    gf = s.shapes.add_table(n, m, Inches(x), Inches(y), Inches(w), Inches(row_h*n))
    t = gf.table
    t.first_row = False; t.horz_banding = False
    for j,cw in enumerate(col_w): t.columns[j].width = Inches(cw)
    for i,row in enumerate(rows):
        t.rows[i].height = Inches(row_h)
        for j,cell in enumerate(row):
            c = t.cell(i,j)
            if isinstance(cell, tuple): text, color, bold = cell
            else: text, color, bold = cell, (TEXT if i>0 else YELLOW), (i==0)
            c.text = str(text)
            c.fill.solid(); c.fill.fore_color.rgb = header_fill if i==0 else (PANEL2 if i%2 else PANEL)
            c.margin_left = Pt(6); c.margin_right = Pt(6); c.margin_top = Pt(2); c.margin_bottom = Pt(2)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            for p in c.text_frame.paragraphs:
                p.alignment = PP_ALIGN.LEFT if j==0 else PP_ALIGN.CENTER
                for r in p.runs:
                    r.font.size = Pt(sizes[0] if i==0 else sizes[1]); r.font.name = F
                    r.font.color.rgb = color; r.font.bold = bold
    return gf

def chip(s, x, y, w, big, color, small, bh=0.62):
    panel(s, x, y, w, 1.02, fill=PANEL)
    txt(s, x, y+0.10, w, bh, [(big, 24, color, True)], align=PP_ALIGN.CENTER)
    txt(s, x, y+0.62, w, 0.34, [(small, 10.5, DIM, False)], align=PP_ALIGN.CENTER)

def tag(s, x, y, label, color):
    b = box(s, x, y, 1.55, 0.3, PANEL2, label, 10.5, color, True, line_color=color)
    return b

def section(kicker, title, sub, color, notes=None):
    s = new_slide(notes=notes or f"Section divider: {title}")
    panel(s, 0, 3.0, 13.333, 0.05, fill=color, radius=False)
    txt(s, 0.9, 2.0, 11.5, 0.5, [(kicker.upper(), 15, color, True)])
    txt(s, 0.9, 2.55, 11.7, 1.1, [(title, 38, TEXT, True)])
    txt(s, 0.9, 3.55, 11.2, 0.9, [(sub, 16, DIM, False)])
    for i,(c,yy) in enumerate([(RED,5.4),(ORANGE,5.7),(BLUE,6.0),(GREEN,6.3)]):
        polyline(s, [(0.9,yy),(3.5+i*0.7,yy),(4.1+i*0.7,yy-0.22),(6.5+i*0.9,yy-0.22),(7.0+i*0.9,yy),(12.4,yy)], c, 2.2)
        dot(s, 3.5+i*0.7, yy, 0.09, c)
    return s

def pic(s, path, x, y, h=None, w=None):
    try:
        if h: return s.shapes.add_picture(path, Inches(x), Inches(y), height=Inches(h))
        return s.shapes.add_picture(path, Inches(x), Inches(y), width=Inches(w))
    except Exception:
        return None
