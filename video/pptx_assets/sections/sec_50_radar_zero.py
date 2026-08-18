"""sec_50_radar_zero — Program Two: radar from zero to the fusion thesis (slides 29-36).

Blueprint: BLUEPRINT.md module `sec_50_radar_zero`. Facts: LIGHTNING-RADAR-BRIEF.md sections
0-7 (routed via FACTS.md section 7). Every number on these slides traces to the BRIEF; every
radar claim carries its epistemic tag chip.
"""
from deckkit import *

KICK = "Program Two · From zero"

TAG_COLORS = {
    "[ESTABLISHED]": GREEN,
    "[NOVEL]": YELLOW,
    "[SPECULATIVE]": PURPLE,
    "[OPEN/KILL]": RED,
}


def etag(s, x, y, label):
    """Epistemic tag chip in the deck-wide legend colors (slide 7 legend)."""
    return tag(s, x, y, label, TAG_COLORS[label])


# ---------------------------------------------------------------- slide 29
def s29_divider():
    section(
        "Program Two",
        "The Lightning Radar",
        "Passive sensing of stealth and hypersonics using only signals that already fill the "
        "sky — the new project Polygence agreed I could pursue. Taught from zero, tagged "
        "honestly.",
        CYAN,
        notes=(
            "Bridge aloud: 'Program One proves I finish things. Program Two is the one I was "
            "promised — the something-new project Polygence agreed to in my admission "
            "interview — and it runs on physics honesty rather than speed.' Reset tempo: you "
            "are teaching from zero again. Tell them explicitly: from here on, every claim "
            "carries an epistemic tag — [ESTABLISHED], [NOVEL], [SPECULATIVE], [OPEN/KILL] — "
            "and invite them to hold you to it. That discipline is aimed at the two hardest "
            "audiences this material will ever meet: ionospheric physicists and DoD technical "
            "evaluators. Conflating what is proven with what is hoped is the fastest way to "
            "lose both."
        ),
    )


