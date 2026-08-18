# DAVE expansion round 1 — fidelity (adversarial fidelity audit)

#dave #expansion #law-checker #law-numerics #law-traceability

Date: 2026-07-12. Auditor: adversarial fidelity (directive Part II entire, Part V,
Part VI 6.1–6.14, Part XIV traces, SEC 7.1–7.4 re-read paged; PLAN.md + EXPANSION.md
entire; vault [[Design Notes/M2 physics compiler]] against the landed code).
Audited tree: `C:\Users\Davi\loom\dave` at `a05933f` (INTEGRATE-2), clean work tree.
Doctrine held: the production repo was never mutated — every gate re-ran in a
throwaway `git clone` under the session scratchpad (ceiling-router junctioned in as
the path-dep sibling).

## Verdict

**Eleven of the thirteen ordered capabilities are present, driven end-to-end, and
faithful to the pinned numbers. The bench is honestly green and byte-reproducible.**
Three blocking findings: the two PKG-E capabilities (items 3 and 15) simply do not
exist (honestly declared OPEN — but they are two of the thirteen), and EXPANSION.md
documents a `RouteConfig::enable_master` integration flag that does not exist in the
code — the branch-and-price machinery is real and root-gate-proven but cannot be
switched into the routing loop as the ledger implies. Nothing I found is a silent
fake: every hollow spot is either declared in the ledger or is a documentation claim
ahead of the code, not a weakened test or a stub pretending to work.

## Gates re-run by the auditor (throwaway copy, not taken on faith)

- **Full bench** `cargo run -p dave-bench --release -- --seed 42 --determinism`:
  exit 0; **12 GREEN + 2 CERTIFIED, det ✓ on every row**; all 12 routing hashes
  byte-identical to the committed scoreboard and the EXPANSION.md INTEGRATE-2 table
  (`627693c1…`, `17e6fdbb…`, `6222f91b…`, `060e5937…`, `81dfdd33…`, `3869811b…`,
  `5cdffa4d…`, `812aec4c…`, `4dcd8a7c…`, `a783c7c4…`, `2e0bcf56…`, `6001e259…`).
  Regenerated BENCH.md/scoreboard.json differ from committed **only in wall_ms**.
  choke3 prints the verified cut (deficit 0.900 mm, 3 priced repairs); z90cert
  prints Level −1 `need_min 666734` with **verifier PASS**; busxtalk aggregate
  6.9086e13 vs control 7.5975e13 (−9.1 %).
- **`cargo test --workspace --release`: 164 passed / 0 failed / 0 ignored** (38
  suites) — exactly the INTEGRATE-2 claim.
- **`cargo test -p dave-gpu --features gpu --release`: 7/7** on this box's real
  adapter, including `t_pipeline_gpu_on_off_byte_identical` (full route(), forced
  GPU dispatch, routing bytes + LB bits equal).
- **`cargo clippy --workspace --all-targets -- -D warnings`: exit 0.**
- **gen-boards**: regenerates all 14 committed board files **byte-identically**
  (git status clean), generator invariants printed and asserted.
- **Honesty sweeps**: zero `#[ignore]` attributes, zero `ASSUMES_GAP(` in the
  workspace.

## Independence check (Law of the Checker, sprint edition)

- `crates/verify/Cargo.toml` deps: **ceiling-core, ceiling-io-kicad, dave-physics
  only** (dev-dep ceiling-testkit). No dave-space / dave-router / dave-master /
  dave-realize / dave-gpu anywhere in the verify dependency closure.
- Source grep: verify src imports `dave_physics::fits` **only** (the one sanctioned
  shared surface, M2 §2.6); the sole `dave_router` string is a doc comment; nothing
  from `dave_physics::compile` is imported in src. Dependency arrows elsewhere all
  point the legal way (master → verify as licenser; realize → master/router/verify).
- Caveat (ties to finding B1): the promised **verify-independence CI gate does not
  exist** (PKG-E never landed) — independence holds today by inspection only. Note
  for the gate author: `crates/verify/tests/physics.rs` legitimately uses
  `dave_physics::compile::compile_boxes` to construct its round-trip fixture, so
  the gate must pin the **src-level** fits-only whitelist, not the manifest alone.

