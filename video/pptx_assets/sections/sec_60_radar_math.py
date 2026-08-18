"""sec_60_radar_math — Program Two: the math, the walls, the plan (slides 37-46).

Blueprint: BLUEPRINT.md, MODULE `sec_60_radar_math`. Every number on these slides
traces to LIGHTNING-RADAR-BRIEF.md (sections cited inline in comments) via the
FACTS.md §7 index. Epistemic tags are mandatory on every slide (BRIEF §0 law).
"""
from deckkit import *

ASSETS = r"C:/Users/Davi/loom/video/pptx_assets"
KICK = "Program Two · Lightning Radar"

# ---------------------------------------------------------------- local helpers

def _tags(s, pairs, y=0.34):
    """Right-aligned row of epistemic tag chips at the top of a slide."""
    x = 12.80 - len(pairs) * 1.68
    for i, (lab, col) in enumerate(pairs):
        tag(s, x + i * 1.68, y, lab, col)

def _norm(items):
    """deckkit.bullets treats a bare (text, size, color, bold) tuple as a run-LIST;
    wrap single-run tuples so every item is a proper list of runs."""
    return [[it] if isinstance(it, tuple) else it for it in items]

def _para(s, x, y, w, items, size=12.5, gap=7, marker="—  ", mcolor=CYAN):
    return bullets(s, x, y, w, _norm(items), size=size, gap=gap, marker=marker,
                   mcolor=mcolor)

def _card(s, x, y, w, h, head, hcolor, items, size=11, border=None, fill=PANEL,
          marker="", head_size=12, head_w=None):
    panel(s, x, y, w, h, fill=fill, line_color=border)
    txt(s, x + 0.18, y + 0.12, (head_w or (w - 0.36)), 0.32, [(head, head_size, hcolor, True)])
    bullets(s, x + 0.18, y + 0.52, w - 0.36, _norm(items), size=size, gap=4,
            marker=marker, mcolor=hcolor)

def _ellipse(s, x, y, w, h, color, width=1.75, rot=0):
    sh = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.background()
    sh.line.color.rgb = color
    sh.line.width = Pt(width)
    sh.shadow.inherit = False
    if rot:
        sh.rotation = rot
    return sh

# ------------------------------------------------------------------- slide 37

def _s37():
    # BRIEF §9.1 — bistatic geometry, Doppler, forward scatter (all ESTABLISHED)
    s = new_slide(kicker=KICK, kcolor=CYAN,
                  title="The math I: ellipsoids, Doppler, and the silhouette theorem",
                  notes=("Teach the ellipsoid with your hands — trace the surface in the air. "
                         "The from-zero part is over; this is the first real math slide, so slow "
                         "down. Say it plainly: one pulse gives you a SURFACE, not a point — that "
                         "single fact is why the whole system is a network. Flag the Doppler line "
                         "deliberately: 'remember the Mach-6 glitch — it comes back as the IP "
                         "argument in a few slides.' Everything here is [ESTABLISHED] textbook "
                         "physics — say so out loud. The tags are the discipline that keeps "
                         "ionospheric physicists and DoD evaluators with us: we never blur what "
                         "is proven with what is hoped."))
    _tags(s, [("[ESTABLISHED]", GREEN)])

    # left: the 3D ellipsoid render + caption + formulas
    pic(s, ASSETS + "/ellipsoid3d.png", 0.55, 1.70, h=3.20)
    txt(s, 0.55, 5.00, 6.05, 0.55,
        [("One Tx–Rx pair locates a target on a surface, not at a point — "
          "intersecting many ellipsoids is what localizes.", 11, DIM, False)])
    mathbox(s, 0.55, 5.58, 6.15, [
        "R_t + R_r = c·τ  ⇒  prolate spheroid (foci Tx, Rx)",
        "f_B = −(1/λ)·v·(û_t + û_r)   — bistatic bisector",
        "σ_fwd ≈ 4π·A²/λ²   — silhouette area, not coating",
    ], size=12.5, color=CYAN)

    # right: the three teaching beats
    _para(s, 6.95, 1.75, 5.85, [
        [("A pulse measures a range SUM, not a range: ", 12.5, TEXT, False),
         ("R_t + R_r = c·τ", 12.5, CYAN, True),
         (" — every echo places the target somewhere on a prolate spheroid with "
          "foci at transmitter and receiver.", 12.5, TEXT, False)],
        [("A surface is not a location. ", 12.5, TEXT, True),
         ("Intersecting the ellipsoids from many Tx–Rx pairs is what pins a point "
          "— the geometry itself demands a multistatic network.", 12.5, TEXT, False)],
        [("Bistatic Doppler projects velocity onto the bisector of the bistatic angle. ",
          12.5, TEXT, False),
         ("A Mach-6 return lands far outside where a Mach-0.8 filter listens — it "
          "reads as a glitch.", 12.5, ORANGE, True)],
        [("Forward scatter (Babinet): ", 12.5, TEXT, True),
         ("near the Tx–Rx line the cross-section is set by the physical silhouette "
          "area — a shadow cannot be shaped or coated away.", 12.5, TEXT, False)],
    ], gap=9)

    # right-bottom: two iso-range surfaces intersecting (mini sketch)
    panel(s, 6.95, 5.08, 5.85, 1.86, fill=PANEL2)
    txt(s, 7.15, 5.18, 5.5, 0.3,
        [("two iso-range surfaces → intersect → a location", 10.5, DIM, False)])
    _ellipse(s, 7.35, 5.62, 3.30, 1.16, CYAN)
    _ellipse(s, 8.95, 5.66, 3.30, 1.08, BLUE, rot=16)
    dot(s, 7.75, 6.20, 0.09, CYAN)
    dot(s, 10.45, 6.20, 0.09, CYAN)
    dot(s, 9.86, 5.80, 0.13, GOLD)
    txt(s, 10.05, 5.60, 2.6, 0.3, [("target", 10.5, GOLD, True)])

