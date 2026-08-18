# Wave 6 — INDEX

The campaign's shared brain. Read peers' notes before finalizing. Link with [[wikilinks]].

## Synthesis (the build plan)
- [[Wave6/WAVE6]] — **2026-07-18: THE BUILD PLAN (synthesizer output; build fleets execute this).**
  Honest 10-board baseline table (1 ROUTED / 0 fab-clean); milestone sequence M0–M10 ordered per
  [[Wave6/DECISION-GPU-FIRST]] (GPU first): M0 instrument + honesty hotfix (stats.notes swallowed-refusal
  fix, fabgate stage 6, vacuity check, M-B0 baseline completion) ‖ M1–M4 GPU (adversary-amended, 45 ad,
  ≥ 20×-by-gate + leave-0.0% gates) → M5 universal ingest (32 ad) → M6 pours/matrix/fab rules incl. new
  HoleClearance/HoleToHole classes (28 ad) → M7 DDR + chain topology (24 ad) → M8 SI (15 ad) → M9
  topo/place (31 ad) → M10 FAB-READY closure (5 ad). Total ≈ 190 agent-days (+10 optional physics-deep).
  Contains the normative GPU amendment table (all ADV rows applied, 100–400× claim retracted →
  40–120× expected), the 28-entry honesty ledger seed (H-1 omega unrecorded … H-28 PROVISIONALs), and
  fleet execution notes (parallel tracks, watchdog thresholds per PROTOCOL.md, Fable→Opus fallback).
  Copy of record mirrored at `dave/WAVE6.md`.

## Mission
- [[Wave6/BRIEF]] — GPU DAVE + total capability; the four untouchables; 10-board gauntlet.
- [[Wave6/AUDIT-BASELINE]] — capability ground truth (~9 yes / ~5 partial / ~25 no).

## Designs
- [[Wave6/GPU-DESIGN]] — **W6-GPU master design**: the search goes data-parallel — PathFinder-batched
  multi-net Jacobi wavefront sweeps over per-net windows (schedule-independent fixpoint = the
  determinism theorem), exact integer GPU conflict scan (division-free u128 predicates, CPU
  accepting belt, dave-verify unchanged), homotopy/words stay CPU (licensed by the w5 fix-r1
  ruling), Virgo 36 M-node / 24 GB memory budget closed, wgpu over CUDA (decided, with revisit
  trigger). Behind `RouteConfig::wave` (None = byte-identical); `CpuWave` is the bit reference.
  M1–M4 plan with per-phase arithmetic; gates ≥ 10×/≥ 20× by board size, ~100–400× modelled at
  Virgo scale; honest break list (small boards, endgame tails, master-heavy runs). Est. ~34
  agent-days.
- [[Wave6/GPU-ADVERSARY]] — **adversarial review of GPU-DESIGN: SOUND-WITH-AMENDMENTS.**
  Independently re-proved the fixpoint determinism theorem (field: correct) and the u128 scan
  algebra (correct); found 6 must-fix holes: INF-init unguaranteed on Vulkan default float
  controls, extraction-walk termination false under f64 absorption (TDR vector), scan
  list-equality contradicts collinear merge (and silently divides T8 dual mass 10-30×),
  cleanup accept-scans not belt-pinned, window-miss misreported as static failure (honest-refusal
  violation), per-victim detour overlays broken by shared cost buffers. Amdahl redone from
  BENCH.md: bench-scale honest ≈ 4-6× end-to-end (not 7-10×); Virgo unamended ≈ 10-40× — hidden
  walls are realize_all (24-60 s) + linear-scan simplify (minutes) + verify; with amendments
  40-120×. ≥ 20× gate survives. Amended plan ≈ 43 agent-days (M1 12, M2 14, M3 6, M4 11).
- [[Wave6/CAP-DDR]] — **DDR / memory-bus routing** (marquee): per-layer delay model, matched
  groups + fly-by topology, serpentine tuning pass, independent group-skew verifier
  (DelayMismatch/StubTooLong/OrderViolated), gauntlet boards 6-8. Est. ~18 agent-days.
- [[Wave6/CAP-POWER-FAB]] — **Power + manufacturing closure**: native copper pours/planes
  (deterministic i128 fill + thermal-relief spokes + pour connectivity in completion; IR-drop
  phased), decoupling loop rules, creepage/HV voltage-class clearance MATRIX (wires the
  existing non-transitive chain core) + isolation barriers, fab minutiae (acid trap / mask dam /
  drill aspect / annular ring), test-point access + copper-balance report, thermal vias under
  hot pads. 12 new ViolationKinds, additive model surface, flag-off bit-identity. Est. ~27
  agent-days (P1–P4) + 10 (P5 physics-deep).
