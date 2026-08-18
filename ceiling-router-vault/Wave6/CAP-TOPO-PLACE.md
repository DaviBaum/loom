# CAP-TOPO-PLACE — topology + board-edit closure (pin swap, placement nudge, stubs, redundancy, guards)

W6-CAP design, Wave 6 fleet. Grounded in code as of 2026-07-17; every claim cites file:line in
`C:/Users/Davi/loom/dave` (dave repo) or `C:/Users/Davi/loom/ceiling-router` (proven crates).
Mission context: [[Wave6/BRIEF]] · ground truth: [[Wave6/AUDIT-BASELINE]] · index:
[[Wave6/INDEX]] · consumers: [[Wave6/CAP-DDR]] (fly-by needs §1 no-stub chains; reconciliation
in §1.0) · related: W6-INGEST (netclass ingestion will feed the same spec structs this doc
defines on the sidecar).

**Untouchables compliance, stated up front.** Nothing here weakens route-or-certify, homotopy
finiteness, the convex core, or joint-synthesis dominance. Every new capability follows the
three standing laws: (i) exact i128 legality — every new verify predicate below is integer
arithmetic with directed-rounded enclosures only where PairSkew already uses them
(verify/src/lib.rs:331-335); floats never decide; (ii) bit-determinism — every new pass is
single-threaded, RNG-free, canonically ordered, and OFF by default with flag-off byte-identity
(the viaopt discipline, router/src/viaopt.rs:22-30); (iii) honest refusal — every "couldn't"
is a named note or violation, never a silent skip.

---

## 0. Ordering by value/effort (the recommendation)

| rank | capability | value | effort (agent-days) | why this rank |
|---|---|---|--:|---|
| 1 | §1 Stub/T-junction control | unblocks [[Wave6/CAP-DDR]] fly-by; gauntlet boards 6–8 are DDR provers ([[Wave6/BRIEF]] gauntlet table) | 6 | Highest leverage: DDR routing is *defined* by chain topology; verify machinery (net graph) already exists for NetOpen |
| 2 | §2 Redundancy separation | closes an audit NO with mostly-existing machinery ("clearance matrix again") | 5 | The T2.1′ chain DAG already takes arbitrary pairwise s(i,j) (verify/src/chain.rs:39-44) — certificates extend for free |
| 3 | §3 Placement nudge Tier 1 (priced menu extension, advisory) | turns the vague `MovePart` item (master/src/repair.rs:161-169) into actionable component moves | 3 | Pure output-side extension of an existing artifact; no routing-byte risk |
| 4 | §4 Pin/gate swap | big wins on FPGA boards (ecp5-mini, OrangeCrab — the two boards stuck at <100%) and resistor-pack fanouts | 10 | Highest single value after stubs, but needs io-kicad surgery (reference designators + net-token splice) |
| 5 | §5 Guard traces | analog/EMC classed nets; verify-gated | 6 | Real but narrower demand; safe post-route synthesis |
| 6 | §3 Placement nudge Tier 2 (auto-apply) | optional; bounded moves + re-route + re-verify | 7 | Do last: touches board geometry; scope-honesty gate (no courtyards in the model) |

**Total: 37 agent-days** (30 without Tier-2 auto-apply). Recommended build order = rank order;
§1+§2 share the per-pair-clearance resolver (build §2's resolver first inside §1's sprint if
one fleet takes both).

---

## 1. Stub/T-junction control (no-stub chain mode + max-stub-length rule)

**What.** Per net class: (a) *chain mode* — the net's copper must be a single path visiting
all pads (fly-by/daisy-chain; T-junctions forbidden except pad-tap stubs), (b) *max stub* —
any branch that does exist is length-bounded. Feeds [[Wave6/CAP-DDR]]: DDR3/4 address/command
fly-by is exactly "chain mode + max_stub_nm ≈ tap length".

### 1.0 Reconciliation with [[Wave6/CAP-DDR]] — ONE mechanism, two spec doors

CAP-DDR (written in parallel) defines `FlyByChain { net, order, stub_len_max_nm }` inside
`GroupTopology` and the same `StubTooLong` violation, plus a router-side per-net
`chain_order: Option<Vec<Terminal>>` forced-attach mechanism. These are the SAME capability
at different granularity, and the build fleet must implement them as one:

- **Router mechanism is shared**: exactly one `chain_order` per-net facility (CAP-DDR's
  naming) in dave-router; §1.2 below is its behavior spec. CAP-DDR's FlyBy groups populate
  it with an *explicit* order; §1.1's `TopologySpec` populates it with the *canonical* order
  of §1.4 when `order: None`. Steiner exclusion is identical in both docs.
