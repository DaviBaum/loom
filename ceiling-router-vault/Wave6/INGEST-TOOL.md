# INGEST-TOOL — tools/ingest.py, the universal KiCad board sanitizer

W6-INGEST first deliverable (built and proven 2026-07-17). Automates the wave-5
manual-surgery recipe from [[Wave6/BRIEF]] "Session facts" into one deterministic
tool. See also [[Wave6/AUDIT-BASELINE]] for the capability context.

- **Tool**: `C:/Users/Davi/loom/dave/tools/ingest.py` — Python 3.10, **stdlib only**.
- **CLI**: `python ingest.py IN.kicad_pcb OUT_DIR --name NAME [--keep-copper] [--no-smoke] [--dave PATH] [--pro PATH]`
- **Outputs**: `OUT_DIR/NAME.kicad_pcb`, `OUT_DIR/NAME.spec.json`,
  `OUT_DIR/NAME.ingest-report.json` (machine-readable transform log), `OUT_DIR/smoke/` (dave run artifacts).
- **Exit code**: 0 unless the dave smoke gate reports an ingest failure.

## Design stance

The tool is a *sanitizer in front of* dave's honest parser, never a bypass of it.
Every transform below exists because a specific refusal in
`C:/Users/Davi/loom/ceiling-router/crates/io-kicad` would otherwise fire (file:line
cited). The four untouchables are untouched: ingest.py edits only the *input* board
file before dave ever sees it; exact i128 legality, bit-determinism, and honest
refusal all live downstream in dave and are not weakened. The tool itself is
deterministic: same input bytes + flags → byte-identical outputs (no timestamps,
no randomness, banker's-rounding Decimal quantization, exact integer nm arithmetic
everywhere except non-90° arc trig, which is rounded to 1 nm).

Mechanically it mirrors io-kicad's own architecture: a span-tree s-expression parse
(byte spans; quoted atoms keep quotes; backslash-escape handling identical to
`sexpr.rs`), then a sorted non-overlapping **splice list** of (start, end,
replacement) edits — untouched bytes survive byte-identical, exactly the D-046
pass-through philosophy.

## The transforms (all counted in the report)

