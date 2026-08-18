#!/usr/bin/env python3
"""Two Research Programs — Polygence mentorship proposal deck.
Acts: 1 situation/receipts · 2 Ceiling Router 0-to-expert · 3 Lightning Radar 0-to-expert · 4 the deal.
Output: C:/Users/Davi/loom/video/TwoPrograms-Polygence.pptx"""
import os
from deckkit import *

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "TwoPrograms-Polygence.pptx")
FOOTER[0] = "David Baum · two research programs & a mentorship proposal · 2026"

# ============================ ACT 1 — THE SITUATION ============================
# 1 TITLE
s = new_slide(notes="Open composed and constructive. The frustration is in the receipts, not the delivery. One line: 'I have two research programs and a concrete proposal to get my Polygence experience back on track.'")
txt(s, 0.9, 1.35, 11.6, 0.5, [("RESEARCH PORTFOLIO + MENTORSHIP PROPOSAL", 13, YELLOW, True)])
txt(s, 0.9, 1.85, 11.9, 1.55, [("Two Research Programs,\nand a Proposal to Get Back on Track", 40, TEXT, True)])
txt(s, 0.9, 3.75, 11.5, 0.8, [("A certified PCB autorouter at the paper-writing stage · a passive-radar research program built from first principles · and the mentorship plan that turns both into publications.", 16, DIM, False)])
txt(s, 0.9, 6.1, 9, 0.4, [("David Baum · Polygence student · 2026", 13, DIM, False)])
for i,(c,yy) in enumerate([(RED,4.95),(ORANGE,5.2),(YELLOW,5.45),(BLUE,5.7)]):
    polyline(s, [(0.9,yy),(2.8+i*0.55,yy),(3.35+i*0.55,yy-0.18),(6.2+i*0.8,yy-0.18),(6.7+i*0.8,yy),(12.4,yy)], c, 2.4)
    dot(s, 2.8+i*0.55, yy, 0.09, c)

# 2 THE INTERVIEW / THE AGREEMENT
s = new_slide("Where this started", "What was agreed at admission", YELLOW,
    notes="Keep this factual and un-boastful. If it feels natural to mention aloud that the admission interview was very positive, you can — but do NOT put praise about yourself on the slide; let the work later speak for itself. The load-bearing fact here is the AGREEMENT that a new project was allowed.")
bullets(s, 0.55, 1.9, 12.1, [
    [("My family made a significant financial commitment to Polygence — with a specific expectation: mentored research that leads to a publication in time for college applications.", 15.5, TEXT, False)],
    [("At the admission interview I asked whether I could pursue ", 15.5, TEXT, False), ("something new — a project I hadn't worked on before", 15.5, YELLOW, True), (". Polygence agreed. That agreement is on the record and it matters later in this presentation.", 15.5, TEXT, False)],
    [("I took the work seriously from day one: when I determined my original paper idea wasn't novel enough to publish, I moved immediately to redirect it — the responsible call, and exactly the moment a mentor is supposed to be there.", 15.5, TEXT, False)],
], size=15.5, gap=16)
panel(s, 0.55, 4.9, 12.2, 1.5)
txt(s, 0.85, 5.1, 11.6, 0.4, [("The expectation, in one line", 14, YELLOW, True)])
txt(s, 0.85, 5.55, 11.6, 0.8, [("Prompt, expert mentorship — including support for a new direction — delivered on a timeline that produces a real result before applications. That is the service that was purchased.", 14.5, TEXT, False)])

# 3 TIMELINE
s = new_slide("What actually happened", "The last two months, factually", RED,
    notes="Keep voice even; let the timeline do the work. On the first-meeting row: say it plainly and without editorializing — the session was spent on my mentor's background, my project was not discussed, I left without a plan.")
rows = [
    ("Enrollment", "Accepted; family paid; told a new project direction was fine.", GREEN),
    ("Week 1", "I determined my original idea lacked novelty. Requested a meeting with my assigned mentor to redirect — this was the time-critical step.", YELLOW),
    ("Weeks 1–5", "No response from my assigned mentor. A full month of silence at the exact moment direction was needed.", RED),
    ("The first meeting", "When we finally met, the session was spent almost entirely on my mentor's own background. My project — the reason I enrolled — was not discussed. I left without a plan, a direction, or a next step.", RED),
    ("Today (~2 months in)", "Zero research progress delivered through the program. Everything I will show you next was built outside it.", ORANGE),
]
yy = 1.8
for tag_, d, c in rows:
    box(s, 0.55, yy, 1.9, 0.78, PANEL, tag_, 12, c, True)
    panel(s, 2.6, yy, 10.15, 0.78, fill=PANEL2)
    txt(s, 2.85, yy+0.1, 9.7, 0.62, [(d, 12.5, TEXT, False)])
    yy += 0.92
txt(s, 0.55, 6.45, 12.2, 0.5, [("I want to be direct: this has been genuinely frustrating — and I think the frustration is justified. What follows is what I did with those two months.", 13.5, YELLOW, False)])

# 4 THE CLOCK
s = new_slide("Why the delay matters", "The window that was consumed was the one that mattered most", RED,
    notes="This is the harm, concretely: college apps make fall the only window. AGU abstract deadline is Aug 5. The month of silence came directly out of these clocks.")
steps = [("NOW · July", "college essays begin; school returns in weeks", YELLOW),
         ("Aug 5", "AGU Fall Meeting abstract deadline — the natural venue for Program Two", ORANGE),
         ("Sept–Oct", "the realistic window to submit Program One's paper before applications", ORANGE),
         ("Nov–Jan", "college applications — the results have to EXIST by here to count", RED)]
x = 0.55
for tag_, d, c in steps:
    panel(s, x, 2.0, 2.98, 2.1, fill=PANEL)
    txt(s, x+0.2, 2.2, 2.6, 0.4, [(tag_, 15, c, True)])
    txt(s, x+0.2, 2.7, 2.6, 1.3, [(d, 12, TEXT, False)])
    if x > 0.6: line(s, x-0.18, 3.0, x-0.02, 3.0, DIM, 2, arrow=True)
    x += 3.18
bullets(s, 0.55, 4.5, 12.1, [
    [("A publication or preprint in time for applications was the entire point of enrolling ", 14.5, TEXT, False), ("this year", 14.5, YELLOW, True), (" rather than any other year.", 14.5, TEXT, False)],
    [("The month lost to silence was not idle time — it was the month the topic change, the plan, and the mentor match were supposed to happen.", 14.5, TEXT, False)],
    [("I am not asking Polygence to relive that. I am asking Polygence to ", 14.5, TEXT, False), ("make the remaining window count", 14.5, GREEN, True), (".", 14.5, TEXT, False)],
], size=14.5, gap=8, mcolor=RED)

# 5 WHAT I BUILT
s = new_slide("What I did with the silence", "I didn't wait — I built two research programs", GREEN,
    notes="The pivot: grievance becomes evidence. Everything here was built alone, unmentored, during the gap. Then the ask-preview.")
panel(s, 0.55, 1.8, 5.95, 4.6)
txt(s, 0.85, 2.05, 5.3, 0.4, [("PROGRAM ONE — Ceiling Router", 16, YELLOW, True)])
txt(s, 0.85, 2.5, 5.3, 0.35, [("a PCB autorouter that PROVES its answers", 12.5, DIM, False)])
bullets(s, 0.85, 2.95, 5.35, [
    [("60,000+ lines of Rust; verified on 21 internal benchmarks + 10 real open-hardware boards", 12.5, TEXT, False)],
    [("Mathematical results: a finiteness theorem, a verified convexity result, a dominance counterexample", 12.5, TEXT, False)],
    [("GPU engine bit-exact on real hardware (46,080/46,080 test vectors)", 12.5, TEXT, False)],
    [("STATUS: ", 12.5, TEXT, True), ("at the paper-writing stage — publishable this fall", 12.5, GREEN, True)],
], size=12.5, gap=6, mcolor=YELLOW)
panel(s, 6.8, 1.8, 5.95, 4.6)
txt(s, 7.1, 2.05, 5.3, 0.4, [("PROGRAM TWO — Lightning Radar", 16, CYAN, True)])
txt(s, 7.1, 2.5, 5.3, 0.35, [("passive sensing of stealth & hypersonics — the NEW project I was promised", 12.5, DIM, False)])
bullets(s, 7.1, 2.95, 5.35, [
    [("Full research program: physics, math, hardware plan, funding path (DoD SBIR), honest kill-conditions", 12.5, TEXT, False)],
    [("The novel core: lightning as a free, continuous, unjammable tomographic illuminator of the ionosphere", 12.5, TEXT, False)],
    [("A speculative extension with genuine revolution potential (cross-modulation tomography)", 12.5, TEXT, False)],
    [("STATUS: ", 12.5, TEXT, True), ("feasibility-study stage — the long-arc project worth doing right", 12.5, CYAN, True)],
], size=12.5, gap=6, mcolor=CYAN)
txt(s, 0.55, 6.55, 12.2, 0.45, [("If this is what two unmentored months look like, the question writes itself: what do mentored months look like?", 14.5, YELLOW, True)])

# 6 THE PROPOSAL PREVIEW
s = new_slide("The proposal, up front", "Three mentors, two tracks, no additional cost", GREEN,
    notes="State the full ask before the deep dives, so they evaluate everything that follows as evidence for it. Then: 'the rest of this presentation is me earning this.'")
cols = [("TRACK A — publish in time", YELLOW, "Ceiling Router → research paper", "The mature project. Needs mentorship for paper-shaping, related-work rigor, and venue strategy — NOW, while the fall window is still open.", "Requested mentors:  Amin  +  Faisal"),
        ("TRACK B — the promised “new”", CYAN, "Lightning Radar → feasibility study", "The project that satisfies what Polygence agreed to in my interview. Won't be rushed; aimed at AGU/Radio Science on its own clock.", "Requested mentor:  Cody")]
x = 0.55
for t, c, sub, body, m in cols:
    panel(s, x, 1.85, 5.95, 3.4)
    txt(s, x+0.25, 2.05, 5.4, 0.4, [(t, 15.5, c, True)])
    txt(s, x+0.25, 2.5, 5.4, 0.35, [(sub, 13, TEXT, True)])
    txt(s, x+0.25, 2.95, 5.45, 1.3, [(body, 12.5, DIM, False)])
    panel(s, x+0.25, 4.35, 5.45, 0.6, fill=PANEL2, line_color=c)
    txt(s, x+0.45, 4.47, 5.1, 0.4, [(m, 14, c, True)])
    x += 6.25
panel(s, 0.55, 5.5, 12.2, 1.15)
txt(s, 0.85, 5.65, 11.6, 0.9, [("Why no additional cost: two of the paid program's months were consumed by silence and a meeting that wasn't about my research. Three mentors across two projects is the remedy that makes that right — and the rest of this presentation is me earning it.", 14, TEXT, False)])

# ============================ ACT 2 — CEILING ROUTER ============================
section("Program One", "The Ceiling Router", "A PCB autorouter that must either route your board — or hand you a checkable proof that nobody can. From zero to the math, then results on real boards.", YELLOW,
    notes="Teach from zero. Nothing assumed.")

# 8 WHAT IS A PCB
s = new_slide("From zero", "What a printed circuit board is", YELLOW,
    notes="Cross-section: copper layers separated by fiberglass; pads where pins land; vias are plated holes between layers; a net = pins that must be connected.")
