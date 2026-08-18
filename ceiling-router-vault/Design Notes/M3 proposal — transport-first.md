# M3 proposal — transport-first

#M3 #law-numerics #law-traceability #law-checker #law-stopping

Date: 2026-07-12. One of three INDEPENDENT M3 designers (other proposals deliberately unread). Lens: **module 5 (transport) owned deeply; module 4 (homotopy/spine) at interface level.** Tier A: directive read in full (all 462 lines). Sources relied on: [[Home]], [[Reference/Agent Protocol]], [[Design Notes/M0 skeleton design (SYNTHESIZED)]], [[Design Notes/M1 module 1 exact kernel (SYNTHESIZED)]] (via its in_circle/domain sections), [[Sessions/2026-07-12 M1 foundation]], [[Sessions/2026-07-12 M1 module 1 build]], [[Sessions/2026-07-12 M1 integration]]. Repo state assumed: M0+M1 gates green at `0f37b34`; M2 building in parallel — module 3 consumed ONLY through the Appendix E.3 seam (`compile_boxes -> Stage0Result{boxes: BTreeMap<(NetId, Layer), PhysicsBox>}`), never its internals.

DESIGN ONLY. No repo files touched.

---

## 0. Organizing verdict

**Transport first, and make every reported number self-certifying.** The single architectural idea this proposal is built around: *nothing in Stage 1 asks you to trust the MWU loop.* GK is a **λ generator**; every output that matters is re-derived by a direct, auditable pass at the emitted λ:

- `LB_discrete` = a **Lagrangian re-evaluation** `L(λ) = Σ_n sp_{c_n+λ}(n) − Σ_e κ_e·λ_e`, valid for ANY λ ≥ 0 — one Dijkstra per net plus one inner product, with directed rounding (sp rounded down, κᵀλ rounded up). GK quality affects tightness only, never validity.
- `LB_certified` = `LB_discrete − T6 loss`, loss computed per the §6.5.3 letter and **flagged PROVISIONAL in the artifact schema, the report ASSUMPTIONS section, and the docstring citing G-T6-CONST** (already in GAPS.md).
- Farkas rays from HiGHS are **validated router-side on the full graph by the same linear pass the checker will use** (T4.1: all λ-inflated reduced lengths ≥ 0, Σ u-gaps > κᵀλ with outward rounding on both sides) before a certificate may be emitted.

This is Law 3 applied to Stage 1: float internals, certified enclosures at every reporting boundary.

Module 4 is designed to the same standard at interface level: T3.1 needs **lower bounds** on g-constants for soundness; everything that tightens them (funnel refinement, M5) is a performance upgrade, never a correctness dependency.

---

## 1. Licensing theorems restated (§0.3 derivation pass)

**T3.1 (effective properness, §2.7)** — my words: pick any pairwise-disjoint simple arcs from the outer boundary to each hole (the spine). Two constants per spine — g_diff(i,j) = plain free-space distance between arcs i and j; g_twist(i) = bank-to-bank distance around hole i when you cut the space along arc i — have the property that ANY representative of a class with reduced word length ‖h‖ is at least g_min·(‖h‖−1) long, because between consecutive spine crossings the path must physically travel from one arc (or bank) to the other. No tautness, no minimal position, no optimality of the spine is needed: **correctness holds for any disjoint simple spine; the choice only affects how big the constants are.** The sharper per-transition form — accumulate Σ g_pair(letter_k, letter_{k+1}) along a lifted path — is the mandatory pricing prune (M4 consumes; M3 ships the table and the accumulator API). What it licenses: word-budget truncation W(U) = ⌊U/g_min⌋+1 and per-path pruning. What it forbids: using an over-estimate of any g constant (an inflated g prunes words that a cheaper representative could realize — unsound). **Every consumed g value must be a certified lower bound.**

