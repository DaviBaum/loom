# BENCH — board #4, Jetson Orin Baseboard (8L, 799 nets)

W6-BENCH gauntlet baseline, 2026-07-17. Honest baseline of **current** dave on the
Jetson Orin Baseboard. See [[Wave6/BRIEF]] (gauntlet), [[Wave6/INGEST-TOOL]] (the
sanitizer + its gauntlet amendments), and sibling baselines
[[Wave6/BENCH-rdimm-ddr4]] / [[Wave6/BENCH-virgo]] / [[Wave6/BENCH-sodimm-ddr5]] /
[[Wave6/BENCH-zynq-dft]].

## Verdict: **TIMEOUT** (killed at the 1500 s ceiling, no verdict flushed)

Obtain → ingest were clean; the **route did not finish**. With the grid-cap ingest fix
applied the lattice *builds* and dave genuinely enters routing (unlike the smaller
boards that collapsed to a 0-iteration refusal), but the 8-layer / ~7.5 M-node /
799-net seed+negotiate does not complete inside 1500 s. No `stage5` report, no
routed `.kicad_pcb`, no completion/DRC/opens/wire/via numbers were produced. Not
fabricated, not estimated — **unmeasured because the run was cut off mid-route.**

## 1. Obtain — clean

- GitHub API tree (`https://api.github.com/repos/antmicro/jetson-orin-baseboard/git/trees/main?recursive=1`)
  lists exactly one `.kicad_pcb`, top-level: **`jetson-orin-baseboard.kicad_pcb`**.
- Downloaded via `raw.githubusercontent.com/antmicro/jetson-orin-baseboard/main/…`:
  **36,103,434 bytes**, `(version 20240108)`, `(generator "pcbnew")` generator_version 8.0.
- Board stats (raw): 681 footprints, 2827 pads, KiCad-8 native (`footprint`/`.Cu` — no
  legacy dialect). Outline: 8 top-level Edge.Cuts prims chaining a closed
  **120.0 × 60.0 mm** rectangle-with-fillets (X 29.75–149.75, Y 68.75–128.75 mm); all
  681 footprints lie inside it (X 30.77–148.60, Y 69.50–127.57) — envelope is sound,
  no bbox fallback.

## 2. Ingest — clean (7 transform kinds, 0 warnings)

`python dave/tools/ingest.py jetson-orin-baseboard.kicad_pcb . --name jetson-orin`

| transform | count | note |
|---|--:|---|
| zones-strip | 117 | copper pours removed (122 keepout zones **kept**); repour owed post-route |
| copper-strip | 15526 | pre-existing segments/vias/arcs removed (EMIT FIDELITY) |
| pad-shape | 44 | custom/trapezoid → rect, (options)/(primitives)/(rect_delta) dropped |
| pad-nocopper | 76 | `*.Cu` added to pads naming no copper layer |
| quantize-decimals | 37 | >6 fractional digits → 6 (D-049) |
| **grid-cap** | **1** | **pitch 62.5 µm → 87.5 µm**: 8-layer lattice over the 120×60 mm outline (14.77 M nodes) would exceed the router node cap (8 M) |
| spec | 1 | width 0.125 [observed copper mode], clearance 0.125 [fallback clamp(width,0.1,0.2)], via 0.45/0.1 [observed copper mode], grid 0.0875 |

- Version already in-window (20240108) → no T1 bump. T0 module-rename / T0b copper-name
  canonicalization did not fire (native KiCad-8). No outline warning.
- **Synthesized spec** (`jetson-orin.spec.json`): width_nm 125000, clearance_nm 125000,
  wall_clearance_nm 125000, via_size_nm 450000, via_drill_nm 100000,
  **grid_pitch_nm 87500**, steiner true.
- **grid-cap detail (the load-bearing transform here):** at the base pitch
  `min(clearance,width)/2 = 62.5 µm`, the lattice is 1921 × 961 × 8 = **14,768,648 nodes**,
  over dave's hard `MAX_NODES = 8_000_000` (`dave/crates/space/src/rgrid.rs:290,331`).
  `clamp_grid_to_node_cap()` raised the pitch in 5 µm steps to **87.5 µm**
  (1372 × 686 × 8 = **7,529,536 nodes**, fits). This is the **same** general fix landed
  during [[Wave6/BENCH-rdimm-ddr4]] (50→200 µm there); jetson-orin is independent
  confirmation, no new code. Full detail in [[Wave6/INGEST-TOOL]] Gauntlet amendments.
- **Transient tooling race (recorded honestly):** the *first* ingest run this session hit
  the tool **before** a peer wired `clamp_grid_to_node_cap` into `synthesize_spec`
  (line 929) and emitted the un-clamped 62.5 µm spec. Re-running against the current
  tool clamps correctly. Both facts kept below because the un-clamped run is a clean
  reproduction of the swallowed-refusal defect.

## 3. Route — TIMEOUT

