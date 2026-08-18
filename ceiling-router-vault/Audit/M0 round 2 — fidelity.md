# M0 round 2 — spec-fidelity re-verification (post-fix)

#M0 #law-traceability #law-checker #law-numerics #law-stopping

Date: 2026-07-11. Adversarial spec-fidelity auditor, round 2 (re-verification after the
fix pass). Tier A ingestion: full 462-line directive (all pages), `launch-prompt.txt`
overrides, [[Home]], [[Reference/Agent Protocol]]. Vault notes relied on:
[[Sessions/2026-07-11 M0 fixes round 1]], [[Sessions/2026-07-11 M0 build]],
[[Audit/M0 round 1 — fidelity]], [[Audit/M0 round 1 — gates]],
[[Audit/M0 round 1 — determinism]], [[Design Notes/M0 skeleton design (SYNTHESIZED)]].
Repo audited at HEAD `da837e5` (main, tree clean before and after every gate run; the
real repo was never mutated — all plants ran in a throwaway copy `tw2/` under the
session scratchpad). Everything re-run, not just the fixed items.

## Verdict

**The D-058 fix is real and verified: the round-1 blocking hole is closed, the required
re-attack goes RED, and no runtime gate regressed.** However, this round surfaces **one
blocking spec-fidelity finding both prior audits missed**: the Part XII 60-line function
standard is violated at 13 sites with no DECISIONS entry — a silent divergence from a
normative standard whose own text names the escape hatch (a D-### entry) that was never
written. The M0 gate machinery is honestly green; the record is not complete until this
divergence is either recorded or refactored away. Four carried minors re-confirmed.

## The fix, re-verified adversarially (round 1 blocking finding 1 + corollary 3)

- `xtask/src/determinism.rs::compare_runs` and the hash-pinned `t_determinism` now walk
  BOTH run dirs (own independent walkers), assert relative file-set equality both
  directions, byte-compare every file, mask only root `log.jsonl`/`report.md` by name,
  and refuse a zero-artifact comparison. Code read line-by-line; matches D-058's claims.
- **Re-attack D2 (the audit-mandated close condition): RED.** Planted
  `stage{k}/extra.json` carrying `std::process::id()` in the throwaway:
  `cargo xtask determinism` exit 1 — "decision artifact differs between runs: …
  stage0/extra.json (§3.2 byte-compare)"; pinned `t_determinism` FAILED at
  t_determinism.rs:116 — "artifact stage0/extra.json must be byte-identical (§3.2)".
- **File-set attack (missing/extra direction): RED.** Planted a nondeterministic
  artifact NAME (`extra_<pid>.json`): exit 1 — "emitted artifact file sets differ
  between runs (§3.2/D-058)" naming all six only-in-first and only-in-re-run paths.
- Real repo: `cargo xtask ci` ALL TEN STAGES GREEN (16.9 s); determinism stage reports
  "run directory byte-exact (9 artifacts walked, identical file sets)".
- D-031 coupling honored: `git show --stat da837e5` shows ci/pins.toml (new hash
  e7a9d609…) and DECISIONS.md (D-058, dated, rationale AND alternatives) in the same
  commit. STATE.md LINT-ALLOW count corrected to 21 (round-1 fidelity F2 closed;
  live count re-measured: 21, matches).

## Regression battery (fixes regress other gates — so everything re-ran)

- Planted in a fresh throwaway: header stripped from `crates/persist/src/lib.rs`,
  `x < 1e-9` comparison in `crates/master/src/lib.rs`, checker inflated to 1015
  physical lines. `cargo xtask lints` exit 1 with **all 4 expected violations named**
  (header lint, tolerance-literal ×2 rules, checker 1015/900). Control (plants
  restored): GREEN, checker 114/900. No lint-gate regression.
- Seed derivation §3.2 — **independently re-derived this round** (closing round 1's
  "could not verify" item): from-scratch Python ChaCha12 (djb 64/64 counter/nonce
  variant) + hashlib sha256(le64(0) ‖ module) reproduced **all 12 golden fingerprints
  exactly** (12/12). The derivation tree is letter-exact modulo the recorded le64
  encoding (D-011); ids are blake2b-256 (ids.rs read).
- Exit codes probed live through the real binary: missing board → 2; `stage3` → 3;
  bare `bench` → 3; hidden `--panic-self-test` → 4 via catch_unwind. §7.6 map 0–4
  exact in `core::error::exit_code` (read).
- §7.3 value-by-value diff: all 13 constants exact (TOL_OUTLINE 1000 / SNAP_GUARD 2 /
  TOL_SAG 500 / TOL_ARC_RAD 1e-4 / TOL_ROW 1 / TOL_PRICE 1e-9 / TOL_FIBER 1e-8 /
  EPS_GK 0.08 / EPS_OPT 1e-3 / L2_DEPTH_MAX 40 / PERTURB_REL 1e-7 / FRONTIER_MAX 5e6 /
  GRID_R 2/400), every one with `Consumed by:` + `Safe direction:`.
- §3.3 five channels exact (InputError, ModelBoundary, Unknown-as-Outcome un-`?`-able,
  OpenProblem{gap_id} cross-gated vs GAPS.md, InternalError with type-enforced
  ReproDump). Appendix H surface complete (route | stage0..5 | check | bench |
  calibrate) from ONE `FLAG_TABLE`. Header sweep: 0 of ~120 .rs files missing
  `//! Implements:`. Workspace: 22 members, every Part VI module, GUI + GPU stubs,
  toolchain pinned 1.97.0. `.gitattributes` explicit eol policy; `.gitignore`
  /target + /artifacts. docs/{design,schemas,perf} present with the M0 design note.
  DECISIONS.md 41 entries (D-001..D-040 + D-058; D-041..057 reserved), every override
  remap and every runtime dep covered. GAPS.md carries the §2.14 five + G-T6-CONST +
  G-HIGHS-RAY. STATE.md matches §15.1.

## Findings

### F1 (BLOCKING) — Part XII 60-line function standard: 13 violations, zero D-entries, zero record

Part XII standards: "functions ≤ 60 lines **or a DECISIONS entry**." Scan of every .rs
under crates/ + xtask/ (brace-matched, physical lines):

| lines | site |
|---|---|
| 157 | crates/cli/tests/t_exit_codes.rs `t_exit_codes` |
| 142 | xtask/src/coverage.rs `gate` |
| 125 | **crates/cli/src/pipeline.rs `route` (product code, lines 49–173)** |
| 120 | xtask/src/gates.rs `deps_gate` |
| 101 | xtask/src/lints.rs `gate_trace` |
| 93 | crates/cli/tests/t_determinism.rs `t_determinism` (hash-pinned body) |
| 86 | xtask/tests/planted.rs `t_planted_unwalked_artifact_violation` |
| 81 | crates/core/src/model.rs `t_model_shells_serde_roundtrip` |
| 73 | **crates/cli/src/report.rs `build` (product code)** |
| 71 | xtask/src/gates.rs `run_ci` · xtask/tests/planted.rs `t_planted_tolerance_literal_violation` |
| 63 | crates/cli/tests/t_report_skeleton.rs `t_report_skeleton` |
| 62 | xtask/src/lints.rs `gate_determinism_bans` |

Grep of DECISIONS.md, STATE.md, docs/design/*, and the vault design notes finds **no
mention of the standard anywhere** — no D-entry, no gate, no DRIFT-WATCH line. Even
under the most conservative reading (product code only, tests/tooling exempt),
`route()` at 125 lines and `report::build` at 73 stand unrecorded. `route()` was
already 125 lines at bd6194b — both round-1 audits missed it — and the fix pass grew
`t_determinism` to 93 and added an 86-line planted test, so the divergence is live and
growing. Per the audit discipline (FAQ Q30: the directive forbids being silently
contradicted; the standard's own escape hatch is a D-###), this is a silent divergence
→ BLOCKING. **The remedy is cheap and honest**: one dated D-### stating the policy
(e.g., the rule binds product crates; xtask/test fns exempt with rationale +
alternatives; refactor-or-record plan for `route`/`build`), optionally an xtask
fn-length gate so the standard is machine-enforced like every other Part XII standard
in this repo. Until it exists, M0's record silently contradicts Part XII's letter.

### F2 (minor, carried watch item) — COORD_ABS_MAX_NM = 2^40 stale claim still shipped

tolerances.rs:100 + exact.rs header still claim 2^40 "keeps §6.1 exact predicates
inside i128 headroom"; the M1 judge superseded this (D-041, 2^29 + centering) in the
vault only. exact.rs is still a 27-line honest stub, so still minor. **Escalates to
blocking the moment M1 kernel code lands without D-041 applied** (unchanged from
round 1 F3 / determinism F4).

### F3 (minor, carried) — bench flags' covering test does not override them

`bench --set/--tools/--timeout-min` name `t_exit_codes` as covering test; it invokes
bare `bench` (t_exit_codes.rs, args loop). Appendix H flag law approximated. Rides to
M8 per the round-1 handoff (recorded debt, not silent).

### F4 (minor, carried) — D-018 and D-023 still carry no explicit Alternatives line

Part XII: "numbered D-###, dated, rationale, alternatives." One line each closes it.

### F5 (minor, carried) — vault Decisions/ mirrors still absent, now including D-058

Agent Protocol: decisions of consequence get `Decisions/D-### <title>.md` mirrors.
D-058 — a blocking-audit-driven gate redefinition, exactly the "of consequence" class —
was not mirrored either. Repo DECISIONS.md is authoritative and complete, so this stays
coordination debt, not record loss.

### Carried debt confirmed still open (recorded, not re-counted): gates-audit minor 2
(literal laundering through a `let` binding), minor 4 (pins coupling depth);
determinism-audit F1 (`#[path]` smuggling), F2 (`now_ms` ban), F3 (log_event
additionalProperties), F5 (release write-side validation), F6 (long paths). All remain
pre-declared with owners/milestones; none silent.

## Gates run (everything, verbatim)

- `cargo xtask ci` — real repo, ALL TEN STAGES GREEN (16.9 s); tree byte-clean after.
- `cargo xtask lints` — real repo, GREEN; LINT-ALLOW 21 = STATE.md's corrected count.
- T-DETERMINISM (ci stage 6) — GREEN: 9 artifacts walked, identical file sets, D-009
  masks only, seed-1 differs.
- Re-attack D2 (throwaway) — xtask gate RED exit 1 + pinned t_determinism RED, both
  naming stage0/extra.json. Required close condition met.
- File-set attack, nondeterministic artifact name (throwaway) — RED, both directions.
- Planted lint battery (header/tolerance-literal/checker-1015) — RED, 4/4 named;
  control GREEN (114/900).
- Seed goldens 12/12 re-derived from scratch (independent Python ChaCha12 + sha256).
- Live exit-code probes 2/3/3/4; §7.6 map read.
- §7.3 value diff; §3.3/§7.6 taxonomy read; Appendix H surface diff; header sweep
  (0 missing); checker line count 114/900; D-058 same-commit pins coupling
  (git show --stat); DECISIONS/GAPS/STATE line-by-line; fn-length scan (→ F1).

## Handoff

- Fix F1 with a single dated D-### (policy + rationale + alternatives) or refactors;
  add the fn-length xtask gate if the policy is "product code ≤ 60". Re-run
  `cargo xtask ci` after. This does not require re-opening any runtime gate — every
  mechanism is green and attack-proven.
- F2 remains M1's first act (D-041 supersession, both doc sites + snap mirror).
- Throwaway with all round-2 attacks: session scratchpad `tw2/` (det-attack-a.out,
  det-attack-b.out, det-attack-c.out, lint-attack.out, lint-control.out). The real
  repo never held a plant.
