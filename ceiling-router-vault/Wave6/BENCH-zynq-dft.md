# BENCH — zynq-dft (gauntlet board #9, 8 layers)

W6-BENCH honest baseline of **current** dave against the juliancoy zynqPCB DFT board.
Ground truth for [[Wave6/BRIEF]]'s gauntlet; ingest via [[Wave6/INGEST-TOOL]] (this bench
added a real general-case tool fix — see §2). **Verdict at forced return: INCOMPLETE —
the route was still executing (not timed out, not crashed) when this agent's turn was cut
off. Located + ingested + parse-verified are solid; the route/DRC verdict is NOT yet
measured and is NOT fabricated here.**

## 1. Obtain — located: true

- Repo `juliancoy/zynqPCB`. `main` branch **404s**; **`master`** serves
  `DFTBoard.kicad_pcb` (6,712,973 bytes). GitHub recursive-tree API confirms exactly one
  `.kicad_pcb`, top-level `DFTBoard.kicad_pcb`. Pulled from `raw.githubusercontent.com/.../master/`.
- Header: `(version 20171130) (host pcbnew "(5.0.1)-rc2")` — **KiCad 5.0.1**, far below the
  io-kicad window [20221018, 20240108] and in the pre-v6 `(module …)` dialect.
- `(general)`: thickness 1.6 mm, tracks 13577, zones 0 (stale — 22 real pours present),
  modules 299, nets 303. 8 copper layers with **custom names**: TOP_GND, GND0, SIGNAL1,
  GND1, SIGNAL2, GND2, SIGNAL4, BOTTOM. No fabrication.

## 2. Ingest — transforms + the tool fix I had to make

`python dave/tools/ingest.py DFTBoard.kicad_pcb . --name zynq-dft`. Initial run produced a
board dave "routed" at a **vacuous 100 % / 0 wire / 0 vias** — a lie. Root cause = two
independent KiCad-5-isms:

1. **`(module …)` dialect** — io-kicad consumes only `(footprint …)` (`extract.rs:262`); the
   299 modules were skipped, so dave saw **0 pads / 0 nets**. (A peer had already added the
   T0 `module→footprint` rename amendment for orangecrab; it fired here — 299 renamed.)
2. **Custom copper layer names** — io-kicad accepts a pad/zone/segment layer only when the
   token ends in `.Cu` (`extract.rs:524,591`) and matches it against the `(layers)` table by
   exact string (`copper_idx`, `extract.rs:557`). The board's `TOP_GND … BOTTOM` names end in
   no `.Cu`, so with only the module rename, **every one of ~2 400 copper pads would refuse**
   ("unknown layer `TOP_GND` in a consumed context") → INGEST-FAIL.

**Fix (general, not board-specific):** new `ingest.py::canonicalize_copper_layers()`, called
eagerly right after the T0 module rename. It reads the `(layers)` copper entries in file
ordinal order, builds KiCad's own canonical names (`F.Cu`, `In{k}.Cu`, `B.Cu`), and rewrites
the custom name **everywhere it is a layer reference** (the `(layers)` table + every
`(layer X)` / `(layers X …)` list, walked structurally so net names/text are never touched).
Applied eagerly (mutate + re-parse) so the pad sanitizer sees canonical names — otherwise a
`TOP_GND`-only pad reads as "no copper" and gets a spurious `*.Cu` that promotes it to a
full-stack obstacle. Fires for **any** board whose `(layers)` copper names don't end in `.Cu`;
no-op otherwise. Documented in [[Wave6/INGEST-TOOL]] under Gauntlet amendments.

Transforms fired (final): module-rename ×299, **layer-canon ×16360** (TOP_GND→F.Cu …
BOTTOM→B.Cu), T1 version 20171130→20221018, T2 zones-strip ×22 (1 keepout kept), T3
copper-strip ×13577, T4 pad-shape ×8 (custom→rect), T5 pad-nocopper ×35, T8 quantize ×4,
T9 stackup-inject ×1, grid-cap 0.051→0.086 mm (8L lattice over 120×60 mm would exceed the
8 M node cap). Spec from the board's **own** in-board `net_class`: width 0.102 mm,
clearance 0.102 mm, via 0.48/0.25 mm, grid 0.086 mm, 302 nets.

