# CAP-SI — Signal-integrity closure

Wave 6 / W6-CAP. Author: Fable 5 agent, session `3f721243`. 2026-07-17.
Mandate: close the SI half of the capability audit — return-path/reference-plane
awareness, crosstalk **enforcement**, per-net layer assignment, and impedance
"beyond the width window" (loss budget + reference-plane precondition).

Context: [[Wave6/BRIEF]] · [[Wave6/AUDIT-BASELINE]]. Depends on: [[CAP-POWER-FAB]]
(pour/plane geometry — interface designed here, produced there). Reuses the
non-transitive pairwise clearance core (T2.1′, `verify/src/chain.rs`); the
voltage-class clearance MATRIX built on that core lives in [[CAP-POWER-FAB]].

> **The four untouchables are laws here.** Every gate below decides legality in
> exact i128 (floats never decide — they only *steer* or *report* a float-side
> length that is then compared by a proven, outward-rounded lower bound, exactly
> as `PairSkew` already does). Every new `VerifyRules`/`SpaceModel`/physics field
> defaults to empty/`None`, and empty ⇒ **byte-identical** output to today.
> Missing plane data ⇒ an honest `*Undecided` refusal, never a fake pass.

---

## 0. Ground truth (what exists, file:line)

- Reserved-but-unenforced signature hooks live in
  `ceiling-router/crates/core/src/model.rs:220-241`:
  `ref_plane_layer: Option<u8>` (:234), `emi_class: Option<String>` (:236),
  `loss_db_budget_milli: Option<i64>` (:238), `match_group: Option<String>`
  (:240), `length_nm_max: Option<Nm>` (:232). Acknowledged, never enforced, in
  `physics/compile.rs:403-416` (the `model_boundary_notes` loop).
- The verify gate: `ViolationKind` (`verify/lib.rs:295-338`), `Violation`
  (:340-347), `VerifyReport::green/drc_count/open_count` (:372-399),
  `VerifyRules` (:412-437). The exact clearance primitive is
  `closer_than(d2, req_x2)` — `4·d2 < req_x2²` in i128, **strict** (equality
  legal), `verify/lib.rs:471-474`. Seg↔seg gate loop: `:1211-1232`
  (`req_x2 = a.w_nm + b.w_nm + 2·clr`).
- The length gate precedent is `PairSkew` (`verify/lib.rs:1590-1626`): per-member
  centerline length re-folded from segments as a directed-rounded
  `sqrt_enclosure` sum (`Enc`), flagged **iff the proven lower bound exceeds
  budget** (`delta_lo > budget`). This is the template every length/run gate here
  reuses.
- `CopperSet {segs: Vec<FatSeg>, vias: Vec<FatVia>, arcs, intake}`
  (`verify/lib.rs:159-168`). `FatSeg{net,layer,seg,w_nm}`, `FatVia{net,r_nm,
  drill_nm,at,span}` (:144-153). Exact geom helpers already present:
  `point_in_polygon` (:502), `min_dist2_pt_poly`/`min_dist2_seg_poly` (:525-545),
  `polys_touch` (:552), `dist2_pp/ps/ss`, `sqrt_enclosure` (import :58).
- Crosstalk today (`router/src/xtalk.rs`): the T7.1 kernel is a **rank-only**
  additive steering field (module doc / PKG-B ruling 3, :12-14) — "never enters
  any bound, certificate, or reduced-cost acceptance." We keep it exactly that.
- The non-transitive pairwise core: `verify/src/chain.rs` (T2.1′) — pairwise
  `D_x2(i,j) = w_i + w_j + 2·s_ij`, *all* pairs enter the DAG (voltage-class
  tables non-transitive, :11-13). Our per-net-pair SI clearances slot straight
  into this pairwise `s_ij` currency.
- Physics box wiring: `SpaceModel{copper_layers, net_widths, via_exclusions,…}`
  (`space/src/lib.rs:112-132`), `NetWidth{w_nm,source,bounds}` (:70-76),
  `apply_physics_boxes` (:194+). Grid: `CorridorGrid` (`space/src/rgrid.rs:52-73`);
  per-net passability `passable(id,net)` (:111-114), `via_step_class` (:139).
  Physics fits are the ONE shared checker surface (`verify/src/physics.rs:1-30`;
  monotone int selection, `thermal_floor_nm` `physics/compile.rs:110-114`).