bullets(s, 0.55, 1.75, 5.6, [
    [("A PCB is a ", 14, TEXT, False), ("sandwich of copper sheets", 14, YELLOW, True), (" separated by insulating fiberglass.", 14, TEXT, False)],
    [("Component pins land on ", 14, TEXT, False), ("pads", 14, GOLD, True), (" (copper islands).", 14, TEXT, False)],
    [("A ", 14, TEXT, False), ("trace", 14, RED, True), (" is a drawn copper wire on one layer; a ", 14, TEXT, False), ("via", 14, TEXT, True), (" is a plated hole that jumps layers.", 14, TEXT, False)],
    [("A ", 14, TEXT, False), ("net", 14, GREEN, True), (" is a set of pins that must end up electrically connected (e.g. every GND pin).", 14, TEXT, False)],
    [("Boards in this talk: ", 14, TEXT, False), ("2–16 copper layers, 149–1,517 nets.", 14, YELLOW, True)],
], size=14, gap=10, mcolor=YELLOW)
dx, dy, dw = 6.7, 1.9, 5.9
txt(s, dx, dy-0.3, dw, 0.3, [("BOARD CROSS-SECTION (4 layers)", 11, DIM, True)])
layers = [("F.Cu", RED, 0.16), ("FR-4", RGBColor(0x24,0x30,0x24), 0.42), ("In1.Cu", ORANGE, 0.16),
          ("FR-4", RGBColor(0x24,0x30,0x24), 0.42), ("In2.Cu", YELLOW, 0.16), ("FR-4", RGBColor(0x24,0x30,0x24), 0.42), ("B.Cu", BLUE, 0.16)]
ly = dy + 0.35
for name, c, h in layers:
    panel(s, dx, ly, dw-1.6, h, fill=c, radius=False)
    txt(s, dx+dw-1.5, ly+h/2-0.12, 1.6, 0.25, [(name, 10, c if h==0.16 else DIM, h==0.16)])
    ly += h + 0.035
panel(s, dx+1.1, dy+0.30, 0.16, ly-dy-0.30, fill=RGBColor(0xEE,0xEE,0xEE), radius=False)
txt(s, dx+0.85, ly+0.12, 1.8, 0.3, [("via (plated hole)", 10.5, DIM, False)])
panel(s, dx+2.6, dy+0.06, 0.8, 0.26, fill=GOLD, radius=False)
txt(s, dx+2.5, dy-0.30, 2.4, 0.3, [("pad (pin lands here)", 10.5, DIM, False)])

# 9 THE ROUTING PROBLEM
s = new_slide("From zero", "The routing problem, precisely", YELLOW,
    notes="Given placement, netlist, rules; find geometry connecting every net violating nothing. 99% legal = illegal.")
bullets(s, 0.55, 1.7, 5.7, [
    [("GIVEN ", 13, BLUE, True), ("fixed component positions, the netlist, and design rules — minimum trace ", 14, TEXT, False), ("width", 14, YELLOW, True), (", minimum ", 14, TEXT, False), ("clearance", 14, RED, True), (" between different nets, legal ", 14, TEXT, False), ("via", 14, TEXT, True), (" sizes/spans.", 14, TEXT, False)],
    [("FIND ", 13, GREEN, True), ("trace geometry connecting every net, violating nothing.", 14, TEXT, False)],
    [("Success is binary per rule: ", 14, TEXT, False), ("99% legal = illegal", 14, RED, True), (". A fab will happily manufacture a short circuit.", 14, TEXT, False)],
], size=14, gap=9, mcolor=YELLOW)
dx, dy = 6.8, 1.8
txt(s, dx, dy-0.3, 5.6, 0.3, [("TOP VIEW", 11, DIM, True)])
panel(s, dx, dy, 5.7, 4.0, fill=PANEL2, line_color=GRIDLN)
for px,py in [(dx+0.5,dy+0.6),(dx+0.5,dy+1.4),(dx+0.5,dy+2.2)]: panel(s, px, py, 0.42, 0.42, fill=GOLD, radius=False)
for px,py in [(dx+4.7,dy+1.0),(dx+4.7,dy+1.9),(dx+4.7,dy+2.8)]: panel(s, px, py, 0.42, 0.42, fill=GOLD, radius=False)
panel(s, dx+2.35, dy+1.15, 1.05, 1.5, fill=RGBColor(0x2A,0x33,0x40), radius=False)
txt(s, dx+2.36, dy+1.7, 1.05, 0.3, [("obstacle", 10, DIM, False)], align=PP_ALIGN.CENTER)
polyline(s, [(dx+0.92,dy+0.81),(dx+1.9,dy+0.81),(dx+2.15,dy+1.0),(dx+2.15,dy+2.85),(dx+2.5,dy+3.15),(dx+4.4,dy+3.15),(dx+4.7,dy+3.0)], GREEN, 3)
polyline(s, [(dx+0.92,dy+1.61),(dx+1.75,dy+1.61),(dx+1.95,dy+1.45),(dx+1.95,dy+0.5),(dx+2.6,dy+0.28),(dx+4.35,dy+0.28),(dx+4.85,dy+0.75),(dx+4.85,dy+1.0)], RED, 3)
txt(s, dx+0.3, dy+3.5, 5.2, 0.5, [("Two nets, one obstacle. Copper of different nets may never come closer than the clearance rule.", 11, DIM, False)])
txt(s, 0.55, 5.9, 5.9, 1.0, [("This is a geometric packing problem with hundreds of interacting players — every routed net becomes a wall for every later one.", 13.5, DIM, False)])

# 10 WHY HARD + TODAY'S ROUTERS
s = new_slide("From zero", "Why it's hard — and how routers have coped since 1961", YELLOW,
    notes="NP-hard; order matters; last 5% concentrates the hardness. Today's approaches: maze search, rip-up/retry, negotiated congestion. All heuristics — no guarantees, no explanations.")
