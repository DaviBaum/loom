# W6-GPU ADVERSARY — breaking [[Wave6/GPU-DESIGN]]

Status: ADVERSARIAL REVIEW (Wave 6 theory fleet). Reviewer: W6-GPU-ADVERSARY agent, session `3f721243`, 2026-07-17.
Context: [[Wave6/BRIEF]] (untouchables), [[Wave6/AUDIT-BASELINE]], dave repo `C:/Users/Davi/loom/dave`.
Method: every load-bearing claim in the design was re-checked against the cited code this session
(negotiate.rs, search.rs, ctx.rs, rgrid.rs, transport.rs, lift.rs, words.rs, spine.rs, gpu/lib.rs,
gpu/gpu.rs, ceiling-core exact.rs, BENCH.md, EXPANSION.md, determinism.rs), the two central math
claims were re-proved from scratch, and the speedup arithmetic was redone from the committed
scoreboard numbers, not the design's summary of them.

**Verdict up front: SOUND-WITH-AMENDMENTS.** The architecture survives. Six findings are
must-fix (three break the design's own stated gates, one breaks the honest-refusal law, two
break the speedup claim); all six have concrete amendments that fit the existing milestone
shape. Details, severities, and the amended plan below.

---

## 0. What was independently verified and HELD (credit where due)

Before the attack, the audit results — these are confirmed, not assumed:

- **Citation fidelity is excellent.** ~40 file:line citations spot-checked; every one lands on the
  claimed code (e.g. negotiate.rs:226-407 loop, 243-249 stall restart, 325-338 diversification,
  461-463 whole-board trial scan; search.rs:124-134 factors sweep, 157-163 CENTROID_K, 278-281 via
  f_pair shape; ctx.rs:295-438 conflicts, 505-507 `closer_than`; rgrid.rs:139-155 via class rule,
  290 MAX_NODES; gpu.rs:92-93 `MIN_N_* = usize::MAX`; exact.rs:283-289 domain assert; words.rs:426
  `t_no_path_transient_kill_is_sound`; BENCH.md 21 rows; EXPANSION.md:1652-1658 profile table).
- **The fixpoint determinism theorem (§4.2) is correct for the FIELD.** Re-derived independently:
  (i) f64 append is monotone (`fl(x+c) ≥ x` for `c ≥ 0`, rounding is monotone), so any
  cycle-containing path's fold dominates its cycle-free skeleton's fold — the min over all paths
  equals the min over the finite set of simple-path left-to-right folds; (ii) every intermediate
  value of any schedule of valid relaxations is some path's fold, so iterates stay ≥ that min;
  (iii) at any fixpoint, induction along the optimal simple path forces ≤. Unique fixpoint,
  schedule-independent, bit-well-defined (no −0.0: all summands are ≥ +0.0; no NaN). This also
  proves the listed `t_sweep_fixpoint_is_argmin` will pass: float Dijkstra with monotone folds
  computes the same min-over-simple-path-folds, so CpuWave dist == Dijkstra dist bits.
  **The corollary about extraction termination is NOT correct — see ADV-02.**
- **The division-free scan algebra (§6.2) is exact.** Verified: with `q = ⌊c²/l⌋`,
  `t = ⌊(req²−1)/4⌋`: `4q < req² ⟺ q ≤ t ⟺ c² < l·(t+1)`. Magnitudes: `c² ≤ 2^126`,
  `l·(t+1) ≤ 2^63·2^62 = 2^125` under the DOM_RHS_MAX ≤ 2^64 contract — both fit u128, mirroring
  `dist2_ps_cmp`'s own u128 argument (exact.rs:258-263). Virgo coords ±1.5·10⁸ nm sit inside the
  2^30 domain (exact.rs:283-289). Sound.
- **Collinear-run merge is verdict-preserving (§5.3).** Proved via the floor-min lemma: the merged
  centerline is the point-set union of its unit steps, `dist2_ss` = floor of the true min (min of
  floors = floor of min, documented at exact.rs:297-301), intersection distributes over the union —
  so `closer_than` on the merged pair ⟺ on some unit-step pair. **But the merge breaks two OTHER
  design claims — see ADV-05.**
- **The one-vs-all cleanup-trial scan (§5.3) is verdict-identical.** On a clean board, pairwise
  conflicts between nets Y,Z ≠ X are independent of X's copper; replacing X can only create
  conflicts involving X. Sound (and a real O(board)→O(net) win at negotiate.rs:461-463).
- **GK-batch "semantics-identical" holds — for `xtalk: None` only** (see ADV-11). With no field,
  `CostField::new` has `pres_scale = 0`, so `factors ≡ 1.0` regardless of stamped claims
  (transport.rs:302, 325); batching cannot change any cost. Verified against run_gk.
- **The §8 memory table arithmetic checks out** (recomputed: 144+577+58+505+288+577+577+2307+300
  ≈ 5.33 GB; the "10 B" label on the duals row is a typo for 14 B — the 505 MB number is right).