- Zones are currently **stripped** at ingest (BRIEF surgery recipe); the only
  `zone` code is the bench board generator (`bench/src/compose.rs:96`). So plane
  geometry does not exist yet → the [[CAP-POWER-FAB]] dependency is real, and every
  return-path check degrades to honest refusal until pours arrive.

---

## 1. Return-path / reference-plane awareness

Three new checks; all consume a **pour map** produced by [[CAP-POWER-FAB]]'s repour
stage. When the pour map is empty, all three emit `ReturnUndecided` (a refusal
counted in `drc_count`, never a silent pass), so a board is never called GREEN on
a return-path claim we could not evaluate.

### 1.0 The pour interface (produced by CAP-POWER-FAB, consumed here)

New type in `ceiling-core/src/model.rs` (the one sanctioned shared model):

```rust
/// A repoured copper region (CAP-POWER-FAB output). `poly.holes` carry the
/// voids/antipads/splits — the "gaps" a return path must not cross.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct Pour {
    pub net: u32,          // owning net (GND / a power plane)
    pub layer: u8,         // copper layer the fill lives on
    pub poly: Polygon,     // filled region; holes = voids and splits
    pub priority: u16,     // fill priority (higher wins overlap); FABREADY sets it
}
```

`Board` gains `pub pours: Vec<Pour>` (default empty ⇒ bit-identical). CAP-POWER-FAB
owns population; **verify only reads it.** This is the entire cross-cap contract.

### 1.1 Plane-existence under impedance-fit nets → `RefPlaneMissing` / `ReturnUndecided`

Every net with `z_mohm.is_some()` makes a microstrip/stripline claim that is
**physically void without a solid reference plane** on the adjacent layer
(`z_facts` in `physics/compile.rs:272-296` already reads the bounding dielectric
gap; it never checked that the bounding copper is actually poured to the ref net).

Spec surface — a resolved return rule (built at ingest from netclass + stackup +
`ref_plane_layer`), carried in `VerifyRules`:

```rust
pub struct ReturnRule {
    pub net: u32,              // the classed signal net
    pub ref_net: u32,          // its return net (usually GND, or a power plane)
    pub ref_layers: Vec<u8>,   // adjacent copper layer(s) that must reference it
    pub stitch_radius_nm: i64, // §1.3 stitching-via search radius
}
```

Gate (per classed net, per emitted seg on layer `L` with a `ref_layers` entry
`R`): the seg's footprint must lie over `ref_net` copper on `R`.

- If `pours` is empty ⇒ push `ReturnUndecided{net, ref_layer:R}` (refusal).
- Else let `P` = union of `Pour{net:ref_net, layer:R}` polygons. If **no** such
  pour exists at all ⇒ `RefPlaneMissing{net, layer:R}` (a real defect: the class
  demands a plane the board does not provide). Coverage of individual segments is
  §1.2.

Determinism: `ReturnRule`s sorted by `net`; pours iterated in `Board.pours`
order (FABREADY emits sorted by `(net,layer,priority)`).

### 1.2 Plane-split crossing → `PlaneSplitCross` (new violation class)

A classed net's copper on `L` must not run over a **void/split** in its reference
plane on `R` — that is the return-current discontinuity that wrecks SI and EMC.

**Exact i128 predicate.** For seg `s` (net `n`, layer `L`, half-width `hw =
s.w_nm/2`) and its ref layer `R` with ref net `g`:

Let `Pg` = the `g` pours on `R` (outer rings = copper, holes = voids). The seg's
copper footprint is the capsule of radius `hw` about segment `s`. Return current
is discontinuous iff the footprint touches a void, i.e.

```
crosses_split(s, hw, Pg) :=
    // (a) the centerline exits every copper ring of Pg, OR
    !any ring R_out in Pg.outers: seg_inside_ring(s, R_out)     // both endpoints in, no edge cut
    ||
    // (b) the capsule reaches into a hole (void) of some covering ring
    any hole H in Pg.holes:  min_dist2_seg_poly(s, H) <= hw²     // i128, ≤ (touching a void edge counts)
```