bullets(s, 0.55, 1.7, 5.9, [
    [("Routing with obstacles + clearance is ", 14, TEXT, False), ("NP-hard", 14, RED, True), ("; no ordering of nets is safe; the unrouted last 5% holds all the difficulty.", 13.5, TEXT, False)],
    [("Maze search (Lee 1961 / A*):", 13.5, YELLOW, True), (" flood outward one cell at a time until the target is reached. One net at a time.", 13.5, TEXT, False)],
    [("Rip-up & retry:", 13.5, ORANGE, True), (" tear out earlier nets when stuck — hill-climbing that can thrash forever.", 13.5, TEXT, False)],
    [("Negotiated congestion (PathFinder '95):", 13.5, GREEN, True), (" let nets overlap, price the overlap, iterate. The best known scheme — we keep it, and add guarantees.", 13.5, TEXT, False)],
    [("All are ", 13.5, TEXT, False), ("heuristics", 13.5, RED, True), (": no completion guarantee, no impossibility proof, no optimality bound.", 13.5, TEXT, False)],
], size=14, gap=8, mcolor=YELLOW)
dx, dy = 6.9, 1.85; cell=0.34
txt(s, dx, dy-0.3, 5.5, 0.3, [("MAZE WAVEFRONT (steps from source)", 11, DIM, True)])
src=(2,4); obst={(4,r) for r in range(1,7)}
for gx in range(12):
    for gy in range(9):
        x = dx+gx*cell; y = dy+gy*cell
        if (gx,gy) in obst:
            panel(s, x, y, cell-0.03, cell-0.03, fill=RGBColor(0x2A,0x33,0x40), radius=False); continue
        d = abs(gx-src[0])+abs(gy-src[1])
        fill = GREEN if (gx,gy)==src else (RGBColor(0x14, 0x22+max(0,(0x50-6*d))//2, 0x30+max(0x14,0x50-6*d)) if d<=6 else PANEL2)
        panel(s, x, y, cell-0.03, cell-0.03, fill=fill, radius=False)
        if 0 < d <= 6:
            txt(s, x, y+0.02, cell-0.03, 0.25, [(str(d), 8.5, DIM, False)], align=PP_ALIGN.CENTER)
dot(s, dx+10*cell+cell/2, dy+4*cell+cell/2, 0.16, RED)
txt(s, dx, dy+9*cell+0.1, 5.5, 0.4, [("One cell per step — an inherently sequential chain. Remember this: it becomes the scaling wall later.", 10.5, DIM, False)])

# 11 TRUST PROBLEM
s = new_slide("The real problem", "Nobody trusts autorouters — for a rational reason", RED,
    notes="Chips are 100% autorouted because every constraint is machine-checkable. PCB routers hand you 4000 unexplained traces; verification costs more than routing by hand; a missed violation is a respin. This is a trust problem, not a search problem.")
b1 = panel(s, 0.55, 1.8, 6.0, 2.5)
txt(s, 0.8, 2.0, 5.6, 0.4, [("What a router says today", 15, RED, True)])
bullets(s, 0.8, 2.45, 5.5, [
    [("“Routed 95.2% of nets.”  ", 13.5, TEXT, False), ("Which 4.8%? Why? Is the board even routable?", 13.5, DIM, False)],
    [("4,000 traces of output — every one needs human review.", 13.5, TEXT, False)],
    [("One missed violation = a respin: weeks and real money.", 13.5, TEXT, False)],
], size=13.5, gap=7, mcolor=RED)
b2 = panel(s, 6.85, 1.8, 5.9, 2.5)
txt(s, 7.1, 2.0, 5.5, 0.4, [("So the industry settled on", 15, YELLOW, True)])
bullets(s, 7.1, 2.45, 5.4, [
    [("Automation at the trace level, humans at the strategy level — the big “autoroute” button gathers dust.", 13.5, TEXT, False)],
    [("Chips ARE 100% auto-routed — because there, every constraint is machine-checkable.", 13.5, TEXT, False)],
], size=13.5, gap=7, mcolor=YELLOW)
panel(s, 0.55, 4.6, 12.2, 1.8)
txt(s, 0.85, 4.82, 11.6, 0.45, [("Diagnosis: this is not a search problem. It is a ", 17, TEXT, False), ("trust problem", 17, YELLOW, True), (".", 17, TEXT, False)])
txt(s, 0.85, 5.35, 11.7, 1.0, [("If output carried a machine-checkable proof of legality — and failures carried a checkable proof of impossibility — verification would cost seconds instead of days. That contract change is the thesis.", 14.5, DIM, False)])

# 12 THESIS
s = new_slide("The thesis", "Route-or-certify: three honest outcomes, nothing else", YELLOW,
    notes="Ternary verdict; every outcome carries evidence; UNDECIDED states its reason. No shipping router offers any of this.")
cols = [
    ("ROUTED", GREEN, "100% of nets, zero violations — re-verified by an independent exact checker that re-measures the output file from scratch. Plus an optimality gap vs a certified lower bound (“within 9.2% of the shortest possible wirelength”)."),
    ("CERTIFIED\nINFEASIBLE", RED, "A proof that no legal routing exists: a boundary where required crossings exceed physical capacity, in integer arithmetic anyone can redo — plus a priced repair menu (“widen this channel 0.48 mm, or move this connector”)."),
    ("UNDECIDED", ORANGE, "The honest middle: budget exhausted without a route or a proof. Carries its true reason and a retry hint. Never a fake success — enforced by tests that fail the build if a refusal reason is fabricated."),
]
x = 0.55
for name, c, body in cols:
    panel(s, x, 1.85, 3.95, 4.3)
    txt(s, x+0.25, 2.1, 3.5, 0.85, [(name, 21, c, True)])
    txt(s, x+0.25, 3.05, 3.5, 3.0, [(body, 13, TEXT, False)])
    x += 4.12
txt(s, 0.55, 6.45, 12.2, 0.4, [("No shipping router — commercial or open-source — offers outcome 2 at all, or proofs for outcomes 1 and 3.", 13.5, YELLOW, False)])

# 13 CERTIFICATES
s = new_slide("Idea 1 of 4", "Proving a board impossible: the cut certificate", YELLOW,
    notes="Draw a boundary; count nets that must cross; compare to room at legal width+clearance. Finding the cut is hard (LP duality does it); CHECKING it is grade-school arithmetic — that asymmetry is the value.")
bullets(s, 0.55, 1.75, 5.9, [
    [("Draw a ", 14, TEXT, False), ("boundary", 14, YELLOW, True), (" through the board. Some nets ", 14, TEXT, False), ("must", 14, TEXT, True), (" cross it (pins on both sides).", 14, TEXT, False)],
    [("The boundary has finite room at legal width + clearance.", 14, TEXT, False)],
    [("If ", 14, TEXT, False), ("demand > capacity", 14, RED, True), (", no legal routing exists — period. Integer arithmetic in nanometers.", 14, TEXT, False)],
    [("Finding the cut is hard (LP duality / Farkas witnesses search for it). ", 13.5, TEXT, False), ("Checking it is trivial", 13.5, GREEN, True), (" — that asymmetry is what makes a proof valuable.", 13.5, TEXT, False)],
    [("And the same LP duals ", 13.5, TEXT, False), ("price the smallest repairs", 13.5, GREEN, True), (": “widen this channel 0.48 mm — becomes routable.” Failure with a price list, not a shrug.", 13.5, TEXT, False)],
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
    polyline(s, [(dx+0.35, dy+0.5+i*0.28), (dx+1.45, dy+0.5+i*0.28), (dx+2.4+i*0.13, dy+1.45+0.1*i), (dx+2.4+i*0.13, dy+2.0)], c, 2.2)
txt(s, dx+0.2, dy+3.6, 5.4, 0.75, [("demand: 5 nets × (0.5 w + 0.5 clr) = 5.0 mm  >  capacity: 3.1 mm  ⇒  ", 12.5, TEXT, False), ("IMPOSSIBLE — provably", 12.5, RED, True)])

# 14 HOMOTOPY + T3.1
s = new_slide("Idea 2 of 4", "Homotopy classes + a finiteness theorem (T3.1)", YELLOW,
    notes="Routes that pass obstacles the same way = one class, encoded as a word. T3.1: length >= c(k-1). Any cost bound explores finitely many words with an explicit budget — checkable by a theory reviewer.")
bullets(s, 0.55, 1.75, 5.9, [
    [("Routes that slide into each other without crossing an obstacle are ", 14, TEXT, False), ("one class", 14, YELLOW, True), (" — “which side of each obstacle,” encoded as a ", 14, TEXT, False), ("word", 14, BLUE, True), (" of length k.", 14, TEXT, False)],
    [("Theorem T3.1: ", 14, GREEN, True), ("every route in a class of word-length k has length ≥ c·(k−1), c a computable constant of the board.", 14, TEXT, False)],
    [("So under any cost bound B, only words with ", 14, TEXT, False), ("k ≤ B/c + 1", 14, GREEN, True), (" matter: the infinite space of detours becomes ", 14, TEXT, False), ("provably finite", 14, GREEN, True), (" with an explicit termination budget.", 14, TEXT, False)],
    [("The kind of statement a theory reviewer can sit down and check.", 13.5, DIM, False)],
], size=14, gap=9)
dx, dy = 6.95, 1.9
txt(s, dx, dy-0.3, 5.4, 0.3, [("TWO CLASSES, SAME ENDPOINTS", 11, DIM, True)])
panel(s, dx, dy, 5.5, 3.1, fill=PANEL2, line_color=GRIDLN)
dot(s, dx+0.5, dy+1.55, 0.16, GOLD); dot(s, dx+5.0, dy+1.55, 0.16, GOLD)
ob = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(dx+2.4), Inches(dy+1.05), Inches(1.0), Inches(1.0))
ob.fill.solid(); ob.fill.fore_color.rgb = RGBColor(0x2A,0x33,0x40); ob.line.fill.background(); ob.shadow.inherit=False
polyline(s, [(dx+0.5,dy+1.55),(dx+1.6,dy+0.95),(dx+2.5,dy+0.7),(dx+3.6,dy+0.75),(dx+4.4,dy+1.1),(dx+5.0,dy+1.55)], GREEN, 2.6)
polyline(s, [(dx+0.5,dy+1.55),(dx+1.6,dy+2.2),(dx+2.6,dy+2.5),(dx+3.7,dy+2.4),(dx+4.5,dy+2.0),(dx+5.0,dy+1.55)], BLUE, 2.6)
txt(s, dx+2.2, dy+0.32, 3, 0.3, [("class “above” — word (O,+)", 11, GREEN, True)])
txt(s, dx+2.2, dy+2.62, 3, 0.3, [("class “below” — word (O,−)", 11, BLUE, True)])
mathbox(s, dx, dy+3.3, 5.5, ["length ≥ c·(k−1)   ⇒   bound B ⇒ finitely many words"], size=13)

# 15 CONVEX CORE
s = new_slide("Idea 3 of 4", "A convex-geometry core under variable clearance", YELLOW,
    notes="Taut path = arcs+chords around obstacles. Length as function of clearance radii is convex; Hessian = tangent-chord Laplacian, verified to 1e-8. Convexity makes joint optimization tractable.")
bullets(s, 0.55, 1.75, 5.9, [
    [("Fix a class; pull the route ", 14, TEXT, False), ("taut", 14, YELLOW, True), (" — it hugs obstacles like a string around pulleys, leaving at tangent points.", 14, TEXT, False)],
    [("Let the ", 14, TEXT, False), ("clearance radii vary", 14, BLUE, True), (" (wider traces need bigger standoff): path length becomes a function of those radii.", 14, TEXT, False)],
    [("Result: that function is ", 14, TEXT, False), ("convex", 14, GREEN, True), (", with a closed-form Hessian — a ", 14, TEXT, False), ("“tangent-chord Laplacian”", 14, GREEN, True), (" — verified numerically to 1e-8.", 14, TEXT, False)],
    [("Convex ⇒ optimizing width and clearance ", 14, TEXT, False), ("jointly with the route", 14, YELLOW, True), (" is tractable. A genuinely new little piece of geometry, and the lever for Idea 4.", 14, TEXT, False)],
], size=14, gap=9)
dx, dy = 6.95, 1.95
txt(s, dx, dy-0.3, 5.4, 0.3, [("TAUT PATH = ARCS AT TANGENTS + CHORDS", 11, DIM, True)])
panel(s, dx, dy, 5.5, 3.4, fill=PANEL2, line_color=GRIDLN)
dot(s, dx+0.4, dy+2.9, 0.15, GOLD); dot(s, dx+5.1, dy+0.5, 0.15, GOLD)
for (cx, cy, r) in [(dx+1.9, dy+1.8, 0.55), (dx+3.6, dy+1.15, 0.45)]:
    ob = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx-r), Inches(cy-r), Inches(2*r), Inches(2*r))
    ob.fill.solid(); ob.fill.fore_color.rgb = RGBColor(0x2A,0x33,0x40); ob.line.color.rgb = GRIDLN; ob.shadow.inherit=False
    ob2 = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx-r-0.14), Inches(cy-r-0.14), Inches(2*r+0.28), Inches(2*r+0.28))
    ob2.fill.background(); ob2.line.color.rgb = RGBColor(0x4a,0x55,0x66); ob2.line.width=Pt(1.1); ob2.shadow.inherit=False
polyline(s, [(dx+0.4,dy+2.9),(dx+1.35,dy+2.35),(dx+1.6,dy+2.22),(dx+2.4,dy+1.45),(dx+3.15,dy+1.18),(dx+3.9,dy+0.8),(dx+5.1,dy+0.5)], GREEN, 2.6)
txt(s, dx+0.3, dy+3.5, 5.2, 0.5, [("Grow the clearance rings and the taut path lengthens — convexly. That's the theorem.", 11.5, DIM, False)])

# 16 JOINT SYNTHESIS
s = new_slide("Idea 4 of 4", "Joint synthesis — with a counterexample that kills the standard pipeline", YELLOW,
    notes="Standard flow: widths first from tables, then route. The two-net channel: width-first commits a fat trace and blocks net 2; joint optimization proves slimmer widths still meet impedance and routes both. Constructive dominance.")
txt(s, 0.55, 1.7, 12.2, 0.4, [("Standard EDA flow picks widths FIRST (impedance/current tables), then routes. There is a concrete two-net instance where every width-first pipeline provably fails:", 13.5, TEXT, False)])
for (px, label, ok) in [(0.55, "WIDTH-FIRST (any such pipeline)", False), (6.85, "JOINT SYNTHESIS (ours)", True)]:
    panel(s, px, 2.35, 5.9, 3.2, fill=PANEL2, line_color=GRIDLN)
    txt(s, px+0.2, 2.45, 5.5, 0.3, [(label, 11.5, RED if not ok else GREEN, True)])
    panel(s, px+0.4, 2.9, 1.1, 2.2, fill=RGBColor(0x2A,0x33,0x40), radius=False)
    panel(s, px+4.4, 2.9, 1.1, 2.2, fill=RGBColor(0x2A,0x33,0x40), radius=False)
    if not ok:
        polyline(s, [(px+0.2,3.35),(px+1.7,3.35),(px+2.0,3.55),(px+3.9,3.55),(px+4.2,3.35),(px+5.7,3.35)], YELLOW, 7)
        line(s, px+2.6, 4.3, px+3.3, 4.95, RED, 3.5); line(s, px+2.6, 4.95, px+3.3, 4.3, RED, 3.5)
        txt(s, px+0.2, 5.2, 5.5, 0.55, [("Table says net 1 needs 0.9 mm → it fills the channel. Net 2: impossible.", 11, DIM, False)])
    else:
        polyline(s, [(px+0.2,3.3),(px+1.8,3.3),(px+2.1,3.45),(px+3.8,3.45),(px+4.1,3.3),(px+5.7,3.3)], YELLOW, 4)
        polyline(s, [(px+0.2,4.4),(px+1.8,4.4),(px+2.1,4.55),(px+3.8,4.55),(px+4.1,4.4),(px+5.7,4.4)], GREEN, 4)
        txt(s, px+0.2, 5.2, 5.5, 0.55, [("Solver proves 0.62 mm each still meets impedance in tolerance → both route legally.", 11, DIM, False)])
txt(s, 0.55, 5.85, 12.2, 0.6, [("Small enough to check by hand — and the failure side is itself a cut certificate. ", 13, TEXT, False), ("Staged pipelines are dominated, constructively.", 13, YELLOW, True)])

# 17 SYSTEM
s = new_slide("The system", "The pipeline that enforces honesty (60k lines of Rust)", YELLOW,
    notes="Certify-first before search; independent verifier re-parses the output FILE; stage 6 = KiCad's own DRC as outside referee. Three laws: exact integers decide legality; byte-identical determinism; refusals must explain themselves — all test-enforced.")
stages = [("parse +\nphysics", BLUE, "widths from current/temp + impedance fits"),
          ("certify\nfirst", RED, "try to PROVE infeasibility before searching"),
          ("route\n(negotiated)", YELLOW, "PathFinder pricing, exact acceptance"),
          ("realize\n+ emit", ORANGE, "arcs, tapers, serpentines → KiCad file"),
          ("verify\n(independent)", GREEN, "re-parse the FILE, re-measure exactly"),
          ("fab gate", PURPLE, "KiCad's own DRC as outside referee")]
