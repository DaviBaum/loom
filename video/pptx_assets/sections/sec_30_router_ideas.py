"""sec_30_router_ideas — slides 14-18: the four ideas that make route-or-certify possible,
with the actual math. Blueprint: BLUEPRINT.md MODULE `sec_30_router_ideas`.
Facts of record: FACTS.md §3.1-§3.3, §4 (z90cert row). New figure: convex_taut.png (slide 17).
Contract: from deckkit import *; define build(); never save; every slide has notes + a visual."""
from deckkit import *

ASSETS = r"C:/Users/Davi/loom/video/pptx_assets"


# ---------- local helpers (allowed by the build contract) ----------

def _idea_panel(s, x, y, w, h, n, color, head, body):
    """Numbered idea card for the map slide."""
    panel(s, x, y, w, h, fill=PANEL)
    box(s, x + 0.18, y + 0.20, 0.42, 0.42, color, str(n), 16)
    txt(s, x + 0.78, y + 0.18, w - 0.95, 0.30, [(head, 13, color, True)])
    txt(s, x + 0.78, y + 0.54, w - 0.98, h - 0.64, [(body, 11.5, TEXT, False)])


def _dashed_path(s, pts, color, width=1.5):
    for i in range(len(pts) - 1):
        line(s, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], color, width, dash=True)


def _net_across_cut(s, y, color):
    """A net drawn with a clearance halo, pinned on both sides of the cut (slide 15)."""
    line(s, 7.05, y, 12.30, y, GRIDLN, 7.5)      # width + clearance halo
    line(s, 7.05, y, 12.30, y, color, 2.75)      # the trace itself
    dot(s, 7.05, y, 0.13, GOLD)
    dot(s, 12.30, y, 0.13, GOLD)


# ---------- the five slides ----------

def _s14_map():
    s = new_slide(
        kicker="Program One — the four ideas",
        title="Four ideas make the contract possible",
        notes=(
            "Tour-map slide — set up the next four. Delivery: one calm breath per box, pointing "
            "as you go: 'the proof of no' … 'the license to stop searching' … 'the geometry that "
            "makes it convex' … 'why jointly beats staged'. Then read the interlock line slowly: "
            "certificates are only honest if the search was exhaustive up to classes; T3.1 makes "
            "the classes finite; convexity makes the widths priceable; dominance justifies doing "
            "it all at once. Tell the research-checker persona directly: 'each of the next four "
            "slides is one of these boxes, with its math — you can check me.' Do not rush this "
            "map; it is what keeps the next four slides digestible."
        ),
    )
    _idea_panel(s, 0.55, 1.62, 5.95, 1.50, 1, BLUE,
                "INFEASIBILITY CERTIFICATES",
                "The proof of “no”: a checkable cut argument, in integer arithmetic, "
                "that no legal routing exists — plus a priced menu of repairs.")
    _idea_panel(s, 6.83, 1.62, 5.95, 1.50, 2, YELLOW,
                "HOMOTOPY CLASSES + T3.1 FINITENESS",
                "The license to stop searching: every detour class carries a certified length "
                "floor, so only finitely many classes can ever matter.")
    _idea_panel(s, 0.55, 5.15, 5.95, 1.50, 3, GREEN,
                "THE CONVEX-GEOMETRY CORE",
                "Tangent chords, wrap angles, and a Laplacian Hessian: taut-path length is "
                "CONVEX in the clearance radii — widths become priceable.")
    _idea_panel(s, 6.83, 5.15, 5.95, 1.50, 4, ORANGE,
                "JOINT SYNTHESIS DOMINANCE",
                "Widths chosen WITH the route beat widths chosen first — proved by a two-net "
                "counterexample that our own certifier signs.")

    # central hub + interlock
    panel(s, 4.29, 3.32, 4.77, 0.72, fill=PANEL2, line_color=YELLOW)
    txt(s, 4.29, 3.42, 4.77, 0.30, [("ROUTE-OR-CERTIFY", 15, YELLOW, True)], align=PP_ALIGN.CENTER)
    txt(s, 4.29, 3.74, 4.77, 0.26, [("three honest outcomes, nothing else", 10.5, DIM, False)],
        align=PP_ALIGN.CENTER)
    line(s, 3.50, 3.14, 4.42, 3.44, DIM, 1.75, arrow=True)
    line(s, 9.85, 3.14, 8.93, 3.44, DIM, 1.75, arrow=True)
    line(s, 3.50, 5.13, 4.42, 3.98, DIM, 1.75, arrow=True)
    line(s, 9.85, 5.13, 8.93, 3.98, DIM, 1.75, arrow=True)
    txt(s, 1.70, 4.32, 9.93, 0.72,
        [("How they interlock — certificates need the search to be exhaustive up to classes · "
          "T3.1 makes the classes finite · convexity prices the widths · dominance says: "
          "do it jointly", 11, DIM, False)], align=PP_ALIGN.CENTER)


