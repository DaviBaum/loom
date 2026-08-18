# D-059 — Part XII 60-line function standard: policy + fn-length gate

#M0 #law-traceability #law-stopping

Date: 2026-07-11. Mirror of repo DECISIONS.md D-059 (authoritative). Driver:
[[Audit/M0 round 2 — fidelity]] finding F1 (BLOCKING) — 13 functions over Part XII's
"functions ≤ 60 lines **or a DECISIONS entry**" with zero record anywhere: the
standard's own escape hatch (a D-###) was never written, making it a silent divergence
(FAQ Q30) that both round-1 audits missed. Fixed in
[[Sessions/2026-07-11 M0 fixes round 2]] (commits 8b0c51b, f515f61).

## Decision

1. **Product code** (non-test code of every `crates/` member, bins included) obeys the
   60-line bound — physical lines, `fn` keyword line through closing brace (the
   audit's counting) — machine-enforced by a new xtask **fn-length gate** in CI
   stage 2. The "or a DECISIONS entry" hatch is mechanized: an escape comment above
   the fn (standard LINT-ALLOW discipline, tag `fn-length`) whose clause must name a
   D-###; every escape is counted and printed by CI. \[CORRECTION 2026-07-12, audit
   M0 round 3 F1: "must name a D-###" was prescribed but NOT enforced as this mirror
   originally implied — a §-only clause suppressed and was counted. Enforced since
   the round-3 fix; see the amendment below.] **Escapes in force: zero** — the
   two product-code violations (cli `pipeline::route` 125, cli `report::build` 73)
   were refactored under the bound by pure extraction rather than grandfathered
   (behavior byte-identical under the walked T-DETERMINISM comparison).
2. **Tests exempt** (#[test] fns, #[cfg(test)] mods, files under tests/): linear
   assertion scripts whose top-to-bottom readability is their auditability; hash-pinned
   bodies (t_determinism now, T-BOWTIE at M5) are deliberately change-averse — style
   splits on pinned bodies invite the pin-move ceremony R15 exists to make rare.
3. **xtask exempt**: tooling outside the shipped product (same scope the D-029 lints
   already exclude); its single-pass gate fns are attack-proven by planted-violation
   self-tests — churning them for style risks quietly weakening a gate.
   Exemptions are scoped, not a license: STATE.md DRIFT-WATCH carries the creep watch.

Planted self-test: `t_planted_fn_length_violation` (long product fn red naming fn and
count; escape suppresses, even above attributes; cfg(test) exempt; real repo clean).
Re-attack through the real `cargo xtask lints` entry point on a throwaway plant: RED
naming the fn; control green.

## Alternatives rejected

- Record-only D-entry, no gate — an unenforced standard is exactly how this divergence
  happened; every other Part XII standard in the repo is mechanized.
- Enforce on tests/xtask too, refactor all 13 — moves the hash-pinned t_determinism
  body with zero semantic gain and rewrites five attack-proven gate fns for style.
- Escapes for route/build instead of refactoring — both decompose cleanly along
  stage-loop/report-section seams; starting the escape ledger dirty normalizes escapes.

## Amendment (2026-07-12) — enforce the D-###, not just prescribe it

Mirror of the repo D-059 amendment (authoritative), commit `40fbf59`. Driver:
[[Audit/M0 round 3 — fidelity]] finding F1 (BLOCKING): a planted over-60 product fn
escaped with `LINT-ALLOW(fn-length): §7.3 …` (no D-###) rode `cargo xtask lints`
machine-green, counted as a well-formed escape — the gate could not catch its target
violation. Fixed at both ends: `fn_len_escaped` suppresses only when the escape line
cites `D-` + three digits; the LINT-ALLOW discipline gate flags a D-###-less fn-length
escape as a violation and never counts it. `t_planted_fn_length_violation` gained the
§-only red case, verified to fail against the round-2 gate in a throwaway (load-bearing).
Honest residual, recorded: the check is form-only — a fabricated citation (`D-999`)
still rides; existence-in-DECISIONS.md cross-checking is the pre-recorded escalation.
Fixed in [[Sessions/2026-07-11 M0 fixes round 2]] (round-3 fix pass appended there).
