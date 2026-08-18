# CAP-UNIVERSAL — Universal ingestion: "any board, no manual surgery"

W6-INGEST design. Author: Fable 5 agent (session `3f721243` fleet). 2026-07-17.
Mission context: [[Wave6/BRIEF]], ground truth: [[Wave6/AUDIT-BASELINE]].

> Goal restated in one line: delete the entire "Proven manual-surgery recipe" from
> BRIEF §"Session facts" — version bump, zone strip, segment strip, custom-pad → rect,
> no-copper `*.Cu` patch, old-arc rewrite, rratio truncation, outline-close, stackup
> hand-fix — by making `ceiling_io_kicad::parse` accept every real KiCad file and by
> synthesizing `BoardSpec` from the board's own netclasses/stackup. The Gauntlet fleet
> builds `tools/ingest.py` **today** from BRIEF's recipe; this doc is that tool's
> superset and the permanent Rust replacement it converges to.

The four untouchables (BRIEF §"four untouchables") are laws here. Every float in this
design only **proposes**; an exact i128 predicate **disposes**. No token this design
consumes may change the routed bytes of a board that already routes today
(flag-off bit-identity, proven per section). Every refusal is enumerated with its exact
diagnostic (§6). Nothing is skipped silently.

Related notes: [[Wave6/CAP-RULES]] (if a peer splits rules extraction out),
[[Wave6/EMIT-FIDELITY]] (if split out), [[Wave6/INGEST-PY]] (the interim tool).

---

## 0. What exists today (file:line ground truth)

Read before designing; cited so the build fleet can diff against reality.

| Concern | Where | State today |
|---|---|---|
| Version gate | `io-kicad/src/extract.rs:22-24,274-292` | `VERSION_MIN=20221018`, `VERSION_MAX=20240108`. Outside → InputError. |
| Pad shapes | `extract.rs:433-467`, `pads.rs` | `rect\|roundrect\|circle\|oval` only; anything else → InputError `unsupported pad shape`. |
| Custom pad primitives | — | **Not handled.** `custom` shape refused at `extract.rs:463`. |
| roundrect rratio | `extract.rs:439-461`, `pads.rs:226-233` | Parsed exact rational `num/10^scale`; **refused if scale>6** (`pads.rs:227`). |
| Zones | `extract.rs:570-624` | keepout zones → `RawKeepout`; **copper pours ignored-but-preserved** with warning (`extract.rs:573-580`). No pour geometry extracted. |
| NPTH / no-copper pads | `extract.rs:469-547` | Pad needs ≥1 `*.Cu` layer or `extract.rs:538-543` errors `pad on no copper layer`. NPTH with only `*.Mask` etc → refused. |
| Outline prims | `extract.rs:643-710`, `outline.rs` | `gr_line`, `gr_arc` (mid-format only), `gr_rect`. **`gr_circle` → InputError** (`extract.rs:652-656`). `bezier` unhandled → pass-through (ignored, breaks closure if on Edge.Cuts). |
| Multi-ring / cutouts | `outline.rs:260-306` | **Supported** — largest \|area\| = outer, rest = holes (CW). |
| fp_arc / fp_line | — | Only `gr_*` on `Edge.Cuts` consumed. `fp_line`/`fp_arc` on Edge.Cuts inside a footprint (common in board-outline-as-footprint designs) are **not** collected → outline may be open → refuse. |
| Old `(angle)` arcs | — | `gr_arc` requires `(start)(mid)(end)` (`extract.rs:658-672`). Old `(start=center)(end)(angle)` → `pt_of(e,"mid")` fails → InputError `missing (mid …)`. |
| Stackup synth | `io-kicad/src/defaults.rs`, `extract.rs:338-414` | Present. Absent stackup → `default_stackup` (1.6 mm FR4, 35 µm). Inner copper 35 µm, core split evenly. Arbitrary layer counts already handled (`defaults.rs:24-49`). |
| Rules extraction | `bench/src/spec.rs:194-196` | **Empty.** Via catalog injected from sidecar (`spec.rs:199-224`); netclass/DRC ingestion is "production scope". |
| Existing copper | `kicad.rs:46-72,284-311`, `extract.rs:712-788` | Parsed + typed (segments, vias, spans recorded). Pipeline strips by default; `--respect-existing` reserved but **not wired to verify** (see §4). |
| Emit | `emitk.rs:40-84` | Append-only splice by default; strip mode excises recorded spans. |
| EMIT FIDELITY tripwire | `run/src/pipeline.rs:244,252-272` | Fires INTERNAL when in-memory `from_routing` ≠ re-parsed `from_existing`. Root-caused in §4. |
| Version epochs targeted | BRIEF | 20171130 (KiCad 4/5) → 20241229+ (KiCad 9). Today's window is a KiCad-6/7 slice. |

Key invariant the whole crate rests on (`sexpr.rs:1-9`): **everything not in the §4.5
consumed-token list survives byte-identical** in the pass-through AST. Emission is a
splice, never a re-serialize. This is what makes "add parser coverage" safe: consuming a
new token that we route around cannot corrupt bytes we don't touch.

---

## 1. Parser coverage — extend io-kicad across 20171130–20241229+

### 1.0 Version window (crate: io-kicad, file: extract.rs:22-24,274-292)

**Spec surface.** Replace the two constants with an epoch table:

```rust
// extract.rs
pub(crate) const VERSION_MIN: u32 = 20_171_130; // KiCad 4 s-expr era
pub(crate) const VERSION_MAX: u32 = 20_251_231; // KiCad 9 + one year headroom

/// Dialect epoch selects per-token grammar variants (arcs, layer ids, pad tokens).
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub(crate) enum Epoch { V4_5, V6, V7, V8, V9Plus }
fn epoch_of(v: u32) -> Epoch { /* boundary table below */ }
```

Epoch boundaries (from KiCad release `version` tokens):
`<20211014 → V4_5`, `20211014..=20220000 → V6`, `20221018..=20230000 → V7`,
`20230000..=20240000 → V8`, `>=20240000 → V9Plus`. The epoch is stored on `Raw` and
`Provenance.dialect_version` already carries the raw int (`kicad.rs:78`); add
`provenance.epoch: Epoch` so downstream + report can name it.

**Why a table, not "just widen the range":** old files differ in arc grammar (§1.1) and
in layer naming (pre-V6 used numeric layer ids `0=F.Cu … 31=B.Cu` in some tokens). The
epoch is the switch. `V9Plus` is **warn-and-accept** with a recorded provenance note
"version N above validated window 20251231 — parsed on best-effort grammar" — NOT a
refuse, because the s-expr grammar has been stable since V7 and the pass-through
guarantee means unknown tokens are preserved. Golden-sample gating (below) upgrades
`V9Plus` boards to first-class as they're validated.

**Determinism / flag-off:** epoch selection is a pure function of the integer version
token — deterministic. A board whose version is already in `20221018..=20240108` selects
`V7`/`V8` and takes byte-identical paths to today (the new code branches only on tokens
that don't appear in today's accepted boards). **Bit-identity gate:** re-run all six
committed baseline boards; routed bytes must be SHA-identical (test `t_epoch_noop`).

### 1.1 Old `(angle)`-style arcs — exact mid-conversion math (file: extract.rs:658-672)

KiCad ≤5 wrote arcs as `(gr_arc (start Xc Yc) (end Xp Yp) (angle A))` where **start is the
CENTRE**, **end is one endpoint** on the arc, and **A is the signed included sweep in
degrees** (hundredths in some V4 files — detect by magnitude / decimal presence). KiCad ≥6
writes `(gr_arc (start S) (mid M) (end E))`. Same for `fp_arc`.

**Exact conversion to the internal `RawOutlinePrim::Arc { s, m, e }` (which downstream
`outline.rs:369-419` polygonizes via exact i128 circumcenter):**

Let `C = (Xc,Yc)` (the old `start`), `P = (Xp,Yp)` (the old `end`), `A` = sweep in
millidegrees (normalize hundredths→millideg by ×10, degrees→×1000 during parse).
The two real endpoints and the mid:

```
s = P                                    # first endpoint = the stored point
e = C + Rot(A)      · (P − C)            # second endpoint
m = C + Rot(A/2)    · (P − C)            # arc midpoint (fixes the circle for outline.rs)
```

where `Rot(θ)` is KiCad's rotation. **Sign law:** KiCad's y-down frame + positive angle =
**clockwise on screen**; the matrix is the SAME pinned matrix `pads.rs:143-147` uses:
`(dx,dy) → (dx·cosθ + dy·sinθ, −dx·sinθ + dy·cosθ)` with `θ` in the arc's sweep sign. We
reuse that exact function (no second rotation convention in the crate).

