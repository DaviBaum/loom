# sec_20_router_zero.py — Program One from zero to the thesis (slides 8–13)
# Blueprint: BLUEPRINT.md MODULE sec_20_router_zero. Facts: FACTS.md §2, §5.
# Contract: from deckkit import *, define build(), never save, never edit deckkit.
from deckkit import *


def _cap(s, x, y, w, text, color=DIM, size=10.5, align=PP_ALIGN.LEFT):
    """Small caption/annotation helper."""
    return txt(s, x, y, w, 0.3, [(text, size, color, False)], align=align)


# ---------------------------------------------------------------- slide 8
def _s08_divider():
    section(
        "Program One",
        "The Ceiling Router",
        "An autorouter that must either route your board perfectly — or hand you a "
        "checkable proof that nobody can. From zero to the math, then real boards.",
        YELLOW,
        notes=(
            "Reset the tempo here. Say: 'Assume I know nothing about electronics — good, "
            "that's exactly where we start.' This section climbs from what a circuit board IS "
            "to a thesis no shipping router offers. Keep the energy calm and forward; the "
            "grievance is behind us — from here on, everything is evidence. Pause two seconds "
            "on the subtitle before advancing."
        ),
    )


# ---------------------------------------------------------------- slide 9
def _s09_pcb():
    s = new_slide(
        kicker="Program One · From Zero",
        title="From zero: what a printed circuit board is",
        kcolor=YELLOW,
        notes=(
            "Thirty seconds, maximum — the only goal of this slide is vocabulary. Point at the "
            "sandwich: 'copper sheets, fiberglass between them.' Then the four words: pad, "
            "trace, via, net. Do not linger; everyone in the room can absorb this in one pass. "
            "The two chips at bottom right quietly set the scale of what's coming: real boards, "
            "up to twelve layers and over fifteen hundred nets. Move on briskly."
        ),
    )
    # ---- left: laminated cross-section diagram (drawn with primitives) ----
    bx, bw = 1.55, 5.35  # board slab x/width
    layers = [
        ("TOP", 2.10), ("IN1", 2.80), ("IN2", 3.50), ("BOT", 4.20),
    ]
    # dielectric slabs between copper layers
    for ytop in (2.30, 3.00, 3.70):
        panel(s, bx, ytop, bw, 0.50, fill=PANEL, line_color=GRIDLN, radius=False)
    # copper foils
    for name, yy in layers:
        panel(s, bx, yy, bw, 0.20, fill=GOLD, radius=False)
        _cap(s, 0.72, yy - 0.02, 0.8, name, DIM, 10)
    # a trace: highlighted copper run on the TOP layer
    panel(s, 2.85, 2.10, 2.55, 0.20, fill=GREEN, radius=False)
    # a pad on the surface with a component pin stub
    panel(s, 2.30, 1.96, 0.55, 0.14, fill=GREEN, radius=False)
    panel(s, 2.475, 1.72, 0.20, 0.24, fill=DIM, radius=False)
    # a via: plated barrel connecting all four copper layers
    panel(s, 5.50, 2.02, 0.17, 2.42, fill=CYAN, radius=False)
    # callout labels
    _cap(s, 0.72, 1.42, 2.6, "pad — where a component pin lands", GREEN, 11)
    line(s, 2.57, 1.68, 2.57, 1.60, GREEN, 1.0)
    _cap(s, 3.75, 1.42, 3.2, "trace — a copper path on one layer", GREEN, 11)
    line(s, 4.10, 2.10, 4.10, 1.66, GREEN, 1.0)
    _cap(s, 4.35, 4.62, 3.0, "via — a plated hole hopping layers", CYAN, 11)
    line(s, 5.58, 4.60, 5.58, 4.44, CYAN, 1.0)
    _cap(s, 0.72, 5.06, 6.4,
         "gold = copper foil · dark = fiberglass insulator — together, the 'stackup'",
         DIM, 10.5)
    txt(s, 0.72, 5.55, 6.6, 0.7,
        [("A PCB is a laminated sandwich: sheets of etched copper separated by "
          "insulating fiberglass.", 13.5, TEXT, False)])

    # ---- right: the whole vocabulary ----
    panel(s, 7.75, 1.55, 5.05, 3.55, fill=PANEL, line_color=GRIDLN)
    txt(s, 8.00, 1.75, 4.6, 0.35, [("THE WHOLE VOCABULARY YOU NEED", 12, YELLOW, True)])
    bullets(s, 8.00, 2.18, 4.6, [
        [("Pad", 12.5, GREEN, True), (" — copper landing where a component pin attaches.", 12.5, TEXT, False)],
        [("Trace", 12.5, GREEN, True), (" — a copper path traveling on one layer.", 12.5, TEXT, False)],
        [("Via", 12.5, CYAN, True), (" — a drilled, plated hole that lets a route change layers.", 12.5, TEXT, False)],
        [("Net", 12.5, YELLOW, True), (" — one group of pads that must end up electrically connected.", 12.5, TEXT, False)],
        [("Rules", 12.5, ORANGE, True), (" — legal trace widths, clearances, and via sizes for this board.", 12.5, TEXT, False)],
    ], size=12.5, gap=7)
    # scale chips (FACTS §5 gauntlet table: 2–12 layers, 149–1,517 nets)
    chip(s, 7.75, 5.35, 2.42, "2–12", YELLOW, "copper layers, boards ahead")
    chip(s, 10.38, 5.35, 2.42, "149–1,517", CYAN, "nets per board, boards ahead")


