# DAVE expansion round 2 — math (adversarial exactness re-audit)

#dave #expansion #law-numerics #law-checker #T2.2-N #T2.1 #T2.2-R #T4.1 #round2

Date: 2026-07-13. Auditor: adversarial math/exactness lens, round 2 (re-ran
EVERYTHING, not just round-1 fixes), repo `C:\Users\Davi\loom\dave` main @
`fa7270e` (fix round 1: 17-board scoreboard, PKG-E landed, `enable_master`
wired). Spec re-read: Part II entire, Part V, Part VI (6.3, 6.8–6.14), Part
VII 7.1–7.6, Part XIV traces; PLAN.md; EXPANSION.md entire (incl. the fix-r1
changelog); vault M2 physics note. All experiments in a throwaway copy under
the session scratchpad (`scratchpad/audit/dave` + sibling `ceiling-router`);
**the real dave tree was never mutated** (`git status` clean at close).
Independent tooling, zero shared code: from-scratch Python KiCad reader +
Fraction-exact line/interval geometry, exhaustive-chain + unordered-fixpoint
oracles, from-scratch quadratic DRC, 10 fresh Rust probes compiled only in the
throwaway copy (`crates/master/tests/audit_r2_math.rs`, kept in the copy).

## Verdict

**Round-1 F1 (cut-licenser severing) is fixed and verified from every angle I
could attack** — full-supporting-line semantics re-derived independently for
choke3/choke5/tightchannel, the islands scene refuses, the planted gate is
genuine (attack + sealed-line positive control), and my fresh adversarial
scenes (donut-hole outline, degenerate outline-vertex-on-line, blocker
degeneracies) all land on the sound side (capacity strictly over-estimated,
demand under-estimated, strict `>`). **One new BLOCKING finding: the priced
repair menu fabricates its dual provenance when no Farkas ray exists —
`choke5.certificate.json` ships prices `1.0` labeled "T4.1 Farkas ray" with an
EMPTY `dual_support`** (the use-form LP under-estimate is feasible at Σuse
1.625 mm ≤ cap 2.1 mm while the exact order-free demand 2.15 mm certifies).
The certificate verdict itself is sound (geometry licenses it); the price and
its provenance are invented. Everything else re-attacked survived: chain DAG
exact against two fresh external oracles, T-BOWTIE verbatim + 500 k
adversarial row-passing pairs, physics pins re-derived to 1e-12 rel with a
consistent smallest-satisfying-int convention, emitted widths measured inside
boxes, Level-2 honest under budget-0/depth-cap/tamper attack, skew
re-integrated to the shipped 3103 nm in two fold orders, float boundary clean
on every legality path, LB ≤ incumbent with reproduced gap on all 14 routed
rows, and the `--master` leg's byte-identical-hash claim re-measured true.

## F1 (BLOCKING) — repair menu invents a "T4.1 Farkas ray" when none exists

