# M0 round 1 — gates (adversarial gate audit)

#M0 #law-numerics #law-stopping

Date: 2026-07-11. Auditor shift (independent, adversarial). Read in full: the 462-line
directive, `launch-prompt.txt` (Dave's overrides), [[Home]], [[Reference/Agent Protocol]],
[[Design Notes/M0 skeleton design (SYNTHESIZED)]], [[Sessions/2026-07-11 M0 build]].
Repo audited: `C:\Users\Davi\loom\ceiling-router` at HEAD `bd6194b`, working tree clean
before and after (the repo and vault were never mutated; all planted violations ran in a
throwaway copy under the session scratchpad, per protocol).

## Verdict

**M0 gate: honestly green with ONE blocking defect in a gate's coverage.** Every gate I
ran independently passed on the committed tree, and three of the four planted-violation
attacks were caught by the gate they target. The fourth attack — trivial nondeterminism
in an *unenumerated* emitted artifact — passes T-DETERMINISM silently. That is a gate
that cannot catch its target violation class, hence blocking by the audit's severity
discipline.

## Gates run independently (all from the committed tree)

| Gate | Result |
|---|---|
| `cargo build --workspace --locked` | PASS (clean, 22 crates) |
| `cargo test --workspace --locked` | PASS — 61 passed, 0 failed |
| `cargo clippy --workspace --all-targets --locked -- -D warnings` | PASS |
| `cargo fmt --all --check` | PASS |
| `cargo xtask ci` (gate of record, all ten stages) | PASS in 16.4 s |
| `cargo xtask lints` (all 11 text gates incl. both lints, header lint, tolerance-doc, LINT-ALLOW, pins, trace) | PASS; 21 escapes, each clause-bearing |
| Checker line gate (T-CHECK-SIZE) | PASS — 114/900 physical lines incl. tests + bin |
| T-DETERMINISM (`cargo xtask determinism` via ci stage 6 + hash-pinned `t_determinism`) | PASS — byte-exact decision artifacts, D-009 masks only, seed-1 differs |
| Coverage accounting (llvm-cov + ci/coverage.toml) | PASS — cli 96.7 / core 94.8 / run 90.4 ≥ 85; all 22 crates accounted (enforced/pending/exempt) |
| deps whitelist closure, schema sanity, cargo-deny licenses, gpu feature check | PASS (under ci stages 3/7/9/10) |

## Attacks on the gates (throwaway copy: `<scratchpad>\cr-attack`)

| # | Planted violation | Expected | Observed |
|---|---|---|---|
| A | `x < 1e-9` and `x < 0.000001` comparisons in `crates/master/src/lib.rs` (feasibility-path crate) | tolerance-literal lint fails | **FAILS as required** (exit 1; 3 violations: comparison rule ×2 + negative-exponent rule) |
| A′ | Laundered literal: `let t = 0.000001; x < t` | — | **NOT caught** (see minor finding 2 — pre-declared weakness) |
| B | `x.round() as i64` + `allow(clippy::cast_…)` in `crates/realize/src/lib.rs` | snap-policy lint fails | **FAILS as required** (exit 1; `.round(` + `allow(clippy::cast_` + LINT-ALLOW discipline all fire) |
| B′ | Bare `x as i64` (no round, no allow) | clippy cast-deny backbone | **Caught by clippy** (`cast_possible_truncation` deny → error) — layering holds |
| C | Checker inflated to 914 physical lines (filler comments in `check.rs`) | line gate fails | **FAILS as required** (exit 1; "914/900", itemized per file) |
| D | `std::process::id()` embedded in stage_result `reason` field | T-DETERMINISM fails | **FAILS as required** (exit 1; "decision artifact differs between runs") |
| D2 | `std::process::id()` written to a NEW artifact `stage{k}/extra.json` inside the run dir | T-DETERMINISM fails | **STAYS GREEN — exit 0.** Verified: `first-run/stage0/extra.json` = `{"pid":37952}` vs re-run `{"pid":12192}`, both inside the compared run dirs. **BLOCKING finding 1.** |

## Findings

### 1. BLOCKING — T-DETERMINISM compares an enumerated artifact list, not the emitted run directory

`xtask/src/determinism.rs::compare_runs` (and the hash-pinned `t_determinism` in
`crates/cli/tests/t_determinism.rs`, which shares the enumeration) byte-compares exactly:
`stage{0..5}/stage_result.json`, `run_manifest.json`, `log.jsonl` (masked), `report.md`
(masked). Neither walks the run directories nor asserts the two runs emitted the same
file set. §3.2/E2E-6's letter is "byte-compares **every emitted artifact**".

- Reproduction: in a copy, have any stage additionally write
  `ctx.stage_dir(stage).join("extra.json")` containing `std::process::id()`;
  `cargo xtask determinism` exits 0 with "byte-exact decision artifacts". Same for
  `t_determinism`.
- Why it matters now, not just at M1+: the committed gate ACCEPTS a pipeline that emits a
  nondeterministic artifact today. Every artifact M1–M7 adds (physics_boxes.json,
  transport.json, …) is silently outside the gate until someone remembers to extend two
  enumeration sites — exactly the quiet-drift failure mode Law 5 / R10 warn about. The
  report's DETERMINISM section (`pipeline.rs::artifact_hashes`) enumerates the same fixed
  list, so the report would also under-claim.
- Fix shape: walk both run dirs recursively; assert identical relative file sets; byte-compare
  every file; apply the D-009 masks only to `log.jsonl` and `report.md` by name. Keep the
  mask list where it is (single home). `t_determinism` can assert the file-set equality half
  without owning the mask list. Note the fix touches a hash-pinned test body → requires the
  ci/pins.toml + same-commit DECISIONS.md coupling (D-031) — the sanctioned kind of edit.

### 2. minor — tolerance-literal lint is evadable by laundering the literal through a binding

`let t = 0.000001; x < t` in a feasibility-path crate passes the lint (the literal is
neither negative-exponent nor syntactically inside a comparison). Pre-declared by the
builder (design note §21, STATE.md DRIFT-WATCH, D-029 records dylint as the escalation
path) and mitigated in layers (Nm newtypes, no `From<f64>`, clippy cast-deny matrix,
float_cmp deny). Not a gate failure — the gate catches the straightforward form of its
target violation — but the declared "layered mitigation" does not actually close this
route for pure-float threshold comparisons. Recommend: bring the dylint escalation
forward, or extend the syn visitor to flag float literals initializing `let` bindings
that later appear in comparisons within the same fn (cheap approximation).

### 3. minor — determinism comparison cannot detect a MISSING artifact either

Corollary of finding 1, recorded separately so the fix is tested for it: if run B fails to
emit an artifact run A emitted (e.g. a stage silently skips a write), compare_runs still
passes for every file it enumerates and never notices the asymmetry. File-set equality
assertion covers this.

### 4. minor — pins same-commit coupling checks HEAD and working tree only

`lints.rs::pins_git_coupling` inspects the HEAD commit and the dirty working tree. A
pin-body edit buried two commits deep without a DECISIONS.md edit escapes if CI wasn't
run on that commit (local-only repo, no per-commit CI). Acceptable at M0 given the gate
of record is run per shift; worth a `git log` range check when a remote lands (D-032).

## M0 scope items verified (beyond the gates)

1. git repo on `main`, 12 clean commits; `.gitignore` (/target, /artifacts, \*.pdb, dist/);
   `.gitattributes` with explicit eol policy incl. `-text` on board formats — PRESENT.
2. 22-crate workspace, every Part VI module present as crate stub incl. GUI (eframe builds)
   and GPU (`FloatBatch` + CpuBackend; `--features gpu` checks); `rust-toolchain.toml` pins
   1.97.0 — PRESENT.
3. `core::tolerances`: all §7.3 constants (+ FRONTIER_MAX, GRID_R factors, COORD_ABS_MAX_NM
   per D-039/D-015), every one with `Consumed by:` + `Safe direction:` machine-enforced — PRESENT,
   values match §7.3 exactly.
4. Taxonomy: `Fail{Input, ModelBoundary, OpenProblem, Internal}` + `Outcome::Unknown` in the
   Ok channel (un-`?`-able); exit map 0–4 tested (`t_exit_code_map`, `t_exit_codes`) — PRESENT.
5. JSONL logging with committed `docs/schemas/log_event.json`, validated write AND read
   (`t_log_write_read_validate`, `t_log_read_rejects_corruption`, embedded==committed
   meta-test) — PRESENT.
6. Seed derivation `sha256(le64(seed) ‖ module)` → ChaCha12; `t_seed_pin` +
   new-module-non-perturbation test; blake2b content-hash ids — PRESENT (goldens
   cross-checked per builder's session note; not independently re-derived this shift).
7. STATE.md (§15.1 schema) / DECISIONS.md (D-001..D-040, dated, rationale+alternatives,
   overrides and every runtime dep covered) / GAPS.md (all five §2.14 items + G-T6-CONST,
   G-HIGHS-RAY) — PRESENT.
8. CI gates wired and green — VERIFIED (table above), incl. the honest coverage story
   (enforced/pending/exempt accounting, unlisted crate fails).
9. CLI `ceiling` with full Appendix H surface, single flag table, stubs exiting through the
   taxonomy (exit 3), catch_unwind → 4 — PRESENT, `t_exit_codes`/`t_flag_table` green.
10. docs/design (m0-skeleton.md landed), docs/schemas ×3, docs/perf — PRESENT.
11. Header lint enforces `//! Implements:` + section on every file — LIVE (planted violation fails).

## What I could not verify this shift

- The §3.2 seed-derivation goldens' independent cross-check (builder claims a from-scratch
  Python ChaCha12+sha256 verification; the test pins the numbers but I did not re-derive them).
- Coverage percentages taken from llvm-cov's own report (not re-measured by a second tool).
- GUI behavior beyond compile-and-read (exempt with justification — matches §8.1's coverage set).

## Handoff

Fix finding 1 (directory-walk + file-set comparison in `xtask/src/determinism.rs`, mirrored
half in `t_determinism` via the D-031 pin-edit procedure), then re-run `cargo xtask ci` and
re-attack with the D2 plant — it must go red before M0 is called closed. Findings 2–4 can
ride to M1 as recorded debt.