# ---------------------------------------------------------------- slide 10
def _s10_problem():
    s = new_slide(
        kicker="Program One · The Problem",
        title="The routing problem, precisely",
        kcolor=YELLOW,
        notes=(
            "Slow down on 'binary.' Say it plainly: 'ninety-nine percent legal is illegal — a "
            "fab will happily manufacture a short circuit; it checks nothing for you.' That "
            "binariness is why, later, a PROOF is the right currency — plant that now without "
            "saying the word 'proof' yet. Then walk the diagram with your hand: net A routed, "
            "its clearance halo, and net B suddenly blocked. The packing framing at the bottom "
            "is the mental model the whole section builds on."
        ),
    )
    # ---- left: GIVEN / FIND / BINARY panels ----
    panel(s, 0.55, 1.62, 5.75, 1.62, fill=PANEL, line_color=GRIDLN)
    txt(s, 0.80, 1.78, 5.2, 0.32, [("GIVEN", 12.5, YELLOW, True)])
    bullets(s, 0.80, 2.12, 5.25, [
        "placement — where every part already sits",
        "netlist — which pads must be connected",
        "rules — trace widths, clearances, via sizes",
    ], size=12, gap=4)
    panel(s, 0.55, 3.42, 5.75, 1.02, fill=PANEL, line_color=GRIDLN)
    txt(s, 0.80, 3.58, 5.2, 0.32, [("FIND", 12.5, GREEN, True)])
    txt(s, 0.80, 3.92, 5.25, 0.5,
        [("copper geometry connecting every net — violating nothing.", 12.5, TEXT, False)])
    panel(s, 0.55, 4.62, 5.75, 1.42, fill=PANEL2, line_color=ORANGE)
    txt(s, 0.80, 4.78, 5.25, 0.4, [("Success is binary: 99 % legal = illegal.", 14, ORANGE, True)])
    txt(s, 0.80, 5.22, 5.25, 0.7,
        [("A fab will happily manufacture a short circuit — the factory checks nothing "
          "for you.", 12, TEXT, False)])

    # ---- right: mini-board with two nets, obstacle, clearance halo ----
    panel(s, 6.60, 1.62, 6.15, 4.42, fill=PANEL2, line_color=GRIDLN, radius=False)
    # keepout obstacle
    box(s, 9.00, 2.90, 1.50, 1.10, GRIDLN, "keepout", 10.5, DIM, False)
    # net A — routed (green), detours below the keepout
    polyline(s, [(7.15, 2.25), (8.60, 2.25), (8.60, 4.55), (10.90, 4.55),
                 (10.90, 3.40), (12.20, 3.40)], GREEN, 2.5)
    dot(s, 7.15, 2.25, 0.14, GREEN)
    dot(s, 12.20, 3.40, 0.14, GREEN)
    _cap(s, 6.78, 1.90, 2.2, "net A — routed", GREEN, 10.5)
    # clearance halo flanking one segment of A
    line(s, 8.72, 4.33, 10.78, 4.33, ORANGE, 1.2, dash=True)
    line(s, 8.72, 4.77, 10.78, 4.77, ORANGE, 1.2, dash=True)
    _cap(s, 8.72, 4.84, 2.6, "clearance halo — keep out", ORANGE, 10)
    # net B — still to route (dashed blue), blocked by A's copper
    line(s, 7.15, 5.35, 12.20, 2.90, BLUE, 2.0, dash=True)
    dot(s, 7.15, 5.35, 0.14, BLUE)
    dot(s, 12.20, 2.90, 0.14, BLUE)
    _cap(s, 10.45, 2.42, 2.2, "net B — still to route", BLUE, 10.5)
    # crossing marker where B meets A's vertical segment (x=10.9 → y≈3.53)
    line(s, 10.78, 3.41, 11.02, 3.65, RED, 2.5)
    line(s, 10.78, 3.65, 11.02, 3.41, RED, 2.5)
    _cap(s, 8.30, 5.62, 4.2, "blocked — A's copper is now B's wall", RED, 10.5)

    # ---- framing banner ----
    panel(s, 0.55, 6.28, 12.20, 0.52, fill=PANEL, line_color=GRIDLN)
    txt(s, 0.80, 6.40, 11.8, 0.35,
        [("The right mental model: a geometric packing problem — every routed net "
          "becomes a wall for the next.", 13.5, TEXT, True)])


