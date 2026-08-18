# 2026-07-12 M1 debt fixes (all nine round-1 minors closed)

#M1 #M2 #law-checker #law-numerics #law-traceability #law-stopping

Debt fixer (Tier B — targeted ingestion per [[Reference/Agent Protocol]]: Part 0,
§2.9/§2.13–2.14, Part III §3.1–3.4, §4.2–4.3, §6.3 entire, §6.13.2, Part VII entire,
Part XI M2 gate, Appendices A/E.3/F.2 read in full via paged Reads). Vault notes
relied on: [[Home]], [[Reference/Agent Protocol]],
[[Design Notes/M0 skeleton design (SYNTHESIZED)]],
[[Sessions/2026-07-12 M1 integration]], [[Audit/M1 round 1 — gates]],
[[Audit/M1 round 1 — math]], [[Audit/M1 round 1 — fidelity]].

**All nine recorded minors from the M1 round-1 adversarial audit are FIXED — none
deferred.** Eight commits on main after `0f37b34` (M1 close) + one records commit.
The two D-042-fence phrasings (math F1, fidelity F1) were confirmed to be ONE
finding and reconciled into one fix, so nine list items = eight defects.

## Inherited working tree (disclosure)

The repo working tree already carried uncommitted fixes for math F2/F3 and the
unimodular strategy (a prior interrupted session, unattributed). They were NOT
taken on faith: both findings were reproduced against the pre-fix kernel in a
scratchpad throwaway (t_enclosure_release_domains PANICS in debug pre-fix; the
audit's inverted-Enc probe deserializes silently pre-fix), the missing DECISIONS
amendments the code cited were written, the strategy was wired to an actual
consumer and plant-verified, and only then committed.

## What shipped (commit → finding)

1. `ccfc15e` math F2 — enclosure release-mode exactness domains now degrade to
   honest full-range enclosures in EVERY build profile (atan2 full codomain, sweep
   full range, radius via Enc::from_nm2 bracket); D-045 amendment records the
   rejected release-panic alternative (Law 2: a wide interval is a verdict, a panic
   is not). Test: t_enclosure_release_domains (mpmath-class O2 containment).
2. `347823c` math F3 — Enc deserialize validates via `#[serde(try_from = "EncWire")]`
   (non-NaN, lo ≤ hi; ±∞ legal); D-044 amendment. Test: t_enc_deserialize_validates.
3. `adf632b` gates F3 — T-EXACT-ORIENT ulp-adversarial half:
   testkit::strategies::unimodular_near_collinear (convergent pairs, cross = ±1
   exact at product magnitude 2^48–2^56) + deterministic pin
   (2^29−1, 2^29)/(2^29, 2^29+1). Plant-verified: full-f64 orient fails both
   immediately; every pre-existing half rode green under the same plant.
4. `e49f08f` gates F4 — io-kicad proptest persistence wired to committed
   tests/proptest-regressions/ via cfg() helpers (core's pattern); the two M1
   witnesses migrated by git mv. Plant-verified live. Probe subtlety worth
   remembering: persisted seeds replay FIRST and a failure on a replayed seed is
   never re-saved (by proptest design) — a naive probe reads as "persistence
   broken" when it is working.
5. `e541f3c` gates F2 — D-061: xtask ignore-attribute gate (tests included,
   comments skipped, cfg_attr form covered, escape = LINT-ALLOW(ignore): D-###)
   + pin hash widened to non-doc attributes + signature + body (t_determinism
   pins.toml hash moved, body unchanged, D-031 same-commit ceremony). Audit plants
   3/3B re-run through `cargo xtask lints`: both RED. Landed before M5/T-BOWTIE as
   required. Residual recorded: macro-assembled attrs / file-level cfg.
6. `3f6c8de` math F1 = fidelity F1 — gate_dist2_fence built per D-042's recorded
   promise; amendment reconciles the two audit phrasings and renders "advisory" as
   fail-with-escape-hatch. Test: t_planted_dist2_fence_violation.
7. `e83d76b` gates F1 — D-062: coverage stage instrumented pre-pass
   (`--no-report -- --list`) + single loud retry printing the full first failure.
   Rejected: touching the pinned t_determinism body.
8. `d32f39a` fidelity F2 — GAPS.md G-HIGHS-RAY → "open — carried to pre-M3".

## What passed (run at close, not taken on faith)

- `cargo xtask ci` — full ten stages, run TWICE consecutively (the flake item's
  proof demand): see repo STATE.md for the double-green record.
- `cargo test --workspace --locked` — green, 0 ignored (now a machine claim via the
  ignore gate, not a grep).
- New tests by name: t_enclosure_release_domains, t_enc_deserialize_validates,
  t_exact_orient_unimodular (+ pinned corner in t_exact_orient),
  t_planted_ignore_violation, t_planted_dist2_fence_violation,
  t_pin_hash_semantics (attribute/doc halves), io-kicad persistence cfg wiring.
- Every plant reverted; throwaway lives in the session scratchpad, repo never
  mutated by probes.

## What failed / found en route

- None blocking. The io-kicad persistence probe initially looked like a failed fix
  (see item 4) — root-caused to proptest replay semantics, not the wiring.
- The inherited uncommitted diff cited DECISIONS amendments that did not exist yet
  (record/reality divergence in the making) — written before commit.

## What the next agent needs to know

- M2 physics launches from repo STATE.md NEXT unchanged (design note first, §0.3).
- G-HIGHS-RAY spike STILL open — needed before M3; ledger now says so correctly.
- If the D-062 retry WARNING ever fires in a CI log, paste it into STATE.md
  DRIFT-WATCH; twice in a week → reopen D-062.
- The ignore gate + dist2 fence are line-local tripwires with recorded residuals
  (D-061/D-042 amendments name the escalations — expansion-level checking).
- T-BOWTIE inherits the (now attribute-widened) pin at M5; the pin ceremony is
  unchanged (pins.toml + same-commit D-entry).

## DRIFT-WATCH (this shift; mirrored in repo STATE.md)

- Tempted to commit the inherited fixes without reproducing their findings first —
  reproduced both against the pre-fix kernel (reproduce-first applies to inherited
  diffs too).
- Tempted to record "persistence wiring broken" on the first confusing probe —
  root-caused instead; the wrong finding would have poisoned the next audit.
- Tempted to defer the pin-hash widening ("the ignore gate already covers it") —
  the audit named both halves; both landed; the widening also catches cfg/should_panic
  games on pinned tests that the ignore gate cannot see.