**T4.1 (discrete layered duality, §2.8)** — my words: the per-net multicommodity flow LP with pooled capacities has the classical dual: potentials u_n per net, prices λ ≥ 0 per resource. Any λ ≥ 0 gives a Lagrangian lower bound; optimal flows ride λ-inflated shortest paths (complementary slackness is the negotiation loop's license). Infeasibility is witnessed by a Farkas ray (u, λ): all λ-inflated reduced edge lengths ≥ 0 and Σ_n [u_n(t_n) − u_n(s_n)] > κᵀλ; **verification is a single linear pass needing no solver** — that is what makes it a certificate. λ's support is the priced cut; repair prices are λ, interval-valued at degeneracy.

**T6 / T8 (§2.12) [proven-sketch]** — constants and rates only, never soundness of anything except the *reported tightness*: T6 lifts a feasible discrete dual to a continuum dual at additive loss C·ρ·(∫κ + Σ|μ|); v1 uses the conservative §6.5.3 constant and labels it PROVISIONAL everywhere it surfaces. T8 fixes the ε schedule story. Neither may be silently treated as proven: the journal-grade T6 constant is PENDING (state v4) and the code cites G-T6-CONST.

**Corrected optimality doctrine (§2.11)** binds the reporting: LB_certified ≤ LB_discrete ≤ incumbent-enclosure-lo whenever all exist (invariant I6, asserted).

---

## 2. Crate and dependency plan

| Crate | New/changed | deps.toml row (internal) | external additions |
|---|---|---|---|
| `ceiling-lp` (**NEW**, crate 24) | thin deterministic LP seam over HiGHS | `{core}` | `highs` (or `highs-sys`, see §5) |
| `ceiling-transport` | real (was stub) | `{core, run, lp}` | `spade` (gated, see §3.1) |
| `ceiling-homotopy` | real (was stub) | `{core, run, transport}` | — |
| `ceiling-fixtures` | gen_feas1 real | `{core, io-kicad, run}` | `png` (heat-map bin) |

Rationale for `ceiling-lp` as its own crate: HiGHS is consumed by three modules across three milestones (transport M3, master M4, fiber phase-1 M5) with the same non-negotiables (single-thread pinned, fixed seed option, presolve policy switch, ray extraction, basis get/set for M4 warm starts). One narrow audited surface beats three ad-hoc FFI sites; the deps.toml row makes "who may talk to the solver" a Cargo fact. If `highs` needs `unsafe` FFI directly (`highs-sys`), the scoped `unsafe` lives ONLY here (D-entry per M0's unsafe_code=deny rule).

`ceiling-homotopy → ceiling-transport` is deliberate and directional: §6.4.2 says the corridor grid of §6.5.1 is *reused* for g-constant Dijkstra. Transport never imports homotopy (no cycle). The CSR + Dijkstra utilities live in transport (`csr.rs`, `dijkstra.rs`) — **no petgraph anywhere in these crates** (Part X + D-001: petgraph is prototyping-only; nothing in M3 is a prototype).

Foundation item carried from M1 handoff: `core::model` gains the via-exclusion home (keepout `(vias not_allowed)` → per-layer via-placement exclusion set), additive, before transport consumes `BoardBundle` keepouts. Plus `ModuleName::{Homotopy, Transport}` seed-stream variants (t_seed_pin non-perturbation already guards this).

---

## 3. Module 5 — transport (`ceiling-transport`), deep design

### 3.1 Grid construction (`grid.rs`) — corridor CDT with exact validation

**Inputs**: Board (outline + per-layer obstacle polygons + via exclusions), ViaCatalog, GRID_R_MAX via `fn grid_r_max(board) -> Nm` homed here per D-039 (`max(GRID_R_PITCH_FACTOR·max_pitch, board_diag/GRID_R_DIAG_DIVISOR)`; pitch = min pad-center spacing within a footprint, max over footprints; no footprints → diag term alone; decision recorded).

**The CDT decision (executes D-017's "final choice at M3 CDT time")**: use the `spade` crate (pure Rust, MIT/Apache, ConstrainedDelaunayTriangulation + area/angle refinement) **behind an exact validation gate**, with a hand-rolled incremental CDT pre-recorded as fallback. Justification: Delaunay *quality* is advisory in Stage 1; what soundness actually requires is that the triangulation is a **genuine partition of free space** — and that we can check exactly:

- V1: every triangle strictly CCW by `exact::orient` (no degenerate/inverted triangles);
- V2: edge-adjacency consistency (each interior edge shared by exactly 2 triangles with opposite orientation; boundary/constrained edges by exactly 1 per side);
- V3: every constrained (boundary) edge present in the edge set;
- V4: i128 shoelake area sum of triangles == exact free-space area of the (snapped) domain.

Validation failure → `InternalError` with repro dump (it is a bug, ours or the dep's); the fallback plan is recorded, not built speculatively.

**Int-nm discipline.** All CDT vertices are `Nm` points. Two float→int crossings, both through `run::snap`: (a) interior Steiner points (circumcenters from refinement) snapped; (b) boundary subdivision. Boundary handling: rounding a point *onto* an int segment generally leaves the segment, so boundary segments longer than GRID_R_MAX are pre-subdivided at snapped division points and the domain boundary is **replaced by the chain through them** — a ≤ 1 nm domain perturbation. Safe-direction analysis (recorded as assumption **M-GRID-SNAP** in the report): (i) certificates are immune — the checker measures the emitted cut polyline against the REAL board (T2.2-N), so grid-side error can only produce a rejected certificate, never a false one; (ii) routing feasibility is immune — Stage 1 is a relaxation, Stages 3–4 own real feasibility; (iii) the one live direction is LB validity, and the ≤ 1 nm per-edge capacity slack is **folded into the T6 loss term explicitly** (`kappa_snap_slack = n_edges · 1 nm · λ_max`, added to the loss, printed in the artifact). No silent third crossing (§7.1).

Delaunay tie-breaking on cocircular points (kernel returns honest `Zero`): lexicographic by vertex id, per §3.2 — the M1 kernel note explicitly assigns this to the CDT layer.

**Dual graph → CSR.** Node per triangle (cell), arc per shared triangulation edge (portal). Stored as CSR arrays (`indptr/indices/edge_id`), plus parallel arrays: `kappa: Enc` (portal free length = `sqrt_enclosure(dist2_pp(a,b))` — module 1's exact-integer-verified sqrt enclosure, width ≤ 1 ulp), `portal_seg: Seg`, `centroid_dist: Enc` per arc, `cell_centroid`, `cell_circumradius_enc`. Entity ids: content-hash of canonical vertex coordinates (stable across runs; sorted iteration everywhere).

**Capacity enclosure discipline (the honest-LB rule of this module):** κ is stored as `Enc` and consumed direction-consciously:
- GK + LB arithmetic uses **κ.hi** (the discrete program must relax reality: under-stating capacity could push the LP value above the true optimum);
- report-side congestion display and Farkas margin arithmetic use **κ.lo** (claiming a violation must survive the pessimistic reading);
- the checker (M6) re-derives everything from the board; nothing here is trusted.
Every consumption site carries a `// direction:` comment (same discipline as tolerances).

**Via jump sites.** At every triangulation vertex v and catalog type τ whose disk fits (exact `dist2_ps_cmp` of v against all obstacle edges on every spanned layer ≥ (r_τ)², spatial-hash pruned; via-exclusion zones respected): a jump arc per allowed span. Cross-layer identification by point location of v in the other layers' CDTs (layers have different vertex sets; point location = deterministic walk from a hashed start cell, exact orient tests). Jump arc cost = c_τ (>0, termination-critical) and **area charges** on every spanned pass-through layer:

> **Charge currency conversion (PROVISIONAL, per §6.5.1 letter):** charge_len(layer) = min( antipad_area/w_loc , 2·r_antipad ), where w_loc = longest edge of the containing cell on that layer, applied to that cell's boundary portal arcs as an extra usage coefficient of the via arc. Direction argument recorded in code: for LB validity the discrete program must not over-constrain relative to reality, i.e. the charge must not exceed what a real via denies to any corridor through the cell; a disk of radius r denies at most 2r to any chord, hence the min(). The area/width form is the spec's stated conversion; the 2r clamp is the sound cap for thin cells. Flagged PROVISIONAL in transport.json and the report ASSUMPTIONS section alongside the T6 constant (single inventory, one place).

**Per-net usage coefficients (currency of κ).** A net crossing a portal consumes width + clearance share. LB validity needs an **under-estimate** of true consumption. Chosen coefficient, with the derivation to be reproduced as a code comment: `use_n = w_min_n + min(s_wall(n), ½·min_m s_{nm})`. Lemma: for any legal crossing set on a cut, T2.1′ demand ≥ Σ_n w_n + Σ interior gaps + 2 wall gaps, each interior gap s_{ij} ≥ ½(min_s(i)+min_s(j)), each wall gap ≥ s_wall of its end net; summing gives demand ≥ Σ_n [w_min_n + min(s_wall(n), ½·min_m s_nm)]. Under-estimate ⟹ relaxation ⟹ LB-safe. Recorded as **M-STAGE1-NOMINAL** (spec's own flag) — Stage 1 is a relaxation, widths refine later.

**Base costs.** `base_n(e) = a_n(layer) · centroid_dist(e).lo`, with `a_n` read through a single seam fn `stage1_cost_coeff(box: &PhysicsBox) -> f64` — v1: 1.0 (pure length), keeping Stage-1 cost currency identical to the master's α_n·length objective so I6 comparisons are meaningful. The seam exists so a future physics-informed coefficient is one function, one D-entry. (Cross-designer coordination point — see open questions.)

### 3.2 GK loop (`gk.rs`) — §6.5.2 normative pseudocode, width-independent

Implemented to the letter:

```
eps = EPS_GK (0.08 default, CLI-overridable)
N   = total resource count (portal arcs + via arcs, all layers)
delta = (1+eps) * ((1+eps)*N)^(-1/eps)
l[r] = delta / kappa_hi[r]
while sum_r kappa_hi[r]*l[r] < 1:
    for net in nets (sorted id, round-robin):
        P = dijkstra(net.src_cells -> net.dst_cells, weight = l·use_n + sigma_cost·base_n)
        f = min(remaining demand, bottleneck min_r kappa_hi[r]/use_n[r] along P)
        route f on P; for r in P: l[r] *= (1 + eps * f*use_n[r] / kappa_hi[r])
scale = 1 / log_{1+eps}((1+eps)/delta)        # computed with round-up denominator → round-down scale
lambda[r] = l[r] / (final potential)          # T4.1 shape; normalization affects tightness only (see 3.3)
```

**Float-range analysis (committed as a module doc table):** at ε = 0.08, exponent −1/ε = −12.5; N ≤ 10⁶ ⟹ δ ≥ ~1e−76; l₀ = δ/κ with κ in nm (≤ ~1e8) ⟹ l ≥ ~1e−84 ≫ DBL_MIN; l grows to ≤ (1+ε)/δ/κ_min ≤ ~1e70 ≪ DBL_MAX. No subnormals, no overflow anywhere in the loop; `debug_assert!(l.is_finite() && l > 0)` on every update as the tripwire. No log-space contortions needed — recorded so nobody adds them "for safety".

**Termination:** every augmentation has f > 0 (κ > 0 by grid validation: distinct snapped vertices ⟹ portal length ≥ 1 nm) and multiplies at least one l by ≥ (1+ε·f_min-ratio), so the potential Σκl is strictly increasing toward 1; the standard iteration bound N·⌈log_{1+ε}((1+ε)/δ)⌉ is computed up front and the loop asserts iterations ≤ 4× that bound → `InternalError` on overrun (theory says it terminates; nontermination is a bug, not a tuning issue — same doctrine as §6.10.2).

**Determinism:** no RNG in the hot loop. Dijkstra pops ordered by (dist, cell-id); round-robin in sorted net-id order; flow accumulation folded in sorted arc-id order. §3.2 nominally routes "MWU path tie-breaks" through the seeded Generator; deviation recorded (D-entry): float-equality is not a well-defined tie event, and §7.4's lexicographic-by-id rule is the more specific clause. The Transport seed stream is still created and fingerprinted (t_seed_pin), reserved for any future genuinely-stochastic component.

**σ_cost (cost mixing):** weight = l·use + σ_cost·base with σ_cost = δ/max_e base(e) — biases early path choice toward cheap paths; capacity guarantees and LB validity are untouched (updates flow only through l; LB comes from re-certification, not from the loop). Advisory constant, documented as such.

**Multi-terminal nets (star relaxation, §6.5.2 letter):** per round, hub = terminal minimizing Σ metric-dists to the others (k Dijkstras, k ≤ 8 in fixtures); route the star hub→each terminal, usage summed (over-counting shared arcs = conservative for feasibility). For LB: Steiner cost under λ-metric lower-bounded by MST(λ)/2 (MST ≤ 2·Steiner, classical). Recorded **M-STAGE1-STAR**; Stage 2/3 refine, per spec.

### 3.3 Duals, LB, and the honest T6 surface (`duals.rs`)

- **λ extraction:** λ = l/(Σκ·l at termination) per the pseudocode's "normalized by the final potential". Then a **1-D tightening sweep**: LB(θλ) is concave in θ; evaluate the Lagrangian at θ ∈ {¼, ½, 1, 2, 4}·θ₀ and keep the max (each evaluation independently valid, so the sweep cannot break soundness, only improve tightness). Each LB evaluation: one Dijkstra per net under `c_n + λ·use_n` with results rounded DOWN, κᵀλ rounded UP, subtraction rounded down → **LB_discrete is a certified f64 lower bound on the discrete LP optimum by construction.**
- **LB_certified** = LB_discrete − loss, loss = `2 · Lip_est(λ) · rho_mesh · (Σκ + Σ|μ|) + kappa_snap_slack` (§6.5.3 letter + the M-GRID-SNAP fold), where Lip_est = max adjacent-cell |Δλ|/centroid-pitch (pitch .lo), rho_mesh = max cell circumradius (.hi), Σκ (.hi), Σ|μ| = total routed usage mass (.hi); the whole loss rounded UP. If loss ≥ LB_discrete: **clamp to 0 and report it** ("LB_certified: 0 (T6 loss exceeds discrete bound at this mesh)") — a useless-but-sound bound is a result, not an embarrassment.
- **PROVISIONAL surfacing (single inventory rule):** transport.json carries `"t6_constant": {"value": ..., "status": "PROVISIONAL", "gap": "G-T6-CONST"}` and `"via_charge": {"formula": "min(area/w_loc, 2r)", "status": "PROVISIONAL"}`; report ASSUMPTIONS section lists both with values (Appendix I §2 mandates exactly this); docstrings cite G-T6-CONST per §6.5.7. The invariant I6 (LB_certified ≤ LB_discrete ≤ incumbent.lo) is asserted wherever all exist.
- **CS residuals** (for T-LAMBDA-CS/D3): residual(ε) = [Σ_r λ_r·(κ_r − use_r)]/Σλκ + [Σ_n (cost(P_n) − sp_λ(n))]/Σ sp — both terms nonneg by construction, computed at the final λ.

### 3.4 Farkas extraction (`farkas.rs`) + D-007

Two entry paths per §6.5.4:

1. **Disconnection** (some net's Dijkstra unreachable at zero congestion): BFS reachable cell set; boundary portal arcs = the cut; certificate emitted directly, no LP.
2. **GK stall** (post-scaling coverage < 1 with a persistent over-λ arc set): build the **active set** = arcs with λ ≥ λ_max·ACTIVE_FRACTION ∪ arcs used by any flow ∪ their 1-ring neighborhood; solve the exact feasibility LP (conservation per net, Σ use·f ≤ κ.hi, unit demands) restricted to the active set via `ceiling-lp`. On infeasible → dual ray.

**Restricted-set soundness trap (the load-bearing subtlety):** infeasibility of a *restricted* LP does NOT imply global infeasibility — deleting arcs removes routing options. The ray must therefore be validated on the FULL graph: extend λ by 0 off the active set, extend u_n by λ-inflated shortest-path distances from s_n (so reduced lengths off-set are ≥ 0 automatically where reachable), then run the **T4.1 linear pass on every arc of every layer**: all reduced lengths ≥ 0 (outward rounding) and Σ u-gaps > κᵀλ **strictly, with lhs rounded down and rhs rounded up**. Validation failure → grow the active set (×2 fraction) and re-solve; after ACTIVE_GROW_MAX = 4 rounds, solve the full-graph LP; if THAT ray fails validation → `InternalError` (arithmetic bug by definition). Only a validated ray becomes a `FarkasRayCertificate`. This full-graph pass is byte-for-byte the verification recipe the M6 checker re-implements — the certificate carries it (`"verification_recipe": "checker:6.13.3"` + the discrete linear-pass data).

**Cut assembly:** λ-support dual arcs → their primal triangulation edges → chained into polyline(s) by walking shared endpoints (sorted-id tie-breaks); emit cut polyline(s), layer set, separated net list (BFS side classification of terminals), demand member list (w_floors + pair terms from the ClearanceTable), κᵀλ and u-gap values.

**D-007 decided (this proposal's recommendation):** presolve **ON** for all optimality/feasibility solves; presolve **OFF + dual simplex + threads=1 + fixed random_seed** for any solve whose ray we intend to extract (rays must live in the original variable space; HiGHS postsolve of dual rays is historically incomplete/opaque — exactly the "obscured ray provenance" §6.8.1 warns about). Mechanically: `ceiling-lp` exposes `solve_for_ray()` as a distinct method that sets the option bundle, re-solves cold on the restricted LP (small), and returns `DualRay` in original space; sign/scale conventions pinned by a 2-variable infeasible toy with a hand-computed ray (`t_lp_farkas_toy`). Recorded as D-007 (number reserved since M0 precisely for this); master (M4) inherits the same method.

### 3.5 `ceiling-lp` and the D-016 spike (execute at M3 session-A open)

Spike acceptance criteria, in order, against the `highs` crate on stable MSVC with `--locked`:
1. builds offline-after-fetch on the pinned toolchain (cmake + C++ present — record as a packaging constraint against D-035);
2. surface exposes: option set (presolve, solver, threads, random_seed), status codes, dual values, **dual ray** (`Highs_getDualRay`), basis get/set (M4 warm starts);
3. determinism: two identical solves bit-identical duals with threads=1.

If (2) fails in the safe wrapper: drop to `highs-sys` FFI inside `ceiling-lp` only (scoped unsafe + D-entry). If (1) fails outright: **fallback F-LP-RATIONAL, pre-recorded** — a textbook exact-rational primal simplex over the *restricted active set only* (active sets are hundreds of arcs; Stage 1 calls it only on stall; certificates come out exact, which is a strict honesty upgrade at a speed price). The architecture is unchanged either way — that is why `ceiling-lp` is a seam. Spike result recorded as the D-016 execution + G-HIGHS-RAY closure (it has been open since M1).

### 3.6 transport.json (schema lands with owning stage, D-037)

`transport/1`: per-net flow decompositions (arc-id → net-id → flow, BTreeMap), λ field (arc-id → f64), `lb_discrete`, `lb_certified`, `t6_constant` + `via_charge` PROVISIONAL blocks, ε schedule, grid summary (cell/arc counts per layer, rho_mesh, grid_r_max), `farkas` (nullable). Canonical writing rules inherited from `run::artifacts`. Resume: Stage 2 consumes only this artifact (T-RESUME discipline, M7).

---

## 4. Module 4 — homotopy/spine (`ceiling-homotopy`), interface level

### 4.1 Frozen surface (Appendix E.4, Rust casing per D-038 api-map)

```rust
// spine.rs
pub fn build_spines(board: &Board) -> Result<BTreeMap<Layer, Spine>, Fail>;
// constants.rs
pub fn compute_constants(spine: &Spine, board: &Board, grid: &Grid, layer: Layer) -> SpineConsts;
pub struct SpineConsts { g_diff: …, g_twist: …, g_pair: …, g_min: Enc }   // all Enc; budgets consume .lo
pub fn word_budget(cost_hi: f64, c: &SpineConsts) -> u32;                  // W(U) = floor(U/g_min.lo) + 1
pub struct BudgetAccumulator;  // new(consts, budget_hi); push(letter) -> Alive|Pruned  — the §6.4.4 per-transition form
// words.rs
pub fn reduce(w: &Word) -> Word;            // idempotent; the ONLY mutation
pub fn concat(a: &Word, b: &Word) -> Word;  // reduce-on-append
pub fn crossings_of(pl: &Polyline, spine: &Spine) -> Word;   // exact crossing tests
```

`BudgetAccumulator` is the M3 deliverable the M4 pricing lift will consume natively; shipping it now with its own tests means M4 cannot re-derive it loosely.

### 4.2 Spine construction (§6.4.1 letter)

Per layer: hole anchor = lexicographically least (x, then y) boundary vertex of each hole; outer anchors at arc-length quantiles of the outer boundary (snapped to int points on the boundary chain); connect outer-anchor→hole-anchor by shortest path in the **visibility graph** over obstacle vertices + anchors (visibility test = exact `seg_intersects` == Disjoint/Touch-at-shared-endpoint against all obstacle edges), computed **sequentially with previously chosen spine arcs dilated by SPINE_SEP_NM and added as obstacles** (new tolerance, proposed 16 nm; safe direction: affects constant quality and construction success only — T3.1 holds for ANY disjoint spine; disjointness itself is *verified*, not assumed, see T-SPINE-DISJOINT). Construction failure after one δ-doubling retry → `Unknown` (honest stopping; a spine failure on real boards is a bug signal we want loud). Quality pass per spec: 20 candidate outer-anchor assignments (seeded stream, sorted evaluation), keep max g_min — evaluated with the grid lower bounds, constants only.

### 4.3 g-constants: two engines, LOWER bound is the product

The spec's own directional note (§6.4.2: "the SMALLER is used — lower bound direction is what T3.1 needs") is promoted to the module's central invariant:

- **Grid LB engine (M3, sound):** multi-source Dijkstra on the corridor dual CSR with **portal-to-portal weights**: the arc (A→B through portal e) costs `min-dist(e_prev, e)` — any continuous path crossing portals e_prev then e travels at least the exact segment-segment distance between them (`dist2_ss` + sqrt_enclosure .lo). Seed all cells intersecting σ_i at 0; read min over cells intersecting σ_j. Start/end cells contribute 0 — sound. This yields **certified lower bounds** g_diff_lb(i,j).
- **g_twist(i):** same computation in the cut space: cells crossed by σ_i are duplicated into left/right bank copies (side classification of each portal by exact orient against σ_i, symbolic left-shift rule at Touch cases — same rule as crossings_of, one implementation); dual arcs crossing σ_i severed; multi-source from left-bank copies, read right-bank copies. Severing only removes options ⟹ still a lower bound of the cut-space geodesic.
- **Visibility UB estimate (reporting + quality pass only):** shortest path in the polygon-vertex visibility graph, lengths as enclosure .hi. Reported next to the LB per the spec ("report both"); never consumed by budgets.
- **M5 upgrade path (recorded in traceability + STATE NEXT):** module 10's funnel refines the LB toward the true geodesic; `SpineConsts` carries `Enc` so the upgrade is a value tightening, not an interface change.

**g_pair table:** signed letters (i, ±); entries: same spine (necessarily same sign in a reduced word — +i,−i cancels, so it never appears adjacent) → g_twist_lb(i); distinct spines → g_diff_lb(i,j) regardless of signs (sign-dependent sharpening is a recorded future refinement, table shape already signed per §4.4's Spine type). Every entry documented as "certified lower bound on the arc length any representative travels between these consecutive crossings".

### 4.4 Words and exact crossing tests (the seg-crossing hard problem)

Letters from a polyline walk against spine polylines, with the **symbolic left-shift rule** for all degeneracies: conceptually the spine is displaced infinitesimally to its left; concretely, walk the path maintaining a side state ∈ {−, 0, +} w.r.t. the spine curve (exact orient tests only, bbox-pruned candidates); a −→+ transition emits +i, +→− emits −i; 0-runs (Touch at vertices, collinear Overlap segments along the spine — both classified exactly by `seg_intersects`'s Touch/Overlap variants from M1) collapse into the single transition their endpoints imply, or no letter if the path returns to the same side. This rule is: exact (orient only), deterministic, total (every degenerate contact has a defined outcome), and consistent between crossings_of and the bank-side classification in g_twist (one shared implementation). Free reduction: stack; `reduce` idempotent; reduced-ness is a debug-asserted invariant on every mutation (I5).

### 4.5 T-T31 and the M3-honest rendering of "refined value"

The anchor (§2.7): disk obstacle r = 1, terminals at d = 3, far-side spine; L(k) = 2√8 + (2πk − 2·arccos(1/3)); bound 2π(k−1); per-letter increment exactly 2π = g_twist. The 1e-6 tightness of a *computed* g_twist on a true disk needs arc-aware geodesics — module 10 (M5). M3-honest rendering, three legs, none vacuous:

1. **Belt-formula leg (real code, tight):** a `belt_length(center, r, a, b, wraps: k) -> Enc` helper in homotopy (tangent chords via module 1's `tangent_geometry` exact t², wrap angles via `atan2_enclosure`/`pi_enc`, arc terms r·φ outward-rounded) computes L(k) for k = 1..6; assert |L(k) − closed_form(k)| ≤ 1e-6 and L(k) − L(k−1) = 2π within 1e-6 and L(k) ≥ L(1) + 2π(k−1) − 1e-9 (the T3.1 bound with g_twist = 2π). This is §14's sanctioned pattern (compare against the codebase's own validated closed-form helper); the helper is later cross-validated by T-T1-FD at M5.
2. **Accumulator leg:** feed SpineConsts{g_twist = 2π enclosure} to `BudgetAccumulator`; assert the per-letter increment and that a budget of L(k) admits exactly words up to length k on this family (prune boundary exercised both sides).
3. **Generic-engine leg (micro-fixture, §6.4.4):** polygon-disk (4096-gon) board, ray spine; assert grid-LB g_twist ∈ [2πr·(1 − ε_poly − ε_portal), 2πr] with ε_poly the exact polygonalization deficit and ε_portal the derived portal-LB slack at grid resolution — bands DERIVED, not tuned (the M1 kernel builder's anti-vacuity discipline). The spec's "refined value within 1e-6" clause is satisfied at M3 by leg 1 on the true-disk anchor and upgraded to the funnel-computed value at M5 — this rendering and the upgrade obligation are recorded in the D-slate and traceability (judge should confirm; also in open questions).

---

## 5. FEAS-1 generator + λ heat-map (fixtures)

**gen_feas1** (fixtures crate bin) emits the §8.3 recipe exactly: 30×30 mm outline; 2 copper layers, 1 oz (35 µm) outer both; FR-4 core h = 0.8 mm, eps_r 4.5 (the Appendix G stackup fragment verbatim); centered 16-pad QFN (0.5 mm pitch, pads 0.25×0.6 mm), two 2-pad edge connectors (opposite edges), 4-pad power block; 6×4 mm keepout offset top-right; nets N1–N4 (SIG, 50 Ω ± 10 % layer 0), N5/N6 diff pair (90 Ω, skew ≤ 50 µm), N7 power 2.0 A ΔT ≤ 20 K, N8 ground stub; **plus** `feas1.netmap.yaml` (classes) and `feas1.rules.yaml` (the deliberately non-transitive clearance table: SIG-SIG 0.15 / SIG-PWR 0.3 / PWR-PWR 0.4 / wall 0.2 mm). Mechanics: the generator builds the S-expression text with a small builder module (fixtures are code, reviewed like code), then **round-trips through `io_kicad::parse_bytes`** and asserts structural invariants (8 nets, 24 pads, keepout present, stackup numbers) — the module-2 parser is the gate the emitted text must pass, per its ingest contract. Committed outputs + `t_feas1_stable` (regenerate == committed bytes; determinism of the generator itself).

**Stage-1 wall-clock gate:** `t_perf_stage1` (tests/perf): run `ceiling stage1` on FEAS-1 three times, assert median < 5 s (Part XI gate; same-host caveat documented like D-009). Sizing sanity: GRID_R_MAX = max(2·0.5 mm, 42.4 mm/400 ≈ 106 µm) = 1 mm ⟹ O(10³) triangles/layer ⟹ GK on ~10³–10⁴ resources is comfortably sub-second; the 5 s budget guards regression, not feasibility.

**λ heat-map PNG (docs artifact, not a test):** `gen_feas1_heatmap` bin: rasterize per-cell λ (filled triangles, int scanline fill ~150 lines, 256-entry viridis-like const table, both layers side by side, log-normalized), encode via the `png` crate with pinned settings; committed once to `docs/design/feas1-lambda.png` at M3 close. Visual sanity per Part XI ("a real tool; not a test").

---

## 6. Hard problems — settled positions (task list, one line each)

1. **Exact seg-crossing for words:** symbolic left-shift side-state walk, orient-only, Touch/Overlap totalized — §4.4.
2. **Corridor grid on int-nm with exact predicates:** spade behind an exact 4-point validation gate; snapped Steiner points; boundary chain replacement with the ≤ 1 nm slack folded into the T6 loss — §3.1.
3. **Capacity/area-charge currency:** per-net usage under-estimate lemma (w_min + clamped half-min-clearance); via charge min(area/w_loc, 2r), PROVISIONAL, single-inventory surfacing — §3.1.
4. **GK scaling arithmetic:** width-independent form verbatim; float-range table proves no under/overflow at ε = 0.08; directed rounding at the scale and every LB boundary — §3.2–3.3.
5. **Honest LB enclosures:** LB by Lagrangian re-certification at emitted λ (never by trusting the loop); κ.hi/κ.lo direction comments; clamp-and-report — §3.3.
6. **HiGHS binding + Farkas mechanics + D-007:** ceiling-lp seam; spike criteria; presolve OFF only for ray solves; full-graph ray validation before emission; F-LP-RATIONAL fallback — §3.4–3.5.
7. **Multi-source Dijkstra on CSR:** shared `csr.rs`/`dijkstra.rs` in transport, (dist, id) heap ordering, no petgraph — §2, §3.2.
8. **FEAS-1 through module 2:** generator text validated by parse_bytes round-trip; fixtures-are-code with byte-stability test — §5.
9. **Determinism:** BTreeMap everywhere, content-hash ids for grid entities, sorted folds, RNG-free hot loops with the §3.2 deviation recorded, seed streams fingerprinted — §3.2.

---

## 7. Test list (write before implementation, §0.3)

**Mandatory gates (T-\* bijection, traceability rows added):**
- **T-T31** — three legs per §4.5 (belt helper 1e-6; accumulator increment 2π; polygon-disk micro-fixture with derived bands), k = 1..6.
- **T-HSIG-REDUCE** — proptest: reduce idempotent; reduce(a·b) == reduce(reduce(a)·reduce(b)); w·w⁻¹ → ε; random degenerate contacts (paths sharing spine vertices, collinear runs) give side-rule-consistent words; Direct-path persistence per the M1 lesson.
- **T-SPINE-DISJOINT** — 50 seeded random boards (testkit strategy: rect outline, ≤ 6 disjoint convex holes): all spine-arc pairs exactly Disjoint by seg_intersects over all segment pairs; each arc simple (self-pairs Disjoint or consecutive-Touch only).
- **T-GK-FEAS** — FEAS-1 + 10 seeded random boards: post-scaling, per-resource Σ scaled usage ≤ κ.hi, with round-down scale and round-up usage fold so the assert is machine-honest; failure = InternalError class.
- **T-GK-LB** — the 5 analytic corridor instances (below): assert LB_discrete ≤ discrete OPT (exact LP at tight tolerance + margin) AND LB_certified ≤ continuum OPT (analytic closed form). The second assert is the **empirical validation of the PROVISIONAL T6 constant** — a failure is theorem-alert-adjacent (§8.7/Q20 procedure), not a test to loosen. Advisory (non-gate) tightness line: LB_certified ≥ 0.5·OPT on instances 1–3, to catch vacuous clamping.
- **T-FARKAS-CUT** — oversubscribed two-channel fixture (below): stall path exercised; validated ray emitted; cut polyline's free length measured by an **independent test-local routine** (exact clipping vs obstacles via module-1 primitives; demand by straight-stack sum — fixture designed with uniform clearances so stack == DAG, removing the module-8 dependency that doesn't exist until M4); assert capacity < demand. Marker comment + traceability note: checker-side 6.13.3 verification completes at M6 (same pattern as T-ROUNDTRIP's M6 half from M1).
- **T-LAMBDA-CS** — ε ∈ {0.08, 0.04, 0.02} on instances 2/4 + FEAS-1: both residual terms nonneg; residual(0.02) < residual(0.08); halving ratio within [0.3, 1.0] (diagnostic band, documented as advisory tightness).
- **Stage-1 budget** — t_perf_stage1 median-of-3 < 5 s on FEAS-1 (gate; same-host).

**The 5 analytic T-GK-LB instances (all direct Board structs, int nm, hand-computable):**
1. Empty rectangle, one net across: OPT = straight distance.
2. Single channel of width exactly 2·(use₁+use₂), two nets: OPT = 2 near-straight paths (analytic).
3. Wall with one gap: OPT = polyline around the gap (analytic).
4. Two channels, two nets, each channel fits one: OPT = the assignment sum.
5. Two-layer with mid-board block on L0: OPT = path + c_via·2 + charge effect; exercises via arcs and area charges end to end.

**Unit/property (selection):** t_grid_validation (planted inverted-triangle / missing-constraint boards rejected); t_grid_area (V4 exact shoelace); t_kappa_direction (κ.hi ≥ true ≥ κ.lo on hand cases); t_usage_lemma (random clearance tables: Σ use_n ≤ brute-force stack demand, 1000 cases); t_via_fit (exact disk-fit vs planted near-miss at 1 nm); t_dijkstra_csr (vs brute Bellman-Ford on random graphs, tie determinism); t_gk_termination_bound; t_lb_lagrangian (LB(λ) ≤ LP OPT for random λ ≥ 0, solver-checked); t_t6_clamp; t_lp_farkas_toy (ray sign/scale pinned); t_ray_validation_rejects (planted restricted-only-infeasible instance: active-set growth path exercised — **the test that proves the soundness trap is closed**); t_farkas_disconnect; t_cut_chaining; t_portal_lb_sound (portal-LB ≤ visibility-UB always; equality cases); t_gtwist_banks (side classification on planted Touch cases); t_belt_helper (vs closed forms, multiple r/d); t_spine_retry_unknown; t_feas1_stable; t_seed_pin extension (two new module streams, no perturbation); t_word_budget (W(U) arithmetic + accumulator ≡ global-W dominance on random words).

---

## 8. Failure modes enumerated (§0.3)

1. **Unsound g over-estimate** (kills pricing soundness at M4) — killed structurally: budgets consume only `.lo` of LB-engine values; UB engine's type does not flow into SpineConsts budget fields.
2. **Restricted-LP false certificate** — killed by mandatory full-graph ray validation + t_ray_validation_rejects.
3. **LB above true optimum** (dishonest gap for the life of the project) — killed by Lagrangian re-certification with directed rounding + T-GK-LB's continuum assert + I6.
4. **Grid invalidity from float CDT** — killed by the exact validation gate; InternalError, never silent.
5. **Silent PROVISIONAL constants** — killed by the single-inventory rule (schema fields + report ASSUMPTIONS + GAPS cross-check).
6. **Nondeterminism** (float-order folds, hash iteration, spade internals) — sorted folds, BTreeMap law, determinism gate runs stage1 on FEAS-1 twice at M3 close.
7. **Degenerate crossings mis-lettered** — one shared side-rule implementation + proptest degenerate families.
8. **GK numeric drift** (subnormal l, zero bottleneck) — range analysis + finite/positive asserts + κ ≥ 1 nm from validation.
9. **Spine construction failure on adversarial boards** — retry then honest Unknown; never a forced invalid spine.
10. **highs unbuildable on MSVC** — ceiling-lp seam + F-LP-RATIONAL fallback; architecture unchanged.

---

## 9. Decisions slate (numbers assigned at integration; M1 ended at D-060)

- **TD-1** ceiling-lp crate: solver seam, option bundles, determinism pins; executes/closes D-016 spike; G-HIGHS-RAY closed with the spike verdict; F-LP-RATIONAL fallback pre-recorded.
- **TD-2 (= D-007, reserved number)** presolve OFF + dual simplex + threads=1 for ray-extraction solves; ON elsewhere; ray always validated full-graph before emission.
- **TD-3** CDT = spade behind exact validation gate (executes D-017's M3 clause); hand-rolled incremental CDT fallback pre-recorded; boundary-snap slack folded into T6 loss (M-GRID-SNAP).
- **TD-4** Stage-1 currencies: per-net usage under-estimate lemma; via charge min(area/w_loc, 2r) PROVISIONAL; a_n seam fn = 1.0 (M-STAGE1-NOMINAL).
- **TD-5** LB policy: Lagrangian re-certification + θ-sweep; κ.hi/κ.lo direction map; clamp-and-report; PROVISIONAL single inventory.
- **TD-6** g-constants: portal-LB grid engine (sound) + visibility UB (advisory); budgets consume .lo only; funnel refinement recorded as M5 upgrade; SPINE_SEP_NM = 16 nm new tolerance (safe direction: construction quality only).
- **TD-7** T-T31 M3 rendering (three legs; belt helper satisfies the 1e-6 clause; M5 upgrade obligation in traceability).
- **TD-8** GK tie-breaks deterministic-by-id; §3.2 RNG-tie-break letter deviation recorded; streams still fingerprinted.
- **TD-9** T-FARKAS-CUT interim geometric verification test-local at M3; checker 6.13.3 completes it at M6 (marker + traceability, T-ROUNDTRIP precedent).
- **TD-10** heat-map: png crate + own rasterizer; committed artifact, not CI-regenerated.

New tolerances: SPINE_SEP_NM, ACTIVE_FRACTION (Farkas active set, safe direction: affects which certificate attempt succeeds first, never validity — validation is the gate), σ_cost mixing const (advisory) — all with Consumed-by + Safe-direction lines (doc gate enforces).

---

## 10. Session split (2 sessions per Part XI) and budgets

**M3a (grid + spine + words + LP spike):** D-016 spike first (it can reshape ceiling-lp); core::model via-exclusion home; grid.rs (CDT wrap, validation, CSR dual, κ, via sites, grid_r_max); csr/dijkstra; spine construction + words + crossings_of; T-SPINE-DISJOINT, T-HSIG-REDUCE, grid/dijkstra/LP unit tests green.
**M3b (GK + duals + Farkas + constants + fixtures):** gk.rs; duals.rs (λ, LB pair, T6 surface); farkas.rs (+D-007); constants (portal-LB engine, banks, g_pair, accumulator, belt helper); T-T31, T-GK-FEAS, T-GK-LB (+ the 5 instances), T-FARKAS-CUT (+ fixture), T-LAMBDA-CS; gen_feas1 + rules/netmap YAMLs + t_perf_stage1 + heat-map; records (D-slate, GAPS updates, traceability rows, STATE, §7.6 UNDECIDED line restamped M4-M7 — the M1 integrator's standing instruction).

Line budgets (Python-calibrated §6.4 ~1000 / §6.5 ~1200; M1 precedent D-060: Rust runs ~+40–50 %): homotopy ≤ ~1500, transport ≤ ~1800 product lines before a D-entry is owed; ceiling-lp ~300. Watch and record, don't hide.

---

## 11. Weakest points (pre-audit honesty)

1. **The via area-charge formula** is the least-derived number in the design; the min() clamp argument is one paragraph, not a proof. It is PROVISIONAL, surfaced, and LB-directionally argued — but an adversary should attack it first (instance 5 is the only test that exercises it end to end).
2. **T-T31's 1e-6 leg validates the belt helper, not the generic engine.** Honest and recorded, but a reader skimming the gate list could over-read it; the note text in the test file must state the M5 upgrade obligation verbatim.
3. **spade's internal f64 predicates** on adversarial near-degenerate inputs could produce triangulations the validation gate rejects (InternalError) on some random board in T-SPINE-DISJOINT's 50 — if that fires, the hand-rolled fallback becomes real M3 work (schedule risk, not soundness risk).
4. **The 5 s gate is same-host empirical**; a CI hardware change moves it. Median-of-3 + documented host assumption is the mitigation, same shape as D-009.
5. **Portal-LB looseness** on zigzag corridors could make g_min small and W(U) large at M4 — a performance cliff deferred to the funnel upgrade, worth a measured number in the M3 close report.
