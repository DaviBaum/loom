# CAP-POWER-FAB — Power delivery + manufacturing closure

Wave-6 workstream **W6-CAP** (capability closure) + **W6-FABREADY**. Mandate: make dave's
output *fab-ready out of the box* on the power/plane axis and on the manufacturing-DRC axis.
Ground truth: [[Wave6/BRIEF]] (the mission + THE FOUR UNTOUCHABLES) and [[Wave6/AUDIT-BASELINE]]
(the ~25 NOs this doc attacks). Read those first.

This design is deliberately **phased and concrete**. Every feature names its spec surface
(exact field/type), its owning crate/file, its verify gate (`ViolationKind` + the exact
i128 predicate), its determinism story, its flag-off bit-identity proof obligation, and an
effort estimate in agent-days.

Related Wave-6 notes: [[Wave6/CAP-RETURN-PATH]] (return-path/plane awareness — shares the
plane model with §1 here; coordinate on the `PlaneAssignment` type), [[Wave6/CAP-DDR]] (length
tuning — shares `match_group`), [[Wave6/INGEST]] (netclass→VClass + voltage extraction feeds §3).

---

## 0. What already exists (grep-verified, file:line) — the seams we build on

The whole design is "wire the reserved hooks to real gates." Nothing here needs a new
geometry kernel; the i128 predicate library and the non-transitive clearance core already exist.

| Existing seam | Location | What it gives us |
|---|---|---|
| `Board.clearances: ClearanceTable` with `s: BTreeMap<(VClass,VClass),Nm>`, `s_wall: BTreeMap<VClass,Nm>` | `core/src/model.rs:163-167,213` | The **non-transitive clearance matrix** already in the model — §3 wires it into verify. |
| `PhysicsSignature.vclass: VClass`, `.ref_plane_layer: Option<u8>`, `.i_ua`, `.dt_mk_max` | `core/src/model.rs:220-241` | Voltage class per net (§3), plane ref (§1/§6), current+ΔT (§6 thermal vias). |
| `chain_demand_x2(members, s_nm, wall_lo, wall_hi)` — O(k²) difference-constraint DAG, `s_nm(i,j)` callback | `verify/src/chain.rs:39-88` | The exact engine that consumes an arbitrary clearance matrix. §3 replaces the constant `s_nm` with a `(VClass,VClass)` lookup — **zero new math**. |
| `verify()` scalar `rules.clearance_nm` / `wall_clearance_nm` | `verify/src/lib.rs:1110-1113,412-437` | The single scalar we upgrade to a matrix lookup (§3), preserving flag-off identity when the matrix is trivial. |
| `ViolationKind` enum (14 kinds), `Violation{kind,net_a,net_b,layer,detail}` | `verify/src/lib.rs:295-347` | Where every new gate registers. Additive-only. |
| Union-find connectivity + `completion_pct` (eligible = ≥2 pads, connected AND clean) | `verify/src/lib.rs:1440-1575,365-367` | §1 pours join this union-find so pour connectivity counts in completion. |
| i128 predicates: `orient`, `dist2_pp`, `dist2_ps(_cmp)`, `dist2_ss(_cmp)` (all `Nm2(i128)`) | `core/src/exact.rs:137-328` | Exact building blocks for every geometric gate in §4/§1. `_cmp` returns `Ordering` vs a `rhs` — no float, no epsilon. |
| `point_in_polygon`, `min_dist2_pt_poly` | `verify/src/lib.rs` (used at 457-458) | Pour-in-region + apron predicates reuse these. |
| Copper pours `zone()` **ignored, preserved verbatim** (D-054/D-056), warning-as-data | `io-kicad/src/extract.rs:570-580` | The exact spot §1 replaces "ignore" with "consume geometry + fill." |
| `Provenance.general_thickness_nm: Option<i64>` (board thickness, parsed) | `io-kicad/src/kicad.rs:82`, `extract.rs:294` | §4 drill-aspect-ratio input — already parsed, unused. |
| `ViaType{drill_nm,annulus_nm,antipad_nm,span,cost_milli}` | `core/src/model.rs:171-179` | §4 annular-ring + §6 thermal via geometry. |
| Emit = **append-only EditPlan splice** of primitives (`emit_bytes`) | `io-kicad/src/emitk.rs:40-70` | §1 emits `(zone …(filled_polygon…))` as appended entries; §4 acid-trap/mask-dam run on the emitted `Primitive` stream **before** splice. |
| Farkas cut certificate (`verify_cut`, `CutClaim`, `CutVerdict`) | `verify/src/cut.rs:60-98,346` | §3 isolation barrier crossings and §1 IR-drop reuse the route-or-certify letter shape. |

**The pattern for every gate below:** a rule struct on `VerifyRules` (`None`/empty = feature
off ⇒ bit-identical), a `ViolationKind`, an exact i128 predicate that is STRICT-`<` (violation
proven, never "close"), and a matching router-side cost/constructor so the router avoids what
the checker forbids. The checker never imports router code (Law-of-the-Checker); shared facts
travel as `core::model` values only.

---

## 1. Copper pours / planes — NATIVE fill (the load-bearing decision)

### 1.1 Build-vs-borrow — decided: NATIVE fill is required

