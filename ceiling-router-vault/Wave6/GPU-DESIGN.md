# W6-GPU — Master design: data-parallel search for dave on the RTX 3090

Status: DESIGN (Wave 6 theory fleet). Author: W6-GPU agent, session `3f721243`, 2026-07-17.
Context: [[BRIEF]] (untouchables §"The four untouchables"), [[AUDIT-BASELINE]], dave repo `C:/Users/Davi/loom/dave`.
Everything below cites real code (`file:line`) read this session. No hand-waving; every determinism claim
has a mechanism, every speedup number has arithmetic.

---

## 0. Executive decision

**The search itself goes data-parallel.** The decision, in one paragraph:

> Build a **windowed, batched, multi-source min-plus sweep engine** ("the wave engine") that replaces
> the per-victim sequential A* of `negotiate.rs` with **PathFinder-batched** parallel reroutes: per
> negotiation iteration, freeze the dual field (λ_hist / λ_detour / pres·counts), rip all victims,
> route them **all at once** on the GPU as independent Jacobi relaxation sweeps over per-net windows,
> re-stamp, dual-update once, repeat. Acceptance stays **exact**: the per-iteration conflict scan
> moves to a **bit-deterministic integer GPU kernel** (integers have no rounding — exactness is free),
> with the *accepting* scan (the one that declares a board clean) and dave-verify always re-run on
> CPU. Homotopy machinery (words/funnel/lift, T3.1) stays CPU-side and is architecturally untouched —
> the wave engine slots in exactly where `search::geodesic` slots in today. Backend: **wgpu-compute**
> (the existing seam), not CUDA. Everything ships behind `RouteConfig::wave: Option<WaveConfig>`
> (default `None` = today's byte-identical pipeline), with a CPU reference implementation (`CpuWave`)
> that is the determinism reference the GPU must match bit-for-bit — the same contract shape
> `dave-gpu` already enforces for `FloatBatch` (gpu/src/lib.rs:34-76).

So of the mandate's options: **(a)+(b) combined** is the design; **(c)** is "GPU integer kernels, yes —
with a CPU final belt"; **(d)** is "the sweep is licensed *because* the current production search is
already word-free; words stay where they live today"; **(e)** closes with a concrete 24 GB budget.

---

## 1. Ground truth — where the wall actually is (measured, cited)

- **The profile fact** (dave-gpu lib.rs:17-22 + EXPANSION.md:1652-1662, RTX 3090 box, seed 42):
  route() wall is the sequential negotiation loop — fanout2l **21 906 ms of 22 739 ms** in
  `negotiate` (413 ripups), crossstorm 18 789/19 257, channel 13 598/14 046. All float-batch
  surfaces (`node_factors`, `scale`, `path_length_sum`) sum to **< 1 % of wall**; the shipped
  FloatBatch GPU kernels *lose* at every size due to per-call PCIe transfers (EXPANSION.md:1664-1671,
  `MIN_N_* = usize::MAX` at gpu/src/gpu.rs:92-93). The recorded path to a real win — "keep buffers
  device-resident across calls" (EXPANSION.md:1717-1722) — is exactly what this design does, at the
  level of the whole search.
- **What the wall is made of** (negotiate.rs:226-407): per iteration — (1) `realize_all` +
  `ctx.conflicts` exact acceptance (ctx.rs:295-438: 1 mm buckets, all-pairs within bucket,
  `dist2_ss/ps/pp` i128 predicates on **per-lattice-step segments** from ctx.rs:247-288); (2) dual
  bumps (`bump_hist`, negotiate.rs:773-808 — tiny); (3) victim selection (deterministic BTree
  algebra — tiny); (4) **sequential rip & reroute**: victims sorted, then one `geodesic` per victim
  (negotiate.rs:318-406), each a heap A* over the full corridor lattice (search.rs:106-316) with a
  per-call `node_factors` sweep of *all* nodes (search.rs:124-134).
- **Search substrate** (rgrid.rs): flat arrays — `blocker: Vec<u32>` owner-class node plane
  (rgrid.rs:65), `edge_blocker: [Vec<u32>; 4]` (rgrid.rs:68), per-class via planes (rgrid.rs:72),
  8-neighbour steps (rgrid.rs:160-190), via steps licensed by `via_step_class` (rgrid.rs:139-155).
  This is **already a GPU-shaped data structure**. Hard cap `MAX_NODES = 8_000_000` (rgrid.rs:290).
- **Determinism law as implemented**: single-threaded, sorted orders, ties by id (router lib.rs:20),
  same-seed byte-identity test (bench/tests/determinism.rs:14-45), GPU==CPU byte-identity gate on the
  full pipeline (`t_pipeline_gpu_on_off_byte_identical`, EXPANSION.md:1712-1716), scoreboard hashes.
- **Scale target** (Virgo, gauntlet #5): 10 copper layers, 1517 nets, ~300×120 mm. At 0.1 mm pitch:
  nx ≈ 3001, ny ≈ 1201 → **3.60 M cells/layer, 36.0 M nodes** — 4.5× over today's `MAX_NODES` cap.
  The GPU design *must* raise that cap and survive the memory (see §8).

Two consequences fall out immediately and shape everything below:

1. **A* cannot be the parallel unit.** A heap-ordered best-first search is a serial dependency chain;
   parallelizing *inside* one A* buys ~nothing and risks the heap-order determinism story. The
   parallel units must be (i) *whole nets* within a negotiation iteration and (ii) *all cells of a
   window* within one relaxation round.
2. **Acceptance is co-dominant at Virgo scale.** 1517 nets × O(100s) of per-step segments ≈ 0.5 M
   segments per scan, scanned every iteration. A GPU search alone leaves an O(seconds/iteration)
   sequential scan as the new wall (Amdahl). The scan must be attacked in the same design — and it
   can be, exactly (§6).

---

## 2. Search algorithm decision — evaluate (a) vs (b), then pick

### (a) GAMER-style wavefront relaxation replacing per-net A*

GAMER's core: replace priority-queue expansion with iterated grid relaxation — each cell repeatedly
takes the min over `neighbour dist + edge cost` until fixpoint; implemented as fixed-order block/row
sweeps so information propagates a whole row per pass. Verdict on dave's substrate: **correct fit for
the inner search**, with one crucial upgrade to the determinism story available here (see §4): with
**double-buffered (Jacobi) relaxation over non-negative edge costs, the converged distance field is
the unique least fixpoint of an exact min-plus system, and is therefore schedule-independent — the
same bits regardless of thread order, tile shape, or even how many extra rounds you run.** That is a
*stronger* determinism property than "fixed-order sweeps": scheduling policy provably cannot change
the result, so we are free to use whatever sweep pattern is fastest, and the bit-compare harness
verifies an invariant that is mathematically forced rather than carefully arranged.

Weakness of (a) alone: a full-board relaxation touches every window cell ~R rounds (R ≈ number of
direction changes the optimal tree needs, measured 15–60 on lattice mazes), where A* touches a
corridor once. Sequentially replacing each A* by a sweep is a *per-search* win only when the GPU's
~30–90× bandwidth advantage beats the ~10–40× work inflation — a 2–5× net win. Not "insane."

### (b) Batched multi-net routing per negotiation iteration (PathFinder semantics)

Today's loop is Gauss-Seidel: victims reroute **sequentially**, each seeing the freshly re-stamped
claims of earlier victims in the same iteration (negotiate.rs:318-406; `scratch.factors` recomputed
from live `ctx.counts` per call, search.rs:124-134). Classic PathFinder is Jacobi: freeze duals,
route all nets against them, update once. Verdict: **this is the parallelism that matters** —
fanout2l averages 6.5 victims/iteration (413 ripups / 64 iters), Virgo-class boards will run
hundreds of victims per early iteration — and it is exactly what the mandate's convergence question
is about. Convergence story in §5.

### The pick: (a) inside (b), windowed

One negotiation iteration becomes: **rip all victims → freeze the dual field → one batched GPU
dispatch routes every victim via Jacobi sweeps over its own window → re-stamp all → exact scan →
dual update**. (a) provides the per-net engine that has no heap and no serial order; (b) provides
the batch width that saturates the 3090. Windows (net bbox + margin) bound the work inflation of (a)
and the memory of (e). Neither alone hits 10×; together the arithmetic reaches it (§10).

---

## 3. Spec surface — exact names, types, and homes

### 3.1 New seam in `dave-gpu` (crates/gpu/src/wave.rs — new file)

```rust
/// W6-GPU: the batched search seam. Peer of `FloatBatch` (lib.rs:34), same
/// doctrine: CPU reference implementation is THE semantics; any accelerated
/// backend must be bit-identical on every method (proven, not assumed).
pub trait WaveBackend: std::fmt::Debug + Send + Sync {
    fn name(&self) -> &'static str;
    /// Upload the immutable board planes once per route(). Err = honest refusal
    /// (VRAM budget, adapter loss) — caller falls back to CpuWave (same bits).
    fn load_board(&mut self, statics: &WaveStatics<'_>) -> Result<(), WaveRefusal>;
    /// Push the round's dual field (full slices; backend diffs internally).
    /// pres_scale/xtalk semantics identical to search.rs:124-134, 244-249.
    fn set_duals(&mut self, hist: &[f32], detour: &[f32], counts: &[u16],
                 pres_scale: f64, xtalk: &[f32]);
    /// Route a batch of nets against the CURRENT duals. Result order = request
    /// order. None = some terminal group unreachable (static), mirroring
    /// geodesic's contract (search.rs:100-102).
    fn route_batch(&mut self, reqs: &[NetRequest]) -> Vec<Option<GridRoute>>;
    /// Exact conflict scan over realized copper (§6). Output canonically
    /// sorted; verdicts are exact-integer, bit-equal to ctx::conflicts.
    fn conflict_scan(&mut self, segs: &SegSoA, vias: &ViaSoA, p: &ScanParams)
        -> Vec<ConflictRec>;
}

pub struct WaveStatics<'a> {           // borrowed views of CorridorGrid fields
    pub pitch_nm: i64, pub origin: (i64, i64), pub nx: u32, pub ny: u32,
    pub n_layers: u32,
    pub blocker: &'a [u32],            // rgrid.rs:65 (OPEN/HARD/net-id)
    pub edge_blocker: [&'a [u32]; 4],  // rgrid.rs:68
    pub via_classes: &'a [ViaClassLite], // span_slots, step_extra_nm, r_nm
    pub via_class_blocker: Vec<&'a [u32]>, // rgrid.rs:72
}

pub struct NetRequest {
    pub net: u32,
    pub window: WindowRect,            // layer-complete bbox + margin, §8
    /// Terminal groups in geodesic's exact shape: entries + centroid (for the
    /// CENTROID_K entry/exit penalty of search.rs:157-163) + radius.
    pub groups: Vec<GroupSpec>,
    pub via_cost_nm: i64,
}
pub struct WindowRect { pub ix0: u32, pub iy0: u32, pub ix1: u32, pub iy1: u32 }
pub struct GroupSpec { pub centroid: (i64, i64), pub entries: Vec<u32 /*NodeId*/> }

pub enum WaveRefusal { NoAdapter, VramBudget { need_bytes: u64, cap_bytes: u64 },
                       DeviceLost(String) }
```

Files:
- `crates/gpu/src/wave.rs` — trait + types above (no wgpu; always compiled).
- `crates/gpu/src/wave_cpu.rs` — `CpuWave`: the scalar reference implementation of the *exact* sweep
  semantics (§4) and the *exact* scan semantics (§6). Forever the determinism reference.
- `crates/gpu/src/wave_gpu.rs` + `crates/gpu/src/wave_wgsl/{costs,sweep,extract,scan}.wgsl` —
  `GpuWave`, `--features gpu` only, `try_new() -> Option` graceful-fallback shape copied from
  gpu.rs:119-171.
- `crates/gpu/src/wide.rs` — 64×64→128 and u128-compare integer helpers shared by `wave_cpu` tests
  and mirrored in `scan.wgsl` (§6.2).

### 3.2 Router integration (crates/router)

```rust
// crates/router/src/lib.rs — RouteConfig gains ONE field (after line 97):
/// W6-GPU wave engine. None (default) = the committed sequential pipeline,
/// bit-identical (the negotiate.rs dispatch below is the only touch point).
pub wave: Option<WaveConfig>,

pub struct WaveConfig {
    pub backend: std::sync::Arc<std::sync::Mutex<dyn dave_gpu::wave::WaveBackend>>,
    /// Deterministic batch partition cap (pure config, never VRAM-adaptive).
    pub batch_max: u32,            // default 256
    pub window_margin_cells: u32,  // default 48
    /// Dist-arena capacity in node-slots — the §8 budget knob. Part of the
    /// result-determining config (same value ⇒ same batches ⇒ same bits).
    pub arena_nodes: u64,          // default 1_000_000_000
    /// Per-iteration scans may run on the backend; the ACCEPTING scan (the one
    /// that flips `clean`) always re-runs ctx::conflicts on CPU. Default true;
    /// false is a bench-only knob for measuring the belt's cost.
    pub cpu_accept_belt: bool,     // default true
}
```

- `crates/router/src/wave.rs` (new): `negotiate_wave(grid, space, ctx, transport, cfg)` — the batched
  loop of §5. `negotiate.rs` gets a 3-line dispatch at the top of `negotiate()` (negotiate.rs:117):
  `if cfg.wave.is_some() { return crate::wave::negotiate_wave(...) }`. **Flag off, `negotiate.rs`
  executes the identical instruction stream it does today** — that plus the untouched default
  (`wave: None` in `Default` at lib.rs:100-117) is the flag-off bit-identity argument, provable by
  the existing bench hash gate (BENCH.md scoreboard, all 21 boards).
- `crates/run/src/main.rs`: `dave route BOARD [--gpu-wave on|off]` (default off). `on` selects
  `GpuWave::try_new()` → fallback `CpuWave` (same bits by the G2 gate, so hardware presence changes
  wall time only — reproducibility across machines is preserved, a property the FloatBatch seam
  already established for its kernels).
- `crates/bench`: a `--wave` leg mirroring the `--gpu` leg (EXPANSION.md:1673-1687) with per-board
  hash capture and an iteration-count column (the §5 convergence gate).

### 3.3 What is *not* touched

`search.rs::geodesic` (still the flag-off engine and the enable_master/pricing engine), `ctx.rs`
(claims, realize, conflicts — `conflicts` gains no changes; the scan SoA is built beside it),
`transport.rs` LB machinery, all of `master`/`lift`/`words`/`plan`/`chain`, all of `verify`. The
four untouchables live in code this design does not modify.

---

## 4. The sweep engine — semantics, cost feed, and the determinism proof

### 4.1 Kernel semantics (identical in CpuWave and GpuWave, pinned by contract)

State per net-slot: `dist: [f64]` double-buffered over the window, `+INF` init except sources.
Per relaxation round, for every window node `i` passable for `net` (rgrid.rs:111-114):

```text
cand_fold (FIXED order, sequential within one thread):
  d = dist_prev[i]
  for k in 0..4:  d = min(d, dist_prev[nb_k] + orth_cost[i])   # edge_passable gate, rgrid.rs:118-121
  for k in 4..8:  d = min(d, dist_prev[nb_k] + diag_cost[i])
  for dn,up:      d = min(d, dist_prev[via_nb] + via_base[c][i_dir])  # c = via_step_class rule inline
  dist_next[i] = d
```

- `orth_cost[i] = pitch·factors[i] (+ pitch·xtalk[i])`, `diag_cost[i] = √2·pitch·factors[i] (+ …)`,
  with `factors` the *exact* `node_factors` expression (gpu/lib.rs:49-60). Via factors mirror the
  f32-add-then-widen pair shape of search.rs:278-281:
  `f_pair[i] = ((1 + f64(hist[i] ⊕f32 hist[j])) + f64(detour[i] ⊕f32 detour[j])) + pres·f64(counts[i]+counts[j])`,
  and `via_base[c][i] = (via_cost_nm + step_extra[c]) · f_pair[i]`.
- **All products live in precompute dispatches; relax kernels are adds and mins only.** This is the
  proven FMA-contraction defense generalized: PKG-F measured the NVIDIA Vulkan driver contracting
  `a*b + c` in one shader expression (667/4096 mismatches) and fixed it with a mul dispatch parking
  the product in a storage buffer before an adds-only dispatch (gpu.rs:12-16, 60-79). The wave
  engine's cost buffers (`orth/diag/via_base`) are produced by exactly that two-dispatch pattern
  once per negotiation iteration; the hot relax kernel contains **no multiply at all** — the
  contraction hazard is structurally absent, not defended per-expression.
- Via class selection replicates rgrid.rs:139-155 verbatim inside the kernel: loop classes in
  catalog order, `covers_slot` both slots, plane entry `∈ {OPEN, net}`, cheapest `step_extra_nm`,
  first-wins tie — then indexes the class's precomputed `via_base` buffer. Same rule as pricing,
  realize, and scan — the no-drift invariant (ctx.rs:243-247) is preserved.

**Sources/sinks** mirror `geodesic` exactly: multi-source init `dist[s] = entry_pen(s)` with
`entry_pen = CENTROID_K·‖pt(s) − centroid‖` (search.rs:157-169, 196-204; pen removed for committed
tree nodes per search.rs:301-310); after convergence the sink is
`argmin over unattached entries of (dist[t] + exit_pen(t))`, ties by node id — the virtual-sink rule
of search.rs:209-224 without the early cutoff (sweeps run to fixpoint; the cutoff was a wall-time
policy, not semantics). Multi-group nets run the same closest-attach loop as search.rs:174-313, one
sweep per attach, driven inside the backend so a batch of nets advances their attach loops in
lockstep dispatches.

**Path extraction** is a *pure function of the converged dist field*: from the chosen sink walk
`v → first u in fixed candidate order with dist[u] + edgecost(u→v) == dist[v] (bit-equal f64)`.
Existence: `dist[v]` at fixpoint was produced by some candidate expression, and re-evaluating the
identical expression yields identical bits. Termination: all edge costs are strictly positive
(`factors ≥ 1`, `pitch ≥ 1` — search.rs:8-10's admissibility argument), so the walk strictly
decreases `dist` and reaches a source. One thread per net-slot (paths are thousands of nodes;
trivial work), downloaded as compact arrays.

### 4.2 The determinism theorem the harness verifies

For non-negative edge costs and ⊤-initialization, every intermediate `dist[i]` is, by induction,
the value of some source→i path evaluated as the **left-to-right f64 fold along that path** (each
relax adds exactly one edge term to a previously-achieved path value). The iterates are monotone
non-increasing and range over the *finite set* of path-fold values, so the fixpoint assigns each
node **the minimum of an exact, order-independent set of f64 values** — min over a set is
bit-well-defined (equal values have equal bits). Hence:

1. **Schedule independence.** Tile shape, workgroup size, round count beyond convergence, Jacobi vs
   any hybrid that only ever applies valid relaxations from previously-achieved values — all reach
   the same fixpoint bits. Convergence detection (a round with zero changes, flagged via `atomicOr`
   on a u32 — OR is idempotent/commutative, so the flag is deterministic) affects wall time only.
2. **CpuWave ≡ GpuWave bit-equality is forced by construction** provided the three pinned
   ingredients match: (i) the cost-buffer expressions (node_factors-contract style, §4.1), (ii) the
   candidate edge set (passability planes — integers), (iii) the extraction tie rule. These are
   precisely what the M1 harness cross-checks, adversarially.
3. **Same-seed reproducibility** holds because batch composition, window computation, victim
   selection, and dual updates are pure functions of routing state and config (§5), and the router
   remains single-threaded on the CPU side.

Note the honest scope: flag-**on** routes are *allowed to differ from flag-off routes* (a sweep's
equal-cost tie geometry differs from heap-A*'s). The laws are same-seed byte-identity and GPU==CPU
— not new==old. Flag-off remains byte-identical to the committed scoreboard; flag-on gets its own
committed hashes (the enable_master/enable_lift precedent, lib.rs:60-76).

### 4.3 How negotiation pricing feeds the cost grid each round (mandate (a) question)

Ownership stays CPU: `λ_hist` + per-cell clocks + stall restarts remain exactly
negotiate.rs:87-99, 243-249, 266-269, 773-808 — the T8 per-coordinate dual-averaging schedule is
measured-tuned and this design does not touch its arithmetic. Per iteration:

1. CPU applies `bump_hist` disks for each conflict (both offenders, r=4 cells) to the authoritative
   `lambda_hist`, advancing per-cell clocks; records dirty rects (the disks — tiny).
2. CPU rips victims (`ctx.unstamp`) and re-stamps after routing (`ctx.stamp`, ctx.rs:194-236);
   `counts` dirty indices are exactly the per-net claim index lists ctx already materializes
   (ctx.rs:224-227) — uploaded as sparse (idx, value) deltas.
3. `set_duals` uploads dirty spans of `hist`/`detour`/`counts` (+ scalar `pres_scale` =
   `PRES0·PRES_RAMP^(iter−1)` capped, negotiate.rs:104-106, 304) — typically < 1 MB/iteration vs
   144 MB full planes.
4. One cost-rebuild dispatch chain (mul pass → add pass, §4.1) refreshes
   `factors/orth/diag/f_pair/via_base` device-side: ~2 GB of traffic ≈ **3 ms** at 700 GB/s — the
   per-iteration price that replaces today's per-*call* `node_factors` sweep (search.rs:124-134).
5. `lambda_detour` diversification bumps (negotiate.rs:325-338, ±DETOUR_BUMP on the old corridor)
   ride the same dirty-span path — the flag's homotopy-class forcing survives unchanged (§7).
6. Crosstalk: `compute_field_ext` (negotiate.rs:314-316) stays CPU per round in M2 (it is not the
   wall); its output uploads as a full `xtalk` plane only when `cfg.xtalk` is Some. GPU port is a
   listed follow-up, not load-bearing.

---

## 5. Batched negotiation — PathFinder semantics and the convergence story (mandate (b))

### 5.1 The restructured loop (`router/src/wave.rs::negotiate_wave`)

```text
1. exact scan (backend; CPU belt when it would accept) → conflicts
2. best/stall/restart bookkeeping        — negotiate.rs:238-250 verbatim
3. T8 dual bumps                          — negotiate.rs:266-269 verbatim
4. victim selection (slack/parity)        — negotiate.rs:275-299 verbatim
5. NEW: conflict-graph colouring of victims (§5.2) → sub-waves W1..Wm
6. for each sub-wave Wj (deterministic order):
     rip all of Wj; snapshot duals (set_duals); route_batch(Wj) on the backend;
     stamp results / record failed_nets   — Jacobi within Wj, Gauss-Seidel across sub-waves
7. loop to 1 until clean or max_iters     — exit paths (best-so-far snapshot, cleanup pass,
                                            simplify, via-opt hook) identical in structure
```

Steps 2–4 are lifted verbatim so the T8 schedule provenance (negotiate.rs:24-36, 87-99 — all
measured constants) is preserved. The *only* semantic change is step 6's claim visibility.

### 5.2 Convergence vs sequential rip-up — the honest analysis

Risk: pure Jacobi lets two victims sharing a corridor re-collide in the same iteration (they no
longer see each other's fresh claims), classically causing corridor-swap oscillation. Four
mitigations, three of which dave already has:

1. **λ_hist accumulates regardless** — both offenders' cells get priced every round
   (negotiate.rs:256-269); history pricing is PathFinder's own oscillation killer and is untouched.
2. **Pair parity alternation** (negotiate.rs:281-299) still breaks symmetric standoffs.
3. **Stall restarts** (STALL_RESTART_ITERS=12, negotiate.rs:243-249) still rescue endgame standoffs.
4. **NEW — sub-wave colouring**: greedy colour the *this-round conflict graph* (nodes = victims,
   edges = conflicting pairs from step 1) in ascending net id; sub-wave k = colour-k victims.
   Victims that just collided with each other are Gauss-Seidel relative to each other (later
   sub-wave sees earlier's claims); everyone else is Jacobi. Deterministic (sorted greedy), and the
   sub-wave count is the conflict-graph chromatic upper bound — 2-4 in practice, so ≥ 25 % of the
   batch width survives even in pathological rounds. `batch_max = 1` degenerates to today's exact
   sequential visitation order — the escape hatch if a board's convergence regresses.

Gate (M2, hard): on the 21-board bench, wave-mode iteration count ≤ **1.5×** sequential per board
and every previously-GREEN board GREEN. Literature and the mitigation stack say ~1.0–1.3× is the
expected range; the gate makes it measured, not assumed. Iteration inflation directly divides the
speedup and is Risk R3.

### 5.3 What else batches for free

- **GK seed round** (transport.rs:7-11): every net routed once at *zero congestion* — costs are
  claim-independent, so batching is **semantics-identical** to the sequential loop, not merely
  acceptable. fanout2l gk: 354 ms → ~40 ms; Virgo gk: est. minutes → seconds.
- **Cleanup pass** (negotiate.rs:424-471): candidate *generation* (two geodesics per net at frozen
  fields) batches into two waves; the accept loop stays sequential CPU. Bonus CPU fix shipped with
  it: the per-candidate trial today re-realizes and re-scans the **whole board**
  (negotiate.rs:461-463); a one-vs-all scan (candidate's copper vs the rest) is verdict-identical —
  on a clean board a change to net X can only create conflicts involving X — and O(board)→O(net).
  At Virgo scale this alone removes an O(nets × full-scan) ≈ minutes-scale term.
- **Collinear-run merge before scanning** (feeds §6): consecutive collinear equal-width lattice
  steps merge into one segment; the union of their stadium shapes *is* the merged stadium, so every
  pairwise `closer_than` verdict is preserved exactly, while segment count drops 10–30×. (Conflict
  *report points* move from unit-step midpoints to run midpoints — pricing-only per
  ctx.rs:73-79, allowed flag-on, deterministic.)

### 5.4 enable_master / pricing interplay (honest scope)

`plan_route` canonical legs (negotiate.rs:568-674) are search-free CPU and stay put. The priced
column path (`pricing::grid_column`, negotiate.rs:349-389) calls the plain engine internally; in
M2 the wave path covers `enable_master=false` (the default and gauntlet configuration), with
master-mode victims routed through the existing CPU path unchanged. Wiring `grid_column`'s inner
search through `route_batch` is M4 scope, gated on a fresh profile showing master-mode walls.

---

## 6. Exact conflict scanning on GPU (mandate (c)) — decision: GPU kernels *and* a CPU belt

### 6.1 Licensing argument

The law is "exact i128 legality — **floats never decide**" ([[BRIEF]]). GPU *integer* arithmetic is
exact: no rounding modes, no FMA, no libm — a WGSL `u32/u64` add/mul/compare is the same function as
Rust's. The existing PKG-F float-only license (gpu/lib.rs:1-11) was scoped to floats because floats
are where GPU divergence lives; extending the license to **integer kernels with per-kernel CPU
bit-equality gates** widens the seam without touching the law: verdicts stay exact-integer, and the
belt (§6.4) means a GPU defect can waste time but never fake a clean board.

### 6.2 Kernel design (wave_wgsl/scan.wgsl + gpu/src/wide.rs)

Mirrors ctx.rs:295-438 stage for stage:

- **Inputs (SoA, device-resident per iteration)**: `SegSoA { net: u32, layer: u32, ax,ay,bx,by: i64,
  w_nm: i64 }` after collinear-run merge (§5.3); `ViaSoA { net, class, x, y: i64 }`; per-net widths;
  via-class table. Board coords are ≤ 3·10⁸ nm, comfortably inside `dist2_ps`'s proven 2^30 domain
  (ceiling-core exact.rs:283-289).
- **Broad phase**: the same 1 mm bucket keying as ctx.rs:296-325, built as count → exclusive
  prefix-sum (Blelloch over integers — exact, schedule-independent) → scatter *ordered by
  (bucket, net, seg-index)*. Deterministic layout by construction.
- **Narrow phase**, one thread per candidate pair, replicating the exact predicates
  **division-free**: the CPU computes `d² = dist2_ss` (min-of-four floored point–segment rationals +
  intersection ⇒ 0, exact.rs:306-317) then `closer_than: 4·d² < req²` (ctx.rs:503-507). GPU form:
  intersection test in i64/i128 cross-product signs; per endpoint–segment candidate, interior case
  compares `cross²` (≤ 2^126 — u128) against `len2·(⌊(req²−1)/4⌋+1)` (≤ 2^105 — u128), which is
  exactly `4·⌊cross²/len2⌋ < req²` by integer algebra (q ≤ t ⟺ c² < l·(t+1)); endpoint case is a
  plain i128 compare. u128 ops emulate via 32-bit limbs (mul: 4 muls + adds; compare: lexicographic)
  in a WGSL library mirrored line-for-line by `gpu/src/wide.rs`, fuzzed against Rust `i128`/`u128`
  (10⁷ random + boundary-equality vectors, including exact `4d² = req²` legal-equality cases —
  tightchannel's on-purpose boundary, rgrid.rs:14-17). `SHADER_INT64` (available in wgpu 24) is a
  measured *optimization* for the low limbs, not a dependency — the 32-bit path is the portable
  truth.
- **Output**: per-pair verdict bits → prefix-sum compaction → `ConflictRec { net_a, net_b, kind,
  at_a, at_b, layer }` in canonical order; CPU re-sorts by the same key it uses today
  (BTreeSet-of-pairs order) — list equality with `ctx::conflicts` is then exact and testable.

Verdicts are booleans over exact integers: "bit-deterministic" here means **set-identical conflict
lists after canonical sort**, which the M1/M3 gates pin against `ctx::conflicts` on every committed
board and under fuzz.

### 6.3 Why not CPU multicore instead?

Deterministic multicore CPU scanning (fixed chunking, ordered merge) is sound and is in fact **M1's
first deliverable** (a rayon-chunked `conflicts` twin with ordered concatenation — bit-identical by
construction, ~8× on this box's cores). But the honest arithmetic at Virgo scale: ~0.5 M merged
segments, ~10–40 M narrow pairs × ~100 ns exact-predicate CPU cost ≈ 1–4 s sequential, ~0.2–0.5 s
at 8 cores, **every iteration × 300–600 iterations** — still minutes, still the post-search wall.
The GPU kernel's ~1.2 G int-ops at ~10 TIOP/s effective lands at **≈ 5–15 ms/iteration** including
transfers (SoA upload ~20 MB/iteration amortized by uploading only changed nets' segments).
Decision: ship both — multicore CPU twin as the belt/fallback and small-board path, GPU kernel as
the at-scale path. Threshold between them: pure wall-time policy, cannot change verdicts (both are
bit-equal to `ctx::conflicts`), mirroring the MIN_N precedent (gpu.rs:82-93).

### 6.4 The belt (untouchable compliance)

- Any scan whose result would flip `clean = true` re-runs `ctx::conflicts` on CPU
  (`cpu_accept_belt`, default on — one scan per board, amortized cost ~0).
- dave-verify remains the only authority: GREEN is measured on the **re-parsed emitted file**, CPU,
  exact, independent (BENCH.md:5, router lib.rs:16-19). A wrong GPU scan can cost iterations, not
  correctness — honest refusal is structurally preserved.

---

## 7. Homotopy machinery under the GPU search (mandate (d))

Facts from code, then the ruling:

- The **production negotiation search is word-free today**: `geodesic` carries no word state; the
  lifted (cell, layer, word) search lives only behind `enable_lift` as a *pricing oracle* for the
  master's branch-and-price (lift.rs:1-102, RouteConfig lib.rs:93-97), and the negotiation's
  homotopy-class steering is the detour-bump diversification flag (negotiate.rs:108-110, 325-338).
- **T3.1 budgets** are enforced where words are enumerated: `BudgetAccumulator` at state generation
  in the lift (words.rs:239-298, lift.rs:53-58) and the tree enumerator in
  `pricing::price_point_caps`; the w5 fix-r1 ruling (words.rs:426-443) *forbids* word-transient
  kills in lattice path searches — so a word-free lattice search is not just permitted, it is the
  only sound cheap option.

**Ruling: the sweep search replaces `geodesic` 1:1 and therefore inherits `geodesic`'s homotopy
posture unchanged.** Specifically:

1. The sweep does **not** enumerate homotopy classes internally, exactly as A* does not. Class
   diversity keeps entering through (i) λ_hist/detour pricing reshaping the argmin across rounds and
   (ii) `enable_diversification`'s corridor bump, which the wave engine prices identically (§4.3.5).
2. **Words get computed where they are computed today**: at spine-crossing time —
   `SpineSet::edge_letters` precomputes per-edge letters at spine build (spine.rs:334-336, seam
   D-M3-06), and `crossings_of(polyline)` (spine.rs:299) derives a route's reduced word CPU-side.
   A wave-produced `GridRoute` is a node polyline like any other; when the master wants its word
   (column census, prefix filters), `crossings_of` supplies it post hoc — exact combinatorics, µs
   per route. Nothing GPU-side ever touches a word.
3. **T3.1 finiteness is untouched**: the budgets live in the lift/pricing enumerators, which remain
   CPU and remain flag-gated; the wave engine neither weakens a `g_pair` bound nor creates a new
   enumeration that would need one. If a future wave-lift is ever wanted, the sound shape is k-best
   *distinct-corridor* sweeps via iterated detour penalties (the diversification mechanism, which is
   already licensed) with CPU word classification of the results — noted as future work, explicitly
   out of W6 scope because `enable_lift` is not the wall (profile §1).
4. The **funnel/T2.1′ plan machinery** (negotiate.rs:152-221, plan.rs) is search-free CPU seeding
   and is unaffected; its `PLAN_SEED_PRES` sequential seeding order is preserved verbatim when
   master mode runs (§5.4).

So the honest answer to "does the sweep respect homotopy-class enumeration?": the sweep is exactly
as homotopy-blind as the shipped production search; homotopy enumeration lives in CPU machinery
that this design leaves byte-identical, and the licensing is the w5 fix-r1 ruling itself — path
searches must not carry word kills, so there is nothing for the GPU search to be missing.

---

## 8. Memory — Virgo on 24 GB (mandate (e))

Virgo model: 300×120 mm, 0.1 mm pitch, 10 layers → nx=3001, ny=1201, cells=3.604 M, **N = 36.04 M
nodes**. (First consequence: `MAX_NODES = 8_000_000` at rgrid.rs:290 refuses this board *today* on
CPU; the wave path raises the cap to a `WaveConfig`-gated 64 M with the honest-refusal message
updated — the cap stays for the flag-off path.)

| resident buffer | type | size |
|---|---|--:|
| `blocker` node plane | u32 × N | 144 MB |
| `edge_blocker` ×4 | u32 × 4N | 577 MB |
| via class planes (C=4) | u32 × C·cells | 58 MB |
| duals: hist, detour f32; counts u16; xtalk f32 | 10 B × N | 505 MB |
| `factors` f64 | 8 B × N | 288 MB |
| `orth_cost`, `diag_cost` f64 | 16 B × N | 577 MB |
| `f_pair` up/down f64 | 16 B × N | 577 MB |
| `via_base` per class, up/down (C=4) | 2C·8 B × N | 2 307 MB |
| scan SoA + buckets + compaction (Virgo-scale) | — | ~300 MB |
| **fixed total** | | **≈ 5.3 GB** |

Remaining ≈ **18.5 GB** is the dist arena: double-buffered f64 = 16 B/node-slot →
**≈ 1.16 G node-slots** (config default `arena_nodes = 1e9`, deliberately below the physical bound).
Batch packing (deterministic: victims in sorted order, first-fit until the arena is full, remainder
= next dispatch group): full-board windows (worst case, e.g. a DDR bus crossing the whole board at
36 M nodes/slot) → **27 concurrent nets**; typical windowed victims (bbox+48 cells margin, ~1–4 M
nodes) → **250–1000 concurrent**. Both regimes keep the 3090 saturated; batch width, not VRAM, is
the binding constraint only when the conflict graph is nearly complete (§5.2 sub-waves). If even one
window exceeds the arena (pitch finer than 0.1 mm on a Virgo-size board): honest refusal
`WaveRefusal::VramBudget` → `CpuWave` continues at identical bits, and the run report says so —
never a silent cap ([[BRIEF]] honesty ledger).

Host-side note: 36 M-node `rgrid::build_grid` is itself minutes-scale sequential (per-cell
point-in-polygon over ~10 k pads, rgrid.rs:415-479); the build is a pure per-cell function, so a
rayon `par_iter` over cells with fixed per-cell obstacle order is **bit-identical by construction**
(each output word is computed by exactly one task from immutable inputs). Scoped into M2; the
single-threaded doctrine (router lib.rs:20) is amended for provably-per-element-pure builds only.

---

## 9. wgpu-compute vs CUDA — decision: **wgpu**, with eyes open

For: (1) the seam, fallback shape, FMA-defense lore, and CI are already wgpu 24 on this exact box
(SHADER_F64 proven, gpu.rs:119-171; f64 add/mul measured IEEE-correct, gpu.rs:12-16); (2) the
kernels this design needs are adds/mins/integer ops + prefix sums — no cooperative launch, no f64
atomics (avoided by design), no libm; (3) `Features::SHADER_INT64` covers the scan's low-limb
optimization; (4) a second toolchain (nvcc/cudarc on Windows) doubles the audit surface of a
bit-determinism-critical component for an estimated 1.2–2× kernel-level headroom (persistent
kernels, warp shuffles) that the arithmetic in §10 does not need to hit the target.

Against (recorded honestly): CUDA would give device-side global sync (fewer dispatch boundaries —
at ~10–20 µs/dispatch × ~40 rounds ≈ 0.8 ms/iteration, negligible vs 3 ms cost rebuild), better
profilers, and guaranteed-fused `fma` if we ever wanted the mul-in-kernel shape. None is
load-bearing. Revisit trigger, pre-committed: if M1 measures sweep throughput < 300 GB/s effective
(vs the ~700 GB/s model) and the loss traces to wgpu dispatch/barrier overhead rather than
occupancy, a CUDA backend behind the same `WaveBackend` trait is the escalation path — the seam is
backend-shaped precisely so this is a swap, not a redesign.

One pre-registered fallback (Risk R1): GA102 f64 ALU is 1/64 rate (~556 GFLOP/s). The relax kernel
is ~20 f64 ops/node/round ≈ 0.72 G ops per full-board round ≈ 1.3 ms — comparable to its 2.6 ms
memory time, fine. If a denser board tips ALU-bound, the pre-registered alternative is an exact
**u64 fixed-point (milli-nm) min-plus currency** for the wave engine only — integer adds are
full-rate and determinism becomes trivial; duals quantize by one pinned pure function. This changes
route choices flag-on (allowed), never legality (acceptance is exact regardless). Not the default
because f64 keeps CpuWave↔geodesic cost-shape parity for quality comparisons.

---

## 10. Phased plan, speed arithmetic, and gates

Baselines: fanout2l 26 115 ms wall / 21 906 ms negotiate / 413 ripups / 64 iters / 962 802 nodes;
crossstorm 31 486 ms; channel 20 044 ms (BENCH.md scoreboard + EXPANSION.md:1652-1658). Virgo CPU
baseline does not exist yet (board doesn't parse until W6-INGEST lands); the model extrapolation —
per-A* cost ∝ nodes (~36×), calls ∝ nets×ripup-rate (~10–27×), scan ∝ segs² in buckets — puts
sequential Virgo at **2–8 hours**; W6-BENCH's M-B0 baseline replaces this estimate with a
measurement before any speed gate is graded.

### M1 — kernels standalone + bit-compare harness (no router changes) — **10 agent-days**

Deliverables: `wave.rs`/`wave_cpu.rs`/`wave_gpu.rs`/`wide.rs` + WGSL; multicore CPU scan twin;
`examples/wave_profile.rs` (per-kernel GB/s, rounds-to-converge histograms on all 21 committed
grids + synthetic 36 M-node Virgo-shaped grids); bit harness:
`t_sweep_gpu_matches_cpu` (dist fields + extracted paths byte-equal, adversarial duals: denormal-ish
λ, `pres = PRES_MAX`, tie-heavy uniform grids), `t_sweep_schedule_invariance` (random tile shapes /
round counts ⇒ identical bits — the §4.2 theorem exercised), `t_scan_matches_ctx_conflicts` (every
committed board + 10⁷ fuzz pairs incl. equality boundaries), `t_wide_u128_vs_rust`.
Exit gate: 0 bit mismatches; sweep ≥ 400 GB/s effective on full-board slots; scan ≤ 20 ms on the
synthetic Virgo SoA. *Expected kernel-level numbers (model)*: full-board Virgo slot ≈ 36 M ×
~50 B/round ≈ 1.8 GB/round → 2.6 ms; ×40 rounds ≈ 104 ms/net solo, amortizing to ≈ 35 ms/net at
32-wide batches (shared static reads).

### M2 — integration behind the flag, flag-off bit-identity — **11 agent-days**

Deliverables: `RouteConfig::wave` + `WaveConfig`; `router/src/wave.rs::negotiate_wave` (§5.1 incl.
sub-wave colouring, GK batch, cleanup batch + one-vs-all trial fix, collinear merge); dirty-span
dual uploads; `--gpu-wave` CLI; bench `--wave` leg; `MAX_NODES` wave-path raise; rayon rgrid build.
Exit gates: **G1** flag-off byte-identity — all 21 scoreboard hashes unchanged (existing bench
gate); **G5** flag-on quality — every previously-GREEN board GREEN, gap% within +2 points,
iterations ≤ 1.5× sequential (the §5.2 convergence gate); wave-mode hashes committed as the new
flag-on baselines. *Expected end-to-end at bench scale*: fanout2l ≈ 26.1 s → **2.5–4 s**
(negotiate 21.9 s → ~0.7–1.5 s: 64 iters × [6.5-victim wave ≈ 8 ms + cost rebuild ≈ 0.3 ms at 1 M
nodes + CPU realize/stamp ~5 ms] + scan-dominated remainder; gk 354 → ~40 ms; fixed CPU ~0.6 s) —
**≈ 7–10×**, honestly bounded by small-board fixed costs, *not yet* the headline.

### M3 — CPU-reference == GPU determinism proof gates — **5 agent-days**

Deliverables: **G2** `t_wave_pipeline_cpu_gpu_byte_identical` — full `route()` + emit with
`CpuWave` vs `GpuWave` (forced), routing JSON + emitted artifact byte-equal on all 21 boards
(pattern: bench/tests/determinism.rs:14-45 + EXPANSION.md:1712-1716); **G3** shadow-audit mode
(`DAVE_WAVE_SHADOW=1`): every iteration's GPU scan diffed against `ctx::conflicts`, run across the
full bench ×3 seeds — zero diffs required; soak: 100 repeated same-seed Virgo-shaped synthetic runs
byte-stable; driver-version recorded in run artifacts. Exit gate: all green twice on consecutive
days (driver-update canary).

### M4 — gauntlet speed gates — **8 agent-days**

Deliverables: master-mode pricing through `route_batch` (§5.4) *if* the W6-BENCH profile shows it
matters; window tuner (margin sweep, measured); per-board wall budgets wired into the bench as
regression gates. Speed gates against M-B0 measured CPU baselines (same seed, same flags):
boards ≥ 5 M nodes: **≥ 10×**; boards ≥ 20 M nodes (Virgo, RDIMM/SODIMM 12-layer): **≥ 20×**
end-to-end, target band 10–50×; bench boards (≤ 1 M nodes): **≥ 3×** and no board slower than
sequential (else the size threshold auto-routes it to the CPU path — wall-time policy, bits
unchanged by G2). *Model for Virgo*: ~400 iterations × [wave ≈ 60–150 ms (windowed batches) +
rebuild 3 ms + scan 10 ms + CPU bookkeeping 30–80 ms] ≈ **45–100 s**, vs 2–8 h modelled CPU —
**≈ 100–400× modelled**, quoted to Dave as "≥ 20× guaranteed-by-gate, order-of-100× expected",
because the model's iteration count at Virgo scale is the honest unknown.

**Total: 34 agent-days** (+ ~2 for doc/CI glue → 36; single agent-equivalent, parallelizable to
~3 weeks wall with 2 builders after M1 defines the seam).

---

## 11. Where the 10–50× target breaks (mandate's honesty clause)

1. **Small boards.** Fixed ~50–100 ms of upload/dispatch floor: mini (80 ms wall) and tightchannel
   (162 ms) see ≤ 1×. Policy: node-count threshold keeps them on the CPU path. The gauntlet's
   2-layer Omega (407 nets, coarse rules) likely lands 2–5×, not 10×.
2. **Endgame tails.** The last conflicts involve 1–2 victims/iteration — batch width 1, speedup
   collapses to per-search sweep-vs-A* (~3–10× windowed). Boards whose iteration histogram is
   tail-dominated (escape25-like standoffs: 37 s wall, most of it endgame) may cap at 5–15×
   end-to-end regardless of batch width.
3. **Convergence regression risk.** If PathFinder-Jacobi inflates iterations beyond 1.5× on some
   board and sub-wave colouring doesn't recover it, that board falls back toward `batch_max=1`
   (sweep-only speedup). The M2 gate makes this visible per board, never silent.
4. **Master/lift-heavy runs.** `--master --max-iters 400` sessions (ecp5-mini BGA) spend wall in
   CPU pricing/BnP that this design does not accelerate until M4's conditional scope; expect the
   *routing* phases to speed up 10×+ while the *optimality* phases hold the wall.
5. **CPU bookkeeping becomes the wall at ~50×.** realize/stamp/unstamp and bucket building are
   O(route length) CPU per iteration; at Virgo scale ≈ 30–80 ms/iteration. Past ~50× these dominate
   (Amdahl); pushing further means moving realize+stamp device-side — out of W6 scope, recorded as
   the next seam.
6. **Boards that refuse.** Finer than 0.1 mm pitch at Virgo size overruns the arena → honest
   UNDECIDED with the pitch hint (rgrid.rs:331-337 pattern), not a slow success.

---

## 12. Risk register

| id | risk | likelihood | impact | mitigation / trigger |
|---|---|---|---|---|
| R1 | GA102 f64 1/64 ALU rate makes relax ALU-bound on dense boards | med | wall only | measured in M1; pre-registered u64 fixed-point currency fallback (§9) |
| R2 | driver FMA-contracts a product we missed | low (structural) | bits | adds/min-only hot kernels; products only in two-dispatch precompute (proven defense, gpu.rs:12-16); M1 adversarial bit harness |
| R3 | Jacobi batch inflates iteration counts | med | wall (divides speedup) | sub-wave colouring, hist/parity/restart stack, `batch_max=1` hatch, hard M2 gate ≤ 1.5× |
| R4 | VRAM overflow (windows > arena) | med at >Virgo scale | availability | deterministic arena config + `WaveRefusal` → CpuWave at identical bits + honest note; never silent |
| R5 | u128-emulation bug in scan narrow phase | med | correctness-adjacent | limb library fuzzed vs Rust i128 (10⁷ + boundary-equality vectors); G3 shadow audit; CPU accepting belt; dave-verify final authority |
| R6 | conflict list ordering diverges CPU/GPU | low | bits | canonical sort key pinned + list-equality test on every committed board |
| R7 | 36 M-node rgrid build becomes the new wall | high at Virgo | wall | rayon per-cell build (bit-identical: per-element pure), M2 scope; profile gate in M4 |
| R8 | wgpu buffer limits (`max_storage_buffer_binding_size` default 128 MB) | certain | engineering | request raised limits at `try_new` (adapter-queried); per-layer buffer splits as fallback; M1 day-1 item |
| R9 | Windows TDR on long dispatches | low | availability | all dispatches ms-scale by construction (rounds are separate submits); watchdog-safe |
| R10 | driver update changes GPU bits | low (integer kernels immune; f64 add/mul IEEE-pinned) | bits | driver version in artifacts; G2/G3 in CI as canary; CpuWave reproduces any run |
| R11 | batch composition accidentally VRAM-adaptive → cross-machine divergence | low | determinism law | `arena_nodes` is config, never queried; CpuWave implements identical packing; G2 covers it |
| R12 | wave-mode quality regression (gap%) on some board | med | quality | G5 gate (+2 pts max); per-board CPU-path pin as escape; wave hashes committed like enable_master baselines |

---

## 13. Test plan (consolidated)

Unit/kernel: `t_sweep_gpu_matches_cpu`, `t_sweep_schedule_invariance`, `t_sweep_fixpoint_is_argmin`
(CpuWave dist == brute Dijkstra dist bits on ≤ 64 k-node windows), `t_extract_path_terminates_ties`,
`t_wide_u128_vs_rust`, `t_scan_matches_ctx_conflicts` (+ equality-boundary vectors),
`t_scan_multicore_matches_sequential`, `t_collinear_merge_verdict_preserving` (fuzz: merged vs
unmerged scan verdict sets equal), `t_via_class_rule_matches_rgrid` (kernel class choice vs
rgrid.rs:139-155 on random catalogs).
Pipeline: G1 flag-off hash gate (existing bench), G2 CpuWave/GpuWave byte-identity (route+emit),
G3 shadow-audit zero-diff, `t_wave_determinism_same_seed` (determinism.rs pattern under the flag),
`t_wave_refusal_falls_back_bit_identical` (forced VramBudget ⇒ CpuWave ⇒ same bytes).
Bench: `--wave` leg hashes committed; iteration-count column; G5 quality gate; M4 wall budgets.

## 14. Untouchables compliance summary

1. **Route-or-certify** — untouched code paths (master/certify/repair CPU); wave failures land in
   `failed_nets`/UNDECIDED exactly as today (negotiate.rs:398-402 semantics preserved).
2. **Homotopy + T3.1** — §7: word machinery byte-identical, budgets enforced at their existing
   enumeration sites, sweep licensed by the w5 fix-r1 path/word separation ruling.
3. **Convex-geometry core** — physics/realize untouched.
4. **Joint synthesis dominance** — width/impedance compilation untouched; wave engine consumes the
   same per-net widths through the same planes (PKG-A conservative-max, rgrid.rs:296-302).
Laws: exact i128 legality — acceptance predicates exact-integer everywhere incl. GPU (§6), floats
never decide; bit-determinism — §4.2 theorem + G1/G2/G3 gates, same-seed byte-identity retained;
honest refusal — every fallback is a recorded note or an UNDECIDED, never a silent cap (§8, §11.6).

---
*Vault links: [[Wave6/BRIEF]] · [[Wave6/AUDIT-BASELINE]] · [[Wave6/INDEX]]. Peer reconciliation
(notes read at finalize time): [[Wave6/CAP-UNIVERSAL]] owns getting Virgo/gauntlet boards parsing —
this plan's M4 speed gates grade against W6-BENCH M-B0 baselines that cannot exist until it lands;
[[Wave6/CAP-FABREADY]]'s stage-6 gate is the acceptance instrument those gates cite;
[[Wave6/CAP-SI]]'s per-net layer assignment gates rgrid passability — the wave engine consumes the
same planes, so that feature composes with this design at zero extra GPU cost (per-net plane test
is already in the relax kernel's passability check, §4.1); [[Wave6/CAP-DDR]]'s serpentine tuning
lives in realize, downstream of the search — no interaction beyond wall time. No peer note
proposes a competing search-acceleration seam; `WaveBackend` is the single GPU seam of Wave 6.*