# ---------------------------------------------------------------- slide 11
def _s11_hard():
    s = new_slide(
        kicker="Program One · 65 Years of Heuristics",
        title="Why it's hard — and 65 years of coping (1961 → today)",
        kcolor=YELLOW,
        notes=(
            "Keep the history to forty seconds — the timeline carries it. Teach the wavefront "
            "with one finger on the grid: 'flood outward one cell at a time, then walk the "
            "numbers back.' The load-bearing line on this slide is the purple banner: 'one "
            "cell at a time — an inherently sequential chain.' Say it verbatim and tell them "
            "to remember it — it returns as the scaling wall, and it is the reason a GPU "
            "theorem exists later in this deck. The red panel is the setup for the thesis: "
            "sixty-five years, three things never produced."
        ),
    )
    # ---- left: Lee maze wavefront grid (real BFS distances, obstacle wall) ----
    obst = {(2, 1), (2, 2), (2, 3)}
    dist = {
        (0, 0): 2, (1, 0): 3, (2, 0): 4, (3, 0): 5, (4, 0): 6, (5, 0): 7,
        (0, 1): 1, (1, 1): 2, (3, 1): 6, (4, 1): 7, (5, 1): 8,
        (0, 2): 0, (1, 2): 1, (3, 2): 7, (4, 2): 8, (5, 2): 9,
        (0, 3): 1, (1, 3): 2, (3, 3): 6, (4, 3): 7, (5, 3): 8,
        (0, 4): 2, (1, 4): 3, (2, 4): 4, (3, 4): 5, (4, 4): 6, (5, 4): 7,
    }
    path = {(0, 2), (0, 1), (1, 1), (1, 0), (2, 0), (3, 0), (3, 1), (3, 2), (4, 2), (5, 2)}
    x0, y0, pitch, cell = 0.70, 1.80, 0.52, 0.46
    for col in range(6):
        for row in range(5):
            cx, cy = x0 + col * pitch, y0 + row * pitch
            if (col, row) in obst:
                panel(s, cx, cy, cell, cell, fill=GRIDLN, radius=False)
                continue
            d = dist[(col, row)]
            if (col, row) == (0, 2):
                box(s, cx, cy, cell, cell, GREEN, "S", 12, DARKTXT, True)
            elif (col, row) == (5, 2):
                box(s, cx, cy, cell, cell, YELLOW, "T", 12, DARKTXT, True)
            elif (col, row) in path:
                box(s, cx, cy, cell, cell, PANEL2, str(d), 11, GREEN, True, line_color=GREEN)
            else:
                box(s, cx, cy, cell, cell, PANEL2, str(d), 11, DIM, False)
    _cap(s, 0.70, 4.48, 3.9, "Lee's wavefront: flood one cell at a", DIM, 10)
    _cap(s, 0.70, 4.70, 3.9, "time, then walk the numbers back.", DIM, 10)

    # ---- right: why it's hard + what heuristics never produced ----
    bullets(s, 4.35, 1.80, 8.35, [
        [("NP-hard", 13, RED, True),
         (" — and practically brutal: every routed net reshapes the problem for all "
          "the rest.", 13, TEXT, False)],
        [("No safe net ordering exists", 13, TEXT, True),
         (" — routing one net well can doom another; the last few nets hold most of "
          "the difficulty.", 13, TEXT, False)],
        [("Every era copes, none solves:", 13, TEXT, True),
         (" maze search → rip-up & retry → negotiated congestion — the best known "
          "scheme; we keep it and add guarantees.", 13, TEXT, False)],
    ], size=13, gap=7)
    panel(s, 4.35, 3.62, 8.35, 1.28, fill=PANEL2, line_color=RED)
    txt(s, 4.60, 3.76, 7.9, 0.32, [("WHAT 65 YEARS OF HEURISTICS NEVER PRODUCED", 12, RED, True)])
    bullets(s, 4.60, 4.12, 7.9, [
        "a completion guarantee   ·   an impossibility proof   ·   an optimality bound",
    ], size=12.5, gap=4, marker="✗  ", mcolor=RED)

    # ---- era timeline ----
    line(s, 1.00, 5.55, 12.30, 5.55, GRIDLN, 2.0)
    for xx, cc, above, below in [
        (1.60, YELLOW, "1961 — Lee maze search", None),
        (5.40, ORANGE, None, "rip-up & retry"),
        (8.40, BLUE, "1995 — PathFinder negotiated congestion", None),
        (11.60, RED, None, "today — still heuristic"),
    ]:
        dot(s, xx, 5.55, 0.12, cc)
        if above:
            _cap(s, xx - 1.35, 5.14, 4.2, above, cc, 10.5)
        if below:
            _cap(s, xx - 0.75, 5.72, 3.0, below, cc, 10.5)

    # ---- the callback banner (load-bearing for slide 25) ----
    panel(s, 0.55, 6.30, 12.20, 0.52, fill=PANEL2, line_color=PURPLE)
    txt(s, 0.80, 6.42, 11.8, 0.35,
        [("One cell at a time — an inherently sequential chain. Remember that: it "
          "returns as the scaling wall.", 13.5, PURPLE, True)])