The mandate asks for an honest decision. Two options:

- **Borrow (emit un-filled zones, let KiCad refill):** emit the `(zone …)` outline with no
  `(filled_polygon)`, rely on the operator running *Edit → Fill All Zones* in KiCad. **Rejected**
  for the "print it and it works off the bat" bar: (a) an un-filled zone is a KiCad DRC
  *unconnected* + *unfilled-zone* finding — the board is NOT DRC-clean as emitted, violating
  W6-FABREADY's "measured, not asserted" success bar; (b) dave's completion metric cannot count
  a fill it did not compute — a plane net would read as open, breaking route-or-certify honesty;
  (c) dave cannot verify clearance/thermal-relief on geometry it did not produce, so the four
  untouchables (exact i128 legality) would not cover the largest copper feature on the board.
- **Native fill (dave computes the filled polygon, emits it, and verifies it):** the fill is a
  first-class routed artifact — clearance-checked, connectivity-counted, thermal-relief-gated.
  This is the only path that makes "0 unconnected, 0 real violations under the board's own rules"
  *true* for plane nets. **Chosen.**

Native fill is a bounded polygon-boolean problem, not open research: pour region minus
(clearance-inflated foreign copper ∪ keepouts ∪ board-edge margin), then thermal-relief spokes
carved at same-net plane pads. dave already owns exact i128 polygon predicates; the new piece is
an integer polygon clipper. We build it deterministically (§1.6) rather than pull a float library.

### 1.2 Spec surface — new/consumed types

New model types in **`core/src/model.rs`** (additive, serde-derived like every sibling):

```rust
/// §W6.1 A parsed copper pour request (from a KiCad `(zone (fill yes) …)` block).
/// Ingested, never "ignored" (replaces the D-054/D-056 drop for FILLED zones;
/// keepout zones stay on the existing keepout path).
pub struct PourSpec {
    pub net: u32,                    // owning net (0 = unconnected pour: legal, no connectivity claim)
    pub layer: u8,                   // single copper layer (one PourSpec per layer of a *.Cu zone)
    pub outline: Polygon,            // zone outline, model frame (centered), i128-safe ints
    pub priority: u16,              // KiCad zone priority; higher wins overlap (deterministic tie-break §1.6)
    pub min_width_nm: Nm,            // zone min copper width (thermal-gap / spoke sizing floor)
    pub thermal_gap_nm: Nm,          // relief gap around connected pads
    pub thermal_spoke_w_nm: Nm,      // relief spoke width
    pub thermal_spoke_count: u8,     // spokes per pad (KiCad default 4)
    pub is_plane: bool,              // hatch=none solid plane vs. copper pour (affects IR-drop verify phase 2)
}

/// §W6.1 The COMPUTED fill for one PourSpec: what dave emits and verifies.
pub struct PourFill {
    pub net: u32,
    pub layer: u8,
    pub islands: Vec<Polygon>,       // filled copper, holes = antipads/reliefs; each a valid CCW-outer/CW-holes Polygon
    pub relief_spokes: Vec<Primitive::Seg-equivalent>, // spoke stubs joining pad to pour (emitted as Seg for clearance reuse)
    pub orphan_islands: Vec<Polygon>,// islands touching NO same-net pad → REMOVED before emit, reported as data
}
```

Extend `Board` and the routing payload:

- `Board.pours: Vec<PourSpec>` (`core/src/model.rs:208`, additive field; default `vec![]`).
- `Routing.pour_fills: Vec<PourFill>` (`core/src/model.rs:347`, additive; default `vec![]`).

### 1.3 Where each piece lives

| Piece | Crate/file | Notes |
|---|---|---|
| Parse `(zone (fill yes) …)` → `PourSpec` | `io-kicad/src/extract.rs:570` (`zone()`) | Split the current fn: `keepout` present ⇒ existing keepout path; else if `(fill yes)` ⇒ build `PourSpec` (was: warn+drop). Layer fan-out for `*.Cu` reuses `zone_layer_names` (extract.rs:626). `priority`/`min_thickness`/`thermal_gap`/`thermal_bridge_width` are direct child tokens. |
| Fill computation (the clipper) | **new** `realize/src/pour.rs` | `fill_pour(spec, &Board, &Routing_so_far) -> PourFill`. Integer polygon clip; §1.4 algorithm. |
| Thermal-relief spoke synthesis | `realize/src/pour.rs` (`relief_spokes()`) | Uses same-net `PadRef.poly` on `spec.layer`; §1.5. |
| Emit `(zone …(filled_polygon (pts…)))` | `io-kicad/src/emitk.rs` (`appended_entries`, emitk.rs:59) | New appended-entry builder; un-centers to file frame (D-041) via the existing codec. Append-only ⇒ preserves T-ROUNDTRIP. |
| Verify pour clearance + connectivity | `verify/src/lib.rs` (`verify()`, +`check_pours`) | §1.7. |
| Router-side: reserve pour region, price plane crossings | `router/src/pricing.rs` | Pour layers become preferred return-copper; signal routing over a plane is cheap, cuts in the plane priced (coordinate with [[Wave6/CAP-RETURN-PATH]]). |

### 1.4 Fill algorithm (deterministic integer clip)

