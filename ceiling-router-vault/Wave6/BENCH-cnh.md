# BENCH — cnh (gauntlet board #10, CNH Functional Tester, 4L, 764 nets): verdict **ROUTED**

W6-BENCH honest baseline of **current** dave (fb0ab91, binary 2026-07-17 18:56) against the
freerouting Issue230 fixture "CNH-Terminator, Speed & Flow Sensor Tester" (TRISON SOLUTIONS,
rev B — ships unrouted). Ingest via [[Wave6/INGEST-TOOL]]. Work dir:
`scratchpad/wave6-bench/cnh/`.

**Headline: dave routes the whole board — 100 % completion, 0 dave-DRC, 0 opens,
KiCad-confirmed 0 unconnected, 5478.7 mm wire, 5 vias, certified LB 4526.3 mm → 21.0 %
gap, 237 s wall.** Not yet fab-clean under the board's own rules: 26 KiCad-real
violations, all three classes root-caused below (keepout zones dave doesn't model; board
setup hole clearances the spec doesn't carry).

## 1. Obtain — located: true

- Local copy already downloaded: `scratchpad/cnh.unrouted.kicad_pcb` (2 375 354 bytes).
- Header: `(version 20221018) (generator pcbnew)` — inside io-kicad's window, no
  version bump needed. 4 copper layers (F.Cu, In1.Cu power, In2.Cu power, B.Cu),
  764 real nets, 976 pads across 81 footprints, board 203.2 × 165.1 mm.

## 2. Ingest — clean, one trap worth recording

`python dave/tools/ingest.py cnh.unrouted.kicad_pcb . --name cnh` → 7 transform kinds,
0 warnings, smoke PASS:

- zones-strip x1 (one copper pour removed for repour), copper-strip x9 (pre-existing
  segments/vias), pad-shape x4 (custom→rect), pad-nocopper x4 (`*.Cu`),
  quantize-decimals x6, **grid-cap x1: pitch 0.1 → 0.13 mm** (4-layer lattice over
  203.2 × 165.1 mm at 0.1 mm = 13.4 M nodes > the 8 M `MAX_NODES` cap, rgrid.rs:290),
  spec x1 (width 0.25 [defaults], clearance 0.2 [fallback], via 0.6/0.3 [defaults],
  grid 0.13).

**The trap (independent confirmation of the rdimm-ddr4 amendment, no new code):** this
agent's first ingest ran a copy of the tool from *before* the peer's 23:19
`clamp_grid_to_node_cap` landing. That spec said grid 0.1 mm → dave's `build_grid`
refused the 13.4 M-node lattice in **5 ms** and the run collapsed to the by-now-familiar
zero-iteration signature: `negotiate iters:0`, 0 % completion, 64 opens, and the
**fabricated "budget spent: negotiation iteration budget"** line — the refusal reason in
`RouteStats::notes` (router/src/lib.rs:267) is never surfaced by the run crate
(pipeline.rs:229-243, 324-329). Bisection here independently re-proved the whole chain:
board bytes fine (same board + capped spec routes; same board + 0.1 mm spec dies; line
endings, pad line-joins, quantized 3D offsets all exonerated by construction of hybrid
files). Re-ingest with the current tool → grid-cap fires → everything below. Recorded in
[[Wave6/INGEST-TOOL]] "Gauntlet amendments" as a confirmation entry.

## 3. Route — ROUTED, the full 764 nets, power as tracks

`dave route cnh.kicad_pcb --out out --master on --max-iters 200` under `timeout 1500`:

| metric | value |
|---|--:|
| final state | **ROUTED** (exit 0) |
| wall | **237 s** |
| completion | **100.0 %** |
| dave DRC violations | 0 |
| opens | 0 |
| wirelength | 5478.731 mm |
| vias | 5 |
| certified LB | 4526.35 mm |
| gap | **21.0 %** (952.4 mm over LB) |
| negotiation | converged within the 200-iter budget |

This is the first gauntlet board to go end-to-end ROUTED through the auto-ingest path —
and it slightly beats the wave-5 manual-surgery run (5478.7 mm / 5 vias vs cnhfull's
5521.2 mm / 8 vias; same 4-layer full-connectivity task, power nets routed as tracks
since the single pour was stripped for repour).

## 4. KiCad cross-check (kicad-cli 10.0.3, board's own rules)

- **Original** `cnh.unrouted.kicad_pcb`: 89 violations (81 `lib_footprint_issues`,
  8 `silk_over_copper`), 144 unconnected.
- **Routed** `out/64c85458c3da73da/stage4/cnh.routed.kicad_pcb`: 115 violations,
  **0 unconnected**.

**kicadUnconnected = 0** — genuinely zero, not a plane-cheat artifact: dave routed the
power nets (GND/+12V/+5V) as copper tracks, so nothing depends on the stripped pour.
(The stripped pour still owes a repour for fab intent — current, thermal, EMC — but
connectivity does not hang on it.)

**kicadRealViolations = 26** (routed-minus-original per violation type; the 89 baseline
noise items are unchanged, delta exactly 0 on both noise types). All 26 are
dave-produced copper, three classes, each root-caused:

1. **`items_not_allowed` x13** — dave tracks (/ENA-, /DIR-, /PUL-, /RLY1, /RLY2 on
   F.Cu/B.Cu) crossing the board's **footprint-internal keepout zones** (MH_KEEPOUT /
   Mount_Keepout around mounting holes, `(keepout (tracks not_allowed) (vias
   not_allowed))`). ingest's zones-strip walks only *top-level* zones ("0 keepout
   zone(s) kept" counts those); footprint-internal zones pass through untouched — and
   io-kicad does not extract zones from inside footprints, so dave never saw them.
   Hard-keepout enforcement exists (AUDIT-BASELINE: keepouts YES) but only for zones it
   is fed. → [[Wave6/CAP-UNIVERSAL]] ask: hoist footprint-internal keepout zones during
   extraction (or in ingest.py as an interim transform).
