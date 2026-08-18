# M0 round 1 — spec-fidelity audit

#M0 #law-traceability #law-checker #law-numerics #law-stopping

Date: 2026-07-11. Adversarial spec-fidelity auditor (Tier A ingestion: full 462-line
directive, `launch-prompt.txt` overrides, [[Home]], [[Reference/Agent Protocol]],
[[Design Notes/M0 skeleton design (SYNTHESIZED)]], [[Sessions/2026-07-11 M0 build]],
[[Decisions/P-001 hybrid rigor mode for Wednesday deadline]]). Repo audited at commit
`bd6194b` (main, clean tree). Experiments ran in a throwaway copy under the session
scratchpad; the real repo was not mutated (tree confirmed clean after every gate run).

## Verdict

**M0 gate is honestly green. No blocking findings. Six minor findings below.**

Every gate ran under my hands, not from the session note's word: `cargo xtask ci` all
ten stages green twice (17.7 s warm); and — the adversarial half — a throwaway copy with
three planted violations (missing `Implements:` header in persist, `x < 1e-9` tolerance
literal in `crates/master/src/lp.rs` non-test code, checker padded to 964 physical lines)
**failed stage 2 with all four expected violations named** (the literal trips both the
negative-exponent and float-comparison rules). The lints are gates, not decoration.

## Line-by-line verification against the remapped M0 scope

1. **Repo/git**: branch `main`; `.gitignore` has `/target`, `/artifacts` (+`*.pdb`,
   `dist/`); `.gitattributes` explicit eol policy (lf for sources, crlf for shells,
   `-text` for board formats) — D-036. VERIFIED.
2. **Workspace**: 22 members + xtask, one crate per Part VI module (modules 1–14 all
   present: core{exact,geom} = M1, io-kicad = M2, fits+physics = M3, homotopy, transport,
   persist, sketch, master, pricing, fiber, realize, certify, checker, level2), plus
   formats/cli/gui(eframe)/gpu(FloatBatch+CpuBackend)/fixtures; `rust-toolchain.toml`
   pins stable 1.97.0 (floor 1.86 honored); edition 2024, resolver 3, Cargo.lock +
   `--locked`. VERIFIED.
3. **Tolerances** (`crates/core/src/tolerances.rs`) — compared value-by-value against
   §7.3: TOL_OUTLINE_NM 1000 / SNAP_GUARD_NM 2 / TOL_SAG_NM 500 / TOL_ARC_RAD 1e-4 /
   TOL_ROW 1 / TOL_PRICE 1e-9 / TOL_FIBER 1e-8 / EPS_GK 0.08 / EPS_OPT 1e-3 /
   L2_DEPTH_MAX 40 / PERTURB_REL 1e-7, plus §7.4 FRONTIER_MAX 5_000_000 and §6.5.1
   GRID_R factors 2/400 (fn deferred to transport, D-039). **All values exact**; every
   constant carries `Consumed by:` + `Safe direction:` (machine-gated; gate proven by
   planted test AND my copy experiment). APRON_LEN_MAX exclusion recorded (D-039).
   One caveat → finding 3 (COORD_ABS_MAX_NM claim).
4. **Taxonomy** (`crates/core/src/error.rs`): five §3.3 channels exactly — InputError
   (file/offset/excerpt/nearest-supported), ModelBoundary{reserved_interface},
   Unknown{reason, budget_spent, retry_hint} as `Outcome` in the Ok channel (un-`?`-able,
   a RESULT), OpenProblem{gap_id} (enum cross-gated against GAPS.md), InternalError with
   type-enforced ReproDump. Exit map §7.6 exact 0–4 (t_exit_code_map read + t_exit_codes
   through the real binary; the no-op run exits 3 with the §7.6-verbatim
   `UNDECIDED: <reason>, budget spent: <…>, to proceed: <…>` final line — observed live
   in the determinism gate output). VERIFIED.
5. **Logging**: hand-rolled JSONL, `docs/schemas/log_event.json` committed AND
   include_str!-embedded (meta-test); writer validates in debug+tests (every EventKind
   instantiated), reader validates always; `warn_degraded(clause)` sole degraded-path API
   with schema-required `authorized_by` containing `§`. VERIFIED.
6. **Seeds/ids** (`crates/run/src/seed.rs`, `crates/core/src/ids.rs`): §3.2 letter modulo
   the recorded le64 encoding (D-011): sha256(le64(seed) ‖ module) → ChaCha12; per-module
   goldens pinned (independently cross-checked vs from-scratch Python per the session
   note); non-perturbation is a pure-function fact plus t_seed_new_module_no_perturbation;
   ids = blake2b-256 over canonical JSON with floats rejected at any depth (path named).
   VERIFIED.
7. **Records**: STATE.md matches the §15.1 schema (DONE/IN-FLIGHT/NEXT/DRIFT-WATCH,
   gate items by test name). DECISIONS.md D-001..D-040, all dated, one entry per override
   remapping (D-001..D-004, each with alternatives) and per runtime dependency
   (D-018..D-025); D-007 reserved to keep §6.8.1's cross-reference greppable. GAPS.md
   carries the §2.14 five (T2.2-Q, T4.2, C2, V2-NONGENERIC, RETURN-PATH) + G-T6-CONST +
   G-HIGHS-RAY with honest wrappers and touchpoints. VERIFIED (→ findings 2, 4).
