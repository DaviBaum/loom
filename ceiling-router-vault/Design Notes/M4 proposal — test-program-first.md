# M4 proposal — test-program-first

#M4 #law-traceability #law-numerics #law-disk-invariant #law-stopping #law-checker

Date: 2026-07-12. One of three INDEPENDENT M4 design proposals (other proposals deliberately not read). Lens: own the M4 test program — every fixture number re-derived independently, instrumentation designed, gate mechanics settled. Sources read in full: the 462-line directive; [[Home]]; [[Reference/Agent Protocol]]; [[Design Notes/M0 skeleton design (SYNTHESIZED)]]; [[Design Notes/M3 module 4 homotopy (SYNTHESIZED)]]; [[Design Notes/M3 module 5 transport (SYNTHESIZED)]]; [[Design Notes/M3 fixtures FEAS-1 (SYNTHESIZED)]]; repo STATE.md / GAPS.md / DECISIONS.md (D-007 reserved-status confirmed at head); `launch-prompt.txt` STEP 2. Designed against blueprints + Appendix E only — M2/M3 are in flight; no in-flight internals consumed.

Scope: Part XI M4 = modules 6–9 (§6.6 persist, §6.7 sketch, §6.8 master, §6.9 pricing). Gates owned: T-CHAIN-DAG, T-DISK-SEP, T-MASTER-MONO, T-MASTER-WARM, T-PRICE-EXACT, T-PRICE-BUDGET, T-BRANCH-PARTITION, T-VIA-COLUMN, T-TRACE-1, T-TRACE-4, T-NOSTAGE2, T-PERSIST-SYNTH, T-SKETCH-SEED (partial), P2, D5-prep, and the M4 gate assert (root bound vs Stage-1 LB).

## 1. The traces, recomputed from scratch (§0.3 hand-execution; Q20 discharge)

### 1.1 §14.1 chain DAG (T-TRACE-1 / T-CHAIN-DAG basis) — CONFIRMED, with one spec slip flagged

All arithmetic in int nm; internal demand arithmetic in **×2 half-nm units** (see §3.2 — (w_i+w_j)/2 can be half-integral; D_x2(i,j) = w_i + w_j + 2·s_ij is always exact int).

- |e| = 4 000 000 nm (×2: 8 000 000). w_A/B/C = 600 000 / 300 000 / 500 000. s_AB = s_BC = 200 000, s_AC = 1 000 000 (non-transitive: 1 000 000 > 200 000 + 300 000 + 200 000 = 700 000 ✓ matches spec).
- D_x2(A,B) = 600k+300k+400k = **1 300 000** (0.650 mm ✓); D_x2(B,C) = **1 200 000** (0.600 ✓); D_x2(A,C) = 600k+500k+2 000k = **3 100 000** (1.550 ✓).
- Ends ×2: src→A = w_A + 2·wall = 1 000 000 (0.500 ✓); C→sink = 900 000 (0.450 ✓).
- Longest path: A→C via B = 1 300k+1 200k = 2 500k < direct 3 100k → **direct binds**. dem_x2 = 1 000k + 3 100k + 900k = **5 000 000** = 2.500 mm ✓ ≤ 4.000 → feasible; binding chain **(wall, A, C-direct, wall)** ✓.
- Earliest positions (nm): x_A = **500 000**; x_B = **1 150 000**; x_C = max(1 750 000, 2 050 000) = **2 050 000** ✓. Pairwise verify: B−A = 650k tight; C−B = 900k ≥ 600k slack; C−A = 1 550k tight (the non-adjacent bind a consecutive-only model misses by 300 000 nm ✓). End slack 1 950k ≥ 450k ✓.
- **Mutation half**: s_AC = 3 000 000 → D_x2(A,C) = 7 100 000 → dem_x2 = 9 000 000 = **4.500 mm > 4.000, violated by 0.500 mm**, emitted ChainRow names **A and C**. ✓
- **SPEC ARITHMETIC SLIP (FAQ Q20 / §0.4 batch item)**: §14.1's text literally reads "flips the verdict to infeasible with dem = 3.950 → wait: 0.500 + 3.550 + 0.450 = 4.500". The "3.950" is a slip (it is 0.500 + 3.000 + 0.450 — the (w_A+w_C)/2 = 0.550 term dropped); the document's own inline correction to 4.500 is what independent arithmetic confirms. **The test pins dem = 4.500 mm, violation 0.500 mm.** Report the slip per Q20; do not encode 3.950 anywhere.

### 1.2 §14.4 pricing micro-fixture (T-TRACE-4 / T-PRICE-EXACT basis) — CONFIRMED

Int nm: a = (0,0), b = (10 000 000, 0), p1 = (4 000 000, 1 000 000), p2 = (6 000 000, −1 000 000), r = 500 000 at both caps. Spines: σ1 straight up from p1, σ2 straight down from p2 (the straight path a→b crosses neither → ε word ✓).

- Clearance exactness: dist2_ps(p1, seg ab) = (1 000 000)² = 1 000 000 000 000 nm² > r² = 250 000 000 000 — exact int compare, pinned. Same for p2 by symmetry.
- ε geodesic = the straight segment; dist2_pp(a,b) = 1e14 is a perfect square → `sqrt_enclosure` returns the point enclosure → cost **exactly 10 000 000 nm** (assertable with `==`, no tolerance — the "exactly 10.0" of the spec is achievable because the enclosure degenerates).
- g1 word: wraps circle(p1, 500 000). Tangent chord² from a: dist2_pp(a,p1) − r² = (16+1)·10¹² − 0.25·10¹² = **16 750 000 000 000 nm² exact int** (√ = √16.75 mm ≈ 4 092 676.385 936 nm); from b: (36+1)·10¹² − 0.25·10¹² = **36 750 000 000 000 nm²** (√36.75 mm ≈ 6 062 178.477 564 nm). These are exact tangency data (via `tangent_feasible`/`tangent_geometry`), asserted to **1e-9 relative**. g2 mirrored: chord² from a = 36.75e12, from b = 16.75e12.
- Total g1/g2/g1g2 lengths: NOT hardcoded — compared against the codebase's own belt helper (M3's `belt_length` machinery generalized to a cap sequence, itself validated by T-T31 leg 1; T-T1-FD re-validates at M5). Part XIV precision-honesty rule.
- Word budget W = 2, zero congestion → **exactly four columns {ε, g1, g2, g1g2}**, ε cheapest at exactly 10.0 mm.
- Branch step (first-letter dichotomy at position 0, letter +g1): eq-child {g1, g1g2}, ne-child {ε, g2} — **2 + 2, disjoint, union = parent** (instrumented enumeration, §6.3 below).
- λ flip: inflate λ on the straight corridor's arcs until 10.0·(1+λ) exceeds the g1 column's cost (belt value ≈ 10.155 mm + arc term); the test sets λ = 0.05 on those arcs and asserts the pricing winner flips to g1 (values compared via the helper, not decimals). No spec slips found in §14.4.