x = 0.55
for name, c, d in stages:
    box(s, x, 1.95, 1.86, 0.8, PANEL, name, 12, c, True)
    txt(s, x, 2.9, 1.86, 1.0, [(d, 10, DIM, False)], align=PP_ALIGN.CENTER)
    if x > 0.6: line(s, x-0.24, 2.35, x-0.02, 2.35, DIM, 2, arrow=True)
    x += 2.06
panel(s, 0.55, 4.15, 12.2, 2.2)
txt(s, 0.85, 4.35, 11.5, 0.4, [("Three laws, enforced by the test suite", 14.5, GREEN, True)])
bullets(s, 0.85, 4.8, 11.5, [
    [("Exactness: ", 13.5, TEXT, True), ("legality is decided in integer nanometers (i128). Floats exist only in costs — a float can never declare copper legal.", 13.5, TEXT, False)],
    [("Determinism: ", 13.5, TEXT, True), ("same input + seed ⇒ byte-identical output — hash-pinned across the whole benchmark on every merge.", 13.5, TEXT, False)],
    [("Honest refusal: ", 13.5, TEXT, True), ("UNDECIDED must carry its true reason + retry hint; a fabricated reason fails the build. (This caught a real bug in our own code.)", 13.5, TEXT, False)],
], size=13.5, gap=6, mcolor=GREEN)
txt(s, 0.55, 6.55, 12.2, 0.4, [("Physics-derived rules too: width floors from current/temperature (IPC-2221 form), impedance→width windows from the stackup, diff-pair skew fixed by sized serpentines — all re-verified.", 12, DIM, False)])

# 18 INTERNAL RESULTS
s = new_slide("Results", "21 internal benchmarks: 18 routed perfect, 3 proved impossible", YELLOW,
    notes="GREEN = 100% + 0 violations + independently verified. The choke family are deliberately impossible boards — PROVED infeasible with cut certificates instead of failing silently. Median gap ~5%.")
chip(s, 0.55, 1.9, 2.9, "18 / 18", GREEN, "routable boards ROUTED — 100%, 0 violations, verified")
chip(s, 3.6, 1.9, 2.9, "3 / 3", RED, "impossible boards CERTIFIED infeasible (cut proofs)")
chip(s, 6.65, 1.9, 2.9, "≈ 5%", YELLOW, "median gap vs certified optimal wirelength")
chip(s, 9.7, 1.9, 3.0, "byte-exact", BLUE, "same seed ⇒ identical output, hash-pinned")
rows = [
    ["highlight board", "what it stresses", "result"],
    ["escape16", "BGA-style pin escape through one-track lanes", ("ROUTED", GREEN, True)],
    ["diffpair", "coupled pair + U-turn skew, serpentine repair, verified skew", ("ROUTED", GREEN, True)],
    ["buried4l", "4-layer blind/buried via discipline", ("ROUTED", GREEN, True)],
    ["choke3 / choke5 / choke2l", "channels with provably insufficient capacity", ("CERTIFIED INFEASIBLE", RED, True)],
]
table(s, 0.55, 3.3, 12.2, rows, [3.0, 6.2, 3.0], sizes=(12,12), row_h=0.42)
txt(s, 0.55, 5.9, 12.2, 0.6, [("Then we left our own sandbox: ten real open-hardware boards pulled straight from GitHub — retro computers, FPGA boards, DDR memory testers, a laptop mainboard — ingested automatically with each board's own rules.", 13.5, TEXT, False)])

# 19 CNH RESULT
s = new_slide("Results — real board, full success", "CNH industrial tester: routed complete, confirmed by KiCad itself", YELLOW,
    notes="765 nets, 4 layers, ships unrouted. 100%, 0 violations, 237s. KiCad's own engine: 0 unconnected. The referee is not our code.")
pic(s, os.path.join(HERE, "cnh_full.png"), 0.45, 1.6, h=4.9)
x0 = 8.2
chip(s, x0, 1.75, 4.4, "100%", GREEN, "of 765 nets connected")
chip(s, x0, 2.9, 4.4, "0 + 0", GREEN, "our violations + KiCad's unconnected count")
chip(s, x0, 4.05, 4.4, "237 s", BLUE, "wall time, plain CPU")
chip(s, x0, 5.2, 4.4, "≤ 21%", YELLOW, "certified distance from optimal wirelength")
txt(s, 0.55, 6.6, 12.4, 0.4, [("Cross-checked by KiCad 10's own connectivity engine on our output file: zero unconnected items — the referee is not our code.", 12.5, DIM, False)])

# 20 ECP5 + HONESty
s = new_slide("Results — the hard one", "A 256-ball BGA — and an honest refusal at 92%", YELLOW,
    notes="Dogbone escape is the killer problem. 91.9-92.6%, 175 real dogbone vias, then UNDECIDED with reason. The refusal IS the feature — no false positives, ever.")
dx, dy = 0.55, 1.85
txt(s, dx, dy-0.25, 5.0, 0.3, [("WHY BGAs ARE HARD — DOGBONE ESCAPE", 11, DIM, True)])
panel(s, dx, dy, 5.4, 2.4, fill=PANEL2, line_color=GRIDLN)
for i in range(5):
    for j in range(4):
        bx, by = dx+0.55+i*0.75, dy+0.38+j*0.48
        dot(s, bx, by, 0.17, GOLD)
        if 0<i<4 and 0<j<3:
            line(s, bx, by, bx+0.24, by+0.17, TEXT, 1.6)
            dot(s, bx+0.28, by+0.20, 0.10, RGBColor(0xEE,0xEE,0xEE), line_color=RGBColor(0x11,0x11,0x11))
txt(s, dx+0.15, dy+2.45, 5.2, 0.6, [("Inner balls need a stub + via (“dogbone”) down to inner layers — hundreds, all fighting for the same room.", 10.5, DIM, False)])
pic(s, os.path.join(HERE, "ecp5_dave.png"), 6.3, 1.55, h=4.55)
bullets(s, 0.55, 4.7, 5.5, [
    [("91.9% connected, 175 dogbone vias placed — then ", 12.5, TEXT, False), ("UNDECIDED", 12.5, ORANGE, True), (": “iteration budget spent, 6 opens.”", 12.5, TEXT, False)],
    [("It will not claim what it cannot verify. ", 12.5, TEXT, False), ("The refusal is the feature.", 12.5, YELLOW, True)],
    [("The shipped human routing took days-to-weeks; this is 16 minutes + the truth.", 12.5, TEXT, False)],
], size=12.5, gap=6, mcolor=ORANGE)

# 21 3D BOARD
s = new_slide("Results — under the hood", "The routed board in three dimensions", YELLOW,
    notes="Real solver output, exploded by copper layer. Each color is one copper sheet; whites are vias stitching layers. This is the object the proofs are about.")
pic(s, os.path.join(HERE, "pcb3d.png"), 1.4, 1.35, h=5.3)
txt(s, 0.55, 6.7, 12.2, 0.4, [("Real output, exploded by layer — every trace here passed the independent exact checker; the whole artifact re-generates byte-identically from its seed.", 12.5, DIM, False)])

# 22 SCALE WALL + GPU
s = new_slide("Scaling", "The wall we hit — and the mathematical fix", PURPLE,
    notes="Big boards refused: 36M-node grids vs 8M cap; sequential A* = 99% of wall time. Fix: whole-grid min-plus fixpoint sweeps on GPU. Theorem: converged field is the unique least fixpoint — schedule-independent bits, so GPU timing cannot change answers. GPU proposes, CPU disposes: proofs stay quarantined.")
bullets(s, 0.55, 1.75, 6.1, [
    [("Real boards exposed a wall: a laptop mainboard needs a ", 13.5, TEXT, False), ("36-million-node grid", 13.5, RED, True), (" — and ~99% of wall time is the one-cell-at-a-time A* chain.", 13.5, TEXT, False)],
    [("Fix: replace the walk with ", 13.5, TEXT, False), ("whole-grid min-plus relaxation", 13.5, PURPLE, True), (" — every cell updates simultaneously, thousands per GPU tick.", 13.5, TEXT, False)],
    [("Theorem: ", 13.5, GREEN, True), ("with non-negative costs the converged field is the unique least fixpoint — ", 13.5, TEXT, False), ("the same bits regardless of update order", 13.5, GREEN, True), (". GPU warp timing mathematically cannot change an answer.", 13.5, TEXT, False)],
    [("Trust boundary: ", 13.5, YELLOW, True), ("GPU proposes (distances, candidates — steering only); CPU disposes (exact acceptance, certificates, verification — unchanged). ", 13.5, TEXT, False), ("A GPU bug can waste time; it can never fake a legal board.", 13.5, TEXT, True)],
], size=13.5, gap=8, mcolor=PURPLE)
dx, dy = 7.0, 1.85
txt(s, dx, dy-0.28, 5.3, 0.3, [("SEQUENTIAL CHAIN vs PARALLEL SWEEP", 11, DIM, True)])
panel(s, dx, dy, 5.4, 1.05, fill=PANEL2, line_color=GRIDLN)
for i in range(7):
    box(s, dx+0.25+i*0.72, dy+0.3, 0.5, 0.45, PANEL, str(i+1), 11, TEXT, False)
    if i<6: line(s, dx+0.75+i*0.72, dy+0.52, dx+0.97+i*0.72, dy+0.52, DIM, 1.6, arrow=True)
panel(s, dx, dy+1.25, 5.4, 1.75, fill=PANEL2, line_color=GRIDLN)
for i in range(8):
    for j in range(3):
        box(s, dx+0.25+i*0.63, dy+1.5+j*0.42, 0.44, 0.32, PANEL, "", 9, TEXT, False)
line(s, dx+2.0, dy+1.36, dx+3.4, dy+1.36, GREEN, 2.2, arrow=True)
txt(s, dx+0.2, dy+3.05, 5.2, 0.4, [("every cell updates at once, sweep after sweep — provably the same answer", 10.5, GREEN, False)])

# 23 GPU RESULTS
s = new_slide("Scaling", "First hardware results: bit-perfect on a consumer GPU", PURPLE,
    notes="RTX 3090. 46,080 adversarial vectors GPU==CPU to the bit. Exact-scan matches trusted scanner list-for-list on all 21 boards. Laptop-scale memory arena allocated. Every claim adversarially audited — the original 100-400x speedup claim was RETRACTED by our own red-team to 40-120x expected, >=20x gated. That retraction is the culture.")
chip(s, 0.55, 1.85, 3.9, "46,080 / 46,080", GREEN, "adversarial vectors: GPU == CPU to the bit")
chip(s, 4.6, 1.85, 3.9, "21 / 21 boards", GREEN, "exact-scan port matches the trusted scanner")
chip(s, 8.65, 1.85, 4.1, "36M nodes / 19 GB", BLUE, "laptop-mainboard arena proven on the card")
chip(s, 0.55, 3.0, 3.9, "21 / 21 hashes", YELLOW, "default path byte-identical — proven, not promised")
chip(s, 4.6, 3.0, 3.9, "≥ 20×", ORANGE, "gated speedup target on the big boards")
chip(s, 8.65, 3.0, 4.1, "RETRACTED", RED, "our own red-team killed the 100–400× claim → 40–120×")
panel(s, 0.55, 4.35, 12.2, 1.9)
txt(s, 0.85, 4.55, 11.6, 0.4, [("Built adversarially — the process is the credibility", 14.5, PURPLE, True)])
txt(s, 0.85, 5.0, 11.6, 1.2, [("Every design survives an independent attack before it ships: a red-team re-proved the determinism theorem, found six real holes (all fixed pre-code), and re-derived every speed claim honestly. A separate audit swept the implementation claim-by-claim and caught a live honesty bug — now pinned by a regression test. Nothing here depends on trusting the process: only on checking the artifacts.", 13, DIM, False)])

