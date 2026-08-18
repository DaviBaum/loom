# M1 round 1 — math (adversarial exactness audit, module 1)

#M1 #law-numerics #law-checker #law-stopping

Date: 2026-07-12. Auditor: Tier-A adversarial exactness lens on M1 module 1 (exact
kernel, `ceiling-core::exact`/`::geom`), repo main @ `0f37b34` (M1 closed). Spec read in
full (462 lines, 3 pages). Notes relied on: [[Home]], [[Reference/Agent Protocol]],
[[Design Notes/M0 skeleton design (SYNTHESIZED)]], [[Design Notes/M1 module 1 exact
kernel (SYNTHESIZED)]], repo STATE.md / DECISIONS.md (D-041..D-045, D-051/D-052),
docs/traceability.md. All experiments in a throwaway copy under the session scratchpad
(`cr-audit/`); the real repo was never mutated.

## Verdict

**No blocking findings. Every exactness claim attacked survived; the M1 module-1 gate is
honestly green.** Three minor findings below (one records-integrity, two forward-looking
release-mode/deserialization honesty holes with M4/M6 contact points).

## What was attacked and how (independent of the shipped oracles)

My own oracle formulas were written inline over num-bigint/num-rational (NOT calls into
`testkit::oracle`; in_circle checked via the 4×4-determinant expansion, a different
expansion than both the kernel's and the shipped O1's 3×3 lift), plus an out-of-process
Python/mpmath (80 significant digits) containment check independent of Rust, libm,
astro-float, and the kernel's own dyadic comparators. ~85k adversarial cases total, all
run in BOTH debug (asserts on) and release (asserts off, overflow-checks on):

1. **Magnitude table (D-041) re-derived in exact Python ints.** Confirmed line by line:
   deg-2 rows 2Δ² = 2^125 at the 2^61 domain; cross² = 2^126 (fits i128 with 1 bit,
   u128 with 2); rhs·len² = 2^64·2^63 = 2^127 > i128::MAX — **the D-042 amendment's
   u128 carrier is load-bearing, verified**; in_circle 12Δ⁴ at the 2^29 gate = 2^123.585
   — **the claimed 3.4-bit headroom is exactly 3.415 bits**; at the documented domain
   corner ⌊1.8·2^29⌋ = 966,367,641 the true worst term is 2^126.98 and fits (true
   maximal C is 970,235,263, so the shipped corner is conservative by ~3.9 mm-in-nm);
   both degree-4 rows overflow at the old 2^40 exactly as recorded. The as-coded
   intermediate chain (4Δ³ → 4Δ⁴ → 8Δ⁴ → 12Δ⁴) never exceeds the final bound.
2. **orient/in_circle at corners.** Shewchuk fixture verbatim ((0,0),(1e9,1e9),
   (2e9,2e9±1) → Pos/Neg/Zero) re-confirmed; 20k near-collinear triples at the 2^61
   corners (midpoint/reflection ±1 nm fuzz families) — exact Sign agreement; 20k
   in_circle quads including the absolute worst-magnitude configuration (abc at three
   ±966,367,641 corners, d at the fourth — exercises the full 12Δ⁴ budget without
   panic), nearly-collinear abc (giant circumcircles, cancellation-heavy), and the
   largest Pythagorean cocircular lattice inside the domain with ±1 nm probes.
3. **dist2_ps/ss and the cmp forms at the 2^30/2^64 contract corners.** 20k point-seg +
   10k seg-seg cases with threshold sweeps {floor−1, floor, floor+1} vs exact
   BigRational, plus rhs at 2^64 and 2^64−1 on maximal-len² segments (the u128 = 2^127
   product corner, no panic, exact Ordering); exact rational ties constructed at three
   scales (cross²/len² an exact integer — Equal returned exactly); sub-integer near-tie
   (q = 1/10: floor 0 but cmp(0) = Greater — the D-042 floor/strict-> asymmetry behaves
   exactly per the lemma); parallel-at-exact-integer-distance tie at gate scale through
   dist2_ss_cmp (Equal/Greater/Less at d², d²∓1). Min-of-floors = floor-of-min confirmed
   against the oracle on every case.
4. **seg_intersects/OVERLAP degeneracies.** 10k collinear-lattice pairs (shared-anchor
   lines, direction vectors ≤ 3, spikes, containment, zero-length) with
   intersects≠Disjoint ⟺ exact-dist-zero cross-checked; Overlap always implied exact
   collinearity; the D-043 backtrack spike, endpoint-on-interior at 2^61, 1-nm parallel
   miss at 2^61, 1-nm-rise-over-full-run near-collinear touch, degenerate=point
   semantics at corners — all agree with my oracle.
