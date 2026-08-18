# CAP-DDR — DDR / memory-bus routing (the marquee capability)

Wave 6 · W6-CAP · marquee mandate. Author: Fable 5 agent (session `3f721243`).
Mission context: [[Wave6/BRIEF]] · ground truth: [[Wave6/AUDIT-BASELINE]] · index: [[Wave6/INDEX]].

> Goal: make **"route a DDR bus correctly"** a *true* statement, not an approximate one.
> Delay-matched groups, fly-by topology with stub caps, a verify-gated tuning pass built on
> the existing serpentine machinery, an **independent** group-skew verifier, and honest refusal
> that names the blocking geometry. Nothing here weakens the four untouchables: exact i128
> legality, bit-determinism (GPU==CPU), homotopy/finiteness, joint synthesis. Delay math lives
> in the **Enc directed-rounding** discipline — floats never render a legality verdict.

This design is deliberately concrete: exact field names/types, the crate/file each piece lives
in, the verify predicate for every new violation kind, the determinism story, the flag-off
bit-identity argument, a test plan, and an agent-day estimate. It reuses — never reinvents —
`plan_serpentine`/`emit_serpentine`/`expand_pair` and the PairSkew measurement pattern.

Related design threads to read first if present: [[Wave6/CAP-RETURN-PATH]] (ref-plane / zones —
DDR wants continuous reference; this doc treats plane awareness as an **input constraint**, not a
dependency), and any [[Wave6/INGEST]] note (netclass → match-group auto-extraction).

---

## 0. What exists today (cited, so the design attaches to real seams)

| Fact | Location |
|---|---|
| `PhysicsSignature` carries **reserved** `match_group: Option<String>` and `length_nm_max: Option<Nm>`, `ref_plane_layer`, `loss_db_budget_milli` | `ceiling-router/crates/core/src/model.rs:220-241` (match_group:240, length_nm_max:232) |
| Reserved-field discipline: *acknowledge via ModelBoundary, never enforce in v1* | `dave/crates/physics/src/compile.rs:403-416` |
| `Stackup` with exact-int series-composed `eps_eff` (`gap_above`/`gap_below` → `DielectricGap{h_total_nm, eps_r_milli}`), `is_outer`, per-copper `thickness_nm` | `ceiling-router/crates/core/src/model.rs:60-160` (gap:99-147, is_outer:89, thickness:28) |
| `PairSpec` (pitch = w+gap), `MemberGeom{segs, arcs}` with `length_enc(sag)` directed-rounding fold, `ExpandedPair{left,right,eta_arcs}` | `dave/crates/realize/src/pairs.rs:32-57, 272-299, 303-312` |
| `plan_serpentine(target_nm, span_nm, room_nm, rho_nm) -> Option<SerpentinePlan>`, `emit_serpentine(&Seg, &plan, start_off, side) -> MemberGeom`, `meander_gain_enc` | `dave/crates/realize/src/pairs.rs:513-632` |
| Pair serpentine **tuning loop**: measure η → `plan_serpentine` → `emit_serpentine` → re-integrate on final currency → **verify-gated** candidate (`verify(...)` over the world) → bounded retries → honest failure note | `dave/crates/realize/src/pipeline.rs:789-897` |
| `RealizeOpts{pairs, aprons, junctions, fiber}` with `is_empty()` → **bit-identical passthrough** | `dave/crates/realize/src/pipeline.rs:52-74, 93-95` |
| `ViolationKind` enum incl. `PairSkew`; `Violation{kind,net_a,net_b,layer,detail}`; `VerifyRules{clearance_nm, width_bounds, pairs: Vec<PairRule>, ...}`; independent skew fold with **proven lower bound** `delta_lo > budget` | `dave/crates/verify/src/lib.rs:295-338, 341-347, 406-424, 1590-1626` |
| `Enc` interval (`point`/`new`/`contains`/`width`/`separated`/`hull`, Add/Mul/Sub), `sqrt_enclosure`, `pi_enc`, `atan2_enclosure`, `dist2_pp` | `ceiling-router/crates/core/src/geom.rs:193-298`, `exact/enclosure.rs:115,170,199`, `exact.rs:183` |
| Bench sidecar surface: `BoardSpec{... pairs: Vec<PairSidecar>, aprons, junctions, steiner, master, ...}`, `PairSidecar{net_p, net_n, skew_budget_nm, gap_nm}` | `dave/crates/bench/src/spec.rs:102-179, 35-43` |

