# -*- coding: utf-8 -*-
"""sec_40_router_proof — slides 19–28: the system, the results, the GPU, Track-A close.

Blueprint module `sec_40_router_proof` (BLUEPRINT.md slides 19–28). Every number traces to
FACTS.md (§2–§6). Tone Law enforced: no praise-of-presenter; honesty artifacts shown proudly.
"""
import os
from deckkit import *

ASSETS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _asset(name):
    return os.path.join(ASSETS, name)


def _hdr(s, x, y, w, text, color, size=13.5):
    txt(s, x, y, w, 0.32, [(text, size, color, True)])


def _mini_grid(s, x, y, cols, rows, cell, seq_path=None, all_color=None):
    """Draw a small routing-grid schematic. seq_path: list of (c,r,label) cells to
    highlight ORANGE with step numbers (the sequential chain). all_color: highlight
    every cell (the parallel sweep)."""
    for c in range(cols):
        for r in range(rows):
            fill = all_color if all_color else PANEL2
            box(s, x + c * cell, y + r * cell, cell - 0.04, cell - 0.04, fill,
                None, line_color=GRIDLN)
    if seq_path:
        for (c, r, lab) in seq_path:
            box(s, x + c * cell, y + r * cell, cell - 0.04, cell - 0.04, ORANGE,
                lab, 10, DARKTXT, True)


# ---------------------------------------------------------------------------
# Slide 19 — the system that enforces honesty
# ---------------------------------------------------------------------------

def slide_19():
    s = new_slide(
        kicker="Program One · The System",
        title="The system that enforces honesty (≈ 50,000 lines of Rust in the core workspace)",
        notes=(
            "Delivery: brisk on the pipeline, slower on the three laws. Say: 'every stage hands "
            "proof to the next — the verifier re-parses the emitted file, never our internal "
            "state, and the last referee is KiCad's own DRC, which is not our code.' The number "
            "discipline: ~50,000 lines is the core workspace ALONE; the ~65,000 you saw earlier "
            "is both workspaces combined — keep the qualifier if asked. Tell the bug story with "
            "a small smile: 'the honest-refusal law caught a real bug in our own shipping code — "
            "a swallowed grid refusal was being reported as budget spent. Found, fixed, and "
            "pinned by a regression test. The system is designed to catch even us.' That line is "
            "for the research checker in the room; do not rush it."
        ),
    )
    # Pipeline stage chips
    _hdr(s, 0.55, 1.62, 9.5, "THE PIPELINE — EVERY STAGE HANDS PROOF TO THE NEXT", DIM, 11.5)
    stages = [
        ("1 · PARSE +\nPHYSICS", CYAN),
        ("2 · CERTIFY\nFIRST", RED),
        ("3 · ROUTE\n(exact accept)", YELLOW),
        ("4 · REALIZE\n+ EMIT", BLUE),
        ("5 · INDEPENDENT\nVERIFY", GREEN),
        ("6 · FAB GATE\n(KiCad DRC)", ORANGE),
    ]
    for i, (lab, col) in enumerate(stages):
        x = 0.55 + i * 2.06
        box(s, x, 1.98, 1.83, 0.80, PANEL, lab, 11.5, col, True, line_color=col)
        if i < 5:
            line(s, x + 1.86, 2.38, x + 2.03, 2.38, DIM, 1.8, arrow=True)
    txt(s, 8.79, 2.86, 3.98, 0.3,
        [("stage 5 re-parses the emitted FILE — never router state · stage 6 measured: "
          "7 Pass / 9 Fail / 1 Unavailable on the 21-board leg", 9.5, DIM, False)])
    txt(s, 0.55, 2.86, 7.9, 0.3,
        [("certify-first: impossibility is checked before search ever starts", 9.5, DIM, False)])

    # Three laws
    laws = [
        ("LAW 1 — EXACT i128 LEGALITY", GREEN,
         "Every legality verdict is exact integer arithmetic. A floating-point number can "
         "never declare copper legal."),
        ("LAW 2 — BYTE-DETERMINISM", BLUE,
         "Same seed ⇒ byte-identical output. 21/21 routing hashes committed and "
         "re-checked on every merge."),
        ("LAW 3 — HONEST REFUSAL", ORANGE,
         "UNDECIDED carries its true reason and a retry hint. A fabricated reason fails "
         "the build — test-enforced."),
    ]
    for i, (h, col, body) in enumerate(laws):
        x = 0.55 + i * 4.12
        panel(s, x, 3.42, 3.98, 1.72, fill=PANEL, line_color=col)
        _hdr(s, x + 0.22, 3.60, 3.6, h, col, 12.5)
        txt(s, x + 0.22, 4.00, 3.56, 1.0, [(body, 11.5, TEXT, False)])

    # The bug story
    panel(s, 0.55, 5.38, 12.23, 1.42, fill=PANEL2, line_color=RED)
    _hdr(s, 0.80, 5.54, 11.6, "THE LAW CAUGHT A REAL BUG — IN OUR OWN SHIPPING CODE", RED, 13)
    txt(s, 0.80, 5.92, 11.7, 0.75,
        [("A swallowed grid refusal was being reported as “budget spent: negotiation "
          "iteration budget” at zero iterations — a fabricated reason. The honest-refusal "
          "law surfaced it; fixed at commit 38e06af and pinned forever by the regression test ",
          12, TEXT, False),
         ("t_grid_refusal_reason_surfaced", 11.5, GREEN, True),
         (".  The system is designed to catch even us.", 12, TEXT, False)])
    return s