# ------------------------------------------------------------------- slide 38

def _s38():
    # BRIEF §9.2 (link budget) + §9.3 (timing / integration gain) + §12 (CSAC)
    s = new_slide(kicker=KICK, kcolor=CYAN,
                  title="The math II: link budget, timing, and why an atomic clock",
                  notes=("Say this sentence verbatim: 'the chip-scale atomic clock line-item "
                         "exists because of this equation' — the hardware slide will call "
                         "back to it. Walk the link budget once, then land on the "
                         "1/(R_t²R_r²) falloff: opportunistic illuminators are weak, "
                         "so integration gain is load-bearing — and integration means phase "
                         "coherence, and coherence means clocks. Be firm on the discipline line: "
                         "synchronization is demonstrated BEFORE any target claim. That ordering "
                         "is a promise to the research checker in the room, and it is one of the "
                         "kill conditions coming on slide 43."))
    _tags(s, [("[ESTABLISHED]", GREEN)])

    mathbox(s, 0.55, 1.75, 6.95, [
        "P_r = P_t·G_t·G_r·λ²·σ_B / ((4π)³·R_t²·R_r²·L_sys)",
        "1/(R_t²·R_r²) falloff  ⇒  sensitivity driver",
        "coherent SNR gain ≈ N  ·  processing gain ≈ B·T",
    ], size=12.5, color=CYAN)
    mathbox(s, 0.55, 3.38, 6.95, [
        "δR = c·δt        1 ns of clock ≈ 0.30 m of range",
    ], size=12.5, color=CYAN)

    _para(s, 0.55, 4.42, 6.95, [
        ("With weak, uncontrolled opportunistic illuminators the link budget closes only "
         "through coherent integration across pulses and nodes — the gain is "
         "load-bearing, not a bonus.", 12.5, TEXT, False),
        ("Coherent combination requires phase coherence over the whole integration window "
         "— the radar problem becomes a clock problem.", 12.5, TEXT, False),
        [("Discipline: clean synchronization is demonstrated BEFORE any target claim.",
          12.5, ORANGE, True)],
    ], gap=8)

    # right: 1 ns -> 30 cm bar + clock discipline
    panel(s, 7.85, 1.75, 4.93, 2.55, fill=PANEL)
    txt(s, 8.05, 1.88, 4.5, 0.3, [("WHY AN ATOMIC CLOCK", 12, CYAN, True)])
    box(s, 8.05, 2.42, 1.95, 0.62, RED, "clock error\n1 ns", 11, DARKTXT, True)
    line(s, 10.10, 2.73, 10.62, 2.73, TEXT, 2.2, arrow=True)
    box(s, 10.66, 2.42, 1.95, 0.62, ORANGE, "range error\n0.30 m", 11, DARKTXT, True)
    txt(s, 8.05, 3.28, 4.6, 0.95,
        [("δR = c·δt is linear: every nanosecond of desynchronization smears "
          "30 cm of geometry — across nodes hundreds of km apart.", 10.5, DIM, False)])

    panel(s, 7.85, 4.55, 4.93, 2.30, fill=PANEL)
    txt(s, 8.05, 4.68, 4.5, 0.3, [("THE CLOCK DISCIPLINE", 12, CYAN, True)])
    _para(s, 8.05, 5.08, 4.55, [
        [("Master node: chip-scale atomic clock ", 11, TEXT, False),
         ("(CSAC SA65)", 11, CYAN, True),
         (" — the line-item this equation buys.", 11, TEXT, False)],
        ("Every other node: GPS-disciplined oscillators.", 11, TEXT, False),
        ("The hardware slide (45) prices exactly this architecture.", 11, DIM, False),
    ], size=11, gap=5)

# ------------------------------------------------------------------- slide 39

