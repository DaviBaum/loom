# M1 proposal — test-program-first

#M1 #law-numerics #law-traceability #law-stopping

Date: 2026-07-11. One of three independent M1 designers (lens: the test program owns the design). Sources read in full: the 462-line directive (all pages), `launch-prompt.txt`, [[Home]], [[Reference/Agent Protocol]], [[Design Notes/M0 skeleton design (SYNTHESIZED)]], [[Sessions/2026-07-11 Campaign kickoff]]. Other M1 proposals deliberately NOT read.

**Scope**: Modules 1 (exact kernel, §6.1) and 2 (KiCad ingest/emission, §6.2/§4.5/Appendix G), complete, DESIGN ONLY. Gate: T-EXACT-ORIENT, T-EXACT-DIST, T-ENCLOSURE, T-INGEST-MINI, T-ROUNDTRIP, T-INGEST-FUZZ green; mini fixture committed. Plus the D-016 HiGHS spike (non-gating). Everything below slots into the M0 synthesized crate graph: exact kernel lives in `ceiling-core::{exact,geom}`, ingest in `ceiling-io-kicad`, both inside the checker-visible substrate — **neither may touch `ceiling-run` (snap/seed/log)**; that constraint drives several choices below.

---

## 1. Licensing clauses restated (per §0.3)

- **Law 3 / §7.1**: every predicate and measure that feasibility, certificates, or the checker consume is exact over int nm; no epsilon exists in module 1 ("predicates are exact or they are not in this module"). Floats appear only as enclosures (`Enc{lo,hi}` outward-rounded) or advisory geometry with stated error bounds.
- **§6.1**: orient (i128 cross), in_circle (exceeds i128 → i256 per D-015), exact dist², seg intersection classification, tangent feasibility exact / tangent geometry float-with-bound, polyline length enclosures with directed rounding.
- **§4.5 + §6.2 + Appendix G**: ingest is span-preserving — "the emitted file is the input file plus appended segments/vias … never a rewrite"; unrecognized tokens byte-identical through round-trip; pad obstacles must CONTAIN the true pad (enlargement safe, shrinkage a bug); outline chaining snaps within TOL_OUTLINE_NM, open outlines are InputError with gap coordinates; every InputError carries file offset + two-line excerpt + nearest supported alternative.
- **§3.1/D-015**: `COORD_ABS_MAX_NM = 2^40` ingest guard is what makes every overflow budget below provable.
- **What this forbids**: shapely-style approximate predicates anywhere in these two modules; any float→int path other than `run::snap` (ingest goes decimal-string → int directly, never through f64); a "pretty-printing" emitter.

---

## 2. Module 1 design (`ceiling-core::exact`, `::geom`)

### 2.1 Types

