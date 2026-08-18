"""sec_70_radar_ext — slides 47-53: the cross-modulation extension, the synthesis,
the epistemic ledger, and the Track-B close (Cody).
Facts: LIGHTNING-RADAR-BRIEF.md §16, §17, §19, §15; FACTS.md §1, §7.
Tone Law enforced: no praise-of-presenter; banned words absent from all visible text.
"""
from deckkit import *

ASSETS = r"C:/Users/Davi/loom/video/pptx_assets"


def _tagrow(s, x, y, labels_colors):
    xx = x
    for lab, col in labels_colors:
        tag(s, xx, y, lab, col)
        xx += 1.68


def _seed_card(s, x, y, w, h, title, body):
    panel(s, x, y, w, h, fill=PANEL, line_color=GRIDLN)
    tag(s, x + 0.22, y + 0.20, "[ESTABLISHED]", GREEN)
    txt(s, x + 0.22, y + 0.62, w - 0.44, 0.55, [(title, 15, CYAN, True)])
    txt(s, x + 0.22, y + 1.18, w - 0.44, h - 1.35, [(body, 11.5, TEXT, False)])


def s47_fence_and_seeds():
    s = new_slide(
        kicker="Program Two · The Extension", kcolor=CYAN,
        title="The extension — fenced, labeled, and 90 years of seed physics first",
        notes=(
            "Delivery: the fence IS the credibility. Say it plainly: 'watch how carefully I label "
            "this leap — that is the difference between a research program and a crank.' "
            "Read the [SPECULATIVE] banner aloud, word for word: forward model not derived, "
            "order-of-magnitude only, explicitly may be wrong. Then slow down for the three seed "
            "cards — each one is real, cited physics, and each earns the right to make the leap on "
            "the next slide. Land the takeaway line verbatim and pause: 'two waves that cross in "
            "the D-region mix.' That sentence is the entire launchpad. Do not blur the tags: the "
            "seeds are [ESTABLISHED]; everything after this banner is [SPECULATIVE]. The checker "
            "persona is grading exactly this discipline."
        ),
    )
    # SPECULATIVE fence banner
    panel(s, 0.55, 1.32, 12.25, 0.66, fill=PANEL2, line_color=PURPLE)
    tag(s, 0.78, 1.50, "[SPECULATIVE]", PURPLE)
    txt(s, 2.55, 1.44, 10.0, 0.5,
        [("Everything past this banner is a theoretical leap: forward model not derived · "
          "order-of-magnitude only · explicitly may be wrong. The fence is part of the design.",
          12.5, TEXT, False)])

    # three [ESTABLISHED] seed cards
    cw, cy, ch = 3.95, 2.22, 2.85
    _seed_card(s, 0.55, cy, cw, ch, "Luxembourg effect — 1933",
               "A powerful station's modulation was detected bleeding onto other stations sharing "
               "the ionosphere — cross-modulation through the nonlinear D-region. Known for "
               "~90 years.")
    _seed_card(s, 4.70, cy, cw, ch, "HAARP",
               "Deliberately heats the ionosphere to modulate it — the very same effect, "
               "engineered on purpose.")
    _seed_card(s, 8.85, cy, cw, ch, "Natural early/fast VLF events",
               "Strong sferics already measurably perturb crossing subionospheric VLF paths — "
               "nonlinear D-region mixing, already observed in real data.")

    # takeaway banner with a small crossing-waves sketch
    panel(s, 0.55, 5.32, 12.25, 1.05, fill=PANEL, line_color=GREEN)
    polyline(s, [(0.95, 5.58), (1.55, 5.92), (2.15, 5.62), (2.75, 5.98), (3.25, 5.70)], CYAN, 2.2)
    polyline(s, [(0.95, 6.10), (1.55, 5.78), (2.15, 6.06), (2.75, 5.72), (3.25, 6.02)], BLUE, 2.2)
    dot(s, 2.15, 5.84, 0.14, GOLD)
    txt(s, 2.02, 6.14, 1.6, 0.28, [("they mix here", 9.5, DIM, False)])
    txt(s, 3.65, 5.32, 9.0, 1.05,
        [("The takeaway: two waves that cross in the D-region mix.", 20, GREEN, True)],
        anchor=MSO_ANCHOR.MIDDLE)
    return s


