# BENCH — virgo (board #5, 10 layers) — W6-BENCH gauntlet baseline

Part of [[Wave6/BRIEF]]'s 10-board gauntlet. Honest baseline of **current** dave
(`target/release/dave.exe`) on the System76 Virgo laptop mainboard. Ingested with
[[Wave6/INGEST-TOOL]] (`dave/tools/ingest.py`). Measured 2026-07-17.

**Verdict: UNDECIDED — dave parsed and ran the full pipeline but routed 0.0 %
(727 opens, 0 negotiation iterations). Honest refusal, not a crash and not a
timeout.**

---

## 1. OBTAIN — OK

- URL: `https://raw.githubusercontent.com/system76/virgo/master/pcb-rpl-uph/virgo-rpl-uph.kicad_pcb`
- `master` branch hit on the first try. 5,888,258 bytes.
- Header: `(kicad_pcb (version 20221018) (generator pcbnew))`, `(paper "A3")`,
  10 signal copper layers (F.Cu, In1..In8.Cu, B.Cu). Version is inside the
  supported parser window [20221018, 20240108] — no down-port needed.
- 6071 `(net …)` tokens across footprints; 1517 distinct declared nets.

## 2. INGEST — OK (exit 0), with one loud fidelity warning

`python dave/tools/ingest.py virgo-rpl-uph.kicad_pcb . --name virgo`

Transforms applied (from `virgo.ingest-report.json`):

| transform | count | note |
|---|--:|---|
| zones-strip | 3 | copper pours removed (1 keepout kept); repour after routing |
| copper-strip | 726 | pre-existing segments/vias/arcs removed (EMIT FIDELITY) |
| pad-shape | 5 | custom/trapezoid → rect, (options)/(primitives) dropped |
| pad-nocopper | 586 | `*.Cu` added to pads with no copper layer |
| quantize-decimals | 8 | >6 fractional digits → 6 (D-049) |
| spec | 1 | see below |
| **edge-bbox** | **1** | **outline replaced by bounding rectangle — see §2.1** |

Smoke test: `PASS` (dave parsed the sanitized board, `dave route --max-iters 1`
exited 3). Ingest did **not** error, so per the mandate no tool fix was forced;
the one fidelity concern is documented as a gauntlet amendment in
[[Wave6/INGEST-TOOL]].

Synthesized spec (`virgo.spec.json`), board's own rules:
`width 0.2 mm` [observed pre-existing copper mode], `clearance 0.2 mm`
[fallback clamp(width, 0.1, 0.2)], `via 0.4/0.2 mm` [observed copper mode],
`grid_pitch 0.1 mm`.

### 2.1 Why the outline fell back to a bbox (NOT a tool bug)

The Virgo Edge.Cuts outline is **11 top-level `gr_line` segments** (x 33.8–391.8 mm,
y 99.5–225 mm). Several are 2.275 mm inward stubs (e.g. `(391.8 167.7)→(389.525 167.7)`,
`(33.8 167.7)→(36.075 167.7)` at y = 125.3 / 167.7 / 181.3) whose inner endpoints are
**degree-1 danglers** — the outline does not chain into a closed degree-2 ring within
the 1 µm tolerance. This is exactly the D-048 condition dave's own parser
(`io-kicad/src/outline.rs`) refuses on. dave's parser accepts **only** chained
`gr_line/gr_arc/gr_rect` rings (`extract.rs:264`; gr_circle → InputError D-056), so
this outline is genuinely unrepresentable to dave as-is.

- The 5 `gr_poly` primitives in the file are **inside footprints** (relative coords
  ~1.3 mm), i.e. pad/fab shapes — **not** part of the board outline. So there is no
  gr_poly-outline gap to close; the dangling stubs are the real cause.
- The tool therefore did the honest general-case thing: replaced Edge.Cuts with a
  bbox rectangle `[28.36, 80.05]…[396.69, 225] mm (+5 mm margin)` and shouted a
  warning that the board shape is lost. The bbox extends past the gr_line extent
  because it envelopes all footprint pads (component courtyards spill past the edge).

This 358 × 125 mm extent + the dangling-stub cutouts are consistent with a **panel /
card-edge layout** (stubs = tab/mouse-bite features), which is why no single ring
closes. Reconstructing such an outline is a native-parser capability
([[Wave6/CAP-UNIVERSAL]] fp-outline / polygon-outline hoist), not a py-tool hack —
a board-specific fix is forbidden by the mandate.

## 3. ROUTE — dave ran, routed 0.0 %, UNDECIDED

`timeout 1500 dave.exe route virgo.kicad_pcb --out out --master on --max-iters 200`

- **Exit 3 (UNDECIDED). Wall: 14 s** (well under the 1500 s cap — not a timeout).
- Final state line: `virgo: completion 0.0 %, DRC 0, wire 0.000 mm, vias 0` → `UNDECIDED`.
- stage5 `report.md` metrics:

| metric | value |
|---|--:|
| completion % | **0.0** |
| DRC violations (dave internal) | 0 |
| opens | **727** |
| wirelength (mm) | 0.000 |
| vias | 0 |

- UNDECIDED reason (verbatim): *"not green: 0 DRC violation(s), 727 open(s), budget
  spent: negotiation iteration budget, to proceed: raise --max-iters, enable
  --master, or split the board"* (— `--master` was already on).

### 3.1 Root observation: the router did ZERO iterations

