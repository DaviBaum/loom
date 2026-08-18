# DAVE expansion round 2 — quality (adversarial quality/bench audit)

#dave #expansion #audit #bench #determinism #round2

Date: 2026-07-13. Auditor: adversarial quality/bench lens, round 2 (post fix-round-1), repo
`C:\Users\Davi\loom\dave` main @ `fa7270e` (fix-r1 complete: PKG-E gates + CLI, enable_master
wired, cut severing fix; 17-board scoreboard). Read in full before touching anything:
implementation prompt Part II (2.1–2.14, every theorem), Part V, Part VI §6.12–6.14, Part VII
SEC 7.1–7.6, Part XIV traces 14.1–14.5, Part IX; dave PLAN.md + EXPANSION.md (end to end,
incl. the fix-r1 changelog and D-100/101/102); round-1 quality audit note; M3/M4 vault notes
as cross-reference. All destructive experiments in a throwaway copy under the session
scratchpad (`lab/dave` + `lab/ceiling-router`); the real repo received ONLY the sanctioned
additive board contribution (three round-2 audit boards + pinned tests + regenerated
scoreboard, commit trail below). Re-audit discipline: EVERYTHING re-run, not just fixed items.

## Verdict

**One blocking finding (F1): escape25 — a feasible dense-escape board the router must route
and does not (56 % completion, 160 sub-pitch TraceTrace, seed-independent).** The round-1
fixes themselves all held under re-attack: squeeze5 stays GREEN and seed-independent, the
T2.1′ lane-plan fix GENERALIZES to serial funnels (new board gauntlet5 GREEN on first
contact), the cut licenser's multi-layer capacity sum is real and load-bearing (new board
choke2l CERTIFIED with vias legal — the first committed board a per-layer-only certificate
cannot touch), all 13 xtask gates went red under live-tree plants, the verifier caught all
six emitted-geometry mutations with the correct violation kinds, the emit-fidelity and
nondeterminism tripwires both stopped the line, and determinism held byte-for-byte across
every leg (CPU ×3, GPU forced-dispatch ×3, plus the `--master` leg — pre- and
post-addition; every board ONE hash and ONE verdict across all its legs). Three minor
findings (F2 manifest-gate scope, F3 counts-only verify reports + misleading retry hint,
F4 master-leg hash caveat on red boards), plus a cross-reference corroborating the
math-r2 blocking repair-provenance finding with a second committed witness (choke2l).

## Gates run (all by me, this session)