`crates/master/src/repair.rs:84-99` (`menu_for_cut`): `ray_cut` is read from
the certificate's `dual_support` with **`.map_or(1.0, …)` — when the finder
produced NO ray, the price silently defaults to 1.0** and every item still
ships `provenance: "T4.1 Farkas ray, cut capacity row"` (and variants), with
`price_lo == price_hi` (i.e. presented as a unique, non-degenerate dual) and
the §6.12.4 local-minimality sentence ("… costs ≥ price_lo **by dual
feasibility**") asserted with no dual in existence.

This is live on the committed board set: `out/choke5.certificate.json` has
`"dual_support": []` — mathematically necessary, not an accident: choke5's
use-form row is `Σ use = 5·(0.25 + min(0.15, 0.075)) = 1.625 mm ≤ 2.1 mm`
(the T2.1′ under-estimate lemma currency), so `lp_ray_for_cut` correctly finds
the LP feasible and returns `None`, while the exact order-free demand
2.150 mm > 2.100 mm licenses the certificate geometrically. Ray-less
certificates are therefore a *designed* outcome of the finder/licenser split —
the pricing layer just pretends otherwise. Contrast choke3 (genuine ray):
`row:cut ≈ 4.34e-6` — the fabricated `1.0` is also five orders of magnitude
off the real rays' normalized scale, so the menu's price column is not even
dimensionally consistent across the two shipped certificates.

Repair MAGNITUDES are fine (measurement-derived: deficit 50 µm; ceil-division
for the rule item; both re-checked). Only prices + provenance are affected.

Fix direction (any of):
1. honest provenance + explicit no-ray marker (e.g. price omitted or labeled
   "advisory default — use-form LP feasible, no ray at this cut"), or
2. price from the exact T2.1′ demand gradient (the chain DAG supplies real
   subgradients: ∂dem/∂cap = 1, ∂dem/∂s = k−1 … — these ARE licensed by the
   theorem the line already cites), or
3. run the LP at the exact demand row (cap vs demand_lb) instead of the
   use-form under-estimate when extracting the certificate's decoration ray.
Then a planted test: a certificate with empty `dual_support` must never render
"Farkas ray" provenance (a gate never seen failing is not a gate).

## F2 (minor, carried from round 1 — unchanged, dormancy re-measured)

`crates/router/src/transport.rs::net_lb` still subtracts `net_width(n)` once
on the `MST/2` leg (sound discount is `k·w_max/2`; docstring still claims
"valid for ANY connected copper"). Re-measured dormancy on the CURRENT
17-board set: every multi-pin net binds on the max-pair leg — mini N1 (k=3)
5.576 mm vs MST/2 2.327; power8 PWR8 (k=8) 12.211 vs 10.400; SENSE4 (k=4)
7.400 vs 4.350. No printed LB is affected; LB ≤ wire holds on all rows. Fix
carried: `− k·w_max/2` on the MST leg or document the k ≤ 2 restriction.

## F3 (minor, carried from round 1 — unchanged, plus one new nuance)

1. `lp.rs::solve` still maps `AlmostSolved → Optimal` / `AlmostPrimalInfeasible
   → PrimalInfeasible`; `BoundStream`'s next_down folding covers summation but
   not solver duality gap. Mitigation since round 1: IPM tolerances tightened
   to 1e-12 — but `AlmostSolved` is precisely the status where those were NOT
   met. Still dormant: `bound_nm` feeds only the root-gate test (channel +
   tightchannel), never a reported number. Guard `Solved`-only (or debit the
   gap) before the master bound ever prints.
2. NEW nuance: `flow.rs::master_root_bound` claims rc_lb = 0 at the
   pricing-clean root; that argument is exact for 2-pin nets (geodesic = true
   min-cost column) but NOT for multi-terminal nets (sequential-attach trees —
   a cheaper column can exist, so rc_lb = 0 can overstate the Lagrangian
   bound). Dormant: the root gate runs on 2-pin boards only. If
   `master_root_bound` is ever invoked on multi-pin boards, the EXPANSION
   ruling-1 language (certified lifted-Steiner LB for HEURISTIC-TOPOLOGY)
   must land first.
3. `verify_refutation` (§6.13.4 re-run) still lives in `dave-master`
   (producer side). Honest today — no board ships a Level-2 verdict; move it
   behind the Law-of-the-Checker line when one does.

## F4 (records, carried from round 1 — unchanged)

`ceiling-router` working tree still holds `crates/fits/src/fits_generated.rs`
as an uncommitted diff (` M` at `6db05b9`). dave's committed copy is fine (my
independent recomputation passes); the provenance source can still vanish on a
`git checkout`. Commit it upstream.

## F5 (minor, new) — the cut licenser trusts claim-supplied widths

`verify_cut` evaluates demand at `claim.members[].w_nm`. The module doc says
"no trusted claim data beyond *which* cut and *which* nets, both of which are
re-checked" — false for widths. Demonstrated in the throwaway copy
(`audit_licenser_inflated_width_certifies_feasible_board`): the squeeze5 scene
(feasible, routed GREEN by the bench) is certified INFEASIBLE by the licenser
when handed w = 0.5 mm instead of the true 0.4 mm (demand 4.0 mm > cap
3.55 mm; all side conditions hold). Unreachable today — the only claim
constructor (`certify::find_and_certify`) passes `space.net_width_min` (box-
MIN, correct direction) and there is no artifact-replay intake
(`run_certify`/`resume_stage5` re-derive from board bytes) — but (a) the doc
line is an overclaim, (b) the widths come from `dave-space` (router-side
data), so the "licenser" is not standalone-sound against ANY claim, which is
the property round-1 F1 established as the bar. Fix: clamp claimed widths to
a verifier-derived floor (`VerifyRules::width_bounds` lo, spec-degenerate) or
drop the field and re-derive inside `verify_cut`.