## Capability checklist (task numbering; ledger numbering in parentheses)

| # | capability | present | working (driven where) | reuse | honest |
|---|---|---|---|---|---|
| 1 (1) | physics-derived widths | YES | YES — physwidths GREEN at `w_src=physics` in my bench run; boxes → space/router/verify seams read | `fits_generated.rs` **diff-verified verbatim** vs ceiling-router; `PhysicsBox`/`Certificate` from ceiling-core, not forked | YES — M2 note followed exactly: all 20 T-PHYS-WINDOW cases with exact ints (590063, 3070025, [1106269,1857960], need_min 666734/123573/395282, outer-only {0,3}, asym-stripline no-cert), band asymmetry 590063/513098/436134, no float→int cast in the crate (one comment hit only), coupling structurally unreadable by compile_boxes (failure-mode-8 test) |
| 2 (2) | Level −1 certificates | YES | YES — z90cert CERTIFIED in my run, boundary-witness verifier PASS; tamper quartet in verify tests | verifier re-derives via two-point `dave_physics::fits` calls, no inversion code | YES — physics_interval vs model_band downgrade + straddle pinned |
| 3 (3) | governance/CI gates + resume | **NO** | — | — | YES — `dave-run` is an honest 42-line STUB (`t_stub_says_stub`); ledger says OPEN. **Blocking B1** |
| 4 (5) | infeasibility certificates (Farkas/Level-2) | YES (Level 0/−1); Level-2 kernel-only | YES — choke3 CERTIFIED end-to-end (finder → `dave_verify::cut` licenser → T4.1 ray attached); FARKAS-2CH arithmetic pinned (use 450 000, 1.8 M > 1.6 M, demand 2 500 000); LEVEL2-TOY SEC 14.5 pins green incl. checker re-run + tamper + budget-0 Unknown | chain DAG reused (`dave_router::chain`), cut licenser reused (landed twin flow) | MOSTLY — Level-2 `decide_sketch` has **no pipeline caller** and no triangulation-quantifier rendering (minor M1) |
| 5 (6) | priced repair menus | YES | YES — choke3 ships 3 items with T4.1 provenance in my run; C3 degenerate dual pinned as interval [4, 7], never a point; local-minimality line verbatim | prices from the clarabel seam duals | YES |
| 6 (4) | branch-and-price optimality | machinery YES; integration **NO** | partial — RMP/bound-stream/branch partition/pricing pins all green (SEC 14.4: four columns, ε exactly 10 000 000 nm, chords² 16.75e12/36.75e12, 2+2 partition, λ-flip; T-PRICE-BUDGET instrumented probe with live-path self-proof); root gate DRIVEN on channel + tightchannel | chain DAG + geodesic engine reused as column generator; clarabel behind the one `master::lp` seam (TOL_PRICE 1e-7 recorded) | **NO on the ledger wording** — `RouteConfig::enable_master` does not exist (6 EXPANSION.md mentions incl. "stays OFF"); negotiation-by-pricing never wired; PKG-B exit gate unmet. **Blocking B2** |
| 7 (8) | diff pairs + skew + serpentines | YES | YES — diffpair GREEN under armed PairSkew in my run; η ≈ π·pitch analytic + serpentine compensation to |η| ≈ 3 µm re-integrated on discretized currency; verifier re-measures skew independently | coupled (w, gap) window through PKG-A zdiff fit (never re-fit) | YES — pair vias refuse honestly ("v2 scope"); `dη = φ·gap` read as concentric-offset separation, documented |
| 8 (10) | multi-pin Steiner | YES | YES — power8 GREEN (8-pin 2-approx + 4-pin exact DW, verify-gated Y-junctions); spanning-gate regression pinned | DW over the existing lifted window; `y_junction` canonical over all 6 orderings | YES — `enable_steiner` default OFF with the mini regression **measured and recorded** (hash move, +0.29 mm, ×10 wall); sidecar opt-in |
| 9 (9) | blind/buried via catalog + charges | YES | YES — buried4l GREEN, 4 vias all blind and catalog-legal (span-aware verifier `ViaSpanIllegal`, tamper test); through-type illegal everywhere by keepouts as designed | `ViaClass` from `ceiling_core::model::ViaType`, never forked | YES — M-VIA-CHARGE PROVISIONAL steering-only (never LB/certificate; charge 0 for degenerate catalogs keeps baselines bit-identical); buried species exercised at catalog level, disclosed |
| 10 (7) | corner arcs + teardrops + aprons | YES | YES — SEC 14.3 verbatim (x1 0.400, R2 2.800, R̂ 0.550/2.950, disk row 4.000 exactly tight, min dist 0.500; C¹ + exact perpendicularity asserts); **T-BOWTIE both halves permanent** (Session-B rows pass at 1.3741, disk row refuses 3.4 > 3.2, force-realized sampled 0.6000 ± 1e-6); padneck apron exemption load-bearing (disarmed ⇒ WidthOutOfBox) | collision layer REUSES `dave_master::rows::{separate_disks, separate_features}`; positions reuse `dave_router::chain` | YES — no artifact carries `Primitive::Arc` (sagitta-discretized segments only, ArcUnsupported armed); funnel/fiber residue declared open (minor M2) |
| 11 (11) | crosstalk kernel costs | YES | YES — busxtalk aggregate falls −9.1 % vs same-seed control in my run; stencil == direct double sum pinned; T-T7 anchors (1.57079633 / 1.42910420 / 0.63775250 / 0.06350365) pinned producer- and consumer-side with quadrature cross-check | ONE kernel implementation in dave-physics | YES — rank/steer only (grep-verified: the field enters step costs only; never LB/certificate/acceptance); isotropic-only declared, cos² deliberately not implemented |
| 14 (14) | GPU float-side | YES | YES — I re-ran the gpu-feature suite on the real adapter: 7/7, full-pipeline forced-dispatch byte-identity holds | `FloatBatch`/`CpuBackend` ported from ceiling-router gpu crate (core verbatim + documented kernel additions); wgpu enters only behind `--features gpu` | YES — "no kernel earned default-on" is the *measured* outcome, tables committed; FMA-contraction and fold-order facts recorded |
| 15 (15) | pipeline/CLI/resume/reports | **NO** | — | — | YES — honest stub + ledger OPEN; BENCH.md is the only reporting surface. **Blocking B3** |