# ---------------------------------------------------------------- slide 30
def s30_threats():
    s = new_slide(
        KICK,
        "How radar works — and the two threats that broke it",
        kcolor=CYAN,
        notes=(
            "From-zero pacing — assume zero radar knowledge; 60-75 seconds. Teach the "
            "emit/echo loop with the diagram at right, then the two threats in one sentence "
            "each. Slow down for the shared-assumption banner: BOTH threats exploit the same "
            "fact — the defender emits. Then count the two costs on your fingers: (1) the "
            "emitter is a beacon — anti-radiation missiles exist precisely for it; (2) the "
            "defender's chosen band is the attacker's optimization target — shape the airframe "
            "for exactly the frequencies you know the defender uses. The two-costs structure "
            "is load-bearing: the next slide's inversion must visibly escape both."
        ),
    )
    # ---- left column: the story
    panel(s, 0.55, 1.68, 6.5, 0.92, fill=PANEL, line_color=GRIDLN)
    txt(s, 0.75, 1.80, 6.1, 0.3, [("CLASSICAL RADAR", 12, CYAN, True)])
    txt(s, 0.75, 2.10, 6.1, 0.45,
        [("Emit a powerful microwave pulse — listen for the echo. Every search and "
          "fire-control radar is built on this loop.", 12, TEXT, False)])

    # two threat cards
    panel(s, 0.55, 2.76, 3.16, 1.86, fill=PANEL2, line_color=GRIDLN)
    txt(s, 0.72, 2.88, 2.85, 0.3, [("STEALTH", 12.5, RED, True)])
    etag(s, 2.05, 2.86, "[ESTABLISHED]")
    txt(s, 0.72, 3.24, 2.85, 1.3,
        [("Shaping + absorbing materials, engineered for the ~2–18 GHz bands radars actually "
          "use. Backscatter suppressed by orders of magnitude.", 11.5, TEXT, False)])
    panel(s, 3.89, 2.76, 3.16, 1.86, fill=PANEL2, line_color=GRIDLN)
    txt(s, 4.06, 2.88, 2.85, 0.3, [("HYPERSONICS", 12.5, ORANGE, True)])
    etag(s, 5.40, 2.86, "[ESTABLISHED]")
    txt(s, 4.06, 3.24, 2.85, 1.3,
        [("Mach 5+ and maneuvering — the engagement timeline collapses — and the vehicle "
          "flies wrapped in a plasma sheath.", 11.5, TEXT, False)])

    # shared assumption banner
    box(s, 0.55, 4.78, 6.5, 0.52, PANEL, None, line_color=CYAN)
    txt(s, 0.75, 4.90, 6.2, 0.35,
        [("Both exploit ONE shared assumption: ", 13, TEXT, False),
         ("the defender emits.", 13, CYAN, True)])

    # the two costs
    panel(s, 0.55, 5.46, 6.5, 1.42, fill=PANEL, line_color=GRIDLN)
    txt(s, 0.75, 5.56, 6.1, 0.3, [("EMITTING HAS TWO COSTS", 11.5, YELLOW, True)])
    bullets(s, 0.75, 5.88, 6.1, [
        [("Cost 1 — the emitter is a beacon: ", 11.5, TEXT, True),
         ("it can be geolocated, jammed, destroyed — anti-radiation missiles exist "
          "precisely for it.", 11.5, TEXT, False)],
        [("Cost 2 — the defender chooses the band: ", 11.5, TEXT, True),
         ("so the attacker optimizes the airframe against exactly those frequencies.",
          11.5, TEXT, False)],
    ], size=11.5, gap=4, mcolor=CYAN)

    # ---- right column: emit/echo diagram, conventional vs stealth
    panel(s, 7.30, 1.68, 5.45, 5.20, fill=PANEL2, line_color=GRIDLN)
    # scene 1 — conventional
    txt(s, 7.55, 1.80, 5.0, 0.3, [("CONVENTIONAL TARGET — the echo comes home", 11, GREEN, True)])
    line(s, 7.60, 3.62, 12.50, 3.62, GRIDLN, 1.5)
    dot(s, 7.98, 3.55, 0.16, CYAN)
    txt(s, 7.60, 3.70, 1.8, 0.28, [("radar (emits)", 10, DIM, False)])
    box(s, 11.35, 2.10, 1.05, 0.40, PANEL, "target", 10, TEXT, line_color=GRIDLN)
    line(s, 8.10, 3.48, 11.30, 2.42, CYAN, 2.0, arrow=True)
    txt(s, 9.15, 2.68, 1.2, 0.26, [("pulse", 10, CYAN, False)])
    line(s, 11.25, 2.60, 8.22, 3.58, GREEN, 2.0, dash=True, arrow=True)
    txt(s, 9.35, 3.30, 1.2, 0.26, [("echo", 10, GREEN, False)])
    # divider
    line(s, 7.55, 4.02, 12.50, 4.02, GRIDLN, 1.0, dash=True)
    # scene 2 — stealth
    txt(s, 7.55, 4.14, 5.0, 0.3, [("SHAPED TARGET — the echo goes anywhere but home", 11, RED, True)])
    line(s, 7.60, 6.30, 12.50, 6.30, GRIDLN, 1.5)
    dot(s, 7.98, 6.23, 0.16, CYAN)
    txt(s, 7.60, 6.38, 2.4, 0.28, [("radar hears nothing", 10, DIM, False)])
    box(s, 11.35, 4.55, 1.05, 0.40, PANEL, "shaped", 10, TEXT, line_color=RED)
    line(s, 8.10, 6.16, 11.30, 4.88, CYAN, 2.0, arrow=True)
    line(s, 11.75, 4.50, 12.55, 4.20, RED, 2.0, arrow=True)
    line(s, 11.90, 4.90, 12.60, 5.35, RED, 2.0, arrow=True)
    txt(s, 10.05, 5.55, 2.6, 0.30, [("deflected — by design", 10, RED, False)])
    return s


