# 2026-07-12 M1 foundation (shared substrate shift)

#M1 #law-numerics #law-checker #law-traceability #law-stopping

Tier-A foundation agent. Sources read in full: the 462-line directive, [[Home]],
[[Reference/Agent Protocol]], [[Design Notes/M0 skeleton design (SYNTHESIZED)]],
[[Design Notes/M1 module 1 exact kernel (SYNTHESIZED)]],
[[Design Notes/M1 module 2 kicad io (SYNTHESIZED)]]. Scope: ONLY the substrate both M1
builders need, on main; module 1/2 internals untouched (builders own them).

## What shipped (4 commits on main, e9e407f..85e98bd)

1. `M1: core: D-041 …` — COORD_ABS_MAX_NM 2^40 → **2^29 + exact centering semantics**
   (supersedes D-015; supersession note written into D-015's entry); I256 retired
   UNBUILT with the >1 m fallback pre-recorded; core::exact stub header redirected to
   pure-i128 + per-predicate proven domains; **run::snap's mirrored f64 bound and error
   text updated too** (a home the blueprint did not name — found by grep, would have
   silently enforced 2^40); api_freeze pin moved; m0-skeleton divergence log entry.
2. `M1: records: D-042..D-050 + D-053..D-056 …` — slate recorded verbatim-faithful,
   dated 2026-07-12, rationale + alternatives each; blueprints copied to repo
   `docs/design/m1-exact-kernel.md` + `m1-kicad-io.md` (§15.2); tolerances gained
   ENC_ATAN2_ULPS = 4 (PROVISIONAL), INGEST_ROUND_GUARD_NM = 2, SEXPR_DEPTH_MAX = 64,
   and TOL_SAG_NM's second Consumed-by line — all with Consumed-by + Safe-direction
   (doc gate enforces); api_freeze pins the values.
3. `M1: testkit+ci: … (D-051, D-052, D-057)` — **ceiling-testkit** crate 23, dev-only:
   O1 BigInt/BigRational oracles (orient / in_circle / dist2 pp,ps,ss / boolean
   intersection) with pinned Shewchuk + Pythagorean-quad + rational-dist² vectors; O2
   astro-float 0.9.5 192-bit seam (pi/atan/sqrt, exact f64-lift `encloses`,
   NaN-fails-safe); boundary-heavy `nm_bounded`/`pt_bounded`/`seg_bounded` strategies
   inside the D-041 gate. deps.toml: testkit row + dev_internal/dev_external for core
   and io-kicad, same-commit (D-006). Coverage: testkit exempt; fixtures pending
   M1 → M2 (D-057 recorded deviation).
4. `M1: records: STATE.md …` — shift log, builder-facing NEXT, DRIFT-WATCH additions.

## What passed

Full `cargo xtask ci` (ten stages) re-run at close — result recorded in the structured
return and STATE.md. New tests: t_oracle_orient_shewchuk, t_oracle_incircle_pythagorean,
t_oracle_dist2_pins, t_o2_sanity, t_pt_bounded_in_gate; updated: t_api_freeze_core,
t_snap_round_half_even.

## What the builders must know

- **D-015 confirmation is DONE via D-041** — do not re-derive or rebuild I256.
- The M0 deps gate ALREADY had dev_internal/dev_external support; D-051's "xtask
  amendment" is recorded as satisfied — builders just extend rows (new rows need their
  own D-entry per D-006).
- astro-float exposes NO BigFloat→f64; compare by exact f64 lift (`bigfloat::encloses`).
  `Consts::new()` is fallible — O2 struct wraps it. atan2 quadrant assembly = kernel
  builder work on top of `O2::atan` + `O2::pi`.
- testkit is under the FULL lint set (headers, fn-length ≤ 60, tolerance literals in
  non-test code); cfg(test) mods are exempt from the literal lint.
- io-kicad coverage flips enforced=85 at M1 CLOSE (integrator), not before.
- Dave batch still pending (§0.4): D-053 provenance contract FYI, D-056 KiCad-9 stance,
  §1.3-vs-§4.5 version-window conflict report.

## DRIFT-WATCH (this shift)

- Tempted to pre-implement kernel logic in testkit oracles — held to O1/O2 seams;
  IntersectKind classification and atan2 assembly stay with their owners.
- Tempted to widen dev rows speculatively (tempfile for io-kicad) — added only what the
  blueprints name.
