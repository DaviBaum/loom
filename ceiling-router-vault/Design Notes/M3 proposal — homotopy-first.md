# M3 proposal — homotopy-first

#M3 #law-traceability #law-checker #law-numerics #law-stopping

Date: 2026-07-12. One of three INDEPENDENT M3 designers (other proposals not read, per panel protocol).
Lens: module 4 owned deeply — spine disjointness by construction, constants with the lower-bound
direction rule, word algebra exactness, the per-transition T3.1 budget accumulator that module 9
consumes; module 5 at interface level with its hard problems settled.

Sources read in full: the 462-line directive (all pages), [[Home]], [[Reference/Agent Protocol]],
[[Design Notes/M0 skeleton design (SYNTHESIZED)]], [[Design Notes/M1 module 1 exact kernel (SYNTHESIZED)]]
(interface + D-041 domains), [[Design Notes/M1 module 2 kicad io (SYNTHESIZED)]] (emitter seams only),
[[Sessions/2026-07-12 M1 foundation]], [[Sessions/2026-07-12 M1 integration]],
[[Decisions/P-001 hybrid rigor mode for Wednesday deadline]]. Repo NOT touched (design only).

---

## 0. Scope, gates, standing dependencies

M3 = Part XI modules 4–5, two sessions. Gate: **T-T31, T-HSIG-REDUCE, T-SPINE-DISJOINT, T-GK-FEAS,
T-GK-LB, T-FARKAS-CUT, T-LAMBDA-CS green; FEAS-1 Stage 1 < 5 s; λ heat-map PNG committed to docs.**
Also in scope: FEAS-1 generator (§8.3 recipe through the module-2 emitter), D-016 LP-stack execution
(the G-HIGHS-RAY spike never ran in M1 — it runs FIRST in M3), D-007 resolution.

Standing facts this design builds on (from M0/M1 records):

- Rust workspace; crates `ceiling-homotopy` {spine, words, constants}, `ceiling-transport`
  {grid, gk, duals, farkas}, `ceiling-fixtures`. No petgraph in hot paths (Part X); BTreeMap-only;
  seed streams via `run::seed` `ModuleName` closed enum (gains `Homotopy`, `Transport`;
  t_seed_pin proves non-perturbation).
- D-041: coords gated at 2^29 post-centering; `in_circle` proven i128 to 2^29·1.8; `orient` to 2^61;
  `dist2_*_cmp` is the primary exact comparison API; `sqrt_enclosure`/`atan2_enclosure`/`Enc` exist.
  CDT cocircular tie-break "lexicographic-by-Id" is already promised to M3 by the M1 kernel note.
- M2 physics is building in parallel: design ONLY against Appendix E.3 (`compile_boxes → Stage0Result`,
  `PhysicsBox{w_min,w_max}`) and the physics_boxes artifact. Never against M2 internals.
- `io-kicad::compose::write_board(&Board,&[Net]) -> Vec<u8>` is D-050-reserved for "fixture
  generators (M2/M3)" — check at M3 start whether M2 landed it; else M3 implements it.
- `core::model` needs the via-exclusion home (additive) before transport consumes
  `BoardBundle.keepouts` (M1 integration note) — an M3 foundation task.
- t_determinism retargets mini → FEAS-1 at M3; the PINNED body moves ⇒ pins.toml + DECISIONS
  same-commit (D-031 ceremony).

---

## 1. Licensing theorems, restated (§0.3 derivation pass)

**T3.1 (§2.7, [proven], licenses module 4).** For ANY choice of pairwise-disjoint simple arcs σ_i
(outer boundary → hole i, per layer): with g_diff(i,j) = dist_D(σ_i, σ_j) and g_twist(i) =
bank-to-bank distance in D cut along σ_i, every representative of class h satisfies
len ≥ g_min·(‖h‖−1), and — the sharper, mandatory form — len ≥ Σ_k g(letter_k, letter_{k+1}) over the
REDUCED word's consecutive letter pairs. The covering-space proof (tree of tiles) needs no spine
tautness: to realize reduced word w the path must cross the lifts of the spine in the reduced order,
and between consecutive lift crossings it travels at least the corresponding g. Two consequences I
lean on hard: (a) the per-transition sum is a valid lower bound on the length of the path traveled
SO FAR at any prefix state of the lifted search (same tile-tree argument on the partial path), which
is what makes the module-9 accumulator a state-generation prune and the R4 frontier control;
(b) constants that UNDER-estimate the true dist values keep the inequality valid — g = 0 degrades to
no pruning, never to unsoundness. **The safe direction for every g is DOWN.** What T3.1 forbids:
using any g value not certified ≤ the true distance for the chosen spine (over-estimated g prunes
words that may carry the optimum — a silent P2 breach).

**T-T31 anchor (§2.7).** Disk hole r=1, terminals at d=3, far-side spine: L(k) = 2√8 +
(2πk − 2·arccos(1/3)); bound 2π(k−1) holds for all k; per-letter increment exactly 2π = g_twist.

