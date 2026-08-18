"""sec_10_opening — slides 1-7: the situation, the pivot, the ask preview.

Blueprint: BLUEPRINT.md module `sec_10_opening`. Facts: FACTS.md sec.1 (timeline/ask),
sec.2/4/5.1/6 (program-one counts on slide 5), sec.7 (radar rows on slide 5), BRIEF sec.1/15.
Tone Law enforced: no praise-of-presenter on any slide; grievance = dates + facts.
"""
from deckkit import *

ASSETS = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.normpath(os.path.join(ASSETS, ".."))


def _p(name):
    return os.path.join(ASSETS, name)


# ---------------------------------------------------------------- slide 1
def s01_title():
    s = new_slide(notes=(
        "Open calm and forward-looking; zero grievance on this slide. One aloud line, "
        "delivered slowly: 'I have two research programs and one concrete proposal. I'll "
        "teach you both from zero, show you real results, and end with exactly what I'm "
        "asking for.' Do not describe yourself at all — the deck sells the work. Calm "
        "tempo; let the title sit for a beat before speaking."))
    txt(s, 0.9, 1.72, 11.8, 0.4,
        [("RESEARCH PORTFOLIO  +  MENTORSHIP PROPOSAL", 13, GOLD, True)])
    txt(s, 0.9, 2.12, 11.9, 1.7,
        [("Two Research Programs — and the Mentorship to Finish Them", 38, TEXT, True)])
    txt(s, 0.9, 3.72, 11.9, 0.4,
        [("A certified PCB autorouter approaching the paper stage   ·   "
          "a passive-radar research program built from first principles", 16, DIM, False)])
    txt(s, 0.9, 4.18, 11.9, 0.4,
        [("The destination: ", 16, DIM, False),
         ("two specific mentors, two publications.", 16, TEXT, True)])
    box(s, 0.9, 4.95, 3.55, 0.42, PANEL2, "PROGRAM ONE — CEILING ROUTER", 11.5, YELLOW,
        True, line_color=YELLOW)
    box(s, 4.65, 4.95, 3.75, 0.42, PANEL2, "PROGRAM TWO — LIGHTNING RADAR", 11.5, CYAN,
        True, line_color=CYAN)
    txt(s, 0.9, 5.62, 9.0, 0.35, [("David Baum · Polygence student · 2026", 13, DIM, False)])
    # trace motif rails (the deck's visual signature)
    for i, (c, yy) in enumerate([(YELLOW, 6.15), (CYAN, 6.42), (GREEN, 6.69)]):
        polyline(s, [(0.9, yy), (3.4 + i * 0.7, yy), (4.0 + i * 0.7, yy - 0.2),
                     (6.6 + i * 0.9, yy - 0.2), (7.1 + i * 0.9, yy), (12.4, yy)], c, 2.2)
        dot(s, 3.4 + i * 0.7, yy, 0.09, c)