2. **`hole_clearance` x11** — tracks 0.206–0.230 mm from the NPTH mounting holes of
   XA1, board setup constraint `hole_clearance` 0.25 mm. The spec carries one
   `clearance_nm` = 0.2 mm (netclass fallback); board-setup hole-specific constraints
   are not extracted and dave has no hole-clearance rule class distinct from copper
   clearance. Same mounting-hole area as class 1.
3. **`hole_to_hole` x2** — one dave via (/Vin_Atmega) drilled 0.221 mm from C3's PTH
   hole, board min 0.2495 mm. Same missing rule class (drill-to-drill).

So the BRIEF success bar "0 real violations under the board's own rules" is **not yet
met** — honestly: dave's internal DRC is 0 because dave's rule set is a subset of the
board's (no footprint-keepout geometry, no hole-clearance/hole-to-hole classes). These
are exactly the rules-parity items [[Wave6/CAP-FABREADY]]'s stage-6 fab gate is designed
to catch, and the extraction gaps belong to [[Wave6/CAP-UNIVERSAL]] rules synthesis.

## 5. BENCH schema

| field | value |
|---|---|
| board | cnh |
| layers | 4 |
| located / parsed / routed | true / true / true |
| verdict | **ROUTED** |
| wallSec | 237 |
| completionPct | 100.0 |
| drc (dave) | 0 |
| opens | 0 |
| gapPct | 21.0 |
| kicadRealViolations | 26 |
| kicadUnconnected | 0 |

Related: [[Wave6/BRIEF]] · [[Wave6/INGEST-TOOL]] · [[Wave6/CAP-UNIVERSAL]] ·
[[Wave6/CAP-FABREADY]] · [[Wave6/BENCH-ecp5-mini]] · [[Wave6/BENCH-rdimm-ddr4]]
