# DAVE expansion round 1 — quality (adversarial quality/bench audit)

#dave #expansion #audit #bench #determinism

Date: 2026-07-12/13. Auditor: adversarial quality/bench lens on the DAVE full-math
expansion, repo `C:\Users\Davi\loom\dave` main @ `a05933f` (INTEGRATE-2, 14-board
scoreboard). Read in full before touching anything: implementation prompt Part II
(2.1–2.14, every theorem), Part V, Part VI §6.3/§6.12–6.14, Part VII SEC 7.1–7.6,
Part XIV traces 14.1–14.5; dave PLAN.md + EXPANSION.md (both end to end); vault M2/M3/M4
design notes as cross-reference. All destructive experiments in a throwaway copy under
the session scratchpad (`dave-lab/`); the real repo received ONLY the sanctioned
additive board contribution (three audit boards + their pinned tests + regenerated
scoreboard, commit trail below).

## Verdict

**One blocking finding (F1): a feasible near-zero-slack board the router must route
and does not.** The negative half of route-or-certify is flawless (the finder refuses
every feasible board and certifies the hairline-infeasible one instantly with exact
re-measured numbers), the verifier caught every planted violation, determinism held
byte-for-byte across 4+2 full bench legs (gpu off AND on, twice each), every committed
GREEN stayed GREEN bit-for-bit, and every gate I planted a violation against went red.
Two minor findings (F2 ledger-vs-code honesty on `enable_master`; F3 the un-landed
PKG-E gates leave named lint targets unguarded — their upstream source is proven
red-able, 15/15 planted tests).

## Gates run (all by me, this session)

| gate | result |
|---|---|
| full bench CPU `--seed 42 --determinism`, run 1 | exit 0; 12 GREEN + 2 CERTIFIED; all 14 hashes byte-identical to committed scoreboard; det ✓ every row |
| full bench CPU, run 2 | exit 0; identical verdicts AND identical hashes (byte-stable across runs) |
| full bench GPU `--features gpu -- --gpu --seed 42 --determinism`, runs 1+2 | exit 0 both; RTX 3090 forced dispatch; 12/12 routed boards' GPU hash byte-matches CPU, both runs; det ✓ (T-DETERMINISM holds gpu ON) |
| final 17-board bench after board add | exit 0; the 14 prior hashes unchanged; escape16 GREEN, choke5 CERTIFIED, squeeze5 honest red (F1) |
| `cargo test --workspace --release` | 165 passed / 0 failed (164 at INTEGRATE-2 + the new choke5 pin; the feasible-refusal test was extended in place), exit 0 |
| `cargo clippy --workspace --all-targets -- -D warnings` | clean (it first caught a `doc_lazy_continuation` in my own new choke5 doc comment — fixed; incidental proof the clippy gate bites) |
| gen-boards invariants | 17 boards, every arithmetic invariant printed+asserted, zero parse degradations, committed 14 reproduced byte-identically |
| plant A (geometry shift pre-verify, throwaway) | CAUGHT: verifier `NetOpen`, completion 50 %, red row |
| plant A′ (width +0.2 mm pre-verify, throwaway) | CAUGHT: verifier `WidthOutOfBox` ("0.4000mm outside physics box [0.2000mm, 0.2000mm]"), DRC 1, red row |
| plant B (geometry shift post-verify/pre-emit, throwaway) | CAUGHT: `EMIT FIDELITY: opens diverge` — structural ERROR, exit 1, stop-the-line |
| plant C (wall-clock-dependent η in negotiate, throwaway) | CAUGHT: `NONDETERMINISM: routing hash differs across same-seed runs`, exit 1 (fired on `channel`; qfn/tightchannel converge conflict-free so the jitter never samples — noted) |
| plant D (broken choke5 slot constant, throwaway) | CAUGHT: gen-boards assert panic, exit 101 — boards cannot be committed wrong |
| upstream xtask planted-gate suite (`ceiling-router`, scratchpad copy) | 15/15 pass — the PKG-E port SOURCE is proven red-able; dave has received none of it (F3) |
| wall-clock sanity | worst CPU board fanout2l 28.1–35.0 s; worst GPU-forced leg 38.6 s; every board < 60 s ✓; new boards: escape16 ≈ 1.7 s, squeeze5 ≈ 13 s (fails, see F1), choke5 ≈ 0 ms |
| own-LB wirelength sanity (independent pad-geometry bound, out-of-repo Python) | 12/12 routed boards: wire ≥ own-LB ✓; see table |