# 24 TRACK A ASK
s = new_slide("Program One — status & the ask", "This paper is ready to be written. That's exactly the mentorship it needs.", GREEN,
    notes="The work exists; what's missing is what mentors are FOR: related-work rigor, venue choice, framing, review. Amin + Faisal. Speak to their specific fit from my mentor research here — profiles, labs, publications.")
bullets(s, 0.55, 1.8, 7.3, [
    [("Where it stands: ", 14.5, TEXT, True), ("system built and verified · results tables measured · theorems written · related-work gap identified (no certified router exists in the literature).", 14, TEXT, False)],
    [("What the paper claims: ", 14.5, TEXT, True), ("route-or-certify with checkable proofs · T3.1 finiteness · the convexity result · the dominance counterexample · deterministic GPU search inside a certifying pipeline.", 14, TEXT, False)],
    [("What I need mentors for — the honest list: ", 14.5, YELLOW, True), ("scoping claims against EDA literature · venue strategy (systems vs EDA vs optimization) · paper structure and framing · the surgical feedback that separates “strong student project” from “accepted paper.”", 14, TEXT, False)],
    [("Timeline: ", 14.5, TEXT, True), ("draft in weeks, not months — the fall window is real and reachable ", 14, TEXT, False), ("if mentorship starts now.", 14, GREEN, True)],
], size=14, gap=10, mcolor=GREEN)
panel(s, 8.15, 1.8, 4.6, 3.6)
txt(s, 8.4, 2.05, 4.1, 0.4, [("REQUESTED MENTORS", 13, GREEN, True)])
for i, nm in enumerate(["Amin — Ceiling Router", "Faisal — Ceiling Router"]):
    panel(s, 8.4, 2.55+i*1.3, 4.1, 1.1, fill=PANEL2, line_color=GREEN)
    txt(s, 8.6, 2.7+i*1.3, 3.8, 0.35, [(nm, 14, TEXT, True)])
    txt(s, 8.6, 3.08+i*1.3, 3.8, 0.55, [("selected by name from Polygence's mentor pool after my own deep review of profiles, labs, and publications", 10.5, DIM, False)])
txt(s, 8.4, 5.15, 4.2, 0.5, [("Two mentors because the paper spans two fields: algorithms/optimization and systems.", 11, DIM, False)])

# ============================ ACT 3 — LIGHTNING RADAR ============================
section("Program Two", "The Lightning Radar", "Passive multistatic sensing of stealth and hypersonics — using only signals that already fill the sky. The new project Polygence agreed I could pursue.", CYAN,
    notes="This is the 'craving for new' project. Teach radar from zero. Preserve the epistemic tags throughout — that discipline is the credibility.")

# 26 RADAR FROM ZERO
s = new_slide("From zero", "How radar works — and the two threats that broke it", CYAN,
    notes="Radar = emit microwave pulse, listen for echo. Stealth kills the echo by shaping/absorbing; hypersonics are plasma-shrouded and too fast for the filters. Both exploit the same assumption: that the defender emits.")
bullets(s, 0.55, 1.75, 6.0, [
    [("Radar since 1940: ", 14, TEXT, False), ("emit a powerful microwave pulse, listen for the echo", 14, CYAN, True), (". Range from delay, speed from Doppler shift.", 14, TEXT, False)],
    [("Stealth ", 14, YELLOW, True), ("[ESTABLISHED]: shaping + absorbing materials, engineered for exactly the 2–18 GHz bands radars use — backscatter suppressed by orders of magnitude.", 13.5, TEXT, False)],
    [("Hypersonics ", 14, RED, True), ("[ESTABLISHED]: Mach 5+, maneuvering, wrapped in a ", 13.5, TEXT, False), ("plasma sheath", 13.5, RED, True), (" from atmospheric heating that scrambles microwave returns.", 13.5, TEXT, False)],
    [("Both exploit ONE shared assumption: ", 14, TEXT, False), ("the defender emits.", 14, YELLOW, True)],
], size=14, gap=9, mcolor=CYAN)
dx, dy = 6.9, 1.9
panel(s, dx, dy, 5.7, 4.3, fill=PANEL2, line_color=GRIDLN)
box(s, dx+0.3, dy+3.3, 1.3, 0.6, PANEL, "radar site", 11, TEXT, True)
tri = s.shapes.add_shape(MSO_SHAPE.ISOSCELES_TRIANGLE, Inches(dx+3.6), Inches(dy+0.7), Inches(0.9), Inches(0.42))
tri.fill.solid(); tri.fill.fore_color.rgb = RGBColor(0x39,0x42,0x52); tri.line.fill.background(); tri.rotation = 90; tri.shadow.inherit = False
for i, (col, wl) in enumerate([(CYAN, "emitted pulse")]):
    polyline(s, [(dx+1.1, dy+3.25),(dx+2.2, dy+2.2),(dx+3.5, dy+1.15)], col, 2.4)
line(s, dx+3.65, dy+1.0, dx+4.9, dy+0.55, RED, 2.4, arrow=True)
txt(s, dx+3.6, dy+0.25, 2.0, 0.3, [("echo deflected AWAY", 10.5, RED, True)])
txt(s, dx+1.15, dy+2.6, 2.2, 0.3, [("emitted pulse", 10.5, CYAN, False)])
txt(s, dx+0.3, dy+1.4, 1.9, 0.9, [("…and the emitter itself is a beacon anyone can find, jam, or destroy", 10.5, DIM, False)])
txt(s, dx+0.2, dy+4.4-0.35, 5.3, 0.35, [("The two costs of emitting: (1) you are a target; (2) the attacker knows your band and shapes against it.", 10.5, DIM, False)])

# 27 THE INVERSION
s = new_slide("The inversion", "Don't emit. Use signals that already fill the sky.", CYAN,
    notes="Illuminators of opportunity + passive receivers: nothing to jam, nothing to destroy, survives a first strike, and you escape the microwave band the target was shaped against. The founding criterion, from a real WWII failure: illumination must be un-switch-off-able.")
bullets(s, 0.55, 1.75, 6.1, [
    [("Use only ", 14, TEXT, False), ("illuminators of opportunity", 14, CYAN, True), (" — satellites, broadcasters, navigation signals, lightning — received by a purely passive distributed network. [ESTABLISHED]", 13.5, TEXT, False)],
    [("Nothing emitted ⇒ nothing to jam, nothing to home a missile on, ", 13.5, TEXT, False), ("survives a first strike", 13.5, GREEN, True), (".", 13.5, TEXT, False)],
    [("And the decisive counter-stealth point: the defender ", 13.5, TEXT, False), ("escapes the microwave band the target was shaped against.", 13.5, YELLOW, True)],
    [("The founding criterion — from history: ", 13.5, TEXT, False), ("early British bistatic radar died when its broadcast illuminators went dark in the blackout. So: illumination must be ", 13.5, TEXT, False), ("continuous and un-switch-off-able", 13.5, RED, True), (" — always-on for reasons no adversary controls, or too numerous to silence.", 13.5, TEXT, False)],
    [("That one criterion selected the source mix and killed a zoo of exotic candidates.", 13.5, DIM, False)],
], size=13.5, gap=8, mcolor=CYAN)
panel(s, 7.0, 1.85, 5.7, 4.3)
txt(s, 7.25, 2.05, 5.2, 0.35, [("THE SOURCE MIX (all always-on)", 12, CYAN, True)])
srcs = [("Starlink constellation", "Ku-band, thousands of satellites", BLUE),
        ("Shortwave broadcasters + foreign OTH radars", "HF, megawatt-class, 24/7", ORANGE),
        ("GPS / Galileo", "dual-frequency, global, continuous", GREEN),
        ("Lightning — ~50 strikes/second worldwide", "free, global, unjammable, nobody's to switch off", YELLOW)]
yy = 2.5
for t, d, c in srcs:
    dot(s, 7.45, yy+0.12, 0.14, c)
    txt(s, 7.7, yy, 4.9, 0.35, [(t, 12.5, TEXT, True)])
    txt(s, 7.7, yy+0.32, 4.9, 0.3, [(d, 10.5, DIM, False)])
    yy += 0.86

# 28 TWO PRINCIPLES
s = new_slide("The key distinction", "Two physically different ways to see a target", CYAN,
    notes="Principle A: the target reflects an illuminator (direct scatter). Principle B: the target disturbs the ionosphere and you detect the disturbance — the hole it punches in the sky. Confusing them is the #1 way to misunderstand the system.")
for (x, t, c, body, foot) in [
    (0.55, "PRINCIPLE A — direct scatter", BLUE,
     "The target reflects an illuminator; a receiver detects the reflection (bistatic range-Doppler). Used at two opposite wavelength regimes: microwave for resolution, HF because stealth shaping fails there. [ESTABLISHED]",
     "sees: aircraft, incl. stealth (via geometry + band choice)"),
    (6.85, "PRINCIPLE B — ionospheric perturbation", RED,
     "The target is never illuminated at all. A hypersonic drags a plasma sheath and ionized wake — a local electron-density anomaly against signals crossing the region. You detect the hole the vehicle punches in the sky. [ESTABLISHED physics, NOVEL application]",
     "sees: hypersonics — precisely where Principle A fails"),
]:
    panel(s, x, 1.85, 5.9, 3.6)
    txt(s, x+0.25, 2.05, 5.4, 0.4, [(t, 15, c, True)])
    txt(s, x+0.25, 2.55, 5.4, 2.2, [(body, 13, TEXT, False)])
    panel(s, x+0.25, 4.75, 5.4, 0.5, fill=PANEL2)
    txt(s, x+0.45, 4.85, 5.0, 0.35, [(foot, 11.5, c, True)])
txt(s, 0.55, 5.75, 12.2, 0.8, [("The architecture stacks both principles across complementary bands — a subsonic stealth aircraft leaves no plasma (A catches it); a hypersonic defeats microwaves (B catches it). ", 14, TEXT, False), ("No single modality covers the threat space; the fusion does.", 14, YELLOW, True)])

# 29 MODALITIES 1+2
s = new_slide("The four modalities — 1 & 2", "Direct scatter at two opposite extremes", CYAN,
    notes="Starlink: forward scatter — near the Tx-Rx line, RCS is set by the SILHOUETTE (Babinet), which cannot be shaped away. Honest boundary: Ku-band dies at the plasma sheath — Starlink is NOT the hypersonic layer. HF: wavelength ~ airframe size = resonance region; shaping stops mattering; skywave reaches 1000+ km over the horizon.")