# ---------------------------------------------------------------- slide 31
def s31_inversion():
    s = new_slide(
        KICK,
        "The inversion: don't emit — receive what's already there",
        kcolor=CYAN,
        notes=(
            "Deliver the inversion as one clean sentence: don't emit — receive what is "
            "already there. Walk the diagram top to bottom: four families of always-on "
            "illumination raining onto cheap passive nodes. Then the consequences, briskly: "
            "nothing to jam, nothing to home a missile on, survives a first strike, and — the "
            "decisive counter-stealth point — the defender escapes the microwave band the "
            "target was shaped against. The scoping sentence at bottom right is for the "
            "research checker — say it crisply, without hedging: passive bistatic radar is "
            "NOT new; the claims here are the source mix, the fusion architecture, and one "
            "specific modality, which gets its own [NOVEL] tag in two slides. Precision about "
            "what is yours buys the right to be bold about it."
        ),
    )
    # ---- sky diagram
    panel(s, 0.55, 1.68, 12.25, 2.90, fill=PANEL2, line_color=GRIDLN)
    srcs = [
        (0.95, "LEO downlinks · Ku ~12 GHz", BLUE),
        (3.95, "HF broadcast · OTH radars", ORANGE),
        (6.95, "GNSS · two frequencies", GREEN),
        (9.95, "lightning · ~50 strikes/s", YELLOW),
    ]
    for x, lab, c in srcs:
        box(s, x, 1.92, 2.55, 0.44, PANEL, lab, 10.5, c, line_color=c)
    rxs = [2.35, 5.95, 9.55]
    for rx in rxs:
        box(s, rx, 3.92, 1.75, 0.40, PANEL, "passive node", 10.5, CYAN, line_color=CYAN)
    for x, lab, c in srcs:
        for rx in rxs:
            line(s, x + 1.27, 2.38, rx + 0.87, 3.92, c, 1.0)
    txt(s, 0.55, 4.14, 12.0, 0.3,
        [("nothing emitted — the sky is already lit", 11, DIM, False)],
        align=PP_ALIGN.CENTER)
    etag(s, 11.05, 1.78, "[ESTABLISHED]")

    # ---- consequences
    panel(s, 0.55, 4.82, 6.0, 2.06, fill=PANEL, line_color=GRIDLN)
    txt(s, 0.75, 4.92, 5.6, 0.3, [("WHAT NOT EMITTING BUYS", 11.5, CYAN, True)])
    bullets(s, 0.75, 5.24, 5.6, [
        [("Nothing to jam, nothing to home an anti-radiation weapon onto.", 11.5, TEXT, False)],
        [("Survives a first strike that would blind an active site.", 11.5, TEXT, False)],
        [("Escapes the microwave band the target was shaped against — pick illumination "
          "whose physics the shaping does not address.", 11.5, TEXT, False)],
    ], size=11.5, gap=4, mcolor=CYAN)

    # ---- honest scoping (for the checker)
    panel(s, 6.80, 4.82, 6.0, 2.06, fill=PANEL, line_color=GRIDLN)
    txt(s, 7.00, 4.92, 5.6, 0.3, [("HONEST SCOPING", 11.5, GREEN, True)])
    bullets(s, 7.00, 5.24, 5.6, [
        [("Passive bistatic / multistatic radar is not new.", 11.5, TEXT, True)],
        [("What is new here: the specific source mix · the fusion architecture · one "
          "specific modality — two slides ahead.", 11.5, TEXT, False)],
    ], size=11.5, gap=4, mcolor=GREEN)
    return s