| gate | result |
|---|---|
| full bench CPU `--seed 42 --determinism`, leg 1 (17 boards, pre-addition) | exit 0; 14 GREEN + 3 CERTIFIED; all 17 hashes byte-identical to committed scoreboard; det ✓ every row |
| full bench CPU, leg 2 | exit 0; verdicts AND all 17 hashes identical to leg 1 (byte-stable across runs) |
| full bench GPU `--features gpu -- --gpu --seed 42 --determinism`, legs 1+2 | exit 0 both; RTX 3090 forced dispatch; 14/14 routed boards' GPU hash byte-matches CPU on BOTH legs; det ✓ (T-DETERMINISM holds gpu ON, twice) |
| final in-repo 20-board bench (post-addition) | exit 0; the 17 prior hashes unchanged; gauntlet5 GREEN `54a051c0c4c4b075`, choke2l CERTIFIED `a4ad0f99b044d64e`, escape25 honest red `5a2009116e85f8fc` — all three byte-identical to their lab-tree runs |
| post-commit CPU re-leg (20 boards, `--seed 42 --determinism`) | exit 0; all 20 hashes byte-identical to the committed scoreboard; det ✓ every row |
| post-commit GPU re-leg (20 boards, forced dispatch, `--determinism`) | exit 0; 16/16 routed boards' GPU hash byte-matches CPU — INCLUDING the red escape25 (`5a2009116e85f8fc` byte-matched under forced GPU: T-DETERMINISM holds on the honest-red artifact too); det ✓ every row; worst GPU wall fanout2l 31.1 s |
| `--master` exit-gate leg (20 boards, `--determinism`) | exit 0; 19/20 hashes byte-identical to the flag-off committed scoreboard (all 15 GREEN + all 4 CERTIFIED); the ONLY mover is red escape25 (`5a2009…` → `72f23bba…`, red and det ✓ in both) — see F4 |
| cross-leg consistency (7 legs × 17 boards + 3 legs × 3 new) | every board exactly ONE hash and ONE verdict across every non-master leg it appeared in (`compare_legs.py`) |
| `cargo test --workspace --release` (final tree) | 45 suites, 191 passed / 0 failed / 0 ignored, exit 0 (incl. the 10 planted gate proofs, t_resume, the 3 CLI pins, the cut-severing pair, and the new choke2l pin) |
| `cargo clippy --workspace --all-targets -- -D warnings` | clean — after it first caught doc_lazy_continuation ×5 + assertions_on_constants + identity_op in MY OWN new board code (fixed; the clippy gate bites, same incidental proof as round 1) |
| `cargo run -p dave-xtask -- ci` | all gates green on the live tree (pre- and post-addition) |
| gen-boards invariants | 20 boards, every arithmetic invariant printed+asserted (incl. the three new blocks), zero parse degradations, the 17 committed boards reproduced byte-identically |
| xtask gate plants (13, live lab tree) | 13/13 CAUGHT: tolerance-doc, tolerance-literal, snap-policy, dist2-fence, assumes-gap, determinism-clock, determinism-entropy, determinism-rngctor, fn-length, ignore-attr, lint-allow, verify-independence-manifest, verify-independence-src |
| emitted-geometry mutation battery (6, black-box via `dave verify`) | 6/6 CAUGHT with correct kinds: 0.2 mm seg shift ⇒ TraceWall + completion 80 %; 10 µm hairline shift ⇒ TraceTrace ×3 (sub-pitch discrimination on live copper); width 0.4→0.6 ⇒ WidthOutOfBox; blind-via span lie (F↔In1 → F↔B) ⇒ ViaKeepout + TraceWall; via deletion ⇒ NetOpen; uncataloged span (F↔In2) ⇒ ViaSpanIllegal |
| plant G (post-verify/pre-emit geometry drift, in-code, env-gated) | CAUGHT: `EMIT FIDELITY: wirelength diverges: 89800000 vs 89600000 nm` — structural ERROR, exit 1, stop-the-line |
| plant H (wall-clock-dependent η in negotiate, in-code, env-gated) | CAUGHT on channel: `NONDETERMINISM: routing hash differs across same-seed runs`, exit 1 |
| product CLI exit-code drive (live binary) | route mini ⇒ 0 ROUTED; certify choke2l ⇒ 1 CERTIFIED-INFEASIBLE; certify gauntlet5 (feasible) ⇒ 3 UNDECIDED honest refusal; bogus path ⇒ 2 INPUT-REJECTED; mutation plants ⇒ 3 UNDECIDED with measured counts |
| wall-clock sanity | every board < 60 s on every leg: worst CPU fanout2l 22.6–23.6 s; worst GPU-forced fanout2l 32.5 s; new boards: escape25 17.3–18.4 s (red, honest best-so-far), gauntlet5 0.30–0.33 s, choke2l ≈ 0 ms |
| own-LB wirelength sanity (independent pad-geometry bound, out-of-repo Python) | 14/14 routed boards: wire ≥ own-LB ✓ and reported LB ≤ wire ✓; see table |
| reuse pin | `fits_generated.rs` still code-identical to upstream ceiling-router |

Own-LB table (max-pairwise / MST-half over pad centers, END-SLACK SUBTRACTED
(r_a + r_b + w) per pair/edge — sound for fat-touch attach; computed from the .kicad_pcb
files alone, own parser, no dave code; mini excluded per the round-1 parser rule):

| board | own LB (mm) | bench LB | wire | wire/own |
|---|--:|--:|--:|--:|
| fanout2l | 567.940 | 573.44 | 597.857 | 1.053 |
| qfn_escape | 123.864 | 127.42 | 133.011 | 1.074 |
| channel | 406.186 | 409.50 | 439.067 | 1.081 |
| crossstorm | 289.380 | 294.42 | 349.302 | 1.207 |
| tightchannel | 87.717 | 88.00 | 89.800 | 1.024 |
| physwidths | 70.349 | 71.60 | 74.000 | 1.052 |
| diffpair | 9.803 | 19.34 | 70.923 | 7.235 |
| padneck | 22.227 | 22.26 | 23.355 | 1.051 |
| power8 | 18.511 | 19.45 | 40.064 | 2.164 |
| buried4l | 88.317 | 88.60 | 91.604 | 1.037 |
| busxtalk | 177.335 | 178.00 | 186.655 | 1.053 |
| escape16 | 83.579 | 86.00 | 107.963 | 1.292 |
| squeeze5 | 109.646 | 110.00 | 120.123 | 1.096 |
| gauntlet5 | 109.646 | 110.00 | 119.802 | 1.093 |