def s48_the_leap():
    s = new_slide(
        kicker="Program Two · The Extension", kcolor=CYAN,
        title="The leap: sferics as pumps — a product of two fields localizes",
        notes=(
            "This is the highest-ceiling slide in the deck — let the energy show, and keep saying "
            "'if the kill question survives.' Teach the mechanism off the 3-D figure: every sferic "
            "briefly heats a patch of D-region (the pump); anything else crossing that patch picks "
            "up an intermodulation imprint born ONLY in the intersection volume. Then the key "
            "contrast, slowly: line integrals give blobs — that was the slide-40 wall — but a "
            "product of two KNOWN fields is appreciable only where both are, so it localizes. Say "
            "the analogy verbatim: 'two-photon microscopy of the ionosphere — lightning as the "
            "laser, the D-region as the sample.' The three 'if it works' payoffs are the "
            "revolution: voxels, fluorescence-like contrast, and a relaxation-time observable "
            "nobody can currently measure. Every claim here stays under the [SPECULATIVE] tag — "
            "point at the tags as you say it."
        ),
    )
    tag(s, 11.25, 0.34, "[SPECULATIVE]", PURPLE)

    # left: 3-D voxel figure + caption + blobs-to-voxels strip
    pic(s, os.path.join(ASSETS, "voxel3d.png"), 0.55, 1.55, w=6.1)
    txt(s, 0.55, 5.35, 6.1, 0.6,
        [("The imprint is generated only in the intersection volume of the two waves — "
          "the product localizes.", 11, DIM, False)])
    box(s, 0.55, 6.05, 2.95, 0.55, PANEL2, "line integrals ⇒ blobs (the wall)", 10.5, ORANGE,
        True, line_color=GRIDLN)
    line(s, 3.58, 6.32, 4.02, 6.32, PURPLE, 2.0, arrow=True)
    box(s, 4.10, 6.05, 2.95, 0.55, PANEL2, "product of two fields ⇒ voxels", 10.5, PURPLE,
        True, line_color=PURPLE)

    # right: mechanism, analogy, payoffs
    panel(s, 7.00, 1.45, 5.80, 2.02, fill=PANEL, line_color=GRIDLN)
    txt(s, 7.22, 1.58, 5.4, 0.3, [("THE MECHANISM", 11.5, CYAN, True)])
    bullets(s, 7.22, 1.92, 5.4, [
        [("Every sferic briefly heats a patch of the D-region — the ", 11.5, TEXT, False),
         ("pump", 11.5, PURPLE, True), (".", 11.5, TEXT, False)],
        [("Any other signal crossing that patch — a Navy VLF carrier, another sferic — "
          "picks up an intermodulation imprint.", 11.5, TEXT, False)],
        [("Stop measuring line integrals along paths; measure ", 11.5, TEXT, False),
         ("products of two known fields", 11.5, PURPLE, True),
         (" — and a product localizes.", 11.5, TEXT, False)],
    ], size=11.5, gap=4, mcolor=CYAN)

    panel(s, 7.00, 3.58, 5.80, 0.80, fill=PANEL2, line_color=PURPLE)
    txt(s, 7.22, 3.58, 5.4, 0.80,
        [("Two-photon microscopy of the ionosphere — lightning as the laser, "
          "the D-region as the sample.", 12.5, PURPLE, True)], anchor=MSO_ANCHOR.MIDDLE)

    txt(s, 7.00, 4.52, 4.0, 0.3, [("IF IT WORKS", 11.5, GOLD, True)])
    tag(s, 8.55, 4.50, "[SPECULATIVE]", PURPLE)
    bullets(s, 7.00, 4.88, 5.8, [
        [("Voxels instead of blobs", 11.5, TEXT, True),
         (" — ~50 sferics/s × a dozen carriers ⇒ millions of voxel interrogations per day, "
          "same cheap receivers.", 11.5, TEXT, False)],
        [("Fluorescence-like contrast", 11.5, TEXT, True),
         (" — the wake glows in the mixing channel; ambient churn stays dark.", 11.5, TEXT, False)],
        [("A brand-new observable", 11.5, TEXT, True),
         (" — per-voxel relaxation times (µs electron cooling → tens-of-seconds chemistry): "
          "planetary-scale pump-probe spectroscopy.", 11.5, TEXT, False)],
    ], size=11.5, gap=4, mcolor=PURPLE)
    return s