5. **tangent family at extremes.** Exact kissing at the largest in-domain 3-4-5 lattice
   (k = 2^59, d = 5k): infeasible at equality, ±1 nm flips both directions, both
   internal and external; radii at the documented 2^62 ceiling with 1 nm center offset
   ((r1+r2)² = 2^126, no panic, correct strict verdicts); t² integer identity vs my
   BigInt on every feasible case; len enclosure bracket re-verified via exact rationals.
6. **Enclosures — outward on both ends, independently.** 3021 emitted cases verified in
   mpmath at 80 dps: 3008 atan2 fences (axes, ±1-off-axes, extreme ratios, ±2^53
   deltas, near-π branch points) all contain the true angle; 11 adversarial arcs — tiny
   1-nm sweep at gate radius, its cw complement (the long way), branch-cut crossing
   (θ just below π → just above −π, both directions), off-circle endpoints at the exact
   invariant boundary dev = 4r+4, center-degenerate r=2 arc with p0 = center (honest
   full-range [≈0, 2π·r_max] confirmed), half circles both orientations, big-lattice
   sweep crossing the negative-x axis — the enclosure contains the true length under
   ALL THREE radius readings {r, |p0−c|, |p1−c|}; a mixed 4-piece polyline; the
   (0.1+0.2)·0.3−0.1 Enc op chain. sqrt_enclosure: 2000+ values including 2^126,
   (1<<122)+1, perfect squares ±1 at six magnitudes — lo² ≤ n ≤ hi² re-verified with
   exact rationals (independent of `cmp_sq`), width ≤ 1 ulp everywhere, exact point on
   perfect squares. The exact integer angle-rank/cross wrap decision in
   `sweep_ccw_enclosure` was checked against true angle order in every arc case.
7. **Chordal-deficit correction (T-ENCLOSURE letter).** Present and correct: the sag
   term rφ³/(24N²) matches the Taylor expansion of rφ − 2rN·sin(φ/2N) (I re-derived
   it); the shipped anti-vacuity run (r = 5·10^8, N = 1000, deficit ≈ 80.75 nm ≫ noise)
   MEASURES the deficit and pins it within 5% — the letter test cannot go vacuously
   green if the sag term is dropped. Bracket directions are right (lo − sag − noise ≤
   sample ≤ hi + noise).
8. **Release-mode discipline.** `overflow-checks = true` confirmed in the release
   profile (workspace Cargo.toml), so for the INTEGER kernel any non-panicking run is
   exact — the "loud, never a silent wrap" claim is real for every i128/u128 path. Full
   core suite + my adversarial suite green in `--release` (debug_asserts compiled out).

## Gates run (all in the throwaway copy of main @ 0f37b34)

| Gate | Result |
|---|---|
| `cargo xtask ci` (all ten stages, gate of record) | GREEN, exit 0, 251.9 s (T-DETERMINISM 9 artifacts walked; coverage core 97.3% / io-kicad 89.7% / run 90.4% / cli 96.1%) |
| `cargo xtask ci --fast` re-run on guaranteed-pristine tree | GREEN (see note on probe hygiene below) |
| `cargo test -p ceiling-core --locked` (debug) | GREEN — T-EXACT-ORIENT, T-EXACT-DIST, T-ENCLOSURE, t_exact_incircle, t_exact_bounds, t_seg_intersects, t_tangent, t_sqrt_enclosure, t_enc_atan2 (2-ulp canary), t_enc_ops, t_nextafter_differential, t_dyadic_cmp_pins, t_arc_invariant, t_radius_hull_covers_snap + property/O3/O4 suites |
| `cargo test -p ceiling-core --release --locked` | GREEN (asserts off, overflow-checks on) |
| Auditor adversarial suite (8 tests, ~85k cases, own inline oracles) | GREEN in debug AND release |
| mpmath 80-dps out-of-process enclosure containment (3021 cases) | ALL CONTAINED |
| D-041 magnitude table, exact Python re-derivation | CONFIRMED, every row |

## Findings

### F1 (minor, records-integrity): D-042's advisory lint fence is recorded but not built
DECISIONS.md D-042 (and the M1 blueprint §4) state the floor-form ≤/> misuse directions
are "fenced by doc contract + an xtask advisory grep for `dist2_ps(..) <=` / `>`
patterns outside tests (tolerance-lint family addition, M1)". No such lint exists in
`xtask/src/` (grep for dist2/fence/D-042 over the lint pipeline: nothing). Today the
only non-test consumer of the dist² family is `dist2_ps_cmp` (io-kicad pads.rs), so no
live misuse exists and the gate stands — but the record over-claims a mechanization,
which is exactly the drift class the laws watch. Fix: land the ~15-line advisory grep
or amend D-042 to doc-contract-only until the first floor-form consumer (M4 rows).

