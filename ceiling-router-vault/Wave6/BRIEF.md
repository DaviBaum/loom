# WAVE 6 — GPU DAVE + TOTAL CAPABILITY: the "print it and it works" campaign

Commissioned by Dave, 2026-07-17 (late evening session). Orchestrator: Claude Opus session `3f721243`.
Fleet: Fable 5 agents (Opus fallback on model-cap errors). All agents THINK IN THIS VAULT —
write your working notes and final designs here, link them from [[Wave6/INDEX]], read your
peers' notes before finalizing. This folder is the campaign's shared brain.

## Mission (Dave's words, distilled)
dave must route ANY real KiCad board **perfectly in one go, super quickly, using the GPU** —
output ready to fab: "i print it and have it working off the bat." Including DDR/memory-bus
length tuning. Then build it and audit it. "THIS HAS TO BE ACTUALLY PERFECT."

## The four untouchables — no design may weaken these
1. **Route-or-certify.** Routes 100% legally or emits an independently checkable infeasibility
   proof + a priced repair menu from LP duals. Never an unexplained unrouted net.
2. **Homotopy sketches + T3.1 finiteness.** Search over routes up to homotopy with the proven
   word-length lower bound (length ≥ const × (k−1)) giving an explicit termination budget.
3. **The convex-geometry core.** Variable-clearance shortest paths with the tangent-chord
   Laplacian Hessian (verified to 1e-8) making joint width+routing optimization tractable.
4. **Joint trace synthesis dominance.** Width/impedance/clearance optimized WITH topology,
   with the two-net counterexample killing width-first pipelines.
Plus the standing laws: exact i128 legality (floats never decide), bit-determinism (same seed
byte-identical; GPU==CPU), honest refusal (UNDECIDED with reason, never fake success).

## Workstreams
- **W6-GPU** — GPU acceleration with an *insane* end-to-end speedup on the RTX 3090, preserving
  all four untouchables + determinism. Known baseline: route wall is sequential negotiation A*
  + exact acceptance (~99% of wall); existing dave-gpu FloatBatch seam covers <1%.
- **W6-CAP** — close the capability audit (2026-07-17, orchestrator session): the ~25 NOs and
  5 PARTIALs. Audit evidence lives in the session transcript; summary in [[Wave6/AUDIT-BASELINE]].
- **W6-BENCH** — the 10-board real-world gauntlet (below): baseline current dave honestly,
  then regression-gate every build phase against it.
- **W6-INGEST** — universal ingestion: any KiCad version/dialect in, no manual surgery, rules
  auto-extracted from the board's own netclasses/stackup; zones/pours handled, not stripped.
- **W6-FABREADY** — define + enforce "perfect out of the box": board's own rules, planes
  repoured, KiCad DRC clean under the BOARD's constraints, every net connected — measured,
  not asserted.

## The 10-board gauntlet
| # | board | layers | nets | source |
|---|---|---|---|---|
| 1 | Omega MSX mainboard | 2 | 407 | skiselev/omega `Mainboard/KiCad/Omega-Mainboard.kicad_pcb` |
| 2 | ecp5-mini r0.2 | 4 | 149 | joshajohnson/ecp5-mini `hardware/0.2/ecp5-mini.kicad_pcb` |
| 3 | OrangeCrab r0.2 | 6 | 170 | orangecrab-fpga/orangecrab-hardware `hardware/orangecrab_r0.2/OrangeCrab.kicad_pcb` |
| 4 | Jetson Orin Baseboard | 8 | 799 | antmicro/jetson-orin-baseboard (locate .kicad_pcb) |
| 5 | Virgo laptop mainboard | 10 | 1517 | system76/virgo `pcb-rpl-uph/virgo-rpl-uph.kicad_pcb` |
| 6 | DDR4 RDIMM tester | 12 | 919 | antmicro/rdimm-ddr4-tester (locate) |
| 7 | SODIMM DDR5 tester | 12 | 762 | antmicro/sodimm-ddr5-tester (locate) |
| 8 | LPDDR4 test board | 8 | 670 | antmicro/lpddr4-test-board (locate) |
| 9 | Zynq DFT board | 8 | 302 | juliancoy/zynqPCB `DFTBoard.kicad_pcb` |
| 10 | CNH Functional Tester | 4 | 765 | freerouting fixtures Issue230 (ships unrouted) |
Boards 6–8 are the DDR length-tuning proving grounds. Success bar per board: parse without
manual surgery → route → KiCad DRC **under the board's own rules**: 0 unconnected, 0 real
violations (baseline-noise types excluded by comparing against the original file's DRC).

## Session facts the fleet should know
- dave repo: `C:/Users/Davi/loom/dave` (release binaries built: `target/release/dave.exe`, `dave-bench.exe`).
- Parser: `C:/Users/Davi/loom/ceiling-router/crates/io-kicad` (versions 20221018–20240108 only).
- Proven manual-surgery recipe (to be automated in W6-INGEST): version token bump; strip zones
  (repour later); strip pre-existing segments/vias (else EMIT FIDELITY divergence); custom pads
  → rect + drop (primitives)/(options) blocks paren-matched; no-copper pads get `*.Cu`;
  old-style `(gr_arc (angle))` → mid-format or lines; roundrect_rratio ≤6 decimals; Edge.Cuts
  must chain closed (TOL 1µm); stackup must exist and match copper-layer count exactly.
- Real-board results so far: CNH signals-only ROUTED 9.2% gap; CNH full (power as tracks)
  ROUTED 22% gap, KiCad-confirmed 0 unconnected; ecp5-mini BGA: 79.1% @ default iters,
  91.9% @ --master --max-iters 400 (opens stuck at 6), honest UNDECIDED both times.
- bm4 (16L) lesson: out-of-envelope + generic rules = legal-but-crude; envelope and REAL rules matter.

## Pipeline discipline
- `usage-watchdog/PROTOCOL.md` governs pausing/resuming: fleet pause at 92% five-hour when ≥3
  agents in flight; never launch a new fleet above 75%; weekly ≥90% → pause to weekly reset.
- Model policy: Fable 5 primary for all reasoning; on model-scoped cap errors (agent dies while
  probe percentages look low) → rerun that agent on Opus. The orchestrator's workflow wrapper
  does this automatically.
- Every workflow launch/resume updates `usage-watchdog/state.json`.

## Deliverables ordering
Theory (this fleet) → synthesis into `WAVE6.md` (vault + dave repo) → build fleets per
milestone with regression gates on the 10-board gauntlet → final audit fleet. Honesty ledger
discipline throughout: every PROVISIONAL marked, every refusal explained, no silent caps.
