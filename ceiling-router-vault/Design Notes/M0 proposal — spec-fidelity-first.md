# M0 proposal — spec-fidelity-first

#M0 #law-traceability #law-checker #law-numerics #law-stopping

Date: 2026-07-11. Independent M0 design, lens: **closest faithful remap of the directive's letter** — Part XII layout and Appendix E frozen signatures mapped to Rust names so every later milestone inherits a stable convention; T-\* test names preserved verbatim; Appendix C traceability scaffolding from commit one; Appendix H CLI surface exact; artifact schemas versioned per §4.6.

Sources relied on (per Agent Protocol): `ceiling-router-implementation-prompt.txt` (full, all 462 lines), `launch-prompt.txt` (Dave's overrides, STEP 2/4/6), [[Home]], [[Reference/Agent Protocol]], [[Sessions/2026-07-11 Campaign kickoff]]. No other designer's proposal was read.

---

## 1. M0 gate, restated (Part XI M0 + overrides)

Done means, at `C:\Users\Davi\loom\ceiling-router`: git repo on `main`; cargo workspace mirroring Part XII with every Part VI module present (crate stubs) incl. GUI/GPU; `rust-toolchain.toml` pinned; tolerances module (all §7.3 constants, each with consuming clause + safe direction); §3.3 error taxonomy + §7.6 exit codes; §3.4 JSONL logging with committed `docs/schemas/log_event.json` validated on write AND read; §3.2 seed derivation + blake2b ids; STATE.md / DECISIONS.md / GAPS.md (GAPS seeded from §2.14); CI gates wired and green including checker line gate on a stub, tolerance-literal lint, snap-policy lint, T-DETERMINISM trivially green on a no-op pipeline; `ceiling` CLI stub with the exact Appendix H surface exiting through the taxonomy; docs/{design,schemas,perf}; every module header names its Part VI/XII section. This design note (as synthesized by the judge) also lands in repo `docs/design/m0-skeleton.md` per §0.3.

---

## 2. Repository shape: workspace, crate graph, Law-2 mechanics

**Decision: multi-crate workspace, one crate per Part VI module**, directories named exactly after Part XII's subpackages, so the path `ceiling/homotopy/src/spine.rs` is the letter-faithful image of `ceiling/homotopy/spine.py`. Rationale: (a) path fidelity to Part XII; (b) **Law 2 becomes a Cargo fact** — the checker's import whitelist is checkable from `cargo metadata`, not from convention; (c) the same mechanism generalizes: *every* crate's allowed dependency set is a committed table, so "checker never imports master" and "GUI reads only artifacts/schemas" (override 3: "no side-channels") are CI-enforced dependency facts, not review hopes.

```
ceiling-router/
  Cargo.toml                  # [workspace] + workspace.package + workspace.lints
  Cargo.lock                  # COMMITTED (bin workspace; determinism)
  rust-toolchain.toml
  .gitignore                  # /target  /artifacts
  .gitattributes              # eol policy, §5 below
  LICENSE  README.md  STATE.md  DECISIONS.md  GAPS.md
  ceiling/
    core/                     # crate ceiling-core   — Part XII core/, §4.1 + shared data model
      src/{lib,geom,exact,snap,tolerances,ids,log,error,model}.rs
    io/                       # crate ceiling-io     — Part XII io/ verbatim: kicad, defaults, schemas
      src/{lib,kicad,defaults,schemas}.rs
    formats/                  # crate ceiling-formats — OVERRIDE 2: dsn, ses, gerber_x2, excellon, eagle (stubs)
    physics/
      fits/                   # crate ceiling-physics-fits — fits, fits_generated, kernel (pure evaluators)
      src/…                   # crate ceiling-physics      — compile, calibrate (depends on fits)
    homotopy/  transport/  persist/  sketch/  master/  pricing/
    fiber/  realize/  certify/  level2/        # one crate each, files per Part XII
    checker/                  # crate ceiling-checker — <=900 lines TOTAL incl. its tests
    cli/                      # crate ceiling-cli, [[bin]] name = "ceiling" (Appendix H)
    gui/                      # crate ceiling-gui  — OVERRIDE 3 stub (egui/eframe dep deferred)
    gpu/                      # crate ceiling-gpu  — OVERRIDE 4 stub (wgpu dep deferred)
  fixtures/                   # crate ceiling-fixtures: bins gen_feas1, gen_infeas1, gen_dominate1,
                              #   gen_pair_u, gen_bench_a, gen_bench_b, gen_l2toy (stubs; fixtures are code)
  xtask/                      # crate xtask — the CI gate runner + lints (cargo xtask ci)
  ci/
    deps.toml                 # planned crate-dependency whitelist (ALL crates)
    pins.toml                 # test-body hash pins (T-BOWTIE mechanism, wired at M0)
    lint_allow.toml           # lint allowlist, one justification string per entry
  bench/report/               # Part IX outputs (runner = `ceiling bench` in cli)
  docs/{design/,schemas/,perf/}
  docs/traceability.md        # Appendix C matrix, live from commit one
  artifacts/                  # gitignored
```

**Deviations from Part XII's literal file list, each a DECISIONS entry:** `core/error.rs` (the §3.3 taxonomy needs a home; Part XII names none), `core/model.rs` (§4.2–4.4 shared data-model types — Board/Net/PhysicsSignature/PhysicsBox/Row/Column/Duals — must sit below every consumer so master↔fiber exchange Benders rows without a crate cycle, and `snap::verify_after_snap(obj, rows)` can see `Row`; Law 2's "shares only the data model" makes core the licensed location), `physics/` split into evaluator crate + Stage-0 crate (below), `formats/` (override 2 addition, deliberately OUTSIDE the checker whitelist), `ceiling/tests` remap (Rust convention: unit tests in-crate, integration under each crate's `tests/`, e2e in `cli/tests/`; `tests/{property,regressions,perf}` map to per-crate `proptest` modules, `tests/regressions/` modules, and `cargo xtask perf` respectively — mapping recorded in the remap doc).

**The physics split (mechanical rendering of §6.13's "read-only fit evaluators"):** `ceiling-physics-fits` = {fits, fits_generated, kernel}, pure functions, no I/O; `ceiling-physics` = {compile, calibrate}, depends on fits. The checker whitelist is then exactly three internal crates:

> `ceiling-checker` may depend on: **ceiling-core, ceiling-io, ceiling-physics-fits** — nothing else internal; external allowlist: serde, serde_json (recorded). Enforced by `cargo xtask ci` reading `cargo metadata` against `ci/deps.toml`. Any edit to `ci/deps.toml` requires a D-entry named in the same commit.

Other whitelist rows with teeth from day one: `ceiling-gui → {ceiling-core, ceiling-io, ceiling-formats}` only (front-end over artifacts/schemas, no engine imports); `ceiling-fiber` must NOT depend on `ceiling-master` (Benders rows travel as `core::model::Row`); `ceiling-gpu → {ceiling-core}` (float-side only, §7.1).

**Checker subprocess isolation (I3, T-CHECK-PURE):** checker crate exposes the lib API (`check_routing`, `check_certificate` per E.7); the Appendix H `ceiling check` subcommand wraps it; the pipeline invokes the checker by spawning `current_exe() check …` as a subprocess. Line gate counts **all physical lines of `ceiling/checker/**/*.rs` including its `tests/`** (most conservative counting, no comment/blank games — recorded).

Rejected alternative: single `ceiling` lib crate with modules (most literal to a Python package, but Law 2 then rests on grep, not Cargo — the lens says make the letter mechanical). Rejected: crate-per-file (no clause demands it; noise).

---

## 3. Toolchain, workspace config, eol policy

- `rust-toolchain.toml`: `channel = "<exact stable version installed at init>"` (builder runs `rustc --version` on Dave's machine and pins that specific x.y.z, msvc host), `components = ["rustfmt", "clippy", "llvm-tools-preview"]`. Bump = deliberate D-entry (remap of "deps pinned" in Part XII's pyproject line). Edition 2024. `workspace.package`: version 0.1.0, `publish = false` on every crate, `license-file = "LICENSE"`, `rust-version` = pinned toolchain.
- `[workspace.lints]`: `rust.unsafe_code = "forbid"` (gpu crate will need a per-crate relaxation later — that is its own D-entry, which is the point); `clippy.all = "warn"` promoted to errors by CI's `-D warnings`; **`clippy.unwrap_used`, `clippy.expect_used` = "deny"** in non-test code (nothing may panic past the taxonomy); **`clippy.as_conversions` = "deny"** workspace-wide — all numeric casts route through named helpers in `core::snap` (the sanctioned float→int crossing, §7.2) or `core::exact` widening helpers, which makes a large slice of the snap-policy lint compiler-enforced rather than grep-enforced; `clippy.float_cmp = "deny"` (Law 3: raw float comparisons in feasibility paths are the R1-RISK; advisory paths get scoped `#[allow]` + `ci/lint_allow.toml` justification).
- `.gitattributes`: `* text=auto eol=lf`; `*.rs *.toml *.md *.json text eol=lf`; **`*.kicad_pcb -text`, `*.brd -text`, `*.dsn -text`, `*.ses -text`, `*.gbr -text`** (byte-level round-trip fidelity for T-ROUNDTRIP must never fight git eol conversion); images binary. LF everywhere kills the CRLF byte-compare hazard the Agent Protocol warns about; rustfmt is happy with LF on Windows.
- `.gitignore`: `/target`, `/artifacts`. `Cargo.lock` committed (workspace has bins; locked deps are part of determinism and of "deps pinned").
- Panic strategy: default unwind. `ceiling` main installs a panic hook: log a JSONL `internal_error` event, attempt a repro dump (below), exit 4. A panic IS an InternalError escaping the taxonomy — the hook makes even that exit honest.

---

## 4. Appendix E → Rust: the frozen-signature mapping convention

A committed remap doc `docs/design/api-mapping.md` (mirrored to vault) is itself a versioned, frozen artifact: changing a row after its milestone closes requires a D-entry + schema bumps, exactly per Appendix E's own rule. Rules:

1. **Names are preserved character-for-character.** Appendix E is already snake_case; `orient`, `in_circle`, `dist2_pp`, `tangent_feasible`, `content_hash`, `event`, `parse`, `emit`, `validate`, `write_artifact`, `read_artifact`, `thermal_area_mil2`, `z0_microstrip`, `zdiff_microstrip`, `build_spines`, `compute_constants`, `word_budget`, `reduce`, `concat`, `crossings_of`, `extract_cut`, `ridges`, `seed_pool`, `demand`, `earliest_positions`, `separate`, `price`, `choose`, `children`, `taut`, `solve_fiber`, `heating_rows`, `place`, `emit_bands`, `assert_perpendicular`, `skew`, `serpentine`, `to_routing`, `verdict`, `menu`, `write`, `check_routing`, `check_certificate`, `decide_sketch` land verbatim as Rust fn names; classes (`Master`, `BoardBundle`, `TransportResult`, `FunnelResult`, `FiberResult`, `CheckerVerdict`, `Stage0Result`, `SpineConsts`, `DemandResult`) land verbatim as structs with identical field names.
2. **Module path map:** `ceiling/x/y.py` → crate `ceiling-x`, module `y` (`ceiling_master::chain_dag::demand`). Part XII path fidelity at the filesystem level per §2.
3. **Type map (fixed table):** `Optional[T]` → `Option<T>`; `list` → `Vec`; `dict` → `BTreeMap` (this is also the §3.2 sorted-iteration law made structural — no HashMap in any serialized or iterated-for-effect position); `tuple[float,float]` enclosure → `Enclosure { lo: f64, hi: f64 }` (recurring semantic type; named struct recorded as the one deliberate departure from raw tuples); exceptions → `Result<T, CeilingError>`; `Feasible|Infeasible|Unknown` unions → dedicated enums; `**fields` → `&[(&str, serde_json::Value)]`.
4. **"Frozen" means:** name, parameter names and order, and semantic types under the table above. Concrete Rust signatures freeze at each module's owning milestone (after its §0.3 design note), because inventing full §4 types at M0 to decorate stubs would freeze guesses. At M0, each stub module file carries its Appendix E surface **verbatim as a doc comment block** plus the header naming its Part VI/XII section.
5. **M0 implements its own Appendix E rows for real:** `core/tolerances` (constants), `core/ids::content_hash`, `core/log::event`, `core/snap::snap_pt` (round-half-even), `io/schemas::{validate, write_artifact, read_artifact}`. `core/snap::verify_after_snap` lands as a typed stub over `core::model::Row` (M1 fills it).
6. Traceability doc-comment convention (Law 1 remap of the docstring rule): `/// Implements: <id> (§ref)` — greppable, parsed by the trace gate.

---

## 5. Tolerances module (`core/tolerances.rs`)

Constants only, no logic (E.1's "constants only, no code"). Every entry: value, consuming clause, **safe direction**. The full §7.3 table at M0:

| const | value | consuming clause | safe direction (comment shipped verbatim) |
|---|---|---|---|
| `TOL_OUTLINE_NM: i64` | 1000 | §4.5/§6.2 outline chaining; §7.4 collinear jitter | fail-closed: gaps beyond tol → InputError, never silently bridged; jitter applies to OBSTACLE side only (grows obstacles) — conservative-for-feasibility |
| `SNAP_GUARD_NM: i64` | 2 | §7.2 snapping | pre-tightens float-side rows → can only forfeit solutions, never legality — conservative-for-feasibility |
| `TOL_SAG_NM: i64` | 500 | §6.11.7 emission / §6.13.1 checker debit | checker demands MORE separation by exactly the sagitta — conservative-for-feasibility; the one sanctioned tolerance transfer |
| `TOL_ARC_RAD: f64` | 1e-4 | §6.11.3 arc→chord degeneration | chord ⊂ convex hull of arc: consumption/separation monotone under replacement — safe by §6.11.3 |
| `TOL_ROW: i64` | 1 (nm-equiv) | §6.8.2 separation ordering | ordering-only: rows themselves are exact; value can never change validity, only which violated row enters first |
| `TOL_PRICE: f64` | 1e-9 (rel) | §6.9.4 reduced-cost threshold | errs toward admitting more columns; residual pricing slack is absorbed by the enclosure-reported gap (§6.12.5), never by the LB claim |
| `TOL_FIBER: f64` | 1e-8 | §6.10.2 KKT residual | convergence declaration only; the exact re-separation pass is the safety net regardless of this value |
| `EPS_GK: f64` | 0.08 | §6.5.2 MWU accuracy | affects LB tightness, never soundness (LB stays a valid lower bound at any eps) |
| `EPS_OPT: f64` | 1e-3 | §7.3/Appendix H requested gap | user accuracy knob; soundness independent |
| `L2_DEPTH_MAX: u32` | 40 | §6.14.2 | exhaustion → Unknown, never a verdict — smaller depth means more Unknown, never wrong answers |
| `PERTURB_REL: f64` | 1e-7 | §6.12.4 degenerate dual prices | prices widen to intervals under degeneracy — report intervals, never points |
| `FRONTIER_MAX: u64` | 5_000_000 | §7.4 lift frontier | overflow → escalate ε and REPORT degradation; never silent state drops |
| `POOL_INIT: usize` | 3 | §6.7 | advisory stage only; Stage 3 regenerates anything missed — correctness-free |
| `fn grid_r_max(max_pitch_nm, board_diag_nm) -> i64` | max(2·pitch, diag/400) | §6.5.1 | discretization coarseness → LB tightness only, soundness via exact edge capacities |

Noted, not homed here: `APRON_LEN_MAX` is a **Rules field** (§4.2, §6.11.5), user-suppliable, with no §7.3 value — declaring it a tolerance would double-home it; it lands with rules ingestion (M1/M5) and this note records the exclusion so it isn't "discovered missing."

The tolerance-literal lint (§10 below) enforces that these constants are defined here and nowhere else.

---

## 6. Error taxonomy (§3.3) in Rust + exit codes (§7.6)

```rust
// core/error.rs — Implements: §3.3, §7.6
pub enum CeilingError {                       // the FAILURE channels (4 of the 5)
    Input(InputError),                        // file, line/token, nearest supported alternative
    ModelBoundary { request: String, reserved_interface: &'static str },
    OpenProblem { gap_id: GapId },            // gap_id must exist in GAPS.md (CI grep)
    Internal(InternalError),                  // always fatal; carries repro-dump hook
}
pub struct Unknown { pub reason: String, pub retry_hint: String }
pub enum Decision<T> { Decided(T), Unknown(Unknown) }   // Unknown is a RESULT
```

- **Unknown stays a result at the type level:** `Unknown`/`Decision` deliberately do NOT implement `std::error::Error` and cannot be embedded in `CeilingError`, so `?` can never launder an Unknown into a failure. Decision procedures return `Result<Decision<T>, CeilingError>` — the two axes (declined vs failed) are structurally distinct.
- **Exit mapping** (Appendix A codes are law): Routed→0, CertifiedInfeasible→1, `Input`→2, `Unknown`→3, `Internal`→4. The two channels the directive leaves unmapped are decided and recorded: **ModelBoundary→2** (an input-scope condition: the request exits v1 scope, kin to InputError; the report names the reserved interface) and **OpenProblem→3** (the run is undecided because mathematics is open — the honest reading of "undecided"). Report's final line = one of the five §7.6 states verbatim; `fn exit_code(...) -> std::process::ExitCode` is the single mapping site, unit-tested.
- **`InternalError` repro hook (M0-wired):** constructor takes `context: serde_json::Value`; before exit it writes `artifacts/repro/<run_id>-<hash>.json` (minimization is the owning module's later duty; the channel + directory + fatality contract exist from M0).
- **Unimplemented paths** (the directive's NotImplementedError success-state, §0.1): remapped to `Unknown { reason: "not implemented: <module> (Part VI §x); lands at M<k>", retry_hint: "build milestone M<k>" }` → exit 3. Rationale: keeps the taxonomy at exactly five channels; a not-yet-built stage "declining within budget zero" is honest, never a panic, and CLI stubs get a real parseable verdict line. `todo!()`/`unimplemented!()` macros are banned by grep lint in non-test code.
- No `thiserror`/`anyhow`: enums are small, `Display` impls are hand-rolled — zero deps for the taxonomy, fully auditable (recorded).
- Silent-fallback prohibition: `core::log` gains `warn_degraded(clause: &'static str, …)` — the only sanctioned degraded-path logger; its `clause` field is schema-required, so every degradation names its authorizing clause (§3.3 last sentence made structural).

---

## 7. JSONL logging (§3.4)

**Decision: hand-rolled JSONL writer, not `tracing` + JSON layer.** Rationale: Appendix E fixes the surface (`event(kind, **fields)`); the schema is ours and committed (`docs/schemas/log_event.json`); `tracing`'s JSON output shape is an implementation detail of a third-party layer and would make the committed schema chase a dependency. ~120 lines: `core/log.rs` holds a per-run sink (buffered file + optional stderr echo), `event(kind, fields)` builds a `serde_json::Value` with struct-ordered core fields and BTreeMap payload (deterministic key order), writes one `\n`-terminated line.

Schema `log_event/1` (additive-only evolution within v1, per §4.6's rule): required `schema, seq (u64, monotone), ts (rfc3339), run_id, module, kind`; optional `wall_ms, rss_bytes (nullable), payload (object)`, and for `kind="warning_degraded"` a required `clause`. Peak-RSS on Windows needs a `GetProcessMemoryInfo` call — deferred with `rss_bytes: null` at M0 and a D-entry (tiny `windows-sys` feature-scoped call at M3 when budgets start being measured; not worth the dep before anything is measurable).

**Validated on write AND read:** in tests and debug builds every emitted line is validated against the compiled schema before write; a reader `core::log::read_events(path)` validates every line on read; the M0 test writes a stream, reads it back validated, and asserts a hand-corrupted line is rejected with the JSON-pointer path in the error. Release-mode write-validation stays ON until profiling proves it matters (Q1 doctrine: auditability over speed; any later relaxation is a D-entry).

Logs vs T-DETERMINISM: see §11 — artifacts byte-compare; logs compare after stripping the three volatile fields (`ts`, `wall_ms`, `rss_bytes`), so event ORDER and CONTENT are also determinism-checked, stronger than excluding logs entirely.

---

## 8. Seeds, ids, hashing (§3.2)

- **Seed derivation, letter-exact:** CLI `--seed` (u64, default 0) → per-module stream seed = `sha256(le64(seed) || module_name_utf8)` → `ChaCha20Rng::from_seed(digest[..32])`. Module names = the Part XII crate/module names, registered in one const table. Adding a module never perturbs another's stream (independent derivation, no sequential draws). numpy `Generator` remap = `rand_chacha::ChaCha20Rng`, chosen over `StdRng` because StdRng's algorithm is explicitly not stable across `rand` versions — exactly the drift §3.2 exists to prevent (recorded).
- **Content-hash ids:** `core/ids::content_hash(&impl Canonical) -> Id` = blake2b, 256-bit digest, lowercase hex. `Canonical` trait yields canonical bytes = compact JSON, all maps BTreeMap-sorted, **integers only — floats are banned from canonical forms** (asserted): ids hash identity fields (exact/combinatorial data), never cached float costs; each type's identity-field list is declared where the type lands, with the rule recorded now.
- Iteration-order law: `BTreeMap`/sorted `Vec<Id>` everywhere ids are iterated; no `HashMap` in any path that feeds artifacts, logs, or decisions (clippy + review; the M0 no-op pipeline already exercises it).

---

## 9. Artifact schemas (§4.6), run identity, snapping skeleton

- `docs/schemas/` at M0 commits **all** §4.6 schema files at version `…/1`, bodies from Appendix F where given, minimal-but-versioned drafts where abridged: `physics_boxes.json`, `transport.json`, `sketch_pool.json`, `master_state.json`, `fiber_result.json`, `routing.json`, `certificate.json`, `repairs.json`, plus `log_event.json` (§7) and one M0 addition `run_manifest.json` (D-entry): `{schema:"run_manifest/1", run_id, seed, board_sha (blake2b of input bytes), flags: [ {name, value, default, overridden} ], toolchain, crate_versions, seed_streams: {module: first_u64} }`. Evolution rule additive-only within v1; any removal = major bump + D-entry (verbatim §4.6).
- `io/schemas.rs` implements E.2 now: `validate(kind, payload)` (compiled JSON Schemas via the `jsonschema` crate, embedded with `include_str!` so binaries are self-contained; a meta-test asserts embedded == committed files), `write_artifact(run, stage, kind, payload)` → `artifacts/<run_id>/<stage>/<kind>.json`, validate-on-write; `read_artifact(path)` validate-on-read. Canonical writing: compact, struct-ordered/BTreeMap keys, `\n` terminated — byte-stable.
- **`run_id` = blake2b(board bytes ‖ canonical flag table ‖ le64(seed))** — no timestamps anywhere in artifact paths or bodies (timestamps live only in logs). This is what makes T-DETERMINISM's byte-compare on `artifacts/<run_id>/…` even possible; recorded as the deterministic rendering of §3.4's `<run_id>`.
- `RunCtx` (E.2 references it) lives in `core::model`: run_id, out dir, seed, flag echo — shared by io/schemas, cli, later stages.
- `core/snap.rs` at M0: `snap_pt` (round-half-even f64→i64 nm, unit-tested on ties and negatives), the named integer-cast helpers (the `as_conversions` escape hatch), and a typed `verify_after_snap` stub. Ad hoc rounding anywhere else = lint error from day one (§10).

---

## 10. CI: `cargo xtask ci` + the two custom lints

**Shape: `cargo xtask ci` is the single canonical gate; a committed `.github/workflows/ci.yml` is a thin wrapper that only runs `cargo xtask ci` on `windows-latest`.** Rationale: the repo is local-only today; xtask makes the gate real NOW on Dave's machine (and a committed pre-push hook installable via `cargo xtask install-hooks`, advisory), while the Actions file guarantees zero drift the day a remote exists — one source of gate truth. Gate list (each prints PASS/FAIL; any FAIL = nonzero exit):

1. `cargo fmt --all --check`
2. `cargo clippy --workspace --all-targets -- -D warnings`
3. `cargo test --workspace` (includes T-DETERMINISM, see §11)
4. **Checker line gate (T-CHECK-SIZE, live at M0 against the stub):** total physical lines of `ceiling/checker/**/*.rs` incl. its tests ≤ 900.
5. **Tolerance-literal lint** (below).
6. **Snap-policy lint** (below).
7. **Dependency-whitelist check:** `cargo metadata` vs `ci/deps.toml` for every workspace crate; the checker row is Law 2, the gui row is override 3's no-side-channel clause.
8. Grep gates: `ASSUMES_GAP(` appears nowhere outside `tests` (§2.14); every `OpenProblem` gap_id literal exists in GAPS.md (§7.6); `todo!`/`unimplemented!`/`panic!` absent from non-test library code.
9. **Trace gate:** `docs/traceability.md` parses; every `/// Implements:` tag in source names a matrix-known clause; every matrix row marked `landed` has its named T-\* test present (via the name bijection, §14).
10. **Hash-pin gate:** for each entry in `ci/pins.toml`, sha256 of the named test function's body text matches; changing a pinned body requires editing the pin in the same commit as a D-entry (mechanism wired at M0 so T-BOWTIE inherits it at M5; T-DETERMINISM's body is pinned at M0 as the mechanism's live demonstration).
11. Schema sanity: every `docs/schemas/*.json` compiles as a valid JSON Schema; embedded copies match committed files.
12. Coverage report (cargo-llvm-cov), enforcement per §12.

**Tolerance-literal lint (remap of the ruff custom rule, §3.1):** implemented as an xtask source scan (~100 auditable lines), NOT dylint. Rule: in non-`#[cfg(test)]` code of the feasibility-path crates (core, io, physics\*, homotopy, transport, sketch, master, pricing, fiber, realize, certify, checker, level2): (a) float literals with magnitude < 1e-2 are forbidden outside `core/tolerances.rs`; (b) declarations of `*_NM`/`TOL_*`/`EPS_*` constants outside `core/tolerances.rs` are forbidden; (c) `f64::EPSILON` is forbidden everywhere. False-positive policy: legitimate math constants (physics-fit coefficients in `fits.rs`/`fits_generated.rs` — they are calibrated coefficients with provenance comments per Q28, not tolerances) are covered by **path-scoped entries in `ci/lint_allow.toml`, each carrying a mandatory justification string naming the licensing clause**; an allowlist entry without a clause reference fails the lint itself. dylint (true AST lint) is recorded as the upgrade path if the allowlist grows past ~20 entries — a grep we can read beats an AST pass we trust blindly, at M0 sizes.

**Snap-policy lint (§7.2 "ad hoc rounding anywhere else is a lint error"):** two layers. Compiler layer: `clippy::as_conversions = deny` forces every numeric cast through the named helpers in `core::snap` (their bodies carry the single scoped allow). Grep layer: `.round()|.floor()|.ceil()|.trunc()|round_ties_even` tokens forbidden outside `core/snap.rs` in the same crate set, same allowlist mechanism. Together: a float can only become stored geometry via `snap_pt` + `verify_after_snap`, and CI can prove it.

---

## 11. T-DETERMINISM at M0: the exact no-op pipeline

The M0 pipeline must be a no-op that still exercises every determinism mechanism that later stages will inherit. `ceiling route <board> --out DIR --seed S` at M0:

1. Read input file as opaque bytes (ingest is M1) → `board_sha`.
2. Build `RunCtx`: run_id per §9 (content-derived, no clock).
3. Open the JSONL log; emit `run_start` with the full flag-echo.
4. For stage 0..=5 in order: emit `stage_start` / `stage_end` events (stages are honest no-ops — they compute nothing and claim nothing).
5. Draw one `u64` from every registered module's derived RNG stream, in sorted module-name order → `seed_streams` map.
6. `write_artifact(run_manifest/1)` (schema-validated).
7. Write `report.md` in the exact Appendix I section order; VERDICT line: `UNDECIDED: pipeline not implemented (M1–M7); budget spent: none; to proceed: build M1` — one of the five §7.6 states verbatim, parseable from day one; DETERMINISM section lists seed + artifact hashes.
8. Exit 3.

**T-DETERMINISM (name preserved; `t_determinism`):** an e2e test in `cli/tests/` that runs the real binary (`CARGO_BIN_EXE_ceiling`) twice as subprocesses on a tiny committed placeholder board (`ceiling/cli/tests/data/noop_placeholder.kicad_pcb` — explicitly NOT pretending to be FEAS-1; the test re-targets FEAS-1 at M1 when `gen_feas1` lands, per §3.2), same seed, two out dirs; asserts: exit code 3 twice; **byte-identical** file trees under `artifacts/` (every file, recursive, including report.md); log streams identical after stripping the three volatile fields (`ts`, `wall_ms`, `rss_bytes`). Meaningfulness at M0: it already catches map-ordering nondeterminism, hash instability, seed-derivation drift, float-formatting drift, and path/eol contamination — the whole §3.2/R10-RISK class — and every later stage that writes a real artifact automatically deepens the same test with no test rewrite.

---

## 12. Coverage: honest story on Windows

Tool: **cargo-llvm-cov** (works on windows-msvc with `llvm-tools-preview`; installed tool, not a dependency). The §8.1 gate (≥85% on core, checker, master, fiber, realize) cannot be honestly enforced on stubs — faking it with trivial tests would be drift. Decision, recorded: **coverage is measured and printed from M0 for the whole workspace; the 85% threshold attaches per crate at the close of its owning milestone** (core→M1, master→M4, fiber+realize→M5, checker→M6), encoded in a table inside xtask so the gate flips from ADVISORY to ENFORCED automatically at each milestone, with the directive's own carve-out (solver numerical loops may be lower, justified in the xtask table comments — the remap of "justify in CI config comments"). Until then the coverage step prints the table and passes. This is the §0.1 doctrine: an honest "not yet enforced, here's when" beats a green lie.

---

## 13. STATE.md / DECISIONS.md / GAPS.md initial content

- **STATE.md** (§15.1 schema): `DONE` (M0 gate items by name as they land), `IN-FLIGHT`, `NEXT` (M1 gate items: T-EXACT-\*, T-INGEST-\*, T-ROUNDTRIP, mini fixture), `DRIFT-WATCH` (seeded with this note's §17).
- **GAPS.md** seeded verbatim from §2.14: `T2.2-Q` (cuts-alone sufficiency; the Level-2 triangulation quantifier renders it per §6.14.3), `T4.2` (continuum CQ; listed for completeness, irrelevant to discrete implementation), `C2` (combing/ħ→0 rate; motivates only), `V2-NONGENERIC` (flat via families → candidate SETS + DEGENERATE flag), `RETURN-PATH` (Session-11 scope; reserved interfaces only). Columns: gap_id → statement, status, owning theorem/session, honest wrapper (`OpenProblem`/`Unknown`). The CI gap-grep keys off these ids.
- **DECISIONS.md**, numbered/dated/rationale/alternatives. M0 slate (one per override remap + per dependency, as required):
  - **D-001** Language remap: Rust; naming convention + `docs/design/api-mapping.md` as the frozen Appendix E rendering; pytest/hypothesis→cargo test/proptest, mypy→type system+clippy, ruff→rustfmt+xtask lints (the full STEP-2 table).
  - **D-002** Crate graph: crate-per-Part-VI-module; physics evaluator/compile split as the mechanical rendering of §6.13 "read-only fit evaluators"; `core/model.rs` + `core/error.rs` additions; `ci/deps.toml` whitelist enforcement (Law 2 as a Cargo fact).
  - **D-003** Multi-format I/O (override 2): `ceiling-formats` crate outside the checker whitelist; per-dialect InputError discipline; T-INGEST-\*/T-ROUNDTRIP-style tests per format at their milestones. Open sub-question flagged (see Open Questions #1).
  - **D-004** GUI (override 3): egui/eframe; gui crate stub at M0 **without** the eframe dependency (dep lands at the GUI milestone — "deferred-but-recorded"); artifacts/schemas-only contract enforced via deps.toml.
  - **D-005** GPU (override 4): **wgpu primary** (float-side compute + it is also egui's render backend → one GPU stack), cudarc recorded as the alternative if 3090-specific CUDA perf proves decisive at the GPU milestone; dep deferred; float-side-only licensing per §7.1 restated; every GPU result feeding a decision passes exact re-verification; non-bit-deterministic kernels ship CPU-default behind `--gpu`.
  - **D-006** LP stack: `highs` crate (override names it preferred), dependency deferred to M3 (§6.5.4 exact LP is its first consumer); Windows-msvc build prerequisites (cmake/C++ toolchain) flagged as a setup risk to verify before M3.
  - **D-007** **RESERVED**, deliberately number-aligned with the directive's own citation (§6.8.1 "presolve off when extracting Farkas rays — DECISIONS.md D-007 territory"): HiGHS presolve policy during Farkas extraction, decided at M4. Keeping the directive's greppable cross-reference intact is cheap and exactly this lens's job.
  - **D-008** Taxonomy shape (§6 above): `Decision<T>` keeps Unknown a result at type level; exit mapping incl. ModelBoundary→2, OpenProblem→3; unimplemented→Unknown/exit-3; panic hook→4; no thiserror.
  - **D-009** Logging: hand-rolled JSONL over tracing; `log_event/1`; write+read validation; rss_bytes null at M0 (windows-sys call deferred to M3); logs determinism-checked volatile-field-stripped.
  - **D-010** Randomness & hashing: sha256 seed tree (letter of §3.2), ChaCha20Rng (StdRng instability rationale), blake2b-256 ids, canonical-JSON-no-floats rule. Deps: `sha2`, `blake2`, `rand_core`, `rand_chacha`.
  - **D-011** Deps: `serde`, `serde_json` (artifacts/logs), `jsonschema` (validate on write AND read is the letter; hand-rolling a schema validator is un-audited risk).
  - **D-012** Dep: `clap` (Appendix H surface + generated help); flag-defaults table as the single const source feeding clap, report echo, and the flag-coverage test. `--gpu` added to the surface per override 4 (recorded surface addition).
  - **D-013** CI shape: xtask-canonical + Actions-wrapper + optional hooks (§10 rationale).
  - **D-014** Lints: grep-based xtask lints with clause-carrying allowlist; clippy `as_conversions`/`unwrap_used`/`expect_used`/`float_cmp` denies; dylint as recorded upgrade path.
  - **D-015** Coverage: cargo-llvm-cov; milestone-attached thresholds (§12).
  - **D-016** Toolchain pin + bump policy; edition 2024; Cargo.lock committed.
  - **D-017** eol policy: LF via .gitattributes; board formats `-text`; determinism rationale.
  - **D-018** LICENSE/packaging (§15 below) — **FLAG FOR DAVE**.
  - **D-019** T-\* name bijection + hash-pin mechanism (§14).
  - **D-020** run_id derivation, `run_manifest/1` schema addition, no-clock-in-artifacts rule.

---

## 14. Traceability scaffolding + T-\* names verbatim

- `docs/traceability.md` commits the Appendix C initial matrix **verbatim** as its seed rows, one row per theorem: theorem → module → function → test, plus a STATUS column (`planned` at M0, `landed` thereafter). The trace gate (§10 item 9) keeps it honest both directions: code tags must name matrix clauses; landed rows must have existing tests.
- **T-\* names:** Rust identifiers cannot contain `-`, so the convention is a **mechanical bijection**: `T-BOWTIE` ⇄ `t_bowtie`, `T-T1-FD` ⇄ `t_t1_fd`, `T-DETERMINISM` ⇄ `t_determinism` (lowercase, `-`→`_`; reverse: uppercase, `_`→`-`). The bijection is implemented once in xtask and used by the trace gate — the verbatim directive name is thus recoverable mechanically and appears verbatim in the matrix, test doc comments (`/// Test: T-BOWTIE (§2.5, §6.11)`), and CI output. Every §8.2-mandated name exists in the matrix from commit one.
- **Hash-pin mechanism** (R15-RISK, §8.2): `ci/pins.toml` maps test path::fn → sha256(function body text); gate live at M0, pinning `t_determinism` as the working demonstration; `t_bowtie` gets pinned the day it lands (M5). Changing a pinned body without a same-commit D-entry fails CI.

---

## 15. LICENSE & packaging stance (decide, record, flag)

The end state is a commercial product (STEP 4). M0 stance: `LICENSE` = proprietary placeholder ("Copyright © 2026 Dave Baum. All rights reserved. Unlicensed for redistribution.") with `license-file` in workspace.package and **`publish = false` on every crate** (mechanical guard against accidental crates.io publication of a commercial codebase). README carries a "License: proprietary — final terms TBD" line. **Flagged for Dave (D-018):** legal entity name, real EULA text for the installer, and third-party license inventory (cargo-about at the packaging milestone) are his calls; nothing at M0 blocks on them.

---

## 16. M0 test list (named before implementation, §0.3)

| test | asserts |
|---|---|
| `t_determinism` (T-DETERMINISM, hash-pinned) | §11: double run, exit 3 ×2, byte-identical artifacts, volatile-stripped-identical logs |
| `t_check_size` (T-CHECK-SIZE) | xtask line gate ≤900 vs checker stub (gate live, counted number printed) |
| `t_seed_derivation` | known-answer vectors: sha256(le64(0)‖"core") prefix → fixed first ChaCha20 u64s; module independence (adding a name changes nothing else) |
| `t_content_hash_stable` | blake2b vectors; BTreeMap key order invariance; float-in-canonical panics |
| `t_snap_round_half_even` | ties 2.5→2, 3.5→4, negatives, ±0.5 ULP neighbors |
| `t_tolerances_documented` | xtask lint asserts every §7.3 constant carries clause + safe-direction doc lines |
| `t_log_write_read_validate` | write stream → read back validated; corrupted line rejected with pointer path |
| `t_exit_codes` | the single mapping fn: all five states → 0..4; ModelBoundary→2, OpenProblem→3 |
| `t_cli_surface` | every Appendix H subcommand parses; unknown flag → InputError/exit 2; each stub subcommand exits 3 with an UNDECIDED line, never panics |
| `t_flag_table` | clap surface ≡ flag-defaults const table (no dead/undocumented flags); defaults echoed into report.md verbatim |
| `t_run_manifest_schema` | manifest validates; run_id stable across runs, changes when seed/flags/board change |
| `t_report_skeleton` | Appendix I section order exact; final line one of the five §7.6 states verbatim |
| xtask self-checks | deps.toml matches metadata; pins verify; schema files compile; allowlist entries all carry clause strings |

---

## 17. DRIFT-WATCH (what I was tempted to fudge)

1. Tempted to give stubs fake typed Appendix E signatures to look "frozen" at M0 — refused: freezing guessed types before each module's §0.3 design note would be drift wearing fidelity's clothes; the convention doc freezes, milestones freeze signatures.
2. Tempted to enforce 85% coverage on stubs with padding tests — refused; milestone-attached thresholds recorded instead.
3. Tempted to skip the Actions file since the repo is local-only — kept it as a thin xtask wrapper so gate truth has one home.
4. Tempted to put Unknown in the error enum for ergonomic `?` — refused; §3.3 says result, the type system now says it too.

## 18. Open questions (genuinely underdetermined by directive + overrides)

1. **Checker whitelist × override formats:** §6.13 whitelists `io/kicad`; override 2 adds DSN/Eagle boards. When a non-KiCad board is checked, does the whitelist extend per-format (checker grows format deps), or do non-KiCad ingests convert to a canonical board representation the checker consumes via `ceiling-io`? Materially affects the checker's audit surface; needs Dave/the directive-conflict rule before the DSN milestone (not before M1).
2. **LICENSE/EULA identity:** legal entity, product name for the installer, commercial license text — Dave-only inputs (D-018 placeholder is safe meanwhile).
3. **wgpu vs cudarc revisit criterion:** wgpu decided as primary; if 3090-specific CUDA throughput on Stage-1/pricing sweeps proves decisive, is a cudarc backend worth a second GPU codepath (against T-DETERMINISM's fixed-order-reduction burden ×2)? Product-priority call at the GPU milestone.

---

*Builder note: do not create the repo from this note until the judge synthesizes the three proposals; this note's repo-affecting content then lands as `docs/design/m0-skeleton.md` + the D-001..D-020 slate.*