(Items 12–13 of Dave's fifteen — independent verifier, certified LB/gap — pre-date
this expansion and were re-exercised implicitly by every gate above.)

## Findings

### Blocking

- **B1 — Item 3 absent: no governance/CI gates, no resumable pipeline.** `dave-run`
  is a 42-line stub. The xtask lint port (tolerance-doc/-literal, snap-policy,
  dist2-fence, determinism bans, fn-length, LINT-ALLOW, ASSUMES_GAP) with
  planted-failure proofs, the **verify-independence gate**, staged artifacts and
  `t_resume` all do not exist. Today's real gates (clippy -D warnings, 164-test
  suite, bench determinism byte-compare, gen-boards invariants) are strong but none
  of the promised *named* gates can go red. Honestly declared OPEN in the ledger —
  still one of the thirteen ordered capabilities, so it blocks expansion-complete.
- **B2 — EXPANSION.md documents a nonexistent `RouteConfig::enable_master` flag.**
  Six mentions (§4 PKG-B contract, exit gate, ledger item 4 "flip stays OFF",
  INTEGRATE-1/2 carried notes, PKG-C changelog) — but no such field exists in
  `crates/router/src/lib.rs` (only a doc-comment naming "the enable_master
  pattern"). The negotiation-by-pricing upgrade (PLAN §2.2: swap to cheapest priced
  column under current duals) is not wired even behind a flag; `negotiate.rs`
  consumes no priced columns and no RMP duals; PKG-B's own exit gate ("bench green
  with enable_master ON for all six boards") is unmet. The machinery itself is real
  (RMP, certified bound stream with `next_down` folds, branching partition,
  pricing pins, root gate driven on channel + tightchannel) — the hollow part is
  precisely the documented integration switch. Fix = either land the flag + swap
  loop, or rewrite the ledger/changelog to say "no integration seam exists yet"
  and strike the fictitious flag name.
