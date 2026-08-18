# M3 module 5 transport (SYNTHESIZED)

#M3 #law-numerics #law-checker #law-traceability #law-stopping

Date: 2026-07-12. Judge/synthesis of the three independent M3 proposals; verdict, scoring, and cross-cutting rulings in [[Design Notes/M3 module 4 homotopy (SYNTHESIZED)]] §0. Sources: the full 462-line directive, M0/M1 synthesized notes, [[Sessions/2026-07-12 M1 integration]], [[Audit/M1 round 1 — math]], repo records at `0f37b34`, the three M3 proposals (read in full).

**Builder's blueprint for module 5** (§6.5 entire; licensed by T4.1 §2.8, T6/T8 §2.12 [proven-sketch]) in `ceiling-transport` {grid, gk, duals, farkas} + new crate `ceiling-lp`. Gates owned here: **T-GK-FEAS, T-GK-LB, T-FARKAS-CUT, T-LAMBDA-CS** (Stage-1 budget + heat map live in the fixtures note).

## 0. Organizing doctrine

**Nothing trusts the MWU loop; every published number is self-certifying.** GK is a λ generator. LB_discrete is re-derived by weak duality at the emitted λ (valid for ANY λ ≥ 0). Farkas rays are validated by the T4.1 linear pass on the FULL graph AND licensed by an exact geometric re-derivation before emission ("Farkas finds, geometry licenses"). PROVISIONAL constants (T6, via charge) surface through one inventory: artifact fields + report ASSUMPTIONS + docstrings citing gaps.

## 1. Licensing restated (§0.3)

- **T4.1 [proven]**: the multicommodity LP has duals (u_n, λ ≥ 0); optimal flows ride λ-inflated shortest paths (CS); infeasibility ⟺ Farkas ray with all λ-inflated reduced lengths ≥ 0 and Σ_n[u_n(t)−u_n(s)] > κᵀλ; verification is a linear pass. Weak duality: any λ ≥ 0 certifies LB(λ) = Σ_n dem_n·dist_{c+λ}(n) − κᵀλ.
- **T2.2-N [proven]**: dem ≤ length for every cut in every legal routing — a cut certifies because direct measurement confirms it, never because an LP said so.
- **T6/T8 [proven-sketch]**: tightness/rate only; LB_certified = LB_discrete − loss per §6.5.3, PROVISIONAL wherever it surfaces (G-T6-CONST); I6 (LB_certified ≤ LB_discrete ≤ incumbent.lo) asserted where all exist.

## 2. Crates and dependencies

| Crate | Change | deps.toml internal | external |
|---|---|---|---|
| `ceiling-lp` (NEW, 24th member) | HiGHS seam | {core} | highs (or highs-sys; spike §9) |
| `ceiling-transport` | real | {core, run, lp} | — |
| `ceiling-homotopy` | real | {core, run, transport} | — |
| `ceiling-cli` | stage1 wiring | += {transport, homotopy} | += png (heat map encode) |

`ceiling-lp` rationale: HiGHS serves transport (M3), master (M4), fiber phase-1 (M5) with identical non-negotiables (threads=1, fixed seed, presolve switch, dual-ray extraction, basis get/set for M4 warm starts); one audited surface; any `unsafe` (highs-sys route) confined here (D-entry per unsafe_code=deny). LP/png never enter the checker closure (deps gate).

Foundation items (first M3 commits): `core::model` via-exclusion home (additive; keepout `(vias not_allowed)` → per-layer via-placement exclusion, D-050 amendment per the M1 handoff); `ModuleName::{Homotopy, Transport}`.

## 3. Grid construction (`grid.rs`) — own CDT with module-1 predicates (D-M3-05)

**Own CDT, not spade** (2-of-3 proposals + Tier-A reasoning): the Stage-1 CDT is reused by module 7 as the row-system triangulation (§6.7) — certificate-adjacent; D-041 delivered pure-i128 `orient`/`in_circle` for exactly this; the M1 kernel note promised M3 the lex-by-Id cocircular tie-break; M4 inserts via centers incrementally with exact predicates; spade's determinism is assumed-not-proven. **Pre-recorded schedule fallback**: spade behind the validation gate below — invoke only via D-entry if own-CDT slips session 1.