panel(s, 0.55, 1.8, 5.95, 4.55)
txt(s, 0.8, 2.0, 5.3, 0.4, [("1 · STARLINK (Ku ~12 GHz) [ESTABLISHED]", 13.5, BLUE, True)])
bullets(s, 0.8, 2.45, 5.4, [
    [("Thousands of LEO satellites, always transmitting: a persistent multi-aspect illuminator blanket.", 12, TEXT, False)],
    [("Counter-stealth mechanism — forward scatter: ", 12, TEXT, True), ("near the Tx–Rx line the cross-section is set by the physical silhouette (Babinet) — ", 12, TEXT, False), ("shaping cannot reduce a shadow.", 12, YELLOW, True)],
], size=12, gap=6, mcolor=BLUE)
mathbox(s, 0.8, 4.35, 5.4, ["σ_fwd ≈ 4π A² / λ²    (A = silhouette area)"], size=13)
txt(s, 0.8, 5.35, 5.5, 0.9, [("Honest boundary: the hypersonic plasma sheath absorbs/mirrors Ku-band (reentry-blackout physics), and Mach-5+ Doppler lands outside aircraft filters — Starlink is NOT the hypersonic layer.", 10.5, DIM, False)])
panel(s, 6.8, 1.8, 5.95, 4.55)
txt(s, 7.05, 2.0, 5.3, 0.4, [("2 · HF SKYWAVE (3–30 MHz) [ESTABLISHED]", 13.5, ORANGE, True)])
bullets(s, 7.05, 2.45, 5.4, [
    [("Wavelength 10–100 m ≈ airframe size: the ", 12, TEXT, False), ("resonance region", 12, ORANGE, True), (" — stealth shaping and coatings are tuned for GHz and simply stop working.", 12, TEXT, False)],
    [("HF refracts off the ionosphere → ", 12, TEXT, False), ("1000+ km over-the-horizon reach.", 12, TEXT, True)],
    [("Illuminators: international shortwave broadcasters, megawatt foreign OTH radars, US Navy VLF stations — all always-on.", 12, TEXT, False)],
], size=12, gap=6, mcolor=ORANGE)
txt(s, 7.05, 5.45, 5.5, 0.8, [("Role: the stealth-defeating, long-range, low-resolution layer.", 11, DIM, False)])

# 30 MODALITIES 3+4
s = new_slide("The four modalities — 3 & 4", "Perturbation sensing: proven fallback + the novel core", CYAN,
    notes="GNSS-TEC: mature, already detects rockets/reentries/earthquakes — the safe fallback. Lightning tomography: ~50 strikes/s as a free tomographic source lighting the lower ionosphere from below — no located prior literature for the continuous multi-path tomographic framing. Highest upside, highest risk, and the reason this is a research contribution.")
panel(s, 0.55, 1.8, 5.95, 4.55)
txt(s, 0.8, 2.0, 5.3, 0.4, [("3 · GNSS-TEC [ESTABLISHED — the safe fallback]", 13.5, GREEN, True)])
bullets(s, 0.8, 2.45, 5.4, [
    [("GPS/Galileo broadcast two frequencies; ionospheric delay is dispersive (∝1/f²) — the differential delay measures ", 12, TEXT, False), ("total electron content", 12, GREEN, True), (" along every ray.", 12, TEXT, False)],
    [("Mature: routinely detects the ionospheric signatures of ", 12, TEXT, False), ("rocket launches, reentries, earthquakes", 12, TEXT, True), (". A hypersonic wake is exactly the anomaly this was built to catch.", 12, TEXT, False)],
], size=12, gap=6, mcolor=GREEN)
mathbox(s, 0.8, 4.5, 5.4, ["Δρ(f) = (40.3 / f²) · TEC      1 TECU ≈ 0.16 m @ GPS L1"], size=12.5)
panel(s, 6.8, 1.8, 5.95, 4.55)
txt(s, 7.05, 2.0, 5.4, 0.4, [("4 · LIGHTNING TOMOGRAPHY  [NOVEL — the core]", 13.5, YELLOW, True)])
bullets(s, 7.05, 2.45, 5.45, [
    [("~50 strikes/second worldwide, each a broadband pulse (", 12, TEXT, False), ("sferic", 12, YELLOW, True), (") that propagates globally in the Earth–ionosphere waveguide.", 12, TEXT, False)],
    [("Every strike is geolocated by existing networks (WWLLN/GLD360) ⇒ a source of ", 12, TEXT, False), ("known position and time — for free.", 12, TEXT, True)],
    [("Many strikes × many receivers = an ever-refreshing mesh of crossing paths → ", 12, TEXT, False), ("tomography of the lower ionosphere", 12, YELLOW, True), ("; a wake appears as a moving anomaly.", 12, TEXT, False)],
    [("No located prior literature for this continuous multi-path tomographic framing — ", 11.5, TEXT, False), ("the genuine novelty of the stack.", 11.5, YELLOW, True)],
], size=12, gap=6, mcolor=YELLOW)

# 31 WAVEGUIDE 3D
s = new_slide("The novel modality, visually", "Lightning lights the ionosphere from below", CYAN,
    notes="The waveguide: ground and D-region (~60-90km) form a spherical duct VLF rides globally. Strikes = free pulses; receivers = $100-300 nodes; the wake = anomaly on crossing paths. Also the honest altitude subtlety: vehicles fly BELOW the D-region — mechanism is perturbation of subionospheric paths.")
pic(s, os.path.join(HERE, "waveguide3d.png"), 0.7, 1.35, h=5.2)
x0 = 8.85
panel(s, x0, 1.6, 3.9, 4.9)
txt(s, x0+0.2, 1.8, 3.5, 0.4, [("READ IT LIKE THIS", 12, CYAN, True)])
bullets(s, x0+0.2, 2.2, 3.5, [
    [("green shell = Earth; blue shell = D-region (~60–90 km): together, a planetary waveguide", 11, TEXT, False)],
    [("yellow = a geolocated strike; cyan = its sferic bouncing to a receiver", 11, TEXT, False)],
    [("red = the hypersonic's plasma wake perturbing every path that crosses it", 11, TEXT, False)],
    [("honest subtlety: vehicles fly BELOW the D-region — the mechanism is perturbation of sub-ionospheric VLF paths (as in observed “early/fast” events)", 11, DIM, False)],
], size=11, gap=6, mcolor=CYAN)

# 32 MATH I
s = new_slide("The math — I", "Bistatic geometry: ellipsoids, Doppler, and the silhouette theorem", CYAN,
    notes="One delay measurement = an ellipsoid, not a point — hence multistatic networks. Doppler projects velocity on the bistatic bisector — why aircraft-tuned filters DISCARD Mach 6 as glitches. Babinet: forward RCS from the shadow.")
pic(s, os.path.join(HERE, "ellipsoid3d.png"), 0.5, 1.7, h=4.6)
x0 = 7.3
mathbox(s, x0, 1.8, 5.45, ["R_t + R_r = c·τ        → a prolate spheroid (foci Tx, Rx)",
                           "f_B = −(1/λ) v·(û_t + û_r)   → Doppler on the bisector",
                           "σ_fwd ≈ 4π A²/λ²             → RCS from the SHADOW"], size=12.5)
bullets(s, x0, 3.6, 5.45, [
    [("One pair gives a surface, not a point — ", 12.5, TEXT, False), ("intersecting many pairs gives location", 12.5, CYAN, True), (": that is why the network is multistatic.", 12.5, TEXT, False)],
    [("A Mach-6 target's Doppler falls outside filters built for Mach 0.8 — ", 12.5, TEXT, False), ("standard processors literally discard hypersonics as glitches", 12.5, YELLOW, True), (". Our processing chain is tuned for Mach 3–20.", 12.5, TEXT, False)],
    [("Link budget: P_r ∝ 1/(R_t²R_r²) — weak opportunistic sources demand ", 12.5, TEXT, False), ("coherent integration", 12.5, TEXT, True), (" (gain ≈ N pulses; 1 ns of clock error = 30 cm of range error — hence atomic-clock timing discipline).", 12.5, TEXT, False)],
], size=12.5, gap=8, mcolor=CYAN)

# 33 MATH II — TOMOGRAPHY
s = new_slide("The math — II", "Tomography: from line integrals to an image", CYAN,
    notes="Every modality measures weighted line integrals of the density perturbation. Discretize into voxels: m = Ax + noise, A the Radon-like geometry matrix; regularized inversion (Tikhonov/TV/sparsity). Resolution and detectability are set by geometry and noise — quantified next.")
bullets(s, 0.55, 1.75, 6.0, [
    [("Each path measurement is a ", 14, TEXT, False), ("weighted line integral", 14, CYAN, True), (" of the electron-density perturbation along that path.", 14, TEXT, False)],
    [("Discretize space into voxels → a linear system: recover the density field from many crossing paths.", 14, TEXT, False)],
    [("Ill-posed (limited angles, uneven coverage) → ", 14, TEXT, False), ("regularized inversion", 14, YELLOW, True), (": Tikhonov, total-variation, or ", 14, TEXT, False), ("sparsity", 14, GREEN, True), (" priors — a compact anomaly (a wake) is exactly the sparse case.", 14, TEXT, False)],
    [("This machinery is standard [ESTABLISHED] — the contribution is the ", 13.5, TEXT, False), ("source", 13.5, YELLOW, True), (" (lightning) and the ", 13.5, TEXT, False), ("quantified envelope", 13.5, YELLOW, True), (" of what it can resolve.", 13.5, TEXT, False)],
], size=14, gap=9, mcolor=CYAN)
mathbox(s, 6.95, 1.9, 5.75, ["m_p = ∫_p κ(r)·δn_e(r) dl        (one path, one number)",
                             "m = A x + noise                  (all paths, all voxels)",
                             "x̂ = argmin ‖Ax−m‖²_Σ + λ·R(x)    (regularized inverse)"], size=12.5)
panel(s, 6.95, 3.85, 5.75, 2.4, fill=PANEL2, line_color=GRIDLN)
txt(s, 7.15, 4.0, 5.3, 0.3, [("CROSSING PATHS OVER A VOXEL GRID", 10.5, DIM, True)])
for gx in range(8):
    line(s, 7.3+gx*0.65, 4.35, 7.3+gx*0.65, 6.0, GRIDLN, 0.75)
for gy in range(4):
    line(s, 7.3, 4.35+gy*0.55, 12.5, 4.35+gy*0.55, GRIDLN, 0.75)
import random as _r
_r.seed(7)
for c in [YELLOW, CYAN, GREEN, ORANGE, PURPLE, BLUE]:
    y1_, y2_ = 4.35+_r.random()*1.6, 4.35+_r.random()*1.6
    line(s, 7.3, y1_, 12.5, y2_, c, 1.6)
dot(s, 10.2, 5.1, 0.3, RED)

# 34 FRESNEL WALL
s = new_slide("The honest wall", "Physics caps the resolution: ~100–300 km blobs", ORANGE,
    notes="Fresnel zone: can't resolve below r_F = sqrt(lambda d1 d2/(d1+d2)). Worked number: 10 kHz → λ=30 km; D=1500 km → r_F ≈ 106 km. Plus cadence: the illuminator IS the weather; refresh ~minutes; Mach 6 = 120 km/min. Conclusion: glimpses, never tracks — and a line integral has no depth. State it proudly — this honesty is the credibility.")
mathbox(s, 0.55, 1.8, 6.1, ["r_F = √( λ·d₁·d₂ / (d₁+d₂) )",
                            "sferic: f ≈ 10 kHz  ⇒  λ = 30 km",
                            "D = 1500 km  ⇒  r_F = ½·√(30·1500) ≈ 106 km"], size=13)
bullets(s, 0.55, 3.7, 6.1, [
    [("So sferic tomography paints with ", 13.5, TEXT, False), ("~100–300 km pixels", 13.5, ORANGE, True), (" — fat paintbrushes, not pencil beams. A hard physical ceiling, independent of processing cleverness.", 13.5, TEXT, False)],
    [("Cadence: the illuminator IS the weather — refresh is ", 13.5, TEXT, False), ("minutes at best", 13.5, ORANGE, True), (", and a Mach-6 vehicle crosses a full resolution cell per refresh.", 13.5, TEXT, False)],
    [("And a line integral has ", 13.5, TEXT, False), ("no depth", 13.5, RED, True), (" — you cannot localize along a ray. Remember this wall: the extension exists to dissolve it.", 13.5, TEXT, False)],
], size=13.5, gap=8, mcolor=ORANGE)
panel(s, 7.0, 1.85, 5.7, 4.4)
txt(s, 7.25, 2.05, 5.2, 0.4, [("DETECTION vs TRACKING — the ladder", 13, YELLOW, True)])
rungs = [("1 · plausible now", GREEN, "post-event DETECTION: “something Mach-6 crossed this volume in this window” — itself publishable"),
         ("2 · hard, reachable", ORANGE, "real-time detection + rough trajectory (Phase-II tier)"),
         ("3 · nobody has it", RED, "track-quality data good enough to cue an interceptor")]
