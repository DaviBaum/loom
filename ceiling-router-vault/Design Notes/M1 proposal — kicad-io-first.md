# M1 proposal — kicad-io-first

#M1 #law-numerics #law-traceability #law-stopping

Date: 2026-07-11. Role: one of three INDEPENDENT M1 designers. Lens: **module 2 owned deeply** (tokenizer, byte-fidelity AST, dialect versioning, Appendix G extraction contract, emission + provenance, multi-format seams); module 1 settled at interface + decision level. DESIGN ONLY — no repo mutation; implementation starts after the M0 gate is green.

Sources read IN FULL: `C:\Users\Davi\loom\ceiling-router-implementation-prompt.txt` (all 462 lines, 4 paged reads), `launch-prompt.txt` (Dave's overrides, STEP 2), [[Home]], [[Reference/Agent Protocol]], [[Sessions/2026-07-11 Campaign kickoff]], [[Design Notes/M0 skeleton design (SYNTHESIZED)]]. The other two M1 proposals were deliberately NOT read.

## 0. M1 scope and gates

Modules 1–2 complete (directive §6.1, §6.2 + §4.5 + Appendix G; Part XI M1). Gates: **T-EXACT-ORIENT, T-EXACT-DIST, T-ENCLOSURE, T-INGEST-MINI, T-ROUNDTRIP, T-INGEST-FUZZ** green; `mini.kicad_pcb` committed as a string in the test file. Plus the M0-scheduled M1 spike: highs-crate MSVC build + Farkas-ray API probe (G-HIGHS-RAY, D-016) — independent task, zero coupling to modules 1–2, can run any time inside M1.

### 0.1 Dependencies on M0 outcomes (explicit; the M0 build may still be in flight)

This design slots into the SYNTHESIZED note's facts and breaks if they move:

1. Crates `ceiling-core` (`geom/exact/tolerances/ids/error/model`) and `ceiling-io-kicad` (`kicad/defaults`) exist; both are in the checker-visible substrate; `ceiling-run` (snap/seed/log/artifacts) is NOT in the checker closure.
2. `Nm(i64)`, `Nm2(i128)`, `Enc{lo,hi}`, no float→geometry constructor outside `run::snap` (D-013).
3. `COORD_ABS_MAX_NM = Nm(1<<40)` ingest guard (D-015) — all my overflow proofs assume it.
4. Toolchain floor **1.86** (D-033) — `f64::next_up/next_down` stable; D-014 (in-repo `Enc`, no interval crates).
5. Error taxonomy shapes `Fail{Input, ModelBoundary, OpenProblem, Internal}` + `Outcome::Unknown` (D-008).
6. `.gitattributes` marks `*.kicad_pcb -text` (D-036) — round-trip byte fidelity never fights git.
7. deps.toml whitelist gate (D-006): io-kicad row is `internal {core}`, external `{}` or `{thiserror}` only.
8. D-numbering: M0 consumed D-001..D-040. My new entries are lettered **D-M1-a..k** here; the M1 judge assigns final numbers (three independent designers must not collide).

If the M0 build diverges from any of these, remap mechanically and record the delta in the M1 session note.

---

## PART A — Module 1: exact kernel (`ceiling-core::exact`, `::geom`) — interface level, decisions settled

### A.1 Licensing restated (§0.3)

§6.1: every predicate/measure that feasibility, certificates, or the checker depend on is exact over int-nm inputs; **no epsilon appears in this module** — predicates are exact or they are not in this module. §7.1's exact/float map: orientation, in-circle, distances-squared, seg intersection classification, tangent-chord feasibility are exact-side; arc lengths/wrap angles are float-side **with enclosures**. Law 3 (honest numerics) is the wall this module builds.

### A.2 Magnitude analysis (the overflow-safety proof, to be shipped as a module doc comment)

With `|coord| ≤ 2^40` nm (D-015 guard, ~1.1 km — generous for PCBs):

| Quantity | Bound | Fits |
|---|---|---|
| coordinate difference | 2^41 | i64 |
| product of two diffs | 2^82 | i128 |
| `orient` = cross of diffs | 2^83 | **i128** ✓ |
| `dist2_pp` = dx²+dy² | 2^83 | **i128** (`Nm2`) ✓ |
| `tangent_feasible`: d² vs (r1∓r2)² | 2^83 vs 2^82 | **i128** ✓ |
| `dist2_ps` numerator cross² | 2^166 | **I256** |
| QNm2 cross-multiply num×den | 2^166·2^83 = 2^249 | **I256** (< 2^255) ✓ |
| `in_circle` 3×3 lifted det | 3·2^166 < 2^168 | **I256** ✓ |

**D-M1-a — I256 is total, not a fallback.** Confirming D-015's direction: hand-rolled signed 256-bit integer (4×u64 limbs, or `{hi:i128, lo:u128}` two-limb — implementer's choice, same tests) with add/sub/cmp and widening i128×i128→I256 multiply, in `core::exact::i256` (private). Because the coordinate guard makes 2^249 a static bound, there is **no dynamic big-int path at runtime** — `num-bigint` is a dev-dependency oracle only. Rationale vs. runtime bigint: no allocation in the hottest predicates, no new runtime dep in the checker's closure, and the bound is provable. Overflow is asserted structurally: debug_assert on limb carries plus a proptest at the coordinate extremes.

