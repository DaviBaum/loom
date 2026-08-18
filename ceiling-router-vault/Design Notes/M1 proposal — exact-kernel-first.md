# M1 proposal — exact-kernel-first

#M1 #law-numerics #law-traceability #law-stopping

Date: 2026-07-11. Role: one of three INDEPENDENT M1 designers. Lens: **module 1 owned deeply** — predicate exactness proofs (why i128 suffices per operation, where it does not), degeneracy classification, enclosure tightness, adversarial test vectors; **module 2 at interface level** (but with its named hard problems settled, not hand-waved).

Sources read in full: `C:\Users\Davi\loom\ceiling-router-implementation-prompt.txt` (all 462 lines), `C:\Users\Davi\loom\launch-prompt.txt`, [[Home]], [[Reference/Agent Protocol]], [[Sessions/2026-07-11 Campaign kickoff]], [[Design Notes/M0 skeleton design (SYNTHESIZED)]]. Per instruction, the other M1 proposals were NOT read (none existed when I checked); the three M0 proposals were NOT read (the synthesized note forbids it).

**M1 scope** (Part XI): modules 1–2 complete; gates **T-EXACT-ORIENT, T-EXACT-DIST, T-ENCLOSURE, T-INGEST-MINI, T-ROUNDTRIP, T-INGEST-FUZZ** green; mini fixture committed. Also owed to M1 by the M0 slate: the D-015 confirmation clause (in_circle width — "direction fixed now, confirmed by M1's design note") and the D-016 highs/MSVC spike (G-HIGHS-RAY) — the spike is orchestration work, listed at the end, not designed here.

---

## Part A — Module 1: exact geometry kernel (`ceiling-core::exact`, `::geom`)

### A.0 Licensing clauses restated (§0.3 discipline)

- §3.1 / §4.1 / §6.1: all stored geometry int64 nm; orientation and distance-squared comparisons exact in 128-bit intermediates; **no epsilon appears in this module** — predicates are exact or they are not in this module.
- §7.1 exact/float map: orientation, in-circle, distances-squared, seg-intersection classification, tangent-chord feasibility (d² vs (r∓r′)²) are exact-side; arc lengths and wrap angles are float-side **with enclosures** (every reported length is an interval).
- Law 3 (honest numerics): the exact/float boundary may not be moved for convenience; the two sanctioned crossings (snap §7.2, sagitta transfer §6.11.7) are the only ones — a third needs a D-entry reviewed against Law 3 (Part B needs exactly one; see B.4).
- §6.1 micro-fixture: Shewchuk near-collinear scan adapted to int nm: orient((0,0), (1e9,1e9), (2e9, 2e9±1)).
- Appendix E.1: frozen signatures (mapping table in Part C).

What this module forbids downstream: any feasibility/certificate/checker comparison routed through floats (R1-RISK). What it must never do: silently classify a degenerate configuration (zero-sets are first-class results here).

### A.1 The load-bearing decision: coordinate bound such that *everything* is i128

Exactness is a theorem about magnitudes. Verified arithmetic (this session, script over exact integer bounds): let C = max |coordinate| (nm), Δ = 2C = max coordinate difference.

| Predicate | Degree | Magnitude bound | C = 2⁴⁰ (D-015 today) | C = 2³⁰ | **C = 2²⁹** |
|---|---|---|---|---|---|
| `orient` (cross of diffs) | 2 | 2Δ² | 2⁸³ ✓ | 2⁶³ ✓ | 2⁶¹ ✓ |
| `dist2_pp`, dot products | 2 | 2Δ² | 2⁸³ ✓ | 2⁶³ ✓ | 2⁶¹ ✓ |
| `dist2_ps/ss` interior case: cross² vs r²·len² | 4 | 4Δ⁴ / r²·2Δ² | 2¹⁶⁶ ✗ | 2¹²⁶·¹⁷ ✓ | 2¹²²·¹⁷ ✓ |
| `tangent_feasible`: d² vs (r∓r′)² | 2 | ~2⁶⁶ at C=2³⁰ | ✓ | ✓ | ✓ |
| `in_circle` (3 lift×minor products summed) | 4 | 12Δ⁴ | 2¹⁶⁷·⁵⁸ ✗ | **2¹²⁷·⁵⁸ ✗ (by 0.6 bit)** | 2¹²³·⁵⁸ ✓ |

(i128 max = 2¹²⁷−1. The r bound used is 3C — generous: radii are chain positions ≤ edge length ≤ board diagonal < 3C; clearance sums likewise.)