yy = 2.55
for t, c, d in rungs:
    panel(s, 7.25, yy, 5.2, 1.05, fill=PANEL2, line_color=c)
    txt(s, 7.45, yy+0.12, 4.8, 0.35, [(t, 12.5, c, True)])
    txt(s, 7.45, yy+0.48, 4.8, 0.5, [(d, 10.5, TEXT, False)])
    yy += 1.22
txt(s, 7.0, 6.3, 5.7, 0.4, [("Claiming rung 3 is how you get dismissed. We claim rung 1 and earn rung 2.", 11, DIM, False)])

# 35 DETECTABILITY / KILL
s = new_slide("The quantitative heart", "The detectability envelope — and the one number nobody has", ORANGE,
    notes="Cramer-Rao: minimum resolvable perturbation per voxel from geometry + noise — a publishable deliverable on its own. The [OPEN/KILL] question: does a 20-40km wake couple into the waveguide strongly enough to beat natural ionospheric churn? That number is what the study exists to produce. GNSS-TEC is the fallback if it kills the novel modality.")
mathbox(s, 0.55, 1.85, 6.0, ["F = (1/σ_n²)·AᵀA        (Fisher information)",
                             "Cov(x̂) ⪰ F⁻¹            (Cramér-Rao bound)",
                             "diag(F⁻¹) → min detectable δn_e per voxel"], size=13)
bullets(s, 0.55, 3.75, 6.0, [
    [("Computing this envelope — ", 13.5, TEXT, False), ("minimum detectable perturbation vs receiver count and geometry, benchmarked against natural variability", 13.5, YELLOW, True), (" — is a publishable deliverable on its own.", 13.5, TEXT, False)],
], size=13.5, gap=8, mcolor=ORANGE)
panel(s, 7.0, 1.85, 5.7, 4.4, line_color=RED)
txt(s, 7.25, 2.1, 5.2, 0.4, [("[OPEN / KILL] — the deciding question", 13.5, RED, True)])
txt(s, 7.25, 2.6, 5.2, 1.6, [("Does a hypersonic wake at 20–40 km altitude couple into the Earth–ionosphere waveguide strongly enough to beat the ionosphere's natural churn?", 14, TEXT, True)])
bullets(s, 7.25, 4.3, 5.2, [
    [("That number is ", 12, TEXT, False), ("unmeasured — by anyone", 12, RED, True), (". Producing it is the point of the study.", 12, TEXT, False)],
    [("If it kills the novel modality: ", 12, TEXT, False), ("GNSS-TEC is the proven fallback", 12, GREEN, True), (" (its physics already works on rockets and reentries). The program survives its own kill condition.", 12, TEXT, False)],
], size=12, gap=7, mcolor=RED)

# 36 PAPER PLAN
s = new_slide("The publication plan", "A real paper, on public data, with named phases and a kill-search first", CYAN,
    notes="Phase 0 kill-search vs Cummer/Inan single-path lineage — separating from prior work IS half the contribution. Phase 1 forward model + Cramer-Rao envelope. Phase 2 validate on solar flares (GOES ground truth; 2026 = solar max). Phase 3: hypersonics as FUTURE WORK only. No hardware needed for 0-2 (WWLLN, public VLF nets, GOES); $100-300 nodes are a bonus. AGU abstract ~Aug 5 — that clock is part of the ask.")
steps = [("PHASE 0", "kill-search (1–2 wks)", "state the novelty PRECISELY against prior single-path VLF work (Stanford lineage, Cummer & Inan). If it can't be separated, the paper dies here — finding the gap is half the contribution.", RED),
         ("PHASE 1", "sensitivity study", "sferic-propagation forward model + synthetic wake + the Cramér-Rao detectability envelope. Sparse Bayesian tomography with physics-informed priors. Publishable alone.", YELLOW),
         ("PHASE 2", "real-data validation", "reconstruct a KNOWN event — solar-flare ionospheric disturbances with GOES X-ray ground truth (2026 ≈ solar maximum: events are frequent). The credibility jump.", GREEN),
         ("PHASE 3", "future work, named", "hypersonic detection written as the horizon, not the claim. Naming it reads as confident; claiming it reads as a crank.", BLUE)]
x = 0.55
for tag_, t, d, c in steps:
    panel(s, x, 1.85, 2.98, 3.6)
    txt(s, x+0.2, 2.0, 2.6, 0.35, [(tag_, 13, c, True)])
    txt(s, x+0.2, 2.36, 2.6, 0.4, [(t, 12.5, TEXT, True)])
    txt(s, x+0.2, 2.85, 2.62, 2.5, [(d, 10.5, DIM, False)])
    if x > 0.6: line(s, x-0.18, 3.4, x-0.02, 3.4, DIM, 2, arrow=True)
    x += 3.18
bullets(s, 0.55, 5.7, 12.2, [
    [("No hardware required for Phases 0–2: ", 13, TEXT, True), ("WWLLN/GLD360 strike catalogs, public VLF receiver networks, IGS TEC, GOES logs — all public. $100–300 VLF nodes are a bonus, not a blocker.", 13, TEXT, False)],
    [("Venue: AGU Fall Meeting (abstract deadline ≈ Aug 5 — weeks away) or Radio Science / JGR Space Physics with an open preprint. ", 13, TEXT, False), ("This clock is part of why mentorship must start now.", 13, YELLOW, True)],
], size=13, gap=6, mcolor=CYAN)

# 37 EXTENSION SEED
s = new_slide("The extension — clearly labeled", "Turning the ionosphere from the medium into the detector", PURPLE,
    notes="Everything from here is [SPECULATIVE] and said so. But the seed is 90 years established: Luxembourg effect 1933, HAARP does it on purpose, early/fast VLF events show strong sferics already perturb crossing paths. Two waves that cross in the D-region MIX.")
tag(s, 0.55, 1.75, "[SPECULATIVE]", PURPLE)
txt(s, 2.3, 1.75, 10, 0.35, [("— the forward model is not yet derived; order-of-magnitude reasoning; explicitly may be wrong. The seed physics, however, is 90 years old:", 12.5, DIM, False)])
cards = [("Luxembourg effect · 1933", "a powerful station's modulation detected bleeding onto OTHER stations sharing the ionosphere — cross-modulation via the nonlinear D-region", GREEN, "[ESTABLISHED]"),
         ("HAARP", "deliberately heats the ionosphere to modulate it — the same effect, engineered on purpose", GREEN, "[ESTABLISHED]"),
         ("“Early/fast” VLF events", "strong natural sferics measurably perturb crossing VLF transmitter paths — the mixing, already visible in real data", GREEN, "[ESTABLISHED]")]
x = 0.55
for t, d, c, tg in cards:
    panel(s, x, 2.5, 3.95, 2.6)
    txt(s, x+0.22, 2.7, 3.5, 0.6, [(t, 14, TEXT, True)])
    txt(s, x+0.22, 3.35, 3.5, 1.3, [(d, 11.5, DIM, False)])
    txt(s, x+0.22, 4.68, 3.5, 0.3, [(tg, 10.5, c, True)])
    x += 4.12
panel(s, 0.55, 5.45, 12.2, 1.0)
txt(s, 0.85, 5.62, 11.6, 0.7, [("The takeaway from all three: ", 15, TEXT, False), ("two waves that cross in the D-region mix.", 15, PURPLE, True), ("  The leap: use that mixing as the sensor.", 15, TEXT, False)])

# 38 PUMPS + VOXEL 3D
s = new_slide("The extension — the mechanism", "Sferics as pumps: a product of two known fields localizes", PURPLE,
    notes="Every sferic briefly heats a patch of D-region; any other signal crossing that patch picks up an intermodulation imprint — generated ONLY in the intersection volume. Line integrals give blobs; products give points. The two-photon microscopy analogy: same trick, planetary scale, lightning as the laser.")
pic(s, os.path.join(HERE, "voxel3d.png"), 0.5, 1.6, h=4.8)
x0 = 7.6
bullets(s, x0, 1.85, 5.1, [
    [("A sferic ", 13, TEXT, False), ("heats", 13, YELLOW, True), (" a patch of D-region as it passes (the pump).", 13, TEXT, False)],
    [("Any other signal crossing that patch — a Navy VLF carrier, another sferic — picks up an ", 13, TEXT, False), ("intermodulation imprint", 13, CYAN, True), (".", 13, TEXT, False)],
    [("The imprint is generated ", 13, TEXT, False), ("only in the intersection volume", 13, RED, True), (" of the two waves: a line integral has no depth, but ", 13, TEXT, False), ("a product of two known fields localizes.", 13, PURPLE, True)],
    [("This is exactly how ", 13, TEXT, False), ("two-photon microscopy", 13, GREEN, True), (" shattered optical limits: nonlinearity confines signal to where two beams overlap. ", 13, TEXT, False), ("Two-photon microscopy of the ionosphere — lightning as the laser, the D-region as the sample.", 13, PURPLE, True)],
], size=13, gap=9, mcolor=PURPLE)

# 39 EXTENSION MATH
s = new_slide("The extension — the math flavor", "A bilinear inverse problem with free random illumination", PURPLE,
    notes="Heating: δσ = χ|Ep|². Cross-current χ|Ep|²·Eprobe radiates intermod products. Measurement = volume integral of χ times TWO KNOWN fields — appreciable only in the intersection. Recovering χ = bilinear inverse, neighbor of phase retrieval/ptychography: random illumination (lightning IS random) + sparse object (a wake) = compressed-sensing recovery regime. Pump-probe delays map per-voxel relaxation times — planetary-scale pump-probe spectroscopy.")
mathbox(s, 0.55, 1.85, 6.1, ["δσ ∝ χ·|E_pump|²           (heating → conductivity)",
                             "J_cross ∝ χ·|E_pump|²·E_probe   (the mixing term)",
                             "m_ij ∝ ∫ χ(r)·A_i(r)·B_j(r) dV  (both fields KNOWN)",
                             "χ̂ = argmin ‖χ‖₁  s.t.  measurements match"], size=12.5)
bullets(s, 0.55, 4.35, 6.1, [
    [("Mathematical neighbors: ", 12.5, TEXT, False), ("phase retrieval and ptychography", 12.5, PURPLE, True), (" — where random illumination + a sparse object gives provable compressed-sensing recovery.", 12.5, TEXT, False)],
    [("Here the illumination is random ", 12.5, TEXT, False), ("for free", 12.5, YELLOW, True), (" (lightning), and a wake is maximally sparse in space-time — exactly the regime where the guarantees bite.", 12.5, TEXT, False)],
], size=12.5, gap=7, mcolor=PURPLE)
panel(s, 7.0, 1.85, 5.7, 4.5)
txt(s, 7.25, 2.05, 5.2, 0.4, [("IF IT WORKS (three revolutions)", 13, PURPLE, True)])
bullets(s, 7.25, 2.5, 5.2, [
    [("Voxels instead of blobs: ", 12, TEXT, True), ("~50 sferics/s × a dozen carriers = millions of voxel interrogations per day, from the same cheap receivers.", 11.5, TEXT, False)],
    [("Fluorescence-like contrast: ", 12, TEXT, True), ("a wake has anomalous heating response — it glows in the mixing channel while the ambient ionosphere stays dark.", 11.5, TEXT, False)],
    [("A brand-new observable: ", 12, TEXT, True), ("pump-probe delays map every voxel's relaxation time — planetary-scale pump-probe spectroscopy. Nobody has that instrument.", 11.5, TEXT, False)],
], size=12, gap=8, mcolor=PURPLE)
txt(s, 7.25, 5.75, 5.2, 0.55, [("[OPEN/KILL]: does one sferic deposit enough energy for the product to clear noise? Rescue: stack millions of coincidences (SNR ~ √N). The first experiment measures exactly this.", 10.5, DIM, False)])

