# DAVE expansion round 1 — math (adversarial exactness audit)

#dave #expansion #law-numerics #law-checker #T2.2-N #T2.1 #T2.2-R #T4.1

Date: 2026-07-12. Auditor: adversarial math/exactness lens on the DAVE full-math
expansion, repo `C:\Users\Davi\loom\dave` main @ `a05933f` (INTEGRATE-2, 14-board
scoreboard). Spec read: Part II entire, Part V, Part VI (6.3, 6.8–6.14), Part VII
7.1–7.6, Part XIV traces; PLAN.md; EXPANSION.md entire. All experiments in a
throwaway copy under the session scratchpad (`scratchpad/audit/dave`, sibling
`ceiling-router` copied for the path deps); **the real dave tree was never
mutated**. Independent tooling: from-scratch Python KiCad reader + geometry
(no ceiling/dave code), Bellman-Ford + chain-enumeration oracles, 80-line
adversarial Rust probes compiled only in the throwaway copy.

## Verdict

**One BLOCKING finding: the T2.2-N cut licenser (`dave_verify::cut::verify_cut`)
certifies a trivially routable board when handed a claim whose segment does not
sever the free space — capacity is measured only inside the claimed span while
member separation is tested against the infinite supporting line.** The two
shipped board certificates (choke3, z90cert) are themselves sound — re-derived
independently below — but the licenser, which the doctrine names the *only*
truth about legality, is unsound as a standalone gate. Everything else
attacked survived: chain DAG exact against two independent oracles, T-BOWTIE
verbatim from raw geometry, emitted widths inside physics boxes by measurement
(pinned ints reproduced independently), Level-2 honest-Unknown under
adversarial budgets, skew re-integrated within 0.1 nm of the shipped fold,
float boundary clean on every legality path probed, LB ≤ incumbent on all 12
routed boards with honest gap arithmetic. Bench green and byte-identical to the
committed scoreboard in the copy. Three minor findings follow the blocking one.

## F1 (BLOCKING) — cut licenser certifies without severing: span-scope hole in `verify_cut`

`crates/verify/src/cut.rs`. The verdict requires `axis_aligned ∧
endpoints_blocked ∧ members_separated ∧ layers_complete ∧ demand > capacity`,
where:

- `members_separated` uses exact `orient(a, b, pad_vertex)` — against the
  **infinite supporting line** of the cut segment;
- capacity is the free length **only within the claimed segment span**
  `[u_lo, u_hi]`;
- `endpoints_blocked` checks only that the two endpoint **points** lie in
  blocked space.

Nothing establishes that the supporting line is blocked *outside* the claimed
span. A member net separated by the line may legally cross it beyond the
endpoints, through free space no capacity measurement ever saw.

Demonstration (throwaway-copy test, kept at
`scratchpad/exp/audit_islands.rs.txt`): 30×12 mm outline, one copper layer,
two small keepout islands at x∈[14,16], y∈[4,5] and y∈[7,8]; three nets with
pads at x = 3.5/26.5 mm (w 0.40, s 0.25, wall 0.25). Claim = vertical segment
(15, 4.5)→(15, 7.5), endpoints inside the islands. All four side conditions
pass; measured span capacity 2.000 mm < demand 2.200 mm; the licenser returns
`infeasible_certified = true` with the line
`cut x=15.0000mm span [4.5000, 7.5000]mm: 3 nets demand ≥ 2.2000mm vs free
2.0000mm across 1 layer(s) — INFEASIBLE (T2.2-N re-measured)` —
on a board that routes around the islands through ~4 mm corridors above and
below. T2.2-N's hypothesis ("any rectifiable arc … in any legal routing,
crossed by these nets") is simply not established by the shipped side
conditions.

Reachability: today's only claim constructor, `dave_master::certify`
(`derive_cut_at`), takes wall-keepout midpoints as endpoints, and
`scan_vertical_cuts` does its own full-outline-span accounting, so the two
committed certificates are sound (see F1a). But the finder's full-line
arithmetic is *unlicensed* (finder ≠ licenser, per the twin doctrine), and a
wall keepout that does not reach the outline reproduces the hole end-to-end in
production shape. The licenser must be sound against ANY claim or it is not a
licenser.

