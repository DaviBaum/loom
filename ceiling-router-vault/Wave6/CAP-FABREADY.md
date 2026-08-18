# CAP-FABREADY — "fab-ready out of the box": definition, final gate, honesty contract, comb pass, scorecard

W6-FABREADY design. Mission context: [[BRIEF]] · ground truth: [[AUDIT-BASELINE]] · index: [[INDEX]].
Related (peer designs this gate depends on or feeds — reconciled against their texts): [[CAP-UNIVERSAL]] (W6-INGEST: rules synthesis, zone extraction, surgery automation — F1/RP), [[CAP-POWER-FAB]] (native pours — F3/F5 end-state; its "Refill Zones is a no-op" acceptance test runs on this harness), [[CAP-DDR]] (delay/match budgets — F6), [[CAP-SI]] (return-path/crosstalk enforcement — future F-clause candidates), [[CAP-TOPO-PLACE]].

Everything below is cited against real code (`C:/Users/Davi/loom/dave`, `C:/Users/Davi/loom/ceiling-router/crates/io-kicad`) and against experiments run TODAY (2026-07-17) on this machine with the installed KiCad 10.0.3 (`C:/Program Files/KiCad/10.0/bin/kicad-cli.exe`).

---

## 0. Ground truth: what exists, what was measured today

### 0.1 The pipeline as built

- Staged pipeline `parse → stage0 physics → certify-first → route/realize → emit → re-parse → verify → stage5 report`: `crates/run/src/pipeline.rs:1-10`, `run_route` at `pipeline.rs:143`, authoritative measurement on RE-PARSED EMITTED bytes in `stage5_from` at `pipeline.rs:281-357`. Stage dirs `stage0..stage5` created in `crates/run/src/artifacts.rs:83-89`; artifacts are clock-free canonical JSON (`artifacts.rs:6-9` — "no clocks in any artifact path or body").
- Five exit states, verbatim tokens + exit codes: `crates/run/src/report.rs:10-35`.
- dave-verify violation surface: `ViolationKind` at `crates/verify/src/lib.rs:295-338` (TraceTrace, TraceObstacle, TraceWall, OutsideOutline, ViaKeepout, ViaSpanIllegal, ArcUnsupported, ArcUncertain, UnknownViaType, ZeroWidth, WidthOutOfBox, PairSkew, NetOpen); `green()` = no violations ∧ completion ≥ 100 (`lib.rs:374-376`); connectivity is an exact i128 union-find over segs/vias/pads (`lib.rs:1472-1577`, NetOpen emitted at `lib.rs:1570-1577`).
- Emission is append-only splice: segments + vias only, arcs refused as ModelBoundary (`io-kicad/src/emitk.rs:126-131`); provenance is one `gr_text` on Cmts.User (`emitk.rs:182-197`).
- Zones: **copper pour zones are ignored-but-preserved verbatim** with a warning-datum ("repour after routing") — `io-kicad/src/extract.rs:570-577`; only keepout zones carry routing meaning (`extract.rs:588-599`).
- Rules source is the **spec sidecar, not the board**: `load_spec` refuses a board with no `<name>.spec.json` (`crates/bench/src/runner.rs:133-146`); the netclass→VClass hook is frozen-unimplemented (`io-kicad/src/kicad.rs:413-439`).
- Bench harness: per-board Row schema `crates/bench/src/bin/dave-bench.rs:98-141`, emit-fidelity cross-check `dave-bench.rs:174-210`, determinism byte-compare `dave-bench.rs:452-476`, outputs `bench/scoreboard.json` + `BENCH.md` (`dave-bench.rs:997-1011`).
- Emitted geometry is any-angle: raw lattice paths are octilinear (`crates/space/src/lattice.rs:14`), but `simplify_net` string-pulls into any-angle chords with a clean-board safety belt (`crates/router/src/negotiate.rs:480-499`), and realize discretizes arcs into chord fans (`crates/realize/src/arcs.rs`, TOL_SAG_NM). This is the "legal but unmaintainable spaghetti" §4 fixes.

### 0.2 Measured today on this machine (formative facts)

