# BENCH — sodimm-ddr5 (gauntlet board #7, 12 layers)

W6-BENCH honest baseline of **current** dave against the antmicro SO-DIMM DDR5 tester.
Ground truth for [[Wave6/BRIEF]]'s gauntlet; instrument = [[Wave6/CAP-FABREADY]] acceptance
bar; ingest via [[Wave6/INGEST-TOOL]]. **Verdict: UNDECIDED (0.0% completion) — honest, but a
degenerate zero-iteration UNDECIDED that exposes a real board-scale gap in today's dave.**

## 1. Obtain

- Repo `antmicro/sodimm-ddr5-tester`, located via GitHub recursive tree API
  (`git/trees/main?recursive=1`). Exactly one `.kicad_pcb`, top-level:
  **`sodimm-ddr5-tester.kicad_pcb`** (61,910,622 bytes). Sibling `sodimm-ddr5-tester.kicad_pro`
  also downloaded (netclass source). Both pulled from `raw.githubusercontent.com/.../main/`.
- Header: `(version 20241229)`, `generator "pcbnew"` / `generator_version "9.0"` — **KiCad 9**,
  above the io-kicad window [20221018, 20240108]. Title "SO-DIMM DDR5 Tester", A3, thickness 1.61 mm.
- 762 nets (matches the BRIEF's board #7 count). `located: true` — no fabrication.

## 2. Ingest (transforms applied)

`python dave/tools/ingest.py sodimm-ddr5-tester.kicad_pcb . --name sodimm-ddr5` — **the tool did
NOT error**; smoke gate PASS (dave parsed the sanitized board, exit 3). No tool fix required, so
no "Gauntlet amendment" is owed to [[Wave6/INGEST-TOOL]]. 8 transform kinds fired:

| transform | count | note |
|---|--:|---|
| T1 version | 1 | 20241229 → 20240108 (**KiCad-9 down-port**, tokens pass through unvalidated — warned) |
| T2 zones-strip | 70 | copper pours removed (11 keepout zones kept); REPOUR owed |
| T3 copper-strip | 18945 | pre-existing segments/vias/arcs removed (EMIT FIDELITY) |
| T4 pad-shape | 5 | custom/trapezoid → rect anchor |
| T5 pad-nocopper | 20 | `*.Cu` added to no-copper pads |
| T8 quantize | 1 | one >6-decimal atom → 6 (D-049) |
| T9 stackup | — | not regenerated (in-board stackup already matched 12 copper layers) |
| **T11 edge-bbox** | **1** | **Edge.Cuts did NOT chain closed → replaced by bbox rectangle** |

**Honest degradation — the board outline was lost.** The real outline lives inside footprints
(fp_line on Edge.Cuts), which io-kicad does not hoist to top-level graphics; T11's closure gate
found no chainable top-level outline and fell back to a bbox rectangle
`[64.445501, 108.2] .. [211.5, 217.901] mm` (+5 mm margin). This is exactly **INGEST-TOOL known
limit #4** (fp-outline hoist). It is an honest, warned, conservative degradation (the routable
envelope is a superset of the true board, so no pad is wrongly excluded), **not** a tool failure —
but it means edge-clearance legality is measured against a rectangle, not the true shape. Fixing
it belongs in io-kicad (hoist fp graphics on Edge.Cuts) or a new ingest transform, per that doc's
limits list; I did not hack it board-specifically.

Spec synthesized from the board's **own** `.kicad_pro` netclass Default:
width 0.1 mm, clearance 0.1 mm, wall 0.1 mm, via 0.45/0.1 mm, grid pitch 0.05 mm. `expect:
routable`, `gate: audit`, `steiner: true`. (Files: `sodimm-ddr5.kicad_pcb`,
`sodimm-ddr5.spec.json`, `sodimm-ddr5.ingest-report.json` in the work dir.)

## 3. Route

`timeout 1500 dave.exe route sodimm-ddr5.kicad_pcb --out out --master on --max-iters 200`

- **Wall: 3 s** (not remotely a timeout). Exit 3. Final line: `UNDECIDED`.
- State line: `sodimm-ddr5: completion 0.0 %, DRC 0, wire 0.000 mm, vias 0`.
- **stage5 report metrics**: completion **0.0 %**, DRC **0**, opens **497**, wirelength **0.000 mm**,
  vias **0**. Seed 42.