# ---------------------------------------------------------------------------
# Slide 20 — internal benchmark: 21 boards, 21 proven verdicts
# ---------------------------------------------------------------------------

def slide_20():
    s = new_slide(
        kicker="Program One · Results I",
        title="Internal benchmark: 21 boards, 21 proven verdicts",
        notes=(
            "Explain CERTIFIED once more, in one sentence: 'four of these boards were built to "
            "be impossible — and the system PROVED them impossible, in integer arithmetic anyone "
            "can re-run.' Then the line that matters: 'the impossible boards are the point — "
            "failing with a proof is a feature no router ships.' Walk the table top to bottom "
            "quickly; pause only on dominate (the counterexample from the last slide, live) and "
            "z90cert (a physics proof that comes with a priced repair — failure as engineering "
            "data). Keep the tempo confident; the numbers are all committed and hash-pinned, "
            "and you can say so."
        ),
    )
    chips_data = [
        ("17", "routed perfect — 100 %, 0 DRC", GREEN),
        ("4", "certified infeasible — with proofs", RED),
        ("5.4 %", "median gap vs certified lower bound", YELLOW),
        ("21/21", "byte-deterministic · hash-pinned", BLUE),
    ]
    for i, (big, small, col) in enumerate(chips_data):
        chip(s, 0.55 + i * 3.08, 1.66, 2.95, big, col, small)
    txt(s, 0.55, 2.88, 12.2, 0.32,
        [("CERTIFIED = built to be impossible — and proved impossible, in integer arithmetic "
          "anyone can re-run.  GREEN = 100 % completion and 0 DRC on the re-parsed emitted "
          "file, exact independent checker, seed 42.", 11, DIM, False)])

    rows = [
        [("board", YELLOW, True), ("what it shows", YELLOW, True), ("result", YELLOW, True)],
        [("escape16", TEXT, True), ("BGA-style pin escape, 14 vias", TEXT, False),
         ("GREEN · gap 23.7 % · 2.6 s", GREEN, False)],
        [("diffpair", TEXT, True), ("coupled pair + verified skew", TEXT, False),
         ("GREEN (LB degenerate → gap outlier)", GREEN, False)],
        [("buried4l", TEXT, True), ("blind/buried via discipline, 4 layers", TEXT, False),
         ("GREEN · gap 3.4 %", GREEN, False)],
        [("busxtalk", TEXT, True), ("crosstalk field steering", TEXT, False),
         ("GREEN · PSD −9.1 % vs control", GREEN, False)],
        [("dominate", TEXT, True), ("the two-net counterexample, live", TEXT, False),
         ("GREEN · 100 % · gap 2.0 %", GREEN, False)],
        [("choke3 / choke5 / choke2l", TEXT, True), ("impossible channels", TEXT, False),
         ("CERTIFIED — cut certificates", RED, True)],
        [("z90cert", TEXT, True), ("impossible impedance window", TEXT, False),
         ("CERTIFIED — repair priced: h 100 → ≥ 666.7 µm", RED, True)],
    ]
    table(s, 0.55, 3.34, 9.65, rows, [2.15, 3.85, 3.65], sizes=(11.5, 10.5), row_h=0.40)

    p = pic(s, _asset("bm4.png"), 10.45, 3.34, w=2.35)
    if p is not None:
        txt(s, 10.45, 5.90, 2.35, 0.3, [("one of the 21 — real solver output", 9, DIM, False)],
            align=PP_ALIGN.CENTER)
    txt(s, 0.55, 6.62, 12.2, 0.3,
        [("Wall times 44 ms (padneck) to 37.2 s (escape25) — plain CPU · every routing and "
          "certificate hash committed and pinned.", 11, DIM, False)])
    return s


# ---------------------------------------------------------------------------
# Slide 21 — the 10-board real-world gauntlet
# ---------------------------------------------------------------------------