8. **CI gates**: ten stages green (fmt; 11 text gates; deps closure over 22 crates;
   clippy -D warnings; test --workspace; T-DETERMINISM double-run byte-compare with
   D-009 masks + seed-1-differs; schema sanity; coverage accounting cli 96.7 / core 94.8 /
   run 90.4 ≥ 85 enforced, everything else pending-with-milestone or exempt-with-reason;
   cargo-deny licenses; gpu feature check). Checker line gate live against the stub
   (114/900) and **proven to trip at 964/900 in my planted copy**. Tolerance-literal and
   header lints proven the same way; snap-policy/determinism-ban/ASSUMES_GAP/gap-id/
   LINT-ALLOW/pins/trace gates verified by reading `xtask/src/lints.rs` (the CI stage and
   the planted self-tests call the same per-file gate functions; wiring `run_text_gates`
   aggregates all and fails on any). Deps rows verified: checker → {core, fits, io-kicad}
   + {serde, serde_json, thiserror, blake2} (jsonschema/rand/sha2 absent); master ↮ fiber
   (both → core only); gui → {core, run, io-kicad}; gpu → {core}. D-009 masked-telemetry
   is a RECORDED, REPORTED deviation with a pre-recorded strict-bytes alternative — not a
   silent contradiction (FAQ Q30 satisfied). VERIFIED.
9. **CLI**: full Appendix H surface (route | stage0..stage5 | check | bench | calibrate);
   single FLAG_TABLE with covering_test column; defaults tied to §7.3 consts by test;
   `--gpu` and hidden `--panic-self-test` additions recorded (D-023/D-004); stubs exit
   through the taxonomy (exit 3), never a panic (clippy denies + catch_unwind → 4).
   VERIFIED (→ finding 1).
10. **Docs**: docs/design/{m0-skeleton.md, api-map.md}, docs/schemas ×3, docs/perf/
    README.md, docs/traceability.md (Appendix C verbatim + STATUS, trace-gated). VERIFIED.
11. **Headers**: scripted check over every .rs under crates/ + xtask/ — zero files
    missing a first-line `//! Implements:` naming a §/Part anchor; lint-enforced.
    VERIFIED.
12. **Vault protocol**: session note + synthesized design note + three proposals exist;
    this note adds Audit/. (→ finding 5).

## Findings (all minor; none invalidates the gate)

**F1 (minor, honesty of the flag law).** Appendix H: every flag "is covered by at least
one test that overrides it." `bench --set/--tools/--timeout-min` name `t_exit_codes` as
covering test, but that test invokes bare `bench` (crates/cli/tests/t_exit_codes.rs:112)
without overriding those three flags, and `t_flag_table` asserts only that the named test
EXISTS (t_flag_table.rs:67), not that it overrides. Route flags are genuinely all
overridden (t_flag_echo). Fix cheaply at M8 when bench lands, or now with three argv
variants.

**F2 (minor, record accuracy).** STATE.md DRIFT-WATCH says "LINT-ALLOW count is 20 at M0
close"; the gate counts 21 at HEAD. Off-by-one in the authoritative record. Correct at
next STATE.md touch.

**F3 (minor, known-stale claim — watch item).** `COORD_ABS_MAX_NM = Nm(1 << 40)`
(tolerances.rs:100, D-015) claims it "keeps §6.1 exact predicates inside i128 headroom."
The M1 judge already showed 2^40 does NOT give i128 exactness for degree-4 predicates
(in_circle); superseded by D-041 (2^29 + centering) per [[Home]] — but the correction
exists only in the vault; the repo still ships the uncorrected claim. Harmless at M0
(exact kernel is a stub) and the amendment is scheduled as M1's first act. AUDIT WATCH:
if M1 code lands against 2^40 without D-041 applied, that escalates to blocking.

**F4 (minor, DECISIONS completeness).** Part XII: "numbered D-###, dated, rationale,
alternatives." D-018 (serde/serde_json) and D-023 (clap) carry no explicit Alternatives
line (D-019/D-020 name theirs implicitly: hand-rolled validator / one-hash
simplification). One line each closes it.

**F5 (minor, vault protocol).** Agent Protocol: decisions of consequence get vault
mirrors (`Decisions/D-### <title>.md`). None of D-001..D-040 is mirrored (only process
note P-001 exists). Repo DECISIONS.md is authoritative and complete, so this is
coordination debt, not record loss — but D-009 (the §3.2-vs-§3.4 conflict resolution)
and D-026/D-028 (checker policy) are exactly the "of consequence" class the protocol
means.

**F6 (minor, pre-disclosed lint under-approximation).** The tolerance-literal lint
catches negative-exponent literals, float literals in comparisons, and EPSILON — but not
`let t = 0.001; if x < t` or positive-magnitude literals bound to locals. §3.1's letter
("a numeric literal used as a tolerance anywhere else is a lint error") is therefore
approximated, not fully mechanized. This is honestly disclosed (design note §21, D-029
layered mitigation, dylint escalation recorded); noted here so the Part XIII audit
re-tests evasion once real numeric code exists.

## What I ran (gates_run, verbatim)

- `cargo xtask ci` in the real repo, twice — ALL TEN STAGES GREEN (17.7 s); working tree
  byte-clean before/after (`git status --short` empty).
- Determinism gate observed live: double no-op run byte-identical under D-009 masks;
  seed-1 run produced a different run_id/artifacts (streams live).
- Planted-violation experiment (scratchpad copy, cold xtask build): stage 1 fmt green →
  stage 2 FAILED with exactly the 4 expected violations (header, tolerance-literal ×2
  rules, checker 964/900). Gate catches its target violations end-to-end.
- Scripted header sweep (every .rs), checker physical-line count (114), §7.3
  value-by-value diff vs the directive, §7.6 exit-map read + t_exit_codes read,
  Appendix H surface diff vs flags.rs, deps.toml row inspection, pins.toml inspection
  (t_determinism hash-pinned).

Next audit round should re-run the planted battery after M1 lands (new crates join the
lint scan set) and verify D-041 supersession (F3).