# 40 EPISTEMIC LEDGER
s = new_slide("How I keep myself honest", "The epistemic ledger — every claim carries its tag", CYAN,
    notes="This slide is the answer to 'is this student a crank?' — the opposite: the discipline of never blurring proven with hoped. Walk it slowly.")
rows = [
    ["tag", "meaning", "what carries it"],
    [("[ESTABLISHED]", GREEN, True), "standard physics/engineering, safe to assert", "bistatic math · Babinet · TEC · tomography · Fresnel limits · Cramér-Rao · Luxembourg/HAARP seeds"],
    [("[NOVEL]", YELLOW, True), "the research contribution — plausible, undemonstrated", "lightning as a distributed tomographic illuminator · the fusion architecture"],
    [("[SPECULATIVE]", PURPLE, True), "theoretical leap, forward model not derived, may be wrong", "the entire cross-modulation extension"],
    [("[OPEN/KILL]", RED, True), "the measurement that decides whether a claim lives", "wake–waveguide coupling vs natural churn · sferic energy per crossing volume"],
]
table(s, 0.55, 1.85, 12.2, rows, [1.9, 4.0, 6.3], sizes=(12,11.5), row_h=0.52)
panel(s, 0.55, 4.75, 12.2, 1.5)
txt(s, 0.85, 4.95, 11.6, 1.2, [("Overclaiming — conflating detection with tracking, or presenting speculation as fact — is the fastest way to lose the exact audiences that matter: ionospheric physicists and technical evaluators. This ledger is why the project is credible at sixteen ", 13.5, TEXT, False), ("and would be credible at any age.", 13.5, YELLOW, True)])

# 41 TRACK B ASK
s = new_slide("Program Two — status & the ask", "A feasibility study with a named venue, public data, and a mentor gap", CYAN,
    notes="Everything is scoped: phases, kill conditions, venue, data sources. What's missing is the domain mentor. Cody. Speak to his specific fit from my mentor research here.")
bullets(s, 0.55, 1.8, 7.3, [
    [("Where it stands: ", 14.5, TEXT, True), ("architecture designed · math worked · kill conditions named · publication plan phased · all on public data (WWLLN, GOES, IGS) — no hardware required to start.", 14, TEXT, False)],
    [("What it is NOT: ", 14.5, TEXT, True), ("a claim to detect hypersonics tomorrow. It is a rigorous detectability study — the version of this idea that serious researchers respect.", 14, TEXT, False)],
    [("What I need a mentor for: ", 14.5, YELLOW, True), ("the Phase-0 kill-search against the VLF literature · forward-model guidance (waveguide-mode propagation) · keeping the epistemic ledger honest · the AGU/Radio Science pathway.", 14, TEXT, False)],
    [("This is the “something new” Polygence agreed I could pursue ", 14, TEXT, False), ("in my acceptance interview", 14, CYAN, True), (". It runs on its own clock — no shortcuts — but it starts with a mentor.", 14, TEXT, False)],
], size=14, gap=10, mcolor=CYAN)
panel(s, 8.15, 1.8, 4.6, 3.3)
txt(s, 8.4, 2.05, 4.1, 0.4, [("REQUESTED MENTOR", 13, CYAN, True)])
panel(s, 8.4, 2.55, 4.1, 1.1, fill=PANEL2, line_color=CYAN)
txt(s, 8.6, 2.7, 3.8, 0.35, [("Cody — Lightning Radar", 14, TEXT, True)])
txt(s, 8.6, 3.08, 3.8, 0.55, [("selected by name from Polygence's mentor pool after my own deep review of profiles, labs, and publications", 10.5, DIM, False)])
txt(s, 8.4, 3.85, 4.2, 1.1, [("The right domain mentor turns a strong framework into a defensible paper — and keeps a 0→expert student from unforced errors in a physicist's field.", 11, DIM, False)])

# ============================ ACT 4 — THE DEAL ============================
section("The proposal", "Three mentors. Two papers. No additional cost.", "What I'm asking for, why it's fair, and why Polygence should want to say yes.", GREEN,
    notes="Land the plane. Calm, specific, checkable.")

# 43 TWO-TRACK PLAN
s = new_slide("The plan", "Two tracks, two clocks, both already moving", GREEN,
    notes="Track A: paper draft in weeks with mentorship — the in-time publication. Track B: honest long arc — Phase 0/1 by fall, AGU or journal on its own schedule. Both start the week mentors are assigned.")
rows = [
    ["", "NOW → 2 weeks", "→ ~8 weeks", "→ December"],
    [("TRACK A · Ceiling Router", YELLOW, True), "mentors onboard; claims scoped vs literature", "full draft → submission to chosen venue", "revision cycle; preprint public for applications"],
    [("TRACK B · Lightning Radar", CYAN, True), "Phase-0 kill-search with mentor; AGU abstract decision (deadline ≈ Aug 5)", "Phase-1 forward model + detectability envelope", "Phase-2 flare validation; AGU presentation or journal preprint"],
]
table(s, 0.55, 1.95, 12.2, rows, [2.8, 3.2, 3.2, 3.0], sizes=(12,11.5), row_h=0.62)
bullets(s, 0.55, 4.4, 12.1, [
    [("Track A is the ", 14, TEXT, False), ("in-time", 14, YELLOW, True), (" result my applications need. Track B is the ", 14, TEXT, False), ("promised “new”", 14, CYAN, True), (" done right — no rushing a physics paper.", 14, TEXT, False)],
    [("Every deliverable above is checkable — drafts, data, code, and the epistemic ledger are all open for inspection at any point.", 14, TEXT, False)],
], size=14, gap=8, mcolor=GREEN)

# 44 MENTORS
s = new_slide("The people", "Three mentors, chosen by name, matched to need", GREEN,
    notes="IMPORTANT WHEN PRESENTING: add 2-3 specific credentials per mentor here from my deep-research report (affiliations, labs, publications, Polygence profiles) — speak to why EACH is the right match. The slide frames the roles; the specifics are the punch.")
cards = [("Amin", YELLOW, "Ceiling Router", "algorithms & optimization depth — scoping the theory claims (T3.1, convexity, dominance) against the literature and shaping the proofs for review"),
         ("Faisal", YELLOW, "Ceiling Router", "systems research depth — the artifact/evaluation story, venue strategy, and the standards an accepted systems paper must meet"),
         ("Cody", CYAN, "Lightning Radar", "domain depth for the ionospheric/VLF program — the Phase-0 kill-search, forward-model rigor, and the AGU/Radio Science pathway")]
x = 0.55
for nm, c, proj, role in cards:
    panel(s, x, 1.85, 3.95, 3.7)
    txt(s, x+0.25, 2.1, 3.4, 0.5, [(nm, 22, TEXT, True)])
    tag(s, x+0.25, 2.72, proj, c)
    txt(s, x+0.25, 3.25, 3.5, 2.0, [(role, 12.5, DIM, False)])
    x += 4.12
panel(s, 0.55, 5.85, 12.2, 0.95)
txt(s, 0.85, 6.0, 11.7, 0.7, [("I did not ask for “more mentors.” I researched Polygence's own mentor pool — profiles, labs, publications — and identified the three specific people these projects need. ", 13.5, TEXT, False), ("That work is done; the match is ready.", 13.5, GREEN, True)])

# 45 THE FAIRNESS CASE
s = new_slide("Why no additional cost", "The fair remedy — and the easy win", GREEN,
    notes="Left: what was purchased vs delivered — the case in two columns, no adjectives needed. Right: what Polygence gains by saying yes. Close with the cost asymmetry.")
panel(s, 0.55, 1.8, 5.95, 4.5)
txt(s, 0.8, 2.0, 5.4, 0.4, [("THE ACCOUNT", 13, RED, True)])
rows = [["what was purchased", "what was delivered"],
        ["expert mentorship, promptly matched", "a month of unanswered requests"],
        ["guidance at the time-critical moment", "a first meeting spent on my mentor's background, not my research"],
        ["support for a new project (agreed in interview)", "two months, zero program-delivered progress"]]
table(s, 0.8, 2.45, 5.45, rows, [2.7, 2.75], sizes=(10.5,10.5), row_h=0.62)
txt(s, 0.8, 5.35, 5.5, 0.8, [("I'm not asking for a refund. I'm asking for the service that was purchased — delivered now, matched properly, at the scale the situation requires.", 12, TEXT, False)])
panel(s, 6.8, 1.8, 5.95, 4.5)
txt(s, 7.05, 2.0, 5.4, 0.4, [("WHAT POLYGENCE GAINS", 13, GREEN, True)])
bullets(s, 7.05, 2.45, 5.45, [
    [("Two publishable projects in flight — the exact outcomes the program exists to produce and showcase.", 12.5, TEXT, False)],
    [("The kind of student outcome your program exists to produce — happening loudly, on the record, ", 12.5, TEXT, False), ("inside your walls instead of despite them.", 12.5, YELLOW, True)],
    [("A story you want to tell: certified autorouting + a passive-radar feasibility study, mentored through Polygence.", 12.5, TEXT, False)],
    [("Cost of saying yes: mentor-hours. Cost of this outcome walking away: a very different story.", 12.5, TEXT, False)],
], size=12.5, gap=7, mcolor=GREEN)

# 46 CLOSE
s = new_slide(notes="Close warm but firm — let the work carry the confidence, never a self-compliment. Next steps are concrete: name the three mentors this week; Track A kickoff within days; AGU decision with Cody before Aug 5. Thank them. (If you want to reference the positive admission read aloud, do it lightly and move on — do not dwell on it.)")
panel(s, 0, 3.0, 13.333, 0.05, fill=GREEN, radius=False)
txt(s, 0.9, 1.55, 11.5, 0.4, [("THE CLOSE", 14, GREEN, True)])
txt(s, 0.9, 2.0, 11.7, 1.7, [("Two months in, I've built two research programs on my own.\nGive me the three mentors, and I finish them with you.", 28, TEXT, True)])
txt(s, 0.9, 3.9, 11.6, 0.6, [("That is the service I enrolled for — and the fastest way this becomes a story we both want to tell.", 16, DIM, False)])
bullets(s, 0.9, 4.7, 11.5, [
    [("This week: ", 14.5, TEXT, True), ("assign Amin + Faisal (Ceiling Router) and Cody (Lightning Radar) — no additional cost.", 14.5, TEXT, False)],
    [("Within days: ", 14.5, TEXT, True), ("Track A kickoff — the paper draft begins immediately.", 14.5, TEXT, False)],
    [("Before Aug 5: ", 14.5, TEXT, True), ("the AGU abstract decision for Track B, made with a mentor instead of alone.", 14.5, TEXT, False)],
], size=14.5, gap=8, mcolor=GREEN)
txt(s, 0.9, 6.35, 11, 0.4, [("Thank you — and I'm happy to walk through any slide, any proof, or any dataset in as much depth as you like.", 13, DIM, False)])

prs.save(OUT)
print(f"WROTE {OUT} — {SLIDE_NO[0]} slides")