# ---------------------------------------------------------------- slide 32
def s32_criterion():
    s = new_slide(
        KICK,
        "The founding criterion — a lesson bought in wartime Britain",
        kcolor=CYAN,
        notes=(
            "This slide buys enormous credibility with both personas — deliver it dry. The "
            "blackout story in two sentences: early British air defense tried bistatic "
            "detection off broadcast transmitters, and it died in part because the "
            "illumination could be switched off — in wartime the transmitters go dark, and "
            "the radar dies with them. Read the criterion once, slowly. Then the kill list: "
            "'we killed our own five most romantic ideas with one requirement' — no "
            "theatrical regret, just discipline. Point out that what survived is exactly the "
            "boring, always-on stuff: constellations, broadcasters, navigation satellites, "
            "weather. Down-selection is the opposite of gadget-collecting; let the "
            "struck-through list make that argument for you."
        ),
    )
    # ---- the lesson
    panel(s, 0.55, 1.68, 12.25, 0.94, fill=PANEL2, line_color=GRIDLN)
    etag(s, 11.05, 1.78, "[ESTABLISHED]")
    txt(s, 0.75, 1.82, 10.1, 0.7,
        [("Early British air defense experimented with bistatic detection off broadcast "
          "transmitters — abandoned in part because the illumination could be switched off: "
          "in wartime the transmitters go dark, and the radar dies with them.",
          12, TEXT, False)])

    # ---- the criterion banner
    box(s, 0.55, 2.78, 12.25, 0.74, PANEL, None, line_color=CYAN)
    txt(s, 0.85, 2.92, 11.7, 0.5,
        [("THE CRITERION — ", 14, CYAN, True),
         ("illumination must be continuous and un-switch-off-able: always-on for reasons no "
          "adversary controls, or too numerous to silence.", 14, TEXT, True)])

    # ---- eliminated vs selected
    panel(s, 0.55, 3.72, 6.0, 3.16, fill=PANEL, line_color=RED)
    txt(s, 0.75, 3.82, 5.6, 0.3, [("ELIMINATED BY THE CRITERION", 11.5, RED, True)])
    dropped = [
        ("Jovian decametric emission", 2.45),
        ("Schumann resonances as an illuminator", 3.45),
        ("galactic-noise shadowing", 2.25),
        ("pulsar timing", 1.30),
        ("meteor scatter", 1.40),
    ]
    yy = 4.18
    for it, ln_w in dropped:
        txt(s, 0.95, yy, 4.8, 0.3, [(it, 12, DIM, False)])
        line(s, 0.93, yy + 0.11, 0.93 + ln_w, yy + 0.11, RED, 1.6)
        yy += 0.40
    txt(s, 0.75, yy + 0.06, 5.6, 0.5,
        [("too intermittent, too weak, or too speculative for a real demonstrator",
          10.5, DIM, False)])

    panel(s, 6.80, 3.72, 6.0, 3.16, fill=PANEL, line_color=GREEN)
    txt(s, 7.00, 3.82, 5.6, 0.3, [("SELECTED — THE SOURCE MIX", 11.5, GREEN, True)])
    bullets(s, 7.00, 4.16, 5.6, [
        [("Starlink LEO downlinks — thousands, always on.", 11.5, TEXT, False)],
        [("HF broadcasters · megawatt foreign OTH radars · Navy VLF — on the air 24/7 for "
          "reasons no adversary controls.", 11.5, TEXT, False)],
        [("GNSS constellations — the world runs on them.", 11.5, TEXT, False)],
        [("Lightning — ~50 strikes/second worldwide; nobody switches off thunderstorms.",
          11.5, TEXT, False)],
    ], size=11.5, gap=4, mcolor=GREEN)
    txt(s, 7.00, 6.42, 5.6, 0.4,
        [("one requirement did the whole down-selection", 10.5, DIM, False)])
    return s


