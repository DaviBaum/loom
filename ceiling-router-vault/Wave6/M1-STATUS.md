# M1-STATUS — Wave-6 M0/M1 integration gate

Author: W6 INTEGRATION GATE agent, 2026-07-18. Repo: `C:/Users/Davi/loom/dave`,
main at `ecc0de6` (no remote — local main is the branch of record; no unmerged
task branches existed at gate time; all five M1 tracks + three M0 tracks landed
directly on main in dependency order).

## 1. Per-task status

| task | commit | status | notes |
|---|---|---|---|
| M0a — surface `RouteStats::notes` | `38e06af` | **COMPLETE** | UNDECIDED line derives from the actual cause; `t_grid_refusal_reason_surfaced` green; stage-5 resume byte-identical on the refusal path |
| M0b — fabgate stage 6 + scorecard | `3131923` | **COMPLETE** | full 21-board `--fabgate` leg measured (7 Pass / 9 Fail / 1 Unavailable); fab-ready regression gate in `xtask ci`, baseline blessed; kicad-cli citation jitter documented in BUILD-LOG (verdict channel stable) |
| M0c — vacuity check | `38e06af` | **COMPLETE** | `t_vacuous_board_refused` green; branch dormant on all committed boards |
| M0d — M-B0 gauntlet baseline completion | (bench work, no code) | **PARTIAL — OPEN** | virgo + sodimm-ddr5 re-ingested with clamped tool, smoke PASS; omega route was started but returned no verdict (agent forced return; no dave.exe alive at gate time — the run is dead, not in flight); owed: omega verdict, lpddr4 clean solo, rdimm-ddr4 + zynq-dft ≥ 3600 s runs + routed-DRC, virgo/sodimm re-baseline routes. **M4 blocker, not an M2 blocker** (M4 grades against these denominators) |
| M1 — wide.rs u128 limb library | `d1d011a` | **COMPLETE** | 10⁷ fuzz + `4d² = req²` boundary families green |
| M1 — exact conflict scan + ADV-05 + mt twin | `21e8a0f` | **COMPLETE** | list equality vs `ctx::conflicts` on all 21 committed boards; ctx via↔seg seen-key shadow bug-compatibility pinned both directions |
| M1 — WaveBackend seam + CpuWave | `5fbbdc7` | **COMPLETE** | fixpoint/schedule-invariance/absorption gates green; `pack_windows` pinned; xtalk fold-into-axis-cost deviation documented (CpuWave≡GpuWave is the law) |
| M1 — GpuWave + WGSL kernels | `bf07f19` | **COMPLETE** | 5 smoke gates green on RTX 3090; ADV-09 probes recorded (SHADER_F64, SHADER_INT64, f64-min, workgroup-f64 all present/PASS) |
| M1 — bit-compare matrix + big-grid answer | `ecc0de6` | **COMPLETE** | 46 080-vector matrix, 0 mismatches; Virgo 19.95 GB actual residency proof; ADV-14 via_base class-direction split defect caught and fixed; `build_grid_capped` seam, flag-off 8 M cap untouched |

## 2. Integration-gate evidence (this agent, 2026-07-18, RTX 3090 box)

- `cargo build --release` full workspace: **exit 0**.
- `cargo test -p dave-gpu` (CPU config): 17 lib + 3 scan_ctx = **20/20 green**.
- `cargo test -p dave-gpu --features gpu`: 17 lib + 3 gpu_bits + 1 pipeline_gpu
  + 3 scan_ctx + 1 wave_biggrid (`t_arena_virgo_scale_alloc`) + 1
  wave_bitcompare (`t_sweep_gpu_matches_cpu`) + 5 wave_gpu_smoke = **31/31
  green** (every BUILD-LOG t_* GPU gate re-run and named in the log).
- `cargo test -p dave-run`: 7 unit + 5 CLI + 3 fabgate_e2e = **15/15 green**
  (incl. `t_grid_refusal_reason_surfaced`, `t_vacuous_board_refused`,
  `t_fabgate_mini_rules_gap`, `t_fabgate_determinism`).
- `cargo test -p dave-fabgate`: **10/10 green**.
- `cargo test -p dave-space`: 37 + 4 + 2 wave_cap = **43/43 green** (incl.
  `t_flag_off_cap_refusal_bytes_unchanged`, `t_wave_cap_builds_past_8m`).
