# WAVE6 — THE BUILD PLAN

Synthesis of the Wave-6 theory fleet. Author: WAVE6 synthesizer agent, session `3f721243`, 2026-07-18.
This document is what the build fleets execute. Sources synthesized (all read in full):
[[Wave6/BRIEF]] · [[Wave6/AUDIT-BASELINE]] · [[Wave6/GPU-DESIGN]] · [[Wave6/GPU-ADVERSARY]]
(amendments APPLIED — §3) · [[Wave6/DECISION-GPU-FIRST]] (CONTROLLING for milestone order) ·
[[Wave6/CAP-UNIVERSAL]] · [[Wave6/CAP-POWER-FAB]] · [[Wave6/CAP-DDR]] · [[Wave6/CAP-SI]] ·
[[Wave6/CAP-TOPO-PLACE]] · [[Wave6/CAP-FABREADY]] · [[Wave6/INGEST-TOOL]] · all nine
[[Wave6/BENCH-ecp5-mini|BENCH]] docs. Copy of record: `dave/WAVE6.md` (this file, mirrored).

**The four untouchables are laws for every milestone below** (BRIEF §"four untouchables"):
route-or-certify; homotopy sketches + T3.1 finiteness; the convex-geometry core; joint trace
synthesis dominance. Plus the standing laws: exact i128 legality (floats never decide),
bit-determinism (same seed byte-identical; GPU==CPU), honest refusal (UNDECIDED with reason,
never fake success). No milestone may weaken any of these; every milestone's exit gates include
the flag-off bit-identity wall (§2.0).

---

## 1. Executive summary

Dave's mission: route ANY real KiCad board perfectly in one go, fast, on the GPU, fab-ready out
of the box, including DDR delay matching. The theory fleet produced seven designs + one working
tool (`dave/tools/ingest.py`) + a 10-board honest baseline. The verdict of the baseline is
unambiguous and drives the build order:

1. **Current dave cannot start (or cannot finish) 7 of the 10 gauntlet boards.** The binding
   constraints are (a) the `MAX_NODES = 8_000_000` lattice cap (`dave/crates/space/src/rgrid.rs:290,331-337`)
   which forces coarse grids or outright refusal at 8–12-layer scale, and (b) sequential
   negotiation A* wall time (~99 % of route wall) — one iteration on jetson-orin exceeds 600 s.
   Hence [[Wave6/DECISION-GPU-FIRST]]: **GPU builds first**, overriding the default
   ingest→pours→GPU ordering.
2. **Ingest is essentially solved for the gauntlet** by `tools/ingest.py` (12 transforms + T0/T0b
   dialect fixes + grid-cap clamp, all general-case, proven on 10 boards). The native Rust path
   ([[Wave6/CAP-UNIVERSAL]]) replaces it with correct-rather-than-conservative modeling.
3. **One honest-refusal law violation is live in shipping code** and is the first fix of the wave:
   `build_grid` refusals land in `RouteStats::notes` (`dave/crates/router/src/lib.rs:266-269`) but
   `run_route` never surfaces them (`dave/crates/run/src/pipeline.rs:229-243`) and the report
   fabricates "budget spent: negotiation iteration budget" even at 0/200 iterations
   (code-verified again this session). Reproduced independently on rdimm-ddr4, lpddr4, virgo,
   sodimm-ddr5, jetson-orin (pre-clamp), cnh (stale tool), omega.
4. **The acceptance instrument exists on this machine**: kicad-cli 10.0.3 with
   `--refill-zones --save-board` (measured, [[Wave6/CAP-FABREADY]] §0.2). The stage-6 fab gate
   lands first (parallel with GPU-M1) because every later milestone's exit gate cites it.

### 1.1 The honest gauntlet baseline (2026-07-17, current dave + ingest.py, seed 42, --master on --max-iters 200, timeout 1500 s)

| # | board | L | nets | verdict | wall s | compl % | opens | dave DRC | gap % | KiCad real viol. | KiCad unconn. | binding constraint |
|---|---|--:|--:|---|--:|--:|--:|--:|--:|---|---|---|
| 1 | omega | 2 | 407 | **UNRECORDED** | — | — | — | — | — | — | — | BENCH doc + result JSON missing (honesty ledger H-1); T0 + grid-cap 100→115 µm fired, "routes for real" per [[Wave6/INGEST-TOOL]] |
| 2 | ecp5-mini | 4 | 149 | UNDECIDED | 948 | 92.6 | 5 | 31 | 7.3 | 114 = 39 routing + 75 ingest | 211 = 189 power + 22 signal | BGA fanout endgame; beats wave-5 surgery (91.9 %) |
| 3 | orangecrab | 6 | 169 | TIMEOUT | 1500 | 1.9 @ 1 iter | 64 | — | — | n/a (no routed file) | n/a | wall clock: 3.5-mil rules, BGA-381 |
| 4 | jetson-orin | 8 | 799 | TIMEOUT | 1500 | unmeasured | — | — | — | n/a | n/a | scale wall: 1 iter > 600 s at 7.53 M nodes |
| 5 | virgo | 10 | 1517 | UNDECIDED | 14 | 0.0 | 727 | 0 | 100 | 317 (all ingest artifacts) | 499 (= original) | grid refused (pre-clamp spec), refusal swallowed |
| 6 | rdimm-ddr4 | 12 | 919 | INCOMPLETE | — | unmeasured | — | — | — | owed (orig 1593/0) | owed | route in flight at agent cutoff; 145 µm clamp is coarse |
| 7 | sodimm-ddr5 | 12 | 762 | UNDECIDED | 3 | 0.0 | 497 | 0 | 100 | 239 (all ingest artifacts) | 499 | grid refused (pre-clamp), refusal swallowed; bbox outline |
| 8 | lpddr4 | 8 | 670 | TIMEOUT | 1500* | unmeasured | — | — | — | n/a (orig 1601/0) | n/a | *contention-noisy (4 peer dave.exe); scale wall |
| 9 | zynq-dft | 8 | 302 | INCOMPLETE | — | unmeasured | — | — | — | owed (orig 847/0) | owed | route alive at cutoff (no 0-iter collapse) |
| 10 | cnh | 4 | 764 | **ROUTED** | 237 | 100.0 | 0 | 0 | 21.0 | 26 (all routing, root-caused) | **0** | first full auto-ingest → ROUTED; not yet fab-clean |

Score: located 10/10 · parsed 10/10 · ROUTED 1/10 · fab-clean 0/10. The wave-6 exit bar per
board (BRIEF): parse without surgery → route → KiCad DRC under the board's OWN rules: 0
unconnected, 0 real violations. cnh's 26 and ecp5's 39 routing-real violations are each
root-caused to specific missing rule classes / extraction gaps and are assigned to milestones
below (M5/M6).