# ---------------------------------------------------------------- slide 2
def s02_purchased_promised():
    s = new_slide("The account · 1 of 3", "What was purchased — and what was promised",
                  kcolor=RED, notes=(
        "Slow and factual — this slide establishes the contract before the breach. "
        "Deliver the admission-assessment line in ONE sentence, flat tone, and move on; "
        "do NOT quote any words the interviewers used — if asked, say 'you have your own "
        "interview records.' Land the word 'sacrifice' and the phrase 'on the record' for "
        "the something-new agreement: that promise matters at the end of this deck. "
        "No numbers here on purpose — the scale gets felt later, next to what was delivered."))
    # PURCHASED
    panel(s, 0.55, 1.72, 7.9, 2.3, fill=PANEL)
    line(s, 0.66, 1.9, 0.66, 3.85, GREEN, 3.0)
    txt(s, 0.95, 1.9, 7.2, 0.35, [("PURCHASED", 13, GREEN, True)])
    bullets(s, 0.95, 2.3, 7.3, [
        [("One specific service: ", 13, TEXT, True),
         ("mentored research that produces a publication — in time for college "
          "applications.", 13, TEXT, False)],
        [("Paid for with ", 13, TEXT, False),
         ("a real financial sacrifice", 13, TEXT, True),
         (" by my family, about two months ago at enrollment.", 13, TEXT, False)],
    ], size=13, gap=8, marker="✓  ", mcolor=GREEN)
    # PROMISED
    panel(s, 0.55, 4.22, 7.9, 2.62, fill=PANEL)
    line(s, 0.66, 4.4, 0.66, 6.66, GREEN, 3.0)
    txt(s, 0.95, 4.4, 7.2, 0.35, [("PROMISED", 13, GREEN, True)])
    bullets(s, 0.95, 4.8, 7.3, [
        [("At my admission interview I asked to work on ", 12.5, TEXT, False),
         ("something new — a project I hadn't worked on before. Polygence said yes.",
          12.5, TEXT, True),
         (" That agreement is on the record, and it matters at the end of this deck.",
          12.5, TEXT, False)],
        [("Polygence's own assessment of me at admission was as strong as their process "
          "produces — ", 12.5, TEXT, False),
         ("their judgment, on their record.", 12.5, TEXT, True)],
    ], size=12.5, gap=8, marker="✓  ", mcolor=GREEN)
    # expectation panel
    panel(s, 8.75, 1.72, 4.05, 2.3, fill=PANEL2, line_color=GRIDLN)
    txt(s, 9.0, 1.9, 3.6, 0.35, [("THE REASONABLE EXPECTATION", 12, GOLD, True)])
    txt(s, 9.0, 2.32, 3.6, 1.6,
        [("Prompt, expert mentorship — delivered on a timeline that produces a real "
          "result.", 14, TEXT, False)])
    panel(s, 8.75, 4.22, 4.05, 2.62, fill=PANEL2, line_color=GRIDLN)
    txt(s, 9.0, 4.4, 3.6, 0.35, [("WHAT COMES NEXT", 12, DIM, True)])
    txt(s, 9.0, 4.82, 3.6, 1.9,
        [("This is the contract.\n\nThe next slide is what actually happened to it — "
          "in dates anyone can check.", 13, DIM, False)])