def slide_21():
    s = new_slide(
        kicker="Program One · Results II",
        title="Then we left our own sandbox: 10 real boards, scored honestly",
        notes=(
            "KEY TONE MOMENT — both personas are watching this slide. Present the failures at "
            "exactly the same volume as the success. Say the score line verbatim, evenly: "
            "'located ten of ten, parsed ten of ten, routed one of ten, fab-clean zero of ten "
            "— scored by our own rules.' Then: 'a system that says TIMEOUT and UNRECORDED "
            "about itself is a system whose ROUTED means something.' Do not apologize for any "
            "row. Close by naming the two binding constraints — the 8-million-node grid cap "
            "and the sequential search, about 99 percent of the route wall — 'measured, "
            "root-caused, and the reason for the GPU program you'll see in a minute.' That "
            "sentence is the bridge to slide 25; land it cleanly."
        ),
    )
    # Score line banner (verbatim — it IS the honesty)
    panel(s, 0.55, 1.60, 12.23, 0.55, fill=PANEL2, line_color=GRIDLN)
    txt(s, 0.85, 1.72, 11.7, 0.34,
        [("located 10/10 · parsed 10/10 · ROUTED 1/10 · fab-clean 0/10 — "
          "scored by our own rules", 15, GOLD, True)], mono=True)

    fig = _asset("gauntlet_verdicts.png")
    if os.path.exists(fig):
        pic(s, fig, 0.55, 2.32, h=4.05)
        panel(s, 8.55, 2.32, 4.23, 4.05, fill=PANEL, line_color=GRIDLN)
        _hdr(s, 8.80, 2.50, 3.8, "TWO BINDING CONSTRAINTS", ORANGE, 12.5)
        bullets(s, 8.80, 2.92, 3.75, [
            [("the 8,000,000-node lattice cap", 11.5, TEXT, True),
             (" — the laptop mainboard needs a 36 M-node grid", 11.5, TEXT, False)],
            [("sequential negotiation A*", 11.5, TEXT, True),
             (" — ~99 % of the route wall, one cell at a time", 11.5, TEXT, False)],
            "measured and root-caused — the reason for the GPU program, not an excuse",
            [("UNRECORDED is a logged honesty debt (H-1), not a hidden row", 11, DIM, False)],
        ], size=11.5, gap=8, mcolor=ORANGE)
    else:
        rows = [
            [("board", YELLOW, True), ("L", YELLOW, True), ("nets", YELLOW, True),
             ("verdict", YELLOW, True), ("binding constraint", YELLOW, True)],
            [("omega", TEXT, False), ("2", TEXT, False), ("407", TEXT, False),
             ("UNRECORDED (honesty debt H-1)", DIM, True), ("baseline debt — logged, not hidden", DIM, False)],
            [("ecp5-mini", TEXT, False), ("4", TEXT, False), ("149", TEXT, False),
             ("UNDECIDED — 92.6 %", ORANGE, True), ("BGA fanout endgame", TEXT, False)],
            [("orangecrab", TEXT, False), ("6", TEXT, False), ("169", TEXT, False),
             ("TIMEOUT (1500 s)", RED, True), ("3.5-mil rules, BGA-381", TEXT, False)],
            [("jetson-orin", TEXT, False), ("8", TEXT, False), ("799", TEXT, False),
             ("TIMEOUT (1500 s)", RED, True), ("1 iteration > 600 s at 7.53 M nodes", TEXT, False)],
            [("virgo (laptop mainboard)", TEXT, False), ("10", TEXT, False), ("1517", TEXT, False),
             ("UNDECIDED (grid refused)", ORANGE, True), ("36 M-node grid vs 8 M cap", TEXT, False)],
            [("rdimm-ddr4", TEXT, False), ("12", TEXT, False), ("919", TEXT, False),
             ("INCOMPLETE (in flight)", BLUE, True), ("145 µm clamp is coarse", TEXT, False)],
            [("sodimm-ddr5", TEXT, False), ("12", TEXT, False), ("762", TEXT, False),
             ("UNDECIDED (grid refused)", ORANGE, True), ("grid cap", TEXT, False)],
            [("lpddr4", TEXT, False), ("8", TEXT, False), ("670", TEXT, False),
             ("TIMEOUT (contention-noisy)", RED, True), ("scale wall", TEXT, False)],
            [("zynq-dft", TEXT, False), ("8", TEXT, False), ("302", TEXT, False),
             ("INCOMPLETE (alive at cutoff)", BLUE, True), ("run alive at cutoff", TEXT, False)],
            [("cnh", GREEN, True), ("4", TEXT, False), ("764", TEXT, False),
             ("ROUTED — 100 %", GREEN, True), ("first full auto-ingest ROUTED", GREEN, False)],
        ]
        table(s, 0.55, 2.32, 12.23, rows, [2.35, 0.55, 0.80, 3.35, 5.18],
              sizes=(11, 10), row_h=0.36)
        txt(s, 0.55, 6.42, 12.2, 0.55,
            [("Two binding constraints, measured and root-caused: the ", 11.5, TEXT, False),
             ("8 M-node grid cap", 11.5, ORANGE, True),
             (" and ", 11.5, TEXT, False),
             ("sequential search (~99 % of route wall)", 11.5, ORANGE, True),
             (" — the reason for the GPU program four slides ahead, not an excuse.",
              11.5, TEXT, False)])
    return s


# ---------------------------------------------------------------------------
# Slide 22 — CNH full success, confirmed by KiCad
# ---------------------------------------------------------------------------

