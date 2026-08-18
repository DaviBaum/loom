# 2026-07-11 — Campaign kickoff

#M0

- Spec extracted from `ceiling-router-implementation-prompt.docx` (26 pages) to `ceiling-router-implementation-prompt.txt`
- Dedicated Claude Code terminal session launched on Fable 5 (`launch-ceiling-router.cmd`), prompt includes Dave's four overrides:
  1. **Rust** instead of Python (cargo workspace, proptest, clippy, HiGHS bindings, i128 exact predicates)
  2. **Multi-format PCB I/O**: KiCad primary + Specctra DSN/SES + Gerber X2/Excellon export + Eagle .brd ingest
  3. **Desktop GUI** (egui/eframe): board viewer, λ heat-map, live progress, certificates, repair menu
  4. **GPU acceleration** (RTX 3090, wgpu or cudarc) — float-side only per §7.1; checker and certificates stay CPU-exact
- This vault created and connected via obsidian-mcp so the build session can keep notes here
- Next: M0 gate — repo skeleton, CI, tolerances module, error taxonomy, STATE/DECISIONS/GAPS files