No board's wire falls below my bound; no reported LB exceeds its wire. Reported LB sits
above my own-LB everywhere — expected: my bound subtracts end slack and ignores obstacles,
the transport LB sees them (diffpair: my 9.8 ignores the U-turn bar the transport knows;
its wire/LB gap is the skew serpentine, honestly reported at 266 %). power8's 2.16× is
against MST/2 — against full MST it is ≈ 1.08× (the Steiner tree is doing its job).
escape25 red: wire covers partial/violating copper — own-LB comparison n/a by design.

## The three round-2 audit boards (added permanently, `boards/` + generators + pins)

1. **escape25** (dense escape, expect routable — measured RED, F1): 5×5 BGA-style grid,
   1.2 mm pitch, 0.6 mm pads — escape16's exact lane arithmetic (one track per lane:
   0.500 ≤ 0.600 < 0.850; no via: 0.900 > 0.600) but TWO rings deep (inner 3×3 = 9 pads,
   the center two rings in), plus the plaza int-check 2·300 000² < 450 000² (no via can
   hide inside the grid), targets on a 25-slot ring scrambled by r = 7p+3 mod 25.
   Feasibility is constructive: a hand-built disjoint street/lane witness threads all 9
   inner pads (9 ≤ 16 outer gaps), and the 25 scrambled connections resolve on the EMPTY
   B.Cu plane, where any fixed pairing of interior points admits disjoint paths (an arc
   between interior points never disconnects the region); vias legal everywhere outside
   the grid.
2. **gauntlet5** (near-infeasible, IS feasible, expect routable — GREEN): squeeze5's exact
   cross-section (5 nets w 0.40 / s 0.25 / wall 0.25, slot 3.550 mm vs demand 3.500 mm =
   ONE 50 µm pitch of slack, terminals OFF the lanes, B.Cu blanket) through TWO serial
   funnels (walls x ∈ [8,13] and [17,22] mm, 4 mm gap). plan.rs plans only the FIRST cut
   (one plan per net), so the canonical legs must thread funnel 2 on the packed lanes —
   they do: **GREEN, 100 %, 0 DRC, ≈ 0.3 s, det ✓, hash `54a051c0c4c4b075`, wire/own-LB
   1.09.** The round-1 fix generalizes past the board it was built against — the
   strongest positive result of this round.
3. **choke2l** (truly infeasible by a hair, expect infeasible — CERTIFIED): 5 nets w 0.25 /
   s 0.15 / wall 0.15 against TWO OPEN LAYERS whose slots sum short: F.Cu 1.500 mm
   ([4.0, 5.5]) + B.Cu 0.550 mm ([8.0, 8.55]) = 2.050 mm vs order-free demand 2.150 mm —
   deficit exactly 100 µm ACROSS LAYERS, with through-vias fully LEGAL (no blanket
   anywhere; per-layer the slots fit 3 (F) + 1 (B, at exact equality) of 5). **CERTIFIED
   instantly** (wall ≈ 0 ms): "5 nets demand ≥ 2.1500mm vs free 2.0500mm across 2
   layer(s) — INFEASIBLE (T2.2-N re-measured)", 3 priced repairs, byte-identical
   re-derivation, hash `a4ad0f99b044d64e`. This is the FIRST committed board exercising
   the fix-r1 licenser's multi-layer capacity sum as the load-bearing step — choke3/
   choke5 were single-layer worlds where a per-layer argument suffices; here the naive
   story cannot certify at all. The near-miss does NOT thrash. Pinned test
   `t_choke2l_certified_multi_layer_sum` (demand/capacity/deficit exact ints, 5 members,
   "2 layer(s)" in the line, < 60 s, byte-identical artifact); gauntlet5 + escape25
   joined `t_feasible_boards_refuse_certification` (the finder refuses both — including
   the RED board: an unrouted feasible board must never convert into a certificate).

## F1 — BLOCKING: escape25, a feasible dense-escape board the router must route and does not

