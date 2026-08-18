"""sec_80_deal — MODULE 8: The deal (slides 54-60).

Blueprint: BLUEPRINT.md section C, module `sec_80_deal`.
Facts: FACTS.md SS1 (timeline, ask, lean-ask reasoning), SS7 (AGU ~Aug 5).
Tone Law: composed accountability; dates carry the anger; the banned words
(the two praise terms and the dropped mentor's name) appear in ZERO visible text.
"""
from deckkit import *

KICK = "THE PROPOSAL"


def _hdr_note(txt_):
    return txt_


def build():
    # ------------------------------------------------------------------
    # 54 — SECTION DIVIDER
    # ------------------------------------------------------------------
    section(
        "The Proposal",
        "Two mentors, two papers, no additional cost",
        "What I'm asking for, why it is fair, and why saying yes is the best outcome "
        "Polygence can buy this quarter.",
        GREEN,
        notes=(
            "Land-the-plane tempo from here to the end: calm, specific, checkable. "
            "Breathe before you advance. Everything the audience just saw was evidence; "
            "these seven slides are the deal itself. Do not rush a single one of them."
        ),
    )

    # ------------------------------------------------------------------
    # 55 — Two tracks, two clocks, both already moving
    # ------------------------------------------------------------------
    s = new_slide(
        kicker=KICK, kcolor=GREEN,
        title="Two tracks, two clocks, both already moving",
        notes=(
            "Stress the asymmetry ON PURPOSE: Track A is the in-time paper; Track B is done "
            "RIGHT, not rushed — that division of clocks is the responsible design, so say it "
            "as design, not apology. Point at the Aug 5 cell when you reach it: 'that date is "
            "weeks away, which is why the mentor assignment cannot wait.' Close on the "
            "checkability line — every deliverable in this table is inspectable at any point. "
            "Delivery: brisk but even; this slide is logistics, the feeling comes later."
        ),
    )
    txt(s, 0.55, 1.55, 12.3, 0.4, [
        ("Both tracks start moving the week the mentors are assigned. Deliverables, not intentions:",
         14, DIM, False)])

    rows = [
        [("TRACK", GREEN, True), ("THIS WEEK", GREEN, True), ("NEXT", GREEN, True),
         ("THEN", GREEN, True), ("DESTINATION", GREEN, True)],
        [("Track A — Ceiling Router with Faisal", YELLOW, True),
         ("mentor on; paper kickoff within days", TEXT, False),
         ("claims scoped against the literature", TEXT, False),
         ("full draft — in weeks", TEXT, False),
         ("submission + public preprint before application deadlines", YELLOW, True)],
        [("Track B — Lightning Radar with Cody", CYAN, True),
         ("AGU abstract decision made together, before ~ Aug 5", TEXT, False),
         ("Phase-0 kill-search vs the VLF literature", TEXT, False),
         ("Phase-1 detectability envelope by fall", TEXT, False),
         ("Phase-2 flare validation — on its own honest clock", CYAN, True)],
    ]
    table(s, 0.55, 2.05, 12.25, rows, [2.45, 2.45, 2.45, 2.35, 2.55],
          sizes=(12, 11), row_h=0.98)

    # the two clocks, named
    box(s, 0.55, 5.35, 6.0, 0.62, PANEL, None)
    txt(s, 0.8, 5.47, 5.6, 0.4, [
        ("TRACK A:  ", 12.5, YELLOW, True),
        ("in time", 12.5, TEXT, True),
        ("  — the publication window is the clock", 11.5, DIM, False)])
    box(s, 6.8, 5.35, 6.0, 0.62, PANEL, None)
    txt(s, 7.05, 5.47, 5.6, 0.4, [
        ("TRACK B:  ", 12.5, CYAN, True),
        ("done right", 12.5, TEXT, True),
        ("  — the physics honesty is the clock", 11.5, DIM, False)])

    panel(s, 0.55, 6.2, 12.25, 0.62, fill=PANEL2, line_color=GRIDLN)
    txt(s, 0.85, 6.35, 11.7, 0.4, [
        ("Every deliverable is checkable at any point — drafts, data, code, and the epistemic "
         "ledger stay open for inspection.", 12.5, GREEN, True)])

    # ------------------------------------------------------------------
    # 56 — Why exactly one mentor per project — lean by design
    # ------------------------------------------------------------------
    s = new_slide(
        kicker=KICK, kcolor=GREEN,
        title="Why exactly one mentor per project — lean by design",
        notes=(
            "NEVER name the dropped mentor — the phrase is 'a second math-referee mentor,' "
            "nothing else. If asked 'why not three mentors?', this slide IS the answer: deliver "
            "it as engineering, not concession. Walk left panel first (the risk we declined to "
            "insure: it is residual AND backstopped for free), then turn to the red panel and "
            "slow down: 'the failure mode with no backstop is the paper not getting written — "
            "nobody reviews a paper that does not exist.' Land the closing banner verbatim. "
            "Tone: discipline, not need."
        ),
    )
    txt(s, 0.55, 1.55, 12.3, 0.4, [
        ("The obvious add-on for Program One would be a second, math-referee mentor. "
         "Considered — and deliberately declined:", 14, DIM, False)])

    # left panel: risk WITH backstop
    panel(s, 0.55, 2.15, 6.05, 3.7, fill=PANEL, line_color=GRIDLN)
    txt(s, 0.85, 2.35, 5.5, 0.35, [("RISK WITH A BACKSTOP — declined", 14, ORANGE, True)])
    txt(s, 0.85, 2.72, 5.5, 0.35, [("a math / optimization error in the proofs", 12.5, TEXT, True)])
    bullets(s, 0.85, 3.15, 5.55, [
        [("An explicit falsification campaign already caught and repaired a wrong theorem — "
          "pinned forever by a regression test in the suite.", 11.5, TEXT, False)],
        [("I caught a mislabeled result myself during grading.", 11.5, TEXT, False)],
        [("Peer review audits every exactness claim regardless — a slip costs a resubmission "
          "cycle, not the project.", 11.5, TEXT, False)],
    ], size=11.5, gap=5, mcolor=ORANGE)
    box(s, 0.85, 5.25, 5.45, 0.42, PANEL2, "residual risk  +  a free downstream backstop",
        11.5, ORANGE, True, line_color=ORANGE)

    # right panel: risk with NO backstop
    panel(s, 6.85, 2.15, 5.95, 3.7, fill=PANEL, line_color=RED)
    txt(s, 7.15, 2.35, 5.4, 0.35, [("RISK WITH NO BACKSTOP — the ask", 14, RED, True)])
    txt(s, 7.15, 2.72, 5.4, 0.35, [("the paper not getting written", 12.5, TEXT, True)])
    txt(s, 7.15, 3.12, 5.4, 0.55, [
        ("Nobody reviews a paper that doesn't exist.", 12.5, RED, True)])
    bullets(s, 7.15, 3.62, 5.45, [
        [("weekly accountability", 11.5, TEXT, False)],
        [("benchmark and evaluation protocol", 11.5, TEXT, False)],
        [("venue strategy", 11.5, TEXT, False)],
        [("knowing what makes reviewers kill a paper", 11.5, TEXT, False)],
    ], size=11.5, gap=4, mcolor=GREEN)
    box(s, 7.15, 5.25, 5.35, 0.42, PANEL2, "this is the mentor function requested",
        11.5, GREEN, True, line_color=GREEN)

    # arrow from conclusion to the unbackstopped cell
    line(s, 6.6, 6.35, 7.4, 5.75, GREEN, 2.2, arrow=True)

    panel(s, 0.55, 6.15, 12.25, 0.68, fill=PANEL2, line_color=GREEN)
    txt(s, 0.85, 6.32, 11.7, 0.4, [
        ("One mentor per project is the disciplined ask, not the discounted one.",
         14, GREEN, True)])

    # ------------------------------------------------------------------
    # 57 — The mentors, chosen by name, matched to function
    # ------------------------------------------------------------------
    s = new_slide(
        kicker=KICK, kcolor=GREEN,
        title="The mentors, chosen by name, matched to function",
        notes=(
            "[CREDENTIALS — this is the slide where mentors.md specifics get SPOKEN: 2-3 items "
            "per mentor — affiliation, lab, publications, and the one-line reason each item "
            "maps to THIS project. The deck stays clean if mentors.md is still absent.] "
            "Say both names slowly. The diligence line matters: you researched Polygence's OWN "
            "mentor pool — profiles, labs, publications — and chose these two specific people. "
            "That homework is part of the case: the match is done, ready to activate. "
            "Measured praise of the mentors is fine; zero sentences about yourself."
        ),
    )

    def mentor_card(x, accent, name, proj, func_title, items):
        panel(s, x, 1.9, 6.05, 4.15, fill=PANEL, line_color=accent)
        txt(s, x + 0.3, 2.12, 5.45, 0.55, [(name, 26, TEXT, True)])
        box(s, x + 0.3, 2.72, 2.9, 0.36, PANEL2, proj, 11.5, accent, True, line_color=accent)
        txt(s, x + 0.3, 3.25, 5.45, 0.35, [(func_title, 12.5, accent, True)])
        bullets(s, x + 0.3, 3.65, 5.5, items, size=11.5, gap=5, mcolor=accent)

    mentor_card(0.55, YELLOW, "Faisal", "CEILING ROUTER — TRACK A",
                "The paper-shipping function", [
        [("weekly accountability — the draft advances every single week", 11.5, TEXT, False)],
        [("benchmark and evaluation protocol for the results chapters", 11.5, TEXT, False)],
        [("venue strategy for a systems-plus-theory paper", 11.5, TEXT, False)],
        [("knows what makes reviewers kill systems papers — before they can", 11.5, TEXT, False)],
    ])
    mentor_card(6.85, CYAN, "Cody", "LIGHTNING RADAR — TRACK B",
                "The domain function", [
        [("VLF / ionosphere literature command for the Phase-0 kill-search", 11.5, TEXT, False)],
        [("forward-model rigor — waveguide-mode propagation done properly", 11.5, TEXT, False)],
        [("keeps the epistemic ledger honest; AGU / Radio Science pathway", 11.5, TEXT, False)],
        [("makes the finished-artifact co-author introduction credible", 11.5, TEXT, False)],
    ])

    panel(s, 0.55, 6.25, 12.25, 0.62, fill=PANEL2, line_color=GRIDLN)
    txt(s, 0.85, 6.4, 11.7, 0.4, [
        ("Chosen by name from Polygence's own mentor pool — profiles, labs, and publications "
         "reviewed. The match is done; it is ready to activate.", 12.5, TEXT, True)])

    # ------------------------------------------------------------------
    # 58 — The account: purchased next to delivered
    # ------------------------------------------------------------------
    s = new_slide(
        kicker=KICK, kcolor=GREEN,
        title="The account: what was purchased next to what was delivered",
        notes=(
            "SLOWEST slide in the deck. Even voice, no editorializing — the table does all the "
            "work. Read the delivered column dates aloud, plainly, then let the table sit in "
            "SILENCE for a full beat before the framing line. The displeasure should be felt "
            "here through pure fact density: dates in every cell, checkable by Polygence's own "
            "records. Do not raise your voice; do not add adjectives — 'sacrifice' is the only "
            "one you are allowed, and it is already on the slide. Then deliver the framing line "
            "verbatim: remedy, not upsell. This is the fairness lever at full strength; "
            "composure IS the strength."
        ),
    )
    rows = [
        [("PURCHASED", TEXT, True), ("DELIVERED", RED, True)],
        [("Expert mentorship, promptly matched", TEXT, False),
         ("Mentor assigned June 11. First meeting June 27 — 16 days later, and I did the chasing.",
          RED, False)],
        [("Guidance at a time-critical redirect", TEXT, False),
         ("June 27: the session covered my mentor's background. My project was not discussed. "
          "I left with no plan.", RED, False)],
        [("Support for the agreed new project", TEXT, False),
         ("~24 more days of stall before today's second meeting — July 21.", RED, False)],
        [("A publication timeline my family paid a great deal for — a real sacrifice", TEXT, False),
         ("~6 weeks since assignment (June 11): zero program-delivered research progress. "
          "(~2 months since enrollment and payment.)", RED, False)],
    ]
    table(s, 0.55, 1.75, 12.25, rows, [4.7, 7.55], sizes=(13, 11.5), row_h=0.88)

    panel(s, 0.55, 6.28, 12.25, 0.78, fill=PANEL2, line_color=GREEN)
    txt(s, 0.85, 6.4, 11.7, 0.55, [
        ("I am not asking for a refund. I am asking for the service that was purchased — "
         "delivered now, matched properly, at the scale the situation requires. ",
         12.5, TEXT, True),
        ("Two mentors across two projects is the remedy that makes this right — not an upsell.",
         12.5, GREEN, True)])

    # ------------------------------------------------------------------
    # 59 — What Polygence gains by saying yes
    # ------------------------------------------------------------------
    s = new_slide(
        kicker=KICK, kcolor=GREEN,
        title="What Polygence gains by saying yes",
        notes=(
            "Generous tone — you are inviting them onto the winning side, not cornering them. "
            "No threat language anywhere: the cost asymmetry states itself, so read the two "
            "boxes flatly and let the size difference do the talking. The one sentence to "
            "emphasize: 'the success story happens inside Polygence's walls instead of despite "
            "them.' Smile on this slide; the grievance is behind you."
        ),
    )
    # left: gains
    panel(s, 0.55, 1.85, 6.55, 4.9, fill=PANEL, line_color=GRIDLN)
    txt(s, 0.85, 2.05, 6.0, 0.35, [("THE GAINS", 14, GREEN, True)])
    bullets(s, 0.85, 2.5, 5.95, [
        [("Two publishable, genuinely novel projects in flight — the exact outcomes the "
          "program exists to produce.", 12.5, TEXT, False)],
        [("The success story happens ", 12.5, TEXT, False),
         ("inside Polygence's walls", 12.5, GREEN, True),
         (" instead of despite them — mentored through Polygence, on the record.", 12.5, TEXT, False)],
        [("A certified autorouter paper + a passive-radar feasibility study: a story worth "
          "telling every future applicant.", 12.5, TEXT, False)],
        [("Both tracks come with named mentors, dated next steps, and open, checkable "
          "artifacts — activation is one decision.", 12.5, TEXT, False)],
    ], size=12.5, gap=9, mcolor=GREEN)

    # right: cost asymmetry
    txt(s, 7.35, 2.05, 5.2, 0.35, [("THE COST ASYMMETRY", 14, ORANGE, True)])
    box(s, 7.35, 2.55, 5.2, 0.95, PANEL2, None, line_color=GREEN)
    txt(s, 7.6, 2.72, 4.7, 0.3, [("COST OF YES", 12, GREEN, True)])
    txt(s, 7.6, 3.05, 4.7, 0.3, [("mentor-hours.", 12.5, TEXT, False)])
    box(s, 7.35, 3.85, 5.2, 1.85, PANEL2, None, line_color=RED)
    txt(s, 7.6, 4.02, 4.7, 0.3, [("COST OF NO", 12, RED, True)])
    txt(s, 7.6, 4.38, 4.75, 1.2, [
        ("this outcome — two programs, two papers, and their story — walking away and "
         "finishing somewhere else.", 12.5, TEXT, False)])
    # the beam between them
    line(s, 9.95, 3.5, 9.95, 3.85, ORANGE, 2.0, arrow=True)
    txt(s, 7.35, 5.95, 5.2, 0.7, [
        ("The asymmetry states itself.", 12.5, DIM, False)])

    # ------------------------------------------------------------------
    # 60 — The close
    # ------------------------------------------------------------------
    s = new_slide(
        kicker=KICK, kcolor=GREEN,
        title="The close: this week, within days, before August 5",
        notes=(
            "Close warm and firm. Do NOT resummarize the grievance — it has been made; the "
            "last words look forward. Read the banner line, then the three dated actions, "
            "left to right, one breath each. If the admission enthusiasm comes up naturally in "
            "conversation, reference it lightly and institutionally — aloud only, never on a "
            "slide — and move on. Final sentence to the room, with eye contact: 'happy to walk "
            "through any slide, any proof, any dataset, at any depth.' Then stop talking."
        ),
    )
    panel(s, 0.55, 1.8, 12.25, 1.05, fill=PANEL2, line_color=GREEN)
    txt(s, 0.85, 1.98, 11.7, 0.75, [
        ("Six unmentored weeks produced everything you just saw. Give these programs the "
         "mentorship that was purchased — and they finish inside Polygence.",
         15.5, TEXT, True)])

    # three dated action chips
    acts = [
        ("THIS WEEK", "assign Faisal (Ceiling Router) and Cody (Lightning Radar) — "
                      "no additional cost", GREEN),
        ("WITHIN DAYS", "Track A paper kickoff: scope the claims, open the draft", YELLOW),
        ("BEFORE ~ AUG 5", "the AGU abstract decision for Track B — made with Cody, "
                           "not alone", CYAN),
    ]
    x = 0.55
    for kick, body, col in acts:
        panel(s, x, 3.25, 3.95, 2.0, fill=PANEL, line_color=col)
        txt(s, x + 0.25, 3.45, 3.5, 0.35, [(kick, 15, col, True)])
        txt(s, x + 0.25, 3.95, 3.5, 1.1, [(body, 12.5, TEXT, False)])
        x += 4.15
    line(s, 4.5, 4.25, 4.72, 4.25, DIM, 2.0, arrow=True)
    line(s, 8.65, 4.25, 8.87, 4.25, DIM, 2.0, arrow=True)

    # forward-looking close
    txt(s, 0.55, 5.75, 12.25, 0.4, [
        ("Thank you — for the admission, and for hearing this out properly today.",
         13, TEXT, False)])
    txt(s, 0.55, 6.25, 12.25, 0.4, [
        ("I am happy to walk through any slide, any proof, any dataset, at any depth.",
         13.5, GREEN, True)])
