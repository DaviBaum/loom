# M0 proposal — production-first

#M0 #law-traceability #law-checker #law-numerics #law-stopping

**Lens:** production mandate (launch STEP 4) — Windows-first build health, packaging trajectory, developer experience, fast CI, clean seams for the egui GUI crate and the GPU crate, LICENSE/packaging metadata, README a stranger could follow.

**Sources relied on (read in full):** `ceiling-router-implementation-prompt.txt` (all 462 lines), `launch-prompt.txt` (Dave's binding overrides, STEPs 2/4/6), vault [[Home]], [[Reference/Agent Protocol]], [[Sessions/2026-07-11 Campaign kickoff]]. No other Design Notes/Decisions/Gaps notes exist in the vault at time of writing; per the independence rule I have read no other M0 proposal.

**Scope discipline:** this note designs; the builder creates `C:\Users\Davi\loom\ceiling-router`. A copy of this note (or its adopted synthesis) lands in `docs/design/m0-skeleton.md` per Part XII / directive §0.3.

---

## 1. Repo and git hygiene

- `git init -b main` at `C:\Users\Davi\loom\ceiling-router`. One logical change per commit, messages `M0: <area>: <what>` per Part XII standards.
- `.gitignore`: `/target`, `/artifacts`, plus `*.pdb`, `.vs/`, `dist/` (future cargo-dist staging). Nothing else — bench/report and fixtures are code and stay tracked.
- `.gitattributes` with an **explicit LF-everywhere policy** (byte-compare determinism on Windows is the whole point — T-DETERMINISM and golden-vs-generated comparisons must not depend on checkout translation):
  ```
  *           text=auto eol=lf
  *.cmd       text eol=crlf
  *.bat       text eol=crlf
  *.ps1       text eol=crlf
  *.png       binary
  *.kicad_pcb text eol=lf
  ```
  All file writers in code emit `\n` and UTF-8 **without BOM** (PowerShell 5.1 redirection is never used to create repo files — noted hazard from Agent Protocol).
- Commit `Cargo.lock` (workspace builds binaries; reproducible builds are a production gate). CI runs `--locked`.

## 2. Workspace shape and crate graph

**Workspace, not single crate.** Three reasons, in priority order: (a) **Law 2 becomes a Cargo fact** — the checker's import whitelist is enforced as a crate-dependency whitelist mechanically checked from `cargo metadata` (R2-RISK mitigation, CI-checkable, zero judgment calls); (b) GUI and GPU crates drop in at their milestones without workspace surgery; (c) compile parallelism and per-crate coverage/test targeting keep CI fast.

**Crate graph (12 members).** Every Part VI module is present from commit one, as a crate or as a module stub inside a crate; every module file opens with `//! Part VI §6.x / Part XII — <name>. Implements: <clauses>.`

```
crates/
  ceiling-core/          # module 1 + cross-cutting: geom, exact, snap, tolerances,
                         #   ids, seed, errors, log, artifacts (schema types + validated IO)
  ceiling-io-kicad/      # module 2 (own crate so the checker whitelist stays tight)
  ceiling-formats/       # override 2: dsn, ses, gerber_x2, excellon, eagle — stub modules
  ceiling-physics-fits/  # §6.3 fit evaluators + §2.9 kernel ONLY (checker-shareable, read-only)
  ceiling-physics/       # module 3 compile + calibrate (NOT checker-visible)
  ceiling-engine/        # modules 4–12 + 14 as modules: homotopy/, transport/, persist/,
                         #   sketch/, master/, pricing/, fiber/, realize/, certify/, level2/
  ceiling-checker/       # module 13; lib + BIN `ceiling-checker`; ≤900 lines incl. tests
  ceiling-fixtures/      # fixtures-as-code (gen_feas1 … gen_l2toy), lib + regen bin
  ceiling-cli/           # BIN `ceiling` — Appendix H surface
  ceiling-gui/           # override 3 seam: eframe/egui stub bin `ceiling-gui`
  ceiling-gpu/           # override 4 seam: FloatBatch trait + CPU backend; wgpu behind feature
xtask/                   # CI runner + custom lints + gates (not shipped)
docs/{design,schemas,perf}/   bench/   artifacts/ (gitignored)
```

**Why engine is one crate, not eight:** master↔pricing↔fiber↔realize exchange rows/columns/Benders cuts in both directions; as separate crates they'd force an extra shared-types crate and constant Cargo churn (exactly the "workspace surgery" the lens forbids), with no law served — the only isolation the directive *mandates* is the checker's. ~8–10k eventual lines compiles fine as one crate; incremental compilation handles the rest. Alternative (crate-per-module) recorded and rejected in DECISIONS.

**Checker whitelist, mechanized (Law 2 / R2-RISK):** `ceiling-checker` may depend on exactly `{ceiling-core, ceiling-io-kicad, ceiling-physics-fits}` among workspace crates (plus serde/serde_json). `cargo xtask lint-checker-deps` computes the checker's workspace-dependency closure from `cargo metadata` and fails CI on any deviation. This is the §6.13 whitelist remapped to crate granularity: `ceiling-core` **is** the "data model" Law 2 permits (geom + exact + artifact schema types + tolerances + ids + errors + log); anything router-flavored (rows, LP, funnel, words) is prohibited in core — that prohibition is a review rule recorded in core's crate-level doc comment, and the crate graph makes violations structurally visible. The 40-line dem duplication inside the checker (§6.13.3) stands as specified.

**Checker as subprocess (I3/T-CHECK-PURE):** the checker ships as its own binary; `ceiling check` and the Stage-5 verdict path spawn it via `std::process::Command` resolved next to `current_exe()`. Purity by process boundary, from commit one; packaging ships both binaries.

## 3. Toolchain, editions, workspace metadata, lints

- `rust-toolchain.toml`: pin the **exact current stable** at repo creation (`channel = "1.xx.y"`, whatever `rustup check` reports on build day — recorded verbatim in DECISIONS), `components = ["rustfmt", "clippy", "llvm-tools-preview"]`, `targets = ["x86_64-pc-windows-msvc"]`. Bump policy: deliberately, at milestone closes, one-line STATE.md note. Pinning an exact version (not bare `stable`) is what makes "CI green" a stable statement and clippy `-D warnings` non-flaky across agents.
- `edition = "2024"` workspace-wide; `rust-version` = the pinned toolchain (MSRV = pin; we ship binaries, not a library ecosystem).
- `[workspace.package]`: version `0.1.0-m0`, `license = "LicenseRef-Proprietary"`, `publish = false` on **every** crate (hard guard against accidental crates.io publish of a commercial codebase), repository/homepage placeholders flagged for Dave.
- `[workspace.lints.rust]`: `unsafe_code = "deny"` (per-crate opt-out only with a DECISIONS entry — anticipated: none; wgpu is safe Rust).
- `[workspace.lints.clippy]`: `unwrap_used = "deny"`, `expect_used = "deny"`, `panic = "deny"`, `todo = "deny"`, `unimplemented = "deny"` in non-test code (tests `#[allow]` at module top) — this is how "unimplemented paths exit through the taxonomy, never a panic" becomes compiler-enforced rather than aspirational; `dbg_macro = "deny"`, `print_stdout`/`print_stderr` denied outside cli/checker/xtask (all output through the log module or the CLI layer).
- `clippy.toml`: `disallowed-types = [std::collections::HashMap, std::collections::HashSet]` → BTreeMap/BTreeSet everywhere. This turns the §3.2 sorted-iteration law and R10-RISK (dict-order nondeterminism) into a build error. Perf exceptions later only with profiled evidence per Part X.
- `rustfmt.toml`: defaults + `edition = "2024"` (no style debates; fmt --check is a CI gate).
- Profiles: `[profile.release]` `lto = "thin"`, `codegen-units = 1` (shippable binaries); `[profile.dev.package."*"]` `opt-level = 2` (fast test turnaround on geometry-heavy deps); panic stays `unwind` (the CLI converts caught panics to InternalError/exit 4).

## 4. Dependencies (each runtime dep = one DECISIONS entry, drafted in §9)

**Adopted at M0 (runtime):**
| dep | why | notes |
|---|---|---|
| `serde`, `serde_json` | artifact schemas, canonical JSON | struct-order serialization + BTreeMap = deterministic bytes; floats via serde_json's shortest-round-trip (deterministic) |
| `jsonschema` | validate artifacts + log events on write AND read (§3.4, §4.6) | local schema files only; remote `$ref` resolution disabled |
| `blake2` | content-hash ids (§3.2) | blake2b-256, canonical serialization hashed |
| `sha2` | seed derivation (§3.2 names sha256 explicitly) | keep both hashes rather than "simplify" against spec |
| `rand_core` + `rand_chacha` | per-module deterministic RNG streams | ChaCha12Rng seeded from full sha256 digest; value-stable stream guarantee |
| `thiserror` | error taxonomy derives | boilerplate only, no behavior |
| `clap` (derive) | Appendix H CLI | defaults sourced from the one flag table (§12) |
| `windows-sys` (cfg windows) | RSS for log events (§3.4) | `GetProcessMemoryInfo`; tiny, feature-scoped |
| `eframe`/`egui` | override 3, GUI crate | pinned now; compiling it at M0 buys early Windows link/toolchain health (production lens) at ~1 CI-cache-able compile |
| `wgpu` | override 4, GPU backend | **behind `gpu` cargo feature, default OFF** — seam is real, CI stays fast |

**Deferred-but-recorded now (D-entries written at M0, adopted at the named milestone):** `highs` (LP/Farkas rays, M4 — preferred over pure-Rust LPs for dual-ray extraction and presolve control per §6.8.1; build prereq cmake+MSVC goes in README); `i_overlay` (polygon booleans, M1) + `cavalier_contours` (offsetting with arcs — exactly the clearance-erosion shape, M1/M5), both Law-3-limited to advisory geometry with outputs snapped per §7.2; `petgraph` (prototyping only, never hot paths); big-int for `in_circle` (M1: hand-rolled two-limb i256 preferred, `num-bigint` fallback — decide at M1 with the exact-kernel design note); `quick-xml` (Eagle ingest milestone). **Dev-deps:** `proptest` (hypothesis remap), `assert_cmd`+`predicates` (CLI exit-code tests), `tempfile`.

**Rejected at M0:** `tokio`/async (batch pipeline is synchronous; eframe owns the GUI loop), `tracing` (see §7), `sysinfo` (too heavy for one RSS call), `anyhow` (taxonomy wants typed errors, not blob errors).

## 5. Tolerances module (`ceiling-core::tolerances`)

Every §7.3 constant as a typed `pub const`, each with a doc comment carrying two **machine-checked** tags:

```rust
/// Consumed by: §6.2 outline chaining (snap endpoints into rings).
/// Safe direction: too large merges distinct outline vertices → InputError on
/// self-intersection check (fails loud); too small yields open-outline InputError.
/// Never silently changes routing feasibility.
pub const TOL_OUTLINE_NM: i64 = 1_000;
```

Full table: `TOL_OUTLINE_NM=1_000`, `SNAP_GUARD_NM=2`, `TOL_SAG_NM=500`, `TOL_ARC_RAD=1e-4_f64`, `TOL_ROW=1`, `TOL_PRICE=1e-9_f64`, `TOL_FIBER=1e-8_f64`, `EPS_GK=0.08_f64`, `EPS_OPT=1e-3_f64`, `L2_DEPTH_MAX=40`, `PERTURB_REL=1e-7_f64`, `FRONTIER_MAX=5_000_000`; `GRID_R_MAX` is a formula → `pub fn grid_r_max(max_pitch_nm: i64, board_diag_nm: i64) -> i64` with the same doc discipline. Int nm constants are `i64`; dimensionless/relative are `f64`. The xtask lint (§10) parses `tolerances.rs` and **fails CI if any exported const lacks both `Consumed by:` and `Safe direction:` lines** — "a tolerance with no safe direction is a design bug" becomes a gate, not a norm. R11-RISK (table growing ad hoc) is thereby mechanized.

## 6. Error taxonomy (§3.3, §7.6) — Rust shapes

Five channels; **Unknown is a value, not an error**, enforced by the type system:

```rust
// ceiling-core::errors  — Implements: §3.3, §7.6
#[derive(Debug, thiserror::Error)]
pub enum Fault {
    #[error(transparent)] Input(#[from] InputError),          // file, span, excerpt, nearest supported alternative
    #[error(transparent)] ModelBoundary(#[from] ModelBoundary), // names the reserved interface
    #[error(transparent)] OpenProblem(#[from] OpenProblem),   // gap_id: &'static str, must exist in GAPS.md (CI grep)
    #[error(transparent)] Internal(#[from] InternalError),    // repro dump path attached; always fatal
}

pub struct Unknown { pub reason: String, pub retry_hint: String, pub budget_spent: String }
pub enum Decided<T> { Value(T), Unknown(Unknown) }   // no Error impl, no From<Unknown> for Fault — can't be `?`-escalated

pub enum Verdict { Routed(..), CertifiedInfeasible(..), Undecided(Unknown) }
pub fn exit_code(outcome: &Result<Verdict, Fault>) -> u8   // one function, one test, per §7.6
```

Exit mapping (decide-and-record where §3.3's five channels don't map 1:1 onto §7.6's five codes): Routed=0; CertifiedInfeasible=1; `Input`=2; **`ModelBoundary`=2** (it is an unsupported-input flavor; distinct type, same code); `Undecided`/Unknown=3; **`OpenProblem`=3** (honest stopping is "undecided", not a bug — report line names the gap_id); `Internal`=4 and panic-caught-at-main=4. `InternalError::with_repro(ctx, payload)` writes the minimized reproducer to `artifacts/repro/<run_id>/` **in the constructor** (the hook exists before any module needs it). CLI `main` wraps everything in `catch_unwind`: a panic anywhere becomes exit 4 with message+backtrace dumped — "never a panic" holds even against bugs.

## 7. JSONL logging (§3.4) — hand-rolled, schema-validated both directions

**Decision: thin hand-rolled emitter in `ceiling-core::log`, not `tracing`.** Rationale: the spec wants one schema-checked event shape with canonical field order, validated on write and read, consumable by the GUI as the live event stream (override 3, "no side-channels"). `tracing`'s dynamic fields and layer machinery fight canonical serialization for no benefit at this scale; alternative recorded.

- `Event` is a serde struct: `{schema:"log_event/1", run_id, seq: u64, kind, wall_ms, rss_bytes, fields: BTreeMap<String, Value>}`; `docs/schemas/log_event.json` committed at M0 and **embedded via `include_str!`** (shipped binaries validate without an install layout — packaging lens).
- Validation on write: debug builds + tests validate every event against the schema (release skips for speed; CI runs debug, so every CI run exercises it). Validation on read: `log::read(path) -> impl Iterator<Result<Event>>` validates each line — the GUI and T-DETERMINISM tooling use only this reader.
- **Determinism conflict, resolved and reported:** §3.2 demands bit-identical emitted artifacts; §3.4/Appendix I demand wall-time and RSS in logs and report. Resolution (more-specific-clause rule, recorded as a D-entry): the log file and the report's RESOURCES section are *telemetry*, not semantic artifacts. T-DETERMINISM byte-compares all stage artifacts (`*.json`) exactly, and compares `log.jsonl`/`report.md` after masking exactly the volatile fields (`wall_ms`, `rss_bytes`, RESOURCES lines) — the masking list lives in one place (`xtask/src/determinism.rs`) with the D-entry cited. Everything else, including `seq` and event order, must match byte-for-byte.
- Default INFO volume budget (Q26) enforced later; the level plumbing (`--trace MODULES`) exists in the flag table from M0.

## 8. Seeds and ids (§3.2)

- `ceiling-core::ids`: `content_hash(&impl CanonicalSerialize) -> Id` = blake2b-256 over canonical bytes (serde_json canonical struct order; maps are BTreeMap → sorted). `Id` is a 32-byte newtype, hex Display, `Ord` (sorted-by-id iteration law).
- `ceiling-core::seed`: `stream(cli_seed: u64, module: ModuleName) -> ChaCha12Rng` where seed bytes = `sha256(le_bytes(cli_seed) || module_str)`. `ModuleName` is a closed enum with `&'static str` names (no typo'd strings, stable across refactors). **Adding a module never perturbs another's stream by construction**; the test pins golden first-values for every existing module name so a refactor that silently changes any stream fails loudly, and a new module only adds rows.
- run_id = `content_hash(board_hash ‖ cli_seed ‖ canonical-args)` — **never a timestamp** (timestamped run_ids would poison byte-compare determinism and artifact paths). Re-running the same input+seed overwrites the same `artifacts/<run_id>/` tree; that is a feature (T-RESUME later leans on it).

## 9. STATE.md / DECISIONS.md / GAPS.md — seeded content

- `STATE.md` per §15.1: DONE (M0 gate items by name as they land) / IN-FLIGHT / NEXT (M1 items) / DRIFT-WATCH (see §19 of this note for the first entries).
- `GAPS.md` seeded verbatim from §2.14: `T2.2-Q` (cuts-alone sufficiency; consumed by level2 surrender path), `T4.2` (continuum CQ; listed for completeness), `C2` (combing/ħ→0 rate; motivational only), `V2-DEGEN` (non-generic KKT via families → DEGENERATE flag), `RETURN-PATH` (Session-11 scope; reserved fields). Each row: gap_id, statement, status, owning theorem/session, code touchpoints. The CI grep (§10) cross-checks every `OpenProblem` raise site's gap_id against this file.
- `DECISIONS.md` numbered, dated, rationale + alternatives. M0 writes at minimum:
  - D-001 Rust remap (override 1: toolchains, test/lint stack remaps as in launch STEP 2) — one entry per override per the task, so:
  - D-002 multi-format IO plan (override 2; crate placement, milestone deferral of dsn/gerber/eagle)
  - D-003 GUI = egui/eframe, artifact/JSONL-only data path (override 3)
  - D-004 GPU = **wgpu compute over cudarc**, float-side only, feature-gated default-off, fixed-order reductions required for T-DETERMINISM, CPU fallback default (override 4). Why wgpu: no CUDA toolkit build/install dependency (packaging), portable beyond the 3090, pure-Rust toolchain; cudarc recorded as the escalation path if profiled wgpu throughput falls short on the 3090.
  - D-005 workspace shape & crate graph (§2 above; checker whitelist at crate granularity)
  - D-006 toolchain pin + edition 2024 + MSRV policy
  - D-007..D-016 one per adopted runtime dependency (§4 table), D-017..D-021 the deferred-but-recorded deps
  - D-022 error-taxonomy exit-code mapping (ModelBoundary→2, OpenProblem→3)
  - D-023 logging hand-rolled vs tracing
  - D-024 determinism-vs-telemetry masking rule (the reported spec self-conflict)
  - D-025 checker 900-line counting convention (§10)
  - D-026 coverage gate policy while stubs (§10)
  - D-027 CI shape (xtask-ci as gate of record + committed GH workflow)
  - D-028 LICENSE stance (placeholder proprietary; flagged for Dave)
  - D-029 lint implementation choice (xtask token-scan, not dylint, with escape-hatch annotations)
  - D-030 Appendix E naming map (§15)

## 10. CI — shape and gates

**Gate of record: `cargo xtask ci`.** The repo is local-only today; the single source of truth must run identically on Dave's machine, in every agent session, and later in hosted CI. A **committed** `.github/workflows/ci.yml` (windows-latest, `dtolnay/rust-toolchain` reading `rust-toolchain.toml`, `Swatinem/rust-cache`, then exactly `cargo xtask ci`) makes hosted CI a one-push adoption with zero drift — the workflow contains no logic of its own. Recorded as D-027.

`cargo xtask ci` stages, fail-fast, cheap-first:
1. `cargo fmt --all --check`.
2. **Text-level gates (no compile, <1 s):**
   - *tolerance-literal lint*: scans `src/**` (NOT `tests/**` — anchor tests legitimately pin decimals) for float literals in comparison contexts and `*_NM`/`EPS_*`/`TOL_*` assignments outside `core/tolerances.rs`; a hit fails unless the line carries `// TOL-OK: <clause>`. The annotation is grep-auditable and reviewed at milestone closes (R11).
   - *snap-policy lint*: forbids `.round()`, `.floor()`, `.ceil()`, `.trunc()`, and `as i64`/`as i32` cast tokens in `src/**` outside `core/snap.rs` unless `// SNAP-OK: <clause>`. Both lints are a shared ~120-line scanner with a comment/string-literal state machine, **unit-tested against planted violations** (the lint that was never seen to fail is not a gate).
   - *ASSUMES_GAP grep*: the string `ASSUMES_GAP(` outside tests fails CI (§2.14).
   - *gap-id cross-check*: every `OpenProblem` construction site's gap_id must appear in GAPS.md (§7.6).
   - *tolerance-doc gate*: every const in tolerances.rs has `Consumed by:` + `Safe direction:` (§5).
   - *checker line-count gate*: counts **non-blank, non-comment lines** of `crates/ceiling-checker/**/*.rs` (src + tests) ≤ 900. Counting convention decided because the 900 budget was written for Python and Rust's braces/signatures would silently shrink the real logic budget by ~20%, while comments aiding hand-audit (the budget's purpose) should never be disincentivized. Raw-line alternative recorded; **flagged for Dave** since it reinterprets a hard number. The counter is ~30 lines, unit-tested. Enforced from M0 against the checker stub.
   - *checker dep whitelist*: `cargo metadata` closure check (§2).
   - *pinned-test infrastructure*: `xtask/pinned-tests.toml` maps test fn names → body hashes; empty at M0, ready so M5's T-BOWTIE hash-pin (§8.2, R15) is one line, not new machinery.
3. `cargo clippy --workspace --all-targets --locked -- -D warnings`.
4. `cargo test --workspace --locked` (plain cargo test at M0; `cargo-nextest` recorded as a perf option when the suite grows, revisit M4).
5. **T-DETERMINISM**: run the built `ceiling route` twice on the no-op fixture with `--seed 0`, byte-compare per §7/§11.
6. Schema meta-validation: every `docs/schemas/*.json` parses as a valid JSON Schema.
7. **Coverage (honest story, D-026):** `cargo llvm-cov` (the Windows-native choice; tarpaulin is Linux-only) runs and **reports** from M0 for visibility, but the ≥85% *gate* is enforced per-crate only from the milestone that implements the crate (M1: core, io-kicad; M4: engine::master; M5: engine::fiber, engine::realize; M6: checker). Enforcing 85% on `Unknown`-returning stubs would reward test theater and dilute the number's meaning; §8.1 itself invites justified carve-outs in CI config comments, which is where this table lives. The xtask threshold table carries the milestone tags so turning a gate on is a one-line diff at each gate close.

Local DX: `cargo xtask ci --fast` (stages 1–4) for inner loop; optional installed pre-push hook runs it. README documents both.

## 11. T-DETERMINISM and the no-op pipeline (M0 gate)

The no-op pipeline must be meaningful, not vacuous. Shape: `ceiling route fixtures/noop.kicad_pcb --seed 0 --out artifacts/` executes the **real orchestration skeleton** end to end:

- ingest stub accepts the (trivial, committed) board file enough to compute `board_hash`;
- derives run_id (§8), creates `artifacts/<run_id>/stage{0..5}/`;
- each stage stub: reads its predecessor's artifact through the validating reader, **draws one value from its own module RNG stream and writes it into its artifact**, writes a minimal schema-valid JSON through the validating writer, emits JSONL events;
- verdict = `Undecided(Unknown{reason:"pipeline stubs (M0)", retry_hint:"implemented from M1 per Part XI"})`, report.md written with the §7.6 line verbatim as its final line, exit 3.

Running twice with the same seed and byte-comparing (with the §7 masking rule) then genuinely exercises: run_id derivation, canonical JSON writing, BTreeMap ordering, seed streams (any derivation or iteration-order bug flips bytes), schema validation on write and read, report generation, and exit-code plumbing. A different seed must produce different stage-artifact bytes (asserted — proves the streams are live, not constants). This is the strongest determinism statement M0 can make and it is exactly the harness M1+ code inherits.

## 12. CLI stub (`ceiling`, Appendix H)

- clap derive; subcommands `route | stage0..stage5 | check | bench | calibrate` all present from M0.
- **Flag-defaults table in one place:** `ceiling-cli::flags` module — a const table `(name, default, help, covering_test)`; clap arg definitions are built from it, `report.md` echoes it verbatim (Appendix H flag law), and a unit test asserts every flag has a covering test name (no dead flags — enforcement of the law starts now, trivially, and scales).
- Flags stubbed-but-present: `--seed`, `--out`, `--eps-opt`, `--eps-gk`, `--budget-min`, `--netmap`, `--rules`, `--respect-existing`, `--freeze-widths`, `--no-stage2`, `--trace`, `--gpu` (override 4, default off).
- Unimplemented surfaces exit through the taxonomy: `bench`/`calibrate`/real routing → `Undecided(Unknown{...})`, exit 3; malformed input → `InputError`, exit 2. Integration tests (`assert_cmd`) pin: exit 2 on garbage input with file+offset in the message, exit 3 on unimplemented, exit 0 on `--help`, **no panic on any tested path** (panic→4 conversion also unit-tested by a hidden `--panic-self-test` debug flag).
- `check` spawns the `ceiling-checker` binary (§2) and forwards its exit/reason codes.

## 13. GUI seam (`ceiling-gui`)

- eframe/egui pinned and **compiled at M0** (a minimal window: title, "no run loaded", an artifact-directory picker that lists run_ids). Buying the Windows link/toolchain proof now is cheap (cached) and the production mandate makes first-run GUI experience a gate; alternative (dep-free placeholder crate) recorded.
- Data path law from commit one: the GUI consumes **only** `artifacts/<run_id>/` files via `ceiling-core::artifacts` readers and the JSONL log via `ceiling-core::log::read` — the same validated interfaces as everything else. No engine dependency, no side-channels (launch STEP 2.3). Its Cargo.toml deps: `ceiling-core`, `ceiling-io-kicad` (board render later), eframe. That dependency list *is* the seam; later milestones fill in panels without touching the workspace.

## 14. GPU seam (`ceiling-gpu`)

- Trait-first: `pub trait FloatBatch { fn batch_kernel_eval(...) -> Vec<f64>; fn batch_length_enclosure_mid(...); ... }` — float in, float out, **no geometry types in return position** (the type system keeps GPU off the exact side, Law 3 / launch STEP 2.4).
- `CpuBackend` implements it at M0 (trivially, and stays forever as the graceful fallback and the determinism reference). `WgpuBackend` stub behind `--features gpu` (default off; CI builds `--features gpu` as a `cargo check` job step to keep the seam compiling without paying full test cost).
- Contract documented on the trait: implementations must be bit-deterministic (fixed-order reductions); any kernel that can't be ships CPU-default behind `--gpu` with a D-entry. T-DETERMINISM will run with `--gpu` on from the milestone that ships a real kernel.

## 15. Appendix E naming map (D-030) — stability for later milestones

- Module paths preserved: `core/exact.py` → `ceiling_core::exact`; `master/chain_dag.py` → `ceiling_engine::master::chain_dag`; etc. Function names **verbatim** (`orient`, `in_circle`, `dist2_pp`, `tangent_feasible`, `word_budget`, `earliest_positions`, …) — Appendix E is frozen, and later milestones must find these names where the directive says they live.
- Types: classes → structs, names verbatim (`FunnelResult`, `DemandResult`, `CheckerVerdict`); `Optional[T]` → `Option<T>`; `dict` → `BTreeMap`; `tuple[float,float]` enclosures → `Enclosure { lo: f64, hi: f64 }` newtype (self-documenting, prevents lo/hi swaps); exact nm ints → `i64`, exact nm² → `i128`; `-> int` predicates → `i8`/enum per site (`orient -> i8` in {-1,0,1}, `seg_intersects -> IntersectKind`).
- Exceptions are enumerated in `docs/design/naming.md`, not scattered: keyword collisions (none currently), constructor conventions (`Type::new` vs Python `__init__`), and error returns (`-> None` raising → `Result<(), Fault>`). Rule: any deviation from Appendix E's literal name needs a line in that file; the traceability matrix (Appendix C) keys off the same names.

## 16. LICENSE, packaging metadata, README

- **LICENSE (D-028, flagged for Dave):** M0 ships `LICENSE` = "Copyright © 2026 David Baum. All rights reserved. Proprietary — evaluation and internal use only. DRAFT — final license model pending owner decision." plus `license = "LicenseRef-Proprietary"` and `publish = false` everywhere. The real decision (pure proprietary vs source-available (BUSL/PolyForm) vs dual) is a business call the directive does not determine — open question #1.
- **Packaging trajectory:** target `cargo-dist` at M8 for Windows x64 archives + installer (MSI via its WiX support; `cargo-wix` recorded as fallback if dist's installer story disappoints). M0 does not run `dist init` (no remote, no release channel yet) but **locks the constraints that make M8 packaging trivial**: all runtime data (schemas, fixture text, flag table) embedded via `include_str!`; no cdylib/system-lib dependencies without a D-entry (the future `highs` cmake build is the one flagged risk — static-link requirement recorded in D-017); binaries relocatable (checker resolved beside `current_exe`); versioned artifact schemas from day one (`"schema": "routing/1"` etc.).
- **README.md skeleton a stranger can follow:** what it is (route-or-certify, one paragraph from §1.1); status banner (pre-release, milestone table M0–M8 with checkboxes); prerequisites (rustup + msvc toolchain, exact one-liner); build (`cargo build --release`), test (`cargo xtask ci`); run (`ceiling route board.kicad_pcb`, what the exit codes 0–4 mean, per Part XII "1-page: what, how to run, exit codes"); format-support matrix stub (KiCad ✓ planned M1, DSN/SES, Gerber X2/Excellon, Eagle — milestones marked); GUI (`ceiling-gui`); repo map; license note. Kept to one page; the user guide proper is an M8 deliverable (launch STEP 4).

## 17. docs/ tree at M0

`docs/design/m0-skeleton.md` (this note, adopted form), `docs/design/naming.md` (§15), `docs/schemas/log_event.json` + minimal-but-valid stubs for the §4.6 artifact schemas (versioned `*/1`, additive-only evolution rule noted in each `$comment`), `docs/perf/README.md` (empty table + the Part X "profiled evidence only" rule), `docs/design/funnel_trace_expected.txt` placeholder noted for M5.

## 18. M0 acceptance checklist (what "green" means before handoff)

1. `git log` shows clean incremental commits on `main`; `.gitignore`/`.gitattributes` as §1.
2. `cargo xtask ci` fully green on a fresh clone path (all §10 stages), including: clippy `-D warnings`, fmt, both custom lints **with their planted-violation self-tests**, checker line-count gate against the stub, checker dep-whitelist check, ASSUMES_GAP/gap-id greps, schema meta-validation.
3. T-DETERMINISM green: no-op pipeline twice, byte-identical modulo the masked telemetry fields; different-seed run differs.
4. CLI exit-code integration tests green (2/3/0 paths, panic→4).
5. Tolerances module complete with machine-checked clause+direction comments.
6. Seed-stream golden test green; ids test (blake2b known-answer) green.
7. STATE.md / DECISIONS.md (D-001..D-030 drafted) / GAPS.md (5 gaps) committed; README, LICENSE placeholder committed.
8. `cargo check -p ceiling-gpu --features gpu` and `ceiling-gui` build green (seams compile).
9. Every crate/module stub opens with its Part VI/XII header comment (spot-checked by a trivial xtask grep: every `src/*.rs` beginning `//!` containing `§` — mechanical traceability from commit one).

## 19. DRIFT-WATCH (what I was tempted to fudge — §15.1 discipline)

- Tempted to drop the sha256/blake2b split and use blake2b for both (one dep fewer). Didn't: §3.2 names sha256 for seed derivation explicitly; "simplifying" against a normative clause is exactly the drift Law 5's closing charge warns about.
- Tempted to declare the 900-line checker gate on raw lines to look stricter. Chose code-lines with an explicit flag to Dave instead — an unfavorable-to-me honest reinterpretation beats a silently favorable one, but it is still a reinterpretation and Dave should see it.
- Tempted to skip compiling eframe at M0 for CI speed. Kept it, but the honest cost statement is: first uncached CI run pays real compile minutes; if that proves painful the fallback (placeholder crate, eframe at GUI milestone) is pre-recorded, not improvised.
- The determinism-vs-telemetry masking rule (§7) is a spec self-conflict resolution and per §0.4 must be *reported* to Dave, not just recorded — it is in the open questions.

## 20. Open questions for Dave (batched per §0.4)

1. License model for the commercial product (proprietary all-rights-reserved vs source-available vs dual) and the legal copyright holder string.
2. Checker 900-line budget counting convention in Rust: non-blank non-comment (proposed) vs raw physical lines.
3. Confirm the T-DETERMINISM telemetry-masking rule (§7 / D-024) as the resolution of the §3.2-vs-§3.4/Appendix-I conflict.
4. Will a GitHub remote exist during the campaign, or is `cargo xtask ci` the gate of record until M8 packaging?
5. Product/installer naming and versioning scheme for cargo-dist metadata (binary is `ceiling` per Appendix H; the *product* name is a branding call).
6. Windows-only CI until M6, or add an advisory Linux job earlier (catches path/eol assumptions; costs CI time; product target is Windows x64)?