# ---------------------------------------------------------------- slide 3
def s03_timeline():
    s = new_slide("The account · 2 of 3",
                  "What actually happened: June 11 · June 27 · July 21",
                  kcolor=RED, notes=(
        "THE most important delivery coaching in the deck: even voice, zero "
        "editorializing. Read the three dates and let them sit. Say once: 'these dates "
        "are checkable.' Do NOT say 'a month before first contact' — it was 16 days "
        "(and my own chasing) to a first meeting that produced nothing; the month-long "
        "stall is BETWEEN the two meetings. The self-absorption is never named: 'the "
        "session was spent on his background; my project was not discussed; I left with "
        "no plan' — let the audience infer the rest. Pause two seconds on the net line."))
    # context: the responsible redirect
    panel(s, 0.55, 1.62, 12.25, 0.72, fill=PANEL2, line_color=GRIDLN)
    txt(s, 0.8, 1.74, 11.8, 0.55,
        [("Context — ", 12.5, ORANGE, True),
         ("my original paper idea wasn't original enough to publish. The responsible move "
          "was to change direction, and changing direction required my mentor. The meeting "
          "I was chasing below was time-critical from day one.", 12.5, TEXT, False)])
    # date rail
    rail_y = 3.28
    line(s, 1.0, rail_y, 12.5, rail_y, RED, 2.6, arrow=True)
    dates = [(2.05, "JUN 11"), (6.45, "JUN 27"), (10.85, "JUL 21 — TODAY")]
    for x, lab in dates:
        dot(s, x, rail_y, 0.16, RED)
        w = 1.9 if "TODAY" in lab else 1.3
        box(s, x - w / 2, 2.6, w, 0.4, RED, lab, 12.5, DARKTXT, True)
    # gap annotations
    txt(s, 2.05, 3.48, 4.4, 0.3,
        [("16 days — and I did the chasing", 11.5, RED, True)], align=PP_ALIGN.CENTER)
    txt(s, 6.45, 3.48, 4.4, 0.3,
        [("~24 days — nearly a full month, stalled", 11.5, RED, True)],
        align=PP_ALIGN.CENTER)
    # event panels
    panel(s, 0.8, 3.95, 2.5, 1.95, fill=PANEL)
    txt(s, 1.0, 4.1, 2.1, 0.3, [("ASSIGNED", 11.5, YELLOW, True)])
    txt(s, 1.0, 4.42, 2.1, 1.4,
        [("My mentor (Hirsch) is assigned to me.", 12, TEXT, False)])
    panel(s, 4.55, 3.95, 3.8, 1.95, fill=PANEL)
    txt(s, 4.75, 4.1, 3.4, 0.3, [("FIRST MEETING — USELESS", 11.5, RED, True)])
    txt(s, 4.75, 4.42, 3.45, 1.45,
        [("16 days later, and I had to chase it — the mentor never initiated contact. "
          "The session was spent on his background. My project was not discussed. "
          "I left with no plan.", 11.5, TEXT, False)])
    panel(s, 9.25, 3.95, 3.55, 1.95, fill=PANEL)
    txt(s, 9.45, 4.1, 3.15, 0.3, [("SECOND MEETING", 11.5, RED, True)])
    txt(s, 9.45, 4.42, 3.2, 1.45,
        [("Today — ~24 days after that wasted first one. The redirect I needed in June "
          "still has no plan behind it.", 11.5, TEXT, False)])
    # net line
    panel(s, 0.55, 6.12, 12.25, 0.66, fill=PANEL2, line_color=RED)
    txt(s, 0.8, 6.26, 11.9, 0.45,
        [("Net: ~6 weeks from assignment to any useful direction — zero research progress "
          "delivered. And counting.", 15, TEXT, True)], align=PP_ALIGN.CENTER)


# ---------------------------------------------------------------- slide 4
def s04_windows():
    s = new_slide("The account · 3 of 3", "What the delay costs: the windows are closing",
                  kcolor=RED, notes=(
        "Firm here — this is the ONE slide where the displeasure is named out loud: "
        "'I want to be direct: this has been unacceptable, and I'm saying so with dates "
        "rather than adjectives.' Say it evenly, then immediately pivot forward. On the "
        "contrast strip, keep it institutional — Polygence's own admission assessment "
        "versus what was delivered — never quote any words, never praise yourself. "
        "No sarcasm anywhere; the clock cards carry the pressure."))
    cards = [
        ("NOW", ORANGE, "College essays are starting. School is about to be back."),
        ("≈ AUG 5", RED, "AGU abstract deadline for Program Two — weeks away."),
        ("FALL", ORANGE, "The realistic submission window for Program One's paper."),
        ("APPLICATION\nDEADLINES", RED, "Results must EXIST by then. The window for a "
         "publication to matter is closing."),
    ]
    xs = [0.55, 3.75, 6.95, 10.15]
    for (lab, c, body), x in zip(cards, xs):
        panel(s, x, 1.75, 2.85, 2.1, fill=PANEL, line_color=c)
        txt(s, x + 0.18, 1.92, 2.5, 0.62, [(lab, 15, c, True)])
        txt(s, x + 0.18, 2.6, 2.5, 1.2, [(body, 11.5, TEXT, False)])
    for x in (3.42, 6.62, 9.82):
        line(s, x, 2.8, x + 0.31, 2.8, DIM, 2.0, arrow=True)
    # contrast strip
    txt(s, 0.55, 4.15, 12.25, 0.32, [("THE CONTRAST", 12, RED, True)])
    panel(s, 0.55, 4.5, 5.85, 1.05, fill=PANEL2, line_color=GREEN)
    txt(s, 0.8, 4.62, 5.4, 0.85,
        [("Polygence's assessment of me at admission\n", 12.5, TEXT, True),
         ("as strong as their process produces — their judgment, their record",
          11, DIM, False)])
    box(s, 6.5, 4.72, 0.6, 0.6, PANEL, "vs", 14, DIM, True)
    panel(s, 7.2, 4.5, 5.6, 1.05, fill=PANEL2, line_color=RED)
    txt(s, 7.45, 4.62, 5.15, 0.85,
        [("What has been delivered since June 11\n", 12.5, TEXT, True),
         ("two meetings, no plan, zero research progress", 11, DIM, False)])
    # closing line
    panel(s, 0.55, 5.95, 12.25, 0.8, fill=PANEL2, line_color=RED)
    txt(s, 0.8, 6.13, 11.9, 0.5,
        [("I need to publish something now. This risk is the program's doing — and the "
          "program can still fix it.", 16, TEXT, True)], align=PP_ALIGN.CENTER)


