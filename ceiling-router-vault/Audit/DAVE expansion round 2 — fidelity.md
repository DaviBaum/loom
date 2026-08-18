# DAVE expansion round 2 — fidelity (adversarial fidelity audit)

#dave #expansion #law-checker #law-numerics #law-traceability

Date: 2026-07-13. Auditor: adversarial fidelity (directive Part II entire, Part V,
Part VI 6.1–6.14, Part XIV traces, SEC 7.1–7.4 re-read paged; PLAN.md +
EXPANSION.md entire incl. the fix-r1 changelog; round-1 audit notes re-read).
Audited tree: `C:\Users\Davi\loom\dave` at `fa7270e` (fix round 1 complete),
clean work tree before and after. Doctrine held: the production repo was never
mutated — every gate re-ran in a throwaway `git clone` under the session
scratchpad with ceiling-router copied in as the path-dep sibling. Round-2 rule
applied: EVERYTHING re-ran, not just the five fixed findings.

## Verdict

**All thirteen ordered capabilities are present, driven end-to-end on real
boards, reuse-faithful, and honest. Zero blocking findings.** The five round-1
blockers (fidelity B1/B2/B3, math F1, quality F1) are closed with real code,
planted-failure gates, and measured legs — each re-verified here from the
throwaway copy, none taken from the changelog. The bench is honestly green and
byte-reproducible: 17 boards = 14 GREEN + 3 CERTIFIED, det ✓ on every row,
every hash byte-identical to the committed scoreboard, on the plain leg, the
`--master` leg, AND the forced-GPU leg. What remains open is exactly what the
ledger says is open (Level-2 escalation/rendering, funnel–fiber wave, band/arc
measurement) — declared residue, not hollow claims.

## Gates re-run by the auditor (throwaway clone of `fa7270e`)

- **`cargo test --workspace --release`: 190 passed / 0 failed / 0 ignored**
  (45 suites; up from 164 at INTEGRATE-2 — the 10 planted gate proofs, CLI
  pins, cut-severing pair, root gates, squeeze5/choke5 boards all included).
- **Full bench** `--seed 42 --determinism`: exit 0; **14 GREEN + 3 CERTIFIED
  (choke3, z90cert, choke5), det ✓ every row**; all 17 hashes byte-identical
  to the committed scoreboard (`627693c1…`, `17e6fdbb…`, `6222f91b…`,
  `060e5937…`, `81dfdd33…`, `3869811b…`, `ca007907…`, `5cdffa4d…`,
  `2fb2b1e7…`, `812aec4c…`, `4dcd8a7c…`, `a783c7c4…`, `2e0bcf56…`,
  `6001e259…`, `98e581fd…`, `6ba356f3…`, `3d174561…`). Regenerated
  BENCH.md/scoreboard.json differ from committed **only in wall_ms**.
- **`--master` leg** (`--seed 42 --determinism --master`, flag forced ON for
  every board): exit 0, all 17 verdicts identical, **every hash byte-identical
  to the flag-off run** — the PKG-B exit-gate measurement reproduces exactly.
- **GPU leg** (`--features gpu -- --seed 42 --determinism --gpu`, forced
  dispatch on the real RTX 3090): exit 0; **all 14 routed boards byte-match
  their CPU hashes** (certificates have no GPU leg); speedups < 1 exactly as
  the committed profile records (per-call transfer cost, honest outcome).
  `cargo test -p dave-gpu --features gpu --release`: **7/7** incl.
  `t_pipeline_gpu_on_off_byte_identical`.
- **`cargo run -p dave-xtask -- ci`: all gates green.**
  **`cargo clippy --workspace --all-targets -- -D warnings`: exit 0.**
- **Product CLI driven by hand** (not only through its tests):
  `dave route boards/tightchannel.kicad_pcb` → ROUTED, exit 0, wire 89.800 mm
  (= bench row); `dave route boards/choke3.kicad_pcb` → CERTIFIED-INFEASIBLE,
  exit 1, deficit 0.900 mm + 3 repairs, final line verbatim;
  `dave route boards/z90cert.kicad_pcb` → Level −1 CERTIFIED, exit 1,
  `need_min 666734`, boundary-witness **verifier PASS**. Staged artifact trees
  (`stage0..5`, content-hash run ids, no clocks) written and validated.
- **squeeze5 seed sweep** (quality-F1 fix): seeds 7 / 100 / 1337 through
  `dave route` → ROUTED 100 %, emitted copper byte-identical across seeds
  (provenance line aside) — the recorded seed-independence holds.