# ---------------------------------------------------------------- slide 12
def _s12_trust():
    s = new_slide(
        kicker="Program One · The Diagnosis",
        title="The real problem is trust, not search",
        kcolor=YELLOW,
        notes=(
            "This is the pitch fulcrum for the EDA-head persona — slow down on the chip "
            "comparison. The argument: chip routing went fully automatic the moment every "
            "constraint became machine-checkable; board routing never got that, so experts "
            "review thousands of traces by hand and the autoroute button gathers dust. Point "
            "at the blank readout: 'a percentage — and nothing else. Not which nets, not why, "
            "not whether completing was even possible.' Then land the diagnosis banner: trust, "
            "not search. If proofs came with the output, verification would cost seconds."
        ),
    )
    # ---- left: what a router tells you today ----
    panel(s, 0.55, 1.62, 5.95, 3.62, fill=PANEL, line_color=ORANGE)
    txt(s, 0.80, 1.78, 5.5, 0.32, [("WHAT A ROUTER TELLS YOU TODAY", 12.5, ORANGE, True)])
    # mock readout — deliberately number-free
    panel(s, 0.80, 2.16, 5.45, 1.42, fill=PANEL2, line_color=GRIDLN)
    txt(s, 1.02, 2.30, 5.0, 0.3, [("autoroute finished.", 12, TEXT, True)], mono=True)
    txt(s, 1.02, 2.60, 5.0, 0.3, [("completion: ____ %", 12, ORANGE, False)], mono=True)
    txt(s, 1.02, 2.90, 5.0, 0.3, [("which nets failed:  (not reported)", 12, DIM, False)], mono=True)
    txt(s, 1.02, 3.20, 5.0, 0.3, [("was 100 % possible: (unknowable)", 12, DIM, False)], mono=True)
    bullets(s, 0.80, 3.78, 5.45, [
        "thousands of output traces — each awaiting human review",
        [("one missed violation = a respin", 12, TEXT, False),
         (" — weeks lost, real money", 12, RED, False)],
        [("the equilibrium: the autoroute button gathers dust", 12, TEXT, True)],
    ], size=12, gap=5, mcolor=ORANGE)

    # ---- right: the tell from the chip world ----
    panel(s, 6.80, 1.62, 5.95, 3.62, fill=PANEL, line_color=BLUE)
    txt(s, 7.05, 1.78, 5.5, 0.32, [("THE TELL FROM THE CHIP WORLD", 12.5, BLUE, True)])
    bullets(s, 7.05, 2.20, 5.45, [
        [("Chip routing went fully automatic.", 12.5, TEXT, True)],
        [("Why: every constraint there is ", 12.5, TEXT, False),
         ("machine-checkable", 12.5, GREEN, True),
         (" — nobody re-reviews the machine's work by hand.", 12.5, TEXT, False)],
        [("Boards never got checkable outputs — so humans still babysit every "
          "result.", 12.5, TEXT, False)],
    ], size=12.5, gap=7, mcolor=BLUE)
    box(s, 7.05, 4.35, 5.45, 0.62, PANEL2,
        "same math, different currency: the chips ship proofs-by-construction",
        11.5, BLUE, True, line_color=GRIDLN)

    # ---- diagnosis banner ----
    panel(s, 0.55, 5.55, 12.20, 1.15, fill=PANEL2, line_color=GREEN)
    txt(s, 0.80, 5.70, 11.8, 0.4,
        [("DIAGNOSIS — a trust problem, not a search problem.", 15, GREEN, True)])
    txt(s, 0.80, 6.14, 11.8, 0.45,
        [("If routed output carried machine-checkable proofs, verification would cost "
          "seconds instead of days — and the button would finally get pressed.", 13, TEXT, False)])