# ---------------------------------------------------------------- slide 5
def s05_pivot():
    s = new_slide("The pivot", "What I did with the six weeks: I built two research programs",
                  kcolor=GREEN, notes=(
        "Energy rises here — this is where the grievance converts into evidence. All "
        "pride goes to the WORK ('the system', 'the program'), never to yourself; let "
        "the counts speak. Introduce each program in one breath: Program One is the "
        "mature one — the in-time publication; Program Two is the 'something new' "
        "Polygence agreed to at admission, on its own honest clock. Close the slide "
        "with the bottom line, said slowly: 'that is six unmentored weeks — the question "
        "this deck answers is what mentored weeks should look like.'"))
    # PROGRAM ONE
    panel(s, 0.55, 1.68, 6.05, 4.62, fill=PANEL, line_color=YELLOW)
    txt(s, 0.8, 1.84, 4.4, 0.32, [("PROGRAM ONE — CEILING ROUTER", 13, YELLOW, True)])
    box(s, 4.55, 1.8, 1.9, 0.36, GREEN, "NEARING THE PAPER", 9.5, DARKTXT, True)
    bullets(s, 0.8, 2.28, 5.6, [
        [("A PCB autorouter that must route perfectly — or prove nobody can.",
          11.5, TEXT, False)],
        [("≈ 65,000 lines of Rust", 11.5, TEXT, True),
         (" across two workspaces.", 11.5, TEXT, False)],
        [("21-board internal benchmark: ", 11.5, TEXT, False),
         ("17 routed perfect + 4 certified infeasible.", 11.5, TEXT, True)],
        [("Real open-hardware boards — incl. a ", 11.5, TEXT, False),
         ("100 % success confirmed by KiCad itself.", 11.5, TEXT, True)],
        [("GPU engine bit-exact on real hardware: ", 11.5, TEXT, False),
         ("46,080 / 46,080.", 11.5, TEXT, True)],
        [("Status: nearing the paper-writing stage — the in-time publication.",
          11.5, GREEN, True)],
    ], size=11.5, gap=4, mcolor=YELLOW)
    pic(s, _p("cnh_full.png"), 4.55, 5.0, h=1.15)
    # PROGRAM TWO
    panel(s, 6.75, 1.68, 6.05, 4.62, fill=PANEL, line_color=CYAN)
    txt(s, 7.0, 1.84, 4.4, 0.32, [("PROGRAM TWO — LIGHTNING RADAR", 13, CYAN, True)])
    box(s, 10.85, 1.8, 1.8, 0.36, CYAN, "THE SOMETHING NEW", 9.5, DARKTXT, True)
    bullets(s, 7.0, 2.28, 5.6, [
        [("Passive sensing of stealth + hypersonics — from signals already in the sky.",
          11.5, TEXT, False)],
        [("The novel core: lightning — ", 11.5, TEXT, False),
         ("~50 strikes/second worldwide", 11.5, TEXT, True),
         (" — as a free, continuous, unjammable tomographic illuminator.",
          11.5, TEXT, False)],
        [("A full research program: math, hardware plan, funding path, and named kill "
          "conditions.", 11.5, TEXT, False)],
        [("Status: the “something new” Polygence agreed to at my admission — "
          "hugely valuable to me personally, on its own honest clock.", 11.5, GREEN, True)],
    ], size=11.5, gap=5, mcolor=CYAN)
    pic(s, _p("waveguide3d.png"), 10.55, 4.95, h=1.2)
    # bottom line
    txt(s, 0.55, 6.5, 12.25, 0.45,
        [("That is six unmentored weeks. The question this deck answers: what should "
          "mentored weeks look like?", 15, TEXT, True)], align=PP_ALIGN.CENTER)