- UNDECIDED reason (dave's own words): *"not green: 0 DRC violation(s), 497 open(s), budget spent:
  negotiation iteration budget, to proceed: raise --max-iters, enable --master, or split the board."*

### The degenerate part — dave routed *nothing*, in zero iterations
- `stage3` (negotiate): `iters: 0, conflicts_final: 0, ripups: 0, master_planned: []`. The route
  stage ran ms 107→108 — **1 ms**. `stage1` (transport): `lb_nm: null` (no lower bound produced).
- The emitted `stage4/sodimm-ddr5.routed.kicad_pcb` contains **0 `(segment)`** (the 11 `(via`
  matches are `via_*` setup tokens, not routed vias).
- So the negotiator never began: it had an empty plan (`master_planned: []`, `lb_nm: null`), did
  **0** iterations despite `--max-iters 200 --master on`, and reported all 497 multi-pin nets open.
  The UNDECIDED message blames "negotiation iteration budget," which is **misleading** — the budget
  was untouched (0 of 200). Honest refusal (the untouchable) holds in spirit (no fake success), but
  the *reason string* is wrong, and the underlying behavior is a real gap: **on a board this size
  (147×110 mm at 0.05 mm grid over 12 layers ≈ 78 M cells) dave's global/transport stage produced
  nothing to route.** This is the most important finding of this bench and a regression-gate target
  for the W6-GPU / scale work — not a property of the ingest.

## 4. Cross-check (KiCad 10.0.3 `pcb drc --format json --severity-error`)

Run on BOTH the routed output and the original download.

| type | routed | original | new (max 0, r−o) |
|---|--:|--:|--:|
| solder_mask_bridge | 221 | 0 | 221 |
| clearance | 108 | 502 | 0 |
| courtyards_overlap | 15 | 0 | 15 |
| invalid_outline | 2 | 0 | 2 |
| hole_clearance | 1 | 1 | 0 |
| npth_inside_courtyard | 1 | 0 | 1 |
| **total violations** | **348** | **503** | — |
| **unconnected items** | **499** | **0** | — |

- **kicadRealViolations = 239** (per-type positive difference, baseline-noise excluded per BRIEF).
  Straight total-minus-total is 348 − 503 = **−155** (routed has *fewer* total violations because
  T3 stripped the pre-existing copper that caused the original's 502 clearance hits).
- **Honesty caveat on the 239**: dave added **zero** copper, so *none* of the 239 are routing
  defects. They are **ingest artifacts**: `solder_mask_bridge ×221` from T2 stripping the copper
  pours that defined mask openings; `invalid_outline ×2` from the T11 bbox replacement; the
  `courtyards_overlap ×15` / `npth_inside_courtyard ×1` deltas are placement/down-port differences
  (KiCad-10 reading the down-ported 20240108 file vs the native 20241229 original). The BRIEF's
  mechanical "new types = real" rule scores them 239, and I report that number faithfully, but the
  attribution is: **0 routing violations, 239 ingest-transform artifacts.**
- **kicadUnconnected (routed) = 499.** Because dave laid 0 tracks, essentially the entire board is
  unconnected. Of these, the **zone-stripped power nets** (70 pours removed by T2 — GND/VDD/VDDQ/
  VPP families) would read unconnected even after a good signal route until repour; but here the
  499 is dominated by dave routing **nothing at all**, not merely by stripped zones. Counting them
  separately is moot at 0.0% completion — the honest statement is "dave connected none of it."

## 5. Verdict

**UNDECIDED** — honest (dave did not fake success), 3 s wall, 0.0 % completion, 497 opens. Not a
TIMEOUT, not an INGEST-FAIL (parse proven, exit 3). But it is a *degenerate* UNDECIDED: the router
executed **0 negotiation iterations** and produced **0 tracks**, with a misleading "iteration
budget" reason. Current dave **cannot start** routing a 12-layer, 762-net, ~78 M-cell board at the
board's own 0.05 mm grid. Two follow-ups are owed to the campaign:
1. **W6-INGEST**: hoist fp_line Edge.Cuts outlines (limit #4) so this board keeps its true shape.
2. **dave core / W6-GPU scale**: the empty-plan / zero-iteration collapse at this scale, and the
   incorrect "negotiation iteration budget" reason string when `iters == 0`.

Related: [[Wave6/INGEST-TOOL]], [[Wave6/CAP-UNIVERSAL]], [[Wave6/CAP-FABREADY]], [[Wave6/CAP-DDR]]
(this is a DDR length-tuning proving-ground board — untested here because routing never began).
</content>
</invoke>