def _s39():
    # BRIEF §9.4 (TEC) + §9.5 (tomography) — machinery ESTABLISHED, source NOVEL
    s = new_slide(kicker=KICK, kcolor=CYAN,
                  title="The math III: TEC and tomography — from delays to an image",
                  notes=("Keep this one moving — the wall comes next and needs the room. "
                         "Point at the mesh figure while teaching: every strike is a source of "
                         "known position and known time, many strikes times many receivers is an "
                         "ever-refreshing mesh of crossing paths, and you invert the mesh. One "
                         "sentence of tag discipline, said crisply: the MACHINERY — "
                         "dispersive TEC, line integrals, regularized inversion — is "
                         "established; the SOURCE, geolocated sferics as a distributed "
                         "tomographic illuminator, is the [NOVEL] claim, and it stays tagged "
                         "that way until the Phase-0 kill-search clears it."))
    _tags(s, [("[ESTABLISHED]", GREEN), ("[NOVEL]", YELLOW)])

    mathbox(s, 0.55, 1.72, 6.60, [
        "Δρ = (K/f²)·TEC        K ≈ 40.3 m³/s²",
        "dual-frequency ⇒ TEC isolated (dispersive 1/f²)",
        "1 TECU = 10¹⁶ el/m² ≈ 0.16 m at GPS L1 (1.575 GHz)",
    ], size=12.5, color=CYAN)
    mathbox(s, 0.55, 3.32, 6.60, [
        "m_p = ∫ κ(r)·δn_e(r)·dl   (weighted line integral)",
        "m = A·x + noise           (A: Radon-like geometry)",
        "x̂ = argmin ‖A·x−m‖²_Σ + λ·R(x)",
    ], size=12.5, color=CYAN)

    _para(s, 0.55, 4.98, 6.60, [
        ("Ill-posed (limited angles, uneven ray coverage) ⇒ regularize: Tikhonov · "
         "total-variation · sparsity — a compact wake is exactly the sparse case.",
         12, TEXT, False),
        [("The machinery is ", 12, TEXT, False),
         ("[ESTABLISHED]", 12, GREEN, True),
         (". The contribution is the SOURCE — geolocated sferics as a distributed "
          "illuminator ", 12, TEXT, False),
         ("[NOVEL]", 12, YELLOW, True),
         (" — and the quantified envelope (slide 42).", 12, TEXT, False)],
    ], gap=7, size=12)

    # right: the crossing-mesh figure (generated in parallel; pic fails soft)
    pic(s, ASSETS + "/tomo_mesh.png", 7.35, 1.72, h=3.30)
    panel(s, 7.35, 5.18, 5.42, 1.68, fill=PANEL2)
    txt(s, 7.55, 5.32, 5.05, 1.45,
        [("Read it like this: every strike is geolocated by existing networks "
          "(WWLLN / GLD360) ⇒ known source, known time. Many strikes × many "
          "receivers = an ever-refreshing mesh of crossing paths over the lower "
          "ionosphere — invert m = Ax; a wake appears as a moving anomaly.",
          11, DIM, False)])

# ------------------------------------------------------------------- slide 40

def _s40():
    # BRIEF §9.6 — the Fresnel wall + temporal cadence (all worked numbers verbatim)
    s = new_slide(kicker=KICK, kcolor=CYAN,
                  title="The honest wall: physics caps this at ~100–300 km blobs",
                  notes=("TONE: deliver the ceiling proudly, not apologetically — 'I am "
                         "telling you the physics limit before you ask, because the audiences "
                         "that matter always ask.' Read the worked number slowly: sferic energy "
                         "peaks near 10 kHz, so the wavelength is 30 km; on a 1500 km path the "
                         "first Fresnel zone is about 106 km. Then the cadence: the illuminator "
                         "IS the weather, refresh is minute-scale, and Mach 6 crosses one full "
                         "resolution cell per refresh — glimpses, never a shape, never a "
                         "track. Plant the callback deliberately: 'a line integral has no depth "
                         "— hold that wall in mind; the extension exists to dissolve it.'"))
    _tags(s, [("[ESTABLISHED]", GREEN)])

    # left: the to-scale blob figure (generated in parallel; pic fails soft)
    pic(s, ASSETS + "/fresnel_blob.png", 0.55, 1.70, h=3.15)
    mathbox(s, 0.55, 5.02, 5.95, [
        "r_F = √(λ·d₁·d₂/(d₁+d₂))",
        "λ(10 kHz) = 30 km · D ≈ 1500 km ⇒ r_F ≈ 106 km",
        "⇒ ~100–300 km pixels — fat paintbrushes",
    ], size=12.5, color=CYAN)

    _para(s, 6.75, 1.75, 6.05, [
        [("A hard physical ceiling: ", 12.5, TEXT, True),
         ("nothing smaller than the first Fresnel zone can be resolved — independent "
          "of processing cleverness.", 12.5, TEXT, False)],
        ("The illuminator IS the weather: refresh is minute-scale and storm-dependent.",
         12.5, TEXT, False),
        [("Mach 6 ≈ 2 km/s ≈ 120 km per minute — one full resolution cell "
          "per refresh. ", 12.5, TEXT, False),
         ("Glimpses: never a shape, never a track.", 12.5, ORANGE, True)],
        ("What a glimpse honestly says: “these paths through this region went "
         "anomalous during this one-minute window” — a handful of times as the "
         "target crosses the footprint.", 12.5, TEXT, False),
        [("And a line integral has no depth — you cannot localize along a ray. ",
          12.5, TEXT, False),
         ("Remember this wall: the extension exists to dissolve it.", 12.5, PURPLE, True)],
    ], gap=8)

    box(s, 6.75, 6.28, 6.05, 0.48, PANEL2,
        "Glimpse-grade detection — exactly rung 1 of the ladder, next slide.",
        11.5, DIM, True, line_color=GRIDLN)

