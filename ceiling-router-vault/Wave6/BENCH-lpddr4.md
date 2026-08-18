# BENCH — lpddr4 (antmicro LPDDR4 test board, 8L, 670 nets)

Gauntlet board #8 of [[Wave6/BRIEF]] ("The 10-board gauntlet"), one of the three DDR
length-tuning proving grounds. Bench run 2026-07-17 (late night), dave `target/release`
binary of the wave-5 merge. Work dir:
`C:/Users/Davi/AppData/Local/Temp/claude/c--Users-Davi-loom/3f721243-e620-463b-9aea-023c146f8710/scratchpad/wave6-bench/lpddr4/`

**Verdict: TIMEOUT** (route killed at the 1500 s cap; no routed output produced, so the
KiCad cross-check on routed copper could not run). Honest per the never-inflate rule.

## 1. Obtain

- GitHub API recursive tree of `antmicro/lpddr4-test-board` (`git/trees/HEAD?recursive=1`,
  not truncated): exactly one board file, top-level `lpddr4-test-board.kicad_pcb`
  (48,308,827 bytes) + sibling `lpddr4-test-board.kicad_pro`.
- Downloaded via `raw.githubusercontent.com` — size matches the tree entry. rev "1.1.5",
  generator pcbnew 9.0, **format version 20241229** (KiCad 9 — outside io-kicad's
  20221018–20240108 window, so ingest must down-port).
- Board: 110 × 90 mm outline, 8 copper layers, 670 nets, 78 copper pour zones.

## 2. Ingest (tools/ingest.py)

First pass (pre grid-cap fix) applied 6 transform kinds, all general:

| transform | count | detail |
|---|---:|---|
| version | 1 | 20241229 → 20240108 (warning: newer dialect tokens pass unvalidated) |
| zones-strip | 78 | copper pours removed (1 keepout kept); repour after routing |
| copper-strip | 6926 | pre-existing segments/vias/arcs removed (EMIT FIDELITY) |
| pad-shape | 9 | custom/trapezoid → rect, (options)/(primitives)/(rect_delta) dropped |
| pad-nocopper | 94 | `*.Cu` added to pads with no copper layer |
| spec | 1 | width 0.1 [observed copper mode], clearance 0.1 [fallback clamp], via 0.5/0.2, grid 0.05 |

Smoke: PASS (dave parsed the board).

### The silent 0% — root cause found and fixed (general case)

The first route attempt returned in **3 s**: `completion 0.0 %, 325 opens, 0 iterations,
UNDECIDED`. Diagnosis, code-verified:

- At the synthesized 50 µm pitch, the lattice over the 110 × 90 mm outline × 8 layers is
  `2201 × 1801 × 8 ≈ 31.7 M` nodes — over dave's hard cap `MAX_NODES = 8_000_000`
  (`dave/crates/space/src/rgrid.rs:290,331`). `build_grid` refuses, `route()` returns an
  empty routing (`dave/crates/router/src/lib.rs:264-269`).
- **Reporting gap (router-side, filed not fixed here):** the refusal reason lands in
  `stats.notes` (`router/src/lib.rs:267`) but `run/src/pipeline.rs` never forwards
  `stats.notes` into the report — only the EMIT-FIDELITY note (pipeline.rs:261) ever
  reaches the `## Notes` section (`run/src/report.rs:160`). So the run *looks* like a
  budget exhaustion ("raise --max-iters") when it is actually a grid refusal with zero
  search performed. stage3 even records `verdict: ok, iters: 0`. This violates the spirit
  of honest refusal (law 3): the UNDECIDED is honest but the *reason* is wrong. Router
  fleet should wire `RouteStats::notes` into `ReportInput::notes`. Same symptom was seen
  on virgo (see [[Wave6/BENCH-virgo]], empty master plan) — two distinct causes, one
  indistinguishable report.