| # | Transform | Parser refusal it prevents |
|---|---|---|
| T1 | `(version N)` clamped into [20221018, 20240108]; up-bump for old boards, down-port (with loud warning) for newer | version gate, `extract.rs:22-24,274-292` |
| T2 | Copper-pour zones (no `(keepout)` child) **stripped & counted**; keepout zones kept (they are consumed as routing keepouts). Pours must be **repoured after routing** | pours are ignored-but-preserved (D-054) — stripped anyway so the routed output starts from bare board; fp-level zones pass through |
| T3 | Pre-existing top-level `(segment)/(via)/(arc)` stripped by default (**EMIT FIDELITY hazard**: leftover copper diverges from dave's emitted state); `--keep-copper` keeps them (undeclared-net elements and routed `(arc)` tracks are still removed — dave does not consume routed arcs) | §4.5 strip-vs-respect policy, `kicad.rs:396-411` |
| T4 | `custom`/`trapezoid` pads → `rect` (anchor size); `(options)`, `(primitives)`, `(rect_delta)` dropped paren-matched | pad shape set rect\|roundrect\|circle\|oval, `extract.rs:463-466` |
| T5 | Pads whose `(layers …)` name no copper layer get `"*.Cu"` prepended; unknown `<X>.Cu` entries (not in the `(layers)` table) removed; missing `(layers)` → `(layers "*.Cu")` injected | "pad on no copper layer" / "unknown copper layer", `extract.rs:538-543,557-568` |
| T6 | Old-style `(gr_arc/fp_arc (start CENTER) (end P) (angle A))` → **exact mid-format** `(start P) (mid M) (end E)`: E = rotate(P−C, A), M = rotate(P−C, A/2), KiCad's positive-angle = CCW matrix in the y-down frame. 90°-multiple rotations are exact integer ops; other angles round to 1 nm (chaining tolerance is 1 µm, `TOL_OUTLINE_NM`) | "missing (mid …)", `extract.rs:658-671`; the mandate's 8-segment-line fallback was not needed — mid-format is always trivially derivable and preserves true geometry |
| T7 | `gr_circle` on Edge.Cuts → two **exact** semicircle mid-format `gr_arc`s (antipode = 2C−P and ±90° mids are integer-exact) — round boards and circular cutouts now ingest | "gr_circle on Edge.Cuts is not a supported outline primitive", `extract.rs:652-656` |
| T8 | Every bare atom matching `-?\d+\.\d{7,}` quantized to 6 decimals (ROUND_HALF_EVEN) — covers `roundrect_rratio` **and** rotated-footprint coordinates | D-049 "sub-nm digits are refused, never rounded", `extract.rs:168-175` |
| T9 | Stackup: injected when absent; **regenerated when its copper-layer count mismatches the `(layers)` table** (0.035 mm copper / FR4 prepreg-core pattern, dielectric thickness distributed to match `(general (thickness))`, epsilon_r 4.5, loss_tangent 0.02) | "stackup names N copper layers but the (layers …) table has M", `extract.rs:359-368` |
| T10 | Pad `(net N)` references to undeclared nets dropped (pad becomes an unconnected obstacle) | "reference to undeclared net", `extract.rs:790-814` |
| T11 | Edge.Cuts closure gate: byte-identical duplicate prims deduped, dangling (degree-1) prims iteratively pruned; if the outline still fails degree-exactly-2 chaining within 1 µm → **replaced by a bbox rectangle** (+5 mm margin over all pads/footprints/copper) with a loud "board shape is lost" warning | D-048 outline assembly, `outline.rs:50-69` (union-find under dist² ≤ TOL², degree-exactly-2 else InputError) |
| T12 | Pad dimensions in (0, 1 µm) clamped to 0.001 mm | "pad smaller than 1 µm is unsupported", `extract.rs:489-495` |

## Spec synthesis (`NAME.spec.json`)

Schema = `dave/crates/bench/src/spec.rs:101-179` (`BoardSpec`); sidecar resolution =
`dave/crates/bench/src/runner.rs:133-146` (`NAME.spec.json` next to `NAME.kicad_pcb`).
Fields emitted: `name, description, stresses, width_nm, clearance_nm,
wall_clearance_nm, via_drill_nm, via_size_nm, grid_pitch_nm, expect:"routable",
gate:"audit", steiner:true`.

Rules come from the board's OWN sources, in priority order (source recorded in the
report and in `description`):
1. **In-board `(net_class …)` block** (KiCad 5 dialect): `clearance/trace_width/via_dia/via_drill`, preferring class "Default".
2. **Sibling `.kicad_pro`** (KiCad 6/7 store netclasses in the project JSON): `net_settings.classes[Default].{clearance,track_width,via_diameter,via_drill}`; auto-discovered next to the input (or `--pro PATH`).
3. **Observed pre-existing copper** (before stripping): mode of segment widths (needs ≥10 segments — cnh's 9 locked power tracks at 0.635 correctly fail this gate), mode of via (size, drill) pairs (needs ≥3).
4. **Defaults**: width 0.25 mm, via 0.6/0.3 mm.
- Clearance fallback when no netclass source: `clamp(width, 0.1 mm, 0.2 mm)`; `wall_clearance_nm = clearance_nm`.
- `(setup (trace_min/via_min_size/via_min_drill))` floors are applied on top.
- Annulus guard: if extracted `via_size ≤ via_drill`, size forced to drill + 0.2 mm.
- `grid_pitch_nm = clamp(min(clearance, width)/2, 50 000, 250 000)` (mandate formula).

## Verify gate

1. **Structural**: phase-A splice → full re-parse (paren balance + tree sanity) →
   T11 outline gate on the re-parsed tree → phase-B splice → final re-parse.
2. **dave smoke**: `dave route OUT/NAME.kicad_pcb --max-iters 1 --out OUT/smoke`.
   Exit 2 ("INPUT-REJECTED", pipeline.rs:62-64 prefixes parse failures with
   `parse:`) ⇒ **ingest FAILURE** (tool exits 1). Exit 0/1/3 ⇒ parse proven
   (routed / certified-infeasible / honest UNDECIDED are all *dave* verdicts, not
   ingest failures). Exit 4 ⇒ flagged as a dave internal bug. 600 s timeout ⇒
   PASS-PROVISIONAL only if no `parse:` marker was printed.

## Proven results (2026-07-17, both mandate boards)

| board | input quirks | transforms fired | smoke |
|---|---|---|---|
| **cnh** (CNH Functional Tester, 4L, 765 nets, freerouting Issue230) | version already in-window; 1 top-level pour; 9 locked segments; 4 custom pads with `(primitives (gr_circle …))`; 6 long decimals | T2×1, T3×9, T4×4, T5×4, T8×6; spec: 0.25/0.2, via 0.6/0.3, grid 0.1 [defaults — no netclass source on disk] | **PASS** (exit 3, honest UNDECIDED at `--max-iters 1`) |
| **ecp5** (ecp5-mini r0.2, 4L, 149 nets, 256-ball 0.8 mm BGA) | version 20210228 (pre-window); 9 pours + 4 keepouts; 3883 segments + 215 vias (fully routed upstream); 24 custom pads on mask/paste-only layers; 12 old-style `(angle)` arcs incl. 4 on Edge.Cuts; rratio `0.07352911765` | T1 (→20221018), T2×9, T3×4093, T4×24, T5×24, T6×12, T8×7; spec: 0.127/0.127, via 0.5/0.25, grid 0.0635 [observed copper mode — the board's real rules] | **PASS** (exit 3) |

Notably the tool *beats* the wave-5 manual surgery on ecp5: the manual pass
replaced the rounded-corner outline with a bbox; ingest.py converts the four
corner arcs to exact mid-format and keeps the true board shape (verified chained:
`(start 147.2 81.45) (mid 147.907107 81.742893) (end 148.2 82.45)` etc.). The
observed-copper rules extraction reproduces the hand-written wave-5 specs: ecp5
0.127 width / 0.5/0.25 via exactly; clearance 0.127 vs the hand-picked 0.13.

## Known limits (honest, for the W6-INGEST design to close)

1. **Pours are stripped, not modeled** — the BRIEF's end-state ("zones/pours
   handled, not stripped") needs the W6-FABREADY repour + plane-awareness design;
   this tool notes `REPOUR after routing` in every report.
2. **Custom pads → anchor rect** loses copper outside the anchor: under-blocks
   neighbors and shrinks the terminal. Correct fix is polygon-pad support in
   io-kicad (D-055 extension). Same for trapezoid `rect_delta`.
3. **Mask/paste-only pads get `*.Cu`** (proven recipe): over-conservative — a
   paste aperture becomes a routing obstacle on every layer.
4. **Outline inside footprints** (fp_line on Edge.Cuts) is not hoisted: io-kicad
   only consumes top-level graphics → bbox fallback fires. Rare but real (some
   Antmicro boards); fix belongs in io-kicad or a hoist transform.
5. **Bezier/gr_curve on Edge.Cuts** not converted (would hit the T11 bbox
   fallback); no gauntlet board needs it yet.
6. **Netclass-per-net** is flattened to the Default class — per-class widths/
   clearances (DDR groups!) are a W6-CAP item (`match_group` reserved-unenforced,
   physics/compile.rs:403-416).
7. **Down-ported >20240108 boards** (KiCad 9) pass tokens through unvalidated —
   D-056 names KiCad-9 widening an M8 item gated on a golden sample.
8. **Non-90° arc mids** use libm cos/sin then 1 nm rounding: cross-platform
   bit-identity of the *sanitized file* is guaranteed only per-platform for such
   arcs (measure-zero risk of a 6th-decimal boundary flip); all 90°-multiple arcs
   (every gauntlet board so far) are integer-exact.
9. **Groups** referencing stripped members dangle harmlessly (pass-through for
   dave, tolerated by KiCad).

## Gauntlet amendments

Fixes made to `tools/ingest.py` during the wave-6 gauntlet baselines (general-case, never board-specific):

- **2026-07-17, orangecrab (KiCad 5.1.5, version 20171130)** — *T0 legacy `(module ...)` → `(footprint ...)` rename + vacuity gate.* Pre-v6 boards spell footprints as `(module ...)`. The dave parser consumes only `footprint` (`ceiling-router/crates/io-kicad/src/extract.rs:262`, unknown names pass through), and every pad pass in ingest.py itself walked only `footprint` — so all 167 modules on orangecrab vanished silently: 0 pads → 0 airwires → dave reported a **vacuous `ROUTED 100% / 0.000 mm wire / 0 vias` in 1s**, and the smoke test passed vacuously too. Two general fixes, both in `ingest.py::ingest()`:
  1. **T0 pre-pass** (before metadata gathering and all other transforms): every top-level list named `module` has its head token renamed to `footprint`; bytes re-parsed; counted as `module-rename` in the report. Token-rename only — the inner grammar (`at`/`pad`/`size`/`layers`/`net`) is shared between dialects, and downstream passes (pad sanitization T4/T5/T10/T12, `fp_arc` conversion T6) then see the blocks naturally. On orangecrab this surfaced 36 trapezoid/custom pad conversions and 190 no-copper-pad fixes that were previously skipped.
  2. **Vacuity gate** (after final re-parse, before write/smoke): if the board declares ≥1 real net but zero `(footprint …)` pads carry a `(net …)` after all transforms, ingest exits `INGEST FAIL` instead of letting the router claim a vacuous 100%. This is the honest-refusal law applied to ingestion: an empty routing problem on a net-bearing board is a lie, not a success.

- **2026-07-17, zynq-dft (KiCad 5.0.1, version 20171130, 8L)** — *T0b legacy custom copper-layer-name → canonical `.Cu` canonicalization.* This board pairs the pre-v6 `(module …)` dialect (already handled by T0 above — 299 modules renamed) with a second, independent KiCad-5-ism the T0 rename does NOT cover: **the copper layers carry arbitrary names** — `(0 TOP_GND power) (1 GND0 power) (2 SIGNAL1 signal) … (31 BOTTOM power)` — none ending in `.Cu`. io-kicad accepts a pad/zone/segment layer reference only when the token ends in `.Cu` (`extract.rs:524`, `591`) and then matches it against the `(layers)` table **by exact string** (`copper_idx`, `extract.rs:557`). So with only the module rename applied, every one of the board's ~2 400 copper pads would have refused with *"unknown layer `TOP_GND` in a consumed context"* — i.e. dave would exit 2 (INGEST-FAIL), or, before the rename, report a **vacuous 100 %** (modules skipped entirely → 0 pads). The general fix, `ingest.py::canonicalize_copper_layers()` (called eagerly right after the T0 module rename, before metadata/pad passes):
  1. Reads the `(layers)` table copper entries in **file ordinal** order and builds the canonical KiCad name set by ordinal — `F.Cu` (first), `In{k}.Cu` (middle, 1-indexed), `B.Cu` (last). This is KiCad's own numbering, so `kicad-cli` DRC agrees with the routed emit.
  2. Emits rename edits for the custom name **everywhere it appears as a layer reference**: the `(layers)` table entry names, every single `(layer X)` ref, and every `(layers X Y …)` pad/zone list — walked structurally so net names or text that merely happen to equal a layer name are never touched. Applied eagerly (mutate + re-parse) so the pad sanitizer's copper test sees canonical names (otherwise a `TOP_GND`-only pad reads as "no copper" and gets a spurious `*.Cu`, silently promoting it to an all-layer obstacle). On zynq-dft: **16 360 layer refs** rewritten across 8 names (`TOP_GND→F.Cu … BOTTOM→B.Cu`). General trigger: fires for **any** board whose `(layers)`-table copper names do not already end in `.Cu`; no-op otherwise. Not a board-specific hack — it is the KiCad-5 → KiCad-6 copper-layer-naming migration, the natural companion to the existing T0 module rename.
    - *Known residual (honest):* paste-only apertures (`(layers F.Paste)` etc., 35 on this board) still take the existing T5 `*.Cu` no-copper fix, becoming full-stack copper obstacles. Conservative (over-blocks, never under), pre-existing T5 behavior — flagged for the keepout-zone upgrade already noted in the §7 relation below, not changed here.

- **2026-07-17, virgo (KiCad 20221018, 10L panel)** — *no code change; bbox fallback confirmed correct, and a native ask filed.* See [[Wave6/BENCH-virgo]]. The Virgo Edge.Cuts outline is 11 top-level `gr_line`s including several 2.275 mm inward stubs whose inner endpoints are **degree-1 danglers** (card-edge/panel-tab features) — it does not chain into a closed degree-2 ring, which is exactly dave's own D-048 refusal (`io-kicad/src/outline.rs`). The 5 `gr_poly`s in the file are **footprint-internal fab shapes, not the outline**, so there is no polygon-outline gap to close. ingest.py did the honest general thing: replaced Edge.Cuts with a bbox rectangle + loud warning (board shape lost). This is the mandated conservative behavior — **not** patched with a board-specific stub-healer. The real fix is native: T11 should hoist footprint/panel outlines and, where a source outline is genuinely open (dangling stubs), refuse with coordinates rather than silently bbox — tracked as a [[Wave6/CAP-UNIVERSAL]] panel-outline item, **not** a py-tool hack. (Separately, the bbox'd board exposed a *router* gap, not an ingest one: dave built an empty master plan and ran 0 negotiation iterations → 0 % routed UNDECIDED; that belongs to the router/GPU fleets, not this tool.)

- **2026-07-17, rdimm-ddr4 (KiCad 20221018, 12L, 919 nets)** — *grid pitch clamped to the router's lattice node cap.* Spec synthesis chose `grid_pitch_nm` as `min(clearance,width)/2` clamped `[50µm, 250µm]` with **no regard for board area or layer count**. The RDIMM tester is 152.9 × 90.0 mm × 12 copper layers; at the synthesized 50 µm pitch the lattice is **66.1 M nodes**, far over dave's hard cap `MAX_NODES = 8_000_000` (`dave/crates/space/src/rgrid.rs:290,331`), so `build_grid` refuses and the run collapses to 0 iterations / 0 % / UNDECIDED in ~8 s. General fix, `ingest.py::clamp_grid_to_node_cap()` (called in `synthesize_spec` right after the base pitch): compute the Edge.Cuts endpoint bbox via the existing `outline_prims()`, take the board's own copper-layer count, and raise the pitch in deterministic 5 µm steps until `(w/p+1)·(h/p+1)·layers ≤ 8 M` (reported as `grid-cap` in the ingest report; no-op when the base pitch already fits, so all previously-ingested boards are byte-identical). On rdimm-ddr4: 50 µm → 200 µm (4.14 M nodes). Board-agnostic: uses only the board's own outline and layer table.
  - *Corroborated on lpddr4 (8L, 110×90 mm, [[Wave6/BENCH-lpddr4]]):* same failure class hit independently — 50 µm × 8L = 31.7 M nodes, 0 % in 3 s with the refusal reason swallowed (`RouteStats::notes` never reaches the report — `run/src/pipeline.rs` forwards only the EMIT-FIDELITY note; router-fleet fix filed in the bench note). Post-fix: 0.05 → 0.1 mm, 7.94 M nodes, grid accepted.
  - *Router defect exposed (filed, not fixed here):* the `build_grid` refusal reason (`"grid would have N nodes (cap 8000000)"` + retry hint `"raise grid_pitch_nm"`) is pushed into `RouteStats::notes` (`dave/crates/router/src/lib.rs:267`) but `run_route` **never surfaces `rr.stats.notes`** in report.md or stage_result.json (`dave/crates/run/src/pipeline.rs:229-243` records only iters/ripups/conflicts) — the report instead fabricates the generic "budget spent: negotiation iteration budget" line for ANY non-green outcome (`pipeline.rs:324-329`) even when 0 iterations ran. That is an honest-refusal-law violation: a refusal with a known reason was reported with a wrong one. This is almost certainly also what [[Wave6/BENCH-virgo]] saw ("empty master plan, 0 negotiation iterations" — virgo bbox 10L is likewise far over 8 M nodes at 50 µm). Fix belongs to the run crate: plumb `stats.notes` into the report's notes block and make the `undecided` budget line come from the actual refusal.

- **2026-07-17, jetson-orin (KiCad 8.0, version 20240108, 8L, 799 nets)** — *independent confirmation of the grid cap; no new code.* See [[Wave6/BENCH-jetson-orin]]. Version already in-window (20240108), so no T1 bump; T0/T0b did not fire (native KiCad-8 `footprint`/`.Cu` names). The board is 120.0 × 60.0 mm × 8 copper layers; at the synthesized 62.5 µm pitch the lattice is **14.77 M nodes** (1921×961×8), over the 8 M cap → `clamp_grid_to_node_cap` raised the pitch **62.5 µm → 87.5 µm** (`grid-cap x1`, ~7.53 M nodes). One transient race note: an earlier ingest run (against the tool version **before** a peer wired `clamp_grid_to_node_cap` into `synthesize_spec`, line 929) emitted the un-clamped 62.5 µm spec and reproduced the swallowed-refusal signature (grid refused → 0 iterations / 0 % UNDECIDED, mis-reported "negotiation iteration budget"); re-running against the current tool clamps correctly. Unlike the smaller boards, the clamped grid does **build** and dave genuinely enters `route_realized` — but the 8 M-node × 799-net seed+negotiate does not complete within budget (single `--max-iters 1` smoke exceeded 600 s; full `--max-iters 200` route hit the 1500 s ceiling with no verdict flushed → honest **TIMEOUT**). This is a router/GPU-fleet scale wall, not an ingest gap.

- **2026-07-17, omega (KiCad 5.1.9, version 20171130, 2L, 407 nets)** — *independent confirmation of BOTH the T0 module rename and the grid cap; no new code.* See [[Wave6/BENCH-omega]]. Omega reproduced the exact orangecrab failure signature first (248 `(module …)` blocks silently skipped → vacuous `ROUTED 100 % / 0.000 mm wire / 0 vias` in 1 ms), and after T0 it reproduced the rdimm-ddr4 signature (333.4 × 149.9 mm × 2L at 100 µm pitch ≈ 10 M nodes > 8 M cap → `build_grid` refusal → 0 iterations / 0 % UNDECIDED in 2 s, with the refusal reason swallowed and mis-reported as "negotiation iteration budget" — same run-crate defect filed above). `clamp_grid_to_node_cap` raised the pitch 100 µm → 115 µm (grid-cap x1) and the board routes for real. T0 additionally surfaced 633 in-footprint `fp_arc (angle)` conversions that were invisible pre-rename (5 seen before, 633 after).

- **2026-07-17, cnh (KiCad 20221018, 4L, 764 nets)** — *no new code; third independent confirmation of the grid cap + the run-crate mis-report, and two rules-extraction gaps exposed.* See [[Wave6/BENCH-cnh]]. A stale pre-clamp tool copy reproduced the zero-iteration signature (0.1 mm pitch → 13.4 M nodes > 8 M cap → 0 iters / 0 % / fabricated "iteration budget" line in 5 ms); bisection over hybrid board files exonerated bytes/line-endings/quantization and pinned the spec's `grid_pitch_nm` exactly. Current tool: grid-cap 0.1 → 0.13 mm and the board goes **ROUTED 100 % / KiCad 0 unconnected in 237 s** — first full auto-ingest → ROUTED gauntlet board. Newly exposed (filed to [[Wave6/CAP-UNIVERSAL]], not patched here): (a) **footprint-internal keepout zones** pass through unextracted (zones-strip walks top-level only; io-kicad ignores in-footprint zones) → 13 KiCad `items_not_allowed` through mounting-hole keepouts; (b) **board-setup hole constraints** (`hole_clearance` 0.25 mm, hole-to-hole 0.2495 mm) have no spec field / dave rule class → 13 hole-clearance/hole-to-hole violations.

## Relation to [[Wave6/CAP-UNIVERSAL]] §7 (the native-path superset design)

CAP-UNIVERSAL §7 sketches an ingest.py contract with two deliberate supersessions of
the BRIEF recipe: custom pad → convex-hull `gr_poly` (not rect) and NPTH/no-copper
pad → keepout zone (not `*.Cu`). This tool implements the **BRIEF recipe as mandated**
because it must work against *today's* binary: dave's parser consumes pad shapes
rect|roundrect|circle|oval only (`extract.rs:433-466`) and does not consume `gr_poly`
at all — a hull emitted as `gr_poly` would be silently ignored (pass-through), which
is *less* sound than the rect today. The keepout-zone alternative for no-copper pads
IS implementable against today's binary and is the right first native upgrade; until
then `*.Cu` over-blocks (conservative direction). CLI also follows the mandate
(`IN OUT_DIR --name NAME [--keep-copper]`), not §7.1; §7's `--mode respect` maps to
`--keep-copper`. When the native path lands, `t_synth_matches_ingest_py` (§7.3-4)
should be pointed at the `.ingest-report.json` this tool already emits.

## Effort ledger

Build + iterate + prove on both boards: **1 agent-day** (this session). Remaining
W6-INGEST work (pour repour, polygon pads, fp-outline hoist, per-netclass rules):
estimated 3–4 agent-days, to be designed against the 10-board gauntlet in
[[Wave6/BRIEF]].