Own-LB table (max-pairwise / MST-half pad bound, computed from the .kicad_pcb files
alone — independent of dave code):

| board | own LB (mm) | bench LB | wire | wire/own |
|---|--:|--:|--:|--:|
| fanout2l | 579.153 | 573.44 | 597.857 | 1.032 |
| qfn_escape | 131.441 | 127.42 | 133.011 | 1.012 |
| channel | 412.000 | 409.50 | 439.067 | 1.066 |
| crossstorm | 297.350 | 294.42 | 349.302 | 1.175 |
| tightchannel | 89.317 | 88.00 | 89.800 | 1.005 |
| physwidths | 73.600 | 71.60 | 74.000 | 1.005 |
| diffpair | 10.800 | 19.34 | 70.923 | 6.567 |
| padneck | 23.100 | 22.26 | 23.355 | 1.011 |
| power8 | 20.222 | 19.45 | 40.064 | 1.981 |
| buried4l | 89.317 | 88.60 | 91.604 | 1.026 |
| busxtalk | 179.335 | 178.00 | 186.655 | 1.041 |
| escape16 | 91.418 | 86.00 | 107.963 | 1.181 |

No board's wire falls below either bound; no reported LB exceeds its wire. On
fanout2l/qfn the naive pad-to-pad bound is TIGHTER than the reported transport LB —
loose-but-sound, no breach. diffpair's 6.6× is the serpentine skew compensation
(budget-driven, honestly reported as gap 266 %); power8's 2.0× is against MST/2 (≈1.0×
MST — Steiner is doing its job). mini's pads use the testkit footprint shape my parser
skips — excluded rather than guessed.

## The three audit boards (added permanently, `boards/` + generators + pins)

1. **escape16** (dense escape, expect routable): 4×4 BGA-style grid, 1.2 mm pitch,
   0.6 mm pads — every between-pad lane admits exactly ONE track
   (w+2s = 0.500 ≤ 0.600 < 2w+3s = 0.850) and NO via (0.900 > 0.600); inner 2×2 fully
   surrounded; targets on a perimeter ring scrambled by the bijection r = 7p+3 mod 16.
   **GREEN**: 100 %, 0 DRC, 14 vias, ≈1.7 s, det ✓, wire/own-LB 1.18. The router
   threads the single-track lanes and resolves the ring crossings outside the grid.
2. **squeeze5** (near-infeasible, IS feasible, expect routable): 5 nets w 0.40/s 0.25/
   wall 0.25 through a 3.550 mm slot; chain demand 3.500 mm ⇒ 50 µm of TOTAL slack =
   exactly one grid pitch; terminals deliberately OFF the packed lane ys; B.Cu
   blanket-blocked. Feasible by exact construction AND on the lattice (bottom-packed
   lanes 4450+k·650 µm are on-grid; gen-boards asserts the arithmetic). **RED — the
   blocking finding F1.**