Fill(spec) = `spec.outline`  **minus**  the union of, for every obstacle/foreign copper on
`spec.layer`:

- foreign-net segments/vias/pads inflated by `clearance(spec.net.vclass, other.vclass)` (§3 matrix)
  + own half-width;
- keepouts on the layer inflated by `wall_clearance`;
- board-edge margin (outline eroded by `wall_clearance`);
- same-net pads → NOT subtracted (they connect), but get thermal-relief carving (§1.5).

Implementation: **scanline / trapezoidal decomposition on i128 coordinates** with rational
intersection points snapped to the nm grid by directed rounding (obstacle side rounds
*outward* — the fill never encroaches; a snapped fill edge is always ≥ the exact clearance,
so the emitted geometry passes its own §1.7 gate by construction). No floating point.
Inflation of a polygon by radius `r` uses the exact Minkowski-with-disk **outer** approximation:
offset each edge outward by `r` and round each rounded corner with a bounded chord fan
(≤ `min_width_nm/4` sagitta) — conservative (fill shrinks), deterministic, i128.

Connectivity: after clipping, flood-fill islands (integer polygon adjacency). An island that
contains no same-net `PadRef` centroid and no same-net via is an **orphan** → dropped
(`orphan_islands`, reported). This is exactly KiCad's "remove islands" and keeps the fill from
inventing floating copper that would read as a spurious clean net.

### 1.5 Thermal-relief spokes on plane pads

For each same-net pad on `spec.layer` inside the pour: carve an antipad ring of width
`spec.thermal_gap_nm` around the pad, then punch `spec.thermal_spoke_count` spokes of width
`spec.thermal_spoke_w_nm` at deterministic angles (0°,90°,180°,270° in the pad's local frame;
skipped if a spoke would collide with foreign copper — checked with `dist2_ss_cmp`). Spokes are
emitted as `Primitive::Seg` on the pour net so the existing trace-trace + connectivity paths
cover them for free. A pad with **zero** surviving spokes is a hard finding (§1.7
`ThermalReliefStarved`) — an unconnected plane pad is a fab defect, not a silent open.

### 1.6 Determinism

- Fill is a pure function of `(PourSpec, Board, Routing)` — all integer. Scanline order is by
  (y, then x) ascending; island enumeration by (min-y, min-x) lexicographic; overlapping pours
  resolved by `(priority desc, net asc, layer asc)` — total order, no ties.
- Corner-rounding fan count is a fixed function of `r` and `min_width_nm` (no float trig: chord
  vertices from the exact half-angle rational tangents, same table CPU and GPU).
- GPU: fill runs CPU-side in phase 1 (it is not the route wall — see [[Wave6/GPU-DESIGN]]);
  the determinism contract is CPU==CPU byte-identical fills across runs. If later moved to GPU,
  the integer scanline is reproducible because it uses no atomics-order-dependent reduction.

### 1.7 Verify gate

New `ViolationKind`s (append to `verify/src/lib.rs:295`):

- `PourClearance` — a `PourFill` island edge closer than the required clearance to foreign
  copper/keepout/edge. Predicate: for every fill-boundary segment vs. every foreign
  seg/via/pad on the layer, `dist2_ss_cmp(fill_edge, foreign, req_x2²) == Less` where
  `req_x2 = own_edge_is_zero_width` so `req = clearance(vclassA,vclassB)` (fill has no
  half-width — its *boundary* is the copper edge). STRICT: equality is legal.
- `PourSelfConnect` — a fill island claims net N but is not electrically joined to N's routed
  copper/pads (orphan that escaped removal). Predicate: island shares no unioned node with any
  net-N pad in the connectivity union-find.
- `ThermalReliefStarved` — a same-net pad enclosed by the pour has 0 surviving spokes AND is
  not otherwise connected. Predicate: pad node's union-find class excludes the pour island.

**Connectivity counting:** in `verify()`'s union-find (lib.rs:1440+), each `PourFill.islands`
becomes a node; union it with any pad/seg/via whose copper touches it (exact `dist2` ≤ 0
overlap, i.e. `point_in_polygon` of a pad vertex in the island, or spoke endpoint on island
boundary). Result: a plane net with pads tied to its fill reports **connected**, so
`completion_pct` (lib.rs:365) counts it. This is the whole point — a ground plane is "routed."

### 1.8 IR-drop-aware plane verify — PHASED (phase 2, not this milestone)

Deferred but specified so the model lands right the first time. Add `PhysicsSignature` already
has `i_ua`. Phase-2 gate `PlaneIRDrop`: model the fill island as a resistor mesh (nodes =
island triangulation vertices, edge conductance = `sheet_resistance(layer thickness) × geom`),
inject `i_ua` at load pads, sink at the power-entry pad, solve `G·v = i` (integer-preconditioned
CG on a rational system, or certified interval bound), flag when any load node's drop exceeds a
new `PhysicsSignature.ir_budget_uv: Option<i64>`. The **infeasibility** direction reuses the
Farkas/route-or-certify letter (`verify/src/cut.rs`): if no fill within the region can meet the
budget, emit a priced repair (widen pour / add plane layer / move entry). Phase-2 is its own
milestone; phase-1 ships fill + clearance + connectivity + thermal relief.

### 1.9 Flag-off bit-identity