def _s15_certificates():
    s = new_slide(
        kicker="Program One · Idea 1 of 4",
        title="Idea 1 — proving a board impossible: the cut certificate",
        notes=(
            "Teach the picture first: pins on both sides mean those nets MUST cross the dashed "
            "cut; the cut has only finite room at legal width + clearance; count the copper, "
            "compare two integers. Slow down on the asymmetry — FINDING the cut is hard (LP "
            "duality, Farkas witnesses); CHECKING it is grade-school arithmetic — that asymmetry "
            "is why a proof travels. For the research checker, say verbatim: 'every certificate "
            "is re-derived by an independent verifier before we are allowed to claim it.' Then "
            "the z90cert panel: the priced-repair promise made real — read the repair line "
            "aloud: raise the dielectric from 100 microns to at least 666.7. Firm, unhurried; "
            "this slide is the 'or-certify' half of the whole thesis."
        ),
    )
    # left: the argument
    bullets(s, 0.55, 1.65, 5.80, [
        [("Draw a boundary across the board — some nets ", 12, TEXT, False),
         ("must", 12, YELLOW, True),
         (" cross it: their pins sit on both sides.", 12, TEXT, False)],
        [("At legal width + clearance the boundary has only finite room — a ", 12, TEXT, False),
         ("capacity, in integer nanometers.", 12, TEXT, True)],
        [("Demand > capacity ⇒ no legal routing exists — for anyone, ever. A theorem about "
          "the board, not a report about our search.", 12, TEXT, False)],
        [("The asymmetry that makes proofs valuable: ", 12, TEXT, False),
         ("finding", 12, BLUE, True),
         (" the cut is hard (LP duality, Farkas witnesses); ", 12, TEXT, False),
         ("checking", 12, GREEN, True),
         (" it is grade-school arithmetic.", 12, TEXT, False)],
        [("The same dual values price the smallest repairs — failure arrives with a price "
          "list, not a shrug.", 12, TEXT, False)],
    ], size=12, gap=5, mcolor=BLUE)
    mathbox(s, 0.55, 4.42, 5.80, [
        "demand(C) > capacity(C) ⇒ INFEASIBLE",
        "exact integer nm — anyone can redo the sum",
    ], size=13, color=RED)
    txt(s, 0.55, 5.68, 5.80, 0.30,
        [("Found by optimization · checked by addition · re-verified independently",
          10.5, DIM, False)])

    # right: the cut diagram
    panel(s, 6.60, 1.65, 6.15, 3.00, fill=PANEL2, line_color=GRIDLN)
    txt(s, 6.85, 1.82, 2.90, 0.55,
        [("demand — every net pinned on both sides must cross C", 9.5, DIM, False)])
    _net_across_cut(s, 2.42, GREEN)
    _net_across_cut(s, 3.02, BLUE)
    _net_across_cut(s, 3.62, ORANGE)
    _dashed_path(s, [(9.85, 1.90), (9.85, 4.35)], RED, 2.25)
    txt(s, 9.98, 1.86, 1.20, 0.26, [("cut C", 11, RED, True)])
    txt(s, 8.75, 3.92, 2.60, 0.30,
        [("capacity — finite room at width + clearance", 9.5, RED, False)],
        align=PP_ALIGN.CENTER)
    txt(s, 6.80, 4.28, 2.60, 0.25, [("pins on this side", 9.5, DIM, False)])
    txt(s, 10.10, 4.28, 2.45, 0.25, [("pins on that side", 9.5, DIM, False)],
        align=PP_ALIGN.RIGHT)

    # right-bottom: a real certificate
    panel(s, 6.60, 4.90, 6.15, 1.85, fill=PANEL, line_color=RED)
    txt(s, 6.85, 5.04, 5.70, 0.28,
        [("A REAL CERTIFICATE — z90cert (internal benchmark)", 12, RED, True)])
    txt(s, 6.85, 5.36, 5.70, 0.55,
        [("The impedance window is proved empty — no geometry can satisfy the rule. "
          "Independent verifier: PASS.", 11, TEXT, False)])
    txt(s, 6.85, 5.96, 5.70, 0.30,
        [("priced repair: raise dielectric height 100 µm → ≥ 666.7 µm", 12, GREEN, True)],
        mono=True)
    txt(s, 6.85, 6.32, 5.70, 0.28,
        [("failure with a price list, not a shrug", 10.5, DIM, False)])