# ---------------------------------------------------------------- slide 33
def s33_principles():
    s = new_slide(
        KICK,
        "Two physically different ways to see a target — never conflate them",
        kcolor=CYAN,
        notes=(
            "The spine of the whole radar act — spend 20 extra seconds here. Principle A: "
            "the target reflects an illuminator — classical bistatic range-Doppler, just "
            "passive. Principle B: the target is NEVER illuminated; you detect the "
            "disturbance it makes in the ionosphere. Say the phrase exactly — 'it does not "
            "see the vehicle; it sees the hole the vehicle punches in the sky' — and pause. "
            "Then the warning, verbatim: confusing A and B is the number-one way to "
            "misunderstand this system. Every modality and every claim later states which "
            "principle it rides on — invite the audience to check. Note the tag split on "
            "Principle B: the physics is [ESTABLISHED]; applying it to this target class is "
            "the [NOVEL] part. Keeping that split visible is what keeps the physicists in "
            "the room."
        ),
    )
    # ---- Principle A
    panel(s, 0.55, 1.68, 6.0, 4.62, fill=PANEL, line_color=BLUE)
    txt(s, 0.75, 1.80, 5.4, 0.3, [("PRINCIPLE A — DIRECT SCATTER", 13, BLUE, True)])
    etag(s, 4.80, 1.78, "[ESTABLISHED]")
    bullets(s, 0.75, 2.18, 5.55, [
        [("The target reflects an illuminator; a receiver catches the reflection — "
          "bistatic range-Doppler.", 11.5, TEXT, False)],
        [("Used at two deliberately opposite wavelength regimes: microwave for resolution, "
          "HF because shaping fails there.", 11.5, TEXT, False)],
    ], size=11.5, gap=4, mcolor=BLUE)
    # mini-diagram: Tx -> target -> Rx
    panel(s, 0.75, 3.62, 5.55, 2.48, fill=PANEL2, line_color=GRIDLN)
    dot(s, 1.35, 5.55, 0.16, GOLD)
    txt(s, 0.90, 5.68, 1.9, 0.28, [("Tx (illuminator)", 10, GOLD, False)])
    box(s, 3.05, 4.05, 1.0, 0.40, PANEL, "target", 10, TEXT, line_color=GRIDLN)
    dot(s, 5.65, 5.55, 0.16, CYAN)
    txt(s, 4.80, 5.68, 1.4, 0.28, [("passive Rx", 10, CYAN, False)])
    line(s, 1.45, 5.45, 3.05, 4.42, GOLD, 2.0, arrow=True)
    line(s, 4.05, 4.42, 5.55, 5.45, BLUE, 2.0, dash=True, arrow=True)
    txt(s, 4.55, 4.65, 1.7, 0.28, [("reflection", 10, BLUE, False)])

    # ---- Principle B
    panel(s, 6.80, 1.68, 6.0, 4.62, fill=PANEL, line_color=CYAN)
    txt(s, 7.00, 1.80, 5.4, 0.3, [("PRINCIPLE B — IONOSPHERIC PERTURBATION", 13, CYAN, True)])
    etag(s, 7.00, 2.16, "[ESTABLISHED]")
    txt(s, 8.63, 2.19, 0.65, 0.26, [("physics", 10, DIM, False)])
    etag(s, 9.32, 2.16, "[NOVEL]")
    txt(s, 10.95, 2.19, 1.6, 0.26, [("application", 10, DIM, False)])
    txt(s, 7.00, 2.58, 5.55, 1.05,
        [("The target is never illuminated at all — you detect the disturbance it leaves in "
          "the ionosphere: plasma sheath + ionized wake = a local electron-density anomaly "
          "on every signal crossing the region.", 11.5, TEXT, False)])
    # mini-diagram: crossing rays through an anomaly
    panel(s, 7.00, 3.72, 5.55, 2.38, fill=PANEL2, line_color=GRIDLN)
    line(s, 7.15, 4.00, 12.40, 4.00, GRIDLN, 1.2, dash=True)
    txt(s, 10.65, 3.76, 1.85, 0.26, [("lower ionosphere", 9.5, DIM, False)])
    line(s, 7.30, 5.95, 12.30, 4.35, BLUE, 1.4)
    line(s, 12.30, 5.95, 7.40, 4.35, GREEN, 1.4)
    line(s, 7.90, 5.95, 11.60, 4.30, CYAN, 1.4)
    dot(s, 9.85, 5.12, 0.22, RED)
    txt(s, 8.35, 5.42, 4.4, 0.3,
        [("the anomaly — ", 10, RED, True),
         ("the hole the vehicle punches in the sky", 10, TEXT, False)])

    # ---- bottom banner
    box(s, 0.55, 6.48, 12.25, 0.48, PANEL, None, line_color=ORANGE)
    txt(s, 0.85, 6.58, 11.7, 0.32,
        [("Two physically different measurements. ", 12.5, TEXT, True),
         ("Conflating them is the #1 way to misunderstand this system — every later claim "
          "states which principle it uses.", 12.5, ORANGE, True)])
    return s