Measured (lab first, reproduced in-repo, identical bytes): completion 56.0 % (14/25 nets),
DRC 160 (all TraceTrace), wire 238.818 mm, 30 vias, wall ≈ 17–18 s, det ✓ (the red is
itself byte-reproducible). **Seed-independent**: seeds 7, 42, 100, 1337 all produce the
IDENTICAL routing hash `5a2009116e85f8fc` — seed diversification cannot rescue it.
**`--master` does not rescue it**: 56 % / 170 DRC, hash `72f23bba5e5a8622`, deterministic.

Evidence chain:

- Violations are parallel staircase fan-ins at 0.2828–0.3354 mm separation where 0.3500
  (w + s at w 0.20, s 0.15) is required — the SAME sub-pitch class as round-1 squeeze5
  (45° staircases at k·50 µm offsets give k·50/√2 perpendicular separation; every offset
  below 10 cells is illegal here), now in open field instead of a funnel.
- The fix-r1 machinery cannot engage: `plan::lane_plans` derives candidate cuts from
  KEEPOUT geometry (`scan_vertical_cuts` seeds candidate xs from keepout bboxes), and
  escape25 has no keepouts — so no cuts, no plans, and `enable_master` degenerates to the
  priced-column path, which re-prices whole-net columns but cannot PLACE a packing
  through the pad-grid lanes (measured: master leg still 56 %).
- The board is feasible (constructive witness in the board docstring + above): the failure
  is again pure search/placement — negotiation returns best-so-far honestly at the
  iteration cap; the certificate finder correctly refuses (pinned in
  `t_feasible_boards_refuse_certification`); nothing lies.
- Why the committed boards never caught it: escape16's inner 2×2 needs only 4 lanes of 16
  with one ring to cross — the initial geodesics mostly ARE the answer; qfn_escape's
  annulus has radial exits everywhere. escape25's two-ring depth + 9-of-16 lane
  contention + full-scramble ring is the first committed board where many nets must
  simultaneously pack into single-track lanes WITHOUT a keepout funnel to trigger the
  T2.1′ planner.

Standing acceptance target: escape25 stays in the bench as an honest red row (runner exits
0 on red rows; no committed GREEN affected), exactly the role squeeze5 played for fix
round 1. The `escape25()` docstring records this measured verdict. Fix directions (for the
next wave, not applied by this audit): generalize lane planning beyond keepout-derived
cuts (pad-grid lanes are cuts too — the lane between two pads is a slot of exactly one
track; a pad-bbox-seeded cut scan would see them), or teach negotiation a lane-claiming
template for single-track corridors, or extend the T2.1′ plan to per-lane reservations
with crossing assignment outside the grid. Do not soften the board.

## F2 — MINOR: verify-independence manifest gate reads `[dependencies]` only

`gate_verify_independence` checks the `[dependencies]` table plus src-level `dave_`
references. Two evasions compose: a dependency declared under
`[target.'cfg(windows)'.dependencies]` (or build-dependencies) is invisible to the
manifest check, and a RENAMED dependency (`helpers = { package = "dave-space" }`) is
invisible to the src-level grep (src would say `helpers::`). Each alone is caught (my
plants: a dep inside `[dependencies]` and a `use dave_space` in src both went red; a
rename inside `[dependencies]` is caught by key whitelisting) — only the compound
target-table+rename evasion slips, and it requires deliberate intent, not accident.
Defense-in-depth fix: walk EVERY `*dependencies` table in the manifest and whitelist
values by `package` name, not key. Also note: my first manifest plant appended the dep at
EOF and landed in `[dev-dependencies]` — exempt BY DESIGN (documented), a reminder that
dev-deps are trusted test-side.

## F3 — MINOR: `dave verify` reports counts, not kinds; UNDECIDED body misleads on verify runs

The product CLI's verify path (stage5 report.md + stage_result.json) carries completion /
DRC / opens / wire / vias but NOT the violation-kind breakdown the bench prints
(`drc_by_kind`) — kind-level diagnosis of a red artifact currently requires the bench
harness or a custom driver (I had to write one to prove plant kinds). Additionally the
UNDECIDED body on a pure `dave verify` run says "budget spent: negotiation iteration
budget, to proceed: raise --max-iters, enable --master" — copy from the route path; no
negotiation ran. Both are reporting-anatomy gaps (§4.6/§6.12 shape), not soundness bugs:
the counts and verdicts are correct and the exit codes are right.

## F4 — MINOR (record honesty): the `--master` byte-identity claim does not extend to red boards

