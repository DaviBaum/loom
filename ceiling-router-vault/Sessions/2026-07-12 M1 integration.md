# 2026-07-12 M1 integration (merge + close ratchet)

#M1 #law-traceability #law-checker #law-numerics #law-stopping

Integrator (Tier A; directive read in full, all 462 lines). Sources relied on: [[Home]],
[[Reference/Agent Protocol]], [[Design Notes/M0 skeleton design (SYNTHESIZED)]],
[[Design Notes/M1 module 1 exact kernel (SYNTHESIZED)]],
[[Design Notes/M1 module 2 kicad io (SYNTHESIZED)]],
[[Sessions/2026-07-12 M1 foundation]], [[Sessions/2026-07-12 M1 module 1 build]],
[[Sessions/2026-07-12 M1 module 2 build]], repo STATE.md/DECISIONS.md at 85e98bd.

**M1 GATE GREEN — MILESTONE CLOSED.** main is at `0f37b34` (16 M0 commits + 4 foundation
+ 4 kernel + 6 io + 6 integration = 36).

## What shipped (6 integrator commits)

1. `30a363b` merge — m1/module1 fast-forwarded (5910d83), then m1/module2 merged:
   testkit lib.rs/strategies.rs append-conflicts resolved (both sides intact, zero
   semantic edits); **Cargo.lock regenerated** from main's lock via cargo metadata
   rather than hand-merged — result identical to the branch's mechanical edit (zero new
   packages, io-kicad dev-dep edges only). Worktrees m1-wt-kernel/m1-wt-kicad removed,
   pruned; both branches deleted with `-d` (full-merge proof).
2. `59ca8fc` shim swap — exactk.rs shim bodies DELETED, re-exports of
   `ceiling_core::exact::{Sign, IntersectKind, orient, dist2_pp, dist2_ps_cmp,
   seg_intersects}` in; `t_m1_integration_pending` re-enabled (un-ignored, now a
   permanent no-second-kernel guard). Full io-kicad suite vs the REAL kernel: 28 green,
   **zero kernel-vs-spec divergence** (no Q20 finding). No `#[ignore]` left anywhere.
3. `c55dfc3` O3.1 regression material — deterministic sub-nm-disjoint pin added to
   t_exact_dist (true dist² = 1/10: Disjoint + floor 0 + cmp(0) = Greater); the kernel
   builder's two shrunk proptest witnesses (found in the worktree at the DEAD default
   persistence path, pre-dating their Direct-persistence fix, uncommitted) salvaged
   into `crates/core/tests/proptest-regressions/exact_kernel.txt` — the path the suite
   actually reads (§8.4 shrinking-as-regression). They replay green.
4. `f38e22d` close ratchet + records mirror — see below.
5. `259d349` t_api_freeze_io_kicad — D-038 use-test for the E.2 row flipped M1-real.
6. `0f37b34` STATE.md M1 close.

## Close ratchet (D-057 executed) + records

- **io-kicad coverage enforced=85** — measured **89.4%** at close.
- **t_determinism retargeted noop → mini with the REAL parser in the loop**: cli gained
  the io-kicad dep (ci/deps.toml row + same-commit D-057 amendment per D-006);
  `pipeline::route` now parses via `io_kicad::parse_bytes` (content refusals exit 2
  with the io-kicad InputError anatomy); §4.5 degradations logged through
  `warn_degraded` — D-054's CLI half pulled forward from M2 so the parse wiring opens
  no silent-degradation path (§3.3). The xtask determinism gate routes mini too.
  **The pinned t_determinism body is UNCHANGED** (board path lives in a helper outside
  the pinned fn body — pins gate verifies; the D-031 pin ceremony arms again at the
  FEAS-1 retarget). The M0 noop board (no Edge.Cuts outline) is now the committed
  NEGATIVE ingest fixture (t_exit_codes asserts exit 2 naming the missing outline).
  §7.6 UNDECIDED report line updated to name M2-M7 (t_report_skeleton re-pins it).
- **D-050 seams** landed as frozen doc contracts in ceiling-formats (crate + all five
  module docs carry Dialect/IngestBundle/ExportFile + per-format fns + sniff verbatim);
  Rust declarations land with their first consumer per the write_board precedent the io
  builder set (D-038: no fake typed stubs, no dead types). Formats deps row already
  existed from M0 — no edit needed. Degradation homing decision deferred to the
  formats landing.
- **DECISIONS amendments** mirroring the builders' in-code rulings: D-042 (u128 compare
  carrier — t_exact_bounds proves rhs·len² = 2^127 > i128::MAX at the contract corner;
  O3.1 floor/iff asymmetry), D-045 (sweep-range guard = intersection with the proven
  [0, 2π⁺] range, no magic slack; equal-angle arcs degrade honestly to full range),
  D-046 (InputError anatomy RENDERED into the frozen M0 shape via io-kicad::diag;
  dialect field joins the formats seam), D-047 (FAN_MIN_R_NM = 64 nm square-Minkowski
  corner knob + sub-1 µm pad refusal — both found by T-INGEST-FUZZ G4), D-049
  (eps_r/loss_tangent exact-int quantization refusals into the landed int model;
  rratio 0.25 default), D-053 (via = drill + 2·annulus from ViaCatalog, missing →
  ModelBoundary; emit write-IO → Fail::Input), D-055 (cross-check verdict + finding,
  below), D-057 (executed). **NEW D-060**: §6.2 line budget 3266 physical src lines
  (post-swap) vs Python-calibrated ~900 — over +50%, justified with enumerated drivers;
  §6.1 998 vs ~700 (+43%) inside threshold, recorded as context; core::decimal 240
  D-049-homed.