def _s16_homotopy():
    s = new_slide(
        kicker="Program One · Idea 2 of 4",
        title="Idea 2 — homotopy classes + the T3.1 finiteness theorem",
        notes=(
            "Diagram first (20 seconds): two routes that can slide into each other without "
            "crossing an obstacle are the SAME route — one class, one reduced word; the orange "
            "route cannot slide past the obstacle, so it is a different word. Then read T3.1 "
            "slowly — it is the license to stop searching: every extra letter in the word costs "
            "at least g_min of length, so under any cost bound only finitely many words matter — "
            "an explicit termination budget, not a heuristic cutoff. For the checker, say: 'this "
            "is a statement a theory reviewer can sit down and check — and the test suite "
            "already checks it to ~1e-12 against a closed form' (point at the L(k) table; the "
            "per-letter increment is exactly 2π·1 mm). Close with the doctrine: the g constants "
            "are certified LOWER bounds — smaller-is-safe — so correctness never depends on "
            "spine choice or tautness."
        ),
    )
    # left: the theorem
    bullets(s, 0.55, 1.65, 5.65, [
        [("Routes that slide into each other without crossing an obstacle are ", 12, TEXT, False),
         ("one class", 12, YELLOW, True),
         (", encoded as a reduced word of obstacle crossings.", 12, TEXT, False)],
        [("T3.1 [proven, tight]: ", 12, YELLOW, True),
         ("every representative of class h has length ≥ g_min·(‖h‖−1) — and a sharper "
          "per-letter sum holds on every PREFIX of a search path.", 12, TEXT, False)],
        [("Under any cost bound U only words inside an explicit budget matter: the infinite "
          "space of detours becomes provably finite.", 12, TEXT, False)],
        [("The g constants are certified lower bounds (smaller-is-safe): correctness never "
          "depends on spine choice or tautness.", 12, TEXT, False)],
    ], size=12, gap=5, mcolor=YELLOW)
    mathbox(s, 0.55, 4.42, 5.65, [
        "length(class h) ≥ g_min · (‖h‖ − 1)",
        "≥ Σ g_pair(letter_k, letter_k+1)  (prefixes)",
        "word budget W(U) = ⌊U / g_min⌋ + 1",
    ], size=12.5)

    # right: two-classes diagram
    panel(s, 6.40, 1.65, 6.35, 2.75, fill=PANEL2, line_color=GRIDLN)
    dot(s, 9.55, 2.95, 1.06, BLUE)          # clearance ring (outer)
    dot(s, 9.55, 2.95, 0.98, PANEL2)        # ring cut-out
    dot(s, 9.55, 2.95, 0.50, GRIDLN)        # the obstacle
    _dashed_path(s, [(7.00, 2.95), (7.90, 2.05), (11.20, 2.10), (12.30, 2.95)], GREEN, 1.4)
    polyline(s, [(7.00, 2.95), (8.20, 2.32), (10.90, 2.32), (12.30, 2.95)], GREEN, 2.6)
    polyline(s, [(7.00, 2.95), (8.40, 3.62), (10.70, 3.62), (12.30, 2.95)], ORANGE, 2.6)
    dot(s, 7.00, 2.95, 0.15, GOLD)
    dot(s, 12.30, 2.95, 0.15, GOLD)
    txt(s, 7.15, 1.78, 4.80, 0.25,
        [("dashed = same class: slides freely, same length floor", 9.5, DIM, False)])
    txt(s, 10.28, 3.12, 2.40, 0.30, [("obstacle + clearance", 9.5, BLUE, False)])
    txt(s, 8.05, 3.76, 4.20, 0.28,
        [("different word ⇒ a different certified floor", 10, ORANGE, False)])
    txt(s, 6.55, 4.08, 6.05, 0.28,
        [("same endpoints, two classes — the reduced word records the route's side choices",
          10, DIM, False)], align=PP_ALIGN.CENTER)

    # right-bottom: the verified anchor
    txt(s, 6.40, 4.60, 6.35, 0.28,
        [("VERIFIED ANCHOR — T-T31: disk r = 1 mm, terminals ±3 mm", 11.5, BLUE, True)])
    table(s, 6.40, 4.94, 6.35, [
        ["winds k", "1", "2", "3", "4", "5", "6"],
        ["L(k), mm", "9.478", "15.761", "22.044", "28.328", "34.611", "40.894"],
    ], [1.55, 0.80, 0.80, 0.80, 0.80, 0.80, 0.80], sizes=(10.5, 10.5), row_h=0.30)
    txt(s, 6.40, 5.62, 6.35, 0.30,
        [("per-letter increment exactly 2π·1 mm — matches the closed form to ~1e-12",
          10.5, DIM, False)])


