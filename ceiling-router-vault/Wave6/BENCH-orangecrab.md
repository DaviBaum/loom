# BENCH — orangecrab (gauntlet board 3): verdict **TIMEOUT**

W6-BENCH baseline, 2026-07-17 late session. Board 3 of the [[Wave6/BRIEF]] 10-board
gauntlet: **OrangeCrab r0.2**, 6 copper layers, 169 real nets, ECP5 BGA-381 FPGA +
DDR3 x16 — the smallest board in the gauntlet that carries a real memory bus.

Work dir: `C:/Users/Davi/AppData/Local/Temp/claude/c--Users-Davi-loom/3f721243-e620-463b-9aea-023c146f8710/scratchpad/wave6-bench/orangecrab/`

## 1. Obtain — OK

`https://raw.githubusercontent.com/orangecrab-fpga/orangecrab-hardware/main/hardware/orangecrab_r0.2/OrangeCrab.kicad_pcb`
(branch `main`, first try) → 2 679 533 bytes, saved as `original.kicad_pcb`.
**KiCad 5.1.5, format version 20171130** — the oldest dialect the gauntlet has hit
so far. 167 footprints (as legacy `(module …)`), 170 net entries (169 real),
7 996 pre-routed copper elements, 95 copper pours, 6-layer stackup absent (KiCad 5
had no `(stackup)`).

## 2. Ingest — OK, after a general tool fix (the vacuous-ROUTED trap)

First `tools/ingest.py` run reported a clean 7-transform ingest and smoke PASS —
and the subsequent full route returned **ROUTED 100 %, 0.000 mm wire, 0 vias, in
1 second**. That was a **lie by vacuity**: KiCad ≤5 spells footprints `(module …)`,
dave's parser consumes only `footprint` (`ceiling-router/crates/io-kicad/src/extract.rs:262`,
unknown tokens pass through), and ingest.py's own pad passes also walked only
`footprint` — so all 167 modules and every pad vanished silently. Zero pads → zero
airwires → completion 100 % of nothing. The smoke gate passed for the same reason.

Fixed **in the tool, general-case** (see [[Wave6/INGEST-TOOL]] § Gauntlet amendments):

1. **T0 module-rename pre-pass**: top-level `(module …)` head tokens renamed
   `footprint` before any other pass (inner grammar is dialect-shared).
2. **Vacuity gate**: if a board declares ≥1 real net but zero post-transform pads
   carry `(net …)`, ingest exits `INGEST FAIL` instead of handing the router an
   empty problem.

Re-ingest (`python dave/tools/ingest.py original.kicad_pcb . --name orangecrab`) —
10 transform kinds, 0 warnings:

| transform | count | note |
|---|--:|---|
| module-rename | 167 | legacy dialect → `footprint` |
| version | 1 | 20171130 → 20221018 |
| zones-strip | 95 | pours removed, 1 keepout kept; repour after routing |
| copper-strip | 7 996 | pre-existing segments/vias (EMIT FIDELITY) |
| pad-shape | 36 | custom/trapezoid → rect |
| pad-nocopper | 190 | `*.Cu` added |
| arc-convert | 4 | old `(angle)` arcs → exact mid-format |
| quantize-decimals | 5 | >6 fractional digits → 6 (D-049) |
| stackup-inject | 1 | 6-layer stackup synthesized |
| spec | 1 | **board's own `net_class` block**: width 0.0889 mm, clearance 0.0889 mm, via 0.6/0.4, grid 0.05 |

Smoke (1 iter): exit 3, honest UNDECIDED, completion 1.9 %, wire 1 090.9 mm,
LB 1 607.8 mm — real work, non-vacuous. Ingest verdict: **PASS**.

## 3. Route — **TIMEOUT at 1 500 s**

`dave.exe route orangecrab.kicad_pcb --out out --master on --max-iters 200`,
wrapped in `timeout 1500` → **rc=124, wall 1 500 s, killed mid-negotiation**.
Artifacts stop at stage 3 (`stage3/stage_result.json`: `"no certificate — routing"`);
no stage 5 report, no routed board file, no final state line was ever printed.

The only honest completion snapshot is the ingest smoke at `--max-iters 1`
(600 s budget, it finished):

| metric | value (1-iter smoke, NOT the timed-out run) |
|---|--:|
| completion % | 1.9 |
| DRC violations | 138 495 |
| opens | 64 |
| wirelength (mm) | 1 090.914 |
| vias | 70 |
| LB (mm) | 1 607.84 |
| verdict | UNDECIDED (honest, budget-named) |

Reading: one negotiation iteration on this board already costs minutes; 200 iters
+ `--master on` under a 0.0889 mm rule set on a 0.05 mm grid across 6 layers with a
BGA-381 fanout does not fit in 25 minutes on this machine. This is exactly the
[[Wave6/GPU-DESIGN]] motivation: sequential negotiation A* is ~99 % of wall.

## 4. KiCad cross-check — routed side N/A (no routed output exists)

- **Original** board DRC (`kicad-cli 10.0.3 pcb drc --format json`): **773
  violations, 0 unconnected** (`original-drc.json`). Noise profile for the future
  baseline-noise exclusion: annular_width 199, hole_clearance 199, lib_footprint
  issues/mismatch 149, clearance 77, copper_edge_clearance 41, text_height 36,
  hole_to_hole 28, courtyard family 19, track/via_dangling 11, solder_mask_bridge 6,
  zones_intersect 5, silk_edge 2, npth_inside_courtyard 2, items_not_allowed 1,
  malformed_courtyard 1.
- **Routed** board DRC: **not run — there is no routed board**. No
  kicadRealViolations / kicadUnconnected numbers exist for this baseline; inventing
  them from the smoke artifacts would be inflation.

## 5. Verdict — **TIMEOUT** (honest)

| field | value |
|---|---|
| located | yes (`main` branch, first URL) |
| parsed | yes (after general T0 fix; 0 warnings) |
| routed | **no — TIMEOUT at 1 500 s**, killed during negotiation |
| completion | unknown for the timed-out run; 1.9 % at 1 iter |
| KiCad cross-check | original only: 773 violations / 0 unconnected |

What this baseline teaches wave 6:

1. **KiCad ≤5 dialect support is now real** — T0 lands the first 20171130 board;
   the vacuity gate makes "100 % of nothing" impossible for every future board.
2. **The vacuous-ROUTED trap is a router-side hole too**: dave itself happily said
   ROUTED on a board with zero airwires and 169 declared nets. The
   [[Wave6/CAP-FABREADY]] stage-6 gate (0 unconnected measured by KiCad, not
   asserted) would have caught it; a cheap router-side vacuity check (declared
   real nets vs. routable airwires) is worth adding independently.
3. **orangecrab is a wall-clock stress**, not a feasibility stress: 6 layers,
   3.5 mil rules, BGA-381. It should become a headline speedup exhibit for
   [[Wave6/GPU-DESIGN]]; until then, gauntlet reruns need either a bigger budget
   (CNH-scale runs took well under this, so this is board-hardness, not setup) or
   `--max-iters` staging to get an honest completion% at timeout.

Related: [[Wave6/BRIEF]] · [[Wave6/INGEST-TOOL]] · [[Wave6/CAP-FABREADY]] · [[Wave6/GPU-DESIGN]]