### 1.3 T-DISK-SEP data (§2.5 bowtie, the M4 half) — CONFIRMED

Scaled ×10⁶ to int nm: z = (0,0); u = (−1 600 000, −300 000), a = (−1 600 000, −4 000 000); mirror u′ = (1 600 000, −300 000). Bands centered u and u′, R̂ = 1 300 000 each, s = 800 000.
- Session-B row cross-check (informative, asserted in T-BOWTIE at M5): dist(u, seg az) = |0.48 − 6.4|·10¹²/√(18.56·10¹²) = 5.92/4.308 131… = **1.374 137… mm ≥ 1.3** — old rows pass.
- Disk row: (R̂_a + R̂_b + s)² = (3 400 000)² = 11 560 000 000 000 vs dist2_pp(u,u′) = (3 200 000)² = 10 240 000 000 000 → **3.4 > 3.2 violated** — exact int compare, no square roots. T-DISK-SEP: the two bands enter the master's active-band set; **one separation round** finds the violated DiskRow (spatial-hash query radius 3 400 000 covers the pair); the row's human-readable line carries 3.4 > 3.2 verbatim. (The realization halves of T-BOWTIE land at M5; this is the row half named for M4.)

### 1.4 T-CHAIN-DAG's 5-net non-transitive instance (hand-built, oracle-checked)

§6.8's test asks for a 5-net table. Design (mm; ints in code): order A,B,C,D,E; w = 0.4/0.2/0.6/0.2/0.4; s: all consecutive pairs 0.2; skip pairs s_AC = 1.2, s_BD = 1.1, s_CE = 1.1, s_AD = 0.2, s_BE = 0.2, s_AE = 3.0; walls 0.2. Derived D: D_AB = 0.5, D_BC = 0.6, D_CD = 0.6, D_DE = 0.5, D_AC = 1.7, D_BD = 1.3, D_CE = 1.6, D_AD = 0.5, D_BE = 0.5, D_AE = 3.4; ends 0.4 / 0.4.
- Longest path: A→E direct 3.4 beats A→C→E = 1.7+1.6 = 3.3 beats A→C→D→E = 2.8 beats A→B→D→E = 2.3. **dem = 0.4 + 3.4 + 0.4 = 4.2 mm** (dem_x2 = 8 400 000), binding chain (wall, A, E-direct, wall).
- Earliest positions: x_A = 0.4; x_B = 0.9; x_C = max(1.5, 2.1) = 2.1; x_D = max(2.7, 2.2, 0.9) = 2.7; x_E = max(3.2, 3.7, 1.4, 3.8) = **3.8**. All-pairs verify: C−A = 1.7 tight, E−A = 3.4 tight, E−C = 1.7 ≥ 1.6 ✓, D−B = 1.8 ≥ 1.3 ✓ — TWO non-adjacent binds live simultaneously (sharper than §14.1).
- Test pins on |e| = 5.0 mm: dem 4.2, all five positions, binding chain; mutation: |e| = 4.0 → infeasible by 0.2 naming A and E. Every value cross-checked in-test by the P2 brute-force oracle (§6.5), so the hand numbers are never the only witness.

## 2. Module 8 — master LP & row machinery (§6.8 entire)

### 2.1 The row doctrine: one Row object, two renderings, two width policies (D-M4-ROWS — the proposal's central ruling)

The directive gives rows three jobs: (a) affine inequalities in w imposed on the FIBER (§6.10.2 consumes "the master's current row pool"); (b) LP material in the MASTER's x-space (§6.8.1 "resource rows generated lazily"); (c) human-readable certificate lines with repair gradients (§4.4). Naively using one rendering for (a) and (b) is unsound in both directions; the ruling:

1. **Pool admission (fiber-facing w-inequality): separate at BOX-MAX widths** (§6.8.3's letter). R̂ and dem are monotone nondecreasing in w, so any row that could bind at ANY fiber-feasible w is caught at box-max — box-max separation is the *completeness* direction for populating the pool. The w-form row itself is exact and unconditional; it is harmless if slack at the fiber's w*. Documented direction: "box-max ⇒ never miss a row; a missed row could let the fiber violate T2.2-R′."
2. **Master x-space cut (sketch-killing cover): valid only when violated at BOX-MIN widths.** A cover row "these m crossings/bands cannot coexist" (Σ z ≤ m−1, z = Σ_{c ∋ member} x_{n,c}) cuts integral solutions; it is sound iff the conflict holds for EVERY fiber-feasible w, i.e. iff the exact int check fails at w_min. Violation only at box-max is width-conditional and belongs to the fiber, not the master. Documented direction: "box-min ⇒ never cut a fiber-feasible sketch (P2/Law 5)."
3. **Master x-space capacity (the workhorse LP row): the additive use-form**, Σ_c x_c · Σ_{crossings of e by c} use_n ≤ |e|.hi, with use_n = w_min_n + min(s_wall, ½·min_m s_nm) — exactly M3's under-estimate lemma, hence unconditionally valid for every legal integral solution, order-free, and **count-linear in crossings** (multi-crossing columns charged per crossing — the lemma sums per crossing). RHS uses |e| enclosure **.hi** (relaxation direction — an LP row with understated RHS would push the LP value above the true relaxation and invalidate the bound; identical to M3's κ.hi map). Exact verdict tests (feasibility claims, certificate lines) never use the LP float row: they compare dem_x2² vs 4·dist2 in i128.
4. **Chain covers and order**: chain demand is order-dependent, and crossing order is a sketch datum the x-space cannot see across sketches. A chain cover enters the master only under the **order-free demand LB**: dem_anyorder_x2 ≥ Σ w_i + 2·(m−1)·s_min-over-member-pairs + 2·(wall ends) — if THAT exceeds 2|e| (exact int at w_min), no order packs the members and the cover is valid. This is deliberately the same "lb_v1" demand semantics as M3's Farkas emission gate (convergence of the two certificate arithmetics is an asset, noted for the M6 checker designer). The full O(k²) DAG at the pool's per-sketch crossing order is still run at every separation (it is the pool row, the fiber constraint, the human-readable binding chain, and T-CHAIN-DAG's subject) — the order-free LB gates only the x-space cover rendering.

Why not price full DAG demand into the master LP directly: dem is a max of affine functions (super-additive across members under non-transitive s); any single linear-in-x rendering with per-member charges is invalid when intermediate members go absent (D(A,C) may exceed D(A,B)+D(B,C) — §14.1's own point). The cover form + additive form pair is the sound decomposition. Recorded with this soundness memo in the D-entry; a worked counterexample (the §14.1 table with member B absent) ships as a unit test `t_row_rendering_sound` so the reasoning is executable.

### 2.2 Chain DAG (`master/chain_dag.rs`) — exact int, ×2 half-nm units

- All demand arithmetic in **×2 units**: D_x2(i,j) = w_i + w_j + 2 s_ij (always int); end terms w_i + 2·wall; dem_x2 vs 2|e| (exact when |e| int; vs (2|e|)² ≤ 4·dist2 i128 compare when |e| is a portal length). Public `DemandResult { dem_x2_nm: i64, binding_chain: Vec<MemberId> }` — the E.6 `dem_nm` name maps to dem_x2_nm with the ×2 convention recorded in api-map (deviation ledger; the checker contract note tells M6's 40-line dup to use the same convention, else D5 fails on odd w-sums).
- Longest path: one topological pass over the O(k²) arcs of the difference-constraint DAG in sketch order, i64 (k ≤ dozens; no overflow risk at 2^29 coords). `earliest_positions` = the same recurrence run forward, returns positions in nm ×2 (halved for emission only where exactly even, else the position is legitimately half-integral and stays ×2 — realize/M5 consumes ×2).
- Fractional separation (§6.8.2): per edge e, gather crossing atoms from active columns (x_c > 0), each atom (net, column, occurrence-index) with weight x_c, ordered per-sketch by the pool's crossing order; run the DAG per sketch-consistent group; a violated w-form row (at box-max, TOL_ROW ordering only) enters the pool with its binding chain; the x-space renderings follow §2.1.

### 2.3 Disk & feature rows (`master/rows.rs`) — the disk invariant is LAW

- Disk row per pair of distinct-center active bands, ALL triangles, adjacent or not (Law 4: globally closed invariant, never case enumeration): exact check (R̂_a + R̂_b + s_nm)² ≤ dist2_pp(v_a, v_b) in i128 (sums ≤ ~2^33 nm at the coordinate gate → squares ≤ 2^66, comfortable). Box-max R̂ for pool admission, box-min for covers (§2.1). Q7: same-net traversal pairs included with D(n,n) = w_n + s_nn (s_nn from the clearance table's diagonal; absent diagonal → s(class,class) — recorded).
- Feature rows: band vs feature vertex q and vs obstacle edge E: (R̂ + ρ_n)² ≤ dist2_pp/dist2_ps — same pattern, exact.
- **Spatial hash sizing**: grid cell = r_q = 2·R̂max_pool + s_max (all at box-max; recomputed only when the pool's R̂max grows — pools are append-only). Key = (⌊x/r_q⌋, ⌊y/r_q⌋) in a BTreeMap<(i64,i64), Vec<BandIdx>> (determinism law); probe 3×3 neighborhood → every pair within r_q is found ⇒ **one separation round suffices by construction** (T-DISK-SEP's assert is structural, not luck). Features inserted once (static). Expected O(bands) per round by the packing argument (legal bands are clearance-separated ⇒ O(1) per cell); worst case degrades to O(bands²) = the checker's own budget, never wrong.
- Separation order per §6.8: chain → disk → feature; within a species, most-violated first by TOL_ROW-quantized violation, ties by row id (deterministic).

### 2.4 Master LP, HiGHS seam, warm starts (D-007 consumed)

- Variables: x_{n,c} ∈ [0,1] per column; via activation y_v ∈ [0,1] per distinct via (id = content_hash(site, span, type)); convexity rows Σ_c x_{n,c} = 1; linking rows y_v ≥ x_c per column using v; objective = Σ cost_mid(c)·x_c + Σ c_τ·y_v (via cost lives on y, NOT in column cost — no double count; documented). Column costs = length-enclosure midpoints; enclosure widths retained per column (they feed the root gate and §6.12.5 reporting).
- **LP build = full rebuild per solve from the pool** (sorted column ids × sorted row ids → sparse triplets), then **basis set by id**: the M3 `ceiling-lp` surface promises {build, solve, status, ray, duals, presolve, basis get/set} and nothing incremental — rebuilding costs O(nnz), is dominated by the solve, and makes determinism trivial. Basis carried as sorted (id → status u8) maps for columns and rows; new ids default nonbasic-at-lower. `basis_hash` = content_hash of that map (ints only — canonical-form float ban respected).
- **D-007 (filled at M3, inherited here per the pull-forward note)**: presolve ON + dual simplex for optimality/warm solves; presolve OFF + dual simplex + threads=1 + fixed random_seed via `solve_for_ray()` for any solve whose dual ray is extracted (Benders intake verification, infeasible-node rays). Module 8 never re-decides this; it cites D-007.
- **T-MASTER-WARM mechanics**: wall time only via run::log (`lp_solve_end.wall_ms` — Instant is banned outside run::log, D-012). Gate lives in `xtask perf` (M3's D-M3-13 pattern): release build, FEAS-1 stage-3 root, iteration 10; cold = rebuild + presolve-on solve with no basis; warm = rebuild + basis from iteration 9; **median-of-3 warm < 30% of median-of-3 cold**; same-host caveat documented; a planted slow log proves the gate can fail.

### 2.5 Bound discipline (I1) — the certified-bound track

The raw RMP value is NOT monotone under column entry (more columns can only lower a minimization RMP — that is correct LP behavior, not a bug). The certified node bound is:

  bound_candidate(t) = z_RMP(t) + Σ_n min(0, rc̃*_n(t)),  bound(t) = max_{τ ≤ t} bound_candidate(τ)

where rc̃*_n = the best reduced cost found by pricing under the **search metric** (§3.5) — a certified LOWER bound on net n's true minimum reduced cost, which is exactly what Lagrangian-bound validity needs. bound() is monotone by running-max construction; **the I1 assert is on bound_candidate's constituents**: (a) z_RMP nondecreasing across row entries at fixed columns; (b) z_RMP nonincreasing across column entries at fixed rows; (c) bound() never decreases (running max — a decrease is impossible unless state is corrupted, so the assert guards serialization/resume); (d) at pricing convergence (all rc̃* ≥ −TOL_PRICE), bound_candidate = z_RMP within Σ_n TOL_PRICE. Any violation → InternalError with basis + pool dump to artifacts/repro (§6.8.6 letter). Every 25 iterations: log (LB, incumbent, gap, #cols, #rows, #open nodes).

### 2.6 Benders intake & the Row tagged union (core::model, shared with the M5 fiber)

Rows travel as `core::model::Row` (master ↮ fiber is a deps.toml fact, D-005/D-006). Full type, frozen at M4 with M5 co-review flagged:

```rust
pub enum Row {                                   // §4.4; every variant: evaluate/separate/print/repair
    Chain(ChainRow),                             // edge id, members (net, col-ref, occurrence),
                                                 // D_x2 table, binding_chain, |e| Enc + dist2 exact
    Disk(DiskRow),                               // band_a, band_b (BandRef), s_nm, dist2 exact, R̂ affine forms
    Feature(FeatureRow),                         // band, FeatureRef{Vertex|Edge}, rho_n, exact dist2
    Benders(BendersRow),                         // species: {Channel, Proximity, Wall}, sketch_hash,
                                                 // aggregated w-form (Σ y_i·row_i, y from the fiber ray),
                                                 // member row ids, human line, repair gradient duals
}
```

Affine w-forms are stored as integer-coefficient (×2 units) vectors over net widths — exact evaluation at int w is a pure i128 dot product. BendersRow's master rendering = the cover over the source sketch's columns (Σ_{c ∈ sketch} x_c ≤ |sketch| − 1) — unconditionally valid (the fiber PROVED no feasible w exists for that sketch, at the sketch's own rows); species = dominant dual mass among {chain→Channel, disk→Proximity, feature/wall→Wall} (§2.6 of the directive). At M4 the intake path is built and tested with SYNTHETIC fiber certificates (typed fixtures through core::model); the real producer lands at M5 against the frozen type.

### 2.7 master_state.json (F.4) and resume

Schema `master/1` lands at M4 (owning stage, D-037): columns [{net, sketch, cost_enc:[lo,hi], incidence:{rows:[ids], convexity:n}}], rows [{id, tag, edge, payload}], `basis` (additive vs F.4: the full sorted status maps — resume needs the basis itself, not only its hash), basis_hash, bounds {lb, incumbent:[lo,hi]|null}, tree [{node, filter:{net, prefix:[letters], forbid_next:[letters] (additive, §3.6)}, status, bound}], pool_hash = content_hash(sorted column ids ‖ sorted row ids) — the Part-X cache-invalidation key, asserted on every cache read. Written at every node boundary and every 25 iterations; read path validates (jsonschema on read, Enc-shaped pairs validated per the M1-audit F3 pattern). Resume: rebuild LP → set basis by id → warm solve → **assert resumed bound() ≥ stored lb** (I1 across the serialization boundary). T-RESUME itself is M7; M4 ships `t_master_state_roundtrip` (write → read → identical LP, identical bound to 1e-12 rel, byte-identical rewrite).

## 3. Module 9 — pricing oracle & branching (§6.9 entire)

### 3.1 The lift and the interned word state (module-4 seam honored)

- Search node = (cell u32, layer u8, WordId u32) packed into a dense `StateId` via an append-only interner (BTreeMap key → id + Vec storage); Vec-indexed dist/pred arrays; binary heap ordered by (cost `total_cmp`, StateId) — deterministic because StateIds are assigned in generation order, which is itself deterministic.
- Words: module 4's `Word` interned per pricing call into `WordId` (arena seeded with the node's filter prefix); transitions use the M3 grid's per-arc letter labels (each dual arc carries `Option<(SpineId, sign)>` — zero geometric predicates in the hot path, the M3 centerpiece consumed as designed). Transition memo: BTreeMap<(WordId, Letter), (WordId, Δlb)> caching append-and-reduce + module 4's O(1) `step_cost_lb` increment — pure word algebra, congestion-independent, so the memo is keyed by spine hash only and survives across rounds; every other cache carries pool_hash (Part X law).
- **The MANDATORY per-transition T3.1 accumulator**: module 4's `BudgetAccumulator` (push(letter) → Alive|Pruned) wraps `word_cost_lb`; M4 consumes it verbatim and never re-derives (the M3 contract). Prune AT STATE GENERATION, before heap insertion: a state is never created if a_min·word_cost_lb(w′) > U_n − 0 (a_min = 1.0 at v1 per the M3 currency contract, downward-rounded when a_n lands; smaller a_min ⇒ weaker prune ⇒ safe).

### 3.2 Costs (§6.9.2) and the per-round crosstalk precompute

Edge cost = a_n(layer, box-nominal) × centroid_dist.hi? — no: pricing is float-side objective machinery; centroid length consumed as the same f64 the transport metric uses (currency identity is the root gate's load-bearing fact, D-M3-04 contract) × (1 + λ(e)) + xtalk(e). λ(e) here = the master's arc-mapped row duals (§3.5), λ ≥ 0.

**Crosstalk increment, precomputed per round** (Σμ fixed during a round): occupancy field μ from active columns (x-weighted arc usage, folded in sorted id order); per arc e: xtalk(e) = Σ_{e′: |mid(e)−mid(e′)| ≤ R_K} K(d(e,e′))·μ(e′)·len(e)·cos²θ(e,e′), K from `ceiling-fits::kernel` (T-T7-anchored), d = midpoint distance (advisory float), θ vs e′'s dominant flow direction, **directional cos² scale PROVISIONAL** — flagged in master_state provenance + report ASSUMPTIONS (M3's single-inventory pattern). Cutoff `XTALK_CUTOFF_H_FACTOR = 8` (K/K₀ ≈ 2.4e-4 at 8h): tolerance-table entry; safe direction: "objective-only term (Q18); truncation is part of the declared v1 crosstalk model and is applied IDENTICALLY in pricing, master objective, and incumbent evaluation — consistency is the invariant, accuracy is the declared approximation." One f64 per arc per round (the marginal ∂X/∂μ is net-independent; the self-term is folded into Φ_n per §2.9). Spatial hash over arc midpoints reused from §2.3 infrastructure.

### 3.3 Search: Dijkstra + ALT, budgets, frontier control

- Dijkstra over the lift with the two prunes: (a) T3.1 accumulator at generation (§3.1); (b) ALT: 8 landmarks per layer chosen farthest-point-first from the lowest-id boundary cell, distance tables computed once at zero congestion on the **layer-collapsed pure-length graph** (via arcs at length 0, via cost dropped): h_n(u) = a_min_n · max_lm |d_lm(t) − d_lm(u)|. Admissibility memo (ships as code comment): true remaining cost ≥ a_min·(collapsed pure length) since λ ≥ 0 and xtalk ≥ 0 only inflate, dropping c_τ > 0 and layer structure only shrinks — every simplification UNDER-estimates. Prune when cost_so_far + max(h_ALT, a_min·(word_lb(w) − cost-consistent part)) ≥ U_n.
- Budget U_n = π_n − (−TOL_PRICE) ≈ π_n (convexity dual): any path costing ≥ π_n cannot price negative under the search metric, and rc_true ≥ rc_search (§3.5) makes this prune safe for true admission too.
- FRONTIER_MAX = 5e6 states (existing tolerance): overflow → escalate ε and REPORT (§7.4), never silent drops.
- Via edges: (cell, ℓ, w) → (cell′, ℓ′, w) for catalog spans whose disk fits at the cell's vertex (transport's exact via-fit sites reused, exclusions respected); cost = c_τ + Σ_spanned λ-priced area using the SAME M-VIA-CHARGE formula as Stage 1 (min(area/w_loc, 2r) — PROVISIONAL, currency-consistent by construction); word carried across unchanged (cross-layer letter contribution 0, module 4's table).
- Multi-terminal: Dreyfus–Wagner over the lifted metric for ≤ 6 terminals — DP over (StateId, terminal subset), per-branch words recorded on paths (HSig is per tree edge), merges at shared (cell, layer); FRONTIER_MAX is the blow-up backstop. > 6 terminals: iterated 2-approx + local Steiner improvement, column labeled **HEURISTIC-TOPOLOGY** (exactness then rests on branching separating topologies — the standard caveat, recorded; V3 guarantees termination). `t_dw_3term`: 3-terminal empty-board fixture vs brute-force enumeration over triangulation vertices (assumption M).

### 3.4 Columns: ≤ 3 per net per round (Q22), exact admission

Collect all settled target states with search-cost < π_n − TOL_PRICE; for each, build the candidate column (net, sketch-restriction, crossings, bands, via multiset, cached incidence), compute **rc_true exactly from cached incidence** (§6.9.4 letter: cost − convexity dual − Σ row duals × incidence); admit iff rc_true < −TOL_PRICE; sort by (rc_true total_cmp, column id); take ≤ 3 (pool-growth policy D-entry per Q22). Cost enclosure: grid-metric length (see §5 currency ruling); enclosure width recorded.

### 3.5 Reduced-cost machinery — the under-charge ruling (D-M4-RC; bound validity depends on it)

Row duals split by liftability:
- **Arc-robust rows** (additive use-form chain rows; any row whose column incidence is count-linear in arc traversals): duals mapped onto arcs as nonnegative prices — the search metric prices them EXACTLY (each traversal picks its charge; incidence is per-crossing by construction).
- **Cover rows** (chain covers, disk covers, Benders covers): incidence is NOT decidable mid-path (membership involves occurrence identity and sketch order). Their duals are **excluded from the search metric entirely**. Direction memo (the load-bearing three lines, shipped verbatim as the docstring): cover duals only INCREASE true reduced cost (≤-row, dual price ≥ 0 on members); excluding them means rc_search(c) ≤ rc_true(c) for every column; therefore (i) pricing-empty under the search metric (min rc_search ≥ −TOL_PRICE) certifies min rc_true ≥ −TOL_PRICE — CG convergence and z_RMP-as-LP-optimum remain sound; (ii) the Lagrangian bound of §2.5 uses rc̃* = best rc_search, a valid lower bound on min rc_true — bound() stays certified; (iii) the only cost is wasted candidates (rc_search < 0 but rc_true ≥ 0), filtered by §3.4's exact admission — if all candidates are filtered and none admitted, the loop proceeds to separation exactly as §5.2's "if no column added" requires; no livelock.
This single ruling is what makes "root-node bound" a certified number rather than a hope; it is the M4 analogue of M3's "nothing trusts the MWU loop."

### 3.6 Branching (§6.9.5, Q11) — prefix filters INSIDE the lift transition

- **Choice** (fully deterministic): net = argmax fractional column mass Σ_c min(x_c, 1−x_c), ties by net id; position = earliest index where the net's active (x > 0) columns' words diverge; letter g = lexicographically least (generator id, then sign) among letters occurring at that position.
- **Filter representation**: `PrefixFilter { prefix: Word, forbid_next: BTreeSet<Letter> }` accumulated down the tree — eq-child extends prefix by g (forbid_next resets to ∅); ne-child adds g to forbid_next at the same position. This is a radix partition of reduced words: eq-child = words with prefix‖g; ne-child = words with prefix p, next letter ∉ forbid_next ∪ {g} **or word ends at |p|** (shorter words belong to the ne side — the §14.4 fixture pins this: ε and g2 land in the ≠g1 child). F.4's `"prefix":[+1,-4]` maps to prefix; forbid_next is the additive schema field (recorded).
- **Enforcement is native in the transition function, never post-filter**: a transition producing reduced word w′ is refused at generation when w′ deviates from prefix at any position < |prefix|, or when |w′| = |prefix|+1 with w′[|prefix|] forbidden. Because append-and-reduce can CANCEL back below |prefix| and regrow, the check runs at every transition whose post-state freshly writes a constrained position (the reduced word's constrained positions are re-checked on every growth event — O(1) per transition since only the last letter changes). States violating a filter are never created (both children's oracles enforce natively, §5.2's letter).
- **Partition soundness assert** (production, cheap): at every branch, each parent active column's word satisfies exactly one child filter; counts |parent| = |eq| + |ne|, zero overlap → else InternalError. (T5(b) licenses the partition; the assert catches implementation drift, e.g. the shorter-word convention.)
- Node selection: best-bound (min bound, tie by node id) with depth-first plunges after each new incumbent (§5.2). Branch-tree exhaustion under U_budget → escalate to Level-2 (M7 seam; at M4 the escalation path returns the honest Unknown stub).

## 4. Modules 6 & 7 (advisory tier, small)

**Module 6 (`persist/persist.rs`, ~350 lines, licensing: heuristic/C6 — strictly advisory)**: union-find over dual cells sorted by (λ desc via total_cmp, cell id); merge along dual adjacency; ridge record (birth λ, death λ at merge, saddle cell chain); output top-K by persistence. Never on a correctness path (consumed only by module 7 ordering + via seeding). T-PERSIST-SYNTH: planted two-blob λ field on a synthetic strip grid → the inter-blob col is ridge #1; ties and K > #ridges covered.

**Module 7 (`sketch/`, ~700 lines)**: bucket Stage-1 path decompositions by (layer sequence, reduced word) — words computed COMBINATORIALLY by folding the M3 arc letter labels along each path (append-and-reduce; no geometry, no `crossings_of`). Dominant buckets (by flow mass, ties by id) seed columns with their grid path costs (taut refinement is the funnel's M5 job — §5). Conflict test: same-layer bucket pairs, the Session-A circle-graph criterion — terminals projected to the outer-boundary cyclic order, chords conflict iff endpoints interleave — with the exact-polyline-crossing test as the fallback when projections coincide; false positives/negatives affect seed quality only (nothing here is load-bearing, §6.7's letter). Greedy layer coloring across layers ordered by module-6 ridges; each color change seeds a via at the lowest-λ via-fit vertex of the crossing region (transport's exact via-fit sites; catalog disk must fit). Initial triangulation = the Stage-1 CDT per layer with active via centers inserted incrementally (exact predicates; the M1 kernel's lex-by-Id cocircular promise). POOL_INIT = 3 sketches per net-ordering variant (the existing sketch-crate knob). Output artifacted as sketch_pool.json (schema lands here, D-037). T-SKETCH-SEED at M4 = schema-valid pool + FEAS-1 yields ≥ 1 seed accepted by the root LP; the fiber-feasible half completes at M5 (landed-partial, T-ROUNDTRIP precedent).

## 5. The M4 cost-currency ruling and the root-bound gate (D-M4-ROOT)

### 5.1 Currency: grid lengths everywhere in the M4 master

At M4 the funnel (module 10) does not exist. Ruling: **every master column cost = grid-metric length** — the identical CSR arrays, centroid distances, and `dijkstra_csr` the Stage-1 solver uses (D-M3-04's contract line consumed: Stage-1 cost currency ≡ master column currency, coefficient 1.0). The cap-only belt evaluator (`pricing::belt_refine`, M3's belt_length generalized to a cap sequence, licensed by T1.2 on cap-only contact words) ships at M4 but feeds ONLY the micro-fixture assertion paths (T-PRICE-EXACT's tangency surds and length comparisons) — it does NOT price FEAS-1 columns, because mixing refined (shorter-than-grid) costs into the LP would legitimately push the root bound BELOW the Stage-1 grid LB and destroy the gate's meaning. `Column.cost_provenance ∈ {Grid, Belt, Funnel}` (additive field) makes the M5 upgrade a value tightening, not an interface change. **M5 re-basing note (for the M5 designer + Dave batch)**: when funnel costs land, root-bound-equals-Stage-1-LB ceases to be a two-sided identity (funnel geodesics < grid paths); the gate must be re-pinned at M5 as bound_root ≤ lb_stage1 + enc with the one-sided soundness story inverted — flagged now so it is a planned re-pin, not a surprise.

### 5.2 The gate: `t_master_root_bound` (the M4 milestone assert), mechanics

Literal wording: "root-node bound equals Stage-1 LB on FEAS-1 within enclosure width." Structural fact found during design: with identical currencies the master root LP (path form, full column generation, additive rows) and the transport LP (edge form) have equal optima on 2-terminal nets, but **multi-terminal nets break literal equality**: Stage-1's LB uses the certified Steiner relaxation relax_n = max(max-pairwise, MST/2) (star never feeds LB — M3 doctrine), while master columns are genuine Steiner trees (DW), so bound_root − lb_stage1 ≥ Σ_multiterm (Steiner_n − relax_n) > enclosure width whenever FEAS-1's N7/N8 are 3+-terminal. The gate as literally written is unsatisfiable for structural, not plumbing, reasons. Per Q20/§0.4 this is a report-and-render situation, not a fudge. **Normative rendering (the test)**:

1. Run Stage 1 on FEAS-1 → transport.json (λ*, lb_polished, per-net relax_n, star_n).
2. Run stage-3 root to convergence (pricing empty under §3.5, separation empty), both with Stage 2 and with --no-stage2.
3. **Per-net identity (the plumbing gate, exact)**: for every 2-terminal net, |cheapest column cost − dist_{c+λ_root}(n)| ≤ enc_width(n), where dist is recomputed by the SAME `dijkstra_csr` at the master's converged arc duals — code-path identity, catches any currency drift to the ulp.
4. **Global sandwich**: lb_polished − Σ_n enc_width(n) ≤ bound_root ≤ lb_polished + Σ_multiterm (star_n − relax_n) + Σ enc_width (star_n ≥ Steiner_n upper-sandwiches the multi-terminal excess from Stage-1 artifacts alone).
5. **Equality clause**: if FEAS-1's nets are all effectively 2-terminal (N8 stub; N7's pad cluster merged by shared-pad geometry), clauses 3+4 collapse to the literal two-sided gate and the test asserts it; otherwise the test asserts 3+4 and PRINTS the decomposed discrepancy — and the deviation from the literal wording goes in the Dave batch + DECISIONS.
6. Diagnostic dump on any failure: binding rows at root, per-net cost table both sides, Q20 procedure (independent verification before reporting).
Root-gate preconditions asserted: no cover rows active at root (expected on FEAS-1; if one IS active, it is printed and the gate compares against the transport LP re-solved with that row — honest strengthening).

## 6. The M4 test program (write before implementation, §0.3)

### 6.1 Gate tests with exact assertion data

- **T-CHAIN-DAG (`t_chain_dag`)**: §1.4's 5-net instance — dem_x2 = 8 400 000 on |e| = 5.0 mm, binding chain (wall, A, E, wall), five positions {0.4, 0.9, 2.1, 2.7, 3.8} mm, ALL pairwise gaps verified in int; mutation |e| = 4.0 mm → infeasible by 0.2 naming A and E; cross-checked by the P2 oracle in the same test.
- **T-TRACE-1 (`t_trace_1`)**: §14.1 verbatim per §1.1 — dem 2.500 mm, binding chain (wall, A, C-direct, wall), positions 0.500/1.150/2.050, consecutive-only counterfactual (1.750 violates A–C by 0.300, asserted against a deliberately crippled consecutive-only evaluator compiled test-side only), mutation s_AC = 3.000 → dem **4.500** violated by 0.500 naming A and C (the spec's "3.950" slip is documented in the test comment and pinned CORRECTED).
- **T-DISK-SEP (`t_disk_sep`)**: §1.3 — two bands (centers u, u′, R̂ = 1 300 000, s = 800 000, no shared edge), ONE separation round emits the DiskRow; exact i128 compare 11 560 000 000 000 > 10 240 000 000 000; human line contains "3.400" and "3.200"; also asserts the spatial hash actually pruned (probe counts candidate pairs < brute-force pairs on a padded scene).
- **T-MASTER-MONO (`t_master_mono`)**: 200 seeded insertions (Master module stream; synthetic pool, pregenerated valid columns + rows from a planted family): after each insertion assert §2.5's (a)–(c); at each pricing convergence assert (d). Plus the failure half: a test-only corrupted row forcing a bound decrease → InternalError + repro dump written (a gate never seen failing is not a gate).
- **T-MASTER-WARM (`t_master_warm`)**: §2.4 mechanics, xtask perf stage, median-of-3, warm < 30% cold on FEAS-1 iteration 10; planted slow-log self-test.
- **T-PRICE-EXACT (`t_price_exact`)**: §1.2 — (i) exactly four columns at W = 2, zero congestion, ε == 10 000 000 nm exactly; (ii) g1 chord² == 16 750 000 000 000 and 36 750 000 000 000 exact int, chord lengths to 1e-9 rel of the surds; (iii) lengths vs belt_refine (helper-compared, not hardcoded); (iv) λ = 0.05 on corridor arcs flips the winner to g1.
- **T-PRICE-BUDGET (`t_price_budget`)**: the instrumented never-expanded proof, §6.2 below.
- **T-BRANCH-PARTITION (`t_branch_partition`)**: §6.3 below — 2 + 2 on the micro-fixture.
- **T-VIA-COLUMN (`t_via_column`)**: two-layer fixture, net terminals on L0 and L1 (opposite-layer SMD pads), catalog {V08 through-via}; pricing returns a column whose via multiset = {(site, span [0,1], V08)}; cost = both-layer geodesics + via edge; the y_v activation enters the RMP with linking row; c_τ charged once on y (assert: doubling the column count does not double the via cost at integrality); via-fit exactness inherited from transport's `t_via_fit` (strict Greater).
- **T-TRACE-4 (`t_trace_4`)**: §14.4's four numbered asserts (i)–(iv) as one normative trace test over the REAL price() entry point, TRACE-level event sequence diffed structurally (docs/design precedent from T-TRACE-2).
- **T-NOSTAGE2 (`t_nostage2`)**: pipeline runs with --no-stage2 (empty pool → one artificial column per net at cost = 2× the Stage-1 upper-bound path cost, deterministic; assert all artificials priced out on FEAS-1); **root bound with and without Stage 2 equal within Σ enc_width** — CG converges to the same LP optimum regardless of seeding; this pool-independence assert is the sharpest cheap integration test in the milestone. (Q10 discharged; flag exists since M0's flag table.)
- **T-SKETCH-SEED / T-PERSIST-SYNTH**: per §4.
- **Root gate**: `t_master_root_bound` per §5.2.

### 6.2 T-PRICE-BUDGET instrumentation (the never-expanded PROOF)

`PricingProbe` trait — `on_generate(StateView)`, `on_prune(StateView, PruneReason{Budget, Alt, Filter})`, `on_settle`, `on_column`; `price()` is generic over `P: PricingProbe = NoProbe` (ZST, monomorphized to nothing in production). **Choke-point invariant**: states are created in exactly one function (`try_generate`), which calls `probe.on_generate` unconditionally BEFORE the budget check result is applied — so the probe sees every attempted state, and the recorded stream is a complete census. The test (micro-fixture, U set so W(U) = 2):
1. Assert NO generated-and-kept state has ‖w‖ > W(U) (global T3.1 envelope) and none has word_cost_lb(w)·a_min > U (the sharper per-transition bound — dominates, per §6.4.4).
2. Assert ≥ 1 `Budget` prune event fired at the exact boundary (a fixture word g1g2g1 attempted and refused; the event carries the letter-pair sum, asserted == module 4's `word_cost_lb` recomputed).
3. **Planted-violation self-test** (proves the probe watches the real path): a cfg(test)-only switch disables the accumulator prune; the forbidden state IS then observed by the probe and the test asserts the detection — i.e., the instrument itself is proven live (M0 lint discipline applied to instrumentation).
4. Determinism: two runs → byte-identical probe streams.

### 6.3 T-BRANCH-PARTITION instrumentation

Same probe, both children of the §1.2 branch: enumerate each child's settled target words at W = 2 → assert eq-child = {g1, g1g2}, ne-child = {ε, g2}, disjoint, union = the parent's four, **counts 2 + 2**; assert zero `Filter`-refused states ever entered a heap (generation-time enforcement, never post-filter); assert the production partition-soundness counter (§3.6) saw |parent| = |eq| + |ne|. Plus the cancellation edge case: a path whose word cancels back below the prefix length and regrows with a violating letter is refused (constructed fixture with a back-and-forth crossing; this is the subtle bug the design predicts — test it before it happens).

### 6.4 P2 (proptest, `tests/strategies` extension)

Strategy: k ≤ 7 crossings; widths U{50 000..800 000} nm; s_ij U{0..1 500 000} independent per pair (non-transitivity welcome); walls U{0..500 000}; |e| spanning feasible/infeasible. **Oracle**: exhaustive chain enumeration — all 2^k increasing subsequences, Σ D_x2 along consecutive members + end terms, max — exact int, independent of the DAG code path (this is also the D5-prep oracle). Asserts: dem_x2 == oracle; earliest positions satisfy ALL pairwise gaps + ends in int; feasibility verdict == oracle; monotonicity metamorphics (adding a net, or increasing any w/s, never decreases dem). Committed persistence, Direct file (M1 lesson).

### 6.5 D5 prep (checker differential, runs at M6)

M4 deliverables so M6's 40-line checker dup can be diffed: (a) the ×2-unit convention + DemandResult semantics frozen in api-map with the checker contract note (mirror of M3's demand_kind note); (b) the 1000-random-table generator homed in `ceiling-testkit` (dev-only; checker BINARY never imports master — the D5 harness lives in a non-checker test crate importing both libs, deps.toml dev rows); (c) `demand()` kept free of master-LP types (takes plain crossings + width view) so the checker-side comparison needs no adapters.

## 7. Interfaces (Appendix E.5 letter + additive deviations, api-map rows at close)

E.5 verbatim: `Master::{add_column, add_rows, solve(warm) -> Duals, fractional_sketch, bound}`; `chain_dag::{demand, earliest_positions}`; `rows::separate(state) -> Vec<Row>` (chain → disk → feature order); `pricing::price(net, duals, consts, filt, budget, seed) -> Vec<Column>` (≤ 3, rc_true < −TOL_PRICE); `branch::{choose, children}`. Additive deviations recorded: DemandResult.dem_x2_nm naming; PrefixFilter.forbid_next; Column.cost_provenance; Row in core::model (D-005 fact); master_state `basis` field; `price` generic over PricingProbe (defaulted — surface unchanged for callers); `persist::ridges` and `sketch::seed_pool` per E.4 verbatim.

## 8. D-slate (final numbers at M4 foundation), tolerances, deps

- **D-M4-ROWS** (§2.1): two renderings/two width policies; order-free cover guard; ×2 units; the soundness memo + `t_row_rendering_sound`.
- **D-M4-RC** (§3.5): under-charge pricing doctrine; certified Lagrangian bound track; running-max bound(); I1 rendering.
- **D-M4-ROOT** (§5): grid currency at M4; belt_refine scope; root-gate normative rendering; M5 re-pin flagged.
- **D-M4-BRANCH** (§3.6): filter representation, shorter-words-to-ne convention, native lift enforcement, Q11 tie-break chain.
- **D-M4-POOL**: ≤ 3 columns/net/round (Q22); artificial-column bootstrap for --no-stage2; append-only pools; pool_hash cache law.
- **D-007**: consumed as filled by M3 (presolve OFF + solve_for_ray for rays; ON otherwise) — no new decision, cited.
- Tolerances added (Consumed-by + Safe-direction lines): `XTALK_CUTOFF_H_FACTOR = 8` (§3.2; objective-only, consistency-invariant); `ARTIFICIAL_COST_FACTOR = 2.0` (§6.1 T-NOSTAGE2; larger only delays pricing-out, never changes the converged LP). No new exact-side tolerances — everything exact is exact.
- deps.toml: master → {core, run, lp}; pricing → {core, run, transport, homotopy}; sketch → {core, run, transport, homotopy, persist}; persist → {core}; master ↮ fiber unchanged (Row in core::model). ModuleName gains {Persist, Sketch, Master, Pricing} (t_seed_pin additivity). Coverage ratchet at close: persist, sketch, master, pricing → enforced = 85.
- GAPS touched: V2-NONGENERIC (via candidate SETS + DEGENERATE flag is M4-adjacent but candidate enumeration is deferred — no new code path asserts it; the pricing via-edge path never claims KKT locality). **No new gaps opened.**

## 9. Ordered build plan (two builders + integration, M3 pattern)

1. Foundation: D-slate numbers; ModuleName variants; core::model Row union (M5 co-review flag); master_state/sketch_pool schemas; testkit chain-table generator + oracle.
2. Builder A (master): chain_dag (×2 units) → T-CHAIN-DAG, T-TRACE-1, P2; rows + spatial hash → T-DISK-SEP, t_row_rendering_sound; LP + basis carry + bound track → T-MASTER-MONO, t_master_state_roundtrip; Benders intake vs synthetic certificates.
3. Builder B (pricing): interner + transition memo + accumulator consumption + probe seam → T-PRICE-BUDGET; costs + xtalk precompute; ALT; search + admission → T-PRICE-EXACT, T-TRACE-4; via edges → T-VIA-COLUMN; branching → T-BRANCH-PARTITION; DW → t_dw_3term.
4. Modules 6+7 (either builder, small): persist → T-PERSIST-SYNTH; sketch → T-SKETCH-SEED (partial).
5. Integration: stage-3 orchestration in cli::pipeline (§5.2 loop); --no-stage2 → T-NOSTAGE2; root gate `t_master_root_bound`; xtask perf extension → T-MASTER-WARM; UNDECIDED restamp M5-M7; records + ratchet + api-map + traceability rows.

## 10. Weakest points (pre-audit honesty)

1. **The under-charge pricing doctrine (§3.5)** trades pricing power for bound validity; on cover-heavy nodes CG may crawl (many discarded candidates). Mitigation: covers are expected sparse before branching; FRONTIER_MAX + budget prunes bound the waste; the recorded escalation is state-augmented pricing for chain-cover membership (a D-entry, not a silent change). An adversary attacks the claim "no livelock" first — the §5.2 loop's no-column-added → separate transition is the discharge, tested by a planted all-discarded round.
2. **The root gate's multi-terminal rendering (§5.2)** deviates from the milestone's literal wording on structural grounds; if the panel judge or Dave rejects the rendering, the fallback is restricting FEAS-1's root gate to its 2-terminal nets plus the sandwich — the deviation is argued from arithmetic, but it is still a deviation and is batched.
3. **T-MASTER-WARM's 30% threshold** is environment-sensitive (same-host medians mitigate; if it flakes, the data goes in a D-entry — never a silent gate weakening).
4. **DW over lifted states** is the least-bounded complexity item (word × subset product); FRONTIER_MAX is the theorem-adjacent backstop and HEURISTIC-TOPOLOGY labeling is the honest overflow; profile at close.
5. The branching cancellation edge case (§6.3) is the most likely latent bug; it has a dedicated fixture BEFORE implementation.