# ---------------------------------------------------------------- slide 34
def s34_direct_modalities():
    s = new_slide(
        KICK,
        "Modalities 1 & 2: direct scatter at opposite extremes",
        kcolor=CYAN,
        notes=(
            "Two modalities, opposite ends of the spectrum, one slide. Starlink first: "
            "thousands of always-on Ku-band downlinks; the counter-stealth mechanism is "
            "forward scatter — near the transmitter-receiver line the cross-section is set "
            "by the physical silhouette, Babinet's principle — a shadow cannot be shaped "
            "away. Point at the formula. Then the MANDATORY sentence, aloud and unprompted: "
            "Starlink is NOT the hypersonic layer — the plasma sheath mirrors Ku-band, the "
            "same physics as the reentry communications blackout, and Mach-5+ Doppler lands "
            "outside filters built for aircraft. Volunteering that boundary is the "
            "anti-overclaim proof for the checker persona. Then HF: wavelength comparable to "
            "the airframe puts you in the resonance region — shaping physically stops "
            "working — and skywave bends over the horizon for 1000+ km reach. Name the "
            "illuminators; they are already on the air."
        ),
    )
    # ---- Modality 1: Starlink
    panel(s, 0.55, 1.68, 6.0, 5.24, fill=PANEL, line_color=GRIDLN)
    txt(s, 0.75, 1.80, 5.4, 0.32, [("MODALITY 1 — STARLINK · Ku ~12 GHz", 12.5, BLUE, True)])
    etag(s, 4.80, 1.78, "[ESTABLISHED]")
    txt(s, 0.75, 2.12, 5.6, 0.28, [("direct scatter · high band", 10.5, DIM, False)])
    bullets(s, 0.75, 2.44, 5.6, [
        [("Thousands of always-on LEO downlinks blanket the sky — a persistent, "
          "multi-aspect illuminator.", 11.5, TEXT, False)],
        [("Counter-stealth = forward scatter: ", 11.5, TEXT, True),
         ("near the Tx–Rx line the cross-section is the silhouette (Babinet) — a shadow "
          "cannot be shaped away.", 11.5, TEXT, False)],
    ], size=11.5, gap=4, mcolor=BLUE)
    mathbox(s, 0.75, 3.72, 5.6, [
        "σ_fwd ≈ 4π A² / λ²   (A = silhouette area)",
    ], size=13)
    # honest boundary
    panel(s, 0.75, 4.62, 5.6, 1.62, fill=PANEL2, line_color=ORANGE)
    txt(s, 0.92, 4.72, 5.2, 0.3, [("HONEST BOUNDARY — not the hypersonic layer", 11, ORANGE, True)])
    bullets(s, 0.92, 5.04, 5.25, [
        [("The plasma sheath mirrors Ku-band — reentry-blackout physics.", 11, TEXT, False)],
        [("Mach-5+ Doppler falls outside filters built for aircraft — rejected as noise.",
          11, TEXT, False)],
    ], size=11, gap=3, mcolor=ORANGE)
    txt(s, 0.92, 5.94, 5.2, 0.3,
        [("→ the aircraft / stealth, high-resolution layer", 11, GREEN, True)])

    # ---- Modality 2: HF
    panel(s, 6.80, 1.68, 6.0, 5.24, fill=PANEL, line_color=GRIDLN)
    txt(s, 7.00, 1.80, 5.4, 0.32, [("MODALITY 2 — HF · 3–30 MHz", 12.5, ORANGE, True)])
    etag(s, 11.05, 1.78, "[ESTABLISHED]")
    txt(s, 7.00, 2.12, 5.6, 0.28, [("direct scatter · low band", 10.5, DIM, False)])
    bullets(s, 7.00, 2.44, 5.6, [
        [("10–100 m wavelengths ≈ airframe dimensions ⇒ the resonance region: ", 11.5, TEXT, True),
         ("shaping and absorbers tuned for GHz stop working — the target scatters like a "
          "resonant structure regardless of faceting.", 11.5, TEXT, False)],
        [("Skywave refracts off the ionosphere — over-the-horizon reach beyond 1000 km.",
          11.5, TEXT, False)],
        [("Illuminators already on the air: international shortwave broadcasters, "
          "megawatt-class foreign OTH radars, US Navy VLF stations.", 11.5, TEXT, False)],
    ], size=11.5, gap=4, mcolor=ORANGE)
    # resonance sketch: wavelength vs airframe
    panel(s, 7.00, 4.98, 5.6, 1.26, fill=PANEL2, line_color=GRIDLN)
    polyline(s, [(7.35, 5.55), (7.80, 5.22), (8.25, 5.55), (8.70, 5.22), (9.15, 5.55),
                 (9.60, 5.22), (10.05, 5.55)], ORANGE, 2.0)
    box(s, 7.35, 5.72, 2.70, 0.26, PANEL, "airframe (tens of m)", 9.5, TEXT, line_color=GRIDLN)
    txt(s, 10.30, 5.30, 2.2, 0.62,
        [("wavelength ≈ airframe ⇒ resonance", 10, DIM, False)])
    txt(s, 7.00, 6.60, 5.6, 0.3,
        [("→ the stealth-defeating, long-range, low-resolution layer", 11, GREEN, True)])
    return s


