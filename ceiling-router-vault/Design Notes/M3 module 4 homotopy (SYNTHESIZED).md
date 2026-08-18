# M3 module 4 homotopy (SYNTHESIZED)

#M3 #law-traceability #law-numerics #law-disk-invariant #law-stopping

Date: 2026-07-12. Judge/synthesis of the three independent M3 proposals. Sources read in full: the 462-line directive, [[Home]], [[Reference/Agent Protocol]], [[Design Notes/M0 skeleton design (SYNTHESIZED)]], [[Design Notes/M1 module 1 exact kernel (SYNTHESIZED)]], [[Sessions/2026-07-12 M1 integration]], [[Audit/M1 round 1 — math]], repo STATE.md/DECISIONS.md/GAPS.md at `0f37b34`, [[Design Notes/M3 proposal — homotopy-first]], [[Design Notes/M3 proposal — transport-first]], [[Design Notes/M3 proposal — test-program-first]].

**This note + [[Design Notes/M3 module 5 transport (SYNTHESIZED)]] + [[Design Notes/M3 fixtures FEAS-1 (SYNTHESIZED)]] are the builder's blueprints** (§15.2: build from these plus the directive alone; copy to repo `docs/design/m3-*.md` at build start). Every open question from all three proposals is RESOLVED here or in the sibling notes — nothing is deferred to the builder.

## 0. Verdict

Scoring (weights: law enforcement 4 > directive fidelity 3 > production 2 > simplicity 1): **test-program-first wins (90)** over transport-first (87.5) and homotopy-first (79).

- test-program-first supplies the spine of the synthesis: the derived test program (T-T31 table, C1–C5, prune boundaries), B1 (LB = weak duality at extracted λ; star never feeds LB), B2 (certificate gate: Farkas finds, geometry licenses), B3 (grid values are ACHIEVED paths ⇒ upper bounds, unsafe alone — the sharpest direction analysis in the panel), B4 (totalized crossing rules), A5 (T-GK-FEAS made a true f64 statement), the heat-map-in-artifacts homing.
- transport-first grafts the module-5 production machinery: float-range table, 4× termination bound, the restricted-LP soundness trap + `t_ray_validation_rejects`, κ direction map, the usage under-estimate lemma, via-charge 2r clamp, θ-sweep, single-inventory PROVISIONAL surfacing, `ceiling-lp` crate shape, `BudgetAccumulator` as an M3 deliverable.
- homotopy-first grafts the module-4 structural centerpiece: **spine arcs as CDT constraint edges** (crossings become combinatorics — the Law-4 closed-invariant move), `word_cost_lb` purity + O(1) incremental accumulator, the exact spine verification belt, the Euler connectivity argument, SPINE_SEP_NM = 1024, arc refusal in `crossings_of`, EPS_GK_MIN, GRID_REFINE_PASS_MAX.

Judge-caught defects fixed in synthesis: (1) test-program's `g_pair[(i,±)][(i,∓)] = g_twist` is wrong-shaped — adjacent inverses never occur in reduced words (homotopy-first's unreachable-assert adopted); (2) test-program's FARKAS-2CH flow arithmetic assumed usage = w+s, which contradicts the under-estimate lemma — fixture re-derived at s(SIG,SIG) = 300k (fixtures note §3); (3) test-program's QFN ring ±1.95 mm contradicts Appendix G's normative pad-3 literal `(at -1.75 0.25 90)` — ring is ±1.75 (fixtures note §1); (4) homotopy-first's 4096-gon "deficit 9.8e-8" omits snap noise (n·1.414 nm ≈ 9e-5 relative — dominates); 64-gon + derived bands adopted; (5) homotopy-first's K-corridor funnel refinement produces UPPER bounds (wrong direction) — rejected, and its proposed gap G-M3-GLB **dissolves** under §5's certified-LB construction (no new gap is opened).

**D-numbering**: repo high-water is D-060; M2 is in flight and will claim the next block. The M3 slate below is symbolic (`D-M3-01..14`, split across the three notes); the M3 foundation shift assigns final consecutive numbers after the then-current DECISIONS.md high-water mark. D-007 (reserved) is FILLED at M3; D-016 and D-017 are AMENDED with their execution outcomes.

## 1. Scope, gates, standing dependencies