Fix-r1's exit-gate record ("`--master` leg = every board GREEN/CERTIFIED with hashes
byte-identical to the flag-off run") was true of the 17-board set it measured and remains
true of every GREEN/CERTIFIED board — but it is not a general invariant. On a RED board
the priced-column path's pool swaps produce a DIFFERENT deterministic artifact than the
plain search (escape25: flag-off `5a2009116e85f8fc`, flag-on `72f23bba5e5a8622`, both
det ✓, both 56 % red). Measured this round on the 20-board `--master --seed 42
--determinism` leg (exit 0): all 15 GREEN boards' hashes byte-identical to flag-off
(squeeze5/gauntlet5 trivially — their sidecars set master both legs), all 4 certificate
artifacts byte-identical, escape25 the ONLY hash that moves — and it is red in both legs
with det ✓ on each. Consequence for future waves: byte-identity
under `--master` is a property of boards the pipeline completes, not of the flag; the
exit-gate wording should say so, or a red row will one day be misread as a determinism
break. No soundness impact — acceptance stays the exact conflict scan either way.

## Cross-reference: choke2l corroborates the math-r2 BLOCKING repair-provenance finding

The round-2 math audit (sibling note) found that the priced repair menu fabricates its
dual provenance when no Farkas ray exists (choke5: use-form LP feasible at Σuse 1.625 ≤
2.1 mm while only the exact order-free demand certifies ⇒ `dual_support` empty, yet
repairs ship price 1.0 labeled "T4.1 Farkas ray"). **My new board reproduces it**:
`out/choke2l.certificate.json` has `dual_support: []` (Σuse 1.625 ≤ 2.05 mm — same
regime) while its three repair items carry "T4.1 Farkas ray…" provenance strings at
price 1.0/4.0/1.0. The certificate CORE (cut, demand, capacity, deficit, members) is
verifier-licensed and sound; the fabrication is confined to the repair menu's provenance
text/prices. Ownership stays with the math note (their finding, their arithmetic); this
board is a second committed witness the fix wave can pin against — a correct fix must
change choke5 AND choke2l repair artifacts (their certificate cores must NOT move).

## Capability spot-checks that PASSED under re-attack (evidence, not assertion)

- **Round-1 F1 fix (squeeze5)**: GREEN, hash `6ba356f31b2887c3` stable across all legs;
  gauntlet5 proves the fix is not squeeze5-shaped overfitting.
- **Round-1 math-F1 fix (cut severing)**: the full-line semantics are visible in every
  certificate line ("full line (claimed span …)"); choke2l exercises the multi-layer sum
  the fix made load-bearing; equality-feasible direction re-confirmed by tightchannel
  GREEN at zero slack.
- **Verifier (item 12)**: six mutation kinds incl. 10 µm hairline discrimination and
  blind-via span legality; emit-fidelity tripwire; nondeterminism tripwire.
- **Gates (item 3)**: 13/13 live-tree plants red; `t_gates_live_tree_green` +
  `xtask ci` green on the armed tree; every planted test in `xtask/tests/planted.rs`
  passing inside the workspace suite.
- **Route-or-certify boundary (items 5/6)**: three CERTIFIED boards (choke3 0.900 mm,
  choke5 0.050 mm, choke2l 0.100 mm-across-layers deficits) + six feasible boards refused
  including a red one. Boundary sharp in both directions at one-pitch resolution, and now
  proven along the LAYER dimension too.
- **GPU (item 14)**: forced dispatch, 14/14 routed boards byte-match CPU, both legs,
  speedups < 1 reported as measured (0.33–0.92).
- **Crosstalk (item 11)**: busxtalk 6.9086e13 vs control 7.5975e13 (−9.1 %) bit-identical
  in every leg.
- **CLI (item 15)**: five exit states live-driven; UNDECIDED refusal on feasible certify.
- **Reuse-first**: fits_generated code-identical to upstream; the three new boards reuse
  the Composer/spec/sanity pattern verbatim; the new test pins reuse the landed
  route_or_certify/find_and_certify surfaces (no new machinery invented for the audit).

## The 13-capability checklist (present / working / reused / honest)

