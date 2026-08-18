# M0 round 3 — spec-fidelity re-verification (post-D-059 fix pass)

#M0 #law-traceability #law-checker #law-numerics #law-stopping

Date: 2026-07-12. Adversarial spec-fidelity auditor, re-verification after fix round 2
(D-059). Tier A ingestion: full 462-line directive (all pages), `launch-prompt.txt`
(Dave's overrides), [[Home]], [[Reference/Agent Protocol]]. Vault notes relied on:
[[Sessions/2026-07-11 M0 fixes round 2]] (the fix under audit),
[[Sessions/2026-07-11 M0 fixes round 1]], [[Sessions/2026-07-11 M0 build]],
[[Audit/M0 round 2 — fidelity]], [[Audit/M0 round 2 — determinism]],
[[Audit/M0 round 1 — fidelity]], [[Decisions/D-059 Part XII 60-line function standard]],
[[Design Notes/M0 skeleton design (SYNTHESIZED)]].

Repo audited at HEAD `f515f61` (main, tree byte-clean before and after every gate run;
the real repo was never mutated — all plants ran in a uniquely named throwaway clone
`tw3-fid-r3` under the session scratchpad, per the round-2 determinism auditor's
protocol recommendation). Everything re-run, not just the fixed item.

Note on numbering: my launch prompt named this note "round 2", but
`Audit/M0 round 2 — fidelity.md` is the pre-fix audit record that fix round 2 responds
to — overwriting it would destroy the audit trail. This note is round 3.

## Verdict

**The D-059 fix is real for the violation it targeted: route/build genuinely refactored
under 60 lines (independent scan confirms 0 product-code violations, 11 over-60 fns all
in the recorded exempt classes), the policy is recorded with rationale AND alternatives,
mirrored to the vault, divergence-logged in the design note, and the new fn-length gate
goes RED on a planted 68-line product fn through the real `cargo xtask lints` entry
point. No other gate regressed — the full round-1/round-2 attack battery re-ran red on
plants and green on controls.** However, adversarial probing of the NEW gate found one
blocking hole: the mechanized escape hatch does not actually require a DECISIONS entry —
a >60-line product fn with a `LINT-ALLOW(fn-length)` escape citing only a § clause
passes `cargo xtask lints` machine-green (confirmed exit 0), while Part XII's hatch is
specifically "or a DECISIONS entry" and D-059's own record (vault mirror, session note,
commit message, and the gate's error text) prescribes/claims a D-### requirement that
nothing enforces. The shipped tree is compliant today (zero escapes in force); the gate
is not yet honest against its target violation. One-line fix.

## The D-059 fix, re-verified adversarially

- `crates/cli/src/pipeline.rs::route` is now 47 lines (orchestrator +
  run_stages/write_manifest/write_report); `report.rs::build` under 60 — read
  line-by-line; pure extraction as claimed. `git diff da837e5..f515f61` touches only
  {DECISIONS.md, STATE.md, cli pipeline/report, m0-skeleton.md, xtask gates/lints,
  planted.rs} — seed/ids/error/tolerances byte-untouched; `ci/pins.toml` untouched
  (t_determinism body not edited — D-031 coupling not owed).
- **Independent scan** (from-scratch Python brace-matcher, zero shared code with the
  repo, the fix, or prior audits): over-60 list = 11 sites, ALL in
  tests/cfg(test)/xtask (157 t_exit_codes … 62 gate_determinism_bans); PRODUCT-class
  violations: **0**. Matches the fix session's post-refactor scan exactly.
- **Re-attack through the real entry point (throwaway): RED.** Planted 68-line
  `planted_long_fn_r3` in crates/master → `cargo xtask lints` exit 1: "fn
  `planted_long_fn_r3` is 68 physical lines (> 60) — Part XII standards … policy
  D-059". Control (plants reverted): exit 0, 21 escapes, checker 114/900.
- Gate code read: syn AST over ItemFn/ImplItemFn/TraitItemFn-with-default; #[test] fns,
  #[cfg(test)] mods, `/tests/` paths, and xtask exempt — matches D-059's stated policy
  (but see F1/F2). Planted self-test `t_planted_fn_length_violation` covers red /
  escape-suppresses / cfg(test)-exempt / real-repo-clean, and runs in CI stage 5.
- Records: DECISIONS.md D-059 dated with rationale AND alternatives; STATE.md fix-round
  DONE entry + DRIFT-WATCH fn-length-creep line; docs/design/m0-skeleton.md §22
  divergence log updated; vault mirror [[Decisions/D-059 Part XII 60-line function
  standard]] present (the first mirrored D-entry — round-2 F5 partially answered).

## Regression battery (fixes regress other gates — everything re-ran)

- `cargo xtask ci` — real repo @ f515f61: **ALL TEN STAGES GREEN in 17.5 s** (fmt · 12
  text gates incl. fn-length · deps closure · clippy -D warnings · test --workspace
  --locked · determinism "9 artifacts walked, identical file sets; seed-1 differs" ·
  schema sanity · coverage cli 97.2 / core 94.8 / run 90.4 ≥ 85 · cargo-deny · gpu
  check). Tree byte-clean after.
- **Combined plant battery (throwaway): RED, all 5 named in one run** — header stripped
  from persist (header lint), `x < 1e-9` in master (both tolerance-literal rules),
  checker inflated to 914/900 (itemized per file), 68-line product fn (fn-length).
  Control: GREEN, 21 escapes (= STATE.md's corrected count), checker 114/900.
- **D-058 re-attack (round-1 blocking finding stays closed): RED.** Planted pid-bearing
  `stage{k}/extra.json` in the pipeline → `cargo xtask determinism` exit 1: "decision
  artifact differs between runs: … stage0/extra.json (§3.2 byte-compare)". Control:
  green, byte-exact.
- **Seed derivation §3.2 re-derived from scratch AGAIN this round** (my own Python
  ChaCha12 djb-variant + hashlib sha256, written this shift): **12/12 golden
  fingerprints MATCH** (sha256(le64(0) ‖ module) → ChaCha12 first-u64 LE). ids =
  blake2b-256 over canonical float-rejecting JSON (ids.rs read).
- **Exit codes probed live through the real binary**: missing board → 2; directory as
  board → 2; `check` without artifact flags → 2; noop-board route → 3 with the §7.6
  UNDECIDED final line verbatim (comma form); `stage3` → 3; bare `bench` → 3; hidden
  `--panic-self-test` → 4; `--help` → 0. §7.6 map 0–4 exact in `core::error::exit_code`
  (read).
- **§7.3 value-by-value diff**: all 13 constants exact (TOL_OUTLINE 1000 / SNAP_GUARD 2
  / TOL_SAG 500 / TOL_ARC_RAD 1e-4 / TOL_ROW 1 / TOL_PRICE 1e-9 / TOL_FIBER 1e-8 /
  EPS_GK 0.08 / EPS_OPT 1e-3 / L2_DEPTH_MAX 40 / PERTURB_REL 1e-7 / FRONTIER_MAX 5e6 /
  GRID_R 2/400), every one with `Consumed by:` + `Safe direction:`.
- §3.3 five channels exact (InputError, ModelBoundary, Unknown{reason, budget_spent,
  retry_hint} as an un-`?`-able Outcome in the Ok channel, OpenProblem{gap_id}
  cross-gated vs GAPS.md, InternalError with type-enforced ReproDump). Appendix H
  surface complete (route | stage0..5 | check | bench | calibrate) from ONE FLAG_TABLE;
  flag defaults tied to §7.3 consts by test. Header sweep (independent): 0 of ~120 .rs
  files missing `//! Implements:`. Checker: 114/900 (independent count). Part XII
  no-unwrap/no-panic: workspace clippy denies (unwrap_used/expect_used/panic/todo/
  unimplemented) + clean grep. Workspace 22 members = every Part VI module + GUI/GPU
  stubs; toolchain pinned 1.97.0; .gitignore /target + /artifacts; .gitattributes
  explicit eol policy. GAPS.md = §2.14 five + G-T6-CONST + G-HIGHS-RAY. STATE.md matches
  §15.1 (DONE/IN-FLIGHT/NEXT/DRIFT-WATCH) with both fix rounds recorded.

## Findings

### F1 (BLOCKING) — the fn-length escape hatch does not require the DECISIONS entry it mechanizes

Part XII: "functions ≤ 60 lines **or a DECISIONS entry**." D-059 mechanizes the hatch
as `// LINT-ALLOW(fn-length): D-### <why>`; the vault mirror and fix session note say
the clause "must name a D-###" and that "the LINT-ALLOW discipline gate enforces the
reference"; the gate's own error message prescribes `D-### <why>`. **Nothing enforces
it.** `fn_len_escaped` (xtask/src/lints.rs) suppresses on `LINT-ALLOW(fn-length)`
alone; the discipline gate's escape regex accepts `(§|D-\d{3})` — a § clause with no
D-### is "well-formed". Confirmed by probe in the throwaway: a 68-line product fn in
crates/master with `// LINT-ALLOW(fn-length): §7.3 no decisions entry cited here` →
`cargo xtask lints` **exit 0** (escape counted 22, nothing red). That is Part XII's
target violation — a >60-line product fn with NO DECISIONS entry — riding machine-green,
the same "gate cannot catch its target violation" class that made round 1's D2 and
round 2's F1 blocking. The shipped tree is compliant today (zero escapes in force), so
this is a gate-honesty hole, not a live divergence. **Fix is one line plus a record
correction**: require `D-\d{3}` in the fn-length escape clause (in `fn_len_escaped` or
as a dedicated discipline check), extend `t_planted_fn_length_violation` with a §-only
escape that must stay red, and correct D-059's claim (repo text says "counted … like
every other escape", which is accurate; the vault mirror and session note overclaim
"enforces the reference").

### F2 (minor, new — recorded-evasion family) — the gates' test exemption is broader than D-059's stated scope

`is_test_path` = `relpath.contains("/tests/")`, so a file at `crates/<x>/src/tests/…`
(compiled into the product if declared as a non-cfg(test) module) is exempt from the
fn-length gate — and from the sibling text gates that share the predicate — with no
escape comment and no count. D-059's stated exemption is "#[test] fns, #[cfg(test)]
mods, files under tests/" (the cargo integration-test dir). Same family as the recorded
`#[path]`-smuggling minor (round-1 determinism F1); no such file exists in the repo
today. Fold into the M1 evasion re-test: either tighten the predicate to
`crates/<x>/tests/` roots or record the broader scope.

### Carried minors re-confirmed still open (recorded, not silent; none regressed)

- **COORD_ABS_MAX_NM = 2^40 stale i128 claim** (tolerances.rs:100 + exact.rs header) —
  unchanged; D-041 supersession remains M1's first act; **escalates to blocking the
  moment M1 kernel code lands against it** (standing watch item since round 1).
- Bench flags' covering test (`t_exit_codes`) still invokes bare `bench` — Appendix H
  flag law approximated; rides to M8 per the round-1 handoff.
- D-018 and D-023 still carry no explicit Alternatives line (Part XII letter); one line
  each.
- Vault Decisions/ mirrors for PRIOR consequential entries (D-058, D-009, D-026/27/28)
  still absent — D-059 is mirrored, so the practice has started; coordination debt only
  (repo DECISIONS.md authoritative and complete).
- Round-1 lint-evasion family (literal laundering via let-binding, `#[path]` smuggling,
  now_ms ban, log additionalProperties, pins coupling depth) — all still open exactly
  as recorded with owners/milestones.

## Gates run (everything, verbatim)

- `cargo xtask ci` — real repo @ f515f61, ALL TEN STAGES GREEN (17.5 s); tree byte-clean
  before/after.
- Independent fn-length scan (from-scratch brace-matcher): 0 product violations; 11
  over-60 all exempt-class — matches the gate's verdict and the fix note's scan.
- fn-length re-attack (throwaway, real `cargo xtask lints` entry): RED exit 1 naming
  fn and count; control GREEN exit 0.
- §-only-escape evasion probe (throwaway): **exit 0 → F1 confirmed**; plant reverted.
- Combined plant battery (header / tolerance-literal ×2 / checker 914 / fn-length):
  RED, 5/5 named; control GREEN (21 escapes, checker 114/900).
- D-058 D2 re-attack (pid extra.json): RED both gates; control GREEN (9 artifacts
  walked, identical file sets).
- Seed goldens 12/12 re-derived from scratch (own ChaCha12+sha256, this shift).
- Live exit-code probes: 2/2/2/3/3/3/4/0 as itemized above; UNDECIDED line verbatim.
- §7.3 diff (13/13 exact + clause + safe direction); §3.3/§7.6 taxonomy read; Appendix
  H surface diff; header sweep (0 missing); checker line count (114); Part XII
  unwrap/panic denies; workspace/toolchain/.gitignore/.gitattributes;
  DECISIONS/GAPS/STATE line-by-line; m0-skeleton §22 divergence log; D-059 vault mirror
  vs repo diff.

## Handoff

- Close F1 before calling the fn-length gate honest: enforce `D-\d{3}` in fn-length
  escape clauses + extend the planted test (§-only escape must be red) + one-line
  record correction in the vault mirror/session note. No refactoring owed; the tree
  itself is compliant.
- F2 rides with the M1 evasion re-test (same family as `#[path]` smuggling).
- M1 still owes D-041 supersession first (standing watch item; escalates if ignored).
- Throwaway with all transcripts: session scratchpad `tw3-fid-r3/` (lint-attack.out,
  lint-control.out, lint-evasion.out, det-attack.out, det-control.out); scanner:
  scratchpad `audit_scan.py`. The real repo never held a plant (git status byte-clean
  at close, verified).

---

# Round-3 re-verification (post-fix, 2026-07-12) — F1 CLOSED; M0 gate honestly green

#M0 #law-traceability #law-checker #law-numerics #law-stopping

Independent re-verification pass after the round-3 fix (commit `40fbf59`), appended to
this note rather than overwriting it — the section above is the pre-fix record the fix
responds to; the audit trail is edits, not erasures. Tier A ingestion this shift: the
full 462-line directive (all pages), `launch-prompt.txt` (Dave's overrides), [[Home]],
[[Reference/Agent Protocol]]. Vault notes relied on:
[[Sessions/2026-07-11 M0 fixes round 2]] (incl. its appended round-3 fix pass — the fix
under audit), the pre-fix section of this note, [[Audit/M0 round 2 — fidelity]],
[[Sessions/2026-07-11 M0 fixes round 1]], [[Sessions/2026-07-11 M0 build]],
[[Decisions/D-059 Part XII 60-line function standard]],
[[Design Notes/M0 skeleton design (SYNTHESIZED)]].

Repo audited at HEAD `40fbf59` (main; `git status --porcelain` byte-clean before and
after every gate run). The real repo was never mutated — every plant ran in a uniquely
named throwaway clone `tw-r3v-fid` under this session's scratchpad. Everything re-run,
not just the fixed item.

## Verdict

**F1 is closed the way the handoff demanded, and nothing regressed. The M0 gate is
honestly green — no blocking findings this round.** The fix is two-ended exactly as
claimed: `fn_len_escaped` now requires a `D-` + three-digit citation on the escape line
(`cites_decision`, xtask/src/lints.rs), and the LINT-ALLOW discipline gate flags a
D-###-less fn-length escape as a named violation, never counted. My own plants confirm:
the F1 evasion (§-only escape on a 68-line product fn in crates/master) now goes **RED
exit 1 through the real `cargo xtask lints` entry point with BOTH violations named** and
the escape uncounted (ledger stays 21); the legitimate `D-059` hatch still suppresses
and is counted (22); control is green (21 escapes, checker 114/900). The extended
planted test is load-bearing, not decorative: run against the round-2 gate code
(f515f61's lints.rs checked out into the throwaway), `t_planted_fn_length_violation`
FAILS at planted.rs:355 on exactly the new assertion ("§-only escape must NOT suppress
the fn-length violation"), and passes against HEAD. Records are consistent: D-059
amendment (dated, the hole, the two-ended fix, the honest form-only residual with
pre-recorded escalation), STATE.md fix-round-3 DONE + DRIFT-WATCH, m0-skeleton §22
divergence log, and the vault mirror + round-2 session note carry CORRECTION markers
instead of rewrites.

## Everything re-run (fixes regress other gates)

- **`cargo xtask ci` — real repo @ 40fbf59: ALL TEN STAGES GREEN in 21.7 s** (fmt · 12
  text gates incl. fn-length + discipline · deps closure · clippy -D warnings · test
  --workspace --locked incl. the extended planted test · determinism "9 artifacts
  walked, identical file sets; seed-1 differs" · schema sanity (3 schemas) · coverage
  cli 97.2 / core 94.8 / run 90.4 ≥ 85 with the honest 22-crate accounting · cargo-deny
  · gpu check). Tree byte-clean after.
- **F1 re-attack (throwaway, real entry point): RED.** 68-line `planted_long_fn_r3v`
  under `LINT-ALLOW(fn-length): §7.3 …` → exit 1, fn-length violation naming fn and
  count AND discipline violation "must cite its licensing DECISIONS entry"; escape
  ledger unchanged at 21 (never counted). Hatch flipped to `D-059 …` → exit 0,
  suppressed, counted (22). Control → exit 0, 21 escapes.
- **Load-bearing check on the extended test:** round-2 gate code + round-3 test in the
  throwaway → FAILED at planted.rs:355 ("§-only escape must NOT suppress"); HEAD gate →
  passes. The fixer's throwaway claim independently reproduced.
- **Combined plant battery: RED, 5/5 named in one run** — header stripped from persist,
  `x < 1e-9` in master (both tolerance-literal rules fire), 68-line no-escape fn,
  checker inflated to 915/900. Control green.
- **D-058 re-attack (round-1 blocking stays closed): RED.** pid-bearing
  `stage{k}/extra.json` planted in the pipeline → `cargo xtask determinism` exit 1
  naming stage0/extra.json (§3.2 byte-compare). Control: green, byte-exact.
- **The fixer's mini-audit item 3, converted from reasoning to fact:** creative tag
  `LINT-ALLOW(fn-length,snap-policy)` above a 68-line fn → double RED (fn-length gate:
  needle is exact, no suppression; discipline gate: malformed escape — comma not in the
  tag class). The dodge buys nothing, now witnessed.
- **The recorded residual, confirmed exactly as recorded:** `LINT-ALLOW(fn-length):
  D-999 …` (fabricated citation) rides exit 0, counted — matching the D-059 amendment's
  honest form-only disclosure verbatim, with the existence cross-check pre-recorded as
  escalation. Recorded, not silent; not a finding.
- **Seed derivation §3.2 re-derived from scratch AGAIN this shift** (my own Python
  ChaCha12 + hashlib sha256, zero shared code with the repo or prior audits): **12/12
  golden fingerprints MATCH.** ids = blake2b-256 over float-rejecting canonical JSON
  (ids.rs read).
- **Exit codes probed live through the real binary:** missing board → 2; directory as
  board → 2; `check` without artifact flags → 2; noop-board route → 3 with the §7.6
  UNDECIDED final line verbatim in report.md; `stage3` → 3; bare `bench` → 3;
  `calibrate` → 3; hidden `--panic-self-test` → 4; `--help` → 0. §7.6 map 0–4 exact in
  `core::error::exit_code` (read).
- **§7.3 value-by-value:** all 13 constants exact, every one with `Consumed by:` +
  `Safe direction:` (read line-by-line). §3.3 five channels exact: InputError,
  ModelBoundary, Unknown{reason, budget_spent, retry_hint} as an un-`?`-able `Outcome`
  in the Ok channel, OpenProblem{gap_id} cross-gated vs GAPS.md, InternalError with
  type-enforced ReproDump. Part XII no-unwrap/no-panic: workspace clippy denies
  (unwrap_used/expect_used/panic) confirmed in Cargo.toml.
- **Appendix H:** surface complete (route | stage0..5 | check | bench | calibrate) from
  ONE `FLAG_TABLE` with defaults + covering-test column; eps defaults tied to §7.3
  constants by `t_flag_defaults_match_tolerances`.
- **Independent fn-length scan (from-scratch brace matcher, written this shift):
  0 product-code violations**; 13 over-60 fns, all tests/xtask (recorded exempt
  classes). Header sweep: 107/107 .rs files open `//! Implements:`. Checker 114/900
  (independent count).
- **Records line-by-line:** DECISIONS.md 42 entries — D-001..D-004 cover all four
  override remaps, every runtime dependency has its entry, D-059 amendment present and
  accurate; GAPS.md = §2.14 five + G-T6-CONST + G-HIGHS-RAY; STATE.md matches §15.1
  (DONE/IN-FLIGHT/NEXT/DRIFT-WATCH) with all three fix rounds; workspace 22 members =
  every Part VI module + GUI/GPU stubs; toolchain pinned 1.97.0; .gitignore /target +
  /artifacts; .gitattributes explicit eol policy; docs/{design,schemas,perf} with the
  M0 design note; vault mirror [[Decisions/D-059 Part XII 60-line function standard]]
  carries the CORRECTION + amendment section.

## Findings (no blocking)

### F1-b (minor, new) — GAPS.md points at vault mirrors that do not exist

Repo GAPS.md line 6: "Vault mirrors live under `ceiling-router-vault/Gaps/`." The vault
`Gaps/` directory is **empty**. An affirmative false pointer in an authoritative record
— same coordination-debt family as the carried Decisions-mirror minor, but this one is
a claim, not an omission. One-line fix: reword to "mirrors go under…" or write the
seven mirror stubs per the Agent Protocol.

### F2-b (minor, new — DRIFT-WATCH tripwire, self-set) — exempt over-60 list grew 11 → 13 in the fix commit

STATE.md's own DRIFT-WATCH says "an auditor re-running the scan should see the exempt
list shrink, not grow." The round-3 fix grew `t_planted_fn_length_violation` to 106
lines and `gate_lint_allow` to 61 — both xtask, both exempt by recorded D-059 policy,
both grown as a necessary consequence of the fix, so this is not a divergence; but the
repo set this tripwire for itself and it just tripped. `gate_lint_allow` is one line
over; trivially extractable at next touch.

### Carried minors re-confirmed open (recorded, not silent; none regressed)

- COORD_ABS_MAX_NM = 2^40 stale i128 claim (tolerances.rs:100) — unchanged; D-041
  supersession is M1's first act; **escalates to blocking when M1 kernel code lands
  against it** (standing watch since round 1).
- Pre-fix F2 (`is_test_path` matches `src/tests/` too) — unchanged, rides with the M1
  evasion re-test per the handoff above.
- Bench flags' covering test invokes bare `bench` (M8); D-018/D-023 Alternatives lines;
  vault Decisions/ mirrors for prior consequential entries; the round-1 lint-evasion
  family; fabricated-D-### form-only residual (recorded in the D-059 amendment).

## Gates run (verbatim list)

`cargo xtask ci` real repo ALL TEN GREEN (21.7 s, tree byte-clean before/after) · F1
§-only re-attack RED + hatch green + control green (throwaway, real entry point) ·
extended-test-vs-round-2-gate FAILS at the new assertion (load-bearing) · combined
plant battery 5/5 RED + control green · D-058 pid re-attack RED + control green ·
creative-tag probe double-RED · fabricated-D-999 probe rides-as-recorded · seed goldens
12/12 from scratch · live exit codes 2/2/2/3/3/3/3/4/0 + UNDECIDED verbatim · §7.3
13/13 with clause + safe direction · §3.3/§7.6 read · blake2b ids read · Appendix H
diff · header sweep 107/107 · checker 114/900 · independent fn-length scan 0 product ·
DECISIONS/GAPS/STATE/workspace/toolchain/.gitignore/.gitattributes/docs/vault-mirror
line-by-line.

## Handoff

- **M0 stands honestly green at `40fbf59`.** Round-3 F1 is closed with a load-bearing
  test; every prior blocking finding (rounds 1–3) re-attacked RED this shift. Nothing
  here blocks M1.
- M1's first act remains the D-041 supersession (standing escalation trigger); fold the
  `is_test_path` breadth and creative-tag cases into the M1 evasion re-test (the latter
  is now witnessed, so the re-test has a transcript to pin).
- The two new minors (GAPS.md false pointer; exempt-list growth) are one-line fixes at
  next touch — neither reopens the gate.
- Throwaway with all transcripts: session scratchpad `tw-r3v-fid/`; scanners:
  scratchpad `fn_scan_r3v.py`, `seed_check.py` (both from scratch this shift). The real
  repo never held a plant (git status byte-clean at open and close, verified).
