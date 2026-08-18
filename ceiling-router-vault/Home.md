# Ceiling Router — Campaign Vault

Knowledge base for the Ceiling Router build (route-or-certify PCB autorouter, Rust + GPU/RTX 3090 + GUI, per the implementation directive at `C:\Users\Davi\loom\ceiling-router-implementation-prompt.txt`).

## Structure

- [[Sessions/]] — one note per work session/shift: what shipped, what passed, what failed, what is next (mirrors STATE.md per Part XV of the directive)
- [[Design Notes/]] — pre-implementation derivation passes per module (§0.3: restate licensing theorems, failure modes, data structures, test list)
- [[Decisions/]] — one note per DECISIONS.md entry of consequence (D-###), with rationale and alternatives
- [[Gaps/]] — open problems and Unknown paths (mirrors GAPS.md; T2.2-Q, V2 non-generic KKT, etc.)
- [[Reference/]] — theorem summaries, format specs (KiCad, Specctra DSN/SES, Gerber X2), tooling notes (wgpu/cudarc, egui, HiGHS bindings)

## Campaign status (orchestrator-curated, 2026-07-11)

- **Deadline: v1.0 due Wednesday 2026-07-16.** De-scope order if pressed: core M0–M6 > GUI+KiCad > GPU+formats > benchmarks/installer.
- **M0 GATE GREEN (2026-07-12 ~02:20):** 22-crate workspace, 16 commits, D-001..D-059, all gates green, 3 adversarial rounds → 0 blocking. Blueprint: [[Design Notes/M0 skeleton design (SYNTHESIZED)]]; audit notes in Audit/. Real usage-limit pause/resume executed mid-campaign (95% → reset → cache resume, zero loss).
- **M1 implementation in flight (launched ~02:25):** foundation (D-041 amendment + D-041..D-057) → parallel worktree builders (module 1 exact kernel, module 2 kicad io) → integrate → Tier-A 3-lens adversarial verify loop.
- **M1 blueprints DONE** (panel + judge, 2026-07-11 late): [[Design Notes/M1 module 1 exact kernel (SYNTHESIZED)]] + [[Design Notes/M1 module 2 kicad io (SYNTHESIZED)]], D-041..D-057 slated. **Judge caught an M0-design defect:** D-015's 2^40 coordinate guard does NOT give i128 exactness for degree-4 predicates → superseded by D-041 (COORD_ABS_MAX_NM = 2^29 + exact centering; pure-i128 predicates, I256 path deleted). M1 implementation applies the amendment first, launches when the M0 gate is green (2 parallel builders). Dave batch items pending: D-053 provenance, D-056 KiCad-9 stance, §1.3/§4.5 conflict report.
- **Usage watchdog live:** `C:\Users\Davi\loom\usage-watchdog\` (PROTOCOL.md, state.json, watchdog.log) — pauses all workflows before the 5-hour limit, resumes at reset from journal cache. Pause/resume fidelity drilled 2026-07-11 (DRILL-PASSED in watchdog.log).

## Conventions

- Note titles: `Sessions/2026-07-11 M0 skeleton`, `Decisions/D-001 LP solver choice`, `Design Notes/module-10 fiber solver`
- Tag milestones `#M0`…`#M8`; tag laws touched `#law-traceability` `#law-checker` `#law-numerics` `#law-disk-invariant` `#law-stopping`
- Link theorem references like [[Reference/T2.2-R-prime disk invariant]] so the graph shows which decisions lean on which proofs
- The vault is a working memory, not the source of truth: the repo's STATE.md / DECISIONS.md / GAPS.md remain authoritative; vault notes carry the reasoning behind them