def s49_math_flavor():
    s = new_slide(
        kicker="Program Two · The Extension", kcolor=CYAN,
        title="The math flavor: a bilinear inverse with free random illumination",
        notes=(
            "For the checker persona, open with the disclaimer, verbatim: 'this is flavor, not a "
            "derived model — deriving it IS the proposed work.' Then walk the chain top to bottom: "
            "pump intensity heats electrons and perturbs conductivity; a crossing probe sees the "
            "perturbation as a mixing current; the measured intermod is a volume integral of chi "
            "against the PRODUCT of two known fields — known because the strike is geolocated by "
            "WWLLN/GLD360 and the carrier is fixed. Recovery is L1-regularized because a wake is "
            "maximally sparse. Then the neighbors panel: phase retrieval and ptychography are the "
            "same problem class, and there randomized illumination plus sparsity gives provable "
            "compressed-sensing recovery. Punchline, slowly: here the randomized illumination is "
            "free — lightning is random in space and time — and the wake is exactly the sparse "
            "object. This is the regime where the guarantees bite. Keep the [SPECULATIVE] tag in "
            "view the whole time."
        ),
    )
    tag(s, 11.25, 0.34, "[SPECULATIVE]", PURPLE)
    txt(s, 0.55, 1.28, 9.5, 0.35,
        [("Flavor, not a derived model — deriving it is the proposed work.", 12, DIM, False)])

    # left: the four-step mathbox chain
    ys = [1.75, 2.78, 3.81, 4.84]
    steps = [
        "δσ ∝ χ · |E_pump|²        — heating → conductivity",
        "J_cross ∝ χ · |E_pump|² · E_probe   — the mixing term",
        "m_ij ∝ ∫ χ(r)·A_i(r)·B_j(r) dV  — both fields KNOWN",
        "χ̂ = argmin ‖χ‖₁  s.t.  measurements match ∀(i,j)",
    ]
    for y0, ln in zip(ys, steps):
        mathbox(s, 0.55, y0, 7.15, [ln], size=13)
    for y0, y1 in zip(ys[:-1], ys[1:]):
        line(s, 4.12, y0 + 0.70, 4.12, y1 - 0.04, PURPLE, 2.0, arrow=True)

    # right: mathematical neighbors + why the regime fits
    panel(s, 8.00, 1.75, 4.80, 1.95, fill=PANEL, line_color=GRIDLN)
    txt(s, 8.22, 1.88, 4.4, 0.3, [("MATHEMATICAL NEIGHBORS", 11.5, BLUE, True)])
    bullets(s, 8.22, 2.22, 4.4, [
        [("Phase retrieval — recover x from |aᵀx|².", 11, TEXT, False)],
        [("Ptychography — an object from overlapping structured illuminations.", 11, TEXT, False)],
        [("In both: randomized illumination + a sparse object ⇒ compressed-sensing recovery "
          "with provable guarantees.", 11, TEXT, False)],
    ], size=11, gap=4, mcolor=BLUE)

    panel(s, 8.00, 3.85, 4.80, 1.85, fill=PANEL, line_color=GREEN)
    txt(s, 8.22, 3.98, 4.4, 0.3, [("WHY THE REGIME FITS", 11.5, GREEN, True)])
    bullets(s, 8.22, 4.32, 4.4, [
        [("Illumination randomized for FREE — lightning is random in space and time.",
          11, TEXT, False)],
        [("A wake is maximally sparse in space-time.", 11, TEXT, False)],
        [("Exactly where the guarantees bite.", 11, GREEN, True)],
    ], size=11, gap=4, mcolor=GREEN)

    # bottom strip: the localization mechanism in one sentence
    panel(s, 0.55, 5.90, 12.25, 0.85, fill=PANEL2, line_color=GRIDLN)
    txt(s, 0.80, 5.90, 11.8, 0.85,
        [("Both fields are known — the strike is geolocated (WWLLN / GLD360), the carrier is "
          "fixed. The product is appreciable only where both fields are: the intersection "
          "volume. That is the localization mechanism.", 12, TEXT, False)],
        anchor=MSO_ANCHOR.MIDDLE)
    return s


