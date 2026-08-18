# BENCH — omega (skiselev Omega MSX mainboard, 2L, 407 nets)

Gauntlet board #1 of [[Wave6/BRIEF]] ("The 10-board gauntlet"). Bench run 2026-07-18
(M0d completion pass, closes honesty-ledger item H-1), dave `target/release`
binary in place at run start 03:01 (post-wave-5-merge W6 tree; exact commit unrecorded by
the runner, but every intervening W6 commit is route-path bit-identical per the measured
G-BIT legs in [[Wave6/BUILD-LOG]], so the baseline is comparable either way). Work dir:
`C:/Users/Davi/AppData/Local/Temp/claude/c--Users-Davi-loom/3f721243-e620-463b-9aea-023c146f8710/scratchpad/wave6-bench/omega/`

**Verdict: TIMEOUT** (route killed at the 1500 s cap; no routed output produced, so the
KiCad cross-check on routed copper could not run). Honest per the never-inflate rule.

## 1. Obtain

- `skiselev/omega`, path `Mainboard/KiCad/Omega-Mainboard.kicad_pcb` (3,233,155 bytes,
  with sibling `.kicad_prl`), already staged in the work dir by the 07-17 ingest agent.
- KiCad 5.1.9 board, **format version 20171130** (pre-v6 legacy dialect — the oldest
  board in the gauntlet). 333.375 × 149.86 mm outline, 2 copper layers, 407 nets,
  2 copper pour zones.

## 2. Ingest (tools/ingest.py)

7 transform kinds, all general (`omega.ingest-report.json`):

| transform | count | detail |
|---|---:|---|
| module-rename (T0) | 248 | legacy `(module …)` → `(footprint …)` (pre-v6 dialect) |
| version | 1 | 20171130 → 20221018 |
| zones-strip | 2 | copper pours removed (0 keepouts); REPOUR after routing |
| copper-strip | 6692 | pre-existing segments/vias/arcs removed (EMIT FIDELITY) |
| arc-convert | 633 | old-style `(angle)` arcs → exact mid-format |
| stackup-inject | 1 | stackup injected for 2 copper layers |
| grid-cap | 1 | pitch 0.1 → **0.115 mm**: 2L lattice over 333.375 × 149.86 mm would exceed `MAX_NODES = 8_000_000` |

Spec: width 355600 nm, clearance 200000 nm, via 600000/400000 nm — all from the board's
own in-board `net_class` block; grid 115000 nm. Smoke: PASS-PROVISIONAL (timed out AFTER
the parse stage — parse itself is proven).

Historically load-bearing board: omega independently reproduced BOTH the orangecrab T0
module-rename trap (vacuous ROUTED-100 %-of-nothing pre-T0) and the rdimm-ddr4 grid-cap
refusal signature (~10 M nodes at 100 µm > 8 M cap, refusal swallowed) — see
[[Wave6/INGEST-TOOL]] "Gauntlet amendments". Both fixes were confirmed here with no new
code; post-fix the router genuinely searches (M0c now also guards the vacuous case in
the product).

## 3. Route

```
timeout 1500 dave.exe route omega.kicad_pcb --out out --master on --max-iters 200
```

- Solo run (no peer dave.exe, quiet machine), started 2026-07-18 03:01.
- **exit 124 at wall_ms = 1 500 103: TIMEOUT** (`route.m0d.meta.json`, full-pipeline
  parse→emit denominator per [[Wave6/GPU-ADVERSARY]] §4.1 — this is M4's speed-gate
  denominator for omega).
- run.log shows stage0 spec at 0 ms, `route start` at 8 ms, then nothing — dave was
  killed mid-negotiation. No stage4 emit, no stage5 report. completion/opens/iterations/
  dave-DRC/gap: **UNMEASURED** (dave buffers all stage metrics to the end; a timeout
  leaves no evidence — same instrumentation gap filed on [[Wave6/BENCH-lpddr4]] §5).
- An earlier identical attempt (2026-07-17 23:28, killed at the M0d agent's forced
  return) also died inside stage 3 — two independent runs, same signature.
- Scale context: ~2900 × 1304 × 2 ≈ 7.6 M nodes at the 115 µm clamp — just under the
  cap, and a 407-net 2-layer board (2L means almost no via escape valve; every conflict
  is planar). Sequential negotiation A* at ~99 % of wall is exactly the class the W6-GPU
  track (M1–M4) must rescue.

## 4. KiCad cross-check (kicad-cli 10.0)

- **Original file** (noise baseline, default severity, JSON): **427 violations,
  0 unconnected.** By type: lib_footprint_issues 199, silk_overlap 176,
  silk_edge_clearance 31, starved_thermal 12, track_dangling 9. Saved `orig-drc.json`;
  noise-exclusion differ `wave6-bench/drcdiff2.py` staged.
- **Routed file: not produced** (timeout) → kicadRealViolations / kicadUnconnected
  **not measurable**. Not fabricated here.

## 5. What the re-run needs (handoff)

1. GPU wave path (M1–M4), or a cap ≥ 3600 s attempt — but with 2L planar congestion,
   more wall alone may not converge; omega is a candidate for the M4 gauntlet gate.
2. Mid-run heartbeat/checkpoint so a timeout leaves iterations-completed evidence
   (shared handoff item with lpddr4/orangecrab/jetson-orin).

## BENCH schema (returned to orchestrator)

board=omega, layers=2, located=true, parsed=true, routed=false, wallSec=1500,
verdict=TIMEOUT, url=https://github.com/skiselev/omega

Related: [[Wave6/INGEST-TOOL]] · [[Wave6/BRIEF]] · [[Wave6/BENCH-lpddr4]] · [[Wave6/BENCH-orangecrab]]
