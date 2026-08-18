# M3 proposal — test-program-first

#M3 #law-numerics #law-checker #law-traceability #law-stopping

Date: 2026-07-12. Independent M3 design proposal (one of three; the others deliberately unread). Lens: **the test program owns the design** — every gate test specified with exact assertion data first; the implementation choices below are the ones the tests force.

Sources read in full: the 462-line directive (all pages), [[Home]], [[Reference/Agent Protocol]], [[Design Notes/M0 skeleton design (SYNTHESIZED)]], [[Design Notes/M1 module 1 exact kernel (SYNTHESIZED)]], [[Design Notes/M1 module 2 kicad io (SYNTHESIZED)]], [[Sessions/2026-07-12 M1 foundation]], [[Sessions/2026-07-12 M1 integration]]. Repo state assumed: M0+M1 gates green at `0f37b34`; M2 building in parallel — this design touches M2 only through the frozen Appendix E.3 seams (`Stage0Result.boxes: (NetId, Layer) → PhysicsBox{w_min, w_max, …}`), never its internals.

Scope (Part XI M3, two sessions): **module 4** `ceiling-homotopy` (§6.4 entire; licensed by T3.1 §2.7) + **module 5** `ceiling-transport` (§6.5 entire; licensed by T4.1 §2.8, T6/T8 §2.12 [proven-sketch, PROVISIONAL constants]) + FEAS-1/fixture generators (§8.3) + D-016 execution (LP stack) + D-007 decision (presolve during Farkas extraction). Gate: T-T31, T-HSIG-REDUCE, T-SPINE-DISJOINT, T-GK-FEAS, T-GK-LB, T-FARKAS-CUT, T-LAMBDA-CS green; Stage-1 < 5 s on FEAS-1; λ heat-map PNG committed to docs.

## 0. Licensing theorems restated (§0.3 discipline)

- **T3.1** (§2.7, proven, tight): for ANY choice of pairwise-disjoint simple spine arcs, every representative of class h has length ≥ g_min·(‖h‖−1); sharper per-transition form Σ g_pair(letter_k, letter_k+1) is mandatory in pricing. Correctness never depends on spine quality — only the constants' **direction** matters: a g value ≤ the true constant is always safe (weaker pruning, valid bound); a g value > true is a soundness bug (prunes legal words). Everything in §B3 below follows from this direction analysis.
- **T4.1** (§2.8, proven): the discrete multicommodity LP has duals (u, λ≥0); optimal flows ride λ-inflated shortest paths (CS); infeasibility ⟺ Farkas ray Σ_n[u_n(t)−u_n(s)] > κᵀλ with all λ-inflated reduced lengths ≥ 0; verification is a linear pass. **Weak duality holds for ANY λ ≥ 0** — this is the soundness anchor for LB_discrete (§B1).
- **T2.2-N** (§2.4, proven): dem ≤ length for every cut in every legal routing — the license for the certificate-emission gate (§B2): a claimed cut is only a certificate because the checker can re-measure it, not because an LP said so.
- **T6/T8** [proven-sketch]: affect tightness/rate only, never soundness; every consumption is labeled PROVISIONAL in artifacts and report (§7).

## Part A — the test program (exact data first)

### A1. T-T31 (`t_t31`) — the §2.7 anchor, fully derived

**Fixture** (int nm): board = square outline ±8 mm; one hole = regular-64-gon approximation of the disk r = 1 mm centered (0,0), vertices `(round(1e6·cos(2πj/64)), round(1e6·sin(2πj/64)))`, j = 0..63; terminals a = (−3 000 000, 0), b = (+3 000 000, 0); spine σ = the far-side arc from the hole's top vertex (0, 1 000 000) straight to the outer boundary (0, 8 000 000).

**Analytic family** (dimensionless, mm): `L(k) = 2√8 + (2πk − 2·arccos(1/3))`, with 2√8 = 5.656854249492381, 2·arccos(1/3) = 2.4619188346815495, 2π = 6.283185307179586:

| k | L(k) | bound 2π(k−1) | slack |
|---|---|---|---|
| 1 | 9.478120721990416 | 0 | 9.4781207 |
| 2 | 15.761306029170003 | 6.283185307179586 | 9.4781207 |
| 3 | 22.044491336349587 | 12.566370614359172 | 9.4781207 |
| 4 | 28.327676643529173 | 18.849555921538760 | 9.4781207 |
| 5 | 34.610861950708770 | 25.132741228718345 | 9.4781207 |
| 6 | 40.894047257888350 | 31.415926535897930 | 9.4781207 |

**Assertions** (nm scale = mm values × 1e6):
1. *Helper validation*: `belt_length(d=3e6, r=1e6, k)` (module-4's closed-form helper, the ancestor of M5's funnel comparisons per Part XIV) reproduces the table with Enc arithmetic; tangent anchor exact: t² = (3e6)² − (1e6)² = **8 000 000 000 000 nm² exactly** (int identity via `tangent_geometry`), len enclosure ∋ 2 828 427.12474619 nm. Increments L(k+1) − L(k) = 2π to **1e-6** (letter threshold; the Enc computation achieves ~1e-12).
2. *Bound*: L(k) ≥ g_min_computed·(k−1) for k = 1..6 with g_min_computed = module-4's g_twist for this fixture (slack ≈ 9.478 uniform — assert slack > 9.4 as a transcription tripwire, R14).
3. *Per-letter increment vs computed constant*: g_twist_computed ∈ [2π·10⁶·(1−1e−3), 2π·10⁶] nm — see the letter adaptation below — i.e. the accumulator's per-letter charge never exceeds the true increment 2π (safe direction) and is within 0.1% of it (tightness).
4. *Word budget*: `word_budget(U = L(6)·1e6, consts)` = floor(40.894…/g_min)+1 = **7** ≥ 6 (never prunes the true class; pinned integer).
5. *Accumulator*: Σ g_pair over word g^k = (k−1)·g_twist exactly (same-letter pairs → g_twist); with budget U = L(1)·1e6 + 1e3 the accumulator admits g¹ (charge 0) and g² (charge 6.28e6 ≤ 9.478e6) and **prunes g³** (charge 12.566e6 > 9.478e6) — pinned prune boundary.