# ------------------------------------------------------------------- slide 41

def _s41():
    # BRIEF §8 — the detection-vs-tracking capability ladder
    s = new_slide(kicker=KICK, kcolor=CYAN,
                  title="Detection vs tracking: the ladder we refuse to blur",
                  notes=("The single most protective slide in the deck for the research checker. "
                         "Read the two definitions, then name the large step between them, level "
                         "voice. The posture line is verbatim: claim rung 1, earn rung 2, never "
                         "claim rung 3. If anyone in the room knows radar, THIS slide decides "
                         "whether they trust the rest — overclaiming tracking is the "
                         "fastest way to lose the exact audience that knows the difference: "
                         "ionospheric physicists and DoD technical evaluators. Twenty extra "
                         "seconds here are cheap."))
    _tags(s, [("[ESTABLISHED]", GREEN)])

    # definitions row
    _card(s, 0.55, 1.68, 5.35, 1.05, "DETECTION", GREEN,
          [("“something fast crossed this volume in this interval”",
            11.5, TEXT, False)], size=11.5)
    txt(s, 5.98, 1.86, 1.40, 0.7,
        [("a LARGE difficulty step", 10.5, ORANGE, True)], align=PP_ALIGN.CENTER)
    line(s, 6.02, 2.42, 7.36, 2.42, ORANGE, 2.0, arrow=True)
    _card(s, 7.42, 1.68, 5.35, 1.05, "TRACKING", RED,
          [("continuous position with bounded error — good enough to cue an "
            "interceptor", 11.5, TEXT, False)], size=11.5)

    txt(s, 0.55, 2.92, 12.25, 0.55,
        [("Sferics are intermittent ⇒ lightning alone yields glimpses; continuous "
          "illuminators (HF broadcasters, OTH-B, Navy VLF) are what convert glimpses "
          "toward tracks — why they are in the mix.", 11.5, DIM, False)])

    # the three-rung staircase
    _card(s, 0.70, 4.85, 3.95, 1.50, "RUNG 1 — PLAUSIBLE NOW", GREEN,
          [("Post-event detection of a hypersonic plasma signature in HF data. Itself "
            "publishable — and a credible SBIR pitch.", 10.5, TEXT, False)],
          border=GREEN, size=10.5)
    _card(s, 4.85, 4.15, 3.95, 1.50, "RUNG 2 — HARD BUT REACHABLE", ORANGE,
          [("Real-time detection with a rough trajectory. Phase-II tier: dedicated "
            "illuminators + array scaling.", 10.5, TEXT, False)],
          border=ORANGE, size=10.5)
    _card(s, 9.00, 3.45, 3.95, 1.50, "RUNG 3 — NOBODY HAS IT", RED,
          [("Track-quality data supporting an intercept solution. We do not claim "
            "this.", 10.5, TEXT, False)],
          border=RED, size=10.5)
    # staircase connectors
    line(s, 2.68, 4.85, 2.68, 4.55, DIM, 1.5)
    line(s, 2.68, 4.55, 4.85, 4.55, DIM, 1.5, arrow=True)
    line(s, 6.83, 4.15, 6.83, 3.85, DIM, 1.5)
    line(s, 6.83, 3.85, 9.00, 3.85, DIM, 1.5, arrow=True)

    box(s, 0.70, 6.50, 12.25, 0.42, PANEL2,
        "POSTURE: CLAIM RUNG 1 · EARN RUNG 2 · NEVER CLAIM RUNG 3 — "
        "overclaiming tracking loses exactly the audience that knows the difference",
        11.5, GREEN, True, line_color=GREEN)

# ------------------------------------------------------------------- slide 42