Module 4 (§6.4 entire, licensed by T3.1 §2.7) in `ceiling-homotopy` {spine, words, constants}. M3 gates owned by this note: **T-T31, T-HSIG-REDUCE, T-SPINE-DISJOINT**. Standing facts:

- D-041: coords gated 2^29 post-centering; `orient` proven to 2^61, `in_circle` to 2^29·1.8; `dist2_*_cmp` is the primary exact API; `seg_intersects` has Overlap (D-043); `sqrt_enclosure`/`atan2_enclosure`/`tangent_geometry`/`Enc` live. Cocircular CDT ties lexicographic-by-Id are promised to M3 by the M1 kernel note.
- M2 builds in parallel: consume ONLY Appendix E.3 (`compile_boxes -> Stage0Result`, `PhysicsBox{w_min,w_max,..}` in `core::model`) — never M2 internals. Module 4 does not consume physics at all.
- `core::model` needs the via-exclusion home (additive) at M3 foundation (M1 handoff item) — transport note owns it.
- No petgraph in hot paths; BTreeMap law; `ModuleName` gains `Homotopy`, `Transport` (t_seed_pin additivity).

## 2. Licensing theorem restated (§0.3)

**T3.1 [proven, tight]**: for ANY pairwise-disjoint simple arcs σ_i (outer boundary → hole i, per layer), with g_diff(i,j) = dist_D(σ_i,σ_j) and g_twist(i) = bank-to-bank distance in D cut along σ_i: every representative of class h has length ≥ g_min·(‖h‖−1), and (sharper, mandatory for pricing) ≥ Σ_k g_pair(letter_k, letter_{k+1}) over the reduced word — valid on every PREFIX of a lifted search path (tile-tree argument applies to partial paths). Correctness never depends on spine choice or tautness.