# ---------------------------------------------------------------- slide 6
def s06_ask():
    s = new_slide("The ask", "The ask, up front: two mentors, no additional cost",
                  kcolor=GREEN, notes=(
        "Name both mentors aloud, slowly — Faisal for the Ceiling Router, Cody for the "
        "Lightning Radar. Flag (aloud, briefly) that you researched Polygence's own "
        "mentor pool — profiles, labs, publications — to choose these two by name; the "
        "details come at the mentor cards near the end. Do not oversell here and do not "
        "plead: the word is 'remedy', never 'compensation demand'. Then the closer, with "
        "a small smile: 'the rest of this presentation is me earning this.'"))
    # Track A
    panel(s, 0.55, 1.7, 6.05, 2.75, fill=PANEL, line_color=YELLOW)
    txt(s, 0.8, 1.86, 5.5, 0.32, [("TRACK A — CEILING ROUTER", 13, YELLOW, True)])
    txt(s, 0.8, 2.24, 5.5, 0.35,
        [("→ a research paper, in time for applications", 12.5, TEXT, False)])
    box(s, 1.5, 2.75, 4.15, 0.9, PANEL2, "FAISAL", 24, GREEN, True, line_color=GREEN)
    txt(s, 0.8, 3.78, 5.5, 0.35,
        [("mentor, Ceiling Router — chosen by name from Polygence's own pool",
          10.5, DIM, False)], align=PP_ALIGN.CENTER)
    # Track B
    panel(s, 6.75, 1.7, 6.05, 2.75, fill=PANEL, line_color=CYAN)
    txt(s, 7.0, 1.86, 5.5, 0.32, [("TRACK B — LIGHTNING RADAR", 13, CYAN, True)])
    txt(s, 7.0, 2.24, 5.5, 0.35,
        [("→ a feasibility study, done right", 12.5, TEXT, False)])
    box(s, 7.7, 2.75, 4.15, 0.9, PANEL2, "CODY", 24, GREEN, True, line_color=GREEN)
    txt(s, 7.0, 3.78, 5.5, 0.35,
        [("mentor, Lightning Radar — chosen by name from Polygence's own pool",
          10.5, DIM, False)], align=PP_ALIGN.CENTER)
    # banner + framing lines
    panel(s, 0.55, 4.68, 12.25, 0.56, fill=GREEN, radius=True)
    txt(s, 0.55, 4.8, 12.25, 0.36,
        [("BOTH MENTORS — AT NO ADDITIONAL COST", 15, DARKTXT, True)],
        align=PP_ALIGN.CENTER)
    bullets(s, 0.85, 5.5, 11.8, [
        [("Lean by design: ", 12.5, TEXT, True),
         ("one mentor per project — a deliberate choice, defended near the end of this "
          "deck.", 12.5, TEXT, False)],
        [("Fair by the record: ", 12.5, TEXT, True),
         ("the remedy that makes the last six weeks right — not an upsell.",
          12.5, TEXT, False)],
    ], size=12.5, gap=5, mcolor=GREEN)
    txt(s, 0.55, 6.55, 12.25, 0.4,
        [("The rest of this presentation is me earning this.", 14, GOLD, True)],
        align=PP_ALIGN.CENTER)