def _s42():
    # BRIEF §9.7 — Cramér-Rao envelope + the OPEN/KILL coupling number + altitude subtlety
    s = new_slide(kicker=KICK, kcolor=CYAN,
                  title="The quantitative heart: the detectability envelope",
                  notes=("Slow down at the kill panel: 'a physicist in the room will probe "
                         "exactly this altitude point — so it is on my slide before they "
                         "ask.' Walk the diagram bottom-up: vehicles fly at 20–40 km; the "
                         "sferic waveguide senses the D-region lower boundary at 60–90 km; "
                         "so the relevant mechanism is a perturbation of subionospheric VLF "
                         "paths — early/fast-event-like — not overhead tomography. "
                         "Then the honest sentence: nobody has the coupling number; producing "
                         "it is what the testbed exists to do. And say 'publishable on its own' "
                         "plainly about the Cramér-Rao envelope — that is the Phase-1 "
                         "deliverable."))
    _tags(s, [("[ESTABLISHED]", GREEN), ("[OPEN/KILL]", RED)])

    mathbox(s, 0.55, 1.72, 6.45, [
        "F = (1/σ_n²)·AᵀA      Cov(x̂) ⪰ F⁻¹",
        "diag(F⁻¹) = min resolvable δn_e per voxel",
        "envelope = f(ray geometry A, noise σ_n)",
    ], size=12.5, color=CYAN)

    _para(s, 0.55, 3.32, 6.45, [
        ("The deliverable: minimum detectable electron-density change vs receiver count "
         "and geometry, benchmarked against the ionosphere's natural variability.",
         12, TEXT, False),
        [("Publishable on its own", 12, GREEN, True),
         (" — the quantitative heart of the feasibility study (Phase 1, slide 46).",
          12, TEXT, False)],
    ], gap=7, size=12)

    _card(s, 0.55, 4.78, 6.45, 2.05, "[OPEN/KILL] — THE ONE NUMBER NOBODY HAS", RED,
          [("Does a hypersonic wake at 20–40 km altitude couple into the "
            "Earth–ionosphere waveguide strongly enough to beat natural churn? "
            "Unmeasured — by anyone.", 11.5, TEXT, False),
           ("Producing that sensitivity number is what the whole testbed exists to do.",
            11.5, ORANGE, True)],
          border=RED, fill=PANEL2, size=11.5)

    # right: altitude diagram — the wake sits BELOW the sensed layer
    panel(s, 7.30, 1.72, 5.48, 5.11, fill=PANEL)
    txt(s, 7.50, 1.84, 5.1, 0.3,
        [("THE ALTITUDE SUBTLETY (a physicist will probe this)", 11.5, CYAN, True)])
    # vertical axis: 0 km at y=6.35, scale 0.04 in per km
    line(s, 7.95, 2.35, 7.95, 6.35, GRIDLN, 1.5)
    line(s, 7.95, 6.35, 12.55, 6.35, GRIDLN, 1.5)
    for km in (90, 60, 40, 20, 0):
        yy = 6.35 - km * 0.04
        line(s, 7.88, yy, 8.02, yy, DIM, 1.2)
        txt(s, 7.30, yy - 0.11, 0.52, 0.25, [(str(km), 9, DIM, False)],
            align=PP_ALIGN.RIGHT)
    txt(s, 7.30, 6.42, 1.6, 0.25, [("km · ground", 9, DIM, False)])
    # D-region band (60–90 km) — what the waveguide senses
    b1 = panel(s, 8.15, 2.75, 4.35, 1.20, fill=PANEL2, line_color=CYAN)
    txt(s, 8.30, 2.95, 4.05, 0.85,
        [("D-region lower boundary ~60–90 km — the layer the sferic "
          "waveguide actually senses", 10.5, CYAN, True)])
    # vehicle band (20–40 km) — below it
    b2 = panel(s, 8.15, 4.75, 4.35, 0.80, fill=PANEL2, line_color=ORANGE)
    txt(s, 8.30, 4.87, 4.05, 0.6,
        [("hypersonic flight ~20–40 km — the wake lives HERE, below the "
          "sensed layer", 10.5, ORANGE, True)])
    line(s, 10.32, 4.75, 10.32, 3.95, RED, 2.0, dash=True, arrow=True)
    txt(s, 10.45, 4.18, 1.9, 0.3, [("coupling?", 10.5, RED, True)])
    txt(s, 8.15, 5.72, 4.45, 0.95,
        [("Consequence: the relevant mechanism is a perturbation of subionospheric VLF "
          "paths (early/fast-event-like) — not overhead tomography.",
          10.5, DIM, False)])

# ------------------------------------------------------------------- slide 43