**Direction doctrine (the module's central invariant, shipped verbatim as the `SpineConsts` doc comment):** *every g consumed by pruning must lower-bound the true distance for the chosen spine; smaller is always safe (weaker pruning); zero disables pruning without unsoundness; a g above truth is a silent P2 breach.* What T3.1 forbids: consuming any value not certified ≤ truth.

## 3. Construction order and the module-9 seam (D-M3-06)

Order per layer: **(1) spines (visibility-based, grid-independent) → (2) corridor CDT built WITH the spine polylines inserted as labeled constraint edges (transport note §3) → (3) constants (vis-LB engine here + grid cross-check on that CDT).**

Rationale (homotopy-first's centerpiece, adopted): §6.9.1 requires every dual edge to know which spine arcs its portal crosses. With σ_i as constraint chains, "portal crosses σ_i" is pure combinatorics: a dual step crosses σ_i iff the shared primal edge is a sub-edge of σ_i (labels survive lattice-point splitting); the sign is ONE exact `orient(σ-direction, triangle-side)` evaluated at grid build. Zero geometric predicates in the pricing hot path (M4); g_twist bank-cutting is combinatorial (sever σ_i-labeled dual edges, classify seed cells by the same stored sign). Spines are handed to `transport::grid::build` as plain labeled geometry (`&[(SpineId, Polyline)]`) — no transport→homotopy import (no cycle).

## 4. Spine construction (§6.4.1) — exact, dependency-free, verified

- **Nodes are existing boundary vertices only.** Hole anchor = lexicographically least (x, then y) boundary vertex of hole i (exact int compare). Outer anchors = the outline ring vertex nearest each arc-length quantile position (NOT snapped interpolated points — a snapped point is generally off the int segment and would create CDT T-junctions). Both spine endpoints are therefore pre-existing CDT vertices; no boundary splits, no T-junctions.
- **Visibility graph without any boolean/offset stack** (judge synthesis; executes D-017 as "no advisory boolean dep needed at M3"): nodes = all obstacle/outline vertices + anchors. Candidate edge (u,v) admitted iff (a) vs every obstacle/outline edge: `seg_intersects` ∈ {Disjoint, Touch at a shared endpoint u/v}; (b) not interior to any obstacle: point-in-polygon of the doubled midpoint 2m = u+v (an INT point) against the polygon scaled ×2 — exact winding, no rationals; (c) vs every previously chosen σ_1..σ_{i−1} segment: `dist2_ss_cmp(seg(u,v), σ_seg, SPINE_SEP_NM²) == Greater` (strict clearance replaces homotopy-first's Minkowski inflation — same guarantee, no snapping, no i_overlay).
- **Sequential Dijkstra** in hole-Id order, f64 `.hi` weights, (dist, node-id) tie-break. σ_i = shortest admitted path anchor_outer → anchor_hole.
- **Retry ladder** on construction failure (no path): SPINE_SEP_NM → SEP/4 → 0, each retry logged via `warn_degraded(§6.4.1)`; at 0 only obstacle tests remain and the belt (below) still enforces strict disjointness; final failure → `Outcome::Unknown{reason: "spine construction failed for hole <id>", ..}` (honest stopping; never a forced invalid spine).
- **Connectivity invariant** (doc + debug-assert): cutting a connected genus-0 domain along an arc joining two distinct boundary components keeps it connected (Euler count); each σ_i joins the merged outer component to a fresh hole, so later anchors stay reachable — an unreachable anchor at full SEP=0 is InternalError material only if the domain itself was connected (else Unknown).
- **Exact verification belt, build-time** (not just test-time; every instance self-proving): across distinct σ_i, σ_j all segment pairs `Disjoint` (not even Touch); within σ_i consecutive segments Touch exactly at the shared endpoint, non-consecutive Disjoint; endpoints exactly on their boundary rings (they are ring vertices — identity check); interior vertices strictly inside free space. Violation → InternalError with repro dump.
- **Quality pass (letter-adapted, recorded):** 20 fixed candidate outer-anchor assignments (quantile-offset rotations), scored by the CHEAP exact proxy min-pairwise plane distance `min_{i≠j} sqrt_enclosure(min dist2_ss(σ_i, σ_j)).lo` (the full-metric score needs the grid, which needs the spines — circular; proxy is constants-flavored and correctness is never at stake per T3.1). Deterministic argmax, lexicographic tie-break. Full-metric scoring = recorded M5 quality upgrade.

## 5. Constants (§6.4.2) — certified lower bounds; the SMALLER rule satisfied verbatim (D-M3-07)

**Two engines per the letter; the published value is `min(grid_value, vis_lb).lo`.**

1. **Vis-LB engine (primary, certified).** Graph: nodes = obstacle/outline vertices + σ_i, σ_j vertices; hop weights = `sqrt_enclosure(dist2_pp).lo`; terminal hops from any node v to an arc = `sqrt_enclosure(min-over-segments dist2_ps(v, σ_seg)).lo` (PLANE distance — ignores intervening obstacles); direct term `sqrt_enclosure(dist2_ss(σ_i, σ_j)).lo` when finite; visibility tests PERMISSIVE (admit unless provably interior-crossing by exact `seg_intersects`/side rules).
   **Soundness lemma (ships as a code comment + test):** every free-space geodesic between the two arcs decomposes into hops through obstacle vertices plus terminal contacts, and each hop's true length ≥ our weight (`.lo` of the straight distance ≤ any subpath); admitting EXTRA edges or under-weighting any hop only lowers the graph minimum. Hence graph-min ≤ dist_D(σ_i, σ_j) — a certified lower bound, unconditionally. Errors in visibility filtering are safe iff permissive: rejecting a true geodesic edge could raise the min above truth, so rejection requires an exact proof of crossing.
2. **g_twist(i) — slit-domain vis-LB.** Same graph in D cut along σ_i: σ_i's vertices duplicated into L/R bank copies; an edge is REJECTED only if provably crossing σ_i (strict `Cross`, or a Touch/Overlap run resolved to a strict side change by §7's rule); bank-node edges admitted only on the matching side by the exact wedge test (ambiguity → admit — permissive under-estimates, safe, because cutting only lengthens true distances). Sources = L-bank copies (offset 0 + plane-distance terminal hops), targets = R-bank. Tightness anchor: on the T-T31 polygon the LB path walks the hole vertices — exactly the perimeter.
3. **Grid value (reported per the letter; diagnostic).** Multi-source Dijkstra on the corridor CSR (transport note §4) seeded from σ_i-labeled cells (offset 0), centroid-distance weights, read at σ_j's cells; g_twist analogue on the bank-cut dual graph (§3 labels). This is an ACHIEVED-path-flavored value with endpoint offsets — no certified direction claimed for it.
4. **Publication rule:** `min(grid, vis_lb).lo`. Soundness is unconditional: min(anything, certified-LB) ≤ certified-LB ≤ truth. The letter ("report both; the SMALLER is used") is satisfied verbatim; in practice min selects vis_lb. `t_constants_direction` asserts vis_lb ≤ grid + enc-slack as a TIGHTNESS diagnostic (advisory).
5. **Degradation (pre-recorded):** if the slit machinery slips schedule, drop g_twist(i) to 0 (that letter-pair contributes no pruning — safe; FRONTIER_MAX is the R4 backstop). NEVER ship the zero-radius-funnel value (it is an upper bound — rejected design). 
6. **M5 obligation (traceability row + STATE NEXT):** module 10's funnel refines constants toward exact geodesics; differential test `funnel(corridor, radii ≡ 0) ≥ vis_lb` and tightening measured. `SpineConsts` stores Enc provenance per entry (grid, vis, published) so the upgrade is a value tightening, not an interface change.

**No new gap is opened** (homotopy-first's G-M3-GLB dissolves: the published values are certified LBs by construction).

## 6. g_pair table, word budget, accumulator (§6.4.4, module 9's contract)

- Letters = signed generators per hole per layer. Table entries: `(i,s)→(j,t), i≠j` = g_diff(i,j) (sign-independent v1; signed sharpening recorded as future refinement); `(i,s)→(i,s)` = g_twist(i); `(i,s)→(i,−s)` **unreachable in reduced words** (adjacent inverses cancel — debug-assert, never a table entry); cross-layer transition (via splice) contributes 0 (sound, documented). `g_min` = min over all g_diff ∪ g_twist; `word_budget(cost_hi, c) = floor(cost_hi / g_min) + 1` (E.4 verbatim).
- **`word_cost_lb` is a pure function of the reduced word** (homotopy-first; load-bearing for M4 state merging — two paths reaching the same (cell, layer, word) must share one bound): `word_cost_lb(w) = Σ_k g_pair(w_k, w_{k+1})`; O(1) incremental under append-and-reduce (append g to …ab: no cancel → += g_pair(b,g); cancel → −= g_pair(a,b)).
- Licensed inequality (docstring, traceable to T3.1's tile-tree prefix argument): *the geometric length of any partial path whose current reduced word is w is ≥ word_cost_lb(w).* Honest role statement: value = (a) pruning at state GENERATION before heap churn, (b) the theorem-backed finiteness license (V3 word-truncation leg; R4 frontier control). Currency: M4 prunes when `a_min(net)·word_cost_lb(w′) > remaining budget`, a_min = downward-rounded minimum per-length cost (v1: 1.0 per the transport note's currency contract) — smaller a_min ⇒ weaker prune ⇒ safe.
- `BudgetAccumulator` (transport-first's E.4-adjacent object) ships as a thin wrapper over `word_cost_lb`: `new(consts, budget_hi)`, `push(letter) -> Alive|Pruned`; tests pin wrapper ≡ pure fn, so M4 consumes and never re-derives.

## 7. Word algebra and `crossings_of` (§6.4.3) — exact and total (D-M3-08)

- `Word` = `Vec<i32>` (nonzero; sign = direction, |v| = generator index+1), ALWAYS stored reduced; `reduce` = single stack pass, idempotent, the only mutation (I5 debug-asserted); `concat` = append-and-reduce; `inv` = reverse-negate.
- **`crossings_of(pl, spine) -> Word`, Seg-only polylines, exact.** Pinned convention (self-consistent; anchored by `t_word_crossings`, not prose): σ oriented boundary→hole; side(p) = sign(orient(σa, σb, p)) with +1 = left of travel; **points exactly on the line classify as side 0 and are absorbed into contact runs**; a maximal run of 0-side contact (single Touch, vertex incidence, or collinear Overlap — all classified by exact `seg_intersects`) contributes exactly one letter iff the last strict side before the run differs from the first strict side after it: − → + emits +g, + → − emits −g; same-side runs contribute nothing. Side at a spine interior vertex uses the standard convex/reflex double-orient wedge test. Chain-internal double counting prevented by the run rule itself (runs are maximal along the path, spanning segment boundaries). Overlap is LEGAL input (grid/injected paths can co-line with spine chords), not InternalError.
- Spine-tip contact (path rounding σ's endpoint): σ endpoints are boundary vertices; free-space paths cannot round them through copper — debug-assert; if hit on a legal input, the run rule still yields a defined answer (endpoints terminate runs on the outer side).
- One shared side-rule implementation serves `crossings_of`, the slit-domain bank filters (§5.2), and the grid bank classification (§3) — a single place to be wrong, tested three ways.
- **Arc-bearing polylines refused** (`Fail::Internal`): no v1 consumer feeds arcs (Stage-2 buckets are grid polylines; pricing words are combinatorial; realizer words are carried by construction). NEVER chord-approximate (a chord can cross differently — silent wrong word). Homotopy-first's fully-int exact arc-crossing design (circle parity via dist2 vs r², sector membership via sign(a + b√D) rationalization) is ARCHIVED in the D-entry; building it requires a named consumer + D-entry.

## 8. Public interface (freezes at M3 close; api-map rows per D-038)

```rust
// homotopy::spine
pub fn build_spines(board: &Board) -> Result<Outcome<BTreeMap<Layer, Spine>>, Fail>;
pub struct Spine { pub arcs: Vec<SpineArc> }                  // per layer
pub struct SpineArc { pub hole: HoleId, pub pts: Vec<Pt> }    // int-nm polyline, simple
// homotopy::constants
pub fn compute_constants(spine: &Spine, board: &Board, grid: &Grid, layer: Layer) -> SpineConsts;
pub struct SpineConsts {                                       // E.4 + additive provenance
    pub g_diff: BTreeMap<(HoleId,HoleId), f64>,                // published .lo values
    pub g_twist: BTreeMap<HoleId, f64>,
    pub g_pair: BTreeMap<(Letter,Letter), f64>,
    pub g_min: f64,
    pub provenance: BTreeMap<ConstKey, GProvenance>,           // {grid: Enc, vis_lb: Enc, published: f64}
}
pub fn word_budget(cost_hi: f64, c: &SpineConsts) -> u32;      // floor(U/g_min)+1
pub fn word_cost_lb(w: &Word, c: &SpineConsts) -> f64;         // pure
pub fn step_cost_lb(sum: f64, w: &Word, letter: Letter, c: &SpineConsts) -> f64; // O(1)
pub struct BudgetAccumulator;  // new(&SpineConsts, budget_hi) / push(Letter) -> Alive|Pruned
// homotopy::words
pub fn reduce(w: &Word) -> Word;
pub fn concat(a: &Word, b: &Word) -> Word;
pub fn inv(w: &Word) -> Word;                                  // additive E deviation
pub fn crossings_of(pl: &Polyline, spine: &Spine) -> Result<Word, Fail>;  // Seg-only; arcs -> Internal
```

Deviations recorded in api-map: `compute_constants` gains `&Grid` (the §6.4.2 grid reuse made explicit); `SpineConsts.provenance` additive; `build_spines` returns `Outcome` (honest Unknown); `inv`, `word_cost_lb`, `step_cost_lb`, `BudgetAccumulator` additive; `crossings_of` fallible (arc refusal).

## 9. Data structures (one-paragraph justifications)

- `SpineArc.pts: Vec<Pt>` int-nm — exact predicates apply directly; vertices are boundary vertices only (§4), so CDT constraint insertion needs no new points (Law 3: no float geometry stored).
- `SpineConsts` maps are BTreeMap (determinism law); values f64 published `.lo` with Enc provenance — budgets consume one field, the type cannot leak a UB into pruning (transport-first's "type-level SMALLER rule").
- `Word = Vec<i32>` reduced-always — allocation-light; interning is module 9's business at M4 (no speculative memo tables, D-038 spirit).
- Vis-graph adjacency built as sorted edge lists over vertex indices (u32) — O(V²) admission tests are exact and bbox-pruned; no petgraph.

## 10. Complete test list (write before implementation, §0.3)

- **T-T31 (`t_t31`)** — three legs, none vacuous (per-proposal convergence, judge-pinned):
  **Leg 1 (belt helper; the 1e-6 letter lives here):** `belt_length(d, r, k) -> Enc` in homotopy (tangent chords via `tangent_geometry` exact t², wraps via `atan2_enclosure` + PI_ENC, arc terms r·φ outward-rounded), true disk r = 1e6 nm, terminals (±3e6, 0). Pinned: t² = 9e12 − 1e12 = **8 000 000 000 000 nm² exactly** (int identity); L(k)·1e-6 table for k=1..6: {9.478120721990416, 15.761306029170003, 22.044491336349587, 28.327676643529173, 34.610861950708770, 40.894047257888350} (2√8 = 5.656854249492380, 2·arccos(1/3) = 2.4619188346815494); assert helper ∋ table to **1e-6** (achieves ~1e-12); increments L(k+1)−L(k) = 2π·1e6 nm to 1e-6; bound L(k) ≥ 2π(k−1)·1e6 with uniform slack ≈ 9.4781207e6 (assert slack > 9.4e6 — R14 transcription tripwire).
  **Leg 2 (accumulator):** SpineConsts with g_twist from leg 3's fixture; word g^k charge = (k−1)·g_twist_used exactly (same-letter pairs); `word_budget(L(6)·1e6, c)` = **7**; prune boundary at budget L(1)·1e6 + 1e3: g² alive (charge = g_twist_used ≈ 6.28e6 ≤ 9.478e6), g³ pruned (2·g_twist_used ≈ 12.56e6 > 9.478e6) — booleans robust to the polygon deficit; `BudgetAccumulator ≡ word_cost_lb` on 100 random words.
  **Leg 3 (generic engine; micro-fixture §6.4.4):** 64-gon hole r = 1e6 nm at origin (vertices rounded), far-side ray spine INJECTED via `Spine::from_arcs` test constructor + full belt validation; P₆₄ = Σ `sqrt_enclosure(dist2_pp)` over hull edges (own exact value). Assert: vis-LB g_twist == P₆₄ within **1e-6 relative of the fixture's own exact perimeter**; grid g_twist ∈ [P₆₄.lo·(1 − ε_portal), 1.02·2πr] with ε_portal DERIVED from grid resolution (bands derived, not tuned); P₆₄ ∈ 2πr·[1 − (π/64)²/6 − 64·1.415/(2π·1e6), 1] (deficit + snap-noise band, derivation in the test doc — M1 sag-term precedent). Traceability: **landed-partial; geometric-geodesic half completes M5** (T-ROUNDTRIP precedent).
- **T-HSIG-REDUCE (`t_hsig_reduce`)** — proptest (strategy: signed generators ±1..±8, length 0..64, 30% inverse-bias; committed persistence, Direct path per the M1 lesson): reduce idempotent; reduce(concat(a,b)) == reduce(concat(reduce a, reduce b)); w·inv(w) → ε both sides; associativity metamorphic; output never contains adjacent x·x⁻¹; `crossings_of(reverse pl) == inv(crossings_of pl)`; collinear-vertex insertion invariance (subdivide any segment at an exact lattice point → word unchanged).
- **T-SPINE-DISJOINT (`t_spine_disjoint`)** — deterministic loop over 50 fixed sub-seeds of the Homotopy stream (CI-stable), boards from testkit `arb_holey_board` (rect outline 10–50 mm, 1–6 convex holes 3–12 vertices non-overlapping, 0–8 pads, in the 2^29 gate): build_spines then re-run the full exact belt IN-TEST (independent of the build-time belt); endpoints-on-boundary via vertex identity; determinism (same board → byte-identical spines). A separate generative proptest with committed persistence runs unbounded.
- **`t_word_crossings`** — pinned battery: straight under-path vs far-side spine → ε; over-path → ±g (sign pinned by the §7 convention); loop → g²; path vertex exactly ON σ interior (crossing and grazing variants); collinear slide-along entering/leaving same side → no letter, opposite sides → one letter; run across a spine interior vertex (convex and reflex wedges); crossing exactly AT a σ vertex; arc-bearing polyline → Fail::Internal. Proptest: O4 metamorphic (90° rotations preserve words), subdivision invariance.
- **`t_constants_direction`** — 10 seeded boards: published == min(grid, vis).lo; vis_lb ≤ grid + enc-slack (diagnostic); on an obstacle-free two-hole board vis_lb == exact hull gap `sqrt_enclosure(dist2_ss).lo` (pinned); provenance recorded per entry.
- **`t_gtwist_slit`** — planted Touch/Overlap side cases for the bank filters (path/edge collinear with σ; wedge at reflex σ vertex); 64-gon fixture LB == perimeter; permissiveness probe: an ambiguous filter case must ADMIT (value can only drop — asserted by comparing against the strict-filter variant).
- **`t_spine_quality`** — quality pass improves-or-preserves the proxy score on a fixture with a deliberately bad default anchor; argmax deterministic.
- **`t_gpair_table`** — two-hole fixture: (i,·)→(j,·) = g_diff; (i,s)→(i,s) = g_twist; **(i,s)→(i,−s) absent + debug-assert fires on synthetic query**; cross-layer = 0; g_min = table min; `word_cost_lb` = Σ lookups pinned on 4 words incl. a cancellation (O(1) incremental == recompute).
- **`t_budget_arith`** — W(U) at boundaries U = m·g_min ± ulp; accumulator-dominates-global-W on random words (per-transition Σ ≥ (‖w‖−1)·g_min).

Failure modes table (enumerated per §0.3): unreachable anchor (Euler-violating) → InternalError; narrow-neck construction failure → retry ladder → Unknown; grazing at SEP=0 → belt → Unknown; ambiguous side filter → admit (safe); f64 tie in quality argmax → lexicographic; arc input → Internal; non-simple hole input → InternalError (ingest guarantees simple rings).

## 11. D-slate (module-4-owned; final numbers at foundation) + tolerances

- **D-M3-06** Spine-as-CDT-constraint-edges + combinatorial letters; anchors = existing boundary vertices (nearest-to-quantile adaptation recorded); strict-clearance visibility construction (no boolean/offset dep — D-017 amended: "no advisory boolean stack needed at M3; reopen at M5 realize if needed"); SPINE_SEP_NM = 1024 with retry ladder {1024, 256, 0} → Unknown; build-time exact belt; Euler connectivity note; quality-pass proxy score.
- **D-M3-07** g-constants direction policy: published = min(grid, vis-LB).lo; vis-LB certified by the permissive-visibility + .lo-weights lemma; slit-domain g_twist with permissive side filters; degradation g_twist → 0; M5 funnel differential obligation; `word_cost_lb` purity + O(1) incremental + BudgetAccumulator wrapper; g_pair inverse-adjacency unreachable; cross-layer 0; NO new gap (G-M3-GLB proposal dissolved).
- **D-M3-08** `crossings_of` Seg-only exact contact-run rule (pinned convention §7); Overlap legal; arc refusal with archived exact arc-crossing design (consumer + D-entry gate to build).
- Tolerance additions (Consumed-by + Safe-direction lines; doc gate enforces): `SPINE_SEP_NM = Nm(1024)` (§6.4.1; affects construction success and constant quality only — larger separation can only increase g_diff; T3.1 holds for any disjoint spine).
- deps.toml: `homotopy → {core, run, transport}` (grid reuse per §6.4.2; Part XII homes grid in transport; no cycle — same-commit D-entry per D-006). Coverage: homotopy → enforced = 85 at M3 close. Traceability: T3.1 rows → T-T31 (landed-partial), T-HSIG-REDUCE, T-SPINE-DISJOINT; T-PRICE-BUDGET listed planned-M4 consuming `word_cost_lb`.

## 12. Ordered build plan (builder A, session 1; integration in session 2)

1. `words.rs`: Word/reduce/concat/inv + shared side-rule skeleton → T-HSIG-REDUCE core laws.
2. `spine.rs`: vis-graph admission tests + sequential construction + belt + retry ladder + quality proxy → T-SPINE-DISJOINT, t_spine_quality.
3. `crossings_of` on the shared side rule → t_word_crossings.
4. `constants.rs`: vis-LB engine (plain + slit) + g_pair + word_cost_lb/accumulator + belt_length helper → T-T31 legs 1–2, t_gpair_table, t_gtwist_slit, t_budget_arith, t_constants_direction (vis half).
5. Integration (session 2, after transport's grid): grid cross-check values + published min + T-T31 leg 3 + per-portal letter labels wired (transport note §3–4); api-map rows M3-real + api_freeze use-tests; traceability rows landed.

## 13. Weakest points (pre-audit honesty)

1. The slit-domain bank filters are the most intricate exact-side code in module 4; mitigations: permissive-direction safety (errors only lose tightness), one shared side-rule implementation, the 64-gon perimeter pin, and the pre-recorded g_twist → 0 degradation.
2. Vis-graph tightness on many-vertex boards is O(V²·E) build cost — fine at FEAS-1 scale (~400 vertices/layer); a pathological board would slow constants, not break them; measure and report at close.
3. The proxy quality score can pick a spine with poor g_twist (it only sees pairwise separation) — correctness unaffected; recorded as the M5 quality upgrade with the full-metric score.