- [[Wave6/CAP-TOPO-PLACE]] — **Topology + board-edit closure**: stub/T-junction chain mode
  (shared mechanism with [[Wave6/CAP-DDR]] fly-by — see its §1.0 reconciliation), redundancy
  separation net-pair classes (reuses the non-transitive T2.1′ pairwise-s chain DAG), priced
  placement-nudge repair-menu extension (Tier 1 advisory + Tier 2 bounded auto-apply, no
  placer), pin/gate swap (netlist edit via io-kicad net-token splice + SwapIllegal verify
  diff), guard traces with stitch vias (GuardGap/GuardStitchPitch). New board-edit honesty
  invariant: every non-append file edit licensed by swaps.json/moves.json, checker-diffed.
  Est. ~37 agent-days (30 without Tier-2 nudge).
- [[Wave6/CAP-SI]] — **Signal-integrity closure**: return-path/reference-plane awareness
  (PlaneSplitCross / StitchViaMissing / RefPlaneMissing, honest ReturnUndecided when no pour
  data), crosstalk ENFORCEMENT (verify-gated CrosstalkSpacing + ParallelRunLength via exact
  i128 + proven-lower-bound run length, T7.1 kernel stays rank-only steering), per-net layer
  assignment (rgrid/search gating + LayerNotAllowed), loss-budget enforcement (loss→max-length
  by monotone int selection, LossBudgetExceeded) + reference-plane existence as Z-fit
  precondition. Consumes pour geometry from [[Wave6/CAP-POWER-FAB]]. 9 new ViolationKinds,
  flag-off bit-identity. Est. ~15 agent-days.
- [[Wave6/CAP-UNIVERSAL]] — **W6-INGEST: universal ingestion**, "any board, no manual
  surgery." Parser coverage across KiCad 20171130–20241229+ (old `(angle)` arcs → exact
  mid-conversion, custom pads → convex-hull obstacle not rect, zone/pour extraction, NPTH →
  native keepouts not fake copper, gr_circle/bezier/fp_* outlines, unknown-token SOUNDNESS
  taxonomy); rules synthesis from netclasses/`.kicad_dru`/`.kicad_pro`/via-menu → BoardSpec
  (makes spec.rs:194-196 real), per-net clearance verify, diff-pair detection from _P/_N
  names; three existing-copper modes (strip / respect-as-obstacles / incremental-complete,
  the killer feature); **EMIT FIDELITY root-cause + fix** (pipeline.rs:252 — apples-to-oranges
  CopperSet vs append-mode emit); stackup templates + provenance; 20-row refusal taxonomy;
  interim `tools/ingest.py` contract as a conservative subset. Flag-off bit-identity via one
  `t_baseline_bit_identity` gate. Est. ~30 agent-days native (~33 with the py tool).