- **The homotopy facts are as claimed** (see §4 below): production `geodesic` is word-free; the
  lift is `enable_lift`-gated pricing (lift.rs:1-102); T3.1 budgets live in `BudgetAccumulator`
  at state generation (words.rs:238-298); the w5 fix-r1 ruling forbidding path-word kills is real
  (words.rs:210, test at 426).

Now the holes.

---

## 1. Determinism attack (mandate 1)

### ADV-01 — ±INF on GPU under Vulkan default float controls — **HIGH**

The sweep's ⊤-initialization is `dist = +INF` (§4.1). Every determinism argument then leans on
`INF + c = INF` and `min(INF, x) = x` behaving exactly. **Vulkan does not guarantee Inf
preservation by default**: without `shaderSignedZeroInfNanPreserveFloat64` the implementation is
permitted to assume finite math in f64 ops, and naga/wgpu does not currently request or assert
that feature. Every measured PKG-F fact (IEEE-exact f64 add/mul, gpu.rs:12-16) was measured on
**finite** data — `node_factors` never sees an INF, so the existing lore is silent exactly where
this design needs it.

*Failing scenario:* a driver (or a driver update — R10's own canary scenario) optimizes the relax
kernel assuming no INF; unreached-node arithmetic produces garbage or flushes; `GpuWave` diverges
from `CpuWave` on that machine only. G2 catches it — as a late M3 hard failure that forces a
kernel-semantics redesign, the most expensive possible time to learn it.

*Required amendment (M1, day 1):* remove INF from the kernel contract entirely. Either
(a) a `reached` bitmask plane: relax folds only candidates with `reached[nb]` set, unreached
`dist` slots are never read as numbers; or (b) query and require the float-controls feature at
`try_new`, refusing to `GpuWave` (honest fallback to `CpuWave`) when absent — but (a) is portable
truth and (b) is a portability cliff, so (a) is the amendment; (b) may ship as an additional
belt. The fixpoint theorem survives untouched — it never needed INF, only "unreached = no
candidate."

### ADV-02 — the extraction-walk termination "theorem" is false — **HIGH**

§4.1 claims: "all edge costs are strictly positive … so the walk strictly decreases `dist` and
reaches a source." **False in f64.** If `c < ulp(dist[u])/2`, then `fl(dist[u] + c) = dist[u]`
(absorption): the predecessor test `dist[u] + edgecost == dist[v]` passes with
`dist[u] == dist[v]`, and by symmetry the walk can step v→u→v→u forever. One hung extraction
thread = a dispatch that never returns = Windows TDR = `DeviceLost` (so R9's "all dispatches
ms-scale by construction" is also broken by this same hole).

*Concrete failing scenario:* pitch 1 nm boards are legal (`grid_pitch_nm.max(1)`, rgrid.rs:295);
with min edge cost ~1 and accumulated dist ~10¹⁶ (large window × large factors: `pres_scale` 48 ×
u16 counts can push factors to ~3·10⁶), absorption is reachable. Improbable on the committed
boards, **unbounded by the design** — and the design sells this as a theorem, which it is not.

*Required amendment (M1):* (i) predecessor rule prefers strict decrease: first candidate u in
fixed order with `dist[u] + cost == dist[v]` AND `dist[u] < dist[v]`; (ii) if none exists
(absorption happened), the equal-dist fallback is taken at most once per node via a step budget =
window node count; budget exhaustion ⇒ `WaveRefusal` for that net ⇒ CPU `geodesic` fallback for
it (honest, bit-defined). Add an absorption-constructed unit test (`t_extract_absorption_refuses`)
to the M1 harness. Cheap, closes both the hang and the overclaimed theorem.

### ADV-03 — `hypot` in entry/exit penalties is not GPU-reproducible — **MED**

`entry_pen`/`exit_pen` = `CENTROID_K · hypot(dx, dy)` (search.rs:158-161). The design pins these
semantics (§4.1) but never says WHERE they are computed. dave-gpu's own contract documents that
libm `hypot` bits are not reproducible in WGSL (gpu/lib.rs:70-75 — the reason `path_length_sum`
is CPU-only on every backend). A WGSL `sqrt(dx*dx+dy*dy)` is neither `hypot` nor guaranteed
correctly rounded for f64.

*Required amendment (M1, spec change):* `GroupSpec` grows `entry_pen: Vec<f64>` and
`exit_pen: Vec<f64>` — computed CPU-side with the exact search.rs expression, uploaded; kernels
only ever ADD them. This also pins CpuWave≡GpuWave≡geodesic penalty bits for free.

### ADV-04 — u16 `counts` wrap semantics unpinned — **MED**

The via factor uses `counts[i] + counts[j]` as u16 arithmetic (search.rs:281): stamped counts
saturate at 65535 (`saturating_add`, ctx.rs:225), but the SUM wraps in release Rust
(65535+65535 → 65534). A WGSL kernel doing u32 adds will NOT wrap at 2¹⁶. Same class of hole the
FMA-contraction lore exists for: an unstated integer-semantics divergence.

*Required amendment (M1):* pin "u16 wrapping sum, then widen" in the WaveBackend contract; add
counts ≥ 32768 vectors to the adversarial harness (the design's current vector list has
`pres = PRES_MAX` but nothing near the u16 boundary).

### ADV-05 — scan list-equality vs collinear merge: the design contradicts itself — **HIGH**

§6.2 promises: conflict output "in canonical order … **list equality with `ctx::conflicts` is
then exact and testable**" and M1's `t_scan_matches_ctx_conflicts` gates it. §5.3 then feeds the
scan **merged** runs, admitting report points move to run midpoints. These cannot both hold:
`ctx::conflicts` emits one record per violating **unit-step pair** with `at` = unit-step midpoints
(ctx.rs:354-362); a merged scan emits one record per merged pair with different points and
10-30× lower multiplicity. As written, the M1 gate test FAILS by construction.

And the difference is not "pricing-only, allowed" as §5.3 claims — it is measured-load-bearing:

- **Placement**: `bump_hist` disks are r=4 cells around `at_a`/`at_b`; negotiate.rs:260-265
  records (measured, twin + fanout2l) that bumps must land on each offender's own violating
  copper — a midpoint disk that misses the war zone stalls convergence. A 200-cell merged run's
  midpoint can be 100 cells from the violation.
- **Mass**: today a parallel overlap of L cells produces ~L conflict records ⇒ ~L dual bumps per
  iteration; merged it produces 1. The T8 schedule's constants (ETA0 = 0.35, 0.125 disk factor,
  STALL_RESTART_ITERS = 12 — all sweep-measured, negotiate.rs:87-99) were tuned against unit-step
  multiplicity. Dividing subgradient mass by 10-30× silently is a convergence experiment, not an
  optimization, and it lands straight on the R3 iteration gate.

*Required amendment (M1+M2, restores all three properties at once):* GPU scan runs broad+narrow
on MERGED segments to find violating merged **pairs** (cheap, and verdict-complete by the proven
merge lemma); each violating merged pair is then **expanded CPU-side into unit-step records**
using the existing exact predicates on only those pairs' unit steps (O(violating pairs × run
length) — thousands of predicate calls, µs-ms, vs millions saved in the broad phase). Result is
exactly `ctx::conflicts`' record list: list equality restored, bump placement restored, dual mass
restored, `t_scan_matches_ctx_conflicts` meaningful again. The merged SoA remains the GPU
currency; the CPU expansion is the reporting adapter.

