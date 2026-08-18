## 2026-07-18 — M1-trait+CpuWave (wave-6 build, GPU track)

`crates/gpu/src/wave.rs` + `crates/gpu/src/wave_cpu.rs` landed at `5fbbdc7`
— the WaveBackend seam and CpuWave, the forever bit-determinism reference
(WAVE6 M1 scope bullets 1–2; GPU-DESIGN §3–§6 as amended, adversary text
winning).

- **Seam (wave.rs)**: `WaveBackend` (load_board/set_duals/route_batch/
  conflict_scan), `WaveStatics` borrowed-plane views, `NetRequest`/
  `WindowRect`, `GroupSpec` WITH CPU-computed `entry_pen`/`exit_pen`
  (ADV-03), `WaveRefusal` incl. per-net `ExtractAbsorption` (ADV-02) —
  hence `NetResult` replaces the pre-amendment `Option<GridRoute>` sketch,
  with `Unreached` pinned WINDOW-relative (ADV-13: only the CPU full-graph
  search may declare static). Sharded arena (ADV-14/15): `pack_windows` is
  THE pinned first-fit-per-shard packing (pure config, never
  VRAM-adaptive), oversize refused per-net with honest byte numbers;
  `ARENA_NODES_DEFAULT = 6e8`, `WAVE_MAX_NODES = 64 M` constants of record
  (flag-off rgrid cap untouched). Scan currency = ADV-05 merged pairs with
  SoA indices; `crate::scan` (peer M1-scan, 21e8a0f) is the ctx-list-
  equality adapter — M2 wires the two at the negotiate_wave seam.
- **CpuWave (wave_cpu.rs)**: min-plus Jacobi over layer-complete windows;
  hot fold adds/mins ONLY (all products in the two-dispatch-shaped
  precompute — the gpu.rs FMA defense structurally); reached-mask, no INF
  ever (ADV-01); u16 wrapping pair-count sum pinned (ADV-04); K-round
  blocks between convergence checks (ADV-16, default 8); closest-attach
  loop + virtual-sink argmin + via-class rule mirror search.rs:174-313 /
  rgrid.rs:139-155 exactly (pull-form passability proven equivalent in
  doc). Extraction: strict-decrease-preferred walk, step budget = window
  node count, honest per-net refusal on absorption — the false
  "strictly decreasing walk" theorem is NOT claimed. `SweepMode`
  (Jacobi/GS-forward/GS-reverse/GS-permuted) exists to EXERCISE the
  fixpoint theorem, Jacobi is the reference. Deliberate flag-on deviation
  pinned in doc: xtalk increment folds into the precomputed axis cost
  (one relax-side add), unlike geodesic's second in-loop add — lawful
  (CpuWave≡GpuWave is the law, not new==old).
- Gates run: `t_sweep_fixpoint_is_argmin` (field == min over simple-path
  f64 folds — exhaustive DFS on tie-heavy 3×3×1 and adversarial 3×2×2
  with HARD/foreign blockers, blocked edges, 3-class catalog, wrap-boundary
  counts, 3e15 mixed-magnitude pens; float-Dijkstra cross-check also on a
  windowed 16×12×2 LCG board with xtalk armed); `t_sweep_schedule_invariance`
  (7 mode×K combos ⇒ identical dist bits AND identical routes);
  `t_extract_absorption_refuses` (1e18-pen plateau, refusal names net +
  budget, batch peer routes); plus `t_pack_windows_first_fit_shards` and
  `t_scan_equality_boundary_legal` (4d² = req² legal, 1 nm inside
  violates, seg↔seg + via↔via). `cargo build -p dave-gpu`/`-p dave-router`
  OK; `cargo test -p dave-gpu` 14 lib + 3 scan_ctx integration green;
  `cargo clippy -p dave-gpu` clean; `dave-xtask ci` all gates green.
- No router wiring (G-BIT trivial — nothing on the default path constructs
  a wave backend). Not mine, noted for M2 integration: unify the wave.rs
  SoA/ConflictRec currency with scan.rs's UnitSoA/MergedSoA types (both
  crates-internal, no committed consumer yet); GpuWave + WGSL + wave
  profile harness are the remaining M1 deliverables (peer tasks).

## 2026-07-18 — M1-scan (wave-6 build, GPU track)

`crates/gpu/src/scan.rs` + `crates/gpu/tests/scan_ctx.rs` landed at
`21e8a0f` — the exact conflict scan seam (GPU-DESIGN §6.2 as amended by
ADV-05, which is normative and fully implemented).