**T4.1 (§2.8, [proven], licenses module 5).** The discrete layered multicommodity LP has a dual
(u_n, λ ≥ 0); optimal flows ride λ-inflated shortest paths (CS); infeasibility ⟺ Farkas ray with
Σ_n[u_n(t)−u_n(s)] > κᵀλ and all λ-inflated reduced edge lengths ≥ 0; verification is a linear pass.
Weak duality gives more than the spec asks: ANY λ ≥ 0 certifies LB = Σ_n dem_n·dist_{c+λ}(s_n,t_n) − κᵀλ.
I make this the LB doctrine (§5.4) — the emitted LB never leans on GK convergence claims.

**T6/T8 (§2.12, [proven-sketch]).** Affect only tightness/rate; LB_certified = LB_discrete − loss with
the §6.5.3 conservative constant, PROVISIONAL-labeled (gap G-T6-CONST already seeded at M0).

**T2.2-N (§2.4).** Soundness of every cut certificate = direct measurement, checker-side (M6). M3's
Farkas emission must therefore only CLAIM what direct measurement will confirm (§5.5, §5.6).

---

## 2. Module 4 — spine & homotopy engine (deep design)

### 2.1 Free space, holes, ordering of construction

Per layer: obstacle set = typed obstacles of `core::model` (PadObstacles of all nets, keepouts on the
layer, edge margin). Union via the D-017 advisory boolean stack (i_overlay), snapped per §7.2, then
exact re-validation (simple rings, orientation, no self-intersection via `seg_intersects`).
Holes = union components interior to the outline, **sorted by content-hash Id** (§3.2) — this order
governs everything downstream (anchor choice, sequential insertion, generator indices).

**Construction order (a deliberate inversion that dissolves a degeneracy class):**
1. spines (visibility graph — grid-independent),
2. corridor CDT **with the spine polylines inserted as constraint edges**,
3. constants (multi-source Dijkstra on that grid + funnel refinement).

Rationale: §6.9.1 requires "each dual edge knows which spine arcs its portal crosses, precomputed by
module 4". If the spine is generic geometry, spine segments run between obstacle vertices — which ARE
CDT vertices — so spine-vs-portal incidence would be pervasively degenerate (collinear overlaps,
endpoint contacts) and every crossing test becomes a symbolic-perturbation case. Making σ_i a chain of
CDT **constraint edges** turns "portal crosses σ_i" into pure combinatorics: a dual step T→T′ crosses
σ_i iff the shared primal edge is σ_i-labeled; the SIGN is orient(σ-direction, T-side) — one exact
`orient` on int coordinates, evaluated once at grid build. Zero geometric degeneracy in the hot path,
exactness for free, and g_twist's "duplicate the crossing cells into banks" becomes: forbid dual edges
through σ_i-labeled primal edges and split seed cells by side. The generic `crossings_of(polyline)`
(E.4-frozen) is still implemented in full (§2.5) for arbitrary query paths and tests; the pipeline's
words are combinatorial.

### 2.2 Spine construction (§6.4.1) — disjoint by construction, verified exactly

- **Anchors.** Hole anchor = leftmost-lowest boundary vertex (exact lexicographic (x,y) min — int).
  Outer anchors = arc-length quantile points of the outline ring, snapped to int on the ring
  (round-half-even along the carrying segment), spaced ≥ 4·SPINE_SEP_NM apart (assert).
- **Sequential shortest paths.** Process holes in Id order. For hole i: visibility graph over the
  free space with (a) all obstacles and (b) all previously chosen σ_1..σ_{i−1} **inflated by
  SPINE_SEP_NM = Nm(1024)** (advisory Minkowski, snapped outward, exactness-revalidated). Nodes =
  inflated-polygon vertices + the two stub points; edges = mutually visible pairs (exact
  `seg_intersects` vs every inflated edge; Disjoint or adjacent-endpoint Touch only); weights f64
  lengths; Dijkstra with (dist, node-id) tie-break. σ_i = [anchor_i → its offset image] + visibility
  path + [outer offset image → outer anchor]. Why inflation and not raw obstacles: shortest paths in
  the raw domain graze prior-spine vertices — "disjoint" would fail at exactly the points the search
  prefers. Inflation buys strict separation by construction; the cost is only smaller constants
  (safe direction: down).
- **Connectivity invariant** (documented, debug-asserted): cutting a connected genus-0 domain along
  an arc joining two DIFFERENT boundary components keeps it connected (Euler count); each σ_i joins
  the (merged) outer component to a fresh hole component, so every later anchor stays reachable.
  Unreachable anchor ⇒ InternalError with repro dump (it means the union/inflation stack lied).