- **Ingest fix (general):** `ingest.py::clamp_grid_to_node_cap()` — Edge.Cuts bbox ×
  board's own layer count, pitch raised in deterministic 5 µm steps until
  `(w/p+1)(h/p+1)·layers ≤ 8 M`. Landed concurrently by the rdimm-ddr4 bench agent
  (66 M nodes there — same failure class on a 12L board); independently diagnosed here on
  lpddr4 with exact-arithmetic corroboration. Documented under "Gauntlet amendments" in
  [[Wave6/INGEST-TOOL]]. On lpddr4: pitch 0.05 → **0.1 mm** → `1101 × 901 × 8 = 7.94 M`
  nodes, under the cap. Re-ingest adds transform `grid-cap x1`; spec now
  `grid_pitch_nm: 100000`.

## 3. Route

```
timeout 1500 dave.exe route lpddr4.kicad_pcb --out out --master on --max-iters 200
```

- **exit 124 at wall = 1500 s: TIMEOUT.** dave was killed mid-negotiation; run.log shows
  `route start` at 63 ms and no `route done`. No stage4 emit, no stage5 report — the only
  `*.routed.kicad_pcb` in the artifact dir is the empty-copper emit of the first (grid-refused)
  run, which shares run id `44556d61a2bda3c7` because the board bytes (and sha) are identical
  and the spec sidecar is not part of the run id.
- Stage metrics for the timed-out run: **none exist** (dave buffers everything to the end).
  completion/DRC/opens/wire/vias/gap: not measured — not fabricated here.
- Context that taints the wall number: **4 dave.exe processes were running concurrently**
  (peer gauntlet agents, 0.6–0.9 GB each) on this machine during the run. The 1500 s wall
  is therefore an upper-bound-noisy measurement; a clean re-run may fit the cap. It is still
  recorded as TIMEOUT per the never-inflate rule.
- Scale context: 7.94 M nodes is just under the cap and ~4× the largest previously-routed
  board; sequential negotiation A* at ~99% of wall ([[Wave6/BRIEF]] W6-GPU baseline) makes
  this exactly the board class the GPU workstream must rescue.

## 4. KiCad cross-check

- **Original file** (noise baseline, kicad-cli 10.0 DRC, JSON): **1601 violations,
  0 unconnected.** By type: clearance 502, drill_out_of_range 199, track_width 199,
  lib_footprint_issues 199, text_height 199, silk_overlap 176, copper_edge_clearance 62,
  silk_over_copper 37, courtyards_overlap 24, silk_edge_clearance 2, zones_intersect 1,
  via_diameter 1. (Saved: `orig-drc.json`; diff script `drcdiff.py` ready in the work dir.)
- **Routed file: not produced** (timeout) → kicadRealViolations / kicadUnconnected
  **not measurable**. The unconnected-by-net split (power nets stripped of zones) is
  prepared in `drcdiff.py` for the re-run.

## 5. What the re-run needs (handoff)

1. Longer budget or a quieter machine: re-run with the same command, no peer dave.exe
   processes, cap ≥ 3600 s — or wait for W6-GPU.
2. Router fleet: surface `RouteStats::notes` in the report (the silent-grid-refusal gap
   above) and consider a mid-run heartbeat/checkpoint so a timeout leaves evidence
   (iterations completed, current opens) instead of nothing.
3. The grid-cap coarsening (0.1 mm pitch = min(width, clearance)) may itself pinch BGA
   escape on this board; if the re-run stalls below ~95%, raising MAX_NODES (memory
   permitting) beats coarsening further.

## BENCH schema (returned to orchestrator)

board=lpddr4, layers=8, located=true, parsed=true, routed=false, wallSec=1500,
verdict=TIMEOUT, url=https://github.com/antmicro/lpddr4-test-board

Related: [[Wave6/INGEST-TOOL]] · [[Wave6/BRIEF]] · [[Wave6/BENCH-virgo]] · [[Wave6/CAP-DDR]]