- **B3 — Item 15 absent: no product CLI, no §7.6 exit codes, no report.md, no
  five-state verbatim report lines** (they exist only as `Verdict::state()`
  strings), no §6.12.5 enclosure-tie sentence anywhere. Honestly OPEN; blocks
  expansion-complete.

### Minor

- **M1 — Level-2 backend is kernel-only.** `decide_sketch` is called from nothing
  but its own tests (pins are genuine: SEC 14.5 trace, checker-accepted refutation
  tree, tamper rejection, budget-0 Unknown). No route/certify path can escalate to
  Level-2 (directive §5.2 "on branch-tree exhaustion escalate"), and the PKG-B
  ruling-5 promise of the honest triangulation-quantifier rendering ("family
  exhausted at radius 2") appears nowhere in the workspace.
- **M2 — PKG-C residue (declared, tracked here for round 2):** funnel/fiber
  (T-T1-FD six numbers incl. eigenvalues 0.2526/0.7540, SEC 14.2 funnel trace,
  DOMINATE-1 both directions with `--freeze-widths`) and true band/arc measurement
  in dave-verify are absent; PKG-C's §4 exit gate ("measured wirelength strictly
  better than v1 on every board; DOMINATE-1 board in the bench set") is unmet —
  baseline hashes are byte-identical instead (which is what the integration
  doctrine demanded of a flag-off landing, but is not the exit gate).
- **M3 — Dangling decision ids D-063..D-067.** Cited by the M2 vault note and by
  dave-physics/dave-verify code comments, but no such entries exist in
  ceiling-router/DECISIONS.md (ends at D-062) or the vault Decisions folder (ends
  at D-059). The decision *content* is fully restated in the M2 note, so nothing
  substantive is lost — but the citations point at ledger entries that were never
  written.
- **M4 — Gap-column honesty is thin on three boards** (mini 35.2 %, power8 106 %,
  diffpair 266.6 %): the LB legs there are honestly weakened (Steiner/pair
  constraints unknown to the transport LB, handled in route()) and the numbers are
  printed raw — fine under the doctrine, but a one-line per-board LB-weakness note
  in BENCH.md would prevent misreading them as optimality regressions.

## EXPANSION.md / DECISIONS.md currency

- EXPANSION.md's **measured** claims are all reproducible on this box (bench table,
  hashes, 164/0, clippy clean, gpu 7/7 + byte-identity, gen-boards identity,
  busxtalk −9.1 %). The capability ledger's LIVE/OPEN statuses are accurate **except**
  the item-4 `enable_master` wording (B2). Dave-side decisions (LP choice §3 with
  spike trail + fallback, TOL_PRICE 1e-7 deviation, charge/kernel PROVISIONALs) are
  recorded in EXPANSION.md itself as designed; upstream DECISIONS.md is untouched by
  the expansion (correct — dave records in EXPANSION.md) but carries the M3 gap
  above (D-063..D-067 never written, an M2-era omission surfaced by this audit).
- BENCH.md carries the PROVISIONAL assumptions block (M-VIA-CHARGE, isotropic T7.1
  scale) and the crosstalk-control section exactly as the ledger claims.

## Concurrency note (recorded for provenance)

During this audit a concurrent session re-ran a bench `--gpu` leg **in the
production dave tree** (23:13 local): the real work tree now carries regenerated
BENCH.md / bench/scoreboard.json (wall_ms churn + per-board `gpu_speedup` fields,
values consistent with a fresh forced-dispatch measurement). No source files
changed. This audit's every gate ran in the scratchpad clone of the **committed**
state `a05933f`, which was clean at audit start; nothing in this audit wrote to
`C:\Users\Davi\loom\dave`.

## What round 2 must gate on

1. PKG-E lands (B1 + B3): named gates each proven RED-able, verify-independence
   gate with the src-level fits whitelist, `dave` binary with §7.6 exit codes,
   resume test, report.md with the five verbatim states.
2. B2 resolved in whichever direction is true when it lands (real flag + measured
   flip, or corrected ledger).
3. M1/M2: Level-2 escalation path + triangulation-quantifier rendering; funnel/
   fiber wave with T-T1-FD/SEC 14.2/DOMINATE-1 pins and verifier band arithmetic.