The whole capability slots into these four seams: **physics** (new delay model consuming the
stackup), **core/schema** (activate the reserved fields + a group/topology spec), **realize**
(a new group-tuning pass + fly-by topology builder, reusing serpentines), **verify** (three new
independent violation kinds). No untouchable is touched.

---

## 1. Delay model (`dave_physics::delay`, new module `dave/crates/physics/src/delay.rs`)

### 1.1 Why delay, not length

DDR is timed in **picoseconds of flight**, and flight time depends on the *layer*: a microstrip
segment (outer layer, part-air dielectric) is faster per mm than a stripline segment (inner,
fully embedded) even at identical geometric length. Length-only matching (`length_nm` today)
is wrong across layer changes — exactly the DDR failure mode. So the group currency is **delay
in femtoseconds** (fs; ps×1000 to keep an integer-friendly budget), carried as an `Enc`.

### 1.2 Per-layer propagation constant (the physics fact both planner and verifier consume)

One shared, side-effect-free function on the stackup — Law 2's sanctioned sharing (the data
model), mirroring how impedance fits are the single certified evaluator:

```rust
// dave/crates/physics/src/delay.rs
use ceiling_core::geom::{Enc, Nm};
use ceiling_core::model::Stackup;

/// Speed of light, mm/s, as an exact-integer numerator over 1 (299_792_458_000 mm/s).
pub const C_MM_PER_S: i64 = 299_792_458_000;

/// Propagation delay per nm of copper on `layer`, in **femtoseconds per nm**, as an
/// honest enclosure. t_pd = sqrt(eps_eff)/c. Microstrip (outer) uses the Hammerstad
/// effective permittivity (air above lowers eps_eff); stripline (inner) uses the
/// series-composed dielectric eps_eff verbatim. `w_nm` sizes the microstrip dispersion
/// term; ignored for stripline. Returns None only when the layer is unknown to the stackup.
#[must_use]
pub fn fs_per_nm(stackup: &Stackup, layer: u8, w_nm: i64) -> Option<Enc>;

/// Effective relative permittivity on `layer` at trace width `w_nm`, as an enclosure.
///  - outer layer: microstrip Hammerstad
///        eps_eff = (er+1)/2 + (er-1)/2 * (1 + 12 h/w)^(-1/2)     [h = gap to nearest plane]
///  - inner layer: stripline eps_eff = er (series-composed DielectricGap.eps_r_milli)
/// er and h come from `Stackup::gap_above`/`gap_below` (the exact-int eps_eff already there).
#[must_use]
pub fn eps_eff_enc(stackup: &Stackup, layer: u8, w_nm: i64) -> Option<Enc>;
```

**Arithmetic discipline.** `eps_r_milli` is exact i128 out of the stackup. `sqrt(eps_eff)` is
bracketed with the same directed-rounding pattern as `sqrt_enclosure` (an `Enc` whose `lo`/`hi`
bound the true root — round `lo` down, `hi` up). Division by `c` uses the exact integer constant
and outward interval rounding. The Hammerstad `(1+12h/w)^(-1/2)` term is evaluated as an `Enc`
(monotone in `h/w` on the domain — outward-round the endpoints), same technique the miter `tan`
uses at `pairs.rs:488`. **No float ever decides legality** — `fs_per_nm` returns an interval and
the verdict is a lower-bound comparison (§4). This is the "eps_eff microstrip vs stripline from
the existing stackup parse" the mandate asks for.

### 1.3 Via-barrel delay (from stackup thicknesses)

A via traverses copper+dielectric in z; that z-flight is real electrical length. For a via of
span `(a, b)` (copper indices), the barrel physical length is the sum of dielectric heights and
copper thicknesses strictly between layers `a` and `b`, read from the stackup:

```rust
/// Physical z-length of a via barrel spanning copper `a..=b`, nm (exact i64 sum of the
/// intervening Dielectric.height_nm + CopperLayer.thickness_nm from the stackup order).
#[must_use]
pub fn via_barrel_len_nm(stackup: &Stackup, a: u8, b: u8) -> Option<i64>;

/// Via-barrel propagation delay, fs. Barrel eps_eff = the series-composed eps across the
/// traversed dielectrics (reuse the DielectricGap composition already in Stackup::gap()).
#[must_use]
pub fn via_fs(stackup: &Stackup, a: u8, b: u8) -> Option<Enc>;
```