`timeout 1500 dave.exe route jetson-orin.kicad_pcb --out out --master on --max-iters 200`

- **Exit 124, wall 1500 s** (killed by the `timeout` wrapper). `route.log` is **empty**
  (0 bytes — no final state line flushed); artifacts show only `stage0` (physics,
  `w_source: spec`) and `stage3` (`certify: no certificate — routing`), then the
  `route/start` event at ms 449 with **no `route/done`**. dave was inside
  `route_realized` (transport seed / T4.1-T8 negotiation over the ~7.5 M-node grid)
  when the wall hit. **No stage4 routed board, no stage5 report.**
- Corroboration: the ingest smoke test (`dave route --max-iters 1`) itself already
  **exceeded 600 s** for a *single* iteration (reported `PASS-PROVISIONAL (smoke timed
  out AFTER parse stage)`). One negotiation iteration = geodesic-seed all 799 nets over
  an 8 M-node lattice; 200 of them within 1500 s was never plausible. This is a genuine
  **scale wall**, the same class of finding as [[Wave6/BENCH-rdimm-ddr4]] (INCOMPLETE)
  and the degenerate [[Wave6/BENCH-virgo]] / [[Wave6/BENCH-sodimm-ddr5]] baselines — but
  jetson-orin is the cleaner exhibit because here the grid **builds** (post-clamp) and
  dave is genuinely *routing* when cut off, not refusing to start.

### Distinction from the "0-iteration" epidemic

Pre-fix (un-clamped 62.5 µm run) reproduced the swallowed-refusal signature exactly:
`build_grid` refused (14.77 M > 8 M), the run collapsed to `iters:0` / `conflicts_final:0`
/ 644 opens / 0 wire / 0 vias / **0.0 % UNDECIDED in 2 s**, and the report mis-attributed
it to "budget spent: negotiation iteration budget" — the router `stats.notes`
`"grid refused: …"` never surfaced (`dave/crates/router/src/lib.rs:267` →
`dave/crates/run/src/pipeline.rs` records only iters/ripups/conflicts). That run-crate
honest-refusal defect is already filed in [[Wave6/INGEST-TOOL]] (rdimm entry) — jetson-orin
independently reproduces it. **Post-fix the failure mode is different and honest: a real
TIMEOUT, not a mislabeled instant refusal.**

## 4. Cross-check (KiCad DRC)

- **Original** `jetson-orin-baseboard.kicad_pcb` (KiCad 10.0.3, board's-own state,
  fully routed): **1717 violations, 0 unconnected.** Top types: 502 clearance,
  199 each drill_out_of_range / track_width / via_diameter / lib_footprint_issues /
  text_height, 64 copper_edge_clearance, 51 silk_over_copper, 27 courtyards_overlap,
  19 hole_clearance, … (KiCad-default-rules noise + antmicro's own rules; the board
  ships DRC-clean under *its* rules, so these are the baseline-exclusion set per BRIEF).
- **Routed output: N/A** — no routed `.kicad_pcb` was emitted (TIMEOUT). Therefore
  `kicadRealViolations` (routed − original, matched types) and `kicadUnconnected` are
  **not computable** for this run. Reporting them as any number would be fabrication.
  Owed on a future re-run that actually completes routing.

## 5. What this baseline says

- **located ✓, parsed ✓, routed ✗ (TIMEOUT).** Current dave cannot route an 8-layer
  ~120×60 mm 799-net real board within 1500 s at the board's own ~0.125 mm rules,
  because the node cap forces a coarse-but-still-8 M-node grid on which even one
  negotiation iteration over 799 nets is minutes-scale.
- Two levers for the build fleets: (1) **W6-GPU** ([[Wave6/GPU-DESIGN]] /
  [[Wave6/GPU-ADVERSARY]]) is exactly the seed+negotiate throughput this board needs —
  it is a marquee scale target; (2) the **run-crate honest-refusal fix** (plumb
  `stats.notes` into report.md / stage_result and derive the UNDECIDED budget line from
  the real reason) so grid-refusal never masquerades as "negotiation iteration budget".
- **No inflation:** verdict TIMEOUT, metrics unmeasured where unmeasured, the routed
  DRC cross-check honestly marked N/A.

## Repro

```
# work dir
scratchpad/wave6-bench/jetson-orin/
curl -sL https://raw.githubusercontent.com/antmicro/jetson-orin-baseboard/main/jetson-orin-baseboard.kicad_pcb -o jetson-orin-baseboard.kicad_pcb
python dave/tools/ingest.py jetson-orin-baseboard.kicad_pcb . --name jetson-orin   # grid-cap 62.5->87.5um
timeout 1500 dave.exe route jetson-orin.kicad_pcb --out out --master on --max-iters 200   # exit 124 TIMEOUT
"C:/Program Files/KiCad/10.0/bin/kicad-cli.exe" pcb drc --format json --output orig.drc.json jetson-orin-baseboard.kicad_pcb   # 1717 / 0
```