**D-M1-b — exact rational distances.** True point–segment and segment–segment squared distances are rational (`cross²/len2`), not integers. Appendix E's Python `dist2_ps(...) -> int` cannot be honored literally without silent rounding — which Law 3 forbids. Rust signatures (recorded in `docs/design/api-map.md` as an Appendix-E deviation, per D-038 signatures freeze at owning milestone = now):

```rust
pub struct QNm2 { num: I256, den: i128 }   // den > 0 invariant; NOT reduced (no gcd needed for compare)
impl QNm2 { pub fn cmp_nm2(&self, q: Nm2) -> Ordering;  // num vs q·den in I256, exact
            pub fn cmp(&self, other: &QNm2) -> Ordering } // cross-multiply in I256, exact
pub fn orient(a: Pt, b: Pt, c: Pt) -> Sign            // Sign { Neg, Zero, Pos }; CCW=Pos
pub fn in_circle(a: Pt, b: Pt, c: Pt, d: Pt) -> Sign  // sign convention pinned: abc CCW ⇒ Pos = d strictly inside; doc states the orientation-flip caveat
pub fn dist2_pp(a: Pt, b: Pt) -> Nm2                  // exact int
pub fn dist2_ps(p: Pt, s: Seg) -> QNm2                // exact rational
pub fn dist2_ss(s1: Seg, s2: Seg) -> QNm2             // 0 if intersecting, else min of 4 point–seg
pub fn seg_intersects(s1: Seg, s2: Seg) -> IntersectKind // Disjoint | Touch | Cross
pub fn tangent_feasible(c1: Pt, r1: Nm, c2: Pt, r2: Nm, internal: bool) -> bool // d² > (r1∓r2)², i128
pub fn tangent_geometry(c1: Pt, r1: Nm, c2: Pt, r2: Nm, internal: bool) -> Option<TangentChord>
pub struct TangentChord { p1: (Enc, Enc), p2: (Enc, Enc), len: Enc } // float geometry + error bound, per §6.1
pub fn length_enclosure(pl: &Polyline) -> Enc
```

`IntersectKind` classification pinned: `Cross` = interiors cross transversally (orient signs strictly opposite on both sides); `Touch` = any other non-disjoint contact **including collinear overlap and endpoint contact**; consumers (outline simplicity check) treat shared-ring-endpoint Touch as legal, everything else non-Disjoint as a defect. Exhaustively unit-tested on the 9-case matrix.

### A.3 Enclosures (T-ENCLOSURE) — the nextafter decision

The task flags "Rust 1.84 lacks stable next_up/next_down". **Moot by D-033/D-014**: the toolchain floor is 1.86, where `f64::next_up/next_down` are stable std; current stable (2026-07) is far past it. **Decision: use std; no crate, no bit-twiddling.** Pre-recorded fallback if the pin ever drops below 1.86: a ~15-line bit-twiddling `nextafter` (sign-magnitude increment, handling ±0/subnormals/inf/NaN) with the same test battery — recorded so nobody reaches for an interval crate (Q29 rejects them; D-014).

`Enc` op policy (sound, simple, slightly loose — looseness only widens reported gaps, never validity):
- add/sub/mul: compute in round-to-nearest, then bump `lo = next_down(lo)`, `hi = next_up(hi)` — outward past the correctly-rounded result, hence containing the true value.
- `sqrt`: IEEE-correctly-rounded ⇒ one bump each way brackets.
- `i128 → f64` conversion (for chord dist2): Rust `as` is round-to-nearest ⇒ bump brackets.
- **atan2 (arc sweep angles) is NOT correctly rounded.** Decision: library `f64::atan2` on the exact int deltas of the authoritative arc endpoints, fenced outward by `TRANS_ULP_GUARD = 4` ulps, constant living in `core::tolerances` with the mandatory `Consumed by: §6.1 length_enclosure / Safe direction: widens enclosures only — costs get looser, feasibility untouched (§7.1: lengths are float-side)` doc lines. Labeled **PROVISIONAL** (platform libm error for atan2 is believed < 1 ulp; 4 is margin, not proof). This mirrors the Python directive's own `math.nextafter` fences around library transcendentals (§6.1) — the spec itself accepts fenced-library atan2.
- `polyline_length_enclosure` = Σ Enc(chord sqrt terms) + Σ Enc(r)·Enc(sweep), interval sums.

Arc sweep from `Arc` per §4.1: endpoints are authoritative `Pt`s, angles derived/cached, ccw flag stored; sweep = normalized angular difference in [0, 2π) direction-aware.

### A.4 Rational ground truth for adversarial tests (dev-dependency decision)