- **Verifier predicate is shared**: `StubTooLong` is ONE ViolationKind, defined once with
  §1.3's exact stub predicate (branch subtree, ≤ 1 pad, enclosure-lower-bound length);
  CAP-DDR's per-pin stub cap is the same rule with per-net budget from `FlyByChain`.
  `TopologyBranch` (this doc) and CAP-DDR's `OrderViolated` are distinct and complementary:
  TopologyBranch = "not a path after pruning stubs" (class-level, no order claim);
  OrderViolated = "a path, but the wrong visit order" (group-level, explicit order claim).
- **Budget resolution**: when both a class-level `TopologySpec` and a group-level
  `FlyByChain` cover one net, the stricter (smaller) stub budget governs — resolved at rules
  construction, deterministic, and stated in the report.
- **Effort dedup**: §1's 6 agent-days assume this shared build; CAP-DDR's estimate covers
  the group/delay layers above it. Do not double-build the graph pass.

### 1.1 Spec surface

`dave/crates/bench/src/spec.rs` — new sidecar block on `BoardSpec` (the established serde
pattern: `#[serde(default, skip_serializing_if = "Vec::is_empty")]`, spec.rs:127-178, so every
committed sidecar's bytes are unchanged and flag-off is structural):

```rust
/// §1: net topology discipline (chain mode / stub bounds).
pub struct TopologySpec {
    /// Net names under this discipline (W6-INGEST later maps KiCad netclasses
    /// to the same struct; the sidecar is the v1 source of truth).
    pub nets: Vec<String>,
    /// "chain" = copper graph must prune to a simple path over the pads;
    /// "free" = only the stub bound applies.
    pub mode: TopologyMode,            // enum TopologyMode { Chain, Free }
    /// Max stub length, nm. In Chain mode a stub is the pad-tap branch at a
    /// junction; 0 = no branches at all (strict daisy-chain through pads).
    pub max_stub_nm: i64,
    /// Optional explicit pad visit order (pad names, Chain mode only).
    /// None = canonical order (§1.4). Applies only when all names resolve.
    #[serde(default)] pub order: Option<Vec<String>>,
}
// BoardSpec += #[serde(default, skip_serializing_if = "Vec::is_empty")]
//              pub topology: Vec<TopologySpec>,
```

Resolution to net ids happens where `pairs`/`net_boxes` resolve today
(`dave_bench::runner::realize_setup`, consumed at run/src/pipeline.rs:196-198); unresolvable
net names are an `InputReject` (honest refusal, pipeline.rs:35-36), never a silent drop.

### 1.2 Router side (dave-router)

Chain-mode nets route as an **ordered sequence of 2-terminal legs** instead of the group
attach. The attach machinery already distinguishes sequential attach from Steiner re-attach
(spec.rs:139-143 "flag-off boards keep the sequential attach"; router/src/steiner.rs:200-256
computes branch vertices/degrees today). Change, in `dave_router::negotiate`/`transport`
group scheduling:

- Pad order fixed **before** negotiation (§1.4). Leg *k* routes from pad σ(k) to pad σ(k+1);
  the attach target is *only* the previous leg's terminal pad group — never arbitrary same-net
  copper (that is what creates Ts today).
- Steiner tree construction (`enable_steiner`) is **bypassed** for chain-mode nets — chain
  mode and Steiner are contradictory objectives; the spec loader rejects a net in both.
- Rip-up in negotiation rips whole chain-nets atomically (a mid-chain reroute that re-attaches
  to the tree would reintroduce Ts). Victim selection (negotiate.rs:17-19) unchanged otherwise.
- Max-stub in Free mode: not enforced by construction; the router simply avoids creating
  branches longer than the bound by pricing (existing simplify pass), and the **verifier is
  the authority** (§1.3). Honest: if the router can't satisfy it, the violation is reported,
  the run is not green — never silently waived.

### 1.3 Verify gate (dave-verify — the authority)

New `VerifyRules` field (verify/src/lib.rs:413-437):

```rust
/// §1: per-net topology claims to measure (empty = no claims, legacy behavior).
pub topology: BTreeMap<u32, TopologyRule>,   // net id → rule
pub struct TopologyRule { pub chain: bool, pub max_stub_nm: i64 }
```

New `ViolationKind` variants (extend the enum at verify/src/lib.rs:295-338):

- `TopologyBranch` — Chain mode: after pruning legal stubs, the net's copper graph is not a
  simple path.
- `StubTooLong` — a stub's length **provably** exceeds `max_stub_nm`.

**Exact predicate.** The verifier already builds per-net copper connectivity for `NetOpen`
(lib.rs:336-337); this pass reuses the same graph, on the RE-PARSED EMITTED bytes (the stage-5
authority, run/src/pipeline.rs:288-314):

1. Vertices: exact-nm segment endpoints, via centers, pad entry points. Edges: segments (per
   layer), vias (layer-crossing), pad membership. A T-tap where an endpoint of segment A lies
   in the interior of same-net same-layer segment B is a junction vertex — exact test: cross
   product (i128) == 0 ∧ 0 ≤ dot ≤ |B|² (i128).
2. Junction = vertex with graph degree ≥ 3 (degree through a via counts each layer's edges).
3. A **stub at junction j** = a branch subtree hanging off j containing ≤ 1 pad, with max
   root-to-leaf centerline length L_stub. Length = Σ per-seg lengths as directed-rounded
   enclosures, exactly the PairSkew fold (lib.rs:331-335, verify/src/lib.rs:400-409):
   violation fires iff the enclosure **lower bound** > max_stub_nm — only proven violations
   flagged, mirroring strict-`<` discipline everywhere else.
4. Chain predicate: prune every legal stub (L_stub lower bound ≤ budget AND ≤ 1 pad); the
   remainder must have all degrees ≤ 2 and exactly 2 endpoints ⇒ else `TopologyBranch` with
   the junction coordinate in `detail`.

Law-of-the-Checker: this graph walk is verify-local code; it imports nothing from dave-router
(the deliberate-duplication doctrine, verify/src/chain.rs:1-8).

### 1.4 Determinism story

Canonical pad order (when `order: None`): exact Held–Karp DP over pads for k ≤ 10 on i128
squared-distance half-matrix (minimize total chain length; ties broken lexicographically by
pad index vector); k > 10: nearest-neighbor from the lowest-index pad + 2-opt with a fixed
iteration cap, all i128 comparisons, ties by index. No RNG, no clocks, independent of `--seed`
(so chain shape never varies across seeds; only leg *geometry* negotiates). Single-threaded.
GPU: chain ordering is pre-search CPU work; the GPU seam is untouched, CPU==GPU holds.

### 1.5 Flag-off bit-identity

`topology` absent ⇒ empty vec ⇒ `VerifyRules.topology` empty ⇒ zero new violations possible;
router chain scheduling not entered. Proof obligation: committed routing hashes of all
baseline boards unchanged (the viaopt proof pattern, viaopt.rs:28-30).

### 1.6 Test plan

- `T-STUB-CHAIN`: 5-pad in-line fixture net, chain mode, stub 0 — routes as a path, verify
  green, 0 `TopologyBranch`.
- Planted T: hand-built `Routing` with a T-junction ⇒ exactly one `TopologyBranch`.
- Boundary: stub exactly at budget ⇒ legal (strict >); budget + 2 nm ⇒ `StubTooLong`.
- Fly-by prover: 9-pad DDR-shaped fixture with `max_stub_nm = 500_000` taps ⇒ green; the same
  board with one tap lengthened ⇒ `StubTooLong`. (Handoff fixture for [[Wave6/CAP-DDR]].)
- Determinism: two runs, same seed → byte-identical; seeds 42/43 → identical chain order.
- Flag-off: all committed sidecars byte-identical routing.

**Effort: 6 agent-days** (verify graph pass 2, router chain scheduling 3, fixtures/tests 1).

---

## 2. Redundancy separation (net-pair min-distance classes + layer/via prohibitions)

**What.** Classed net *pairs* (redundant channels, e.g. duplicated CAN buses, safety
interlocks) must not share a failure locus: per-pair minimum copper distance (the clearance
matrix again), optional same-layer prohibition, and minimum via-to-via distance (the honest
rendering of "shared-via prohibition" — nets never literally share a via in this model, one
via belongs to one net, core/src/model.rs:331-336; the failure mode is one drill breakout
killing both).

### 2.1 Spec surface

```rust
// bench/src/spec.rs; BoardSpec += #[serde(default, skip_serializing_if = "Vec::is_empty")]
//                                pub separations: Vec<SeparationSpec>,
pub struct SeparationSpec {
    pub name: String,                 // report label, e.g. "CAN-A/CAN-B"
    pub group_a: Vec<String>,         // net names
    pub group_b: Vec<String>,
    /// Min edge-to-edge copper distance, nm, any a-copper vs any b-copper on
    /// the same layer (supersedes base clearance when larger; never smaller).
    pub min_dist_nm: i64,
    /// Forbid a- and b-copper on the same copper layer entirely.
    #[serde(default)] pub forbid_shared_layer: bool,
    /// Min center-to-center distance between an a-via and a b-via, nm
    /// (0 = no via rule).
    #[serde(default)] pub via_min_dist_nm: i64,
}
```

Compiled at rules construction (`rules_for`, run/src/pipeline.rs:198) into a canonical
resolver — the same shape as the existing voltage-class `ClearanceTable`
(ceiling-core model.rs:163-167, keyed pairwise):

```rust
/// Shared compiled form (defined in dave-verify; the router builds its own
/// IDENTICAL copy — Law-of-the-Checker, differential-equality bench test).
pub struct SeparationRule {
    pub s_nm: i64, pub layer_exclusive: bool, pub via_dist_nm: i64, pub label: String,
}
// VerifyRules += pub separations: BTreeMap<(u32, u32), SeparationRule>,  // key: (min, max) net id
```

### 2.2 Router side

Today the router's clearance is one global `space.opts.clearance_nm` (router/src/ctx.rs:136).
Introduce a per-pair required-clearance lookup `req_clr(net_a, net_b) = max(base, separation)`
threaded through: (a) the verifier-mirrored exact conflict scan `RouterCtx::conflicts`
(ctx.rs:295) — **acceptance enforces separation exactly**, because negotiation only exits
clean when `conflicts` finds nothing (negotiate.rs:38-39); (b) grid claim pricing (inflated
present/history cost radius for classed pairs); (c) layer exclusivity as a per-net permitted-
layer mask (the diff-pair outer-layer mask precedent, physics/src/compile.rs:418-424); (d) via
distance in via site admission alongside `via_static_clear` (viaopt.rs:12-19 shows the seam).

**Certificates extend for free.** The certify-first cut finder feeds pairwise clearances into
the T2.1′ chain DAG, which is *already* built for non-uniform s(i,j) — "ALL pairs i < j enter
the DAG — voltage-class tables are non-transitive" (verify/src/chain.rs:12-13, s_nm closure at
chain.rs:39-44). `dave_master::certify::find_and_certify` (pipeline.rs:209) passes
`req_clr`-aware s values; an infeasible corridor between separated pairs then yields a
route-or-certify Farkas certificate and a `RelaxRule` repair item naming the separation class
(repair.rs:149-158 already prices clearance relaxation at (k−1)·unit) — untouchable 1
strengthened, not weakened.

### 2.3 Verify gate

New `ViolationKind` variants:

- `SeparationDistance` — exact predicate: for each copper primitive pair (seg/arc/via) of a
  classed (a, b) pair on a shared layer, dist²(shape_a, shape_b) < (w_a/2 + w_b/2 + s_nm)² in
  i128 — literally the `TraceTrace` machinery (lib.rs:849-875) with `req_clr` in place of the
  global `rules.clearance_nm` (lib.rs:1112). Implementation is a parameter change to the
  existing pair scans, not a new scan.
- `SeparationLayer` — `layer_exclusive` and both nets emit copper on one layer: violation per
  (layer, pair), exact set intersection.
- `SeparationVia` — via centers of a classed pair with dist² < via_dist² (i128).

### 2.4 Determinism / flag-off

Resolver keyed `BTreeMap<(u32,u32), _>` (sorted ids); iteration order canonical. Empty
`separations` ⇒ `req_clr` degenerates to the global constant — the code path is the same
arithmetic with the same values, and the flag-off proof is baseline routing hashes unchanged.

### 2.5 Test plan

- Fixture `redundant2`: pair forced through one channel narrower than 2w + s_min ⇒ CERTIFIED
  with the separation class named in the repair menu (proves cert path); widened channel ⇒
  ROUTED, verify green, measured min distance ≥ s_min.
- Planted: hand-routing with the pair 1 nm under s_min ⇒ exactly one `SeparationDistance`.
- Layer exclusivity fixture on 4-layer board ⇒ nets land on disjoint layers; planted same-layer
  copper ⇒ `SeparationLayer`.
- Via proximity planted ⇒ `SeparationVia`.
- Differential-equality test: router `req_clr` vs verifier `req_clr` on a fuzzed table
  (the chain.rs:6-8 bench-side pattern).
- Flag-off hashes.

**Effort: 5 agent-days** (resolver + router threading 2.5, verify variants 1, certify s-hook
0.5, tests 1).

---

## 3. Placement nudge — PRICED REPAIR MENU extension (honest scope: no placer)

**Scope honesty, first.** dave has no courtyard/3D model — only pads, keepouts, outline
(core model.rs:190-216). Full placement is out; what is *in*: (Tier 1) turning infeasibility
prices into **named component move suggestions**, and (Tier 2, optional flag) a bounded
slide/rotate of a *suggested* component with full re-route + re-verify, pure-improvement,
courtyard absence declared as a model-boundary note (the compile.rs:410-415 acknowledgment
pattern). Anything more is a placer and is refused.

### 3.1 Tier 1 — menu extension (advisory, always sound)

Today `RepairKind::MovePart` prices "net N terminals across the cut" (master/src/repair.rs:28,
161-169) — correct but not actionable: no component named, no direction. Extension:

**Spec surface** (master/src/repair.rs):

```rust
pub enum RepairKind { WidenChannel, MovePart, RelaxRule,
    /// §3: a concrete component move (Tier-1 advisory item).
    MoveComponent,
}
pub struct RepairItem {
    // existing fields unchanged (kind, target, magnitude_nm, price_lo/hi, provenance)
    /// §3: unit move direction ×1e6 (exact rational rendering; None for
    /// non-move items). serde-additive: existing consumers unaffected.
    #[serde(skip_serializing_if = "Option::is_none")] pub vector_micro: Option<(i64, i64)>,
    #[serde(skip_serializing_if = "Option::is_none")] pub rotate_mdeg: Option<i64>,
}
```

**Prerequisite** (shared with §4): pads know their component. `PadRef` (ceiling-core
model.rs:252-257) gains `pub component: Option<String>` (serde-default None, schema-additive)
filled from the footprint reference designator (§4.2 io-kicad work).

**Derivation** (master/src/repair.rs, new fn `menu_moves_for_cut`):
- CERTIFIED path (pipeline.rs:209-213): for each cut certificate, map member nets' terminals
  (pads) within the cut window to components; for each component C with n_C member terminals,
  emit `MoveComponent { target: "U7", vector: ±cut normal, magnitude_nm: deficit / n_C
  (ceil), price = unit × n_C }` — same dual/subgradient currency, same provenance strings and
  ray/no-ray branch discipline as menu_for_cut (repair.rs:127-140); the §6.12.4 or
  NO_RAY_MINIMALITY_LINE ships verbatim, unchanged (repair.rs:13-23).
- ROUTED-but-priced path: `menu_for_rmp` (repair.rs:182-197) rows + the negotiation history
  duals λ_hist (per-cell capacity prices, negotiate.rs:10-13) → top-k priced cells → nearest
  components by exact distance → advisory `MoveComponent` items with the row's interval price.
  λ_hist is a PROVISIONAL-rate quantity (negotiate.rs:34-36) so these items carry provenance
  `"negotiation history dual (PROVISIONAL steering price — not an LP dual)"` — honesty over
  gloss; only LP-dual-derived items may cite §6.12.4.

Tier 1 changes only `repairs.json`/report bytes on runs that already emit a menu; same seed ⇒
same menu (all inputs deterministic). Routing bytes untouched by construction.

### 3.2 Tier 2 — auto-apply (flag `nudge`, default absent)

```rust
// BoardSpec += #[serde(default, skip_serializing_if = "Option::is_none")]
//              pub nudge: Option<NudgeSpec>,
pub struct NudgeSpec {
    pub max_shift_nm: i64,          // per-component translation bound
    pub allow_rotate_90: bool,      // n×90° only (pad geometry stays exact)
    pub max_components: u32,        // ≤ this many components ever moved (e.g. 2)
    pub rounds: u32,                // outer loop cap (e.g. 2)
}
```

Loop (dave-run, wrapping stage 4 — the same outer position as §4's swap loop, they compose in
a fixed order: swaps round-robin first, then nudges):
1. Run route (or take the CERTIFIED verdict). Collect Tier-1 `MoveComponent` items, sorted by
   (price_hi desc, target asc) — canonical.
2. For the top item: candidate set = {vector × δ : δ ∈ {½, 1, 2} mm ∩ ≤ max_shift_nm} ×
   ({0°} ∪ {±90° if allowed}), in fixed order. Candidate legality *of the move itself* checked
   exactly before any routing: every moved pad polygon vs all other pads/keepouts/outline at
   the governing clearances, i128 (the verifier's own polygon distance kernels); no courtyard
   ⇒ model-boundary note in the report, verbatim: "component move legality is pad-level; no
   courtyard model (v1 boundary)".
3. Apply to a cloned bundle → full re-route → full re-verify (the stage-5 authority on
   re-parsed emitted bytes, pipeline.rs:281-314). Accept iff strictly better by exact
   lexicographic key (CERTIFIED→ROUTED beats all, then opens, then drc_count, then wirelength
   enclosure lower bound must improve > PROGRESS_FLOOR_NM — the viaopt no-churn floor
   pattern, viaopt.rs:52-56); else revert. Pure improvement pass; refusals logged as
   `NudgeNote` (the RefineNote pattern, viaopt.rs:66-70).
4. At most `rounds` accepted moves; every applied move recorded in `moves.json` + the D-053
   provenance gr_text.

**Emit**: a moved footprint means its `(at x y rot)` token changes — a new `EditPlan` edit
kind "replace recorded footprint-at span" in io-kicad (extract.rs already records source
offsets, e.g. RawPad.offset extract.rs:59; the footprint `at` span gets recorded the same
way). This is the second sanctioned non-append edit after strip mode (emitk.rs:6-8) and is
licensed only when `moves.json` exists — see §3.3.

**Verify gate**: `ViolationKind::MoveUndeclared` (intake, the ArcUnsupported intake pattern
lib.rs:200): stage 5 re-parses the emitted board, diffs every footprint `at` against the
input board, and refuses unless each delta is exactly licensed by a `moves.json` entry within
`max_shift_nm`. All electrical consequences of a move are automatically measured because
stage 5 re-derives *everything* from the emitted bytes (pipeline.rs:288-314) — pads moved ⇒
clearances, connectivity, aprons all re-measured. No trust in the mover.

### 3.3 Determinism / flag-off / tests

Deterministic: canonical item and candidate order, exact acceptance, no RNG. `nudge` absent ⇒
loop never entered ⇒ byte-identical (hash proof). Tests: fixture where one connector 1 mm
inside an infeasible channel flips CERTIFIED→ROUTED after one suggested move (asserts Tier-1
item names the right component and Tier-2 applies it); planted un-licensed `at` diff ⇒
`MoveUndeclared`; degenerate-dual fixture keeps INTERVAL prices on move items (repair.rs
C3 pin, repair.rs:207-237 pattern); flag-off hashes; determinism repeat-run.

**Effort: Tier 1 = 3 agent-days; Tier 2 = 7 agent-days** (io-kicad at-splice 2, loop 2,
verify intake diff 1, fixtures 2).

---

## 4. Pin/gate swap (netlist edit + re-route + re-verify)

**What.** Logically equivalent pins (resistor-pack legs, FPGA bank I/O, spare gates) may be
exchanged to untangle routing. A swap is a *netlist edit*: pads exchange net assignment; the
board file must carry the edit; the verifier must be able to refuse any unsanctioned edit.

### 4.1 Spec surface

```rust
// bench/src/spec.rs; BoardSpec += #[serde(default, skip_serializing_if = "Vec::is_empty")]
//                                pub swap_groups: Vec<SwapGroupSpec>,
pub struct SwapGroupSpec {
    /// Footprint reference designator, e.g. "U3" / "RN2".
    pub component: String,
    /// Pin-level equivalence classes: pad names within one inner Vec are
    /// interchangeable. e.g. [["1","2","3","4"]] for a resistor network side.
    #[serde(default)] pub pins: Vec<Vec<String>>,
    /// Gate-level units: pad-name tuples that move TOGETHER; all listed units
    /// are interchangeable as wholes. e.g. [["1","2","3"],["4","5","6"]] (7400).
    #[serde(default)] pub units: Vec<Vec<String>>,
}
```

**Ingest honesty.** `.kicad_pcb` carries no pin-equivalence data, and KiCad symbol metadata
has only *unit* interchangeability (interchangeable-units flag in `.kicad_sym`) — pin-level
swap groups mostly do not exist in KiCad's data model. Therefore: the sidecar is the v1
source of truth; an optional `--schematic <dir>` scanner (W6-INGEST scope)
may auto-derive `units` from `.kicad_sym` interchangeable-unit flags *where present* and must
say so in provenance ("units derived from symbol library X"). No invented equivalences, ever
— a wrong swap is a wrong board, worse than an unrouted one.

### 4.2 io-kicad prerequisites (C:/Users/Davi/loom/ceiling-router/crates/io-kicad)

1. **Reference designators.** `RawFootprint` today captures only `at`/`rot`/`pads`
   (extract.rs:44-48). Extend with `reference: Option<String>` parsed from
   `(fp_text reference "U1" …)` (2022 dialect) and `(property "Reference" "U1")` (2023+
   dialect) — both inside the supported window 20221018–20240108 (extract.rs:22-24). Threads
   through to `PadRef.component` (§3.1 prerequisite; model.rs:252-257).
2. **Pad net-token spans.** `RawPad` records its source offset (extract.rs:59); additionally
   record the exact `Span` of each pad's `(net N "name")` child so a swap can be spliced.
3. **New EditPlan edit**: "replace pad net token" — swaps rewrite `(net 12 "A")` ↔
   `(net 15 "B")` at the recorded spans, preserving all other bytes (the D-046 splice
   doctrine: input + minimal edits + appended copper, never a rewrite, emitk.rs:1-10).

### 4.3 The swap engine (new module `dave_router::swap` or `dave_run::swap`)

Outer loop around routing (run/src/pipeline.rs:143 `run_route`, wrapping stage 4; runs
*before* §3 Tier-2 nudges in the composed order):

1. Route once. If ROUTED green, stop (swaps are for trouble, not churn). If CERTIFIED or
   dirty/incomplete, propose swaps.
2. **Canonical proposal**: for each swap group (BTreeMap order: component, then class index),
   solve the assignment of group pins → nets minimizing exact total half-perimeter wirelength
   (i128 Manhattan distances from each pad center to the bounding box of its candidate net's
   other terminals). ≤ 8 pins: exact Hungarian/DP; larger: fixed-pass pairwise-exchange hill
   climb, i128 comparisons, ties by (component, pad_name) lexicographic. Gate-level `units`
   swap as whole tuples only. Zero-improvement groups propose nothing.
3. Apply proposals to a **cloned** bundle (nets' pad lists exchanged) → full re-route → full
   re-verify. Accept iff strictly better by the exact lexicographic key of §3.2 step 3;
   revert otherwise. At most `SWAP_ROUNDS_MAX = 3` accepted rounds (fixed constant, PLAN-
   style termination budget).
4. Every accepted swap → `swaps.json` artifact `{component, pad_a, pad_b, net_a, net_b}` +
   provenance gr_text line; emitted board carries the spliced pad-net tokens.

Certify interaction (untouchable 1): if the *original* netlist is CERTIFIED infeasible but a
sanctioned swap makes it routable, the shipped verdict is ROUTED with the swap declared —
route-or-certify is *stronger*: the certificate for the un-swapped netlist can be retained as
an artifact (`certificate.pre_swap.json`) showing why the edit was needed. If no swap
sequence within budget routes it, the final verdict is the certificate for the **last tried**
netlist plus the swap trail — never a fake success.

### 4.4 Verify gate

- `ViolationKind::SwapIllegal` (intake-class, lib.rs:200 pattern): stage 5 diffs pad→net
  assignments of the emitted board against the input board (both re-parsed; the diff is exact
  set arithmetic on (component, pad_name, net) triples). Every difference must be licensed by
  `swaps.json` AND lie within a declared swap group (pins: within one equivalence class;
  units: whole-tuple exchange between declared units). Anything else ⇒ `SwapIllegal`, run not
  green. The checker recomputes group membership from the sidecar itself — it never trusts
  the router's claim (Law-of-the-Checker, chain.rs:1-8).
- Everything electrical needs no new code: stage 5 re-derives nets from the emitted bytes
  (pipeline.rs:288-314), so `NetOpen`, clearances, width boxes, pair skew are all measured
  against the *swapped* netlist automatically. The EMIT-FIDELITY tripwire (pipeline.rs:
  253-272) keeps in-memory vs emitted agreement honest through the new splice path.

### 4.5 Determinism / flag-off

Single-threaded, RNG-free, canonical orders everywhere, exact acceptance; seed enters only via
the inner route legs exactly as today. Same seed ⇒ same swap trail ⇒ byte-identical outputs.
GPU: swap logic is CPU pre/post-route; CPU==GPU untouched. `swap_groups` absent ⇒ loop not
entered ⇒ byte-identical (hash proof on all committed boards).

### 4.6 Test plan

- `T-SWAP-CROSS`: resistor-pack fixture with two crossed nets — unswapped needs 2 vias/detour;
  with a declared group the engine swaps, routes planar; assert `swaps.json` content, emitted
  pad-net tokens exchanged, re-parse verify green, wirelength strictly improved.
- Gate swap: 7400-style fixture, units exchange as wholes; a proposal splitting a unit must
  never be generated (unit-atomicity unit test).
- Planted `SwapIllegal`: hand-edited emitted board with an undeclared pad-net change ⇒ fires;
  a declared-but-out-of-class swap in swaps.json ⇒ fires.
- Certified→swap→routed fixture (the §4.3 verdict path), pre-swap certificate retained.
- No-improvement board: engine proposes nothing, bytes identical to swap-off run.
- Determinism: repeat-run hash; io-kicad round-trip: swap splice + empty routing re-parses
  with 0 degradations and byte-identity outside the two net tokens.

**Effort: 10 agent-days** (io-kicad reference + spans + splice 3, engine 3, run loop + verdict
plumbing 2, verify diff + fixtures 2).

---

## 5. Guard traces (post-route synthesis, verify-gated)

**What.** For classed victim nets: grounded guard traces flanking the victim on its layer,
stitched to the ground net with vias at bounded pitch. Guards are *ordinary copper of the
ground net* — so every existing legality rule applies to them with zero special cases; the
new verify rules only check the guard-specific claims (presence/coverage, stitch pitch).

### 5.1 Spec surface

```rust
// BoardSpec += #[serde(default, skip_serializing_if = "Vec::is_empty")]
//              pub guards: Vec<GuardSpec>,
pub struct GuardSpec {
    pub nets: Vec<String>,            // victim net names
    pub ground: String,               // guard net (must resolve; else InputReject)
    pub width_nm: i64,                // guard trace width
    pub gap_nm: i64,                  // victim-edge to guard-edge gap
    pub stitch_pitch_nm: i64,         // max via spacing along guard; 0 = no vias (2-layer)
    pub sides: GuardSides,            // enum { Both, Either }
    /// Verify slack: uncovered victim length allowed at ends/corners, nm.
    pub end_slack_nm: i64,
}
```

### 5.2 Synthesis (dave-realize, new pass after aprons in `realize/pipeline.rs`)

For each victim's final emitted centerline polyline (post-simplify, post-apron): offset each
side by d = w_victim/2 + gap + w_guard/2; generate guard segments per victim segment (exact
integer offset endpoints via the existing exact offset kernels); clip each candidate guard
seg against ALL other copper with the router's own exact admission
(`StaticIndex::seg_ok` + net-net chord clearance + full conflict scan — the viaopt seam,
viaopt.rs:14-20); drop sub-minimum fragments; stitch vias at `stitch_pitch_nm` spacing from
each guard chain start, each site licensed by `site_fits` + `via_static_clear`
(viaopt.rs:12-16). Emitted as primitives of the ground net's `RoutedNet`. Synthesis is
best-effort and **says so**: every dropped fragment/via is a `GuardNote` in the report
(RefineNote pattern); the verifier — not the synthesizer — decides if the result is green.

### 5.3 Verify gate

`VerifyRules += pub guards: Vec<GuardRule>` (victim id, ground id, band, pitch, sides,
slack). New `ViolationKind`s:

- `GuardGap` — **exact coverage predicate**: for each victim straight segment, project every
  same-layer ground-net segment lying within the distance band [d_lo, d_hi] onto the victim
  axis (i128 dot products; a ground seg is "in band" iff its distance² to the victim
  centerline is within [d_lo², d_hi²] over the overlapping parameter interval — conservative
  rendering: endpoints-in-band ∧ parallel within the exact same-direction test, cross == 0
  after common-factor reduction; non-parallel copper contributes no coverage, the safe
  direction). Union the covered intervals (exact rational endpoints over a common i128
  denominator); violation iff total uncovered length's enclosure lower bound >
  `end_slack_nm`, per required side (`Both` ⇒ each side measured; `Either` ⇒ max coverage
  side). Only proven violations flag (PairSkew discipline, lib.rs:331-335).
- `GuardStitchPitch` — consecutive stitch-via centers along each guard chain with
  dist² > pitch² (i128) ⇒ violation (skipped when pitch = 0).

Guards' own legality (clearance to victim and everything else, width, via catalog) needs no
new rules — they are ground-net copper measured by the existing scans (lib.rs:849-875,
via catalog lib.rs:431-437).

### 5.4 Determinism / flag-off / tests

Deterministic: victims by net id, segments in emit order, stitch positions by integer
arithmetic from chain start; no RNG. `guards` absent ⇒ pass skipped, `VerifyRules.guards`
empty ⇒ byte-identical (hash proof). Tests: single-victim fixture ⇒ both-side guards, green;
planted missing guard seg ⇒ `GuardGap`; planted 1-via-removed ⇒ `GuardStitchPitch`; congested
fixture where one side can't fit with `sides: Either` ⇒ green with GuardNotes, with
`sides: Both` ⇒ honest `GuardGap` (the run is not green — no silent waiver); determinism +
flag-off hashes.

**Effort: 6 agent-days** (synthesis 2.5, coverage predicate 2, fixtures/tests 1.5).

---

## 6. Cross-cutting notes for the build fleet

- **One resolver, two copies.** §2's `req_clr` and §1's topology rules exist once in
  dave-verify and once router-side, deliberately duplicated with a bench differential test —
  never a shared function (verify/src/chain.rs:1-8 doctrine).
- **Composition order is fixed and canonical**: certify-first → route → §4 swaps (≤ 3
  rounds) → §3 Tier-2 nudges (≤ 2) → §5 guard synthesis → §1/§2 rules measured at stage 5
  with everything else. Each outer edit round re-runs certify-first on the edited netlist —
  route-or-certify holds at every intermediate netlist, not just the first.
- **Board-edit honesty invariant** (new, shared by §3 Tier 2 and §4): the emitted file may
  differ from the input ONLY by (a) appended copper/provenance (D-046), (b) strip-mode
  excisions, (c) spliced pad-net tokens licensed by `swaps.json`, (d) spliced footprint `at`
  tokens licensed by `moves.json`. Stage 5 verifies (c)/(d) by exact diff
  (`SwapIllegal`/`MoveUndeclared`) — the checker assumes the router is adversarial.
- **Gauntlet hooks** ([[Wave6/BRIEF]] 10-board table): §1 gates boards 6–8 (DDR), §4 targets
  boards 2–3 (FPGA, currently stuck at 79–92%), §2/§5 add classed-net fixtures to the bench;
  every capability lands with its flag absent from all committed sidecars so W6-BENCH
  regression gates stay byte-stable until a board opts in.

**Total effort: 37 agent-days** (§1: 6, §2: 5, §3: 3+7, §4: 10, §5: 6); critical path for
[[Wave6/CAP-DDR]] is §1 alone.