- `Sign { Neg=-1, Zero=0, Pos=1 }` — return type of `orient` and `in_circle` (Appendix E's `-1/0/+1` int; deviation = enum, recorded in api-map.md per D-038).
- `I256` (internal): signed 256-bit, four u64 limbs two's complement. Ops: `from_i128`, `mul_i128` (i128×i128→I256 via 64-bit schoolbook), `add`, `sub`, `cmp`, `sign`. Hand-rolled per D-015 (~150 lines incl. docs); `num-bigint` is the dev-dep oracle only. Justification: no allocation in a hot predicate, no runtime dep, and the needed op set is tiny.
- `Rat2` (public): exact nonnegative rational distance² `{ num: I256, den: i128 }` (den = squared segment length > 0). `Ord`/`Eq` via I256 cross-multiplication; `PartialOrd<Nm2>`; `floor() -> Nm2`. **Overflow budget**: |coords| ≤ 2^40 ⇒ diffs ≤ 2^41, cross ≤ 2^83, num = cross² ≤ 2^166, den ≤ 2^83; cross-mult comparison ≤ 2^166·2^83 = 2^249 < 2^255 ✓. Appendix-E deviation: `dist2_ps/dist2_ss -> int` becomes `-> Rat2` with documented `floor()` semantics (floor preserves `x ≥ n` and `x < n` against integer thresholds exactly; it does NOT preserve strict `>` — all feasibility comparisons are phrased ≥/< accordingly, documented at the type).
- `Enc { lo: f64, hi: f64 }` per D-014 (already in M0 core::geom); module 1 supplies the op set.

### 2.2 Predicates and overflow budgets (all exact, no epsilon)

| fn | formula | max magnitude | container |
|---|---|---|---|
| `orient(a,b,c) -> Sign` | sign((b−a)×(c−a)) | 2^83 | i128 |
| `in_circle(a,b,c,d) -> Sign` | sign of 3×3 lifted det on differences from d | ~2^168 | **I256** |
| `dist2_pp -> Nm2` | dx²+dy² | 2^83 | i128 |
| `dist2_ps -> Rat2` | endpoint cases exact int; interior cross²/len² | 2^166 / 2^83 | I256/i128 |
| `dist2_ss -> Rat2` | 0 if `seg_intersects != Disjoint`, else min of 4 point-seg Rat2 | as above | I256 |
| `seg_intersects -> IntersectKind {Disjoint, Touch, Cross}` | orient sign table + collinear 1-D overlap analysis | 2^83 | i128 |
| `tangent_feasible(c1,r1,c2,r2,internal) -> bool` | external: d² > (r1−r2)²; internal: d² > (r1+r2)² | 2^83 | i128 |

in_circle sign convention: positive ⟺ d strictly inside the circumcircle of CCW (a,b,c); flips with orientation of (a,b,c); no special-casing of collinear (a,b,c) (determinant is still well-defined) — the convention is pinned by test vectors, not prose. `Seg` constructor rejects a==b (degenerate); ingest filters zero-length primitives with a recorded warning. IntersectKind folds positive-length collinear overlap into `Touch` (consumers that must reject overlap — outline simplicity — reject non-adjacent Touch anyway; documented at the enum).

### 2.3 Enclosures (`exact::enc`) — the next_up/next_down decision

**Decision: use std `f64::next_up/next_down`, no crate, no bit-twiddling.** They stabilized in Rust 1.86; the M0 blueprint pins the toolchain floor at 1.86 explicitly for this (D-014/D-033), and the actual pin will be current stable (≥1.88 by 2026-07). This is a declared M0-outcome dependency: if the M0 build somehow lands a pin < 1.86, the fallback is a ~20-line sign-aware u64-bit-increment `next_after` module (transmute to bits; positive: ±1 on the bit pattern; negative: reversed; handle ±0/subnormal/inf explicitly) with a test proving bit-equivalence to std over 10^6 random bit patterns — spec'd here so it never needs re-derivation, but NOT built speculatively (dead code is drift).

Op set and rounding discipline:
- `Enc::add/sub/mul/div`: compute in f64, then `lo = next_down(lo_op)`, `hi = next_up(hi_op)` (one-ulp outward fences; sound because f64 basic ops are correctly rounded to nearest, so the true value is within ½ulp of the computed one).
- `Enc::sqrt`: f64 sqrt is IEEE-correctly-rounded ⇒ `[next_down(sqrt(lo)), next_up(sqrt(hi))]` is sound and 1-ulp tight.
- `Enc::from_nm2(v: i128)`: if `v` is exactly representable (`(v as f64) as i128 == v`, |v| < 2^53 or trailing-zero structure) → point interval; else `[next_down(f), next_up(f)]`.
- π: `PI_ENC = [next_down(f64::consts::PI), next_up(f64::consts::PI)]` const.
- **atan2 (needed for arc sweep angles)**: f64 atan2 is NOT guaranteed correctly rounded. Policy: `atan2_enc(dy: i64, dx: i64) -> Enc` = f64 atan2 widened outward by `ATAN2_ERR_ULPS = 4` ulps, declared **PROVISIONAL** (the directive's own pattern for engineering constants), with the safe-direction note "widening can only loosen reported lengths, never falsify them — PROVIDED the platform libm error is < 4 ulps, which t_enc_atan2 stress-verifies with ≥2 ulps observed headroom on 10^5 adversarial inputs against a 192-bit oracle". This is the honest M1 stopgap; D-014 already schedules the real transcendental-enclosure design note at M5 (funnel needs it anyway); the constant and its validation test transfer.

`length_enclosure(pl: Polyline) -> Enc`: Σ over pieces; Seg piece = `sqrt(Enc::from_nm2(dist2_pp))`; Arc piece = `r_enc · sweep_enc` where sweep is assembled from `atan2_enc` of the two authoritative endpoint deltas + ccw flag + `PI_ENC` wrap arithmetic, and `r_enc = [min, max]` over `{r, |p0−c|, |p1−c|}` enclosures — sound for any monotone radial blend between the ≤SNAP_GUARD-off endpoints and tight (point interval) when endpoints lie exactly on the circle. **Arc constructor invariant** (new, exact): `| |pi−c|² − r² | ≤ 4·r + 4` for both endpoints (derived from SNAP_GUARD_NM = 2: (r±2)²−r² = ±4r+4), checked in exact ints at construction; violation is InternalError. Identical endpoints (full circle) rejected at construction — the realizer never emits one; record in api-map.

### 2.4 Tangent geometry

`tangent_feasible` exact as tabled above (the load-bearing half). `tangent_geometry(c1,r1,c2,r2,kind) -> TangentChord { p1: (f64,f64), p2: (f64,f64), len: Enc, err_nm: f64 }`: closed-form tangent points in f64; `len` = `sqrt(Enc(d²) − Enc((r1∓r2)²))` (exact int inputs ⇒ 2-ulp-tight enclosure); coordinate error bound `err_nm = K_TAN · ε · (|c|_max + r_max)` with K_TAN = 16 (counted flops ≈ 10, margin ×1.6), declared PROVISIONAL-empirical and validated by `t_tangent` against the high-precision oracle (assert observed error ≤ err_nm/4 — headroom assertion so any libm regression fails loudly). Only `len` and `tangent_feasible` are ever load-bearing (funnel gradients/lengths); coordinates are advisory float geometry per §6.1's letter.

### 2.5 Failure modes enumerated

(1) i128 overflow from unguarded coords — killed by COORD_ABS_MAX ingest guard + debug-build checked arithmetic + boundary tests at ±2^40. (2) I256 carry bugs — dedicated limb-boundary vectors + 10^4 random mul/cmp vs num-bigint. (3) Floor-vs-strict comparison misuse — Rat2 type forces callers through `Ord`/documented floor. (4) atan2 libm drift — headroom test. (5) f64←i128 conversion rounding treated as exact — `from_nm2` representability check + test at 2^53±1. (6) Enclosure inversion (lo > hi) — debug assert in every op, proptest invariant.

---

## 3. Module 2 design (`ceiling-io-kicad`)

### 3.1 Lossless span-tree AST (the byte-fidelity decision)

**Representation**: the source is kept as immutable bytes (`src: Vec<u8>`); the AST is a tree of **byte spans over src**, never owned re-encoded strings:

```rust
enum SExpr { List { open: usize, items: Vec<SExpr>, close: usize, span: Span },
             Atom { span: Span, kind: AtomKind /* Bare | Quoted */ } }
// Span = { start: usize, end: usize } — end-exclusive, includes nothing but the token;
// inter-token trivia (whitespace, newlines, BOM) is NEVER modeled — it lives only in src.
```

Consumption decodes atoms on demand (`as_str`, `as_decimal_nm`, `as_int`). **Emission is splicing, not printing**: append = `src[0 .. root.close] + rendered_new_elements + src[root.close ..]`; strip (`--respect-existing` off) = copy src omitting each stripped node's `[preceding_trivia_start .. span.end]`. Byte identity of everything untouched — encoding, CRLF, BOM, unknown tokens, weird float spellings — holds **by construction**, which is exactly what T-ROUNDTRIP's prefix/suffix byte assertions then prove rather than hope. Appended text uses the file's dominant line-ending (detected once; cosmetic only). Parser: iterative with explicit stack (the directive's "60-line recursive tokenizer" is a size hint, not a stack mandate) + `MAX_SEXPR_DEPTH = 200` → InputError — the fuzz test drives 10^5-deep nesting and must get InputError, not a stack overflow.

### 3.2 Decimal ↔ nm codec (no f64, ever)

Parse: sign + integer part + ≤6 fraction digits → `Nm = int·10^6 + frac·10^(6−digits)` in i64/i128 with the COORD_ABS_MAX guard (violation → InputError, never wrap). **>6 fraction digits (sub-nm)**: round half-even to nm, count occurrences, surface ONE warning-datum per file (see 3.5) — decision recorded as D-entry; rationale: KiCad itself is nm-internal so sub-nm text only arises from hand-edits; rejecting real boards over it is worse; direction note: applies uniformly to obstacles and terminals, so it is a grid-model boundary, not a safety leak. Emit: nm → mm string via pure integer arithmetic (int part = n/10^6, fraction = |n|%10^6 zero-trimmed) — `t_decimal_codec` asserts nm→string→nm identity on adversarial values.

### 3.3 Consumed tokens (per §4.5, pinned)

`(version)` gate: 20221018–20240108 accepted, else InputError naming the version and the accepted range. `(general (thickness))`; `(layers)` copper by ordinal; `(setup (stackup))` per Appendix G (loss_tangent parsed, stored, reserved); absent stackup → `io/defaults` table + warning-datum + report assumption; `(net N "name")`; footprints/pads (below); `(zone (keepout))` + rule areas → typed Keepout with tracks/vias flags (via exclusion spans all layer-touching spans per Appendix G); Edge.Cuts `gr_line|gr_arc|gr_rect` (gr_rect expands to 4 lines; **gr_circle → InputError** "unsupported Edge.Cuts primitive; nearest supported: polygonal outline" — §4.5's list is exhaustive, scope growth recorded as rejected); pre-existing `(segment)/(via)` per `--respect-existing` policy. Netclass→VClass binding is exposed as `apply_netmap(nets, BTreeMap<String, VClass>)` — the YAML file parse (and its dep) lands with the first consumer (M2 Stage 0); recorded.

### 3.4 Outline chaining (TOL_OUTLINE_NM = 1000)

Collect Edge.Cuts primitives; endpoint matching: two endpoints join iff `dist2_pp ≤ TOL²` (exact); **≥2 candidates within tol for one endpoint → InputError "ambiguous outline junction at (x, y)"** (never guess); open chain → InputError printing both gap endpoints and the exact gap distance (§4.5 letter). Chain to rings; multiple rings: largest |shoelace| (exact i128) = outer, rest holes; orient CCW-outer/CW-holes by exact sign; simplicity: exact `seg_intersects` over all non-adjacent pairs, any Touch/Cross → InputError. **Outline arcs**: polygonalize at sagitta ≤ TOL_OUTLINE_NM with vertices ON the arc when the chord side removes board area (convex boundary — conservative shrink), and vertices offset inward by the ceil'd local sagitta when the chord side would ADD board area (concave cutouts) — the free-space-only-shrinks direction rule, mirror of the pad rule, documented in code per §6.2. Wall clearances (≥0.2 mm on fixtures) dwarf the ≤1 µm debit.

### 3.5 Warnings as data (Law-2 consequence, new seam)

`ceiling-io-kicad` is inside the checker's import closure, so it **cannot** call `run::log`. All §4.5 WARNING mandates (absent stackup, absent netmap, stripped copper, sub-nm rounding, zero-length primitives dropped) return as data: `IngestResult.warnings: Vec<Degradation { clause: &'static str, message: String, count: u32 }>`. The CLI pipeline is the sole party that feeds these to `run::log::warn_degraded(clause, …)`; the checker parses the same file and ignores them. `t_warnings_as_data` asserts each degraded path yields its clause-carrying datum; the CLI-side logging is covered by existing M0 log tests plus one integration case.

### 3.6 Pads → CONTAINING polygons (direction rule made self-verifying)

For every curved pad boundary (circle, oval caps, roundrect corners): use the **circumscribed** regular 16-gon per arc (vertex radius r/cos(π/16)), computed in f64, vertex radius pre-inflated by +2 nm, then rounded to nm — and then **containment is verified exactly at construction**: a convex polygon contains disk(c, r) iff every edge satisfies `dist2_ps(c, edge) ≥ r²` (exact Rat2 ≥ Nm2) and c is inside (orient signs). This turns §6.2's prose direction rule ("obstacle polygons must CONTAIN the true pad") into a machine-checked invariant: debug-assert at construction, hard-assert in `t_pad_containment` over randomized shapes/sizes/rotations. (Reading note: §6.2 says "snapped inward" while demanding containment — containment is the stated *intent* and the safe direction; an inscribed 16-gon cannot contain its circle, so "inward" can only mean the float→int adjustment detail. The +2 nm pre-inflation makes rounding direction irrelevant. Recorded as a directive-ambiguity resolution, D-entry.)

Rotation/translation pinned per Appendix G: pad center = `footprint_at + R(footprint_rot) · pad_offset`; pad axes at the pad's own `rot` value **interpreted as absolute orientation as stored** (KiCad writes pad rotation with footprint rotation already summed — a known format quirk); rotation formula in file coordinates (y-down, as stored — we do NOT flip the y-axis; "CCW" in our Polygon convention is w.r.t. the stored frame): `(dx, dy) → (dx·cosθ + dy·sinθ, −dx·sinθ + dy·cosθ)`. Both conventions are pinned as exact expected coordinates in T-INGEST-MINI; **verification against a KiCad-generated reference board is an M1 implementation-time step** (open question if it contradicts — the test data then changes with a D-entry, before anything downstream consumes pads at M2).

### 3.7 InputError shape

```rust
InputError { file: PathBuf, byte_offset: u64, line: u32, col: u32,
             excerpt: String,           // offending line + one context line, lossy-decoded
             nearest_supported: Option<String>, dialect: Dialect }
```

Extends M0's `Fail::Input` shell additively (M0-outcome dependency noted). Every parse-error site carries a span; offset/line/col derive from it. `t_input_error_shape` + the fuzz property assert: offset ≤ file length, excerpt non-empty, message names the file.

### 3.8 Emission and the provenance question

Append segments (arc tracks are M8 stretch; M1 emits the primitives it is given — discretization at TOL_SAG_NM is the realizer's M5 job) and vias inside the root list per §4.5. **Provenance**: §4.5 says "provenance comment block", but the kicad_pcb grammar has no comment syntax, and KiCad's board parser is strict about unknown tokens — an invented `(ceiling_provenance …)` token risks making our output unloadable, which Part IX's kicad-cli DRC gate would expose at M8. **Decision: provenance does NOT go into the board file at M1**; it lives in `artifacts/<run>/` + report.md (already mandated) and the routing.json provenance block. Deviation from §4.5's letter recorded as a D-entry with the reopening hook: at M8, empirically test kicad-cli 7/8/9 tolerance of an unknown trailing token; if tolerated, add it then. (Flagged as an open question for Dave since it touches the emitted-artifact contract.)

### 3.9 Format seams for later milestones (interfaces only — override 2)

In `ceiling-formats` (M0 crate, stubs exist): a shared shape, typed only on `core::model` + the module-2 `IngestResult`:

```rust
pub enum Dialect { KicadPcb, SpecctraDsn, SpecctraSes, GerberX2, Excellon, EagleBrd }
pub struct IngestResult { board: Board, nets: Vec<Net>, native: NativeDoc, warnings: Vec<Degradation> }
// per format module, capability-gated:
dsn::{ingest(bytes, path) -> Result<IngestResult, Fail>, export(&BoardBundle) -> Result<Vec<u8>, Fail>}
ses::{ingest -> RoutingImport, export(&BoardBundle, &Routing) -> Vec<u8>}   // FreeRouting loop needs DSN-export + SES-ingest; Dave's interop needs DSN-ingest + SES-export — all four declared
gerber_x2::export, excellon::export -> Vec<ExportFile { name, bytes }>
eagle::ingest -> IngestResult                                        // XML; quick-xml dep deferred (M0 D-list)
```

All bodies stay `Unknown("not implemented …")` per M0 stub law. Non-KiCad boards-of-record go through D-026's canonical-KiCad-snapshot: that requires a **full-file composer** `io-kicad::compose::write_board(&Board, &[Net]) -> Vec<u8>` — interface declared at M1 (the fixture generators gen_feas1/gen_infeas1 will want it at M2/M3 anyway), implementation deferred; the mini fixture does NOT depend on it (it is a hand-written committed string per §6.2's letter). Same InputError-with-dialect discipline everywhere.

### 3.10 Appendix E mapping (api-map.md rows to freeze at M1)

| Appendix E | M1 Rust | deviation note |
|---|---|---|
| `orient -> int` | `orient(a,b,c) -> Sign` | enum, `as i8` matches −1/0/+1 |
| `in_circle -> int` | `in_circle(a,b,c,d) -> Sign` | I256 internal (D-015 confirmed) |
| `dist2_pp -> int` | `-> Nm2` | exact |
| `dist2_ps/dist2_ss -> int` | `-> Rat2` | exact rational; `floor() -> Nm2` documented ≥/< semantics |
| `seg_intersects -> IntersectKind` | same | Touch subsumes collinear overlap (documented) |
| `tangent_feasible/tangent_geometry` | same names | `TangentChord{p1,p2,len: Enc, err_nm}` |
| `length_enclosure(pl) -> (float,float)` | `-> Enc` | D-014 type |
| `io/kicad parse -> BoardBundle` | `parse(bytes, path) -> Result<BoardBundle, Fail>`; `BoardBundle{ board, nets, ast: SExpr(+src), provenance: BTreeMap }` | warnings-as-data field added |
| `emit(bundle, routing, out)` | `emit(&BoardBundle, &Routing) -> Vec<u8>` (caller writes; splice semantics) | pure fn beats path IO for tests |

`api_freeze.rs` gains a compile-use test per row (M0 pattern). Signatures freeze at M1 close per D-038.

---

## 4. THE TEST PROGRAM (written before implementation, §0.3 — the point of this proposal)

Oracles: **O1** = `num-bigint`/`num-rational` textbook BigInt/BigRational implementations (naive by design — independence through naivety) in `tests/oracle.rs`. **O2** = `astro-float` (MIT, pure Rust) at 192-bit precision for sqrt/atan2/π ground truth. **O3** = cross-predicate consistency (e.g., `dist2_ss == 0 ⟺ seg_intersects != Disjoint`). **O4** = metamorphic invariance under exact isometries (90° rotations, reflections, translations within guard). Dev-deps added: `num-rational`, `astro-float` (num-bigint, proptest already in M0's list). Proptest failure persistence (`proptest-regressions/`) is **committed** — this is §8.4's "shrinking is your regression generator" made mechanical.

### 4.1 Module 1 — gate tests

**T-EXACT-ORIENT (`t_exact_orient`)** — 10 000 proptest cases + pinned set, vs O1 sign, exact equality.
- Pinned micro-fixture (committed const, provenance comment): **Shewchuk near-collinear scan adapted to int nm**: triples `(0,0), (b,b), (2b, 2b+δ)` for b ∈ {2^20, 2^30, 2^39, 2^40−1} × δ ∈ {−2,−1,0,1,2}; each also exactly translated to near ±COORD_ABS_MAX corners and exactly rotated 90°/180°/270° (isometry images must preserve/flip sign per O4 — asserted, catches sign errors the oracle comparison alone can miss).
- Strategy `collinear_perturbed`: direction (p,q) with |p|,|q| ≤ 2^20 coprime-ish, a random on-line base, b = a + j·(p,q), c = a + k·(p,q) + (εx,εy), ε ∈ {−1,0,1}² — concentrates cases within ±2 nm of exact degeneracy where naive float dies.
- Strategy `arb_pt_guarded`: weighted mix uniform / small (±100) / boundary (±(2^40 − j), j ≤ 2) / powers-of-two ±1.
- Overflow boundary: all 8 sign-corner triples at ±2^40 (checked-arithmetic debug build must not trap).

**`t_exact_incircle`** (supporting, same gate family) — vs O1 4×4 BigInt determinant, 10 000 cases + pinned:
- Exactly-cocircular quadruples via Pythagorean parametrization: points `(3k,4k), (5k,0), (−4k,3k), (0,−5k)` on radius 5k, k up to 2^37 (keeps 5k ≤ guard) → Sign::Zero exactly; then ±1 nm perturbation of d radially → sign flips both ways.
- Odd-permutation antisymmetry property; consistency with orient (flipping abc orientation flips in_circle sign).
- Limb-boundary vectors forcing I256 hi-limb carries (coords at 2^40−1 with crafted differences).
- **`t_i256`**: mul/add/cmp/sign vs num-bigint, 10 000 random + i128::MIN/MAX products, carry-chain and sign-transition vectors. (in_circle is wrong iff I256 is wrong or the determinant expansion is wrong; test both layers separately so failures localize.)

**T-EXACT-DIST (`t_exact_dist`)** — vs O1 BigRational, exact `Rat2` equality (cross-multiplied) AND `floor()` equality; 10 000 cases + pinned adversarial:
- Projection parameter exactly 0 and 1 (p on the perpendicular at each endpoint, constructed exactly); ±1-off-the-perpendicular neighbors.
- p exactly ON the segment interior (Rat2 == 0), and 1 nm off a 2^40-long segment at maximal shallowness (num = len², den = len² ⇒ exactly 1 nm² — pinned).
- `dist2_ss`: touching (0), crossing (0), parallel at exactly 1 nm, near-parallel converging, collinear disjoint/overlap.
- Properties: symmetry `dist2_ss(s,t) == dist2_ss(t,s)`; O4 isometry invariance; **O3: `dist2_ss == 0 ⟺ seg_intersects(s,t) != Disjoint`** (10k cases — binds the two predicates together).
- **`t_exact_segint`** (supporting): exhaustive pinned battery over the 12 configuration classes (proper cross; T-junction endpoint-on-interior; V endpoint-endpoint; collinear: disjoint / endpoint-touch / partial overlap / containment / identical; parallel disjoint; skew disjoint near-miss by 1 nm; shared-endpoint near-collinear) each with exact coordinates + class-targeted proptest strategy `arb_seg_pair(cfg)` (enum-driven so every class gets cases; uniform generation would starve the degenerate classes) vs O1 classification.

**T-ENCLOSURE (`t_enclosure`)** — three layers:
1. Pinned: quarter-circle arc, center (0,0), r = 10^6 nm, p0 = (10^6, 0), p1 = (0, 10^6), ccw (endpoints exactly on circle) — enclosure must contain O2's `π/2 · 10^6` and have width ≤ 1e-12 relative. Segment chains with exact-integer sqrt cases (3-4-5 · 10^k) — enclosure contains the exact integer, width ≤ 4 ulps/term.
2. Directive letter: 10^6-chord sampled numeric length s of each fixture satisfies `lo − sag_bound ≤ s ≤ hi`, with the documented chordal deficit `sag_bound = Σ_arcs r·φ³/(24·N²)` rounded up (the sampled polygonal length UNDERestimates arc length; the test must budget that or it is wrong-by-design — this derivation ships in the test's doc comment).
3. Proptest: `arb_polyline(≤20 pieces)` (chained endpoints; arcs built by snapping true circle points, constructor invariant asserted) — enclosure contains O2's 192-bit length; `lo ≤ hi` always; relative width ≤ 1e-12.
- **`t_enc_ops`**: pinned op vectors (0.1+0.2 ∋ 3/10 exact via O1-rational; sqrt(2) ∋ O2 value; `from_nm2` exactness at 2^53±1 and point-interval detection); proptest containment for rational-closed op chains vs BigRational (no transcendentals needed — honest oracle).
- **`t_enc_atan2`** (the PROVISIONAL validation): 10^5 int-delta pairs — random + adversarial (axes ±x/±y, near-diagonals, |dy/dx| ∈ {2^±40}, ±1 nm off axes) — widened enclosure contains O2 atan2 AND observed libm error ≤ 2 ulps (headroom half of ATAN2_ERR_ULPS = 4; a platform libm regression fails this loudly instead of silently invalidating enclosures).
- **`t_tangent`**: `tangent_feasible` vs O1 exact comparison on kissing/nested/disjoint circle pairs incl. exact-tangency (d² == (r1±r2)² ⇒ infeasible, strict >, pinned both sides ±1 nm²); `tangent_geometry` len-enclosure contains O2 value; coordinate error ≤ err_nm/4 vs O2 (headroom).
- **`t_arc_invariant`**: constructor accepts snapped-on-circle endpoints, rejects 3+ nm radial violations and identical endpoints.

### 4.2 Module 2 — gate tests

**The committed mini fixture** (`MINI_KICAD_PCB`, a raw-string const IN the test file per §6.2's letter — repo self-contained from the commit): 10×10 mm, 2 copper layers, full Appendix-G stackup block (0.035/0.8/4.5/0.02), nets `(net 0 "")`, `(net 1 "SIG1")`, `(net 2 "PWR_µ")` (non-ASCII exercises UTF-8 spans), one footprint `(at 5 5 90)` (nonzero footprint rotation — pins the composition order) with **4 pads covering all four shapes**: rect at offset (−1.5, 0) net 1; roundrect (rratio 0.25) at (1.5, 0, 90) net 2; circle at (0, −1.5) net 1; thru-hole oval at (0, 1.5, 45) net 2 on `*.Cu`; one keepout zone (tracks+vias not_allowed) rect (6,6)–(8,8) on F.Cu; outline = 3 gr_lines + 1 gr_arc rounded corner + **one endpoint deliberately 0.0005 mm (500 nm) off its mate** (exercises TOL_OUTLINE chaining) ; pass-through payload: one `(gr_text …)` silkscreen and one invented `(ceiling_test_unknown 42 "x")` token. The committed string is LF; CRLF and BOM variants are constructed **in-test** by byte transformation (never committed — `.gitattributes` would fight a committed-CRLF `.rs` file; this hazard is designed around, not discovered).

**T-INGEST-MINI (`t_ingest_mini`)** — typed equality against a hand-written expected structure, with exactness where hand-computation is feasible and exact-property assertions where it is not:
- Pinned literal: layer table (2 copper, ordinals), the five Appendix-G stackup numbers as ints (35000/800000 nm, 4.5, 0.02), net table with names, keepout polygon exact nm vertices, outline ring exact vertex list (incl. the snapped junction and the arc polygonalization vertex count + all vertices, hand-derived), version accepted.
- Pads: center/layer/net/shape-kind/rotation for all four pinned as exact nm values under the §3.6 conventions (the rect pad's 4 corners fully hand-computed and asserted literally — footprint-rot 90 composition visible in the numbers); for roundrect/circle/oval, the **exact containment property** replaces literal 16-gon coordinates: every corner-arc center satisfies `dist2_ps(center, each polygon edge) ≥ r²` (Rat2 ≥ Nm2, exact) and polygon convexity by orient signs — a stronger assertion than transcribed floats.
- Pad 4 (thru-hole, `*.Cu`) appears as obstacle on BOTH copper layers; pads are terminals for their own net, obstacles for others (typed check).
- Keepout: via-exclusion applies to all spans touching F.Cu.

**T-ROUNDTRIP (`t_roundtrip`)** — on LF, CRLF, and BOM variants:
1. `emit(parse(f), empty_routing) == f` — byte equality (pure pass-through including the unknown token and gr_text).
2. With a 2-segment + 1-via synthetic routing on net 1: output == `f[..root_close] + block + f[root_close..]` (prefix AND suffix asserted by byte compare — Appendix G's "diff touches only appended" made literal); the block's line endings match the variant's.
3. Re-ingest emitted file: model equality with original on all non-copper content; appended copper parses back to coordinates nm-identical to the emitted routing (`t_decimal_codec` identity applied end-to-end).
4. Second emit with empty routing over the re-ingested bundle is byte-identical (idempotence).
5. Checker re-run half: **deferred to M6 by design** (checker is an M0 stub); the test carries a `// M6: checker gate attaches here (§4.5)` marker and traceability.md lists T-ROUNDTRIP as landed-partial with the M6 completion row. Honest, visible, not forgotten.

**T-INGEST-FUZZ (`t_ingest_fuzz`)** — proptest, 1024 cases per generator in CI (fast profile), persistence committed; property everywhere: **returns Ok or Fail::Input — any panic fails the test by construction**; every InputError satisfies: offset ≤ len, non-empty two-line excerpt, message names the file.
- G1 (directive letter): tokenize mini; delete a random subset of 1–10 tokens; reassemble; parse.
- G2: 1–8 random byte mutations (flip/insert/delete) anywhere incl. inside quoted strings and numbers; invalid-UTF-8 injections.
- G3: structural — paren imbalance, truncation at arbitrary byte offset, duplicated subtrees, nesting depth up to 10^5 (must hit MAX_SEXPR_DEPTH InputError, never a stack overflow — the iterative-parser decision is load-bearing here).
- G4 (valid-by-construction): a small random-board composer (random rect outlines, 0–8 pads, 0–2 keepouts) → parse MUST succeed and satisfy invariants: every pad obstacle exactly contains its pad (§3.6 check), outline simple, warnings well-formed. Doubles as the seed corpus generator for later gen_* fixture work.

**Supporting module-2 units** (each also a coverage driver for an error path): `t_outline_chain` (500 nm gap joins; 1001 nm gap → InputError whose message contains both formatted gap coordinates; 3-way ambiguous junction → InputError; two rings → outer/hole by area with orientation normalized; planted self-intersection → InputError), `t_version_gate` (20221017 rejected naming version + range; both range endpoints accepted; missing version rejected), `t_pad_containment` (randomized §3.6 property), `t_decimal_codec` (identity + sub-nm round-half-even + guard overflow → InputError), `t_keepout_zone`, `t_stackup_defaults` (absent stackup → defaults + clause-carrying warning datum), `t_netmap_absent`, `t_existing_copper` (--respect-existing → typed obstacles; strip → warning + byte-fidelity of everything else via splice), `t_coord_guard` (coordinate at 2^40+1 nm → InputError, not overflow), `t_warnings_as_data`, `t_input_error_shape`, `t_sexpr_depth`.

### 4.3 T-DETERMINISM retarget

Per M0's note, `t_determinism` retargets from the no-op board at M1: it now runs `ceiling route <tmp>/mini.kicad_pcb` (the test writes the committed string out) twice — parse is real, stages 0–5 still stubs; D-009 comparison unchanged; different-seed divergence check unchanged. FEAS-1 retarget happens when FEAS-1 exists (M2/M3 fixtures).

---

## 5. CI gate additions and the 85% coverage path

- **coverage.toml**: flip `io-kicad` → `enforced = 85`. `core` is already enforced from M0 and now contains the real kernel — the risk is new, the gate is not. **Deviation from the M0 plan**: `fixtures` stays `pending = "M2"` instead of flipping at M1 — its real content (gen_feas1 …) lands with consumers, and enforcing 85% on a crate of stubs is the test theater M0 itself rejected; the mini fixture lives in the io-kicad test file per §6.2's letter, not in fixtures. Recorded in the coverage.toml comment + D-entry line.
- **Coverage path** (how 85 is actually reached, not hoped): parser error branches are driven by the fuzz generators (llvm-cov accumulates across proptest cases); I256 carry paths by the limb-boundary vectors; enclosure quadrant/edge branches by per-quadrant pinned atan2 vectors; splice/strip emission paths by t_roundtrip + t_existing_copper; InputError constructors by the supporting units. Anything still uncovered after that is by definition an untested failure path — fix by test, not by exclusion.
- **deps.toml**: `core` stays a leaf (I256 hand-rolled — this was the point of D-015); `io-kicad` internal = `{core}` only, external = `{thiserror}` (no serde — the AST is spans, not serde types; no run/log — §3.5). New dev-deps rows: `num-rational`, `astro-float` (+ existing num-bigint, proptest). Any change is the same-commit D-entry per D-006.
- **traceability.md**: T-EXACT-ORIENT/T-EXACT-DIST/T-ENCLOSURE/T-INGEST-MINI/T-ROUNDTRIP/T-INGEST-FUZZ rows flip planned→landed (T-ROUNDTRIP landed-partial with M6 completion row); `Implements:` tags on every new function; the trace gate enforces the bijection.
- **pins.toml**: no new hash-pins (that instrument is for law-critical tests; T-BOWTIE inherits at M5). Considered and rejected for t_roundtrip — byte-fidelity is already structurally asserted.
- **Lints that now bite for real**: `float_arithmetic` deny in `core::exact` with the scoped allow ONLY in the `enc` module (M0 provision, first real exercise); tolerance-literal lint must NOT fire on `4·r + 4` style exact-int derivations (they are arithmetic, not tolerances) — if it does, the LINT-ALLOW carries the §7.4/SNAP_GUARD derivation clause.

## 6. Build order within M1 (each step lands with its tests green)

1. `I256` + `t_i256` (everything else leans on it).
2. `Sign`, `orient`, `in_circle` + T-EXACT-ORIENT, `t_exact_incircle` (+ oracle module).
3. `Rat2`, `dist2_*`, `seg_intersects`, `tangent_feasible` + T-EXACT-DIST, `t_exact_segint`, `t_tangent`-feasibility half.
4. `Enc` ops, `atan2_enc`, `length_enclosure`, `tangent_geometry` + T-ENCLOSURE, `t_enc_*`, `t_tangent` full, `t_arc_invariant`.
5. S-expr span parser + InputError shape + `t_sexpr_depth`, `t_input_error_shape`, fuzz G2/G3 early (parser hardens before semantics land).
6. Decimal codec, version gate, layers/stackup/nets + units (`t_decimal_codec`, `t_version_gate`, `t_stackup_defaults`).
7. Pads (§3.6) + `t_pad_containment`; keepouts; outline chaining + `t_outline_chain`.
8. Mini fixture string + T-INGEST-MINI.
9. Splice emitter + T-ROUNDTRIP (+ `t_existing_copper`).
10. T-INGEST-FUZZ full (G1/G4); t_determinism retarget; api_freeze rows; traceability/coverage/deps toml updates; STATE/DECISIONS/GAPS.
11. HiGHS spike (scratchpad throwaway project, never in-repo): MSVC build of `highs`, LP solve, infeasible-LP Farkas-ray extraction; outcome closes or escalates G-HIGHS-RAY with a D-016 update. Non-gating.

## 7. D-entry drafts (numbers assigned at merge)

- **D-M1-a** Rat2 exact rational distances; Appendix-E `-> int` mapped to `Rat2` + documented floor semantics (≥/< exact, > not preserved).
- **D-M1-b** I256 four-limb two's complement, hand-rolled; num-bigint dev-oracle (confirms D-015's direction).
- **D-M1-c** Enclosures on std `next_up/next_down` (toolchain ≥1.86 per D-033); bit-twiddling fallback spec'd, not built. `ATAN2_ERR_ULPS = 4` PROVISIONAL with headroom test; real transcendental note at M5 per D-014.
- **D-M1-d** Span-tree lossless AST; emission by byte splicing; iterative parser with MAX_SEXPR_DEPTH = 200.
- **D-M1-e** Provenance not embedded in kicad_pcb at M1 (grammar has no comments; strict parsers) — artifacts/report carry it; reopen at M8 with kicad-cli evidence. **Needs Dave's ack** (contract-adjacent).
- **D-M1-f** Sub-nm decimals: round half-even + counted warning datum (vs InputError).
- **D-M1-g** Warnings-as-data in checker-visible io crates; only cli logs.
- **D-M1-h** Pad containment self-verified exactly at construction; "snapped inward" prose resolved in the CONTAIN direction; +2 nm pre-inflation.
- **D-M1-i** gr_circle in Edge.Cuts → InputError (scope per §4.5 letter).
- **D-M1-j** fixtures crate coverage flip deferred to M2 (anti-test-theater).
- **D-M1-k** dev-deps num-rational + astro-float (oracles only; runtime dep set unchanged).
- **D-M1-l** File coordinates kept in KiCad's y-down frame; no axis flip; conventions pinned by T-INGEST-MINI.