**D-M1-c**: dev-deps `num-bigint` (already slated by D-015) **plus `num-rational`** (`BigRational`) — the Rust `Fraction` remap (D-001 spirit). Oracles, test-only: orient/in_circle via BigInt determinants; dist2 via BigRational; enclosure-fence validation for atan2 via a **hand-rolled rational arctan Taylor series with explicit remainder bound (~80 lines, test-only, in the testkit crate)** — no arbitrary-precision-float dependency needed. Rejected: `rug`/MPFR (GMP on MSVC — build pain, D-016's cautionary tale), `astro-float` (new dep for what 80 lines of already-owned BigRational machinery does).

**D-M1-d — testkit crate.** §8.4 wants strategies committed under `tests/strategies.py`; Rust cfg(test) code cannot be shared across crates. Add workspace member `ceiling-testkit` (dev-dependency only; never in any runtime closure; deps.toml row `internal {core}`, external `{proptest, num-bigint, num-rational}`): proptest strategies, oracles, the mini-fixture re-export. deps gate must distinguish dev-deps from normal deps (xtask change, one line of cargo_metadata filtering — flag to the M0/M1 builder).

### A.5 Module 1 test list (written before implementation, §0.3)

- **t_exact_orient (T-EXACT-ORIENT)**: 10k adversarial near-degenerate triples vs BigInt oracle. Strategy `arb_near_collinear`: (i) the spec's micro-fixture verbatim — `(0,0), (1e9,1e9), (2e9, 2e9±1)` and the exact-collinear middle case = 0; (ii) Shewchuk's near-collinear scan adapted to int nm: collinear triple `(0,0),(2^a,2^a),(2^(a+1), 2^(a+1)+δ)` for a ∈ {20..40}, δ ∈ {−2,−1,0,1,2}; (iii) random integer lines `p + t·d` with ±1-nm perturbation of one coordinate; (iv) coordinate-extreme triples at ±COORD_ABS_MAX (overflow stress); (v) uniform random. Assert sign equality with oracle on all.
- **t_exact_dist (T-EXACT-DIST)**: random + adversarial vs BigRational oracle: projection parameter near 0/1 (closest point ≈ endpoint), near-tangent point–segment (dist² within ±2 of a threshold), nearly-parallel and collinear-overlapping segment pairs, degenerate zero-length segments. Also QNm2 laws: `cmp` total order (proptest transitivity sample), `cmp_nm2` consistency with BigRational.
- **t_in_circle**: cocircular quadruples from Pythagorean parametrization of integer circles, ±1-nm perturbed (sign must match oracle); orientation-flip convention test; I256 unit tests (carries, sign, widening mul edge cases: ±2^127-adjacent operands).
- **t_seg_intersects**: exhaustive 9-configuration matrix (proper cross, T-touch, endpoint-endpoint, collinear overlap, collinear disjoint, parallel disjoint, shared endpoint, containment-collinear, generic disjoint) + proptest consistency with orient-sign reconstruction.
- **t_tangent**: exact kissing boundary — construct d² == (r1+r2)² exactly (3-4-5 scaled families) and assert `tangent_feasible` flips exactly there (both internal/external); `tangent_geometry` enclosures contain BigRational-computed tangent points.
- **t_enclosure (T-ENCLOSURE)**: random polylines (segs + arcs), interval brackets a 1e6-sample numeric length (spec's letter); adversarial arcs: near-full-circle, sweep < 1e-9 rad, r near COORD_ABS_MAX; atan2-fence property vs the rational-arctan oracle on 10k random int deltas (`|atan2_libm − atan2_oracle| ≤ 4 ulp` — this test FAILING is how we'd learn the PROVISIONAL guard is wrong, which is the honest design).
- Proptest regression files (`proptest-regressions/`) are committed — hypothesis-shrinking-as-regression-generator per §8.4, remapped.

Traceability: every function doc carries `Implements: §6.1 / §7.1`; matrix rows T-EXACT-\*, T-ENCLOSURE flip planned→landed.

---

## PART B — Module 2: KiCad ingest/emission (`ceiling-io-kicad`) — owned deeply

### B.1 Licensing restated

§4.5 pins scope exactly (consumed-token list is exhaustive; everything else passes through). §6.2: hand-rolled recursive tokenizer; **everything unrecognized preserved verbatim; the emitted file is the input file plus appended segments/vias plus a provenance comment block — never a rewrite**; outline chaining at TOL_OUTLINE_NM; pad obstacles must CONTAIN the true pad; every InputError carries file offset + two-line excerpt. Appendix G is the extraction contract by example. T-ROUNDTRIP asserts the emitted-file diff touches only appended content. §3.3: InputError channel; R6-RISK: dialect drift countered by version pinning + pass-through.

### B.2 The byte-fidelity representation (the load-bearing decision)

**D-M1-e — spans-over-bytes AST + edit-plan emission.** The AST is a lossless span tree over the original bytes; emission is a **splice of the original byte buffer**, never a re-serialization:

```rust
pub struct PassthroughDoc {
    bytes: Arc<[u8]>,            // the file, verbatim, BOM and all
    root: SExpr,                 // span tree
    insert_at: usize,            // byte offset of root list's closing ')'
    eol: EolStyle,               // Lf | CrLf — detected, used ONLY for appended text
}
pub struct SExpr { kind: SExprKind, span: Span }        // Span = (u32 start, u32 end) into bytes
pub enum SExprKind { List(Vec<SExpr>), Atom(AtomKind) } // Atom: Bare | Quoted (raw span kept; decoded value computed on demand for CONSUMED atoms only)
pub struct EditPlan { insertions: Vec<(usize, Vec<u8>)>, excisions: Vec<Span> } // sorted, non-overlapping
```

Why this shape and not a decode-then-reprint AST: byte identity of the untouched region becomes **unconditional and structural** — encoding, CRLF, BOM, weird whitespace, unknown tokens, non-UTF8 bytes inside strings are all preserved because they are never decoded on the pass-through path. T-ROUNDTRIP's hard clause ("diff touches only appended…") holds by construction, not by test luck. Decoding (UTF-8 validation, escape processing, number parsing) happens **only for consumed tokens**, where failure is an InputError with the token's span.

- Default plan: one insertion at `insert_at` (inside the `(kicad_pcb …)` root, before its closing paren) — appended `(segment …)`/`(via …)` lines + provenance block, indented two spaces, using the detected `eol`.
- `--respect-existing` off (§4.5 "strip with WARNING"): stripping is an **excision of the exact spans** of the affected `(segment …)`/`(via …)` nodes (plus their leading whitespace run) — the one sanctioned deviation from pure-append, forced by §4.5 itself; every other byte is verbatim. Recorded inside D-M1-e; T-ROUNDTRIP tests both modes.
- Parser: recursive descent with `MAX_SEXPR_DEPTH = 200` → InputError (fuzz depth-bombs cannot smash the stack); tokenizer is a single-pass state machine (ws / `(` / `)` / quoted-with-backslash-escapes / bare-atom), every token carrying its span — the "60-line tokenizer" of §6.2 in spirit (Rust will run longer; see B.9 budgets).
- Root must be a `(kicad_pcb …)` list → else InputError ("nearest supported alternative: kicad_pcb v20221018–20240108; got <token>").

### B.3 Numbers, units, exactness at the boundary

**D-M1-f — exact decimal mm→nm; no floats on the ingest value path.** KiCad coordinates are decimal mm; nm = mm·10^6 is exact for ≤ 6 fractional digits. Parser: sign/int-digits/frac-digits → i128 accumulate → scale by 10^(6−k). More than 6 significant fractional digits → **InputError** ("coordinate finer than 1 nm unsupported"), never silent rounding (no clause authorizes it; Law 3). Scientific notation, hex, inf/nan → InputError. The helper lives in `core` (new tiny module `core::decimal`, additive to M0's module list — checker-visible, shared later by the DSN/Gerber/Excellon parsers whose formats are also decimal-scaled; recorded as part of D-M1-i). Values that must exceed nm resolution semantically (eps_r 4.5, loss_tangent 0.02, roundrect_rratio 0.25) are parsed as exact decimal rationals and converted at their consumption site (eps_r → f64 is float-side per §7.1 — physics fits; rratio → exact radius arithmetic, B.5).

Result: parse → emit of a numeric token we never consumed is byte-identical trivially (pass-through); numeric tokens we DO consume are never re-emitted (emission only appends new text), so no format-preservation problem exists anywhere.

**Ingest coordinate guard**: every parsed coordinate checked |x| ≤ COORD_ABS_MAX_NM → else InputError (D-015's guard, enforced here — this is the wall the Part-A overflow proofs stand on).

### B.4 Dialect versioning

`(version N)`: accepted **20221018 ..= 20240108** per §4.5's letter; anything else → InputError naming the found version and the nearest supported one (R6-RISK). **Conflict noted for the judge/Dave (§0.4 duty)**: §1.3 says "KiCad 7/8/9" but §4.5's version window covers 7/8 only (KiCad 9 boards carry 2025xxxxx). The more specific clause (§4.5) wins per §0.4; extending the window is a one-line D-entry once a KiCad-9 golden sample is validated (pass-through design makes the extension low-risk, but "accept unseen dialect" is exactly R6 drift — do not pre-widen). `Dialect` metadata (`KiCadPcb { version: u32 }`) rides in `BoardBundle.provenance` and is echoed in report.md.

Generated appended syntax (`segment`/`via`/`gr_text`) is stable across the accepted window — asserted per-version in tests by parsing the appended block under both boundary versions.

### B.5 Extraction contract — Appendix G line by line (this is the T-INGEST-MINI spec)

1. **Stackup** `(setup (stackup (layer "F.Cu" (type "copper") (thickness 0.035)) (layer "dielectric 1" (type "core") (thickness 0.8) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02)) (layer "B.Cu" …)))` → copper idx 0/1, t = 35000 nm each; one dielectric h = 800000 nm; eps_r 4.5; loss_tangent parsed + stored, **unused-in-v1** (reserved: loss_db_budget; §6.3.6 discipline is module 3's, but the field must survive ingest). These five numbers are §6.3.3's entire input — T-INGEST-MINI pins all five as typed equality. Absent stackup → `defaults` table (`io-kicad::defaults`, values with provenance comments: 1.6 mm FR4 core eps_r 4.5, 35 µm outer copper — final numbers fixed at implementation with an IPC-reference comment) + `warn_degraded("§4.5 absent-stackup defaults")` + assumption recorded in provenance for the report.
2. **Layers block** `(layers (0 "F.Cu" signal) …)` → copper layers only, **mapped by ordinal** top→bottom (0 = F.Cu … last = B.Cu); full name→id table retained for resolving `(layer …)` references; non-copper names recognized (Edge.Cuts, Cmts.User) but not modeled. Unknown layer name in a consumed context → InputError.
3. **Nets** `(net N "name")` → id + name; net 0 "" = the unconnected net, never routed. `--netmap` YAML → VClass mapping is **deferred to M2** (its consumer is Stage 0; nothing in M1's gates needs it; the hook is a `NetClassMap` parameter defaulting to all-default-class-with-WARNING per §4.5) — recorded in D-M1-i as an explicit intra-scope deferral, not a gap.
4. **Pads** `(footprint "QFN16" (at X Y [ROT]) … (pad "3" smd roundrect (at -1.75 0.25 90) (size 0.25 0.6) (roundrect_rratio 0.25) (layers "F.Cu") (net 5 "N5_DP")))`:
   - **Placement order pinned** (Appendix G: "rotation 90 applied about the footprint origin then the pad offset — order matters"): absolute pad center = `F.at + R(F.rot)·pad.at.xy`; the pad's stored orientation is taken as its absolute orientation (KiCad files store it composed). The mini fixture includes a footprint with `ROT = 90` and an off-origin pad so any order mistake breaks typed equality with hand-computed integers.
   - Rotation arithmetic: exact integer rotation for ROT ∈ {0, 90, 180, 270}; arbitrary angles go through sin/cos **with directed rounding per role** (B.6). Mini uses 90s so its expectations are exact.
   - Each pad yields: **terminal of its own net** (layer set from `(layers …)`, `"*.Cu"` wildcard → all copper) AND **PadObstacle for every foreign net**.
   - Shapes rect | roundrect | circle | oval per §4.5; anything else (custom, trapezoid) → InputError naming the supported set.
5. **Keepouts** `(zone (layer "F.Cu") (keepout (tracks not_allowed) (vias not_allowed)) (polygon (pts …)))` → hard track obstacle on the named layer(s) AND via-placement exclusion for every span touching those layers; polygon points exact-decimal → Pt.
6. **Edge.Cuts** `gr_line | gr_arc | gr_rect` (+ gr_circle → closed ring) → outline assembly (B.7).
7. **Existing copper** `(segment …)/(via …)`: always parsed (spans recorded); policy (`--respect-existing` → obstacles; default → excise + WARNING) applied at model-build, spans feeding the EditPlan.
8. **Everything else** — `(gr_text …)` silkscreen, `(property …)`, unknown exotic tokens — must survive round-trip byte-identical inside the pass-through (T-ROUNDTRIP asserts it; the mini fixture deliberately contains a gr_text and one made-up token `(x_ceiling_unknown 42)`).

### B.6 The CONTAINING-polygon direction rule (pads → geometry), settled

**D-M1-g — dual polygons + directed rounding.** Every rounded pad shape is polygonized at 16-gon arc approximation in **two directions**:

- **Obstacle polygon (foreign nets): must CONTAIN the true pad.** Circumscribed 16-gon: arc of radius R replaced by fan vertices at radius `R/cos(π/16)`, phase-offset π/16 so edges are tangent to the true circle; every computed vertex rounded **outward from the arc center** (ceil on the radial direction, implemented as per-coordinate directed rounding away from center). Enlargement is safe; shrinkage is a bug — the directive's own words go in the code comment.
- **Terminal polygon (own net): must be CONTAINED in the true pad.** Inscribed 16-gon (vertices exactly on the circle), rounded **inward toward the center** — any connection point on/in the terminal polygon is guaranteed on real copper (feeds §6.11.5 aprons and the checker's connectivity test at M6).
- roundrect radius = rratio·min(w,h) computed in exact decimal rationals, rounded **up** for the obstacle polygon, **down** for the terminal polygon. Oval = stadium (two semicircle fans + rectangle), same directions. Circle = full 16-gon both ways. Rect = exact, one polygon.
- **Containment is verified EXACTLY in tests**: for convex containing polygons, `circle ⊂ polygon ⟺ center inside ∧ dist2_ps(center, edge) ≥ R²` for every edge — a QNm2 comparison, exact (module 1 pays off immediately). Property test over random shapes/sizes/rotations.

**D-M1-h — ingest directed rounding is NOT §7.2 snap.** `run::snap` (round-half-even + row re-verification) is the sanctioned crossing for **solver** floats; io-kicad cannot depend on `ceiling-run` (checker closure). Ingest's float→int needs (rotated-pad sin/cos, arc polygonization) are **conservative containment constructions**, licensed by §6.2's direction rule, implemented as private `round_out_from(center)/round_in_toward(center)` helpers in io-kicad with the clause in their doc; the snap-policy lint gets a `LINT-ALLOW(snap-policy): §6.2 direction rule` scoped entry for this one module (the lint's escape mechanism exists for exactly this, D-029). This is not a third exact/float crossing under §7.1: nothing here round-trips solver output into geometry; it is input modeling with a documented safe direction per quantity. Judge should scrutinize this reasoning — it is the proposal's most delicate law call.

### B.7 Outline chaining with TOL_OUTLINE_NM

Collect Edge.Cuts primitives (gr_rect decomposed to 4 lines; gr_circle a ring by itself). Then:

1. **Endpoint clustering**: grid hash with cell = TOL_OUTLINE_NM (1000 nm); candidate pairs from 3×3 neighborhoods; merge iff exact `dist2_pp ≤ TOL²` (int compare). Cluster representative = lexicographically-smallest member Pt (deterministic; **no new coordinates invented** — no centroid averaging).
2. **Degree check**: every cluster must touch exactly 2 primitive endpoints. Degree 1 → open outline → InputError **with the gap coordinates** (§4.5's letter): the unmatched endpoint and its nearest other endpoint + their distance in mm. Degree ≥ 3 → InputError naming the junction coordinates.
3. **Chain into rings**; orient by exact signed area (i128 shoelace, |Σ| ≤ n·2^83 — guard n < 2^40, trivially true): largest-|area| ring = outer, CCW; others = cutout holes, CW (§4.1 Polygon convention).
4. **Arcs in the outline** (gr_arc start/mid/end): polygonized at ingest at sagitta ≤ TOL_SAG_NM with **directed rounding per ring role** — outer-boundary arcs inward (board shrinks: free space under-approximated, conservative-for-feasibility), hole arcs outward (obstacle grows). Same safe-direction doctrine as pads; documented per §7.3 discipline.
5. **Simplicity**: exact `seg_intersects` over all ring-segment pairs (n small, O(n²) fine); shared-endpoint Touch between ring neighbors legal, anything else → InputError.

### B.8 InputError anatomy + emission & provenance

```rust
InputError { path, byte_offset: usize, line: u32, col: u32,
             excerpt: String,   // exactly two lines: the offending line + the following (previous, if last), each ≤120 chars lossy-UTF8, with a col caret on line one
             nearest_supported: String }
```
Every token span converts to (line, col) by a byte scan; the fuzz gate asserts every InputError has an in-bounds offset and non-empty excerpt.

**Emission** (`emit(bundle, routing, out)`): appended block, in deterministic order (sorted by net id, then primitive order from routing.json):
- `(segment (start …) (end …) (width …) (layer "F.Cu") (net N))` — arcs arrive already discretized at TOL_SAG_NM by module 11 (M5); at M1 the emitter handles Seg primitives + vias, formatting nm→mm as exact trimmed decimals (integer division by 10^6 + fraction digits, no floats).
- `(via (at …) (size …) (drill …) (layers "F.Cu" "B.Cu") (net N))`.
- **Provenance (D-M1-j)**: kicad_pcb has no comment syntax, and KiCad's parser rejects unknown tokens — a literal "comment block" would corrupt the board for its native tool. Decision: (a) **in-file**: one appended `(gr_text "ceiling-router <version> run <run_id> board <hash> appended <k> segments <m> vias" (at <board-corner> 0) (layer "Cmts.User") …)` — the documentation layer is KiCad's own comment idiom, semantically inert for DRC/fab, valid across the version window; (b) **machine-readable sidecar** `<out>.provenance.json` (run_id, source path + blake2b, dialect version, flag echo, appended primitive count, warnings) written via `run::artifacts` conventions by the CLI layer (not by io-kicad, which stays run-free). T-ROUNDTRIP's "diff touches only appended segments/vias/provenance" reads exactly on (a).

### B.9 Multi-format seams (interfaces only — DSN/SES, Gerber X2, Excellon, Eagle .brd)

**D-M1-i — the io seam set** (in `ceiling-formats` as trait definitions + per-dialect stubs returning `Unknown("not implemented: <format>; lands at M<k>")`; io-kicad implements the KiCad rows):

```rust
pub enum Dialect { KiCadPcb{version:u32}, SpecctraDsn, SpecctraSes, GerberX2, Excellon, EagleBrd{version:String} }
pub trait BoardIngest {                    // KiCad (M1), DSN (benchmark milestone), Eagle (M8-adjacent)
    fn dialect(&self) -> Dialect;
    fn sniff(&self, head: &[u8]) -> bool;  // cheap format detection for CLI dispatch
    fn parse(&self, bytes: Arc<[u8]>, path: &Path) -> Result<IngestBundle, Fail>;
}
pub struct IngestBundle { board: Board, nets: Vec<Net>, source: SourceDoc } // SourceDoc: dialect-opaque pass-through payload (KiCad: PassthroughDoc; Eagle: XML byte-span doc; DSN: sexpr byte-span doc — the span-tree design is deliberately reusable for both s-expr dialects)
pub trait RoutedEmit { fn emit(&self, bundle: &IngestBundle, routing: &Routing, out: &Path) -> Result<(), Fail>; } // KiCad append-splice (M1); SES = fresh session doc derived from the DSN SourceDoc (emission is NOT symmetric with ingest — SES is not an edited DSN)
pub trait Export { fn export(&self, board: &Board, routing: &Routing, out_dir: &Path) -> Result<(), Fail>; } // source-free: Gerber X2 + Excellon (need no SourceDoc, only the model)
```

Shared substrate the later formats will lean on, landed at M1: `core::decimal` (exact scaled-decimal → nm — DSN `(resolution/unit)`, Gerber FS/MO, Excellon INCH/METRIC all reduce to it), the span-tree tokenizer core (parameterized over the atom syntax; DSN is an s-expr cousin), and the InputError anatomy (per-dialect, same shape, per D-002). Per D-026, non-KiCad ingest will emit the canonical-KiCad-snapshot board-of-record; the generator `kicad_snapshot(board, nets) -> Vec<u8>` is a **reserved signature** in io-kicad at M1 (unimplemented: the fixture generators of M2+ will force its birth; it is a model→text writer, unrelated to pass-through emission).

Nothing beyond trait/stub/`core::decimal` is implemented at M1 — interfaces only, per the milestone.

### B.10 The mini fixture (committed as a string in the test file, §6.2)

`const MINI_KICAD_PCB: &str = r##"…"##;` in `crates/io-kicad/tests/t_ingest_mini.rs`, re-exported through testkit; ALSO written to `crates/fixtures/data/mini.kicad_pcb` with a meta-test asserting file bytes == embedded string (M0's embedded==committed pattern; the repo is self-contained from the test file alone, and the on-disk copy is human-openable in KiCad). Required content (exact text authored at implementation; assertions fixed now):

- `(version 20240108)`, `(general (thickness 1.6))`, layers block (0 F.Cu, 31 B.Cu, Edge.Cuts, Cmts.User, F.SilkS);
- Appendix-G-shaped stackup (35 µm / 0.8 mm FR4 eps 4.5 loss_tangent 0.02 / 35 µm);
- nets 0 "", 1 "N1", 2 "N2";
- 10×10 mm outline as gr_lines (NOT gr_rect, so chaining is exercised) with endpoints deliberately mismatched by ≤ 1 µm at one corner (exercises TOL_OUTLINE_NM snap);
- two footprints, 4 pads total: one footprint `(at 3 3 90)` with an off-origin roundrect pad (rotation-order pin) + a circle pad; one footprint with an oval pad + a rect pad; nets 1/2 assigned so both terminal and foreign-obstacle extraction are visible;
- one keepout zone on F.Cu (tracks + vias not_allowed);
- one `(gr_text "hello" …)` on F.SilkS and one unknown token `(x_ceiling_unknown 42)` — pass-through witnesses.

T-INGEST-MINI asserts **typed object equality against a hand-written expected structure** (§6.2's letter): every stackup number, layer map, net table, all four pads' obstacle+terminal polygons as exact int vertex lists (hand-computed — 90° rotations keep them exact), keepout polygon + via exclusion, outline rings with the snapped corner's representative vertex.

### B.11 Module 2 test list (before implementation, §0.3)

- **t_ingest_mini (T-INGEST-MINI)** — B.10.
- **t_roundtrip (T-ROUNDTRIP)** — (i) parse mini → emit with empty routing + no provenance → **byte-identical**; (ii) emit with 2 segments + 1 via + provenance → re-ingest succeeds, extracted Board == original Board, and the byte diff is exactly one insertion before the root close (structural diff assert, not just substring); (iii) CRLF variant, BOM+CRLF variant, mixed-eol variant of mini → same guarantees (the environment's #1 hazard, killed here); (iv) a variant fixture with pre-existing `(segment)`/`(via)`: `--respect-existing` → byte-identical modulo insertion; strip mode → diff = insertion + exactly the recorded excised spans. Full clause "re-ingest and re-run the checker" activates at M6 when the checker exists — **explicit dependency recorded**; at M1 the re-ingest-equality half stands in, and the test body carries a `// M6: add checker re-run` marker tracked in the traceability matrix.
- **t_ingest_fuzz (T-INGEST-FUZZ)** — proptest: (a) random deletion of k tokens from mini (strategy `arb_token_deletion`): never panics, always InputError or success (§6.2's letter — success is legal: deleting `(net 2 …)` still parses); (b) random byte mutations and truncations of the raw bytes; (c) nesting depth bomb → InputError at MAX_SEXPR_DEPTH, no stack overflow; (d) non-UTF8 bytes injected into consumed strings → InputError, into pass-through regions → success + byte-fidelity; (e) every InputError produced has in-bounds offset + two-line excerpt + nonempty nearest_supported.
- **t_outline_chain** — gap > 1000 nm → InputError with gap coordinates; gap ≤ 1000 nm → chained with representative-vertex rule; degree-3 junction → InputError; two-ring board (cutout) orientation CCW/CW; gr_arc polygonization direction (outer inward / hole outward) asserted by exact containment sampling; simplicity violation (figure-eight) → InputError.
- **t_decimal_exact** — mm↔nm exact round-trip incl. negatives and bare integers; 7 fractional digits → InputError; scientific notation → InputError; COORD_ABS_MAX guard → InputError.
- **t_pad_direction** — the B.6 exact-containment property battery over random shapes/sizes/rratios/rotations (obstacle ⊇ true pad ⊇ terminal, via QNm2 edge-distance checks; arbitrary rotations included — the directed-rounding path).
- **t_version_gate** — 20221017 and 20250101 → InputError naming version + nearest supported; both window endpoints accepted.
- **t_emit_format** — nm→mm formatting exact + trimmed + deterministic; appended block reparses under both window-endpoint versions; provenance gr_text lands on Cmts.User.
- **t_respect_existing** — policy matrix incl. WARNING emission via `warn_degraded` with the authorizing clause string `"§4.5"`.
- Strategies committed in testkit: `arb_pt_nm`, `arb_near_collinear`, `arb_seg_pair_adversarial`, `arb_pad_spec`, `arb_token_deletion`, `arb_byte_mutation`.

### B.12 Failure modes enumerated (module 2)

(1) Byte-infidelity via accidental re-serialization — killed structurally (B.2: emission never serializes old content). (2) CRLF/BOM munging — killed by bytes-not-text design + D-036 gitattributes + explicit test variants. (3) Precision loss mm→nm — killed by exact decimal path + InputError on overflow of resolution. (4) Rotation-order mistake — pinned by mini's rotated footprint. (5) Direction-rule inversion (pad shrinks) — exact containment property test. (6) Panic on hostile input — fuzz gate + depth cap + no-panic clippy denies (M0). (7) Dialect drift (KiCad 9) — version gate + the reported §1.3/§4.5 conflict. (8) Outline bridged across a real gap — tolerance errs to InputError, never bridges beyond 1 µm. (9) Stripped-copper spans corrupting fidelity — EditPlan excisions tested byte-exactly. (10) io-kicad silently growing deps (checker closure!) — deps.toml row `{core}` internal, external none-or-thiserror; the gate enforces it.

---

## PART C — Milestone mechanics

- **Gate mapping** (T-\* bijection, D-030): T-EXACT-ORIENT→`t_exact_orient`, T-EXACT-DIST→`t_exact_dist`, T-ENCLOSURE→`t_enclosure`, T-INGEST-MINI→`t_ingest_mini`, T-ROUNDTRIP→`t_roundtrip`, T-INGEST-FUZZ→`t_ingest_fuzz`; traceability.md rows flip to landed; each function carries its `Implements:` clause.
- **Coverage ratchet**: `io-kicad` and `fixtures` flip `pending="M1"` → `enforced=85` at M1 close (core already enforced); testkit listed `exempt="test tooling"`.
- **Line budgets**: §6.1 ~700 / §6.2 ~900 are Python-calibrated; Rust with match-arms + doc discipline will exceed. Pre-record the §Part-VI justification entry (budgets exceeded >50% ⇒ D-entry) with actual counts at M1 close rather than gaming density.
- **highs spike** (G-HIGHS-RAY): build highs on MSVC, probe Farkas-ray extraction API; outcome recorded in the gap note either way; no coupling to modules 1–2.
- **Build order**: I256 + QNm2 → predicates + oracles/tests → Enc + enclosure → tokenizer/AST → extraction (stackup→layers→nets→outline→pads→keepouts) → emission/EditPlan → mini fixture + gates → fuzz hardening → coverage/traceability close.

## D-entry slate (final numbers assigned by the M1 judge)

- **D-M1-a** I256 total (no runtime bigint); num-bigint dev-oracle (confirms D-015).
- **D-M1-b** dist2_ps/dist2_ss return exact rationals (QNm2); Appendix-E `-> int` deviation recorded in api-map.md.
- **D-M1-c** Rational ground truth = num-rational (+num-bigint) dev-deps; rational-arctan test oracle in testkit; rug/astro-float rejected.
- **D-M1-d** `ceiling-testkit` dev-only workspace crate; deps gate learns dev-dep distinction.
- **D-M1-e** Spans-over-bytes pass-through AST + EditPlan splice emission; strip = span excision (the one non-append edit, forced by §4.5).
- **D-M1-f** Exact decimal mm→nm in `core::decimal`; >6 frac digits → InputError; no floats on the ingest value path.
- **D-M1-g** Pad dual polygons: circumscribed-16-gon obstacle (rounded outward) / inscribed terminal (rounded inward); exact containment tests.
- **D-M1-h** Ingest directed rounding ≠ §7.2 snap; scoped LINT-ALLOW; io-kicad stays out of ceiling-run.
- **D-M1-i** Format seams: BoardIngest/RoutedEmit/Export + Dialect enum + SourceDoc; netmap/rules YAML deferred to M2 (explicit).
- **D-M1-j** Provenance = gr_text on Cmts.User (in-file) + sidecar JSON (machine); raw comment block impossible in kicad_pcb.
- **D-M1-k** Enc transcendental policy: std next_up/next_down (floor 1.86; bit-twiddling fallback pre-recorded); TRANS_ULP_GUARD = 4 ulps on atan2, PROVISIONAL, oracle-tested.

## DRIFT-WATCH (what I was tempted to fudge)

1. Tempted to make `dist2_ps` return a rounded int to match Appendix E's letter — refused; silent rounding in an exact-side function is Law-3 drift at the foundation.
2. Tempted to pre-widen the KiCad version window to swallow KiCad 9 "since pass-through makes it safe" — refused; that is R6 drift; reported the §1.3/§4.5 conflict instead.
3. Tempted to average clustered outline endpoints (prettier) — refused; representative-vertex keeps determinism and invents no coordinates.
4. Tempted to call the 4-ulp atan2 fence "safe" instead of PROVISIONAL — it is a belief about libm, not a proof; labeled and oracle-tested.

## Weakest points (pre-audit honesty)

1. **D-M1-h** (ingest directed rounding as a licensed non-§7.2 crossing) is the proposal's most attackable law call; if the judge reads §7.1's "two sanctioned crossings" strictly, the alternative is routing ingest rounding through a core-homed directed-round helper blessed by a D-entry — same code, different homing.
2. The provenance gr_text assumes KiCad tolerates appended gr_text on Cmts.User across 7/8 — near-certain, but should be smoke-tested against a real KiCad (`kicad-cli pcb drc`) the first time one is available (Part IX already requires kicad-cli).
3. TRANS_ULP_GUARD=4 rests on libm quality; the oracle test is the tripwire, but a hostile platform could in principle exceed it — failure mode is a red test, not a wrong enclosure, which is the right way around.
4. T-ROUNDTRIP's checker-re-run clause cannot be literal until M6; the M1 stand-in (re-ingest equality + structural diff) is weaker and is flagged in the matrix.