### F2 (minor, forward flag for M6): enclosure-layer release-mode exactness domains are debug-only and NOT backed by overflow-checks
The integer predicates' domain discipline degrades loudly in release (overflow panics).
The float enclosure layer's analogous domains do not: `radius_enclosure`'s r ≤ 2^53 and
`atan2_enclosure`'s |Δ| ≤ 2^53 exact-f64-conversion bounds are `debug_assert!` only, and
`sweep_ccw_enclosure::narrow` is loud only beyond i64. A RAW checker-side arc
(deserialized `Arc` fields are deliberately pub per Law 2) with center/endpoint deltas
or radius in (2^53, 2^63) would silently produce a possibly NON-containing enclosure in
release — no overflow occurs to catch it. Unreachable through `Arc::new` + the ingest
gate (the D-041 §2.3 closure argument covers all router-side geometry, and 2^53 nm ≈
9000 km), so nothing at M1 is wrong; but when M6 wires the checker's skew integration /
any raw-artifact length path, promote these two debug_asserts to release asserts (cold
path, ~zero cost) or degrade to the honest full-range enclosure. The kernel blueprint's
own weakest-point (2) names this class; this is its concrete enclosure-side instance.

### F3 (minor, forward flag for M4): `Enc`'s serde Deserialize bypasses every invariant
`Enc` derives `Deserialize` with private fields; serde derive constructs it directly.
Demonstrated in the throwaway: `{"lo": 5.0, "hi": 2.0}` deserializes to an inverted
enclosure with `width() = -3` and `separated(&self) = true` — an object the constructors
(`new`/`point`/`raw`) can never produce, silently injectable through any future artifact
read (master_state.json `cost_enc` at M4 is the contact point; §6.12.5 exact selection
reads `separated`). jsonschema validation on read checks shape, not lo ≤ hi. Fix before
M4: `#[serde(try_from = ...)]` or a validating visitor (reject lo > hi / NaN), mirroring
the read-validates-always discipline of D-010.

## Explicitly cleared (attack surfaces that held)

- in_circle 3.4-bit headroom: exact (3.415 bits); corner constant conservative and safe.
- dist2 cmp-first u128 carrier: required at the contract corner (i128 impossible), exact.
- D-042 floor lemma and near-tie behavior: mathematically correct, honestly documented
  (O3.1 floor/iff asymmetry pinned in t_exact_dist with committed shrunk witnesses).
- seg_intersects classification incl. Overlap and all §6 degeneracy rows.
- tangent strict-vs-Kissing split (capsule-merge signal reserved crate-internal).
- sqrt bracket: proven by exact integer comparison, no correctly-rounded-sqrt assumption.
- atan2 fence: PROVISIONAL per D-045, correctly labeled, 2-ulp canary live, and my
  independent mpmath check found zero fence violations in 3008 adversarial cases.
- Outward rounding on both ends of every Enc op (add/sub/mul incl. NaN→full-line and
  overflow→±∞ honesty; zero-point mul shortcut sound for real members).
- Chordal-deficit correction present, correct, and anti-vacuity-pinned.
- Shewchuk micro-fixture verbatim; the 2^31 family runs beyond the ingest gate inside
  the proven domain exactly as D-041 §2.3 licenses.
- Arc constructor invariant |‖p−c‖²−r²| ≤ 4r+4: boundary accepted, 4r+5 rejected, full
  circles rejected; radius hull honestly covers legal off-circle endpoints (verified
  under all three radius readings).
- overflow-checks=true in release: the integer kernel cannot wrap silently.

## Probe hygiene note (audit honesty)

My serde probe (F3) briefly placed an example file in the throwaway tree while the full
`cargo xtask ci` run was in flight. All ten stages reported ok and the run exited 0
(clippy passed, which it could not have with the probe present — so clippy never saw
it), but to make the claim airtight `cargo xtask ci --fast` (fmt + text gates + deps +
clippy + full test) was re-run on the guaranteed-pristine tree and is GREEN.

## DRIFT-WATCH (auditor)

- Tempted to skip the 4-minute full `cargo xtask ci` reproduction and trust STATE.md's
  green claim — ran it; and re-ran the fast stages after my own probe contaminated the
  first run's window. Auditors are not exempt from the reproduce-first rule.
- Tempted to verify enclosures with the shipped astro-float O2 seam ("it's right
  there") — that would have shared any oracle bug with the shipped tests; used mpmath
  out-of-process instead.
- My first drafts of the adversarial cases contained four bugs (domain-breaching fuzz,
  an off-circle arc, an illegal arc2 endpoint, a kissing case labeled feasible) — all
  four were caught by the kernel's own asserts/errors before any oracle disagreed, which
  is itself evidence the guard rails work.