### ADV-06 — per-victim `lambda_detour` overlays cannot ride shared cost buffers — **MED**

`enable_diversification` applies a ±DETOUR_BUMP overlay to ONE victim's old corridor, prices that
victim's search, then reverts (negotiate.rs:325-338, 403-405). It is a **per-net** cost overlay.
The wave engine's `orth/diag/via_base` buffers are **global per sub-wave** (§4.1/§4.3). Batching a
diversified victim with peers means either (a) everyone sees its detour bump (wrong: peers get
repelled from a corridor that is not theirs to avoid) or (b) the bump is dropped (wrong: §7's
claim that "the flag's homotopy-class forcing survives unchanged" becomes false). §4.3.5's
"rides the same dirty-span path" is hand-waving over a real per-net-vs-global type error.

*Required amendment (M2):* any victim with an active detour overlay routes in a **singleton
sub-wave** (deterministic: it is a pure function of `rip_count`), with its overlay applied to the
duals for that dispatch and reverted after — exactly the sequential semantics, at a cost of one
extra sub-wave every DIVERSIFY_EVERY-th rip of a thrashing net. (Alternative: per-slot sparse
overlay buffers in the kernel — more machinery for no additional fidelity; not recommended.)

### ADV-07 — batched rip semantics is a third algorithm, not textbook Jacobi — **LOW**