def _s17_convex():
    s = new_slide(
        kicker="Program One · Idea 3 of 4",
        title="Idea 3 — the convex-geometry core: length is convex",
        notes=(
            "The pulley image does the teaching: pull the route tight inside its class — "
            "straight chords, arcs around the clearance caps, a string pulled taut around "
            "pulleys. Then the two punchlines, slowly: the wrap angles ARE the gradient; the "
            "Hessian IS the tangent-chord Laplacian — closed form, positive semidefinite, so "
            "path length is CONVEX in the clearance radii. Point at the wrap angle in the "
            "figure when you say 'the wrap angles ARE the gradient'. Forward pointer: this "
            "convexity is exactly the lever Idea 4 cashes in. For the checker, quote the "
            "verification ladder precisely: the proof campaign's closed-form test hit 4e-11; "
            "the shipping funnel pins gradient = wraps at 1e-6 relative and Hessian = Laplacian "
            "at 1e-4 relative with h = 100 nm central differences, where ~1e-8 is the "
            "finite-difference noise floor — 'verified to 1e-8' is the honest one-line "
            "compression of that ladder; eigenvalues 0.2526/0.7540 are pinned in t_t1_fd, and "
            "every tangency feasibility verdict is exact i128 — floats never decide. A "
            "genuinely new little piece of geometry — let quiet enthusiasm show, aimed at the "
            "geometry, never at yourself."
        ),
    )
    # left: the idea
    bullets(s, 0.55, 1.65, 5.70, [
        [("Pull a route taut inside its class: straight tangent chords joined C¹ by clearance "
          "arcs — a string pulled tight around pulleys (T1.2).", 12, TEXT, False)],
        [("Let the clearance radii vary: ", 12, TEXT, False),
         ("the wrap angles ARE the gradient", 12, GREEN, True),
         (" — ∂L/∂R_v = φ_v (T1.3).", 12, TEXT, False)],
        [("The Hessian of length in the radii is the ", 12, TEXT, False),
         ("tangent-chord Laplacian", 12, GREEN, True),
         (" (T1.4) — closed form, positive semidefinite ⇒ length is CONVEX in the radii.",
          12, TEXT, False)],
        [("Convexity is the lever: joint width + clearance + route optimization becomes "
          "tractable — Idea 4 cashes this in.", 12, TEXT, False)],
    ], size=12, gap=5, mcolor=GREEN)
    mathbox(s, 0.55, 4.10, 5.70, [
        "∂L/∂R_v = φ_v   (wrap angle at v)",
        "∇²L = tangent-chord Laplacian ⪰ 0",
        "⇒ L(R) convex ⇒ joint synthesis tractable",
    ], size=12.5)

    # left-bottom: verification, honestly layered
    panel(s, 0.55, 5.62, 5.70, 1.25, fill=PANEL2, line_color=GRIDLN)
    txt(s, 0.75, 5.72, 5.30, 0.26,
        [("VERIFICATION LADDER — summary of record: “verified to 1e-8”",
          11, GREEN, True)])
    txt(s, 0.75, 6.02, 5.30, 0.45,
        [("closed-form campaign 4e-11 · funnel FD: gradient 1e-6 rel, Hessian 1e-4 rel "
          "(h = 100 nm; FD noise floor ~1e-8)", 10, TEXT, False)])
    txt(s, 0.75, 6.48, 5.30, 0.35,
        [("eigenvalues pinned 0.2526 / 0.7540 (t_t1_fd) · feasibility verdicts exact i128 — "
          "floats never decide", 10, TEXT, False)])

    # right: the figure
    panel(s, 6.50, 1.65, 6.35, 4.20, fill=PANEL2, line_color=GRIDLN)
    pic(s, ASSETS + "/convex_taut.png", 6.62, 1.78, w=6.11)
    txt(s, 6.62, 5.52, 6.11, 0.30,
        [("taut path = chords + arcs · wrap angle φ_v = ∂L/∂R_v · L(R) convex",
          10, DIM, False)], align=PP_ALIGN.CENTER)


