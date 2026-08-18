# M2 physics compiler

#M2 #law-traceability #law-checker #law-numerics #law-stopping

Design note for module 3 (Stage-0 physics compiler, directive 6.3 entire + 6.13.2
checker hook), written BEFORE implementation per 0.3. Repo-authoritative copy:
`docs/design/m2-physics.md` (this note mirrors it verbatim below the header).
Sources: directive Part 0 / 2.9 / 2.13-2.14 / Part III / 4.2-4.3 / 6.3 / 6.13.2 /
Part VII / Part XI M2 / Appendices A, E.3, F.2 (paged Reads, Tier B list); vault notes
relied on: [[Home]], [[Reference/Agent Protocol]],
[[Design Notes/M0 skeleton design (SYNTHESIZED)]],
[[Sessions/2026-07-12 M1 integration]], [[Sessions/2026-07-12 M1 debt fixes]].
Builder: M2 designer-builder shift, 2026-07-12.

## 1. Licensing clauses, restated in my own words

**A1 (§2.13, assumption ledger).** Every physics map in v1 is a *certified fit*: a fixed
functional form with named coefficients, a declared relative error band, a declared
validity window, and grid-checked monotonicity. Nothing the compiler emits may claim more
than the fit + band: compliance claims are model-relative, and a design that is infeasible
only inside the band is a *different, weaker certificate flavor* ("infeasible within
model", F.2 `model_band`). The calibration harness (§6.3.7) exists so the fits and bands
can be replaced by field-solver-honest ones; every artifact that consumed a fit prints the
fit provenance hash.

**T7.1 (§2.9).** The crosstalk kernel K(d) = K₀(1 + (d/h)²)⁻² has the closed-form Fourier
transform K̂(ω) = (π/2)·K₀·h·(1 + h|ω|)·e^(−h|ω|) ≥ 0, hence K is positive-definite
(Bochner) and the aggregate quadratic crosstalk functional is PSD. What this licenses at
M2: implementing `K`/`K_hat` as pure float evaluators in ceiling-fits with the four anchor
values as a transcription tripwire (T-T7). What it forbids: any "improved" kernel shape —
PSD-ness is proved for THIS family only. Anchors (h = 1 nm, K₀ = 1, ω in rad/nm):
K̂(0) = π/2 = 1.57079633; K̂(0.5) = 1.42910420; K̂(2) = 0.63775250; K̂(5) = 0.06350365.
Independent mpmath check (40 dps): closed form matches all four to ≤ 4.4e-9 (they are
8-decimal roundings), and direct quadrature of 2∫₀^∞ K cos(ωx) dx matches the closed form.

**T7.2 (§2.9, §6.3.2).** Mutual heating ΔT_i = Σ_j R_ij·I_j²ρ/(t·w_j) with R_ij ≥ 0 is
convex in w (nonnegative combination of 1/w_j); the fiber consumes it as rotated SOCP
cones. What this licenses at M2: building the *coupling data* (entrywise-nonnegative
numerator matrix, exponential-decay v1 model, PROVISIONAL) and exporting it through a
seam the fiber (M5) will consume as cones. What it forbids — spelled out in §2.9 and
§6.3.2 twice: pre-collapsing coupled heating into per-net width floors. `compile_boxes`
must NOT tighten any floor using R_ij; the standalone IPC floor is the only thermal
content of a box.

**Level −1 (§1.2/§6.3.5).** The bottom of the certificate hierarchy: per-net physics
interval emptiness. If the width box of net n is empty on every layer its class permits,
no legal routing of n exists *under the model*, independent of all geometry. The
certificate must carry the binding constraint, the claimed boundary, and a minimal fix by
monotone inversion, and it is only a certificate after the independent checker re-derives
it (Law 2, §6.13.2).

**Band-direction asymmetry (§6.3.1, load-bearing honesty rule).** The ±15% thermal band
is applied in the direction that keeps each CLAIM honest:
- Feasibility boxes use the *conservative* (widened) floor: w_min from A·1.15. A routed
  board then satisfies the thermal model everywhere in the band.
- Level −1 emptiness must hold at the *optimistic* (narrowed) floor: A·0.85. An
  infeasibility claim that only holds under pessimistic fit error is not Level −1; it
  downgrades to `model_band`.
- The impedance window formula (§6.3.3) is already written at its wide edges
  [Z−tol−band, Z+tol+band]; wide = optimistic for an emptiness claim (hardest to beat),
  so the window needs no second variant. The narrow window exists nowhere in v1 — the
  spec never consumes it.

**§6.13.2 (checker).** Level −1 verification = re-evaluate the fit at the certificate's
claimed binding boundary and confirm emptiness at the optimistic band edge. The checker
may import the fit *evaluators* (ceiling-fits, read-only, whitelisted by §6.13's letter)
but no compilation machinery.

## 2. The exact algorithm (normative for this module)

### 2.1 Units and the float boundary
Inputs are model ints (§3.1): w/h/t/gap in nm (i64 `Nm`), current in µA, rise in mK,
impedance in mΩ, eps_r in milli. Fits evaluate in f64 (§7.1 float side, bands declared).
Box bounds are ints. **No float→int cast exists anywhere in this module** (D-063):
every int boundary is *selected* by monotone f64 predicates over int candidates
(partition-point bisection), so `.ceil()/.floor()`/`as` never appear, the snap-policy
lint stays clean, and the selected boundary is exactly the mathematical one whenever the
real boundary is ≥ ~1e-7 nm away from an integer (f64 predicate noise; the T-PHYS-WINDOW
cases are audited ≥ 6.5e-3 nm away — a 10⁴+ margin).

### 2.2 Thermal floor (§6.3.1)
A_mil2(I_A, dT_K, ext) = (I/(k·dT^0.44))^(1/0.725), k = 0.048 external / 0.024 internal;
A_nm2 = A_mil2·25400²; floor(edge) = smallest int w with (w·t as exact f64 product)
≥ A_nm2·edge, edge ∈ {1.15 conservative, 0.85 optimistic}. I = 0 → floor 0.
Input guards (InputError, names the net + field): i_ua < 0; dt_mk ≤ 0 when i_ua > 0.

### 2.3 Impedance windows (§6.3.3)
Forms (f64): microstrip Z0 = (87/√(eps_r+1.41))·ln(5.98h/(0.8w+t)); stripline
Z0 = (60/√eps_r)·ln(1.9(2h+t)/(0.8w+t)); differential microstrip
Zdiff = 2·Z0(w)·(1 − 0.48·e^(−0.96·gap/h)).
Validity (hard InputError outside, never extrapolate): 1 < eps_r < 15 strict, and the
width domain 0.1 < w/h < 3.0 strict rendered as the int domain D = [h/10 + 1, 3h − 1]
(integer division; both renderings exact for the strict inequalities). The same window is
applied to stripline (documented reading: §6.3.3 states one validity clause for the fit
family) with h = the governing dielectric height below.
Wide target window: [Z − tol − 0.08·Z, Z + tol + 0.08·Z] (band additive on the requested
Z per the §6.3.3 formula shape; multiplicative-on-Z0 rendering rejected, D-063 — the two
agree to second order at Z0 ≈ Z and the spec's letter is additive).
Window inversion by monotone bisection on int w over D (Z0 strictly decreasing in w —
grid-asserted): w_z_lo = smallest w ∈ D with Z0(w) ≤ Z_hi_wide; w_z_hi = largest w ∈ D
with Z0(w) ≥ Z_lo_wide; empty if w_z_lo > w_z_hi or no candidate exists. Bounds clamped
to D carry a "clipped by fit validity" note (the model claims nothing outside its
certified domain; a Level −1 built on a clipped window is a claim *under the model*,
which is what §1.1 promises — A1 surfaces the scope).
Differential pairs (diff_partner set): z target is Zdiff; w-window with gap existential:
w qualifies iff 2·Z0(w)·(1 − 0.48e^(−0.96·gap_min/h)) ≤ Zd_hi_wide (gap_min = rule
min_feature, absent → 1 nm) and 2·Z0(w) > Zd_lo_wide (sup over gap → ∞ is open; strict
predicate, int granularity makes the boundary case measure-zero). Both predicates
monotone in w through Z0. v1 scope ruling (D-064): differential impedance is modeled on
*outer layers only* (§6.3.3 gives differential *microstrip* only); for a diff-z net the
permitted layer set is the outer copper layers.
Stripline on an asymmetric stackup (h_above ≠ h_below): evaluated at h = min of the two
(symmetric-fit convention, noted in the box); a Level −1 claim that leans on any such
layer downgrades to `model_band` (the symmetric fit does not license the strong claim
there) — D-064.

### 2.4 Box assembly (§6.3.3 tail, §4.3)
Per (net, permitted layer): w_min = max(floor_cons, rule_min_feature (absent → 0),
w_z_lo if z requested); w_max = min(w_z_hi if z requested, W_MAX_DEFAULT_NM = 5 mm —
advisory ceiling homed in ceiling-physics with provenance comment, D-063). Box empty iff
w_min > w_max. notes: BindingConstraint per bound naming the setter
(thermal_floor/rule_min/z_window/w_max_default) with its band_rel_micro (150000 thermal,
80000 impedance, 0 rules), plus clip/convention notes. Permitted layers: all copper
layers (no per-class layer restriction exists in the v1 model; §6.3.5's phrase is
future-proofing) except the diff-z outer-only ruling above.

### 2.5 Level −1 emission (§6.3.5)
Certificate condition: box empty on EVERY permitted layer. Then re-evaluate all layers at
the optimistic floor (window unchanged — already wide):
- empty everywhere at optimistic AND no asymmetric-stripline convention involved →
  `physics_interval`, band_edge = "optimistic".
- otherwise → `model_band`, band_edge = "conservative" (empty at the conservative
  reading only — "infeasible within declared fit bands only").
Headline layer = max optimistic deficit (w_min_opt − w_max_opt), tie → lowest idx.
binding = {param, have, need_min, constraint} (F.2 letter):
- param "h_nm" when the headline emptiness involves the z window (raising h lifts the
  window past the floor/rule; monotone in h — grid-asserted). need_min = smallest int h
  whose CONSERVATIVE box is nonempty (the fix restores feasibility, not merely the
  claim's edge; F.2's example is a designer-facing fix). Found by exponential
  bracket + partition-point bisection from `have`; if no upward opening exists the
  search runs downward and the constraint string states the direction explicitly
  ("lower h to ≤ …" — need_min then carries the boundary VALUE; direction is text,
  D-064). If neither direction opens within [have/64, 64·have] the certificate stands
  fix-less with need_min = have and the constraint saying so (checker skips the
  openness check exactly when need_min == have).
- param "dt_mk_max" when no window is involved (floor vs w_max): need_min = smallest
  int mK opening the conservative box.
The certificate carries an additive witness block (D-064; §4.6 "the exact numbers a
verifier needs"): per permitted layer {layer, external, kind, h_nm, t_nm, eps_r_milli,
rule_min_nm, w_max_nm, floor_cons_nm, floor_opt_nm, window {w_z_lo, w_z_hi, clamped
flags} or none, open_at_optimistic}, the signature premises {i_ua, dt_mk_max, z_mohm,
z_tol_mohm, diff}, and a fix witness {window/floor at need_min for the headline layer}.

### 2.6 Checker verification (§6.13.2, boundary-witness protocol — D-064)
The checker re-derives every claimed int from two-point evaluator calls; it contains NO
inversion code (mirrors the §6.13.3 "duplicated dem" spirit with even less surface):
1. Parse board (io-kicad, whitelisted); cross-check every layer witness's h/t/eps_r/
   external against the real stackup; cert.net must exist in the board's net table;
   the witness layer set must COVER the permitted set derived from the board + diff flag
   (an omitted-open-layer certificate must fail).
2. Boundary honesty per witness: floor_cons/floor_opt: (w·t ≥ A·edge) at claimed floor
   AND NOT at floor − 1; w_z_hi: Z0(w_z_hi) ≥ Z_lo_wide AND (domain-clamped OR
   Z0(w_z_hi + 1) < Z_lo_wide); w_z_lo symmetric. Monotonicity (grid-checked in the
   shared evaluators) makes two point evaluations a complete boundary proof.
3. Emptiness at the optimistic edge on every layer: max(floor_opt, rule_min, w_z_lo) >
   min(w_z_hi, w_max) — for `physics_interval`. For `model_band`: emptiness at the
   conservative edge everywhere PLUS at least one layer open at optimistic (that is what
   makes it band-only).
4. Fix claim: at param = need_min (≠ have), the headline layer's conservative box is
   nonempty, via the fix witness's boundary-honesty + int comparisons. Minimality of the
   fix is claimed and test-asserted router-side, not checker-certified (v1, recorded).
Verdict: Decided(ok/reasons/measurements). farkas_ray/sketch_refutations → honest
Unknown (M3/M7). A fit table failing the grid monotonicity check → Unknown ("checker
cannot verify"; exit 3): a broken evaluator cannot honestly verify anything.

### 2.7 Mutual heating data (§6.3.2)
Numerators a_ij (mK·nm, f64): a_jj = dT_j^max_mK · floor_cons_j_nm — anchored so the
self-term alone at the floor consumes exactly the budget (reduces to the standalone floor
when coupling is off; conservative-consistent). a_ij (i≠j) = a_jj·e^(−d_ij/d_char),
entrywise max(0, ·) per the letter; d_char = 4·max(adjacent dielectric heights) —
conservative: slower decay = more coupling; d_ij = (w_min_i + w_min_j)/2 + s_ij at
box-min widths = the minimum separation the row system permits (assumption M-HEAT-CONS,
exported for the report). PROVISIONAL pending §6.3.7 thermal calibration (which v1 does
not do — the CSV format is impedance-only per the letter). Consumed only through the
M5 cone seam; `compile_boxes` never reads it.

### 2.8 Clearance defaults + override (§6.3.4)
v1 default semantics (D-065): VClass value = working voltage in volts. Defaults table =
IPC-2221B-style B2 bands (0–15 V: 0.1 mm; 16–30: 0.1; 31–50: 0.6; 51–100: 0.6; 101–150:
0.6; 151–170: 1.25; 171–250: 1.25; 251–300: 1.25; 301–500: 2.5; > 500: InputError —
outside the shipped table). Pair rule s(a,b) = band(max(V_a, V_b)); wall = band(V).
Override: `apply_rules_override` merges explicit pair/wall/min-feature entries over the
defaults (arbitrary tables welcome — non-transitivity is chain demand's job). The
--rules FILE parsing lands with the pipeline-wiring shift (recorded; mechanism is here,
policy wiring is pipeline work, same split as D-054).

### 2.9 Reserved fields (§6.3.6)
ref_plane_layer / emi_class / loss_db_budget / match_group present on any input net →
one ModelBoundary NOTE string each in Stage0Result ("constraint acknowledged, not
enforced in v1 (reserved: …)") — never a Fail (the run continues; the report surfaces
it), never silent.

### 2.10 Calibration harness (§6.3.7)
`ceiling calibrate physics --samples FILE.csv [--out fits_generated.rs]`. CSV header
`kind,w_nm,h_nm,t_nm,eps_r_milli,z0_mohm`; kind ∈ {microstrip, stripline}; ints; rows
outside fit validity → InputError (calibration cannot extend the certified domain);
empty → InputError. Refit: per kind, the leading scale θ (87/60 analogs) by closed-form
least squares θ = Σ z_i·g_i / Σ g_i² over g = form/θ (the form is linear in θ; the shape
constants and validity are held — A1's family is fixed, calibration adjusts scale +
honesty band). Band per kind = max observed |z − ẑ|/ẑ post-refit (the letter: "honest
bands as max observed deviation"; a 1-sample calibration therefore prints band 0 — the
provenance hash + sample counts in the output keep that auditable). Kinds without
samples keep spec coefficients + bands. Monotonicity grid check runs on the candidate
before any file is written (refuse → InputError). Output = regenerated
`crates/fits/src/fits_generated.rs` text (deterministic; {:?} float rendering =
shortest-round-trip), provenance = `calibrated:blake2b(csv-bytes)`; the committed
default file carries provenance `spec:6.3-v1` and a physics test asserts the template
reproduces the committed file byte-for-byte. Zdiff coupling constants and the thermal
fit are NOT calibrated in v1 (the §6.3.7 CSV is w/h/eps/t → Z0 only); recorded in
D-067.

## 3. Failure modes, enumerated

1. **Formula transposition** (the classic): a swapped coefficient (0.8 vs 5.98), a
   missed sqrt, ln vs log10. Caught by: T-PHYS-WINDOW's 20 independently-derived cases
   (mpmath, 40 dps, arithmetic shown in the test), T-T7's four anchors + quadrature.
2. **Band applied in the wrong direction** (conservative/optimistic swapped): caught by
   T-PHYS-BAND (floor_cons in the box; floor_opt in the certificate; straddle case must
   downgrade to model_band; window edges pinned).
3. **Silent extrapolation** outside validity: hard InputError tests (eps_r 15.5; w/h
   domain is structurally inside D — evaluators reject any w outside).
4. **Int-boundary off-by-one** in predicate selection: every T-PHYS-WINDOW expectation
   is the exact stepped boundary (audited distance-to-int); need_min cases assert
   need_min opens and need_min−1 (toward have) does not.
5. **Certificate over-claim**: emptiness at conservative-only emitted as Level −1 —
   caught by T-PHYS-BAND straddle; layer omission (an open layer left out of the
   witness) — caught by the checker's permitted-set coverage check + a tampering test.
6. **Checker circularity** (trusting claimed ints): the boundary-witness protocol
   re-evaluates everything; tampering tests flip each witness field and assert FAIL.
7. **Non-monotone fit after calibration** (refit from garbage samples): grid check
   before write; T-PHYS-MONO plants a violating coefficient set and asserts rejection.
8. **Heating pre-collapse** (folding R_ij into floors): structurally absent —
   compile_boxes has no access to the coupling matrix (constructed by a separate fn the
   box path never calls); test asserts boxes identical with/without coupling
   construction.
9. **Float→int leakage** (Law 3): no casts exist; the snap-policy lint + cast denies
   stay green with zero new escapes.
10. **Determinism**: iteration over BTreeMap keys only; no RNG, no clocks; bisection is
    deterministic; certificate/notes ordering is (net, layer) sorted.

## 4. Data structures (one-paragraph justifications)

- **`fits::FitCoeffs`** (all f64 + validity bounds + provenance str; a single flat
  struct in fits_generated.rs): the regeneration unit — calibrate rewrites exactly this
  file; evaluators read `COEFFS` (compile-time const). Flat struct over per-fit structs
  because the calibration template and the provenance hash want one canonical field
  order. Named-const validity bounds keep float literals out of comparisons
  (tolerance-literal lint).
- **`fits::FitKind`** enum {ThermalExternal, ThermalInternal, Microstrip, Stripline,
  DiffMicrostrip}: E.3 `band(kind)` surface; also names fits in notes/provenance.
- **`fits::FitError`** (thiserror, {OutsideValidity, Domain}): the evaluators' honest
  refusal channel; physics maps it into `Fail::Input` naming the logical source
  (net/field), the checker maps it into a FAIL reason. E.3 declares floats; the D-038
  type map renders exceptions as `Result` — recorded api-map deviation like M1's.
- **`core::model` Stackup helpers** (`copper_layers()`, `is_outer`, `h_above/h_below`,
  `dielectric_above/below`): §4.2 letter says the impedance fits consume exactly these;
  homed on the shared model so the checker's cross-check uses the same int accessors
  (shared data model is Law 2's one sanctioned sharing).
- **`core::model::PhysicsBinding` + `PhysicsWitness` + `PhysicsLayerWitness`** (all-int
  serde structs): the F.2 certificate anatomy + the additive witness block. Live in the
  shared model because the checker deserializes certificates via serde on model types
  (D-026). The M0 `Certificate::PhysicsInterval{binding: String}` shell is replaced at
  its owning milestone (D-037/D-038 pattern) by the F.2-letter shape; `ModelBand` gains
  the same payload.
- **`physics::compile::Stage0Result`** {boxes: BTreeMap<(u32 net, u8 layer), PhysicsBox>,
  level_m1: Vec<Certificate>, model_boundary_notes: Vec<String>, assumptions:
  Vec<String>}: E.3 surface + §6.3.6 notes + A1/M-HEAT-CONS assumption strings for the
  report. BTreeMap for §3.2 iteration order.
- **Monotone int selection helpers** (`min_true`/`max_true` over i64 with an f64
  predicate): the single quantization mechanism (D-063). Private to physics::compile;
  the checker deliberately has no access (boundary-witness protocol needs none).
- **`physics::compile` coupling constructor** returning a dense `Vec<Vec<f64>>` keyed by
  the sorted net list of one layer: nets-per-layer is small in v1 scope (≤ tens); dense
  is auditable; PROVISIONAL anyway. Marked with M-HEAT-CONS + PROVISIONAL strings.
- **`physics::calibrate::Calibration`** {per-kind scale/band/n, provenance hex,
  generated file text}: pure data out of a pure function (bytes in, text out) — the CLI
  owns file I/O; tests own byte-stability.

## 5. Complete test list (exact names + anchor numbers)

Mandatory five (Part XI M2 gate; bijection T-X ⇄ t_x):
- **T-T7** (`t_t7`, crates/fits/tests): closed-form K̂ at the four §2.9 anchors to 1e-7:
  (ω, K̂): (0, 1.57079633), (0.5, 1.42910420), (2, 0.63775250), (5, 0.06350365) at
  h = Nm(1), K₀ = 1; AND composite-Simpson quadrature of 2∫₀^400 K(x)cos(ωx)dx
  (800 000 intervals; tail < 2/(3·400³) = 1.05e-8; Simpson term ≪ 1e-9) matches the
  closed form to < 1e-7 at all four ω. Also: K̂ ≥ 0 sampled (PSD sanity), K(d) even/
  decreasing sanity.
- **T-PHYS-MONO** (`t_phys_mono`, crates/fits/tests): grid monotonicity per §6.3.1 —
  thermal A strictly increasing in I (grid 0.1/0.35/1/3.5/10/35 A), strictly decreasing
  in dT (5/10/20/40/80 K), both k; Z0 strictly decreasing in w (8-point grids inside D
  for microstrip + stripline at h = 100 µm/800 µm, t = 17.5/35 µm, eps 2.2/4.5/10);
  Z0 strictly increasing in h (fix w, sweep h — licenses the need_min inversion);
  Zdiff increasing in gap, decreasing in w. PLANT: a FitCoeffs with ms_scale = −87
  (and separately thermal_area_exp sign-flipped) must be REJECTED by the same grid fn
  the compiler and calibrator call.
- **T-PHYS-WINDOW** (`t_phys_window`, crates/physics/tests): the 20 hand-checked
  window∩floor cases of §6 below, exact ints, derivation arithmetic in the test file.
- **T-PHYS-BAND** (`t_phys_band`, crates/physics/tests): (B1) box floor = 590063
  (= A·1.15 boundary), not 513098 (nominal) nor 436134 (optimistic) on the demo power
  net; (B2) straddle net (i_ua = 383008, floors 60367/44619 vs window top 51312) → all
  layers empty conservative, open optimistic → `model_band`, band_edge "conservative";
  (B3) demo net (2 A) empty at optimistic too → `physics_interval`, band_edge
  "optimistic"; (B4) asymmetric-stripline involvement downgrades an otherwise-Level−1
  case to `model_band` (D-064); (B5) window edge pins: Z0(w_z_hi) ≥ Z−tol−0.08Z >
  Z0(w_z_hi + 1) on case 3's ints.
- **T-PHYS-LEVELM1** (`t_phys_levelm1`, crates/cli/tests — drives the REAL spawn path):
  thin-stackup 2-layer board (h = 100 µm, eps_r 4.5, t = 35 µm) as a kicad_pcb string;
  net requesting 90 Ω ± 10% at 2 A/20 K → compile_boxes emits `physics_interval` naming
  param "h_nm", have 100000, need_min 666734, headline deficit 384822 (= 436134 − 51312);
  certificate JSON written + PRINTED (the M2 gate demo); `ceiling check BOARD --cert`
  spawns the real ceiling-checker binary → PASS, exit 0. Tamper half: (a) need_min−1
  → FAIL; (b) an omitted layer witness → FAIL; (c) inflated floor_opt → FAIL; (d)
  band_edge "conservative" on a true Level−1 → the model_band protocol must refuse
  (empty-at-optimistic contradicts band-only).

Module tests (same files or adjacent):
- `t_thermal_fit_points`: A_mil2(2A, 20K, ext) = 27.8356119001 ± 1e-9 rel; internal =
  72.4126697874 (mpmath); floors 590063/436134/513098; I=0 → 0; guards → FitError.
- `t_z0_fit_points`: Z0_ms(1106269 nm, 800 µm, 35 µm, 4.5) ∈ (58.99997, 59.0) — the
  boundary ints of case 3 bracket their targets; stripline case-6 ints likewise.
- `t_zdiff_fit_points`: gmf(150 µm, 800 µm) = 0.599070298523 ± 1e-9; window ints case 7.
- `t_validity_hard_error`: eps_r 15.5 / 0.9 → OutsideValidity; InputError at compile.
- `t_heating_coupling`: a_jj = dT_max·floor_cons identity; decay a_ij/a_jj =
  e^(−d/d_char) with d_char = 4·max(h); entrywise ≥ 0 grid; boxes unchanged by
  coupling construction (failure mode 8).
- `t_clearance_defaults`: band values above; s(a,b) = band(max); override merge wins;
  > 500 V → InputError.
- `t_reserved_fields_note`: ref_plane_layer set → exactly one ModelBoundary note,
  compile still Decided (§6.3.6).
- `t_calibrate_refit`: synthetic samples from θ = 82.65 → refit recovers θ to 1e-12 rel;
  band = max observed rel deviation of a planted 3% outlier; byte-deterministic output;
  provenance hash = blake2b(csv); malformed CSV/empty/out-of-validity → InputError;
  planted non-monotone (negative-scale) sample set → refused.
- `t_calibrate_template_matches_committed`: template(default coeffs, spec provenance)
  == committed crates/fits/src/fits_generated.rs, byte-for-byte.
- `t_calibrate_cli` (cli): happy path exit 0, file written, provenance hex printed;
  missing samples file → exit 2; non-"physics" target → exit 2.
- `t_stackup_helpers` (core): h_above/h_below/is_outer on 2- and 4-layer stacks,
  asymmetric detection.
- `t_api_freeze_fits` / `t_api_freeze_physics`: D-038 use-tests for the E.3 rows.
- checker (inside the 900 budget): `t_checker_levelm1_unit` — minimal in-crate
  verification round-trip on a tiny board string (the heavy e2e lives in cli tests,
  which do not count against the checker line gate).
- `t_exit_codes` (cli, updated): calibrate leaves the UNDECIDED list (real now).

## 6. The 20 hand-checked T-PHYS-WINDOW cases (mpmath, 40 dps; ints exact)

Stackups: S_A 2-layer Cu35µm/core 800 µm eps 4.5/Cu35µm; S_B thin core 100 µm;
S_C 4-layer symmetric (outer t 35 µm, inner t 17.5 µm, three 200 µm eps-4.5 cores);
S_D = S_C with the L1-below core at 100 µm (asymmetric at L1).
C_ms(4.5) = 87/√5.91 = 35.78701804; C_sl(4.5) = 60/√4.5 = 28.28427125.
Boundary-distance audits all ≥ 6.5e-3 nm (script in the session scratchpad; arithmetic
reproduced as comments in the test).

| # | setup | expected |
|---|---|---|
| 1 | S_A L0 ext, I=2 A dT=20 K, no Z, rule 150 µm | A=27.8356119 mil², box [590063, 5000000] |
| 2 | S_C L1 int (k=.024, t=17500), same I/dT | A=72.4126698 mil², box [3070025, 5000000] |
| 3 | S_A L0, 50 Ω±5 Ω, I=0.1 A dT=10 K, rule 150 µm | wide [41,59] Ω, box [1106269, 1857960] |
| 4 | S_B, 90 Ω±9 Ω, I=2 A dT=20 K, rule 150 µm | window [10001*,51312] (*lo validity-clamped), floors 590063/436134 → empty; Level −1: deficit_opt 384822, need_min(h) 666734 |
| 5 | S_B, 90 Ω, i_ua=383008, dT=20 K | floors 60367/44619 straddle window top 51312 → model_band |
| 6 | S_C L1 stripline, 50 Ω±5 Ω, I=0.1 A dT=10 K, rule 100 µm | box [101265, 210816] |
| 7 | S_A L0 diff 90 Ω±9 Ω, gap_min 150 µm | gmf=0.5990703, window/box [458639, 2088804] |
| 8 | eps_r_milli 15500 | InputError (validity, hard) |
| 9 | S_B, 20 Ω±2 Ω, I=0, rule 10 µm | window empty (too low); Level −1 downward: boundary h 50544 (opens ≤ 50544, closed at 50545), constraint says "lower" |
| 10 | S_B, 50 Ω±5 Ω, I=0.7 A dT=20 K, rule 10 µm | floor 138684 binds inside window [100003,193963] → box [138684, 193963] |
| 11 | S_B, 50 Ω±5 Ω, I=0.1 A dT=10 K, rule 150 µm | rule binds → box [150000, 193963] |
| 12 | S_B, 50 Ω±5 Ω, I=0, rule 250 µm | 250000 > 193963 → empty at BOTH edges → Level −1 on h: need_min 123573 (window top hits 250000 exactly there; 249997 at 123572) |
| 13 | S_B ext, I=35 A dT=20 K, no Z | floors 30579702/22602389 > 5 mm → Level −1 on dt_mk_max: need_min 395282 mK (floor_cons(395282) = 5000000 exactly; 5000007 at 395281) |
| 14 | I=0, no Z, no rule | box [0, 5000000] + "no rule minimum" note |
| 15 | S_B, 30 Ω±3 Ω, I=0.1 A dT=10 K, rule 10 µm | window [234230, 299999*] hi validity-clamped |
| 16 | dT=0 with I>0 | InputError |
| 17 | i_ua=−1 | InputError |
| 18 | S_C diff 90 Ω net | boxes emitted for layers {0,3} ONLY (outer-only ruling) |
| 19 | S_D: L1 asym stripline 50 Ω, rule 250 µm | L1 box empty at h=min=100 µm (window [42276,99347]) + convention note; outer boxes [250000, 431677] nonempty → NO certificate |
| 20 | S_A, 120 Ω±12 Ω, I=0.1 A dT=10 K, rule 100 µm | window [80001*,338691] lo-clamped, box [100000, 338691] |

## 7. Interfaces (E.3 rendered per D-038 type map; deviations for api-map)

ceiling-fits (checker-visible): `thermal_area_mil2(i_amp: f64, dt_c: f64, external:
bool) -> Result<f64, FitError>`; `z0_microstrip(w_nm: Nm, h_nm: Nm, t_nm: Nm, eps_r:
f64) -> Result<f64, FitError>`; `z0_stripline(...)`; `zdiff_microstrip(w_nm, gap_nm,
h_nm, t_nm, eps_r) -> Result<f64, FitError>`; `band(kind: FitKind) -> f64`;
`kernel::k(d_nm: Nm, h_nm: Nm, k0: f64) -> f64`; `kernel::k_hat(omega: f64, h_nm: Nm,
k0: f64) -> f64`; `coeffs() -> &'static FitCoeffs`; `grid_monotonicity(&FitCoeffs) ->
Result<(), String>`; `monotonicity_checked() -> Result<(), String>` (OnceLock);
`provenance() -> (source, blake2b-hex)`.
ceiling-physics: `compile::compile_boxes(board: &Board, nets: &[Net], repro_root:
&Path) -> Result<Stage0Result, Fail>` (repro_root additive: the Fail::Internal channel
requires a ReproDump home — recorded deviation); `compile::coupling_numerators(...)`;
`compile::clearance_defaults(...)` / `apply_rules_override(...)`;
`calibrate::calibrate(csv: &[u8], source_name: &str) -> Result<Calibration, Fail>`.
Deviations ledger (api-map): Result-not-float returns (global D-038 exception map);
repro_root param; witness block additive on F.2; ModelBand payload additive.

## 8. Weakest points (pre-audit honesty)

1. The additive band rendering (band = 0.08·Z_target, not multiplicative on Z0) is a
   reading of §6.3.3's shorthand; both defensible, letter followed, D-063 records the
   alternative. A field-solver calibration would overwrite the question.
2. need_min minimality is claimed (and test-asserted at ±1 nm) but not checker-certified
   in v1; the checker certifies emptiness-at-have + openness-at-need_min only.
3. The heating anchor a_jj = dT_max·floor_cons is a modeling choice consistent with the
   standalone floor (the spec's "R_self from the same fit at zero spacing" fixes the
   family, not the anchor point); PROVISIONAL + cones-only keeps it non-load-bearing
   until M5, but the constant will surface in FEAS-1's N7 checks then.
4. The checker shares the fit evaluators with the router (whitelisted by §6.13's letter)
   — a transcription error in ceiling-fits is common-mode. Mitigation: T-T7 +
   T-PHYS-WINDOW pin the evaluators against independent arithmetic; the checker's
   boundary-witness protocol is still independent of all inversion/compilation code.
5. Diff-pair gap upper end is an open sup (gap → ∞): a box may admit w whose required
   gap is impractically large; the fiber (M5) owns real gap selection and will bind it
   with geometry rows. Recorded, not hidden.
