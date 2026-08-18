#!/usr/bin/env python3
"""Build the Ceiling Router research-proposal deck (PPTX, dark theme, drawn diagrams).
Output: C:/Users/Davi/loom/video/CeilingRouter-Research.pptx"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "CeilingRouter-Research.pptx")

# ---------------- palette ----------------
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
GRIDLN  = RGBColor(0x2A,0x33,0x40)
DARKTXT = RGBColor(0x10,0x14,0x1A)

F = "Segoe UI"; FMONO = "Consolas"

prs = Presentation()
prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SLIDE_NO = [0]

# ---------------- helpers ----------------
def new_slide(kicker=None, title=None, kcolor=YELLOW, notes=None):
    s = prs.slides.add_slide(BLANK); SLIDE_NO[0] += 1
    r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    r.fill.solid(); r.fill.fore_color.rgb = BG; r.line.fill.background()
    r.shadow.inherit = False
    if kicker:
        txt(s, 0.55, 0.32, 9, 0.35, [(kicker.upper(), 12, kcolor, True)], space=1.0, spacing=2)
    if title:
        txt(s, 0.53, 0.62, 12.3, 0.95, [(title, 30, TEXT, True)])
    # footer
    txt(s, 0.55, 7.08, 9, 0.3, [("Ceiling Router — route-or-certify PCB autorouting · D. Baum · 2026", 9, DIM, False)])
    txt(s, 12.35, 7.08, 0.5, 0.3, [(str(SLIDE_NO[0]), 10, DIM, False)], align=PP_ALIGN.RIGHT)
    if notes is not None:
        s.notes_slide.notes_text_frame.text = notes
    return s

def txt(s, x, y, w, h, runs, align=PP_ALIGN.LEFT, space=1.0, anchor=MSO_ANCHOR.TOP,
        wrap=True, spacing=None, line_spacing=None):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = wrap; tf.vertical_anchor = anchor
    tf.margin_left = 0; tf.margin_right = 0; tf.margin_top = 0; tf.margin_bottom = 0
    p = tf.paragraphs[0]; p.alignment = align
    if line_spacing: p.line_spacing = line_spacing
    for i,(t,size,color,bold) in enumerate(runs):
        r = p.add_run(); r.text = t
        r.font.size = Pt(size); r.font.color.rgb = color; r.font.bold = bold; r.font.name = F
    return tb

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

def section(kicker, title, sub, color):
    s = new_slide(notes=f"Section divider: {title}")
    panel(s, 0, 3.0, 13.333, 0.05, fill=color, radius=False)
    txt(s, 0.9, 2.0, 11.5, 0.5, [(kicker.upper(), 15, color, True)])
    txt(s, 0.9, 2.55, 11.5, 1.1, [(title, 40, TEXT, True)])
    txt(s, 0.9, 3.55, 11.0, 0.9, [(sub, 16, DIM, False)])
    # decorative traces
    for i,(c,yy) in enumerate([(RED,5.4),(ORANGE,5.7),(BLUE,6.0),(GREEN,6.3)]):
        polyline(s, [(0.9,yy),(3.5+i*0.7,yy),(4.1+i*0.7,yy-0.22),(6.5+i*0.9,yy-0.22),(7.0+i*0.9,yy),(12.4,yy)], c, 2.2)
        dot(s, 3.5+i*0.7, yy, 0.09, c)
    return s

# =========================================================================
# 1 — TITLE
s = new_slide(notes="Opening: one sentence — a router that must either finish the job or prove it can't be done. Everything else in the talk hangs off that contract.")
panel(s, 0, 0, 13.333, 7.5, fill=BG, radius=False)
txt(s, 0.9, 1.35, 11.5, 0.5, [("RESEARCH PROPOSAL — COMPUTER-AIDED DESIGN / COMBINATORIAL OPTIMIZATION", 13, YELLOW, True)])
txt(s, 0.9, 1.85, 11.8, 1.6, [("Ceiling Router", 54, TEXT, True)])
txt(s, 0.9, 3.05, 11.8, 0.9, [("A PCB autorouter that must either route your board — ", 22, TEXT, False),
                               ("or hand you a checkable proof that nobody can.", 22, YELLOW, True)])
txt(s, 0.9, 4.05, 11.5, 0.4, [("Theory, a working 60k-line implementation, and results on real open-hardware boards.", 15, DIM, False)])
txt(s, 0.9, 6.15, 8, 0.4, [("David Baum  ·  2026  ·  built with a multi-agent AI research pipeline (disclosed)", 13, DIM, False)])
for i,(c,yy) in enumerate([(RED,5.0),(ORANGE,5.25),(YELLOW,5.5),(BLUE,5.75)]):
    polyline(s, [(0.9,yy),(2.8+i*0.55,yy),(3.35+i*0.55,yy-0.18),(6.2+i*0.8,yy-0.18),(6.7+i*0.8,yy),(12.4,yy)], c, 2.4)
    dot(s, 2.8+i*0.55, yy, 0.09, c); dot(s, 6.7+i*0.8, yy, 0.09, c)

# 2 — AGENDA
s = new_slide("How this talk is built", "From zero to a research claim, honestly", notes="Promise the grader: no prior knowledge assumed; every claim is either proven, measured, or explicitly labeled as open.")
items = [
    ("1", "The basics", "what a PCB is, what routing means, why it is hard", BLUE),
    ("2", "The trust problem", "why nobody uses autorouters even after 50 years", RED),
    ("3", "Four ideas", "route-or-certify · homotopy + a finiteness theorem · convex geometry · joint synthesis", YELLOW),
    ("4", "The system", "exact arithmetic, independent verification, determinism, honest refusal", GREEN),
    ("5", "Results", "21 internal benchmarks + 10 real open-hardware boards (including failures)", ORANGE),
    ("6", "Scaling it", "a GPU search engine that provably cannot change any answer", PURPLE),
    ("7", "The paper case", "contributions, related work, limitations, roadmap", TEXT),
]
yy = 1.75
for n, t, d, c in items:
    box(s, 0.7, yy, 0.5, 0.5, PANEL, n, 16, c, True)
    txt(s, 1.4, yy+0.02, 3.2, 0.4, [(t, 16, TEXT, True)])
    txt(s, 4.7, yy+0.05, 8.2, 0.4, [(d, 13, DIM, False)])
    yy += 0.72

# ===== SECTION: BASICS =====
section("Part 1", "The basics, from zero", "Three slides of background — enough to judge everything that follows.", BLUE)

# 3 — WHAT IS A PCB
s = new_slide("Basics", "What a printed circuit board actually is", BLUE,
              notes="Cross-section: copper layers separated by fiberglass; pads are where component pins land; vias are drilled, plated holes that connect layers.")
bullets(s, 0.55, 1.75, 5.6, [
    [("A PCB is a ", 14, TEXT, False), ("sandwich of copper sheets", 14, YELLOW, True), (" separated by insulating fiberglass.", 14, TEXT, False)],
    [("Components sit on the surface; their pins land on ", 14, TEXT, False), ("pads", 14, GOLD, True), (" (copper islands).", 14, TEXT, False)],
    [("A ", 14, TEXT, False), ("trace", 14, RED, True), (" is a drawn copper wire on one layer.", 14, TEXT, False)],
    [("A ", 14, TEXT, False), ("via", 14, TEXT, True), (" is a drilled, metal-plated hole that lets a signal jump between layers.", 14, TEXT, False)],
    [("A ", 14, TEXT, False), ("net", 14, GREEN, True), (" is the set of pins that must end up electrically connected (e.g. every pin named GND).", 14, TEXT, False)],
    [("Boards in this talk: ", 14, TEXT, False), ("2 to 16 copper layers, 149 to 1,517 nets", 14, YELLOW, True), (".", 14, TEXT, False)],
], size=14, gap=10, mcolor=BLUE)
# cross-section diagram
dx, dy, dw = 6.7, 1.9, 5.9
txt(s, dx, dy-0.3, dw, 0.3, [("BOARD CROSS-SECTION (4 layers)", 11, DIM, True)])
layers = [("F.Cu — top copper", RED, 0.16), ("FR-4 dielectric", RGBColor(0x24,0x30,0x24), 0.42),
          ("In1.Cu — inner copper", ORANGE, 0.16), ("FR-4 dielectric", RGBColor(0x24,0x30,0x24), 0.42),
          ("In2.Cu — inner copper", YELLOW, 0.16), ("FR-4 dielectric", RGBColor(0x24,0x30,0x24), 0.42),
          ("B.Cu — bottom copper", BLUE, 0.16)]
ly = dy + 0.35
for name, c, h in layers:
    b = panel(s, dx, ly, dw-1.6, h, fill=c, radius=False)
    txt(s, dx+dw-1.5, ly+h/2-0.12, 1.6, 0.25, [(name.split(" — ")[0], 10, c if h==0.16 else DIM, h==0.16)])
    ly += h + 0.035
# via barrel
via_x = dx + 1.1
panel(s, via_x, dy+0.30, 0.16, ly-dy-0.30, fill=RGBColor(0xEE,0xEE,0xEE), radius=False)
txt(s, via_x-0.25, ly+0.12, 1.6, 0.3, [("via (plated hole)", 10.5, DIM, False)])
# pad + component
panel(s, dx+2.6, dy+0.06, 0.8, 0.26, fill=GOLD, radius=False)
txt(s, dx+2.55, dy-0.02-0.28, 2.2, 0.3, [("pad (component pin lands here)", 10.5, DIM, False)])

# 4 — THE ROUTING PROBLEM
s = new_slide("Basics", "The routing problem, precisely", BLUE,
              notes="Input: fixed component positions + netlist + rules. Output: geometry. Every pair of copper objects from different nets must keep the clearance distance. This is a geometric packing problem, not a graph problem.")
bullets(s, 0.55, 1.7, 5.7, [
    [("GIVEN ", 13, BLUE, True), ("fixed component positions, the netlist, and design rules:", 14, TEXT, False)],
    [("minimum trace ", 14, TEXT, False), ("width", 14, YELLOW, True), (" (current, impedance),", 14, TEXT, False)],
    [("minimum ", 14, TEXT, False), ("clearance", 14, RED, True), (" between copper of different nets,", 14, TEXT, False)],
    [("legal ", 14, TEXT, False), ("via sizes", 14, TEXT, True), (" and which layer spans they may cross.", 14, TEXT, False)],
    [("FIND ", 13, GREEN, True), ("trace geometry connecting every net, violating nothing.", 14, TEXT, False)],
    [("Success is binary per rule: ", 14, TEXT, False), ("99% legal = illegal", 14, RED, True), (". A fab will happily manufacture a short circuit.", 14, TEXT, False)],
], size=14, gap=9, mcolor=BLUE)
# top view diagram
dx, dy = 6.8, 1.8
txt(s, dx, dy-0.3, 5.6, 0.3, [("TOP VIEW", 11, DIM, True)])
panel(s, dx, dy, 5.7, 4.3, fill=PANEL2, line_color=GRIDLN)
for px,py in [(dx+0.5,dy+0.6),(dx+0.5,dy+1.4),(dx+0.5,dy+2.2)]:
    panel(s, px, py, 0.42, 0.42, fill=GOLD, radius=False)
for px,py in [(dx+4.7,dy+1.0),(dx+4.7,dy+1.9),(dx+4.7,dy+2.8)]:
    panel(s, px, py, 0.42, 0.42, fill=GOLD, radius=False)
panel(s, dx+2.35, dy+1.15, 1.05, 1.5, fill=RGBColor(0x2A,0x33,0x40), radius=False)
txt(s, dx+2.36, dy+1.7, 1.05, 0.3, [("obstacle", 10, DIM, False)], align=PP_ALIGN.CENTER)
polyline(s, [(dx+0.92,dy+0.81),(dx+1.9,dy+0.81),(dx+2.15,dy+1.0),(dx+2.15,dy+2.85),(dx+2.5,dy+3.15),(dx+4.4,dy+3.15),(dx+4.7,dy+3.0)], GREEN, 3)
polyline(s, [(dx+0.92,dy+1.61),(dx+1.75,dy+1.61),(dx+1.95,dy+1.45),(dx+1.95,dy+0.5),(dx+2.6,dy+0.28),(dx+4.35,dy+0.28),(dx+4.85,dy+0.75),(dx+4.85,dy+1.0)], RED, 3)
# clearance halo
for off in (0.09,):
    line(s, dx+1.9, dy+0.81+off+0.06, dx+2.15, dy+1.0+off+0.06, RGBColor(0x4a,0x55,0x66), 1.2, dash=True)
txt(s, dx+0.4, dy+3.6, 5.2, 0.5, [("Two nets, one obstacle. The dashed halo is the clearance rule: copper of different nets may never come closer than this.", 11, DIM, False)])

# 5 — WHY HARD
s = new_slide("Basics", "Why this is genuinely hard", BLUE,
              notes="Each net's route changes what is possible for every other net. Formally NP-hard; practically, the last 5% of nets concentrate the difficulty because early routes become walls.")
bullets(s, 0.55, 1.7, 5.9, [
    [("Nets ", 14, TEXT, False), ("interact", 14, YELLOW, True), (": every routed trace becomes an obstacle for every later one.", 14, TEXT, False)],
    [("Routing with obstacles + clearance is ", 14, TEXT, False), ("NP-hard", 14, RED, True), ("; real boards have hundreds of interacting nets.", 14, TEXT, False)],
    [("Order matters: route net A first and net B may become impossible — ", 14, TEXT, False), ("no ordering is safe", 14, TEXT, True), (".", 14, TEXT, False)],
    [("The industry's dirty secret: ", 14, TEXT, False), ("“95% routed” means failure", 14, RED, True), (" — the unrouted 5% is where all the hardness lives.", 14, TEXT, False)],
    [("And when a router fails, it tells you ", 14, TEXT, False), ("nothing", 14, RED, True), (": not why, not whether the board is even routable at all.", 14, TEXT, False)],
], size=14, gap=10, mcolor=BLUE)
# congestion diagram: channel with too many nets
dx, dy = 6.9, 1.9
txt(s, dx, dy-0.3, 5.5, 0.3, [("CONGESTION: 5 nets, room for 3", 11, DIM, True)])
panel(s, dx, dy, 2.0, 3.6, fill=RGBColor(0x2A,0x33,0x40), radius=False)
panel(s, dx+3.6, dy, 2.0, 3.6, fill=RGBColor(0x2A,0x33,0x40), radius=False)
for i,c in enumerate([GREEN,YELLOW,ORANGE]):
    yy = dy+0.55+i*0.55
    polyline(s, [(dx-0.5,yy),(dx+2.2,yy),(dx+2.4,yy+0.1),(dx+3.4,yy+0.1),(dx+3.7,yy),(dx+6.0,yy)], c, 3)
for i,c in enumerate([RED,RED]):
    yy = dy+2.3+i*0.5
    polyline(s, [(dx-0.5,yy),(dx+1.4,yy),(dx+2.0,yy+0.15)], c, 3)
    line(s, dx+2.05, yy+0.02, dx+2.45, yy+0.42, c, 3)
    line(s, dx+2.05, yy+0.42, dx+2.45, yy+0.02, c, 3)
txt(s, dx, dy+3.75, 5.6, 0.5, [("The channel between the blocks fits 3 tracks at legal clearance. Nets 4 and 5 cannot fit — but can they go around? Is the board routable at all? A standard router cannot answer.", 11, DIM, False)])

# 6 — HOW ROUTERS WORK TODAY
s = new_slide("Basics", "How every autorouter since 1961 works", BLUE,
              notes="Maze search per net (Lee/A*), then rip-up-and-retry when stuck, then negotiated congestion (PathFinder) which prices overuse. All heuristic hill-climbing: good results often, guarantees never.")
bullets(s, 0.55, 1.7, 5.8, [
    [("Maze search (Lee 1961, A*):", 14, YELLOW, True), (" flood the grid outward from a source until the target is reached; walk back the cheapest path. One net at a time.", 13.5, TEXT, False)],
    [("Rip-up & retry:", 14, ORANGE, True), (" when a net cannot fit, tear out earlier nets and reroute — hill-climbing that can thrash forever.", 13.5, TEXT, False)],
    [("Negotiated congestion (PathFinder '95):", 14, GREEN, True), (" let nets overlap, price the overlap, iterate to equilibrium. The best-known scheme — used by FPGA routers.", 13.5, TEXT, False)],
    [("All three are ", 14, TEXT, False), ("heuristics", 14, RED, True), (": no completion guarantee, no impossibility proof, no optimality bound. Our system keeps idea 3 — and adds the guarantees.", 13.5, TEXT, False)],
], size=14, gap=10, mcolor=BLUE)
# wavefront diagram
dx, dy = 6.9, 1.85; cell=0.34
txt(s, dx, dy-0.3, 5.5, 0.3, [("MAZE WAVEFRONT (numbers = steps from source)", 11, DIM, True)])
import math as _m
src=(2,4); obst={(4,r) for r in range(1,7)}
for gx in range(12):
    for gy in range(9):
        x = dx+gx*cell; y = dy+gy*cell
        if (gx,gy) in obst:
            panel(s, x, y, cell-0.03, cell-0.03, fill=RGBColor(0x2A,0x33,0x40), radius=False); continue
        d = abs(gx-src[0])+abs(gy-src[1])
        if (gx,gy)==src: fill=GREEN
        elif d<=6:
            shade = max(0x14, 0x50-6*d)
            fill = RGBColor(0x14, 0x22+shade//2, 0x30+shade)
        else: fill = PANEL2
        p = panel(s, x, y, cell-0.03, cell-0.03, fill=fill, radius=False)
        if 0 < d <= 6 and (gx,gy) not in obst:
            txt(s, x, y+0.02, cell-0.03, 0.25, [(str(d), 8.5, DIM if d>1 else TEXT, False)], align=PP_ALIGN.CENTER)
dot(s, dx+10*cell+cell/2, dy+4*cell+cell/2, 0.16, RED)
txt(s, dx, dy+9*cell+0.12, 5.6, 0.5, [("A* expands ONE cell per step, in strict order — an inherently sequential chain. Remember this; it becomes the scaling wall in Part 6.", 11, DIM, False)])

# ===== SECTION: TRUST =====
section("Part 2", "The trust problem", "Autorouting was “solved” decades ago for chips. On PCBs, almost nobody presses the button. Why?", RED)

# 7 — TRUST GAP
s = new_slide("The trust problem", "Routers are distrusted because their answers are unverifiable", RED,
              notes="Trust economics: verifying a 4000-trace dump costs more than routing by hand. A missed violation is a respin — weeks and real money. So automation stalled at the trace level.")
b1 = panel(s, 0.55, 1.8, 6.0, 2.4)
txt(s, 0.8, 2.0, 5.6, 0.4, [("What a router says today", 15, RED, True)])
bullets(s, 0.8, 2.45, 5.5, [
    [("“Routed 95.2% of nets.”  ", 13.5, TEXT, False), ("Which 4.8%? Why? Is it even possible?", 13.5, DIM, False)],
    [("4,000 traces of output. ", 13.5, TEXT, False), ("Every one must be reviewed by a human.", 13.5, DIM, False)],
    [("One missed violation = a board respin: ", 13.5, TEXT, False), ("weeks + real money.", 13.5, DIM, False)],
], size=13.5, gap=7, mcolor=RED)
b2 = panel(s, 6.85, 1.8, 5.9, 2.4)
txt(s, 7.1, 2.0, 5.5, 0.4, [("So the industry settled on", 15, YELLOW, True)])
bullets(s, 7.1, 2.45, 5.4, [
    [("Automation at the ", 13.5, TEXT, False), ("trace level", 13.5, TEXT, True), (" (push-and-shove, follow-me),", 13.5, TEXT, False)],
    [("humans at the ", 13.5, TEXT, False), ("strategy level", 13.5, TEXT, True), (" — and the big “autoroute” button gathers dust.", 13.5, TEXT, False)],
    [("Chips are 100% auto-routed — because every constraint is machine-checkable there.", 13.5, TEXT, False)],
], size=13.5, gap=7, mcolor=YELLOW)
panel(s, 0.55, 4.5, 12.2, 1.9)
txt(s, 0.85, 4.72, 11.6, 0.45, [("Our diagnosis: this is not a search problem. It is a ", 17, TEXT, False), ("trust problem", 17, YELLOW, True), (".", 17, TEXT, False)])
txt(s, 0.85, 5.25, 11.7, 1.0, [("If the router's output carried a machine-checkable proof of legality — and its failures carried a checkable proof of impossibility — verification would cost seconds instead of days. That contract change is the entire thesis of this project.", 14.5, DIM, False)])

# 8 — THESIS
s = new_slide("The thesis", "Route-or-certify: three honest outcomes, nothing else", YELLOW,
              notes="The router's API is a ternary verdict. Every outcome carries evidence. UNDECIDED must state its reason and what to try — honesty is enforced by tests.")
cols = [
    ("ROUTED", GREEN, "100% of nets connected, zero rule violations — re-verified by an independent exact checker that re-measures the output file from scratch. Not “trust me”: check it.",
     "+ optimality gap vs. a certified lower bound (“within 9.2% of the best possible wirelength”)"),
    ("CERTIFIED\nINFEASIBLE", RED, "A proof no legal routing exists: a boundary where required crossings exceed physical capacity, with exact integer arithmetic anyone can redo by hand.",
     "+ a priced repair menu from LP duals: “widen this channel 0.48 mm, or move this connector 2 mm”"),
    ("UNDECIDED", ORANGE, "The honest middle: budget exhausted without a route or a proof. Carries its real reason (“grid would need 66M nodes, cap 8M”) and a concrete retry hint.",
     "never a fake success — enforced by tests that fail the build if a refusal reason is fabricated"),
]
x = 0.55
for name, c, body, extra in cols:
    panel(s, x, 1.8, 3.95, 4.6)
    txt(s, x+0.25, 2.05, 3.5, 0.8, [(name, 21, c, True)])
    txt(s, x+0.25, 2.95, 3.5, 2.1, [(body, 13, TEXT, False)])
    txt(s, x+0.25, 5.15, 3.5, 1.1, [(extra, 12, DIM, False)])
    x += 4.12
txt(s, 0.55, 6.55, 12.2, 0.4, [("No shipping router — commercial or open-source — offers outcome 2 at all, or proofs for outcomes 1 and 3.", 13.5, YELLOW, False)])

# ===== SECTION: FOUR IDEAS =====
section("Part 3", "Four ideas that make it possible", "Each one is a checkable claim: a theorem, a verified computation, or a counterexample.", YELLOW)

# 9 — IDEA 1 CERTIFICATES
s = new_slide("Idea 1 of 4", "Infeasibility certificates: proving a board impossible", YELLOW,
              notes="A cut certificate: draw a boundary; count nets that MUST cross it; compute how much room exists at legal width+clearance. Demand > capacity = impossible, and the arithmetic is grade-school checkable.")
bullets(s, 0.55, 1.75, 5.9, [
    [("Draw a ", 14, TEXT, False), ("boundary", 14, YELLOW, True), (" through the board. Some nets ", 14, TEXT, False), ("must", 14, TEXT, True), (" cross it (their pins are on both sides).", 14, TEXT, False)],
    [("The boundary has finite room: its length fits only so many tracks at legal width + clearance.", 14, TEXT, False)],
    [("If ", 14, TEXT, False), ("demand > capacity", 14, RED, True), (", no legal routing exists. Period. The check is integer arithmetic in nanometers.", 14, TEXT, False)],
    [("Finding the cut is hard (LP duality / Farkas witness does the searching). ", 13.5, TEXT, False), ("Checking it is trivial", 13.5, GREEN, True), (" — that asymmetry is what makes the proof valuable.", 13.5, TEXT, False)],
    [("Every certificate is re-derived by the ", 13.5, TEXT, False), ("independent verifier", 13.5, GREEN, True), (" before it may be emitted.", 13.5, TEXT, False)],
], size=14, gap=9)
dx, dy = 6.9, 1.85
txt(s, dx, dy-0.3, 5.5, 0.3, [("A CUT CERTIFICATE", 11, DIM, True)])
panel(s, dx, dy, 5.6, 3.5, fill=PANEL2, line_color=GRIDLN)
panel(s, dx+1.7, dy+0.25, 2.1, 1.15, fill=RGBColor(0x2A,0x33,0x40), radius=False)
panel(s, dx+1.7, dy+2.1, 2.1, 1.15, fill=RGBColor(0x2A,0x33,0x40), radius=False)
line(s, dx+2.75, dy+1.4, dx+2.75, dy+2.1, YELLOW, 3.5, dash=True)
txt(s, dx+2.9, dy+1.55, 2.6, 0.4, [("the cut: 3.1 mm of room", 11, YELLOW, True)])
for i in range(5):
    c = [GREEN,ORANGE,BLUE,PURPLE,RED][i]
    xx = dx+0.35
    polyline(s, [(xx, dy+0.5+i*0.28), (dx+1.45, dy+0.5+i*0.28), (dx+2.4+i*0.13, dy+1.45+ (0.1*i)), (dx+2.4+i*0.13, dy+2.0)], c, 2.2)
txt(s, dx+0.2, dy+3.6, 5.5, 0.75, [("demand: 5 nets × (0.5 w + 0.5 clr) = 5.0 mm   >   capacity: 3.1 mm  ⇒  ", 12.5, TEXT, False), ("IMPOSSIBLE — provably", 12.5, RED, True)], )

# 10 — REPAIR MENU
s = new_slide("Idea 1, continued", "Failure with a price list, not a shrug", YELLOW,
              notes="The LP dual values tell you which constraint is binding and by how much — that converts directly into minimal fixes with costs. This is absent from every EDA tool we know of.")
txt(s, 0.55, 1.75, 12, 0.4, [("The same math that finds the cut also prices the smallest ways OUT of it (from the LP duals):", 14.5, TEXT, False)])
rows = [
    ["#", "Suggested repair", "Cost model", "New verdict if applied"],
    ["1", "Widen the choke channel by 0.48 mm", "board area +0.4%", ("becomes ROUTABLE", GREEN, True)],
    ["2", "Move connector J3 up 2.0 mm", "placement edit, zero area", ("becomes ROUTABLE", GREEN, True)],
    ["3", "Relax clearance 0.20 → 0.18 mm (class B nets)", "needs fab approval", ("becomes ROUTABLE", GREEN, True)],
    ["4", "Do nothing", "—", ("stays CERTIFIED-INFEASIBLE", RED, True)],
]
table(s, 0.55, 2.35, 12.2, rows, [0.5, 5.4, 3.0, 3.3], sizes=(12.5,12.5), row_h=0.42)
panel(s, 0.55, 4.85, 12.2, 1.6)
txt(s, 0.85, 5.05, 11.6, 0.4, [("Why this matters for the field", 14, YELLOW, True)])
txt(s, 0.85, 5.5, 11.6, 0.9, [("Today, a failed autoroute gives an engineer nothing to act on. A certificate + priced repairs turns “the tool gave up” into “the board is over-constrained HERE, and the cheapest fix costs THIS.” To our knowledge no published or commercial router produces either object.", 13.5, DIM, False)])

# 11 — IDEA 2 HOMOTOPY + T3.1
s = new_slide("Idea 2 of 4", "Homotopy classes + a finiteness theorem (T3.1)", YELLOW,
              notes="Routes that squeeze the same way around the same obstacles are one class. The theorem: length grows at least linearly in the word length k — so under any cost bound only finitely many classes can matter, with an explicit budget.")
bullets(s, 0.55, 1.75, 5.9, [
    [("Two routes are ", 14, TEXT, False), ("equivalent", 14, YELLOW, True), (" if one slides into the other without crossing an obstacle. A class = “which side of each obstacle”.", 14, TEXT, False)],
    [("Encode a class as a ", 14, TEXT, False), ("word", 14, BLUE, True), (": the sequence of obstacle sides the route passes (length k).", 14, TEXT, False)],
    [("Theorem T3.1: ", 14, GREEN, True), ("every route in a class of word-length k has length ≥ c·(k−1), with c a computable constant of the board.", 14, TEXT, False)],
    [("Consequence: under any cost bound B, only words with ", 14, TEXT, False), ("k ≤ B/c + 1", 14, GREEN, True), (" can matter — the infinite space of detours becomes ", 14, TEXT, False), ("provably finite", 14, GREEN, True), (", with an explicit termination budget.", 14, TEXT, False)],
    [("This is the kind of statement a theory reviewer can sit down and check.", 13.5, DIM, False)],
], size=14, gap=9)
dx, dy = 6.95, 1.9
txt(s, dx, dy-0.3, 5.4, 0.3, [("TWO HOMOTOPY CLASSES, SAME ENDPOINTS", 11, DIM, True)])
panel(s, dx, dy, 5.5, 3.3, fill=PANEL2, line_color=GRIDLN)
dot(s, dx+0.5, dy+1.65, 0.16, GOLD); dot(s, dx+5.0, dy+1.65, 0.16, GOLD)
ob = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(dx+2.4), Inches(dy+1.15), Inches(1.0), Inches(1.0))
ob.fill.solid(); ob.fill.fore_color.rgb = RGBColor(0x2A,0x33,0x40); ob.line.fill.background(); ob.shadow.inherit=False
polyline(s, [(dx+0.5,dy+1.65),(dx+1.6,dy+1.0),(dx+2.5,dy+0.75),(dx+3.6,dy+0.8),(dx+4.4,dy+1.2),(dx+5.0,dy+1.65)], GREEN, 2.6)
polyline(s, [(dx+0.5,dy+1.65),(dx+1.6,dy+2.3),(dx+2.6,dy+2.6),(dx+3.7,dy+2.5),(dx+4.5,dy+2.1),(dx+5.0,dy+1.65)], BLUE, 2.6)
txt(s, dx+2.2, dy+0.4, 3, 0.3, [("class “above” — word: (O, +)", 11, GREEN, True)])
txt(s, dx+2.2, dy+2.75, 3, 0.3, [("class “below” — word: (O, −)", 11, BLUE, True)])
panel(s, dx, dy+3.5, 5.5, 0.95, fill=PANEL)
txt(s, dx+0.2, dy+3.62, 5.2, 0.75, [("length(route) ≥ c · (k − 1)", 15, GREEN, True), ("     ⇒ cost bound B explores ≤ finitely many words", 12, DIM, False)])

# 12 — IDEA 3 CONVEX CORE
s = new_slide("Idea 3 of 4", "A convex-geometry core under variable clearance", YELLOW,
              notes="Within one homotopy class, the shortest path pulls taut like a string around pulleys. Length as a function of clearance radii is convex; its Hessian is a tangent-chord Laplacian — verified numerically to 1e-8. Convexity is what makes joint optimization tractable.")
bullets(s, 0.55, 1.75, 5.9, [
    [("Fix a homotopy class; pull the route ", 14, TEXT, False), ("taut", 14, YELLOW, True), (" — it hugs obstacle boundaries like a string around pulleys, leaving at tangent points.", 14, TEXT, False)],
    [("Now let the ", 14, TEXT, False), ("clearance radii vary", 14, BLUE, True), (" (wider traces need bigger standoff). Path length becomes a function of those radii.", 14, TEXT, False)],
    [("Result: that function is ", 14, TEXT, False), ("convex", 14, GREEN, True), (", and its second-derivative matrix has a clean closed form — a ", 14, TEXT, False), ("“tangent-chord Laplacian”", 14, GREEN, True), (".", 14, TEXT, False)],
    [("Verified numerically against finite differences to ", 14, TEXT, False), ("1e-8", 14, GREEN, True), (" across randomized instances.", 14, TEXT, False)],
    [("Convex ⇒ optimizing width and clearance ", 14, TEXT, False), ("jointly with the route", 14, YELLOW, True), (" is tractable, not hopeless. This feeds Idea 4.", 14, TEXT, False)],
], size=14, gap=9)
dx, dy = 6.95, 1.95
txt(s, dx, dy-0.3, 5.4, 0.3, [("TAUT PATH = ARCS AT TANGENTS + STRAIGHT CHORDS", 11, DIM, True)])
panel(s, dx, dy, 5.5, 3.6, fill=PANEL2, line_color=GRIDLN)
dot(s, dx+0.4, dy+3.1, 0.15, GOLD); dot(s, dx+5.1, dy+0.5, 0.15, GOLD)
for (cx, cy, r) in [(dx+1.9, dy+1.9, 0.55), (dx+3.6, dy+1.25, 0.45)]:
    ob = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx-r), Inches(cy-r), Inches(2*r), Inches(2*r))
    ob.fill.solid(); ob.fill.fore_color.rgb = RGBColor(0x2A,0x33,0x40); ob.line.color.rgb = GRIDLN; ob.shadow.inherit=False
    ob2 = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx-r-0.14), Inches(cy-r-0.14), Inches(2*r+0.28), Inches(2*r+0.28))
    ob2.fill.background(); ob2.line.color.rgb = RGBColor(0x4a,0x55,0x66); ob2.line.width=Pt(1.1); ob2.shadow.inherit=False
    try: ob2.line.dash_style
    except Exception: pass
polyline(s, [(dx+0.4,dy+3.1),(dx+1.35,dy+2.45),(dx+1.6,dy+2.32)], GREEN, 2.6)
polyline(s, [(dx+1.6,dy+2.32),(dx+2.4,dy+1.55),(dx+3.15,dy+1.28)], GREEN, 2.6)
polyline(s, [(dx+3.15,dy+1.28),(dx+3.9,dy+0.85),(dx+5.1,dy+0.5)], GREEN, 2.6)
txt(s, dx+0.3, dy+3.7, 5.3, 0.7, [("Hessian of length in the radii = tangent-chord Laplacian — checked to 1e-8. New little piece of geometry.", 11.5, DIM, False)])

# 13 — IDEA 4 JOINT SYNTHESIS
s = new_slide("Idea 4 of 4", "Joint synthesis — with a counterexample that kills the standard pipeline", YELLOW,
              notes="Standard flow picks widths first, then routes. The two-net channel: width-first commits a fat trace that blocks the second net; joint optimization slims both and routes. Any width-first pipeline fails this instance — a constructive dominance proof.")
txt(s, 0.55, 1.7, 12.2, 0.4, [("Standard EDA flow: choose widths first (from impedance/current tables), THEN route. We optimize width, clearance and topology together — and there is a concrete instance where every width-first pipeline provably fails:", 13.5, TEXT, False)])
# two panels
for (px, label, ok) in [(0.55, "WIDTH-FIRST (any such pipeline)", False), (6.85, "JOINT SYNTHESIS (ours)", True)]:
    panel(s, px, 2.35, 5.9, 3.3, fill=PANEL2, line_color=GRIDLN)
    txt(s, px+0.2, 2.45, 5.5, 0.3, [(label, 11.5, RED if not ok else GREEN, True)])
    panel(s, px+0.4, 2.9, 1.1, 2.3, fill=RGBColor(0x2A,0x33,0x40), radius=False)
    panel(s, px+4.4, 2.9, 1.1, 2.3, fill=RGBColor(0x2A,0x33,0x40), radius=False)
    if not ok:
        polyline(s, [(px+0.2,3.35),(px+1.7,3.35),(px+2.0,3.55),(px+3.9,3.55),(px+4.2,3.35),(px+5.7,3.35)], YELLOW, 7)
        line(s, px+2.6, 4.35, px+3.3, 5.05, RED, 3.5); line(s, px+2.6, 5.05, px+3.3, 4.35, RED, 3.5)
        txt(s, px+0.2, 5.35, 5.5, 0.6, [("Table says net 1 needs 0.9 mm width → it fills the channel. Net 2: impossible. Pipeline fails.", 11, DIM, False)])
    else:
        polyline(s, [(px+0.2,3.3),(px+1.8,3.3),(px+2.1,3.45),(px+3.8,3.45),(px+4.1,3.3),(px+5.7,3.3)], YELLOW, 4)
        polyline(s, [(px+0.2,4.5),(px+1.8,4.5),(px+2.1,4.65),(px+3.8,4.65),(px+4.1,4.5),(px+5.7,4.5)], GREEN, 4)
        txt(s, px+0.2, 5.35, 5.5, 0.6, [("Joint solver proves 0.62 mm each still meets impedance within tolerance → both nets route legally.", 11, DIM, False)])
txt(s, 0.55, 5.95, 12.2, 0.6, [("The instance is small enough to check by hand, and the impossibility side is itself a cut certificate: width-first's choice makes demand exceed capacity. ", 13, TEXT, False), ("Staged flows are dominated — constructively.", 13, YELLOW, True)])

# ===== SECTION: SYSTEM =====
section("Part 4", "The system that enforces honesty", "60k lines of Rust where floats never decide legality, reruns are byte-identical, and refusals must explain themselves.", GREEN)

# 14 — PIPELINE
s = new_slide("The system", "Pipeline: every stage leaves checkable artifacts", GREEN,
              notes="Stages 0-6. Certify-first tries to prove impossibility cheaply before searching. The verifier is a separate crate that re-parses the OUTPUT FILE and re-measures everything with integer math. Stage 6 runs KiCad's own DRC as an outside referee.")
stages = [
    ("0 · parse +\nphysics", BLUE, "widths from current/temp (IPC-2221 form) and impedance fits"),
    ("1 · certify\nfirst", RED, "try to PROVE infeasibility before searching"),
    ("2-3 · route\n(negotiated)", YELLOW, "PathFinder-style pricing, exact acceptance"),
    ("4 · realize\n+ emit", ORANGE, "arcs, tapers, serpentines; write KiCad file"),
    ("5 · verify\n(independent)", GREEN, "re-parse the FILE, re-measure in exact i128"),
    ("6 · fab gate", PURPLE, "KiCad's own DRC as an outside referee"),
]
x = 0.55
for name, c, d in stages:
    box(s, x, 2.0, 1.86, 0.85, PANEL, name, 12.5, c, True)
    txt(s, x, 3.0, 1.86, 1.3, [(d, 10.5, DIM, False)], align=PP_ALIGN.CENTER)
    if x > 0.6: line(s, x-0.24, 2.42, x-0.02, 2.42, DIM, 2, arrow=True)
    x += 2.06
panel(s, 0.55, 4.55, 12.2, 1.85)
txt(s, 0.85, 4.75, 11.5, 0.4, [("Three laws, enforced by the test suite", 14.5, GREEN, True)])
bullets(s, 0.85, 5.2, 11.5, [
    [("Exactness: ", 13.5, TEXT, True), ("all legality predicates are integer arithmetic in nanometers (i128). Floats exist only in costs — a float can never declare copper legal.", 13.5, TEXT, False)],
    [("Determinism: ", 13.5, TEXT, True), ("same input + seed ⇒ byte-identical output, verified by committed hashes over the whole 21-board bench on every merge.", 13.5, TEXT, False)],
    [("Honest refusal: ", 13.5, TEXT, True), ("UNDECIDED must carry its true reason + retry hint; a fabricated reason fails the build (this caught a real bug — Part 6).", 13.5, TEXT, False)],
], size=13.5, gap=5, mcolor=GREEN)

# 15 — PHYSICS
s = new_slide("The system", "Physics-derived rules: widths are computed, not guessed", GREEN,
              notes="Per net: current + max temperature rise -> IPC-2221-form width floor (±15% band). Impedance target -> Wheeler-form fits inverted into a width window per layer using the real stackup. Diff pairs get (width,gap) jointly from the coupled fit; skew fixed by sized serpentines and independently re-measured.")
bullets(s, 0.55, 1.75, 6.1, [
    [("Current-carrying: ", 14, YELLOW, True), ("i (µA) + allowed temp rise (mK) → minimum width per layer (IPC-2221 form, ±15% stated band). Verify-gated: emitted width below the floor = hard violation.", 13.5, TEXT, False)],
    [("Impedance: ", 14, BLUE, True), ("target Z₀ (mΩ) → Wheeler-form microstrip/stripline fits, inverted into a per-(net, layer) width window using the board's real stackup (εr, heights).", 13.5, TEXT, False)],
    [("Differential pairs: ", 14, GREEN, True), ("(width, gap) solved jointly from the coupled fit; pair routed as one symmetric column.", 13.5, TEXT, False)],
    [("Skew: ", 14, ORANGE, True), ("corners make one member shorter — sized serpentine meanders re-balance it; the verifier re-measures skew independently and fails the pair if over budget.", 13.5, TEXT, False)],
], size=14, gap=9, mcolor=GREEN)
dx, dy = 7.1, 1.95
txt(s, dx, dy-0.3, 5.3, 0.3, [("SERPENTINE SKEW REPAIR", 11, DIM, True)])
panel(s, dx, dy, 5.3, 2.2, fill=PANEL2, line_color=GRIDLN)
polyline(s, [(dx+0.2,dy+0.6),(dx+5.1,dy+0.6)], BLUE, 3)
pts = [(dx+0.2,dy+1.5)]
xx = dx+0.9
for i in range(4):
    pts += [(xx,dy+1.5),(xx,dy+1.1),(xx+0.35,dy+1.1),(xx+0.35,dy+1.5)]
    xx += 0.8
pts += [(dx+5.1,dy+1.5)]
polyline(s, pts, GREEN, 3)
txt(s, dx+0.2, dy+2.3, 5.2, 0.8, [("added length per period: ΔL = 2a + 2(π−4)ρ — solved for period count + amplitude to hit the target, then re-verified. Equal lengths ⇒ signals arrive together.", 11, DIM, False)])
panel(s, dx, dy+3.15, 5.3, 1.15, fill=PANEL)
txt(s, dx+0.2, dy+3.3, 5.0, 0.9, [("If physics makes a board impossible (needed width > available room), that too becomes a ", 12, TEXT, False), ("certificate", 12, RED, True), (" — not a crash.", 12, TEXT, False)])

# ===== SECTION: RESULTS =====
section("Part 5", "Results", "21 internal benchmarks, then 10 real open-hardware boards pulled from GitHub — reported honestly, failures included.", ORANGE)

# 16 — INTERNAL BENCH
s = new_slide("Results — internal benchmark", "21 boards: 18 routed perfect, 3 proved impossible", ORANGE,
              notes="The internal suite stresses escape routing, congestion, diff pairs, multilayer vias. GREEN = 100% + 0 violations + independently verified. The choke family are deliberately impossible boards — the router PROVED it instead of failing.")
chip(s, 0.55, 1.9, 2.9, "18 / 18", GREEN, "routable boards ROUTED — 100% nets, 0 violations, verified")
chip(s, 3.6, 1.9, 2.9, "3 / 3", RED, "impossible boards CERTIFIED infeasible (cut certificates)")
chip(s, 6.65, 1.9, 2.9, "0", YELLOW, "false claims — every verdict re-checked independently")
chip(s, 9.7, 1.9, 3.0, "byte-exact", BLUE, "same seed ⇒ identical output, hash-pinned in CI")
rows = [
    ["highlight board", "what it stresses", "result", "gap vs. certified lower bound"],
    ["escape16", "BGA-style pin escape, one-track lanes", ("ROUTED", GREEN, True), "23.7%"],
    ["diffpair", "coupled pair + U-turn skew, serpentine repair", ("ROUTED", GREEN, True), "skew within 0.25 mm budget"],
    ["buried4l", "4-layer blind/buried via discipline", ("ROUTED", GREEN, True), "3.4%"],
    ["tightchannel", "exact-fit channel (1 track of slack)", ("ROUTED", GREEN, True), "2.05%"],
    ["choke3 / choke5 / choke2l", "channels with provably insufficient capacity", ("CERTIFIED INFEASIBLE", RED, True), "cut: demand > capacity, exact"],
]
table(s, 0.55, 3.25, 12.2, rows, [2.6, 4.6, 2.6, 2.4], sizes=(12,12), row_h=0.42)
txt(s, 0.55, 6.0, 12.2, 0.6, [("Median optimality gap on routed boards ≈ 5% — i.e. the answer is not just legal, it is provably within a few percent of the shortest possible wirelength.", 13.5, DIM, False)])

# 17 — GAUNTLET SETUP
s = new_slide("Results — the real-world gauntlet", "10 real boards, pulled straight from GitHub", ORANGE,
              notes="Not our benchmarks — other people's real hardware, chosen to escalate: 2 layers to 16 layers, hobby FPGA boards to laptop mainboards and DDR test boards. One tool ingests all of them automatically (version porting, rule extraction from the board's own netclasses).")
rows = [
    ["board", "layers", "nets", "what it is"],
    ["Omega MSX", "2", "407", "retro-computer mainboard"],
    ["ecp5-mini", "4", "149", "FPGA board with a 256-ball BGA (the escape-routing killer)"],
    ["OrangeCrab", "6", "170", "FPGA + DDR3 memory"],
    ["CNH Functional Tester", "4", "765", "industrial test rig (ships unrouted!)"],
    ["Zynq DFT board", "8", "302", "SoC test board"],
    ["LPDDR4 test board", "8", "670", "memory test platform (Antmicro)"],
    ["Jetson Orin baseboard", "8", "799", "AI computer carrier board"],
    ["DDR4 RDIMM tester", "12", "919", "server-memory test board"],
    ["SODIMM DDR5 tester", "12", "762", "62 MB KiCad-9 file, 12 layers"],
    ["System76 Virgo", "10", "1,517", "a real laptop mainboard"],
]
table(s, 0.55, 1.8, 12.2, rows, [3.3, 1.0, 1.0, 6.9], sizes=(12,11.5), row_h=0.38)
txt(s, 0.55, 6.15, 12.2, 0.6, [("Ingestion is automatic: KiCad version porting (2017-2024 dialects), rule extraction from each board's own netclasses, pad/outline normalization — no hand-editing per board.", 12.5, DIM, False)])

# 18 — CNH RESULT (image)
s = new_slide("Results — full success", "CNH Functional Tester: routed complete, confirmed by KiCad itself", ORANGE,
              notes="765 nets, 4 layers. Dave routed 100% with 0 violations in 237s. Then we asked KiCad's own engine: 0 unconnected items. The optimality certificate says within 21% of the theoretical shortest wirelength (power routed as tracks).")
try:
    s.shapes.add_picture(os.path.join(HERE, "cnh_full.png"), Inches(0.45), Inches(1.6), height=Inches(4.9))
except Exception: pass
x0 = 8.2
chip(s, x0, 1.75, 4.4, "100%", GREEN, "nets connected (765 nets, all pins)")
chip(s, x0, 2.9, 4.4, "0 + 0", GREEN, "our violations + KiCad-reported unconnected items")
chip(s, x0, 4.05, 4.4, "237 s", BLUE, "wall time, plain CPU")
chip(s, x0, 5.2, 4.4, "≤ 21%", YELLOW, "certified distance from optimal wirelength")
txt(s, 0.55, 6.6, 12.4, 0.4, [("Independently cross-checked: KiCad 10's connectivity engine reports zero unconnected items on our output file — the referee is not our code.", 12.5, DIM, False)])

# 19 — ECP5 BGA
s = new_slide("Results — the hard one", "ecp5-mini: a 256-ball BGA, and an honest UNDECIDED", ORANGE,
              notes="BGA escape: 256 pads at 0.8mm pitch; inner balls need dogbone vias to inner layers. Dave reached 91.9%-92.6% and REFUSED to claim success — 6 opens stuck. That refusal, with its reason, is the feature: no false positives.")
dx, dy = 0.55, 1.85
txt(s, dx, dy-0.25, 5.0, 0.3, [("WHY BGAs ARE THE HARD CASE — DOGBONE ESCAPE", 11, DIM, True)])
panel(s, dx, dy, 5.4, 2.5, fill=PANEL2, line_color=GRIDLN)
for i in range(5):
    for j in range(4):
        bx, by = dx+0.55+i*0.75, dy+0.4+j*0.5
        dot(s, bx, by, 0.17, GOLD)
        if 0<i<4 and 0<j<3:
            line(s, bx, by, bx+0.24, by+0.17, TEXT, 1.6)
            dot(s, bx+0.28, by+0.20, 0.10, RGBColor(0xEE,0xEE,0xEE), line_color=RGBColor(0x11,0x11,0x11))
txt(s, dx+0.15, dy+2.55, 5.2, 0.65, [("Outer rows escape sideways; inner balls need a short stub + via (“dogbone”) down to inner layers — hundreds of them, all fighting for the same room.", 10.5, DIM, False)])
try:
    s.shapes.add_picture(os.path.join(HERE, "ecp5_dave.png"), Inches(6.3), Inches(1.55), height=Inches(4.55))
except Exception: pass
bullets(s, 0.55, 4.85, 5.5, [
    [("91.9% connected, 175 real dogbone vias placed, then: ", 12.5, TEXT, False), ("UNDECIDED", 12.5, ORANGE, True), (" — “iteration budget spent, 6 opens.”", 12.5, TEXT, False)],
    [("It will not claim what it cannot verify. ", 12.5, TEXT, False), ("The refusal is the feature.", 12.5, YELLOW, True)],
    [("(Part 6 shows the same board at 92.6% with rules auto-extracted — and what removes the wall entirely.)", 11.5, DIM, False)],
], size=12.5, gap=6, mcolor=ORANGE)

# 20 — ECP5 SIDE BY SIDE
s = new_slide("Results — reference point", "Same board: the shipped human routing vs. ours", ORANGE,
              notes="Left: the human-routed board that actually shipped (3,883 segments, 210 vias, weeks of work). Right: dave's 20-minute attempt (92%, honest refusal on the last 6 nets). Compare texture: humans comb into lanes; the solver draws geodesics.")
try:
    s.shapes.add_picture(os.path.join(HERE, "ecp5_human.png"), Inches(0.5), Inches(1.75), height=Inches(4.5))
    s.shapes.add_picture(os.path.join(HERE, "ecp5_dave.png"), Inches(6.9), Inches(1.75), height=Inches(4.5))
except Exception: pass
txt(s, 0.6, 6.3, 5.9, 0.4, [("HUMAN (shipped): 3,883 segments · 210 vias · days-to-weeks", 12, TEXT, True)])
txt(s, 7.0, 6.3, 5.9, 0.4, [("DAVE: 1,413 segments · 177 vias · 16 minutes · 91.9% + honest refusal", 12, TEXT, True)])
txt(s, 0.6, 6.68, 12.2, 0.35, [("Different aesthetics: humans comb parallel lanes; the solver draws shortest legal geodesics. Electrically equivalent where complete — readability post-pass is on the roadmap.", 11.5, DIM, False)])

# 21 — GAUNTLET TABLE (the wall)
s = new_slide("Results — the honest table", "The full gauntlet: 1 clean win, 1 near-miss, and a wall", ORANGE,
              notes="This table is the paper's honesty. CNH routed; ecp5 92.6%. Everything bigger either timed out (25 min cap) or was REFUSED by the complexity guard: grids above the 8M-node cap. The refusals are honest — and they diagnose exactly what to fix (Part 6).")
rows = [
    ["board", "layers/nets", "verdict", "detail"],
    ["CNH tester", "4 / 765", ("ROUTED", GREEN, True), "100%, 0 DRC, KiCad: 0 unconnected, 237 s"],
    ["ecp5-mini", "4 / 149", ("UNDECIDED 92.6%", YELLOW, True), "auto-extracted rules; 6 opens; refuses to overclaim"],
    ["Omega MSX", "2 / 407", ("TIMEOUT", ORANGE, True), "still routing at the 25-min cap"],
    ["OrangeCrab", "6 / 170", ("TIMEOUT (1.9%)", ORANGE, True), "DDR3 + BGA-381; barely started at cap"],
    ["Jetson Orin", "8 / 799", ("TIMEOUT", ORANGE, True), "no verdict inside cap"],
    ["LPDDR4 tester", "8 / 670", ("TIMEOUT", ORANGE, True), "no verdict inside cap"],
    ["Zynq DFT", "8 / 302", ("INGESTED, unrouted", ORANGE, True), "KiCad-5 dialect ported; route owed"],
    ["DDR4 RDIMM", "12 / 919", ("REFUSED", RED, True), "“grid would need 66M nodes (cap 8M)” — honest"],
    ["SODIMM DDR5", "12 / 762", ("REFUSED", RED, True), "same guard, 3 seconds — honest"],
    ["System76 Virgo", "10 / 1,517", ("REFUSED", RED, True), "laptop mainboard; guard refuses before search"],
]
table(s, 0.55, 1.8, 12.2, rows, [2.5, 1.35, 2.35, 6.0], sizes=(12,11.5), row_h=0.4)
txt(s, 0.55, 6.15, 12.2, 0.55, [("Score vs. the “fab-ready” bar: 1/10. Every non-answer states its true cause. The pattern in the reds and oranges is one diagnosis — and it is fixable (next).", 13, YELLOW, False)])

# ===== SECTION: GPU =====
section("Part 6", "Breaking the wall with a GPU", "The refusals share one cause: a sequential search that cannot scale. The fix is mathematical, not just faster hardware.", PURPLE)

# 22 — DIAGNOSIS
s = new_slide("Scaling", "Diagnosis: one core, one cell at a time, 36-million-node boards", PURPLE,
              notes="Two compounding limits: node cap (memory/time guard at 8M) and sequential A*. Virgo needs 36M nodes; DDR tester 66M. Profiling: 99% of wall is the search+acceptance chain. GPU can't run a chain — so the chain has to go.")
bullets(s, 0.55, 1.8, 6.0, [
    [("Profiled: ", 14, TEXT, False), ("~99% of wall time is the sequential search chain", 14, PURPLE, True), (" (A* expands one cell at a time; nets route one at a time).", 14, TEXT, False)],
    [("Big boards refuse before starting: Virgo needs a ", 14, TEXT, False), ("36M-node grid", 14, RED, True), (", the DDR tester 66M — the guard caps at 8M nodes.", 14, TEXT, False)],
    [("A GPU has ~10,000 cores — but ", 14, TEXT, False), ("a chain cannot be parallelized", 14, YELLOW, True), (". Buying a faster GPU changes nothing; the algorithm must change shape.", 14, TEXT, False)],
], size=14, gap=10, mcolor=PURPLE)
dx, dy = 7.0, 1.9
txt(s, dx, dy-0.28, 5.3, 0.3, [("SEQUENTIAL CHAIN vs PARALLEL RELAXATION", 11, DIM, True)])
panel(s, dx, dy, 5.4, 1.15, fill=PANEL2, line_color=GRIDLN)
for i in range(7):
    b = box(s, dx+0.25+i*0.72, dy+0.35, 0.5, 0.45, PANEL, str(i+1), 11, TEXT, False)
    if i<6: line(s, dx+0.25+i*0.72+0.5, dy+0.57, dx+0.25+(i+1)*0.72, dy+0.57, DIM, 1.6, arrow=True)
txt(s, dx+0.2, dy+0.02, 5, 0.3, [("A*: one expansion per step — hours on 36M nodes", 10.5, DIM, False)])
panel(s, dx, dy+1.4, 5.4, 2.0, fill=PANEL2, line_color=GRIDLN)
for i in range(8):
    for j in range(4):
        cellb = box(s, dx+0.25+i*0.63, dy+1.68+j*0.42, 0.44, 0.32, PANEL, "", 9, TEXT, False)
line(s, dx+2.0, dy+1.55, dx+3.4, dy+1.55, GREEN, 2.2, arrow=True)
txt(s, dx+0.2, dy+3.42, 5.2, 0.35, [("relaxation: EVERY cell updates simultaneously, sweep after sweep", 10.5, GREEN, False)])

# 23 — FIXPOINT IDEA
s = new_slide("Scaling", "The replacement: whole-grid fixpoint sweeps (with a determinism theorem)", PURPLE,
              notes="Min-plus relaxation: every cell repeatedly takes min over neighbors of (dist + edge cost) until nothing changes. Theorem: with non-negative costs the converged field is the unique least fixpoint — bit-identical regardless of update schedule. GPU timing cannot change answers. Adversary re-proved it, and found+fixed a real flaw in path extraction.")
bullets(s, 0.55, 1.8, 6.1, [
    [("Replace the walk with ", 14, TEXT, False), ("min-plus relaxation", 14, PURPLE, True), (": every cell updates dist = min over neighbors (their dist + edge cost); repeat to convergence. Thousands of cells per GPU tick.", 14, TEXT, False)],
    [("Theorem (schedule independence): ", 14, GREEN, True), ("with non-negative costs the converged field is the unique least fixpoint — the ", 14, TEXT, False), ("same bits", 14, GREEN, True), (" no matter the update order. GPU warp timing mathematically cannot change any answer.", 14, TEXT, False)],
    [("Negotiation batches: freeze congestion prices, route ", 14, TEXT, False), ("all victim nets in one dispatch", 14, YELLOW, True), (", reprice once per round (PathFinder semantics preserved).", 14, TEXT, False)],
    [("Adversarial review re-proved the theorem — and ", 14, TEXT, False), ("found a real flaw", 14, RED, True), (" in the path-extraction corollary (float absorption ⇒ possible infinite walk). Fixed with a strict-decrease rule + step budget before any code shipped.", 13.5, TEXT, False)],
], size=14, gap=9, mcolor=PURPLE)
dx, dy = 7.15, 1.95
txt(s, dx, dy-0.28, 5.2, 0.3, [("TRUST BOUNDARY", 11, DIM, True)])
panel(s, dx, dy, 5.2, 1.7, fill=PANEL2, line_color=PURPLE)
txt(s, dx+0.2, dy+0.12, 4.8, 0.35, [("GPU — proposes (untrusted)", 13, PURPLE, True)])
txt(s, dx+0.2, dy+0.5, 4.8, 1.1, [("distance fields · candidate paths · congestion scans — all steering, all disposable", 11.5, DIM, False)])
line(s, dx+2.6, dy+1.7, dx+2.6, dy+2.15, TEXT, 2.4, arrow=True)
panel(s, dx, dy+2.2, 5.2, 1.7, fill=PANEL2, line_color=GREEN)
txt(s, dx+0.2, dy+2.32, 4.8, 0.35, [("CPU — disposes (trusted)", 13, GREEN, True)])
txt(s, dx+0.2, dy+2.7, 4.8, 1.1, [("exact i128 acceptance · certificates · homotopy budgets · independent verifier — unchanged code, unchanged proofs", 11.5, DIM, False)])
txt(s, dx, dy+4.05, 5.2, 0.6, [("A GPU bug can waste time. It cannot fake a legal board.", 12.5, YELLOW, True)])

# 24 — GPU RESULTS
s = new_slide("Scaling", "First hardware results (RTX 3090): bit-perfect, at scale", PURPLE,
              notes="Kernels implemented and tested on real hardware. 46,080 adversarial cost-vectors: GPU and CPU reference agree to the bit, including u16 wraparound corners. The exact-scan port matches the trusted conflict scanner list-for-list on all 21 boards. The laptop-mainboard-sized memory arena allocates. The default CPU path is hash-provably untouched. One target missed honestly: sweep bandwidth 278 vs 400 GB/s goal.")
chip(s, 0.55, 1.85, 3.9, "46,080 / 46,080", GREEN, "adversarial test vectors: GPU == CPU to the bit")
chip(s, 4.6, 1.85, 3.9, "21 / 21 boards", GREEN, "exact-scan port matches the trusted scanner list-for-list")
chip(s, 8.65, 1.85, 4.1, "36M nodes / 19 GB", BLUE, "laptop-mainboard-scale arena allocated on the 3090")
chip(s, 0.55, 3.0, 3.9, "21 / 21 hashes", YELLOW, "default path byte-identical (GPU off) — proven, not promised")
chip(s, 4.6, 3.0, 3.9, "278 GB/s", ORANGE, "sweep bandwidth vs 400 target — missed, reported, tuning owed")
chip(s, 8.65, 3.0, 4.1, "0", GREEN, "certificates or proofs touched by GPU code (by construction)")
panel(s, 0.55, 4.35, 12.2, 1.95)
txt(s, 0.85, 4.55, 11.6, 0.4, [("Speed projections — adversary-audited, deliberately conservative", 14.5, PURPLE, True)])
rows = [
    ["board class", "claimed by design draft", "after adversarial re-audit", "status"],
    ["small internal boards", "10–50×", "4–6× end-to-end", "modeled"],
    ["CNH-class (5M nodes)", "—", "≥ 4× (gate: ≤ 60 s)", "gated target"],
    ["Virgo-class (36M nodes)", "“100–400×”", ("RETRACTED → 40–120× expected, ≥20× gated", YELLOW, True), "gated target"],
]
table(s, 0.85, 5.0, 11.6, rows, [2.9, 2.6, 4.3, 1.8], sizes=(11.5,11.5), row_h=0.36)

# 25 — ADVERSARIAL METHOD
s = new_slide("Method", "Built adversarially: every design survives an attack before it ships", PURPLE,
              notes="Process disclosure: multi-agent AI pipeline — designer produces spec; independent adversary tries to break it (determinism, proof contamination, dishonest speedups); an auditor swept the whole codebase claim-by-claim. Findings: 6 must-fix holes in GPU design, a retracted speedup claim, and a live honesty bug in the released code — found by our own audit, fixed with a regression test.")
cols = [
    ("Design", BLUE, "A designer agent writes the full spec: kernels, memory layout, milestones, expected speedups — with file-level detail (49 KB of it)."),
    ("Attack", RED, "An independent adversary re-proves every theorem and re-derives every number. Result here: theorem CONFIRMED, 6 must-fix holes found, the 100–400× claim RETRACTED to 40–120×."),
    ("Audit", GREEN, "A code-audit fleet verified the implementation claim-by-claim (file:line). It found a live honesty bug — refusal reasons being swallowed — now fixed with a pinned regression test."),
]
x = 0.55
for name, c, body in cols:
    panel(s, x, 1.85, 3.95, 3.3)
    txt(s, x+0.25, 2.1, 3.4, 0.4, [(name, 17, c, True)])
    txt(s, x+0.25, 2.6, 3.5, 2.4, [(body, 13, TEXT, False)])
    x += 4.12
txt(s, 0.55, 5.4, 12.2, 0.9, [("Disclosure: the build itself uses a multi-agent AI pipeline (designs, attacks, audits, and code are agent-produced under human direction, with every gate enforced by deterministic tests). The honesty machinery exists precisely so that ", 13, DIM, False), ("nothing depends on trusting the process — only on checking the artifacts.", 13, YELLOW, True)])

# ===== SECTION: PAPER =====
section("Part 7", "The case for a paper", "What is new, what is not, what is honestly unfinished.", TEXT)

# 26 — RELATED WORK
s = new_slide("Related work", "What exists, and the gap this fills", TEXT,
              notes="GPU routing exists (GAMER etc.) — but non-deterministic and unverified. PathFinder is standard. Freerouting is the open baseline. Commercial routers are mature but heuristic. NOBODY produces impossibility certificates, priced repairs, or bit-reproducible GPU routing.")
rows = [
    ["system / line of work", "fast?", "real boards?", "deterministic?", "proofs / certificates?"],
    ["Lee / A* maze routing (1961–)", "no", "yes", "yes", "none"],
    ["PathFinder negotiation (FPGA, '95–)", "medium", "yes", "mostly", "none"],
    ["Commercial (Allegro, Altium, TopoR…)", "yes", "yes", "no", "none"],
    ["freerouting (open source)", "medium", "yes", "no", "none"],
    ["GPU routers (GAMER '21, FastGR, InstantGR)", "yes", "chips", "no", "none"],
    [("Ceiling Router (this work)", YELLOW, True), ("gated", YELLOW, True), ("yes (10-board gauntlet)", YELLOW, True), ("byte-exact, GPU==CPU", YELLOW, True), ("routes verified · infeasibility certified · repairs priced", YELLOW, True)],
]
table(s, 0.55, 1.85, 12.2, rows, [3.7, 1.2, 2.0, 2.2, 3.1], sizes=(11.5,11), row_h=0.44)
txt(s, 0.55, 5.0, 12.2, 1.3, [("The last column is the contribution. Formal verification transformed chip design two decades ago; PCB routing never got its equivalent. The nearest neighbors (GPU maze routers) are fast but unverified and non-reproducible; the certificate machinery here has, to our knowledge, ", 13.5, TEXT, False), ("no published counterpart in PCB routing", 13.5, YELLOW, True), (".", 13.5, TEXT, False)])

# 27 — CONTRIBUTIONS
s = new_slide("Contributions", "Five claims a reviewer can actually check", TEXT,
              notes="Each contribution maps to a checkable artifact: a theorem with proof, a verified numerical identity, a counterexample instance, measured tables, or pinned tests in the repository.")
items = [
    ("C1", "Route-or-certify for PCB routing", "ternary verdicts with independently re-checked legality, cut-certificates of infeasibility, and dual-priced repair menus.", YELLOW),
    ("C2", "T3.1 finiteness", "homotopy-class search made provably finite under any cost bound: length ≥ c·(k−1) with computable c — explicit termination budgets.", GREEN),
    ("C3", "Convexity of variable-clearance length", "tangent-chord Laplacian Hessian, numerically verified to 1e-8 — the lever that makes joint optimization tractable.", BLUE),
    ("C4", "Dominance of joint synthesis", "a concrete two-net instance where every width-first pipeline provably fails and joint synthesis routes.", ORANGE),
    ("C5", "Deterministic GPU routing inside a certifying pipeline", "schedule-independence theorem + measured bit-identity on hardware (46,080/46,080), with proofs quarantined from GPU code by construction.", PURPLE),
]
yy = 1.85
for tag, t, d, c in items:
    box(s, 0.55, yy, 0.62, 0.62, PANEL, tag, 14, c, True)
    txt(s, 1.35, yy-0.02, 11.6, 0.4, [(t, 15.5, TEXT, True)])
    txt(s, 1.35, yy+0.38, 11.6, 0.55, [(d, 12.5, DIM, False)])
    yy += 0.98

# 28 — LIMITATIONS
s = new_slide("Honesty section", "Limitations — stated before a reviewer finds them", TEXT,
              notes="Be ahead of every objection: gauntlet score is 1/10 fab-clean today; GPU speedups are gated targets not measurements; copper pours are stripped; DDR length matching designed not built; aesthetics; the unwritten-constraint problem is out of scope by design.")
bullets(s, 0.55, 1.8, 12.0, [
    [("Real-board score today is ", 14, TEXT, False), ("1/10 fab-clean", 14, RED, True), (" — the wall is diagnosed and the kernels pass bit-exactness on hardware, but end-to-end GPU routing of big boards is gated future work, not a result yet.", 14, TEXT, False)],
    [("Speedups are ", 14, TEXT, False), ("projections with gates", 14, YELLOW, True), (" (≥20× on Virgo-class), not measurements — we publish the gates and will report against them.", 14, TEXT, False)],
    [("Copper pours/planes are currently stripped on ingest and re-poured afterward — power-plane boards are routed ", 14, TEXT, False), ("signals-first", 14, TEXT, True), (", which inflates wirelength gaps (CNH: 21%).", 14, TEXT, False)],
    [("DDR-class delay matching (length tuning) is ", 14, TEXT, False), ("designed, not yet built", 14, YELLOW, True), (" — the serpentine machinery exists and is verified for differential pairs.", 14, TEXT, False)],
    [("Output aesthetics: geodesic routes are legal but not human-combed; a readability post-pass is designed.", 14, TEXT, False)],
    [("Constraints that live only in engineers' heads (EMC intent, rework access…) are ", 14, TEXT, False), ("out of scope by design", 14, TEXT, True), (": we solve the written-spec problem and say so.", 14, TEXT, False)],
], size=14, gap=9, mcolor=RED)

# 29 — ROADMAP
s = new_slide("Roadmap", "From here to the full paper", TEXT,
              notes="Milestones with gates: GPU integration behind a flag (bit-identity preserved), then the leave-zero gate on the big boards, then DDR delay tuning, native pours, and the fab-ready gate = KiCad DRC clean under each board's own rules.")
steps = [
    ("NOW", "kernels bit-exact on hardware; honesty + fab-gate instruments landed", GREEN),
    ("M2-M3", "GPU integrated behind a flag; byte-identity CPU==GPU across the full bench (committed hashes)", BLUE),
    ("M4", "the leave-zero gate: Virgo + both DDR testers must leave 0.0% — any real completion beats a refusal; ecp5 ≥ 95% or ≤ 300 s", YELLOW),
    ("M5-M7", "native pours + rules from netclasses + DDR delay-based length matching (the marquee capability)", ORANGE),
    ("M8+", "fab-ready gate: KiCad DRC clean under the board's OWN rules, all 10 boards — the paper's headline table", PURPLE),
]
yy = 1.9
for tag, d, c in steps:
    box(s, 0.55, yy, 1.15, 0.6, PANEL, tag, 13, c, True)
    txt(s, 1.9, yy+0.07, 11.0, 0.5, [(d, 13.5, TEXT, False)])
    if yy > 2.0: line(s, 1.12, yy-0.28, 1.12, yy-0.02, DIM, 1.5)
    yy += 0.92
txt(s, 0.55, 6.5, 12.2, 0.4, [("Every milestone is regression-gated: the 21-board hashes may not move, and no gauntlet board may get worse. Improvements only.", 12.5, DIM, False)])

# 30 — CONCLUSION
s = new_slide(notes="Close on the contract change. One sentence: answers you can check. Then questions.")
panel(s, 0, 3.05, 13.333, 0.05, fill=YELLOW, radius=False)
txt(s, 0.9, 1.7, 11.5, 0.4, [("CONCLUSION", 14, YELLOW, True)])
txt(s, 0.9, 2.15, 11.6, 1.6, [("Fifty years of autorouters answered “trust me.”\nThis one answers “check me.”", 32, TEXT, True)])
bullets(s, 0.9, 4.0, 11.6, [
    [("Routes ship with independent verification; failures ship with checkable impossibility proofs and priced repairs.", 14.5, TEXT, False)],
    [("The math is checkable: a finiteness theorem, a verified convexity result, a dominance counterexample, a determinism theorem.", 14.5, TEXT, False)],
    [("It runs on real hardware against real boards — and reports its own failures in the same tables as its wins.", 14.5, TEXT, False)],
], size=14.5, gap=8, mcolor=YELLOW)
txt(s, 0.9, 6.15, 11, 0.5, [("Thank you — questions welcome.  ", 16, TEXT, True), ("(Every number in this deck traces to a pinned test, a committed hash, or a written audit.)", 12.5, DIM, False)])

prs.save(OUT)
print(f"WROTE {OUT} — {SLIDE_NO[0]} slides")
