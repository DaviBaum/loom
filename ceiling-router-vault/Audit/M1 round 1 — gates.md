# M1 round 1 — gates

#M1 #law-checker #law-numerics #law-traceability

Date: 2026-07-12. Adversarial gate audit of the M1 close (repo HEAD `0f37b34`, working tree clean). Auditor: Tier-A agent; directive read in full (462 lines), plus [[Home]], [[Reference/Agent Protocol]], [[Design Notes/M0 skeleton design (SYNTHESIZED)]], [[Design Notes/M1 module 1 exact kernel (SYNTHESIZED)]], [[Design Notes/M1 module 2 kicad io (SYNTHESIZED)]]. All experiments in a scratchpad throwaway clone; the real repo was never mutated (source untouched; only `target/` build artifacts from running its own gates).

## Verdict

**M1 gate stands: honestly green. Zero blocking findings, four minor.** The two adversarial exactness/round-trip plants the milestone claims to defend against both went red as required. One CI reliability defect and one gate-coverage hole (the `#[ignore]` blind spot) should be fixed before M5, when T-BOWTIE inherits the hash-pin.

## Gates run (independent, this audit)

| Gate | Result |
|---|---|
| `cargo xtask ci` run 1 (cold `llvm-cov-target`) | **RED, exit 1** — stage 8 (coverage): `t_determinism` under `cargo llvm-cov` failed to spawn `CARGO_BIN_EXE_ceiling` (`Os { code: 2, NotFound }`); stages 1–7 green |
| `cargo xtask ci` run 2 | **GREEN, exit 0 — ALL TEN STAGES** in 34 s |
| `cargo test --workspace --locked` (standalone) | GREEN, 0 failed, 0 ignored |
| fmt / clippy `-D warnings` | GREEN (CI stages 1 and 4) |
| `cargo xtask coverage` (standalone) | GREEN — core 97.2%, cli 96.1%, run 90.4%, io-kicad 90.1% (all ≥ 85) |
| `cargo llvm-cov` cold in throwaway clone | GREEN (the run-1 failure did not reproduce cold either — flake, not deterministic) |
| `cargo xtask lints` (all text gates incl. pins + trace) | GREEN |

## M1 named tests and traceability — verified

- All six gate tests exist under their D-030 bijection names: `t_exact_orient` (T-EXACT-ORIENT), `t_exact_dist` (T-EXACT-DIST), `t_enclosure` (T-ENCLOSURE) in `crates/core/tests/`; `t_ingest_mini` (T-INGEST-MINI), `t_roundtrip` (T-ROUNDTRIP), `t_ingest_fuzz` (T-INGEST-FUZZ) in `crates/io-kicad/tests/`.
- `docs/traceability.md` rows landed for all six; T-ROUNDTRIP honestly marked "checker half completes M6" with the in-test marker (`// M6: checker gate attaches here (§4.5)`) present.
- The trace gate and bijection are self-proven by planted-violation tests (`t_planted_trace_violation` etc.), all green.
- Mini fixture committed as string + byte-equal disk copy (`t_mini_fixture_on_disk`).

## Coverage per D-057 — honest, not stub-vacuous

