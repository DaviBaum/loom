# M1 module 1 exact kernel (SYNTHESIZED)

#M1 #law-numerics #law-checker #law-traceability #law-stopping

Date: 2026-07-11. Judge/synthesis of the three independent M1 proposals. Sources read in full: the 462-line directive, `launch-prompt.txt`, [[Home]], [[Reference/Agent Protocol]], [[Design Notes/M0 skeleton design (SYNTHESIZED)]], [[Design Notes/M1 proposal — exact-kernel-first]], [[Design Notes/M1 proposal — kicad-io-first]], [[Design Notes/M1 proposal — test-program-first]].

**This note + [[Design Notes/M1 module 2 kicad io (SYNTHESIZED)]] are the builder's blueprints** (§15.2 fresh-instance test: build from these plus the directive alone; copy to repo `docs/design/m1-exact-kernel.md` at build start). Everything binding is here, not in the proposals. All open questions from the panel are RESOLVED below — nothing is deferred to the builder.

## 0. Verdict

Scoring (weights: law enforcement 4 > directive fidelity under overrides 3 > production 2 > simplicity 1): **exact-kernel-first wins (85)** over kicad-io-first (81) and test-program-first (79.5).

- exact-kernel-first's decisive contribution: the verified magnitude table showing M0's D-015 guard (2^40) **never delivered i128 exactness for any degree-4 predicate** — dist2_ps/ss comparisons overflow at 2^166, not just in_circle. The 2^29 cap + centering fixes all four rows at once and deletes the I256 code path. Its misses: a `warn_degraded` call from io-kicad (Law-2 closure violation, fixed by test-program-first's warnings-as-data) and a Pt-constructor assert that would break the directive's own Shewchuk fixture (fixed here by per-predicate domains, §2.3).
- kicad-io-first wins module 2 (span-tree + EditPlan, Appendix-G contract, gr_text provenance) — see the module-2 note.
- test-program-first's structural catches graft onto both: warnings-as-data, the chordal-deficit correction that makes T-ENCLOSURE's sampled-length letter test actually correct, the exact Arc constructor invariant, committed proptest-regressions, self-verifying pad construction.

D-numbering: M0 ended at D-040. This panel's final slate is **D-041..D-057** (kernel-owned entries in §9 here; io-owned in the module-2 note §13). Mirror the full slate to repo `DECISIONS.md` at M1 build start.

## 1. Scope, gates, M0 dependencies

Module 1 (§6.1, §7.1, §4.1, Appendix E.1) in `ceiling-core::exact` / `::geom`. Gates: **T-EXACT-ORIENT, T-EXACT-DIST, T-ENCLOSURE** green. DESIGN ONLY until the M0 gate is green.

Explicit M0-outcome dependencies (remap mechanically + record in the M1 session note if the landed M0 diverges):

1. **D-015 is amended by D-041** (below): `COORD_ABS_MAX_NM` 2^40 → 2^29 + centering; the reserved two-limb i256 is **deleted, not built**. D-015's own text scheduled this confirmation at M1; this is it, with revision.
2. Toolchain pin ≥ 1.86 (D-033) for `f64::next_up/next_down`. If the landed pin is lower, the bit-twiddling reference impls of §5.1 are promoted primary (one cfg change).
3. `Nm(i64)`, `Nm2(i128)`, `Enc{lo,hi}`, `Fail`/`Outcome` shapes, deps/coverage/pins gates per the M0 note.
4. xtask deps gate learns the **dev-dep vs runtime-dep distinction** (`ci/deps.toml` gains a dev section) — required by D-051/D-052; small tooling amendment, same-commit D-entry per D-006.
5. `core::tolerances` gains/edits entries per §8 (each with Consumed-by + Safe-direction lines; the M0 doc gate enforces).

## 2. D-041 — the load-bearing decision: COORD_ABS_MAX_NM = 2^29 + centering; everything is pure i128

### 2.1 Verified magnitude table (ships as a doc comment in `exact.rs`; mechanized by `t_exact_bounds`)

|coord| ≤ C, difference Δ ≤ 2C, i128 max = 2^127−1:

| Predicate | Degree | Bound | C=2^40 (old D-015) | C=2^29 |
|---|---|---|---|---|
| `orient`, `dist2_pp` | 2 | 2Δ² | 2^83 ok | 2^61 ok |
| `dist2_ps/ss` cmp: cross² vs rhs·len² | 4 | 4Δ⁴ / rhs·2Δ² | **2^166 overflow** | 2^122 / 2^125 ok |
| `tangent_feasible`: d² vs (r1∓r2)² | 2 | 2Δ², (2^31+2^31)²=2^64 | ok | ok |
| `in_circle` (3 lift×minor terms) | 4 | 12Δ⁴ | **2^167.6 overflow** | 2^123.6 ok (3.4 bits headroom) |

Conclusion: at 2^40 the "exact in 128-bit intermediates" claim of §3.1 was false for every degree-4 predicate. At **C = 2^29 (±536.9 mm)** every predicate including `in_circle` is straight-line i128 — no I256, no allocation, no runtime bigint anywhere. §3.1's claim becomes a theorem instead of a hope.

### 2.2 Ingest gate + centering (io-side mechanics in the module-2 note §3)

`COORD_ABS_MAX_NM = Nm(1 << 29)`. Ingest computes the raw bbox of all **consumed** coordinates; if any exceeds the cap but the per-axis span ≤ 2^30 (1.0737 m), translate everything by the negated bbox center (exact integer translation, round-half-even on the center only), record the offset in provenance, add it back at emission. Span > 2^30 per axis → InputError naming the limit and the offending coordinate. Nothing real is lost: KiCad internal is i32 nm; after centering we accept any rigid board up to 1.0737 m per axis (§1.3 scope is rigid PCBs; the largest realistic board ~600 mm fits with ≥40% margin). Fallback pre-recorded if Dave ever needs >1 m boards: the kicad-io-first/test-program-first I256 design (4×u64 limbs, `Rat2/QNm2` rational returns) is fully specified in those proposals — reopen via D-entry.

### 2.3 Per-predicate proven domains (resolves the Shewchuk-fixture conflict)

The cap is an **ingest gate**, not a kernel domain restriction. Each predicate documents and `debug_assert!`s its own proven domain; `t_exact_bounds` verifies each with checked arithmetic at the corners:

- `orient`, `dist2_pp`, `seg_intersects`, `tangent_feasible`: |coord| ≤ 2^61 (2Δ² ≤ 2^125, 2-bit headroom). The directive's verbatim micro-fixture `(0,0),(1e9,1e9),(2e9,2e9±1)` at ~2^31 runs unmodified.
- `dist2_ps/ss` (+cmp): |coord| ≤ 2^30; threshold contract rhs ≤ 2^64 (board-diagonal² ≈ 2^61.5 leaves ≥2.5 bits; debug-asserted).
- `in_circle`: |coord| ≤ 2^29 · 1.8 (exact bound 12Δ⁴ ≤ 2^127 ⟺ C ≤ 2^29.85). Model data gated at 2^29 leaves 0.85 bits ≈ 80% coordinate growth for derived geometry (pad outward rounding ≤ 4 nm, §7.4 jitter ≤ 1 µm — consumes <10^−5 of the slack).

Derived-geometry closure (asserted in debug): snapped solver outputs, via centers, arc endpoints, pad polygons all lie in board bbox ∪ obstacle offsets ⊂ the gated range + µm-scale growth. A derived Pt outside a predicate's domain is InternalError, never a silent wrap. `Pt` itself carries **no** constructor assert (it would break the fixture above and Part-XIV traces); enforcement lives at ingest, snap, and the degree-4 predicate entries.

## 3. Public interface (freezes at M1 close; api-map.md rows per D-038)

```rust
// core::exact — clippy::float_arithmetic = deny; sole scoped allow in exact::enclosure (M0 D-013)
pub enum Sign { Neg = -1, Zero = 0, Pos = 1 }          // impl From<Sign> for i8; Appendix-E -1/0/+1 preserved
pub fn orient(a: Pt, b: Pt, c: Pt) -> Sign;             // sign((b-a)x(c-a)); CCW = Pos
pub fn in_circle(a: Pt, b: Pt, c: Pt, d: Pt) -> Sign;   // abc CCW => Pos = d strictly inside; flips with abc orientation
pub fn dist2_pp(a: Pt, b: Pt) -> Nm2;                   // exact
pub fn dist2_ps(p: Pt, s: &Seg) -> Nm2;                 // floor of exact rational (D-042 semantics)
pub fn dist2_ss(s1: &Seg, s2: &Seg) -> Nm2;             // floor; = min of floors (floor commutes with min)
pub fn dist2_ps_cmp(p: Pt, s: &Seg, rhs: Nm2) -> Ordering;   // PRIMARY exact API: cross^2 vs rhs*len^2, i128
pub fn dist2_ss_cmp(s1: &Seg, s2: &Seg, rhs: Nm2) -> Ordering;
pub enum IntersectKind { Disjoint, Touch, Cross, Overlap }   // D-043: +Overlap (additive E deviation)
pub fn seg_intersects(s1: &Seg, s2: &Seg) -> IntersectKind;
pub fn tangent_feasible(c1: Pt, r1: Nm, c2: Pt, r2: Nm, internal: bool) -> bool;  // strict d^2 > (r1 ∓ r2)^2
pub(crate) fn tangent_class(..) -> TangentClass;        // Feasible | Kissing | Overlapping (kissing = §6.10.1 capsule signal)
pub fn tangent_geometry(c1: Pt, r1: Nm, c2: Pt, r2: Nm, internal: bool) -> Option<TangentChord>;
pub struct TangentChord { pub t2: Nm2,                  // EXACT integer chord^2 = d^2 - (r1∓r2)^2
                          pub len: Enc,                 // sqrt_enclosure(t2), width <= 1 ulp
                          pub p1: (f64, f64), pub p2: (f64, f64), pub err_nm: f64 }  // advisory float pts + stated bound
pub fn length_enclosure(pl: &Polyline) -> Enc;          // E.1 polyline_length_enclosure; Enc per D-014
// core::exact::enclosure
pub fn sqrt_enclosure(n: Nm2) -> Enc;                   // exact-integer-verified bracket, §5.2
pub fn atan2_enclosure(dy: Nm, dx: Nm) -> Enc;          // libm ± ENC_ATan2_ULPS, §5.3
```

Deviations recorded in api-map.md: `Sign` enum (repr i8, values verbatim); `dist2_ps/ss -> int` honored as floor with documented semantics + primary `_cmp` additions; `IntersectKind::Overlap`; `TangentChord` field set; `Enc` for the enclosure tuple. Rejected: `QNm2/Rat2` rational returns (need I256 under 2^40; unnecessary under D-041; no consumer needs the rational value — every Part-VI/checker use is a threshold comparison; fallback pre-recorded).

## 4. Predicate specifications

**orient** — i128 cross of differences; unconditional i128 intermediates (no "fits i64 today" cleverness). Honest 0 on collinear.

**in_circle** — 3×3 lifted determinant on d-relative differences: three 2×2 minors (≤2Δ²), three lifts (≤2Δ²), Σ ±lift·minor in i128. Honest 0 on cocircular; Delaunay tie-breaking is the CDT layer's job (M3, lexicographic-by-Id per §3.2), never the kernel's. Convention pinned by test vectors (§7), not prose.

**dist2_ps / dist2_ss — D-042 (cmp-first + floor).** True point-segment distance² is rational (cross²/len² on interior projection); Appendix E freezes an int return. Resolution:
- Primary API `dist2_ps_cmp(p, s, rhs) -> Ordering`: endpoint cases via dist2_pp (exact int); interior case compares cross² vs rhs·len² in i128. **Exact, no rounding of any kind.** Every feasibility/certificate/checker consumer is a `dist² ≥ threshold` comparison (feature rows, wall clearance, checker separations, pad containment) — all route here.
- Frozen `dist2_ps -> Nm2` returns floor of the exact rational (i128 division; nonneg so trunc = floor), with the documented lemma: for rational q and integer n, **q ≥ n ⟺ floor(q) ≥ n** and **q < n ⟺ floor(q) < n**; strict `>` is NOT preserved. The ≤/> directions are fenced: doc contract + xtask advisory grep for `dist2_ps(..) <=` / `> ` patterns outside tests (tolerance-lint family addition).
- `dist2_ss`: classify with seg_intersects first (Cross/Overlap/Touch → 0 exactly); else min over the four endpoint-to-segment floors. Sound because floor is monotone: **min of floors = floor of min** (documented at the fn). `dist2_ss_cmp(s1,s2,rhs)`: Greater/Equal iff all four point-seg cmps are (min ≥ rhs ⟺ all ≥ rhs) — no rational-rational comparison ever needed (which would overflow i128 at 2^183; this is why cmp-first is load-bearing, not style).

**seg_intersects — D-043.** Four orients + collinear dominant-axis 1-D overlap analysis. Classification pinned: `Cross` = transversal interior crossing (strict sign alternation both sides); `Touch` = single-point contact otherwise (endpoint-endpoint, endpoint-on-interior, collinear single-point); `Overlap` = collinear with positive-length shared subsegment; `Disjoint` else. **Why Overlap exists** (the forcing example, adopted over the two 3-variant proposals): adjacent outline segments share an endpoint; a collinear backtracking spike shares an endpoint AND overlaps — under 3 variants it reads Touch = legal-for-adjacent and a degenerate outline passes the simplicity check. Consumers: outline verification (module 2) treats Overlap/Cross and non-adjacent Touch as illegal, adjacent-endpoint Touch legal; spine-crossing parity (M3) treats Overlap as InternalError (precluded by construction). Additive E deviation recorded.

**tangent_feasible** — exact strict test per §6.1: `internal=false` → d² > (r1−r2)² (belt/external tangent exists), `internal=true` → d² > (r1+r2)² (crossing belt). Internal three-way `tangent_class` surfaces Kissing (equality) for the fiber's capsule-merge (§6.10.1); frozen bool = class == Feasible. `tangent_geometry`: exact anchor t² = d² − (r1∓r2)² (integer, Nm2); `len = sqrt_enclosure(t2)`; float tangent points advisory with `err_nm` = PROVISIONAL-empirical forward bound, headroom-tested (§7). Feasibility never reads the float part.

## 5. Enclosures (`core::exact::enclosure`) — D-044/D-045

### 5.1 Directed rounding
Std `f64::next_up/next_down` (toolchain ≥1.86; the "Rust 1.84 lacks them" concern is moot under the M0 pin). Additionally ship ~15-line bit-twiddling equivalents as `#[cfg(test)]` reference impls (sign-magnitude increment on the u64 transmute; ±0, subnormals, inf, NaN), differentially tested over exhaustive specials + 10^6 random bit patterns (`t_nextafter_differential`) — the M0-pin hedge and a permanent std-regression guard. No interval crate (Q29/D-014 stand).

Soundness lemma (documented + tested): for round-to-nearest fl and ∘ ∈ {+,−,×,/}, `next_down(fl(a∘b)) ≤ a∘b ≤ next_up(fl(a∘b))` on finite doubles. `Enc` ops fold with one outward step per op; NaN/overflow → widen to ±∞ and flag (an infinite enclosure is honest; a wrong finite one is not). `Enc::from_nm2(v)`: exactly-representable v → point interval, else outward bump (i128→f64 `as` is round-to-nearest). `PI_ENC = [next_down(π), next_up(π)]`. Debug-assert lo ≤ hi in every op.

### 5.2 sqrt — exact-integer-verified, zero libm trust
Chord and tangent lengths are √(exact Nm2). `sqrt_enclosure(n)`: seed = (n as f64).sqrt(); adjust with next_up/next_down until **lo² ≤ n ≤ hi² verified by exact integer comparison on the dyadic mantissa** (x = m·2^e, m ≤ 2^53, m² ≤ 2^106 fits u128; shift-compare vs n; n = 0 → [0,0]). ≤2 adjustment steps; width ≤ 1 ulp; provably bracketing with no correctly-rounded-sqrt assumption. This is what §6.12.5's enclosure-separation doctrine ultimately feeds on — make it optimally tight here.

### 5.3 atan2 — the one libm dependency, fenced
Arc sweep needs atan2 on exact int deltas (§4.1: endpoints authoritative, angles derived/cached, never stored). `atan2_enclosure = libm atan2 ± ENC_ATAN2_ULPS` with **ENC_ATAN2_ULPS = 4**, a new `core::tolerances` entry: *Consumed by: §6.1 length_enclosure arc terms. Safe direction: widens enclosures only — costs reported-gap tightness, can only trigger §6.12.5's tie sentence earlier, never a wrong feasibility or selection.* Labeled **PROVISIONAL** (belief about platform libm, not a proof). Validated, not assumed: `t_enc_atan2` runs 10^5 adversarial int-delta pairs against the 192-bit oracle and asserts observed error ≤ 2 ulps (2× headroom canary: libm drift fails CI before correctness is at risk; raising the constant is a D-entry). Real transcendental enclosures remain the M5 design note per D-014; this constant and its validation transfer.

Sweep: enc-subtract endpoint angle enclosures; ccw normalization adds `[next_down(2π), next_up(2π)]` when negative; assert sweep ⊆ [0, 2π + slack].

### 5.4 Arc honesty
Stored arc endpoints are snapped ints, generally not exactly on circle(center, r). Radius enclosure = **hull over {r, |p0−c|, |p1−c|}** sqrt-enclosures — collapses to ≤1-ulp when endpoints are on-circle, honestly covers snap discrepancy otherwise. **Arc constructor exact invariant** (new): `| |pi−c|² − r² | ≤ 4r+4` (Nm2 arithmetic; derived from SNAP_GUARD_NM = 2: (r±2)²−r² = ±4r+4) for both endpoints, checked at construction; violation = InternalError. Identical endpoints (full circle) rejected — the realizer never emits one (recorded in api-map). Arc term = r_enc · sweep_enc; `length_enclosure` = outward fold of chord + arc terms.

## 6. Degeneracy table (kernel zero-sets are results, not errors; no epsilon anywhere in this module)

| Zero-set | Kernel behavior | Consumer contract |
|---|---|---|
| orient = 0 | Sign::Zero | CDT rejects zero-area (M3); seg_intersects classification; outline accepts collinear joins |
| in_circle = 0 | Sign::Zero | CDT tie-break lexicographic-by-Id (M3); kernel never perturbs |
| projection param exactly 0/1 | endpoint & interior formulas agree exactly | pinned test vector |
| zero-length Seg (a==b) | total: dist2_ps→dist2_pp; seg_intersects treats as point | ingest drops zero-length primitives w/ counted warning (module-2 D-049) |
| kissing tangency d²=(r∓r′)² | Kissing class; frozen bool false (strict) | fiber capsule-merge §6.10.1/§7.4 |
| arc endpoints off-circle | constructor invariant + radius hull (§5.4) | realizer keeps within SNAP_GUARD |
| collinear positive overlap | Overlap variant | outline illegal; spine InternalError |
| coordinates at domain corners | proven in-bounds (t_exact_bounds) | ingest gate 2^29 + degree-4 debug asserts |

## 7. Complete test list (write before implementation, §0.3)

Oracles (in `ceiling-testkit`, §8): **O1** naive BigInt/BigRational (num-bigint/num-rational); **O2** astro-float at 192-bit for atan2/π/lengths; **O3** cross-predicate consistency (`dist2_ss == 0 ⟺ seg_intersects != Disjoint`); **O4** metamorphic exact-isometry invariance (90° rotations/reflections/translations within domain). `proptest-regressions/` committed (§8.4 shrinking-as-regression-generator).

- **T-EXACT-ORIENT (`t_exact_orient`)** — 10k adversarial triples vs O1, exact Sign equality. Pinned literals: `orient((0,0),(1e9,1e9),(2e9,2e9+1)) = Pos`, `(…2e9−1) = Neg`, `(…2e9) = Zero` (directive fixture verbatim; within orient's 2^61 domain). Families: Shewchuk scan `(0,0),(b,b),(2b,2b+δ)` for b ∈ {2^20, 2^28, 2^29−1, 2^31} × δ ∈ {−2..2}; rational lines y=(p/q)x+c with ±1 nm perturbation of one coordinate (expected sign analytic); duplicates (a=b, b=c, a=c) → Zero; axis/45° exact lines at gate scale; boundary-heavy strategy `pt_bounded` (±2^29, ±2^29∓1, 0, ±1, 2^k±1); O4 images preserve/flip sign as appropriate.
- **`t_exact_incircle`** — vs O1 4×4 determinant, 10k cases + pinned: cocircular Pythagorean quads, CCW-ordered: a=(5k,0), b=(3k,4k), c=(−4k,3k) (orient(a,b,c)=Pos, verified: 30k²>0), d=(0,−5k) → Zero; d=(0,−5k+1) → Pos (strictly inside); d=(0,−5k−1) → Neg; k ∈ {1, 10³, 10⁷, ⌊2^29/5⌋}. Antisymmetry under abc swaps; orient-flip consistency; corner-magnitude cases at the 2^29 gate.
- **T-EXACT-DIST (`t_exact_dist`)** — dist2_pp/ps/ss + both cmp forms vs O1 BigRational: assert `dist2_ps == floor(oracle)` and every Ordering at thresholds {floor−1, floor, floor+1} plus exact-rational-equality cases. Pinned: s=(0,0)→(2^29,0), p=(2^28,1): dist² = (2^29)²/(2^29)² = 1 exactly → floor 1, cmp(…,1) = Equal. Projection parameter exactly 0/1 and ±1 nm either side (endpoint/interior agreement); p on segment → 0; collinear-off-end; zero-length segs; dist2_ss: crossing/touching → 0, parallel-at-1nm → 1, collinear disjoint → gap², min-of-floors ≡ oracle floor-of-min; symmetry; O3 on 10k pairs; O4; everything repeated at gate-corner coordinates.
- **`t_seg_intersects`** — pinned 12-class battery (proper cross; T-junction; endpoint-endpoint V; collinear disjoint/endpoint-touch/partial overlap/containment/identical; **adjacent collinear backtrack spike → Overlap** — the outline forcing case; parallel disjoint; 1-nm near-miss at gate scale; shared-endpoint near-collinear) + class-targeted proptest (enum-driven generator so degenerate classes are not starved) vs O1 reference classifier.
- **`t_tangent`** — kissing boundary exact: 3-4-5 families, c1=(0,0), c2=(3k,4k), d=5k; r1+r2 = 5k → internal infeasible (strict), ±1 on r2 flips; same for external via |r1−r2|; t² integer identity vs O1; len ⊇ O2 value; p1/p2 observed error ≤ err_nm/4 (headroom).
- **T-ENCLOSURE (`t_enclosure`)** — three layers: (1) Pinned: quarter circle center (0,0), r = 10⁶, p0=(10⁶,0), p1=(0,10⁶), ccw → enclosure ∋ O2(π/2·10⁶), rel width ≤ 1e−12; 3-4-5·10^k chords → contains exact integer length, width ≤ 4 ulps/term. (2) Directive letter, corrected: 10⁶-sample chordal length s satisfies `lo − sag_bound ≤ s ≤ hi` with **sag_bound = Σ_arcs r·φ³/(24N²)** rounded up — the sampled polygonal length systematically UNDERestimates arc length; without this term the letter test is wrong-by-design (derivation ships in the test doc comment). (3) Proptest `polyline_mixed` (≤20 pieces; arcs from integer-circle points where possible, near-circle otherwise — exercising the radius-hull path): enclosure ∋ O2 length; lo ≤ hi; rel width ≤ 1e−12 gate + tracked tightness metric (never gating correctness on tightness).
- **`t_sqrt_enclosure`** — exact bracket (lo² ≤ n ≤ hi² by integer compare), width ≤ 1 ulp; n ∈ {0, 1, 2, 2^122, perfect squares ±1}.
- **`t_enc_atan2`** — 10^5 int-delta pairs (axes ±x/±y, near-diagonals, ratio 2^±29, ±1 nm off axes, random): fence contains O2 AND observed libm error ≤ 2 ulps (headroom canary).
- **`t_enc_ops`** — op vectors (0.1+0.2 ∋ 3/10 via O1-rational; sqrt(2) ∋ O2); from_nm2 point-interval detection at 2^53±1; PI_ENC; NaN/overflow → ±∞ widen; proptest containment for rational-closed op chains vs BigRational.
- **`t_nextafter_differential`** — §5.1.
- **`t_exact_bounds`** — per-predicate corner-magnitude headroom with checked arithmetic; asserts the §2.3 domain table (in_circle ≥ 3 bits at 2^29, others ≥ 2 bits at their domains).
- **`t_arc_invariant`** — constructor accepts on-circle and ≤2-nm-off endpoints, rejects 3+-nm violations (boundary: |d²−r²| = 4r+4 accepted, 4r+5 rejected) and identical endpoints.

Deleted vs proposals: `t_i256` (no I256 exists).

## 8. Testkit and oracle dependencies — D-051/D-052

**`ceiling-testkit`** (new workspace member, dev-dependency only, never in any runtime closure; deps.toml row internal {core}, external {proptest, num-bigint, num-rational, astro-float}): proptest strategies (`pt_bounded`, `collinear_perturbed`, `cocircular_quad`, `seg_pair_taxonomy(class)`, `polyline_mixed`, module-2 strategies per its note), O1–O4 oracle helpers, mini-fixture re-export. Rationale: cfg(test) code cannot cross crates; this is Part XII's `tests/strategies.py` remap.

Oracle deps (all dev-only; deps gate keeps them out of the checker closure): **num-rational** (+ existing num-bigint) = the Fraction ground-truth remap; **astro-float** (pure Rust, MIT, correctly rounded, 192-bit) for transcendentals. **Rejected**: rug/GMP (MSVC toolchain pain, D-035 packaging), malachite (LGPL fails the cargo-deny allowlist), hand-rolled rational-arctan-as-sole-oracle (an unverified oracle validating the fence is a foundation risk; astro-float is independent and free — kicad-io-first's 80-line arctan may be added later as a THIRD cross-check, never the only one).

## 9. Tolerance entries and D-slate (kernel-owned)

Tolerance table changes (each with Consumed-by + Safe-direction; M0 doc gate enforces):
- `COORD_ABS_MAX_NM = Nm(1 << 29)` (revised value + revised semantics: gate applies post-centering; safe direction: rejects more inputs, never overflows; centering is exact).
- `ENC_ATAN2_ULPS = 4` (PROVISIONAL; widens only).
- (io-owned, listed for completeness: `INGEST_ROUND_GUARD_NM = 2`, `SEXPR_DEPTH_MAX = 64`; `TOL_SAG_NM` gains a second Consumed-by line.)

**D-041** COORD_ABS_MAX_NM = 2^29 + exact centering translation; per-predicate proven i128 domains (§2.3); amends D-015 and fulfills its confirm-at-M1 clause; in_circle pure i128; I256 deleted; I256+rational fallback pre-recorded for >1 m boards.
**D-042** dist2 cmp-first exact API + floor return semantics; ≥/< lemma; min-floor commutation; ≤/> fence with lint tripwire.
**D-043** IntersectKind gains Overlap (additive Appendix-E deviation; adjacent-collinear-spike outline bug is the forcing example).
**D-044** Enclosures: std next_up/next_down under the ≥1.86 pin + cfg(test) bit-twiddling differential reference; outward-rounding lemma; exact-integer-verified sqrt_enclosure; NaN→±∞ widening; no interval crate.
**D-045** ENC_ATAN2_ULPS = 4 PROVISIONAL with 2× oracle headroom canary; arc radius hull {r, |p0−c|, |p1−c|}; Arc constructor exact invariant |‖p−c‖²−r²| ≤ 4r+4; full circles rejected.
**D-051** ceiling-testkit dev-only crate; deps gate learns dev-dep distinction (xtask amendment).
**D-052** Dev oracles: num-rational + astro-float added (num-bigint kept); rug and malachite rejected (MSVC / LGPL).

## 10. Ordered build plan (module 1; module 2 follows in its note; each step lands tests-green)

0. testkit crate skeleton + oracles O1/O2 + strategies; deps.toml dev section + xtask amendment.
1. `Sign`, domain docs, `orient`, `in_circle` → t_exact_orient, t_exact_incircle, t_exact_bounds.
2. dist2 family + cmp forms, `seg_intersects`, `tangent_feasible`/`tangent_class` → t_exact_dist, t_seg_intersects, t_tangent (feasibility half).
3. enclosure module: nextafter reference + differential test, Enc ops, sqrt_enclosure, atan2_enclosure, Arc invariant, length_enclosure, tangent_geometry → T-ENCLOSURE, t_enc_*, t_sqrt_enclosure, t_arc_invariant, t_tangent (full).
4. Tolerances table edits; api-map.md rows + api_freeze use-tests; traceability rows planned→landed.
Parallel, non-gating: **G-HIGHS-RAY spike** (highs MSVC build + Farkas-ray API probe, scratchpad throwaway, never in-repo) — owned by the M1 build phase alongside module work; outcome updates D-016/GAPS either way; does not gate T-EXACT-*/T-INGEST-* (resolves the panel's ownership question).

Line budget: §6.1 ~700 is Python-calibrated; Rust with doc discipline may exceed; measure at gate close, D-entry with actual counts if >+50% (Part VI rule).

## 11. DRIFT-WATCH and weakest points

- Tempted to keep 2^40 "for range" and hide I256 inside two predicates — that conceals that the M0 guard never delivered its promise. Wrote the table; amended the D-entry in the open.
- Tempted to let the directive's sampled-length T-ENCLOSURE letter stand without the sag term — it would reject correct code; corrected with the derivation in the test.
- Tempted to skip the bit-twiddling reference ("std is fine") — kept as cfg(test): it is the M0-pin hedge and a std-regression tripwire at ~15 lines.
- Weakest points: (1) ENC_ATAN2_ULPS rests on libm quality — failure mode is a red canary test, not a wrong enclosure (right way round). (2) The per-predicate domain discipline relies on debug asserts + ingest gate; a release-mode caller feeding wild derived coordinates bypasses the asserts — mitigated by the closure argument (§2.3) and the InternalError invariant. (3) err_nm on tangent points is PROVISIONAL-empirical; only the exact t² and len enclosure are load-bearing.
