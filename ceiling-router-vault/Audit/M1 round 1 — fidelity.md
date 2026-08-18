# M1 round 1 — fidelity (adversarial fidelity & round-trip audit)

#M1 #law-numerics #law-checker #law-traceability #law-stopping

Date: 2026-07-12. Auditor: Tier A (directive read in full, all 462 lines, four pages).
Sources relied on: [[Home]], [[Reference/Agent Protocol]],
[[Design Notes/M0 skeleton design (SYNTHESIZED)]],
[[Design Notes/M1 module 1 exact kernel (SYNTHESIZED)]],
[[Design Notes/M1 module 2 kicad io (SYNTHESIZED)]],
[[Sessions/2026-07-12 M1 foundation]], [[Sessions/2026-07-12 M1 module 1 build]],
[[Sessions/2026-07-12 M1 module 2 build]], [[Sessions/2026-07-12 M1 integration]],
repo STATE.md / DECISIONS.md / GAPS.md / docs at `0f37b34`.

## Verdict

**M1 GATE STANDS — honestly green.** Zero blocking findings. Two minor findings
(one record-vs-reality divergence on a D-042 defense-in-depth lint, one stale GAPS
status column). Every exactness and round-trip claim I attacked held, including on
adversarial files the committed suite does not construct.

## Gates re-run by the auditor (not taken on faith)

- `cargo xtask ci` at `0f37b34`: **exit 0, ALL TEN STAGES GREEN** (fmt; text gates
  incl. tolerance-doc/-literal, snap-policy, fn-length, LINT-ALLOW, pins, trace,
  checker line gate; deps closure; clippy -D warnings; workspace tests; determinism
  on mini — 9 artifacts walked, seed-1 differs; schema sanity; coverage core 97.2 /
  run 90.4 / cli 96.1 / io-kicad 89.9, all ≥ 85; cargo-deny; gpu seam).
- Workspace tests summed from the run: **125 passed, 0 failed, 0 ignored.**
- M1 gates by name, verified present and green: **T-EXACT-ORIENT, T-EXACT-DIST,
  T-ENCLOSURE** (module 1); **T-INGEST-MINI, T-ROUNDTRIP** (landed-partial — checker
  half completes M6, marker + traceability note verified), **T-INGEST-FUZZ**
  (module 2). Mini fixture committed (testkit string + byte-equal disk copy,
  meta-test green).
- `#[ignore]` sweep: **zero** attributes in the workspace (the one grep hit is a doc
  comment describing the retired shim tripwire). `t_m1_integration_pending` runs
  un-ignored as the no-second-kernel guard.

## Adversarial round-trip battery (auditor-constructed, throwaway repo copy in scratchpad)

13 new tests written against `parse_bytes`/`emit_bytes` on files the committed
suite does not construct. **All 13 pass** (one initial red was my own assertion
matching `(vias not_allowed)` in the keepout — test bug, fixed, noted for honesty):

1. Weird whitespace (tab indentation, trailing spaces, blank-line runs, space runs
   inside consumed lists) → identity emission byte-identical.
2. Hostile unknown top-level tokens carrying content that would REFUSE if consumed
   (7-fraction-digit decimal, `-3e9`, `0xFF`, escaped quotes, `)` inside a quoted
   string, 50-deep legal nesting) → parse OK, byte-identical (on-demand decoding
   claim verified).
3. Raw non-UTF8 bytes (0xFF 0xFE 0x00) inside a pass-through gr_text → byte-identical.
4. Extra non-ASCII net names (Cyrillic+CJK `Нет_Ω中身`, combining marks) → correct
   net table AND byte-identical round-trip.
5. COMBINED BOM + CRLF + hostile unknown token, with 2 appended segments +
   provenance: output == input[..k] + block + input[k..] (prefix AND suffix
   byte-compared); block = exactly 2 `(segment …)` + 1 provenance gr_text, CRLF
   line-ends matching the variant; re-ingest reparses the copper nm-identical;
   emit-again idempotent. **The Appendix-G "diff touches only appended content +
   provenance" claim is literally true under combined adversarial encoding.**
6. Strip mode on weird-whitespace file with existing segment+via → both excised
   exactly (leading-ws runs included), all pass-through content survives, re-parse
   shows zero existing copper.
7. Via emission without a ViaCatalog entry → `ModelBoundary` (never invented copper).
8. 100-deep unknown token → SEXPR_DEPTH_MAX InputError, in-bounds offset, no stack
   hazard.

## InputError anatomy verified (§6.2 letter)

- Bad version token: offset lands inside/at the `(version …)` token; excerpt carries
  the offending line, caret line, neighbor line; nearest_supported names the window.
- Sub-nm coordinate in a CONSUMED token: offset at the token; quantize hint present;
  caret column within the offending line.
- Open outline (500 µm gap): dangling coordinates named in the diagnostic.
- Truncations at 4 cut points: always InputError, offset ≤ file length, never a panic.
- Note: the directive's "two-line excerpt" renders as offending line + caret +
  neighbor + header — the rendering deviation is RECORDED (D-046 amendment), both
  content lines present. Not a finding.

## D-041..D-057 spot-check (each read against the implementation)

- **D-041**: `COORD_ABS_MAX_NM = Nm(1<<29)` in tolerances.rs; magnitude table ships
  as exact.rs module doc; per-predicate domain consts + debug_asserts present
  (`DOM_ABS_DEG2_NM` 2^61, `DOM_ABS_DIST2_PS_NM` 2^30, `DOM_RHS_MAX_NM2` 2^64,
  `DOM_ABS_IN_CIRCLE_NM` 966_367_641 = ⌊1.8·2^29⌋); in_circle pure i128; no I256
  anywhere; centering io-side implemented + tested (t_centering, t_coord_guard).