# ---------------------------------------------------------------- slide 35
def s35_perturbation_modalities():
    s = new_slide(
        KICK,
        "Modalities 3 & 4: the proven fallback and the novel core",
        kcolor=CYAN,
        notes=(
            "The fallback first, the novelty second. GNSS-TEC in two sentences: every "
            "navigation satellite broadcasts two frequencies; ionospheric delay is "
            "dispersive, so the differential delay measures electron content along each "
            "ray. It is mature — it routinely catches rocket launches, reentries, "
            "earthquakes — and that is the safe fallback if everything else dies. Then slow "
            "down and point at the 3-D picture while teaching the waveguide: strike, sferic "
            "bouncing between ground and lower ionosphere, receiver. Name the [NOVEL] tag "
            "out loud when you reach lightning tomography — 'this is the one genuinely new "
            "claim of the base system' — and attach its honesty in the same breath: no "
            "located prior literature for THIS continuous multi-path tomographic-imaging "
            "framing, pending the Phase-0 kill-search. Novelty plus its own audit, "
            "together — that is what a real researcher sounds like."
        ),
    )
    # ---- left column: the two modalities
    panel(s, 0.55, 1.68, 6.0, 2.10, fill=PANEL, line_color=GRIDLN)
    txt(s, 0.75, 1.80, 5.4, 0.3, [("MODALITY 3 — GNSS-TEC", 12.5, GREEN, True)])
    etag(s, 4.80, 1.78, "[ESTABLISHED]")
    bullets(s, 0.75, 2.14, 5.6, [
        [("Two frequencies per satellite; dispersive delay ⇒ total electron content along "
          "each ray.", 11, TEXT, False)],
        [("Mature — routinely catches rockets, reentries, earthquakes. No dedicated "
          "illuminator.", 11, TEXT, False)],
        [("→ the safe fallback for the plasma-perturbation claim.", 11, GREEN, True)],
    ], size=11, gap=3, mcolor=GREEN)

    panel(s, 0.55, 3.94, 6.0, 2.98, fill=PANEL, line_color=YELLOW)
    txt(s, 0.75, 4.06, 5.4, 0.3, [("MODALITY 4 — LIGHTNING TOMOGRAPHY", 12.5, YELLOW, True)])
    etag(s, 4.80, 4.04, "[NOVEL]")
    bullets(s, 0.75, 4.40, 5.6, [
        [("~50 strikes/second worldwide — each a broadband sferic riding the "
          "Earth–ionosphere waveguide.", 11, TEXT, False)],
        [("Every strike already geolocated (WWLLN / GLD360) ⇒ free sources of known "
          "position and time.", 11, TEXT, False)],
        [("Many strikes × many receivers = an ever-refreshing mesh of crossing paths ⇒ "
          "tomography of the lower ionosphere; a wake = a moving anomaly.", 11, TEXT, False)],
        [("Honest scope: ", 11, ORANGE, True),
         ("no located prior literature for this continuous multi-path tomographic-imaging "
          "framing — the genuine novelty of the stack (pending the Phase-0 kill-search).",
          11, TEXT, False)],
    ], size=11, gap=3, mcolor=YELLOW)

    # ---- right column: the 3D waveguide render + legend
    pic(s, r"C:/Users/Davi/loom/video/pptx_assets/waveguide3d.png", 6.80, 1.68, h=3.55)
    panel(s, 6.80, 5.35, 6.0, 1.57, fill=PANEL2, line_color=GRIDLN)
    txt(s, 7.00, 5.45, 5.6, 0.3, [("READ IT LIKE THIS", 11, CYAN, True)])
    txt(s, 7.00, 5.76, 5.6, 1.1,
        [("A strike fires a sferic; it bounces between the ground and the lower ionosphere "
          "all the way to each receiver. A hypersonic wake perturbs every path that crosses "
          "it — many known paths, inverted together, become an image.", 11, TEXT, False)])
    return s