`seg_inside_ring` = both endpoints `point_in_ring` **and** no `dist2_ss(s, edge)
== 0` against any ring edge (an exact "segment fully inside, crossing no
boundary" test built from the existing `point_in_polygon`/`polygon_edges`
primitives). `min_dist2_seg_poly` already exists (`verify/lib.rs:525`). All
comparisons are i128; `≤ hw²` makes touching-a-void a proven violation (strict
side matches "copper must clear the void by ≥ 0", i.e. any intrusion fails).

Refusal path: if `pours` empty ⇒ `ReturnUndecided`, never `PlaneSplitCross`.

Arc footprints reuse the arc chord-chain + sagitta three-way verdict already in
`check_arc_vs_obstacles` (`verify/lib.rs`), emitting `PlaneSplitCross` on a proven
crossing and `ReturnUndecided` inside the sagitta band (honest, mirrors
`ArcUncertain`).

### 1.3 Stitching-via requirement on layer changes → `StitchViaMissing`

When a classed net's signal via changes the reference plane (the plane above/below
differs across the via span), a **return-path stitching via** of the ref net must
sit within `stitch_radius_nm`.

**Exact i128 predicate.** For each `FatVia v` of net `n` with a `ReturnRule`,
whose span `(v.span.0, v.span.1)` straddles two *different* ref layers `R0 ≠ R1`
(resolved from `ref_layers` / stackup adjacency):

```
let r2 = stitch_radius_nm²;                                  // i128
let ok = copper.vias.iter().any(|u|
        u.net == rule.ref_net
     && spans_bridge(u.span, R0, R1)                          // u connects both ref planes
     && dist2_pp(v.at, u.at).0 <= r2);                        // i128 squared distance
if !ok { push StitchViaMissing{net:n, at:v.at, need_within: stitch_radius_nm}; }
```

`spans_bridge(u.span,R0,R1)` = `u.span.0 <= min(R0,R1) && u.span.1 >=
max(R0,R1)` (integer). `≤ r2` makes a stitch exactly at the radius legal
(strict-outward convention). No floats.

Determinism: vias scanned in `CopperSet.vias` emission order; first-match short
circuit is order-stable.

**Layer-change search interface (router side, so the router *plans* stitches).**
The realizer, when it inserts a signal via for a classed net across a plane
boundary, requests a stitch from the ref-net pour: a deterministic candidate site
= the nearest lattice node to `v.at` on both `R0`,`R1` that is `passable` for
`ref_net` and via-legal (`via_passable`, `rgrid.rs:126`). This is a
[[CAP-POWER-FAB]] co-design (the ref net must be routable/pourable there); we
specify only the verify gate and the request shape here.

---

## 2. Crosstalk ENFORCEMENT (verify-gated, not just steering)

The T7.1 kernel (`router/src/xtalk.rs`) stays **rank-only steering** — untouched,
ruling 3 intact. Enforcement is a *separate* verify gate over emitted copper, with
its own exact predicates, so the two never entangle (steering may be wrong; the
gate is a proof).

Spec surface (in `VerifyRules`):

```rust
pub struct XtalkPairRule {
    pub net_a: u32,
    pub net_b: u32,
    pub s_min_nm: i64,     // hard min edge-to-edge spacing between the pair
    pub s_couple_nm: i64,  // "considered coupled" threshold (≥ s_min)
    pub run_max_nm: i64,   // max coupled parallel run length allowed
}
```

Built at ingest from netclass "clearance to <class>" + a bus/diff coupling policy.
Empty vec ⇒ no crosstalk gate ⇒ byte-identical.

### 2.1 Min-spacing → `CrosstalkSpacing` (exact, trivial)

This is the existing non-transitive pairwise clearance core with a pair-specific
`s`. For each same-layer seg pair `(a∈net_a, b∈net_b)`:

```
req_x2 = a.w_nm + b.w_nm + 2·rule.s_min_nm;
if closer_than(dist2_ss(a.seg,b.seg), req_x2) { push CrosstalkSpacing{...}; }
```