- api-map E.2 io/kicad row → **M1-real** with the full deviation ledger (parse_bytes,
  BoardBundle additive fields, net-0 exclusion, ast() getter, pure emit_bytes + path
  wrapper, mini homed in testkit::mini); INGEST_ROUND_GUARD_NM gained its outline-arc
  Consumed-by line; traceability gained 12 landed module-2/integration rows + the
  O3.1 row (trace gate green).

## What passed (the full M1 gate, actually run at close)

- `cargo xtask ci` — **ALL TEN STAGES GREEN** (fmt; text gates incl. tolerance-doc,
  tolerance-literal, snap-policy, fn-length, LINT-ALLOW discipline, pins, trace,
  checker line gate 114/900; deps whitelist closure incl. the new cli row; clippy -D
  warnings; workspace tests; determinism gate on mini — 9 artifacts walked, seed-1
  differs; schema sanity; coverage accounting — core 97.2 / run 90.4 / cli 96.1 /
  io-kicad 89.4, all ≥ 85; cargo-deny licenses; gpu seam).
- `cargo test --workspace --locked` — **125 green, 0 failed, 0 ignored**.
- M1 gates by name: **T-EXACT-ORIENT, T-EXACT-DIST, T-ENCLOSURE, T-INGEST-MINI,
  T-ROUNDTRIP** (checker half completes M6 — marker in test, traceability notes it),
  **T-INGEST-FUZZ**; bijection T-\* ⇄ t_\* verified for all six; t_m1_integration_pending
  green un-ignored.

## What failed / found en route (none blocking)

- The kernel worktree was NOT perfectly clean despite the handoff note: one untracked
  proptest-regressions file at the dead default path carried two shrunk witnesses of
  the O3.1 find. Read before deleting; salvaged (commit 3). Lesson for handoff notes:
  "clean" claims should name `git status --short` output.
- The builder's pre-swap line count (3416) included the 169-line shim; D-060 records
  the post-integration truth (3266) with the reconciliation.
- No Q20 findings: the io suite pinned the frozen kernel spec and the real kernel
  matched it exactly.

## Dave batch (§0.4 — carried in STATE.md NEXT)

1. D-053 gr_text provenance contract FYI (kicad-cli DRC smoke still pending Part IX;
   sidecar-only fallback pre-recorded).
2. D-056 KiCad-9 stance (window held per §4.5; §1.3-vs-§4.5 conflict REPORTED).
3. D-055 live cross-check verdict: **CONFIRMED at 0 nm** vs pcbnew KiCad 10.0.3
   (90/45/270° incl. local pad rotation; folded absolute angle confirmed).
4. **NEW finding**: real KiCad refuses unknown top-level tokens ⇒ the committed mini
   (with its deliberate `x_ceiling_unknown` pass-through witness) loads only minus the
   witness; blueprint letter held (witness stays — it is the pass-through test's
   subject); kicad-cli SVG plot clean on fixture-minus-witness.

## What the next agent (M2 physics) needs to know

- Launch from repo STATE.md NEXT: M2 design note first (§0.3), then T-PHYS-\* + T-T7;
  netmap/rules YAML + `apply_netmap` consumer; --respect-existing POLICY wiring +
  strip_warning logging land with the pipeline work.
- G-HIGHS-RAY spike is STILL OPEN (never started in M1) — needed before M3.
- core::model needs a via-exclusion home (additive) before M3 consumes
  BoardBundle.keepouts.
- FEAS-1 retarget of t_determinism will move the PINNED body → pins.toml + DECISIONS
  same-commit (D-031).
- The §7.6 UNDECIDED line is milestone-stamped (M2-M7) — update it at every milestone
  close or it becomes a stale lie (t_report_skeleton pins it verbatim).

## DRIFT-WATCH (this shift; mirrored in repo STATE.md)

- Tempted to hand-merge Cargo.lock — regenerated and diffed instead.
- Tempted to delete the stray worktree proptest file on the builder's "clean" claim —
  read it first; it held real regression material.
- Tempted to land D-050 Rust types with zero consumers to look "frozen" — held D-038.
- Tempted to wire real parse without warn_degraded (logging was scheduled M2) — that
  would have opened a silent-degradation path; pulled D-054's CLI half forward.
- Tempted to leave "build M1" in the report's final line ("it's just a stub string") —
  a report that names a closed milestone as its retry hint is dishonest reporting;
  updated with the pinning test re-asserted verbatim, not weakened.

## Adversarial mini-audit (weakest thing shipped today)

The D-054 CLI warning wiring is exercised only on ZERO-warning boards (mini is clean;
noop fails before the loop) — the warn_degraded loop's green path is structurally
covered (t_warn_degraded_clause unit-tests the logger; t_warnings_as_data covers the
data side) but no e2e test routes a degraded-but-parseable board through the real
binary and asserts the log event. The M2 netmap/stackup-defaults work will produce such
boards naturally; the test that would expose a regression is "route a stackup-less
board, read log.jsonl, assert one warning_degraded event with authorized_by §4.5" —
noted for the M2 builder.