### 1.2 Budget summary

| track | milestones | agent-days |
|---|---|--:|
| M0 instrument + honesty hotfix + baseline completion (parallel) | M0a–M0d | 10.5 |
| GPU (adversary-amended) | M1–M4 | 45 |
| Universal ingest (native) | M5 | 32 |
| Pours + clearance matrix + fab minutiae | M6 | 28 |
| DDR/delay + chain topology | M7 | 24 |
| SI closure | M8 | 15 |
| Topo/place remainder | M9 | 31 |
| Fab-ready closure (comb + full-gauntlet gate) | M10 | 5 |
| **Total (critical path + parallel tracks)** | | **190.5** |
| Deferred/optional: power physics-deep (IR-drop, thermal-count-from-physics) | M11 | +10 |

Wall-clock with 3–4 concurrent builders under the watchdog (§5): ~8–10 weeks.

---

## 2. Milestone sequence

Ordering authority: [[Wave6/DECISION-GPU-FIRST]] — GPU milestones are build priority #1; the
capability milestones follow in the mandate order (ingest/rules → pours → DDR → SI/fab → topo/place
→ fab-ready gate). M0 runs in parallel with M1 and touches no GPU-track file.

Dependency graph (strict; an edge means "may not start exit-gating before"):

```mermaid
graph LR
    M0a[M0a notes fix] --> M4
    M0b[M0b fabgate stage 6] --> M4
    M0d[M0d M-B0 baselines] --> M4[M4 GPU gauntlet gates]
    M1[M1 GPU kernels] --> M2[M2 GPU integration] --> M3[M3 determinism gates] --> M4
    M4 --> M7[M7 DDR/delay]
    M5[M5 universal ingest] --> M6[M6 pours + matrix + fab rules]
    M5 --> M7
    M6 --> M8[M8 SI closure]
    M6 --> M10[M10 fab-ready closure]
    M7 --> M10
    M8 --> M10
    M9[M9 topo/place] --> M10
```

### 2.0 The standing regression wall (every milestone, every merge)

- **G-BIT (flag-off bit-identity):** all committed bench-board scoreboard hashes unchanged
  (`dave-bench` byte-compare, `crates/bench/src/bin/dave-bench.rs:452-476`) AND
  `t_baseline_bit_identity` (SHA-256 of every emitted `.routed.kicad_pcb` + `report.md`,
  [[Wave6/CAP-UNIVERSAL]] §8.2). Every new field/flag defaults empty/None/off; empty ⇒
  byte-identical is a per-feature proof obligation, not a hope.
- **G-GAUNTLET (flag-on, per milestone):** the milestone's named boards must improve on their
  §1.1 baseline rows; NO board may regress its row (completion down, opens up, wall up > 10 %,
  KiCad-real up). Boards not named must be re-run and must hold.
- **G-HONEST:** every refusal in every new path carries its real reason; every PROVISIONAL is
  labeled in the report; scorecard `refusals[]`/`assumptions[]` populated ([[Wave6/CAP-FABREADY]] §5).

---

### M0 — Instrument, honesty hotfix, baseline completion — **10.5 agent-days** (parallel with M1)

Four independent sub-items, no GPU-track files touched.

**M0a — surface `RouteStats::notes` (the honest-refusal defect) — 0.5 ad**
- Scope: `dave/crates/run/src/pipeline.rs` (stage-3 note + `ReportInput::notes`),
  `dave/crates/run/src/report.rs:160` (Notes block); read side `dave/crates/router/src/lib.rs:266-269`.
- Change: plumb `rr.stats.notes` into stage_result.json + report.md; the UNDECIDED "budget spent"
  line must derive from the actual cause — when `negotiation_iters == 0` and a `grid refused:` note
  exists, the report says the refusal verbatim (reason + retry hint from rgrid.rs:331-337), never
  "negotiation iteration budget".
- Verify gate: new test `t_grid_refusal_reason_surfaced` — a spec whose pitch overflows MAX_NODES
  produces a report containing `grid would have N nodes (cap 8000000)` and NOT the fabricated
  budget line. Predicate: string containment on the rendered report (exact text from rgrid.rs).
