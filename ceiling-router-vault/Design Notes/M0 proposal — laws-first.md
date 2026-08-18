# M0 proposal — laws-first

#M0 #law-traceability #law-checker #law-numerics #law-stopping

**Lens**: mechanical enforcement of the five laws. Every law becomes a build-system fact, a type-system fact, or a CI-verified fact — never a convention.

**Sources read in full**: `ceiling-router-implementation-prompt.txt` (all 462 lines), `launch-prompt.txt` (Dave's overrides, STEP 2/4/6), [[Home]], [[Reference/Agent Protocol]], [[Sessions/2026-07-11 Campaign kickoff]]. No other designers' proposals were read (independence requirement).

**Repo target**: `C:\Users\Davi\loom\ceiling-router` (builder creates; this note prescribes). The repo copy of this note lands at `docs/design/m0-skeleton.md` (Part XII: design note before implementation; M0 scope item 10).

---

## 0. Design stance: each law as a mechanical fact

| Law | Mechanical enforcement at M0 |
|---|---|
| 1 Traceability | Crate-header lint (every `crates/*/src/lib.rs` must open `//! Implements: Part VI §…` — xtask fails otherwise); `Implements:` doc-line convention for nontrivial fns; Appendix-C matrix stub committed. |
| 2 Checker | Checker is its own **crate**; its import whitelist is its `Cargo.toml` — `cargo xtask whitelist` asserts via `cargo metadata` that the checker's dependency closure ⊆ the frozen whitelist (internal AND external deps). 900-line gate counts physical lines of every `.rs` under `crates/checker` incl. tests. |
| 3 Honest numerics | `Nm(i64)` newtype with **no** `From<f64>` anywhere; the only float→int constructor is `ceiling-snap::snap()`. Clippy `cast_possible_truncation/cast_sign_loss/cast_precision_loss` = deny workspace-wide, allowed only inside `ceiling-snap`. `clippy::float_arithmetic` = deny inside exact-side crates. Enclosure type `Enc{lo,hi}` with `next_down/next_up` outward rounding. Tolerance-literal lint (syn-based). |
| 4 Disk invariant | M0 ships the **hash-pin mechanism** (`xtask/pins.toml`: blake2b of named test fn bodies, verified in CI) so T-BOWTIE can be pinned the day it lands (M5), per §8.2. Empty at M0 by design. |
| 5 Stopping | `Unknown` is an `Ok`-channel type (`Outcome::Unknown`), structurally impossible to `?`-propagate as an error; `clippy::todo/unimplemented/panic/unwrap_used/expect_used` = deny, so a stub *cannot* panic — it must exit through the taxonomy. `ASSUMES_GAP(` grep + gap-id↔GAPS.md cross-check in xtask. |

---

## 1. Workspace vs single crate; the crate graph (Law 2)

**Decision: cargo workspace, one crate per Part VI/XII module (33 members).** A single crate cannot stop `use crate::master` inside a checker module — visibility is not an import wall. Separate crates make the whitelist a **Cargo dependency fact**: violating it is a compile error or a red `cargo xtask whitelist` gate. Rejected alternative: fat `core` crate (would put router machinery transitively inside the checker's closure and blunt the whitelist).

Package names `ceiling-<name>`, dirs `crates/<name>`, binary `ceiling`. Every crate opens with its Part VI/XII header comment (lint-enforced).

### Whitelist tier (the ONLY crates `ceiling-checker` may depend on)

Rust remap of §6.13's "core/exact, core/geom, io/kicad, physics fit evaluators (read-only)" plus the inevitable shared substrate, each recorded:

| Crate | Part VI/XII | Contents |
|---|---|---|
| `ceiling-geom` | §4.1 | `Nm(i64)`, `Nm2(i128)`, `Pt`, `Seg`, `Arc`, `Polyline`, `Polygon`, `Band`, `Enc{lo,hi}`. No float construction of geometry (type fact). |
| `ceiling-exact` | §6.1 | orient / in_circle / dist2_* / seg_intersects / tangent_feasible / length_enclosure. `clippy::float_arithmetic = deny` except the scoped-`#[allow]` enclosure module. |
| `ceiling-tolerances` | §7.3 | Constants only, no code (per Appendix E.1). See §5 below. |
| `ceiling-ids` | §3.2 | blake2b content-hash `Id`; `IdOrdMap/IdOrdSet` (BTree-backed, sorted-id iteration — determinism structural). |
| `ceiling-model` | §4.2–4.4 | Board, Stackup, ClearanceTable, ViaCatalog, Net, PhysicsSignature, PhysicsBox, Routing/Certificate payload types (serde). |
| `ceiling-fits` | §6.3 evaluators | thermal_area_mil2, z0_*, zdiff, K, K_hat, band() — pure read-only evaluators, **split from the Stage-0 compiler** precisely so the checker can evaluate fits without importing compile logic. |
| `ceiling-verdict` | §3.3/§7.6 | Error taxonomy + exit codes + `Outcome::Unknown` (see §6). |
| `ceiling-artifacts` | §4.6 / io/schemas | JSON-Schema validate on write AND read; write_artifact/read_artifact; RunCtx paths. |
| `ceiling-io-kicad` | §4.5/§6.2 | kicad_pcb parse/emit (M1). |

External deps allowed to the checker: `serde, serde_json, jsonschema, blake2, thiserror` — pinned in `xtask/whitelist.toml`; any new external dep of the checker fails CI. Note what is **absent**: `ceiling-log` (checker purity I3 — the checker prints its verdict to stdout, emits no log events), `ceiling-seed` (the checker structurally has no RNG), `ceiling-snap` (the checker never snaps — it measures).

### Router tier (stubs at M0 unless noted)

`ceiling-snap` (§7.2 — the one sanctioned float→int crossing; real at M0), `ceiling-log` (§3.4; real), `ceiling-seed` (§3.2; real), `ceiling-physics` (§6.3 compiler), `ceiling-homotopy` (§6.4), `ceiling-transport` (§6.5), `ceiling-persist` (§6.6), `ceiling-sketch` (§6.7), `ceiling-master` (§6.8), `ceiling-pricing` (§6.9), `ceiling-fiber` (§6.10), `ceiling-realize` (§6.11), `ceiling-certify` (§6.12), `ceiling-checker` (§6.13; stub, gate live), `ceiling-level2` (§6.14), `ceiling-pipeline` (Part V orchestrator; real skeleton at M0 — the no-op pipeline), `ceiling-io-dsn`, `ceiling-io-eagle`, `ceiling-io-gerber` (override 2; separate crates per format so the checker whitelist stays kicad-only — see open question OQ-1), `ceiling-gpu` (override 4; trait + CPU backend only at M0), `ceiling-gui` (override 3; eframe stub window), `ceiling-bench` (Part IX stub), `ceiling-fixtures` (fixtures-are-code generators; `fixtures/noop.kicad_pcb` committed), `ceiling-cli` (bin `ceiling`; real at M0), `xtask` (CI automation, lints, gates).

Workspace root: `[workspace.dependencies]` unifies versions; `[workspace.package]` sets `edition = "2024"`, `publish = false` (mechanical guard against accidental publication of a commercial codebase), `license-file`. `resolver = "3"`.

---

## 2. Law 3 in the type system

- `Nm(i64)` (+ `Nm2(i128)` for squared distances, `MilliKelvin`, `MicroAmp`, `MilliOhm`): arithmetic impls with checked mul into `Nm2`; `Nm::as_f64()` exists (float side may *read* exact values) but **no** float→`Nm` constructor exists outside `ceiling-snap::snap(f64) -> Nm` (round-half-even per §7.2). The compiler is the lint.
- `snap()` + `verify_after_snap()` (stub until rows exist, M4) live only in `ceiling-snap`; SNAP_GUARD_NM pre-tightening documented there.
- `Enc{lo: f64, hi: f64}` in `ceiling-geom` with outward rounding via `f64::next_down/next_up` after every op (stable since Rust 1.86 — toolchain floor). Rejected: interval crates (`inari` etc.) — in-repo helpers preferred per FAQ Q29; recorded, revisit when transcendental (acos/atan2) enclosures land at M5 (argument-interval + monotonicity + ulp fences, tested vs high-precision oracle — design-ahead note, not M0 work).
- `in_circle` needs >i128 width (nm⁴ terms): **hand-rolled two-limb i256 in `ceiling-exact`**, proptest-verified against `num-bigint` as *dev-dep oracle* (no runtime big-int dep). M1 work, decided now (D-023). Companion guard: `COORD_ABS_MAX_NM` input bound so intermediates are provably in range; violation → InputError (safe direction: reject, never overflow).
- Workspace lints: `unsafe_code = "forbid"` (per-crate override only with a D-entry — GPU later), clippy cast lints deny (allowed only in `ceiling-snap`), `float_cmp` deny, `todo/unimplemented/panic/unwrap_used/expect_used/dbg_macro` deny; `clippy.toml`: `allow-unwrap-in-tests = true`, `allow-expect-in-tests = true`.

---

## 3. Determinism as a structural property

- **Sorted-id iteration**: `ceiling-ids` exports `IdOrdMap/IdOrdSet`; xtask lint bans textual `HashMap`/`HashSet` in non-test workspace code (LINT-ALLOW escape with clause reference; BTree collections are fine). Bans also: `thread_rng`, `from_entropy`, `SystemTime::now` outside `ceiling-log` (timestamps are telemetry-only) and `Instant::now` outside log/bench.
- **Seed tree (§3.2, literal)**: `SeedTree::module(name) -> ChaCha12Rng`, seed = first 32 bytes of `sha256(le64(cli_seed) || b"/" || module_name)`; sub-streams `…/task_id` for parallel determinism (Part X sorted reduce). sha256 for the seed tree (as §3.2 states), blake2b for content-hash ids — two hashes, both recorded. Independence-by-hash means adding a module *cannot* perturb another stream; **T-SEED-PIN** pins golden fingerprints for seed=0 across all registered module names, so any change to the derivation function itself breaks a test.
- **RNG access is structural**: xtask lint forbids `ChaCha12Rng::from_seed`/`seed_from_u64` outside `ceiling-seed` + tests. The checker crate cannot depend on `ceiling-seed` at all (whitelist).
- **Deterministic run ids**: `run_id = blake2b(board_bytes_hash, seed, canonical_flags)` truncated — no wall-clock in any artifact path. Re-running identical inputs targets the same dir (refuse unless `--out` or explicit overwrite). Rejected: timestamped run ids (breaks resume/determinism).
- **T-DETERMINISM comparison policy (D-009)**: byte-identical for all decision-bearing stage artifacts (`artifacts/<run>/<stage>/*.json`); `log.jsonl` compared structurally with `ts_ms`/`rss_bytes` masked (event `seq` numbers pin ordering strictly); `report.md` byte-compared with the RESOURCES section masked. Rationale: §3.2 demands byte-compare of emitted artifacts; wall-time/RSS are directive-mandated telemetry (§3.4) and are quarantined to exactly two places so everything else stays byte-strict. Same-host gate only; cross-OS float reproducibility is an ambition, not a gate (recorded honestly).

---

## 4. Tolerances module (`ceiling-tolerances`)

Constants only (Appendix E.1). Every `pub const` carries a doc comment with `Consumed by: <clause>` and `Safe direction: <text>` — **xtask lint parses the file and fails if either is missing** ("a tolerance with no safe direction is a design bug", now mechanical). Typed where int-side (`Nm`), plain f64 where float-side. Full table:

| Const | Value | Consumed by | Safe direction |
|---|---|---|---|
| `TOL_OUTLINE_NM` | Nm(1000) | §4.5/§6.2 outline chaining | Gaps > tol → InputError (reject, never bridge); jitter applied to obstacle side only (grows obstacles, §7.4). |
| `SNAP_GUARD_NM` | Nm(2) | §7.2 row RHS pre-tightening | Larger = conservative-for-feasibility; costs optimality only, never legality. |
| `TOL_SAG_NM` | Nm(500) | §6.11.7 arc discretization; checker debits clearance by exactly this | Discretization can only cause false *rejection*, never false acceptance. |
| `TOL_ARC_RAD` | 1e-4 | §6.11.3 arc→chord degeneration | Chord ⊂ hull(arc): consumption/separation monotone under replacement. |
| `TOL_ROW` | Nm(1) | §6.8.2 row-selection ordering | Ordering only — rows themselves are exact; affects speed, never soundness. |
| `TOL_PRICE` | 1e-9 (rel) | §6.9.4 pricing stop | Early stop weakens the LP bound but the bound stays valid (conservative-for-optimality-claims). |
| `TOL_FIBER` | 1e-8 | §6.10.2 KKT residual | Guarded by exact re-separation pass; soundness never rests on it. |
| `EPS_GK` | 0.08 | §6.5.2 (CLI-overridable) | LB tightness only; LB_certified stays a valid lower bound. |
| `EPS_OPT` | 1e-3 | §6.12.5 (CLI-overridable) | Reporting target only. |
| `L2_DEPTH_MAX` | 40 | §6.14.2 | Exhaustion → Unknown, never a wrong verdict. |
| `PERTURB_REL` | 1e-7 | §6.12.4 degeneracy | Produces interval prices, never points, under degeneracy. |
| `FRONTIER_MAX` | 5_000_000 | §7.4 | Degradation is escalated and reported, never silent. |
| `GRID_R_PITCH_FACTOR` / `GRID_R_DIAG_DIVISOR` | 2 / 400 | §6.5.1 GRID_R_MAX formula (computed in transport — keeps this crate code-free) | Relaxation resolution: LB tightness only. |
| `COORD_ABS_MAX_NM` | Nm(2^40) (~1.1 km, generous) | ingest domain guard (new, D-entry) | Reject as InputError rather than risk i128 overflow in exact predicates. |

`APRON_LEN_MAX` (§6.11.5) has **no value in §7.3** → GAPS entry `G-APRON-LEN`; the const is deliberately not defined until M5 decides it (no invented values).

CLI flag defaults for `--eps-gk`/`--eps-opt` reference these consts (single source; a test asserts clap-rendered defaults == table).

---

## 5. Error taxonomy (`ceiling-verdict`)

```rust
pub enum Fail {                        // the four *error* channels
    Input(InputError),                 // file, offset, 2-line excerpt, nearest supported alternative
    ModelBoundary { request: String, reserved_interface: String },
    OpenProblem { gap_id: GapId },     // GapId enum; every variant cross-checked against GAPS.md by xtask
    Internal(InternalError),           // constructor REQUIRES a ReproDump (written to artifacts/repro/ before propagation); always fatal
}
pub enum Outcome<T> {                  // the fifth channel is a RESULT
    Decided(T),
    Unknown { reason: String, budget_spent: Budget, retry_hint: String },
}
// decision procedures: fn decide(...) -> Result<Outcome<T>, Fail>
```

`Unknown` lives in the `Ok` channel — it structurally cannot be `?`-propagated or caught as an error (Law 5 as a type fact). `thiserror` for derives. Exit-code mapping (`Fail::exit_code()` + verdict mapping, one function, tested):

| Outcome | Exit |
|---|---|
| Routed | 0 |
| Certified-infeasible | 1 |
| InputError, ModelBoundary | 2 (ModelBoundary is "your request exits v1 scope" — an input-side condition; report names the reserved interface) |
| Unknown, OpenProblem | 3 (UNDECIDED; report line per §7.6 verbatim; OpenProblem's gap_id named) |
| InternalError, any panic | 4 |

The directive pins the five codes but not the OpenProblem/ModelBoundary mapping — decided here, D-006, flagged in open questions. Panic policy: `panic = "unwind"`, top-level `catch_unwind` in `main` converts to exit 4 with a repro note (belt); clippy panic-family denies (suspenders). **Unimplemented-stub policy**: stubs return `Outcome::Unknown{reason: "unimplemented until M<k>", retry_hint: "build M<k>"}` → exit 3. Five channels stay exactly five; no sixth "NotImplemented" channel invented; never a panic (M0 scope item 9 satisfied mechanically because `todo!()`/`unimplemented!()` are deny lints).

---

## 6. Logging (`ceiling-log`)

**Hand-rolled JSONL, not `tracing`** (D-007). The committed schema `docs/schemas/log_event.json` is the contract; tracing's JSON layer imposes its own envelope and field flattening that fights an exact committed schema; hand-rolled is ~150 auditable lines. Rejected-recorded: `tracing` (revisit only if spans/async appear — the pipeline is synchronous stages).

Event shape: `{schema:"log_event/1", run_id, seq (per-run monotonic u64 — deterministic ordering key), ts_ms, module, kind, fields, rss_bytes?}`. Typed `EventKind` enum (`#[serde(tag="kind")]`): stage transitions, row/column counts, bound updates (lb, incumbent, gap), certificate emissions, warnings-with-authorizing-clause (§3.3's degraded-path rule gets a dedicated field: `authorized_by: "§…"`).

Validation on write AND read: writer validates every event in debug builds (compiled `jsonschema` validator, compiled once); a mandatory test instantiates **every** `EventKind` variant, writes, re-reads, validates — this keeps schema and enum in mechanical lockstep. Reader (`read_log`, used by GUI/T-DETERMINISM/tests) validates every line always. RSS via `windows-sys` (`Win32_System_ProcessStatus`, narrow features, cfg(windows)); `rss_bytes` optional elsewhere.

---

## 7. The lints (tolerance-literal, snap-policy, and friends)

**Implementation: `cargo xtask lint` — syn-based AST scanning + targeted greps. Not dylint** (rejected: dylint needs a rustc-driver toolchain that churns on Windows and fights the pinned stable; recorded, revisit if syn misses a real leak). **Not raw grep alone** (false-positive swamp). Escape hatch: `// LINT-ALLOW(<lint>): <reason, clause ref>` — an allow *without* a clause reference fails; all allows are counted and printed in the CI summary (drift is visible).

1. **Tolerance-literal lint**: xtask parses every non-test `.rs` (syn) outside `crates/tolerances`; flags (a) any float literal with a negative exponent (`1e-…`) anywhere, (b) any numeric literal operand of a comparison (`< <= > >= ==`) where the other side is float-typed syntactically, (c) identifiers `EPSILON`/`f64::EPSILON`. Feasibility-path crates (exact, geom, master, fiber, realize, checker, level2, snap) get the strict set; advisory crates the (a)+(c) set.
2. **Snap-policy lint**: backbone is clippy's cast denies (workspace `cast_possible_truncation/cast_sign_loss/cast_precision_loss = deny`, `#![allow]` only in `ceiling-snap` with clause comment); xtask additionally greps that `allow(clippy::cast_` appears nowhere else, and flags `.round()/.floor()/.ceil()/.trunc()/round_ties_even` in geometry-producing crates outside `ceiling-snap`. Combined with the no-`From<f64>`-for-`Nm` type fact, ad hoc rounding has three independent tripwires.
3. **Determinism lint**: HashMap/HashSet/thread_rng/from_entropy/SystemTime bans per §3 above.
4. **Header lint**: every `crates/*/src/lib.rs` opens `//! Implements: Part …` (M0 scope item 11).
5. **Tolerance-doc lint**: every `pub const` in tolerances has `Consumed by:` + `Safe direction:`.
6. **Gap discipline**: `ASSUMES_GAP(` never outside tests (§2.14 grep-able rule); every `GapId::` variant and raise site id exists in GAPS.md (§7.6).
7. **Pins**: `xtask/pins.toml` blake2b-pins named test fn bodies (empty at M0; T-BOWTIE enters at M5; changing a pinned body requires a co-named DECISIONS entry in the same diff, checked by the gate).

xtask deps (dev-tier, justified once): `syn` (full), `cargo_metadata`, `regex`, `blake2`.

---

## 8. CI shape

Repo is local-only today. **`cargo xtask ci` is the authoritative gate** (D-011); a GitHub Actions workflow is committed now (`.github/workflows/ci.yml`: windows-latest primary + ubuntu-latest for eol/cross-check, both just run `cargo xtask ci`) so a later push works day one. `scripts/install-hooks` offers a pre-push hook (hooks aren't committable). Session rule (STATE.md): every shift ends with `cargo xtask ci` green.

`cargo xtask ci` runs, in order: `cargo fmt --check` → `cargo clippy --workspace --all-targets -- -D warnings` → `cargo test --workspace` → `xtask lint` (all §7 lints) → `xtask whitelist` (checker dep closure) → `xtask checker-gate` (≤900 physical lines, all `.rs` under crates/checker incl. tests; `max_width` rustfmt guard prevents line-length gaming) → `xtask schemas` (committed schemas compile; sample instances validate) → `xtask determinism` (double no-op run + D-009 comparison) → `xtask coverage` → `cargo deny check licenses` (commercial product: license allowlist MIT/Apache-2.0/BSD-family, copyleft denied; `deny.toml` committed; cargo-deny installed by CI, not a crate dep).

**Coverage (honest story, D-012)**: `cargo-llvm-cov` (works on Windows/MSVC; tarpaulin rejected — Linux-centric). Gate config `xtask/coverage.toml`: every workspace crate must be listed either `enforced = 85` or `pending = "M<k>"` (a crate missing from the table fails CI — no silent omissions). At M0 enforced: verdict, log, seed, ids, snap, artifacts, tolerances, cli exit paths; everything else `pending` with its milestone. Ratchet rule: at each milestone close, that milestone's crates move to `enforced` — reviewed at gate close, recorded in DECISIONS. This is the honest rendering of §8.1's ≥85% while crates are stubs: the *mechanism* is green and total, the thresholds ratchet with reality, and nothing can quietly stay unmeasured.

---

## 9. The no-op pipeline and T-DETERMINISM at M0

`ceiling route fixtures/noop.kicad_pcb --seed 0 --out <dir>`: pipeline skeleton is **real** — deterministic run_id, artifacts dir layout, stage registry runs stage0..stage5 where each stage stub (a) draws one u64 from *its own* seed-tree stream and (b) writes a real validated artifact `artifacts/<run>/<stage>/result.json` = `{schema:"stage_result/0", verdict:"unknown", reason:"unimplemented until M<k>", seed_fingerprint:"…"}`, then log.jsonl + Appendix-I-skeleton report.md (final line `UNDECIDED: …` verbatim), exit 3. The board file is hashed as bytes (no parse until M1).

This makes T-DETERMINISM *meaningful*: it exercises run_id derivation, the seed tree end-to-end, artifact writing + schema validation, JSONL, report generation, and exit codes — everything M0 actually built. Tests: **T-DETERMINISM** (`crates/cli/tests/t_determinism.rs`, runs the binary twice via `CARGO_BIN_EXE_ceiling` into temp dirs, applies the D-009 comparison; also invoked by `xtask determinism`), **T-SEED-PIN** (golden fingerprints at seed 0; plus an assertion that registering a new module name changes no existing fingerprint), **T-EXIT-CODES** (assert_cmd: every subcommand exits 2 on bad input / 3 on unimplemented, never panics).

---

## 10. CLI stub (`ceiling-cli`, bin `ceiling`)

`clap` (derive). Full Appendix H surface: `route | stage0..stage5 | check | bench | calibrate`, all flags declared (`--out --seed --eps-opt --eps-gk --budget-min --netmap --rules --respect-existing --freeze-widths --no-stage2 --trace --gpu`). **Flag-defaults table**: one `defaults` module of consts; clap `default_value_t` reads it; report.md echoes it verbatim; a test asserts clap's rendered defaults equal the table (Appendix H flag law, mechanical). Unimplemented subcommands exit through `Outcome::Unknown` → 3; `check` at M0 likewise. No-dead-flags rule deferred per-flag to owning milestones (each flag's override test lands with its feature; tracked in STATE.md NEXT).

---

## 11. Dependencies (every runtime dep = DECISIONS entry)

**Runtime now**: `serde`+`serde_json` (artifact/schema substrate; D-013), `jsonschema` (validate on write+read; hand-rolling a JSON-Schema validator is unjustifiable; D-014), `blake2` (§3.2 ids) + `sha2` (§3.2 seed tree — the directive names both hashes; D-015), `rand`+`rand_chacha` (ChaCha12 per-module streams — portable, seedable, fast; numpy-Generator remap; D-016), `thiserror` (taxonomy derives, zero runtime cost; D-017), `clap` (Appendix H; D-018), `eframe/egui` with **glow** renderer at M0 (lighter tree; switch to wgpu renderer when GPU compute lands to share the instance; override-named; D-019), `windows-sys` narrow ProcessStatus features for RSS (D-022). **Rejected**: `anyhow` (would blur the five channels — typed taxonomy only), interval-arithmetic crates (Q29), `num-bigint` at runtime (dev-dep oracle only), `schemars` (committed schemas are authoritative, not generated).

**Deferred-but-recorded**: `highs` (LP: master + transport; override-preferred; **risk**: MSVC build (cmake) and Farkas-ray API availability — M1 spike scheduled, fallback = direct HiGHS C API or `good_lp`; GAPS entry G-HIGHS-RAY; D-020) · `clarabel` (pure-Rust SOCP for the fiber's heating cones, §6.10.2; D-020) · `wgpu` compute over `cudarc` (D-021: no CUDA-toolkit install for customers, portable, deterministic fixed-order reductions specifiable in WGSL; cudarc revisited only on profiled need; dep lands with the first kernel, M3) · `petgraph` (prototyping only per override; hot paths CSR) · geometry booleans `geo`/`i_overlay`/`cavalier_contours` (Law-3 shapely remap; chosen when Stage-1 CDT lands, output always snapped per §7.2). **Dev-deps**: `proptest`, `assert_cmd`, `predicates`, `tempfile`, `num-bigint`.

---

## 12. Appendix E frozen signatures → Rust (D-025)

Names are frozen **as-is modulo Rust casing only**: functions/fields already snake_case (`orient`, `in_circle`, `dist2_pp`, `tangent_feasible`, `length_enclosure`, `snap_pt`, `content_hash`, `compile_boxes`, `solve_fiber`, `check_routing`, …), classes → structs CamelCase (unchanged), constants SCREAMING. Python `Optional[T]` → `Option<T>`; kwargs → builder/struct args. Module paths map per the crate table (e.g. `core/exact.py` → `ceiling_exact`, `io/schemas.py` → `ceiling_artifacts`). Mechanical stability: each crate carries an `api_freeze.rs` test that is just `use ceiling_exact::{orient, in_circle, …};` — **compilation is the existence proof**; renaming a frozen symbol breaks the build, which is exactly the friction Appendix E demands. `docs/design/api-map.md` holds the full symbol table.

---

## 13. Repo files, git, packaging

- `git init -b main`. `.gitignore`: `/target`, `/artifacts` (plus `*.pdb`, scratch). `.gitattributes`: `* text=auto eol=lf`, explicit `*.rs/*.toml/*.md/*.json text eol=lf`, `*.cmd *.bat text eol=crlf` (Windows launchers need CRLF), binary globs for png/ttf. Rationale: byte-compare determinism on Windows and cross-OS CI equivalence (D-027).
- `rust-toolchain.toml`: `channel = "<exact current stable at repo creation>"` (builder records the precise version; **floor 1.86** for `next_up/next_down`), `components = ["rustfmt", "clippy"]`, `targets = ["x86_64-pc-windows-msvc"]`. Bump policy: only at milestone close, via D-entry (D-004).
- `rustfmt.toml`: defaults + pinned edition (fewest knobs; the checker line gate leans on default `max_width`).
- **LICENSE/packaging (D-024, flag for Dave)**: proprietary — `LICENSE` = "Copyright (c) 2026 David Baum. All rights reserved." placeholder; `publish = false` workspace-wide; `license-file` in workspace.package; `cargo deny` license allowlist for deps (commercial obligation). Real license text/EULA/company identity needed from Dave before M8 ships; recorded as OQ-2, not a blocker.
- `README.md` one page: what, how to run, exit codes (Part XII).
- `STATE.md` (§15.1 schema: DONE / IN-FLIGHT / NEXT / DRIFT-WATCH; DONE lists M0 gate items by test name as they land; DRIFT-WATCH pre-seeded with the two standing temptations: coverage-ratchet softening and LINT-ALLOW creep).
- `DECISIONS.md` seeded D-001…D-030 (list below). `GAPS.md` seeded from §2.14: `T2.2-Q` (cuts-alone sufficiency), `T4.2`, `C2`, `V2-NONGENERIC` (flat via families → DEGENERATE flag), `RETURN-PATH` (Session-11 reserved interfaces); plus M0-discovered: `G-T6-CONST` (journal-grade constant PENDING, §6.5.7), `G-APRON-LEN` (§7.3 omits value), `G-HIGHS-RAY` (ray API spike), `G-CHECKER-FORMATS` (OQ-1).
- `docs/design/` (this note as `m0-skeleton.md`, `api-map.md`), `docs/schemas/` (`log_event.json`, `stage_result.json`; later schemas land with their stages, additive-only per §4.6), `docs/perf/README.md` (empty table scaffold).
- Commit convention `M0: <module>: <what>` with test names touched; one logical change per commit.

### DECISIONS.md seed (numbered, dated, rationale + alternatives — headline list)

D-001 Rust remap of §1.4 (override 1; full tool remap table: pytest/hypothesis→cargo test/proptest, mypy→types+clippy, ruff→rustfmt+clippy+xtask lints) · D-002 workspace-of-crates; checker whitelist as Cargo fact (alt: single crate — rejected, no import wall) · D-003 Law 3 as types (Nm newtypes, snap-only crossing, cast/float lint matrix) · D-004 toolchain pin + bump policy · D-005 edition 2024, resolver 3, workspace lints table · D-006 taxonomy shapes + exit mapping (OpenProblem→3, ModelBoundary→2) + stub-via-Unknown policy · D-007 hand-rolled JSONL (alt: tracing — rejected, schema control) · D-008 sha256 seed tree + ChaCha12; blake2b ids; deterministic run_id · D-009 T-DETERMINISM comparison policy (byte for decisions; masked ts/rss telemetry) · D-010 xtask+syn lints (alt: dylint — rejected, nightly-driver churn; raw grep — rejected, false positives) · D-011 CI = cargo xtask ci authoritative + committed GH Actions · D-012 cargo-llvm-cov + coverage.toml ratchet · D-013…D-019, D-022 runtime deps as §11 · D-020 highs + clarabel deferred-but-recorded, M1 spike · D-021 wgpu over cudarc · D-023 hand-rolled i256, num-bigint dev-oracle · D-024 proprietary LICENSE stance, publish=false, cargo-deny (flag Dave) · D-025 Appendix E naming freeze + api_freeze tests · D-026 checker gate counting rule (physical lines, all .rs incl. tests) · D-027 .gitattributes LF policy · D-028 per-format io crates; checker kicad-only pending OQ-1 · D-029 no-op pipeline shape + stage seed fingerprints · D-030 structural determinism bans.

---

## 14. M0 gate checklist (directive Part XI + Dave's remaps → what must be green)

1. Repo layout per Part XII remap ✔ (crate table §1) with headers lint-enforced.
2. CI wired and green on stubs: `cargo xtask ci` full sequence (§8) + committed workflow.
3. Tolerances module with clause+safe-direction on every constant, lint-enforced (§4).
4. Error taxonomy five channels + exit codes 0–4, Unknown-as-result, repro-dump hook, no-panic stubs (§5).
5. JSONL logging + `docs/schemas/log_event.json`, validated write AND read in tests (§6).
6. Seed derivation + blake2b ids; T-SEED-PIN (§3).
7. STATE.md / DECISIONS.md / GAPS.md seeded (§13).
8. Checker line gate live against stub; whitelist gate live; tolerance-literal + snap-policy lints live; pins mechanism live (empty).
9. T-DETERMINISM green on the no-op pipeline (§9).
10. CLI stub, Appendix H surface, flag-defaults single source, exit-code tests (§10).
11. GUI stub compiles + opens; GPU trait crate with CPU backend; io-dsn/eagle/gerber stub crates present (override remaps recorded).
12. This design note in `docs/design/`; coverage ratchet table committed.

---

## 15. Weakest points (pre-audit honesty)

1. **The syn-based tolerance lint can be evaded** (e.g., `const X: f64 = 0.0001;` local shadowing). Mitigation is layered (type facts + clippy + review), not perfect; dylint remains the recorded escalation. The test that would expose a leak: plant a violation in a scratch branch and confirm the lint catches it — planted-violation tests for each lint ARE part of the xtask test suite (lint tests test the lints).
2. **highs on MSVC is unverified** — if the spike fails, Stage-1/master architecture is unaffected but the dep decision reopens (G-HIGHS-RAY).
3. **Masked log comparison** is a judgment call on "byte-compare every artifact"; D-009 records it; if Dave wants strict bytes everywhere, ts/rss move out of log.jsonl into a separate volatile telemetry file (cheap change, noted in the D-entry).

## 16. Open questions for Dave (genuinely underdetermined)

- **OQ-1**: Does `ceiling check` accept DSN/Eagle boards directly (checker whitelist grows per format) or KiCad only, with other formats checked via a canonical converted snapshot (conversion then becomes trusted)? Law-2 surface question.
- **OQ-2**: LICENSE/EULA text and legal entity for the commercial product (placeholder committed).
- **OQ-3**: Confirm wgpu-first GPU stance (portable, no CUDA toolkit for customers) vs cudarc (3090-max) — D-021 proposes wgpu.
- **OQ-4**: Confirm exit-code mapping for OpenProblem (→3 undecided) and ModelBoundary (→2 input) — directive names the five codes but not these two assignments.
- **OQ-5**: Is a remote (GitHub) CI planned at all? Workflow file is committed speculatively; if never, xtask ci stays the sole gate and the workflow is dead weight to prune.