Identical machinery to `verify/lib.rs:1216-1230`; only `req_x2` changes. Reuses
`closer_than` (i128, strict). Slots into `chain.rs`'s `s_ij` currency for cut
certificates automatically (the pair's `s_min` is just a larger `s_ij`).

### 2.2 Max parallel-run-length → `ParallelRunLength` + honest `CrosstalkUncertain`

The physically meaningful quantity is the **contiguous length two nets run
side-by-side within `s_couple`.** We gate it exactly, adopting the codebase's
three-way verdict doctrine (ProvenViolation / ProvenLegal / Uncertain — the arc
`ArcSep` pattern, `verify/lib.rs:727-747`):

**Exact where segments are parallel; honest refusal where they are not.**

For a pair rule, per layer, per aggressor seg `a∈net_a`:
collect coupled sub-intervals along `a` contributed by every victim seg `b∈net_b`:

1. **Parallel test (exact):** `cross = i128(a.dx)*i128(b.dy) −
   i128(a.dy)*i128(b.dx)`. If `cross == 0` → parallel/antiparallel.
2. **Coupled test (exact):** perpendicular separation via `dist2_ss` on the
   parallel pair equals the constant point-to-line distance; coupled iff
   `closer_than(dist2_ss(a,b), a.w_nm + b.w_nm + 2·rule.s_couple_nm)`.
3. **Overlap interval (exact integer parameters):** with direction `u=(a.dx,a.dy)`
   and `L2 = u·u` (i128), project each point `p` to `t(p)=(p−a.start)·u` (i128
   dot). `a` spans `[0, L2]`; `b`'s endpoints give `[t_lo,t_hi]`; the coupled
   sub-interval is `[max(0,min), min(L2,max)]` clamped, in `t`-units (nm²).
4. **Union** the coupled sub-intervals on `a`'s `t`-axis (exact integer endpoint
   sort + merge), giving the coupled `t`-span `Δt` of the **longest contiguous**
   merged run.
5. **Length lower bound (float side, proven-outward — the `PairSkew` rule):**
   physical coupled length `= Δt / |u|`, and `|u| ∈ sqrt_enclosure(L2)` = `[lo,
   hi]`. The **proven lower bound** is `Δt / hi`. Flag `ParallelRunLength` **iff**
   `Δt / hi > rule.run_max_nm` — a proven violation, mirroring `PairSkew`'s
   `delta_lo > budget`. Borderline never flags.

**Non-parallel close approaches** (`cross ≠ 0` but `closer_than(…, s_couple)`
over some span) cannot be resolved to an exact contiguous run at seg granularity.
They contribute an *upper*-bounded coupled length; the pair's verdict is:

- `ProvenViolation` if the union of **proven-parallel** contiguous runs already
  exceeds `run_max` (emit `ParallelRunLength`);
- else `CrosstalkUncertain` if proven-parallel + the non-parallel upper bound
  could exceed `run_max` (a refusal, counted in `drc_count`, distinct from a
  proven violation — exactly `ArcUncertain`'s role);
- else `ProvenLegal` (emit nothing).

This keeps the untouchable: we only ever *flag* on an exact proven lower bound,
and *refuse honestly* when geometry outruns our resolution. **v1 scope note:**
contiguous runs are aggregated per aggressor segment (union over victims). Runs
that continue *across an aggressor's own vertices* are a v2 refinement (chain the
net's polyline in emission order); v1 under-counts there, which is sound (never a
false positive). DDR/bus straightaways are long lattice segments, so per-segment
gating catches the real cases now.

---

## 3. Per-net layer assignment

Spec surface (per net; empty ⇒ unconstrained ⇒ bit-identical):

- `ceiling-core` `PhysicsSignature` gains **nothing** (keeps flag-off identity);
  layer policy rides a sidecar map resolved at ingest, like `net_widths`.
- `SpaceModel` gains `pub allowed_layers: BTreeMap<u32, Vec<u8>>` (net → sorted
  allowed copper layers; absent = all `copper_layers`). Preferred layers are a
  **cost bias** only (steering), carried as `pub preferred_layers:
  BTreeMap<u32, Vec<u8>>`.
