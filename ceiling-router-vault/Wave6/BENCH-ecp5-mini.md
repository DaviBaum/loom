# BENCH — ecp5-mini r0.2 (gauntlet board #2, 4L, 149 nets)

W6-BENCH baseline, 2026-07-17 late session. Board: joshajohnson/ecp5-mini
`hardware/0.2/ecp5-mini.kicad_pcb` (ECP5 Mini, Josh Johnson, rev 0.2, 2020-12-31).
Work dir: `scratchpad/wave6-bench/ecp5-mini/`. Related: [[Wave6/BRIEF]],
[[Wave6/INGEST-TOOL]], [[Wave6/CAP-UNIVERSAL]], [[Wave6/CAP-FABREADY]].

**Verdict: UNDECIDED (honest refusal) — 92.6 % completion, 5 opens, 31 dave-DRC, 7.3 % gap, 948 s.**

## 1. Obtain

Local copy already downloaded by the orchestrator: `scratchpad/ecp5.orig.kicad_pcb`
(2 230 262 bytes, `(version 20210228)`, generator pcbnew — KiCad 5.99/v6-era format).
Copied into the work dir; no network fetch needed. 4 copper layers
(F.Cu / In1.Cu / In2.Cu / B.Cu), 148 declared nets, ~192 footprints.

## 2. Ingest (`dave/tools/ingest.py` — zero tool fixes needed)

`python tools/ingest.py ecp5.orig.kicad_pcb . --name ecp5-mini` → **PASS**, 8 transform
kinds, 0 warnings, dave parse-smoke PASS (exit 3 = honest UNDECIDED at 1 iter):

| transform | count | detail |
|---|--:|---|
| version | 1 | 20210228 → 20221018 |
| zones-strip | 9 | copper pours removed (**4 keepout zones kept**); repour owed |
| copper-strip | 4093 | pre-existing segments/vias/arcs removed (EMIT FIDELITY) |
| pad-shape | 24 | custom/trapezoid → rect; (options)/(primitives) dropped |
| pad-nocopper | 24 | `*.Cu` prepended to pads with no copper layer (all on U1, the BGA) |
| arc-convert | 12 | old `(angle)` arcs → exact mid-format |
| quantize | 7 | >6 fractional digits → 6 (D-049) |
| spec | 1 | board's-own-rules synthesis (below) |

Spec (`ecp5-mini.spec.json`): width **0.127 mm** and via **0.5/0.25 mm** from
observed-pre-existing-copper mode; clearance 0.127 mm (fallback clamp); grid 63.5 µm;
`expect: routable`, `gate: audit`. This is the board's own 5-mil design, honestly recovered.

## 3. Route

`dave.exe route ecp5-mini.kicad_pcb --out out --master on --max-iters 200`, under
`timeout 1500`. **Wall 948 s** (no timeout), exit 3. Final state line:

```
ecp5-mini: completion 92.6 %, DRC 31, wire 1642.646 mm, vias 182
UNDECIDED
```

stage5 report (`out/39f2a10135992234/stage5/report.md`), seed 42:

| metric | value |
|---|--:|
| completion % | 92.6 |
| DRC violations (dave) | 31 |
| opens | 5 |
| wirelength | 1642.646 mm |
| vias | 182 |
| LB | 1531.21 mm |
| **gap** | **7.3 %** |

Refusal reason: "not green: 31 DRC violation(s), 5 open(s), budget spent: negotiation
iteration budget; to proceed: raise --max-iters, enable --master, or split the board."
Context vs wave-5 manual surgery: 79.1 % @ default iters, 91.9 % @ --master 400. The
auto-ingested board at --master 200 hits **92.6 %** — the ingest tool's spec (real 5-mil
rules + preserved rounded-corner outline) beats the manual recipe. BGA fanout remains
the wall; opens down from 6 to 5.

## 4. KiCad 10.0.3 cross-check (`kicad-cli pcb drc --format json`)

Original: **1424 violations, 0 unconnected** (`orig_drc.json`). Routed
(`out/.../stage4/ecp5-mini.routed.kicad_pcb`): **1336 violations, 211 unconnected**
(`routed_drc.json`). Per BRIEF noise-exclusion, routed − original per violation type,
positive excess only:

| type | routed | orig | excess | attribution (item-level, verified) |
|---|--:|--:|--:|---|
| shorting_items | 4 | 0 | 4 | **ROUTING**: /SD_DAT0, /SD_DAT3 tracks + 1 via cross the **LOGO2 no-net copper polygon** on F.Cu — dave does not model no-net `fp_poly` copper as an obstacle |
| hole_to_hole | 21 | 0 | 21 | **ROUTING**: all 21 are **same-net via pairs** (drill-breakout risk); hole-to-hole is not in dave's rule model |
| track_dangling | 20 | 6 | 14 | **ROUTING**: stubs from the 5 opens + near-pad misses |
| solder_mask_bridge | 51 | 0 | 51 | **INGEST artifact**: every one involves a `<no net>` U1 pad "on all copper layers" — the pad-nocopper `*.Cu` transform materialized copper for what were mask/paste-only BGA features |
| padstack | 24 | 0 | 24 | **INGEST artifact**: the same 24 transformed U1 pads |
| **kicadRealViolations (mandate formula)** | | | **114** | **routing-attributable subset: 39** (4+21+14); ingest artifacts: 75 |

(Other types are baseline noise: clearance 499=499, track_width 199=199, etc.; some
*improved* — hole_clearance 199→20, drill_out_of_range 186→182 — because stripped
copper/zones removed originals' offenders.)

Unconnected, honestly split: **211 items = 189 power + 22 signal.**
- Power (zone-stripped, expected pending repour): GND 123, +3V3 49, +1V8 12, +2V5 5.
- Signal: 22 items across 21 nets (mostly diff-pair-named /Pxnn± plus TCK ×2) —
  tracks that end ~0.7 mm short of PTH pads per KiCad connectivity. **Discrepancy:
  dave reports only 5 opens.** Either dave's pad-entry/connectivity model counts a
  near-pad grid terminal as connected where KiCad requires copper overlap, or
  diff-pair virtual-net accounting hides members. This is a completion-integrity
  question for [[Wave6/CAP-FABREADY]]'s F-clauses — flagged, not resolved here.

## 5. Verdict + owed work

**UNDECIDED** at 92.6 % — dave's own honest refusal stands as the baseline. Not a
timeout, not an ingest failure. Regression gate for wave-6 builds: ≥92.6 % completion,
≤5 opens, ≤7.3 % gap, ≤948 s, and drive the 39 routing-attributable KiCad excess
(logo-copper shorts, same-net hole-to-hole, dangling stubs) to 0.

Native-parser asks fed forward:
1. No-net footprint copper (`fp_poly`/logos) must become obstacles — [[Wave6/CAP-UNIVERSAL]].
2. Hole-to-hole (same-net included) needs a rule + verify gate — [[Wave6/CAP-POWER-FAB]] fab minutiae.
3. `*.Cu` on no-copper pads is too blunt (creates mask-bridge/padstack artifacts on
   BGA mask-only features) — [[Wave6/INGEST-TOOL]] candidate amendment (drop the pad
   from copper model instead of promoting it); no tool fix was *required* to pass, so
   nothing was changed in place.
4. dave-opens vs KiCad-unconnected mismatch (5 vs 21 signal nets) — pad-entry
   connectivity semantics audit.

Files: `wave6-bench/ecp5-mini/{ecp5-mini.kicad_pcb, ecp5-mini.spec.json,
ecp5-mini.ingest-report.json, route.log, orig_drc.json, routed_drc.json,
out/39f2a10135992234/}`.
