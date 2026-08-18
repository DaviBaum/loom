# NEW-FIGURES.md — new figures to generate for the deck (5 of max 6)
*Blueprint architect, 2026-07-21. Generator precedent: `make_3d_figs.py` / `make_more_figs.py`
(matplotlib, saved into `C:/Users/Davi/loom/video/pptx_assets/`). Every figure: dark background
`#0b0e13`, deckkit palette (YELLOW `#FFD166`, GREEN `#3DDC84`, RED `#FF5964`, BLUE `#4D9FFF`,
PURPLE `#B64DFF`, ORANGE `#FF9F40`, CYAN `#40D7FF`, dim text `#8B97A7`, grid `#2A3340`),
Segoe UI / DejaVu Sans labels, no matplotlib default white frame (fig+axes facecolor = bg,
spines dimmed or off), export ~1800×1100 px PNG, tight bounding box. Numbers on figures must
match FACTS.md / LIGHTNING-RADAR-BRIEF.md exactly — figures are held to the same no-invented-
numbers law as slides.*

---

## 1. `convex_taut.png` — the taut path and its convex length (slide 17)
- **Content:** left ~60 %: a 2-D scene with two circular clearance caps (dim gray fill
  `#2A3340`, dashed outer rings in BLUE at radius R and a larger dashed ring at R′ showing
  growth), source and sink dots (GOLD), and the taut path drawn as straight tangent chords +
  arc segments hugging the caps (GREEN, 2.5 pt), with one wrap angle φ_v annotated at a cap
  (ORANGE arc + label "φ_v = ∂L/∂R_v"). Right ~40 %: an inset plot of path length L versus
  clearance radius R — a smooth convex increasing curve (GREEN) with two tangent lines (dim)
  illustrating convexity; axis labels "clearance radius R" / "taut-path length L(R)"; NO
  numeric ticks (schematic — do not fabricate values); caption text inside the figure:
  "Hessian = tangent-chord Laplacian ⪰ 0". Geometry may be computed with real tangent-chord
  math on arbitrary illustrative radii; the only NUMBERS printed are the formula labels.
- **Style:** as header; GREEN = path, BLUE = radii, ORANGE = derivative annotation.

## 2. `gauntlet_verdicts.png` — the honest 10-board gauntlet strip (slide 21)
- **Content:** horizontal status chart, one row per board, ordered as FACTS §5: omega,
  ecp5-mini, orangecrab, jetson-orin, virgo, rdimm-ddr4, sodimm-ddr5, lpddr4, zynq-dft, cnh.
  Each row: board name + "L layers · N nets" (exact values from FACTS §5) on the left, a
  full-width verdict bar color-coded: ROUTED = GREEN (cnh, with "100 % · 237 s · KiCad 0
  unconnected" printed in the bar), UNDECIDED = ORANGE (ecp5-mini "92.6 % · 5 opens"; virgo
  "grid refused"; sodimm-ddr5 "grid refused"), TIMEOUT = RED (orangecrab, jetson-orin, lpddr4,
  each "1500 s"), INCOMPLETE = dim blue-gray `#4D9FFF` at 40 % alpha (rdimm-ddr4, zynq-dft),
  UNRECORDED = hatched dim gray (omega, label "honesty debt H-1"). Footer line inside the
  figure: "located 10/10 · parsed 10/10 · ROUTED 1/10 · fab-clean 0/10 — scored by our own
  rules". No other numbers.
- **Style:** as header; bars flat, 60 % row height; labels 12–14 px equivalent; legend row of
  the five verdict colors at top right.

## 3. `speedup_honesty.png` — the claim ladder under adversarial review (slide 26)
- **Content:** a horizontal log-scale axis labeled "claimed / gated speedup (×)" spanning 1×
  to 500×. Four markers with callout labels, top to bottom: (1) "100–400× — original claim"
  drawn as a RED band from 100 to 400 with a bold strike-through line and stamp-style label
  "RETRACTED by our own red-team"; (2) "40–120× — expected, Virgo-class" as a PURPLE band
  labeled "PROVISIONAL (a model until measured)"; (3) "≥ 20× — gate we must pass" as a GREEN
  marker/arrow at 20 with label "guaranteed-by-gate"; (4) "4–6× end-to-end · 10–15× route() —
  bench scale, honest today" as a BLUE band at 4–15. Footer text inside figure: "Every claim
  survives an independent attack before it ships — GPU-ADVERSARY verdict:
  SOUND-WITH-AMENDMENTS (16 amendments applied)." All numbers exactly per FACTS §6.
- **Style:** as header; log x-axis with dim decade gridlines at 1/10/100; bands 55 % alpha
  with solid edge; the strike-through in RED at 3 pt.

## 4. `fresnel_blob.png` — the resolution wall, to scale (slide 40)
- **Content:** a single to-scale horizontal scale composition on one axis in kilometers,
  0–300 km: (a) a large translucent ORANGE disk of radius 106 km labeled "one Fresnel
  'pixel' — r_F ≈ 106 km (10 kHz sferic, 1500 km path)"; (b) inside/overlapping near its
  center, a small CYAN elongated wake ellipse ~20–40 km long labeled "hypersonic wake
  (20–40 km)"; (c) a RED arrow of length 120 km labeled "Mach 6 travel in ONE refresh
  (~1 minute) ≈ 120 km ≈ one full cell"; (d) a dim 100 km scale bar. Corner formula text:
  "r_F = √(λ·d₁·d₂/(d₁+d₂))  ·  λ(10 kHz) = 30 km". Bottom caption inside figure: "blobs and
  glimpses — never a shape, never a track (the wall the extension exists to dissolve)". All
  numbers per BRIEF §9.6.
- **Style:** as header; disk ORANGE 30 % alpha with solid rim; wake CYAN; arrow RED; keep it
  spare — three objects and a scale bar, nothing else.

## 5. `tomo_mesh.png` — crossing sferic paths over a voxel grid (slide 39)
- **Content:** top-down schematic of a ~1500 × 900 km region: a dim voxel grid (GRIDLN lines);
  6–8 YELLOW lightning-strike markers (small starbursts) at scattered edge positions; 4 CYAN
  receiver-node markers (triangles) at other edges; 15–25 thin great-circle-ish straight rays
  connecting strikes to receivers (mixed CYAN/BLUE/GREEN/ORANGE at 70 % alpha) forming a dense
  crossing mesh; one RED translucent anomaly blob where many rays cross, labeled "moving
  electron-density anomaly (the wake)"; two annotations: "every strike geolocated (WWLLN /
  GLD360) ⇒ known source, known time" and "many strikes × many receivers = an ever-refreshing
  mesh — invert m = A x". No fabricated coordinates or counts beyond these schematic marks.
- **Style:** as header; rays 1.2 pt; grid 0.6 pt; the anomaly is the only red element.

---

## Not commissioned (deliberately)
- Timeline, cut-certificate, ladder, coverage-matrix, pipeline, and cost-ladder visuals are
  specified as deckkit-primitive drawings in BLUEPRINT.md (cheaper to iterate in-slide).
- 3-D renders already exist: `pcb3d.png`, `ellipsoid3d.png`, `waveguide3d.png`, `voxel3d.png`
  (reuse; do not regenerate).
- Slot 6 of 6 is reserved in case a section builder finds a slide that cannot land without a
  bespoke figure — coordinate before spending it.