- `VerifyRules` gains `pub layer_policy: BTreeMap<u32, Vec<u8>>` (net → allowed
  layers; absent = all).

### 3.1 Search-space gating (rgrid / search)

The grid is shared, but passability is already per-net (`passable(id,net)`,
`rgrid.rs:111`). Add a per-net allowed-layer mask consulted in neighbor expansion
(`router/src/search.rs:230-263`, the in-layer 8-neighbourhood + via edges):

```rust
// in the router search ctx, precomputed once per net:
let allowed: Option<&[u8]> = model.allowed_layers.get(&net).map(|v| v.as_slice());
// node expansion: skip a node whose layer-slot's copper layer ∉ allowed
// via expansion (search.rs:257-263): skip a via step landing on a disallowed slot
```

`None` ⇒ every slot allowed ⇒ expansion order **and** cost sequence identical
(the mask multiply is skipped entirely) ⇒ byte-identical routes/hashes. Preferred
layers add a fixed additive lane cost in the *steering* factor
(`search.rs:63` in-layer cost factors) — rank-only, never a bound.

Determinism: allowed sets are sorted `Vec<u8>`; the mask is a `contains` over a
tiny sorted slice, no hashing, no order dependence.

### 3.2 Verify gate → `LayerNotAllowed` (exact, trivial)

```rust
for s in &copper.segs {
    if let Some(a) = rules.layer_policy.get(&s.net) {
        if !a.contains(&s.layer) { push LayerNotAllowed{net:s.net, layer:s.layer}; }
    }
}
// same for arcs (a.layer) and vias (each slot in span.0..=span.1)
```

Pure integer membership. Empty policy ⇒ loop body never fires.

---

## 4. Impedance beyond width windows — loss budget + reference-plane precondition

Two pieces: (a) enforce `loss_db_budget_milli`; (b) make **reference-plane
existence a precondition of the Z-fit claim itself**, closing the honesty gap that
today lets a Z-window be emitted for a net with no plane under it.

### 4.1 Loss budget → a max-length gate (reuses the PairSkew length fold)

Loss is a float physics quantity, so — exactly like the thermal floor inverts
area→width by **monotone integer selection** (`thermal_floor_nm`,
`physics/compile.rs:110-114`) — we invert the loss budget into an integer
**max routed length**, then the *legality decision is an integer length
comparison.*

New certified fit in `dave_physics::fits` (same provenance/monotonicity
discipline as the Z0 fits, `fits.rs`/`fits_generated.rs`):

```rust
/// Attenuation α in milli-dB per mm for a microstrip/stripline trace.
/// Conductor (skin-effect, ∝ √f / (w·t-perimeter)) + dielectric
/// (∝ f·√eps·tanδ) terms. Monotone-decreasing in w over the fit domain
/// (grid-asserted, like the Z0 monotonicity check). Inputs are the same
/// stackup facts z_facts already resolves, plus f_ghz and tan_d_milli.
pub fn attn_mdb_per_mm(kind: FitKind, w:Nm, h:Nm, t:Nm, eps_r_milli:i64,
                       f_ghz_milli:i64, tan_d_milli:i64) -> Result<f64, FitError>;
```

Frequency & loss tangent inputs:
- `f_ghz_milli`: from a small `emi_class → frequency` table resolved at ingest
  (the existing reserved `emi_class` field, `model.rs:236`). Absent ⇒ no loss
  claim (skip — bit-identical).
- `tan_d_milli`: new `Stackup` dielectric field `loss_tangent_milli: i64` (default
  0 ⇒ dielectric term 0 ⇒ conductor-only, still a valid conservative claim).

Physics compile output — a new per-net field on `Stage0Result`:

```rust
/// net id → max routed centerline length (nm) that keeps insertion loss
/// ≤ loss_db_budget_milli, at the net's WORST permitted (layer,box-min-width)
/// (smallest max-length = conservative). Absent = no loss claim.
pub length_max_loss_nm: BTreeMap<u32, i64>,
```