| # | capability | present | working | reused | honest |
|---|---|---|---|---|---|
| 1 | physics widths | ✓ | ✓ physwidths GREEN ×all legs; WidthOutOfBox plant-proven on live copper | ✓ ceiling-core PhysicsBox + verbatim fits (re-diffed) | ✓ |
| 2 | Level −1 certs | ✓ | ✓ z90cert CERTIFIED, verifier PASS, det ✓ ×all legs | ✓ ceiling-core Certificate | ✓ |
| 3 | governance/CI + pipeline | ✓ (fix-r1) | ✓ 13/13 gates red-able on the LIVE tree (my plants), armed-tree green, t_resume in suite | ✓ ported lints.rs/planted.rs shape, D-100 adaptations recorded | ✓ (F2 defense-in-depth noted) |
| 4 | branch-and-price | ✓ enable_master EXISTS + wired (fix-r1) | ✓ squeeze5 GREEN, gauntlet5 GREEN (generalizes to serial funnels); ✗ escape25 red — lane plans engage only on keepout-derived cuts (F1) | ✓ chain DAG reused; clarabel seam | ✓ ledger accurate post-fix; F1 names the next boundary |
| 5 | Farkas/Level-2 | ✓ | ✓ choke3/choke5/choke2l certified (multi-layer sum NEW-proven); 6 feasible boards refused incl. red escape25 | ✓ verify::cut licenser | ✓ |
| 6 | priced repairs | ✓ | ✓ 3-item menus on all three certificates | ✓ T4.1 duals | ✓ |
| 7 | corner-arc + aprons | ✓ | ✓ padneck GREEN ×all legs; exemption load-bearing pin in suite | ✓ chain positions, rows | ✓ funnel/fiber residue still flagged OPEN |
| 8 | diff pairs/skew | ✓ | ✓ diffpair GREEN under armed PairSkew ×all legs | ✓ coupled window via PKG-A fit | ✓ pair-vias refuse "v2 scope" |
| 9 | via catalog | ✓ | ✓ buried4l GREEN, 4 blind vias; span-lie/uncataloged-span/deletion plants all caught | ✓ ceiling-core ViaType | ✓ M-VIA-CHARGE flagged PROVISIONAL |
| 10 | Steiner | ✓ | ✓ power8 GREEN ×all legs; wire ≈ 1.08× MST | ✓ window over geodesic costs | ✓ default-OFF with measured reason |
| 11 | crosstalk | ✓ | ✓ busxtalk −9.1 % vs control, bit-stable every leg | ✓ ONE kernel in dave-physics | ✓ isotropic-only flagged |
| 14 | GPU float-side | ✓ | ✓ byte-identical forced-GPU ×2 legs ×14 boards | ✓ FloatBatch/CpuBackend port | ✓ speedups < 1 reported |
| 15 | product CLI/reports | ✓ (fix-r1) | ✓ five exit states live-driven; verify drives the mutation battery | ✓ bench runner rules shared (rules_for — no drift) | ✓ (F3 reporting gaps noted) |

(Pre-expansion items 12/13 — independent verifier, certified LB/gap — re-attacked and
solid: 6-kind mutation battery caught; own-LB cross-check clean on 14/14 routed boards.)

## Records

- Bench legs: scratchpad `bench-legs/leg{1,2}-cpu/`, `bench-legs/leg{1,2}-gpu/`,
  post-addition legs `bench-legs/leg3-cpu/`, `leg3-gpu/`, `leg-master/` (each: BENCH.md +
  bench/scoreboard.json + out/, all redirected — the real repo tree stayed byte-clean
  during legs).
- Throwaway: `scratchpad/lab/dave` (+ `lab/ceiling-router` for the tolerance-doc gate
  source), gate plants `plant_gates.py` (13/13), geometry plants `plant_geometry.py` +
  lab-only `crates/bench/tests/audit_plants_r2.rs` (kind-level proof), plants G/H applied
  and REVERTED (re-verified green + committed hashes after revert). Own-LB: `own_lb.py`.
- Real repo mutations: ONLY the audit-board addition (3 generators + constants +
  sanity invariants + all_boards + canon order + 1 new test pin + 2 refusal-list
  additions + escape25 measured-verdict docstring) and the runner-regenerated
  BENCH.md / bench/scoreboard.json. Commit: `6d749ba` on main — "expand: bench: audit
  round 2 — escape25/gauntlet5/choke2l adversarial boards" (11 files, 859 insertions,
  additive). Parent: `fa7270e` (fix-r1 PKG-E). Post-commit gates re-run on the committed
  tree: xtask ci green, clippy -D clean, 191/0 tests, 20-board determinism legs green.