- **Merged scan**: collinear same-direction runs merged with unit back-map
  (`merge_collinear`; reversals/turns/gaps split — the §5.3 point-set-union
  lemma needs forward direction); ctx-identical 1 mm `div_euclid` buckets;
  narrow phase = D-041/D-042/D-043 predicate ports over raw i64 (`orient`
  sign, `segs_touch` incl. collinear dominant-axis overlap, `viol_ps`
  interior/endpoint case structure) with verdicts through wide.rs
  (`wide_violates_interior`/`_endpoint`) — division-free, strict-<,
  equality legal. Dedup is first-common-bucket OWNERSHIP (componentwise
  max of padded-rect lower corners == current bucket) — no shared `seen`
  state, the shape the WGSL kernel and the multicore twin both need.
- **ADV-05 expansion**: each violating merged pair expands CPU-side into
  unit-step records via the same exact predicates; records sorted on the
  exact ctx emission keys (ss: layer,bx0,by0,net/si pairs; vs:
  bx0,by0,net_v,vi,layer,net_s,si; vv analog) and concatenated in ctx
  section order — LIST equality (order AND multiplicity) with
  `ctx::conflicts`, so T8 dual-bump mass and placement are exactly
  preserved. One bug-compatibility, documented: ctx's via↔seg seen key
  omits which net owns the via, so a role-swapped candidate collides and
  the later pair is silently dropped even when the earlier was legal —
  `vs_shadowed` reproduces the drop exactly (pinned both directions vs
  ctx by `t_scan_via_seg_seen_shadow`).
- **Multicore CPU twin** (`scan_conflicts_mt`): fixed 32-bucket chunks,
  atomic work-stealing into per-chunk slots, chunk-order concatenation —
  output identical to sequential for every thread count by construction.
- Gates run: `t_scan_matches_ctx_conflicts` — list equality on ALL 21
  committed boards over GK zero-congestion seed copper (dense: escape25
  19510 records — matching the negotiate.rs historical figure — channel
  103043, fanout2l 17911; 7 boards 0-conflict at seed, still compared),
  plus twin==sequential per board; synthetic lattice fuzz vs ctx (8
  seeds, mini RouterCtx, via clusters); unit tests: merge back-map,
  200k-vector predicate fuzz vs native-i128 reference, mt-vs-seq,
  shadow mechanics. `cargo test -p dave-gpu` 12/12 green verified on the
  COMMITTED tree via an isolated `git checkout-index` build (the shared
  crate carries peer M1-wave work in flight — wave.rs/wave_cpu.rs stay
  untracked, my lib.rs hunk staged surgically; peer working tree left
  intact and building).
- NOT in scope here (M2 per the plan): actual GPU dispatch of the merged
  narrow phase (scan.wgsl port mirrors this text), router wiring, SoA
  upload. No router-path code touched — G-BIT holds trivially.


## 2026-07-18 — M0d (W6-BENCH baseline repair) — PARTIAL, forced return mid-run

Agent forced to return while routes were in flight. Completed: (a) virgo re-ingested with the
current clamped ingest.py — grid-cap now fires 100 -> 240 um (10L over 368x145 mm bbox), smoke
PASS, spec/report refreshed in scratchpad wave6-bench/virgo/; (b) sodimm-ddr5 re-ingested —
grid-cap 50 -> 145 um (12L), smoke PASS (closes the H-3 pre-clamp spec staleness; routes still
owed). (c) omega route (solo, --master on --max-iters 200, timeout 1500) STARTED at ~03:01 and
still executing at forced return — no verdict, log buffered, dave.exe alive (365 MB RSS). Runner
script scratchpad/wave6-bench/run_board.sh records full-pipeline wall (parse->emit, epoch-ms) to
route.m0d.meta.json per board; noise-exclusion differ drcdiff2.py staged at wave6-bench/. All
original-file DRC baselines confirmed default-severity (omega 427/0, rdimm 1593/0, zynq 1411/0
incl. warnings vs 847 error-only, lpddr4 1601/0). NOT run yet: omega completion + routed DRC,
lpddr4 clean solo, rdimm-ddr4/zynq-dft 3600 s runs + routed DRC, virgo/sodimm re-baseline routes.
WAVE6.md 1.1 rows and BENCH docs unchanged — no numbers invented (never-inflate). Resume: wait
for omega meta, then lpddr4 solo, then rdimm+zynq (pair, note contention), then virgo+sodimm.

## 2026-07-18 — M1-wide (wave-6 build, GPU track)

`crates/gpu/src/wide.rs` landed at `d1d011a` — the division-free u128 limb
library for GPU-side exact predicates (GPU-DESIGN §6.2; adversary-verified
algebra, R5 mitigation).

