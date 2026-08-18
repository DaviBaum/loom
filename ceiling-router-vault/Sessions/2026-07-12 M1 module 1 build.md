# 2026-07-12 M1 module 1 build (exact kernel)

#M1 #law-numerics #law-traceability #law-stopping

Builder: module-1 worktree agent. Branch **`m1/module1`** in worktree `C:\Users\Davi\loom\m1-wt-kernel` (base: main @ 85e98bd, M1 foundation shift). Four commits: `becef17` (orient/in_circle + O4/strategies), `b29afdb` (dist² cmp-first + seg_intersects + tangent feasibility + O3), `f1495a8` (enclosure layer + Arc invariant + O2 atan2/sweep + polyline_mixed), `5910d83` (api-map/traceability/api_freeze).

Vault notes relied on: [[Design Notes/M1 module 1 exact kernel (SYNTHESIZED)]] (authoritative blueprint, read in full), [[Design Notes/M0 skeleton design (SYNTHESIZED)]], [[Reference/Agent Protocol]], [[Home]]; directive read in full (all 462 lines).

## What shipped

- **`ceiling-core::exact` real** (was M0 doc-stub): `Sign` (repr i8), `orient`, `in_circle` — pure i128 under D-041; per-predicate proven domains as public consts (`DOM_ABS_DEG2_NM` 2^61, `DOM_ABS_DIST2_PS_NM` 2^30, `DOM_RHS_MAX_NM2` 2^64, `DOM_ABS_IN_CIRCLE_NM` ⌊1.8·2^29⌋) with debug_asserts + the §2.1 magnitude table as module doc, mechanized by `t_exact_bounds`. Honest `Zero` on collinear/cocircular; no epsilon anywhere in the module.
- **D-042 dist² family**: PRIMARY `dist2_ps_cmp`/`dist2_ss_cmp` (exact threshold compare) + frozen `dist2_ps`/`dist2_ss` floors with the ≥/< lemma documented at the fn; min-of-floors = floor-of-min documented; ss cmp folds pure Ordering algebra (no rational–rational compare anywhere).
- **D-043 `seg_intersects`**: Disjoint/Touch/Cross/**Overlap**; collinear dominant-axis 1-D analysis; zero-length segments are points (§6 degeneracy table); the adjacent-collinear backtrack spike pins Overlap.
- **Tangency**: strict `tangent_feasible` (kissing = false); crate-internal `TangentClass::Kissing` for the §6.10.1 capsule-merge; `tangent_geometry` returns exact integer `t2`, verified `len` enclosure, advisory float points built ON the exact t² (kills near-kissing 1−cos² cancellation), `err_nm = 0.01` PROVISIONAL with the ×4 headroom test.
- **`exact::enclosure`** (the one scoped float corner, D-013/D-044/D-045): `sqrt_enclosure` with exact-integer-verified dyadic brackets (width ≤ 1 ulp, points on perfect squares, zero libm/sqrt trust); `atan2_enclosure` = libm ± ENC_ATAN2_ULPS on exactly-converted int deltas; `pi_enc`; `Enc::from_nm2` with exact-representability detection by dyadic compare (no float→int casts); arc sweeps decided by EXACT integer angle-rank/cross comparison, intersected with the proven [0, 2π⁺] range; radius hull {r, |p0−c|, |p1−c|}; `length_enclosure` outward fold. cfg(test) bit-twiddling next_up/next_down reference impls + differential test (the M0-pin hedge / std-regression tripwire).
- **`geom`**: `Enc` gains `Mul` (outward; exact-zero shortcut; NaN candidates → full line; overflow → honest ±∞), `hull`, `intersect`, `is_finite`, pub(crate) `raw`; **`Arc::new`** enforcing the D-045 exact invariant ||p−c|² − r²| ≤ 4r+4 (typed `ArcError`, SnapError pattern; fields stay pub — the checker re-measures, never trusts).
- **`ceiling-testkit` extensions**: O3 cross-predicate consistency harness + independent `IntersectKind` reference classifier (`consistency`); O4 exact-isometry oracle (8 dihedral maps + translations, `isometry`); O2 gains atan2 quadrant assembly, an independent exact-wrap `sweep_ccw` oracle, and 192-bit tangent-point references; strategies gain `collinear_perturbed` (analytic expected sign), `cocircular_quad` (Pythagorean lattice), `seg_pair_taxonomy` (12-class enum-driven), `arb_arc`, `polyline_mixed`.
- **Records**: api-map E.1 core/exact row → **M1-real** with the full deviation ledger; traceability gains seven landed M1 kernel rows (trace gate green); `t_api_freeze_exact` compile-existence-proves the frozen surface.

## What passed (definition of done, verified by running)

- `cargo test -p ceiling-core -p ceiling-testkit`: **42 tests green, 0 ignored** — unit: t_nextafter_differential (specials + 10^6 bit patterns), t_dyadic_cmp_pins, geom/error/ids/model suites; integration: **T-EXACT-ORIENT** (`t_exact_orient` + 10k-case oracle/isometry property + collinear family), `t_exact_incircle` (+10k-case property), **T-EXACT-DIST** (`t_exact_dist` + 10k-case floor/threshold property + 10k-pair O3), `t_seg_intersects` (12-class battery + 2k-case taxonomy property), `t_tangent` (feasibility + geometry halves), `t_exact_bounds`, **T-ENCLOSURE** (`t_enclosure` + 384-case mixed-polyline O2 containment), `t_sqrt_enclosure`, `t_enc_atan2` (10^5 pairs, 2-ulp canary), `t_enc_ops` (+512-case rational-chain property), `t_arc_invariant`, `t_radius_hull_covers_snap`, `t_api_freeze_core`, `t_api_freeze_exact`; testkit self-tests (t_oracle_*, t_o2_sanity, t_o3_harness, t_o4_signed_perms, strategy-domain tests).
- `cargo xtask ci --fast` (fmt --check, ALL text gates incl. tolerance-literal/snap-policy/LINT-ALLOW/fn-length/pins/trace, deps whitelist closure, `cargo clippy --workspace --all-targets -- -D warnings`, `cargo test --workspace`): **GREEN** in the worktree.
- Full ten-stage `cargo xtask ci` (adds determinism, schema sanity, coverage accounting with core enforced ≥ 85, cargo-deny licenses, gpu seam): **ALL TEN STAGES GREEN** in the worktree at close (127.5 s).
- Committed `proptest-regressions` mechanism VERIFIED live (Direct-path persistence — see finding 2); no regression files exist because no property failure survived to commit time.

## What failed / was corrected en route (all fixed before their commits)

1. **My own domain assert caught my test**: the in_circle domain probe (0, −m−1) at the ⌊1.8·2^29⌋ corner stepped 1 nm outside the proven domain — replaced with an in-domain outside-circle probe (m, −m). The debug_assert discipline works.
2. **Proptest failure persistence was silently dead in integration tests** ("failed to find lib.rs/main.rs"): the §8.4 shrinking-as-regression rule would have lost every shrunk failure. Wired `FileFailurePersistence::Direct("tests/proptest-regressions/…")` per test file.
3. **O3 found a real semantic subtlety on first contact** (the harness working as designed): disjoint segments at sub-nm separation have exact dist² ∈ (0,1) which FLOORS to 0 — the blueprint's one-liner `dist2_ss == 0 ⟺ seg_intersects != Disjoint` is exactly true on the exact side only. Kept as an iff through `dist2_ss_cmp(rhs=0)`; one-directional on the floor. This is D-042's own lemma biting — documented in `check_seg_pair`.
4. **cmp sign bug caught before commit**: `cmp_angle` had a `.reverse()` inverting the sweep wrap decision — removed after re-derivation (0.cmp(&cross) is already the right orientation); covered by T-ENCLOSURE's O2 containment tests.

## Blueprint deviations / refinements (for the integrator + adversarial pass)

- **D-042 compare carrier is u128, not i128** (blueprint §4 says "in i128"): `t_exact_bounds` PROVES rhs·len² = 2^64·2^63 = 2^127 > i128::MAX at the documented contract corner — the blueprint's own magnitude table is gate-level (2^125 ok) and its "in i128" is an arithmetic slip at the contract corner. u128 is strictly safer, same exactness (both operands nonneg). Q20-style verification: independent checked arithmetic in the test.
- **Sweep-range guard is an intersection, not a slack assert** (blueprint §5.3 "assert sweep ⊆ [0, 2π + slack]"): intersecting with the PROVEN range [0, 2π⁺] is sound (true ccw sweep lies there by definition), tighter, and needs no magic slack constant that the tolerance-literal lint would rightly question. Debug-assert on empty intersection.
- **T-ENCLOSURE letter correction instantiated twice** (blueprint sanctioned the sag term): the verbatim 10^6-sample run (sag 1.6e−7 nm sits beneath the DERIVED sampling-noise bound ≈ 2·N·√2·ulp(r) — noted: at these letter parameters the sag is unobservable) plus an anti-vacuity run (r = 5·10^8, N = 1000, sag ≈ 80.75 nm ≫ noise) where the deficit is MEASURED to match rφ³/(24N²) within 5% — the run that goes red if the correction is dropped.
- **Equal-angle degenerate arcs** (distinct snapped endpoints on one ray, legal under the 4r+4 invariant): sweep is unknowable from stored data → honest full [0, 2π⁺] enclosure, pinned by test. Strategies exclude the case (oracles need a defined sweep).
- **`Nm2` gained no serde** (untouched); `Arc` fields stay pub (checker deserializes raw arcs; Law 2 says it re-measures anyway) with `Arc::new` as the router-side sanctioned constructor.
- **Line budget (Part VI rule, D-entry is foundation/integrator-owned)**: §6.1 product code = exact.rs 527 + exact/enclosure.rs 471 = **998 physical lines** vs the Python-calibrated ~700 (+43%, inside the +50% threshold; Rust doc discipline + the D-041 domain documentation account for most of it). geom.rs grew 244 → 371 (Enc ops + Arc::new — §4.1 territory, not §6.1's budget). Test code: 1081 lines in crates/core/tests + 464 in testkit modules.

## Handoff notes for the io builder / integrator

- **Cargo.lock**: one mechanical edit (core's new dev-dep edges; zero new packages). If the io builder's branch also touches it, regenerate — nothing version-bearing.
- **Shared testkit files**: I extended `strategies.rs` and `lib.rs` (module list + doc). The io builder's `arb_pad_spec`/`arb_token_deletion`/`arb_byte_mutation`/`arb_valid_board` append cleanly.
- `core::decimal` (D-049) is **not** built here — STATE.md assigns it to the module-2 builder with io-kicad; nothing in the kernel depends on it.
- The G-HIGHS-RAY spike (STATE.md NEXT item 3) was not part of this task and remains open.
- ci/deps.toml, ci/coverage.toml, ci/pins.toml, DECISIONS.md, GAPS.md, STATE.md: **untouched** per constraints. The foundation's pre-authorized dev rows covered everything I needed. The D-042 u128 refinement and the line-count measurement may deserve one-line DECISIONS annotations at integration — integrator's call.

## DRIFT-WATCH (temptations written down = cured)

- Tempted to give `rat()`/domain helpers silent fallbacks (`unwrap_or_default`) at "impossible" arms — replaced with loud `unreachable!` (exit-4 channel); one silent-wrong arm nearly shipped in the sweep-delta narrowing.
- Tempted to let the O3.1 identity stand as the blueprint's one-liner and weaken the failing property to "floor == 0 OR disjoint" — instead moved the iff to the exact cmp API where it is a theorem, and kept the floor direction that is true. No test was weakened; one was sharpened.
- Tempted to skip the anti-vacuity sag run ("the letter test passes with a big slack") — a slack larger than the effect under test is a vacuous test; added the run where the deficit is measured.
- Tempted to widen the atan2 structured families to hit a rounder 10^5 "structured" count — kept 540 structured + seeded-random fill to exactly 10^5 (the letter) rather than inflating case-count claims.
