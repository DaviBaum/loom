# 2026-07-11 — M0 fixes round 2

#M0 #law-stopping #law-traceability

Fixer shift (round 2), post-adversarial-re-audit. Read in full: the 462-line directive
(all pages), `launch-prompt.txt` (Dave's overrides), [[Home]], [[Reference/Agent Protocol]].
Vault notes relied on: [[Audit/M0 round 2 — fidelity]] (the blocking finding),
[[Audit/M0 round 2 — determinism]], [[Sessions/2026-07-11 M0 fixes round 1]],
[[Sessions/2026-07-11 M0 build]], [[Design Notes/M0 skeleton design (SYNTHESIZED)]].
Repo: `C:\Users\Davi\loom\ceiling-router`, da837e5 → **f515f61** (main, tree clean,
two commits).

## Finding fixed (BLOCKING — round-2 fidelity audit F1)

**"Part XII 60-line function standard violated at 13 sites with no DECISIONS entry
(silent divergence)."** Part XII standards: "functions ≤ 60 lines or a DECISIONS
entry" — the escape hatch is a D-###, and none existed; no gate, no DRIFT-WATCH line,
no mention of the standard anywhere in the record (FAQ Q30: the directive forbids
being silently contradicted).

## Reproduced first (Law: no fix without a red repro)

- Independent brace-matched scan (from-scratch Python, scratchpad `fn_scan.py`, zero
  shared code with the repo or the audit): **all 13 sites confirmed with exact
  matching line counts** — route 125 (pipeline.rs:49–173), t_exit_codes 157,
  coverage::gate 142, deps_gate 120, gate_trace 101, t_determinism 93,
  t_planted_unwalked_artifact_violation 86, t_model_shells_serde_roundtrip 81,
  build 73 (report.rs:26–98), run_ci 71, t_planted_tolerance_literal_violation 71,
  t_report_skeleton 63, gate_determinism_bans 62.
- Record absence confirmed: grep of every repo .md ("60 lines|60-line|function
  length|fn.length|FN_LEN", case-insensitive) → zero hits. Silent divergence real,
  blocking severity earned.

## The fix (commits 8b0c51b + f515f61, D-059)

1. **Product code refactored, not grandfathered** (8b0c51b): `cli pipeline::route`
   125 → ≤60-line orchestrator + `run_stages`/`write_manifest`/`write_report`;
   `cli report::build` 73 → ≤60 + `push_resources`/`push_determinism`. Pure
   extraction; behavior byte-identical (determinism gate re-proves: identical
   command line twice, every walked artifact byte-equal; t_seed_pin goldens
   untouched — no stream changes).
2. **D-059 recorded** (f515f61): policy with rationale AND alternatives — product
   code (non-test code of every crates/ member) machine-enforced ≤ 60 physical lines
   (fn keyword line through closing brace, the audit's counting); the standard's own
   "or a DECISIONS entry" hatch mechanized as a counted `fn-length` escape comment
   requiring a D-### (LINT-ALLOW discipline gate enforces the reference)
   \[CORRECTION 2026-07-12, audit M0 round 3 F1: this claim was WRONG when written —
   nothing enforced the D-###; the discipline regex accepts `(§|D-\d{3})`, so a
   §-only fn-length escape suppressed and was counted. Enforcement shipped in the
   round-3 fix pass appended below.]; tests
   (#[test]/#[cfg(test)]/tests/) exempt — linear assertion scripts, hash-pinned
   bodies deliberately change-averse (R15); xtask exempt — tooling outside the
   product, same D-029 scope as the other lints, attack-proven gate fns not churned
   for style. Escapes in force at adoption: **zero**.
3. **xtask fn-length gate** wired into CI stage 2 (syn AST: ItemFn/ImplItemFn/
   TraitItemFn-with-default; skips cfg(test) mods and #[test] fns; escape window
   spans the line above the item's attributes through the fn line). Planted
   self-test `t_planted_fn_length_violation`: 63-line product fn red naming fn and
   count; escape suppresses (above attributes); cfg(test) exempt; REAL repo clean.
4. STATE.md: fix-round-2 DONE entry, stage-2 gate list updated, DRIFT-WATCH line
   (fn-length escape creep: ledger starts at zero, every escape costs a D-###).
   docs/design/m0-skeleton.md: divergence log §22 (this note's own gate list never
   planned fn-length — recorded per Part XII's update-on-divergence rule).

## Gates re-run (all witnessed)

- **Re-attack through the real entry point (throwaway `tw-fix2-fnlen`, uniquely named
  per the round-2 determinism auditor's protocol recommendation; the real repo never
  held a plant): RED.** Planted 68-line `planted_long_fn` in crates/master →
  `cargo xtask lints` exit 1: "fn `planted_long_fn` is 68 physical lines (> 60) —
  Part XII standards…". Control (plant removed): exit 0, escapes still 21.
- The attack round also caught MY first draft: a documentation comment in the new
  gate section contained the contiguous escape-marker text and tripped the LINT-ALLOW
  discipline gate ("malformed escape") — reworded to the marker()-assembly discipline
  the file already uses. The gates guard their own gatekeepers; left here as evidence
  they work.
- **`cargo xtask ci` (real repo, post-fix): ALL TEN STAGES GREEN in 20.9 s** — fmt ·
  12 text gates incl. fn-length (21 LINT-ALLOW escapes, each clause-bearing; checker
  114/900) · deps closure · clippy -D warnings · test --workspace --locked (14/14
  xtask planted self-tests incl. the new one; all cli suites) · determinism (walked,
  byte-exact) · schema sanity · coverage (cli/core/run ≥ 85 enforced) · cargo-deny ·
  gpu check. Post-commit `cargo xtask lints` green (D-031 HEAD coupling verified).
- Independent scan re-run post-refactor: over-60 list = 11 sites, ALL test fns or
  xtask (the two product-code sites gone); matches the gate's zero-violation verdict.

## Records

- DECISIONS.md: **D-059** (dated, rationale, alternatives). STATE.md updated (DONE /
  stage-2 list / Records line / DRIFT-WATCH). GAPS.md untouched — nothing newly open
  or closed. ci/pins.toml untouched (t_determinism body not edited; the pinned test
  needed no change).
- Vault mirror: [[Decisions/D-059 Part XII 60-line function standard]] (round-2
  fidelity F5 asked for mirrors of consequential decisions; this one ships with its
  decision).

## Not addressed (explicitly left as recorded debt, per the audits' own handoffs)

- Round-2 carried minors ride unchanged: F2 (D-041 supersession of the 2^40 claim =
  M1's first act), F3 (bench covering test → M8), F4 (D-018/D-023 alternatives
  lines), F5 for PRIOR decisions (D-058 mirror et al. — coordination debt, repo
  DECISIONS.md authoritative), plus the round-1 lint-evasion minors (#[path]
  smuggling, literal laundering, now_ms ban, log additionalProperties, pins depth)
  with their named owners/milestones.

## Handoff

- M0's record is now complete against the round-2 audit: the one blocking finding is
  fixed with the standard both recorded (D-059) and machine-enforced like every other
  Part XII standard in the repo. Re-attack red, control green, full gate green.
  Nothing here blocks M1; the fn-length gate will bind M1's kernel/io code from its
  first commit (new product fns > 60 lines fail CI without a D-###).
- Next agent: the fn-length escape ledger is at zero — keep it there or pay a D-###;
  the DRIFT-WATCH line is the tripwire.
- Throwaway with the attack/control transcripts: session scratchpad `tw-fix2-fnlen/`;
  scanner: `fn_scan.py`. The real repo never held a plant.

## Adversarial mini-audit of this fix (§15.1: weakest thing shipped)

1. The fn-length gate measures syn item spans; a fn assembled by macro expansion has
   no source span to measure — macro-generated long fns are invisible to it (same
   class as the recorded syn-lint evasion limits, D-029; dylint remains the
   escalation path).
2. The tests/xtask exemption is a standing temptation: a future agent could move a
   long product fn into xtask to dodge the gate. The deps whitelist makes xtask
   unimportable from product crates, so the dodge buys nothing functional — but the
   DRIFT-WATCH line exists because the temptation does.
3. The escape window (line above attributes → fn line) accepts an escape comment
   separated from its fn by nothing; a comment drifting away from its fn during a
   refactor silently stops escaping and the gate goes red — safe direction (false
   red, never false green).

---

# Round-3 fix pass (2026-07-12) — F1: fn-length escape hatch now enforces its D-###

#M0 #law-stopping #law-traceability

Fixer shift (round 3, appended here per orchestrator instruction). Read in full: the
462-line directive (all pages), `launch-prompt.txt` (Dave's overrides), [[Home]],
[[Reference/Agent Protocol]]. Vault notes relied on: [[Audit/M0 round 3 — fidelity]]
(the blocking finding under fix), [[Decisions/D-059 Part XII 60-line function standard]],
this note's round-2 record above, [[Sessions/2026-07-11 M0 fixes round 1]],
[[Audit/M0 round 2 — fidelity]], [[Sessions/2026-07-11 M0 build]],
[[Design Notes/M0 skeleton design (SYNTHESIZED)]].
Repo: `C:\Users\Davi\loom\ceiling-router`, f515f61 → **40fbf59** (main, tree clean,
one commit).

## Finding fixed (BLOCKING — round-3 fidelity audit F1)

**"fn-length escape hatch does not enforce the DECISIONS entry it mechanizes (gate
cannot catch its target violation)."** Part XII's standard is "functions ≤ 60 lines
OR a DECISIONS entry"; the round-2 gate suppressed on the `LINT-ALLOW(fn-length)`
marker alone, and the LINT-ALLOW discipline gate's clause regex accepts `(§|D-\d{3})`
— so an over-60 product fn escaped with a §-only clause (no DECISIONS entry anywhere)
rode `cargo xtask lints` machine-green, counted as a well-formed escape. Gate-honesty
hole, not a live divergence: the shipped tree was compliant (zero escapes in force).

## Reproduced first (Law: no fix without a red repro)

- Throwaway clone `tw-fix3-fnlen-dreq` (session scratchpad; the real repo never held
  a plant) @ f515f61: planted 68-line `planted_long_fn_fixv` in crates/master/src/lib.rs
  under `// LINT-ALLOW(fn-length): §7.3 no decisions entry cited here` →
  `cargo xtask lints` **EXIT 0**, escape counted as #22, nothing red — the audit's
  probe reproduced exactly (transcript `r3fix-lint-evasion.out`).

## The fix (commit 40fbf59, D-059 amendment)

1. **`fn_len_escaped` (xtask/src/lints.rs)**: suppresses only when the escape line
   also cites `D-` + three digits (new `cites_decision` helper, same acceptance shape
   as the discipline regex's `D-\d{3}`). A §-only escape leaves the fn red.
2. **LINT-ALLOW discipline gate**: an escape tagged `fn-length` whose clause lacks a
   D-### is now a named violation ("must cite its licensing DECISIONS entry …
   Part XII's hatch is a DECISIONS entry, a § clause alone is not one") and is never
   counted in the escape ledger — no impotent escapes polluting the count.
3. **`t_planted_fn_length_violation` extended** (never weakened — Law of Stopping):
   new §-only case asserts the fn stays red in gate_fn_length (naming the fn and
   prescribing the D-### hatch) AND the discipline gate flags the escape, uncounted;
   plus a counted-when-legitimate assert on the D-### case. **Verified load-bearing:
   the extended test run against the round-2 gate code in the throwaway FAILS on
   exactly the new assertion** ("§-only escape must NOT suppress…", planted.rs:355,
   transcript `r3fix-test-vs-old.out`).
4. Records: repo DECISIONS.md **D-059 amendment** (dated; the hole, the two-ended
   enforcement, and the honest residual: the check is FORM-only — a fabricated
   `D-999` citation still rides; existence-in-DECISIONS.md cross-check is the
   pre-recorded escalation). STATE.md fix-round-3 DONE entry + round-3 DRIFT-WATCH
   line (the tempting record-only fix, refused). docs/design/m0-skeleton.md §22
   divergence log. Vault: this note's round-2 overclaim and the D-059 mirror's
   "must name a D-###" line carry CORRECTION markers (the audit trail is edits, not
   erasures); the mirror gained the amendment section.

## Gates re-run (all witnessed; fixes regress other gates, so everything)

- **Re-attack through the real entry point (throwaway, final shipped gate code): RED.**
  `cargo xtask lints` exit 1, BOTH violations named — fn-length: "fn
  `planted_long_fn_fixv` is 68 physical lines (> 60) … policy D-059"; discipline:
  "fn-length escape must cite its licensing DECISIONS entry … (D-059; audit M0-R3 F1)"
  (transcript `r3fix-lint-attack.out`).
- **The legitimate hatch still works end-to-end**: same plant with the clause flipped
  to `D-059 throwaway hatch check` → exit 0, suppressed AND counted (escapes 22)
  (transcript `r3fix-lint-hatch.out`). Control (plant reverted): exit 0, **21 escapes**
  = STATE.md's recorded count; full planted suite 13/13 green in the throwaway
  (transcript `r3fix-lint-control.out`).
- **Real repo `cargo xtask ci` @ the 40fbf59 tree: ALL TEN STAGES GREEN in 17.0 s**
  (fmt · 12 text gates incl. fn-length + discipline, 21 escapes, checker 114/900 ·
  deps closure · clippy -D warnings · test --workspace --locked incl. the extended
  planted test · determinism walked byte-exact · schema sanity · coverage cli/core/run
  ≥ 85 · cargo-deny · gpu check) (transcript `r3fix-ci-final.out`). One clippy trip
  during development (doc_lazy_continuation: a doc-comment line starting with
  "greater-than 60-line" parsed as a blockquote) — fixed by rephrasing, caught by the
  gates before commit; the gates guard their gatekeepers, again.
- Post-commit `cargo xtask lints` green (D-031 HEAD coupling verified; ci/pins.toml
  untouched — t_determinism body not edited, no pin move owed).
- GAPS.md untouched — nothing newly open or closed.

## Not addressed (explicitly left as recorded debt, per the audit's own handoff)

- Round-3 F2 (minor): `is_test_path` breadth (`/tests/` matches `src/tests/` too) —
  rides with the M1 evasion re-test per the audit's handoff, same family as the
  recorded `#[path]` smuggling minor.
- All carried minors ride unchanged with their named owners/milestones (D-041
  supersession = M1's first act; bench covering test → M8; D-018/D-023 alternatives
  lines; prior-decision vault mirrors; round-1 lint-evasion family).

## Handoff

- Round-3 F1 is closed the only honest way: the gate now goes RED on its target
  violation (over-60 product fn, no DECISIONS entry, §-only escape), the legitimate
  D-### hatch still suppresses and is counted, and the record sites no longer claim
  enforcement that predates it. Escapes in force: still zero.
- Next agent: an fn-length escape now costs a REAL `D-###` on the escape line — and
  honesty beyond form (the entry must actually exist and license it) remains a review
  duty; if an audit ever finds a fabricated citation, escalate per the D-059 amendment
  (existence cross-check).
- Throwaway with all transcripts: session scratchpad `tw-fix3-fnlen-dreq/` +
  `r3fix-*.out` (evasion repro, test-vs-old-code red, attack, hatch, control, final CI).
  The real repo never held a plant (git status byte-clean before/after every gate run).

## Adversarial mini-audit of this fix (§15.1: weakest thing shipped)

1. `cites_decision` is form-only: `LINT-ALLOW(fn-length): D-999 because I said so`
   rides machine-green with no D-999 in DECISIONS.md. Recorded in the D-059 amendment
   with the escalation pre-decided (existence cross-check) — the same class of
   residual as fake-§ clauses on every OTHER escape tag, which nobody cross-checks
   either; the discipline gate enforces form, audits enforce truth.
2. The D-### must be on the escape LINE; a clause wrapped across two comment lines
   does not suppress — safe direction (false red, never false green), the same
   asymmetry the round-2 note recorded for escape comments drifting from their fn.
3. The discipline-gate check keys on the contiguous `marker() + "fn-length)"` text;
   a creative tag like `fn-length,snap-policy)` would dodge the D-### requirement —
   but such a tag never suppresses the fn-length gate either (its needle is exact),
   so the dodge buys nothing: the fn stays red. Verified reasoning, not tested;
   fold into the M1 evasion re-test alongside F2.