# ---------------------------------------------------------------- slide 13
def _s13_thesis():
    s = new_slide(
        kicker="Program One · The Thesis",
        title="The thesis: route-or-certify — three honest outcomes, nothing else",
        kcolor=YELLOW,
        notes=(
            "Say 'three outcomes' slowly — this is the sentence the whole program hangs on. "
            "Routed means proven-routed: an independent exact checker re-verifies the emitted "
            "file, never the router's own state. Certified infeasible means a proof anyone can "
            "redo in integer arithmetic, plus a priced menu of repairs — failure with a price "
            "list, not a shrug. Undecided is the honest middle: its true reason and a retry "
            "hint, never a fake success — and that law is test-enforced. Promise the story "
            "now: 'later I'll show you this honesty law catching a real bug in our own "
            "shipping code.' Read the positioning line exactly as written — it is deliberately "
            "hedged so it can be checked."
        ),
    )
    txt(s, 0.55, 1.52, 12.2, 0.4,
        [("One contract, enforced end-to-end: the router never silently abandons a "
          "net.", 14, TEXT, True)])

    pw, ph, py = 4.00, 3.85, 2.05
    xs = (0.55, 4.67, 8.79)
    # --- pillar 1: ROUTED ---
    box(s, xs[0], py, pw, 0.55, GREEN, "ROUTED", 16, DARKTXT, True)
    panel(s, xs[0], py + 0.55, pw, ph - 0.55, fill=PANEL, line_color=GREEN)
    bullets(s, xs[0] + 0.22, py + 0.75, pw - 0.45, [
        [("100 % of nets, 0 violations", 12.5, GREEN, True)],
        [("re-verified by an independent exact checker on the emitted FILE — never "
          "router state", 12, TEXT, False)],
        [("plus a certified optimality gap", 12, TEXT, False)],
    ], size=12, gap=6, mcolor=GREEN)
    txt(s, xs[0] + 0.22, py + ph - 0.42, pw - 0.45, 0.3,
        [("exit 0 · checker-verified", 11, DIM, False)], mono=True)
    # --- pillar 2: CERTIFIED INFEASIBLE ---
    box(s, xs[1], py, pw, 0.55, RED, "CERTIFIED INFEASIBLE", 16, DARKTXT, True)
    panel(s, xs[1], py + 0.55, pw, ph - 0.55, fill=PANEL, line_color=RED)
    bullets(s, xs[1] + 0.22, py + 0.75, pw - 0.45, [
        [("a mathematical proof that no legal routing exists", 12.5, RED, True)],
        [("in integer arithmetic anyone can redo", 12, TEXT, False)],
        [("plus a priced menu of minimal design changes that restore feasibility", 12, TEXT, False)],
    ], size=12, gap=6, mcolor=RED)
    txt(s, xs[1] + 0.22, py + ph - 0.42, pw - 0.45, 0.3,
        [("exit 1 · certificate attached", 11, DIM, False)], mono=True)
    # --- pillar 3: UNDECIDED ---
    box(s, xs[2], py, pw, 0.55, ORANGE, "UNDECIDED", 16, DARKTXT, True)
    panel(s, xs[2], py + 0.55, pw, ph - 0.55, fill=PANEL, line_color=ORANGE)
    bullets(s, xs[2] + 0.22, py + 0.75, pw - 0.45, [
        [("the honest middle", 12.5, ORANGE, True)],
        [("carries its TRUE reason and a retry hint", 12, TEXT, False)],
        [("never a fake success — enforced by tests", 12, TEXT, False)],
    ], size=12, gap=6, mcolor=ORANGE)
    txt(s, xs[2] + 0.22, py + ph - 0.42, pw - 0.45, 0.3,
        [("exit 3 · reason + retry hint", 11, DIM, False)], mono=True)

    # --- positioning line (checker-safe hedge, FACTS §0.4) ---
    panel(s, 0.55, 6.10, 12.20, 0.68, fill=PANEL2, line_color=GRIDLN)
    txt(s, 0.80, 6.24, 11.8, 0.45,
        [("Positioning, stated carefully: ", 12.5, DIM, False),
         ("we have not located a shipping router — commercial or open-source — that "
          "offers the second outcome at all.", 12.5, TEXT, True)])


def build():
    _s08_divider()
    _s09_pcb()
    _s10_problem()
    _s11_hard()
    _s12_trust()
    _s13_thesis()