1. **kicad-cli 10.0.3 is installed** and `kicad-cli pcb drc` supports: `--format json`, `--severity-all`, `--severity-exclusions`, `--all-track-errors`, `--schematic-parity`, `--exit-code-violations`, and crucially **`--refill-zones` + `--save-board`** ("Refill zones before running DRC" / "Save the board after DRC"). **Native pour filling with thermal relief is therefore available as a delegated mechanism — dave does not need to implement a pour engine to satisfy "planes filled natively"; KiCad's own filler is the native filler.**
2. **The DRC JSON schema** (`$schema: https://schemas.kicad.org/drc.v1.json`) was captured live: top-level `{coordinate_units, date, ignored_checks[], included_severities[], kicad_version, schematic_parity[], source, unconnected_items[], violations[]}`; each violation `{type, severity, description, items[{description, pos{x,y}, uuid}]}`. Fields `date` and `source` are run-varying; item `uuid`s for objects that carry no uuid in the file are **regenerated randomly at each load** (verified: the synthetic mini board's footprints/tracks carry no uuids in bytes, yet DRC items show uuids). Both facts drive the normalization spec in §2.3.
3. **`out/mini.routed.kicad_pcb` — GREEN under dave-verify (0 DRC, committed scoreboard) — shows 3 `severity:error` `type:clearance` violations under KiCad 10** ("clearance 0.2000 mm; actual 0.1601 mm", Pad 3 [N2_µ] vs Track [N1]): the sidecar rule is 0.15 mm (`boards/mini.spec.json: clearance_nm 150000`) while KiCad, seeing no project/netclass rules, judged under its 0.2 mm default. **Neither tool is wrong; they used different rulebooks.** This is the rules-parity problem the definition must close (§1 F4, §3).
4. **The raw synthetic bench boards do not load in KiCad at all**: `kicad-cli pcb drc` fails with "Failed to load board" on `boards/mini.kicad_pcb`; bisection shows the cause is the deliberate pass-through fixture token `(x_ceiling_unknown 42 "x")` that io-kicad tolerates by design. With that token removed, the file loads and DRC runs. Stage 6 must therefore handle "board not KiCad-loadable" as a first-class `Unavailable` verdict for fixture boards (real gauntlet boards load; they came from KiCad).

---

## 1. THE DEFINITION — FAB-READY, measurable

**FAB-READY(board B, rules R_B, seed s)** is a conjunction of eight measured clauses. Every clause names its measuring instrument. No clause is ever asserted from router state; each is measured on artifacts (the standing dave-verify discipline, extended by one external instrument).

| # | Clause | Predicate (measured) | Instrument |
|---|--------|----------------------|------------|
| F1 | **Ingest-clean** | `ceiling_io_kicad::parse_bytes` returns Ok on the ORIGINAL bytes with zero manual-surgery preprocessing; every tolerated degradation is warnings-as-data, and none is in the surgery class (version bump, zone strip, pad rewrite — the [[BRIEF]] §"proven manual-surgery recipe" list, which W6-INGEST automates away) | io-kicad parse + degradation ledger |
| F2 | **Route-100** | dave state = ROUTED with `completion_pct == 100 ∧ violations == ∅` on re-parsed emitted bytes (`verify/src/lib.rs:374-376`), OR an honest CERTIFIED-INFEASIBLE with licensed certificate (untouchable 1). FAB-READY is only claimable in the ROUTED branch; CERTIFIED is its own honest terminal | dave-verify (exact i128) |
| F3 | **Pours filled natively** | every copper zone in B is filled in the delivered artifact, thermal relief per the zone's own settings. End-state (reconciled with [[CAP-POWER-FAB]] §1): **dave computes the fill (exact i128) and emits it**, and stage-6 leg B's `--refill-zones` acts as the independent cross-check — KiCad's refill must be a NO-OP over dave's fill (their §2 acceptance test, run by this harness). Interim (until native fill lands): leg B's `--refill-zones --save-board` output is the deliverable and F3 reports `pours.fill_source: "kicad"` — claimable only together with the §3.1 refusal note, since dave did not verify that copper | dave-verify (end-state) + kicad-cli (cross-check / interim filler) |
| F4 | **KiCad-DRC clean under the board's own rules** | `real_errors == ∅` where real = routed-leg violations minus the instance-matched baseline set (formal methodology §2.4), both legs run **with the board's own project rules adjacent** (netclass-aware; §2.2 rules-parity precondition) | kicad-cli DRC, JSON |
| F5 | **Every net connected per KiCad connectivity** | routed-leg `unconnected_items == []` after refill (KiCad's connectivity graph sees pour copper; dave's union-find cannot until Z2 — §3.2) | kicad-cli DRC, JSON |
| F6 | **Class budgets met** | every impedance-classed net's emitted widths inside its per-(net,layer) box (`WidthOutOfBox` count 0 — `verify/src/lib.rs:330`), every pair inside skew budget (`PairSkew` 0 — `lib.rs:335`), and — once the W6-CAP delay/match designs land — every `match_group`/`length_nm_max`/delay-classed net inside budget via new verify-gated kinds (the reserved-unenforced fields at `physics/compile.rs:403-416` become enforced) | dave-verify |
| F7 | **Deterministic re-run** | same (B, R_B, s) ⇒ byte-identical stage-4 emitted artifact (existing law, `dave-bench.rs:452-476`) AND byte-identical `fab_gate.json` verdict artifact (clock-free by the §2.3 normalization). CPU==GPU hash equality where a GPU leg ran | bench byte-compare |
| F8 | **Honest claim discipline** | the string `FAB-READY` appears in report.md **iff** F1–F7 all measured true in this run. Any unmet or unmeasurable clause ⇒ the report names it (`FAB-READY: NOT CLAIMED — <clause>: <reason>`). No partial credit, no silent downgrade | run/report renderer |

Notes:

- F2 keeps dave-verify as the exact legality authority (untouchable: floats never decide legality). F4/F5 are an **additional external instrument, conjunction only**: KiCad's float DRC can *revoke* a fab-ready claim, it can never *license* copper dave-verify refused. Gates only tighten.
- F3's "natively" means: filled by KiCad's production filler, with the zone's own `(thermal_gap …) (thermal_bridge_width …)` settings, not by a dave re-implementation. dave's obligations are upstream: don't route through pour-critical regions blindly (Z1), don't mis-score plane-net connectivity (Z2) — §3.2.
- The per-board success bar of the 10-board gauntlet ([[BRIEF]] lines 52-54) is exactly F1 ∧ F2 ∧ F4 ∧ F5; FAB-READY adds F3, F6, F7, F8 on top.

---

## 2. The final-gate harness — pipeline stage 6

### 2.1 Placement and crate

New workspace crate **`crates/fabgate`** (`dave-fabgate`): subprocess invocation, JSON parsing, normalization, baseline diff, verdict. It stays out of `dave-run`'s core so the pipeline crate stays process-spawn-free except for one call site, and so dave-bench can reuse the identical implementation (the `dave_bench::runner` reuse-first discipline, `run/src/pipeline.rs:7-10`).

Wiring:

- `crates/run/src/pipeline.rs`: after `stage5_from` returns ROUTED, call `dave_fabgate::run_gate(...)`; artifact dir `stage6/` (extend `RunCtx::create` loop `0..=6` at `artifacts.rs:85`); register artifact kind `"fab_gate"` in the typed registry (`artifacts.rs:57-70`).
- `crates/bench/src/bin/dave-bench.rs`: new `--fabgate` leg (the `--gpu`/`--master` measurement-mode pattern, `dave-bench.rs:42-58`); Row gains `fab: Option<FabRowSummary>` with `skip_serializing_if` (additive schema — scoreboard byte-stable when off, the `gpu_wall_ms` precedent at `dave-bench.rs:127-132`).
- CLI: `dave route BOARD --fabgate on|off` (default: sidecar field `fabgate`, absent = off in v1 so committed runs are byte-identical), `--kicad-cli PATH`, `--project PATH`.

### 2.2 Exact spec surface

```rust
// crates/fabgate/src/lib.rs
pub struct FabGateConfig {
    /// Resolution order: --kicad-cli flag > KICAD_CLI env > known install
    /// globs ("C:/Program Files/KiCad/*/bin/kicad-cli.exe", PATH). Missing
    /// resolves to Verdict::Unavailable, never a crash, never a fake pass.
    pub kicad_cli: Option<PathBuf>,
    /// The board's own project file (.kicad_pro). Copied ADJACENT to both
    /// legs' board copies with the SAME BASENAME — KiCad resolves netclass
    /// rules only through an adjacent same-name project. None ⇒ rules-parity
    /// NOT ESTABLISHED (§3.1) and FAB-READY not claimable.
    pub project: Option<PathBuf>,
    pub refill_zones: bool,        // default true (F3)
    pub schematic_parity: bool,    // default false (needs the .kicad_sch)
    pub timeout_s: u64,            // default 600; expiry ⇒ Unavailable{timeout}
}

/// stage6/fab_gate.json — schema "fab_gate/1", clock-free (artifacts.rs law).
pub struct FabGateReport {
    pub schema: String,                    // "fab_gate/1"
    pub kicad_version: String,             // must be EQUAL on both legs
    pub rules_parity: RulesParity,         // Board | SidecarOnly (§3.1)
    pub baseline: DrcSummary,              // original-file leg
    pub routed: DrcSummary,                // emitted+refilled leg
    pub real_errors: Vec<DrcKey>,          // R_err  (gate predicate: empty)
    pub real_warnings: Vec<DrcKey>,        // reported, non-gating v1
    pub baseline_excluded: Vec<DrcKey>,    // every exclusion listed, never silent
    pub unconnected_items: u64,            // routed leg (gate predicate: 0)
    pub pours: PourSummary,                // {zones: u32, refilled: bool, filled_sha: String, filled_sha_stable: Option<bool>}
    pub verdict: FabVerdict,
}
pub enum RulesParity { Board, SidecarOnly }
pub struct DrcSummary { pub errors: u64, pub warnings: u64, pub by_type: BTreeMap<String, u64> }
pub struct DrcKey { pub kind: String, pub severity: String, pub items: Vec<ItemKey> } // kind = DRC "type"
pub enum ItemKey {
    /// uuid that appears VERBATIM in the original file bytes (stable identity).
    Uuid(String),
    /// everything else: position quantized to 0.1 µm (pos.x·10000 rounded) —
    /// stable across loads; load-generated uuids are random (measured §0.2.2).
    Pos { x_dum: i64, y_dum: i64 },
}
pub enum FabVerdict {
    Pass,
    Fail { reasons: Vec<String> },          // e.g. "3 real clearance error(s)", "2 unconnected"
    Unavailable { reason: String },         // "kicad-cli not found", "board not KiCad-loadable: …", "timeout"
}
```

### 2.3 Execution + determinism story

Per run (stage 6, ROUTED runs only):

1. Materialize `stage6/orig/<base>.kicad_pcb` (original bytes) and `stage6/routed/<base>.kicad_pcb` (stage-4 emitted bytes), `<base>` = the project basename when `project` is given (else the board's own stem); copy `<base>.kicad_pro` adjacent to **both**. Same-basename adjacency is what makes KiCad apply the board's own netclass rules — this is the mechanical fix for the §0.2.3 finding.
2. Leg A (baseline): `kicad-cli pcb drc --format json --severity-all -o baseline.drc.json orig/<base>.kicad_pcb`. No refill — the baseline is the file as the author shipped it (its DRC noise is theirs, including stale fills).
3. Leg B (routed): `kicad-cli pcb drc --format json --severity-all --refill-zones --save-board -o routed.drc.json routed/<base>.kicad_pcb`. `--save-board` makes `stage6/routed/<base>.kicad_pcb` the **delivered, pour-filled artifact** (F3).
4. Normalize both JSONs: drop `date`; reduce `source` to basename; map every item to `ItemKey` (uuid only if that exact uuid string occurs in the ORIGINAL file bytes — one substring scan; otherwise Pos). `fab_gate.json` is built solely from normalized data ⇒ clock-free and content-stable, satisfying the artifact law (`artifacts.rs:6-9`) and F7.
5. Diff (§2.4), render verdict, write `stage6/fab_gate.json`, append the report block.

**What byte-determinism covers, honestly stated:** dave's laws cover dave's bytes — the stage-4 emitted artifact and `fab_gate.json` are byte-identical across same-seed re-runs. The KiCad-filled board (`--save-board` output) is produced by a third-party binary whose bit-stability dave does not control; the harness *measures* it instead of assuming it: the determinism leg re-runs leg B and records `pours.filled_sha_stable = Some(bool)`. A `false` never fails dave's determinism gate (it is KiCad's fill, reported), but it is visible in every scorecard. No silent assumption (untouchable: honest refusal).

**Exit-state integration** (no sixth SEC 7.6 state; the five tokens at `report.rs:10-22` are script-parsed and stay frozen):

| stage-5 state | FabVerdict | resulting state + report line |
|---|---|---|
| ROUTED | Pass | ROUTED; report gains `FAB-READY` block (F8) |
| ROUTED | Fail | **UNDECIDED** — "stage6: N real KiCad error(s) / M unconnected under the board's own rules"; a dave-green/KiCad-red disagreement is a divergence to investigate, never shippable success (mirrors the EMIT FIDELITY tripwire, `pipeline.rs:252-272`) |
| ROUTED | Unavailable | ROUTED stands; report: `FAB-READY: NOT CLAIMED (stage 6 unavailable: <reason>)` — an absent external tool cannot un-route a board, but it can and does block the claim |
| CERTIFIED / UNDECIDED / … | (not run) | unchanged; stage 6 only ever runs on ROUTED |

### 2.4 Baseline-noise exclusion methodology (formal)

Let `V_orig` and `V_routed` be the normalized violation multisets of legs A and B. Key each violation as `K(v) = (kind, severity, sorted multiset of ItemKeys)`.

- **Baseline set** `B = {K(v) : v ∈ V_orig}` (multiset).
- **Real set** `R = V_routed ∖ B` (multiset difference by key; each baseline instance cancels at most one routed instance).
- **Gate predicate (F4/F5):** `R|severity=error == ∅ ∧ unconnected_items == []`.

Hard rules, each enforced in code and pinned by a test:

1. **Instance-matched only.** Exclusion happens by key, never by type. There is no "ignore all courtyard warnings" switch anywhere in the config surface — the config struct has no field for it, by design.
2. **New copper is never excludable.** Any violation with ≥ 1 `ItemKey::Pos` item whose key does not literally occur in `B` stays in `R`; additionally, for copper-class kinds (`clearance`, `shorting_items`, `track_width`, `track_angle`, `annular_width`, `drill_out_of_range`, `via_dangling`, `track_dangling`) a routed-leg violation is excludable **only if every item is `ItemKey::Uuid`** (i.e. every participant existed in the original file). Rationale: dave's copper carries no file uuids (append-only emission, `emitk.rs:88-135`), so any violation touching dave's copper mechanically fails this test — the exclusion machinery cannot be gamed into absolving new copper.
3. **Version parity.** `kicad_version` strings of the two legs must be equal, else `Unavailable{reason:"kicad version skew"}` — two different DRC engines make the difference meaningless.
4. **Total visibility.** Every excluded instance is listed in `baseline_excluded` and counted in the scorecard. An exclusion that cannot be printed does not exist.
5. **Stale-fill asymmetry, stated:** leg A runs on the author's stale fills while leg B runs refilled; a pour-geometry-dependent baseline violation may therefore fail to cancel. That failure mode is *conservative* (it inflates `R`, never deflates it) — acceptable for an honest gate; noted in the report when `R` contains only pour-layer items whose keys are Pos-typed and near (≤ 1 mm) a baseline instance of the same kind (advisory note, no auto-exclusion).

### 2.5 dave-bench + regression wiring

- `dave-bench --fabgate`: per board, run the §2.3 legs against `out/<board>.routed.kicad_pcb`; write `bench/scorecards/<board>.json` (§5) and fold `FabRowSummary {fab_ready: bool, errors_real: u64, warnings_real: u64, unconnected: u64, verdict: String}` into the Row; new BENCH.md column `fab`.
- **Regression gate** in `xtask ci` (the lint/gate binary of record, `Cargo.toml:24-27`): committed `bench/fabready-baseline.json` maps board → `{fab_ready, errors_real}`; CI fails if any board regresses `fab_ready: true→false` or increases `errors_real`. Improvements auto-update the committed baseline via `cargo run -p dave-xtask -- ci --bless` (explicit, reviewed).
- Fixture boards that KiCad cannot load (`x_ceiling_unknown`, §0.2.4) record `Unavailable{"board not KiCad-loadable: fixture token"}` and are exempt from the regression gate by verdict class, not by name — when gen-boards later emits loadable fixtures they join the gate automatically.

---

## 3. The honesty contract — what dave REFUSES to claim

### 3.1 Refusals (each is a named report line, never a silent cap)

1. **No FAB-READY without stage 6 having run and passed.** Absence of kicad-cli, load failure, timeout, version skew ⇒ `FAB-READY: NOT CLAIMED (<reason>)`. dave never simulates the external gate.
2. **No "board's own rules" claim without rules parity.** If `project == None` (no .kicad_pro) *or* W6-INGEST netclass extraction has not populated dave's routing rules from the board itself, `rules_parity = SidecarOnly` and the report states: `rules-parity: NOT ESTABLISHED — dave routed under sidecar rules; KiCad judged under project rules`. FAB-READY requires `rules_parity = Board`. The mini measurement (§0.2.3: 0.15 mm sidecar vs 0.20 mm KiCad default → 3 errors on a dave-GREEN board) is the permanent exhibit for why this refusal exists.
3. **Fab-ready with pours is IMPOSSIBLE today, and dave says so.** Current facts: pours are ignored-but-preserved (`extract.rs:570-577`); routed copper is placed with no knowledge of pour geometry; plane nets either score as opens or get routed as tracks (the CNH power-as-tracks result, [[BRIEF]]). Therefore, on any board whose connectivity depends on a pour, dave's honest ceiling before the dependency chain below lands is: `ROUTED (signals) + FAB-READY: NOT CLAIMED (pour-dependent nets: N — pour support not landed)`. In the interim `fill_source: "kicad"` mode (F3), the claim carries the mandatory note `pour copper filled and connectivity-checked by KiCad, not verified by dave-verify` — visible until [[CAP-POWER-FAB]] native fill makes pour copper first-class verified geometry.
4. **dave-verify never delegates legality.** Stage 6 revokes, it does not license (§1 note). A board KiCad passes but dave-verify fails is UNDECIDED, full stop.
5. **Disagreement is a result.** dave-green/KiCad-red (after rules parity) ⇒ UNDECIDED + both reports archived in stage6/ — the same "stop the line" posture as EMIT FIDELITY (`pipeline.rs:252-272`) and GPU divergence (`dave-bench.rs:428-432`).
6. **No categorical DRC exclusions, ever** (§2.4 rule 1-2). The baseline mechanism is the only exclusion mechanism, and it cannot touch new copper.

### 3.2 The dependency graph, explicit

```mermaid
graph TD
    FR[FAB-READY claim]
    FR --> F1[F1 ingest-clean<br/>W6-INGEST: version window +<br/>surgery automation]
    FR --> F2[F2 route-100<br/>exists: route-or-certify]
    FR --> F3[F3 pours filled natively]
    FR --> F4[F4 KiCad DRC clean,<br/>board's own rules]
    FR --> F5[F5 KiCad connectivity 0]
    FR --> F6[F6 class budgets]
    FR --> F7[F7 determinism<br/>exists + §2.3 normalization]
    F4 --> RP[rules parity:<br/>netclass/rules synthesis<br/>CAP-UNIVERSAL W6-INGEST]
    F4 --> BM[baseline methodology §2.4<br/>this design]
    F3 --> Z3[Z3 refill cross-check/interim filler:<br/>kicad-cli --refill-zones --save-board<br/>MEASURED AVAILABLE §0.2.1]
    F3 --> Z1[Z1 zone extraction + native fill:<br/>PourSpec/PourFill, i128 clipper<br/>CAP-POWER-FAB §1 + CAP-UNIVERSAL]
    F5 --> Z1
    F5 --> Z2[Z2 pour-aware net scoring:<br/>interim: stage 6 is the connectivity<br/>authority, dave reports UNDECIDED-connected;<br/>end-state: CAP-POWER-FAB pour connectivity<br/>in completion]
    F6 --> DM[delay/match enforcement<br/>CAP-DDR: match_group, length_nm_max,<br/>eps_eff delay model<br/>compile.rs:403-416 reserved fields]
    F2 --> SPD[W6-GPU speed<br/>orthogonal: speed never gates claims]
```

Reading: **Z3 is done** (it shipped with KiCad 10; measured today — this materially updates [[CAP-POWER-FAB]] §1.1's build-vs-borrow analysis: "borrow" does NOT require a human in the loop; headless refill exists. Their native-fill decision still stands for the end-state — points (b) completion-honesty and (c) i128 coverage are untouched by headless refill — but the interim ladder is real and the refill no-op cross-check is free). **Z1 + Z2 are owned by [[CAP-POWER-FAB]] (+[[CAP-UNIVERSAL]] extraction), RP by [[CAP-UNIVERSAL]], DM by [[CAP-DDR]].** Until each lands, the corresponding F-clause reports NOT CLAIMED with the dependency named. This graph is the anti-hand-waving device: nobody gets to say "fab-ready" while an edge is missing, and everybody can see exactly which edge.

### 3.3 Untouchables audit of this design

- **Exact i128 legality:** untouched. Stage 6 adds an external float instrument as a *revoker only*; dave-verify remains the sole licenser. No float ever decides a dave legality verdict.
- **Bit-determinism:** `fab_gate.json` is clock-free and content-normalized (§2.3); flag-off runs (`fabgate` absent from sidecar) execute zero new code on the route path — stage-4/5 bytes are unchanged, committed hashes stand (the `RealizeOpts::is_empty` passthrough discipline, `realize/src/pipeline.rs:84-95`).
- **Route-or-certify / honest refusal:** strengthened — this whole section is new named refusals; no existing refusal is weakened; CERTIFIED boards bypass stage 6 entirely (nothing to fab).
- **Homotopy/convex core/joint synthesis:** not touched by this workstream.

---

## 4. Aesthetics & reworkability — the comb emission post-pass

### 4.1 Problem, precisely

Emitted copper today: string-pulled any-angle chords (`negotiate.rs:480-499`) plus arc chord-fans (`realize/arcs.rs`), yielding polylines with arbitrary headings and micro-segments. Legal (exact-verified), unmaintainable: humans cannot eyeball bus intent, probe mid-net, or hand-rework a lane. Also observed on mini: chords grazing pads at exactly-legal distance (the three §0.2.3 hits were 0.156-0.160 mm against dave's 0.150 rule — legal under the sidecar, but with zero human margin).

### 4.2 Design: `comb` — a measured, revertible re-emission pass

Location: **`crates/realize/src/comb.rs`**, invoked at the end of `route_realized` (`realize/src/pipeline.rs:86+`) on the final per-net copper, before Routing assembly. Opt-in via sidecar + CLI, following the exact `--master` override pattern (`spec.rs:144-149`, `pipeline.rs:84-97` of run).

```rust
// crates/realize/src/comb.rs
pub struct CombOpts {
    pub mode: CombMode,          // Octilinear (default) | Orthogonal
    /// Lane bundling pitch, nm: parallel same-heading segments within
    /// 2·pitch snap to a shared offset grid (median-anchored, exact ints).
    pub lane_pitch_nm: i64,      // default: width_nm + clearance_nm + grid_pitch_nm
    /// Suppress emitted segments shorter than this (collinear-merge floor).
    pub min_seg_nm: i64,         // default 4 * grid_pitch_nm
    /// Refuse combing a net whose length would grow beyond this (note, keep original).
    pub max_detour_pct: f64,     // default 3.0 — reporting/refusal threshold only, never legality
}
pub enum CombMode { Octilinear, Orthogonal }
// BoardSpec gains: pub comb: Option<CombSidecar>  (absent = passthrough, committed bytes stable)
// RealizeOpts gains: pub comb: Option<CombOpts>; is_empty() &&= comb.is_none()
// CLI: dave route BOARD --comb oct|orth|off  (None = sidecar decides)
```

Algorithm (deterministic, per net in ascending net-id order — the standing ordering discipline):

1. **Heading restriction, not new geometry:** re-run the existing string-pull (`simplify_net`) with the chord-admissibility predicate restricted to the 8 octilinear headings (4 in Orthogonal mode). The raw lattice path underneath is already octilinear (`lattice.rs:14` — 4 axis + 4 diagonal moves), so a restricted simplify always has the raw path as a feasible fallback: **comb can never fail to produce a legal shape, only fail to improve one.** This is reuse of the proven simplifier + safety belt, not a new geometric engine.
2. **Collinear merge + micro-segment suppression** (`min_seg_nm`), exact integer endpoints through the one snap home (`dave_space::snap::snap_nm`).
3. **Lane bundling:** group same-(layer, heading) segments whose perpendicular separation ≤ 2·`lane_pitch_nm`; snap each group's offsets to `median + k·lane_pitch_nm` (1-D exact integer program, k chosen per trace by order preservation — no crossings introduced by construction, order along the perpendicular is preserved).
4. **Acceptance, the only license:** exact conflict scan + **full dave-verify measurement** of the combed candidate against the same `VerifyRules`. Predicate: violation multiset must not grow, opens unchanged, per-net length growth ≤ `max_detour_pct`. Any failure ⇒ revert that net to its uncombed copper + honest note (the `simplify` safety-belt posture, `negotiate.rs:488-495`, and the fiber fallback posture, `pipeline.rs:58-66` of realize). Combing is cosmetic; it may never spend legality.

Silkscreen/courtyard non-interference: stage 6 already surfaces `silk_over_copper` / `silk_edge_clearance` / `courtyards_overlap`. The comb scorecard block reports `silk_courtyard_introduced` = count of real_warnings of those kinds whose items include new copper; target 0; optional strict gate `--strict-aesthetics` folds them into F4's warning set. Not part of the v1 FAB-READY conjunction (warnings are non-gating v1, §2.4).

### 4.3 Verify gate & flag-off bit-identity

- **No new ViolationKind**: comb output is licensed by the existing full gate (the whole point — combed copper is ordinary copper).
- New **reported** (never gating) aesthetics metrics in the scorecard: `dir_histogram` (fraction of copper length on each of the 8 headings; Octilinear target ≥ 99.9%), `bend_count`, `avg_seg_len_mm`, `lane_bundle_count`.
- Flag-off bit-identity: `comb: None` keeps `RealizeOpts::is_empty()` true on baseline boards ⇒ `route_realized` remains the pure passthrough (`realize/src/pipeline.rs:93-95`); all committed hashes in BENCH.md are the regression proof, same as every prior wave. Flag-on determinism: comb is a pure function of (final copper, space, opts); covered by the standard `--determinism` byte-compare.

---

## 5. The per-board scorecard — schema `board_scorecard/1`

One JSON per board per run; written by `dave-bench --fabgate` to `bench/scorecards/<board>.json` and by `dave route` to `stage6/scorecard.json`. Typed in `crates/fabgate/src/scorecard.rs`, `deny_unknown_fields`, validate-on-write/read (the `artifacts.rs:57-70` registry pattern). This is the currency of the gauntlet and every future regression run.

```jsonc
{
  "schema": "board_scorecard/1",
  "board": "ecp5-mini",
  "board_sha": "…",            // original bytes (ceiling_core::ids::hash_bytes)
  "spec_sha": "…",             // sidecar bytes; "" once rules come from the board itself
  "seed": 42,
  "kicad_version": "10.0.3",   // "" when stage 6 Unavailable
  "states": {
    "pipeline": "ROUTED",       // the five report.rs:10-14 tokens, verbatim
    "fab_verdict": "Pass",      // Pass | Fail | Unavailable | NotRun
    "fab_ready": true            // F8: the one boolean the campaign optimizes
  },
  "ingest": {                    // F1
    "parse_ok": true,
    "surgery_ops": [],           // MUST be [] for F1; else names each op (the BRIEF recipe vocabulary)
    "degradations": 0,
    "rules_parity": "Board"      // Board | SidecarOnly (§3.1)
  },
  "route": {                     // F2 — all from the re-parsed emitted bytes
    "completion_pct": 100.0, "opens": 0,
    "dave_drc_by_kind": {},      // ViolationKind name → count
    "wirelength_mm": 0.0, "via_count": 0,
    "lb_mm": null, "gap_pct": null,
    "wall_ms": 0, "negotiation_iters": 0
  },
  "pours": {                     // F3
    "zones": 4, "refilled": true,
    "filled_sha": "…", "filled_sha_stable": true   // null when determinism leg didn't run
  },
  "kicad": {                     // F4/F5
    "errors_real": 0, "warnings_real": 1,
    "baseline_excluded": 6, "unconnected": 0,
    "real_by_type": {}           // e.g. {"clearance": 3}
  },
  "budgets": {                   // F6 — null until the owning design lands (never fake zeros)
    "impedance_nets_in_window": 12, "pairs_skew_ok": 2,
    "match_groups_ok": null, "delay_nets_ok": null
  },
  "determinism": {               // F7
    "emitted_sha": "…", "repeat_identical": true, "gpu_identical": null
  },
  "aesthetics": {                // §4 — reported, non-gating
    "comb": "octilinear",        // "off" | "octilinear" | "orthogonal"
    "dir_histogram": [0.42, 0.11, 0.35, 0.12, 0.0, 0.0, 0.0, 0.0],
    "bend_count": 812, "avg_seg_len_mm": 1.9,
    "lane_bundle_count": 14, "silk_courtyard_introduced": 0
  },
  "refusals": [],                // every NOT CLAIMED line, verbatim
  "assumptions": []              // the standing PROVISIONAL inventory (pipeline.rs:133-139)
}
```

Rules: `null` means *not measured / dependency not landed* and is never a passing value; `fab_ready` requires every F-clause's backing field to be present and passing. The xtask regression gate (§2.5) diffs scorecards field-wise; any `fab_ready` true→false or `errors_real` increase fails CI.

---

## 6. Test plan

Unit (crates/fabgate, no kicad-cli needed — fixture JSONs captured today are committed as test data):

- `t_normalize_strips_clock`: date/source removed; two captures of the same board normalize byte-identically.
- `t_itemkey_uuid_vs_pos`: uuid present in original bytes ⇒ Uuid; load-generated uuid ⇒ Pos at 0.1 µm quantization.
- `t_baseline_multiset_diff`: duplicate-kind instances cancel one-for-one.
- `t_new_copper_never_excluded`: planted routed-leg clearance violation whose Pos key collides with a baseline key but whose kind is copper-class and item is Pos-typed ⇒ stays in `real_errors` (§2.4 rule 2 pin).
- `t_version_skew_unavailable`, `t_missing_cli_unavailable`, `t_verdict_mapping` (ROUTED×{Pass,Fail,Unavailable} table of §2.3).

Integration (feature-gated `fabgate-e2e`, skip-with-notice when kicad-cli absent — the GPU-feature precedent `dave-bench.rs:834-861`):

- `t_fabgate_mini_rules_gap`: mini minus fixture token, no project file ⇒ 3 clearance errors, `rules_parity: SidecarOnly`, verdict Fail, state UNDECIDED — pins the §0.2.3 exhibit forever.
- `t_fabgate_baseline_noise`: fixture board with a pre-existing silk violation ⇒ excluded, listed, non-gating.
- `t_fabgate_pass`: small board + project whose netclass equals the sidecar ⇒ Pass, FAB-READY line rendered.
- `t_fabgate_pours`: board with a GND pour ⇒ refilled, `--save-board` artifact contains fill polygons, unconnected 0 with tracks that only connect via the pour (Z2 authority pin).
- `t_fabgate_unloadable_fixture`: raw mini (with `x_ceiling_unknown`) ⇒ Unavailable{not KiCad-loadable}, ROUTED preserved, no claim.
- `t_fabgate_determinism`: full `dave route --fabgate on` twice ⇒ `fab_gate.json` + scorecard byte-identical.

Comb (crates/realize):

- `t_comb_flag_off_bit_identity`: every committed board, `comb` absent ⇒ routing hash equals committed BENCH.md hash.
- `t_comb_green_stays_green`: each realize-exercising board combed ⇒ verify multiset not grown, opens unchanged.
- `t_comb_octilinear_histogram`: ≥ 99.9% of emitted length on the 8 headings.
- `t_comb_revert_note`: adversarial fixture where lane snap would collide ⇒ per-net revert + note present, output legal.
- `t_comb_order_preserved`: bundle snap never reorders traces along the perpendicular (no introduced crossings).

Gauntlet wiring ([[W6-BENCH]]): each of the 10 boards gets a scorecard; the [[BRIEF]] success bar per board is exactly F1∧F2∧F4∧F5 with F3/F5 activating as Z1/Z2 land.

---

## 7. Effort estimate (agent-days)

| item | days |
|---|---|
| `crates/fabgate` core: resolve/invoke/parse/normalize/diff/verdict | 2.0 |
| stage-6 pipeline wiring, artifacts registry, report lines, state mapping | 1.0 |
| `dave-bench --fabgate`, scorecard writer, BENCH.md column, xtask regression gate + `--bless` | 1.5 |
| comb pass (restricted simplify + merge + lane snap + acceptance/revert) | 3.0 |
| tests + committed DRC fixtures + kicad-cli-optional CI story | 1.5 |
| honesty-ledger integration, docs, refusal-line renderer | 0.5 |
| **Total (this workstream)** | **9.5** |

Excluded (owned elsewhere, claim-blocking per §3.2): rules synthesis + zone extraction ([[CAP-UNIVERSAL]], ~30d), native pour fill Z1/Z2 ([[CAP-POWER-FAB]], ~27d core), delay/match enforcement ([[CAP-DDR]], ~18d), sidecar-free real-board specs ([[CAP-UNIVERSAL]] — note `load_spec` currently refuses boards without a sidecar, `runner.rs:140-145`, which blocks the gauntlet until rules auto-extraction lands). Sequencing: this workstream's fabgate + scorecard should land FIRST — it is the measuring instrument every other workstream's exit gate wants to cite.

---

*W6-FABREADY · Fable 5 agent · 2026-07-17 · experiments reproducible from §0.2 (scratchpad commands; DRC fixture JSON to be committed with the build fleet).*
