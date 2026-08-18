# DECISION: GPU milestone builds FIRST (Dave, 2026-07-17 ~23:40 CT)

Dave's call, overriding the default dependency ordering in the synthesis mandate:
**the GPU search milestone is build priority #1.** Rationale: the gauntlet baseline
just proved current dave hard-refuses at big-board scale (Virgo 10L/1517 nets and
SODIMM-DDR5 12L both 0.0% / zero negotiation iterations — the complexity guard
refuses the grid before search even starts). Nothing else in wave 6 matters on the
boards that matter until the search can take them on.

## Amended build order
1. **GPU-M1** — kernels + standalone bit-compare harness (per [[GPU-DESIGN]] as amended
   by [[GPU-ADVERSARY]]). MUST include the big-grid answer: memory layout/tiling for
   Virgo-scale on 24GB, and replacing/raising the complexity-guard refusal with a
   tiled/windowed search path — GPU speed is useless if the guard refuses first.
2. **GPU-M2** — integration behind a flag, flag-off bit-identical, CPU-reference==GPU gates.
3. **GPU-M3** — gauntlet speed/scale gates: Virgo and both DDR testers must LEAVE 0.0%
   (any real completion% beats a refusal); ecp5-mini must beat 91.9%/18min materially.
4. Then the capability milestones per [[WAVE6]] ordering (ingest/rules, pours, DDR, SI,
   topo/place, fab-ready) — unchanged, just behind GPU.

Synthesis agent / build fleets: treat this note as controlling where it conflicts with
WAVE6.md's milestone sequence. Ingest.py already exists, so the GPU milestones' gauntlet
regression gates are runnable immediately — no dependency blocks this ordering.