def _s43():
    # BRIEF §14 — risks and kill conditions, stated bluntly
    s = new_slide(kicker=KICK, kcolor=CYAN,
                  title="Risks and kill conditions — stated bluntly",
                  notes=("Read the four cards levelly — no softening, no speeding up. Then "
                         "the line that turns bluntness into strength: 'a proposal that names "
                         "its own kill switches is a proposal you can fund.' The "
                         "self-assessment strip at the bottom is deliberate honesty — "
                         "deliver it flat and let it sit for a beat. Do not decorate; the "
                         "bluntness IS the design. Both personas are watching: the checker "
                         "hears named kill conditions, the field head hears that the fallback "
                         "and the scope are already engineered."))
    _tags(s, [("[OPEN/KILL]", RED)])

    def kill_card(x, y, head, items):
        _card(s, x, y, 5.98, 1.98, head, RED, items, size=11, border=RED,
              fill=PANEL, head_w=4.0)
        tag(s, x + 5.98 - 1.72, y + 0.12, "[OPEN/KILL]", RED)

    kill_card(0.55, 1.70, "SCIENTIFIC KILL",
              [("If tomography cannot resolve a hypersonic-scale perturbation against "
                "natural ionospheric variability, the headline novelty collapses to a "
                "well-integrated fusion of known techniques — still real, not news.",
                11, TEXT, False),
               [("Safe fallback: GNSS-TEC", 11, GREEN, True),
                (" — its physics is proven on rockets and reentries.", 11, TEXT, False)]])
    kill_card(6.80, 1.70, "ENGINEERING KILL — SYNCHRONIZATION",
              [("Continental time/phase coherence on commodity front-ends is genuinely "
                "hard — the concept can quietly fail here even if the physics is "
                "right.", 11, TEXT, False),
               [("Clean sync must be demonstrated FIRST.", 11, ORANGE, True)]])
    kill_card(0.55, 3.85, "ENGINEERING KILL — SNR",
              [("Opportunistic illuminators are weak and uncontrolled; the plasma "
                "signature may not clear the noise floor with the integration a "
                "four-node testbed can deliver.", 11, TEXT, False)])
    kill_card(6.80, 3.85, "PROGRAMMATIC RISK — SCOPE",
              [("Five modalities invite sprawl. The highest-leverage move: execute ONE "
                "end-to-end detection convincingly — not five gestures at the full "
                "stack.", 11, TEXT, False)])

    panel(s, 0.55, 6.08, 12.23, 0.72, fill=PANEL2, line_color=ORANGE)
    txt(s, 0.80, 6.22, 11.8, 0.5,
        [("Honest self-assessment: of my portfolio, this project has the widest gap "
          "between the elegance of the concept and the difficulty of the first real "
          "measurement.", 12, TEXT, False)])

# ------------------------------------------------------------------- slide 44

def _s44():
    # BRIEF §11 — the processing stack: commodity above the line, IP below it
    s = new_slide(kicker=KICK, kcolor=CYAN,
                  title="Where the IP actually lives: the recognition chain",
                  notes=("Field-head persona slide: the moat is the recognition, not the "
                         "hardware. Walk the chain left to right, one breath per stage; slow "
                         "only on stage 2 — 'a hypersonic is invisible to an "
                         "aircraft-tuned processor not because the energy is absent but "
                         "because the filter throws it away' — and connect it back to the "
                         "Doppler math on slide 37. Close with the division: everything "
                         "upstream of the processing is procurement; the chain is the "
                         "defensible, potentially sole-source claim. Cheap to build, hard to "
                         "copy — that sentence carries the pitch."))
    _tags(s, [("[ESTABLISHED]", GREEN)])

    # commodity strip
    panel(s, 0.55, 1.65, 12.25, 0.68, fill=PANEL2)
    txt(s, 0.80, 1.82, 11.8, 0.4,
        [("COMMODITY — ", 12, DIM, True),
         ("antennas · SDRs · front-ends: ", 12, TEXT, False),
         ("everything upstream of the processing is procurement.", 12, DIM, False)])
    line(s, 0.55, 2.62, 12.80, 2.62, CYAN, 1.75, dash=True)
    txt(s, 0.55, 2.70, 12.2, 0.3,
        [("the IP line — everything below is the defensible, potentially "
          "sole-source contribution", 11, CYAN, True)])

    stages = [
        ("1", "Plasma-signature library",
         "built from simulation + reentry data — no clean labeled corpus exists"),
        ("2", "Doppler tuned for Mach 3–20",
         "aircraft-tuned clutter filters DISCARD hypersonic returns as glitches"),
        ("3", "Multi-illuminator coherent integration",
         "combine several transmitters — gain ≈ N"),
        ("4", "Track-before-detect",
         "fuse sub-threshold hits across the whole array before any node declares"),
        ("5", "ML classifier",
         "plasma vs aircraft vs meteor signatures"),
    ]
    w, gap0, y0, h = 2.30, 0.185, 3.18, 2.10
    for i, (num, head, sub) in enumerate(stages):
        x = 0.55 + i * (w + gap0)
        panel(s, x, y0, w, h, fill=PANEL, line_color=GRIDLN)
        txt(s, x + 0.14, y0 + 0.10, 0.5, 0.35, [(num, 16, GOLD, True)])
        txt(s, x + 0.14, y0 + 0.48, w - 0.28, 0.75, [(head, 11.5, CYAN, True)])
        txt(s, x + 0.14, y0 + 1.18, w - 0.28, 0.85, [(sub, 9.5, DIM, False)])
        if i < 4:
            line(s, x + w + 0.01, y0 + h / 2, x + w + gap0 - 0.01, y0 + h / 2,
                 TEXT, 1.75, arrow=True)

    panel(s, 0.55, 5.62, 12.25, 0.80, fill=PANEL2, line_color=CYAN)
    txt(s, 0.80, 5.78, 11.8, 0.55,
        [("The moat is the recognition, not the hardware: ", 12.5, TEXT, True),
         ("a chain that recognizes a fast plasma object in messy, multi-source, "
          "low-SNR data — cheap to build, hard to copy.", 12.5, CYAN, True)])
    txt(s, 0.55, 6.55, 12.2, 0.3,
        [("Callback: the Mach-6 Doppler from slide 37 is precisely what stage 2 "
          "refuses to throw away.", 10.5, DIM, False)])