def s50_kill_and_rescue():
    s = new_slide(
        kicker="Program Two · The Extension", kcolor=CYAN,
        title="The extension's own kill question — and the statistical rescue",
        notes=(
            "Deliver the kill question levelly and then say, verbatim: 'I will not pretend to "
            "know this number. Nobody knows it. Producing it is the project.' Then both halves of "
            "the honest answer, in order: first the existence proof — early/fast VLF events show "
            "strong strikes ALREADY perturb crossing paths measurably, so the effect is real at "
            "the top of the strike distribution; second the rescue — millions of pump-probe "
            "coincidences per day, matched-filtered and stacked, SNR growing like the square root "
            "of N, may lift the weak crossings out of the noise. Point at the sketch: one crossing "
            "is buried; the stack shows a bump. Close on the gold line: this number is the first "
            "experiment, and it is the difference between a revolution and a dead end. Name the "
            "two horizon ideas in one breath each — named, not developed, still [SPECULATIVE] — "
            "and move on. Do not linger; restraint is the message."
        ),
    )
    # the kill question, full width
    panel(s, 0.55, 1.40, 12.25, 0.95, fill=PANEL2, line_color=RED)
    tag(s, 0.78, 1.72, "[OPEN/KILL]", RED)
    txt(s, 2.55, 1.40, 10.0, 0.95,
        [("Does an ordinary sferic deposit enough energy per crossing volume for the "
          "intermodulation product to clear receiver noise?", 15.5, TEXT, True)],
        anchor=MSO_ANCHOR.MIDDLE)

    # left: existence proof
    panel(s, 0.55, 2.55, 6.05, 2.30, fill=PANEL, line_color=GRIDLN)
    txt(s, 0.78, 2.68, 5.6, 0.3, [("HALF ONE — THE EXISTENCE PROOF", 11.5, GREEN, True)])
    tag(s, 4.75, 2.64, "[ESTABLISHED]", GREEN)
    bullets(s, 0.78, 3.05, 5.6, [
        [("Early/fast VLF events prove ", 12, TEXT, False),
         ("strong strikes already perturb crossing paths measurably", 12, TEXT, True),
         (".", 12, TEXT, False)],
        [("An existence proof at the top of the strike distribution — the physics is real; "
          "the question is how far down it reaches.", 12, TEXT, False)],
    ], size=12, gap=5, mcolor=GREEN)

    # right: statistical rescue with sqrt(N) sketch
    panel(s, 6.80, 2.55, 6.00, 2.30, fill=PANEL, line_color=GRIDLN)
    txt(s, 7.02, 2.68, 5.6, 0.3, [("HALF TWO — THE STATISTICAL RESCUE", 11.5, CYAN, True)])
    txt(s, 7.02, 3.02, 5.6, 0.75,
        [("Millions of pump-probe coincidences per day, matched-filtered and stacked: "
          "SNR ~ √N may lift the weak crossings out of the noise.", 12, TEXT, False)])
    noisy = [(7.10, 3.98), (7.30, 3.86), (7.50, 4.04), (7.70, 3.92), (7.90, 3.82),
             (8.10, 4.02), (8.30, 3.90), (8.50, 4.06), (8.70, 3.88), (8.90, 3.96),
             (9.10, 3.84), (9.30, 4.00), (9.50, 3.91), (9.70, 4.03), (9.90, 3.89),
             (10.10, 3.97)]
    polyline(s, noisy, DIM, 1.4)
    txt(s, 10.25, 3.80, 2.5, 0.3, [("single crossing — buried", 9.5, DIM, False)])
    stacked = [(7.10, 4.62), (7.65, 4.61), (8.05, 4.57), (8.35, 4.44), (8.60, 4.36),
               (8.85, 4.44), (9.15, 4.57), (9.55, 4.61), (10.10, 4.62)]
    polyline(s, stacked, GREEN, 2.2)
    txt(s, 10.25, 4.40, 2.5, 0.3, [("stack of N — SNR ~ √N", 9.5, GREEN, True)])

    # the stakes line
    txt(s, 0.55, 5.02, 12.25, 0.4,
        [("This number is the first experiment — and it is the difference between a revolution "
          "and a dead end.", 14.5, GOLD, True)], align=PP_ALIGN.CENTER)

    # horizon name-cards (named only)
    for x0, name, sub in [
        (0.55, "Full-waveform waveguide holography",
         "the whole Earth–ionosphere waveguide as a holographic cavity — named, not developed"),
        (6.80, "Schumann-resonance eigenmode seismology",
         "the cavity's normal modes as a planetary seismograph — named, not developed"),
    ]:
        panel(s, x0, 5.55, 6.00 if x0 > 1 else 6.05, 1.28, fill=PANEL2, line_color=GRIDLN)
        tag(s, x0 + 0.22, 5.72, "[SPECULATIVE]", PURPLE)
        txt(s, x0 + 1.95, 5.66, 4.0 if x0 > 1 else 4.05, 0.5, [(name, 12, TEXT, True)])
        txt(s, x0 + 0.22, 6.14, 5.6, 0.6, [(sub, 10.5, DIM, False)])
    return s