**Letter adaptations, with derivations shipped in the test doc comment** (M1's T-ENCLOSURE sag-term precedent — a letter test that is wrong-by-design on int-nm geometry gets corrected, in the open):
- Obstacles are polygons (§4.1); a true disk does not exist in the model. The 64-gon's bank-to-bank distance is its **perimeter** P₆₄ = Σ_j sqrt_enclosure(dist2_pp(v_j, v_j+1)) ≈ 2πr·sin(π/64)/(π/64) = 0.99959845·2πr ≈ 6 280 662 nm (< 2πr: inscribed deficit ≈ (π/64)²/6, plus ≤ ±1 nm/vertex snap). Therefore: **grid band** assertion becomes g_twist_grid ∈ [P₆₄.lo, 1.02·2πr] (directive letter `[2πr, 1.02·2πr]` adapted on the low side by the polygonization deficit); **refined value** asserted == P₆₄ within **1e-6 relative** against the exact-Σ-chords value — this is the honest rendering of "refined value within 1e-6 relative", since 1e-6 agreement with the ideal disk is unattainable on any snapped polygon (deficit 4e-4 at n=64; still 4.6e-6 at n=2048 from snap noise alone).
- The geometric geodesic L(k) itself is a module-10 (M5) computation; T-T31 at M3 validates constants + budget + accumulator against the analytic family. Traceability row: **landed-partial at M3, geometric half completes M5** (T-ROUNDTRIP/M6 precedent).

### A2. T-HSIG-REDUCE (`t_hsig_reduce`) — proptest group laws

Strategy: words over signed generators ±1..±8, length 0..64, biased toward cancellation (30% of letters mirror the previous letter's inverse). Committed persistence per §8.4. Laws:
1. Idempotence: `reduce(reduce(w)) == reduce(w)`.
2. Concat compatibility: `reduce(concat(a,b)) == reduce(concat(reduce(a), reduce(b)))`.
3. Inverse cancellation: `reduce(concat(w, inv(w))) == ε` and `reduce(concat(inv(w), w)) == ε`.
4. Associativity (metamorphic): `reduce(concat(concat(a,b),c)) == reduce(concat(a,concat(b,c)))`.
5. Reduced-stays-reduced (I5): output never contains adjacent x·x⁻¹ (scanned).
Plus a geometric metamorphic test in `t_word_crossings` (A4): inserting a collinear vertex into any path segment never changes `crossings_of`.

### A3. T-SPINE-DISJOINT (`t_spine_disjoint`) — 50 boards, exact

Boards: a **deterministic loop over 50 fixed sub-seeds** of the Homotopy module stream (not proptest — CI stability; the generative version runs as a separate proptest with committed persistence). Generator: testkit `arb_valid_board` (M1 G4) extended `arb_holey_board`: rect outline 10–50 mm, 1–6 convex-polygon holes (3–12 vertices, non-overlapping by rejection), 0–8 pads. Assertions, all exact (module-1 predicates):
- Across distinct spines σ_i, σ_j: every segment pair `seg_intersects == Disjoint` (not even Touch — arcs are pairwise disjoint point sets).
- Within a spine: consecutive segments Touch exactly at the shared endpoint; non-consecutive Disjoint (simplicity).
- Endpoint contract: first point on the outer boundary, last on hole i's boundary (exact incidence via `dist2_ps_cmp(p, edge, 0) == Equal` on the owning edge); interior disjoint from all obstacle boundaries (`dist2_ss_cmp(seg, obs_edge, 0) == Greater`).
- Determinism: two runs byte-identical spine artifacts.

### A4. Module-4 supporting tests

- `t_spine_micro` — the A1 fixture: hole anchor = leftmost-lowest vertex rule pinned; g_twist grid/refined bands per A1; g_diff on a two-hole variant (second 64-gon at (5e6, 0)): true separation = 3e6 − 2·1e6 = 1 000 000 nm minus polygon insets — asserted against the exact vis-graph value (straight gap, unobstructed: `dist2_ss` between hole hulls, integer) within enclosure; grid value ≥ refined value (cross-check direction, §B3).
- `t_word_crossings` — pinned battery for `crossings_of` (§B4 conventions): straight path under the A1 hole vs far-side spine → ε; over-path → g¹; path looping once → g²-family sign pattern; **vertex-exactly-on-spine** cases (path vertex on σ interior, on σ's internal vertex, path segment collinear with a spine segment entering/leaving same side → 0 crossings, opposite sides → 1) — each pinned; Overlap-run compression rule exercised; sign convention pinned: crossing σ left→right (σ oriented boundary→hole) = **+1**.
- `t_gpair_table` — two-hole fixture: g_pair[(i,±)][(i,∓)] = g_twist(i); g_pair[(i,·)][(j,·)] = g_diff(i,j); table symmetric; g_min = min of table; letter-pair accumulator = Σ table lookups (pinned on 4 words).
- `t_constants_direction` — for 10 random boards: refined (vis-graph) g ≤ grid g + enc-slack (the SMALLER rule's premise, asserted, not assumed); published constant == min(grid, refined).lo (f64 lower bound).

### A5. T-GK-FEAS (`t_gk_feas`) — "exactly", made honest in f64

On C1–C5 (A6), FARKAS-2CH (A8) pre-stall flows, and FEAS-1: for every dual edge, **load_e ≤ κ_e** where load_e is accumulated with `next_up` after every addition (upward-rounded sum) and the final GK scale factor is applied with `next_down` on each flow. Under this discipline the assertion is a true statement about real numbers, not a float hope; the ≤ is exact f64 comparison, no epsilon. (Design consequence §B5: scale-down at extraction is part of the module contract, not the test.)

### A6. T-GK-LB (`t_gk_lb`) — five analytic corridor instances, derived

All instances are synthetic `Grid` values built directly in-test (CDT correctness is tested separately in A12 — unit isolation). Costs dimensionless, capacities int nm, demands int nm. OPT values are LP optima derived below; soundness assertions are **gates**, tightness assertions hold for the **LP-polished** duals (§B1).

- **C1 "single corridor"** — nodes {s,t}, one edge, κ=2 000 000, cost 10, net A demand 1 000 000. OPT = 10 (per unit demand; report in cost·demand units — pinned both ways). λ* = 0 (slack). Gates: lb ≤ 10; lb_polished == 10 to 1e-9 rel; flows: 1 000 000 on the edge.
- **C2 "forced split"** — {s,t}, parallel e₁(κ=1e6, cost 10), e₂(κ=1e6, cost 20); demand 2e6. OPT = 30 (unit-demand currency: 10+20 over two halves). Dual: u = 20, λ_e1 = 10, λ_e2 = 0 → LB(λ*) = 2·20 − 1·10 = **30 exact**. Gates: lb ≤ 30; lb_polished ≥ 30·(1−1e−9); both edges saturated.
- **C3 "shared bottleneck, two nets"** — net A: paths {shared cost 5, detour 9}; net B: {shared cost 5, detour 12}; shared edge κ = 1e6, detours κ = 10e6; demands 1e6 each (built as 6 nodes with zero-cost fat connectors). LP OPT = **14** (B on shared, A detours; derived: B's shared saving 7 > A's 4). Dual family: λ_shared ∈ [4, 7], LB(λ) = 9 + (5+λ) − λ = 14 ∀λ in range — a **degenerate dual interval**, deliberately planted (feeds §6.12.4's interval-price story at M6). Gates: lb ≤ 14; lb_polished ≥ 14·(1−1e−9); extracted λ_shared ∈ [4−tol, 7+tol].
- **C4 "tight ring"** — cycle v₀v₁v₂v₃, all 4 edges κ = 1e6, cost 1; net 1: v₀→v₂, net 2: v₁→v₃, demands 1e6. Every routing loads every edge exactly to κ (each path = 2 edges, total 4 = Σκ). OPT = **4**. Dual identity: any uniform λ = t ≥ 0 gives LB = 2(2+2t) − 4t = 4 — LB exact regardless of normalization (robustness pin). Gates: lb ≤ 4; lb_polished ≥ 4·(1−1e−9); every capacity tight (load == κ under A5 accounting within one ulp-step); this instance also drives T-LAMBDA-CS (A7).
- **C5 "multi-terminal honesty"** — one net, terminals {a,b,c} on a star: edges a–h cost 3, h–b cost 4, h–c cost 5, all κ = 10e6, demand 1e6. Steiner OPT = 12 (hub h). Star-relaxation primal cost = 12 (assert). **LB uses the pairwise relaxation, not the star** (§B1 ruling): relax = max pairwise distance = dist(b,c) = 9 → lb == 9 exact at λ = 0. Gates: lb ≤ 12 (soundness vs true Steiner OPT); lb == 9 within enclosure (pins the honest-relaxation arithmetic); a variant with the hub moved off the Steiner point still yields lb ≤ OPT.

Plus differential: `t_lb_weak_duality` — 200 random small instances (≤ 8 nodes, ≤ 2 nets, seeded): lb_discrete ≤ adapter-LP optimum·(1+1e−9) always (weak duality can't be faked by an MWU bug).

### A7. T-LAMBDA-CS (`t_lambda_cs`)

CS residual ρ(ε) = [Σ_P f_P·(len_{c+λ}(P) − dist_{c+λ}(net))]/cost_total + [Σ_e λ_e·(κ_e − load_e)]/(Σ_e λ_e κ_e + guard). On C4 and FEAS-1, for ε ∈ {0.08, 0.04, 0.02} (D3 pattern): **gate** ρ monotone nonincreasing; **gate** ρ(0.02) < ρ(0.08) strictly; advisory tracked metric for the absolute value (pinning an absolute threshold to an MWU rate labeled PROVISIONAL (T8) would be false precision; the monotone assertion is the theorem-shaped part). LP-polished duals additionally: ρ_polished ≤ 1e-6 on C1–C4 (LP CS is exact up to solver tolerance — gate).

### A8. T-FARKAS-CUT (`t_farkas_cut`) — the two-channel fixture, full arithmetic

**Fixture FARKAS-2CH** (generated, committed): board 20×10 mm, 2 layers; a keepout wall x ∈ [9.5, 10.5] mm **on both layers and all via spans** (no layer-2 bypass) with two gaps: channel 1 y ∈ [2.0, 2.9] (free length **900 000 nm**), channel 2 y ∈ [6.0, 6.7] (**700 000 nm**). Nets N1–N4, west pads x = 2 mm, east pads x = 18 mm, y ∈ {2, 4, 6, 8} mm; class SIG. Widths/rules: w_min = 300 000 nm (physics-box floor via rules fixture), s(SIG,SIG) = 150 000 nm, s_wall = 200 000 nm.

**Infeasibility arithmetic** (all int nm, enumerated in-test): a channel carrying k nets needs n(k) = 300 000·k + 150 000·(k−1) + 2·200 000; n(1) = 700 000, n(2) = 1 150 000, n(3) = 1 600 000, n(4) = 2 050 000. All five assignments (k₁, 4−k₁): k₁=0: n(4)=2 050 000 > 700 000 ✗; k₁=1: n(3)=1 600 000 > 700 000 ✗; k₁=2: n(2)=1 150 000 > 700 000 ✗; k₁=3: n(3)=1 600 000 > 900 000 ✗; k₁=4: n(4)=2 050 000 > 900 000 ✗. Max routable = 2 of 4 (n(1)=700 000 ≤ 900 000; ≤ 700 000 tight — the 0.7 channel is deliberately exactly tight at one net). Flow currency: per-net charge w_min + s = 450 000; 4·450 000 = **1 800 000 > 1 600 000** = κ(ch1)+κ(ch2), deficit 200 000 — infeasible in both currencies (the flow model must stall AND the geometric claim must hold).

**Assertions**:
1. Stage 1 on FARKAS-2CH → `TransportResult.farkas = Some(FarkasRayCertificate)`, exit path CERTIFIED-INFEASIBLE flavored (Level 0 artifact per F.2 shape).
2. Cut polyline crosses both channels; `free_length_nm == 1 600 000` **exactly** (exact segment clipping of the cut against keepouts/board — int arithmetic).
3. `demand_nm == 2 050 000` (min-over-assignments total need at box-min widths; members list = 4 nets with w_floor 300 000 and pair terms 150 000) and the per-assignment enumeration above re-verified exactly.
4. Farkas ray linear pass (T4.1): all λ-inflated reduced edge lengths ≥ 0 under **downward-rounded** evaluation; dual gap Σd·u − κᵀλ > 0 under downward-rounded LHS (pinned ratio ≈ 1.8/1.6 = 1.125 within 5%); λ support ⊆ the two channels' dual edges.
5. **Emission gate** (§B2): a mutated twin (`FARKAS-2CH-FEAS`, channel 1 widened to 2.5 mm → n(3)=1 600 000 ≤ 2 500 000 with N-per-channel (3,1) feasible) must NOT emit a certificate; and a planted-LP-lie test (feed the extractor a ray for the feasible twin) is refused by the geometric recheck → `Unknown`, never a false certificate.

**M3-honest interim** (checker cut-verification is M6): assertions 2–4 are implemented **in the test**, from board geometry + artifact only, using core::exact — not by importing transport internals for the measurement. Traceability row: *T-FARKAS-CUT landed-partial; checker §6.13.3 half completes M6* (T-ROUNDTRIP precedent). The multi-free-segment dem convention (min-over-assignments) is recorded for the M6 checker designer — open question OQ-1.

### A9. Stage-1 wall-clock gate (`xtask perf stage1` / `t_stage1_budget`)

`Instant::now` is banned outside `run::log` (D-012) — so the budget is measured from the **log**: run `ceiling stage1 --run <dir>` (release profile) on FEAS-1 three times; read `stage_end.wall_ms` for stage1 via `read_log`; gate **median < 5 000 ms**. Homed in xtask (new `perf` gate stage, release build, runs after the test stage at M3 close; CI-blocking per the M3 gate wording, trend-tracked per §8.6 with the >2× advisory rule starting now). Debug-profile unit tests never gate wall-clock (a debug budget would institutionalize a 10× lie).

### A10. λ heat-map artifact (`t_heatmap`)

`ceiling stage1` always writes `artifacts/<run>/stage1/lambda_heatmap_L<k>.png` (one per layer). Rendering: transport exposes pure `heatmap_field(grid, lam) -> (w, h, Vec<u8> RGBA)` (800×800, per-pixel triangle lookup via orient tests in f64 — advisory rendering, not a feasibility path); PNG encoding in **cli** via the `png` crate (dep D-entry; pure Rust, MIT/Apache — deps row cli-only, transport stays png-free). Color: fixed 256-entry viridis-like table (const, documented), λ log-scaled over [λ_min>0, λ_max], zero-λ = dark base. Determinism: fixed encoder settings; the PNG lives in the artifact dir and therefore **joins T-DETERMINISM's byte-compare automatically** — deterministic rendering is enforced structurally. `t_heatmap`: exists, parses (png decode), dimensions, ≥ 2 distinct colors on C4 (nonconstant field), byte-identical across two runs. M3 close copies the FEAS-1 PNG to `docs/` (the §Part XI hand-inspection artifact; visual sanity, not a test).

### A11. FEAS-1 generator (`gen_feas1`) — §8.3 verbatim through the module-2 emitter

`crates/fixtures/src/bin/gen_feas1.rs`, deterministic (no RNG), emits **three files**: `feas1.kicad_pcb` via `io_kicad::compose::write_board(&Board, &[Net])` (the D-050 reserved seam — M3 is its first consumer unless M2 landed it first; coordinate at foundation, OQ-3), plus `feas1.netmap.yaml` (net→class: N1–N6 SIG… per below) and `feas1.rules.yaml` (clearance table). Recipe pins (exact ints, mm shown):
- Outline 30×30; `(version 20240108)`; stackup exactly Appendix G (0.035 / core 0.8 FR4 4.5 / 0.035).
- QFN16 at (15, 15): 4 pads/side, pitch 0.5, pads 0.25×0.6, pad-center offsets per side {−0.75, −0.25, +0.25, +0.75}, center ring at ±1.95 (radially-oriented long axis) — 16 exact coordinate pairs in the generator source with the side/rotation table.
- Connectors: J1 west 2-pad at (2, 14)/(2, 16); J2 east 2-pad at (28, 14)/(28, 16). Power block 4-pad at (7, 7) grid 2 mm.
- Keepout on F.Cu+B.Cu, tracks+vias: polygon (20,6)(26,6)(26,10)(20,10) — Appendix G verbatim ("6×4 offset top-right" in y-down).
- Nets: N1–N4 = QFN east/north signal pads → J2 (SIG, 50 Ω±10% layer 0); N5/N6 = adjacent QFN south pads, diff pair (DIFF, 90 Ω±10%, skew ≤ 50 µm); N7 = power block → QFN pad 13 (PWR, 2.0 A, ΔT ≤ 20 K); N8 = ground stub. Classes force the **central channel non-transitivity**: s(SIG,SIG)=0.15, s(SIG,PWR)=0.3, s(PWR,PWR)=0.4, wall 0.2 — and N7's route between the QFN and the keepout runs among N1–N4 so the SIG–PWR–SIG chain with s(SIG,SIG)+w_PWR < 2·s(SIG,PWR) appears on the QFN→J2 channel (the §8.3 chain-DAG exercise; M4's concern, planted now).
- INFEAS-1 variant (`gen_infeas1`): keepout grown + second keepout leaving one 0.9 mm channel — **generator written at M3** (same code path, 20 lines of deltas), full expected-outcome tests are M6; at M3 it must parse and Stage-1 must emit a Farkas certificate for it (smoke assertion only, numbers unpinned until the M6 chain-DAG demand 1.38 mm claim is checkable).
Tests: `t_feas1_regen` (committed file == regenerated bytes — fixtures-are-code, reviewed like code); `t_feas1_parses` (typed pins: 8 nets, 24 pads (16+2+2+4), keepout on both layers, the five stackup numbers, zero warnings); Stage-1 smoke: ROUTED-side flows exist, T-GK-FEAS holds, via count on 2 layers = 0 or uses jump edges consistently. Coverage: fixtures flips `enforced = 85` at M3 close (it was pending; D-057 chain ends here) — or M2's close if they got there first (OQ-3).

### A12. Transport supporting tests

- `t_grid_cdt` — CDT validity on mini/FEAS-1/5 random boards: every triangle CCW (orient), constrained edges present (all obstacle/outline edges), empty-circumcircle for non-constrained neighbors via `in_circle` (exact; skips pairs separated by constraints), zero-area rejected, vertices within D-041 domain; refinement: sampled circumradius ≤ GRID_R_MAX with the f64-guard margin (§B6; advisory direction documented).
- `t_grid_capacity` — κ pins: shared edge from (0,0) to (3e6, 4e6) → free length = isqrt(25e12) = **5 000 000 exactly**; non-Pythagorean edge (1e6, 1e6) → isqrt(2e12) = 1 414 213 (floor; direction documented: κ understated ≤ 1 nm, conservative for search, certificates re-measure).
- `t_via_jump` — disk-fit exactness: vertex at distance exactly r_via from an obstacle edge → no jump edge (strict `dist2_ps_cmp == Greater` required); +1 nm → edge exists. Area charge pin: antipad r = 300 000 → area = π·9e10 enclosed; charge = ceil(area.hi / w_local) with w_local = min incident κ — pinned on a hand grid; PROVISIONAL flag present in artifact (`assumptions` contains `M-VIA-CHARGE`).
- `t_gk_scaling` — δ and scale-factor arithmetic at (ε=0.08, N=4) computed two independent ways (helper vs direct expression), equal to 1e-12 rel (δ ≈ 1.2299e-8, scale ≈ 237.66 — comparison against the codebase's own helper per Part XIV precision-honesty, not hardcoded decimals); l-update monotonicity; potential termination.
- `t_farkas_gate` — §B2's refusal paths (see A8.5).
- `t_lb_certified` — LB_certified = LB_discrete − loss with loss = 2·Lip_est(λ)·ρ_mesh·(Σκ + Σ|μ|): on C1 (uniform λ=0) loss = 0 and LB_certified == LB_discrete (pin); always LB_certified ≤ LB_discrete (I6 half); artifact carries `t6_constant: "PROVISIONAL"` + G-T6-CONST reference (gap ledger).
- `t_transport_determinism` — two seeded runs byte-identical transport.json + heatmap on FEAS-1; different seed may differ (streams live).
- `t_star_relax` — C5's star primal + pairwise-LB bookkeeping; multi-terminal demand accounting.

## Part B — design decisions the tests force

### B1. LB_discrete = weak duality evaluated at extracted duals, plus LP polish (M3-D1)

The "standard GK ratio bound" is an analysis artifact; evaluating it trusts the MWU implementation. Instead: **LB(λ) = Σ_n d_n·relax_n(c+λ) − Σ_e κ_e·λ_e for the extracted λ ≥ 0** — valid by T4.1 weak duality no matter what the loop did. Evaluation discipline: dist via a fresh Dijkstra with downward-rounded arithmetic (`next_down` on each addition), κᵀλ upward-rounded; published lb is a certified f64 lower bound. **relax_n**: 2-pin nets → s-t distance; multi-pin nets → **max pairwise terminal distance** (any Steiner tree ≥ the path between any terminal pair; the star primal is an over-estimate and must never feed the LB — this is the honest resolution of §6.5.2's star relaxation vs I6, deviation recorded, OQ-2 for the judge). **LP dual polish**: after GK, one exact LP solve on the active edge set (the §6.5.4 machinery reused on feasible instances) replaces λ with optimal duals when it succeeds — this is what makes A6's tightness gates and M4's root-node-equality gate achievable; GK remains the scale mechanism, LP the precision mechanism, both feeding the same certified evaluator.

### B2. Certificate-emission gate: Farkas finds, geometry licenses (M3-D2)

A Level-0 certificate is emitted **only after** transport re-derives, in exact int arithmetic from board geometry: cut free length (exact clipping) and demand (min-over-assignments at w_min from the physics boxes) with demand > capacity. LP infeasibility (float, HiGHS) is the finder; T2.2-N necessity is the license. Consequences: the PROVISIONAL via-area-charge currency can never taint a certificate (via jump edges are excluded from claimed cuts; a cut crossing a via region is re-measured geometrically or not emitted); an LP-side false positive degrades to `Unknown(reason: "LP infeasible but geometric recheck failed", retry_hint: eps/grid)` — never a wrong certificate (Law 5).

### B3. T3.1 constants: exact vis-graph geodesic primary, grid as cross-check; every published g is a lower bound (M3-D3)

Direction analysis (the load-bearing paragraph): dual-graph grid paths are genuine continuous paths (centroid chords through shared edges stay inside the two triangles), so grid Dijkstra **over-estimates** dist_D — an upper bound, unsafe alone for T3.1. The spec's SMALLER rule presumes a refined value at-or-below truth. M3 has no funnel (module 10 = M5), so the "continuous refinement" is implemented as the **exact visibility-graph geodesic**: nodes = obstacle vertices + spine polyline vertices (+ exact perpendicular-foot candidates on segments, enclosed rationally), edges admitted by exact `seg_intersects`/`dist2_ss_cmp` visibility tests, lengths as sqrt enclosures; the polygonal-domain geodesic equals the true distance, and the published constant is **min(grid, visgraph).lo** — a certified lower bound. g_twist(i): the same computation in the slit domain D cut along σ_i — spine vertices duplicated into L/R banks with sidedness filters on candidate visibility edges (the same orient machinery as B4); grid version duplicates crossing cells per the spec. If the slit vis-graph overruns its session budget: recorded degradation = publish the grid value only if it is ≤ the perimeter lower bound of the hole hull, else drop g_twist(i) to the smallest certified bound available — a too-small g is always safe (weaker pruning), a too-big one never ships. Spine construction itself per §6.4.1 verbatim (leftmost-lowest anchors, arc-length-quantile outer anchors, sequential vis-graph shortest paths with prior arcs as obstacles, 20-candidate quality pass — floats fine, correctness never at stake).

### B4. Crossing words: exact, total, convention-pinned (M3-D4)

`crossings_of(pl, spine)` per (path seg × spine seg) with module-1 predicates only. Conventions (pinned by `t_word_crossings`, not prose): spine oriented boundary→hole; left→right crossing = +1 (sign = −orient(s.a, s.b, path_before) with the tie rules below). Totality rules: (i) each spine segment owns the half-open [a_i, b_i) so chain-internal vertices count once; (ii) points exactly ON the spine line are assigned to the **Pos side** (consistent half-open perturbation — the spine is treated as displaced infinitesimally toward its Neg side); (iii) collinear Overlap runs are compressed: a maximal on-spine run counts as one virtual vertex whose crossing contribution is decided by the flanking strict sides (opposite → one signed crossing, same → zero) — Overlap is thus handled, not InternalError'd, because Stage-1 centroid paths CAN legitimately co-line with a spine chord; (iv) result free-reduced on construction (I5). This is the "exact seg-crossing tests" hard problem settled: no epsilons, no parity leaks at vertices, metamorphic-tested (A2).

### B5. GK arithmetic honesty (M3-D5)

Loop per §6.5.2 normative pseudocode, width-independent, ε = EPS_GK = 0.08 default; demand chunking = Fleischer-style bottleneck-capped pieces per round-robin turn (the pseudocode's underdetermined step, recorded); weight = l_e + cost_scale·a_n·len_e with cost_scale documented advisory (LB soundness never depends on it, per B1). Float discipline: l, flows, λ in f64; final feasibility restoration scales flows with `next_down`; load accounting upward-rounded (A5); LB evaluation directed per B1. No enclosure theater where none is needed: MWU internals are float-side per §7.1; only the three published numbers (lb_discrete, lb_certified, certificate arithmetic) carry certified directions.

### B6. Grid construction (M3-D6)

CDT: incremental with exact predicates (orient, in_circle — D-041 domain: board coords ≤ 2^29, in_circle safe to 2^29·1.8; refinement Steiner points snapped round-half-even stay in-domain); constraint edges = outline + obstacle boundaries; cocircular ties lexicographic-by-Id (§3.2). Refinement: circumcenter insertion until circumradius ≤ GRID_R_MAX = max(2·max_pitch, board_diag/400); the circumradius² test is evaluated in f64 with a conservative margin (exact i128 compare overflows at degree 6: three edge² products reach 2^183) — safe because grid resolution is LB-tightness-only (documented direction; `fn grid_r_max` in transport per D-039). max_pitch := max over footprints of (min pad center-to-center within the footprint), computed at ingest — definition recorded (OQ-4). Dual graph in CSR (`offsets/targets/weights` flat arrays, u32 indices); **no petgraph anywhere in module 4/5** (Part X + Dave override — CSR from day one, not a rewrite); Dijkstra: binary heap over (dist f64, node u32) with deterministic tie-break on node id; multi-source = zero-init frontier.

### B7. D-016 executed + D-007 decided (M3-D7 / D-007)

**LP stack**: new crate `ceiling-lp` (adapter): `trait Lp { solve(&LpProblem) -> LpSolution; dual_ray(&LpProblem) -> Option<Ray>; }` — transport (M3) and master (M4) share it; deps rows: transport → {core, lp}, lp → {highs...}. Session-1 spike (scratchpad, carried G-HIGHS-RAY): (1) build `highs` crate on MSVC (`--locked`, cmake present?); (2) probe dual-ray surface: `getDualRay` via the safe wrapper, else thin `highs-sys` FFI; (3) measure static-link + license (MIT — passes cargo-deny). Decision tree recorded in the D-entry: highs-crate → highs-sys shim → **clarabel fallback** (pure Rust, gives dual infeasibility certificates; acceptable *because B2's geometric gate makes the ray a finder, not a truth source*). GAPS G-HIGHS-RAY closes either way at M3.
**D-007 (reserved number, now proposed)**: presolve **ON** for optimality/polish solves; presolve **OFF for any solve whose purpose is ray extraction** — on an infeasible presolved solve, re-solve the active-set LP with presolve off and extract from the original space (HiGHS postsolve does not guarantee original-space dual rays under all reductions). Re-solve cost bounded by the active set. Test hook: `t_farkas_gate` runs extraction both ways on FARKAS-2CH and asserts the emitted ray verifies (the linear pass is the arbiter, not solver internals).

### B8. Determinism (M3-D8)

Sorted-id iteration everywhere (BTreeMap law); GK round-robin = sorted net ids; Dijkstra ties by node index; the only RNG draw is the spec-mandated MWU tie-break stream (ModuleName::Transport / ::Homotopy streams; zero draws is legal — t_seed_pin already protects fingerprints); heat map deterministic by construction (A10); T-DETERMINISM inherits stage1 artifacts + PNG on the mini/FEAS-1 loop. FEAS-1 retarget of the **pinned** t_determinism body: the M1 integrator pre-arranged the board path outside the pinned fn body — if the retarget still touches the pinned body, D-031 ceremony (pins.toml + same-commit DECISIONS) executes at integration.

## 2. Data structures (one-paragraph justifications)

- `Spine { arcs: Vec<SpineArc>, /* per layer */ }`, `SpineArc { hole: HoleId, pts: Vec<Pt> }` — int-nm polylines, exact predicates apply directly; no float geometry stored (Law 3).
- `SpineConsts { g_diff: BTreeMap<(HoleId,HoleId), f64>, g_twist: BTreeMap<HoleId, f64>, g_pair: BTreeMap<(Letter,Letter), f64>, g_min: f64 }` — all values are `Enc.lo` lower bounds (B3); f64 per E.4; provenance (grid vs visgraph, both values) logged per entry.
- `Word` = `SmallVec/Vec<i32>` (nonzero signed generator ids), always reduced; interning deferred to M4 pricing (its consumer) — no speculative memo tables (D-038 spirit).
- `Grid { cells: CSR, kappa: Vec<Nm>, base_len: Vec<f64>, portal: Vec<EdgeRef>, via_edges: …, tri: Triangulation }` — CSR flat arrays (B6); `portal` maps dual edges back to triangulation edges for cut-polyline chaining and for module-4's spine-crossing precomputation (§6.9.1 seam, M4).
- `TransportResult` per E.4 verbatim + additive fields `{ lb_provenance, assumptions: Vec<&'static str> }` (M-STAGE1-NOMINAL, M-VIA-CHARGE, T6-PROVISIONAL surface per §2.13).

## 3. Failure modes enumerated

(1) g constant too large → invalid pruning: killed by B3 direction rule + t_constants_direction. (2) Crossing-parity leak at vertex-on-spine → wrong words: killed by B4 totality rules + pinned battery. (3) LP ray trusted → false certificate: killed by B2 gate + planted-lie test. (4) Star relaxation inflates LB above incumbent (I6 breach at M4): killed by B1 pairwise relaxation. (5) Float load accounting "passes" at κ+1e-9: killed by A5 directed rounding. (6) CDT refinement nontermination on snapped circumcenters: insertion budget + min-edge floor, exhaustion → coarser grid + logged degradation (tightness-only). (7) highs unbuildable on MSVC: adapter + clarabel fallback (B7). (8) Heat map nondeterminism breaking T-DETERMINISM: fixed encoder + structural byte-compare. (9) Stage-1 budget miss: CSR + release-profile measurement; if it still misses, report with data per Part XI, do not bend the gate.

## 4. Records: D-slate (symbolic — integrator assigns numbers after M2's slate), tolerances, gaps

- **M3-D1..M3-D8** as in Part B (+ `png` dep entry; + `ceiling-lp` crate entry with deps rows). **D-007** filled as proposed (the number is pre-reserved by M0). **D-016** amended with the spike outcome. Assumption ids emitted in artifacts/report: `M-STAGE1-NOMINAL` (§6.5.1), `M-VIA-CHARGE` (PROVISIONAL area/width conversion), `T6-CONST-PROVISIONAL` (G-T6-CONST stays open; docstring cites the pending journal constant per §6.5.7).
- Tolerance table: **no new tolerance constants** (GRID_R factors exist; Farkas verification needs no epsilon — directed rounding replaces it; heat-map size is a plain const in cli). Any builder urge to add one is DRIFT-WATCH material.
- Traceability: T3.1 → homotopy/{spine,words,constants} → T-T31 (landed-partial→M5 note), T-HSIG-REDUCE, T-SPINE-DISJOINT; T4.1 → transport/{gk,duals,farkas} → T-GK-*, T-FARKAS-CUT (landed-partial→M6), T-LAMBDA-CS.

## 5. Interfaces (Appendix E.4, deviations recorded in api-map.md)

E.4 rows implemented verbatim modulo the fixed type map: `build_spines`, `compute_constants`, `SpineConsts`, `word_budget`, `reduce/concat/crossings_of`, `transport::gk::solve`, `transport::farkas::extract_cut`. Deviations: TransportResult additive fields (above); `crossings_of` documents the B4 conventions; `word_budget(cost_hi, consts)` floors per §6.4.4. `sketch/pool.rs seed_pool` stays a stub (M4). api_freeze use-tests for every row landed real.

## 6. Build plan (two sessions, M1-shaped)

**Session 1 (foundation + parallel builders)**: foundation shift — `ceiling-lp` crate + HiGHS spike (D-016/D-007 outcome recorded), `png` dep row, fixture generators (`gen_feas1`, `gen_infeas1`, FARKAS-2CH; `compose::write_board` implemented here as first consumer unless M2 landed it — check M2 state first), testkit `arb_holey_board`, D-slate mirrored. Then two worktree builders: **A = homotopy** (spine, words, constants, A1–A4 tests), **B = transport** (CDT/grid/CSR, GK, duals, LB, Farkas, A5–A8/A12 tests) — decoupled because A's primary constants use the vis-graph, not B's grid.
**Session 2 (integrate + close)**: grid↔constants cross-check wiring (SMALLER rule live), stage1 CLI pipeline wiring + artifacts (transport/1 schema lands now, additive-only), heat map, `xtask perf` stage + budget gate on FEAS-1, coverage ratchet (homotopy, transport, lp, fixtures → enforced=85), Tier-A adversarial verify loop, records close (§7.6 UNDECIDED line restamps to M4-M7 — t_report_skeleton re-pin).

## 7. Open questions (batched; none blocks session 1)

1. Multi-free-segment cut demand convention (min-over-assignments proposed) — must match the M6 checker's §6.13.3 evaluation; flag to the M6 designer now.
2. B1's pairwise multi-terminal LB relaxation deviates from a literal "GK ratio" reading of §6.5.3 — judge should ratify (I6 forces something like it).
3. Parallel-M2 seams: did M2 land `compose::write_board`, netmap/rules YAML ingestion, and the PhysicsBox nominal accessor? M3 foundation reconciles; fixtures carry their own YAML if not.
4. "max pitch" in GRID_R_MAX defined as max-over-footprints of min intra-footprint pad spacing — tightness-only, but should be ratified.
5. Base-cost coefficient a_n(w_nominal) semantics (uniform 1.0 + hook proposed) must agree with M4's master objective currency for the root-node-equality gate — flag to the M4 designer.
6. T-GK-LB tightness gates ride the LP-polished duals; raw-GK tightness stays a tracked metric — confirm this satisfies the gate's intent.
7. g_twist slit-vis-graph is the largest implementation risk in module 4; degradation path pre-recorded (B3) — acceptable?

## 8. DRIFT-WATCH / weakest points (pre-audit honesty)

- Tempted to assert T-T31's "increment exactly 2π to 1e-6" against the polygon fixture's computed constant — it cannot hold on int-nm geometry; adapted the letter with the derivation shipped instead of quietly loosening to 1e-3.
- Tempted to let the GK ratio bound be LB_discrete "per the letter" — it trusts the loop; weak-duality evaluation is strictly more honest and testable. Deviation recorded, not hidden (OQ-2).
- Tempted to make T-LAMBDA-CS gate an absolute residual — that would pin a PROVISIONAL rate; monotonicity gates instead.
- Weakest points: (1) slit-domain g_twist machinery — most intricate exact-side code in M3; mitigated by the safe degradation and the polygon-perimeter pin. (2) The Fleischer demand-chunking reading of §6.5.2's loop is an interpretation; behavior-pinning tests (A5/A6/A7) rather than internals-pinning keep a re-reading cheap. (3) FARKAS-2CH's flow-currency infeasibility (1.8 > 1.6) is closer to its geometric margin than FEAS-1-scale boards will be — if GK converges feasibly at scaled load ≤ 1 on it, the stall detector, not the fixture, is wrong: the test asserts certificate emission, which fails loudly. (4) Budget gate on one reference machine only — trend tracking starts now to catch drift.