**Determinism/legality discipline:** the rotation is float (sin/cos), so `e` and `m` are
**proposed** by float then snapped nearest-int via the existing `round_nearest_pair`
(`pads.rs:98-105`). This is admissible because the arc endpoints/mid are **only inputs to
`outline.rs`'s exact i128 circumcenter + safe-side polygonization** (`outline.rs:429-449`),
which already treats its input arc as an advisory circle and shrinks free space to the
polygon-interior side (the region only ever shrinks — `outline.rs:359-368`). So a ≤1 nm
snap of `m`/`e` can only make the board very slightly smaller, never illegally larger. The
**exact disposer is the outline simplicity + closure check** (`outline.rs:455-505`,
`check_degrees` at `outline.rs:145-197`): if the converted endpoints don't chain closed
within `TOL_OUTLINE_NM`, we refuse with coordinates (§6). No float decides legality.

**Refusal:** if `A == 0` or `P == C` → InputError `degenerate (angle) arc: zero sweep or
zero radius at (x, y) mm` (nearest: "a gr_arc with nonzero angle and radius"). This mirrors
`outline.rs:378-385` collinear handling.

**Test:** `t_old_arc_quarter` — a `(start 0 0)(end 10 0)(angle 90)` old arc converts to
`s=(10,0)`, and `e`,`m` matching a CW quarter turn; assert the polygonized ring area
equals the equivalent mid-format arc's within one polygonization step. Golden board:
Omega MSX (gauntlet #1, KiCad 4/5 era — the acid test for this path).

### 1.2 Custom pads — primitives → polygon obstacle (crate: io-kicad, files: extract.rs pad path + new pads.rs constructor)

Today `custom` refuses (`extract.rs:463`). A `custom` pad carries a base anchor shape plus
a `(primitives …)` block of `gr_poly`, `gr_line`, `gr_circle`, `gr_arc`, `gr_rect` with a
`(width W)` stroke. The manual recipe "custom pads → rect + drop (primitives)/(options)"
is a **lossy approximation that can create false clearance** (a rect bounding box is larger
than the true cross shape → false TraceObstacle, OR smaller → missed obstacle). We build
the **true polygon**.

**Spec surface** (`extract.rs`):

```rust
pub(crate) enum RawShape {
    Rect, RoundRect { rr_num: i128, rr_scale: u32 }, Circle, Oval,
    Custom { anchor: Box<RawShape>, prims: Vec<PadPrim>, // pad-local frame, nm
             corner_r_nm: i64 },                          // stroke half-width
}
pub(crate) enum PadPrim {
    Poly { pts: Vec<(i64,i64)>, width_nm: i64 },
    Line { a:(i64,i64), b:(i64,i64), width_nm:i64 },
    Circle { center:(i64,i64), radius_nm:i64, filled:bool, width_nm:i64 },
    Arc { s:(i64,i64), m:(i64,i64), e:(i64,i64), width_nm:i64 },
    Rect { a:(i64,i64), b:(i64,i64), width_nm:i64 },
}
```

**Construction** (new `pads.rs::build_custom`): a custom pad's obstacle is the **union of**
(a) the anchor shape's disk-skeleton hull (existing `skeleton`), and (b) each primitive
Minkowski-inflated by its stroke half-width. Because the router's clearance model needs a
**convex** obstacle per the containment proof (`pads.rs:427-440` `contains_disk` relies on
convex CCW), and custom pads are generally non-convex (cross, chamfered, thermal-relief
spokes), we take the **convex hull of all primitive vertices + inflated corner disks**.

- Obstacle polygon (foreign nets, must CONTAIN true pad): convex hull over the set of
  corner disks {each poly vertex, line endpoint, arc via the existing 16-gon fan, circle
  center} each at radius `stroke_half + guard`, circumscribed exactly as
  `circumscribe` (`pads.rs:327-352`) already does per disk. Convex hull of disk fans =
  one convex ring. **Exact disposer:** the existing `verify_obstacle` (`pads.rs:444-446`)
  — convex CCW ∧ every source disk contained. Same D-047 retry-then-Internal path.
- Terminal polygon (own net, must be CONTAINED): the **inscribed** convex core — we do NOT
  need the true concave terminal; a conservative inscribed convex sub-region of the anchor
  shape is sound (a smaller terminal only makes pad-entry stricter, never illegal). Use the
  anchor shape's existing `inscribe`.

**Soundness note (why convex hull is legal, not just convenient):** the obstacle must be a
**superset** of the true copper (so clearance is never under-counted). Convex hull ⊇ union
⊇ true copper. ✓. The terminal must be a **subset** (so the router only claims real
copper for attachment). Anchor-inscribed ⊆ anchor ⊆ true copper. ✓. Both directions hold
by the same containment lemmas the crate already proves. Over-approximation of the
obstacle (hull vs true concave shape) can only make routing HARDER (more conservative),
never produce an illegal route — acceptable and honest (recorded as a warning-datum
`custom pad N approximated by convex hull — clearance conservative`).

**When is the concave shape needed?** Only for boards so dense that the hull over-fill
blocks an otherwise-legal route. That is a **capability limit, not a soundness bug** —
enumerated in §6 as a soft refusal path (`custom-pad-hull-blocks`): if a net is UNDECIDED
and its blocking obstacle is a hulled custom pad, the report names it and suggests the
future concave-decomposition mode (M-CAP-CONCAVE, deferred). Never a silent wrong route.

**Determinism:** hull is computed by the existing exact `orient` (`exactk.rs`) Andrew's
monotone chain over integer proposed vertices — fully deterministic, no float decision.

### 1.3 rratio quantization policy (file: pads.rs:226-233)

Today scale>6 **refuses** (`roundrect_rratio has more than 6 fractional digits`). Real
KiCad files routinely write `0.253731343…` (17+ digits, from `min_side_ratio`
recomputation). Refusing is the manual-recipe "rratio ≤6 decimals" pain.

**Policy:** quantize to 1e-6 by **rounding the rational toward the nearest 1e-6**, and
because a roundrect radius only affects pad corner rounding (never the bounding box), the
**direction that is always sound is DOWN** (smaller radius → larger obstacle corner →
conservative clearance; smaller radius → smaller terminal → conservative attachment). So:

**Spec surface** (`extract.rs::pad_shape`): when `rr_scale > 6`, do not refuse — instead
`rr_num = floor(rr_num / 10^(rr_scale−6))`, `rr_scale = 6`, and push a warning-datum
`roundrect_rratio quantized to 1e-6 (rounded down, conservative)`. Keep the existing
`[0,0.5]` range check on the quantized value. The exact rational path (`pads.rs:183-191`)
is unchanged below scale 6.

**Determinism/flag-off:** integer floor of a rational — exact, deterministic. Boards whose
rratio already has ≤6 digits are byte-identical (the branch doesn't fire). Gate:
`t_rratio_quantize` + baseline bit-identity.

### 1.4 Zone parse for pours (crate: io-kicad; consumer: FABREADY repour, cross-ref [[Wave6/FABREADY]])

Today pours are ignored-but-preserved (`extract.rs:573-580`). W6-FABREADY needs to
**repour** planes after routing under the board's rules. Ingestion's job: **extract pour
geometry + net + layer + thermal/clearance settings as typed data**, without consuming the
zone's bytes (repour replaces them at emit).

**Spec surface** (`extract.rs` + `kicad.rs`):

```rust
pub(crate) struct RawPour {
    pub net: u32, pub layers: Vec<u8>,
    pub outline: Vec<(i64,i64)>,          // the zone polygon (defines fill region)
    pub min_thickness_nm: i64,
    pub clearance_nm: Option<i64>,        // zone-local clearance override
    pub thermal_gap_nm: Option<i64>,
    pub thermal_bridge_nm: Option<i64>,
    pub filled_polys: Vec<FilledIsland>,  // (fill_segments … / filled_polygon) if present
    pub span: Span,                        // for repour excision
}
// exposed on BoardBundle:
pub struct Pour { pub net: u32, pub layers: Vec<u8>, pub outline: Polygon,
                  pub settings: PourSettings, pub span: Span }
pub struct PourSettings { pub min_thickness_nm: i64, pub clearance_nm: Option<i64>,
                          pub thermal_gap_nm: Option<i64>, pub thermal_bridge_nm: Option<i64> }
// BoardBundle gains: pub pours: Vec<Pour>
```

Ingestion **extracts** but does not fill. Two consumers:
1. **Obstacle awareness for return paths** (a filled plane on net N is copper the router
   must clear): the pour outline becomes an `Obstacle::Pad { net: Some(N) }`-equivalent
   region on its layers **only if `--respect-existing-planes`** (default off, because
   pours are re-poured after routing and the router should route THROUGH the plane
   region). This is a MODE flag, cross-ref §3.
2. **Repour** (FABREADY): the `span` lets emit excise the old `(zone …)` and splice the
   re-filled one. That's FABREADY's design; ingestion only supplies `Pour` + `span`.

**Determinism:** pure extraction of integer coordinates. **Flag-off:** default behavior
(no plane obstacle, pour preserved verbatim) is byte-identical to today — the warning-datum
text changes from "ignored" to "extracted for repour (preserved verbatim)". Bit-identity of
routed copper holds (pours were never routed copper). Gate: `t_zone_extract` on OrangeCrab
(gauntlet #3, has ground/power pours).

### 1.5 NPTH / no-copper pads → native keepouts (file: extract.rs:469-547)

An NPTH (`np_thru_hole`) mounting hole has a drill but **no copper** and often only
`(layers "*.Mask")` or `(layers "Edge.Cuts")`. Today `pad_layers` refuses it
(`pad on no copper layer`, `extract.rs:538-543`). The manual recipe "no-copper pads get
`*.Cu`" is wrong — it turns a mechanical hole into fake copper.

**Correct model:** an NPTH is a **via-and-track keepout disk** on ALL copper layers (you
cannot route copper through a drilled hole). 

**Spec surface** (`extract.rs::pad`): detect `_kind == "np_thru_hole"` (currently discarded
at `extract.rs:471`). Keep the kind:

```rust
// in pad(): match kind
"np_thru_hole" => {
    // no net, no copper; emit a keepout disk of radius = drill/2 + hole_wall_guard
    let r = drill_radius(p)?;   // from (drill D) or (size) if no drill
    raw.keepouts.push(RawKeepout {
        layers: (0..n_copper).collect(),
        tracks_not_allowed: true, vias_not_allowed: true,
        pts: octagon_around(at, r + NPTH_WALL_GUARD_NM),   // conservative polygon ⊇ disk
    });
    return Ok(None); // not a copper pad
}
```

The keepout polygon must **contain** the drill disk (conservative — tracks stay clear of
the hole). We reuse the keepout machinery already in `kicad.rs:240-262` (hard obstacle +
via-span exclusion). `NPTH_WALL_GUARD_NM` is a new named tolerance in
`ceiling_core::tolerances` (drill-to-copper wall, default 250 µm — a rules value, not a
§7.3 tolerance; overridable by synthesized rules §2).

**Refusal removed:** the `pad on no copper layer` error (`extract.rs:538-543`) now only
fires for a **plated** pad (`smd`/`thru_hole`/`connect`) with no `*.Cu` — that genuinely
IS an error (a copper pad must have copper). NPTH takes the keepout branch first.

**Determinism/flag-off:** octagon vertices are exact integer offsets (no float — an
axis-aligned octagon `at ± (r, r·(√2−1)round)`… use the exact integer square-Minkowski
form from `pads.rs:333-340`). Boards with no NPTH are byte-identical. Gate: `t_npth_keepout`
+ verify that a track cannot pass through the hole (new `ViaKeepout`/`TraceWall` coverage).

### 1.6 Multi-ring outlines, cutouts, gr_circle / gr_rect / bezier (file: extract.rs:643-710, outline.rs)

- **Multi-ring + cutouts:** already work (`outline.rs:260-306`). No change; add a test on a
  board with a real cutout (Jetson Orin, gauntlet #4).
- **gr_circle on Edge.Cuts** (today InputError `extract.rs:652-656`): a full-circle board
  outline is common (round PCBs). **Convert to a mid-format arc pair.** A circle
  `(gr_circle (center Cx Cy) (end Ex Ey))` has radius `r = |E − C|`. Emit **two
  half-circle arcs** sharing endpoints `(C.x−r, C.y)` and `(C.x+r, C.y)` with mids
  `(C.x, C.y−r)` and `(C.x, C.y+r)` → closed ring through `outline.rs`. Same float-proposes
  / exact-circumcenter-disposes discipline as §1.1.
  - Refusal if `r ≤ 0` → InputError `degenerate gr_circle outline (zero radius)`.
- **gr_rect on Edge.Cuts:** already handled (`extract.rs:673-689`).
- **bezier / gr_curve on Edge.Cuts:** KiCad writes `(gr_curve (pts (xy…)×4))` cubic
  Béziers. **Flatten to line segments** at `TOL_SAG_NM` using De Casteljau (float proposes
  vertices, snapped nearest-int), displaced to the **interior side** so the region only
  shrinks — identical safe-side discipline to `arc_interior_vertices` (`outline.rs:369`).
  New `outline.rs::flatten_bezier`. Refusal only if control points are degenerate/collinear
  and produce < 2 distinct points → treated as a line.
  - **Determinism:** subdivision depth is a deterministic function of the exact chord/sag
    integer comparison (same `while sagitta > budget` loop as `outline.rs:403`).

**Spec surface:** extend `extract.rs::graphic` match arm and add `RawOutlinePrim` handling;
the `Prim` enum in `outline.rs:26-29` already covers Line/Arc — Béziers flatten to Lines
before reaching it, circles expand to Arcs. No new `Prim` variant needed.

### 1.7 fp_arc / fp_line / footprint-carried Edge.Cuts (file: extract.rs:416-431, 643)

Board outlines are frequently drawn as **graphic lines inside a footprint** (a "board
outline" footprint) using `fp_line`/`fp_arc` with `(layer "Edge.Cuts")`. Today `footprint`
(`extract.rs:416-431`) only walks `pad` children — it never looks at `fp_line`/`fp_arc`, so
those outline segments are missed and the board fails to close.

**Spec surface** (`extract.rs::footprint`): after the pad loop, walk `fp_line`/`fp_arc`
children; for any on `Edge.Cuts`, transform by the footprint's `(at, rot)` (reuse
`pads.rs::absolute_center` for the placement + the pinned rotation for direction) and push
`RawOutlinePrim`. The transform is the **same** float-proposes/exact-disposes path; the
footprint rotation 90°-multiple fast path (`pads.rs:151-162`) keeps most exact.

Also handle `fp_poly` / `fp_circle` on Edge.Cuts the same way (poly → line chain, circle →
arc pair per §1.6).

**Refusal:** none new — if the transformed prims still don't close, the existing
`check_degrees` open-outline diagnostic (`outline.rs:145-197`) fires with coordinates.

**Determinism/flag-off:** boards whose outline is top-level `gr_*` (all six baselines) never
enter the footprint-graphic branch → byte-identical. Gate: `t_fp_outline` on a board that
uses footprint-carried Edge.Cuts (ecp5-mini or CNH).

### 1.8 embedded_fonts and future-token skip policy — the SOUNDNESS taxonomy

The central question the mandate poses: **when is skipping an unknown token SOUND?**

The crate's architecture already answers it (`sexpr.rs:1-9`, `extract.rs:249-268`):
tokens fall into three classes by their **routing semantics**, and the discipline is:

| Class | Definition | Policy | Why sound |
|---|---|---|---|
| **A. Inert** | Token contributes NO copper, NO keepout, NO outline, NO rule. Cosmetic/metadata: `embedded_fonts`, `gr_text`, `property`, `tstamp`/`uuid`, `descr`, `tags`, `paper`, `title_block`, `embedded_files`, silk/fab/paste graphics, `zone` `(fill …)` visual cache. | **Skip = pass-through, preserve verbatim.** No warning needed (or a low-noise "N inert tokens preserved"). | It cannot affect any legality predicate. Byte-preserved so emit round-trips. This is the DEFAULT for everything not in the consumed list (`extract.rs:251`,`267`). |
| **B. Copper/geometry-bearing, RECOGNIZED** | A token we KNOW carries routing meaning: `segment`, `via`, `pad`, `zone` fill, `gr_arc`, netclass, rule. | **Consume** (this whole doc extends the set). | Must be modeled or the board is mis-measured. |
| **C. Copper/geometry-bearing, UNRECOGNIZED** | A NEW token in a future KiCad version that MIGHT carry copper/keepout/rule meaning we don't understand — e.g. a hypothetical `(teardrop …)` top-level copper, `(net_tie …)`, `(group …)` with copper members, backdrill annotations. | **REFUSE with taxonomy diagnostic** (§6 `unknown-copper-token`), UNLESS on the allowlist that proves inertness. | Skipping a token that turns out to be copper would silently UNDER-measure clearance → an illegal board reported as legal. That violates honest-refusal. |

**The decision procedure (new `extract.rs::classify_unknown`):** at the top-level walk,
any list token whose name is **not** in the consumed set AND **not** in the
`INERT_ALLOWLIST` is checked for a copper signature: does it or any descendant carry a
`(layer …)` naming a `*.Cu` layer, or a `(net …)` reference, or a `(width …)`? 

- **No copper signature** → class A, pass-through (safe: it's metadata).
- **Has copper signature but unknown name** → class C, **refuse** with
  `unknown copper-bearing token '<name>' at offset N (carries a *.Cu layer / net ref this
  version does not model)` (nearest: "a board using only modeled copper primitives, or file
  an ingest coverage request"). 

This is the principled answer: **skipping is sound iff the token provably touches no
copper, no keepout, no outline, and no rule.** `embedded_fonts`/`embedded_files` are class
A (verified: they carry base64 blobs, no `*.Cu`, no net) → skip. A future copper token is
class C → refuse honestly rather than mis-measure.

**net_tie** deserves a note: a `net_tie` pad deliberately shorts two nets. Today that would
either mis-attribute copper or refuse. Policy: **refuse** with a specific diagnostic
(`net-tie-unsupported`, §6) — silently routing across a net tie could bridge nets. Deferred
to a future capability (M-CAP-NETTIE).

**Spec surface:**
```rust
// extract.rs
const INERT_ALLOWLIST: &[&str] = &[
    "gr_text","gr_text_box","property","tstamp","uuid","descr","tags","paper",
    "title_block","embedded_files","embedded_fonts","group","image","dimension",
    "generator","generator_version","host","page","sheet", /* … audited inert */ ];
fn classify_unknown(w:&Walk, e:&SExpr) -> Class { /* copper-signature scan */ }
```

**Determinism/flag-off:** the copper-signature scan is a pure structural walk (no float).
All six baselines contain only class A unknowns (metadata) + the consumed set → the scan
never refuses them → byte-identical. Gate: `t_classify_metadata` (embedded_fonts passes),
`t_classify_refuses_fake_copper` (a synthetic `(mystery (layer "F.Cu") (net 3))` refuses).

---

## 2. Rules extraction — netclasses/DRC → per-net BoardSpec synthesis

This makes `spec.rs:194-196`'s "rules ingestion is production scope" real. Today the spec
**sidecar** is authored by hand (`runner.rs:133-146` refuses if absent). Universal
ingestion means: **synthesize `BoardSpec` from the board's own `(net_class …)` / `(setup …)`
tables**, so no sidecar authoring is needed for a stock board.

### 2.1 What KiCad carries (the source tokens)

- **Netclasses:** KiCad 6-7: `(net_class "Default" … (clearance C)(trace_width W)(via_dia D)
  (via_drill K)(uvia_dia)(uvia_drill)(diff_pair_width)(diff_pair_gap)(add_net "NAME")…)` in
  the top level or in `(setup)`. KiCad 8-9: netclasses migrated to a project file
  (`.kicad_pro` `net_settings`), with **`(net_class_pattern)`** membership by net-name glob
  inside the board or a `net` carrying its class. Ingestion reads the board's copy where
  present; when only the `.kicad_pro` has it, we read the sibling `.kicad_pro` JSON (new,
  §2.4).
- **Board setup:** `(setup (pad_to_mask_clearance)(solder_mask_min_width)
  (grid_origin)(...))` and the design-rule constraints. Custom DRC rules live in a
  `.kicad_dru` sibling (KiCad 7+): `(rule "name" (constraint clearance (min "0.2mm"))
  (condition "A.NetClass == 'HV'"))`.
- **Via catalog:** every distinct `(via_dia, via_drill)` used by netclasses + any
  `(via (size)(drill))` present in existing copper → the board's real via menu.

### 2.2 Spec surface — the synthesis crate

New module `dave_bench::ingest_rules` (lives in `bench` because `BoardSpec` and
`runner::rules_for` already live there — reuse-first, one rules path):

```rust
// bench/src/ingest_rules.rs
pub struct NetClass {
    pub name: String,
    pub clearance_nm: i64, pub trace_width_nm: i64,
    pub via_dia_nm: i64, pub via_drill_nm: i64,
    pub uvia_dia_nm: Option<i64>, pub uvia_drill_nm: Option<i64>,
    pub diff_pair_width_nm: Option<i64>, pub diff_pair_gap_nm: Option<i64>,
    pub members: Vec<String>,        // explicit add_net + pattern matches
    pub patterns: Vec<String>,       // net_class_pattern globs
}
pub struct BoardRules {
    pub classes: Vec<NetClass>,
    pub default_class: NetClass,
    pub global_clearance_nm: i64,    // setup min
    pub edge_clearance_nm: i64,      // (setup) copper-to-edge
    pub via_menu: Vec<(i64,i64)>,    // (dia, drill) distinct set
    pub custom_dru: Vec<DruRule>,    // parsed .kicad_dru constraints
    pub provenance: RulesProvenance, // which file each value came from
}
pub struct DruRule { pub name:String, pub constraint:DruConstraint, pub condition:String }
pub enum DruConstraint { Clearance{min_nm:i64}, TrackWidth{min_nm:i64,max_nm:Option<i64>},
                         ViaDiameter{min_nm:i64}, HoleClearance{min_nm:i64}, /* … */ }

/// The synthesis entry point: board + siblings → a complete BoardSpec, no sidecar.
pub fn synthesize_spec(board: &BoardBundle, board_path: &Path)
    -> Result<(BoardSpec, BoardRules), String>;
```

### 2.3 Synthesis algorithm → BoardSpec (exact field mapping)

`synthesize_spec` fills the existing `BoardSpec` (`spec.rs:101-179`) so that
`runner::rules_for` / `space_opts` need **zero** hand authoring:

| BoardSpec field | Synthesized from | Rule |
|---|---|---|
| `width_nm` | `min` over class `trace_width_nm` | the tightest track width = the grid/wall floor. |
| `clearance_nm` | `min` over class `clearance_nm`, and any `.kicad_dru` clearance `min` | the tightest copper-copper clearance. |
| `wall_clearance_nm` | `(setup)` copper-to-edge, else `max(clearance_nm, DEFAULT_EDGE)` | edge margin. |
| `via_drill_nm`, `via_size_nm` | the **smallest** via in `via_menu` (default routing via) | the through type injected by `inject_via_catalog`. |
| `grid_pitch_nm` | `gcd`-informed: `max(width_nm+clearance_nm, min_via_pitch)` snapped to a routing grid; provenance-noted as synthesized | must divide cleanly; see determinism. |
| `net_physics` (per-net) | class membership → `NetPhysicsSpec` when the class carries impedance/current hints (rare in stock boards; usually empty) | mostly empty → degenerate boxes (bit-identical routing). |
| `pairs` | diff-pair detection §2.5 → `PairSidecar` with `gap_nm` from class `diff_pair_gap_nm` | one per detected _P/_N pair. |
| `extra_vias` | `via_menu` minus the default → blind/buried types by span | only when spans differ (microvia dia < through dia). |
| `expect` | `"routable"` (synthesis never asserts tight/infeasible) | conservative. |
| `net_boxes` | per-net `(lo,hi)` from class `trace_width_nm` when a class sets a width band | usually degenerate `[w,w]`. |

**Per-net clearance/width tables → the verifier.** `runner::rules_for` (`runner.rs:149-164`)
today takes ONE `clearance_nm`. Netclass boards have **per-class** clearance. Extend
`VerifyRules` (crate: dave-verify) with an optional per-net clearance override map:

```rust
// dave_verify::VerifyRules gains:
pub per_net_clearance_nm: BTreeMap<u32, i64>,   // net id → clearance (empty = use global)
pub per_pair_clearance_nm: BTreeMap<(u32,u32), i64>, // class-pair overrides (HV etc.)
```

**Verify gate (violation kind, exact predicate).** The existing `TraceTrace` /
`TraceObstacle` checks compare copper separation against `clearance_nm`. The extended
predicate, for two copper items of nets `a`, `b`:
```
required = max( per_net_clearance_nm.get(a) ∨ global,
                per_net_clearance_nm.get(b) ∨ global,
                per_pair_clearance_nm.get((class(a),class(b))) ∨ 0,
                custom_dru clearance applying to (a,b) )      // ALL as i64 nm
violation ⟺  dist²(copper_a, copper_b)  <  (w_a/2 + w_b/2 + required)²   // exact i128
```
This is the **same exact i128 comparison** already in the verifier (`dist2` vs a squared
threshold) — we only widen the source of `required`. Floats never enter. The DRU `condition`
strings are compiled to a small predicate DSL over net class / net name at ingest (§2.6),
not evaluated as strings at verify time.

**Determinism:** all values are integer nm read from the file. `grid_pitch_nm` synthesis
uses only integer arithmetic (`gcd`, `max`); no float. Class ordering is by name (BTree).
The synthesized `BoardSpec` serializes to a canonical JSON we can snapshot.

**Flag-off / bit-identity:** synthesis is a **fallback** — `load_spec` (`runner.rs:133`)
still prefers an explicit sidecar when present. So every board that ships a `.spec.json`
today is byte-identical. Synthesis only activates when the sidecar is absent (today: hard
refuse). New behavior strictly expands the accepted set. Gate: for each baseline board that
HAS a sidecar, assert `synthesize_spec` produces a spec whose `space_opts()` +
`rules_for()` are **equal** to the hand sidecar's (test `t_synth_matches_sidecar` — proves
the synthesizer is a faithful superset, not a behavior change).

### 2.4 `.kicad_pro` / `.kicad_dru` sibling ingestion

KiCad 8-9 moved netclasses to `<board>.kicad_pro` (JSON `net_settings.classes`) and custom
rules to `<board>.kicad_dru` (s-expr). `synthesize_spec` reads these siblings **if present**:
- `.kicad_pro`: parse JSON, extract `net_settings.classes[]` and `net_settings.
  netclass_patterns[]`. New tiny serde struct; no external dep (serde_json already used,
  `pipeline.rs:108`).
- `.kicad_dru`: parse with the **same `sexpr.rs` reader** (reuse — it's a general s-expr
  reader). Extract `(rule …)` → `DruRule`.

**Refusal:** a `.kicad_dru` `condition` we cannot compile (§2.6 unknown operator) →
**refuse** `unsupported DRC rule condition '<expr>' in <file>` rather than ignore it
(ignoring a clearance rule could pass an illegal board). Enumerated §6 `dru-condition`.

**Provenance:** `RulesProvenance` records, per value, `{board | kicad_pro | kicad_dru |
synthesized-default}` — surfaced in the report so a human sees exactly where each number
came from (honesty-ledger discipline, BRIEF §"Pipeline discipline").

### 2.5 Differential-pair detection from net names

**Spec surface** (`ingest_rules::detect_pairs`):
```rust
pub fn detect_pairs(nets: &[Net], classes: &[NetClass]) -> Vec<PairSidecar>;
```
**Algorithm (deterministic, name-driven):** for each net name, strip a **suffix** matched
against an ordered rule list, producing a `(base, polarity)`:
- `_P`/`_N`, `_p`/`_n` (case-sensitive pass then insensitive)
- `+`/`-` (e.g. `USB_D+`/`USB_D-`)
- `_DP`/`_DN`, `P`/`N` only when preceded by a separator, `+`/`−`
- KiCad-native `(diff_pair)` hint: if a netclass or `.kicad_pro` explicitly pairs them,
  that WINS over name heuristics.

Group by `base`; a base with exactly one `P` and one `N` member → a pair. Emit
`PairSidecar { net_p, net_n, skew_budget_nm, gap_nm }` where `gap_nm` = the pair's netclass
`diff_pair_gap_nm` (Some → used directly, `runner.rs:50-51`), and `skew_budget_nm` =
class-derived or a conservative default (e.g. 5×width). **Ambiguity is refused, not
guessed:** a base with 3+ polarity members, or a `P` with no `N`, → **not** paired, and a
warning-datum `ambiguous diff-pair candidate 'BASE' (members: …) — routed as singles`.
That is sound (routing as singles is always legal; only skew optimization is skipped) and
honest.

**Determinism:** suffix rules applied in fixed order; grouping via BTree by base name.
No float. **Flag-off:** baseline boards ship explicit `pairs` in their sidecar → synthesis
not consulted → bit-identical. Gate: `t_detect_pairs` on the DDR boards (gauntlet #6-8,
which are wall-to-wall `DQ0_P/DQ0_N`-style names) — this is the payoff feature for the
length-tuning proving grounds.

### 2.6 DRU condition mini-compiler

`.kicad_dru` conditions are a small expression language: `A.NetClass == 'HV'`,
`A.NetClass != B.NetClass`, `A.Net == 'GND'`, `A.insideCourtyard('X')`, boolean `&&`/`||`.
Compile the supported subset to:
```rust
enum DruCond { NetClassEq(String), NetClassNe /*A≠B*/, NetEq(String),
               And(Box<DruCond>,Box<DruCond>), Or(Box<DruCond>,Box<DruCond>), Always }
```
Anything outside the subset (courtyard/area predicates, geometric functions) → **refuse**
the rule (§2.4), because silently dropping a geometric DRC could pass an illegal board.
This keeps the untouchable "honest refusal" intact: we never pretend to enforce a rule we
don't understand.

---

## 3. Existing-copper modes

Three modes, selected by CLI flag on `dave route`, all sound. Today only "strip" is wired
(default, `emitk.rs` strip path) and `--respect-existing` is **reserved but not connected to
verify** (`kicad.rs:399-411` supplies the warning but `from_routing` at `spec.rs:172`
ignores existing copper — this is the §4 bug's sibling).

### 3.1 The three modes (spec surface)

`RouteArgs` (crate: run, `pipeline.rs:38-50`) gains:
```rust
pub existing_mode: ExistingMode,   // default StripAndReroute (today's behavior)
pub enum ExistingMode {
    StripAndReroute,   // excise all pre-existing copper, route every net from pads (today)
    RespectAsObstacles,// keep pre-existing copper as immovable obstacles; route all nets
    IncrementalComplete// keep pre-existing copper; route ONLY nets with no/partial copper
}
```

### 3.2 StripAndReroute (default — unchanged)

Emit strip mode (`EmitPolicy{strip_existing:true}`), verify against routing only. This is
what the manual recipe's "strip pre-existing segments" did by hand; now it's the default
mode wired end-to-end (and §4 fixes the fidelity bug so it works without hand-stripping).

### 3.3 RespectAsObstacles

Pre-existing segments/vias become **immovable copper obstacles of their own net** that the
router must clear (like foreign pads). Every net is (re)routed; existing copper of net N is
BOTH a clearance obstacle for other nets AND a valid attachment target for net N.

**Where it lives:**
- `dave_space::build_space` (`pipeline.rs:182`) gains existing copper as obstacles: each
  `ExistingSegment` → a fattened rectangle obstacle on its layer at `net`; each
  `ExistingVia` → a via-span obstacle. New `SpaceOpts.existing: &ExistingCopper` +
  `build_space` branch.
- **Verify** must count existing copper too. This is the crux (and where §4's fix pays
  off): `CopperSet` must include the existing copper. New constructor:
  `CopperSet::from_routing_plus_existing(&routing, &bundle, &existing)` — the union. Then
  in-memory verify and re-parsed verify BOTH see routing+existing → they agree (§4).

**Verify gate:** identical predicates (`TraceTrace`, `TraceObstacle`), now over the union
copper set. An existing-vs-new same-net overlap is legal (same net); existing-vs-new
different-net closer than clearance → `TraceTrace`. Exact i128, unchanged.

### 3.4 IncrementalComplete — the killer feature

Route ONLY the nets that are not already fully connected, leaving existing routed nets
untouched. "Route the 12 stragglers around the 800 already-routed nets."

**Algorithm:**
1. Ingest existing copper (typed, already done).
2. **Connectivity analysis** (new `dave_space::connectivity`): for each net, union-find
   over {its pads} ∪ {its existing segments/vias} under geometric touch (exact endpoint
   coincidence + via-at-pad). A net is **complete** iff all its pads are in one component.
   - Complete nets → their copper is **frozen** (RespectAsObstacles treatment, never
     re-routed).
   - Incomplete/unrouted nets → the router's work list; their **existing partial copper is
     kept as a fixed obstacle+attachment** and routing completes the remaining components.
3. Route only the work list; emit **append-only** (existing copper stays, new copper
   appended — this is the natural `EmitPolicy::default()` append path, `emitk.rs:74` strip
   off).
4. Verify the union.

**Spec surface:**
```rust
// dave_space
pub struct Connectivity { pub complete: BTreeSet<u32>, pub partial: BTreeMap<u32, Vec<Component>> }
pub fn analyze_connectivity(bundle:&BoardBundle, existing:&ExistingCopper) -> Connectivity;
// RouteConfig gains:
pub route_only: Option<BTreeSet<u32>>,  // None = all nets (today); Some = incremental work list
```
The router already orders nets deterministically; `route_only` filters the work list. Nets
not in the list are skipped (their existing copper is obstacle-only).

**Verify gate:** the union `CopperSet` (existing complete + existing partial + new). A
complete net contributes only obstacles+its own copper (measured for self-consistency, e.g.
`OutsideOutline`, `ViaKeepout` still checked on existing copper — if the INPUT board has a
pre-existing violation, we report it honestly, not hide it). **Opens predicate:** a net is
open iff its union copper doesn't connect all pads — so a partial net the router failed to
complete is an honest `open`, never fake success.

**Determinism:** union-find over exact integer coincidence; work-list is a sorted set. No
float. **Flag-off / bit-identity:** default mode is `StripAndReroute` == today. A board with
zero existing copper routes identically in all three modes (the existing set is empty →
union = routing → same bytes). Gate: `t_incremental_cnh` on CNH (gauntlet #10, ships
unrouted — every net is a work-list net, so IncrementalComplete ≡ StripAndReroute there,
proving equivalence on the empty-existing case) and a synthetic board with 1 pre-routed +
1 unrouted net (proves only the straggler is touched, existing bytes preserved).

---

## 4. EMIT FIDELITY divergence (pipeline.rs:252) — root cause + fix

### 4.1 Root cause (traced in code)

The tripwire (`pipeline.rs:252-272`) compares:
- `mem_report = verify(&bundle, CopperSet::from_routing(&rr.routing, &bundle), &rules)`
  (`pipeline.rs:244`) — copper = **the routing only** (`spec.rs:172-252`), and
- `out.0` = the stage-5 report = `verify(&emitted, CopperSet::from_existing(&emitted.
  existing), &rules)` (`pipeline.rs:314`, `stage5_from`) — copper = **everything the
  re-parsed emitted file calls "existing."**

`ceiling_io_kicad::emit` at `pipeline.rs:246` uses `EmitPolicy::default()` →
`strip_existing = false` (`emitk.rs:33-37,74`). So the emitted file = **input file
(including any pre-existing `(segment …)`/`(via …)`) + appended routing**. On re-parse
(`stage5_from`, `pipeline.rs:288`), ALL copper — pre-existing PLUS appended — lands in
`emitted.existing` (`extract.rs:712-788` collects every `segment`/`via`). Therefore:

```
from_existing(emitted)  =  pre_existing_copper  ∪  routing
from_routing(routing)   =                          routing
```

**They differ by exactly `pre_existing_copper`.** If the input board has ANY pre-existing
copper, the two DRC/open counts diverge and the run aborts INTERNAL — which is precisely why
the manual recipe says "strip pre-existing segments/vias (else EMIT FIDELITY divergence)."
It is not a real fidelity failure; it's an **apples-to-oranges comparison**: the in-memory
side forgot the pre-existing copper that the default append emit leaves in the file.

Second, subtler contributor: even with zero pre-existing copper, a divergence can arise if
emit **re-quantizes** a coordinate differently than the in-memory model holds it — but the
D-041 un-centering (`emitk.rs:139-146`) is exact i128 and `nm_to_mm_string` is the exact
codec, so for segments/vias this is a true no-op. The pre-existing-copper mismatch is the
whole bug on the committed boards.

### 4.2 The fix

The correct invariant: **the copper the in-memory check measures must be exactly the copper
the emitted file will present on re-parse, under the chosen emit policy.** Make the
CopperSet a function of the emit mode:

| Mode (§3) | Emit policy | In-memory CopperSet must be |
|---|---|---|
| StripAndReroute | `strip_existing:true` | `from_routing(routing)` (existing excised → re-parse sees only routing) ✓ matches |
| RespectAsObstacles | `strip_existing:false` (append) | `from_routing_plus_existing(routing, existing)` |
| IncrementalComplete | `strip_existing:false` (append) | `from_routing_plus_existing(routing, existing)` |

**Two concrete changes:**

1. **Default emit becomes strip in the product pipeline.** In `run_route`
   (`pipeline.rs:246`), pass `EmitPolicy { strip_existing: matches!(mode,
   StripAndReroute), .. }` instead of `emit(..)`'s default. For StripAndReroute this makes
   the emitted file = board-minus-existing + routing, so re-parse `from_existing` = routing
   = `from_routing`. **The divergence vanishes for the default mode on any board with
   pre-existing copper** — no hand-stripping needed.

2. **The in-memory CopperSet mirrors the mode.** Replace `pipeline.rs:244`:
   ```rust
   let mem_copper = match args.existing_mode {
       StripAndReroute        => CopperSet::from_routing(&rr.routing, &bundle),
       RespectAsObstacles |
       IncrementalComplete    => CopperSet::from_routing_plus_existing(
                                     &rr.routing, &bundle, &bundle.existing),
   };
   let mem_report = verify(&bundle, &mem_copper, &rules);
   ```
   and correspondingly `stage5_from` (`pipeline.rs:314`) already uses
   `from_existing(&emitted.existing)` which, in append modes, IS routing+existing — so both
   sides match. For strip mode, emitted existing = routing only — both sides match.

**The tripwire stays** (`pipeline.rs:252-272`) — it's a genuine Law-2 guard against real
emit bugs (coordinate re-quantization, dropped primitives). We're not weakening it; we're
making the two inputs it compares actually comparable. After the fix it fires ONLY on a true
divergence (e.g. a future arc-emit rounding bug), which is exactly its job.

### 4.3 New CopperSet constructor (crate: dave-verify / dave-bench spec.rs)

```rust
// spec.rs, next to from_routing / from_existing
pub fn from_routing_plus_existing(routing:&Routing, bundle:&BoardBundle,
                                  existing:&ExistingCopper) -> CopperSet {
    let mut c = CopperSet::from_routing(routing, bundle);
    let e = CopperSet::from_existing(existing);
    c.segs.extend(e.segs); c.vias.extend(e.vias);
    c   // arcs/intake unchanged; existing copper carries no arcs (emit refuses arc tracks)
}
```
Order: routing first, then existing — deterministic, and the verifier is order-independent
in its pairwise scan, so no bit-drift.

### 4.4 Determinism / flag-off / test

- **Flag-off / bit-identity:** the six baseline boards have **zero pre-existing copper**
  (they're generator fixtures routed from scratch). So `strip_existing:true` excises
  nothing and `from_routing_plus_existing` = `from_routing`. Emitted bytes and reports are
  **byte-identical to today**. Proven by re-running the bench: SHA match required.
- **Test `t_emit_fidelity_existing`:** synthetic board = 1 net with a hand-placed pre-existing
  segment + 1 unrouted net. (a) StripAndReroute: assert emitted file contains NO original
  segment and the tripwire does not fire. (b) RespectAsObstacles: assert emitted contains
  BOTH, `mem_report == stage5 report`, tripwire silent. This board is the regression guard
  that would have caught the bug and that unlocks every real gauntlet board (all of which
  carry pre-existing copper the moment we stop hand-stripping).

---

## 5. Stackup synthesis when absent — extend to arbitrary layer counts

Already present (`defaults.rs`, `kicad.rs:203-219`) and already handles arbitrary copper
counts (`defaults.rs:24-49` loops the layer-name table). Two extensions for universality:

### 5.1 Impedance-aware default when netclasses demand controlled Z

When a synthesized `BoardSpec` (§2) has impedance requests but the file had **no stackup**,
the flat "1.6 mm / n−1 gaps" default (`defaults.rs:26`) will not hit target impedance. Keep
the geometry default but **record a provenance warning** that impedance boxes are computed
against a synthesized stackup and are advisory, not fabricator-confirmed:
`stackup synthesized (no (stackup) in file): 1.6mm FR4 split over N-1 dielectrics —
controlled-impedance widths are advisory until a real stackup is supplied`. This preserves
honest-refusal: we don't pretend a synthesized stackup yields fab-accurate impedance.

### 5.2 Standard-stackup templates by layer count

For common counts (4/6/8/10/12), a flat even split is electrically implausible (real
boards put thin prepreg near outers, thick core center). Add a **template table** keyed by
copper count that sets per-dielectric heights summing to `general_thickness` (or 1.6 mm):

```rust
// defaults.rs
pub fn default_stackup_templated(copper_names:&[String], total_nm:i64) -> Vec<StackupLayer>;
// e.g. 6-layer: [outer-prepreg 0.1mm][core 0.3][center-core 0.6][core 0.3][prepreg 0.1] …
```
This is a **documented approximation** (already the crate's stated posture, `defaults.rs:5`)
with provenance. **It does not affect legality** — stackup drives impedance/width boxes,
which are `WidthOutOfBox` verify-gated against the SAME synthesized numbers, so the board is
self-consistent. It affects fab-accuracy, which the provenance note honestly flags.

**Determinism/flag-off:** template selection is a pure function of layer count + total
thickness (integer split with the remainder assigned to the center core deterministically).
Boards WITH a real `(stackup)` never enter this path → byte-identical. The existing
`stackup_defaulted` provenance flag (`kicad.rs:86`) already surfaces the substitution.
Gate: `t_stackup_template_6l` sums to total, copper indices correct.

---

## 6. Refusal taxonomy — every hard-refuse case with its exact diagnostic

Universal ingestion means **most** of today's refusals become acceptance. What remains is
the honest-refusal set: cases where accepting would risk an unsound (illegal-but-reported-
legal) board, or where we genuinely lack the capability and must not fake it. Each row: the
condition, the exact diagnostic (message + `nearest` remedy), and whether it's a HARD
refuse (InputError, unroutable) or a SOFT/UNDECIDED (routed-around or reported, never wrong).

| # | Case | Kind | Diagnostic (message → nearest) | File |
|---|---|---|---|---|
| R1 | Version outside `20171130..=20251231` | HARD | `unsupported kicad_pcb version N` → the window; N below 20171130 = pre-s-expr → "re-save in KiCad ≥4" | extract.rs version_gate |
| R2 | Version in `>20251231` (future) | SOFT | **accept**, provenance `version N above validated window — best-effort grammar` | §1.0 |
| R3 | Plated pad (`smd`/`thru_hole`/`connect`) with no `*.Cu` layer | HARD | `plated pad '<name>' on no copper layer` → "at least one *.Cu layer" | extract.rs:538 (narrowed) |
| R4 | Copper-bearing pad shape genuinely unmodelable (none remain after §1.2 — custom now handled) | — | eliminated | — |
| R5 | Sub-µm pad (`sx<1000 ∨ sy<1000` nm) | HARD | `pad smaller than 1 µm is unsupported` → "pad sizes ≥ 0.001 mm" (unchanged — below construction granularity, dropping = unsound) | extract.rs:489 |
| R6 | Degenerate outline: open ring (gap > `TOL_OUTLINE_NM`) | HARD | `open outline, gap at (x,y) mm: dangling endpoints … gap G mm` → "a closed Edge.Cuts ring" (unchanged, coords named) | outline.rs:145 |
| R7 | Outline degree ≥ 3 (branching) | HARD | `outline junction of degree ≥ 3 at (x,y) mm` → "every vertex joins exactly two primitives" | outline.rs:151 |
| R8 | Non-simple (self-intersecting) outline | HARD | `outline is not simple: {Cross\|Overlap} between edge … and edge …` → "a simple outline" | outline.rs:484 |
| R9 | Degenerate `(angle)` arc: zero sweep or zero radius | HARD | `degenerate (angle) arc: zero sweep or zero radius at (x,y) mm` → "nonzero angle and radius" | §1.1 |
| R10 | gr_circle/gr_curve outline degenerate (r≤0 / collinear controls, <2 pts) | HARD | `degenerate gr_circle outline (zero radius)` / `bezier collapses to a point` | §1.6 |
| R11 | Unknown **copper-bearing** token (class C, has `*.Cu`/`net`/`width`, name not modeled) | HARD | `unknown copper-bearing token '<name>' at offset N (carries a *.Cu layer / net ref this version does not model)` → "route with modeled primitives, or file an ingest coverage request" | §1.8 classify_unknown |
| R12 | `net_tie` pad (deliberate net short) | HARD | `net-tie pad '<name>' shorts nets A,B — routing across net ties is unsupported (M-CAP-NETTIE)` → "remove the net tie or route it manually" | §1.8 |
| R13 | `.kicad_dru` condition outside the compilable subset (geometric/courtyard predicates) | HARD | `unsupported DRC rule condition '<expr>' in <file>` → "a clearance/width rule with a net/netclass condition" | §2.6 |
| R14 | Ambiguous diff-pair candidate (3+ polarity members, or unmatched P/N) | SOFT | warning-datum `ambiguous diff-pair 'BASE' (members …) — routed as singles` (legal, skew opt skipped) | §2.5 |
| R15 | Custom pad convex hull blocks an otherwise-legal route | SOFT/UNDECIDED | report: `net X UNDECIDED — blocked by conservative convex-hull of custom pad 'name'; concave decomposition (M-CAP-CONCAVE) not yet available` | §1.2 |
| R16 | roundrect rratio > 6 digits | SOFT | **accept**, warning `roundrect_rratio quantized to 1e-6 (rounded down, conservative)` | §1.3 |
| R17 | Sub-nm coordinate (>6 frac digits in a consumed number) | HARD | `bad number: TooManyFracDigits` → "quantize to 1 nm (D-049: sub-nm digits refused, never rounded)" (unchanged — rounding would be a silent legality change) | extract.rs:169 |
| R18 | > 64 copper layers | HARD | `more than 64 copper layers` → widen only with validated golden sample | extract.rs:329 |
| R19 | Undeclared net referenced by pad/seg/via | HARD | `reference to undeclared net N` → "a net declared by (net N \"name\")" (unchanged — a dangling net ref means the file is internally inconsistent) | extract.rs:790 |
| R20 | Stackup copper count ≠ layer-table count | HARD | `stackup names X copper layers but the (layers) table has Y` → "a consistent stackup" (unchanged) | extract.rs:359 |

**Principle enforced across the table:** a refusal is HARD only when accepting could
mis-measure legality (R3, R5, R11, R12, R13, R17, R19) or when geometry is genuinely
unusable (R6-R10, R18, R20). Everything that can be **conservatively approximated** (custom
pads, rratio, future versions) is accepted with a recorded, honest degradation. Everything
that is a **capability gap but routes legally around** (R14, R15) is SOFT/UNDECIDED, never a
silent wrong answer. This is the untouchable "honest refusal (UNDECIDED with reason, never
fake success)" made exhaustive.

---

## 7. Interim `tools/ingest.py` contract — the Gauntlet fleet's tool TODAY

The Gauntlet fleet builds a Python pre-processor **today** from BRIEF's proven recipe, to
route real boards before the Rust work lands. This design is its **superset**: the py tool
must do a subset of §1-§5, transparently, and must NEVER do anything the Rust path wouldn't,
so a board processed by ingest.py and then by dave gives the same verdict as the eventual
native path. Contract:

### 7.1 CLI

```
python tools/ingest.py INPUT.kicad_pcb  --out OUTPUT.kicad_pcb
                                         --spec-out OUTPUT.spec.json
                                         [--mode strip|respect|incremental]   # default strip
                                         [--report OUTPUT.ingest.json]        # what it did, why
```
Exit 0 = produced a dave-ingestible file + spec. Exit 2 = HARD refusal (prints the §6
diagnostic that the Rust path WOULD print — same message text, so behavior converges).
Never exit 0 on a board the Rust path would refuse.

### 7.2 Transformations (each mirrors a §-section; each logged to `--report`)

| ingest.py step | Mirrors | Rule (must match Rust) |
|---|---|---|
| Version token bump to `20240108` **only if original ∈ old epoch**, recorded | §1.0 | The bump is a **transport shim** so today's narrow-window Rust parser accepts it; the report records the TRUE original version. MUST NOT bump a version whose grammar the shim didn't actually normalize. |
| Old `(angle)` arc → mid-format `(start)(mid)(end)` | §1.1 | EXACT mid-conversion math from §1.1 (center=old start, sweep sign = KiCad CW-positive). Golden-checked against §1.1's `t_old_arc_quarter`. |
| gr_circle → two mid arcs; gr_curve → flattened lines at sag | §1.6 | interior-side flatten; same sag budget `TOL_SAG_NM`. |
| fp_line/fp_arc on Edge.Cuts → hoisted gr_* in board frame | §1.7 | apply footprint (at,rot); 90°-mult exact. |
| Custom pad → convex-hull `gr_poly` **as a real polygon**, NOT a rect | §1.2 | **Supersedes** BRIEF's "custom pad → rect" recipe — rect is unsound (false clearance). The hull is conservative-correct. This is the single biggest divergence from the manual recipe and MUST be the hull. |
| NPTH / no-copper pad → keepout zone (tracks+vias not allowed), NOT `*.Cu` patch | §1.5 | **Supersedes** BRIEF's "no-copper pads get `*.Cu`" — that fakes copper. Keepout disk is correct. |
| roundrect rratio > 6 digits → truncate **down** to 6 | §1.3 | round DOWN (conservative), matching §1.3, not arbitrary truncation. |
| Strip / preserve zones per `--mode` | §1.4, §3 | strip mode: remove `(zone)` pours (repour is out of py scope, note it); respect/incremental: keep. NEVER silently drop a keepout zone. |
| Strip / keep existing `(segment)(via)` per `--mode` | §3, §4 | strip: remove (matches §4 fix's strip emit); respect/incremental: keep + emit spec so dave uses union verify. |
| Close outline within `TOL_OUTLINE_NM` (snap dangling endpoints) | §1, outline.rs | ONLY snap within tolerance; a gap > tol → **refuse** with R6's message, never invent a closing edge. |
| Synthesize `.spec.json` from netclasses/stackup/DRU | §2 | fill `BoardSpec` per §2.3 mapping; detect diff pairs §2.5; provenance in `--report`. |
| Synthesize stackup if absent | §5 | templated per §5.2; provenance note. |

### 7.3 Hard invariants for the py tool (so it stays a faithful subset)

1. **Never produce a file dave would mis-measure.** Every geometric approximation must be
   **conservative in the sound direction** (obstacles grow, terminals shrink, radii round
   down, outlines shrink). The py tool has no exact verifier, so it must lean conservative
   and let dave's exact i128 checks dispose.
2. **Refuse exactly what §6 refuses, with §6's text.** No "best effort" acceptance of R3,
   R11, R12, R13, R17, R19. If ingest.py can't make a sound file, it exits 2 with the
   diagnostic — same honesty contract as Rust.
3. **Emit a machine-readable `--report`** listing every transform with before/after and the
   §-section, so the Gauntlet fleet (and the native-path validation) can diff py behavior
   against the Rust design and catch drift.
4. **The spec it writes is the spec the native synthesizer would write** — same field
   mapping (§2.3). When native `synthesize_spec` lands, `t_synth_matches_ingest_py` asserts
   the two agree on the gauntlet boards; any mismatch is a bug in one of them.

The py tool is **temporary scaffolding**; §1-§5 make it unnecessary. But because it emits a
report and obeys the same refusal set and the same conservative-direction rule, a board it
processes converges to the same verdict as the native path — which is the whole point of
making this design its superset.

---

## 8. Determinism, flag-off bit-identity, and test plan (consolidated)

### 8.1 Determinism story (whole design)

Every new float in this design (arc rotation §1.1, Bézier flattening §1.6, custom-pad fan
§1.2, footprint rotation §1.7) reuses the crate's existing **float-proposes / exact-i128-
disposes** contract (D-047/D-048): the float snaps to nm via `round_nearest_pair`, and an
**exact integer predicate** (`orient`, `dist2_*`, circumcenter i128 numerators, convexity)
decides legality. No new floating value ever enters a legality decision, a certificate, or a
bound. Rules synthesis (§2), connectivity (§3.4), pair detection (§2.5), NPTH keepouts
(§1.5) are **pure integer** — no float at all. Ordering everywhere is by BTree/sorted keys.
Therefore: same seed ⇒ byte-identical, CPU==GPU unaffected (this is all pre-route ingest;
the GPU seam is downstream, W6-GPU). The four untouchables hold by construction.

### 8.2 Flag-off bit-identity (the safety proof)

The single most important property: **no committed board's routed bytes change.** Proof by
path:
- Version/epoch (§1.0): baselines are in `V7/V8` → same paths, new branches don't fire.
- New tokens (§1.1-1.7): baselines don't contain old arcs / gr_circle / bezier / custom
  pads / NPTH / footprint-outlines (they're clean generator fixtures) → branches dormant.
- rratio (§1.3): baselines have ≤6-digit rratios → exact path unchanged.
- Rules synthesis (§2): baselines SHIP sidecars → `load_spec` prefers them → synthesizer
  never consulted.
- Existing modes (§3): default = StripAndReroute; baselines have zero existing copper →
  strip excises nothing, union = routing.
- EMIT FIDELITY fix (§4): zero existing copper → `strip_existing:true` excises nothing,
  `from_routing_plus_existing` = `from_routing` → identical emitted bytes + report.
- Stackup (§5): baselines have real stackups → template path dormant.

**One CI gate proves it all:** `t_baseline_bit_identity` re-runs the six baseline boards
through the full `dave route` pipeline post-change and asserts SHA-256 equality of every
emitted `.routed.kicad_pcb` and every `report.md` against the pre-change snapshots. This is
the regression wall the build fleet runs on every commit (BRIEF §"regression-gate every
build phase").

### 8.3 Test plan (per section, gauntlet-anchored)

| Test | Section | Board / fixture | Asserts |
|---|---|---|---|
| `t_epoch_noop` | §1.0 | 6 baselines | epoch selection changes no bytes |
| `t_old_arc_quarter` | §1.1 | synthetic + Omega MSX #1 | (angle)→mid area matches mid-format equivalent |
| `t_custom_pad_hull` | §1.2 | synthetic cross pad | hull ⊇ true copper, terminal ⊆ anchor, exact verify passes |
| `t_rratio_quantize` | §1.3 | synthetic 17-digit rratio | quantized down, in [0,0.5], accepted |
| `t_zone_extract` | §1.4 | OrangeCrab #3 | pour net/layer/settings extracted, bytes preserved |
| `t_npth_keepout` | §1.5 | synthetic NPTH hole | keepout on all Cu, track cannot pass, no fake copper |
| `t_gr_circle_outline` | §1.6 | synthetic round board | closes via two arcs, area correct |
| `t_bezier_flatten` | §1.6 | synthetic gr_curve | interior-side, closed, ⊆ true region |
| `t_fp_outline` | §1.7 | ecp5-mini #2 or CNH | footprint-carried Edge.Cuts closes |
| `t_classify_metadata` / `t_classify_refuses_fake_copper` | §1.8 | synthetic embedded_fonts / fake copper token | A passes, C refuses with R11 text |
| `t_synth_matches_sidecar` | §2 | 6 baselines | synthesized spec ≡ hand sidecar (space_opts+rules) |
| `t_detect_pairs` | §2.5 | DDR #6-8 | _P/_N pairs found, ambiguous → singles+warning |
| `t_dru_condition` | §2.6 | synthetic .kicad_dru | supported compiles, geometric refuses R13 |
| `t_incremental_cnh` + `t_incremental_partial` | §3.4 | CNH #10 + synthetic | only work-list routed, existing preserved |
| `t_emit_fidelity_existing` | §4 | synthetic pre-existing copper | tripwire silent, mem==stage5 in all modes |
| `t_stackup_template_6l` | §5 | synthetic no-stackup 6L | template sums to total, indices correct |
| `t_baseline_bit_identity` | §8.2 | 6 baselines | SHA-identical emitted + report (THE gate) |
| gauntlet e2e | all | boards #1-10 | parse w/o manual surgery → route → KiCad DRC under board's own rules (BRIEF success bar) |

---

## 9. Effort estimate (agent-days)

Ranked by dependency order (each is a build-fleet work item with the §8.2 gate on every
commit). Agent-day = one focused Fable-5 agent session with build+test.

| Item | Section | Est. (agent-days) | Notes |
|---|---|---|---|
| EMIT FIDELITY fix + mode-aware CopperSet | §4 | **1.5** | small code, unblocks every real board; do FIRST |
| Existing-copper modes (strip wired, respect, incremental + connectivity) | §3 | **4** | connectivity union-find + space obstacles + route_only |
| Parser: old arcs, gr_circle, bezier, fp_* outlines | §1.1,1.6,1.7 | **4** | shared float-proposes/exact-disposes plumbing |
| Parser: custom pads → hull | §1.2 | **3** | convex hull + dual-polygon verify integration |
| Parser: NPTH keepouts + rratio quantize + version epochs | §1.0,1.3,1.5 | **2.5** | mostly localized branches |
| Parser: zone/pour extraction (typed) | §1.4 | **2** | extraction only; repour is FABREADY |
| Unknown-token soundness classifier + refusal taxonomy | §1.8,§6 | **2.5** | copper-signature scan + the 20-row diagnostic set |
| Rules synthesis: netclass/DRU/pro ingestion → BoardSpec + per-net verify | §2 | **6** | biggest; new module + VerifyRules extension + DRU compiler |
| Diff-pair detection | §2.5 | **1.5** | name heuristics + ambiguity refusal |
| Stackup templates + impedance provenance | §5 | **1** | table + provenance note |
| `tools/ingest.py` interim tool (Gauntlet fleet, parallel, TODAY) | §7 | **3** | subset; converges to native |
| Gauntlet e2e wiring + `t_baseline_bit_identity` harness | §8 | **2** | the regression wall |
| **Total (native Rust path)** | §1-6,8 | **~30** | excludes the parallel py tool |
| **Total incl. interim py tool** | all | **~33** | py runs in parallel, not on the critical path |

Critical path: §4 → §3 → §2 (rules) → gauntlet e2e. The parser-coverage items (§1) are
independently parallelizable once §4 lands. Recommend the build fleet take §4 solo first
(it unblocks honest measurement of every real board), then fan out §1 + §2 + §3 in parallel
with the §8.2 bit-identity gate enforced on every merge.

---

## 10. Summary — how this closes the mandate

- **Any board in, no manual surgery:** every step of BRIEF's manual recipe is replaced by a
  sound automated transform (§1) or superseded by a *correct* one (custom pad → hull not
  rect §1.2; NPTH → keepout not fake copper §1.5).
- **Rules from the board itself:** `spec.rs:194-196`'s "production scope" becomes
  `synthesize_spec` (§2) — netclasses, DRU, via menu, diff pairs, per-net clearance, all
  from the file, with provenance.
- **Existing copper, three honest modes** including the killer incremental-complete (§3).
- **EMIT FIDELITY root-caused and fixed** (§4): it was an apples-to-oranges CopperSet
  comparison against append-mode emit; strip-by-default + mode-mirrored CopperSet resolves
  it and deletes the hand-strip step.
- **Stackup for arbitrary counts** with templates + honest advisory provenance (§5).
- **Every remaining refusal enumerated** with exact text (§6), each justified as either
  soundness-preserving-hard or route-legally-around-soft — never a silent wrong answer.
- **Interim py tool** specified as a faithful, conservative subset that converges to the
  native path (§7).
- **Four untouchables intact:** exact i128 legality (all floats propose, i128 disposes),
  bit-determinism (integer/BTree ordering, `t_baseline_bit_identity`), honest refusal
  (§6 exhaustive), and route-or-certify (unchanged; UNDECIDED for soft gaps).

See also: [[Wave6/INDEX]] · [[Wave6/BRIEF]] · [[Wave6/AUDIT-BASELINE]]
