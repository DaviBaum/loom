# M0 round 3 — gates (adversarial gate re-audit, post fix round 3)

#M0 #law-numerics #law-stopping #law-traceability

Date: 2026-07-12. Auditor: independent adversarial gate auditor, re-verification
round 3 after the round-3 fix pass (D-059 amendment: fn-length escape D-###
enforcement, commit 40fbf59). Tier A ingestion: full 462-line directive (all pages),
`launch-prompt.txt` (Dave's overrides), [[Home]], [[Reference/Agent Protocol]].
Vault notes relied on: [[Sessions/2026-07-11 M0 fixes round 2]] (incl. the appended
round-3 fix pass — the fix under audit), [[Sessions/2026-07-11 M0 fixes round 1]],
[[Audit/M0 round 3 — fidelity]] (the blocking finding the fix answers),
[[Audit/M0 round 2 — gates]], [[Audit/M0 round 1 — gates]],
[[Sessions/2026-07-11 M0 build]], [[Design Notes/M0 skeleton design (SYNTHESIZED)]].

Repo audited: `C:\Users\Davi\loom\ceiling-router` @ HEAD `40fbf59` (main; tree
byte-clean verified by `git status --porcelain` at open and at close — the real repo
and the vault were never mutated; all plants ran in a uniquely named throwaway clone
`<session scratchpad>\tw-gates3-40fbf59`). EVERYTHING re-run, not just the fixed item
— fixes regress other gates.

## Verdict

**M0 gate: honestly green. Zero blocking findings.** Every gate independently re-run
passes on the committed tree; every planted target violation — including live
re-verification of the round-3 fix (a §-only fn-length escape now goes RED through
the real `cargo xtask lints` entry point, flagged by BOTH the fn-length gate and the
LINT-ALLOW discipline gate, and is never counted) — is caught with the offender
named. Controls (plants reverted) are green with the recorded baselines (21 escapes,
checker 114/900, determinism 9 artifacts byte-exact). The round-3 fix regressed
nothing. Two carried minors re-confirmed still open by live probe (recorded debt
with owners, not drift).

## Gates run independently (committed tree @ 40fbf59)

| Gate | Result |
|---|---|
| `cargo build --workspace --locked` | PASS (22 crates) |
| `cargo test --workspace --locked` | PASS — 61 suites, 0 failed (incl. the extended `t_planted_fn_length_violation`, whose §-only assertion sits at planted.rs:358) |
| `cargo clippy --workspace --all-targets --locked -- -D warnings` | PASS (exit 0) |
| `cargo fmt --all --check` | PASS (exit 0) |
| `cargo xtask ci` (gate of record) | PASS — ALL TEN STAGES GREEN in 34.2 s (fmt · text gates · deps closure · clippy · test · determinism · schema sanity · coverage cli 97.2 / core 94.8 / run 90.4 ≥ 85, all 22 crates accounted enforced/pending/exempt · cargo-deny licenses · gpu feature check) |
| `cargo xtask lints` (13 text gates incl. fn-length + discipline) | PASS — 21 LINT-ALLOW escapes, each clause-bearing; fn-length escapes in force: 0 |
| Checker line-count gate (T-CHECK-SIZE) | PASS — 114/900; independently recounted by `wc -l` over all 5 checker .rs files (bin 44 + check 25 + lib 9 + verify_cert 22 + tests 14 = 114) |
| T-DETERMINISM (`cargo xtask determinism` standalone AND ci stage 6; pinned `t_determinism` under test stage) | PASS — "run directory byte-exact (9 artifacts walked, identical file sets)"; D-009 masks telemetry only; seed-1 run differs |
| Records spot-check | D-059 amendment present in DECISIONS.md (incl. the honest form-only residual at line 417: fabricated `D-999` rides, existence cross-check pre-recorded as escalation); STATE.md fix-round-3 entry + DRIFT-WATCH; tree clean at close |

## Attacks on the gates (throwaway `tw-gates3-40fbf59`; one plant at a time; reverted after each; control at close)

| # | Planted violation | Expected | Observed |
|---|---|---|---|
| A | Raw tolerance literal `x < 1e-9` comparison in `crates/master/src/lib.rs` (feasibility-path crate) | tolerance-literal lint fails | **RED as required** — exit 1, BOTH rules fire (float-literal-in-comparison §3.1/Law 3 + negative-exponent literal outside core/tolerances), file:line named |
| A′ | Laundered: `let t = 0.000001; x < t` in master (carried round-1/2 minor) | still evades (recorded debt) | **still NOT caught** — exit 0; status unchanged, D-029 dylint escalation owns it at M1 |
| B | Ad hoc float→int rounding `(x * 2.0).round() as i64` in `crates/realize/src/lib.rs` | snap-policy lint fails | **RED as required** — exit 1, "`.round(` outside run/src/snap.rs — §7.2: snapping is the ONE sanctioned float→int crossing (Law 3)", realize/src/lib.rs:25 named |
| C | Checker inflated to 925 physical lines (filler in check.rs) | line gate fails | **RED as required** — exit 1, "checker is 925 physical lines (> 900, Law 2 hard budget; D-028 counts everything incl. tests)", itemized per file |
| D | HashMap iteration order leaked into a NEW emitted artifact (`stage{k}/order.json` written from `HashMap::keys()` in `pipeline::run_stages`) | T-DETERMINISM fails | **RED as required, BOTH halves** — `cargo xtask determinism` exit 1: "decision artifact differs between runs: … stage0/order.json (§3.2 byte-compare)"; pinned `t_determinism` FAILED at t_determinism.rs:116: "artifact stage0/order.json must be byte-identical (§3.2)" |
| E1 | Bare 66-line product fn in `crates/sketch/src/lib.rs` | fn-length gate fails | **RED** — exit 1, fn and count named, D-### hatch prescribed |
| E2 | Same fn under `LINT-ALLOW(fn-length): §7.3 …` (§-only escape — round-3 fidelity F1's exact probe, against the SHIPPED fix) | must now be RED (the fix under audit) | **RED as required, BOTH gates** — fn-length: fn stays red at 66 lines; discipline: "fn-length escape must cite its licensing DECISIONS entry … a § clause alone is not one (D-059; audit M0-R3 F1)"; escape NOT counted (ledger stays 21) — no impotent escapes pollute the count |
| E3 | Same fn, clause flipped to `D-059 …` (legitimate hatch) | suppressed AND counted | **GREEN as required** — exit 0, escapes in force: 22, the escape listed with its clause |
| E4 | Same fn, fabricated `D-999 …` citation | rides green (recorded residual) | **exit 0, escape counted** — exactly the form-only scope the D-059 amendment records (DECISIONS.md:417) with the existence cross-check pre-recorded as escalation; recorded debt confirmed accurate, not a new finding |
| — | Controls: all plants reverted, throwaway tree clean | lints + determinism green | **GREEN** — lints exit 0 (21 escapes, checker 114/900); determinism exit 0 (9 artifacts walked, identical file sets) |

## Findings

### F1 (minor, carried from rounds 1/2, re-confirmed live this round) — tolerance-literal lint still evadable by let-binding laundering

Attack A′ re-run against the 40fbf59 gate code: exit 0. Unchanged, pre-declared,
recorded (D-029 dylint escalation; owner M1 when real float thresholds land). Not a
gate failure — the gate catches the straightforward form of its target class
(attack A red).

### F2 (minor, carried — recorded-residual family, re-confirmed live this round) — fn-length D-### check is form-only

Attack E4: a fabricated `D-999` citation suppresses and is counted. This is exactly
what the D-059 amendment declares (form-only check; existence-in-DECISIONS.md
cross-check is the pre-recorded escalation), so the record is honest; the route is
open until someone wires the existence cross-check. Same class as fake-§ clauses on
every other escape tag. Fold into the M1 evasion re-test alongside round-3 fidelity
F2 (`is_test_path` breadth).

### Nothing else

No new defects. All other carried minors (#[path] smuggling, now_ms ban, log
additionalProperties, pins coupling depth, D-041 supersession as M1's first act —
standing watch item that escalates to blocking when M1 kernel code lands, bench
covering test, D-018/D-023 alternatives lines, prior-decision vault mirrors) remain
open exactly as recorded with named owners; none is on the gate-coverage critical
path at M0.

## What round 3 (gates beat) closed vs round 2

- Round-3 fidelity F1 (fn-length escape hatch not enforcing its D-###): **verified
  fixed by live re-attack through the real entry point** — the §-only probe that
  rode machine-green at f515f61 now goes red at 40fbf59 with both gates naming it,
  the legitimate D-### hatch still works end-to-end (suppressed + counted), and the
  planted self-test carries the load-bearing §-only assertion.
- All round-1/round-2 attack classes re-proven red at 40fbf59 (A/B/C/D/E1): the
  round-3 fix regressed no other gate.
- Full independent gate battery re-run green on the committed tree.

## Repro pointers

- Throwaway with all plants/reverts: session scratchpad `tw-gates3-40fbf59/`;
  transcripts beside it: attackA/Aprime/B/C/E1/E2/E3/E4.out,
  attackD-xtask.out, attackD-pinned.out, control-lints.out, control-det.out. Every
  plant is marked "planted by gate auditor round 3" in its diff.
- One auditor-side stumble kept for honesty: the first E2 plant wrote `§` in cp1252
  (Python default encoding on Windows) and the lints runner refused the file as
  invalid UTF-8 — a red for the wrong reason. Re-planted with explicit UTF-8; the
  reported E2 result is from the clean plant. Auditors beware: encode plants
  explicitly or a false red can masquerade as a catch.
- The real repo never held a plant; tree byte-clean at open and close (HEAD 40fbf59).

## Handoff

- M0 gate is honestly green under re-attack for the third round; the round-3 fix is
  real and regressed nothing. Nothing on the gates beat blocks M1.
- M1 inherits, unchanged: the laundering route (F1 here) closes when real float
  thresholds land (D-029); the D-### existence cross-check (F2 here) and
  `is_test_path` breadth fold into the M1 evasion re-test; D-041 supersession stays
  M1's first act and escalates if ignored.