3. **choke5** (truly infeasible by a hair, expect infeasible): 5 nets w 0.25/s 0.15/
   wall 0.15 vs a 2.100 mm slot, single open layer; order-free demand 2.150 mm —
   deficit exactly 50 µm. **CERTIFIED instantly** (wall ≈ 0 ms): cut at x = 15.000 mm,
   "5 nets demand ≥ 2.1500mm vs free 2.1000mm — INFEASIBLE (T2.2-N re-measured)",
   licensed by dave-verify's independent re-measurement, 3 priced repairs, byte-identical
   re-derivation under `--determinism`. The near-miss does NOT thrash. Pinned test
   `t_choke5_certified_near_miss` (deficit == 50_000 nm exact, 5 members, < 60 s,
   byte-identical artifact) added to `crates/bench/tests/certify_infeasible.rs`, and
   squeeze5 + escape16 joined `t_feasible_boards_refuse_certification` — the finder
   refuses both feasible audit boards (no fabricated certificates; verified in-repo).

## F1 — BLOCKING: squeeze5, a feasible board the router must route and does not

Measured (LAB throwaway first, reproduced in-repo): completion 0 %, DRC 4454 (all
`TraceTrace`), wire 157.765 mm, wall ≈ 13 s, verdict red. **Seed-independent**: seeds
7, 42, 100, 1337 produce the IDENTICAL routing hash `fcddd0c24fd50036` — seed
diversification cannot rescue it (seed enters no decision this board exercises).
Deterministically red (det ✓ on the failing artifact — the failure itself is
reproducible, which is the correct honesty behavior).

Evidence chain:

- Violations are parallel-run separations 0.6010–0.6403 mm where 0.6500 is required
  (w+s at w 0.40, s 0.25) — the funnel fan-in runs staircase diagonals of adjacent
  nets at sub-legal perpendicular distance (45° staircases at k·50 µm vertical offset
  have perpendicular separation k·50/√2; every offset below 13 cells ⇒ < 0.650 mm).
- The emitted geometry shows net 5 (pad y = 10.5 mm) routed AROUND the pad column to
  the BOTTOM of the board (through y ≈ 0.9 mm) — a crossed lane assignment relative to
  net 1 that cannot exist on a single open layer; negotiation never repairs it within
  `max_negotiation_iters` = 64 and returns best-so-far honestly
  (`final_overuse` > 0, exact conflicts known to the loop).
- The board is feasible; witness (all on the 50 µm lattice, all int-exact): monotone
  lane assignment S1..S5 → 4450/5100/5750/6400/7050 µm; early-diagonal-then-horizontal
  staggering keeps every consecutive pair ≥ 650 µm except during disjoint diagonal
  phases (S2 completes its +1300 µm rise by x ≈ 5.2 mm before S1's long rise passes;
  symmetrically S4/S5); every coordinate is a grid multiple; slot walls admit
  exact-tangency nodes (the same arithmetic tightchannel's committed GREEN already
  proves the lattice accepts).
- The certificate side behaves perfectly: `find_and_certify` returns None (refuses to
  fabricate — pinned in `t_feasible_boards_refuse_certification`), so the board lands
  in the honest red/Unknown bucket, never a false verdict. THE FAILURE IS PURELY THE
  SEARCH: nothing in the default `route()` path can *place* a packing — the T2.1′
  forward-pass positions and the priced-column machinery exist (landed, tested) but
  are not reachable from `route()` (see F2).

Why the committed boards never caught this: tightchannel pre-packs its terminals at
the unique lane ys, so the initial geodesics ARE the packing and negotiation starts
conflict-free; channel has 1.25× slack so the fan-in never needs sub-pitch precision.
squeeze5 sits exactly in the uncovered corridor between them: pack AND funnel.

Standing acceptance target: squeeze5 stays in the bench as an honest red row (the
runner exits 0 on red rows; no committed GREEN is affected), exactly the role
tightchannel played for the v1 gate. The docstring on `squeeze5()` records this
measured verdict. Fix directions (for the next wave, not applied by this audit):
wire the chain forward-pass positions into channel entry (the machinery is landed in
`dave_router::chain`), or land the negotiation-by-pricing flip (F2), or teach the
funnel a fan-in template. Do not soften the board.

## F2 — MINOR (honesty/records): `RouteConfig::enable_master` does not exist

