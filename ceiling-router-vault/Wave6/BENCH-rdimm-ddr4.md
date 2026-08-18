# BENCH — rdimm-ddr4 (gauntlet board #6, DDR4 RDIMM tester, 12L, 919 nets)

W6-BENCH baseline, 2026-07-17 late session. See [[Wave6/BRIEF]] (gauntlet row 6),
[[Wave6/INGEST-TOOL]] (Gauntlet amendments — this board added one), and the sibling
DDR proving-ground note [[Wave6/BENCH-sodimm-ddr5]].

## Verdict: INCOMPLETE (route in flight at forced agent cutoff) — honest, not fabricated

- **OBTAIN: OK.** `antmicro/rdimm-ddr4-tester` @ main, single top-level
  `data-center-rdimm-ddr4-tester.kicad_pcb` (66.6 MB, version 20221018, rev 1.2.4).
  Work dir: `C:/Users/Davi/AppData/Local/Temp/claude/c--Users-Davi-loom/3f721243-e620-463b-9aea-023c146f8710/scratchpad/wave6-bench/rdimm-ddr4/`.
- **INGEST: OK, after a general-case tool fix** (grid-cap; below). 7→8 transform kinds,
  0 warnings: zones-strip ×117 (219 keepouts kept), copper-strip ×24 447, pad-shape ×4,
  pad-nocopper ×239, pad-unknown-layer ×3, quantize ×1, grid-cap ×1. Rules from the
  board's own copper: width 0.1 mm, clearance 0.1 mm, via 0.5/0.2 mm. Outline chains
  closed natively (152.886 × 90.0 mm — no bbox fallback, unlike virgo/sodimm).
  Smoke: PASS-PROVISIONAL (dave parsed; the `--max-iters 1` leg exceeded the 600 s
  smoke cap doing real lattice work — parse itself proven).
- **ROUTE: NOT MEASURED.** First run (pre-fix spec, 0.05 mm grid): UNDECIDED 0.0 % in
  8.5 s, `iters:0` — the degenerate zero-iteration refusal (root-caused below, the
  actual finding of this bench). Second run (fixed spec, 0.145 mm grid,
  `--master on --max-iters 200`, `timeout 1500`): route stage genuinely started
  (~7.9 M-node lattice) and was **still running at forced agent cutoff** — no verdict,
  no stage-5 report. Like [[Wave6/BENCH-zynq-dft]]: not measured, not fabricated.
  Run dir: `…/rdimm-ddr4/out/93317bcf1e2ec256/` (run.log shows `route start`, no `done`).
- **CROSS-CHECK: half done.** Original-file KiCad 10.0.3 DRC baseline captured
  (`original.drc.json`): **1593 violations / 0 unconnected** — clearance 509,
  hole_clearance 200, drill_out_of_range 199, track_width 199, lib_footprint_issues 199,
  text_height 199, copper_edge_clearance 31, silk/courtyard/zone noise the rest.
  This is the noise-exclusion baseline for the routed diff. Routed-file DRC owed
  once the route lands.

## The finding: the zero-iteration UNDECIDED epidemic, root-caused

Board #6 reproduced the exact degenerate failure [[Wave6/BENCH-sodimm-ddr5]] and
[[Wave6/BENCH-virgo]] recorded (0 iterations, 0 %, empty master plan, seconds not
minutes). Root cause, file:line:

1. ingest.py synthesized `grid_pitch_nm = min(clearance,width)/2 = 50 µm` with no
   regard to board area or layer count. This board at 50 µm × 12 layers =
   **66.1 M lattice nodes**.
2. dave's `build_grid` hard-refuses lattices over `MAX_NODES = 8_000_000`
   (`dave/crates/space/src/rgrid.rs:290,331-337`) with reason
   `"grid would have N nodes (cap 8000000)"` and retry hint
   `"raise grid_pitch_nm in the board spec"`.
3. **The refusal is silently swallowed**: it goes into `RouteStats::notes`
   (`dave/crates/router/src/lib.rs:266-269`) but `run_route` never surfaces
   `rr.stats.notes` (`dave/crates/run/src/pipeline.rs:229-243`), and stage 5
   fabricates a generic `"budget spent: negotiation iteration budget"` for any
   non-green outcome (`pipeline.rs:324-329`) — even when 0/200 iterations ran.
   That is an honest-refusal-law violation (wrong reason reported). Virgo (10L,
   bbox) and sodimm (12L, 147×110 mm) are both far over 8 M nodes at 50 µm — same
   mechanism, now explained. Fix owed in the run crate: plumb `stats.notes` into
   report.md and derive the `undecided` budget line from the actual refusal.

## Ingest-tool amendment (general-case, in `dave/tools/ingest.py`)

`clamp_grid_to_node_cap()` — after the base-pitch formula, compute the Edge.Cuts
endpoint bbox (existing `outline_prims()`) and the board's copper-layer count, then
raise pitch in deterministic 5 µm steps until `(w/p+1)(h/p+1)·layers ≤ 8 M`
(`ROUTER_MAX_NODES`, mirrors rgrid.rs). Reported as `grid-cap`; no-op when the base
pitch fits, so every previously-ingested board is byte-identical. On this board:
50 µm → **145 µm** (7.86 M nodes). Board-agnostic — uses only the board's own
outline and layers table. Full entry in [[Wave6/INGEST-TOOL]] § Gauntlet amendments.

## Honest caveats for the eventual routed measurement

- 145 µm pitch on a DDR4 board with 0.1 mm rules is coarse; completion/gap numbers
  will reflect the node-cap ceiling, not dave's best. The real fix is W6-GPU scale
  (36 M+ nodes, [[Wave6/GPU-DESIGN]] Virgo budget) — this board is a regression-gate
  target for it.
- Power nets ride as tracks (pours stripped); KiCad DRC on the routed file will show
  stripped-zone unconnected items — count separately, per BRIEF noise-exclusion.

## Follow-up (owed)

1. Let the in-flight run finish (or re-run: `dave.exe route rdimm-ddr4.kicad_pcb
   --out out --master on --max-iters 200` under `timeout 1500`) and record wall,
   state line, stage-5 metrics.
2. `kicad-cli pcb drc --format json` on the routed emit; real-violation diff vs the
   1593-violation baseline above; unconnected split (signal vs stripped-power).
3. File the run-crate notes-plumbing fix (honest-refusal defect above).