## What was attacked and how (all independent of the shipped oracles)

1. **Cut certificates / new full-line licenser** (`probes/attack1_cuts.py`,
   `audit_r2_math.rs`): choke3 re-derived from board bytes — full line x = 15:
   F.Cu free 1.300 mm + B.Cu 0, demand 2.200 mm, verdict + every int matches
   the artifact; choke5 — free 2.100, demand 2.150, deficit exactly 50 µm;
   tightchannel — F.Cu 2.850 = demand exactly (feasible, equality doctrine)
   with B.Cu open doubling capacity (two-open-layers refusal doctrine).
   Islands attack refuses (planted gate + sealed-line control verified in
   tree). Fresh scenes: donut-hole outline NOT counted as capacity (true
   choke through the hole still certifies — exact hole/parity handling);
   outline-vertex-on-line degeneracy falls back to whole-EXTENDED-line free
   with blockers still subtracted — measured capacity ≥ true capacity always
   (the invariant is OVER-ESTIMATE, not refusal; the verdict it reached in my
   scene was true infeasibility); vias-only keepouts confirmed never to enter
   `Obstacle::Keepout` (io-kicad pushes track-blockers only — capacity can
   only over-estimate). Demand superadditivity across layers/runs re-derived:
   split into r runs costs ≥ formula + (r−1)(2·wall − min(s,2wall)) ≥ formula.
2. **T-BOWTIE** (`attack2_bowtie.py`): bundle-fit dist(u, seg az) = 1.3741
   admits (falsified Session-B rows), true sampled arc separation 0.6000 <
   0.8, disk row 3.4 > 3.2 refuses; exact ints 46 240 000 000 000 >
   40 960 000 000 000 (= the shipped i128 doubled-unit form, re-implemented
   from the spec formula). Adversarial half: 500 k random pairs, 318 669
   passing the shipped row — minimum true separation margin over s = +17.4 nm
   ≥ 0; no row-passing pair violates true separation.