- `cargo test -p dave-router`: 38 + 2 = **40/40 green**.
- `cargo test -p dave-xtask`: 2 + 11 = **13/13 green** (incl.
  `t_fabready_gate_planted`, `t_fabready_bless_honest`).
- `cargo test -p dave-bench --lib` (0 unit tests declared) +
  `--test root_gate`: **2/2 green**. (Heavier bench integration targets route
  full boards and are exercised by the scoreboard leg below, not re-run as
  cargo tests — stated per build discipline.)
- `cargo run -p dave-xtask -- ci`: **all gates green** (text gates + fab-ready
  regression gate).

## 3. G-BIT verdict: **PASS (flag-off bit-identical to the pre-wave6 baseline)**

Procedure (the committed-board scoreboard hash comparison of record):
`cargo run -p dave-bench --bin dave-bench --release -- --seed 42 --determinism`
on main at `ecc0de6`, full 21-board leg, **exit 0** — in-process same-seed
re-route hash compare AND emitted-artifact byte-compare passed on every board
(`det ok` column, no NONDETERMINISM/GPU-DIVERGENCE error). Then a field-level
comparator (scratchpad `gbit_compare.py`) diffed the regenerated
`bench/scoreboard.json` against `git show HEAD:bench/scoreboard.json`, whose
last content change is `fb0ab91` (wave-5 fix-r1) — i.e. the committed baseline
IS the pre-wave6 scoreboard:

- **21/21 routing hashes identical** (mini `627693c1a9877fc7` …
  z90cert `2fb2b1e7ab8a5bd1` — full list in the comparator output).
- gate / green / completion_pct / drc_violations / drc_by_kind / opens /
  gap_pct / via_count / wirelength_mm / lb_mm / certificates / certified /
  deterministic / w_source: **identical on every board**; top-level seed /
  determinism_checked / errors identical.
- Only churn: `wall_ms` on 16 rows (clock telemetry — the allowed channel);
  BENCH.md diff is the same wall column only. Both files restored to committed
  bytes (`git checkout --`), per the M0a precedent (timing noise is never
  committed).
- No `fab` field leaked into default rows (fabgate leg not run — default path).

No bisect needed: zero hash movement, so no wave-6 commit broke bit-identity.
All GREEN stay GREEN; choke3/choke5/choke2l/z90cert stay CERTIFIED with their
committed certificate text re-emitted verbatim.

## 4. M1 verify-gate scoreboard

| gate | verdict | evidence |
|---|---|---|
| `t_sweep_gpu_matches_cpu` (fields + paths byte-equal, ≥ 32 k adversarial vectors, counts ≥ 32768) | **GREEN** | re-run this gate on the 3090; corpus size self-audited in-test |
| `t_sweep_schedule_invariance` | **GREEN** | re-run; + device K-invariance smoke + k1==k8 bits at 36 M (ecc0de6) |
| `t_sweep_fixpoint_is_argmin` | **GREEN** | re-run |
| `t_extract_absorption_refuses` (+ GPU parity) | **GREEN** | re-run (CPU + `t_wave_gpu_absorption_refusal_parity`) |
| `t_wide_u128_vs_rust` (10⁷ fuzz + `4d² = req²` boundary) | **GREEN** | re-run |
| `t_scan_matches_ctx_conflicts` (list equality, every committed board) | **GREEN** | re-run (all 21 boards) |
| `t_via_class_rule_matches_rgrid` | **UNMEASURED / OWED** | named test does not exist; rule text mirrored (wave_cpu.rs / via_step_class WGSL) and exercised by every multi-class matrix board, but the named grid-vs-backend equality gate must land in M2 wiring (assigned below) |
| 0 bit mismatches | **GREEN** | 46 k-vector matrix + 5 smoke gates, 0 mismatches, re-confirmed |
| sweep ≥ 400 GB/s effective on full-board slots | **RED** | measured 278 GB/s eff at virgo-36M (conservative model currency; via-base build + readbacks + host sort included). Pre-committed < 300 GB/s CUDA trigger NOT tripped: loss traces to kernel traffic vs the 50 B/node/round model (§10), not dispatch/barrier overhead (≈ 0.3 % of round wall). Pre-registered remedy = M2 workgroup-f64 tiling (probe PASSED, recorded in `WaveGpuCaps`) |
| rounds-to-converge measured, production sweep pattern | **GREEN / PROVISIONAL** | 1071 (win-1M) / 1672 (win-4M) / 3301 (virgo-36M) — corner-to-corner seeds, diameter-bound worst cases; PROVISIONAL until M4 tunes |
| scan ≤ 20 ms on synthetic Virgo SoA | **UNMEASURED** | structurally blocked in M1: all-pairs kernel caps at 2²² pairs; Virgo-scale SoA needs the bucketed broad phase (M2 scope per scan.rs module doc). Grade in M2 |
| zero absorption-refusals on committed grids | **UNMEASURED** | needs the M2 router-side statics adapter to feed committed-board rgrids through the wave engine |
| big-grid: config-gated 64 M cap + Virgo memory proof (DECISION-GPU-FIRST) | **GREEN** | `build_grid_capped` seam; real 8.37 M-node build under the wave cap; 19 954 405 488 B actual residency bound on 24 GB (≤ WDDM 21.6 GB line), 123 buffers sentinel-verified |