Fix direction (either restores T2.2-N's hypothesis):
1. measure the **entire supporting line clipped to the outline** on every
   copper layer (capacity = full-line free length; the claimed segment is then
   only presentation), or
2. keep the span measurement but additionally require + verify that the
   line-minus-span portion inside the outline is fully blocked on every layer.
Then add the islands scene as the planted-failure test (a gate never seen
failing is not a gate — Part 0 discipline).

### F1a — the shipped certificates are sound (independent re-derivation)

`scratchpad/exp/exp1_choke3_independent.py` (from-scratch parser + interval
arithmetic, zero shared code): full supporting line x = 15 mm across the
outline y∈[0,12]: F.Cu free runs = [(4.000, 5.300)] → 1.300 mm; B.Cu
(blanket keepout) free = 0; total 1.300 mm = certificate capacity
(2 600 000 x2-nm). Every free run of the FULL line lies inside the claimed
span [2.0, 8.65] — the severing condition holds for this board. Demand
re-derived: Σw + (k−1)·min(s, 2·wall) + 2·wall = 1.2 + 0.5 + 0.5 = 2.200 mm =
certificate demand (4 400 000 x2-nm) > 1.300. All three members have pads
strictly both sides (exact rect arithmetic). z90cert's Level −1 numbers
(need_min 666 734 at have 100 000) fall out of the independent §6.3
recomputation in F4's script (case-4 pin reproduced).

FARKAS-2CH pins re-checked by hand against `certify.rs`'s test: use2_of(300k,
200k, 300k) = 900 000 (use 450 000), Σuse = 1.8 M > 1.6 M, order-free demand
2·1.2M + 2·3·min(300k,400k) + 4·200k = 5.0 M x2 = the pinned 2 500 000 nm. ✓

## F2 (minor) — `net_lb`'s Steiner-leg width discount is formula-imprecise

`crates/router/src/transport.rs::net_lb` claims "valid for ANY connected
copper containing the net's pads" for `max(max_pair, MST/2) − w`.

- The `max_pair − w` leg is sound (two w/2 fat-touch stubs).
- The `MST/2` leg is not: augmenting the copper centerline tree with one
  ≤ w/2 stub per pad group gives `L + k·w/2 ≥ SMT ≥ MST/2`, i.e. the sound
  discount is **k·w/2**, not `w`. For k ≥ 3 with w comparable to pad spacing
  the shipped formula can exceed the true infimum (degenerate example: 4 cross
  pads at radius r, w = 2r — a single width-2r dot touches all four, L = 0,
  while the formula reports MST/2 − w = 0.12r > 0).
- Additionally the discount uses nominal `net_width(n)`; on physics boards a
  legal routing may be as wide as box-max, whose fat-touch reach is larger —
  the LB-safe subtrahend is `net_width_max(n)` (·k/2).

Dormant on the committed set: measured (`exp` script over power8's pad
geometry) — `max_pair` binds on BOTH multi-pin nets (PWR8 k=8: max_pair
12.211 mm vs MST/2 10.400; SENSE4 k=4: 7.400 vs 4.350), so no printed bench
LB is affected, and LB ≤ wire holds on all 12 routed rows (checked from
scoreboard.json). But the docstring's "ANY connected copper" claim is
overbroad; fix = `− k·w_max/2` on the MST leg (or document the k ≤ 2
restriction the current constant actually licenses).

## F3 (minor) — Level-2 refutation re-run lives master-side; "Almost" LP statuses feed the bound stream

1. `verify_refutation` (the §6.13.4 checker-side interval re-run) is
   implemented in `dave-master::level2` — the crate that PRODUCED the tree.
   Honest today (no board ships a Level-2 certificate; LEVEL2-TOY only), but
   the moment a Level-2 `Infeasible` becomes a board verdict, the re-run must
   move behind the Law-of-the-Checker line (dave-verify), like `cut` did.
2. `lp.rs::solve` maps `AlmostSolved → Optimal` and `AlmostPrimalInfeasible →
   PrimalInfeasible`. For rays this is finder-only (licenser re-derives —
   fine). For the bound stream, `z_RMP` from a reduced-accuracy solve enters
   `BoundStream::push`, whose `next_down` folding covers float summation but
   NOT solver duality gap: an interior-point *primal* objective can sit above
   the true LP optimum, so a "certified" candidate can overstate by the IPM
   gap. Today the stream is only consumed by the root gate (which budgets a
   Σ-enclosure-width slack ≫ 1e-12-tolerance IPM noise) and `bound_nm` is not
   a bench-reported LB — but the word "certified" on the stream deserves
   either a `Solved`-only guard or an explicit gap debit before PKG-B's flip
   turns the master bound into a reported number.

## F4 (minor) — records: the "ported verbatim" fits table is uncommitted upstream