- *Honest residual:* the 35 paste-only apertures (`(layers F.Paste)` etc.) still take T5's
  `*.Cu` no-copper fix → full-stack copper obstacles. Conservative (over-blocks), pre-existing
  T5 behavior, flagged not changed.

**Parse verified (parsed: true).** A `--max-iters 1` smoke ran **>120 s** and reached lattice
construction — which only happens *after* successful extraction of pads/nets (a parse refusal
exits immediately, exit 2). Before the fix the same smoke returned in ~1 s with the vacuous
100 %. So dave now genuinely ingests the board's pads and nets.

## 3. Route — INCOMPLETE (not observed to completion)

`timeout 1500 dave.exe route zynq-dft.kicad_pcb --out out --master on --max-iters 200`

- At forced return the dave process was **still alive** (RSS ~0.9 GB), the artifact dir
  `out/b4e0044c95b10b31` had been created, and dave had **not** flushed its buffered stdout
  (`route.log` empty — dave writes the state/report lines only at exit). No `route.meta`
  (the wrapper's exit record) had been written → the process had neither exited nor hit the
  1500 s timeout within this agent's window.
- **Therefore I have no final state line, no stage5 completion/DRC/opens/wire/via metrics, and
  no routed `.kicad_pcb` to cross-check.** I will NOT invent them. This is an honest
  observation-window cutoff, **not** a TIMEOUT (dave never reported one) and **not** an
  UNDECIDED/ROUTED (dave never returned a verdict).
- Encouraging signal only (not a result): unlike the peer boards (virgo, sodimm-ddr5) which
  collapsed to **0 negotiation iterations in 3–14 s**, this 8L/302-net/120×60 mm board kept
  dave busy for many minutes with a live, growing router — consistent with the lattice being
  built and negotiation actually running. Whether it converges to ROUTED or ends UNDECIDED is
  **unmeasured**. A follow-up agent should re-run step 3 and complete steps 4–5.

## 4. Cross-check (KiCad 10.0.3 `pcb drc`) — original baseline only

Only the **original** download could be DRC'd (the routed output does not yet exist).

- Original `DFTBoard.kicad_pcb`, `--severity-error`: **847 violations, 0 unconnected**
  (clearance 435, hole_clearance 201, solder_mask_bridge 195, copper_edge_clearance 9,
  items_not_allowed 4, shorting_items 2, starved_thermal 1). (Default severity incl. warnings:
  1411, adding lib_footprint_mismatch/text/silk noise.) KiCad auto-migrated the legacy KiCad-5
  zones on a best-effort basis.
- This 847 is the **noise-exclusion baseline** to subtract per-type once a routed file exists.
  `kicadRealViolations` and `kicadUnconnected` are **not yet computable** — deferred honestly.
  Expect the routed board to show unconnected on the zone-stripped power nets (TOP_GND/GND0-2/
  BOTTOM families, 22 pours stripped) until repour — to be counted separately when measured.

## 5. Verdict — INCOMPLETE (honest)

**Not a fabricated success.** Achieved and solid: board **located** (master branch), a real
**general-case ingest-tool fix** (custom-copper-name canonicalization) that turned a vacuous
false-100 % into a genuine 302-net routing problem, and **parse verified**. **Not** achieved
within the window: the route did not return, so completion/DRC/opens/wire/vias and the routed
KiCad cross-check are **unmeasured and left blank rather than invented**. Owed follow-up:
re-run steps 3–4 to completion and finalize this doc.

Related: [[Wave6/INGEST-TOOL]] (T0b amendment), [[Wave6/BENCH-virgo]], [[Wave6/BENCH-sodimm-ddr5]],
[[Wave6/CAP-UNIVERSAL]], [[Wave6/BRIEF]].