Sequential negotiate rips ONE victim at a time (negotiate.rs:339): victim k sees earlier victims'
NEW claims AND later victims' OLD claims. The design's step 6 rips ALL of sub-wave Wj before
routing (§5.1), so Wj members see neither each other's old nor new claims — vacated corridors are
invisible, which is MORE collision-prone than classic PathFinder-Jacobi (where present costs
include everyone's standing occupation). Sub-wave colouring only separates pairs that conflicted
THIS round; two non-conflicting victims can both dive into a third's freshly vacated corridor.
This is forced by the shared-cost-buffer architecture (keeping peers stamped would price each
victim's own claims — worse), so it is a coherent choice — but §5.2's convergence argument cites
PathFinder literature for a variant that is strictly more aggressive than PathFinder.
*Amendment:* none structural; re-scope §5.2's claim honestly, keep the R3 gate hard, and note
that `batch_max = 1` reproduces the sequential visitation *order* but NOT the sequential claim
visibility (a victim alone in a sub-wave still routes against all-other-victims-ripped
duals — the escape hatch is weaker than advertised; if a board regresses, the true escape is
`wave: None` for that board, which should be stated).

### ADV-08 — rayon rgrid build "bit-identical by construction" is under-specified — **LOW**

The claim (§8) is only true cell-major. The actual build is **obstacle-major** with `merge()`
scatters (rgrid.rs:443-459) — parallelizing THAT races. `merge` is order-independent as a final
value (OPEN/owner/HARD absorption — verified), so a per-cell fold over "obstacles influencing
this cell" is sound, but naïve cell-major is O(cells × obstacles) ≈ 3.6M × 10⁴ point-in-polygon
tests at Virgo — prohibitive. The amendment needs the missing ingredient stated: **a
deterministic obstacle tile index** (bin obstacle windows to tiles first, then par_iter cells
folding their tile's obstacle list in fixed index order). Also: gate the parallel build on
`wave.is_some()` so the flag-off single-threaded doctrine (router lib.rs:20) stays literally
intact rather than "amended".

### ADV-09 — WGSL f64 feature surface (min, workgroup storage) unprobed — **LOW**

naga's SHADER_F64 support is real but thin: f64 `min()` builtin and f64 workgroup arrays are not
exercised anywhere in the shipped kernels (gpu.rs SHADER uses only mul/add). If either is
missing/broken in naga, the relax kernel's shape changes (comparison-select instead of `min` —
bit-identical without NaNs; register-tiled row sweeps instead of shared-memory tiles — licensed
by the fixpoint theorem). *Amendment:* M1 day-1 probe items, pre-registered fallbacks as above.

---

## 2. Untouchable contamination (mandate 2)

### ADV-10 — acceptance-adjacent scans are wider than "the accepting scan" — **HIGH**

The belt (§6.4) covers the scan that flips `clean = true`. But `negotiate` contains a SECOND
class of accept-deciding scans the design leaves ambiguous: the **cleanup-pass trial scans**
(negotiate.rs:461-463) — on an already-clean board, `ctx.conflicts(trial).is_empty()` LICENSES
replacing a net's copper. §5.3 batches cleanup candidate *generation* and says "the accept loop
stays sequential CPU", but never pins whether the trial's conflict scan may ride
`WaveBackend::conflict_scan`.

*Failing scenario if it does:* a u128-limb bug (R5) returns a false empty; an illegal cleanup
swap is accepted on a clean board; the later simplify belt check (negotiate.rs:488-495, CPU)
detects a conflict and falls back to `raw_copper` — **which contains the bad swap** — while
`clean` remains true. The router then emits conflicted copper under a clean claim. dave-verify
still catches it on the re-parsed file (the outer honesty law holds — this can never fake a
GREEN), but the router's own contract "conflicts() empty ⟺ clean" (ctx.rs:5-8) is silently
broken, and the failure is a confusing verifier-vs-router divergence instead of an honest
refusal.

*Required amendment (M2, one sentence of spec):* every scan whose emptiness licenses a copper
mutation — the cleanup trial scan, the simplify belt (already CPU), `viaopt::refine`'s gates
(already CPU, untouched) — is pinned to CPU `ctx::conflicts` (or the bit-equal multicore twin).
`WaveBackend::conflict_scan` is licensed for steering only: dual bumps, victim selection,
best-so-far tracking, and the pre-belt clean *hint*.

### ADV-11 — GPU-derived conflict counts steer the best-so-far snapshot — **MED** (accepted risk, must be recorded)

`best` is selected by `conflicts.len()` (negotiate.rs:238-240). Under the wave design that count
comes from the backend scan on non-accepting iterations. A wrong GPU count can select a WORSE
snapshot for the honest-incompletion exit. `final_overuse` is recomputed CPU-side at exit
(negotiate.rs:497 overwrites the snapshot count — verified), so the *reported number* is exact;
only the *choice of emitted best-so-far geometry* is GPU-influenced. This is steering by the
design's own taxonomy and acceptable — but §6.4 should say so explicitly, and G3's shadow audit
must include boards that exit UNDECIDED (the current G3 text runs "across the full bench", all of
whose boards exit clean — the audit would never see the best-so-far path).
*Amendment (M3):* add capped-iteration runs (e.g. `--max-iters 8`) to the G3 shadow matrix.

### ADV-12 — M4's "master-mode pricing through route_batch" endangers the certified bound — **MED**

`--master` produces **certified lower bounds** (BnP; AUDIT-BASELINE, `master_bound_nm` — "never
a raw z_RMP", router lib.rs:154-157). The pricing path's soundness leans on the inner search
being the exact argmin over the FULL graph ("the fresh column is the exact pricing argmin
whenever the search ran uncapped", negotiate.rs:352-356; the lift runs "to exhaustion",
lift.rs:41-44). The wave engine's argmin is over a **window**. Wiring `grid_column` through
`route_batch` with bbox+margin windows can miss a cheaper column outside the window ⇒ the
master's exclusion fold / rc floor overclaims ⇒ **the bound direction breaks** — that is
untouchable-adjacent contamination, reached not through a float but through a silently shrunk
search space.

*Required amendment (M4 scope condition):* master-mode pricing through the wave engine is
licensed only with **full-board windows** (sweeps to fixpoint = value-exact vs Dijkstra, proven
above) — never bbox windows; `lift.rs` stays CPU unconditionally (it already is in the design);
if full-board slots don't fit the arena for the board, master pricing stays on the CPU path for
that board (deterministic, config-derived). Absent this condition, drop the M4 item.

### ADV-13 — window-clipped failures would be reported as static disconnection — **HIGH** (honest-refusal law)

`route_batch` returning `None` "mirror[s] geodesic's contract" (§3.1) and negotiate treats `None`
as **static** unroutability: "Congestion never blocks (prices are soft) ⇒ static"
(negotiate.rs:399-401), landing the net in `failed_nets`, documented as "no legal path at zero
congestion (static)" (negotiate.rs:70-71) and surfacing as NetOpen with that story. That
inference is valid for a full-graph search. It is FALSE for a windowed search: a net whose only
legal route detours beyond bbox+48 cells (escape25-class endgames detour much further — that
board's entire fix history is about wide forced detours) would be reported as statically
unroutable when it is merely window-clipped. That is a fabricated refusal reason — a direct
violation of the honest-refusal law, and it poisons the route-or-certify story (untouchable 1)
because "failed net + no certificate" with a false "static" label is exactly the "unexplained
unrouted net" the law forbids.

*Required amendment (M2, spec surface):* a windowed search may never declare failure. Pin a
deterministic escalation ladder in `WaveConfig`: window miss ⇒ margin ×4 retry ⇒ full-board slot
(arena permitting) ⇒ CPU `geodesic` (full graph) — only the full-graph search may return the
`None` that means static. Count escalations in `NegotiationStats` (honesty ledger). This also
covers the diversification interaction (a detour bump exists precisely to push the net OUT of
its old corridor — possibly out of its own window).

---

## 3. Homotopy / T3.1 (mandate 3)

Ruling checked against code, and it **holds**, with one mechanical caveat already filed:

- Production negotiation search is word-free — confirmed (search.rs has no word state; words
  enter only via `enable_lift` pricing, lift.rs:1-102, and `crossings_of` post-hoc
  classification, spine.rs:299).
- T3.1 budgets are enforced at their enumeration sites and only there — confirmed
  (`BudgetAccumulator` words.rs:238-298 with the bit-identical prefix-sum pin at 281-284;
  lift.rs §Prunes). The wave engine adds no new enumeration needing a budget, so **the theorem's
  hypotheses are unchanged**: the sweep enumerates exactly as many homotopy classes as heap-A*
  does — zero — and the finiteness budget continues to govern the only machinery that does
  enumerate (lift/pricing, CPU, byte-identical).
- The w5 fix-r1 ruling (path searches must not carry word-transient kills — words.rs:210,
  refutation test at 426) is correctly invoked: it makes a word-free lattice search the licensed
  cheap engine, so there is nothing the GPU search "forgot".
- The one production class-forcing mechanism — `enable_diversification`'s detour bump — is
  preserved **only if ADV-06's singleton-sub-wave amendment lands**; as drafted, §7.1(ii)'s
  "prices identically" is false. With ADV-06, §7 stands in full.
- Flag-on tie-geometry differences (sweep vs heap) can change WHICH class the argmin lands in on
  equal-cost boards. That changes routes, not theorems; it is inside the design's honest
  flag-on/flag-off scope (§4.2 note) and the committed-hash discipline covers it.

No finding beyond ADV-06's dependency. **T3.1 and untouchable 2 are not weakened by this
design.**

---

## 4. Speedup honesty — the Amdahl redo (mandate 4)

Recomputed from BENCH.md:14-33 and EXPANSION.md:1652-1671 (not from the design's own §10).

### 4.1 Bench scale: the denominators are mixed

Committed numbers, fanout2l, seed 42: **bench wall 26 115 ms** (BENCH.md:14) = parse + route +
verify + emit; **route() wall 22 739 ms**, of which negotiate 21 906, space+rgrid 120, gk 354,
lb 358 (EXPANSION.md:1656). So:

- Inside route(), non-negotiate fixed ≈ 833 ms.
- **Outside route(): 26 115 − 22 739 = 3 376 ms** of parse/verify/emit the design accelerates
  not at all and never mentions.

M2's claim "fanout2l ≈ 26.1 s → 2.5-4 s, ≈ 7-10×" is arithmetically impossible against the bench
wall: with negotiate at literally zero, the floor is ≈ 4.2 s ⇒ **max 6.2×**. The honest
statement: ~10-15× on route() wall (22.7 → 1.5-2.3 s is credible), **~4-6× on the bench wall**
until verify/emit/parse are also attacked. Since [[Wave6/BRIEF]]'s mission is end-to-end
("print it and it works"), the bench wall is the denominator that counts, and M-B0 must define it
that way.

### 4.2 Virgo scale: three unmodeled CPU terms, two of them dominant

The design's Virgo model (§10 M4): ~400 iters × [wave 60-150 ms + rebuild 3 + scan 10 + CPU
bookkeeping 30-80 ms] ≈ 45-100 s ⇒ "100-400× modelled". Re-derivation finds the bookkeeping term
badly underestimated and two whole phases missing:

1. **`realize_all` is O(all-nets route length) EVERY iteration** (negotiate.rs:229 rebuilds every
   net's NetCopper, not just victims'). Virgo: ~1517 nets × ~1-3 k lattice steps ≈ 1.5-4.5 M
   windows/iteration ≈ **60-150 ms/iteration ⇒ 24-60 s over 400 iterations** — alone consuming
   the entire 45-100 s budget. §11.5 waves at this ("realize/stamp … at ~50×") with 30-80 ms
   numbers; the arithmetic says it is co-dominant at ~1×, not a distant ceiling.
   *Amendment (M2): incremental per-net realize cache (memoize NetCopper, invalidate on rip) —
   pure-function memoization, deterministic by construction, also needed for the "upload only
   changed nets' segments" claim in §6.3 which silently assumes it.*
2. **String-pull simplify is O(chords × ALL foreign segments) with a LINEAR scan.**
   `chord_clear_of_nets` iterates every other net's every seg/via per chord test (ctx.rs:449-486,
   bbox-reject per item). Virgo: ~0.5 M foreign segs ⇒ ~2-10 ms per chord test; bisection does
   tens-to-hundreds of tests per net; × 1517 nets ⇒ **minutes to tens of minutes**, in a phase
   the design explicitly does not touch (§3.3) and never budgets. At bench scale this hides
   inside negotiate's wall; at Virgo it IS the wall.
   *Amendment (M4): bucket-index the committed copper for chord tests (reuse the 1 mm scan
   buckets — deterministic, verdict-identical: the predicates decide, the index only prunes), or
   route chord candidate checks through the same broad-phase machinery as the scan. Measured
   gate in M-B0.*
3. **dave-verify + emit + ingest at Virgo scale** — unmodeled entirely. The verifier is the same
   exact quadratic-with-buckets scan class, single-threaded CPU, plus connectivity; expect
   1-60 s-class at 0.5 M segments. It is the final authority and must stay CPU-exact and
   independent — but it belongs in the denominator and in M-B0.
   *Amendment: deterministic multicore verify twin (fixed chunking + ordered merge — the same
   construction as M1's CPU scan twin, bit-identical by construction) as a W6-BENCH/W6-FABREADY
   coordination item; [[Wave6/CAP-FABREADY]]'s stage-6 gate should measure it.*

**Redone Virgo end-to-end estimate, unamended design:** 45-100 s (wave) + 24-60 s (realize_all) +
minutes-class (simplify) + verify/emit ⇒ **≈ 5-30 min ⇒ ≈ 10-40×** vs the 2-8 h CPU model — not
100-400×. **With amendments 1-3:** wave 45-100 s + realize ~2-5 s + simplify ~10-30 s + parallel
verify ~5-15 s ⇒ **≈ 1.5-3 min ⇒ ≈ 40-120×**. The ≥ 20× M4 gate survives comfortably either
way; the "order-of-100× expected" quote to Dave is defensible only WITH the amendments, and
should be stated as conditional on them.

### 4.3 Sweep-convergence and dispatch-sync attacks

- **Rounds-to-converge:** the 15-60 figure is defensible only with directional line sweeps
  (which the fixpoint theorem licenses — its genuinely strongest asset); pure Jacobi would need
  ~window-diameter rounds (thousands). The design implies this (§2a "free to use whatever sweep
  pattern is fastest") but M1's exit gate should pin it: measure rounds-to-converge with the
  production sweep pattern, not Jacobi.
- **Convergence-check readback sync is unmodeled:** a map_async+poll round trip on Windows costs
  ~0.1-1 ms; at R ≈ 40 checks × 2-4 sub-waves that is 8-160 ms/iteration of pure sync — at bench
  scale it EXCEEDS the claimed 8 ms/wave. *Amendment (M1): dispatch K rounds per convergence
  check (K ≈ 8-16, config; over-running rounds is bit-free by the fixpoint theorem — this is
  exactly what schedule independence buys and the design forgot to spend it).* §9's
  0.8 ms/iteration dispatch estimate counts encoder overhead only, not sync.
- **Memory-bandwidth model:** ~50 B/node/round is achievable only with tile reuse (naive
  neighbor reads are 130-180 B); with ADV-09's workgroup-f64 uncertainty, the pre-registered
  fallback (row-per-thread register tiling) should be the M1-measured variant, not an
  afterthought. The 700 GB/s effective number is optimistic for 3090 (936 peak, ~750-800
  realistic large-stride); use 600 GB/s in models. Effect: full-board round 2.6 → 3.0 ms —
  absorbed by the gates, noted for honesty.
- **Iteration inflation:** ADV-05's amendment (restored bump mass/placement) is what makes the
  ≤ 1.5× R3 gate plausibly passable; without it the gate is likely to fail and be misread as
  "Jacobi doesn't converge" when the actual cause is starved duals.

---

## 5. Engineering reality: Windows + wgpu + 24 GB (mandate 5)

### ADV-14 — the 18.5 GB arena cannot be one buffer; packing must be shard-aware — **HIGH**

`max_storage_buffer_binding_size` is a **u32** in wgpu (≤ 4 GiB−1), and NVIDIA Vulkan's
`maxStorageBufferRange` is 4 GB: the dist arena must shard into ≥ 5 buffers, and a net's window
must live inside one shard (or the kernel pays split indexing). Batch packing therefore has a
shard structure — and packing is result-determining (§8's own R11 doctrine). The design's
"first-fit until the arena is full" is under-specified the moment shards exist.
*Required amendment (M1, spec): `WaveConfig` gains `arena_shards: u32` (default 8) ×
`shard_nodes: u64`; packing = sorted victims, first-fit per shard in shard order; CpuWave
implements the identical packing arithmetic. R8's "per-layer splits" line should be re-scoped to
this.* Also note: `via_base` at 2 307 MB exceeds even raised binding limits on some stacks —
split per class-direction (8 × 288 MB) and bind per dispatch.

### ADV-15 — WDDM residency: 21.3 GB of 24 GB will demote — **MED**

Windows reserves VRAM (DWM, browser, anything on the desktop eats 1-2 GB); Vulkan allocations
past ~90% of the budget get silently demoted to host-visible memory — bits identical,
**bandwidth ÷ ~30**, destroying the model precisely when it matters (full-board Virgo slots).
The default `arena_nodes = 1e9` (16 GB) + 5.3 GB fixed asks for 21.3 GB.
*Required amendment: default `arena_nodes = 6e8` (9.6 GB arena, ~15 GB total — safe on a used
desktop), and make the config-determinism consequence LOUD in the doc: because packing is
result-determining, raising `arena_nodes` later re-baselines every flag-on hash. Choose once,
deliberately, at M2 — not adaptively ever (the design's own R11 rule, which is correct and must
survive the temptation).* Full-board 27-slot packing drops to ~10 slots at the safe default —
covered by batch-width analysis (§8's own math shows windowed victims, not full-board slots, are
the common case).

### ADV-16 — residual engineering notes — **LOW**

- TDR: fine once ADV-02 (extraction hang) and the K-round blocks land; keep per-submit work
  ≤ ~100 ms.
- `SHADER_INT64`: correctly scoped as optimization-only; the 32-bit limb path as portable truth
  is right. Keep the fuzz corpus's boundary-equality vectors (`4d² = req²` legal) — verified
  present in the plan.
- Driver canary (R10/G2/G3 daily-double): good; add "pin driver version in CI artifacts + G2 on
  two driver versions before M4 sign-off".
- GK batching under xtalk: `run_gk` recomputes the field per net from already-stamped claims
  (transport.rs:316-322) — batched GK under `xtalk: Some` is NOT semantics-identical. Scope:
  batch GK only when `xtalk.is_none()` (all committed boards), sequential otherwise.
- `MAX_NODES` raise: thread the wave-gated cap through `build_grid` without touching the
  flag-off value (rgrid.rs:290 stays 8 M when `wave: None`) — the design says this; the
  engineering note is that `build_grid`'s signature change must not perturb flag-off codegen
  assumptions in the hash gate (it won't — G1 is the proof obligation, listed).

---

## 6. Consolidated amendment list

| id | severity | one-line amendment | milestone |
|---|---|---|---|
| ADV-01 | HIGH | no INF in kernels: reached-bitmask init; float-controls query as extra belt | M1 |
| ADV-02 | HIGH | strict-decrease extraction + step budget + honest per-net refusal; absorption test | M1 |
| ADV-03 | MED | entry/exit penalties CPU-computed (`hypot`), uploaded in `GroupSpec` | M1 |
| ADV-04 | MED | pin u16 wrapping-sum semantics; counts ≥ 32768 fuzz vectors | M1 |
| ADV-05 | HIGH | merged-pair GPU scan + CPU expansion to unit-step records (restores list equality, bump placement, dual mass) | M1/M2 |
| ADV-06 | MED | diversified victims route in singleton sub-waves | M2 |
| ADV-07 | LOW | re-scope §5.2 convergence claim; document `batch_max=1` ≠ sequential semantics; per-board escape is `wave: None` | M2 doc |
| ADV-08 | LOW | rayon build via deterministic obstacle tile index, cell-major, wave-gated | M2 |
| ADV-09 | LOW | M1 day-1 naga probes (f64 min, workgroup f64); register-tiling fallback pre-registered | M1 |
| ADV-10 | HIGH | pin ALL accept-deciding scans (cleanup trials) to CPU `ctx::conflicts`; backend scan = steering only | M2 |
| ADV-11 | MED | G3 shadow audit includes capped-iteration (UNDECIDED-exit) runs | M3 |
| ADV-12 | MED | master pricing via wave only with full-board windows, else CPU; lift stays CPU unconditionally | M4 |
| ADV-13 | HIGH | window-miss escalation ladder (margin ×4 → full board → CPU geodesic); only full-graph search may declare static failure; escalations in stats | M2 |
| — | HIGH | incremental per-net realize cache (kills the 24-60 s/board hidden term) | M2 |
| — | HIGH | bucket-indexed `chord_clear_of_nets` for simplify (kills the minutes-scale Virgo term) | M4 |
| — | MED | deterministic multicore verify twin; M-B0 denominator = full pipeline incl. verify/emit | M4 / W6-BENCH |
| — | MED | K-round dispatch blocks between convergence readbacks | M1 |
| ADV-14 | HIGH | sharded arena config (`arena_shards`), shard-aware deterministic packing; split `via_base` per class-direction | M1 |
| ADV-15 | MED | default `arena_nodes = 6e8`; config-determinism consequence documented loudly | M2 |
| ADV-16 | LOW | GK batch xtalk-scoped; driver-pinned CI; TDR notes | M1-M3 |

Speedup claims to restate in the design after amendment: bench-scale **~4-6× end-to-end / 10-15×
on route()**; Virgo **≥ 20× guaranteed-by-gate, 40-120× expected WITH the realize/simplify/verify
amendments** — retract "100-400× modelled" and the M2 "7-10×" as written.

---

## 7. VERDICT

**SOUND-WITH-AMENDMENTS.**

What is genuinely sound and should be defended in synthesis: the (a)-inside-(b) architecture;
the min-plus fixpoint determinism theorem for the distance field (independently re-proved here,
and it additionally licenses the K-round-block fix for free); the integer-scan licensing argument
and its division-free u128 algebra (verified exact); the CPU-belt + dave-verify containment
(a GPU defect can never fake a GREEN — confirmed against the code); the homotopy ruling
(confirmed against lift/words/spine — hypotheses of T3.1 unchanged); wgpu-over-CUDA with the
pre-registered revisit trigger; the 24 GB arithmetic as arithmetic.

What was broken and is repaired by the amendments: extraction termination (false theorem,
TDR vector), INF-dependence on an unqueried Vulkan guarantee, the scan-contract
self-contradiction and its hidden dual-mass regression, the cleanup-scan licensing gap, the
window-miss honesty violation (the single worst finding — it fabricates refusal reasons), the
diversification overlay type error, and a speedup model that omitted two dominant CPU phases and
mixed its denominators.

**Amended milestone list** (supersedes [[Wave6/GPU-DESIGN]] §10; deltas in bold):

- **M1 — kernels + harness — 12 agent-days** (was 10): + reached-mask semantics, extraction
  budget + absorption test, CPU-side penalties in `GroupSpec`, u16 wrap pin + vectors, sharded
  arena spec, K-round blocks, naga day-1 probes, merged-pair→unit-step reporting adapter (CPU
  side). Exit gates unchanged plus: rounds-to-converge measured with the production sweep
  pattern; zero absorption-refusals on committed grids.
- **M2 — integration behind the flag — 14 agent-days** (was 11): + escalation ladder (ADV-13),
  singleton diversify sub-waves, accept-scan pinning (ADV-10), incremental realize cache,
  GK xtalk scoping, `arena_nodes = 6e8` default, tile-indexed rayon build (wave-gated).
  Exit gates: G1 unchanged; G5 unchanged (≤ 1.5× iterations — now plausibly passable because
  ADV-05 restores dual mass); **new G5b: zero window-miss static-failure reports across the
  bench (every escalation resolves or reaches the CPU full-graph search)**.
- **M3 — determinism proof gates — 6 agent-days** (was 5): G2/G3 unchanged + capped-iteration
  shadow runs (ADV-11) + two-driver-version G2.
- **M4 — gauntlet speed gates — 11 agent-days** (was 8): + bucket-indexed simplify, multicore
  verify twin (with W6-BENCH), master-wiring full-board-window condition (ADV-12), honest
  denominators (M-B0 = parse→route→verify→emit). Speed gates unchanged in form (≥ 10× / ≥ 20×
  by node count) against M-B0 full-pipeline baselines.

**Amended total: ≈ 43 agent-days** (was 34; + ~2 doc/CI glue → 45). Still parallelizable to
~3-4 weeks wall with 2 builders after M1 pins the seam.

---
*Vault links: [[Wave6/GPU-DESIGN]] (the reviewed design) · [[Wave6/BRIEF]] ·
[[Wave6/AUDIT-BASELINE]] · [[Wave6/INDEX]]. Coordination notes: the multicore verify twin and
full-pipeline M-B0 denominator belong to W6-BENCH ([[Wave6/CAP-FABREADY]] stage-6 is the
instrument); ADV-13's escalation stats belong in the honesty ledger schema; nothing here touches
[[Wave6/CAP-DDR]] / [[Wave6/CAP-SI]] interfaces — their composition claims in GPU-DESIGN's
footer survive review unchanged.*