# ---------------------------------------------------------------- slide 7
def s07_contract():
    s = new_slide("How to read this deck", "Two audiences, one honesty standard",
                  kcolor=BLUE, notes=(
        "Install the contract before any content: every claim that follows must satisfy "
        "BOTH people in the room at once. Point at each persona panel as you introduce "
        "it. Then the tag legend — explain that on every radar slide, every claim wears "
        "one of these four tags, and that the discipline exists because conflating "
        "detection with tracking, or speculation with established physics, is the "
        "fastest way to lose ionospheric physicists and DoD evaluators. Close with: "
        "'if at any point I blur what's proven with what's hoped, that's a bug — "
        "call it.'"))
    # persona A
    panel(s, 0.55, 1.7, 6.05, 2.35, fill=PANEL, line_color=BLUE)
    txt(s, 0.8, 1.86, 5.5, 0.32, [("AUDIENCE A — THE RESEARCH CHECKER", 12.5, BLUE, True)])
    bullets(s, 0.8, 2.28, 5.55, [
        "Keeps the research honest.",
        "Wants precise novelty claims scoped against prior work, stated limitations, "
        "and named kill conditions.",
        "Hates overclaiming — one blurred claim loses this reader for good.",
    ], size=11.5, gap=4, mcolor=BLUE)
    # persona B
    panel(s, 6.75, 1.7, 6.05, 2.35, fill=PANEL, line_color=GOLD)
    txt(s, 7.0, 1.86, 5.5, 0.32, [("AUDIENCE B — THE HEAD OF THE FIELD", 12.5, GOLD, True)])
    bullets(s, 7.0, 2.28, 5.55, [
        "For Program One: a head of the electronics/EDA field. For Program Two: a head "
        "of the radar field.",
        "Wants to hear why this is the future of the field — and why it is cheap to "
        "build and hard to copy.",
        "Wants to know why being associated with it is valuable.",
    ], size=11.5, gap=4, mcolor=GOLD)
    # promise
    panel(s, 0.55, 4.28, 12.25, 0.56, fill=PANEL2, line_color=GRIDLN)
    txt(s, 0.8, 4.4, 11.9, 0.36,
        [("The promise: every claim in this deck is built to satisfy both audiences at "
          "once.", 14, TEXT, True)], align=PP_ALIGN.CENTER)
    # tag legend
    txt(s, 0.55, 5.05, 12.25, 0.32, [("THE EPISTEMIC TAGS (Program Two)", 12, DIM, True)])
    legend = [
        (0.7, "[ESTABLISHED]", GREEN, "textbook physics or\nproven engineering"),
        (3.9, "[NOVEL]", YELLOW, "this program's new claim,\nprecisely scoped"),
        (7.1, "[SPECULATIVE]", PURPLE, "a labeled leap —\nmay be wrong"),
        (10.3, "[OPEN/KILL]", RED, "the question that can\nkill it — named, not hidden"),
    ]
    for x, lab, c, desc in legend:
        tag(s, x, 5.42, lab, c)
        txt(s, x, 5.8, 2.9, 0.6, [(desc, 10, DIM, False)])
    txt(s, 0.55, 6.55, 12.25, 0.4,
        [("On the radar slides, every claim carries its tag — that discipline is the "
          "credibility.", 12.5, TEXT, True)], align=PP_ALIGN.CENTER)


def build():
    s01_title()
    s02_purchased_promised()
    s03_timeline()
    s04_windows()
    s05_pivot()
    s06_ask()
    s07_contract()