computed by monotone int selection:
`max_true(0, LEN_SEARCH_HI, |L| α_worst_mdb_per_mm · (L as f64 / 1e6) ≤
budget_mdb)` — `α_worst` = max α over the net's permitted layers at each layer's
box-min width (worst case ⇒ shortest allowed length ⇒ conservative). The
predicate is monotone (α·L increasing in L), so the selection is exact and needs
no float→int cast in the *result* (the boundary is *selected*, D-063).

Verify surface + gate (net → max length in `VerifyRules.length_bounds`):

```rust
pub length_bounds: BTreeMap<u32, i64>,   // net → max routed length (nm)
```

```rust
// reuses the PairSkew enclosure fold verbatim (verify/lib.rs:1597-1608):
for (&net, &lmax) in &rules.length_bounds {
    let len = len_enc(net);                 // Σ sqrt_enclosure(dist2_pp) over the net's segs+arcs
    if len.lo() > lmax as f64 {             // proven lower bound exceeds max ⇒ proven violation
        push LossBudgetExceeded{net, lmax, len:[len.lo(),len.hi()]};
    }
}
```

Strict, proven-lower-bound gate — a borderline never flags, mirroring `PairSkew`.
`length_nm_max` (the reserved DDR field, `model.rs:232`) rides the **same**
`length_bounds` map (whichever is tighter wins: `min(length_max_loss, length_nm_max)`),
so DDR max-length and loss-length share one gate — cross-link [[CAP-DDR]] if it
exists.

### 4.2 Reference-plane existence as a precondition to the Z-fit claim

Today `compile_boxes` emits a `z_window` from `z_facts` (which only reads the
dielectric *gap*, `physics/compile.rs:272-296`) — it never checks the bounding
copper is a poured reference plane. That is an honesty hole: a Z claim for a net
with no plane under it is physically void.

Fix (no new violation — this is a *certificate honesty* tightening):