- **Exact verification belt** (build-time, not just test-time): all segment pairs across distinct
  σ_i, σ_j must be `Disjoint` (exact), each σ_i simple (self-pairs: Disjoint or adjacent-Touch),
  endpoints exactly on their boundary rings. Violation = InternalError. Disjointness is *by
  construction*, and *proved per instance* anyway — the Session-B lesson applied to my own code.
- **Quality pass.** 20 candidate outer-anchor assignments (fixed enumeration: quantile offset
  rotations), scored by min(g_diff, g_twist) at GRID resolution only (cheap); winner gets the one
  continuous refinement. Deterministic argmax with lexicographic tie-break. Correctness never at
  stake (T3.1 holds for any disjoint spine).

### 2.3 Constants (§6.4.2) — the lower-bound direction rule, made honest

Per spine i: one multi-source Dijkstra on the corridor grid (CSR, §5.2) seeded from all cells incident
to σ_i's constraint edges (seed offset 0). g_diff(i,j) reads the arrival value at σ_j's cells;
g_twist(i) is the same run on the σ_i-cut graph (dual edges through σ_i removed; seeds = left-bank
cells; targets = right-bank cells of the SAME constraint edges).

For each value, extract the predecessor corridor (triangle sequence) and refine: **zero-radius
classical funnel** through the corridor (private helper `constants::refine_corridor`, ~150 lines).
This is NOT module 10's funnel (which lands M5 with clearance arcs and T1 gradients); it is the
textbook polyline funnel, and the M5 builder inherits a differential test obligation:
`fiber::funnel::taut(corridor, radii ≡ 0)` must reproduce it (noted for the M5 design note).
Endpoints: slide along the seed/target constraint edges by golden-section on f64 (any achieved value
is an upper bound; sliding only tightens downward — safe).

**Direction analysis (the part the spec compresses into one clause).** Both the grid value and the
funnel value are lengths of ACHIEVED paths, i.e. upper bounds on the true dist_D; the funnel value is
exact *within its corridor*. The residual risk is corridor miss: the true geodesic may thread a
corridor the grid Dijkstra did not rank first. The spec's rule "the SMALLER is used" is necessary but
not by itself a certification. My resolution, three values folded by min, each with provenance:

1. `grid` — Dijkstra value (upper bound; sanity anchor; assert refined ≤ grid + f64 slack, else
   InternalError — a funnel that lengthens its own corridor is a bug).
2. `refined` — funnel value over the best **K_TWIST_CORRIDORS = 3** distinct grid corridors
   (k-shortest by dual-path enumeration with loop pruning), Enc.lo of `length_enclosure`.
3. `plane` (g_diff only) — the unconditional exact floor: min over segment pairs (σ_i × σ_j) of
   `sqrt_enclosure(dist2_ss).lo`. Plane distance ≤ in-domain distance, always, exactly. No analogue
   exists for g_twist (banks are the same arc; plane distance is 0 — a 0 floor is sound but useless,
   so g_twist relies on 1–2).

`g_used = min(all of the above)`; the corridor-miss residual on `refined` is recorded as gap
**G-M3-GLB** in GAPS.md with the honest degradation stated: an over-large g_twist could prune an
optimal word; mitigations are the K-corridor sweep, the grid-value cap, and the T-T31/T-PRICE-BUDGET
anchors; the fully-certified fallback (drop to `plane`/0 and eat the search blowup under FRONTIER_MAX)
is pre-recorded. The doc comment on `SpineConsts` carries the direction sentence verbatim:
*"every g consumed by pruning must lower-bound the true distance; smaller is safe; zero disables
pruning without unsoundness."*

**g_pair letter table (§2.7).** Letters = ±generator per hole, per layer. Entries:
(i,·)→(j,·), i≠j: g_diff(i,j); (i,s)→(i,s): g_twist(i); (i,s)→(i,−s): unreachable in a reduced word
(debug-assert). Materialized as `BTreeMap<(Letter,Letter), f64>` to honor E.4's `g_pair: dict`
(api-map note: derived table). Cross-layer transitions (via splice): no bound, contributes 0 (sound;
documented). `g_min` = min over g_diff(i≠j) ∪ g_twist; `word_budget(U) = floor(U/g_min) + 1` per E.4.

### 2.4 The per-transition budget accumulator (§6.4.4) — module 9's contract

Key structural insight: the accumulator must be a **pure function of the reduced word**, not of path
history — otherwise state merging in the lifted Dijkstra is unsound (two paths reaching the same
(cell, layer, word) must share one bound). Define
`word_cost_lb(w) = Σ_k g_pair(w_k, w_{k+1})` over the reduced word, with O(1) incremental
maintenance under append-and-reduce: append g to w=…ab → either Σ += g_pair(b,g) (no cancel) or
Σ −= g_pair(a,b) (cancel). Module 4 ships:

```rust
pub struct LetterTable { /* g_pair, g_min, per-layer */ }
pub fn word_cost_lb(w: &Word, t: &LetterTable) -> f64;          // pure, tested
pub fn step_cost_lb(sum: f64, w_before: &Word, letter: Letter, t: &LetterTable) -> f64; // O(1)
```