## Benchmarks (honest gauntlet baselines)
- [[Wave6/BENCH-sodimm-ddr5]] — **board #7, SO-DIMM DDR5 tester (12L, 762 nets)**: located +
  ingested clean (KiCad-9 down-port; outline lost to bbox — INGEST limit #4, fp-outline hoist).
  Route = **UNDECIDED, 0.0% completion in 3 s** — a *degenerate* zero-iteration UNDECIDED:
  negotiate `iters:0`, `master_planned:[]`, 0 tracks emitted; "iteration budget" reason is
  misleading (0/200 spent). Reveals dave **cannot start** a ~78 M-cell (147×110 mm @ 0.05 mm ×12L)
  board — a W6-GPU/scale regression-gate target. KiCad DRC: 239 "new"-type violations but **all
  ingest artifacts (0 routing defects)** since dave laid no copper; 499 unconnected (board ~fully
  unrouted). Honest failure detail recorded in full.

## Benchmarks (W6-BENCH gauntlet baselines)
- [[Wave6/BENCH-rdimm-ddr4]] — **board #6, DDR4 RDIMM tester (12L, 919 nets)**: obtained +
  ingested clean (no bbox fallback). **Root-caused the zero-iteration UNDECIDED epidemic**
  (virgo/sodimm too): 50 µm spec pitch × big board × 12L blows dave's 8 M-node lattice cap
  (rgrid.rs:290) and the refusal reason is silently dropped by the run crate (honest-refusal
  defect, pipeline.rs:229-243/324-329). General ingest fix landed: `clamp_grid_to_node_cap`
  (50→145 µm here). Route = **INCOMPLETE**: 7.9 M-node run genuinely in flight at forced
  cutoff — not measured, not fabricated. Original DRC baseline 1593/0 recorded; routed
  cross-check owed.
- [[Wave6/BENCH-zynq-dft]] — **board #9, Zynq DFT (8L, 302 nets), KiCad 5.0.1**: located on
  `master` (main 404s); ingest needed a real **general-case tool fix** — custom copper layer
  names (TOP_GND/SIGNAL1/…/BOTTOM, none `.Cu`) → canonical `F.Cu/In{k}.Cu/B.Cu` across table +
  16 360 refs (else every pad refuses / vacuous false-100 %). Parse **verified** (dave now
  ingests 302 nets). **Route = INCOMPLETE**: dave was still actively routing (RSS ~0.9 GB, no
  verdict flushed) at forced agent cutoff — honestly **not** measured, **not** fabricated;
  unlike virgo/sodimm this board did *not* collapse to 0 iterations. Original DRC baseline 847
  errors / 0 unconnected recorded; routed cross-check owed. Follow-up: re-run route to completion.
- [[Wave6/BENCH-virgo]] — **board #5 Virgo (10L, 1517 nets): UNDECIDED, 0.0 % routed.**
  Obtains + ingests clean (one honest fidelity loss: the non-closeable panel Edge.Cuts —
  11 gr_lines with degree-1 stubs — falls back to a bbox rectangle). Current dave produces
  an empty master plan, runs **0** negotiation iterations, and honestly refuses at 0 %
  (727 opens, 0 wire, 0 vias) in 14 s — not a timeout, not a crash. KiCad DRC:
  routed 1175 / orig 2084 violations; routed−orig per-type sum = 317, **all ingest-transform
  artifacts (padstack/mask-bridge/bbox), 0 routing-attributable** since nothing was routed;
  unconnected 499 = original's 499. A clean damning baseline + two native-parser asks for
  [[Wave6/CAP-UNIVERSAL]] (panel-outline hoist; empty-master-plan root cause).
- [[Wave6/BENCH-jetson-orin]] — **board #4, Jetson Orin Baseboard (8L, 799 nets), KiCad 8.0**:
  located (top-level `.kicad_pcb`, 36 MB) + ingested **clean** (7 transforms, 0 warnings; native
  KiCad-8, no dialect fixes). Independent confirmation of the **grid cap** fix: 120×60 mm × 8L at
  62.5 µm = 14.77 M nodes > 8 M → `clamp_grid_to_node_cap` raised pitch **62.5→87.5 µm** (7.53 M
  nodes). Unlike virgo/sodimm this grid *builds* and dave genuinely **routes** — but seed+negotiate
  over 8 M nodes × 799 nets doesn't finish: single-iter smoke > 600 s, full `--max-iters 200` hit
  the **1500 s ceiling → honest TIMEOUT** (exit 124, empty route.log, no stage4/stage5, no verdict
  flushed). The cleanest scale-wall exhibit for [[Wave6/GPU-DESIGN]]. KiCad DRC: original 1717 / 0
  unconnected; **routed cross-check N/A** (no routed board emitted — not fabricated). Also reproduced
  the swallowed grid-refusal defect on a pre-clamp run (mislabeled "negotiation iteration budget").

- [[Wave6/BENCH-cnh]] — **board #10, CNH Functional Tester (4L, 764 nets): ROUTED — first
  full auto-ingest → ROUTED gauntlet board.** 100 % completion, 0 dave-DRC, 0 opens,
  **KiCad-confirmed 0 unconnected** (power routed as tracks, no plane cheat), 5478.7 mm wire /
  5 vias, certified LB → **21.0 % gap, 237 s** (--master 200) — beats the wave-5 manual-surgery
  run (5521 mm / 8 vias). Third independent confirmation of the grid-cap amendment + the
  run-crate swallowed-refusal defect (stale pre-clamp tool reproduced 0-iter UNDECIDED in 5 ms;
  bisection pinned `grid_pitch_nm` exactly). KiCad cross-check: 26 routing-real violations,
  all root-caused — 13 tracks through *footprint-internal* keepout zones io-kicad never
  extracts, 13 board-setup hole-clearance/hole-to-hole (0.25 mm rules with no spec field) —
  the rules-parity gap filed to [[Wave6/CAP-UNIVERSAL]]/[[Wave6/CAP-FABREADY]].
- [[Wave6/BENCH-ecp5-mini]] — **board #2, ecp5-mini r0.2 (4L, 149 nets): UNDECIDED @ 92.6 %,
  5 opens, 7.3 % gap, 948 s** (--master 200; beats wave-5 manual surgery's 91.9 % @ 400).
  Fully auto-ingested by tools/ingest.py, zero tool fixes, board's own 5-mil rules recovered.
  KiCad cross-check: mandate-formula excess 114, item-level attribution → **39 routing-real**
  (4 shorts through the LOGO2 no-net copper polygon dave doesn't model; 21 same-net
  hole-to-hole via pairs; 14 dangling stubs) + 75 ingest artifacts (the `*.Cu` no-copper-pad
  transform on U1's BGA mask features). Unconnected 211 = 189 power (zones stripped, repour
  owed) + 22 signal — vs dave's 5 opens: pad-entry connectivity semantics discrepancy flagged
  for [[Wave6/CAP-FABREADY]].

## Built (working tools, not just designs)
- [[Wave6/INGEST-TOOL]] — **`dave/tools/ingest.py` BUILT + PROVEN** (W6-INGEST mandate):
  universal KiCad sanitizer, Python stdlib, 12 transforms each mapped to an io-kicad
  refusal (version window, pours stripped/keepouts kept, custom→rect, `*.Cu`, exact
  mid-format arc + Edge.Cuts circle conversion, D-049 quantize, stackup inject/regen,
  outline closure gate with bbox fallback), board's-own-rules spec synthesis
  (netclass > .kicad_pro > observed-copper mode > defaults), dave parse smoke gate.
  Both mandate boards PASS: cnh (exit 3 UNDECIDED @1 iter) and ecp5 (11.5% completion
  @1 iter; rounded-corner outline preserved — beats the wave-5 manual surgery).
  Diverges knowingly from [[Wave6/CAP-UNIVERSAL]] §7's two supersessions (hull/keepout)
  because today's parser can't consume them — see the doc's reconciliation section.

- [[Wave6/BENCH-orangecrab]] — **gauntlet board 3 baseline: TIMEOUT (honest).** OrangeCrab r0.2
  (6L, 169 nets, BGA-381 + DDR3, KiCad 5.1.5/20171130): obtained first-try; exposed and fixed
  the ingest.py vacuous-ROUTED trap (legacy `(module)` blocks silently dropped → 0 pads →
  "ROUTED 100% / 0 wire" in 1s; fixed general-case with T0 module-rename + vacuity gate, see
  [[Wave6/INGEST-TOOL]] Gauntlet amendments); re-ingest clean (board's own netclass: 0.0889 mm
  rules); full route (--master, 200 iters) killed at 1500 s mid-negotiation, no stage5 — 1-iter
  smoke honest UNDECIDED at 1.9%. Original-board KiCad DRC noise baseline recorded
  (773 violations / 0 unconnected). Prime GPU-speedup exhibit for [[Wave6/GPU-DESIGN]].
- [[Wave6/CAP-FABREADY]] — **W6-FABREADY: the acceptance bar, measured.** FAB-READY as an
  8-clause conjunction (F1 ingest-clean … F8 honest claim); pipeline **stage 6** = kicad-cli
  DRC + connectivity gate (new `crates/fabgate`, `fab_gate/1` clock-free artifact, verdict
  Pass/Fail/Unavailable, ROUTED+Fail ⇒ UNDECIDED); formal baseline-noise exclusion
  (instance-matched multiset diff, new copper NEVER excludable); honesty contract + explicit
  dependency graph (pours → [[Wave6/CAP-POWER-FAB]], rules parity → [[Wave6/CAP-UNIVERSAL]],
  budgets → [[Wave6/CAP-DDR]]); octilinear **comb** emission post-pass (restricted re-simplify
  + lane bundling, verify-licensed, per-net revert, flag-off bit-identical); `board_scorecard/1`
  schema for the gauntlet + xtask regression gate. **Machine measurements 2026-07-17**:
  kicad-cli 10.0.3 has `--refill-zones --save-board` (headless refill — updates POWER-FAB's
  build-vs-borrow premise; native fill still the end-state, refill becomes the no-op
  cross-check); dave-GREEN `mini.routed` shows 3 real KiCad clearance errors under KiCad's
  default 0.2 mm rules vs sidecar 0.15 mm (the rules-parity exhibit); synthetic fixture boards
  don't load in KiCad (`x_ceiling_unknown` token). Est. ~9.5 agent-days; should land first
  (it is the instrument the other workstreams' exit gates cite).
- [[Wave6/BENCH-lpddr4]] — **W6-BENCH gauntlet #8: lpddr4 (antmicro, 8L, 670 nets) — TIMEOUT.**
  Obtained via GitHub API (46 MB KiCad-9 board, version 20241229); ingest down-ported it with 6
  general transforms + smoke PASS. First route silently collapsed to 0% in 3 s: 50 µm pitch ×
  110×90 mm × 8L = 31.7 M lattice nodes > rgrid MAX_NODES 8 M — grid refusal swallowed
  (stats.notes never reaches the report; router-side gap filed). grid-cap fix (rdimm agent's
  clamp_grid_to_node_cap, corroborated here) → 0.1 mm / 7.94 M nodes; full route then ran the
  entire 1500 s cap and was killed mid-negotiation, no stage5, no routed output → honest
  TIMEOUT, KiCad cross-check on routed copper not possible. Original-board DRC noise baseline
  recorded (1601 violations / 0 unconnected). Second prime GPU-speedup exhibit alongside
  zynq-dft for [[Wave6/GPU-DESIGN]].