## 8. Dependencies on M0 outcomes (explicit)

1. Toolchain pin ≥ 1.86 actually lands (D-033) — else the spec'd nextafter fallback activates.
2. `core::error::Fail::Input` shell shape — §3.7 extends it additively; if M0 shipped a different payload, M1 adapts the field names, not the content.
3. `Nm/Nm2/Enc` newtypes exist as blueprinted (D-013/D-014); `Enc` op set may be empty at M0 — module 1 fills it.
4. coverage.toml/deps.toml/traceability.md exist with the M0 rows — M1 edits them per §5.
5. Stub shape of io-kicad/formats crates (doc-comment E-surfaces, no fake typed stubs) — M1 replaces with real signatures per D-038's freeze-at-owning-milestone rule.

## 9. DRIFT-WATCH (what I was tempted to fudge)

- Tempted to give `dist2_ps -> Nm2` (floor only) to match Appendix E's `int` literally — floor silently breaks strict-`>` ties; Rat2 costs one type and keeps exactness. Letter yielded to Law 3.
- Tempted to skip the atan2 problem ("libm is fine") — instead: PROVISIONAL constant + headroom stress test + M5 hand-off. An enclosure that might not enclose is the exact failure mode Law 3 names.
- Tempted to hand-wave the sampled-arc-length bracket in T-ENCLOSURE — the sampled value systematically UNDERSHOOTS lo on tight enclosures; the sag_bound term is required for the test to be correct, not just to pass.
- Tempted to commit a CRLF fixture file — git eol policy would corrupt it on some clones; in-test byte transformation is hazard-free.