**Choice (D-041): `COORD_ABS_MAX_NM = 2²⁹ = 536,870,912 nm (±536.9 mm), with a centering translation at ingest.** Ingest computes the raw bounding box; if any raw coordinate exceeds the cap but the *span* per axis is ≤ 2³⁰ (1.0737 m), translate all coordinates by the negated bbox center (round-half-even; exact integer translation), record the offset in provenance, and add it back at emission (exact; pass-through bytes are untouched anyway — only appended segments/vias are transformed back). Span beyond 2³⁰ → InputError naming the limit and the offending coordinate. Every `Pt` constructor debug-asserts the bound; release builds assert at ingest and at snap (the only two places coordinates are born).

Consequences:

1. **Every exact predicate in the workspace — including `in_circle` — is straight-line i128 arithmetic.** No i256, no runtime big-int, no allocation in any predicate. The proof above is reproduced as a doc comment table in `exact.rs` and as a compile-time-adjacent test (`t_exact_bounds`: evaluates each bound formula with `i128::checked_*` at the corner magnitudes and asserts headroom ≥ 3 bits for in_circle, ≥ 4 bits for the rest).
2. **This amends M0's D-015** (which set the guard at 2⁴⁰ and reserved a hand-rolled two-limb i256 for in_circle, explicitly "confirm at M1"). This note is that confirmation, with a revision: at 2⁴⁰ not just in_circle but *every* degree-4 predicate overflows i128 — the 2⁴⁰ guard never actually delivered "exact in i128" for dist2_ps/ss. Tightening the cap fixes all four rows at once and deletes the i256 code path entirely.
3. Nothing real is lost: KiCad's internal resolution is i32 nm (±2.147 m *absolute*), and after centering we accept any board up to 1.0737 m per axis — larger than any rigid PCB in scope (§1.3). The largest common case (19″ backplane, ~500 mm) fits with 2× margin.
4. Fallback pre-recorded if the judge/Dave prefers no cap change: keep C = 2⁴⁰ and route all four degree-4 predicates through a hand-rolled two-limb i256 (`mul_i128 → (i128, u128)` via 64-bit limbs + signed compare; ~80 lines; num-bigint dev-oracle). The kernel interface is identical either way; only the internals and the ingest guard differ. My recommendation is firmly the cap: the strongest provable statement with the smallest trusted code is the whole point of an exact kernel.

Closure property (proved by construction, asserted in debug): all *derived* stored geometry (snapped solver outputs, via centers, arc endpoints, pad polygons) lies within the board bbox ∪ obstacle offsets ⊂ [−C, C]² — obstacles grow inward from the outline, vias live inside the board, snap targets are in-board. A derived Pt outside the bound is an InternalError (invariant breach), never a silent wrap.

### A.2 Predicate-by-predicate specification

All functions live in `core::exact`; `clippy::float_arithmetic = deny` crate-level with the single scoped allow in the `enclosure` submodule (per M0 D-013). Types per M0: `Nm(i64)`, `Nm2(i128)`, `Pt{x: Nm, y: Nm}`.

**`orient(a, b, c) -> i8`** — sign of (b−a)×(c−a) in i128. Degree 2, bound 2⁶¹. Note recorded in code: the bound exceeds i64 at the theoretical corner (2⁶¹ fits i64, but at C = 2³⁰ it would be 2⁶³ = i64::MAX+1), so intermediates are i128 unconditionally — no "fits in i64 today" cleverness.

**`in_circle(a, b, c, d) -> i8`** — sign of the 3×3 lifted determinant on d-relative differences. Compute the three 2×2 minors (≤ 2Δ², fits i128 trivially), the three lifts (≤ 2Δ²), then Σ ±lift·minor in i128 (bound 12Δ⁴ = 2¹²³·⁵⁸ ✓). Zero is returned honestly (cocircular): Delaunay tie-breaking is the CDT layer's job (M3, deterministic lexicographic-by-Id per §3.2), never the kernel's.

**`dist2_pp(a, b) -> Nm2`** — exact.

**`dist2_ps(p, s) -> Nm2` and `dist2_ss` — the rational-value problem, settled.** The true point-segment distance-squared is *rational* (cross²/len²) when the projection falls interior; Appendix E freezes an int return. Resolution (D-042):

- The primary API is comparison-form: `dist2_ps_cmp(p, s, rhs: Nm2) -> Ordering` — endpoint cases exact by dist2_pp; interior case compares cross² vs rhs·len² in i128 (degree 4, in bounds). Same for `dist2_ss_cmp`. Every feasibility/certificate/checker consumer (feature rows R̂+ρ ≤ dist, wall clearance, checker separations) is a `dist ≥ threshold` comparison — these route through cmp and are *exact with no rounding of any kind*.
- The Appendix-E-named `dist2_ps(p, s) -> Nm2` returns the **floor** of the exact rational (floor(cross²/len²) via i128 division, endpoint cases exact), with the documented lemma: for rational q and integer n, **q ≥ n ⟺ floor(q) ≥ n** — so `dist2_ps(p,s) >= r2` is exact for the ≥-direction that every Part-VI consumer uses. The ≤-direction is NOT exact through floor (floor(q) ≤ n ⟺ q < n+1); the doc comment forbids it and the tolerance-lint gains a grep for `dist2_ps(..) <=` outside tests (advisory tripwire; the cmp API is the real fence).
- `dist2_ss`: classify with `seg_intersects` first (CROSS/OVERLAP → 0 exactly); else min over the four endpoint-to-segment cases, each exact per above.

**`seg_intersects(s1, s2) -> IntersectKind`** — four orients + collinear range overlap (degree-1 comparisons on the dominant axis). **IntersectKind gains a fourth variant `OVERLAP`** (collinear with positive-length shared subsegment), deviating from Appendix E's three-value comment (D-043, additive): TOUCH (single-point, non-transversal — shared endpoints, T-junctions, endpoint-on-endpoint), CROSS (transversal interior crossing), OVERLAP (interior-sharing, non-transversal). Rationale: outline simplicity checking and spine-crossing parity give *opposite* answers for overlap vs cross; collapsing them into either silently misclassifies a degeneracy — exactly the failure class this module exists to kill. Consumers: outline verification treats OVERLAP and CROSS as illegal, adjacent-ring TOUCH as legal; word-crossing (M3) rejects OVERLAP as a degenerate crossing (spine arcs are constructed in open free space, so it must not occur; hitting it is an InternalError there).

**`tangent_feasible(c1, r1, c2, r2, internal) -> bool`** — exact strict test d² > (r1∓r2)² per §6.1. Internally three-way `tangent_class -> {Feasible, Kissing, Overlapping}` (equality = Kissing = the §6.10.1 capsule-merge signal; the fiber consumes the class, the frozen bool = class==Feasible). Degree 2, exact.

**`tangent_geometry(...) -> TangentChord`** — float tangent-point coordinates + error bound, plus the exact anchor: **tangent chord length squared is an integer**, t² = d² − (r1∓r2)² (Nm2, exact). The struct carries `t2: Nm2` (exact), `chord: Enc` (see A.3 — width ≤ 1 ulp), tangent points as f64 pairs with a stated forward-error bound derived from the enclosure ops used to compute them. Feasibility never reads the float part (Law 3).

### A.3 Enclosures (`core::exact::enclosure`) — the tightness story

**Directed rounding (D-044).** The task flags Rust 1.84's lack of stable `next_up/next_down` — but M0 (D-014/D-033) pinned the toolchain floor at **1.86 precisely because they stabilized there**. Decision: use `f64::next_up/next_down` from std; additionally ship the 15-line bit-twiddling equivalents (sign-magnitude increment on the u64 transmute, handling ±0, subnormals, infinities, NaN) as `#[cfg(test)]` reference implementations, with a proptest over raw `u64` bit patterns plus the exhaustive special-value set asserting std ≡ ours (`t_nextafter_differential`). This is both the M0-dependency hedge (if the M0 build pinned < 1.86 for any reason, the reference impls are promoted to primary with one cfg change) and a permanent guard against a future std regression. No interval crate (Q29, D-014 already rejected them; nothing here needs one).

