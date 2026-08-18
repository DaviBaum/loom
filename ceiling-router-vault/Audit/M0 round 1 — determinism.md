# M0 round 1 — adversarial determinism & robustness audit

#M0 #law-checker #law-numerics #law-stopping

Date: 2026-07-11. Auditor: independent adversarial agent (determinism/robustness beat).
Read in full: the 462-line directive, `launch-prompt.txt`, [[Home]], [[Reference/Agent Protocol]].
Vault notes relied on: [[Design Notes/M0 skeleton design (SYNTHESIZED)]], [[Sessions/2026-07-11 M0 build]].
Repo audited: `C:\Users\Davi\loom\ceiling-router` @ `bd6194b` (main, clean tree).
All experiments in a throwaway clone under the session scratchpad; the real repo was never mutated (build artifacts under gitignored `target/` only).

## Verdict

**M0 gate is honestly green.** `cargo xtask ci` all ten stages green end-to-end (18.5 s). Every attack I mounted against the declared mechanisms was caught; the runtime T-DETERMINISM gate correctly FAILED when I planted real nondeterminism. Six minor findings below; none invalidates the gate. Zero blocking findings.

## What I verified (gates run, all witnessed personally)

1. **`cargo xtask ci` (real repo)** — ALL TEN STAGES GREEN: fmt · 11 text gates · deps closure · clippy -D warnings · test --workspace --locked · determinism (D-009) · schema sanity · coverage accounting (cli 96.7 / core 94.8 / run 90.4 ≥ 85; every other crate pending/exempt with justification) · cargo-deny licenses · gpu feature check.
2. **T-DETERMINISM, both directions.** Green on the real repo (identical command line twice → byte-exact decision artifacts, masks = exactly {ts_ms, wall_ms, rss_bytes} + report RESOURCES; seed-1 run differs). Then, in the throwaway, I planted wall-clock nondeterminism (`fingerprint ^ log::now_ms()` in `pipeline.rs`) — the gate FAILED with exit 1 naming the divergent artifact (`stage0/stage_result.json`, §3.2 byte-compare). The gate can fail; it is a gate.
3. **Law 2 as a Cargo fact — attacked three ways in the throwaway, all caught by `cargo xtask deps`:**
   - checker + `rand_chacha` → FAIL: "external closure dependency `rand_chacha` not in its ci/deps.toml whitelist";
   - checker + `ceiling-run` → FAIL: internal `ceiling-run` plus five transitively-exposed externals (jsonschema/sha2/rand_core/rand_chacha/windows-sys) each named;
   - master + `ceiling-checker` (router reaching checker internals) → FAIL: "internal closure dependency `ceiling-checker` not in whitelist".