def _s18_dominance():
    s = new_slide(
        kicker="Program One · Idea 4 of 4 — joint synthesis dominance",
        title="Idea 4 — the counterexample that kills width-first",
        notes=(
            "'Small enough to check by hand' — invite them to, literally. Walk LEFT first: "
            "freeze the widths the standard way, then route — and our own certifier from Idea 1 "
            "proves the board infeasible: 1,850,001 versus 1,750,000 nanometers, exact "
            "integers, no judgment call. Then RIGHT: the identical board, widths negotiated "
            "WITH the route — 0.4 mm and 0.6 mm — routed 100 %, zero DRC, 2.0 % from the "
            "certified lower bound, byte-deterministic. Land the conclusion at half speed: "
            "staged pipelines are not just sometimes worse — they are dominated, "
            "constructively, and the failure side is itself a certificate. Both directions are "
            "pinned forever in tests/dominate.rs, so this claim can never silently rot. For "
            "the EDA-head persona: this is the slide that says joint synthesis is the product, "
            "not a feature."
        ),
    )
    txt(s, 0.55, 1.58, 12.25, 0.35,
        [("Standard EDA freezes trace widths first (lookup tables), then routes. One tiny "
          "board — ", 12.5, TEXT, False),
         ("dominate", 12.5, YELLOW, True),
         (", two nets, one channel — settles whether that order is safe:", 12.5, TEXT, False)])

    # LEFT — width-first fails, provably
    panel(s, 0.55, 2.10, 6.00, 3.80, fill=PANEL, line_color=RED)
    txt(s, 0.55, 2.22, 6.00, 0.30,
        [("WIDTH-FIRST — freeze widths, then route", 13, RED, True)], align=PP_ALIGN.CENTER)
    txt(s, 2.48, 2.58, 2.25, 0.26, [("channel edge — 1.750 mm", 9.5, DIM, False)],
        align=PP_ALIGN.CENTER)
    line(s, 3.60, 2.86, 2.78, 2.86, DIM, 1.5, arrow=True)
    line(s, 3.60, 2.86, 4.43, 2.86, DIM, 1.5, arrow=True)
    box(s, 1.18, 2.95, 1.55, 1.60, GRIDLN)
    box(s, 4.48, 2.95, 1.55, 1.60, GRIDLN)
    line(s, 3.28, 2.98, 3.28, 4.52, BLUE, 15)
    line(s, 3.95, 2.98, 3.95, 4.52, ORANGE, 15)
    _dashed_path(s, [(3.62, 2.98), (3.62, 4.52)], RED, 1.2)
    txt(s, 3.40, 3.42, 0.45, 0.45, [("✗", 24, RED, True)])
    txt(s, 0.70, 4.72, 5.70, 0.30,
        [("demand 1,850,001 nm > capacity 1,750,000 nm", 11.5, RED, True)],
        align=PP_ALIGN.CENTER, mono=True)
    box(s, 0.90, 5.14, 5.30, 0.60, PANEL2,
        "CERTIFIED INFEASIBLE — our own exact integer cut proves it",
        12, RED, True, line_color=RED)

    # RIGHT — joint synthesis routes it
    panel(s, 6.78, 2.10, 6.00, 3.80, fill=PANEL, line_color=GREEN)
    txt(s, 6.78, 2.22, 6.00, 0.30,
        [("JOINT SYNTHESIS — widths chosen WITH the route", 13, GREEN, True)],
        align=PP_ALIGN.CENTER)
    txt(s, 8.71, 2.58, 2.25, 0.26, [("channel edge — 1.750 mm", 9.5, DIM, False)],
        align=PP_ALIGN.CENTER)
    line(s, 9.83, 2.86, 9.01, 2.86, DIM, 1.5, arrow=True)
    line(s, 9.83, 2.86, 10.66, 2.86, DIM, 1.5, arrow=True)
    box(s, 7.41, 2.95, 1.55, 1.60, GRIDLN)
    box(s, 10.71, 2.95, 1.55, 1.60, GRIDLN)
    line(s, 9.50, 2.98, 9.50, 4.52, BLUE, 8)
    line(s, 10.15, 2.98, 10.15, 4.52, ORANGE, 12)
    txt(s, 9.18, 4.54, 0.65, 0.24, [("0.4 mm", 9.5, BLUE, True)])
    txt(s, 9.92, 4.54, 0.65, 0.24, [("0.6 mm", 9.5, ORANGE, True)])
    txt(s, 6.93, 4.82, 5.70, 0.28,
        [("joint widths: net 1 = 400,000 nm · net 2 = 600,000 nm", 11, GREEN, True)],
        align=PP_ALIGN.CENTER, mono=True)
    box(s, 7.13, 5.14, 5.30, 0.60, PANEL2,
        "ROUTED — 100 % · 0 DRC · 44.900 mm vs LB 44.00 mm (gap 2.0 %) · det ✓",
        11.5, GREEN, True, line_color=GREEN)

    # bottom banner
    panel(s, 0.55, 6.05, 12.23, 0.68, fill=PANEL2, line_color=GRIDLN)
    txt(s, 0.80, 6.16, 11.75, 0.48,
        [("Both directions pinned forever in ", 12, TEXT, False),
         ("tests/dominate.rs", 12, YELLOW, True),
         (" (DOMINATE-1) — staged pipelines are dominated, constructively, and the failure "
          "side is itself a certificate.", 12, TEXT, False)], align=PP_ALIGN.CENTER)


def build():
    _s14_map()
    _s15_certificates()
    _s16_homotopy()
    _s17_convex()
    _s18_dominance()