### 1.4 Net delay = fold over segments/arcs/vias

```rust
/// Total propagation delay of one net's emitted copper, fs, as a directed-rounded Enc fold:
///   Σ_seg  len_enc(seg) * fs_per_nm(layer, w)
/// + Σ_arc  arc_len_enc(arc) * fs_per_nm(layer, w)
/// + Σ_via  via_fs(span)
/// Reuses sqrt_enclosure(dist2_pp(a,b)) for segment length — the SAME currency the PairSkew
/// fold uses at verify/lib.rs:1600-1603, so planner and checker cannot drift.
#[must_use]
pub fn net_delay_fs(stackup: &Stackup, copper: &[Primitive], w_of_layer: &BTreeMap<u8,i64>) -> Enc;
```

This is the mandated **"net delay = sum over segments/arcs/vias in ps, exact-rational or interval
arithmetic consistent with dave's Enc discipline."** We choose **interval (Enc) in fs** — it is
the established discipline (`length_enc`, `eta_arcs`, PairSkew all fold `Enc`), it composes with
directed-rounded `sqrt`, and its lower/upper bounds give proven verdicts.

---

## 2. Matched groups & fly-by topology (schema + spec surface)

### 2.1 Activate the reserved fields (core schema, no new struct needed there)

`PhysicsSignature::match_group: Option<String>` (`model.rs:240`) and
`length_nm_max: Option<Nm>` (`model.rs:232`) already exist. Wave 6 **enforces** them instead of
only acknowledging (`compile.rs:404-416`): a net with `match_group = Some(g)` joins group `g`;
`length_nm_max` becomes an upper cap the verifier measures. The reserved-field loop at
`compile.rs:404-416` keeps emitting a ModelBoundary note **only when a group rule is NOT armed
for that net** (so an un-tuned board still refuses honestly rather than silently accepting).

### 2.2 The group rule (new type in core model — `ceiling-router/crates/core/src/model.rs`)

```rust
/// A length/delay-matched group (§6.11.6 extension). Members are nets (a diff pair
/// contributes as one logical member via its P net; the pair's intra-skew stays a PairRule).
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct MatchGroup {
    pub name: String,
    /// Member net ids, sorted ascending (determinism).
    pub members: Vec<u32>,
    /// Matching tolerance. Exactly one is Some; the other None picks the mode.
    pub tol_fs: Option<i64>,      // delay mode (ps×1000) — the DDR default
    pub tol_nm: Option<i64>,     // geometric-length mode (fallback for boards w/o stackup)
    /// Target selection. v1: MatchToLongest (the mandate's "match-to-longest").
    pub target: GroupTarget,
    /// Topology this group must be realized in.
    pub topology: GroupTopology,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub enum GroupTarget {
    /// All members tuned up to the delay/length of the longest member.
    MatchToLongest,
    /// All members matched to an explicit target (fs or nm per the group's mode).
    Explicit(i64),
}

/// DDR fly-by is a CHAIN with per-branch stubs; star is the classic single-junction net.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub enum GroupTopology {
    /// Ordinary point-to-point / existing Steiner attach — no ordering constraint.
    Star,
    /// Fly-by: the net visits pins in a USER-SPECIFIED ORDER along a trunk, each pin
    /// reached by a stub of capped length. One chain per net in the group.
    FlyBy(Vec<FlyByChain>),
}

/// One net's fly-by chain: the trunk order and the per-pin stub cap.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct FlyByChain {
    pub net: u32,
    /// Pad refs in required trunk order (index into Net.pads). The controller pad is
    /// order[0]; DRAM pads follow in fly-by order; termination is order[last].
    pub order: Vec<u32>,
    /// Max stub length from trunk tap to pad, nm. A branch longer than this ⇒ StubTooLong.
    pub stub_len_max_nm: i64,
}
```

`Board` gains `pub match_groups: Vec<MatchGroup>` (default empty — `model.rs:207-216`,
`#[derive(Default)]` already present, so an empty vec is the flag-off value and changes no
existing serialized board bytes because it serializes with
`#[serde(default, skip_serializing_if = "Vec::is_empty")]`).

### 2.3 Bench/CLI spec surface (`dave/crates/bench/src/spec.rs`)