EXPANSION.md §4 PKG-B ("the full RMP behind `RouteConfig::enable_master`, default off
until the exit gate"), the INTEGRATE-1 carry list, INTEGRATE-2's union-resolution
notes, AND the capability ledger (item 4: "`enable_master` negotiation-by-pricing flip
stays OFF") all speak of a flag that is not in the code: `RouteConfig` has no such
field (grep: the only hit is a comment on `enable_steiner` citing "the enable_master
pattern"). `route()`/`negotiate` import nothing from pricing/master;
`pricing::grid_column` is consumed only by `dave_master::flow` (root bound + certify).
The code itself is honest — `flow::master_root_bound`'s doc says plainly "dual-priced
re-routing lands with the full B&P flip" — but the plan/ledger read as if a wired
switch exists and merely defaults off. Consequence is measurable: F1. Fix: either land
the flag + negotiation-by-pricing integration, or correct EXPANSION.md item 4 wording
to "machinery landed (RMP, pricing, rows, root gate); routing integration NOT wired —
no flag exists yet". Item 4's honest status is: present as machinery, tested at the
root, absent from the routing path.

## F3 — MINOR: the PKG-E gate vacuum has named unguarded targets

Item 3/15 are honestly OPEN in the ledger and `dave-run` is a loud stub — no
dishonesty. But the audit instruction "plant a gate-target violation per xtask lint"
is unexecutable against dave: the lint gates (tolerance-doc/-literal, snap-policy,
dist2-fence, determinism bans, fn-length, LINT-ALLOW ledger, ASSUMES_GAP, and the
dave-specific verify-independence gate) do not exist here. What I could prove: the
upstream source of the port (`ceiling-router` xtask) passes its 15 planted-failure
tests — every gate red-able where it lives; and dave-verify's independence holds today
by Cargo.toml inspection (deps = ceiling-core, ceiling-io-kicad, dave-physics
fits-only) — but nothing ENFORCES it; a future `use dave_space::…` in dave-verify
would compile, merge, and silently break the Law of the Checker. The gates that DO
exist in dave (bench determinism byte-compare, emit-fidelity tripwire, verifier
measurement, gen-boards invariants, clippy -D warnings) each went red under my plants
— every existing gate catches its target. Priority for PKG-E: verify-independence
first (one Cargo-metadata assertion), then the determinism bans.

## Capability spot-checks that PASSED under attack (evidence, not assertion)

- **Verifier catches (item 12)**: geometry shift ⇒ NetOpen red; width inflation ⇒
  WidthOutOfBox red (boxes measured on EVERY board — spec boards carry degenerate
  [spec, spec]); post-verify drift ⇒ EMIT FIDELITY stop-the-line; squeeze5's 4454
  TraceTrace at 0.60–0.64 vs 0.65 shows sub-50-µm discrimination on live copper.
- **T-DETERMINISM (gpu off/on)**: 4 full legs + per-board re-route byte-compares; the
  planted wall-clock η jitter was caught on the first conflicted board. Note for the
  record: boards that converge conflict-free (qfn_escape, tightchannel) never sample
  the negotiation loop's η path — a nondeterminism planted THERE is invisible on them;
  `channel`/`crossstorm`/`fanout2l` are the discriminating determinism boards.
- **Route-or-certify boundary (items 5/6)**: choke5 (infeasible by 50 µm) certifies
  instantly with T2.2-N re-measured numbers + 3 priced repairs; squeeze5 (feasible by
  50 µm) refuses certification. The boundary is sharp in BOTH directions at one-pitch
  resolution — this is the strongest positive result of the audit.
- **Crosstalk (item 11)**: busxtalk aggregate 6.9086e13 vs control 7.5975e13 (−9.1 %)
  reproduced exactly in all four of my legs (float stream is bit-stable).
- **Reuse-first**: `fits_generated.rs` content-identical to upstream (comment/
  whitespace-only diff); dave-verify deps exactly the sanctioned surface; realize
  reuses `dave_router::chain` positions + `dave_master::rows` separation (import graph
  checked); gpu CpuBackend/`t_cpu_backend_fixed_order` ported as claimed.
- **GPU (item 14)**: forced dispatch on all 12 routed boards, hashes byte-match CPU on
  both legs; speedups < 1 recorded as measured (no faked wins), consistent with the
  committed PKG-F profile tables.

## The 13-capability checklist (present / working / reused / honest)

| # | capability | present | working | reused | honest |
|---|---|---|---|---|---|
| 1 | physics widths | ✓ | ✓ physwidths GREEN, plant-proven verifier boxes | ✓ ceiling-core PhysicsBox + verbatim fits | ✓ |
| 2 | Level −1 certs | ✓ | ✓ z90cert CERTIFIED, verifier PASS, det ✓ | ✓ ceiling-core Certificate | ✓ |
| 3 | governance/CI + pipeline | ✗ stub | ✗ (existing ad-hoc gates all red-able) | n/a | ✓ ledger says OPEN; stub says STUB (F3) |
| 4 | branch-and-price | machinery ✓ | root gate ✓; NOT in route() — squeeze5 red is the cost (F1) | ✓ clarabel seam, chain DAG | ✗ ledger names a nonexistent flag (F2) |
| 5 | Farkas/Level-2 | ✓ | ✓ choke3 + choke5 certified; feasible boards refused; LEVEL2-TOY pins | ✓ verify::cut licenser | ✓ |
| 6 | priced repairs | ✓ | ✓ 3-item menus both certificates; degeneracy intervals pinned | ✓ T4.1 duals | ✓ |
| 7 | corner-arc + aprons | ✓ | ✓ padneck GREEN, exemption load-bearing (disarmed = red pinned) | ✓ chain positions, rows | ✓ funnel/fiber residue flagged OPEN |
| 8 | diff pairs/skew | ✓ | ✓ diffpair GREEN under armed PairSkew | ✓ coupled window via PKG-A fit | ✓ pair-vias refuse "v2 scope" |
| 9 | via catalog | ✓ | ✓ buried4l GREEN, 4 blind vias span-checked | ✓ ceiling-core ViaType | ✓ M-VIA-CHARGE flagged PROVISIONAL |
| 10 | Steiner | ✓ | ✓ power8 GREEN (DW exact ≤ 6 + 2-approx) | ✓ window over geodesic costs | ✓ default-OFF with measured reason |
| 11 | crosstalk | ✓ | ✓ busxtalk −9.1 % vs control, bit-stable ×4 | ✓ ONE kernel in dave-physics | ✓ isotropic-only flagged; steer-only |
| 14 | GPU float-side | ✓ | ✓ byte-identical forced-GPU ×2 legs | ✓ FloatBatch/CpuBackend port | ✓ speedup < 1 reported |
| 15 | product CLI/reports | ✗ stub | ✗ | n/a | ✓ ledger says OPEN |

(Pre-expansion items 12/13 — independent verifier, certified LB/gap — re-attacked and
solid: every plant caught; own-LB cross-check clean on 12/12 routed boards.)

## Records

- Bench legs: scratchpad `bench-cpu-run{1,2}.log`, `bench-gpu-run{1,2}.log`,
  `bench-cpu-17.log` (final 17-board table = committed BENCH.md).
- Throwaway: `scratchpad/dave-lab/` (plants A/A′/B/C/D env-gated; ceiling-router copy
  for the xtask evidence). Real repo mutations: ONLY the audit-board addition
  (boardgen generators + sanity invariants + canon order + two bench tests) and the
  runner-regenerated BENCH.md / bench/scoreboard.json / out artifacts.
- Commit: `4f136c1` on main — "expand: bench: audit round 1 —
  escape16/squeeze5/choke5 adversarial boards" (11 files, additive: 3 board pairs,
  generators + sanity invariants, canon order, 2 test pins, regenerated
  BENCH.md/scoreboard). Parent: `a05933f` (INTEGRATE-2).
