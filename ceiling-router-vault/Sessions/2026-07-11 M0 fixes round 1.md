# 2026-07-11 — M0 fixes round 1

#M0 #law-stopping #law-numerics

Fixer shift (round 1), post-adversarial-audit. Read in full: the 462-line directive,
`launch-prompt.txt` (Dave's overrides), [[Home]], [[Reference/Agent Protocol]].
Vault notes relied on: [[Audit/M0 round 1 — gates]] (the blocking finding),
[[Audit/M0 round 1 — determinism]], [[Audit/M0 round 1 — fidelity]],
[[Sessions/2026-07-11 M0 build]], [[Design Notes/M0 skeleton design (SYNTHESIZED)]].
Repo: `C:\Users\Davi\loom\ceiling-router`, bd6194b → **da837e5** (main, tree clean).

## Finding fixed (BLOCKING — gates audit finding 1, + corollary finding 3)

**"T-DETERMINISM compares a fixed enumerated artifact list, not the emitted run
directory."** §3.2/§1.4/E2E-6's letter is "byte-compares every emitted artifact"; the
committed gate enumerated exactly stage{0..5}/stage_result.json, run_manifest.json,
log.jsonl (masked), report.md (masked) in three places (xtask compare_runs, pinned
t_determinism, pipeline artifact_hashes) and never asserted file-set equality.

## Reproduced first (Law: no fix without a red repro) — in the scratchpad throwaway `tw/`

- Planted the audit's D2 attack (nondeterministic `stage{k}/extra.json` carrying the
  pid, written after each stage_result): **old gate exit 0** — "byte-exact decision
  artifacts" — with `first-run/stage0/extra.json` = `{"pid":45900}` vs re-run
  `{"pid":13540}` inside the compared dirs; **old pinned t_determinism also green**.
  Finding verified real, blocking severity earned.

## The fix (commit da837e5, D-058)

1. `xtask/src/determinism.rs::compare_runs` — walks BOTH run dirs recursively; asserts
   identical relative file sets (missing or extra artifact = failure, both directions
   named); byte-compares EVERY file, strict files first (so the true offender is named
   before the report — whose DETERMINISM section now hashes everything — diverges as a
   symptom); D-009 masks applied only to root `log.jsonl` (3 keys) / `report.md`
   (RESOURCES) BY NAME — a nested file with those names is compared strictly (safe
   direction); zero-artifact comparison refuses (no vacuous green). Mask list still has
   exactly one home. Walker is gate-local on purpose: no shared enumeration with the
   code under audit.
2. `crates/cli/tests/t_determinism.rs` (hash-pinned) — same walk with its OWN
   independent walker: file-set equality + byte-compare of every file except the two
   root telemetry files (structurally compared instead; mask list stays in xtask);
   floor assert `compared >= 7` refuses a vacuous loop. **Pin moved per D-031**:
   ci/pins.toml new hash e7a9d609… + same-commit DECISIONS.md D-058 (the sanctioned
   edit kind; pins gate green on HEAD and working tree).
3. `crates/cli/src/pipeline.rs::artifact_hashes` — report DETERMINISM section now walks
   the run dir (sorted, §3.2), excluding exactly log.jsonl (telemetry, still open) and
   report.md (cannot contain its own hash): every artifact M1–M7 add is hashed into the
   report automatically — the under-claiming half of the finding.
4. New tests: `t_planted_unwalked_artifact_violation` (xtask/tests/planted.rs — extra,
   missing, nested-diff, unmasked-log-diff, report-diff-outside-RESOURCES, zero-artifact
   all RED; masked-telemetry-only diffs pass) and `t_artifact_hashes_walk` (cli unit —
   unenumerated artifact hashed; the two exclusions; sorted order).

## Gates re-run (all witnessed)

- **Re-attack (required by the audit handoff): D2 plant vs FIXED gate → RED.**
  `cargo xtask determinism` exit 1: "decision artifact differs between runs: …
  stage0/extra.json (§3.2 byte-compare)"; pinned t_determinism FAILED: "artifact
  stage0/extra.json must be byte-identical (§3.2)". Control (plant removed): gate
  green — "run directory byte-exact (9 artifacts walked, identical file sets)".
- **`cargo xtask ci` (real repo, post-fix): ALL TEN STAGES GREEN in 22.0 s** — fmt ·
  11 text gates (pins gate green with the moved pin) · deps closure · clippy -D
  warnings · test --workspace --locked (xtask 12 planted tests; cli suites incl.
  rewritten t_determinism + t_artifact_hashes_walk) · determinism (walked) · schema
  sanity · coverage (cli 96.9 / core 94.8 / run 90.4 ≥ 85) · cargo-deny · gpu check.
  Post-commit `cargo xtask lints` green (D-031 HEAD coupling verified).

## Records

- DECISIONS.md: **D-058** (rationale + alternatives; D-041..D-057 reservation line for
  the M1 blueprints so numbering stays collision-free). STATE.md: fix-round DONE entry,
  stage-6 description updated, LINT-ALLOW count corrected 20 → 21 (fidelity audit F2,
  "correct at next touch" — no new escapes added by this fix). GAPS.md: untouched —
  nothing newly open, nothing closed there.

## Not addressed (explicitly left as recorded debt, per the audits' own handoffs)

- Gates-audit minors 2 (literal laundering) and 4 (pins coupling depth) ride to M1.
- Determinism-audit minors F1 (`#[path]` smuggling), F2 (now_ms ban), F3 (log schema
  additionalProperties), F5, F6 ride per that note's fix-order suggestion.
- Fidelity minors F1/F3/F4/F5 ride (F3 = D-041 supersession is M1's first act).

## Handoff

- The M0 gate is now honestly green **with the blocking hole closed**; the audit's
  required "re-attack must go red" condition is met. M1 may launch per Home.md.
- Next agent touching t_determinism (the M1 FEAS-1 retarget, STATE.md NEXT #4):
  the walk + `compared >= 7` floor lives inside the pinned body — the retarget edit is
  again the D-031 sanctioned kind (pins.toml + same-commit D-entry).
- Throwaway with the attack/fix sequence: session scratchpad `tw/` (det-attack.out,
  det-clean.out). Real repo never held the plant.

## Adversarial mini-audit of this fix (§15.1: weakest thing shipped)

- The two masks match by root-relative NAME; if M3+ ever emits a legitimate per-stage
  log.jsonl it will byte-compare strictly and the gate will go red — that is the safe
  direction, but the failure will surprise whoever does it: the D-entry to write then
  is a mask-scope extension, not a gate weakening. Written here so it is not
  rediscovered the hard way.
- `walk_files` uses `to_string_lossy` (artifact names are ASCII today); a non-UTF-8
  artifact filename would compare by lossy name. No such producer exists in-repo; the
  header lint's file-naming discipline makes this theoretical at M0.