# ---------------------------------------------------------------- slide 36
def s36_fusion():
    s = new_slide(
        KICK,
        "Why fuse all four: the architectural thesis",
        kcolor=CYAN,
        notes=(
            "The architectural thesis. Walk the table row by row — each single layer has a "
            "hole; the fused row is the only one with two checks. Then say this sentence "
            "verbatim: 'Fusing a direct-scatter layer with a plasma-perturbation layer "
            "across complementary bands covers a threat space no single passive modality "
            "can — and that pairing is the thesis of the whole system.' Tag discipline "
            "matters here: the per-modality facts are [ESTABLISHED]; the specific "
            "fusion-as-architecture claim is [NOVEL] — the epistemic ledger near the end of "
            "the deck files it exactly the same way, so keep them consistent if you "
            "improvise. Close with the properties list: passive, cheap, covert, "
            "un-blackout-able, unjammable — every source is an illuminator of opportunity."
        ),
    )
    # ---- coverage table
    rows = [
        [("layer", YELLOW, True), ("vs stealth aircraft", YELLOW, True),
         ("vs hypersonic (plasma)", YELLOW, True)],
        [("Microwave direct scatter — Starlink", TEXT, False),
         ("✓ forward-scatter silhouette (Babinet)", GREEN, False),
         ("✗ plasma mirrors Ku · Doppler filtered out", RED, False)],
        [("HF direct scatter — broadcast / OTH / VLF", TEXT, False),
         ("✓ resonance region · 1000+ km reach", GREEN, False),
         ("low-resolution alone", ORANGE, False)],
        [("Plasma perturbation — GNSS-TEC + lightning", TEXT, False),
         ("✗ a subsonic airframe leaves no plasma", RED, False),
         ("✓ wake = moving electron-density anomaly", GREEN, False)],
        [("FUSED — direct scatter + perturbation, complementary bands", GREEN, True),
         ("✓ covered", GREEN, True),
         ("✓ covered", GREEN, True)],
    ]
    table(s, 0.55, 1.78, 12.25, rows, [5.05, 3.60, 3.60], sizes=(12, 11.5), row_h=0.60)

    # ---- tag discipline strip
    etag(s, 0.55, 5.02, "[ESTABLISHED]")
    txt(s, 2.20, 5.05, 4.6, 0.3, [("each per-modality fact above", 11, DIM, False)])
    etag(s, 6.80, 5.02, "[NOVEL]")
    txt(s, 8.45, 5.05, 4.3, 0.3, [("the fusion-as-architecture claim below", 11, DIM, False)])

    # ---- the thesis banner
    panel(s, 0.55, 5.52, 12.25, 1.40, fill=PANEL, line_color=GREEN)
    txt(s, 0.85, 5.68, 11.7, 0.75,
        [("Fusing a direct-scatter layer with a plasma-perturbation layer across "
          "complementary bands covers a threat space no single passive modality can.",
          15, TEXT, True)])
    txt(s, 0.85, 6.44, 11.7, 0.4,
        [("Every source is an illuminator of opportunity: ", 12, DIM, False),
         ("passive · cheap · covert · un-blackout-able · unjammable", 12, CYAN, True)])
    return s


# ---------------------------------------------------------------- build
def build():
    s29_divider()
    s30_threats()
    s31_inversion()
    s32_criterion()
    s33_principles()
    s34_direct_modalities()
    s35_perturbation_modalities()
    s36_fusion()