- **Honesty sweeps**: zero `#[ignore]` attributes (the two grep hits are the
  gate's own doc comments), zero `ASSUMES_GAP(` outside tests, zero
  `todo!`/`unimplemented!` in src, `ArcUnsupported` still armed and no
  artifact carries `Primitive::Arc`.

## Independence check (Law of the Checker, sprint edition)

- `crates/verify/Cargo.toml` `[dependencies]`: **ceiling-core, ceiling-io-kicad,
  dave-physics only** (dev-dep ceiling-testkit). No dave-space / dave-router /
  dave-master / dave-realize / dave-gpu / dave-run anywhere in the closure.
- Src grep: the only `dave_` import in `verify/src` is `dave_physics::fits`
  (the one sanctioned surface); the sole `dave_router` string is a doc comment.
  Test fixtures use `compile_boxes` (sanctioned test-side).
- **The round-1 caveat is closed:** the verify-independence gate now EXISTS
  (`xtask/src/lints.rs::gate_verify_independence`) and pins BOTH the manifest
  whitelist and the src-level `dave_physics::fits`-only rule, with a planted
  two-violation proof (`t_planted_verify_independence_violation`) — exactly
  the shape the round-1 note prescribed. It runs in `dave-xtask -- ci` and in
  the workspace suite (`t_gates_live_tree_green`).

## Round-1 fix verification (all five re-driven, none taken on faith)

- **math F1 (cut severing)** — `verify_cut` now measures the ENTIRE supporting
  line clipped to the outline on every copper layer; module doc records the
  four soundness directions. The islands attack is a committed planted-failure
  pair (`t_cut_islands_claim_must_not_certify` + sealed-line positive control)
  and passes; choke3/choke5/twin certificates re-derive with the same numbers,
  lines now say "full line (claimed span …)".
- **quality F1 (squeeze5)** — GREEN at hash `6ba356f31b2887c3`, det ✓,
  seed-independent (re-swept above). The fix is real routing machinery:
  `router::plan` T2.1′ lane packing (forced-funnel criterion, earliest-position
  lanes from the ONE §14.1-pinned chain DAG, honest fallback contract).
- **fidelity B2 (`RouteConfig::enable_master`)** — the flag exists
  (router/src/lib.rs:73, default false), gates lane plans + PLAN §2.2
  negotiation-by-pricing (victims reroute through `pricing::grid_column`,
  k ≤ 3 pool swap under CURRENT duals) in negotiate.rs, is wired through
  bench `--master`/sidecar and the `dave` CLI `--master on|off`, and the
  measured flag-ON leg is byte-identical — EXPANSION's corrected wording and
  the two "[Fix round 1 correction: …]" back-annotations are accurate.
- **fidelity B1 (item 3)** — dave-xtask gate set landed: tolerance-doc,
  tolerance-literal, snap-policy, dist2-fence, ASSUMES_GAP, determinism bans,
  fn-length (D-### escapes enforced), ignore-attr, LINT-ALLOW ledger,
  verify-independence; **every gate has a planted RED proof + a passing
  control** (10 planted tests + live-tree pin); staged artifacts with
  validate-on-write canonical JSON and content-hash run ids; `t_resume`
  byte-equality; `ci/check.ps1`/`.sh` is the script of record (constituents
  re-run individually here, all green).
- **fidelity B3 (item 15)** — `dave` binary (route/verify/certify/stage5/
  report/bench) with SEC 7.6 exit codes 0/1/2/3/4, panic→INTERNAL-ERROR
  top-level catch, five verbatim final-line states (`t_report_states`,
  `t_exit_codes` spawn the real binary — and my manual drives above), the
  SEC 7.6 UNDECIDED body form, and the SEC 6.12.5 enclosure-tie sentence
  verbatim-on-trigger (`t_report_tie` both halves).

## Capability checklist (task numbering; ledger numbering in parentheses)

| # | capability | present | working (driven where) | reuse | honest |
|---|---|---|---|---|---|
| 1 (1) | physics-derived widths | YES | YES — physwidths GREEN at `w_src=physics` in my runs; boxes → space/router/verify seams read | `fits_generated.rs` **diff-verified IDENTICAL** to ceiling-router; `PhysicsBox`/`Certificate` from ceiling-core | YES — 20-case window table, band asymmetry 590063/513098/436134, thermal pins, coupling unreadable by `compile_boxes` |
| 2 (2) | Level −1 certificates | YES | YES — z90cert CERTIFIED in bench AND through `dave route` (exit 1, verifier PASS, need_min 666734); tamper quartet in verify tests | verifier re-derives via two-point `dave_physics::fits` calls only | YES — physics_interval vs model_band, straddle pinned |
| 3 (3) | governance/CI gates + resume | **YES (new at fix-r1)** | YES — `dave-xtask -- ci` green here; each gate proven RED-able by planted tests; `t_resume` byte-equality + my manual stage5 resume | lints/planted shape ported from ceiling-router xtask; run::{artifacts,log,seed} adapted per §2.1 | YES — D-100/D-101/D-102 adaptations recorded; escapes cite lints + clauses |
| 4 (5) | infeasibility certificates | YES (Level −1/0; Level-2 kernel) | YES — choke3 + choke5 + squeeze5-twin certified end-to-end (finder → `dave_verify::cut` full-line licenser → T4.1 ray); FARKAS-2CH pinned; LEVEL2-TOY SEC 14.5 pins green (split at 2.6, refuted [1.2,1.9], exact witness re-verification, checker-accepted refutation tree, budget-0 Unknown) | chain DAG + cut licenser reused; ray via the one clarabel seam | YES — severing soundness now documented + gated; Level-2 still kernel-only (M1, declared) |
| 5 (6) | priced repair menus | YES | YES — choke3 ships 3 items with T4.1 provenance through bench AND CLI report.md; C3 degenerate dual pinned as interval [4, 7]; local-minimality line verbatim | prices from the clarabel seam duals; ±1e-7 perturbation re-solves | YES — but the human table renders per-nm duals as "0.000" (M4 below); certificate.json carries full precision |
| 6 (4) | branch-and-price optimality | YES — machinery AND integration | YES — root gate driven on channel+tightchannel (my run, per-net decomposition asserted); SEC 14.4 pins (ε exactly 10 000 000 nm, chords² 16.75e12/36.75e12, 2+2 partition, λ-flip); T-PRICE-BUDGET instrumented with live-path self-proof; **`--master` leg measured here: 17/17 byte-identical** | chain DAG + geodesic engine as column generator; clarabel behind `master::lp` only; TOL_PRICE 1e-7 recorded | YES — B2 resolved in the "real flag + measured flip" direction; squeeze5 is the demonstrable win; degenerate-elsewhere honestly explained in code comments |
| 7 (8) | diff pairs + skew + serpentines | YES | YES — diffpair GREEN under armed PairSkew in all three of my legs; η ≈ π·pitch analytic; serpentine re-integration on discretized currency | coupled (w, gap) window through PKG-A zdiff fit | YES — pair vias refuse honestly ("v2 scope") |
| 8 (10) | multi-pin Steiner | YES | YES — power8 GREEN (8-pin 2-approx + 4-pin exact DW, verify-gated Y-junctions); spanning-gate regression pinned | DW over the existing lifted window; `via_step_class` shared | YES — default OFF with the mini regression measured and recorded; sidecar opt-in |
| 9 (9) | blind/buried via catalog + charges | YES | YES — buried4l GREEN, 4 vias all blind + catalog-legal (span-aware `ViaSpanIllegal`, tamper test); strict-Greater admission pinned at r_τ ± 1 nm | `ViaClass` from `ceiling_core::model::ViaType` | YES — M-VIA-CHARGE PROVISIONAL steering-only, flagged in BENCH.md + report assumptions |
| 10 (7) | corner arcs + teardrops + aprons | YES | YES — SEC 14.3 verbatim (4.000 exactly tight, min dist 0.500); **T-BOWTIE both halves permanent** (1.3741 passes old rows, disk row refuses 3.4 > 3.2, force-realized 0.6000 ± 1e-6); padneck exemption load-bearing (disarmed ⇒ WidthOutOfBox) | collision layer reuses `dave_master::rows`; positions reuse `dave_router::chain`; snap via `dave_space::snap` (D-102) | YES — funnel/fiber + band/arc measurement residue DECLARED in ledger item 7; nothing emits arcs (verified: ArcUnsupported armed) |
| 11 (11) | crosstalk kernel costs | YES | YES — busxtalk aggregate falls 6.9086e13 vs 7.5975e13 (−9.1 %) in my run; stencil == direct sum pinned; T-T7 anchors producer+consumer | ONE kernel in dave-physics | YES — rank/steer only (LB re-checked xtalk-free: `per_net_lb` from space model); isotropic-only declared |
| 14 (14) | GPU float-side | YES | YES — 7/7 on the real adapter; full forced-dispatch bench leg re-run here: 14/14 routed boards byte-match CPU hashes | `FloatBatch`/`CpuBackend` core ported + documented kernel additions; wgpu behind `--features gpu` only | YES — "no kernel earned default-on" is the measured outcome; FMA-contraction + fold-order facts recorded |
| 15 (15) | pipeline/CLI/resume/reports | **YES (new at fix-r1)** | YES — driven by hand on tightchannel/choke3/z90cert/squeeze5 + spawned-binary tests; exit codes 0/1/2/3 observed; report.md carries metrics/certificate/repairs/assumptions/optimality blocks, final line verbatim | pipeline reuses bench runner's spec/rules resolution (no drift), master flow verdicts, verify measurement | YES — UNDECIDED body + tie sentence verbatim; emit-fidelity tripwire (Law 2) in the route path |

(Items 12–13 — independent verifier, certified LB/gap — pre-date the expansion
and were re-exercised by every leg above.)

## Findings

### Blocking

None.

### Minor

- **M1 (carried from round 1) — Level-2 backend remains kernel-only.**
  `decide_sketch` is real (SEC 14.5 pins, checker-accepted refutation tree,
  budget-0 Unknown) but has no pipeline caller, and the PKG-B ruling-5
  triangulation-quantifier rendering ("family exhausted at radius 2") appears
  nowhere in the workspace. The capability-ledger wording does not overclaim
  it; the PKG-B §4 contract text still promises it. Either land the
  escalation/rendering or add the explicit residue note to the ledger row
  (the item-7 pattern).
- **M2 (carried) — PKG-C funnel/fiber residue.** T-T1-FD (six numbers incl.
  eigenvalues 0.2526/0.7540), SEC 14.2 funnel trace, DOMINATE-1 both
  directions, and true band/arc measurement in dave-verify remain open;
  PKG-C's §4 exit gate ("wirelength strictly better than v1 on every board;
  DOMINATE-1 in the bench set") is unmet. Fully declared in ledger item 7 —
  tracked here so it cannot silently rot.
- **M3 (carried) — dangling decision ids D-063/D-064.** Still cited by
  `physics/compile.rs`, `bench/runner.rs`, `bench/spec.rs` and the vault M2
  note; ceiling-router/DECISIONS.md still ends at D-062 and dave's EXPANSION §7
  ledger defines only D-100..D-102. Content is restated where cited, so
  nothing substantive is lost — but the citations still point at entries that
  were never written.
- **M4 (new) — repair-menu human table hides per-nm duals.** choke3's genuine
  T4.1 ray weight is ≈ 4.343e-6 per nm; `human_table()` prints `{:.3}` so
  report.md/bench show "price/unit 0.000" on all three items — a real priced
  menu that reads as unpriced. certificate.json carries full precision
  (verified). Scale to per-mm or print scientific notation.
- **M5 (carried round-1 M4) — gap-column honesty is thin on three boards**
  (mini 35.2 %, power8 106 %, diffpair 266.6 %): honestly weakened LB legs
  printed raw; BENCH.md still lacks the one-line per-board LB-weakness note
  that would prevent misreading them as optimality regressions.

## EXPANSION.md / DECISIONS.md currency

- **Every measured claim in the fix-r1 changelog reproduces on this box**:
  17-board scoreboard + hashes (byte-identical, wall_ms aside), `--master` leg
  byte-identity, squeeze5 GREEN + seed-independence, choke5/choke3 certificate
  lines and artifact hashes (`ca007907…`, `3d174561…`), workspace tests green,
  clippy 0 warnings, xtask ci green, GPU byte-identity table shape.
- The capability ledger's 15 LIVE statuses are accurate as worded, including
  the two fix-r1 additions (items 3, 15) and the corrected item-4 wording; the
  "[Fix round 1 correction: …]" back-annotations in the PKG-C/INTEGRATE-1
  sections keep the history honest. Item-7's residue note matches the code
  exactly (ArcUnsupported armed; no arcs emitted; funnel/fiber absent).
- Dave decisions D-100 (gate adaptations), D-101 (escape ledger), D-102 (snap
  home) are recorded in EXPANSION §7 and cited by the in-tree escapes the
  LINT-ALLOW gate counts. Upstream DECISIONS.md untouched by the expansion
  (correct); the M3 dangling-id gap above is the one currency defect.
- BENCH.md regenerates byte-identically except wall_ms and carries the
  PROVISIONAL assumptions block (M-VIA-CHARGE, isotropic T7.1), the Level −1
  section, and the crosstalk-control section as the ledger claims.

## What round 3 should watch

1. M1: a Level-2 escalation call site (route-or-certify exhaustion path) + the
   quantifier-rendering string, or the explicit ledger residue note.
2. M2: the funnel/fiber wave with its pins (T-T1-FD, SEC 14.2, DOMINATE-1) and
   dave-verify band/arc measurement — the PKG-C exit gate is still the open
   contract.
3. M3–M5 doc/report polish: write or strike D-063/D-064; scale repair prices;
   add the BENCH.md LB-weakness lines.

## Provenance

Audited from a scratchpad `git clone` of committed `fa7270e`; ceiling-router
copied (not junctioned) as the path-dep sibling. The production tree at
`C:\Users\Davi\loom\dave` was verified clean at `fa7270e` before and after this
audit; nothing in this audit wrote to it. All numbers above were produced by
the auditor's own runs in the clone.