`ceiling-router` working tree is dirty: `crates/fits/src/fits_generated.rs`
(the 83-line REAL coefficient table EXPANSION §2.1 says PKG-A "copies
verbatim") exists only as an uncommitted diff @ `062944b`. dave's copy is
committed and tested (my independent recomputation of its constants passes),
so nothing is wrong in dave — but the port's provenance source can vanish on a
`git checkout`. Commit it upstream (or note the true source in EXPANSION §2.1).

## What was attacked and how (all independent of the shipped oracles)

1. **Farkas/cut certificate** — exp1 (above) + the islands attack (F1).
2. **T-BOWTIE** (`exp4_bowtie.py`, raw floats from the spec's mm numbers):
   Session-B bundle-fit dist(u, seg za) = 1.3741 admits the config (r = 1.3 ≤
   1.3741); dense-sampled true arc separation = **0.6000** < s = 0.8 (the
   falsified rows miss it); disk row 3.4 > 3.2 refuses; exact ints
   46 240 000 000 000 > 40 960 000 000 000 (the shipped i128 form). Adversarial
   half: 200 000 random band pairs that PASS the shipped exact row
   `(R̂2_a+R̂2_b+2s)² ≤ 4·dist2` — minimum true outer-disk separation margin
   over s was **+9.7 nm ≥ 0**; no pair passing the row violates true
   separation (the invariant `|c₁−c₂| − R̂₁ − R̂₂ ≥ s` is what the row IS;
   units doubled-half-nm verified). Same-center pairs are deliberately
   out-of-scope for disk rows (T2.2-R′ assigns them to chain rows; positions
   from the ONE §14.1-pinned DAG were proven all-pairs feasible below).
   The realizer's `collide` reuses `dave_master::rows` verbatim — one
   implementation, checked once.
3. **Chain DAG** (`exp3_chain_bruteforce.py` + throwaway dump example):
   §14.1 re-derived by hand from the spec (D2 = 1.3/1.2/3.1 M, dem2 =
   5 000 000, positions 1.0/2.3/4.1 M ×2, mutation 9 000 000 naming A,C — the
   spec's own inline "3.950 → wait: 4.500" slip is correctly resolved to 4.500
   in code and flagged in a comment). Then 600 random tables (k ≤ 6, random
   widths/full pair tables/walls): `dave_router::chain::chain_demand` ==
   `dave_verify::chain::chain_demand_x2` (cross-asserted in-process) ==
   my Bellman-Ford fixpoint (unordered relaxation — different algorithm shape)
   == my exhaustive increasing-chain enumeration, AND positions verified
   pairwise-feasible + componentwise-minimal in every case. 0 disagreements.
4. **Widths in boxes** (`exp5_widths_in_boxes.py`): pinned ints reproduced
   from the §6.3 formulas alone — A_mil2(2A, 20K, ext) = 27.8356119001,
   thermal floors 590063/513098/436134 (cons/nom/opt), Z50 window
   [1 106 269, 1 857 960] by my own monotone int bisection on the microstrip
   fit (h 0.8 mm, εr 4.5, t 35 µm, wide edges 41.4/59.4 Ω). Then measured the
   EMITTED copper: physwidths' 4 nets ride widths {1106269, 590063, 150000} —
   every segment inside its box; padneck has exactly 16 below-floor segments
   and every one sits within the 1.5 mm apron reach of a same-net pad (the
   exemption is real, geometrically confined, and load-bearing).
5. **Level-2 honesty** (`audit_level2.rs`, 4 probes): budget 0 returns
   Unknown even when the ROOT box is one free evaluation from refutable AND
   from certifiable (the wall precedes any verdict); a 2⁴³-wide box against a
   single-point feasible set either finds the exact witness within
   L2_DEPTH_MAX or surrenders "depth" Unknown — never fabricates; refutation
   trees refuse widened initial boxes and swapped row sets. All pass; shipped
   SEC 14.5 pins re-ran green.
6. **Skew** (`exp6_skew_reintegration.py`): diffpair emitted bytes re-parsed
   from scratch; member lengths summed two ways (naive order and sorted-Kahan
   — genuinely different fold orders): skew = 3103.0 nm both ways (≤ 0.1 nm
   apart), far under the 250 000 nm budget, matching the shipped "≈3 µm"
   claim. The verifier's own check is an enclosure-lo > budget test
   (directed-rounded `sqrt_enclosure` folds — only proven violations flag).
7. **Exact/float boundary** (grep + read of every hit): dave-verify's only
   float comparisons are (a) PairSkew's enclosure lower bound vs budget
   (sanctioned float side, documented safe direction), (b) physics-fit
   evaluators (the ONE sanctioned shared surface; boundary-witness re-derives
   claimed ints via two-point monotone f64 predicates over exact products
   w·t < 2⁵³), (c) display/percentage formatting. Clearance, containment,
   connectivity, via legality, apron exemption, disk/feature/chain rows,
   Level-2 rows: all exact i128/int (11 dist2_* call sites in verify alone);
   `ASSUMES_GAP(` absent outside docs. The xtalk field is priced rank-only
   (grep: never enters `net_lb`, space transport, verify, or any certificate).
8. **LB ≤ incumbent + gap honesty**: scoreboard.json — all 12 routed rows
   LB ≤ wirelength, gap% = (wire−LB)/LB reproduced; certified rows carry no
   LB claim; K̂ anchors (1.57079633/1.42910420/0.63775250/0.06350365)
   hand-verified against the closed form and the standard FT identity
   ∫(1+x²)⁻²e^(−iωx)dx = (π/2)(1+|ω|)e^(−|ω|) ≥ 0 (Bochner PSD holds);
   `BoundStream` running-max + next_down folding read line-by-line (F3.2
   caveat). The fat-touch LB conversion (centroid-LB − circumradius − w/2 − 1)
   errs low as documented.

## Gates run (throwaway copy, byte-identical sources)

- `cargo run -p dave-bench --release -- --seed 42 --determinism`: **exit 0**,
  12 GREEN + choke3/z90cert CERTIFIED, det ✓ every row, all 12 routing hashes
  byte-identical to the committed INTEGRATE-2 scoreboard (627693c1…,
  17e6fdbb…, 6222f91b…, 060e5937…, 81dfdd33…, 3869811b…, 5cdffa4d…,
  812aec4c…, 4dcd8a7c…, a783c7c4…, 2e0bcf56…, 6001e259…).
- `cargo test --workspace --release`: **168 passed / 0 failed** (the
  committed 164 + my 4 Level-2 probes left in the copy); the ONLY red ever
  observed was my adversarial islands probe — which is the F1 exhibit,
  removed after recording.
- My probes: exp1/exp3/exp4/exp5/exp6 PASS; audit_level2 4/4 PASS;
  audit_islands FAILS-as-designed (the finding).

## Capability checklist (13 items, math/exactness lens)

Verdict key: present (code exists where EXPANSION says), working (its pinned
gates pass here), reused (ports/reuses per the reuse-first inventory), honest
(claims match what is measured; caveats named).

| # | capability | verdict |
|---|---|---|
| 1 | physics widths | present, working, reused (fits table verbatim — F4 upstream-records caveat), honest (boxes measured on emitted bytes; pinned ints independently reproduced) |
| 2 | Level −1 certs | present, working, reused (M2 note protocol), honest (boundary-witness re-derivation; band asymmetry respected; z90cert verifier PASS) |
| 3 | governance/CI + resume | **absent (PKG-E open)** — EXPANSION says so honestly; no gate machinery to audit |
| 4 | branch-and-price | present, working-as-scoped (root bound + rulings; `enable_master` OFF per attack order), reused (chain DAG, geodesic pricing), honest EXCEPT F3.2 wording on the bound stream |
| 5 | Farkas/Level-2 certs | present, working on committed boards, reused (twin flow), **NOT honest as a standalone licenser — F1 (blocking)**; Level-2 backend itself honest (budget-0/depth probes pass) |
| 6 | priced repair menus | present, working (choke3: 3 items, T4.1 provenance, local-minimality line verbatim), honest (degeneracy → interval prices pinned by C3 test) |
| 7 | corner-arc realization + aprons | present, working, reused (rows/chain reuse; SEC 14.3 + T-BOWTIE both halves pinned), honest (funnel/fiber residue declared OPEN; nothing emits arcs — sagitta segments only) |
| 8 | diff pairs/skew/serpentines | present, working, reused, honest (skew re-integrated independently to 0.1 nm; verifier enclosure-lo direction correct) |
| 9 | via catalog + charges | present, working (buried4l span-checked), reused (ceiling ViaType), honest (M-VIA-CHARGE PROVISIONAL, steer-only; never in LB/certificates — grep-verified) |
| 10 | Steiner trees | present, working (power8; DW ≤ 6 exact), reused, honest (default OFF with the measured mini regression recorded) |
| 11 | crosstalk kernel | present, working (T7.1 anchors verified by hand; busxtalk −9.1% vs control), reused (ONE kernel impl), honest (rank-only enforced; isotropic-only degradation flagged) |
| 12 | independent verifier | present, working, honest for routing legality (exact predicates; independence holds by inspection) — F1 scopes its CUT-certificate arm |
| 13 | certified LB/gap | present, working (LB ≤ wire all rows), honest with F2's formula caveat (dormant on committed boards: max_pair binds) |

(Items 12–13 pre-existed the expansion; Dave's ledger items 14 GPU / 15 CLI:
GPU bit-identity was re-proven here via the bench hash gate; 15 is open PKG-E.)

## Carries for the next round

- F1 fix + planted islands test; then re-audit `find_and_certify` end-to-end.
- F2: `k·w_max/2` on the MST leg (one-line change + property test vs a
  disk-packing oracle).
- F3: `Solved`-only (or gap-debited) bound stream before `enable_master`
  flips; move `verify_refutation` into dave-verify when Level-2 ships a board.
- F4: commit `fits_generated.rs` upstream.
- Funnel/fiber wave (T-T1-FD, SEC 14.2, DOMINATE-1) remains open PKG-C scope —
  its pinned numbers were NOT auditable here because the code honestly does
  not exist yet.