`Board.pours` empty ⇒ `fill_pour` never called, `Routing.pour_fills` empty ⇒ `appended_entries`
emits nothing new ⇒ **byte-identical** to today (T-ROUNDTRIP identity preserved). Boards whose
zones were historically stripped by the manual-surgery recipe now keep them; the regression gate
runs the 10-board gauntlet both with pours-on and (via a `--strip-zones` compat flag) pours-off,
asserting the pours-off path is byte-identical to the current pipeline.

### 1.10 Test plan

- Unit: single square pour, one foreign pad → fill has a correctly-sized hole; assert every
  island edge `dist2_ss_cmp ≥ req` (property test over LCG-random obstacle sets, like
  `chain.rs:212`'s oracle).
- Golden: 4-layer board with a GND plane + 20 vias → KiCad opens the emitted file, *Fill All
  Zones* is a **no-op** (dave's fill already fills the zone identically within 1 grid unit), DRC
  clean under the board's rules.
- Thermal relief: BGA power pad in a plane → exactly `thermal_spoke_count` spokes, each
  `thermal_spoke_w_nm` wide, connectivity holds; delete spokes in a mutation test → `NetOpen`.
- Gauntlet regression: boards 3 (OrangeCrab, 6L), 4 (Jetson, 8L), 5 (Virgo, 10L) have real
  planes — success = 0 unconnected on plane nets, DRC delta vs original file = 0 real violations.

**Effort: 9 agent-days** (fill clipper 4, thermal relief 1.5, emit 1, verify gates 1.5, tests 1).
IR-drop phase-2 is a separate **6 agent-days**, not counted here.

---

## 2. Decoupling proximity — cap-to-pin loop rules

### 2.1 Spec surface

Decoupling is a **per-(cap-net, powered-pin) loop-length rule**. The ingest side must identify
cap↔pin pairs; the rule is enforced geometrically. New model:

```rust
/// §W6.2 A decoupling constraint: this cap's power/ground pads must reach their
/// served pin and the reference plane within tight loop bounds.
pub struct DecapRule {
    pub cap_net_pwr: u32,            // cap's power-side net
    pub cap_net_gnd: u32,           // cap's ground-side net
    pub served_pin: PadRef-id,      // the IC pin this cap decouples (content-hash Id)
    pub max_loop_len_nm: Nm,        // max cap-pad → pin loop copper length
    pub max_via_to_plane_nm: Nm,    // max cap-pad → nearest same-net plane via distance
}
```

Lives in `core/src/model.rs` as `Board.decaps: Vec<DecapRule>` (additive). Populated by
ingest from a sidecar or heuristic (cap footprint adjacent to IC power pin sharing the net);
the heuristic association is [[Wave6/INGEST]]'s job — this doc owns the **rule + gate**.

### 2.2 Verify gate

`ViolationKind::DecapLoopTooLong` and `DecapViaFar`.

- Loop length: the verifier already re-derives per-net centerline copper length (the PairSkew
  machinery, `verify/src/lib.rs:401-410` + the directed-rounding enclosure fold). Reuse it: sum
  the copper length on the shortest cap-pad→served-pin path (union-find already has the
  adjacency; run a BFS on the copper graph weighted by `length_enclosure`, `core/src/exact/enclosure.rs:333`).
  Predicate: `loop_len_enclosure.lo > max_loop_len_nm` (STRICT, proven-only — flag only when the
  **lower bound** exceeds budget, mirroring PairSkew's directed rounding so we never false-flag).
- Via-to-plane: nearest same-net (`cap_net_gnd`) via/plane-stitch to the cap ground pad:
  `min over vias dist2_pp(cap_gnd_pad_center, via.at)`; flag when `dist2 > max_via_to_plane²`
  (i128, exact).

### 2.3 Router side

`router/src/pricing.rs`: a `DecapRule` adds a strong attractor pulling the cap's escape onto the
served pin's power via and the nearest plane via — implemented as a negative price on the
short-loop lattice edges, bounded so it never overrides legality (untouchable: floats never
decide; the attractor is a cost, the i128 acceptance still gates).

### 2.4 Determinism / flag-off / tests

- Deterministic: BFS order by node id; enclosure fold is the existing directed-rounding path.
- `Board.decaps` empty ⇒ no gate, bit-identical.
- Tests: cap 2 mm from pin with 1 mm budget → `DecapLoopTooLong`; move cap to 0.5 mm → clean.
  Property test: loop length gate never fires when the true path ≤ budget (uses the enclosure
  lower bound, so a hair-under path is never falsely flagged).

**Effort: 3 agent-days** (rule+model 0.5, loop BFS+gate 1.5, router attractor 0.5, tests 0.5).

---

## 3. Creepage / HV — voltage-class clearance MATRIX + isolation regions

**This is the highest-leverage item: the non-transitive clearance core already exists and is
tested (`chain.rs`); we are wiring it, not building it.**

### 3.1 The matrix is already in the model — wire it into verify

Today `verify()` uses a single scalar `rules.clearance_nm` (`verify/src/lib.rs:1112`,
`1217`, `1239`, `1257`). The model already carries `Board.clearances: ClearanceTable` with
`s: BTreeMap<(VClass,VClass),Nm>` and per-net `vclass` (`core/src/model.rs:163-167,231`). The
change:

- Add to `VerifyRules` (`verify/src/lib.rs:412`): `pub clearance_matrix:
  BTreeMap<(VClass,VClass), i64>`, `pub wall_matrix: BTreeMap<VClass,i64>`, `pub net_vclass:
  BTreeMap<u32, VClass>`. Keep `clearance_nm` as the **fallback/default** for pairs absent from
  the matrix.
- Replace the three constant `clr` sites with `clearance_of(a.net, b.net)` =
  `clearance_matrix.get((min,max vclass)).copied().unwrap_or(clearance_nm)`. Symmetric key
  (sorted pair) so `(A,B)` and `(B,A)` agree.
- The chain/cut side (`verify/src/chain.rs`, `cut.rs`) **already** takes `s_nm(i,j)` as a
  callback — pass a closure that reads the matrix by the members' vclasses. The non-transitive
  worked example (`chain.rs:114` T-TRACE-1) is *exactly* an HV pair skipping a mid net. Zero new
  math; the DAG already handles `s_AC > s_AB + w_B + s_BC`.

### 3.2 Creepage vs clearance (the HV subtlety, honestly modeled)

Clearance = through-air straight-line; creepage = along-surface path around slots/edges. dave's
`dist2_*` predicates measure straight-line (clearance). For creepage we add **slot-aware
distance**: when an isolation slot (a milled cutout in `Board.outline.holes` or an `Obstacle::
Keepout` tagged `isolation`) separates two nets, the required separation is met by the slot
itself (the surface path must go around it). Model this as: a net pair whose straight-line
distance is < creepage but which are on opposite sides of a registered `IsolationBarrier`
(§3.3) is **legal** (the barrier provides the creepage); a pair with no barrier between them is
measured against the straight-line clearance number. This is conservative and exact.

### 3.3 Isolation-region spec + barrier-crossing violation

```rust
/// §W6.3 A galvanic isolation boundary: no copper of a net in `domain_a` may share
/// copper with a net in `domain_b`, and any crossing must be an approved component
/// (optocoupler/transformer/cap footprint) — never a trace.
pub struct IsolationBarrier {
    pub id: Id,
    pub barrier_poly: Polygon,       // the forbidden strip (the isolation gap region)
    pub domain_a: BTreeSet<u32>,     // nets on side A (primary)
    pub domain_b: BTreeSet<u32>,     // nets on side B (secondary)
    pub min_creepage_nm: Nm,         // required surface separation across the barrier
}
```

`Board.isolation: Vec<IsolationBarrier>` (additive). Gate `ViolationKind::IsolationCrossing`:
any copper primitive of a `domain_a` net that intersects `barrier_poly` OR comes within
`min_creepage_nm` of any `domain_b` copper. Predicate: `point_in_polygon(seg endpoint,
barrier_poly)` OR `dist2_ss_cmp(seg_a, seg_b, min_creepage²) == Less` for `a∈A, b∈B`. STRICT.
The **route-or-certify** law extends cleanly: if a net must cross a barrier to connect its pads
(pads on both sides), dave emits an infeasibility certificate ("net N straddles isolation
barrier B; no legal route exists") reusing the `cut.rs` letter shape — never a silent short.

### 3.4 Ingest — voltage classes from the board

[[Wave6/INGEST]] owns extraction; the hook exists (`io-kicad/src/kicad.rs:413`
netclass→VClass). Source of voltage class: KiCad netclass names (`HV`, `MAINS`, `48V`…) →
`VClass`, plus a sidecar override. The clearance matrix itself comes from the board's netclass
clearance table + a creepage standard table (IPC-2221 / IEC-60950 spacing by voltage) keyed on
`(VClass,VClass)`. dave stores the *numbers*; it does not invent them — the standard table is a
provenance-hashed input (like the physics fits, `physics/src/compile.rs:389`).

### 3.5 Determinism / flag-off / untouchables

- Matrix lookup is a `BTreeMap` (ordered, deterministic). Sorted-pair key ⇒ symmetric,
  order-free.
- **Flag-off bit-identity:** empty `clearance_matrix` + empty `net_vclass` ⇒ `clearance_of`
  always returns `clearance_nm` ⇒ every predicate is identical to today. This is the critical
  proof: the scalar path is the `unwrap_or` default, so a board with no voltage classes routes
  and verifies byte-identically. Regression gate asserts it on all 10 gauntlet boards.
- Untouchables preserved: still exact i128 (the matrix values are `i64` nm, compared via the
  same `_cmp` predicates); the non-transitive DAG is the *existing* proven core (untouchable #3,
  the convex-geometry/chain core — we feed it, never weaken it).

### 3.6 Tests

- Reuse `chain.rs:114` T-TRACE-1 / `:167` 5-net non-transitive as the matrix-driven gate's
  oracle (they already encode HV-pair-skips-mid).
- Isolation: primary/secondary split with a barrier strip → trace crossing flagged; opto
  footprint crossing allowed (component, not trace); net straddling barrier → infeasibility cert.
- Creepage: two HV nets 1 mm apart, budget 3 mm, no barrier → violation; same pair with a milled
  slot between → legal.

**Effort: 5 agent-days** (matrix wiring into verify+chain 1.5, creepage/barrier model+gate 2,
infeasibility cert reuse 0.5, tests 1). Ingest of voltage numbers is [[Wave6/INGEST]]'s budget.

---

## 4. Fab minutiae — acid trap, mask dam, drill aspect, annular ring

All four run on **emitted geometry** (the `Primitive` stream) just before the emit splice, and
are re-measured by the checker. All are pure i128 predicates.

### 4.1 Min-angle / acid-trap predicate

Acute copper angles etch-trap acid. Rule: at any vertex where two same-net segments meet (or a
seg meets a pad edge) on the same layer, the interior copper angle must be ≥ `min_angle`
(default 90°; a Rules field). Predicate WITHOUT trig: for the two edge direction vectors `u`,`v`
at the vertex, the interior angle < θ_min iff `dot(u,v) > 0` (acute) **and** `dot(u,v)² ×
den > cos²(θ_min) × |u|²|v|²` — all i128 (`dot` and `cross` from `orient`-style products). For
θ_min = 90° it collapses to the exact test `dot(u,v) > 0` ⇒ acute ⇒ `AcidTrap`. Cos²(θ_min) for
other angles is a rational from a provenance-hashed table (no float at decision time).

- Field: `Rules.min_copper_angle_ratio_micro: Option<i64>` (`cos²θ` ×1e6, integer). `None` ⇒ off.
- `ViolationKind::AcidTrap`. Lives: predicate in `verify/src/lib.rs` (`check_acid_traps`);
  router avoids by the funnel/arc realizer (`realize/src/funnel.rs`, `arcs.rs`) preferring
  obtuse turns — coordinate so emitted turns are ≥ θ_min by construction.

### 4.2 Soldermask dam min-web

Between two adjacent mask openings (pads) the remaining soldermask "web" must be ≥
`min_mask_web_nm` or the dam is unmanufacturable (mask slivers flake, bridging risk). Rule: for
every pair of pads whose mask openings (pad poly inflated by `mask_expansion_nm`) are on the same
side, `dist2_ss_cmp(maskA_edge, maskB_edge, min_web²) == Less` ⇒ `MaskDamThin`. Reuses
`dist2_ss`. Mask expansion is a parsed pad/board property (add to ingest;
default from KiCad `(solder_mask_margin)`).

- Field: `Rules.min_mask_web_nm: Option<Nm>`, plus per-pad `PadRef.mask_expansion_nm: Nm`.
- `ViolationKind::MaskDamThin`. Report-only first pass (it is a placement property dave may not
  be able to fix by routing), rule-gated once placement-nudge (a separate NO) lands.

### 4.3 Drill aspect ratio vs board thickness (trivial — thickness already parsed)

Aspect = board_thickness / drill_diameter; fab houses cap it (default 10:1 for through,
higher forbidden — unplateable). `Provenance.general_thickness_nm` is **already parsed**
(`io-kicad/src/kicad.rs:82`) and currently unused. Gate: for each emitted via, aspect =
`thickness_nm / via.drill_nm`; `aspect > max_aspect` ⇒ `DrillAspectExceeded`. Pure integer
compare: `thickness_nm × 1 > max_aspect × drill_nm` (rearranged, no division). Blind/buried spans
use the span's dielectric sub-thickness (sum of `Dielectric.height_nm` across the span from the
stackup) instead of full board thickness — the stackup gives it exactly.

- Field: `Rules.max_drill_aspect_ratio: Option<u32>` (integer ratio, default 10). Board thickness
  flows from `Provenance` into `VerifyRules.board_thickness_nm: Option<i64>`.
- `ViolationKind::DrillAspectExceeded`. Router side: via catalog selection (`router/src/viaopt.rs`)
  rejects a via type whose drill violates aspect at this stackup — it becomes an unusable catalog
  entry, so the router never proposes it.

### 4.4 Annular ring as an explicit min rule

Today annular ring is implicit in the via catalog (`ViaType.annulus_nm`, checked only as a
catalog *identity* match, `verify/src/lib.rs:1187-1191`). Make it an **explicit min rule**:
`annulus = (pad_diameter − drill)/2 ≥ min_annular_nm`, and — the real fab failure — the
**post-drill-breakout** annular under worst-case registration: `annulus − drill_tolerance ≥
min_annular_nm`. Gate `AnnularRingThin`: `2 × via.annulus_nm − 2 × drill_tol_nm < 2 ×
min_annular_nm` (×2 integer form matching the chain units convention). Applies to via pads AND
component through-hole pads (pad poly vs its `(drill)` hole).

- Field: `Rules.min_annular_nm: Option<Nm>`, `Rules.drill_tolerance_nm: Nm`.
- `ViolationKind::AnnularRingThin`. Router: catalog filter (same seam as §4.3).

### 4.5 Determinism / flag-off / tests

- All predicates integer, pairwise-deterministic (iteration by primitive index / pad id).
- Every `Rules.*` field is `Option`/default ⇒ `None` = off = bit-identical. The whole §4 block is
  dark unless the board's rules populate the fields.
- Tests: acute-Y trace junction → `AcidTrap`, 90° → clean; two pads 50 µm mask-web with 100 µm
  min → `MaskDamThin`; 1.6 mm board with 0.15 mm drill (10.6:1) at 10:1 cap → `DrillAspectExceeded`;
  0.05 mm annulus with 0.1 mm min → `AnnularRingThin`. Each with an oracle mutation.

**Effort: 4 agent-days** (acid-trap 1, mask-dam 1, drill-aspect 0.5, annular 0.75, tests 0.75).

---

## 5. Test-point access + copper-balance report

### 5.1 Test-point access rule

ICT/flying-probe needs each test-point pad reachable from one side with a clear approach:
min pad diameter, min center-to-center spacing between probed points, and no taller-than-probe
obstruction. Report-first (a NO in the audit), then a rule.

- Field: `Board.testpoints: Vec<PadRef-id>` (nets/pads flagged as TP by fabrication attribute or
  netclass); `Rules.min_tp_diameter_nm`, `Rules.min_tp_spacing_nm`.
- Gate `ViolationKind::TestPointAccess`: TP pad diameter `< min_tp_diameter` OR two TPs closer
  than `min_tp_spacing` (`dist2_pp` exact). Report-only first pass.
- Lives: report in `run/src/report.rs`; gate in `verify/src/lib.rs`.

### 5.2 Copper-balance per-layer density report (report-first)

Warpage/etch-uniformity wants balanced copper fraction across layers. Report the copper area
fraction per layer = `Σ copper_area(layer) / board_area`, integer area via the shoelace
(`orient`-based, exact i128 `Nm2`). Flag imbalance (max−min fraction across layers >
threshold) as **data**, not a violation, in phase 1.

- New report struct `CopperBalance { per_layer_fraction_micro: Vec<i64>, imbalance_micro: i64 }`
  in `verify` output; printed by `run/src/report.rs`.
- Phase 2 rule `CopperBalanceSkew` once dave can add balancing copper (thieving) — spec'd, not
  built.

### 5.3 Determinism / flag-off / effort

- Areas are exact integer shoelace; deterministic. Absent TP list / thresholds ⇒ nothing emitted.
- Tests: two TPs at min spacing (legal) vs under (flag); known-area board → exact fraction.

**Effort: 2.5 agent-days** (TP rule 1, copper-balance area report 1, tests 0.5).

---

## 6. Thermal vias under hot pads (spec-driven)

### 6.1 Spec surface

A hot pad (power device thermal pad) needs a via array to the plane for heat spreading. Driven
by `PhysicsSignature.i_ua` + `dt_mk_max` (both exist, `core/src/model.rs:225-226`) or an explicit
spec.

```rust
/// §W6.6 Required thermal via array under a hot pad.
pub struct ThermalViaRule {
    pub pad: PadRef-id,              // the hot (thermal) pad
    pub to_layer: u8,               // heat-sink plane layer
    pub min_via_count: u16,          // required stitching vias into the pad
    pub via_type: String,           // catalog via type (must exist in via_catalog)
    pub max_pitch_nm: Nm,            // max spacing so the array is a real heat path
}
```

`Board.thermal_vias: Vec<ThermalViaRule>` (additive). Association (which pad is hot, how many
vias) from device power + `dt_mk_max` is a small physics calc reusing the IPC-2221 thermal
form already in `physics/src/compile.rs:105-114` (thermal width floor) generalized to via-array
thermal resistance — or an explicit sidecar. Rule + gate owned here; the count-from-physics
derivation is a phase-2 refinement (phase 1 = explicit `min_via_count`).

### 6.2 Verify gate + realizer

- Realizer `realize/src/pour.rs` (shared with §1) places the via array on a deterministic grid
  inside the pad, `via_type` from catalog, pitch ≤ `max_pitch_nm`, each via clearance-checked
  by the existing via paths.
- Gate `ViolationKind::ThermalViaInsufficient`: fewer than `min_via_count` catalog-legal vias
  landing inside the pad polygon connecting `pad.layer`→`to_layer`. Predicate: count vias with
  `point_in_polygon(via.at, pad.poly)` and `span covers (pad.layer,to_layer)`; `< min_via_count`
  ⇒ flag. Integer/exact.

### 6.3 Determinism / flag-off / effort

- Grid placement by (row,col) lexicographic; deterministic. Empty `thermal_vias` ⇒ off,
  bit-identical.
- Tests: pad needing 9 vias with 4 placed → flag; 9 placed on a ≤max_pitch grid → clean;
  via colliding foreign copper is dropped and re-counted (honest under-count, never fake).

**Effort: 2.5 agent-days** (rule+model 0.5, array realizer 1, gate 0.5, tests 0.5). Physics-driven
count derivation: separate **2 agent-days** (phase 2).

---

## 7. Cross-cutting: new model surface, violation kinds, phasing

### 7.1 All new `core/src/model.rs` additions (additive-only, §4.6 discipline)

`Board.pours`, `Board.decaps`, `Board.isolation`, `Board.testpoints`, `Board.thermal_vias`;
`Routing.pour_fills`; new `Rules` fields (`min_copper_angle_ratio_micro`, `min_mask_web_nm`,
`max_drill_aspect_ratio`, `min_annular_nm`, `drill_tolerance_nm`, `min_tp_*`);
`PadRef.mask_expansion_nm`; `PhysicsSignature.ir_budget_uv` (phase 2). New structs `PourSpec`,
`PourFill`, `DecapRule`, `IsolationBarrier`, `ThermalViaRule`. Every one serde-derived and
defaulted so old artifacts deserialize unchanged (the `t_model_shells_serde_roundtrip` test at
`model.rs:471` extends to cover them).

### 7.2 All new `ViolationKind`s (append at `verify/src/lib.rs:295`)

`PourClearance`, `PourSelfConnect`, `ThermalReliefStarved`, `DecapLoopTooLong`, `DecapViaFar`,
`IsolationCrossing`, `AcidTrap`, `MaskDamThin`, `DrillAspectExceeded`, `AnnularRingThin`,
`TestPointAccess`, `ThermalViaInsufficient`. Plus phase-2: `PlaneIRDrop`, `CopperBalanceSkew`.
All additive; `VerifyReport::drc_count` (lib.rs:379) picks them up automatically since it counts
everything except `NetOpen`.

### 7.3 THE FOUR UNTOUCHABLES — preservation argument

1. **Route-or-certify:** every new failure that blocks connection (isolation straddle §3.3,
   pour orphan §1.7) emits the existing infeasibility-certificate letter (`cut.rs`); no new
   silent-open path. Pour connectivity is *counted*, so a plane net is honestly "routed."
2. **Homotopy/T3.1 finiteness:** untouched — no new search. Pours/vias/reliefs are placed by
   deterministic construction, not homotopy search; the route wall is unchanged.
3. **Convex-geometry / non-transitive clearance core:** §3 *feeds* the existing `chain_demand_x2`
   DAG (`chain.rs`) — we supply a richer `s_nm` callback, the proven core is untouched.
4. **Joint trace synthesis dominance:** width/impedance path (`physics/compile.rs`) unchanged;
   new gates are additive clearance/geometry checks, never a width-first shortcut.

Plus the standing laws: **exact i128** — every §-predicate is `dist2_*`/`orient`-based on `Nm2(i128)`
with STRICT-`<`, floats never decide (creepage cos²θ and IR-drop use provenance-hashed rational
tables, decided in integer). **Bit-determinism** — all placement/fill orders are total integer
orders; CPU==GPU holds because no gate uses order-dependent float reduction. **Honest refusal** —
every "can't" (starved relief, insufficient thermal vias, dropped orphan) is *reported data*,
never a faked success; under-counting (enclosure lower bounds) is the deliberate safe direction.

### 7.4 Phasing (ship order, each gated on the 10-board gauntlet)

| Phase | Contents | Days |
|---|---|---|
| **P1 — Fab DRC** (§4 + §5.1) | acid-trap, mask-dam, drill-aspect, annular, TP access — pure predicates on emitted geometry, no new synthesis. Lowest risk, immediate KiCad-DRC parity. | ~5 |
| **P2 — Clearance matrix + HV** (§3) | wire `ClearanceTable` into verify+chain, isolation barriers. Leverages proven core. | ~5 |
| **P3 — Native pours** (§1 P1) | fill + clearance + connectivity + thermal relief. The big one; unlocks plane nets in completion. | ~9 |
| **P4 — Power proximity** (§2 + §6 P1 + §5.2) | decap loops, thermal via arrays, copper-balance report. | ~8 |
| **P5 — Physics-driven (phase 2)** | IR-drop plane verify, thermal-via count from physics, copper-balance rule. | ~10 |

**Total P1–P4 (fab-ready-out-of-the-box core): ~27 agent-days. P5 (deep physics): +10.**

### 7.5 Regression / bit-identity gate (applies to every phase)

Every phase runs the 10-board gauntlet (BRIEF §"10-board gauntlet") twice: **features-off**
(all new `Option`/`Vec` fields empty) must be **byte-identical** to the pre-phase binary
(T-ROUNDTRIP + emitted-file diff = 0); **features-on** must improve or hold the KiCad-DRC delta
vs. the original file (0 new real violations). The pours phase additionally verifies that KiCad's
*Fill All Zones* on dave's output is a no-op within one grid unit — the operational definition of
"native fill is correct."

---

## Summary

Everything in this mandate is a **wiring + bounded-construction** job, not new research: the
non-transitive clearance core (§3), the i128 predicate library (§4/§1), the union-find
completion metric (§1 connectivity), the parsed-but-unused board thickness (§4.3), and the
reserved `vclass`/`ref_plane_layer`/`i_ua`/`dt_mk_max` signature fields (§3/§1/§6) are all
already present. The one genuinely new engine is the **deterministic integer pour clipper**
(§1.4) — justified as *required* for fab-ready output because a plane you don't fill is a plane
you can't verify or count as connected. Native fill is the decision. Total **~27 agent-days** for
the fab-ready core (P1–P4), **+10** for the physics-deep phase (P5).

Cross-links: [[Wave6/BRIEF]] · [[Wave6/AUDIT-BASELINE]] · [[Wave6/INDEX]] ·
[[Wave6/CAP-RETURN-PATH]] (plane model shared) · [[Wave6/CAP-DDR]] (match_group shared) ·
[[Wave6/INGEST]] (voltage/decap/TP extraction feeds §3/§2/§5).