- `Wide128` = `[u32; 4]` little-endian limbs; layout documented as normative
  for the `scan.wgsl` port (32×32→64 `mul32` is the only widening primitive —
  Rust via u64, WGSL via 16-bit halves; SHADER_INT64 optimization-only).
- Ops: `wide_add`/`wide_sub` (wrap-then-compare carry/borrow, WGSL-portable),
  `wide_cmp` (lexicographic high→low), `wide_mul_64x64` (4 muls + adds),
  `wide_shl2`/`wide_shr2`.
- Clearance transform: `4·⌊cross²/len2⌋ < req² ⟺ cross² < len2·(t+1)`,
  `t = ⌊(req²−1)/4⌋` — `wide_violates_interior` / `wide_violates_endpoint`,
  strict-< (equality LEGAL, tightchannel boundary). Magnitude proof in the
  module doc mirrors dist2_ps_cmp's u128 argument (D-041 domain).
- Gate `t_wide_u128_vs_rust`: 10⁷ fuzz vs native i128/u128 (4M mul + 3M
  add/sub/cmp/roundtrip + 3M predicate vectors, boundary-dense stratum) plus
  constructed `4d² = req²` equality families (endpoint s/2s and interior
  s·m/m² forms) and the `req = 2³²` (req² = 2⁶⁴ inclusive DOM_RHS) corner.
  Planted-failure exercised (mid-limb bug → red, revert → green).
- Ran: `cargo build -p dave-gpu` OK; `cargo test -p dave-gpu` 5/5 OK
  (t_wide_u128_vs_rust, t_wide_limb_layout + 3 pre-existing);
  `cargo run -p dave-xtask -- ci` all gates green. G-BIT trivial: no product
  call site, module compiled but dormant.
- Not committed: another agent's in-flight `crates/run/src/pipeline.rs` edits
  (M0a track owns that file).

## 2026-07-18 — M0a + M0c (wave-6 build, instrument track)

`crates/run/src/pipeline.rs` + `crates/run/tests/cli.rs` landed at `38e06af` —
the honest-refusal hotfix (WAVE6 §1 item 3) and the vacuity check, one commit
(M0a owns the shared `pipeline.rs`; M5.1 rebases on this).

- **M0a — `RouteStats::notes` surfaced.** `rr.stats.notes` now rides the
  stage-3 negotiate `stage_result.json` (`notes` field, present only when
  non-empty) and renders in report.md's Notes block. The UNDECIDED line
  derives from the ACTUAL cause: when `negotiation_iters == 0` and a
  `grid refused:` note exists, the report states rgrid's refusal verbatim —
  `grid refused: grid would have N nodes (cap 8000000), budget spent: none,
  to proceed: raise grid_pitch_nm in the board spec` — never the fabricated
  "negotiation iteration budget". `resume_stage5` reads notes + iters from
  the stage-3 artifact; stage-5 resume verified byte-identical on the
  refusal path too (cmp on a refused mini run).
- **M0c — vacuity check.** After `build_space`, a board declaring ≥ 1 real
  net (`bundle.nets` non-empty; net 0 excluded by the parser) that yields
  zero routable airwires (`space.nets` empty — no net with ≥ 2 extracted
  pads) exits UNDECIDED (3) with reason
  `vacuous problem: N declared nets, 0 routable airwires` — never
  ROUTED-100 %-of-nothing (the orangecrab/omega/zynq false-100 % trap).
  Branch dormant on every committed board.
- Gates run: `cargo build --workspace` OK; `cargo test -p dave-run` 12/12 OK
  (7 unit + 5 CLI incl. NEW `t_grid_refusal_reason_surfaced` and
  `t_vacuous_board_refused`; t_resume/t_exit_codes/t_verify still green);
  `cargo run -p dave-xtask -- ci` all gates green;
  `cargo clippy --workspace --all-targets -- -D warnings` clean.
- G-BIT, measured twice: (1) routed `boards/mini.kicad_pcb` with the
  pre-change and post-change binaries — `diff -r` of the artifact trees
  identical except `run.log` wall-ms (clock telemetry, differs between any
  two runs). (2) `dave-bench --seed 42 --determinism` full 21-board leg,
  exit 0: every routing hash, verdict, completion, DRC, opens, gap
  IDENTICAL to the committed scoreboard (wall-ms columns only churn;
  regenerated scoreboard.json/BENCH.md restored, not committed — timing
  noise). All GREEN stay GREEN; choke5/choke2l stay CERTIFIED.