```rust
/// One matched group, by net NAME (Stage-0 resolves names → ids, like PairSidecar).
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct GroupSidecar {
    pub name: String,
    pub members: Vec<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")] pub tol_ps: Option<i64>,
    #[serde(default, skip_serializing_if = "Option::is_none")] pub tol_nm: Option<i64>,
    /// "longest" (default) | number (explicit fs/nm target).
    #[serde(default)] pub target: Option<i64>,
    /// Absent ⇒ Star. Present ⇒ FlyBy.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub flyby: Vec<FlyBySidecar>,
}
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct FlyBySidecar {
    pub net: String,
    /// Pad names in trunk order (resolved against Net.pads[].pad_name).
    pub order: Vec<String>,
    pub stub_len_max_nm: i64,
}
```

Add to `BoardSpec` (`spec.rs:129-132` style):
```rust
#[serde(default, skip_serializing_if = "Vec::is_empty")]
pub groups: Vec<GroupSidecar>,
```
Absent ⇒ empty ⇒ passthrough (see §5). Same `skip_serializing_if` pattern as `pairs`, so **the
six committed baseline sidecars and their hashes are byte-unchanged.**

---

## 3. The tuning pass (`dave/crates/realize` — reuse serpentines, generalize off pairs)

### 3.1 Generalize the serpentine driver from pair-member to single-net

The pair path already tunes a **single `MemberGeom`** (`pipeline.rs:800-889` operates on `short`,
one member). Factor its verify-gated retry ladder into a reusable function — this is the mandate's
"generalized off pairs":

```rust
// dave/crates/realize/src/tuning.rs  (new)
/// Add `target_fs` of delay to one net's copper by placing a serpentine on its longest legal
/// slack span, verify-gated with bounded retries over (room, side, rho). Returns the tuned
/// copper + notes, or Err naming why no candidate survived (the blocking geometry).
pub fn tune_net_delay(
    bundle: &BoardBundle,
    stackup: &Stackup,
    routing: &Routing,
    net: u32,
    target_fs: i64,
    rules: &VerifyRules,
) -> Result<(RoutedNet, Vec<String>), String>;
```