# ------------------------------------------------------------------- slide 45

def _s45():
    # BRIEF §12 (hardware + software) + §13 (funding path)
    s = new_slide(kicker=KICK, kcolor=CYAN,
                  title="Hardware realism and the funding path",
                  notes=("The dollar figures carry the 'cheap to build' half of the pitch "
                         "— say them cleanly: a few hundred dollars for a VLF paper node, "
                         "$6,500 for a lean node, $29,000 for a four-node fleet, and "
                         "$150,000–300,000 for the real counter-hypersonic array — "
                         "which is explicitly Phase-II, because the 500–2000 km baseline "
                         "is physics, not a tuning parameter. NEVER say the SBIR odds bare: it "
                         "is 25–35% WITH a working prototype in hand — contingent on "
                         "the prototype, not the idea. Palantir: one forward-looking sentence, "
                         "zero grievance, move on — and only if asked why it lapsed: the "
                         "fellowship fell to institutional age requirements, not a merit "
                         "judgment; say it once, factually, and return to the plan."))
    _tags(s, [("[ESTABLISHED]", GREEN)])

    ladder = [
        ("$100–300", GREEN, "VLF-only node — loop/whip + preamp, GPS-PPS; "
         "sferics live at audio rates", "THE PAPER PATH — nearly free"),
        ("≈ $6,500", CYAN, "lean node — 2× RTL-SDR V4 + SpyVerter; CSAC "
         "SA65 on master, GPSDOs elsewhere", "PHASE-I"),
        ("≈ $29,000", CYAN, "four-node lean fleet — the feasibility "
         "demonstrator", "PHASE-I"),
        ("$150K–300K", ORANGE, "8–16 nodes · 500–2000 km baselines "
         "— the counter-hypersonic array", "PHASE-II — baseline is physics, "
         "not a tuning parameter"),
    ]
    w, gap0, y0, h = 2.90, 0.18, 1.75, 1.95
    for i, (price, col, desc, phase) in enumerate(ladder):
        x = 0.55 + i * (w + gap0)
        panel(s, x, y0, w, h, fill=PANEL, line_color=GRIDLN)
        txt(s, x + 0.15, y0 + 0.10, w - 0.30, 0.40, [(price, 18, col, True)])
        txt(s, x + 0.15, y0 + 0.55, w - 0.30, 0.85, [(desc, 9.5, TEXT, False)])
        txt(s, x + 0.15, y0 + 1.48, w - 0.30, 0.42, [(phase, 9, DIM, True)])
        if i < 3:
            line(s, x + w + 0.005, y0 + h / 2, x + w + gap0 - 0.005, y0 + h / 2,
                 TEXT, 1.75, arrow=True)

    _card(s, 0.55, 4.02, 7.55, 2.72, "THE FUNDING PATH", GREEN, [
        [("Vehicle: DoD SBIR Phase I. ", 11.5, TEXT, True),
         ("Honest odds: 25–35% — WITH a working prototype in hand; contingent "
          "on the prototype, not the idea.", 11.5, TEXT, False)],
        ("Phase I funds feasibility; the 8–16-node array is explicitly Phase-II "
         "scope — the cost bifurcation is deliberate, not hopeful.", 11.5, TEXT, False),
        ("Palantir thread: a won relationship to reopen after graduation.",
         11.5, DIM, False),
    ], size=11.5, marker="—  ")

    _card(s, 8.30, 4.02, 4.48, 2.72, "SOFTWARE — ALL OPEN-SOURCE", CYAN, [
        ("GNU Radio · KrakenSDR heimdall + krakensdr_pr · pyAPRiL · "
         "GNSS-SDR · VARION / GRITI", 11, TEXT, False),
        [("The CSAC line-item exists because of slide 38's equation: ", 11, DIM, False),
         ("1 ns ≈ 30 cm.", 11, CYAN, True)],
    ], size=11, marker="—  ")