4. **CLI robustness battery (real binaries).** `stage0..stage5 | bench | calibrate` → exit 3 with §7.6-form UNDECIDED lines; `check` with 0 or 2 artifact flags → 2; `check` with stub checker → 3 (honest); missing file / wrong extension / directory-as-board → 2 with InputError naming file + nearest supported; unknown subcommand / bad `--seed` / no args → 2 (clap); `--help` → 0; hidden `--panic-self-test` → 4 via catch_unwind with repro dump; `ceiling-checker.exe` bad args → 2, stub → 3. **No panic escaped on any path.**
5. **JSONL validation on write AND read — 5/5 adversarial probes pass** (throwaway test `crates/run/tests/adversary_probe.rs`): unknown event kind rejected by write-side validate AND `read_log`; wrong-typed conditional payload (string `wall_ms`) and out-of-range `stage: 6` rejected; typed writer refuses `warning_degraded` without a `§` clause; artifact write refuses out-of-enum verdict; read refuses unknown/lying/absent `schema` field. `read_log` additionally enforces strict seq-from-0 ordering.
6. **Windows/eol hygiene.** `git ls-files --eol`: 157/157 tracked files `i/lf w/lf` despite global `core.autocrlf=true` — the committed `.gitattributes` wins; board formats `-text` (byte-fidelity), ps1 crlf. Emitted artifacts scanned: zero CR bytes (writers emit `\n`, `newline_style = "Unix"`). CRLF cannot reach the byte-compare.
7. **Seed derivation §3.2 letter-exact.** `sha256(le64(seed) ‖ module_utf8) → ChaCha12Rng`; closed `ModuleName` enum; golden first-u64 pins per module at seed 0 (independently cross-checked at build time vs from-scratch Python); `t_seed_new_module_no_perturbation` proves label-purity. run_id = blake2b over `{board_sha, flags-minus-out, seed}`, floats banned from canonical forms (enforced + tested, `$.path`-named rejection). No clock reaches any artifact path or body.
8. **Structural determinism.** `HashMap/HashSet` are compile errors (clippy disallowed-types); manifests/artifacts serialize through BTreeMap-backed `serde_json::Value` with sorted keys; `t_content_hash_stable` guards key-order invariance (would also catch a transitive `preserve_order` feature unification — verified the test asserts exactly that); entropy/clock/RNG-construction text bans live with planted-violation self-tests.
9. **Long paths.** 352-char artifact path written successfully (this host has `LongPathsEnabled=1`; Rust's manifest is longPathAware). See finding 6 for default-host caveat.
10. **Records.** STATE.md (§15.1 schema, DRIFT-WATCH pre-seeded), DECISIONS.md (40 numbered dated entries incl. every override remap and every runtime dep), GAPS.md (§2.14 five + G-T6-CONST + G-HIGHS-RAY, honest-wrapper column); docs/design (m0-skeleton + api-map), docs/schemas ×3, docs/perf present; header lint enforces Part VI/XII traceability on every file (I watched it flag my own probe file's clause-less header — the gate patrols even test files).

## Findings (all minor; ranked)

### F1 (minor) — `#[path]` cross-crate source inclusion defeats the Law-2 wall, the 900-line gate, and snap structural-absence simultaneously; zero gates trip
Verified in the throwaway: added whitelist-legal `thiserror` to the checker, then
`#[path = "../../run/src/snap.rs"] pub mod smuggled_snap;` in `crates/checker/src/lib.rs`.
Result: `cargo check` green, `cargo xtask deps` green (no Cargo edge created), `cargo xtask lints` green — **checker line budget still reported 117/900** (the smuggled 123-line file lives outside `crates/checker/`), clippy green. The checker thereby gained the float→int snapping function while every gate stayed green. This is the deliberate-evasion class the M0 note's §21 already concedes for syn lints, and a hand-audit of a 117-line checker sees the `#[path]` line instantly — hence minor, not blocking. But at M6, one such line among 900 is far less glaring. **Recommend (cheap, before M1 merges): xtask grep banning `#[path` outside `xtask/` and test code (LINT-ALLOW escape with clause for any legitimate use), plus counting `#[path]`-included files into the checker line budget.**

### F2 (minor) — determinism text bans are blind to the licensed clock's public API
`ceiling_run::log::now_ms()` and `Stopwatch` are `pub`; the D-012 ban patterns match only `SystemTime::now`/`Instant::now` literals. Verified: planting `log::now_ms()` into pipeline decision data passes `cargo xtask lints` clean. The runtime T-DETERMINISM gate caught it (see gate 2) — layered defense works for anything reaching noop-path artifacts — but from M3 on, a clock could steer paths T-DETERMINISM's fixture never exercises (e.g., time-based ε escalation would be REAL nondeterminism under identical seeds). **Recommend: add `now_ms(` / `Stopwatch::start(` call-site patterns to the ban list, allowed only in `run::log`, `cli` telemetry rows, and bench (same LINT-ALLOW discipline).**

### F3 (minor) — `log_event/1` tolerates unknown extra fields
Top-level schema has no `additionalProperties: false` (unlike `stage_result/1` and `run_manifest/1`, which are strict — verified both directions by probe: `smuggled_extra` validates on a log event, rejected on a stage_result). Conditional payload blocks also validate only the fields they name. Telemetry-grade looseness, but "schema-checked" should mean the same thing across the three schemas, and D-009 masking assumes the key inventory is known. **Recommend tightening at the next additive schema rev (kind-conditional `unevaluatedProperties: false` or enumerated per-kind property sets).**

### F4 (minor) — committed doc claims about 2^40/i128 already contradicted by the adopted D-041 amendment
`core/tolerances.rs` (`COORD_ABS_MAX_NM`: "keeps §6.1 exact predicates inside i128 headroom") and `core/exact.rs` header ("hand-rolled two-limb i256 … COORD_ABS_MAX keeps orient/dist² inside i128") reflect D-015. The M1 judge already found the 2^40 guard insufficient for degree-4 predicates and superseded it (D-041: `COORD_ABS_MAX_NM = 2^29` + exact centering, i256 path deleted — see [[Home]] campaign status and [[Design Notes/M1 module 1 exact kernel (SYNTHESIZED)]]). No wrong computation exists at M0 (exact.rs is an honest stub), but the repo currently states the superseded engineering direction as fact. **M1 must apply the amendment first, as already slated — including BOTH doc sites and the `snap.rs` `COORD_ABS_MAX_F64` mirror and its tests.**

### F5 (minor, observation) — write-side log validation is debug-builds-only
`LogWriter::emit` validates under `#[cfg(debug_assertions)]`; release binaries write unvalidated (reader validates always; every EventKind variant is round-trip-tested in CI). This satisfies the gate's letter ("validated in tests on write AND read") and is recorded in D-010, but a release-mode defect would surface only at first read, not at the write site. Acceptable at M0; keep the every-variant test in lockstep with the schema forever (it is the actual write-side guarantee).

### F6 (minor, observation) — long paths on default Windows hosts
Run layout = `--out` + 64-hex run_id + `stageN/…`: ≈100 chars of self-imposed depth. Works here (LongPathsEnabled=1 + Rust longPathAware manifest); on a default customer host (`LongPathsEnabled=0`) a deep `--out` will fail — honestly (InternalError exit 4 + repro), never corruptly. Feed into D-035/M8 packaging (installer note or docs line; optionally `\\?\`-extend paths in `RunCtx::create`).

### Verified-OK items that look like findings but are not
- `run_manifest.json`/`report.md` embed the `--out` flag echo verbatim → artifacts are command-line-relative, not location-independent. Deliberate, recorded (M0 session note; D-009 comparison strengthened to identical-command-line with stash-aside). §1.4's letter ("two runs with the same seed") is satisfied.
- `read_artifact` trusts the artifact's own `schema` field to choose a validator — spoofing probed: unknown kind, lying kind, and absent field all rejected; the pipeline additionally cross-checks the predecessor's `stage` number (InternalError channel, unit-tested).
- `sed`-style checker whitelist can't be dodged by dependency renaming (`cargo metadata` reports package names, not rename aliases).
- Masked-comparison scope is exactly 3 log keys + 1 report section, defined once in `xtask/src/determinism.rs`; `seq` and event order remain byte-checked (verified in code and by the planted-clock failure mode).

## Repro pointers
- Throwaway clone with all attacks: session scratchpad `tw/` (Law-2 attacks A/B/C, `#[path]` attack D, planted-clock determinism failure, `crates/run/tests/adversary_probe.rs` 5/5).
- Real-repo gate transcript: `cargo xtask ci` 2026-07-11, ALL TEN STAGES GREEN in 18.5 s.

## Handoff
- Fix order suggestion: F1 + F2 are one xtask patch each (plus planted-violation self-tests per the house rule); F4 lands with the already-slated M1 D-041 amendment; F3 at next schema rev; F5/F6 are records-only for now.
- Nothing here blocks M1 launch.