- `ci/coverage.toml` total accounting: all 23 crates listed; io-kicad ratcheted to `enforced = 85` at M1 close as D-057 requires; pending rows carry owning milestones; exemptions carry justifications.
- Verified from the llvm-cov JSON that only `src/` files are counted (test files do not inflate): core src-only 97.3% (1001/1029 lines), io-kicad src-only 89.2% (1953/2189), run 90.4%, cli 96.1%. These are measured on the REAL M1 kernel and parser — the stub-vacuity concern is dead. (STATE.md's "89.4%" vs my 89.2/90.1%: run-to-run proptest sampling drift; always above threshold.)

## Planted violations (throwaway clone) — did the gates go red?

| Plant | Expectation | Outcome |
|---|---|---|
| 1A: `orient` rewritten in f64 (precision-lossy) | a T-EXACT test fails | **RED** — but only via `t_exact_bounds`' single domain-corner pin `(-e,-e),(e,e),(e-1,e)` at e=2^61. `t_exact_orient` + both 10k-case property halves PASSED under full-f64 orient → finding F3 |
| 1B: off-by-one at the `dist2_ps_cmp` equality boundary (`cross²+1`) | T-EXACT-DIST fails | **RED** — `t_exact_dist` (pinned) and `t_exact_dist_prop` both fail immediately |
| 2: one pass-through byte mutated inside `emit_bytes` splice | T-ROUNDTRIP fails | **RED** — `t_roundtrip` ("identity emission must be byte-identical") plus `t_pour_preserved`, `t_respect_existing`, `t_emit_format` all fail |
| 3: `#[ignore]` on `t_exact_orient` | some gate goes red | **NOT CAUGHT** — `cargo test` exit 0 (reports "1 ignored"), all text gates green → finding F2 |
| 3B: `#[ignore]` on the hash-pinned `t_determinism` | pins gate goes red | **NOT CAUGHT** — the pin hashes the fn BODY token stream; attributes are outside it; `cargo xtask lints` exit 0 → finding F2 |
| Persistence probe: planted failing property in io-kicad fuzz suite | shrunk witness lands in a committed path | proptest warns "SourceParallel set, but failed to find lib.rs or main.rs" and saves to stray uncommitted `tests/t_ingest_fuzz.proptest-regressions` → finding F4 |

All plants reverted; throwaway clone discarded state verified (`git status` clean).

## Findings

### F1 (minor) — the gate of record is not reliably reproducible
First independent full `cargo xtask ci` failed at stage 8: under `cargo llvm-cov`'s cold rebuild, `t_determinism` panicked spawning `CARGO_BIN_EXE_ceiling` (NotFound) even though `target/llvm-cov-target/debug/ceiling.exe` exists post-run with a build-phase mtime. Not reproducible warm (real repo) or cold (throwaway) — 1 red in 2 full runs. The M1 gate items themselves are green, but a flaky stage-8 invites re-run-until-green culture, which is exactly the drift the laws exist to prevent, and it means "GREEN at close" statements are point-in-time claims. Recommend: make the coverage stage build bins explicitly before the llvm-cov test pass (or retry-once with the failure logged loudly), and record the flake in STATE.md DRIFT-WATCH.

### F2 (minor, fix before M5) — `#[ignore]` is invisible to every gate
A quietly-ignored gate test rides fully green: `cargo test` exits 0, the trace gate checks test EXISTENCE only, and the hash-pin covers the fn body but not its attributes — verified for both a named M1 gate test (T-EXACT-ORIENT) and the pinned `t_determinism` itself. §8.2's letter for T-BOWTIE ("may never be skipped, marked xfail, or weakened — CI fails") is therefore not yet mechanized on the "skipped" axis, and T-BOWTIE inherits this pin at M5. Recommend an xtask gate: `#[ignore]` in non-xtask test code fails CI unless the escape carries a D-### (the fn-length-gate pattern), plus the pin hash widened to include attributes. STATE.md's "0 ignored" is currently a human claim, not a gate.

### F3 (minor) — T-EXACT-ORIENT's adversarial half is not ulp-adversarial
Full-f64 `orient` passes the verbatim Shewchuk fixture, the scan families, `collinear_perturbed`, and 10k boundary-heavy oracle cases: every generated near-degeneracy has |cross| large relative to f64 rounding error at its scale. Detection of plant 1A hung on ONE pinned corner case in `t_exact_bounds`. Recommend adding unimodular/Farey near-collinear pairs to the strategy — e.g. `(0,0), (2^29−1, 2^29), (2^29, 2^29+1)` has exact cross = −1 with products ≈ 2^58 (f64 ulp 32), inside the D-041 gate — so the 10k-case property half would catch precision-lossy predicate regressions on its own.

### F4 (minor) — io-kicad proptest failure persistence deviates from blueprint §12
The kernel builder wired `FileFailurePersistence::Direct` to a committed `tests/proptest-regressions/` path (and committed the O3.1 shrunk witnesses per §8.4); the io builder did not — `t_ingest_fuzz.rs` and `t_pad_containment.rs` use default `ProptestConfig::with_cases(N)`, whose SourceParallel mode warns and falls back to stray uncommitted `.proptest-regressions` files beside the test. No witnesses have been lost yet (no failures recorded), but §8.4's shrinking-as-regression-generator mechanism is not live for module 2. One-line fix per suite, mirroring core's `cfg()` helper.

## Observations (not findings)

- GAPS.md G-HIGHS-RAY status still reads "M1 spike scheduled" with M1 closed; STATE.md NEXT carries it honestly as never-started. Wording touch at next records pass. The blueprint explicitly made the spike non-gating for M1, so this does not tarnish the gate.
- Both t_roundtrip suffix-and-prefix comparison and the strip-mode span-exact excision claims verified red under plant 2 — the D-046 "byte fidelity by construction" claim survived attack.
- D-060 (line-budget breach justified), D-041..D-057 slate, and the D-055 live-KiCad cross-check record are present in DECISIONS.md as claimed.

## What the next auditor should attack

The M6 checker half of T-ROUNDTRIP (currently a marker); the F2 ignore-gate once fixed (re-plant); the D-047 directed-rounding admissibility argument under a hostile Law-3 reading; FEAS-1 pin ceremony when the fixture lands (pinned `t_determinism` body will change — D-031 same-commit discipline).