Module 9 (M4) memoizes `sum` in its word intern table and prunes AT STATE GENERATION:
do not create (cell, ℓ, w′) if `a_min(net) · word_cost_lb(w′) > remaining_budget`. The licensed
inequality (documented at the fn, traceable to T3.1's tile-tree argument): *the geometric length of
any partial path whose current reduced word is w is ≥ word_cost_lb(w)*. Currency: budgets are costs;
`a_min(net)` = downward-rounded minimum per-length cost multiplier (v1: 1.0, §5.3) — smaller a_min ⇒
weaker prune ⇒ safe. Honest role statement (goes in the docstring, because it is easy to oversell):
against a Dijkstra whose labels already include traveled cost, the accumulator's marginal value is
(a) pruning at generation before heap churn, and (b) the THEOREM-BACKED finiteness license — only
finitely many words satisfy word_cost_lb ≤ U/a_min, which is V3's word-truncation leg and the R4
frontier control. T-PRICE-BUDGET (M4) instruments exactly this.

### 2.5 Word algebra (§6.4.3) — exactness

`Word` = `Vec<i32>` (nonzero; sign = crossing direction, |v| = generator index+1), always stored
reduced; `reduce` = single stack pass; `concat` = append-and-reduce; `inv` = reverse-negate.
Ids/interning are module 9's business; module 4 keeps the algebra allocation-light.

`crossings_of(pl, spine) -> Word` (E.4): exact, for Seg-only polylines. Per path segment × spine
segment (spatial-hash pruned), classify with `seg_intersects`:
- `Cross` → letter; sign = `orient(t.a, t.b, s.a)` (nonzero by Cross-ness).
- `Touch`/vertex incidence → **contact-run rule** (Simulation-of-Simplicity flavored, implemented
  exactly): walk maximal runs of path points with orient = 0 against the local spine chain; the run
  contributes one signed crossing iff the last strictly-classified side before the run differs from
  the first strictly-classified side after it (side-at-spine-vertex via the standard convex/reflex
  double-orient wedge test); same-side runs contribute zero. All decisions are `orient` signs — no
  epsilon, no floats.
- `Overlap` (collinear positive-length) → resolved by the same run rule (the run just has positive
  length). For PIPELINE paths this is precluded (§2.1 makes pipeline words combinatorial); for
  arbitrary query paths it is legal input and handled.
- Spine-tip ambiguity (path sliding around σ's endpoint) is precluded by construction: σ endpoints
  lie on obstacle/outline boundary, and free-space paths cannot round them through copper —
  debug-assert, InternalError if hit.
- **Arc-bearing polylines: refused** (`Fail::Internal` — invariant: no v1 code path feeds arcs to
  crossings_of; Stage-2 buckets grid polylines, pricing is combinatorial, realizer words are carried
  by construction). NEVER chord-approximate (a chord can cross differently — that would be a silent
  wrong word). The exact arc-crossing design (circle-segment parity via dist2 vs r² plus sector
  membership by sign(a + b√D) rationalization — fully int-decidable) is archived here for the day a
  consumer appears; a D-entry gates building it.

### 2.6 Module 4 test list (before implementation, §0.3)

- **T-T31 (`t_t31`)** — the anchor, M3-honest form. Board: single hole = inscribed 4096-gon of
  radius r = 10^7 nm at origin (polygonization deficit ≈ (2π/4096)²/24 ≈ 9.8e-8 rel — inside the
  1e-6 budget; derivation in the test doc comment, M1 sag-term precedent); terminals at (±3·10^7, 0);
  spine INJECTED (not left to build_spines): ray from the polygon's far-side vertex to the outer
  boundary (`Spine::from_arcs` test constructor + full validation). Closed-form helper (validated
  against exact tangent arithmetic): L_poly(k) = 2·tangent_to_polygon + (k·perimeter − wrap deficit).
  Asserts: (i) computed g_twist == L_poly(k+1) − L_poly(k) == perimeter, to 1e-6 relative, k = 1..6;
  (ii) T3.1 inequality L_poly(k) ≥ word_cost_lb(g^k) = (k−1)·g_twist_used for k = 1..6;
  (iii) g_min == g_twist (single hole); W(U) arithmetic at the boundary (U = m·g_min ± ulp);
  (iv) perimeter within the documented band of 2π·r (ties the fixture to the true 2π anchor).
  The search-side half ("increment appears per letter in the lift") completes in M4's
  T-PRICE-BUDGET — traceability row notes the split, M1 T-ROUNDTRIP precedent.
- **`t_t31_micro`** — §6.4.4 micro-fixture: one disk hole, ray spine; grid g_twist ∈
  [2πr, 2πr·1.02]; refined within 1e-6 relative (polygon-adjusted as above).
- **T-HSIG-REDUCE (`t_hsig_reduce`)** — proptest group laws: reduce idempotent;
  reduce(concat(a,b)) == reduce(concat(reduce a, reduce b)); concat associative up to reduction;
  w·inv(w) → ε; crossings_of(reverse pl) == inv(crossings_of pl); word invariance under path
  subdivision at exact lattice points on segments.
- **T-SPINE-DISJOINT (`t_spine_disjoint`)** — 50 random boards (testkit strategy `board_bounded`:
  rect outline, ≤ 6 non-overlapping convex-ish holes, all inside the 2^29 gate): build_spines, then
  the exact belt re-run in-test: pairwise all-segment Disjoint, per-arc simplicity, endpoints on
  boundary; plus determinism: same board → byte-identical spines.
- **`t_crossings_exact`** — planted degeneracy battery: path vertex exactly on spine segment
  (crossing and non-crossing variants), collinear slide-along, contact run across a spine interior
  vertex (convex and reflex), crossing exactly at a spine vertex, plus proptest parity invariance
  under 90° rotations (O4 oracle) and under subdivision.
- **`t_constants_direction`** — plane floor ≤ refined ≤ grid on random boards (exact floor computed
  in-test independently); g_used == min; provenance recorded per value.
- **`t_spine_quality`** — quality pass improves or preserves min(g) on a fixture with an obviously
  bad default anchor; determinism of the argmax.

Failure modes table (spine unreachable anchor; inflation kills a narrow neck ⇒ no visibility path —
InputError-adjacent? No: fall back to SPINE_SEP/4 once, then InternalError with the neck named;
funnel corridor degenerate (duplicate triangles) — assert; f64 tie in quality argmax — lexicographic).

---

## 3. Module 5 — transport (interface level, hard problems settled)

### 3.1 Corridor CDT (`transport::grid`) — own code, exact predicates

Build our own CDT (Tier-A call): the Stage-1 CDT is REUSED by module 7 as the row-system
triangulation (§6.7), which makes it certificate-adjacent; third-party predicate stacks are off the
table (Law 3 remap), and D-041 already gives pure-i128 `orient`/`in_circle` to 2^29·1.8. Incremental
insertion sorted by Id; cocircular tie-break lexicographic-by-Id (per M1 note); constraint edges =
obstacle/outline edges + **spine polylines** (§2.1). Refinement: split triangles with circumradius >
`grid_r_max` (= max(2·max_pitch, board_diag/400); `fn grid_r_max` lives here per D-039;
max_pitch = max over footprints of min intra-footprint pad center spacing — D-entry) by inserting the
SNAPPED circumcenter (§7.2 — the sanctioned crossing; encroached constrained edges split at snapped
midpoints instead). Snapping breaks textbook termination proofs, so: `GRID_REFINE_PASS_MAX = 64`;
exhaustion → `warn_degraded(§6.5.1)` with the worst circumradius and PROCEED (a coarse grid weakens
LB/constants tightness only — documented safe direction). Circumradius comparisons: exact
(circumradius² is rational with int data; compare via cross-multiplied i128/into u128 as in D-042's
cmp-first pattern; fall back to Enc if a corner overflows — assert against the D-041 domain first).

Dual graph → **CSR arrays** (`Vec<u32>` offsets/targets, `Vec<f64>` len/kappa), node order = triangle
Id sort; one shared Dijkstra worker (`transport::grid::dijkstra_csr`) with preallocated binary heap,
(dist, node-index) total-order tie-break via `f64::total_cmp` — used by GK, by module-4 constants
(homotopy → transport dep, new deps.toml row + D-entry), and later by pricing landmarks (M4).
Capacities κ(e) = shared-edge free length: `sqrt_enclosure(dist2_pp).lo` (under-capacity is the safe
direction for flows). Via jump edges at vertices whose catalog disk fits (exact `dist2_ps_cmp` vs
(drill/2 + annulus + antipad)² against obstacles/features): charge = antipad_area / local corridor
width (min incident κ), **one function `via_charge()`**, labeled PROVISIONAL, surfaced in the report
as `M-VIA-CHARGE` with its value — §6.5.1's "documented conversion", given a name and one home.

### 3.2 GK loop (`transport::gk`) — §6.5.2 normative pseudocode, f64-honest

Transcribe the pseudocode exactly; the engineering deltas, each documented:
- **δ underflow guard**: δ = (1+ε)((1+ε)N)^{−1/ε} underflows f64 near ε ≈ 0.01 at N = 10^5. Guard:
  computed δ < 1e−280 → InputError naming the ε floor for this N (never silent clamp).
  `EPS_GK_MIN = 0.02` tolerance entry.
- **Length updates** via `ln_1p`/exp only if needed; at ε ≥ 0.02 plain multiplicative updates are
  representable — keep the letter, assert l finite each round.
- **Round-robin** in net-Id order; Dijkstra deterministic as above; the E.4 `seed` parameter is
  threaded into a ChaCha12 stream but UNUSED in v1 (tie-breaks are lexicographic per Q11's pattern;
  documented, stream reserved).
- **Feasibility restoration**: scale by 1/log_{1+ε}((1+ε)/δ); then compute v = max_e flow_e/κ_e;
  if v > 1 (f64 drift), uniformly rescale all flows by 1/v (legal), assert v ≤ 1 + `GK_FEAS_SLACK_REL
  = 1e-9` first (drift canary — bigger means a bug, InternalError). **T-GK-FEAS asserts the
  post-restore invariant flow_e ≤ κ_e exactly in f64, per edge**, plus the canary bound.
- **Multi-terminal**: star/MST relaxation per spec (k ≤ 8 terminals: MST in the current metric via
  k single-source runs; demands decompose into MST edges); recorded M-STAGE1-STAR in the report.
- **Demand currency (deviation, reported)**: demand_n = **w_min** (box minimum), not box-midpoint —
  a legal routing may sit at w_min, so midpoint demands would break the relaxation property and could
  trigger FALSE infeasibility signals; §8.3 itself evaluates INFEAS-1's chain demand "at box-minimum
  widths". Box-midpoint stays where the spec puts it: the COST side (a_n(w_nominal), §3.3).
  Clearances deliberately excluded from GK demands (they enter via the exact LP + chain-demand path,
  §3.4) — GK stays a true relaxation. M-STAGE1-NOMINAL covers both, verbatim in the report.

### 3.3 Cost currency

§6.5.1's a_n(w_nominal) has no E.3 home (Stage0Result exposes boxes only). v1: **a_n ≡ 1.0**
(cost = length), one hook `fn a_n(net, layer, &Stage0Result) -> f64` in `transport`, D-entry —
consistent with module 8's column costs being geodesic-length enclosures. Cross-module consistency
flagged to the judge (open question 1): if M4's master design wants width-weighted costs, the hook
is the single place that changes.

### 3.4 LB pair (`transport::duals`) — the Lagrangian doctrine

`LB_discrete` = weak-duality evaluation at the extracted λ: one extra Dijkstra pass per net under
(base + λ) lengths, LB = Σ_n dem_n·dist_n − κᵀλ, computed in f64 and deflated by
`LB_DEFLATE_REL = 1e-9` (tolerance entry; safe: weakens LB only). Valid for ANY λ ≥ 0 — the emitted
number never depends on GK theorems (they only make λ good). λ[e] = l[e] normalized by the final
potential (T4.1 shape). `LB_certified = LB_discrete − loss`, loss = 2·Lip_est(λ)·ρ_mesh·(Σκ + Σ|μ|)
with Lip_est = max adjacent-cell λ difference over centroid distance, ρ_mesh = max circumradius —
transcribed verbatim, PROVISIONAL label in output, docstring cites G-T6-CONST (pending journal
constant, state v4). Clamp at 0 with both values reported.

### 3.5 Farkas (`transport::farkas`) — extraction, D-007, and the M3-honest certificate

- **Disconnection** (Dijkstra unreachable at zero congestion): BFS reachable set; cut = boundary dual
  edges → their primal triangulation edges, chained into a polyline (deterministic: sorted by Id,
  chained by shared endpoints); emit FarkasRayCertificate directly.
- **GK stall** (scaled congestion > 1+ε on a persistent edge set): exact LP on the active edge set
  via HiGHS; on infeasibility extract the dual ray, project to (u, λ).
- **D-007 EXECUTED here (pull-forward from M4, recorded):** presolve **OFF** for any solve whose ray
  we extract — HiGHS does not guarantee ray recovery through postsolve; policy = detect with default
  settings, then re-solve the active-set LP with presolve off + dual simplex for the ray. Module 8
  inherits the policy at M4 (same D-entry).
- **Ray verification linear pass** (T4.1's own recipe, run BEFORE emission): check λ ≥ 0, all
  λ-inflated reduced edge lengths ≥ 0, Σ_n[u_n(t)−u_n(s)] − κᵀλ > 0, in f64 with a margin;
  failure → one retry (primal simplex), then `Unknown{reason: "Farkas ray unverifiable", …}` —
  never emit an unverified certificate.
- **Certificate honesty at M3.** The checker's cut verification (§6.13.3) lands M6, and via charges
  never appear in it — so Level-0 emission is restricted to cut polylines spanning ALL layers
  (via-independent by construction; a via cannot tunnel a full-stack cut), and `demand_nm` is emitted
  as a **certified lower bound**: Σ w_min + (k−1)·min-pair-clearance + end terms (under-estimating
  dem keeps "dem > capacity" sound; the M6 checker's full O(k²) DAG dem only strengthens it —
  direction documented in the field's schema comment). Rays whose validity needs via-charge terms
  price repairs but do not become Level-0 certificates (report says so). Alternative (judge's call,
  open question 2): pull `master::chain_dag` (a pure T2.1′ leaf, ~150 lines + T-CHAIN-DAG) forward
  to M3 and emit the true dem.

### 3.6 D-016 execution — the LP stack spike (runs FIRST, session 1, scratchpad-only)

Probe, in order: (1) `highs` crate on MSVC (cmake, static link per D-035) — build + solve + dual ray
API present? (2) if no ray surface: `highs-sys` + a ~150-line safe wrapper exposing exactly
{model build, solve, status, dual ray, duals, presolve toggle, warm basis} in one fenced module
`transport::lp` (unsafe count tracked, D-entry) — this narrow surface is all M3–M6 need;
(3) recorded fallbacks: HiGHS C API vendored build documented; clarabel is NOT a substitute here
(no basis rays; master needs simplex warm starts at M4) but stays the fiber-SOCP plan (M5).
Outcome closes G-HIGHS-RAY either way, updates D-016, and fixes the deps.toml rows
(transport → {core, master?, lp choice}; lp dep NEVER in the checker closure — deps gate enforces).

### 3.7 Module 5 test list

- **T-GK-FEAS (`t_gk_feas`)** — §3.2's exact post-restore invariant on FEAS-1 + a 3-net synthetic;
  canary bound; determinism (two runs byte-equal flows).
- **T-GK-LB (`t_gk_lb`)** — five analytic corridor instances (generated, closed-form OPT by the
  codebase's exact helpers): STRAIGHT (empty board, OPT = straight length); DETOUR (one rectangular
  obstacle, OPT = visibility path length); CHOICE (two channels, unequal lengths, OPT = shorter);
  SPLIT (two nets, two channels, each channel fits one demand: OPT = sum of both channel paths);
  RING (central obstacle, symmetric two-way tie — determinism probe). Load-bearing assert:
  lb_certified ≤ OPT.hi (theorem-sound); spec-letter assert: lb_discrete ≤ OPT.hi (expected at our
  resolutions; a failure is a genuine T6-loss datum → Q20 procedure, do not weaken silently).
  Advisory tightness ratio tracked, never gating.
- **T-FARKAS-CUT (`t_farkas_cut`)** — oversubscribed two-channel fixture (Σ w_min across the channel
  > channel width): certificate emitted; ray verification pass green; **M3-honest interim
  measurement**: a ≤ 40-line test-local helper re-measures the cut polyline's free length with
  `core::exact` directly (NOT the checker; labeled interim; traceability row notes "checker half
  completes M6", T-ROUNDTRIP precedent) and asserts claimed demand_nm > measured capacity, schema
  validates, λ support maps to the channel.
- **T-LAMBDA-CS (`t_lambda_cs`)** — ε sweep {0.08, 0.04, 0.02} on a two-channel congestion fixture:
  primal residual Σ_e λ_e·(κ_e − flow_e)/Σλκ and dual residual (flow mass off λ-shortest paths)
  both monotonically → 0 (D3's differential pattern).
- **`t_grid_cdt`** — Delaunay-ness spot checks vs in_circle; constraint containment (every obstacle/
  spine edge appears as union of CDT edges); circumradius ≤ grid_r_max or degradation warning
  logged; determinism; refinement pass cap honored.
- **`t_via_edges`** — disk-fit exactness at a planted 1-nm-margin vertex (fits/doesn't flip);
  via_charge value pinned + PROVISIONAL flag surfaces in the artifact.
- **`t_stage1_budget`** (perf, blocking at M3 per the gate) — FEAS-1 Stage 1 wall-clock < 5 s
  (grid ≈ 2·(30/1)² ≈ 1.8k cells/layer at grid_r_max ≈ 1 mm — Rust headroom is enormous; machine
  caveat recorded per Part IX pattern).

---

## 4. FEAS-1 generator + λ heat-map (gate artifacts)

- `fixtures::bin::gen_feas1` emits the §8.3 recipe **through `io_kicad::compose::write_board`**
  (D-050's named first consumer; coordinate with M2 at session start — if M2 landed it, consume;
  else implement here to the module-2 note's spec: canonical full-file writer, distinct from
  pass-through emission). Companion committed files: `feas1.netmap.yaml` (N1–N4 SIG 50 Ω L1;
  N5/N6 diff pair 90 Ω, skew 50 µm; N7 PWR 2.0 A ΔT ≤ 20 K; N8 GND) + `feas1.rules.yaml`
  (the deliberately non-transitive clearance table SIG-SIG 0.15 / SIG-PWR 0.3 / PWR-PWR 0.4 /
  wall 0.2 mm) — consumed via the M2 `apply_netmap` hook (E-seam only). Geometry: 30×30 mm,
  2 layers, stackup h = 0.8 mm ε_r 4.5, QFN16 0.5 mm pitch pads 0.25×0.6 mm centered, two 2-pad edge
  connectors, 4-pad power block, 6×4 mm keepout offset top-right. Committed generated file +
  meta-test bytes == regenerated (fixtures-are-code, §8.3).
- **t_determinism retargets to FEAS-1** (real parser + Stage 1 in the loop); pinned-body move =
  pins.toml + DECISIONS same-commit (D-031 ceremony armed, per the M1 handoff).
- **λ heat-map PNG**: `cargo xtask heatmap <run_dir>` (tooling home keeps the `png` dep out of every
  runtime closure; deps gate untouched). Rasterize per layer at 800 px, triangle fill by λ quantile,
  embedded viridis-like table; output committed to `docs/` per the gate ("visual sanity is a real
  tool; it is not a test").

---

## 5. Conventions, records, ratchet

- **Tolerance additions** (each with Consumed-by + Safe-direction; doc gate enforces):
  `SPINE_SEP_NM = Nm(1024)` (§6.4.1; shrinks later spines' search space → smaller g only);
  `EPS_GK_MIN = 0.02` (§6.5.2; refuses underflow, never silent); `GK_FEAS_SLACK_REL = 1e-9`
  (restore canary; triggers uniform down-scaling only); `LB_DEFLATE_REL = 1e-9` (weakens LB only);
  `GRID_REFINE_PASS_MAX = 64` (coarser grid = tightness only); `K_TWIST_CORRIDORS = 3` (more
  corridors = smaller/safer g_twist). `via_charge` and `a_n` are PROVISIONAL model constants homed
  in transport with report surfacing, NOT tolerances (D-039 pattern).
- **D-slate (provisional numbers; integrator assigns finals past M2's consumption):**
  D-M3-1 homotopy → transport dep (grid/Dijkstra reuse; deps.toml row);
  D-M3-2 spine-as-CDT-constraint-edges (combinatorial crossings; degeneracy dissolved);
  D-M3-3 SPINE_SEP inflation + anchor spacing (disjoint by construction + exact belt);
  D-M3-4 g-direction policy (min of grid/refined-K/plane; G-M3-GLB gap; zero-degrades-safe);
  D-M3-5 crossings_of Seg-only + contact-run rule + arc refusal (exact arc design archived);
  D-M3-6 own CDT, snapped Steiner points, refinement honesty, lex-by-Id ties;
  D-M3-7 LP stack execution (fulfills D-016 spike; closes G-HIGHS-RAY);
  **D-007 executed** (presolve OFF for ray extraction + verification pass; M4 inherits);
  D-M3-8 GK arithmetic (ε floor, restore-rescale, Lagrangian LB doctrine);
  D-M3-9 Stage-1 currencies (demand = w_min deviation REPORTED per §0.4; a_n ≡ 1.0 hook);
  D-M3-10 via_charge PROVISIONAL + all-layer-cut restriction for Level-0 emission;
  D-M3-11 FEAS-1 generator + write_board + YAML pair + t_determinism retarget;
  D-M3-12 heat-map via xtask + png (tooling-only dep).
- Gaps: G-M3-GLB (new); G-HIGHS-RAY (closed by spike); G-T6-CONST (consumed, cited).
- Coverage ratchet at close: homotopy, transport, fixtures → enforced = 85. ModuleName gains
  Homotopy, Transport (t_seed_pin additivity proof). Traceability: T3.1 → homotopy rows landed;
  T4.1 → transport rows landed; §7.6 UNDECIDED line restamped M4-M7 (t_report_skeleton re-pin).
- **Session split**: S1 = LP spike (first) + module 4 complete (spine/words/constants + T-T31,
  T-HSIG-REDUCE, T-SPINE-DISJOINT) + CDT; S2 = GK/duals/farkas + FEAS-1 + gates + heat-map + ratchet.

## 6. DRIFT-WATCH (pre-registered temptations) & weakest points

- Tempted to let the funnel-refined g stand as "the value" per the spec's letter — wrote the
  direction analysis instead; the corridor-miss residual is now a named gap, not a hope.
- Tempted to chord-approximate arcs in crossings_of "just for tests" — refused in the design.
- Tempted to give GK demands the box-midpoint because the spec says "nominal" — that word governs
  costs; capacity currency at midpoint breaks the relaxation. Deviation goes in the Dave batch.
- Weakest points: (1) g_twist has no unconditional floor — G-M3-GLB is real; the K-corridor sweep is
  mitigation, not proof; the test that would expose it is an adversarial multi-corridor board where
  corridor #4 is shortest (write it when module 9 exists to feel the prune). (2) Snapped-circumcenter
  refinement termination is engineering, not theorem — the pass cap + degradation warning is the
  honest fence. (3) The M3 Farkas demand lower bound is weaker than the DAG dem; INFEAS-1-class
  boards where only the full DAG crosses the threshold would go Unknown instead of certified until
  M4/M6 — acceptable and stated, INFEAS-1 itself is an M6 gate.