Summary: 9 GREEN (1 of them PROVISIONAL pending M4 tuning), 1 RED (perf;
pre-registered remedy, CUDA trigger not tripped), 3 UNMEASURED (all
structurally M2-scoped; one of them is the owed named test
`t_via_class_rule_matches_rgrid`). Zero honesty-law violations found: every
refusal path re-exercised carries its real reason.

## 5. What M2 needs (in dependency order)

1. **The seam unification** — wave.rs SoA/`ConflictRec` currency vs scan.rs
   `UnitSoA`/`MergedSoA`: both crates-internal with no committed consumer;
   `negotiate_wave` must pick ONE currency at the seam (BUILD-LOG 5fbbdc7 note).
2. **Router-side statics adapter** (`crates/router/src/wave.rs`,
   `RouteConfig::wave: Option<WaveConfig>` default None, 3-line dispatch at
   negotiate.rs:117) — unlocks TWO stalled M1 gates: zero-absorption-refusals
   on committed grids and `t_via_class_rule_matches_rgrid` (land the named
   test here, first thing, before behavior diverges).
3. **Bucketed broad phase** for the exact scan (scan.wgsl M2 leg) — unlocks
   the ≤ 20 ms Virgo scan gate; the CPU merged-pair narrow phase is already
   list-equal to ctx.
4. **Workgroup-f64 tiling upgrade** — the pre-registered remedy for the
   278 GB/s RED; probes PASS on the 3090 and are recorded in `WaveGpuCaps`.
5. **Window-growth budgeting in `shard_bytes`, NOT `ARENA_BYTES_PER_SLOT`** —
   full ShardBufs currency is ≈ 116 B/slot at C=4 (7.25× the 16 B/slot dist
   currency); worst-case all-8-shards-grown does NOT fit 24 GB
   (`t_arena_virgo_budget_arithmetic` pins the caveat). Feeds the WAVE6 §5
   `arena_nodes` **Dave decision** (escalation point, ADV-15).
6. **Mandatory M2 amendments** (WAVE6 §M2, adversary text wins): ADV-13
   window-miss escalation ladder (only CPU full-graph search may declare
   static); ADV-10 all accept-deciding scans pinned to CPU `ctx::conflicts`;
   ADV-06 diversified victims in singleton sub-waves; ADV §4.2.1 incremental
   per-net realize cache; `arena_nodes = 6e8` never VRAM-adaptive; GK batch
   only when `xtalk.is_none()` (ADV-16); rayon rgrid build gated on
   `wave.is_some()` (ADV-08).
7. **Gates**: G1 = the G-BIT bench compare (this document §3 is the
   procedure of record); G5 flag-on quality (GREEN stays GREEN, gap ≤ +2 pts,
   iters ≤ 1.5×); G5b zero window-miss static-failure reports. Flag-on hash
   re-baselines are explicit `--bless`-pattern commits.
8. **Not M2's but blocking M4**: M0d baseline completion (omega, lpddr4,
   rdimm-ddr4, zynq-dft, virgo, sodimm re-baselines with full-pipeline
   denominators) — resume per the M0d BUILD-LOG entry.

## 6. Housekeeping (untracked working-tree files, left as found)

`WAVE6.md` (root — vault copy), `tools/ingest.py` + `__pycache__` (M0d's
ingest tool; M0d owns committing it), `boards/mini.kicad_prl` (kicad-cli DRC
side-effect file). None are on any build or test path; none committed by this
gate.