Internals are the existing loop lifted verbatim: pick the longest straight span of `net`'s copper
(`pipeline.rs:801-809`); `target_nm = target_fs / fs_per_nm(layer,w).mid()` to seed the amplitude
solve; `plan_serpentine(target_nm, span_len, room, rho)` (`pairs.rs:540`); `emit_serpentine`
(`pairs.rs:584`); **re-measure delay** with `net_delay_fs` on the candidate copper (not length —
the DDR fix); candidate `verify(...)` over the world (`pipeline.rs:858`); bounded retry ladder
`for room in [1_500_000,1_000_000,700_000,450_000] × side × rho` (`pipeline.rs:821-829`); exhausted
⇒ `Err` with the trail. The `plan_serpentine` sizing is seeded in **nm** because the meander
geometry is geometric; the *acceptance* is in **fs** (re-measured), so a serpentine that lands the
right length but wrong delay (shouldn't happen on one layer, can across a via) is rejected honestly.

### 3.2 The group pass

```rust
// dave/crates/realize/src/pipeline.rs — new pass, mirrors the pairs/junctions passes
/// Tune every matched group to its target. For each group: measure member delays
/// (net_delay_fs), pick the target (longest member's delay for MatchToLongest), compute
/// each member's slack = target − delay, tune shorter members up with tune_net_delay,
/// re-measure the whole group, and verify-gate. Members that cannot be matched are left
/// as-routed and reported (honest refusal §3.4). Never lengthens the longest member.
fn tune_groups(
    bundle: &BoardBundle, space: &SpaceModel, routing: &mut Routing,
    groups: &[MatchGroup], stackup: &Stackup, rules: &VerifyRules, notes: &mut Vec<String>,
);
```

Order of operations inside `route_realized` (`pipeline.rs:86-196`): pairs → aprons → junctions →
**groups** (new) → fiber. Groups run after junctions/pairs because a fly-by chain's trunk is
realized by the topology builder (§3.3) and its intra-pair members (DQ strobes) are already
expanded. It runs before fiber so width changes don't invalidate the delay measurement — or, if
fiber is on, `tune_groups` re-measures *after* `apply_widths` (delay depends on `w` through
microstrip eps_eff; the pass reads the final per-layer widths).

**Match-to-longest algorithm (deterministic):**
1. Sort members ascending by net id.
2. `d_i = net_delay_fs(stackup, member_i.copper, w_of_layer)` for each — an `Enc`.
3. Target `T = max_i d_i.hi()` for `MatchToLongest` (upper bound of the slowest — guarantees
   every other member can only need to *add* delay, never remove). `Explicit(t)` ⇒ `T = t`.
4. For each member `i` with `d_i.hi() < T − tol`: `slack_i = T − d_i.mid()`; call
   `tune_net_delay(.., slack_i, ..)`. On success, swap in the tuned copper; on failure, record
   the net in the refusal list with the returned blocking-geometry note.
5. Re-measure all members; **verify-gate**: run `verify` over the mutated world
   (`pipeline.rs:858` pattern). If any member now has `d_i` outside `[T−tol, T+tol]` (measured by
   the independent verifier, §4), roll that member's copper back and add it to the refusal list.

### 3.3 Fly-by topology builder (`dave/crates/realize/src/topology.rs`, new)

Fly-by is a **chain**, not a Steiner star: the trunk visits `order[0..n]` in sequence, each pad
tapped by a short stub. This is a new **topology spec surface** that interacts with steiner/
junctions as the mandate requires:

- **Trunk**: route the ordered sequence `order[0] → order[1] → … → order[n-1]` as an open
  polyline (the router already produces point-to-point copper; the chain is realized by seeding
  the router with the ordered pad terminals as a *path constraint* — a `RouteConfig` flag
  `chain_order: Option<Vec<Terminal>>` per net that forces the attach order instead of the
  Steiner/nearest attach at `RouteConfig::enable_steiner`). This is the "chain-topology mode".
- **Stubs**: for each intermediate DRAM pad, the tap point is the trunk vertex nearest the pad;
  the stub is the segment tap→pad. Its length is measured; > `stub_len_max_nm` ⇒ `StubTooLong`.
- **Interaction with junctions/Steiner**: when a group is `FlyBy`, its nets are **excluded** from
  the Steiner-tree attach (`RouteConfig::enable_steiner`) and Y-junction pass — the ordered chain
  is authoritative. When `Star`, existing Steiner/junction behavior is unchanged. The exclusion is
  by net id, deterministic.
- **Interaction with the tuning pass**: tuning serpentines go on the **trunk spans between taps**
  (the longest straight run between consecutive stubs), never on stubs (stubs are length-capped).

### 3.4 Honest refusal (untouchable #1 + the standing law)

`tune_groups` never fakes a match. Every net it could not tune to tolerance is returned in a
structured note and surfaced through the existing `RealizeResult.notes` + `stats.failed_nets`
(`pipeline.rs:145,190`). The refusal names the **blocking geometry**, sourced from
`tune_net_delay`'s `Err`:

- `"group 'DQ0': net DQS0 short by 187 fs; longest slack span 2.1 mm on L3 admits ≤ 120 fs
  (amplitude capped at 0.45 mm by trace-trace clearance to net DQ3 at (x,y)); UNMATCHED"`
- `"group 'ADDR': net A5 fly-by stub to U7.pad G4 is 1.8 mm > cap 1.2 mm; reorder or relax cap"`

The board is reported `UNDECIDED` for that group (never a fake GREEN), exactly like the pair path's
`Err` at `pipeline.rs:890-896`. This is the mandate's "honest refusal listing unmatchable nets
with the blocking geometry."

---

## 4. The independent verifier (`dave/crates/verify/src/lib.rs`)

Three new `ViolationKind`s (append to the enum at `lib.rs:295-338`), all **measured
independently** from the emitted copper — the verifier never trusts the planner, exactly as
PairSkew re-folds lengths at `lib.rs:1600-1603` rather than reading the planner's `eta`.

```rust
/// DDR group delay mismatch: a member's PROVEN delay lies outside [T−tol, T+tol].
/// T and each delay are re-measured here by net_delay_fs over the copper; the verdict is
/// a lower-bound comparison (enclosure separated from the tolerance band), mirroring the
/// strict PairSkew "delta_lo > budget" test — only PROVEN violations fire.
DelayMismatch,
/// Fly-by stub longer than its cap (proven: enclosure lower bound of stub length > cap).
StubTooLong,
/// Fly-by trunk visits pins in the wrong order (the emitted chain's pad-visit sequence,
/// recovered from the copper adjacency, is not a subsequence of the required order).
OrderViolated,
```

`VerifyRules` gains (append at `lib.rs:413-424`):
```rust
/// DDR matched groups this verifier re-measures independently (empty = no group claims).
pub groups: Vec<GroupRule>,
```
```rust
#[derive(Debug, Clone)]
pub struct GroupRule {
    pub name: String,
    pub members: Vec<u32>,
    pub tol_fs: i64,             // resolved to fs (nm mode converted via a nominal fs/nm)
    pub target_fs: Option<i64>, // None ⇒ MatchToLongest (re-measured); Some ⇒ explicit
    pub flyby: Vec<GroupFlyByRule>,
    pub stackup: Stackup,       // the verifier folds delay from the board's own stackup
}
#[derive(Debug, Clone)]
pub struct GroupFlyByRule { pub net: u32, pub order: Vec<Pt>, pub stub_len_max_nm: i64 }
```

### 4.1 Exact predicates

**DelayMismatch.** For group `g`, re-measure `d_i = net_delay_fs(&g.stackup, copper_of(i), w_of)`
for each member (independent fold). `T = g.target_fs` or, for MatchToLongest, `T_lo = max_i
d_i.lo()`, `T_hi = max_i d_i.hi()` (the slowest member's enclosure). A member violates iff its
delay enclosure is **provably** outside the tolerance band:
```
mismatch_lo = max( d_i.lo() − (T_hi + tol),   (T_lo − tol) − d_i.hi(),   0.0 )
if mismatch_lo > 0.0  ⇒  DelayMismatch   // strictly proven, directed rounding
```
This is the exact analogue of the PairSkew `delta_lo > budget` lower-bound at `lib.rs:1608-1609`:
only a mismatch the interval arithmetic *proves* fires; a delay inside the uncertainty band does
not (honest — never a float verdict).

**StubTooLong.** For each `GroupFlyByRule`, recover each stub = the copper path from a trunk tap
to a DRAM pad (adjacency walk over the net's segments). Stub length enclosure via the same
`sqrt_enclosure(dist2_pp(..))` fold. Violates iff `stub_len.lo() > stub_len_max_nm` (proven).

**OrderViolated.** Recover the trunk pad-visit sequence: walk the net's copper adjacency from
`order[0]`; the sequence of pads encountered along the trunk (degree-≥2 tap points, excluding the
capped stubs) must be a **subsequence** of `order`. If not, `OrderViolated` (exact integer point
comparisons on pad centers — no float). Determinism: adjacency walk keyed by `(x,y)` integer
coords, `BTreeMap` order, same as `chain_polyline` at `pairs.rs:176-198`.

### 4.2 Where it runs

In `verify(...)` after the pair-skew block (`lib.rs:1590-1626`), a `for g in &rules.groups` loop
identical in shape. Group violations reference `net_a = member` (and `net_b = None`), so
`NetVerdict.clean` (`lib.rs:1628-1632`) already demotes any net a group violation names — a
delay-mismatched net is **not complete**, so `completion_pct` (`lib.rs:1636-1640`) drops, exactly
as an open net does. No change to `green()`/`drc_count()` semantics needed: `DelayMismatch`,
`StubTooLong`, `OrderViolated` are DRC-counted like `PairSkew` (they are not `NetOpen`).

---

## 5. Flag-off bit-identity (untouchable: determinism)

The regression proof is the six committed baseline board hashes (`pipeline.rs:5-7`). The argument:

- **Schema**: `Board.match_groups` and `BoardSpec.groups` both use `#[serde(default,
  skip_serializing_if = "Vec::is_empty")]` — an empty vec serializes to *nothing*, so every
  existing `.spec.json` and serialized `Board` is byte-unchanged.
- **Realize**: `RealizeOpts` gains `pub groups: Vec<MatchGroup>`; `is_empty()` (`pipeline.rs:71`)
  gains `&& self.groups.is_empty()`. Empty groups ⇒ `route_realized` still returns
  `route(space, cfg)` verbatim (`pipeline.rs:93-95`). The `tune_groups` pass is only entered when
  `!groups.is_empty()`.
- **Verify**: `VerifyRules.groups` defaults empty; the new `for g in &rules.groups` loop is a
  no-op with zero groups, so `verify` is bit-identical on every existing board. New
  `ViolationKind` variants are additive (Rust enum append; `count_of`/`drc_count` unaffected for
  boards that never produce them).
- **Router**: `RouteConfig` gains `chain_order: Option<...>` defaulting `None`; the Steiner/attach
  path is unchanged when `None`. Fly-by exclusion only applies to nets in a `FlyBy` group.
- **Physics/delay**: `dave_physics::delay` is a new module; nothing calls it unless a group is
  armed. `compile.rs`'s reserved-field note (`403-416`) only stops emitting for nets whose group
  is actually enforced — un-grouped nets keep the exact current ModelBoundary text.

Determinism within the pass: all member/candidate iteration is over **sorted net ids** and the
**fixed** `(room, side, rho)` ladder (`pipeline.rs:821-829`); all geometry is integer nm; all
delay math is `Enc` directed-rounding; `T` for MatchToLongest is `max` over enclosure bounds (no
tie-break float). GPU==CPU holds because the delay fold is the same integer-seeded `Enc`
arithmetic the router already runs identically on both (the fold has no reduction-order freedom —
it is a left fold over sorted primitives).

---

## 6. How gauntlet boards 6–8 exercise all of it

From [[Wave6/BRIEF]] the DDR proving grounds are boards 6–8. Each is parsed by `io-kicad`
(stackup present → `eps_eff` available for the delay model), grouped from its netclasses
(W6-INGEST auto-extracts `match_group` from DDR netclass names; manual sidecar as fallback),
routed, then KiCad-DRC'd under the board's own rules.

| # | board | layers/nets | What it proves in CAP-DDR |
|---|---|---|---|
| 6 | **DDR4 RDIMM tester** (antmicro/rdimm-ddr4-tester) | 12 / 919 | **Fly-by** address/command: one trunk visiting 9–18 DRAM loads in order with capped stubs (`OrderViolated`, `StubTooLong`). Byte lanes as delay groups on **mixed layers** (stripline inner + microstrip breakout) — the microstrip-vs-stripline eps_eff distinction *must* be right or DQ/DQS match fails. Via-barrel delay counts on layer transitions (12L → many via changes). |
| 7 | **DDR5 SODIMM tester** (antmicro/sodimm-ddr5-tester) | 12 / 762 | Tighter DDR5 tolerances (sub-picosecond budgets) stress the `Enc` width of the delay fold — the enclosure must be tighter than `tol_fs` or the verifier honestly reports `ArcUncertain`-style non-certification rather than a fake pass. `MatchToLongest` across a full byte group; explicit-target mode for DQS. |
| 8 | **LPDDR4 test board** (antmicro/lpddr4-test-board) | 8 / 670 | Point-to-point (no DIMM), **Star** topology groups — proves the tuning pass works without fly-by, generalizing the pair serpentine machinery to ungrouped-topology DQ matching. Fewer layers ⇒ more microstrip ⇒ eps_eff dispersion (width-dependent) matters most here. |

Success bar (BRIEF §"gauntlet"): parse without manual surgery → route → **KiCad DRC under the
board's own rules: 0 unconnected, 0 real violations**, *and* every armed group measured within
tolerance by dave's independent verifier (`DelayMismatch`/`StubTooLong`/`OrderViolated` all zero),
with any unmatchable net reported as honest `UNDECIDED` + blocking geometry — never silently
dropped. A board where dave routes clean **but** cannot match a group is a *truthful partial*, not
a failure to hide.

---

## 7. Test plan

**Unit (physics/delay):**
- `t_fs_per_nm_microstrip_vs_stripline`: on a known 4-layer stackup, outer-layer `fs_per_nm` <
  inner-layer `fs_per_nm` (air lowers microstrip eps_eff); both enclosures bracket the analytic
  `sqrt(eps_eff)/c`.
- `t_via_barrel_len`: sum of intervening `height_nm`+`thickness_nm` equals a hand-computed span
  on the 12L test stackup; `via_fs` positive, width < the ps budget.
- `t_delay_fold_matches_length`: a single-layer straight net's `net_delay_fs` equals
  `length_enc × fs_per_nm` to within enclosure overlap (fold consistency).

**Unit (verify) — mirror `battery.rs:531-566` PairSkew tests:**
- `t_delay_mismatch_fires`: two members, one 2 mm longer on the same layer; a `tol_fs` below the
  proven delay difference fires exactly one `DelayMismatch`; a generous tol ⇒ zero (measurement,
  not assertion).
- `t_stub_too_long_fires` / `t_order_violated_fires`: synthetic fly-by copper with an over-cap
  stub / a swapped visit order fires exactly the right kind; the legal arrangement is clean.
- `t_delay_uncertain_no_false_fire`: a delay difference *inside* the enclosure band does **not**
  fire (honest non-verdict) — the lower-bound predicate.

**Integration (realize) — mirror `realize_boards.rs:121-128`:**
- Boardgen a synthetic group: 4 nets, one long, three short, on a 4L board; `tune_groups` matches
  all to the longest; `verify` reports `count_of(DelayMismatch) == 0` — **GREEN**.
- A group where one member has no slack span (boxed in by obstacles): the pass leaves it open,
  `stats.failed_nets` contains it, notes name the blocking geometry, board is `UNDECIDED` (not
  GREEN, not a crash).
- Fly-by chain boardgen: ordered trunk + stubs; `OrderViolated`/`StubTooLong` both zero after the
  topology builder; flip the order in the spec → `OrderViolated` fires.

**Determinism / flag-off:**
- Re-run the six baseline boards; assert the committed hashes are byte-identical with the new
  code compiled in and `groups` empty (the passthrough proof).
- Run a grouped board twice with the same seed; assert byte-identical copper + identical
  `net_delay_fs` enclosures (bit-determinism). CPU vs GPU delay-fold equality test (the existing
  CPU==GPU harness extended to the delay fold).

**Gauntlet regression:** boards 6–8 gated at each build phase (BRIEF W6-BENCH): route clean +
groups within tolerance, compared against the original file's KiCad DRC to exclude baseline noise.

---

## 8. Effort estimate (agent-days)

| Work item | Crate/file | Est. |
|---|---|---|
| `dave_physics::delay` — eps_eff (microstrip Hammerstad + stripline), `fs_per_nm`, via-barrel, `net_delay_fs`, unit tests | `physics/src/delay.rs` | 2.0 |
| Core schema: `MatchGroup`/`GroupTarget`/`GroupTopology`/`FlyByChain`, `Board.match_groups`, activate reserved fields in `compile.rs` | `core/src/model.rs`, `physics/src/compile.rs` | 1.0 |
| Verify: 3 violation kinds, `GroupRule`, independent delay/stub/order re-measurement + predicates + tests | `verify/src/lib.rs`, `verify/tests/battery.rs` | 2.5 |
| Realize: `tune_net_delay` (generalize the pair loop), `tune_groups` pass, `RealizeOpts.groups`, wiring in `route_realized` | `realize/src/tuning.rs`, `pipeline.rs` | 2.5 |
| Fly-by topology builder + `RouteConfig.chain_order` + Steiner/junction exclusion | `realize/src/topology.rs`, `router` | 3.0 |
| Bench/CLI spec surface: `GroupSidecar`/`FlyBySidecar`, name→id resolution, `dave route` flag | `bench/src/spec.rs`, `run` | 1.5 |
| Gauntlet boards 6–8 ingest + group extraction + regression gating | `bench`, W6-INGEST coord | 3.5 |
| Determinism/flag-off proofs, CPU==GPU delay-fold test, integration/boardgen tests | across | 2.0 |
| **Total** | | **~18 agent-days** |

Dependencies: the delay model (item 1) and schema (item 2) are prerequisites for everything;
verify (3) and realize (4) can proceed in parallel once the delay fold's signature is frozen;
fly-by (5) is the riskiest (router path-constraint seam) and should land behind a flag first.
Coordinates with [[Wave6/CAP-RETURN-PATH]] (continuous reference plane is a DDR routing
*constraint*, enforced there, consumed here as a keep-on-layer preference) and W6-INGEST
(netclass→group extraction).

---

## 9. Untouchables checklist (self-audit)

- **Exact i128 legality / floats never decide**: delay is an `Enc`; every verdict is a proven
  lower-bound (`mismatch_lo > 0`, `stub_lo > cap`) — the PairSkew pattern. Order check is exact
  integer point comparison. ✅
- **Bit-determinism, GPU==CPU**: sorted iteration, fixed retry ladder, integer geometry, left-fold
  `Enc` delay (no reduction-order freedom); CPU==GPU delay-fold test added. ✅
- **Homotopy + finiteness**: fly-by chain is a routing *constraint* fed to the existing search;
  it narrows homotopy classes, never bypasses the T3.1 budget. ✅
- **Joint synthesis dominance**: delay depends on width (microstrip eps_eff), so `tune_groups`
  reads final fiber-solved widths — width and matching stay co-optimized, not width-first. ✅
- **Route-or-certify / honest refusal**: unmatchable nets are `UNDECIDED` with named blocking
  geometry; never fake copper, never silent drop. ✅