**Soundness lemma (documented + tested):** for round-to-nearest fl, `next_down(fl(a∘b)) ≤ a∘b ≤ next_up(fl(a∘b))` for ∘ ∈ {+,−,×,/} on finite doubles — one outward step after every operation is sound. `Enc` ops (add, sub, mul, scale-by-int) fold with per-op outward rounding; NaN/overflow → widen to ±∞ and flag (an infinite enclosure is honest, a wrong finite one is not).

**Chord terms — exact-integer sqrt enclosure (the tight case).** Chord and tangent lengths are √(exact Nm2). `sqrt_enclosure(n: u128) -> Enc`: seed s = (n as f64).sqrt(); then adjust with next_up/next_down until `lo² ≤ n ≤ hi²` where the squaring comparison is **exact integer arithmetic on the dyadic mantissa** (`cmp_f64sq_int(x, n)`: x = m·2ᵉ, m ≤ 2⁵³, m² ≤ 2¹⁰⁶ fits u128; compare m²·2²ᵉ vs n by shifts, both directions). At most 1–2 adjustment steps; result width ≤ 1 ulp and *provably* bracketing — no libm trust involved. This makes every straight-chord contribution to a length enclosure optimally tight, which is what the §6.12.5 enclosure-separation doctrine (exact selection only under separation) ultimately feeds on.

**Arc terms — the one libm dependency, fenced.** Arc length = r·φ with φ from atan2 on int deltas (§4.1: endpoints authoritative, angles derived, cached never stored). Windows MSVC libm atan2 is accurate to ~1 ulp *in practice* but carries no formal guarantee. Policy (D-044):

- `atan2_enclosure(dy: Nm, dx: Nm) -> Enc` = f64 atan2 widened by **`ENC_ATAN2_ULP = 4` ulps each side** — a new `core::tolerances` entry with the mandatory clause/safe-direction lines: *Consumed by: §6.1 length_enclosure arc terms. Safe direction: widens enclosures only — costs reported-gap tightness and can only force the honest §6.12.5 tie sentence earlier, never a wrong feasibility or selection.*
- Validated, not assumed: `t_enclosure_libm` evaluates 10⁶ adversarial int-delta pairs (near-axis, near-diagonal, extreme ratios, ±1 nm perturbations at max coords) against a ≥128-bit dev-oracle (`astro-float`, pure Rust — see A.6) and asserts the observed max error ≤ ENC_ATAN2_ULP/2, printing the observed max. Headroom shrinking below 2× fails CI *before* correctness is at risk; raising the constant is a D-entry.
- Sweep angle: enc-subtract the two endpoint angle enclosures, normalize by the ccw flag adding an outward-rounded 2π interval `[next_down(2π), next_up(2π)]` when negative; assert sweep ⊆ [0, 2π + slack].