- NOT run: release-mode test rerun (a peer `dave.exe` — the M0d omega route
  in flight — holds `target/release/dave.exe`; the debug suite + release
  bench are the evidence). virgo/sodimm pre-clamp fixture re-runs owed to
  M0d's re-baseline (their refusals will now surface verbatim through this
  path).

## 2026-07-18 — M0b (wave-6 build, instrument track): fabgate stage 6 + scorecard

`crates/fabgate` (new) + stage-6 pipeline wiring + `dave-bench --fabgate` +
xtask fab-ready regression gate landed at `3131923` — the measuring
instrument every later milestone's exit gate cites (CAP-FABREADY §2, spec
surface §2.2 verbatim; §2.4 methodology; §5 scorecard).

- **crates/fabgate** — `FabGateConfig` / `FabGateReport` (schema `fab_gate/1`)
  / `ItemKey::{Uuid,Pos}` / `FabVerdict` exactly per §2.2; kicad-cli
  resolution flag > `KICAD_CLI` env > `C:/Program Files/KiCad/*/bin/
  kicad-cli.exe` (numeric-aware newest; the documented default install is
  10.0) > PATH — every miss is `Unavailable{reason}`, never a crash. Legs per
  §2.3: orig/ + routed/ materialized with same-basename `.kicad_pro`
  adjacency; leg B refills+saves ONLY when the board carries ≥ 1 copper pour
  zone (quote-aware s-expr census, keepouts excluded; all 21 bench boards:
  zero pours, so the delivered artifact stays dave's own bytes).
  Normalization strips `date`/`source`-path; uuid keys only when the uuid
  occurs verbatim in the ORIGINAL bytes, else 0.1 µm Pos quantization.
  Instance-matched multiset diff by K(v)=(kind,severity,sorted ItemKeys);
  copper-class kinds (§2.4 list of 8) excludable only when EVERY item is
  Uuid — NEW COPPER NEVER EXCLUDABLE (t_new_copper_never_excluded pins the
  planted Pos-collision case). Version parity else Unavailable. Committed
  DRC fixture captures (kicad-cli 10.0.3, this machine) in
  crates/fabgate/tests/fixtures/.
- **Pipeline stage 6** — `RunCtx::create` 0..=6; `fab_gate` kind registered
  in the typed artifact registry; `dave route BOARD --fabgate on|off
  --kicad-cli PATH --project PATH` (default: sidecar `fabgate`, absent =
  OFF). §2.3 state table: ROUTED+Pass ⇒ ROUTED (claim still refused —
  rules_parity SidecarOnly until M5.7, H-18); ROUTED+Fail ⇒ **UNDECIDED**
  ("stage6: N real KiCad error(s) / M unconnected under the board's own
  rules"); ROUTED+Unavailable ⇒ ROUTED stands, claim blocked with reason.
  `resume_stage5` replays the stage-6 artifact — a resumed fabgate-Fail run
  can never silently upgrade to ROUTED. stage6/scorecard.json (schema
  `board_scorecard/1`, ONE `assemble()` shared with bench) is clock-free:
  wall_ms 0 in artifacts, measured in bench scorecards (telemetry home).
- **dave-bench --fabgate** — per-board leg in out/fabgate/<board>/,
  scorecards to bench/scorecards/<board>.json, `fab` fold into Row
  (skip_serializing_if — default scoreboard bytes unchanged), BENCH.md fab
  section rendered only when the leg ran. `xtask ci` gains the fab-ready
  regression gate (baseline `bench/fabready-baseline.json`, regress =
  fab_ready true→false or errors_real up; `ci --bless` is the explicit
  update path; Unavailable exempt BY VERDICT CLASS, not name).
- **Leg results (kicad-cli 10.0.3, seed 42)**: full 21-board `--fabgate` run, exit 0 —
  17 scorecards (certificate boards choke3/choke5/choke2l/z90cert have no
  routed artifact, correctly no leg): **7 Pass** (diffpair, dominate,
  gauntlet5, padneck, power8, squeeze5, tightchannel), **9 Fail** (buried4l 10,
  busxtalk 16, channel 21, crossstorm 34, escape16 43, escape25 69,
  fanout2l 33, physwidths 2, qfn_escape 72 real clearance errors),
  **1 Unavailable** (mini).
  mini is honestly Unavailable (the `x_ceiling_unknown` fixture token is not
  KiCad-loadable, measured §0.2.4). Every judgeable board shows the
  rules-parity gap (real clearance errors under KiCad's 0.20 mm default vs
  the sidecar rulebook) — the campaign-wide exhibit M5.7 closes; baseline
  blessed via `ci --bless` so any future errors_real increase is RED.
- **Tests**: `cargo test -p dave-fabgate` 10/10 (t_normalize_strips_clock,
  t_itemkey_uuid_vs_pos, t_baseline_multiset_diff, t_new_copper_never_excluded,
  t_version_skew_unavailable, t_missing_cli_unavailable, t_verdict_mapping,
  t_mini_fixture_diff, t_pour_zone_count, t_scorecard_roundtrip);
  `cargo test -p dave-run` 15/15 incl. NEW e2e `t_fabgate_mini_rules_gap`
  (exit 3, verdict Fail, exactly 3 real clearance errors, SidecarOnly),
  `t_fabgate_unloadable_fixture`, `t_fabgate_determinism` (byte-identical
  fab_gate.json + scorecard.json + report.md; suite re-run 4×, stable);
  `cargo test -p dave-xtask` 13/13 incl. NEW planted-failure
  t_fabready_gate_planted + t_fabready_bless_honest;
  `cargo run -p dave-xtask -- ci` all gates green; clippy clean (only the
  pre-existing gpu wave_cpu type-complexity warning remains).
- **G-BIT, measured**: full `dave-bench --seed 42 --determinism` release run,
  exit 0 — all 21 routing hashes, verdicts, completion, DRC, opens IDENTICAL
  to the committed scoreboard; BENCH.md diff walls-only (restored, not
  committed); no `fab` field leaks into default rows. Fabgate off = zero new
  code on the route path (`stage6: None` short-circuit).
- **MEASURED INSTRUMENT FACT (honesty ledger)**: kicad-cli DRC item citation
  is NOT run-stable — mini's `silk_edge_clearance` "Segment on Edge.Cuts"
  position flips between the segment's two endpoints in ~3/12 runs, BOTH
  directions, threads=1 (`MaximumThreads=1` advanced config) included;
  24-run probe, reproducible from the scratchpad. dave cannot make the
  third-party citation stable (§2.3 "dave's laws cover dave's bytes"), so
  t_fabgate_determinism pins full byte-identity on mini MINUS the one
  edge-clipped silk text (every remaining citation measured stable) and pins
  the noisy exhibit at the verdict channel (real_errors / verdict /
  unconnected / summary counts identical across runs — the GATE currency
  never jitters; the jitter lives only in warning-citation geometry).
  Deviation from §6's literal "fab_gate.json byte-identical" wording on
  noise-bearing boards: measured, documented, conservative (a flipped
  citation can only inflate real_warnings, never absolve anything).
- Deviations, stated: (1) integration tests skip-with-notice at RUNTIME when
  kicad-cli is absent (the dave-bench GPU-adapter precedent) instead of a
  `fabgate-e2e` cargo feature — presence of the instrument is a runtime
  property; on this machine they run for real. (2) BENCH.md renders a fab
  SECTION (conditional) rather than an always-on column — an always-on
  column would move the committed BENCH.md bytes on default regeneration
  (G-BIT). (3) `rules_parity` is hard-set SidecarOnly until M5.7 netclass
  synthesis exists — a `.kicad_pro` alone fixes KiCad's rulebook, not the
  one dave ROUTED under.
- NOT run: full `--fabgate --determinism` combined leg (fill-stability
  measurement is moot — zero pour-zone boards in the bench; the §2.3
  `filled_sha_stable` re-leg is implemented and armed for the first pour
  board M0d/M5 brings in).

## 2026-07-18 — M1-wgsl (GPU track): GpuWave + WGSL kernels landed — COMPLETE
Agent: W6 BUILD (M1-wgsl). Commit: `bf07f19` (dave repo, main).

- **Delivered**: `crates/gpu/src/wave_gpu.rs` + `wave_wgsl/{costs,sweep,extract,scan}.wgsl`
  — the accelerated `WaveBackend`, mirroring `wave_cpu.rs` (the bit-reference)
  method for method. Smoke gate `t_wave_gpu_smoke` + 4 sibling gates GREEN on
  the RTX 3090: converged dist FIELDS bit-equal, extracted ROUTES equal (attach
  order included), ADV-02 absorption refusal equal (variant + budget payload),
  ADV-14 oversize refusal bytes equal, exact-scan record LISTS equal on the
  4d²=req² legality boundary and an LCG corpus. Harness in
  `tests/wave_common/` is the reusable surface the adversarial-matrix task
  extends.
- **ADV-09 day-1 probe results (this box, RTX 3090, driver NVIDIA 591.86,
  wgpu 24/Vulkan)**: SHADER_F64 present; SHADER_INT64 present (scan.wgsl runs
  on-device); f64 `min()` probe PASS; workgroup-f64 probe PASS. Recorded in
  `WaveGpuCaps` (Debug-printed by the harness). Shipped kernels use the
  pre-registered fallback shapes anyway (compare-select, register/global
  reads) — probe outcomes are bit-free by the fixpoint theorem; the records
  gate the M2 tiling upgrade.
- **Amendment compliance**: ADV-01 reached-bitmask (no ±INF text anywhere in
  the kernels); ADV-02 budgeted strict-decrease walk (the absorption case is a
  live test, GPU included — also the TDR defense); ADV-03 penalties arrive
  CPU-computed and are only added; ADV-04 u16 wrapping sum via 16-bit mask,
  wrap-boundary counts in every adversarial grid; ADV-14 sharded arena
  bindings ≤ the u32 wgpu cap, packing = the one pinned `pack_windows`
  (physical allocation lazy/high-water — packing never sees device numbers,
  R11); ADV-16 K-round dispatch blocks (k_rounds default 8; k ∈ {1,3,16}
  device-invariance is a test). Raised limits requested day 1 (16 storage
  buffers/stage; walk needs 14 — R8 closed).
- **One real fallback exercised during bring-up**: naga rejected the first
  extract.wgsl (`meta` is a WGSL reserved word) — caught because the harness
  HARD-FAILS when an adapter is present but a kernel refuses (never silently
  skip); renamed and green. The skip path is legal only with no SHADER_F64
  adapter on the machine.
- **Scan scope, honest**: scan.wgsl is the all-pairs merged-pair narrow phase
  (SHADER_INT64 leg; wide.rs stays the 32-bit portable spec of record).
  Domain guards (|coord| ≤ 2^29 nm, req ≤ 2^30, pairs ≤ 2^22) route
  out-of-contract inputs to the CPU twin (wave_cpu's own scan fns —
  bit-identical by identity, one loud stderr note). Bucketed broad phase =
  M2 scope per scan.rs module doc.
- **Tests run** (exact): `cargo test -p dave-gpu` (14+3 green, CPU config);
  `cargo test -p dave-gpu --features gpu` (14 lib + gpu_bits 3 + pipeline_gpu
  1 + scan_ctx 3 + wave_gpu_smoke 5 — all green; full suite repeated ×4 after
  one transient device-acquisition flake under 4 parallel test binaries,
  now retried bounded in the harness with kernel-rejection still hard-failing);
  `cargo run -p dave-xtask -- lints` green; workspace `cargo build` green.
- **G-BIT**: trivial — zero code outside `crates/gpu` touched, no router
  wiring (M2), nothing on the default path constructs GpuWave; `wave_cpu`
  edits are visibility/refactor only (its 14 unit gates unchanged-green).
- NOT run: full bench scoreboard (no route-path code changed); wave_profile
  perf example + rounds-to-converge histograms (next M1 task, with the
  ≥ 400 GB/s and ≤ 20 ms exit gates and the adversarial matrix).

## 2026-07-18 — M1-bitcompare+biggrid (GPU track): full bit-compare matrix + the big-grid answer — COMPLETE
Agent: W6 BUILD (M1-bitcompare+biggrid). Commit: `ecc0de6` (dave repo, main).

- **Delivered**: `tests/wave_bitcompare.rs` (t_sweep_gpu_matches_cpu — the full
  adversarial matrix), `tests/wave_biggrid.rs` (t_arena_virgo_scale_alloc — the
  ACTUAL Virgo allocation), `wave.rs` WaveConfig + byte-ledger spec fns +
  always-on budget-arithmetic gate, `rgrid.rs` `build_grid_capped` (the
  config-gated 64 M wave-path cap seam; flag-off `MAX_NODES = 8_000_000` const
  UNTOUCHED for `wave: None`), `examples/wave_profile.rs` (production-pattern
  GB/s + rounds-to-converge), `GpuWave::last_rounds_dispatched` (measurement
  channel only), and the ADV-14 via-plane class-direction split (defect fix,
  below). Space-side gates `t_flag_off_cap_refusal_bytes_unchanged` +
  `t_wave_cap_builds_past_8m` (a REAL 8.37 M-node lattice builds under the
  wave cap; refusal bytes on the default path proven string-identical).
- **Bit-compare matrix (3090, driver 591.86)**: 46 080 adversarial dual
  vectors across four boards (2/4-layer, multi-class catalogs, HARD+foreign
  scatter, armed xtalk, full-board windows), 38 645 claim counts ≥ 32768
  (u16 wrap boundary), 25 301 wrapping via-pair sums incl. exactly-65536,
  denormal-ish λ (tiny-NORMAL f32 — no subnormal-flush semantics asserted),
  pres at 1e9 scale. Dist-field BITS and extracted paths byte-equal CpuWave
  vs GpuWave — **0 mismatches**. Corpus size is self-audited in the test
  (shrinking it below 32 768 vectors fails the test).
- **Virgo memory proof, ACTUAL (ADV-15)**: t_arena_virgo_scale_alloc BOUND
  19 954 405 488 B on the 3090 — fixed board set 3.95 GB + full-board
  36 M-slot shard 4.18 GB + 7 typical 4 M shards + ballast to the FULL 6e8
  dist arena — ≤ the 21.6 GB WDDM line; sentinels verified on all 123
  buffers; 512 MiB d2d copy 763.8 GB/s (VRAM-resident, not demoted). Skip
  gate is probe-based (wgpu has no portable VRAM query): OOM/validation ⇒
  loud skip naming stage + bytes — CI on smaller boxes passes honestly.
- **DEFECT CAUGHT AND FIXED (the proof paid for itself)**: M1-wgsl's
  concatenated `via_base` needs 2.3 GB in ONE binding at Virgo C=4 — over
  the 2^31−1 `max_storage_buffer_binding_size` this adapter reports; a
  full-board Virgo window would have refused GPU routing. ADV-14's mandated
  "via_base split per class-direction" is now implemented (`via_dn`/`via_up`,
  bindings 11/26, each C·slots·8 ≤ 1.16 GB). Bit-identity re-proven after
  the split: 5/5 smoke gates + the 46 k matrix green.
- **HONESTY LEDGER (new entries)**:
  - Full ShardBufs currency is ≈ 116 B/slot at C=4 — 7.25× the 16 B/slot
    dist currency of the ADV-15 arithmetic. Worst-case all-8-shards-grown
    does NOT fit 24 GB (asserted in t_arena_virgo_budget_arithmetic so the
    caveat cannot rot). M2 must budget window growth with `shard_bytes`,
    not ARENA_BYTES_PER_SLOT; feeds the WAVE6 §5 arena_nodes Dave decision.
  - The §10 "50 B/node/round" traffic model undercounts real kernel traffic
    (measured below); GB/s figures are stated in the model currency for
    comparability and are conservative walls (via-base build + readbacks +
    host sort included).
- **Measured sweep numbers (PROVISIONAL until M4 tunes; production K=8
  Jacobi blocks)**: win-1M 1071 rounds-to-converge / 241 GB/s eff;
  win-4M 1672 / 284 GB/s; virgo-36M (3001×1201×10, C4) 3301 rounds /
  21.5 s / **278 GB/s eff** with 33.88 M nodes reached; k=1 vs k=8 field
  bits identical at 36 M (fixpoint theorem at scale). Corner-to-corner
  seeds make these diameter-bound worst cases.
- **M1 verify-gate scoreboard**:
  | gate | status |
  |---|---|
  | t_sweep_gpu_matches_cpu (fields+paths byte-equal, ≥32k vectors, counts ≥32768) | **GREEN** (this task, 3090) |
  | t_sweep_schedule_invariance | GREEN (M1-cpu; + device K-invariance smoke; + k1==k8 bits at 36 M this task) |
  | t_sweep_fixpoint_is_argmin | GREEN (M1-cpu) |
  | t_extract_absorption_refuses (+ device parity) | GREEN (M1-cpu / M1-wgsl) |
  | t_wide_u128_vs_rust (1e7 fuzz + 4d²=req² boundary) | GREEN (M1-wide) |
  | t_scan_matches_ctx_conflicts (committed boards, list equality) | GREEN (M1-scan; re-run this task 3/3) |
  | t_via_class_rule_matches_rgrid (named rgrid-equality gate) | **UNMEASURED/OWED** — rule text is mirrored (wave_cpu:209/wgsl via_step_class) and exercised by every multi-class matrix board, but the named grid-vs-backend equality test does not exist yet; assign to the remaining M1 close-out or M2 wiring |
  | 0 bit mismatches | **GREEN** (46 k-vector matrix + 5 smoke gates) |
  | sweep ≥ 400 GB/s effective on full-board slots | **RED** — measured 278 GB/s (conservative currency) at virgo-36M. The pre-committed <300 GB/s CUDA trigger is NOT tripped: the loss does not trace to dispatch/barrier overhead (≈0.3 % of round wall at 36 M) but to kernel traffic vs the 50 B model — the pre-registered remedy is the M2 workgroup-f64 tiling upgrade (probe PASSED and recorded in WaveGpuCaps) |
  | rounds-to-converge measured, production pattern | **GREEN/PROVISIONAL** (1071/1672/3301 — recorded above) |
  | scan ≤ 20 ms on synthetic Virgo SoA | **UNMEASURED** — structurally blocked in M1: the all-pairs kernel caps at 2^22 pairs (wall-time guard); a Virgo-scale SoA (~0.5 M merged segs) needs the bucketed broad phase, which is M2 scope per scan.rs module doc. Grade in M2 |
  | zero absorption-refusals on committed grids | **UNMEASURED** — needs the router-side statics adapter (M2) to feed committed-board rgrids through the wave engine; synthetic grids show refusals only where constructed (the 1e18-pen exhibit) |
  | big-grid: config-gated 64 M cap + Virgo memory proof (DECISION-GPU-FIRST) | **GREEN** — build_grid_capped seam + 8.37 M-node real build + 19.95 GB actual residency; flag-off 8 M cap byte-identical |
- **G-BIT**: default path untouched — rgrid change is a wrapper whose refusal
  bytes are string-equality-proven; all other code is crates/gpu (never
  constructed flag-off) + tests + example. Suites: dave-gpu gpu-feature
  17+3+1+3+1+1+5 green, CPU-config 17 green; dave-space 37+4+2 green;
  dave-router 38+2 green; dave-bench root_gate green; xtask lints green;
  workspace build clean.
- **Tests run (exact)**: `cargo test -p dave-space --test wave_cap`;
  `cargo test -p dave-gpu --lib`; `cargo test -p dave-gpu --features gpu`
  (all targets incl. `--test wave_bitcompare --test wave_biggrid` with
  `--nocapture` for the recorded numbers); `cargo test -p dave-gpu`;
  `cargo test -p dave-space`; `cargo test -p dave-router`;
  `cargo test -p dave-bench --test root_gate`; `cargo run -p dave-xtask --
  lints`; `cargo build` (workspace);
  `cargo run -p dave-gpu --release --features gpu --example wave_profile`.
- NOT run: full 21-board bench scoreboard (no route-path code changed; the
  rgrid wrapper is refusal-bytes-proven and router/bench suites green).

## 2026-07-18 — INTEGRATION GATE (M0/M1 tracks) — G-BIT PASS, gate report in M1-STATUS.md
Agent: W6 INTEGRATION GATE. Repo main at `ecc0de6` (no remote; local main is
latest; nothing to pull, no unmerged branches). **No fix commits needed — HEAD
unchanged.**

- **Build**: `cargo build --release` full workspace exit 0.
- **Suites (exact invocations, all green)**: `cargo test -p dave-gpu` 20/20
  (17 lib + 3 scan_ctx); `cargo test -p dave-gpu --features gpu` 31/31 on the
  RTX 3090 (17 lib + 3 gpu_bits + 1 pipeline_gpu + 3 scan_ctx + 1
  wave_biggrid + 1 wave_bitcompare + 5 wave_gpu_smoke — every BUILD-LOG t_*
  GPU gate re-ran by name); `cargo test -p dave-run` 15/15;
  `cargo test -p dave-fabgate` 10/10; `cargo test -p dave-space` 43/43;
  `cargo test -p dave-router` 40/40; `cargo test -p dave-xtask` 13/13;
  `cargo test -p dave-bench --lib` (0 declared) + `--test root_gate` 2/2;
  `cargo run -p dave-xtask -- ci` all gates green (fab-ready gate included).
- **G-BIT (the check): PASS.** `cargo run -p dave-bench --bin dave-bench
  --release -- --seed 42 --determinism`, full 21-board leg, exit 0.
  Field-level compare vs `HEAD:bench/scoreboard.json` (content unchanged since
  `fb0ab91` = the pre-wave6 baseline): 21/21 routing hashes identical; every
  verdict/gate/completion/DRC/opens/gap/via/wirelength/LB column identical;
  only wall_ms churned (16 rows). BENCH.md diff walls-only. Both files
  restored to committed bytes. No bisect needed — zero hash movement across
  all five M1 + three M0 landings.
- **M1-STATUS.md written** (per-task table, verify-gate scoreboard 9 GREEN /
  1 RED (sweep GB/s, remedy pre-registered) / 3 UNMEASURED (M2-scoped),
  G-BIT verdict, M2 needs). M0d remains PARTIAL/OPEN — the only non-complete
  M0/M1 line; it blocks M4, not M2. Untracked peer files left as found
  (root WAVE6.md copy, tools/ingest.py, boards/mini.kicad_prl).