def slide_22():
    s = new_slide(
        kicker="Program One · Results III",
        title="Full success on a real industrial board — confirmed by KiCad itself",
        notes=(
            "Point at the render: 'this is the CNH Functional Tester — a real industrial board "
            "that ships unrouted. First board through the fully automatic path end-to-end.' "
            "Then the referee line, slowly: 'KiCad 10's own engine, run on our output file, "
            "reports zero unconnected — the referee is not our code.' Say the caveat OUT LOUD "
            "before anyone finds it: '26 KiCad-real violations remain under the board's own "
            "rules — root-caused to three rule classes we don't model yet, each assigned to a "
            "named milestone.' Volunteering the caveat is what makes the 100 % believable. "
            "Optional texture: this run also beat the earlier hand-assisted run — 5,478.7 mm "
            "and 5 vias against 5,521.2 mm and 8."
        ),
    )
    p = pic(s, _asset("cnh_full.png"), 0.55, 1.70, h=4.35)
    txt(s, 0.55, 6.15, 5.9, 0.6,
        [("CNH Functional Tester (ships unrouted) · 203.2 × 165.1 mm · 4 layers · "
          "764 nets · first board through the fully automatic path end-to-end",
          10.5, DIM, False)])

    cx = 6.75
    chips_data = [
        ("100 %", "routed — all 764 nets, 0 opens", GREEN),
        ("0", "violations, exact checker", GREEN),
        ("237 s", "wall clock, one pass", CYAN),
        ("≤ 21.0 %", "from optimal — certified gap", YELLOW),
    ]
    for i, (big, small, col) in enumerate(chips_data):
        chip(s, cx + (i % 2) * 3.08, 1.70 + (i // 2) * 1.14, 2.95, big, col, small)

    panel(s, cx, 4.10, 6.03, 0.95, fill=PANEL2, line_color=GREEN)
    txt(s, cx + 0.22, 4.24, 5.6, 0.7,
        [("KiCad 10’s own engine on our output file: 0 unconnected", 13, GREEN, True),
         (" — the referee is not our code.", 12, TEXT, False)])

    panel(s, cx, 5.18, 6.03, 1.42, fill=PANEL2, line_color=ORANGE)
    _hdr(s, cx + 0.22, 5.30, 5.6, "HONEST CAVEAT — SAID BEFORE YOU FIND IT", ORANGE, 11.5)
    txt(s, cx + 0.22, 5.62, 5.6, 0.9,
        [("26 KiCad-real violations remain under the board’s own rules — root-caused to "
          "three missing rule classes (13 footprint-internal keepouts · 11 hole-clearance · "
          "2 hole-to-hole), each assigned to a named milestone.", 11, TEXT, False)])
    return s


# ---------------------------------------------------------------------------
# Slide 23 — ecp5-mini: honest refusal at 92.6 %
# ---------------------------------------------------------------------------

def slide_23():
    s = new_slide(
        kicker="Program One · Results IV",
        title="The hard one: a 256-ball BGA and an honest refusal at 92.6 %",
        notes=(
            "Teach the pain first: a BGA means hundreds of stub-and-via 'dogbone' escapes "
            "fighting for the same few square centimeters — this is the board class experts "
            "budget days to weeks for. Then the result, evenly: '92.6 percent, five opens, and "
            "an honest UNDECIDED that carries its reason and a retry hint.' The key line: "
            "'UNDECIDED at 92.6 % is not a marketing failure; it's the product working — no "
            "false success, ever.' Flag the discrepancy yourself: 'we count 5 opens, KiCad "
            "counts 22 signal-unconnected — the connectivity-semantics audit is on the books.' "
            "Volunteering that is worth more than the 92.6 itself. Trajectory if asked: "
            "79.1 → 91.9 → 92.6, opens 6 → 5, stuck at the BGA fanout endgame."
        ),
    )
    # Side-by-side renders
    _hdr(s, 0.55, 1.62, 4.0, "SHIPPED HUMAN ROUTING", DIM, 11.5)
    _hdr(s, 4.90, 1.62, 4.0, "DAVE, FULLY AUTOMATIC", YELLOW, 11.5)
    pic(s, _asset("ecp5_human.png"), 0.55, 1.98, h=3.05)
    pic(s, _asset("ecp5_dave.png"), 4.90, 1.98, h=3.05)
    txt(s, 0.55, 5.10, 4.15, 0.65,
        [("3,883 segments · 210 vias — days-to-weeks of expert work "
          "(shipped-file statistics)", 10.5, DIM, False)])
    txt(s, 4.90, 5.10, 4.15, 0.65,
        [("92.6 % · 5 opens · 948 s — honest UNDECIDED, reason + retry hint carried verbatim",
          10.5, TEXT, False)])

    # Right column: why BGAs are brutal + dogbone inset
    rx = 9.35
    panel(s, rx, 1.62, 3.43, 2.55, fill=PANEL, line_color=GRIDLN)
    _hdr(s, rx + 0.2, 1.76, 3.1, "WHY BGAs ARE BRUTAL", ORANGE, 12)
    txt(s, rx + 0.2, 2.12, 3.05, 0.85,
        [("256 balls under real 5-mil rules — every inner ball needs a stub + via “dogbone” "
          "escape, and they all fight for the same room.", 10.5, TEXT, False)])
    # dogbone inset: 4x4 pads, each with stub + via dot
    for r in range(3):
        for c in range(4):
            px, py = rx + 0.38 + c * 0.72, 3.18 + r * 0.32
            dot(s, px, py, 0.10, GOLD)
            line(s, px + 0.05, py, px + 0.28, py + 0.10, CYAN, 1.2)
            dot(s, px + 0.32, py + 0.12, 0.07, BLUE)

    # Bottom band: trajectory + discrepancy + banner
    panel(s, 0.55, 5.75, 5.95, 1.05, fill=PANEL2, line_color=GRIDLN)
    _hdr(s, 0.77, 5.86, 5.5, "TRAJECTORY", CYAN, 11)
    txt(s, 0.77, 6.16, 5.55, 0.6,
        [("79.1 % → 91.9 % → 92.6 % across waves · opens 6 → 5 · "
          "stuck at the BGA fanout endgame — say so.", 10.5, TEXT, False)])
    panel(s, 6.72, 5.75, 6.06, 1.05, fill=PANEL2, line_color=ORANGE)
    _hdr(s, 6.94, 5.86, 5.6, "FLAGGED OPENLY (H-8)", ORANGE, 11)
    txt(s, 6.94, 6.16, 5.65, 0.6,
        [("dave counts 5 opens; KiCad counts 22 signal-unconnected — the connectivity-"
          "semantics audit is on the books.", 10.5, TEXT, False)])
    txt(s, 9.35, 4.35, 3.43, 1.3,
        [("The refusal IS the feature — no false success, ever.", 15, GOLD, True)])
    return s


# ---------------------------------------------------------------------------
# Slide 24 — the artifact in 3D (text-light pause slide)
# ---------------------------------------------------------------------------

def slide_24():
    s = new_slide(
        kicker="Program One · The Artifact",
        title="The artifact itself, in three dimensions",
        notes=(
            "PAUSE SLIDE. Say nothing for a full ten seconds — let them look at the exploded "
            "copper. Then exactly one sentence: 'every trace you see passed the independent "
            "exact checker, and the whole artifact regenerates byte-identically from its "
            "seed.' Then advance. Resist the urge to add anything; the restraint is the point."
        ),
    )
    p = pic(s, _asset("pcb3d.png"), 2.05, 1.45, h=5.05)
    if p is None:
        panel(s, 2.05, 1.45, 9.2, 5.05, fill=PANEL2, line_color=GRIDLN)
        txt(s, 2.05, 3.7, 9.2, 0.5, [("pcb3d.png — real routed board, exploded by copper layer",
                                      13, DIM, False)], align=PP_ALIGN.CENTER)
    txt(s, 0.55, 6.62, 12.2, 0.35,
        [("Real solver output, exploded by copper layer — every trace passed the independent "
          "exact checker; the artifact regenerates byte-identically from its seed.",
          12, DIM, False)], align=PP_ALIGN.CENTER)
    return s


# ---------------------------------------------------------------------------
# Slide 25 — the scaling wall and the GPU fixpoint theorem
# ---------------------------------------------------------------------------

def slide_25():
    s = new_slide(
        kicker="Program One · The GPU Program",
        title="The scaling wall — and the theorem that lets a GPU through it",
        notes=(
            "This slide carries the deck's deepest math after the theory slides — slow down. "
            "First the wall, in measured numbers: the laptop mainboard needs a 36-million-node "
            "grid against our 8-million cap, and one search iteration took over 600 seconds at "
            "7.53 million nodes. Then the callback: 'remember slide 11 — one cell at a time, "
            "an inherently sequential chain. That chain is ~99 % of the route wall.' Then the "
            "fix and the theorem, for the checker persona: whole-grid Jacobi min-plus "
            "relaxation converges to the unique least fixpoint over non-negative costs — the "
            "same bits regardless of schedule, tile shape, or round count, so GPU warp timing "
            "mathematically cannot change an answer; our red-team re-proved it independently. "
            "For the field head: 'a consumer GPU, with provable bits.' Close on the trust "
            "boundary: GPU proposes, CPU disposes — a GPU bug can waste time, never fake a "
            "legal board."
        ),
    )
    bullets(s, 0.55, 1.58, 12.2, [
        [("The wall, measured on real boards: ", 12.5, TEXT, False),
         ("the laptop mainboard needs a 36 M-node grid vs the 8 M cap · one search iteration "
          "> 600 s at 7.53 M nodes · ~99 % of route wall is the one-cell-at-a-time chain "
          "(slide 11’s callback).", 12.5, ORANGE, True)],
    ], size=12.5, gap=4)

    # Sequential vs parallel diagram
    _hdr(s, 0.55, 2.42, 4.0, "THE CHAIN — ONE CELL AT A TIME", RED, 11.5)
    _mini_grid(s, 0.55, 2.78, 6, 4, 0.32,
               seq_path=[(0, 3, "1"), (1, 3, "2"), (1, 2, "3"), (2, 2, "4"), (3, 2, "5"),
                         (3, 1, "6"), (4, 1, "7")])
    txt(s, 0.55, 4.16, 3.9, 0.3, [("each step waits for the last", 10, DIM, False)])

    _hdr(s, 4.75, 2.42, 4.0, "WHOLE-GRID MIN-PLUS (JACOBI)", GREEN, 11.5)
    _mini_grid(s, 4.75, 2.78, 6, 4, 0.32, all_color=GREEN)
    txt(s, 4.75, 4.16, 4.0, 0.3, [("every cell updates simultaneously", 10, DIM, False)])
    line(s, 2.85, 2.60, 4.55, 2.60, DIM, 1.6, arrow=True)

    mathbox(s, 8.95, 2.60, 3.83, [
        "d* = least fixpoint of",
        "d[v] = min(d[v],",
        "   min_u d[u] + c(u,v))",
        "⇒ bits schedule-independent",
        "⇒ GPU timing cannot",
        "   change any answer",
    ], size=11.5, color=PURPLE)

    panel(s, 0.55, 4.72, 7.85, 2.05, fill=PANEL, line_color=PURPLE)
    _hdr(s, 0.78, 4.88, 7.4, "THE THEOREM", PURPLE, 12.5)
    txt(s, 0.78, 5.22, 7.45, 1.45,
        [("Over non-negative costs the converged field is the ", 11.5, TEXT, False),
         ("unique least fixpoint", 11.5, PURPLE, True),
         (" of an exact min-plus system — the same bits regardless of thread order, tile "
          "shape, workgroup size, or how many extra rounds you run. Path extraction is a pure "
          "function of the converged field. ", 11.5, TEXT, False),
         ("Independently re-proved by our own adversarial red-team.", 11.5, GREEN, True)])

    panel(s, 8.62, 4.72, 4.16, 2.05, fill=PANEL, line_color=CYAN)
    _hdr(s, 8.84, 4.88, 3.8, "THE TRUST BOUNDARY", CYAN, 12.5)
    txt(s, 8.84, 5.22, 3.75, 1.45,
        [("GPU proposes, CPU disposes", 11.5, CYAN, True),
         (" — exact acceptance, certificates, and verification never leave the CPU. A GPU "
          "defect can waste time; it can never fake a legal board.", 11.5, TEXT, False)])
    return s


# ---------------------------------------------------------------------------
# Slide 26 — first hardware results and the self-made retraction
# ---------------------------------------------------------------------------

def slide_26():
    s = new_slide(
        kicker="Program One · The GPU Program",
        title="First hardware results — and a retraction we made ourselves",
        notes=(
            "Strongest research-checker slide in Program One — deliver it PROUDLY, not "
            "defensively. The chips first: 46,080 of 46,080 adversarial vectors bit-identical "
            "GPU vs CPU on an RTX 3090; exact-scan list equality on all 21 boards; all 21 "
            "committed hashes byte-identical after the whole landing — the default path "
            "provably untouched; and the 36 M-node arena proven resident at 19.95 GB on the "
            "24 GB card. Then the honesty exhibits, same volume: 'we measured 278 GB/s against "
            "our own 400 GB/s gate — that gate is RED, cause traced, remedy pre-registered.' "
            "And the headline, slowly: 'our own adversarial red-team RETRACTED the original "
            "100-to-400× speedup claim. The claims of record are 4–6× end-to-end "
            "and 10–15× on route() at bench scale, ≥ 20× gated, "
            "40–120× expected — a model until measured.' Close: 'the process is the "
            "credibility — nothing here asks you to trust us, only to check the artifacts.'"
        ),
    )
    p = pic(s, _asset("speedup_honesty.png"), 0.55, 1.66, w=6.25)
    if p is None:
        # Fallback claim ladder drawn with primitives (same facts, FACTS §6)
        panel(s, 0.55, 1.66, 6.25, 3.85, fill=PANEL2, line_color=GRIDLN)
        _hdr(s, 0.80, 1.84, 5.8, "THE CLAIM LADDER, UNDER ADVERSARIAL REVIEW", DIM, 11.5)
        ladder = [
            ("100–400× — original claim", "RETRACTED by our own red-team", RED),
            ("40–120× — expected, Virgo-class", "PROVISIONAL — a model until measured", PURPLE),
            ("≥ 20× — Virgo-class", "guaranteed-by-gate", GREEN),
            ("4–6× end-to-end · 10–15× route()", "bench scale — honest today", BLUE),
        ]
        for i, (a, b, col) in enumerate(ladder):
            y = 2.28 + i * 0.80
            box(s, 0.85, y, 3.30, 0.62, PANEL, a, 11, col, True, line_color=col)
            txt(s, 4.30, y + 0.14, 2.35, 0.5, [(b, 9.5, col, i == 0)])
            if i == 0:
                line(s, 0.90, y + 0.31, 4.10, y + 0.31, RED, 2.5)
    txt(s, 0.55, 5.62, 6.25, 0.55,
        [("Every claim survives an independent attack before it ships. GPU-ADVERSARY verdict: "
          "SOUND-WITH-AMENDMENTS — 16 normative amendments applied (ADV-01…ADV-16); the "
          "determinism theorem re-proved independently.", 10, DIM, False)])

    cx = 7.15
    chips_data = [
        ("46,080/46,080", "adversarial vectors: GPU == CPU to the bit (RTX 3090)", GREEN),
        ("21/21", "boards: exact-scan list equality vs trusted CPU", GREEN),
        ("21/21", "committed hashes byte-identical — default path untouched", BLUE),
        ("19.95 GB", "36 M-node arena proven resident on the 24 GB card", CYAN),
    ]
    for i, (big, small, col) in enumerate(chips_data):
        chip(s, cx + (i % 2) * 2.90, 1.66 + (i // 2) * 1.14, 2.78, big, col, small)

    panel(s, cx, 4.02, 5.65, 0.92, fill=PANEL2, line_color=RED)
    txt(s, cx + 0.2, 4.14, 5.3, 0.7,
        [("Measured RED: ", 11.5, RED, True),
         ("278 GB/s effective vs the 400 GB/s gate — cause traced, remedy pre-registered.",
          11.5, TEXT, False)])

    panel(s, cx, 5.06, 5.65, 1.30, fill=PANEL2, line_color=PURPLE)
    txt(s, cx + 0.2, 5.18, 5.3, 1.1,
        [("Claims of record: ", 11.5, TEXT, False),
         ("4–6× end-to-end · 10–15× route() (bench) · ≥ 20× "
          "gated · 40–120× expected (a model until measured). ", 11.5, PURPLE, True),
         ("The 100–400× figure: RETRACTED — by our own red-team.", 11.5, RED, True)])

    txt(s, 0.55, 6.58, 12.2, 0.35,
        [("Nothing here asks for trust — only for checking the artifacts.", 13, GOLD, True)],
        align=PP_ALIGN.CENTER)
    return s


# ---------------------------------------------------------------------------
# Slide 27 — why this is the future of electronic design (pitch energy)
# ---------------------------------------------------------------------------

def slide_27():
    s = new_slide(
        kicker="Program One · The Pitch",
        title="Why this is the future of electronic design",
        notes=(
            "Full pitch energy — this is the slide for the head of the EDA field, and the "
            "intensity belongs to the WORK, never to you; keep every sentence about the "
            "system. Say it plainly: 'this is a regime change — from heuristics that hope to "
            "systems that prove.' The contract change is what actually unlocks the autoroute "
            "button: verification collapses from days of human review to seconds of checking a "
            "proof. Use the historical rhyme: 'chip routing went fully automatic the moment "
            "every constraint became machine-checkable — this is that moment for boards.' "
            "It is fine to say aloud that you think this is revolutionary and the future of "
            "the field — the numbers that earn the sentence are on the previous slides, which "
            "is why this slide keeps numbers off. Land the closing banner verbatim and pause."
        ),
    )
    # Old contract vs new contract
    panel(s, 0.55, 1.70, 5.92, 3.30, fill=PANEL2, line_color=RED)
    _hdr(s, 0.80, 1.88, 5.4, "THE OLD CONTRACT — HEURISTICS THAT HOPE", RED, 13)
    bullets(s, 0.80, 2.32, 5.4, [
        "a completion percentage and a shrug",
        "thousands of traces, human-verified over days",
        "failure is a dead end — no reason, no proof, no price",
        "reruns can differ; nothing is reproducible",
        "the autoroute button gathers dust",
    ], size=12, gap=7, mcolor=RED)

    panel(s, 6.86, 1.70, 5.92, 3.30, fill=PANEL2, line_color=GREEN)
    _hdr(s, 7.11, 1.88, 5.4, "THE NEW CONTRACT — SYSTEMS THAT PROVE", GREEN, 13)
    bullets(s, 7.11, 2.32, 5.4, [
        "ROUTED arrives with proof re-verified by an independent exact checker",
        "impossibility arrives as a checkable certificate — with priced repairs",
        "verification collapses from days to seconds — that unlocks the button",
        "byte-determinism makes every output a reproducible artifact",
        "failure becomes engineering data instead of a shrug",
    ], size=12, gap=7, mcolor=GREEN)
    line(s, 6.52, 3.35, 6.82, 3.35, DIM, 2.0, arrow=True)

    panel(s, 0.55, 5.16, 12.23, 0.72, fill=PANEL, line_color=BLUE)
    txt(s, 0.80, 5.30, 11.7, 0.5,
        [("The rhyme: ", 12.5, BLUE, True),
         ("chip routing went fully automatic the moment every constraint became "
          "machine-checkable. This is that moment for boards.", 12.5, TEXT, False)])
    txt(s, 0.55, 6.02, 12.2, 0.35,
        [("The moat: a proof stack, an exactness discipline, and an adversarial process — "
          "theorems that are cheap to run and hard to copy.", 11.5, DIM, False)])
    txt(s, 0.55, 6.48, 12.2, 0.45,
        [("Every router routes. This one is the first that can be believed.",
          17, GOLD, True)], align=PP_ALIGN.CENTER)
    return s


# ---------------------------------------------------------------------------
# Slide 28 — Track A is ready for a mentor: the ask is Faisal
# ---------------------------------------------------------------------------

def slide_28():
    s = new_slide(
        kicker="Program One · Track A Close",
        title="Track A is ready for a mentor: the ask is Faisal",
        kcolor=GREEN,
        notes=(
            "Land this calmly — the fit argument is about FUNCTION, not flattery. Walk the "
            "status column: built, measured, proven, scoped. Then the honest missing piece: "
            "'what stands between a strong project and an accepted paper is exactly what "
            "mentorship is for — weekly accountability, a benchmark and evaluation protocol, "
            "venue strategy, and the surgical feedback of someone who knows what makes "
            "reviewers kill systems papers.' Timeline: a draft in weeks if mentorship starts "
            "now. Name the mentor deliberately: 'the ask for this track is Faisal — chosen by "
            "name from Polygence's own mentor pool after my own review of profiles, labs, and "
            "publications.' [CREDENTIALS — insert 2–3 specifics from mentors.md when "
            "supplied: affiliation, lab, publications, and why each maps to THIS paper — "
            "speak them aloud here; the slide stays clean.]"
        ),
    )
    # Left: status + paper claims
    panel(s, 0.55, 1.70, 6.05, 2.10, fill=PANEL, line_color=GRIDLN)
    _hdr(s, 0.78, 1.86, 5.6, "WHERE TRACK A STANDS", YELLOW, 12.5)
    bullets(s, 0.78, 2.24, 5.6, [
        [("✓  ", 12, GREEN, True), ("system built and verified end-to-end", 12, TEXT, False)],
        [("✓  ", 12, GREEN, True),
         ("results measured — internal 21, real-board gauntlet, GPU gate", 12, TEXT, False)],
        [("✓  ", 12, GREEN, True), ("theorems written, tested, red-teamed", 12, TEXT, False)],
        [("✓  ", 12, GREEN, True), ("related-work scoping begun", 12, TEXT, False)],
    ], size=12, gap=6, marker="", mcolor=GREEN)

    panel(s, 0.55, 3.98, 6.05, 2.55, fill=PANEL, line_color=GRIDLN)
    _hdr(s, 0.78, 4.14, 5.6, "WHAT THE PAPER CLAIMS", YELLOW, 12.5)
    bullets(s, 0.78, 4.52, 5.6, [
        "route-or-certify, with checkable proofs both ways",
        "the T3.1 finiteness theorem — a license to stop searching",
        "the convex-geometry core (tangent-chord Laplacian)",
        "the dominance counterexample — staged pipelines beaten",
        "deterministic GPU search inside a certifying pipeline",
    ], size=11.5, gap=6, mcolor=YELLOW)

    # Right: the missing piece + the mentor card
    panel(s, 6.90, 1.70, 5.88, 2.35, fill=PANEL2, line_color=ORANGE)
    _hdr(s, 7.13, 1.86, 5.4, "THE HONEST MISSING PIECE — WHAT MENTORSHIP IS FOR", ORANGE, 12)
    bullets(s, 7.13, 2.26, 5.4, [
        "weekly accountability — the paper gets WRITTEN",
        "benchmark + evaluation protocol a venue will accept",
        "venue strategy, and what makes reviewers kill systems papers",
        [("timeline: a draft in weeks — if mentorship starts now", 11.5, TEXT, True)],
    ], size=11.5, gap=6, mcolor=ORANGE)

    panel(s, 6.90, 4.28, 5.88, 2.25, fill=PANEL, line_color=GREEN)
    txt(s, 7.15, 4.50, 5.4, 0.55, [("FAISAL", 27, GREEN, True)])
    txt(s, 7.15, 5.10, 5.4, 0.35, [("Ceiling Router · Track A mentor", 13, TEXT, True)])
    txt(s, 7.15, 5.50, 5.4, 0.9,
        [("Chosen by name from Polygence’s own mentor pool — after my own review of "
          "profiles, labs, and publications. The match is done; it is ready to activate.",
          11.5, DIM, False)])
    txt(s, 0.55, 6.68, 12.2, 0.3,
        [("Full mentor-fit detail at the proposal section — this names the ask for Track A.",
          10.5, DIM, False)])
    return s


def build():
    slide_19()
    slide_20()
    slide_21()
    slide_22()
    slide_23()
    slide_24()
    slide_25()
    slide_26()
    slide_27()
    slide_28()