**Arc radius honesty (degeneracy A.4-6).** Stored arc endpoints are snapped ints and generally do NOT lie exactly on circle(center, r). The enclosure therefore derives the radius interval from the endpoints themselves: `r_enc = hull(sqrt_enclosure(dist2_pp(c, p0)), sqrt_enclosure(dist2_pp(c, p1)))` — if both endpoints are exactly on-circle this collapses to the 1-ulp interval; if they disagree by the snap discrepancy, the enclosure *says so* instead of pretending. Arc term = r_enc · sweep_enc, outward.

**`polyline_length_enclosure(pl) -> Enc`** — outward-rounded fold of chord and arc terms. Width grows O(n·ulp·scale). T-ENCLOSURE asserts the hard bracket property (below); a soft, CI-tracked tightness metric (width / midpoint ≤ 1e-12 for ≤10³-element polylines at board scale) catches rounding-discipline regressions without ever gating correctness on tightness.

### A.4 Degeneracy classification (kernel zero-sets are results, not errors)

| # | Zero-set / boundary | Kernel behavior | Consumer contract |
|---|---|---|---|
| 1 | orient = 0 (collinear) | return 0 | CDT rejects zero-area triangles (§7.4); seg_intersects uses it for TOUCH/OVERLAP; outline chaining accepts collinear joins |
| 2 | in_circle = 0 (cocircular) | return 0 | CDT tie-break deterministic lexicographic-by-Id (§3.2); kernel never perturbs |
| 3 | dist2_ps projection parameter exactly 0 or 1 | endpoint and interior formulas agree exactly; pinned test vector | none needed (agreement proven) |
| 4 | zero-length segment (a == b) | dist2_ps degrades to dist2_pp; seg_intersects treats as point (TOUCH/DISJOINT) | ingest rejects zero-length outline segments; kernel still total |
| 5 | tangent boundary d² = (r∓r′)² (kissing) | `Kissing` class; frozen bool = false (strict per §6.1) | fiber capsule-merge §6.10.1/§7.4; merge/unmerge oscillation guard lives there, not here |
| 6 | arc endpoints off-circle (snap discrepancy) | radius interval from both endpoints (A.3) | realizer keeps discrepancy within SNAP_GUARD; enclosure covers whatever it is |
| 7 | collinear overlapping segments | OVERLAP variant (D-043) | outline: illegal; spine crossings: InternalError (must be precluded by construction) |
| 8 | coordinates at ±COORD_ABS_MAX | all predicates proven in-bounds at the corner (t_exact_bounds) | ingest guard + Pt constructor assert |

No epsilon, no perturbation, no "almost zero" anywhere in this module — §6.1's letter.

### A.5 Adversarial test vectors & proptest strategies (write-before-implement list, module 1)

Named gates:

- **T-EXACT-ORIENT** (`t_exact_orient`): 10k adversarial triples vs BigRational oracle. Generator families: (a) exact-collinear triples on rational lines y = (p/q)x + c with small p,q, then one coordinate perturbed by δ ∈ {−1, 0, +1} nm — expected sign known analytically; (b) the Shewchuk micro-fixture verbatim: orient((0,0),(1e9,1e9),(2e9,2e9+1)) = +1, (…2e9−1) = −1, (…2e9) = 0 — pinned as literals; (c) max-coordinate families at ±(2²⁹−k), k ≤ 2; (d) duplicate points (a==b, b==c, a==c) → 0; (e) axis-aligned and 45° exact lines at full scale.
- **T-EXACT-DIST** (`t_exact_dist`): dist2_pp/ps/ss + cmp forms vs BigRational ground truth (num-rational computes the exact rational; test checks floor semantics and every Ordering). Adversarial: projection parameter exactly 0/1 and ±1 nm either side; point exactly on segment (0); collinear-off-end; zero-length segments; thresholds exactly at, ±1 nm² around, the true value; everything repeated at max coordinates.
- **T-ENCLOSURE** (`t_enclosure`): for random polylines (segs + arcs with int endpoints), [lo, hi] must bracket a 10⁶-sample numeric length AND the ≥128-bit oracle value (the oracle is the real assertion; the sampled length is the directive's letter, kept both). Plus: `sqrt_enclosure` exactness (lo² ≤ n ≤ hi², width ≤ 1 ulp, verified by exact integer compare); `t_enclosure_libm` atan2 headroom (A.3); tightness metric tracked.

Supporting (same rigor, not milestone-gate names): `t_exact_incircle` (constructed cocircular quads from scaled Pythagorean parametrizations ± 1 nm perturbation at max coords, vs BigInt determinant oracle); `t_seg_intersects` (full taxonomy incl. OVERLAP construction, shared endpoints, T-junctions, 1-nm near-misses at 2²⁹ scale); `t_tangent` (Kissing boundary ±1 nm², t² integer identity vs oracle); `t_nextafter_differential`; `t_exact_bounds` (the A.1 corner-magnitude headroom assertions).

Proptest strategies (committed in a dev-only `ceiling-testkit` crate, D-051 — shared by core/io-kicad now, master/fiber/checker later; the Part-XII `tests/property/strategies.py` remap): `pt_bounded()` (uniform mixed with boundary-heavy: ±C, ±C∓1, 0, ±1, 2ᵏ±1), `collinear_triple()`, `cocircular_quad()`, `seg_pair_taxonomy()`, `polyline_mixed()` (arcs constructed from integer-circle points where possible, near-circle otherwise — exercising the r-interval path). Oracles (BigRational/BigInt helpers, astro-float wrappers) live in testkit too.

### A.6 Dev-dependency decisions for ground truth (D-052)

- **num-bigint + num-rational** (BigRational): the "Fraction ground truth" remap for all algebraic predicates. Pure Rust, MIT/Apache, MSVC-clean, deterministic. num-bigint is already in the M0 dev slate; num-rational is the addition.
- **astro-float**: arbitrary-precision correctly-rounded transcendentals for length/angle oracles (256-bit working precision). Pure Rust, MIT. Fallback candidate: dashu-float (MIT/Apache). **Rejected**: rug/GMP (C toolchain pain on MSVC, against the packaging constraints of D-035), malachite (LGPL — fails the D-032/cargo-deny license allowlist).
- All three are `[dev-dependencies]` only; the deps gate keeps them out of every runtime closure (the checker's especially).

### A.7 Failure modes enumerated (§0.3)

(1) Silent i128 overflow if a future caller feeds unguarded coordinates → killed by ingest gate + constructor asserts + t_exact_bounds corner test. (2) A float sneaking into a predicate → clippy float_arithmetic deny + tolerance-lint + the cmp-first API making the fast path *also* the exact path. (3) libm drift under a toolchain/OS change → t_enclosure_libm headroom canary. (4) Floor-semantics misuse (≤-direction) → doc contract + grep tripwire + cmp API. (5) Enclosure under-coverage on off-circle arc endpoints → r_enc hull design + polyline_mixed strategy exercising it. (6) The 2⁴⁰→2²⁹ amendment colliding with already-built M0 code → single-constant change + D-entry; flagged as an M0 dependency below.

---

## Part B — Module 2: KiCad ingest/emission (`ceiling-io-kicad`) — interface level

### B.0 Licensing restated

§4.5 (exact consumed-token scope), §6.2 (60-line tokenizer, pass-through, outline assembly, pad direction rule, InputError with offset + two-line excerpt, mini fixture as string, three tests), Appendix G (worked ingest contract: stackup five numbers, pad rotation order, keepout, byte-identical non-consumed content), §3.3 (InputError shape), D-026 (checker consumes KiCad only; canonical snapshot is the board-of-record for other formats).

### B.1 Byte-fidelity pass-through AST (D-046) — the representation, settled

**A span-tree over immutable bytes.** `BoardBundle.ast` is: the raw input as an owned immutable `Vec<u8>`, plus a tree of nodes that carry **byte spans into that buffer**, never re-serialized text:

```rust
enum SExpr { List { children: Vec<SExpr>, span: ByteSpan },   // span covers '(' .. ')' inclusive
             Atom { span: ByteSpan, kind: AtomKind } }         // bare token | quoted string
```

- Whitespace, line endings, encoding quirks, BOM, comments-that-aren't-comments — none of it is modeled, because none of it is ever rewritten. **Emission = `raw[0 .. root_close_offset]` + rendered appended segments/vias + `raw[root_close_offset ..]`.** Byte fidelity for all untouched content holds *by construction*, not by careful re-printing — the class of round-trip bugs the directive worries about (CRLF, encoding, unknown tokens) cannot exist.
- Numbers are parsed **on demand from spans, only for consumed tokens**. Unrecognized tokens are never even interpreted — a malformed number inside a token we don't consume cannot fail ingest (and T-INGEST-FUZZ relies on this locality).
- Appended lines use the file's dominant line ending (detected from raw, recorded in provenance); numbers formatted KiCad-style (mm, trailing-zero-trimmed, exact nm→mm decimal).
- Tokenizer: iterative with an explicit stack (no recursion — parser-fuzz safety), depth cap `SEXPR_DEPTH_MAX = 64` → InputError; KiCad quoted-string escape rules; ~60 lines per §6.2.
- **Provenance: sidecar, not in-file (D-053).** The directive (Python-era) says "provenance comment block", but the kicad_pcb grammar has **no comment production** — injected non-grammar bytes would make our emitted boards unreadable by KiCad itself, gutting the product mandate. Provenance (run_id, tool version, centering offset, assumption set) goes to `<out>.provenance.json` beside the emitted board; recorded as a deviation with this rationale. T-ROUNDTRIP's assertion becomes exactly: emitted = original + appended primitives, nothing else.

**mm→nm exactness (D-049):** parse sign/integer/fraction digits directly (never through f64); ≤ 6 fraction digits scale exactly to nm; > 6 digits or non-nm-representable values in *consumed* tokens → InputError with the token, offset, and "nearest supported alternative: quantize to 1 nm". Values then pass the COORD gate (A.1), possibly triggering the centering translation.

### B.2 Outline chaining with TOL_OUTLINE_NM (settled)

Collect Edge.Cuts `gr_line`/`gr_arc`/`gr_rect` (rect → 4 segments). (1) **Cluster** endpoints by union-find under exact `dist2_pp ≤ TOL_OUTLINE_NM²`; cluster representative = coordinate-wise centroid, round-half-even (deterministic, order-independent); per-vertex snap distance recorded in provenance. (2) **Chain**: every representative must have degree exactly 2 — degree 1 → `InputError: open outline, gap at (x, y)` with the two nearest dangling endpoints named (the §4.5 "gap coordinates"); degree ≥ 3 → InputError (ambiguous outline) with the coordinate. (3) Walk cycles; outer ring = max |2·area| (exact i128 shoelace); orient outer CCW, holes CW (exact sign test). (4) **Simplicity**: all-pairs exact `seg_intersects` — adjacent segments TOUCH-at-shared-endpoint only; non-adjacent DISJOINT; any CROSS/OVERLAP/unexpected TOUCH → InputError with both offsets. (5) **Outline arcs (D-048)**: the *internal model* polygonizes gr_arc at TOL_SAG_NM sagitta with **inscribed** vertices (free space only shrinks — conservative-for-feasibility; the safe direction is documented in code); the pass-through file keeps the true arc verbatim, so no fidelity is lost where it matters (the emitted board). Exact-arc outlines are a reserved refinement.

### B.3 Pad → obstacle: the CONTAINING-polygon direction rule (settled)

Two directions, one rule each, both exactly post-verified:

- **Foreign-net obstacle: must CONTAIN the true pad.** Circle → circumscribed regular 16-gon (apothem = r, vertex radius r/cos(π/16)); roundrect → exact offset edges + 4-segment circumscribed quarter-arcs per corner; oval/stadium analogous. Vertices are computed in float, **rounded away from the pad center**, then **verified exactly**: distance from pad center to every polygon *edge* ≥ r via `dist2_ps_cmp` (convexity makes the edge test sufficient). Verification failure → widen one step and retry; second failure → InternalError. §6.2's "snapped inward" phrasing is treated as a slip — the normative content is stated twice ("must CONTAIN", "shrinkage is a bug") and the direction is documented in code as the directive demands.
- **Own-net terminal: must be CONTAINED IN the true pad** (entry targets must be real copper). Inscribed 16-gon, vertices rounded toward center, exact vertex-in-disk verification (`dist2_pp ≤ r²`).

### B.4 Rotation and the third float→int crossing (D-047 — Law-3 review item)

90°-multiple rotations (the overwhelming case, incl. the Appendix-G/mini fixture) are **exact integer coordinate swaps — no float touched**. Arbitrary angles need sin/cos: a genuine third float→int crossing under §7.1, and it **cannot** ride `run::snap` because pad construction must live in the checker's closure (the checker derives obstacles from the board file itself, and `run` is structurally outside its closure per M0 D-005) — a real constraint the M0 crate graph creates and this note surfaces. Proposal: sanction it as a narrow, self-verifying crossing *inside io-kicad*: directional rounding (away/toward center per B.3) **plus `ROT_GUARD_NM = 2` widening** (new tolerance entry; safe direction: grows obstacles / shrinks terminals — conservative both ways) **plus the exact containment post-verification of B.3**, which is what makes it admissible under Law 3: the float only ever *proposes*; an exact test *disposes*. D-entry with this exact argument, flagged for the M1 judge and Dave.

### B.5 Consumed-token scope, errors, misc (per §4.5, briefly)

Version window 20221018–20240108 accepted, else InputError naming the version and nearest supported. Stackup per Appendix G (five numbers for FEAS-1); absent → `defaults` table + `warn_degraded("§4.5")` + report assumption. Layers: copper only, mapped by file ordinal top-down. Nets, footprints/pads (rect|roundrect|circle|oval; others → InputError naming nearest supported), keepout zones + rule areas, Edge.Cuts. Pre-existing segment/via parsed into an `ExistingCopper` list (policy — obstacle vs strip — applied by the pipeline per --respect-existing, not by ingest). Copper *pour* zones are not in §4.5's consumed list: ignored-in-model but preserved-in-file, surfaced via warn_degraded + report note (flagged as an open question below — a pour is real copper and silence sits badly with Law 3, but the spec's scope line is explicit). Netmap YAML: flag exists (M0); M1 ships the default-class WARNING path only; YAML parsing lands with the clearance table consumer (M2/M3) — recorded, not forgotten (D-050).

**InputError shape** (matches M0 taxonomy): `{path, byte_offset, line, col, excerpt: [String; 2] (offending line + next, caret column), token, nearest_supported}`. Every ingest error carries all fields; `t_input_error_excerpt` asserts them.

### B.6 The io seams for DSN/SES, Gerber X2, Excellon, Eagle (interfaces only, D-050)

Frozen at M1 in `ceiling-formats` (stubs return Unknown per M0 stub policy):

```rust
pub enum Dialect { KicadPcb, SpecctraDsn, EagleBrd }                 // ingest side
pub trait BoardSource { fn dialect(&self) -> Dialect;
    fn ingest(&self, bytes: &[u8], path: &Path) -> Result<Outcome<Ingested>, Fail>; }
pub struct Ingested { pub board: Board, pub nets: Vec<Net>,
    pub existing: ExistingCopper, pub notes: Vec<IngestNote> }       // NO ast field — pass-through is KiCad-only
pub trait BoardSink   { fn emit_board(&self, board: &Board, nets: &[Net], out: &Path) -> Result<(), Fail> }   // DSN export for FreeRouting (Part IX)
pub trait RoutedSink  { fn emit(&self, board: &Board, routing: &Routing, out: &Path) -> Result<(), Fail> }    // SES, Gerber X2, Excellon
```

Per D-026: every non-KiCad ingest emits the canonical KiCad snapshot as board-of-record — which requires a `write_canonical_kicad(board, nets) -> Vec<u8>` **canonical writer, distinct from the pass-through emitter** (deterministic full serialization, no raw buffer). Its signature is frozen at M1; implementation lands with the first non-KiCad format. Per-dialect InputError discipline and T-INGEST-MINI/T-ROUNDTRIP-style tests are owed by each format at its milestone (SES round-trip = re-ingest our own SES; Gerber/Excellon are emit-only, verified by golden-file + external-tool checks at M8).

### B.7 mini.kicad_pcb + module-2 test list (write-before-implement)

**Fixture content pinned**: version 20240108; 10×10 mm gr_rect outline at a deliberately non-centered origin (e.g. (100, 100) mm — exercises the centering translation); 2 copper layers with Appendix-G-shaped stackup (0.035 mm copper ×2, 0.8 mm core εr 4.5); nets 0/""(unconnected), 1 "N1", 2 "N2"; one footprint, 4 pads — one each of rect, roundrect (at −1.75 0.25 **90** — the Appendix-G rotation-order pin), circle, oval, two pads per net; one keepout zone rectangle on F.Cu; one `gr_text` with UTF-8 content ("Ω µm") as a preservation canary. Committed **as a raw string in the test file** (§6.2 letter — repo self-contained from commit one); a `mini_hostile` sibling string adds an unknown token `(x_future (a 1))`, mixed CRLF line endings, and a BOM — KiCad-invalid on purpose, round-trip-only. Clean mini must load in real KiCad (product credibility; verified manually once, noted in the test comment).

Tests: **T-INGEST-MINI** (`t_ingest_mini`): typed equality of the full parsed structure against hand-written expected literals — stackup five numbers, layer mapping, pad centers/rotations (rotation order pinned), pad obstacle AND terminal polygons (both directions of B.3, exact-verified), keepout, outline rings + orientation, centering offset. **T-ROUNDTRIP** (`t_roundtrip`): parse→emit with empty routing byte-identical for mini AND mini_hostile (CRLF/BOM/unknown-token survival); with a synthetic routing, diff = insertion only; re-ingest of emitted file succeeds and re-parses the appended primitives. **T-INGEST-FUZZ** (`t_ingest_fuzz`, proptest): random token/subtree deletion from mini never panics — always InputError or success; plus byte-level mutations (truncation, paren imbalance, garbage bytes, >6-decimal numbers, coordinates beyond span cap, depth bombs) — same guarantee, and InputError always carries offset+excerpt. Supporting: `t_outline_chain` (gap ≤ tol chained; gap > tol → InputError with coordinates; degree-3; hole ring orientation; determinism of cluster snap), `t_pad_containment` (1000 random pads × both direction rules, exact verification; rotated 90° exact path; arbitrary-angle ROT_GUARD path), `t_input_error_excerpt`, `t_version_gate`, api_freeze additions for the E.1/E.2 rows landing real at M1.

---

## Part C — Appendix E ↔ M0 naming map (M1-owned rows)

Per M0 D-038 (verbatim modulo Rust casing; fixed type map). Signatures freeze at M1 close.

| Appendix E | Rust (M1) | Note |
|---|---|---|
| `orient(a,b,c) -> int` | `orient(a: Pt, b: Pt, c: Pt) -> i8` | −1/0/+1 |
| `in_circle(a,b,c,d) -> int` | `in_circle(a: Pt, b: Pt, c: Pt, d: Pt) -> i8` | pure i128 under D-041 (i256 fallback recorded) |
| `dist2_pp -> int` | `dist2_pp(a: Pt, b: Pt) -> Nm2` | exact |
| `dist2_ps -> int` | `dist2_ps(p: Pt, s: &Seg) -> Nm2` **+ `dist2_ps_cmp(p, s, rhs: Nm2) -> Ordering`** | floor semantics + primary cmp API (D-042) |
| `dist2_ss -> int` | `dist2_ss(s1: &Seg, s2: &Seg) -> Nm2` + cmp | ditto |
| `seg_intersects -> IntersectKind` | `seg_intersects(..) -> IntersectKind` | + OVERLAP variant (D-043) |
| `tangent_feasible -> bool` | same, + internal `tangent_class` | Kissing surfaced |
| `tangent_geometry -> TangentChord` | `TangentChord { t2: Nm2, chord: Enc, p_float: .., err: .. }` | exact t² anchor |
| `polyline_length_enclosure -> (lo, hi)` | `length_enclosure(pl: &Polyline) -> Enc` | Enc per D-014/D-038 |
| `io/kicad.parse -> BoardBundle` | `parse(bytes: &[u8], path: &Path) -> Result<BoardBundle, Fail>` | `BoardBundle { board, nets, ast: PassThrough, provenance }` |
| `io/kicad.emit(bundle, routing, out)` | same shape | insertion-point emission (B.1) |

---

## Part D — Records slate, dependencies, open questions

### D-entries proposed (continuing M0's D-001..D-040)

- **D-041** COORD_ABS_MAX_NM → 2²⁹ + centering translation; amends D-015's guard; full i128 exactness incl. in_circle; i256 fallback pre-recorded. *(The load-bearing one.)*
- **D-042** dist2 floor semantics + cmp-first API; ≥-direction lemma; ≤-direction fenced.
- **D-043** IntersectKind + OVERLAP (Appendix E additive deviation).
- **D-044** Enclosure policy: std next_up/next_down (toolchain ≥ 1.86) + bit-twiddling differential reference; exact-integer sqrt enclosures; ENC_ATAN2_ULP = 4 tolerance entry with oracle-validated headroom canary.
- **D-045** in_circle width confirmation (fulfils D-015's confirm-at-M1 clause; resolves to pure-i128 under D-041, else two-limb i256).
- **D-046** Pass-through AST = span-tree over immutable bytes; insertion-point emission.
- **D-047** Third sanctioned float→int crossing: pad-rotation directional rounding in the checker closure, admissible via ROT_GUARD_NM + exact containment post-verification (Law-3 review requested).
- **D-048** Outline arcs → inscribed polygonization at TOL_SAG_NM in the internal model; file content untouched.
- **D-049** Exact decimal mm→nm parse; non-representable consumed values → InputError with quantize hint.
- **D-050** `ceiling-formats` seam traits frozen (BoardSource/BoardSink/RoutedSink + canonical-writer signature); netmap YAML deferred to its consumer's milestone.
- **D-051** `ceiling-testkit` dev-only crate for proptest strategies + oracles (Part-XII strategies.py remap).
- **D-052** Dev-oracle deps: num-rational (+existing num-bigint), astro-float; rug/malachite rejected (MSVC / LGPL).
- **D-053** Provenance sidecar file, not in-file comment (kicad_pcb grammar has no comments; KiCad re-readability is a product gate).

New tolerance entries (all with clause + safe-direction lines per M0 gate): `ENC_ATAN2_ULP = 4`, `ROT_GUARD_NM = 2`, `SEXPR_DEPTH_MAX = 64`, revised `COORD_ABS_MAX_NM = 2²⁹`.

### Explicit dependencies on M0 outcomes

1. **D-015's 2⁴⁰ guard must be amended** (one constant + D-entry). If M0 shipped code assuming i256-for-in_circle, that code is deleted, not extended.
2. **Toolchain pin ≥ 1.86** (next_up/next_down). If the shipped pin is lower, the bit-twiddling reference impls become primary (one cfg).
3. `Enc`, `Nm/Nm2`, taxonomy, deps-gate, testkit-crate addition all assume the M0 synthesized shapes; a divergent M0 build changes mechanics, not design.
4. io-kicad sits in the checker closure (D-005/D-006) — B.4's crossing argument depends on that placement staying.

### Line-count note

§6.1 ~700 / §6.2 ~900 lines are Python-era budgets; Rust with match-exhaustive error handling runs ~1.3–1.5×. Part VI allows +50% before a D-entry; expected to fit, tracked at gate close.

### DRIFT-WATCH (what I was tempted to fudge)

- Tempted to keep D-015's 2⁴⁰ and quietly use i256 "only where needed" — that hides the fact that dist2_ps/ss were never i128-exact at 2⁴⁰. Wrote the table instead.
- Tempted to make T-ENCLOSURE's oracle the 10⁶-sample numeric length alone (the directive's literal words) — a sampled length can't certify a bracket; kept the sample *and* added the high-precision oracle.
- Tempted to classify collinear overlap as CROSS to keep the frozen three-variant enum — would silently conflate two degeneracies with opposite consumer semantics.
- Tempted to put provenance in-file per the directive's letter, knowing KiCad would choke — deviation recorded instead (D-053).

### Open questions (for the judge/Dave — batched per §0.4)

1. **D-041 vs D-015**: confirm the 2²⁹ cap + centering amendment (analysis above); the i256 alternative is fully recorded if 2⁴⁰ absolute range is wanted for some reason I can't see.
2. **D-043 OVERLAP variant** deviates from Appendix E's three-value IntersectKind — confirm the additive deviation.
3. **D-047 third crossing** needs an explicit Law-3 sign-off (the directive requires review for any crossing beyond the two sanctioned ones).
4. **Copper pour zones**: §4.5 excludes them from the consumed set; ignored-but-preserved with a WARNING is spec-conformant yet a pour is real copper — upgrade to conservative obstacle (cheap: reuses keepout path) or keep spec letter?
5. **KiCad 9** (version ≥ 20241229) is outside the directive's accepted window and will be InputError'd — acceptable for the commercial product at v1, or widen the window at M8?
6. **Pad rotation semantics quirk**: Appendix G pins the rotation order, but real KiCad files store pad angles with the footprint rotation folded in; T-INGEST-MINI pins the directive's reading — a one-off cross-check against a KiCad-generated rotated-footprint board is scheduled at implementation time (Q20 procedure if they disagree).
7. **mini "as a string in the test file"** vs fixtures-crate data + include_str!: proposal follows the letter (string in test) with an optional meta-test equating it to a fixtures copy if the GUI/demos want the file on disk.