Stage results tell the real story:
- `stage1/transport`: `lb_nm: null` — no transport lower bound computed.
- `stage3/negotiate`: `{"iters":0,"conflicts_final":0,"ripups":0,"master_planned":[]}`
- `run.log`: route `start`→`done` in **1 ms** (the 14 s wall is parse + structure
  build of the 5.9 MB board).

So dave did **not** attempt and fail 200 negotiation rounds — it performed **0**
rounds and reported all 727 routable connections as opens immediately. On the current
binary this board never enters the negotiation loop (no master plan produced, no
lower bound). This is an honest UNDECIDED but a **0 %** one: dave added no traces,
no vias, no wire. This is a genuine current-dave capability gap at 10-layer /
1517-net / bbox-outline scale, and a concrete regression-gate target for the W6-GPU /
router build fleets — NOT a routing that merely ran out of iterations.

## 4. CROSS-CHECK — KiCad 10.0 `pcb drc --format json`

Run on BOTH the routed output (`out/…/stage4/virgo.routed.kicad_pcb`) and the
original download.

- Routed: **1175 violations, 499 unconnected**
- Original: **2084 violations, 499 unconnected**

Per-type delta (routed − original); positive deltas summed = **kicadRealViolations = 317**:

| type | routed | orig | Δ |
|---|--:|--:|--:|
| clearance | 499 | 499 | 0 |
| copper_edge_clearance | 20 | 47 | −27 |
| courtyards_overlap | 1 | 1 | 0 |
| drill_out_of_range | 0 | 199 | −199 |
| hole_clearance | 0 | 199 | −199 |
| holes_co_located | 0 | 199 | −199 |
| invalid_outline | 4 | 1 | **+3** |
| isolated_copper | 0 | 65 | −65 |
| lib_footprint_issues | 199 | 199 | 0 |
| lib_footprint_mismatch | 70 | 70 | 0 |
| nonmirrored_text_on_back_layer | 3 | 3 | 0 |
| padstack | 199 | 0 | **+199** |
| shorting_items | 0 | 3 | −3 |
| silk_edge_clearance | 2 | 6 | −4 |
| silk_over_copper | 25 | 25 | 0 |
| silk_overlap | 1 | 1 | 0 |
| solder_mask_bridge | 152 | 37 | **+115** |
| track_dangling | 0 | 16 | −16 |
| track_width | 0 | 139 | −139 |
| via_dangling | 0 | 176 | −176 |
| via_diameter | 0 | 199 | −199 |

### 4.1 Honest reading of the 317

**None of the 317 come from routing** — dave laid down 0 traces/vias. Every positive
delta is an **ingest-transform artifact**, not a routing violation:
- `padstack +199` — from pad sanitization (`custom/trapezoid → rect`, `*.Cu` added to
  586 pads); KiCad now flags padstack definitions dave rewrote.
- `solder_mask_bridge +115` — zone/copper stripping removed copper the mask apertures
  referenced, so neighbouring mask openings now read as bridged.
- `invalid_outline +3` — the bbox-fallback rectangle (§2.1) vs the original's 1.
The negative deltas (track_width, via_*, drill_*, dangling, isolated_copper) are the
726 stripped pre-existing copper elements disappearing — expected and good.

Under the BRIEF's honest bar ("new copper NEVER excludable; noise types matched
against the original"), the routing-attributable real-violation count is **0 because
nothing was routed**; the mechanical routed−orig per-type sum is **317**, all
attributable to ingest sanitization + the bbox outline. I report `kicadRealViolations
= 317` per the mandate's literal formula and flag the provenance here so it is not
mistaken for routing damage.

### 4.2 Unconnected

- `kicadUnconnected = 499` on the routed file — **identical to the original's 499**.
  dave connected nothing net-new and broke nothing. The original ships with 499
  unconnected items (it is a pour-dependent, partially-routed source board), and after
  zone stripping the count is unchanged here (power/ground nets that would ride the
  stripped pours are already among the original's 499). No *additional* unconnected
  were introduced by the strip on this board.

## 5. Verdict & schema

| field | value |
|---|---|
| board | virgo |
| located | true |
| parsed | true |
| routed | **false** (0.0 % completion) |
| verdict | **UNDECIDED** |
| completionPct | 0.0 |
| gapPct | 100.0 (all 727 connections open) |
| opens | 727 |
| drc (dave internal) | 0 |
| wallSec | 14 |
| layers | 10 |
| kicadRealViolations | 317 (all ingest-transform artifacts; 0 routing-attributable — see §4.1) |
| kicadUnconnected | 499 (= original's 499; power/pour nets among them, §4.2) |

**Bottom line:** Virgo obtains and ingests cleanly (one honest fidelity loss: the
non-closeable panel outline → bbox). Current dave **cannot route it** — it produces a
master plan of nothing, runs 0 negotiation iterations, and honestly refuses UNDECIDED
at 0 % rather than faking progress. This is a clean, damning baseline number for the
router/GPU build fleets to beat, and it flags two concrete native-parser needs
([[Wave6/CAP-UNIVERSAL]]): (1) hoist/close panel & footprint outlines instead of bbox;
(2) understand why a legal 10-layer board yields an empty master plan.

Artifacts: `scratchpad/wave6-bench/virgo/` — `virgo.kicad_pcb`, `virgo.spec.json`,
`virgo.ingest-report.json`, `out/8cff9b63c127a8a5/` (stages + report), `routed.drc.json`,
`orig.drc.json`.