# ------------------------------------------------------------------- slide 46

def _s46():
    # BRIEF §15 — phases 0–3, public data, the co-author move, the AGU clock
    s = new_slide(kicker=KICK, kcolor=CYAN,
                  title="The publication plan: phases, public data, a co-author, a deadline",
                  notes=("Land the bridge, verbatim: 'deciding the AGU abstract is precisely "
                         "the first conversation I should be having WITH a mentor — that "
                         "is the Cody ask, three slides from now.' Walk the phases in order "
                         "and stress that Phase 0 comes FIRST — the kill-search that can "
                         "kill our own paper; finding the gap is half the contribution — "
                         "and that Phases 0–2 run entirely on public data: no hardware "
                         "required to start. The co-author move: approach ONE named "
                         "ionospheric physicist with the FINISHED Phase-1 artifact, never a "
                         "concept. The deadline: Aug 5 is weeks away — let that urgency "
                         "be felt, calmly."))
    _tags(s, [("[ESTABLISHED]", GREEN)])

    phases = [
        ("PHASE 0 — KILL-SEARCH", RED,
         [("1–2 weeks, done FIRST: state the novelty precisely vs single-path VLF "
           "sounding — Stanford VLF lineage; Cummer & Inan, late-1990s Radio "
           "Science.", 10, TEXT, False),
          [("If it can't be separated, the paper dies here — finding the gap is "
            "half the contribution.", 10, ORANGE, True)]]),
        ("PHASE 1 — MODEL + ENVELOPE", YELLOW,
         [("Sferic forward model + synthetic wake; sparse Bayesian tomography with "
           "physics-informed priors.", 10, TEXT, False),
          [("Produces the detectability envelope (slide 42) — publishable on its "
            "own.", 10, GREEN, True)]]),
        ("PHASE 2 — REAL-EVENT VALIDATION", GREEN,
         [("Reconstruct a KNOWN event: solar-flare SIDs with GOES X-ray ground truth "
           "— 2026 ≈ solar maximum, events are frequent.", 10, TEXT, False),
          [("The credibility jump: validated against an independent measurement.",
            10, TEXT, True)]]),
        ("PHASE 3 — FUTURE WORK, NAMED", PURPLE,
         [("Hypersonic detection is NAMED as the horizon requiring the array — "
           "not claimed.", 10, TEXT, False),
          [("Naming reads confident; claiming reads crank.", 10, ORANGE, True)]]),
    ]
    w, gap0, y0, h = 2.90, 0.18, 1.70, 2.55
    for i, (head, col, items) in enumerate(phases):
        x = 0.55 + i * (w + gap0)
        _card(s, x, y0, w, h, head, col, items, size=10, border=GRIDLN, head_size=11)
        if i < 3:
            line(s, x + w + 0.005, y0 + h / 2, x + w + gap0 - 0.005, y0 + h / 2,
                 TEXT, 1.75, arrow=True)

    panel(s, 0.55, 4.45, 12.23, 0.60, fill=PANEL2, line_color=GREEN)
    txt(s, 0.80, 4.60, 11.8, 0.4,
        [("PHASES 0–2 NEED NO HARDWARE — ", 11.5, GREEN, True),
         ("public data: WWLLN / GLD360 strike catalogs · Blitzortung · "
          "Stanford AWESOME lineage · IGS GNSS-TEC · GOES flare logs.",
          11.5, TEXT, False)])

    _card(s, 0.55, 5.28, 7.55, 1.52, "THE CO-AUTHOR FORCE-MULTIPLIER", CYAN, [
        ("Approach ONE named ionospheric physicist with the FINISHED Phase-1 study: "
         "Morris Cohen (Georgia Tech) · WWLLN group (U. Washington) · "
         "Steve Cummer (Duke) · MIT Haystack.", 10.5, TEXT, False),
        [("One real co-author sharpens the science — and IS the credibility.",
          10.5, CYAN, True)],
    ], size=10.5, head_size=11.5)

    _card(s, 8.30, 5.28, 4.48, 1.52, "THE CLOCK", GOLD, [
        [("AGU Fall Meeting, 7–11 Dec 2026 — abstract deadline ≈ ",
          10.5, TEXT, False),
         ("Aug 5", 10.5, RED, True),
         (" — weeks away.", 10.5, TEXT, False)],
        ("Fallback: Radio Science / JGR Space Physics + open preprint.",
         10.5, DIM, False),
    ], size=10.5, head_size=11.5, border=GOLD)

# ---------------------------------------------------------------------- build

def build():
    _s37()
    _s38()
    _s39()
    _s40()
    _s41()
    _s42()
    _s43()
    _s44()
    _s45()
    _s46()