3. **Chain DAG** (`audit_chain_dump` + `attack3_chain_oracle.py`): 250 fresh
   splitmix64 tables (k ≤ 6, full pair tables, random walls — NOT the
   in-tree LCG): `dave_router::chain::chain_demand` ==
   `dave_verify::chain_demand_x2` (in-process differential) == my exhaustive
   2^k increasing-chain enumeration == my unordered-relaxation fixpoint, AND
   positions pairwise-feasible + componentwise-minimal in every case; dem =
   max exit. §14.1 verbatim numbers re-checked against the directive text
   (incl. the spec's own "3.950 → 4.500" slip, correctly resolved); 5-net
   non-transitive table with TWO simultaneous non-adjacent binds pinned.
4. **Widths in boxes** (`attack4_widths.py`): §6.3 re-implemented from the
   directive alone — A_mil2(2A, 20K, ext) = 27.8356119001 (1.28e-12 rel),
   internal 72.4126697874; floors 590063/513098/436134 all equal the
   smallest-int-satisfying boundary (uniform ceil-of-real convention, no
   float→int cast drift); Z50 window [1 106 269, 1 857 960] by my own
   bisection (Z0(w_min) = 58.99998 ∈ (58.99997, 59)); z90cert two-point
   protocol: emptiness at the OPTIMISTIC edge (top 51 312 vs floor 436 134,
   deficit 384 822) and need_min 666 734 opens the CONSERVATIVE box exactly
   (window top 590 063 = floor at 666 734; 590 062 at 666 733) — the
   refute-optimistic / repair-conservative direction pairing verified.
   Emitted measurement: physwidths rides exactly {1106269, 590063, 150000},
   0 segments outside boxes; padneck has 16 below-floor segments, every one
   with BOTH endpoints within 1.5 mm of a same-net pad (exemption confined).
5. **Level-2 honesty** (5 fresh probes): budget 0 → Unknown even when the
   root box is one evaluation from refutable AND from certifiable; budget 1
   certifies (the wall counts pops, no off-by-one); point-feasible set inside
   a 2^40 box → witness exactly the point or honest Unknown, never
   Infeasible; hairline-empty set on a 2^40 box → honest depth-cap-40
   Unknown (needs 41 splits) — the cap precedes any verdict; on 2^20-around-
   the-boundary → Infeasible whose tree the checker re-run accepts, and the
   SAME tree against the feasible row set / a widened root box is REJECTED.
   (Probe-writing lesson kept in the file: a tamper box that doesn't contain
   the feasible point makes the tamper test vacuous.)
6. **Skew** (`attack6_skew.py`): diffpair emitted bytes re-parsed from
   scratch; DP/DN length difference = 3103.0 nm under BOTH naive and
   sorted-Kahan folds (spread 0.000 nm), ≪ 250 000 nm budget — matches the
   shipped "≈3 µm". The exact-integration identities re-derived: concentric
   arcs dη = φ·pitch; serpentine ΔL(a, ρ) = 2a + 2(π−4)ρ is coherent for
   amplitude measured to the outer centerline (legs 2(a−2ρ) + arcs 2πρ −
   replaced run 4ρ), positive iff a > (4−π)ρ; acceptance is measurement
   (verifier enclosure-lo > budget = proven violations only).
7. **Exact/float boundary** (grep + read): dave-verify's verdict core is
   `closer_than: 4·d2 < req_x2²` in i128 (strict — equality legal), 11
   `dist2_*` call sites; floats only in wirelength/completion metrics,
   PairSkew enclosure-lo, and the sanctioned physics-fit surface
   (`dave-physics::fits`, boundary-witness two-point protocol). Verify deps:
   ceiling-core + ceiling-io-kicad + dave-physics only. `ASSUMES_GAP(`
   absent outside gate code. xtalk: absent from `net_lb`, space transport,
   verify, certify (rank/steer only, re-grepped).
8. **LB ≤ incumbent + gap honesty** (`attack8_lb.py`): all 14 routed rows of
   the regenerated scoreboard have LB ≤ wire and printed gap% equal to my
   recomputation to < 0.05 pp (diffpair 266.63 % and power8 105.95 % are
   honestly weak LBs, not violations); certified rows carry no LB claim.
   `BoundStream` re-read (F3 carry); `master_root_bound` consumed only by the
   root gate.
9. **squeeze5 (the fix-r1 board)** (`attack9_squeeze5_drc.py`): from-scratch
   exact-Fraction quadratic DRC on the emitted bytes — 30 segments, widths
   all 0.400 mm, all foreign-pair capsule clearances ≥ (w_a+w_b)/2 + 0.25 mm,
   no keepout intrusion (wall + w/2), B.Cu empty: 0 violations. The T2.1′
   lane plan (`plan.rs`) is guide-only by construction — acceptance stays the
   exact conflict scan + dave-verify (honesty contract verified in code and
   by the measurement).
10. **`--master` leg re-measured**: full bench, flag ON for all 17 boards —
    exit 0, every routing hash byte-identical to the flag-off run (the
    fix-r1 exit-gate claim, independently reproduced in the copy).

## Gates run (throwaway copy, byte-identical sources; real tree untouched)

- `cargo run -p dave-bench --release -- --seed 42 --determinism`: **exit 0**,
  14 GREEN + 3 CERTIFIED (choke3, z90cert, choke5), det ✓ every row, all 17
  hashes byte-identical to the committed fix-r1 scoreboard; regenerated
  `scoreboard.json` differs from committed ONLY in `wall_ms` (telemetry).
- `cargo test --workspace --release`: **194 passed / 0 failed** across 46
  suites (incl. the 10 planted gate proofs, cut-severing pair, CLI pins).
- `--master` leg (`--seed 42 --determinism --master`): exit 0, hashes
  byte-identical to flag-off on all 17 boards.
- My probes: attack1/2/3/4/6/8/9 PASS; Rust `audit_r2_math` **10/10 PASS**
  (probe file kept in the throwaway copy only). The inflated-width
  demonstration passes AS a demonstration (it certifies — that is finding
  F5); two early probe drafts failed against my own mis-specified
  expectations, and both failures turned out to be the code being RIGHT
  (degenerate-outline = over-estimate not refusal; 2^40 hairline = honest
  depth-cap Unknown) — recorded in the file.

## Capability checklist (13 items, math/exactness lens, round 2)

| # | capability | verdict |
|---|---|---|
| 1 | physics widths | present, working, reused, honest (pins re-derived to 1e-12 rel; uniform smallest-satisfying-int boundary convention; emitted widths measured inside boxes; F4 upstream-records caveat persists) |
| 2 | Level −1 certs | present, working, reused, honest (emptiness@optimistic deficit 384822 + need_min 666734/666733 two-point re-derived independently; verifier PASS; refute-optimistic/repair-conservative pairing verified) |
| 3 | governance/CI + resume | present, working (NEW since round 1 — fix-r1): 10 planted gate proofs + t_resume byte-equality all green in the 194; verify-independence holds by dep inspection; math lens has no counterexample |
| 4 | branch-and-price | present, working-as-scoped, reused; `enable_master` EXISTS and its byte-identical exit-gate leg re-measured true; squeeze5 GREEN with independent DRC 0; F3 carries (Almost-status mapping, rc_lb=0 multi-pin nuance — both dormant) |
| 5 | Farkas/Level-2 certs | present, working, reused; **round-1 F1 FIXED and verified** (full-line semantics independently re-derived; islands + fresh adversarial scenes refuse/over-estimate correctly; planted gate genuine); Level-2 backend honest under fresh attack; minor F5 (claim-width trust, unreachable today) |
| 6 | priced repair menus | present, working for choke3 (real ray, C3 interval degeneracy pinned), **NOT honest for ray-less certificates — F1 (blocking): choke5 ships fabricated "T4.1 Farkas ray" provenance at default price 1.0 with empty dual_support** |
| 7 | corner-arc realization + aprons | present, working, reused, honest (SEC 14.3 + T-BOWTIE both halves pinned; padneck exemption measured load-bearing + geometrically confined; funnel/fiber residue still honestly OPEN — T-T1-FD / SEC 14.2 / DOMINATE-1 remain unbuilt and unclaimed) |
| 8 | diff pairs/skew/serpentines | present, working, reused, honest (3103.0 nm re-integrated two fold orders; ΔL closed form verified coherent; proven-violation direction) |
| 9 | via catalog + charges | present, working, reused, honest (M-VIA-CHARGE PROVISIONAL steer-only — re-grepped absent from LB/verify/certify paths) |
| 10 | Steiner trees | present, working, reused, honest (default OFF with the measured mini regression recorded; DW ≤ 6 exact) |
| 11 | crosstalk kernel | present, working, reused, honest (rank-only re-grepped; T-T7 anchors pinned in suite; isotropic degradation flagged) |
| 12 | independent verifier | present, working, honest (exact i128 strict verdicts; independence by deps; cut arm now severing-sound — the round-1 scope caveat is closed; F5 notes the claim-width API edge) |
| 13 | certified LB/gap | present, working (LB ≤ wire all 14 routed rows, gaps reproduced), honest with F2's carried formula caveat (dormancy re-measured this round) |

## Carries for the next round

- **F1 (new, blocking)**: honest repair provenance for ray-less certificates +
  planted test (empty `dual_support` must never render "Farkas ray").
- F2: `k·w_max/2` on the MST leg (or document k ≤ 2) — unchanged.
- F3: `Solved`-only bound stream before any master bound is reported;
  multi-pin rc_lb language before `master_root_bound` leaves 2-pin boards;
  move `verify_refutation` verifier-side when Level-2 ships a board verdict.
- F4: commit `fits_generated.rs` upstream — unchanged.
- F5: clamp/re-derive claim widths in `verify_cut`; fix the module-doc line.
- Funnel/fiber wave (T-T1-FD, SEC 14.2, DOMINATE-1) still honestly OPEN —
  its pinned numbers remain unauditable because the code does not exist yet.