- Regression: G-BIT (green boards' reports carry no notes — byte-identical); virgo/sodimm pre-clamp
  specs re-run as fixtures must now report honestly.
- Verify-gated. Nothing PROVISIONAL.

**M0b — fabgate stage 6 + scorecard (the measuring instrument) — 6.5 ad**
- Scope: new crate `dave/crates/fabgate` (invoke/parse/normalize/diff/verdict per
  [[Wave6/CAP-FABREADY]] §2.2 spec surface verbatim: `FabGateConfig`, `FabGateReport` schema
  `fab_gate/1`, `ItemKey::{Uuid,Pos}`, `FabVerdict`); wiring `crates/run/src/pipeline.rs` (stage6
  after ROUTED), `crates/run/src/artifacts.rs:85` (`0..=6`), `dave-bench --fabgate` leg +
  `bench/scorecards/<board>.json` schema `board_scorecard/1`; xtask regression gate + `--bless`.
- Verify gates (exact, from CAP-FABREADY §2.4): baseline-noise exclusion is instance-matched
  multiset diff by key `K(v)=(kind,severity,sorted ItemKeys)`; **new copper never excludable**
  (copper-class violation excludable only if every item is `ItemKey::Uuid` present verbatim in the
  original bytes); version parity else `Unavailable`; ROUTED+Fail ⇒ pipeline state **UNDECIDED**.
- Regression: G-BIT (fabgate off by default in v1 sidecars — zero new code on the route path);
  integration tests `t_fabgate_mini_rules_gap` (pins the 0.15-vs-0.20 mm rules-parity exhibit),
  `t_new_copper_never_excluded`, `t_fabgate_determinism` (fab_gate.json byte-identical re-runs).
- Verify-gated: verdicts. PROVISIONAL: `pours.filled_sha_stable` measures (not assumes) KiCad fill
  bit-stability; `fill_source:"kicad"` interim mode carries its mandatory not-dave-verified note.

**M0c — router-side vacuity check — 0.5 ad**
- Scope: `dave/crates/router/src/lib.rs` (route() entry) or `crates/run/src/pipeline.rs` stage 0.
- Change: a board declaring ≥ 1 real net that yields zero routable airwires (0 multi-pad nets with
  terminals) exits UNDECIDED with reason `vacuous problem: N declared nets, 0 routable airwires`,
  never ROUTED-100%-of-nothing (the orangecrab/omega/zynq false-100 % trap, [[Wave6/BENCH-orangecrab]] §5).
- Verify gate: `t_vacuous_board_refused` — synthetic netted board with zero extracted pads ⇒ exit 3
  + that reason. Regression: G-BIT (all committed boards have airwires; branch dormant).

**M0d — M-B0: complete + repair the gauntlet baseline — 3 ad**
- Scope: W6-BENCH work, no product code. (1) **omega**: run the full protocol, write
  `BENCH-omega.md`, add the result row (H-1). (2) **rdimm-ddr4, zynq-dft**: re-run route to
  completion (cap ≥ 3600 s, quiet machine), finish routed-DRC cross-checks vs recorded baselines
  (1593/0, 847/0). (3) **virgo, sodimm-ddr5**: re-ingest with the current (clamped) tool,
  re-baseline — expected to move from degenerate 0 % to honest TIMEOUT/UNDECIDED-with-copper.
  (4) **lpddr4**: clean re-run (no peer processes). (5) All baselines recorded with **full-pipeline
  denominators** (parse→route→verify→emit wall), per [[Wave6/GPU-ADVERSARY]] §4.1 — these are the
  denominators M4's speed gates grade against.
- Verify gate: every row has either measured numbers or an explicit UNMEASURED with cause; no
  fabrication (the never-inflate rule).

---

### M1 — GPU kernels + bit-compare harness (adversary-amended) — **12 agent-days**

Per [[Wave6/GPU-DESIGN]] §3–§6/§10-M1 as amended by [[Wave6/GPU-ADVERSARY]] §7 (all M1-tagged
amendments are in scope; the full amendment ledger is §3 of this document).

- Scope (files): `crates/gpu/src/wave.rs` (trait `WaveBackend`, `WaveStatics`, `NetRequest`,
  `WindowRect`, `GroupSpec` **+ `entry_pen`/`exit_pen` CPU-computed fields** [ADV-03],
  `WaveRefusal`); `crates/gpu/src/wave_cpu.rs` (`CpuWave` — the forever bit-reference);
  `crates/gpu/src/wave_gpu.rs` + `crates/gpu/src/wave_wgsl/{costs,sweep,extract,scan}.wgsl`;
  `crates/gpu/src/wide.rs` (u128 limb library). No router changes in M1.
- Kernel semantics (pinned): min-plus Jacobi relaxation, adds/mins only in hot kernels (products in
  the two-dispatch precompute — the proven FMA defense, gpu.rs:12-16); **no INF in kernels — reached
  bitmask** [ADV-01]; extraction = strict-decrease-preferred predecessor walk + step budget +
  per-net `WaveRefusal` on absorption [ADV-02]; **u16 wrapping-sum counts pinned in the contract**
  [ADV-04]; **sharded dist arena** `arena_shards × shard_nodes`, packing = sorted victims first-fit
  per shard in shard order, `via_base` split per class-direction [ADV-14]; **K-round dispatch blocks**
  between convergence readbacks (K ≈ 8–16, licensed free by the fixpoint theorem) [ADV-16/§4.3];
  day-1 naga probes (f64 `min`, workgroup f64) with register-tiling fallback pre-registered [ADV-09].
- Exact scan: division-free u128 predicates mirroring `ctx::conflicts` (ctx.rs:295-438) on
  **merged** segments, then **CPU expansion of violating merged pairs into unit-step records**
  [ADV-05] — restores list equality with `ctx::conflicts`, bump placement, and T8 dual mass.
  Plus the deterministic multicore CPU scan twin (fixed chunking + ordered merge).
- **The big-grid answer (mandatory in M1 per [[Wave6/DECISION-GPU-FIRST]]):** wave-path
  `MAX_NODES` raise to a `WaveConfig`-gated 64 M with sharded-arena tiling spec'd and memory-proven
  at Virgo scale (36 M nodes) on 24 GB with the ADV-15 default `arena_nodes = 6e8` (≈ 15 GB total,
  WDDM-safe); flag-off cap stays 8 M (rgrid.rs:290 untouched for `wave: None`).
- Verify gates (exit): `t_sweep_gpu_matches_cpu` (dist fields + paths byte-equal; adversarial duals
  incl. counts ≥ 32768 vectors), `t_sweep_schedule_invariance`, `t_sweep_fixpoint_is_argmin`,
  `t_extract_absorption_refuses`, `t_wide_u128_vs_rust` (10⁷ fuzz + `4d² = req²` boundary-equality),
  `t_scan_matches_ctx_conflicts` (list equality on every committed board), `t_via_class_rule_matches_rgrid`.
  0 bit mismatches; sweep ≥ 400 GB/s effective; scan ≤ 20 ms on synthetic Virgo SoA;
  rounds-to-converge measured with the production sweep pattern; zero absorption-refusals on
  committed grids.
- Regression: G-BIT trivially (no router wiring yet).
- Verify-gated: everything above. PROVISIONAL: performance model numbers (600 GB/s planning figure)
  until measured.

### M2 — GPU integration behind the flag — **14 agent-days**

- Scope: `crates/router/src/lib.rs` (`RouteConfig::wave: Option<WaveConfig>`, default None),
  `crates/router/src/wave.rs` (`negotiate_wave` — steps 2–4 lifted verbatim from negotiate.rs;
  sub-wave conflict-graph colouring; GK batch **only when `xtalk.is_none()`** [ADV-16]; cleanup
  batch + one-vs-all trial scan fix; collinear merge), 3-line dispatch at negotiate.rs:117;
  `crates/run/src/main.rs` `--gpu-wave on|off`; bench `--wave` leg; rayon rgrid build via
  deterministic obstacle tile index, **gated on `wave.is_some()`** [ADV-08].
- Mandatory amendments in scope: **window-miss escalation ladder** (margin ×4 → full-board slot →
  CPU `geodesic`; only the full-graph search may return the `None` that means static; escalations
  counted in `NegotiationStats`) [ADV-13 — honest-refusal law]; **all accept-deciding scans pinned
  to CPU `ctx::conflicts`** (cleanup trials included; backend scan = steering only) [ADV-10];
  **diversified victims route in singleton sub-waves** [ADV-06]; **incremental per-net realize
  cache** (kills the 24–60 s/board hidden term) [ADV §4.2.1]; `arena_nodes = 6e8` default, never
  VRAM-adaptive [ADV-15/R11].
- Verify gates: **G1** flag-off byte-identity (all committed scoreboard hashes — the existing bench
  gate); **G5** flag-on quality: every previously-GREEN board GREEN, gap ≤ +2 pts, iterations ≤ 1.5×
  sequential per board; **G5b** zero window-miss static-failure reports across the bench (every
  escalation resolves or reaches the CPU full-graph search). Wave-mode hashes committed as new
  flag-on baselines (the enable_master precedent).
- Regression: G-BIT is G1. Boards: all 21 bench boards flag-off identical; flag-on all GREEN stay GREEN.
- Verify-gated: G1/G5/G5b. PROVISIONAL: batch_max/window_margin defaults (tuned in M4).

### M3 — Determinism proof gates — **6 agent-days**

- Scope: `crates/bench` tests + CI. **G2** `t_wave_pipeline_cpu_gpu_byte_identical` (full route()+emit,
  CpuWave vs forced GpuWave, all 21 boards, byte-equal artifacts); **G3** shadow-audit
  (`DAVE_WAVE_SHADOW=1`, every iteration's GPU scan diffed vs `ctx::conflicts`, full bench × 3 seeds,
  zero diffs) **including capped-iteration UNDECIDED-exit runs** [ADV-11]; 100× same-seed soak on
  Virgo-shaped synthetics; driver version pinned in artifacts; **G2 green on two driver versions**
  before M4 sign-off [ADV-16]; `t_wave_refusal_falls_back_bit_identical` (forced VramBudget ⇒
  CpuWave ⇒ same bytes).
- Regression: G-BIT + all M2 gates re-run. All green twice on consecutive days (driver canary).
- Verify-gated: all. Nothing PROVISIONAL.

### M4 — GPU gauntlet speed/scale gates — **11 agent-days**

- Scope: window tuner (measured margin sweep); **bucket-indexed `chord_clear_of_nets`** for simplify
  (reuses the 1 mm scan buckets; verdict-identical — predicates decide, index prunes) [ADV §4.2.2];
  **deterministic multicore verify twin** (fixed chunking + ordered merge; coordination with
  W6-BENCH/fabgate) [ADV §4.2.3]; master-mode pricing through `route_batch` **only with full-board
  windows, else CPU; lift.rs stays CPU unconditionally** [ADV-12]; per-board wall budgets wired as
  bench regression gates.
- Speed/scale gates, graded against M0d full-pipeline baselines (parse→route→verify→emit denominators):
  - **Leave-zero gate (Dave's own bar, [[Wave6/DECISION-GPU-FIRST]]):** virgo, rdimm-ddr4,
    sodimm-ddr5 must LEAVE 0.0 % — any real completion beats a refusal. jetson-orin, lpddr4,
    orangecrab, zynq-dft must complete a run to an honest verdict inside 1500 s.
  - **ecp5-mini materially better:** completion ≥ 92.6 % at wall ≤ 300 s, or completion ≥ 95 %.
  - **cnh:** stays ROUTED 100 % / 0 KiCad-unconnected, wall ≤ 60 s (≥ 4× vs 237 s; it is a ≥ 5 M-node board).
  - **Node-count gates** where a measured CPU baseline exists: ≥ 5 M nodes ≥ 10×; ≥ 20 M nodes
    ≥ 20× (target band 10–50×); small bench boards ≥ 3× and no board slower than sequential
    (else the size threshold routes it to the CPU path — wall-time policy, bits pinned by G2).
- Honest speedup language (adversary-restated, §3): bench-scale ≈ 4–6× end-to-end / 10–15× on
  route(); Virgo ≥ 20× guaranteed-by-gate, 40–120× expected WITH the realize/simplify/verify
  amendments. The "100–400×" figure is RETRACTED.
- Regression: G-BIT; every board's §1.1 row must improve or hold; wave-mode hash re-baseline
  documented per board.
- Verify-gated: the gates. PROVISIONAL: the 40–120× expectation (a model until measured).

---

### M5 — Universal ingest, native path (W6-INGEST / [[Wave6/CAP-UNIVERSAL]]) — **32 agent-days**

Runs in parallel with M2–M4 (different crates: `io-kicad`, `bench`, `verify`, `run`; the single
shared file `run/src/pipeline.rs` is sequenced after M0a).

Build order inside the milestone (CAP-UNIVERSAL §9 critical path + gauntlet-filed asks):

| # | item | crates/files | ad |
|---|---|---|--:|
| 5.1 | **EMIT FIDELITY fix** — mode-aware CopperSet + strip-by-default emit (`from_routing_plus_existing`; tripwire kept, inputs made comparable) | `run/src/pipeline.rs:244-272`, `bench/src/spec.rs`, `io-kicad/src/emitk.rs` | 1.5 |
| 5.2 | Existing-copper modes: `StripAndReroute` (default) / `RespectAsObstacles` / `IncrementalComplete` + `analyze_connectivity` union-find + `RouteConfig::route_only` | `dave_space`, `run`, `io-kicad` | 4 |
| 5.3 | Parser coverage: epoch table 20171130–20251231 (V9Plus warn-and-accept), old `(angle)` arcs exact mid-conversion, gr_circle → arc pair, bezier flatten (interior-side), fp_line/fp_arc/fp_poly on Edge.Cuts hoist (kills the virgo/sodimm bbox fallback) | `io-kicad/src/extract.rs`, `outline.rs` | 4 |
| 5.4 | Custom pads → convex-hull obstacle + inscribed terminal (supersedes rect); NPTH/no-copper pads → native keepout disks (supersedes `*.Cu` — kills ecp5's 75 ingest artifacts); rratio quantize-down; **no-net footprint copper (`fp_poly` logos) → obstacles** (kills ecp5's 4 shorting_items) [BENCH-ecp5 ask #1]; **footprint-internal keepout zone extraction** (kills cnh's 13 items_not_allowed) [BENCH-cnh ask] | `io-kicad/src/extract.rs`, `pads.rs`, `kicad.rs` | 6.5 |
| 5.5 | Zone/pour typed extraction (`RawPour`/`Pour` + span, no fill) — the M6 P3 interface | `io-kicad` | 2 |
| 5.6 | Unknown-token soundness classifier (`classify_unknown`, INERT_ALLOWLIST, class-C refusal) + the 20-row refusal taxonomy with exact diagnostics | `io-kicad/src/extract.rs` | 2.5 |
| 5.7 | **Rules synthesis** `synthesize_spec`: netclass/(setup)/`.kicad_pro`/`.kicad_dru` → BoardSpec; per-net/per-pair clearance maps in `VerifyRules` (predicate: `required = max(per_net a, per_net b, per_pair, dru)`, same exact i128 compare); DRU condition mini-compiler (unsupported ⇒ refuse); **board-setup hole constraints extracted** (`hole_clearance`, hole-to-hole → spec fields consumed by M6) [BENCH-cnh ask] | `bench/src/ingest_rules.rs`, `dave-verify` | 6.5 |
| 5.8 | Diff-pair detection (_P/_N etc., ambiguity ⇒ routed-as-singles warning) | `bench` | 1.5 |
| 5.9 | Stackup templates by layer count + impedance-advisory provenance | `io-kicad/src/defaults.rs` | 1 |
| 5.10 | Gauntlet e2e + `t_baseline_bit_identity` harness + `t_synth_matches_sidecar` + `t_synth_matches_ingest_py` | `bench`, CI | 2.5 |

- Verify gates: per CAP-UNIVERSAL §8.3 test table verbatim (t_epoch_noop, t_old_arc_quarter,
  t_custom_pad_hull, t_npth_keepout, t_zone_extract, t_fp_outline, t_classify_*, t_dru_condition,
  t_incremental_*, t_emit_fidelity_existing, …). All float use is float-proposes / exact-i128-disposes
  (D-047/D-048); rules values are integer nm; no new float enters a legality decision.
- Regression gate: G-BIT (all baselines dormant-branch proof per §8.2); boards that must improve:
  **virgo + sodimm-ddr5 regain their true outlines** (no invalid_outline artifacts, no bbox);
  **ecp5-mini ingest artifacts 75 → 0** (NPTH/mask-pad modeling), **cnh items_not_allowed 13 → 0**
  (fp-internal keepouts); every board's spec becomes board's-own-rules with provenance
  (`rules_parity: Board` reachable). ingest.py stays as scaffolding until `t_synth_matches_ingest_py`
  parity, then gauntlet runs switch to the native path.
- Verify-gated: everything. PROVISIONAL: V9Plus best-effort grammar (provenance-noted);
  synthesized-stackup impedance (advisory, provenance-noted); custom-pad hull conservatism
  (soft-refusal R15 names the pad when it blocks a route).

### M6 — Pours, clearance matrix, fab-rule classes ([[Wave6/CAP-POWER-FAB]] P1–P4 + cnh hole rules) — **28 agent-days**

Order inside the milestone = CAP-POWER-FAB §7.4 phasing, P1 and P2 parallelizable with M5.

| phase | contents | ad |
|---|---|--:|
| P1 | Fab DRC predicates on emitted geometry: `AcidTrap` (i128 dot/cos² rational), `MaskDamThin` (dist2_ss vs min-web², report-first), `DrillAspectExceeded` (`thickness_nm > max_aspect × drill_nm`, span-aware via stackup), `AnnularRingThin` (`2·annulus − 2·drill_tol < 2·min_annular`), `TestPointAccess`; **NEW (BENCH-cnh closure): `HoleClearance` (copper vs NPTH/PTH hole wall: `dist2_ps(track, hole_center) < (w/2 + r_hole + hole_clr)²` exact i128) and `HoleToHole` (`dist2_pp(hole_a, hole_b) < (r_a + r_b + h2h_clr)²`, same-net included — ecp5's 21 hits)**; router-side via-catalog filters + hole-aware pricing | 6 |
| P2 | Voltage-class clearance MATRIX wired into verify + T2.1′ chain DAG (`clearance_of(a,b)` = matrix lookup with scalar fallback — flag-off identity by `unwrap_or`); `IsolationBarrier` + `IsolationCrossing` + straddle ⇒ Farkas certificate | 5 |
| P3 | **Native pour fill** (decided: build, not borrow): `PourSpec`/`PourFill`, deterministic integer scanline clipper (obstacle-side outward rounding), thermal-relief spokes, orphan-island removal, `(zone …(filled_polygon))` append-only emit; gates `PourClearance` (fill edge vs foreign copper, strict `dist2_ss_cmp`), `PourSelfConnect`, `ThermalReliefStarved`; **pour islands join the connectivity union-find** so plane nets count in completion; KiCad `--refill-zones` no-op cross-check via M0b fabgate | 9 |
| P4 | Decap loop rules (`DecapLoopTooLong`/`DecapViaFar`, enclosure-lower-bound BFS), thermal via arrays (`ThermalViaInsufficient`), copper-balance report | 8 |

- Dependencies: P3 consumes M5.5's typed `Pour` extraction; P1/P2 depend only on M5.7's rule fields
  (hole constraints, vclass) — start P1 as soon as 5.7's spec fields exist.
- Regression gate: G-BIT via `--strip-zones` compat leg (pours-off path byte-identical); boards that
  must improve: **cnh KiCad-real 26 → 0** (13 keepouts at M5.4 + 13 hole-rule hits here);
  **ecp5-mini** same-net hole-to-hole 21 → 0 and the 189 power unconnected → 0 after repour;
  **orangecrab/jetson/virgo plane nets** report connected post-fill. Fill All Zones no-op within
  one grid unit is the operational acceptance (P3).
- Verify-gated: all gates above. PROVISIONAL/deferred: `PlaneIRDrop`, `CopperBalanceSkew`,
  physics-derived thermal via counts (M11); `MaskDamThin` report-only until placement nudge exists.

### M7 — DDR/delay + chain topology ([[Wave6/CAP-DDR]] + [[Wave6/CAP-TOPO-PLACE]] §1, one shared build) — **24 agent-days**

Gated on M4 (the 12-layer DDR boards must actually route at scale) and M5.7/5.8 (netclass → groups).

- Scope: `dave/crates/physics/src/delay.rs` (`fs_per_nm`, `eps_eff_enc` microstrip-Hammerstad vs
  stripline, `via_barrel_len_nm`/`via_fs`, `net_delay_fs` Enc fold — same `sqrt_enclosure` currency
  as PairSkew); core schema `MatchGroup`/`GroupTarget`/`GroupTopology`/`FlyByChain` activating the
  reserved `match_group`/`length_nm_max` (model.rs:220-241, compile.rs:403-416);
  `realize/src/tuning.rs` (`tune_net_delay` — the pair serpentine loop generalized, acceptance in
  fs), `tune_groups` pass (match-to-longest, `T = max_i d_i.hi()`), `realize/src/topology.rs`
  fly-by builder + `RouteConfig::chain_order`; **the ONE stub/chain mechanism** per CAP-TOPO-PLACE
  §1.0 reconciliation (TopologySpec class door + FlyByChain group door; stricter budget governs);
  verifier: `DelayMismatch` (proven-lower-bound: `mismatch_lo > 0` on the Enc band), `StubTooLong`
  (`stub_len.lo > cap`), `OrderViolated` (visit sequence ⊄ order, exact integer), `TopologyBranch`
  (post-prune degree > 2); bench `GroupSidecar`/`FlyBySidecar`.
- Effort split: CAP-DDR 18 + CAP-TOPO-PLACE §1 6 (shared graph pass not double-built).
- Regression gate: G-BIT (empty `groups`/`topology` ⇒ passthrough — `RealizeOpts::is_empty`);
  boards that must improve: **rdimm-ddr4 (fly-by + mixed-layer byte lanes), sodimm-ddr5 (DDR5
  tolerances), lpddr4 (star groups)** — each must route with every armed group measured in
  tolerance by the independent verifier or report honest UNDECIDED naming the blocking geometry.
  A board that routes clean but cannot match a group is a truthful partial, never hidden.
- Verify-gated: the three violation kinds + CPU==GPU delay-fold equality test. PROVISIONAL:
  sub-ps DDR5 budgets may exceed Enc width ⇒ honest non-certification (documented, not faked);
  skew_budget defaults when netclass silent.

### M8 — SI closure ([[Wave6/CAP-SI]]) — **15 agent-days**

Sequencing per CAP-SI §9: §3 layer assignment (2 ad) + §2.1 crosstalk spacing (part of 4 ad) are
independent and can land during M5/M6; §1 return path + §4.2 Z-precondition go live only when M6 P3
pours exist (until then every check returns `ReturnUndecided` — honest, non-GREEN).

- Scope: `Pour` read-contract (`ceiling-core`), `ReturnRule`/`XtalkPairRule`/`layer_policy`/
  `length_bounds` on `VerifyRules`; gates `PlaneSplitCross` (capsule vs plane-void:
  `min_dist2_seg_poly ≤ hw²`), `StitchViaMissing` (`dist2_pp ≤ stitch_radius²` + `spans_bridge`),
  `RefPlaneMissing`, `ReturnUndecided` (refusal), `CrosstalkSpacing` (closer_than with pair s_min),
  `ParallelRunLength` (exact parallel-interval union; flag iff `Δt/hi > run_max` — proven lower
  bound), `CrosstalkUncertain` (refusal), `LayerNotAllowed` (membership), `LossBudgetExceeded`
  (`attn_mdb_per_mm` certified fit → monotone-int max-length; `len.lo > lmax`);
  `SpaceModel.allowed_layers` mask in search expansion (None ⇒ identical expansion order).
- Regression gate: G-BIT (all SI inputs empty ⇒ hashes unchanged incl. busxtalk routing hash —
  xtalk.rs untouched, steering stays rank-only); boards that must improve: DDR boards 6–8 gain
  return-path certification over their ground planes; ecp5/orangecrab BGA regions get layer-policy
  fixtures. No board may lose GREEN to a refusal-kind without the refusal naming its missing input.
- Verify-gated: all defect kinds (proven-lower-bound only). PROVISIONAL: v1 parallel-run
  aggregation is per-aggressor-segment (under-counts across vertices — sound direction); emi_class
  → frequency table provenance.

### M9 — Topo/place remainder ([[Wave6/CAP-TOPO-PLACE]] §2–§5) — **31 agent-days**

- Scope + order (value/effort ranking from the doc, §1 already in M7): §2 redundancy separation
  (5 ad — `SeparationDistance`/`SeparationLayer`/`SeparationVia`, per-pair `req_clr` threaded into
  the router's exact acceptance ctx.rs:295 and the T2.1′ certificate DAG); §3 Tier-1 placement-nudge
  menu (3 ad — `MoveComponent` items, LP-dual provenance vs λ_hist-PROVISIONAL provenance strings
  kept distinct); §4 pin/gate swap (10 ad — io-kicad reference designators + pad net-token spans +
  splice; `SwapIllegal` stage-5 exact diff; certify retained pre-swap); §5 guard traces (6 ad —
  `GuardGap` coverage predicate, `GuardStitchPitch`); §3 Tier-2 bounded auto-apply nudge (7 ad,
  LAST — `MoveUndeclared` licensing diff; composition order fixed: swaps ≤ 3 → nudges ≤ 2 →
  guards → measure).
- Board-edit honesty invariant (new law of this milestone): emitted file may differ from input ONLY
  by appended copper/provenance, strip-mode excisions, `swaps.json`-licensed net tokens,
  `moves.json`-licensed `at` tokens — stage 5 diffs and refuses anything else.
- Regression gate: G-BIT (all flags absent from committed sidecars); boards that must improve:
  **ecp5-mini and orangecrab** (FPGA pin-swap targets — the boards stuck below 100 %); redundancy
  and guard fixtures added to the bench.
- Verify-gated: all kinds. PROVISIONAL: Tier-1 λ_hist-priced move items (labeled steering-price);
  pad-level move legality (no courtyard model — model-boundary note verbatim).

### M10 — Fab-ready closure — **5 agent-days**

- Scope: comb emission post-pass (`crates/realize/src/comb.rs`, octilinear restricted re-simplify +
  lane bundling, acceptance = full dave-verify measurement, per-net revert — 3 ad); FAB-READY
  full-gauntlet closure run: all 10 boards through `dave route --fabgate on` with `rules_parity:
  Board` (M5.7), pours filled (M6 P3), budgets measured (M7/M8), scorecards committed +
  `fabready-baseline.json` under the xtask gate (2 ad).
- Exit bar (the campaign's definition of done, [[Wave6/CAP-FABREADY]] §1): **F1∧…∧F8 per board.**
  Target: cnh, ecp5-mini, omega, orangecrab, lpddr4, zynq-dft FAB-READY; jetson-orin, virgo,
  rdimm-ddr4, sodimm-ddr5 at minimum ROUTED + F4/F5 clean with any unmet clause named per F8.
  A board that cannot claim states exactly which F-clause and why — no partial credit.
- Regression gate: G-BIT (`comb: None` passthrough); `t_comb_green_stays_green`,
  `t_comb_octilinear_histogram` ≥ 99.9 %, `t_comb_order_preserved`.
- Verify-gated: comb acceptance, F-clauses. PROVISIONAL: aesthetics metrics (reported, non-gating).

### M11 (optional, post-campaign) — Power physics-deep — **10 agent-days**
`PlaneIRDrop` mesh verify + Farkas repair, physics-derived thermal-via counts, `CopperBalanceSkew`
rule ([[Wave6/CAP-POWER-FAB]] P5). Not on the critical path; schedule after M10 review with Dave.

---

## 3. The amended GPU plan (adversary applied — normative)

[[Wave6/GPU-ADVERSARY]] verdict: **SOUND-WITH-AMENDMENTS.** The build fleet implements
[[Wave6/GPU-DESIGN]] **as modified by every row of the adversary's §6 consolidated amendment
list**. Where the two documents conflict, the adversary's text wins. Binding summary:

| id | amendment (normative) | milestone |
|---|---|---|
| ADV-01 | No INF in kernels: reached-bitmask init; float-controls query as an extra belt only | M1 |
| ADV-02 | Strict-decrease extraction + step budget + per-net honest refusal; `t_extract_absorption_refuses` | M1 |
| ADV-03 | `entry_pen`/`exit_pen` CPU-computed (libm `hypot`), uploaded in `GroupSpec`; kernels only add | M1 |
| ADV-04 | u16 wrapping-sum counts pinned in the WaveBackend contract; ≥ 32768 fuzz vectors | M1 |
| ADV-05 | GPU scan on merged pairs + CPU expansion to unit-step records (restores `ctx::conflicts` list equality, bump placement, T8 dual mass) | M1/M2 |
| ADV-06 | Diversified victims route in singleton sub-waves (per-net detour overlay preserved exactly) | M2 |
| ADV-07 | §5.2 convergence claim re-scoped: batched-rip is MORE aggressive than PathFinder-Jacobi; `batch_max=1` ≠ sequential semantics; per-board escape is `wave: None` (documented) | M2 doc |
| ADV-08 | Rayon rgrid build via deterministic obstacle tile index, cell-major, gated on `wave.is_some()` | M2 |
| ADV-09 | M1 day-1 naga probes (f64 min, workgroup f64); register-tiling fallback pre-registered | M1 |
| ADV-10 | ALL accept-deciding scans (incl. cleanup trials) pinned to CPU `ctx::conflicts`; backend scan is steering only | M2 |
| ADV-11 | G3 shadow audit includes capped-iteration (UNDECIDED-exit) runs | M3 |
| ADV-12 | Master pricing via wave only with full-board windows, else CPU; `lift.rs` CPU unconditionally | M4 |
| ADV-13 | Window-miss escalation ladder (margin ×4 → full board → CPU geodesic); only the full-graph search may declare static failure; escalations in stats (honesty ledger) | M2 |
| — | Incremental per-net realize cache (kills the hidden 24–60 s/board term) | M2 |
| — | Bucket-indexed `chord_clear_of_nets` for simplify (kills the minutes-scale Virgo term) | M4 |
| — | Deterministic multicore verify twin; M-B0 denominator = full pipeline incl. verify/emit | M4 / M0d |
| — | K-round dispatch blocks between convergence readbacks | M1 |
| ADV-14 | Sharded arena (`arena_shards`, default 8) with shard-aware deterministic packing; `via_base` split per class-direction | M1 |
| ADV-15 | Default `arena_nodes = 6e8` (WDDM-safe ~15 GB); config is result-determining — raising it later re-baselines every flag-on hash, chosen once at M2, never adaptive | M2 |
| ADV-16 | GK batching only when `xtalk.is_none()`; driver-pinned CI + two-driver G2; TDR ≤ ~100 ms/submit | M1–M3 |

Speedup claims of record (all older figures retracted): bench-scale **≈ 4–6× end-to-end,
10–15× on route()**; Virgo-class **≥ 20× guaranteed-by-gate, 40–120× expected with the
amendments**. Amended totals: M1 12 + M2 14 + M3 6 + M4 11 + ~2 doc/CI = **45 agent-days**;
parallelizable to ~3–4 weeks wall with 2 builders after M1 pins the seam. The additional
[[Wave6/DECISION-GPU-FIRST]] requirement — the wave-path `MAX_NODES` raise + sharded big-grid
tiling answer — is pulled forward into M1 (spec + memory proof) with integration in M2.

What the adversary confirmed and the fleet may rely on: the min-plus fixpoint determinism theorem
for the distance field (independently re-proved); the division-free u128 scan algebra (exact); the
CPU-belt + dave-verify containment (a GPU defect can never fake a GREEN); the homotopy ruling
(sweep is exactly as word-free as production `geodesic`; T3.1 hypotheses unchanged; w5 fix-r1
licenses it); wgpu-over-CUDA with the pre-committed revisit trigger (< 300 GB/s effective traced
to dispatch overhead ⇒ CUDA backend behind the same trait).

---

## 4. Honesty ledger seed

Every entry below is carried forward explicitly by the build fleets. Nothing here may silently
disappear; each item is closed only by a milestone deliverable or a Dave decision.

**Baseline/measurement debts**
- H-1 **omega has no BENCH doc and no result row.** Only [[Wave6/INGEST-TOOL]] records it (T0 ×248,
  grid-cap 100→115 µm, "routes for real" — verdict/metrics unrecorded). Close: M0d.
- H-2 rdimm-ddr4 + zynq-dft routes never measured (INCOMPLETE at agent cutoff); routed KiCad DRC
  owed against recorded baselines (1593/0, 847/0). Close: M0d.
- H-3 virgo + sodimm-ddr5 baselines predate the grid-cap clamp — their 0.0 % rows measure the
  swallowed grid refusal, not search capability. Re-baseline with clamped specs. Close: M0d.
- H-4 lpddr4's 1500 s TIMEOUT is contention-noisy (4 concurrent dave.exe). Close: M0d.
- H-5 The bench-wall vs route-wall denominators were mixed in early GPU claims; M-B0 records
  full-pipeline walls (parse→route→verify→emit). Close: M0d; graded in M4.

**Live defects (filed, verified this session)**
- H-6 **Swallowed-refusal defect**: router lib.rs:266-269 pushes `grid refused: …` into notes;
  run pipeline.rs:229-243 drops it; report fabricates "negotiation iteration budget" at 0 iters —
  an honest-refusal-law violation in shipping code. Close: M0a.
- H-7 **Vacuous-ROUTED trap** exists router-side too (orangecrab: ROUTED 100 % of nothing with 169
  declared nets before the tool fix). Close: M0c.
- H-8 **dave-opens vs KiCad-unconnected discrepancy** (ecp5: dave 5 opens, KiCad 21 signal nets
  open) — pad-entry connectivity semantics audit owed. Close: audit task inside M5.4 exit gate
  (dave's connectivity model must match KiCad's copper-overlap semantics or document the exact
  difference and gate F5 on KiCad's count).

**Known-lossy ingest behavior (tools/ingest.py — scaffolding until M5 parity)**
- H-9 Pours stripped, not modeled (repour owed on every board; 189 power unconnected on ecp5). Close: M5.5+M6 P3.
- H-10 Custom pads → anchor rect (lossy both directions); `*.Cu` on mask/paste-only pads
  over-blocks and produced 75 ecp5 + 221 sodimm mask/padstack artifacts. Close: M5.4.
- H-11 fp-outline hoist missing → bbox fallback lost the true board shape on virgo + sodimm
  (edge legality measured against a rectangle). Close: M5.3.
- H-12 Netclass-per-net flattened to Default class (DDR classes not differentiated). Close: M5.7.
- H-13 KiCad-9 down-port passes newer tokens unvalidated (golden-sample gate owed for V9Plus). Close: M5.3/M5.6.
- H-14 Non-90° arc mids use libm trig then 1 nm snap — cross-platform bit-identity of the
  *sanitized file* guaranteed per-platform only. Close: M5.3 (native exact path).
- H-15 grid-cap coarsening is the binding constraint on big boards (145 µm on a 0.1 mm-rules
  DDR4 board; BGA-escape pinch risk on lpddr4 at 0.1 mm) — the node cap, not dave's search, sets
  those completion numbers. Close: M1/M2 wave-path MAX_NODES=64 M.

**Measured routing gaps (root-caused, assigned)**
- H-16 cnh 26 KiCad-real: 13 fp-internal keepout crossings (M5.4) + 11 hole_clearance +
  2 hole_to_hole (M6 P1 new rule classes).
- H-17 ecp5 39 KiCad-real: 4 shorts through no-net LOGO2 copper (M5.4), 21 same-net hole-to-hole
  via pairs (M6 P1), 14 dangling stubs from the 5 opens (M4 completion + M10 comb).
- H-18 Rules parity: dave routes under a synthesized single-class sidecar while KiCad judges under
  the board's project rules — FAB-READY requires `rules_parity: Board` (the mini 0.15/0.20 mm
  exhibit is permanent). Close: M5.7 + M0b.

**Deliberate scope boundaries (stated, not hidden)**
- H-19 Flag-on wave routes may differ from flag-off routes (tie geometry); the laws are same-seed
  byte-identity and GPU==CPU, never new==old; flag-on hashes are committed separately.
- H-20 `batch_max=1` reproduces sequential visitation order, NOT sequential claim visibility;
  the true per-board escape is `wave: None` (ADV-07).
- H-21 KiCad's fill bit-stability is not dave's to guarantee — measured per run
  (`filled_sha_stable`), reported, never assumed; interim `fill_source:"kicad"` carries the
  not-verified-by-dave note until M6 P3.
- H-22 Master/lift-heavy optimality phases are not GPU-accelerated until M4's conditional scope;
  route phases speed up first.
- H-23 DDR5 sub-ps budgets may exceed the Enc fold's width ⇒ honest non-certification rather than
  a fake pass (CAP-DDR §6).
- H-24 SI return-path checks emit `ReturnUndecided` (refusal, non-GREEN) until pours land; v1
  parallel-run coupling under-counts across polyline vertices (sound direction).
- H-25 No courtyard/3D model: component-move legality is pad-level, model-boundary note verbatim;
  pin-equivalence data does not exist in `.kicad_pcb` — sidecar is the source of truth, no
  invented equivalences ever (a wrong swap is worse than an unrouted board).
- H-26 net_tie pads refuse (M-CAP-NETTIE deferred); custom-pad concave decomposition deferred
  (M-CAP-CONCAVE; hull conservatism is named in the refusal when it blocks a route).
- H-27 IR-drop, physics-derived thermal-via counts, copper-balance rule deferred to M11.
- H-28 PROVISIONAL quantities remain PROVISIONAL until their gates: M-VIA-CHARGE via pricing,
  λ_hist-derived repair prices ("steering price — not an LP dual"), stackup-template impedance
  (advisory), V9Plus grammar, the 40–120× Virgo expectation.

---

## 5. Fleet execution notes

**Parallelization plan (by track; single-writer-per-file discipline):**
- Track A (GPU): M1 solo builder pins the seam → M2/M3 with 2 builders → M4. Files: `crates/gpu`,
  `crates/router/src/wave.rs` (new), 3-line negotiate dispatch, bench wave leg.
- Track B (instrument): M0a/M0b/M0c/M0d — 1 builder + the bench runner, immediately.
  Shared-file rule: M0a owns `run/src/pipeline.rs` first; M5.1 rebases on it.
- Track C (ingest): M5 starts after M0a lands (same file), runs parallel to M2–M4. Parser items
  5.3–5.6 fan out to 2 builders after 5.1/5.2.
- Track D (rules/fab): M6 P1–P2 start when M5.7's spec fields exist; P3 waits for M5.5.
- M7 waits for M4 + M5.7/5.8. M8's early items (layer policy, crosstalk spacing) may run during
  M6; its return-path items wait for M6 P3. M9 anytime after M5 (io-kicad reference-designator
  work coordinates with M5's extract.rs ownership). M10 last.
- Merge discipline: every merge runs G-BIT + the milestone's own gates; flag-on hash re-baselines
  are explicit, reviewed commits (`--bless` pattern), never drive-by.

**Watchdog thresholds (per `usage-watchdog/PROTOCOL.md`, binding):**
- Pause at `five_hour_pct ≥ 97` OR projected `pct + burn_rate × interval ≥ 99`; **fleet-aware:
  with ≥ 3 subagents in flight, pause at ≥ 92 % and cap the near-wall check interval at 180 s.**
- **Never launch a new multi-agent workflow above 75 %** — queue in `state.json.pending_launches`.
- Weekly: ≥ 85 % visible warning every wakeup; ≥ 90 % pause all workflows to `weekly_resets_at + 2 min`.
- Stall: no journal event and no repo/vault writes for > 45 min with an agent in flight →
  TaskStop + resume from cache.
- Cadence: < 80 % → 1800 s; 80–93 % → 600 s; > 93 % → 300 s; halve when projected time-to-97 % <
  interval (floor 60 s). Every launch/resume updates `usage-watchdog/state.json`.
- Long routes: gauntlet legs at M4+ may run > 1500 s — run them as background tasks with the
  watchdog cadence, never blocking an agent turn on a foreground timeout.

**Model policy (Fable-with-Opus-fallback):**
- Fable 5 is primary for all reasoning/build agents. On a **model-scoped cap error** (agent dies
  while probe percentages look low — the 2026-07-12 lesson), treat it as a scoped-cap hit: the
  orchestrator's workflow wrapper automatically reruns that agent on Opus; pause/resume per the
  weekly rule if both fleets are affected. Judges/verify-only agents may run Opus directly when
  Fable capacity is contended; determinism gates make the model choice irrelevant to artifacts.
- Phone alerts (PushNotification): PAUSED/RESUMED/STALL, every milestone gate result (green or
  red), weekly ≥ 85 %, any InternalError/theorem alert, anything needing Dave's decision.

**Escalation to Dave (decision points only):** M2 `arena_nodes` final value (re-baselining
consequence, ADV-15); any M4 board that cannot leave its baseline row (scope call: coarsen vs
raise cap vs accept); M10 FAB-READY shortfalls; M11 go/no-go.

---
*Links: [[Wave6/INDEX]] · [[Wave6/BRIEF]] · [[Wave6/AUDIT-BASELINE]] · [[Wave6/DECISION-GPU-FIRST]] ·
[[Wave6/GPU-DESIGN]] · [[Wave6/GPU-ADVERSARY]] · [[Wave6/CAP-UNIVERSAL]] · [[Wave6/CAP-POWER-FAB]] ·
[[Wave6/CAP-DDR]] · [[Wave6/CAP-SI]] · [[Wave6/CAP-TOPO-PLACE]] · [[Wave6/CAP-FABREADY]] ·
[[Wave6/INGEST-TOOL]] · BENCH: [[Wave6/BENCH-ecp5-mini]] [[Wave6/BENCH-orangecrab]]
[[Wave6/BENCH-jetson-orin]] [[Wave6/BENCH-virgo]] [[Wave6/BENCH-rdimm-ddr4]]
[[Wave6/BENCH-sodimm-ddr5]] [[Wave6/BENCH-lpddr4]] [[Wave6/BENCH-zynq-dft]] [[Wave6/BENCH-cnh]].*