- **D-042**: cmp-first primary API + floor semantics + lemma doc verbatim at the fns;
  u128 carrier amendment recorded AND matches code; O3.1 floor/iff asymmetry
  amendment matches code + salvaged proptest witnesses exist at
  crates/core/tests/proptest-regressions/exact_kernel.txt and replay. **Exception:
  the promised xtask advisory grep — see finding F1.**
- **D-043**: `Overlap` variant + pinned classification implemented exactly;
  outline simplicity consumes it (collinear-spike case in t_outline_chain).
- **D-044/D-045**: sqrt_enclosure verified by exact dyadic integer comparison (read
  line-by-line — no correctly-rounded-sqrt assumption; ≤1-ulp width); atan2 fence
  ±ENC_ATAN2_ULPS=4 with the 2-ulp oracle canary (t_enc_atan2); sweep-range
  INTERSECTION amendment matches code; radius hull; Arc::new 4r+4 invariant + full
  circles rejected; cfg(test) bit-twiddling differential reference present.
- **D-046..D-049**: span-tree/EditPlan/on-demand decode verified by my adversarial
  battery; D-047 helpers under the scoped LINT-ALLOW; FAN_MIN_R_NM + sub-1 µm
  refusal amendments match pads.rs; D-049 codec refusals verified (sub-nm, hex,
  scientific) incl. inside my hostile-token pass-through (correctly NOT refused
  when unconsumed).
- **D-050**: seam surfaces as doc contracts in ceiling-formats; no fake typed stubs
  (D-038 held).
- **D-051/D-052**: testkit dev-only; deps gate rows verified by the CI run.
- **D-053**: provenance gr_text on Cmts.User verified in my appended-diff test;
  via geometry from catalog verified negatively (F7 above).
- **D-054**: io-kicad has no run::log dependency (deps closure green); warnings
  travel as data; CLI logs via warn_degraded (pulled forward at integration —
  recorded).
- **D-055**: pinned rotation composition; KiCad 10.0 install present at
  `C:\Program Files\KiCad\10.0` — the claimed live cross-check (0 nm vs pcbnew
  10.0.3) is plausible and its unknown-token finding was reported, not silently
  fixed. Not independently re-executed (scratchpad-experiment class).
- **D-056**: version window 20221018..=20240108 enforced (t_version_gate + my
  bad-version test); §1.3-vs-§4.5 conflict REPORTED (Dave batch in STATE.md).
- **D-057**: executed at close — io-kicad enforced=85 (measured 89.9 on my re-run);
  t_determinism on mini with the real parser; pinned body untouched (pins gate green).
- **D-060**: line-budget numbers independently reconciled: io-kicad src 3506 − 240
  (core::decimal, D-049-homed) = **3266 exactly as recorded**; §6.1 998 = 527 + 471.

## Findings

**F1 (minor) — D-042's fence lint does not exist.** DECISIONS.md D-042 (and both
blueprints) state the floor ≤/> directions are "fenced by doc contract + an xtask
advisory grep for `dist2_ps(..) <=` / `> ` patterns outside tests (tolerance-lint
family addition, M1)". No such grep exists anywhere in xtask/src or ci/*.toml
(verified by search). Current exposure is nil — the only floor-form call sites are
inside `dist2_ss` itself and a testkit oracle — but the record now claims a guard
the codebase does not have, and M1 (its scheduled milestone) is closed. Fix either
way: implement the ~15-line advisory grep in the tolerance-lint family, or amend
D-042 to record its removal with rationale. Silent record/reality divergence is
exactly the FAQ-Q30 class this audit exists to catch.

**F2 (minor) — GAPS.md G-HIGHS-RAY status column is stale.** It reads "open — M1
spike scheduled"; M1 is closed and the spike never started. STATE.md NEXT carries
it honestly; the ledger column should read "open — carried to pre-M3" so the
authoritative gap record does not contradict the state record.

## What was attacked and held (explicit negative results)

- Round-trip byte fidelity under every encoding combination I could construct,
  including inputs designed to tempt the decoder into consuming hostile tokens.
- The "diff touches only appended content + provenance" claim, made literal.
- InputError offset/excerpt anatomy on 7 malformed constructions.
- The D-041 magnitude claims (t_exact_bounds mechanizes them with checked
  arithmetic; re-run green), the sqrt bracket verification path (read line-by-line),
  and the strict tangency semantics.
- No #[ignore], no OpenProblem raise sites in M1 code, no weakened tests (the
  T-ENCLOSURE letter was CORRECTED with the chordal-deficit term + an anti-vacuity
  instantiation that fails without it — a sharpening, recorded in the blueprint and
  implemented).
- Every builder/integrator vault note names its passing tests (Agent Protocol
  honesty rule satisfied).

## Auditor DRIFT-WATCH

- Tempted to classify F1 as blocking to look tough — held the severity discipline:
  the M1 gate items are green and no exactness/round-trip claim is false; F1 is a
  record-integrity defect with zero current exposure.
- Tempted to skip re-running the full `cargo xtask ci` ("the log says green") —
  re-ran it; gates are only facts when the auditor runs them.
- My first strip-mode red was my own substring bug (`(via` matches
  `(vias not_allowed)`) — reduced, fixed, and disclosed here rather than silently
  rewritten.
