# M0 skeleton design (SYNTHESIZED)

#M0 #law-traceability #law-checker #law-numerics #law-disk-invariant #law-stopping

Date: 2026-07-11. Judge/synthesis of the three independent M0 proposals. Sources read in full: the 462-line directive, `launch-prompt.txt`, [[Home]], [[Reference/Agent Protocol]], [[Sessions/2026-07-11 Campaign kickoff]], [[Design Notes/M0 proposal — laws-first]], [[Design Notes/M0 proposal — production-first]], [[Design Notes/M0 proposal — spec-fidelity-first]].

**This note is the builder's blueprint** — build M0 from it plus the directive alone (§15.2 test); copy it to repo `docs/design/m0-skeleton.md`. Everything binding is here, not in the proposals.

## 0. Verdict

Scoring (weights: mechanical laws 4 > letter fidelity 3 > production 2 > simplicity 1): **laws-first wins** (84.5) over spec-fidelity-first (83.5) and production-first (80.5) — strongest mechanical Laws 2/3/5 (whitelist = Cargo fact incl. external deps; snap/seed/log structurally absent from the checker's closure; `Nm(i64)` with no `From<f64>`; un-`?`-able `Unknown`). Its 33-crate graph over-builds; synthesis trims to 22 losing no structural fact. Grafts — production-first: Cargo.lock + `--locked`, `include_str!` embedding, standalone checker binary, `disallowed-types`, `covering_test` flag column, packaging constraints, eframe at M0, `--fast` DX. Spec-fidelity-first: letter-exact seed derivation, T-\* bijection, live Appendix-C matrix + trace gate, D-007 reservation, hash-pin live at M0, APRON-is-a-Rules-field, no fake typed stubs, `run_manifest/1`, `warn_degraded(clause)`, floats banned from canonical forms.

## 1. Repo, git, toolchain

- `git init -b main` at `C:\Users\Davi\loom\ceiling-router`. Commits: `M0: <module>: <what>` + test names, one logical change each.
- `.gitignore`: `/target`, `/artifacts`, `*.pdb`, `dist/`.
- `.gitattributes`: `* text=auto eol=lf`; explicit `*.rs *.toml *.md *.json text eol=lf`; `*.cmd *.bat *.ps1 text eol=crlf`; `*.kicad_pcb *.brd *.dsn *.ses *.gbr -text` (round-trip byte fidelity never fights git); `*.png binary`. Writers emit `\n`, UTF-8 no BOM; never create repo files via PowerShell redirection.
- `Cargo.lock` committed; CI runs `--locked`.
- `rust-toolchain.toml`: exact current stable `x.y.z` (builder records verbatim; floor 1.86 for `next_up/next_down`), components rustfmt+clippy+llvm-tools-preview, target `x86_64-pc-windows-msvc`. Bumps only at milestone closes via D-entry.
- Workspace: edition 2024, resolver 3, `publish = false` everywhere, `license = "LicenseRef-Proprietary"`, version 0.1.0.
- Profiles: release `lto = "thin"`, `codegen-units = 1`; `[profile.dev.package."*"] opt-level = 2`; panic = unwind (CLI `catch_unwind` → exit 4).

## 2. Crate graph (22 members) — Law 2 as a Cargo fact

One crate per Part VI module plus a two-crate substrate split along the Law-2 line. Package names `ceiling-<name>`, dirs `crates/<name>`. Every lib.rs/module file opens `//! Implements: Part VI §… / Part XII <path>` (lint-enforced).

**Checker-visible substrate** (the ONLY internal crates `ceiling-checker` may reach):

| Crate | Contents |
|---|---|
| `ceiling-core` | `geom` (Nm/Nm2/Pt/Seg/Arc/Polyline/Polygon/Band, `Enc{lo,hi}`; §4.1), `exact` (§6.1; stubs M0, real M1), `tolerances` (§7.3), `ids` (§3.2: blake2b `Id`, `Ord`), `error` (§3.3), `model` (§4.2–4.4: Board/Stackup/ClearanceTable/ViaCatalog/Net/PhysicsSignature/PhysicsBox/Routing/Certificate types, serde) |
| `ceiling-fits` | `fits`, `fits_generated`, `kernel` (§6.3/§2.9) — pure read-only evaluators, split from Stage-0 compile so the checker imports evaluation, never compilation |
| `ceiling-io-kicad` | `kicad`, `defaults` (§4.5/§6.2) — parse/emit (M1) |

**Deliberately absent from the checker's closure** (recorded in D-005): `snap` (the checker measures, never snaps), `seed` (structurally no RNG), `log` (I3 — verdict to stdout only), `artifacts`/jsonschema (checker deserializes routing/certificate JSON via serde on `core::model` types; its validation IS geometric measurement).

**Router substrate**: `ceiling-run` = `snap` (§7.2, the one sanctioned float→int crossing; real at M0), `seed` (§3.2; real), `log` (§3.4; real), `artifacts` (§4.6 validate/write_artifact/read_artifact + `RunCtx` + run_id; real). Part XII homes snap/log under `core/` and schemas under `io/` — deviation recorded: Law-2 structural absence outweighs path fidelity.

**Module crates** (stubs at M0: header + Appendix E surface verbatim as doc comments + lib fn returning `Unknown("not implemented: <module>; lands at M<k>")`): physics, homotopy, transport, persist, sketch, master, pricing, fiber, realize, certify, checker (+ bin `ceiling-checker`; ≤900 physical lines all-in), level2, formats (dsn/ses/gerber_x2/excellon/eagle in ONE crate — per-format crates buy nothing under D-026), cli (bin `ceiling`; real at M0: flags, pipeline orchestrator, report), gui (eframe window, real), gpu (FloatBatch trait + CpuBackend real; `gpu` feature default-off), fixtures (gen_* bins stubbed; `data/noop.kicad_pcb` committed), xtask. Module files per Part XII — see tree.

No `bench` crate (`ceiling bench` is a CLI subcommand per Appendix H; `bench/report/`, `bench/user/` are output dirs). No `pipeline` crate: Part V orchestration lives in `ceiling-cli::pipeline` — master and fiber never import each other; Stage-3↔4 exchange travels as `core::model` types.

### File tree

```
ceiling-router/
  Cargo.toml  Cargo.lock  rust-toolchain.toml  rustfmt.toml  clippy.toml  deny.toml
  .gitignore  .gitattributes  LICENSE  README.md  STATE.md  DECISIONS.md  GAPS.md
  .github/workflows/ci.yml          # logic-free: windows-latest, run `cargo xtask ci`
  ci/{deps.toml, pins.toml, lint_allow.toml, coverage.toml}
  xtask/src/{main,lints,gates,determinism,coverage,names}.rs
  crates/
    core/src/{lib,geom,exact,tolerances,ids,error,model}.rs
    run/src/{lib,snap,seed,log,artifacts}.rs
    io-kicad/src/{lib,kicad,defaults}.rs
    fits/src/{lib,fits,fits_generated,kernel}.rs
    physics/src/{lib,compile,calibrate}.rs
    homotopy/src/{lib,spine,words,constants}.rs
    transport/src/{lib,grid,gk,duals,farkas}.rs
    persist/src/{lib,persist}.rs
    sketch/src/{lib,buckets,layers,pool}.rs
    master/src/{lib,lp,rows,chain_dag,benders}.rs
    pricing/src/{lib,lift,dijkstra,steiner,branch}.rs
    fiber/src/{lib,funnel,solve,cones}.rs
    realize/src/{lib,positions,arcs,steiner_y,aprons,diffpair,emit}.rs
    certify/src/{lib,assemble,repairs,report}.rs
    checker/{src/{lib,check,verify_cert}.rs, src/bin/ceiling-checker.rs, tests/}   # <=900 physical lines TOTAL
    level2/src/{lib,interval,triangulations,ser}.rs
    formats/src/{lib,dsn,ses,gerber_x2,excellon,eagle}.rs
    cli/{src/{main,flags,pipeline,report}.rs, tests/{t_determinism,t_exit_codes,t_flag_table,t_report_skeleton}.rs}
    gui/src/main.rs                  # bin ceiling-gui
    gpu/src/{lib,cpu}.rs             # feature "gpu" declared, empty until M3
    fixtures/{src/lib.rs, src/bin/gen_*.rs, data/noop.kicad_pcb}
  bench/{report/, user/}
  docs/design/{m0-skeleton.md, api-map.md}
  docs/traceability.md               # Appendix C verbatim + STATUS column (planned/landed)
  docs/schemas/{log_event.json, stage_result.json, run_manifest.json}
  docs/perf/README.md
  scripts/install-hooks.ps1
  artifacts/                         # gitignored
```

### ci/deps.toml — whitelist rows for EVERY crate (D-006)

`cargo xtask deps` computes each crate's workspace+external dependency closure from `cargo metadata` and diffs against `ci/deps.toml`; editing `deps.toml` requires a same-commit D-entry. Load-bearing rows:

- `checker` → internal `{core, fits, io-kicad}`; external allowlist `{serde, serde_json, thiserror, blake2}` (blake2 via `core::ids`); jsonschema/rand/sha2 forbidden.
- `gui` → `{core, run, io-kicad}` — override 3 "no side-channels" as a dependency fact.
- `gpu` → `{core}` — float side only (§7.1).
- `master` ↮ `fiber` (Benders rows travel as `core::model::Row`).
- `core` is a leaf; `run` → `{core}`.

## 3. Law 3 as types (D-013/014/015)

- `Nm(i64)`, `Nm2(i128)`, `MilliKelvin`, `MicroAmp`, `MilliOhm` newtypes in `core::geom`. **No float constructor exists for any geometry type anywhere.** The only float→int constructor in the workspace is `ceiling_run::snap::snap(f64) -> Nm` / `snap_pt` (round-half-even per §7.2, tested on ties/negatives/±0.5-ULP). `Nm::as_f64()` exists (float side may read).
- Clippy `cast_possible_truncation/cast_sign_loss/cast_precision_loss = deny` workspace-wide; the single scoped `#[allow]` lives in `run::snap` with clause comment. Widening casts stay legal. `as_conversions` rejected as over-broad.
- `clippy::float_arithmetic = deny` crate-level in `core::exact`, scoped `#[allow]` only in its enclosure module. `float_cmp = deny` workspace-wide.
- `Enc { lo: f64, hi: f64 }` in `core::geom`; every op rounds outward via `next_down/next_up`. Interval crates rejected (Q29); transcendental enclosures are an M5 design note.
- `in_circle` exceeds i128 (nm⁴ terms): hand-rolled two-limb i256 in `core::exact`, `num-bigint` dev-dep oracle — direction fixed now, confirmed by M1's design note (D-015). `COORD_ABS_MAX_NM = Nm(1 << 40)` ingest guard → InputError (reject, never overflow).
- `verify_after_snap(obj, rows) -> SnapVerdict` = typed stub over `core::model::Row` (real at M4).

## 4. Determinism structural (D-011/012, D-009)

- `clippy.toml`: `disallowed-types = [HashMap, HashSet]` → BTreeMap/BTreeSet everywhere (build error; §3.2 sorted iteration + R10). `allow-unwrap-in-tests`, `allow-expect-in-tests` = true.
- xtask bans in non-test code: `thread_rng`, `from_entropy`, `SystemTime::now`/`Instant::now` outside `run::log`/bench, RNG construction (`from_seed`/`seed_from_u64`) outside `run::seed`.
- **Seed tree, §3.2 letter-exact**: stream seed = `sha256(le64(cli_seed) || module_name_utf8)` (no separator — le64 is fixed-width) → `ChaCha12Rng::from_seed(digest)`. `ModuleName` closed enum. Sub-streams `…|| le64(task_id)` for parallel reduce (Part X, sorted-order). ChaCha12 over ChaCha20: value-stable, faster; StdRng rejected — algorithm explicitly version-unstable, exactly the drift §3.2 forbids.
- **Ids**: `content_hash = blake2b-256` over canonical bytes = compact JSON, BTreeMap-sorted keys, **integers only — floats banned from canonical forms** (asserted; ids hash identity, never cached costs). `Id` = 32-byte newtype, hex Display, `Ord`.
- **run_id** = `content_hash(board_bytes_hash || canonical_flag_table || le64(seed))`. No clocks in any artifact path or body (timestamps live only in log telemetry). Identical inputs target the same dir.
- **T-DETERMINISM comparison policy (D-009; resolves the §3.2-vs-§3.4 self-conflict; reported to Dave per §0.4)**: all `artifacts/<run>/**/*.json` and `report.md` byte-identical, EXCEPT `log.jsonl` masked on exactly `ts_ms`, `wall_ms`, `rss_bytes` (event `seq` + order still byte-checked) and report RESOURCES masked. Masking list in one place: `xtask/src/determinism.rs`. Same-host gate. Rationale: §3.4/Appendix I mandate wall/RSS telemetry; §3.2's byte-compare governs decision artifacts (more-specific-clause rule). Strict-bytes variant (ts/rss to a volatile side file) pre-recorded if Dave prefers.

## 5. Tolerances (`core::tolerances`, constants only, no code — E.1 letter)

Every `pub const` doc comment MUST contain `Consumed by: <clause>` and `Safe direction: <text>` lines — xtask tolerance-doc gate fails otherwise ("a tolerance with no safe direction is a design bug", mechanized). Table (values per §7.3/§7.4; int-side `Nm`, relative `f64`):

| Const | Value | Safe direction (shipped verbatim in doc) |
|---|---|---|
| `TOL_OUTLINE_NM` | Nm(1000) | Gaps beyond tol → InputError, never bridged; §7.4 jitter grows OBSTACLES only |
| `SNAP_GUARD_NM` | Nm(2) | Pre-tightens float rows: forfeits optimality only, never legality |
| `TOL_SAG_NM` | Nm(500) | Checker debits clearance by exactly this — can only falsely reject; the one sanctioned transfer |
| `TOL_ARC_RAD` | 1e-4 | Chord ⊂ hull(arc): consumption/separation monotone under replacement (§6.11.3) |
| `TOL_ROW` | Nm(1) | Ordering-only: rows are exact; affects which row enters first, never validity |
| `TOL_PRICE` | 1e-9 rel | Early pricing stop weakens LB tightness, never LB validity |
| `TOL_FIBER` | 1e-8 | Convergence declaration only; exact re-separation is the safety net |
| `EPS_GK` | 0.08 | LB tightness only; LB stays valid at any eps (CLI-overridable) |
| `EPS_OPT` | 1e-3 | Requested reporting gap only (CLI-overridable) |
| `L2_DEPTH_MAX` | 40 | Exhaustion → Unknown, never a wrong verdict |
| `PERTURB_REL` | 1e-7 | Degeneracy → interval prices, never points |
| `FRONTIER_MAX` | 5_000_000 | Overflow → escalate ε and REPORT; never silent drops (§7.4) |
| `GRID_R_PITCH_FACTOR` / `GRID_R_DIAG_DIVISOR` | 2 / 400 | LB tightness only; `fn grid_r_max` lives in transport (M3) — crate stays code-free |
| `COORD_ABS_MAX_NM` | Nm(1<<40) | InputError rather than exact-predicate overflow risk (new guard, D-015) |

`APRON_LEN_MAX` is a **Rules field** (§4.2), not a tolerance — lands with rules ingestion; exclusion recorded so it is never "discovered missing" (D-039). `POOL_INIT = 3` is §6.7's advisory knob → `ceiling-sketch` with provenance comment. CLI `--eps-gk`/`--eps-opt` defaults reference these consts; a test asserts clap defaults == consts.

## 6. Error taxonomy (`core::error`) + exit codes (D-008)

```rust
pub enum Fail {                                  // four error channels (thiserror)
    Input(InputError),                           // file, offset, 2-line excerpt, nearest supported alternative
    ModelBoundary { request: String, reserved_interface: &'static str },
    OpenProblem { gap_id: GapId },               // GapId enum; xtask cross-checks GAPS.md
    Internal(InternalError),                     // constructor REQUIRES ReproDump written to artifacts/repro/<run_id>/; always fatal
}
pub enum Outcome<T> { Decided(T), Unknown { reason: String, budget_spent: String, retry_hint: String } }
// decision procedures: fn decide(..) -> Result<Outcome<T>, Fail>
```

`Unknown` lives in the Ok channel, implements neither `Error` nor `From` into `Fail` — `?` structurally cannot launder it (Law 5 as a type). Exit map (single `exit_code()` fn, tested): Routed 0; CertifiedInfeasible 1; `Input` + `ModelBoundary` 2 (unsupported-input flavor; report names the reserved interface); `Unknown` + `OpenProblem` 3 (honest stopping is undecided, not a bug; gap_id named); `Internal` + caught panic 4. Stubs return `Unknown{reason:"not implemented: <module> (Part VI §x); lands at M<k>"}` → exit 3 — five channels stay five. Clippy `todo/unimplemented/panic/unwrap_used/expect_used/dbg_macro = deny` (a panicking stub cannot compile); `main` wraps in `catch_unwind` → exit 4 + repro note. `unsafe_code = deny` workspace-wide, any allow needs a D-entry (xtask counts); `print_stdout/print_stderr = deny` outside cli/checker/xtask.

## 7. Logging (`run::log`) (D-010)

Hand-rolled JSONL (~150 lines), NOT `tracing` (its JSON envelope fights the committed schema; revisit only if spans appear). Event: `{schema:"log_event/1", run_id, seq (per-run monotonic u64), ts_ms, module, kind, fields, rss_bytes?}`. Typed `EventKind` enum (`#[serde(tag="kind")]`): stage transitions, row/column counts, bound updates, certificate emissions, `warning_degraded` with schema-REQUIRED `authorized_by: "§…"` — `warn_degraded(clause, ..)` is the only degraded-path logger (§3.3 made structural). Writer validates every event in debug builds + a test instantiates EVERY EventKind variant, writes, re-reads, validates (schema↔enum lockstep); reader `read_log()` validates every line always (GUI/T-DETERMINISM/tools use only it). RSS via `windows-sys` `GetProcessMemoryInfo` (narrow features). Schema committed AND `include_str!`-embedded; meta-test asserts embedded == committed.

## 8. Schemas and artifacts at M0 (D-037/038)

Committed at M0: `log_event/1`; `stage_result/1` (`{schema, stage, verdict:"unknown", reason, seed_fingerprint}`); `run_manifest/1` (`{schema, run_id, seed, board_sha, flags:[{name,value,default,overridden}], toolchain, seed_streams:{module: first_u64}}`). Remaining §4.6 schemas land with their owning stages, additive-only — committing guessed schemas now would freeze drafts and force major bumps (same no-fake-freezes logic as Appendix E types). `run::artifacts` implements E.2 now: `validate(kind, payload)` (compiled jsonschema, embedded), `write_artifact` → `artifacts/<run_id>/<stage>/<kind>.json` validate-on-write, `read_artifact` validate-on-read; canonical writing: compact JSON, BTreeMap keys, `\n`-terminated. `RunCtx` lives here.

## 9. CI: `cargo xtask ci` (gate of record, D-031/029/030/032)

Repo is local-only; `cargo xtask ci` is authoritative everywhere. `.github/workflows/ci.yml` committed, logic-free (windows-latest, toolchain from `rust-toolchain.toml`, rust-cache, `cargo xtask ci`) — remote adoption is one push, zero drift; no Linux job (target is Windows x64; eol hazards killed by .gitattributes). `--fast` = stages 1–5 for inner loop; `scripts/install-hooks.ps1` optional pre-push. Ordered stages, fail-fast, cheap-first:

1. `cargo fmt --all --check`.
2. **Text gates** (xtask, <1 s, each unit-tested against planted violations — a lint never seen failing is not a gate):
   - *header lint*: every lib.rs/module file opens `//!` containing `Implements:` + `§`.
   - *tolerance-doc gate*: every `pub const` in `core::tolerances` carries `Consumed by:` + `Safe direction:`.
   - *tolerance-literal lint* (syn AST): in non-test code of feasibility-path crates (all except gui/gpu/cli/formats): flag negative-exponent float literals, numeric literals compared against float-typed expressions, and `f64::EPSILON`, outside `core/tolerances.rs`. Advisory crates get the negative-exponent + EPSILON set.
   - *snap-policy lint*: grep flags `.round()/.floor()/.ceil()/.trunc()/round_ties_even` and `allow(clippy::cast_` outside `run/snap.rs`. (Backbone: the clippy cast-deny matrix; third tripwire: no `From<f64>`.)
   - *ASSUMES_GAP grep*: `ASSUMES_GAP(` outside tests fails (§2.14).
   - *gap-id cross-check*: every `GapId::` variant and `OpenProblem` raise-site id exists in GAPS.md (§7.6).
   - *checker line gate* (T-CHECK-SIZE): **physical lines** of all `.rs` under `crates/checker` incl. tests ≤ 900; rustfmt default `max_width` prevents gaming (D-028).
   - *LINT-ALLOW discipline*: escapes are `// LINT-ALLOW(<lint>): <clause>` or `ci/lint_allow.toml` entries; no clause reference = fail; all escapes counted and printed.
   - *pins gate*: `ci/pins.toml` maps test fn → blake2b(body); **live at M0 pinning `t_determinism`**; T-BOWTIE inherits at M5; pinned-body change without same-commit DECISIONS.md edit fails (R15).
   - *trace gate*: `docs/traceability.md` parses; every `/// Implements:` tag names a known clause; every `landed` row has its test via the T-\* bijection.
3. `cargo xtask deps` — whitelist closure check (§2).
4. `cargo clippy --workspace --all-targets --locked -- -D warnings`.
5. `cargo test --workspace --locked`.
6. `xtask determinism` — double no-op run + D-009 comparison (also lives as `t_determinism` integration test).
7. Schema sanity: every `docs/schemas/*.json` compiles as a valid JSON Schema; embedded == committed.
8. Coverage: `cargo llvm-cov` (Windows-native; tarpaulin rejected — Linux-only). `ci/coverage.toml` MUST list every workspace crate as `enforced = 85` | `pending = "M<k>"` | `exempt = "<justification>"` — an unlisted crate fails CI. M0 enforced: `core`, `run`, `cli`; pending crates carry their owning milestone (io-kicad/fixtures M1 … level2 M7, formats M8); exempt: gui ("UI shell; outside §8.1's coverage set"), xtask ("tooling"). Ratchet flips crates to enforced at milestone close; solver-loop carve-out per §8.1 in toml comments.
9. `cargo deny check licenses` (allowlist MIT/Apache-2.0/BSD/ISC/Zlib; copyleft denied — commercial product).
10. `cargo check -p ceiling-gpu --features gpu` (seam compiles; trivial until M3).

**T-\* name bijection (D-030)**: `T-BOWTIE` ⇄ `t_bowtie` (lowercase, `-`→`_`), implemented once in `xtask::names`; verbatim directive names appear in `docs/traceability.md` (Appendix C seeded verbatim + STATUS column, `planned` at M0), test doc comments (`/// Test: T-DETERMINISM (§3.2)`), and CI output.

## 10. No-op pipeline and T-DETERMINISM (D-040)

`ceiling route crates/fixtures/data/noop.kicad_pcb --seed 0 --out DIR` runs the REAL skeleton:

1. Read board as opaque bytes (parse is M1) → `board_sha`; derive run_id; create `artifacts/<run_id>/stage{0..5}/`.
2. Open log; emit `run_start` with full flag echo.
3. Stages 0..=5: each stub reads its predecessor's artifact **through the validating reader**, draws one u64 from ITS OWN module stream, writes validated `stage_result/1` with the fingerprint, emits `stage_start`/`stage_end`.
4. Write `run_manifest/1` (seed_streams = first u64 per module, sorted).
5. Write `report.md` in exact Appendix I section order; VERDICT and final line: `UNDECIDED: pipeline not implemented (M1-M7); budget spent: none; to proceed: build M1` — §7.6 verbatim.
6. Exit 3.

Tests: **t_determinism** (runs the real binary twice via `CARGO_BIN_EXE_ceiling`, same seed → D-009 comparison; different seed → stage artifacts differ, proving streams live; retargets FEAS-1 at M1 per §3.2); **t_seed_pin** (golden first-u64 per module at seed 0; a new module perturbs no existing fingerprint); **t_exit_codes** (assert_cmd: garbage input → 2 with file+offset; unimplemented subcommands → 3; `--help` → 0; hidden `--panic-self-test` → 4; never an uncaught panic); **t_report_skeleton** (Appendix I order; final line verbatim).

## 11. CLI (`ceiling-cli`) (D-023)

clap derive. Full Appendix H surface from M0: `route | stage0..stage5 | check | bench | calibrate`; flags `--out --seed --eps-opt --eps-gk --budget-min --netmap --rules --respect-existing --freeze-widths --no-stage2 --trace --gpu` (`--gpu` = recorded override-4 addition). **Flag-defaults table**: one const table `(name, default, help, covering_test)` in `cli::flags`; clap args build from it; report.md echoes it verbatim; `t_flag_table` asserts clap surface ≡ table and every flag names a covering test (no-dead-flags law starts now). `ceiling check` spawns `ceiling-checker` beside `current_exe()`.

## 12. Checker stance at M0 (D-026/027/028)

- Stub lib (`check_routing`/`check_certificate` per E.7 returning `Unknown("checker not implemented; lands at M6")`) + ~25-line bin. Line gate and deps gate live against it from M0.
- **Standalone binary**: `ceiling-checker` ships as its own exe, spawned by `ceiling check` and the Stage-5 verdict path (I3/T-CHECK-PURE by process boundary; a customer can hand the tiny checker + artifacts to a third party — "an object anyone can check" includes the checking tool).
- **Formats policy (resolves OQ-1)**: the checker consumes **KiCad only** per §6.13's letter. Non-KiCad ingests emit a canonical KiCad snapshot artifact (`artifacts/<run>/ingest/board.kicad_pcb`) as board-of-record; routings/certificates are relative to it; the report states this scope line (Q17 pattern). Forced, not chosen: three more parsers cannot fit a hard 900-line budget. Conversion trust = per-format T-INGEST/T-ROUNDTRIP tests; the snapshot is user-inspectable.

## 13. GUI and GPU seams (D-003/004/024)

- `ceiling-gui`: eframe/egui compiled at M0 (minimal window, artifact-dir picker listing run_ids) — early Windows link proof; glow backend now, wgpu backend when GPU compute lands (shared instance). Data path law: consumes ONLY `artifacts/<run_id>/` via `run::artifacts` readers + `run::log::read_log`; the deps.toml row is the seam. If eframe compile time hurts CI, pre-recorded fallback: gui moves to a non-blocking xtask step.
- `ceiling-gpu`: `pub trait FloatBatch` — float in, float out, no geometry types in return position (types keep GPU off the exact side). `CpuBackend` real at M0, forever the fallback + determinism reference. Trait contract: bit-deterministic fixed-order reductions; a non-compliant kernel ships CPU-default behind `--gpu` with a D-entry. **wgpu over cudarc (resolves OQ-3)**: no CUDA toolkit for customers, portable, pure-Rust, doubles as egui's render backend; dep lands with the first kernel (M3) behind the default-off `gpu` feature. cudarc escalation criterion: a kernel missing its Part X budget by >2x after optimization.

## 14. Records: STATE / DECISIONS / GAPS / docs

- `STATE.md` per §15.1: DONE (gate items by test name) / IN-FLIGHT / NEXT (M1: T-EXACT-\*, T-INGEST-\*, T-ROUNDTRIP, mini fixture, highs spike) / DRIFT-WATCH pre-seeded: coverage-ratchet softening; LINT-ALLOW creep; 900-line reinterpretation; sha256/blake2b merge; fake typed stubs; Unknown-in-error-enum; eframe CI cost.
- `GAPS.md` seeded verbatim from §2.14: `T2.2-Q`, `T4.2`, `C2`, `V2-NONGENERIC`, `RETURN-PATH` (columns: gap_id, statement, status, owning theorem/session, honest wrapper, touchpoints). Plus directive-flagged: `G-T6-CONST` (§6.5.7 constant PENDING), `G-HIGHS-RAY` (Farkas-ray API + MSVC build, until the M1 spike). NOT seeded: G-APRON-LEN and G-CHECKER-FORMATS (both resolved — D-039/D-026).
- `DECISIONS.md`: D-001..D-040 below, dated 2026-07-11.
- docs: this note as `docs/design/m0-skeleton.md`; `docs/design/api-map.md` = Appendix E symbol table (names verbatim modulo Rust casing; `Optional→Option`, `dict→BTreeMap`, enclosure tuples→`Enc{lo,hi}`, exceptions→`Result<T,Fail>`, nm→`Nm(i64)`, nm²→`Nm2(i128)`; deviations enumerated nowhere else). Stubs carry their E surface verbatim as doc comments — NO fake typed signatures (freezing guesses before each module's §0.3 note is drift); signatures freeze at owning milestones. M0 implements its own E rows for real (tolerances, `ids::content_hash`, `log::event`, `snap::snap_pt`, `artifacts::{validate,write_artifact,read_artifact}`), each covered by an `api_freeze.rs` use-test — compilation is the existence proof.
- `docs/traceability.md`: Appendix C matrix verbatim + STATUS column.

## 15. Resolved questions (the directive forbids asking what the documents determine)

1. **Checker × formats**: canonical KiCad snapshot; checker stays kicad-only (D-026; forced by 900-line budget + §6.13 letter).
2. **Unmapped exit channels**: ModelBoundary→2, OpenProblem→3 (D-008; unanimous; §3.3 semantics).
3. **GPU backend**: wgpu; cudarc escalation criterion recorded (D-004; launch STEP 2: "decide, record").
4. **900-line counting**: physical lines, all `.rs` incl. tests (D-028; hard number not reinterpreted; if it binds at M6, report with data).
5. **T-DETERMINISM vs telemetry**: masked-telemetry policy (D-009); self-conflict REPORTED per §0.4; strict-bytes variant pre-recorded.
6. **GitHub remote**: none; `cargo xtask ci` is the gate of record; the committed logic-free workflow dissolves the question (D-032). Windows-only.
7. **Schema set at M0**: log_event + stage_result + run_manifest only; rest land with owning stages (D-037).
8. **APRON_LEN_MAX**: §4.2 Rules field, not a tolerance (D-039).
9. **LICENSE/EULA/branding**: the one genuinely-Dave-only input. Safe placeholder ships (proprietary, publish=false, cargo-deny, product name "Ceiling Router"); real terms before M8; batched per §0.4, non-blocking (D-034/D-035).

## 16. DECISIONS.md — the complete M0 slate (all dated 2026-07-11)

- **D-001 Override 1: Rust remap of §1.4.** pytest+hypothesis→cargo test+proptest; mypy --strict→rustc+clippy -D warnings; ruff→rustfmt+clippy+xtask lints; numpy/scipy/HiGHS→highs crate (D-016); shapely→i_overlay/cavalier_contours advisory-only (D-017); networkx→petgraph prototyping-only. Alt: Python (overridden).
- **D-002 Override 2: multi-format I/O.** KiCad primary in `ceiling-io-kicad`; DSN/SES/GerberX2/Excellon/Eagle stubs in ONE `ceiling-formats` crate; per-dialect InputError + ingest/round-trip tests at their milestones. Alt: per-format crates (buy nothing under D-026).
- **D-003 Override 3: GUI = egui/eframe, artifacts+JSONL only.** Compiled window at M0 (Windows link proof); deps.toml row enforces no-side-channels. Alt: defer dep (production mandate wants early toolchain proof).
- **D-004 Override 4: GPU = wgpu compute, float-side only.** FloatBatch float-in/float-out; CpuBackend forever-fallback; bit-deterministic fixed-order reductions contractual; dep lands M3 behind default-off feature. Alt: cudarc (escalation criterion: kernel misses Part X budget >2x after optimization).
- **D-005 Workspace: 22 crates, core/run substrate split.** Crate-per-Part-VI-module; `ceiling-core` checker-visible, `ceiling-run` structurally invisible to the checker; Part XII path deviations (snap/log/schemas homes; no bench/pipeline crates) recorded. Alts: single crate (no import wall); 33 crates (churn, no added law); 12 fat-core (checker closure gains snap/seed/log unlicensed by §6.13).
- **D-006 Dependency whitelists for every crate (`ci/deps.toml`).** cargo-metadata closure check; rows per §2; edits require same-commit D-entry. Alt: checker-only whitelist (override 3 and Stage-3/4 hygiene left to review).
- **D-007 RESERVED: HiGHS presolve policy during Farkas extraction.** §6.8.1 names "D-007 territory"; number reserved so the directive's cross-reference stays greppable; decided M4.
- **D-008 Taxonomy + exit map + stub policy.** `Fail{Input,ModelBoundary,OpenProblem,Internal}`; `Outcome::Unknown` in Ok channel, un-`?`-able; ModelBoundary→2, OpenProblem→3; stubs = Unknown→3; InternalError constructor writes repro dump; catch_unwind→4. Alt: Unknown in error enum (§3.3 letter forbids).
- **D-009 T-DETERMINISM comparison policy.** Byte-exact decision artifacts; log masked ts_ms/wall_ms/rss_bytes; report RESOURCES masked; masking list in xtask/src/determinism.rs; same-host. Resolves the §3.2-vs-§3.4 self-conflict; REPORTED to Dave; strict-bytes variant pre-recorded.
- **D-010 Logging: hand-rolled JSONL over tracing.** Typed EventKind; schema committed + embedded (meta-test); validate write (debug+tests) AND read (always); `warn_degraded(clause)` sole degraded-path API; RSS via windows-sys. Alt: tracing (schema would chase a third-party envelope).
- **D-011 Seeds/ids/run_id.** `sha256(le64(seed)||module)` → ChaCha12Rng (§3.2 letter); blake2b-256 ids over canonical JSON (floats banned); run_id = blake2b(board‖flags‖seed), no clocks in paths. Alts rejected: ChaCha20 (slower), StdRng (version-unstable), timestamped run ids.
- **D-012 Structural determinism bans.** clippy disallowed-types HashMap/HashSet; xtask bans thread_rng/from_entropy/SystemTime/Instant outside log/bench; RNG construction only in run::seed. Alt: convention+review (R10 likelihood high).
- **D-013 Law 3 as types.** Nm/Nm2/MilliKelvin/MicroAmp/MilliOhm newtypes; no float→geometry constructor outside `run::snap`; clippy cast-deny matrix; float_arithmetic deny in exact; float_cmp deny. Alt: as_conversions workspace-wide (bans safe widening).
- **D-014 Enclosures in-repo.** `Enc{lo,hi}` + next_down/next_up outward rounding (floor 1.86); no interval crates (Q29); transcendental enclosures = M5 design note.
- **D-015 in_circle width + coordinate guard.** Hand-rolled two-limb i256, num-bigint dev-oracle (direction now, confirm at M1); COORD_ABS_MAX_NM=2^40 → InputError. Alt: runtime num-bigint (dep + allocation in a hot predicate).
- **D-016 LP stack: highs, deferred.** Dep lands M3; **M1 spike**: MSVC/cmake build + Farkas-ray API (G-HIGHS-RAY); fallbacks: HiGHS C API, good_lp; clarabel for fiber SOCP (M5); static-link constraint recorded.
- **D-017 Booleans/offsets: i_overlay + cavalier_contours, advisory-only.** Outputs snapped per §7.2; never in feasibility predicates; final choice at M3 CDT time. Alt: geo.
- **D-018 serde+serde_json.** Artifact substrate; struct-order + BTreeMap = deterministic bytes; float formatting shortest-round-trip, deterministic.
- **D-019 jsonschema.** Validate on write AND read is the letter; hand-rolling a validator is unaudited risk; local refs only.
- **D-020 blake2 + sha2.** §3.2 names BOTH (blake2b ids, sha256 seed tree); two hashes beat "simplifying" against spec.
- **D-021 rand + rand_chacha.** numpy-Generator remap; ChaCha12 value-stable seedable streams.
- **D-022 thiserror.** Taxonomy derives, zero runtime behavior. Alt: hand-rolled Display (more lines, no gain).
- **D-023 clap (derive).** Appendix H surface; defaults from the single flag table with covering_test column; `--gpu` recorded surface addition.
- **D-024 eframe/egui.** Compiled at M0, glow backend → wgpu backend when GPU lands. CI-cost fallback pre-recorded.
- **D-025 windows-sys.** Narrow ProcessStatus features for RSS (§3.4 letter). Alts: sysinfo (heavy), defer-null (§3.4 names RSS now).
- **D-026 Checker × formats: canonical KiCad snapshot.** Checker stays §6.13-letter kicad-only; non-KiCad ingest emits a board-of-record snapshot artifact; report carries the scope line; trust = per-format round-trip tests. Alt: per-format checker deps (impossible under 900 lines). Resolves OQ-1.
- **D-027 Checker standalone binary.** `ceiling-checker` exe spawned beside current_exe by `ceiling check` and Stage 5; I3 purity by process boundary; independently distributable verifier. Alt: self-spawn `current_exe() check` (one exe; third-party verification is worth two).
- **D-028 Checker line gate: physical lines, all .rs incl. tests, ≤900.** Most conservative; hard number not reinterpreted; rustfmt max_width prevents gaming. Alt: non-blank-non-comment (rejected).
- **D-029 Lints: xtask syn+grep hybrid.** Planted-violation self-tests mandatory; `LINT-ALLOW(<lint>): <clause>` escapes counted in CI. Alts: dylint (rustc-driver churn on Windows; recorded upgrade path), raw grep (false positives).
- **D-030 T-\* bijection + live traceability.** `T-X-Y` ⇄ `t_x_y` implemented once in xtask; Appendix C verbatim in docs/traceability.md with STATUS; trace gate ties Implements: tags and landed rows to existing tests.
- **D-031 Hash-pin mechanism.** `ci/pins.toml` blake2b of test fn bodies; live at M0 pinning `t_determinism`; T-BOWTIE inherits at M5; pinned-body changes require same-commit D-entry (R15).
- **D-032 CI shape + coverage.** `cargo xtask ci` = gate of record; committed logic-free windows-latest workflow; `--fast` inner loop; optional pre-push hook; no Linux job until a remote exists. cargo-llvm-cov + `ci/coverage.toml` total accounting with milestone ratchet. Alts: tarpaulin (Linux-only), enforce-85-on-stubs (test theater).
- **D-033 Toolchain pin + edition.** Exact stable x.y.z (floor 1.86), bumps only at milestone closes; edition 2024; resolver 3; Cargo.lock committed; CI `--locked`.
- **D-034 LICENSE stance.** Proprietary placeholder; LicenseRef-Proprietary; publish=false everywhere; cargo-deny license allowlist. Real EULA/entity/branding = Dave input before M8, non-blocking (the single batched Dave question).
- **D-035 Packaging constraints locked at M0.** include_str! all runtime data; no system-lib deps without D-entry; relocatable binaries (checker beside exe); versioned schemas; cargo-dist targeted M8 (cargo-wix fallback); product-name placeholder "Ceiling Router".
- **D-036 Git hygiene.** .gitattributes LF policy + board formats `-text` + cmd/bat/ps1 crlf; writers emit \n UTF-8 no BOM — byte-compare determinism on Windows.
- **D-037 M0 schema set.** log_event/1, stage_result/1, run_manifest/1 now; remaining §4.6 schemas land with owning stages (additive-only; no guessed freezes); the two additions recorded.
- **D-038 Appendix E naming.** Names verbatim modulo Rust casing; fixed type map (Option/BTreeMap/Enc/Result); api-map.md frozen; stubs carry E surfaces as doc comments, NO fake typed stubs; api_freeze.rs compile-existence tests for M0-real rows; signatures freeze at owning milestones.
- **D-039 Constant homing.** Tolerances = §7.3 + FRONTIER_MAX + COORD_ABS_MAX + GRID_R factors, constants only (grid_r_max fn in transport); APRON_LEN_MAX = Rules field (§4.2), not a tolerance; POOL_INIT in sketch with provenance.
- **D-040 No-op pipeline shape.** Real skeleton per §10; orchestrator in cli::pipeline; T-SEED-PIN golden fingerprints; bench is a CLI subcommand, not a crate.

## 17. Dependency table (runtime, M0)

| dep | one-line justification |
|---|---|
| serde, serde_json | canonical deterministic artifact/log JSON (D-018) |
| jsonschema | write+read validation per §3.4/§4.6 letter (D-019) |
| blake2, sha2 | §3.2 names both: ids / seed tree (D-020) |
| rand, rand_chacha | value-stable per-module ChaCha12 streams (D-021) |
| thiserror | taxonomy derives (D-022) |
| clap | Appendix H surface from one flag table (D-023) |
| eframe/egui | override 3; M0 Windows link proof (D-024) |
| windows-sys | RSS telemetry, narrow features (D-025) |

Dev-deps: proptest, assert_cmd, predicates, tempfile, num-bigint (oracle). xtask: syn, cargo_metadata, regex, blake2. Deferred-recorded: highs (M3; M1 spike), clarabel (M5), wgpu (M3), i_overlay/cavalier_contours (M3), petgraph (prototyping), quick-xml (Eagle). Rejected: anyhow (blurs the five channels), tracing, schemars, sysinfo, tokio, interval crates, runtime num-bigint.

## 18. M0 test list (write before implementation, §0.3)

`t_determinism` (hash-pinned) · `t_seed_pin` (golden fingerprints + new-module non-perturbation) · `t_content_hash_stable` (blake2b vectors; BTreeMap order invariance; float-in-canonical rejected) · `t_snap_round_half_even` (ties, negatives, ±0.5 ULP) · `t_exit_codes` (five states → 0..4) · `t_log_write_read_validate` + every-EventKind-validates + corrupted-line-rejected · `t_cli_surface` + `t_flag_table` · `t_report_skeleton` · `t_run_manifest_schema` (validates; run_id stable / changes with inputs) · `t_check_size` (gate vs stub, number printed) · api_freeze tests (M0-real E rows) · xtask self-tests: planted violations per lint, deps.toml matches metadata, pins verify, schemas compile, allowlist entries carry clauses.

## 19. Ordered build plan

1. `git init -b main`; root files (gitignore/gitattributes/toolchain/rustfmt/clippy.toml/deny.toml/LICENSE/README skeleton); commit.
2. Workspace Cargo.toml + all 22 member skeletons (headers, doc-comment E surfaces, workspace lints); clippy/fmt green on empty; commit.
3. `ceiling-core`: geom newtypes + Enc; tolerances (full table + doc discipline); error (taxonomy + exit_code + tests); ids (+tests); model type shells.
4. `ceiling-run`: snap (+tests; verify_after_snap stub); seed (SeedTree + ModuleName + t_seed_pin); log (EventKind + writer/reader + warn_degraded + tests); artifacts (validate/write/read + RunCtx + run_id + tests).
5. Schemas committed + embedded + meta-test.
6. `ceiling-cli`: flags table; pipeline skeleton; integration tests (t_determinism, t_exit_codes, t_flag_table, t_report_skeleton); fixtures noop board.
7. Checker stub lib+bin; gui window; gpu trait + CpuBackend + feature.
8. `xtask`: all gates + lints + planted-violation self-tests + determinism runner + coverage; `ci/{deps,pins,lint_allow,coverage}.toml` (pin t_determinism).
9. Workflow file; install-hooks script; STATE.md, DECISIONS.md (D-001..D-040), GAPS.md; docs (this note, api-map.md, traceability.md, perf/README).
10. `cargo xtask ci` fully green on a fresh path; STATE.md updated; four-line report to Dave (incl. the two batched items: D-009 masking confirmation, D-034 license/entity).

## 20. Acceptance checklist ("M0 green")

1. `cargo xtask ci` green end-to-end on a fresh clone path, all ten stages.
2. T-DETERMINISM green (byte-identical modulo D-009 masks; different seed differs).
3. Checker line gate + deps whitelist live against the stub; lints proven by planted-violation self-tests.
4. Tolerances complete with machine-checked clause+direction on every constant.
5. Taxonomy + exit codes tested; stubs cannot panic (clippy denies).
6. Seed pin + content-hash + snap tests green.
7. STATE/DECISIONS(D-001..D-040)/GAPS committed; docs tree seeded; traceability matrix live.
8. Full Appendix H CLI surface; flag table single-source; gui + `--features gpu` compile.
9. Every crate/module header names its Part VI/XII section (lint-enforced).

## 21. Weakest points (pre-audit honesty)

1. syn-based lints are evadable by determined code (shadowed local consts); mitigation is layered (type facts + clippy denies + planted-violation tests + review); dylint is the recorded escalation.
2. highs on MSVC + Farkas-ray API unverified until the M1 spike (G-HIGHS-RAY); architecture unaffected if it fails; dep decision reopens.
3. D-009 masked comparison is a judgment call on "bit-identical"; reported to Dave, strict-bytes alternative pre-recorded.
4. The checker's serde-parse of routing.json (no jsonschema in closure) trades read-validation for a smaller trusted surface; sound because the checker's validation is geometric measurement — add a malformed-artifact battery at M6.