- **Inputs**: Board (outline + per-layer obstacles + via exclusions), spine chains from module 4 (`&[(SpineId, Polyline)]` — plain geometry, no homotopy import), `fn grid_r_max(board) -> Nm` homed here (D-039): `max(GRID_R_PITCH_FACTOR·max_pitch, board_diag/GRID_R_DIAG_DIVISOR)`; **max_pitch = max over footprints of (min pad-center spacing within the footprint)**, none → diag term alone (ratified; tightness-only).
- **Insertion**: incremental Bowyer–Watson, vertices sorted by content-hash Id; cocircular ties (in_circle == Zero) lexicographic-by-Id (§3.2, the M1 promise); constraint edges = outline + obstacle edges + spine chains with typed labels {Boundary, Obstacle, Spine(id, sign)} — Spine sign = one exact `orient(σ-direction, side)` stored at build (module 9's seam: every dual edge knows its letters combinatorially).
- **No boundary perturbation, no M-GRID-SNAP assumption**: constraint edges split ONLY at exact lattice points ON the segment (an int segment has gcd(|dx|,|dy|)−1 interior lattice points; split nearest the midpoint when gcd ≥ 2, else skip — tightness-only). Interior Steiner points (circumcenters) pass through `run::snap` (the sanctioned crossing), inserted only if strictly inside free space (exact winding) and not encroaching an unsplittable constraint; else skipped. The triangulated domain is EXACTLY the ingested free space — the kappa_snap_slack fold one proposal needed is unnecessary, dropped.
- **Refinement**: split circumradius > grid_r_max at snapped circumcenters. Circumradius² compare in f64 with conservative margin (exact compare is degree-6: a²b²c² vs 16·Area²·R² ~2^183 > u128); safe — resolution is tightness-only (documented). Snapping voids textbook termination: `GRID_REFINE_PASS_MAX = 64`, exhaustion → `warn_degraded(§6.5.1)` with worst circumradius, PROCEED.
- **V1–V4 exact validation belt** (after every build — self-proving instances): V1 every triangle strictly CCW by `orient`; V2 adjacency consistency (interior edges shared by exactly 2 opposite-orientation triangles); V3 every constraint edge present as a union of CDT edges, labels intact; V4 i128 shoelace sum == exact free-space area. Failure → InternalError with repro dump.

## 4. Dual graph, CSR, Dijkstra

- Node per triangle, arc per shared non-Boundary/Obstacle primal edge. Spine-labeled edges DO carry dual arcs (spines are not obstacles); the arc records the letter (sign flips with direction). CSR flat arrays (`indptr/indices/edge_id`, u32) + parallel `kappa: Enc`, `portal: Seg`, `centroid_dist: Enc`, `letter: Option<(SpineId, i8)>` per layer; via arcs appended after portal arcs (sorted site Id). Entity ids = content-hash of canonical vertex coordinates.
- One shared `dijkstra_csr` (preallocated binary heap, (dist via total_cmp, node u32) tie-break, multi-source zero-init) — serves GK, LB evaluation, module-4 grid cross-check, later M4 landmarks. **No petgraph** (Part X; nothing here is a prototype).
- **κ = portal free length** = `sqrt_enclosure(dist2_pp(a,b))`, stored Enc, consumed direction-consciously: **GK + LB use κ.hi** (the discrete program must relax reality — understating capacity could push the LP value above the true optimum, invalidating LB); report/display uses κ.lo; **certificates use neither** (the emission gate re-measures, §8). Every consumption site carries a `// direction:` comment.
- **Via jump sites**: at every vertex v and catalog type τ whose disk fits — exact `dist2_ps_cmp(v, obstacle_edge, r_τ²) == Greater` on every spanned layer (r_τ = drill/2 + annulus + antipad per D-053), spatial-hash pruned, via exclusions respected. Cross-layer identification: point location of v in other layers' CDTs by deterministic exact-orient walk. Jump cost c_τ > 0 (termination-critical); **area charge per spanned pass-through layer** (PROVISIONAL): `charge_len = min(antipad_area / w_loc, 2·r_antipad)`, w_loc = longest edge of the containing cell — the spec's area/width conversion clamped by the sound per-chord denial bound (a disk of radius r denies at most 2r to any chord; exceeding real denial breaks the LB direction). Applied as extra usage on the via arc against the containing cell's portals. Flagged `M-VIA-CHARGE` in transport.json + report ASSUMPTIONS.

## 5. Stage-1 currencies (D-M3-04)

- **Capacity usage per net (relaxation-preserving under-estimate; lemma ships as code comment + property test):** `use_n = w_min_n + min(s_wall(n), ½·min_m s_{nm})`. Lemma: any legal crossing set satisfies (T2.1′) demand ≥ Σ w_n + interior gaps + 2 wall gaps; each interior gap s_{ij} ≥ ½(min_i + min_j); each wall gap ≥ s_wall; summing gives demand ≥ Σ_n use_n. Under-estimate ⇒ the discrete program relaxes reality ⇒ LB-safe. Recorded `M-STAGE1-NOMINAL`; **capacity demand at w_min (box MINIMUM)** — midpoint capacity demands break the relaxation property and invite FALSE infeasibility (§8.3 itself evaluates INFEAS-1 at box minimum); "nominal = midpoint" governs the COST side only. Deviation framed for the §0.4 Dave batch.
- **Cost coefficient:** `stage1_cost_coeff(net, layer, &Stage0Result) -> f64` — **v1 returns 1.0** (cost = pure length, nm), one seam fn. CONTRACT LINE for the M4 designer (D-entry + api-map): Stage-1 cost currency must stay identical to the master objective's α_n·length (module 8 column costs = geodesic-length enclosures) or M4's root-node-equality gate fails for currency reasons; any change = D-entry + M4 co-review. Transport owns the hook; M4 owns the currency definition. (All three proposals converged on 1.0.)
- Physics consumed ONLY through `Stage0Result{boxes}` / `PhysicsBox{w_min}` in core::model (E.3 seam); tests construct Stage0Result directly (isolation from M2's in-flight code).

## 6. GK loop (`gk.rs`) — §6.5.2 normative pseudocode, f64-honest (D-M3-09)

Transcribed with the width-coefficient generalization documented (the letter's "unit-demand scaling per net demand" licenses the usage-coefficient currency):

```
eps = EPS_GK (0.08 default, CLI-overridable);  N = resource count (portal + via arcs, all layers)
delta = (1+eps)·((1+eps)·N)^(−1/eps)
l[r] = delta / kappa_hi[r]
while Σ_r kappa_hi[r]·l[r] < 1:
  for net in sorted-id round-robin:
    P = dijkstra(src_cells → dst_cells, weight = l·use_n + sigma_cost·base_n)
    f = min(remaining demand chunk, bottleneck min_r kappa_hi[r]/use_n[r] along P)   # Fleischer chunking, recorded
    route f on P;  for r in P: l[r] *= (1 + eps·f·use_n[r]/kappa_hi[r])
scale = 1/log_{1+eps}((1+eps)/delta)     # round-up denominator → round-down scale
```

- **Float-range table committed as module doc** (verified): ε = 0.08 ⇒ −1/ε = −12.5; N ≤ 10⁶ ⇒ δ ≳ 1e−76; l ∈ [~1e−84, ~1e70] — no subnormals, no overflow; `debug_assert!(l.is_finite() && l > 0.0)` per update. No log-space rewrite (recorded so nobody adds one "for safety").
- **δ-underflow guard**: computed δ < 1e−280 → `Fail::Input` naming the ε floor for this N; `EPS_GK_MIN = 0.02` (refusal beats a log-domain reformulation for v1 — ruled).
- **Termination**: κ ≥ 1 nm (validated grid) ⇒ f > 0; potential strictly increases; bound N·⌈log_{1+ε}((1+ε)/δ)⌉ computed up front, loop asserts ≤ 4× → InternalError (nontermination is a bug, §6.10.2 doctrine).
- **Feasibility restoration**: scale with `next_down` per flow; v = max_e load_e/κ_e.hi with `next_up`-folded loads; assert v ≤ 1 + `GK_FEAS_SLACK_REL = 1e-9` (drift canary, InternalError beyond), then if v > 1 rescale uniformly by 1/v. **T-GK-FEAS's "exactly" becomes a true f64 statement, no epsilon.**
- **Determinism**: RNG-free hot loop; (dist, cell-id) heap order; sorted round-robin and folds. §3.2's MWU-RNG-tie-break deviation RECORDED: float equality is not a well-defined tie event; §7.4's by-id rule is the more specific clause. Transport/Homotopy streams still created + fingerprinted (t_seed_pin), reserved.
- **σ_cost mixing** = δ/max_e base_n(e) (the letter's `+ base_cost_scale` term) — advisory const with provenance; capacity guarantees and LB validity untouched (LB comes from re-certification).
- **Multi-terminal**: primal = star relaxation per the letter (hub = terminal minimizing Σ metric-dists, k ≤ 8; usage summed — over-counting conservative for feasibility); recorded `M-STAGE1-STAR`. **The star NEVER feeds the LB** (it over-estimates; I6): `relax_n = max(max-pairwise terminal distance, MST(λ)/2)` — both certified Steiner lower bounds (any tree contains a path between every pair; MST ≤ 2·Steiner). Deviation from a literal GK-ratio reading RATIFIED.

## 7. Duals and the LB pair (`duals.rs`) — the Lagrangian doctrine (D-M3-03)

- λ[r] = l[r] normalized by the final potential (T4.1 shape), then a **1-D θ-sweep**: LB(θλ) is concave; evaluate θ ∈ {¼, ½, 1, 2, 4}, keep the max (each evaluation independently valid — the sweep only tightens).
- **LB_discrete = L(λ) = Σ_n dem_n·relax_n(c + λ·use_n) − κᵀλ**, one Dijkstra per net: distances folded `next_down`, κᵀλ `next_up`, final subtraction `next_down` — a certified f64 lower bound on the discrete LP optimum by construction (directed rounding; no blanket deflation constant). Valid for ANY λ ≥ 0 — never leans on GK convergence.
- **LP polish (unified stall rule):** after GK, if routed feasible fraction θ_est < 1 OR tightness is wanted, solve the exact LP on the active edge set: **feasible** → adopt its optimal duals as λ (polished; feeds T-GK-LB tightness gates and M4's root-node gate); **infeasible** → the Farkas path (§8). One mechanism, two exits, one certified evaluator.
- **LB_certified = LB_discrete − loss**, loss = `2·Lip_est(λ)·ρ_mesh·(Σκ.hi + Σ|μ|.hi)` rounded up (§6.5.3 verbatim; Lip_est = max adjacent-cell |Δλ|/centroid-pitch.lo; ρ_mesh = max circumradius.hi; Σ|μ| = routed usage mass). Clamp at 0 **and report it**. PROVISIONAL single inventory: transport.json `"t6_constant": {value, status: "PROVISIONAL", gap: "G-T6-CONST"}` + `"via_charge": {formula, status: "PROVISIONAL"}`; report ASSUMPTIONS lists both; docstrings cite G-T6-CONST (pending journal constant, state v4). Assert LB_certified ≤ LB_discrete (I6 half live at M3).
- CS residuals for T-LAMBDA-CS: ρ(ε) = [Σ_P f_P·(len_{c+λ}(P) − dist_{c+λ}(net))]/cost_total + [Σ_r λ_r·(κ_r − load_r)]/(Σλκ + guard) — both terms nonneg by construction.

## 8. Farkas extraction (`farkas.rs`) + D-007 + the emission gate (D-M3-02, D-007)

Two entry paths (§6.5.4): (1) **disconnection** (unreachable at zero congestion): BFS reachable set; boundary dual arcs → primal edges → chained polyline(s), sorted-Id walk; emit via the gate below. (2) **LP-infeasible active set** (from §7's stall rule): active set = arcs with λ ≥ λ_max·`ACTIVE_FRACTION` ∪ flow-carrying arcs ∪ 1-ring; dual ray from `ceiling-lp::solve_for_ray`.

- **D-007 FILLED (reserved number; pull-forward from M4 recorded — §6.5.4 hits the identical issue now; module 8 inherits):** presolve ON for optimality/polish solves; **OFF + dual simplex + threads=1 + fixed random_seed for any solve whose ray is extracted** (HiGHS postsolve does not guarantee original-space dual rays); a distinct `solve_for_ray()` on ceiling-lp; ray sign/scale pinned by a hand-computed 2-variable infeasible toy (`t_lp_farkas_toy`).
- **Restricted-set soundness trap made structural**: restricted-LP infeasibility does NOT imply global infeasibility. Extend λ by 0 off-set, u_n by λ-inflated shortest-path distances; run the **T4.1 linear pass on every arc of every layer**: reduced lengths ≥ 0 (outward rounding), Σ u-gaps > κᵀλ strict (lhs `next_down`, rhs `next_up`). Fail → grow active set ×2, ≤ `ACTIVE_GROW_MAX = 4`, then full-graph LP; a validated full-graph failure → InternalError. `t_ray_validation_rejects` (planted restricted-only-infeasible instance) proves the trap closed.
- **Certificate-emission gate — Farkas finds, geometry licenses**: a Level-0 certificate is emitted ONLY after an exact int re-derivation from board geometry: cut free length by exact clipping (core::exact); demand as the **certified lower bound** Σ w_min + (k−1)·min-pair-clearance + end terms per free segment, min over assignments of separated nets to free segments; demand > free length must hold in ints. Consequences: the PROVISIONAL via charge can never taint a certificate (Level-0 cuts restricted to all-layer-spanning polylines — via-independent by construction; via-charged rays price repairs only, stated in the report); an LP false positive degrades to `Unknown{reason: "LP infeasible but geometric recheck failed", retry_hint}` — never a wrong certificate (Law 5).
- **demand_nm semantics pinned NOW for M6** (milestone-bleed ruling): certified LOWER bound at box-minimum widths + additive `demand_kind: "lb_v1"`; the M6 checker's §6.13.3 DAG dem is ≥ this by T2.1′, so "dem > capacity" only strengthens (direction in the schema comment). **`master::chain_dag` is NOT pulled forward** (an M4 leaf without its gate context is a half-tested certificate component; the LB suffices for every M3 fixture — FARKAS-2CH is uniform-clearance so LB == DAG there, asserted in-test). Contract note to the M6 checker designer in traceability.
- Certificate payload (F.2 shape): cut polyline(s), layer set, separated nets (BFS side classification of terminals), members (w_floors + pair terms), free_length_nm, demand_nm(+kind), λ support, u-gap, `verification_recipe: "checker:6.13.3"`.

## 9. `ceiling-lp` and the D-016 spike (runs FIRST, session-1 foundation)

Spike acceptance criteria against `highs` on pinned-stable MSVC `--locked` (scratchpad throwaway; result recorded in DECISIONS/GAPS either way — G-HIGHS-RAY open since M1): (1) builds offline-after-fetch (cmake/C++ presence recorded as a packaging constraint vs D-035); (2) surface exposes options (presolve, solver, threads, random_seed), status, duals, **dual ray**, basis get/set (M4 warm starts); (3) two identical solves bit-identical duals at threads=1.

Decision tree (recorded): `highs` crate → `highs-sys` + ~150-line fenced safe wrapper exposing exactly {build, solve, status, ray, duals, presolve, basis} (scoped unsafe in ceiling-lp only, D-entry) → **F-LP-RATIONAL** (exact rational primal simplex over the restricted active set only — exact certificates at a speed price; sized before M3b if invoked). **clarabel is NOT in the ray/master chain** (no simplex basis for M4 warm starts; it stays the recorded fiber-SOCP plan for M5). Closes G-HIGHS-RAY.

## 10. transport.json (`transport/1`, lands with owning stage per D-037)

Fields: per-net flow decompositions (arc-id → net-id → f64, BTreeMap), λ field, lb_discrete, lb_certified, t6_constant + via_charge PROVISIONAL blocks, ε schedule, grid summary (cells/arcs per layer, ρ_mesh, grid_r_max), assumptions [`M-STAGE1-NOMINAL`, `M-STAGE1-STAR`, `M-VIA-CHARGE`], farkas (nullable), lb_provenance; canonical writing via run::artifacts. **M1-audit F3 fix adopted at first contact**: any serialized Enc-shaped pair gains a validating deserialize (reject lo > hi / NaN).

## 11. Complete test list (write before implementation, §0.3)

**T-GK-LB (`t_gk_lb`) — five derived instances, synthetic `Grid` values built in-test (unit isolation; use ≡ 1, costs dimensionless, capacities nm).** Soundness asserts gate everywhere; tightness gates ride LP-polished duals (raw-GK tightness = tracked metric — ratified):
- **C1 single corridor**: {s,t}, one edge, κ = 2e6, cost 10, demand 1e6. OPT = 10 (unit-demand currency, pinned both renderings); λ* = 0. Gates: lb ≤ 10; lb_polished == 10 to 1e-9 rel; flow = 1e6.
- **C2 forced split**: parallel e₁(κ=1e6, cost 10), e₂(κ=1e6, cost 20), demand 2e6. OPT = 30; dual u = 20, λ_e1 = 10 → LB(λ*) = 2·20 − 10 = 30 exact. Gates: lb ≤ 30; lb_polished ≥ 30(1−1e−9); both edges saturated.
- **C3 shared bottleneck**: net A paths {shared 5, detour 9}, net B {shared 5, detour 12}; shared κ = 1e6, detours 10e6; demands 1e6. OPT = 14 (B shared, A detour); **degenerate dual interval λ_shared ∈ [4,7]**, LB ≡ 14 on it — planted for §6.12.4's interval-price story. Gates: lb ≤ 14; lb_polished ≥ 14(1−1e−9); extracted λ_shared ∈ [4−tol, 7+tol].
- **C4 tight ring**: 4-cycle, κ = 1e6 cost 1 each; nets v₀→v₂, v₁→v₃, demands 1e6. OPT = 4; every edge exactly saturated; LB = 4 for ANY uniform λ = t (2·2(1+t) − 4t — robustness pin). Gates: lb ≤ 4; lb_polished ≥ 4(1−1e−9); every load == κ within one ulp-step. Drives T-LAMBDA-CS.
- **C5 multi-terminal honesty**: terminals {a,b,c}, star edges a–h = 3, h–b = 4, h–c = 5, κ = 10e6. Steiner OPT = 12; star primal = 12 (assert); pairwise {7,8,9}, MST/2 = 7.5, **relax = max(9, 7.5) = 9** → lb == 9 exact at λ = 0. Gates: lb ≤ 12; lb == 9 within enclosure.
Plus `t_lb_weak_duality` (200 seeded instances ≤ 8 nodes ≤ 2 nets: lb_discrete ≤ adapter-LP optimum·(1+1e−9)); on FEAS-1: I6 half + artifact path. A failure of `lb_certified ≤ continuum OPT` on analytic instances is **theorem-alert-adjacent** (Q20/§8.7): verify independently, report — never weaken.

**T-GK-FEAS (`t_gk_feas`)**: on C1–C5 + FARKAS-2CH pre-stall flows + FEAS-1: per-edge `next_up`-folded load ≤ κ.hi after `next_down`-scaled restoration — exact f64 ≤, no epsilon; canary v ≤ 1 + 1e-9; runs byte-equal.

**T-FARKAS-CUT (`t_farkas_cut`)** on FARKAS-2CH (full derivation in the fixtures note §3): use_n = 450 000 each, Σ = 1 800 000 > κ_total = 1 600 000; per-channel need n(k) = 600 000·k + 100 000; all five assignments geometrically infeasible; max routable 2 of 4 (700k ≤ 900k; 700k ≤ 700k exactly tight). Asserts: (1) certificate emitted, F.2 shape validates; (2) `free_length_nm == 1 600 000` exactly, re-measured by a ≤ 40-line **test-local** clipping helper on core::exact (independent of transport internals; labeled interim; traceability "checker §6.13.3 half completes M6" — T-ROUNDTRIP precedent); (3) `demand_nm == 2 500 000` (min-over-assignments = the (4,0) split), enumeration re-verified in-test, demand_kind == "lb_v1"; (4) ray linear pass green under directed rounding; u-gap/κᵀλ ratio ≈ 1.125 pinned within 5%; λ support ⊆ the two channels' dual arcs; (5) **refusal paths**: FARKAS-2CH-FEAS (ch1 widened to 2.5 mm — (3,1) feasible) emits NO certificate; a planted fabricated ray on the feasible twin is refused by the geometric gate → Unknown, never a false certificate.

**T-LAMBDA-CS (`t_lambda_cs`)**: ε ∈ {0.08, 0.04, 0.02} on C4 + FEAS-1: gates = both residual terms nonneg, ρ monotone nonincreasing, ρ(0.02) < ρ(0.08) strict; LP-polished ρ ≤ 1e-6 on C1–C4 (solver-exact CS is theorem-shaped). NO absolute raw-GK threshold (T8's rate is PROVISIONAL — false precision); halving-ratio [0.3, 1.0] demoted to tracked advisory metric.

**Unit/property**: `t_grid_cdt` (mini/FEAS-1/5 random boards: V1–V4 green; Delaunay spot-checks vs in_circle skipping constraint-separated pairs; zero-area rejected; lex-by-Id tie pinned on a cocircular 4-point plant; determinism); `t_grid_refine` (circumradius ≤ grid_r_max or degradation logged; pass cap honored; constraint sub-edge endpoints exactly on the original segment); `t_grid_labels` (planted spine chain: labeled sub-edges present, sign = pinned orient, letters survive splitting); `t_grid_capacity` (Pythagorean portal (0,0)–(3e6,4e6): κ = [5e6, 5e6] exact point; non-Pythagorean: lo² ≤ n ≤ hi², width ≤ 1 ulp; GK consumes .hi); `t_usage_lemma` (1000 random clearance tables ≤ 7 nets: Σ use_n ≤ brute-force stack demand); `t_via_fit` (vertex at exact distance r_τ → NO jump edge, strict Greater required; +1 nm → edge exists; charge pinned on a hand grid; M-VIA-CHARGE in artifact); `t_via_span_exclusion`; `t_dijkstra_csr` (vs Bellman–Ford, 50 graphs; tie determinism); `t_gk_scaling` (δ(0.08, N=4) ≈ 1.2299e-8 + scale divisor computed two independent ways, equal to 1e-12 rel — Part XIV precision-honesty); `t_gk_termination_bound` (4× assert fires on a planted stall); `t_lb_lagrangian` (random λ ≥ 0: LB(λ) ≤ LP OPT, solver-checked); `t_t6_clamp` (loss > LB → 0 + report line; C1 at λ=0 → loss 0, LB_certified == LB_discrete); `t_lp_farkas_toy` (2-var infeasible: ray sign/scale pinned; presolve both ways); `t_ray_validation_rejects` (the trap-closed proof); `t_farkas_disconnect` (walled board → direct BFS cut); `t_cut_chaining` (sorted-Id assembly deterministic); `t_transport_determinism` (two runs byte-identical transport.json on FEAS-1; different seed differs); `t_star_relax` (C5 bookkeeping); api_freeze use-tests for E.4 rows.

Failure modes (§0.3): direction inversions (.hi/.lo map); restricted-LP false certificate (full-graph pass + geometric gate + planted tests); LB above optimum (directed rounding + weak duality + C1–C5 + I6); CDT invalidity (V1–V4 → InternalError); refinement nontermination (pass cap + degradation); GK drift (range table + canary); δ underflow (refusal); highs unbuildable (seam + fallbacks); nondeterminism (BTreeMap law + sorted folds + determinism tests).

## 12. D-slate (module-5-owned; numbers at foundation) + tolerances

- **D-M3-01** ceiling-lp crate + D-016 spike + decision tree (highs → highs-sys shim → F-LP-RATIONAL; clarabel excluded from ray/master chain) + G-HIGHS-RAY closure.
- **D-007 (FILLED)** presolve policy + solve_for_ray + full-graph validation before emission + M4 inheritance; pull-forward recorded.
- **D-M3-02** certificate-emission gate; demand_nm = certified LB + demand_kind; all-layer cut restriction; via-charged rays price repairs only; M6 checker contract note; chain_dag NOT pulled forward.
- **D-M3-03** LB doctrine: weak duality at extracted λ, θ-sweep, LP-polish stall rule, directed rounding (no deflation constant), T6 loss verbatim + clamp-and-report, multi-terminal relax = max(max-pairwise, MST/2), star never feeds LB, I6 assert.
- **D-M3-04** Stage-1 currencies: usage under-estimate lemma; capacity at w_min (reported deviation); `stage1_cost_coeff` ≡ 1.0 + the M4 currency contract; via charge min(area/w_loc, 2r) PROVISIONAL.
- **D-M3-05** own CDT (Id-sorted insertion, lex-by-Id ties, typed constraint labels incl. spine signs, lattice-point-only splits, snapped interior Steiner, f64-conservative circumradius, GRID_REFINE_PASS_MAX + warn_degraded, V1–V4 belt); spade+gate fallback pre-recorded; max_pitch ratified; D-017 amended (no boolean dep at M3).
- **D-M3-09** GK arithmetic (range table, EPS_GK_MIN refusal, 4× bound, restore canary, honest T-GK-FEAS accounting, deterministic tie-breaks with the §3.2 deviation, Fleischer chunking recorded, σ_cost advisory).
- Tolerances (Consumed-by + Safe-direction; doc gate enforces): `EPS_GK_MIN = 0.02` (refuses underflow — InputError, never silent); `GK_FEAS_SLACK_REL = 1e-9` (canary; beyond it InternalError; triggers only down-scaling); `GRID_REFINE_PASS_MAX = 64` (coarser grid = tightness only); `ACTIVE_FRACTION = 0.5` (which extraction attempt runs first; validity gated elsewhere); `ACTIVE_GROW_MAX = 4` (then full-graph LP — cost, never validity). NO LB deflation tolerance (directed rounding replaces it — the urge to add one is DRIFT-WATCH material).
- GAPS: G-HIGHS-RAY closed by the spike; G-T6-CONST consumed and cited; **no new gaps**.
- Coverage ratchet at close: transport, lp → enforced = 85. Traceability: T4.1 → T-GK-LB, T-FARKAS-CUT (landed-partial), T-LAMBDA-CS; T2.2-N → the emission-gate row (checker half M6).

## 13. Ordered build plan (builder B session 1; integration session 2)

1. Foundation (shared): LP spike + ceiling-lp; core::model via-exclusion; ModuleName variants; D-slate numbers; M2 reconciliation (fixtures note §4).
2. `grid.rs`: CDT + constraints + labels + splits + refinement + V1–V4 → t_grid_cdt/_refine/_labels/_capacity.
3. CSR + dijkstra_csr + via sites/charges → t_dijkstra_csr, t_via_fit, t_via_span_exclusion.
4. `gk.rs` → t_gk_scaling, t_gk_termination_bound, T-GK-FEAS (synthetic half).
5. `duals.rs` → t_lb_lagrangian, t_t6_clamp, T-GK-LB, t_lb_weak_duality, T-LAMBDA-CS (synthetic half), t_star_relax.
6. `farkas.rs` + emission gate → t_lp_farkas_toy, t_ray_validation_rejects, t_farkas_disconnect, t_cut_chaining, T-FARKAS-CUT.
7. Integration (session 2): spine constraints wired; per-portal letters + bank-cut graph for the grid cross-check; stage1 pipeline + transport/1 + heat map + perf gate + FEAS-1 halves + t_transport_determinism; ratchet + records + §7.6 UNDECIDED restamp M4-M7 (t_report_skeleton re-pin).

## 14. Weakest points (pre-audit honesty)

1. The via area-charge formula is the least-derived number (one-paragraph clamp argument, PROVISIONAL, exercised only by FEAS-1's 2-layer smoke at M3; the analytic via instance lands with M4's pricing tests) — an adversary attacks it first. It can never taint a certificate (emission gate) or the LB direction (min-clamp); exposure is tightness and repair-pricing quality.
2. Own-CDT is the largest schedule risk; the spade+gate fallback is pre-recorded and the V1–V4 belt is engine-agnostic.
3. The stall rule (θ_est < 1 → LP arbitrates) is margin-free, so near-feasible instances cost an active-set LP solve — bounded by ACTIVE_GROW_MAX; measured on FARKAS-2CH (12.5% deficit, comfortable).
4. F-LP-RATIONAL, if the spike forces it, changes T-FARKAS-CUT's runtime profile — size before M3b (in the D-entry).