- `PhysicsBox` gains `pub ref_plane_required: Option<u8>` = the ref layer the Z
  claim depends on (the copper layer bounding the fit's dielectric gap). Set
  whenever a `z_window` is emitted; `None` otherwise (non-Z boxes unchanged).
- The verifier, having the pour map, **must** confirm a `ref_net` pour actually
  covers the net's route on `ref_plane_required` (that is exactly §1.1/§1.2). If
  the pour is absent ⇒ the Z window is an **unlicensed claim** and verify emits
  `RefPlaneMissing` (defect) or `ReturnUndecided` (no pour data) — never a silent
  GREEN. So the width-window impedance claim is only *certified* when its
  reference plane is proven present.
- Compile adds a `model_boundary_note` when it emits a Z window whose
  `ref_plane_layer` was **not** declared in the signature and had to be inferred
  from stackup adjacency (provenance honesty, A1 discipline).

This makes "impedance beyond width windows" real: the Z window is width geometry;
the *validity* of that geometry is now gated on plane existence (§1) and the loss
budget (§4.1), the two things width alone can't express.

---

## 5. New violation kinds (consolidated)

Added to `ViolationKind` (`verify/lib.rs:295`):

| kind | class | i128-exact? | refusal-or-defect |
|---|---|---|---|
| `PlaneSplitCross` | return path (§1.2) | yes | defect |
| `StitchViaMissing` | return path (§1.3) | yes | defect |
| `RefPlaneMissing` | return path (§1.1/§4.2) | yes (coverage test) | defect |
| `ReturnUndecided` | return path (no pour data) | n/a | **refusal** (drc_count) |
| `CrosstalkSpacing` | crosstalk (§2.1) | yes (`closer_than`) | defect |
| `ParallelRunLength` | crosstalk (§2.2) | proven lower bound | defect |
| `CrosstalkUncertain` | crosstalk (§2.2 band) | n/a | **refusal** (drc_count) |
| `LayerNotAllowed` | layer policy (§3.2) | yes (membership) | defect |
| `LossBudgetExceeded` | loss (§4.1) | proven lower bound | defect |

The two `*Undecided`/`*Uncertain` refusals extend the existing honest-refusal set
(`ArcUncertain`) — they are **not** proven violations and are reported distinctly,
so a board carrying only refusals is honestly "UNDECIDED, here's why," never faked
GREEN. `VerifyReport::green()` already requires `violations.is_empty()`, so any
refusal blocks GREEN automatically (no change needed to :374).

---

## 6. Determinism & flag-off bit-identity (the standing laws)

- **Flag-off identity.** Every new field defaults empty/`None`:
  `Board.pours=[]`, `VerifyRules.{return_rules,pours,xtalk_pairs,layer_policy,
  length_bounds}` empty, `SpaceModel.{allowed_layers,preferred_layers}` empty,
  `PhysicsBox.ref_plane_required=None`, `Stage0Result.length_max_loss_nm` empty.
  Each new verify loop is guarded by `if !rules.X.is_empty()` / `if let Some`, so
  with empty inputs **zero** new violations are produced and the report is
  byte-identical. rgrid/search: `allowed=None` skips the mask multiply entirely ⇒
  identical expansion order and cost sequence ⇒ identical routing hashes. xtalk is
  untouched. **Regression proof:** the six committed GREEN boards + the busxtalk
  routing hash must be unchanged with SI inputs absent (CI gate).
- **Determinism.** All new iteration is over sorted structures (`BTreeMap` by id,
  `Vec` sorted by net/`(net,layer)`, pours in board order, vias/segs in emission
  order). No RNG, no clocks. Interval unions sort integer endpoints (total order).
  Loss max-length is monotone int selection (bisection, deterministic). Length
  gates reuse `sqrt_enclosure`/`Enc` folds already proven CPU==GPU byte-identical.
  No new float enters a legality verdict — floats appear only in (a) the *reported*
  length interval whose *proven outward-rounded bound* is compared, and (b) the
  monotone predicate that *selects* an integer boundary; both are the exact
  patterns already certified for `PairSkew` and `thermal_floor_nm`.
- **Untouchables.** i128 legality: every defect predicate above is i128 or a
  proven-lower-bound length (never a raw float verdict). Honest refusal:
  `ReturnUndecided`/`CrosstalkUncertain` + the ref-plane precondition. Route-or-
  certify, homotopy/T3.1, convex core, joint synthesis: untouched — these gates
  only *measure* emitted copper and *restrict* the search space; they never weaken
  the certifier or the width+topology co-optimization.

---

## 7. Test plan

Per feature, a proven-violation fixture, a proven-legal fixture, a refusal
fixture, and a flag-off identity assertion.

1. **Return path.** (a) classed net over a solid GND pour → clean; nudge the trace
   over a pour hole → exactly one `PlaneSplitCross`; equality-touching the void
   edge → still flagged (strict). (b) signal via across a plane boundary with a
   ref-net stitch via at radius `r` → clean; at `r+1nm` → `StitchViaMissing`;
   remove pours entirely → `ReturnUndecided`, **not** a false clean. (c)
   `RefPlaneMissing` when a Z net has no ref pour at all. Determinism: two runs
   byte-identical.
2. **Crosstalk.** (a) `CrosstalkSpacing`: two parallel traces at `s_min−1` → flag;
   at `s_min` → clean (strict). (b) `ParallelRunLength`: parallel bus pair
   coupled over `run_max+pitch` → `ParallelRunLength`; over `run_max−pitch` →
   clean; a skewed close approach that could tip a near-budget pair →
   `CrosstalkUncertain`. Assert the proven-lower-bound gate never flags a
   borderline (`Δt/hi ≤ run_max` stays clean). (c) steering unchanged: the
   busxtalk routing hash is identical (xtalk.rs untouched).
3. **Layer policy.** Route a net restricted to `{0,2}`; assert no seg/arc/via on
   `{1,3,…}`; plant a seg on layer 1 → `LayerNotAllowed`. Flag-off: absent policy
   ⇒ identical routing hash on all six committed boards.
4. **Loss / ref-plane precondition.** Fit `attn_mdb_per_mm` pinned at known
   points (like the Z0 fit-point pins, `compile.rs:110` doc). Monotone-decreasing
   in `w` grid-assert. `length_max_loss_nm` computed; route a net just over its
   length bound → `LossBudgetExceeded`; just under → clean; borderline never
   flags. Z-window emitted for a plane-less net + empty pours ⇒ verify returns
   `ReturnUndecided` (claim not certified), not GREEN.
5. **Cross-feature GREEN-preservation (CI).** All six committed GREEN boards and
   the DDR bench boards 6–8 ([[Wave6/BRIEF]] gauntlet) route to unchanged hashes
   with **all** SI inputs empty, then improve (fewer refusals / real violations
   caught) as SI sidecars are populated — measured against KiCad DRC under the
   board's own rules.
6. **Checker independence (PKG-E gate).** verify imports only
   `dave_physics::fits` (the sanctioned surface, `verify/src/physics.rs:10`) for
   `attn_mdb_per_mm`; no `dave_physics::compile`, no router code. The pour/return
   checks import nothing from the router — pours are `ceiling-core` data.

---

## 8. Where each piece lives

| piece | crate / file |
|---|---|
| `Pour`, `Board.pours`, `PhysicsBox.ref_plane_required` | `ceiling-core/src/model.rs` |
| `attn_mdb_per_mm` fit + monotonicity check | `dave_physics::fits` / `fits_generated.rs` |
| `length_max_loss_nm`, ref-plane precondition note | `dave_physics::compile` (`compile_boxes`) |
| `ReturnRule`, `XtalkPairRule`, new `VerifyRules` fields | `dave_verify::lib` |
| all new `ViolationKind`s + gate loops | `dave_verify::lib` (`verify()`) |
| `PlaneSplitCross`/`StitchViaMissing`/`RefPlaneMissing` geometry | `dave_verify::lib` (reuses `min_dist2_seg_poly`, `dist2_pp`, arc chord-chain) |
| `CrosstalkSpacing`/`ParallelRunLength` predicates | `dave_verify::lib` (reuses `closer_than`, `dist2_ss`, `sqrt_enclosure`) |
| `allowed_layers`/`preferred_layers`, search gating | `dave_space::lib` (`SpaceModel`) + `dave_router::search` |
| `VerifyRules` build sites (bench + runtime) | `bench/src/runner.rs:155`, `bench/src/bin/dave-bench.rs:229,381` |
| pour production (upstream dependency) | **[[CAP-POWER-FAB]]** repour stage |

---

## 9. Effort estimate

| workstream | agent-days |
|---|---|
| §1 return path: `Pour` interface, `ReturnRule`, 3 checks (split/stitch/existence), arc paths, refusals, tests | 4.0 |
| §2 crosstalk enforcement: spacing (exact) + parallel-run union + uncertain verdict + tests | 4.0 |
| §3 layer assignment: spec, rgrid/search gating, verify gate, flag-off hashes, tests | 2.0 |
| §4 loss budget: `attn_mdb_per_mm` fit + monotonicity, monotone-select max-length, `length_bounds` gate, ref-plane precondition wiring, tests | 3.5 |
| cross-cutting: `VerifyRules` build sites, spec-sidecar parse, bench columns, DDR-board regression, INDEX/links | 1.5 |
| **total** | **15.0** |

Sequencing: §3 and §2.1 are independent and cheap — land first (immediate audit
wins: two NOs closed). §4.1 loss is independent of pours. §1 and §4.2 gate on the
[[CAP-POWER-FAB]] pour interface — land the `Pour` type early so both caps compile
against it, but §1's *enforcement* only goes live once FABREADY repours.

## 10. Dependencies & open interfaces

- **[[CAP-POWER-FAB]]** owns `Board.pours` population (repour). This doc defines the
  `Pour` type and the exact read-contract; until FABREADY lands, all §1 checks and
  the §4.2 precondition return `ReturnUndecided` (honest, non-GREEN).
- **Ingest ([[CAP-INGEST]] / W6-INGEST)** owns resolving `ReturnRule.ref_net`,
  `XtalkPairRule`, `allowed_layers`, `emi_class→frequency`, `loss_tangent_milli`
  from the board's own netclasses/stackup — no hand-entry. This doc consumes them.
- **[[CAP-DDR]]** (if present) shares the §4.1 `length_bounds` gate for
  `length_nm_max` / `match_group`; coordinate so both write one map.