def s51_regime_change():
    s = new_slide(
        kicker="Program Two · The Pitch", kcolor=CYAN,
        title="The regime change: why this is the future of the radar field",
        notes=(
            "Full pitch energy — aimed entirely at the WORK; the presenter never appears in a "
            "sentence. The strongest superlatives are allowed ALOUD here, never printed. Walk the "
            "base five fast and confident: escapes both costs of active radar at once; obeys the "
            "criterion written in wartime; fuses two physical principles across complementary "
            "bands; puts the IP in the recognition, not the hardware; and is honest about the "
            "ladder — which is exactly WHY the audience that knows the difference will believe "
            "it. Then the extension five, with 'if the kill question survives' said once, "
            "clearly: medium becomes detector; the fatal flaw becomes the feature; contrast that "
            "ignores clutter; a brand-new observable; the same cheap receivers. Then stop, and "
            "read the banner line verbatim, slowly — it is the thesis of the entire program. "
            "Let it sit for two full seconds before advancing."
        ),
    )
    # left: the base system
    panel(s, 0.55, 1.45, 6.05, 4.35, fill=PANEL, line_color=CYAN)
    txt(s, 0.78, 1.58, 4.0, 0.3, [("THE BASE SYSTEM", 12.5, CYAN, True)])
    tag(s, 3.35, 1.54, "[ESTABLISHED]", GREEN)
    tag(s, 5.00, 1.54, "[NOVEL]", YELLOW)
    bullets(s, 0.78, 2.00, 5.6, [
        [("Escapes both costs of active radar at once", 12, TEXT, True),
         (" — no beacon to home on, no chosen band to shape against.", 12, TEXT, False)],
        [("Obeys a criterion written in wartime", 12, TEXT, True),
         (" — illumination that cannot be switched off.", 12, TEXT, False)],
        [("Fuses two physical principles across complementary bands", 12, TEXT, True),
         (" — covering a threat space no single passive modality can.", 12, TEXT, False)],
        [("The IP lives in the recognition, not the hardware", 12, TEXT, True),
         (" — cheap to build, hard to copy.", 12, TEXT, False)],
        [("Honest about the detection-vs-tracking ladder", 12, TEXT, True),
         (" — which is exactly why it is credible.", 12, TEXT, False)],
    ], size=12, gap=6, mcolor=CYAN)

    # right: the extension
    panel(s, 6.80, 1.45, 6.00, 4.35, fill=PANEL, line_color=PURPLE)
    txt(s, 7.02, 1.58, 4.2, 0.3, [("THE EXTENSION — IF THE KILL QUESTION SURVIVES",
                                   11.5, PURPLE, True)])
    tag(s, 11.05, 1.54, "[SPECULATIVE]", PURPLE)
    bullets(s, 7.02, 2.00, 5.55, [
        [("Turns the medium into the detector", 12, TEXT, True),
         (" — the ionosphere stops being noise and becomes the sensing element.",
          12, TEXT, False)],
        [("Converts the fatal flaw into the feature", 12, TEXT, True),
         (" — the line-integral wall dissolves into product-localized voxels.", 12, TEXT, False)],
        [("Contrast that ignores clutter", 12, TEXT, True),
         (" — the wake self-selects by its nonlinearity; ambient churn stays dark.",
          12, TEXT, False)],
        [("A brand-new observable", 12, TEXT, True),
         (" — planetary-scale relaxation-time spectroscopy.", 12, TEXT, False)],
        [("The same cheap receivers", 12, TEXT, True),
         (" — the upgrade is conceptual, not a bigger budget.", 12, TEXT, False)],
    ], size=12, gap=6, mcolor=PURPLE)

    # the unifying banner line, verbatim
    panel(s, 0.55, 6.00, 12.25, 0.90, fill=PANEL2, line_color=GOLD)
    txt(s, 0.80, 6.00, 11.75, 0.90,
        [("“It is not more power aimed at the problem — it is a change of physical regime "
          "that turns the hard target into the easy one.”", 16.5, GOLD, True)],
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    return s


def s52_epistemic_ledger():
    s = new_slide(
        kicker="Program Two · The Honesty Standard", kcolor=CYAN,
        title="The epistemic ledger: every claim wears its tag",
        notes=(
            "Walk this slowly — this ledger is the answer to 'is this person serious?'. One row "
            "at a time: what is asserted as established physics; what is claimed as the novel "
            "contribution (and note the fusion architecture sits here too, matching slide 36); "
            "what is fenced as speculative; and the open questions that DECIDE the claims. Then "
            "the why: overclaiming — detection conflated with tracking, speculation presented as "
            "fact — is the single fastest way to lose ionospheric physicists and DoD technical "
            "evaluators, the two audiences this program must convince. Offer the audit out loud: "
            "'pick any claim in the last twenty slides and I will show you its row.'"
        ),
    )
    rows = [
        ("[ESTABLISHED]", GREEN,
         "Bistatic geometry & Doppler · Babinet forward scatter · TEC & tomography machinery · "
         "Fresnel-zone limits · Cramér-Rao · the Luxembourg / HAARP / early-fast seed physics."),
        ("[NOVEL]", YELLOW,
         "Lightning as a distributed, continuous tomographic illuminator (pending the Phase-0 "
         "kill-search) · the direct-scatter + plasma-perturbation fusion architecture."),
        ("[SPECULATIVE]", PURPLE,
         "The entire cross-modulation extension — sferics as pumps, product-localization to "
         "voxels, relaxation spectroscopy, the bilinear inverse — plus both horizon ideas."),
        ("[OPEN/KILL]", RED,
         "Wake–waveguide coupling at 20–40 km · resolution vs natural variability · continental "
         "sync on commodity front-ends · sferic energy per crossing volume."),
    ]
    y = 1.50
    for lab, col, body in rows:
        box(s, 0.55, y + 0.30, 1.95, 0.40, PANEL2, lab, 11.5, col, True, line_color=col)
        panel(s, 2.65, y, 10.15, 0.98, fill=PANEL, line_color=GRIDLN)
        txt(s, 2.90, y, 9.7, 0.98, [(body, 12, TEXT, False)], anchor=MSO_ANCHOR.MIDDLE)
        y += 1.10

    panel(s, 0.55, 6.02, 12.25, 0.85, fill=PANEL2, line_color=GRIDLN)
    txt(s, 0.80, 6.02, 11.75, 0.85,
        [("Why the ledger exists: ", 12, DIM, False),
         ("overclaiming — detection conflated with tracking, speculation presented as fact — is "
          "the fastest way to lose ionospheric physicists and DoD technical evaluators.",
          12, TEXT, True)], anchor=MSO_ANCHOR.MIDDLE)
    return s


def s53_track_b_cody():
    s = new_slide(
        kicker="Program Two · Track B", kcolor=CYAN,
        title="Track B is ready for a mentor: the ask is Cody",
        notes=(
            "[CREDENTIALS — insert 2–3 specifics from mentors.md when supplied: affiliation, "
            "lab, publications, and the one-line reason each maps to THIS program. Speak them "
            "aloud here; the slide stays clean.] "
            "Delivery: calm and specific. Read the status checks briskly — the point is that "
            "the program is designed, not dreamed. Say the NOT line without flinching: this is "
            "not a claim to detect hypersonics tomorrow. Then the mentor functions, one by one — "
            "each is a concrete job, not a vibe: the Phase-0 kill-search against the Stanford-"
            "lineage VLF literature, forward-model rigor, keeping the ledger honest, the venue "
            "pathway, and making the co-author introduction credible. Land the clock firmly: the "
            "AGU abstract decision (≈ Aug 5) is precisely the first conversation that should "
            "happen WITH a mentor — weeks away. Close on the promise: this is the 'something "
            "new' Polygence agreed to at my admission interview. It starts with a mentor."
        ),
    )
    # left: where it stands
    panel(s, 0.55, 1.45, 7.10, 2.30, fill=PANEL, line_color=GRIDLN)
    txt(s, 0.78, 1.58, 6.6, 0.3, [("WHERE IT STANDS", 11.5, GREEN, True)])
    bullets(s, 0.78, 1.92, 6.65, [
        [("Architecture designed — four modalities + the fusion thesis.", 11.5, TEXT, False)],
        [("Math worked — geometry, link budget, timing, TEC, tomography, Cramér-Rao.",
          11.5, TEXT, False)],
        [("Kill conditions named, on their own slide — nothing hidden.", 11.5, TEXT, False)],
        [("Phases 0–2 run entirely on public data (WWLLN / GLD360, IGS TEC, GOES) — "
          "no hardware needed to start.", 11.5, TEXT, False)],
    ], size=11.5, gap=4, marker="✓  ", mcolor=GREEN)

    box(s, 0.55, 3.90, 7.10, 0.52, PANEL2,
        "What this is NOT: a claim to detect hypersonics tomorrow — the ladder stays honest.",
        11, ORANGE, True, line_color=ORANGE)

    panel(s, 0.55, 4.58, 7.10, 2.28, fill=PANEL, line_color=GRIDLN)
    txt(s, 0.78, 4.70, 6.6, 0.3, [("WHAT A MENTOR IS FOR, SPECIFICALLY", 11.5, CYAN, True)])
    bullets(s, 0.78, 5.04, 6.65, [
        [("The Phase-0 kill-search against the VLF literature — novelty scoped precisely.",
          11.5, TEXT, False)],
        [("Forward-model rigor (waveguide-mode propagation) · keeping the ledger honest.",
          11.5, TEXT, False)],
        [("The AGU / Radio Science pathway · making the co-author approach credible — "
          "the finished-artifact introduction.", 11.5, TEXT, False)],
    ], size=11.5, gap=4, mcolor=CYAN)
    _tagrow(s, 0.78, 6.48, [("[ESTABLISHED]", GREEN), ("[NOVEL]", YELLOW),
                            ("[SPECULATIVE]", PURPLE), ("[OPEN/KILL]", RED)])

    # right: mentor plate + the clock
    panel(s, 7.95, 1.45, 4.85, 3.35, fill=PANEL, line_color=CYAN)
    txt(s, 8.20, 1.70, 4.35, 0.6, [("CODY", 30, CYAN, True)])
    box(s, 8.20, 2.42, 2.30, 0.40, PANEL2, "Lightning Radar", 11.5, CYAN, True, line_color=CYAN)
    txt(s, 8.20, 3.00, 4.35, 0.85,
        [("Chosen by name from Polygence's own mentor pool — after my own review of "
          "profiles, labs, and publications.", 11.5, TEXT, False)])
    txt(s, 8.20, 3.90, 4.35, 0.80,
        [("This is the “something new” Polygence agreed to at my admission "
          "interview. It starts with a mentor.", 11.5, GOLD, True)])

    panel(s, 7.95, 4.98, 4.85, 1.55, fill=PANEL2, line_color=GOLD)
    txt(s, 8.20, 5.12, 4.35, 0.3, [("THE CLOCK", 11.5, GOLD, True)])
    txt(s, 8.20, 5.44, 4.35, 1.0,
        [("The AGU abstract decision — deadline ≈ Aug 5 — belongs in a mentored "
          "conversation, not a solo one. That is weeks away.", 12, TEXT, False)])
    return s


def build():
    s47_fence_and_seeds()
    s48_the_leap()
    s49_math_flavor()
    s50_kill_and_rescue()
    s51_regime_change()
    s52_epistemic_ledger()
    s53_track_b_cody()
