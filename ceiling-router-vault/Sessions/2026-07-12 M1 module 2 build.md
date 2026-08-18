# 2026-07-12 M1 module 2 build (kicad io)

#M1 #law-numerics #law-checker #law-traceability #law-stopping

Builder: module-2 worktree agent (Tier A; directive read in full). Sources relied on:
the 462-line directive (§4.5/§6.2/§3.3/Appendix G/E.2), [[Home]], [[Reference/Agent Protocol]],
[[Design Notes/M0 skeleton design (SYNTHESIZED)]], [[Design Notes/M1 module 2 kicad io (SYNTHESIZED)]] (AUTHORITATIVE),
[[Design Notes/M1 module 1 exact kernel (SYNTHESIZED)]] (frozen kernel API + D-041), repo STATE.md/DECISIONS.md at 85e98bd.

## What shipped

Branch **`m1/module2`** (worktree `C:\Users\Davi\loom\m1-wt-kicad`), 6 commits on top of 85e98bd:

1. `81f9e07` — core::decimal (D-049): exact mm↔nm codec, no f64 on the value path; sub-scale digits/exponent/hex/inf/nan/overflow refuse; emit exact + trimmed; value↔string identity pinned.
2. `613577c` — D-046 span-tree pass-through AST (iterative parser, SEXPR_DEPTH_MAX, token-exact spans, on-demand decoding, EditPlan splice), §8 InputError anatomy renderer, **exactk.rs frozen-kernel shim** (see integrator actions).
3. `536d6e9` — Appendix-G extraction line by line: version gate (D-056), stackup + §4.5 defaults, nets (net 0 never routed), pads (D-055 dual polygons + D-047 directed rounding + exact construction-time verification), keepouts (+via-span exclusion), outline (D-048: union-find at TOL_OUTLINE, lexicographic reps, snap provenance, degree-2, i128 shoelace, arc polygonization under region-only-shrinks, all-pairs exact simplicity incl. Overlap), centering (D-041 io side), existing copper (typed + spans).
4. `30cc161` — E.2 parse/emit orchestration: BoardBundle, pure emit_bytes + emit wrapper, D-053 gr_text provenance on Cmts.User, strip mechanism + strip_warning datum, ViaCatalog-sourced via geometry (never invented copper), Arc → ModelBoundary (M5). io-kicad stub status fn retired (module is real).
5. `c4dbb13` — the full §12 test program + mini fixture (testkit::mini string + byte-equal `crates/fixtures/data/mini.kicad_pcb` + meta-test) + testkit strategies (arb_token_deletion, arb_byte_mutation, arb_pad_spec, arb_valid_board, sexpr_token_spans).
6. `e98a0c1` — D-055 live-KiCad cross-check executed + recorded (below).

Footprint honored: `crates/io-kicad/**`, `crates/core/src/decimal.rs` (+1 lib.rs line; STATE.md assigns core::decimal to this builder), `crates/testkit/**`, `crates/fixtures/data/mini.kicad_pcb`, `Cargo.lock` (dev-dep graph; all deps pre-whitelisted by the foundation shift). **No edits** to DECISIONS.md/GAPS.md/STATE.md/ci/*/docs/* (parallel-builder conflict avoidance) — mirroring items below.

## What passed (in the worktree, at e98a0c1)

- `cargo test -p ceiling-io-kicad`: **26 passed, 0 failed, 1 ignored** (`t_m1_integration_pending`, by design).
- `cargo test --workspace`: 95 passed, 0 failed, 1 ignored.
- `cargo clippy --workspace --all-targets -- -D warnings`: clean. `cargo fmt --check`: clean.
- `cargo xtask lints` (all text gates incl. fn-length/snap-policy/tolerance-literal/LINT-ALLOW discipline): green. `cargo xtask deps`: green (23 crates).
- Gate tests by name: **t_ingest_mini (T-INGEST-MINI)** — typed equality: Appendix-G stackup numbers, layer map, nets incl. "N2_µ", keepout vertices + via exclusion, outline (67 vertices: 4 lexicographic-smallest reps + 63 arc vertices exactly sampled inside the Pythagorean circle c=(105,98) r=13 mm within [r−3, r−1] nm, chord midpoints strictly inside, 500 nm junction snap record pinned), rot-90 rect corners as literal ints, roundrect/circle/oval containment sandwiches via independent i128 predicates, thru-hole on both layers, zero warnings. **t_roundtrip (T-ROUNDTRIP, landed-partial: checker half completes M6 — marker comment in the test)** — LF/CRLF/BOM/mixed variants: identity emission byte-identical; prefix+suffix compared around the appended block; block EOL matches variant; re-ingest model equality + nm-identical copper; emit-again idempotence; strip == exactly the recorded spans + leading ws (independent test-side splice oracle). **t_ingest_fuzz + _mutation/_truncation/_valid/_structural/_passthrough_bytes (T-INGEST-FUZZ G1–G4)** — never a crash, always Ok or anatomically-complete InputError; 10^5 nesting → depth InputError (no stack overflow); G4 valid boards parse + convex obstacles + byte-identical identity emission; 0xFF in pass-through survives byte-identical. Plus t_decimal_exact, t_sexpr_depth, t_input_error_shape, t_version_gate, t_stackup_defaults, t_netmap_absent, t_keepout_zone, t_warnings_as_data, t_outline_chain, t_pad_containment, t_pad_exact_90, t_centering, t_coord_guard, t_emit_format, t_respect_existing, t_pour_preserved, t_mini_fixture_on_disk, t_pad_guard_injection, t_internal_diag_channel.

## D-055 mandatory live-KiCad cross-check: PIN CONFIRMED

pcbnew (KiCad **10.0.3**, local install) authored rotated boards; its engine's `GetPosition()` is the ground truth (scratchpad experiment, not in-repo). Result: the pinned composition `abs = fp.at + R(fp.rot)·pad.at`, `R(θ) = (dx·cosθ + dy·sinθ, −dx·sinθ + dy·cosθ)`, y-down no-flip, matched at **0 nm** for fp rotations 90°/45°/270° including a pad with local rotation 30°; the written pad `(at …)` keeps the LOCAL offset and the ABSOLUTE (folded) angle (300 = 30 + 270 confirmed). Caveat: KiCad-10 sample; grammar for these tokens is unchanged across the 7→10 window.

**Finding for the Dave batch (Q20-adjacent, reported not silently fixed):** real KiCad REFUSES unknown top-level tokens, so the blueprint §11 pins conflict — the committed mini (with the deliberate `(x_ceiling_unknown …)` witness) does not load in KiCad; mini-minus-witness loads and plots F.Cu/Edge.Cuts cleanly via kicad-cli. Blueprint letter held (witness stays; it is the pass-through test's subject). Recorded in the T-INGEST-MINI doc comment.

## Rulings made in-code (D-entry / api-map mirroring needed — integrator)

1. **exactk.rs kernel shim (INTEGRATION ACTION REQUIRED)**: io-kicad needs orient/dist2_pp/dist2_ps_cmp/seg_intersects before module 1 merges; the M0 `core::exact` is a doc-comment stub (D-038), so a `pub(crate)` shim implements the FROZEN spec (m1-exact-kernel §3–4 semantics incl. Overlap and cmp-first). At integration: delete the shim bodies, re-export `ceiling_core::exact::{Sign, IntersectKind, orient, dist2_pp, dist2_ps_cmp, seg_intersects}`, re-run the io-kicad suite, and run `t_m1_integration_pending` un-ignored (it reads exactk.rs and goes green exactly when the swap happened). Any post-swap test divergence = kernel-vs-spec finding (Q20).
2. **InputError anatomy rendered, not extended**: M0's frozen `InputError{file, offset, excerpt, nearest_supported}` is constructed by run/cli (outside footprint), so line/col/token/caret fold into the two-line excerpt text (io-kicad::diag). The D-050 `dialect` field joins the ceiling-formats seam when it lands.
3. **D-050 seams NOT landed in ceiling-formats** (crate + its ci/deps.toml row outside footprint): the shared substrate shipped (core::decimal, span tokenizer, InputError anatomy, `Degradation` currently homed in io-kicad); the Dialect enum + IngestBundle + per-format fn declarations + `io-kicad::compose::write_board` reservation (doc-comment level, in lib.rs) remain for the integrator/M8. BoardBundle carries typed `keepouts` (with `vias_not_allowed`) — core::model has no via-exclusion home yet; needed before M3 consumes it (additive model field).
4. **BoardBundle E.2 deviations**: bytes-in `parse_bytes` (fuzz/testability), `ast()` getter over a private PassthroughDoc, additive fields {keepouts, existing, warnings, provenance}; net 0 excluded from `nets` (unconnected, never routed; its pads are obstacles for every net).
5. **FAN_MIN_R_NM = 64 nm** (pads.rs construction knob, doc'd safe direction): sub-64 nm corner disks circumscribe as square Minkowski corners — 16-gon micro-fans sit below rounding granularity and the exact verifier honestly refused (found by T-INGEST-FUZZ G4 on arbitrary-angle rect pads, r = 0). **Sub-1 µm pads → InputError** (dropping would silently lose an obstacle — unsound; refusal is the honest channel). Both are D-047/D-055-family amendments to record.
6. **eps_r/loss_tangent** parse as exact decimals into the M0 int model (milli/micro); > 3/6 significant fractional digits refuse with the quantize hint (D-049 sharpening — the blueprint's "convert to f64 at the boundary" predates the landed int model). Rotations parse at millidegree scale, normalized rem_euclid 360°. Missing `roundrect_rratio` defaults to 0.25 (KiCad's own format default); rratio > 0.5 or > 6 frac digits refuses.
7. **INGEST_ROUND_GUARD_NM reused** for outline-arc safe-side displacement and nearest-anchor snaps (same directional-guard family); its tolerances.rs doc comment should gain the Consumed-by line (core doc edit left to integrator to avoid parallel conflicts).
8. **Mini fixture string homed in `ceiling_testkit::mini`** (a test file cannot be re-exported via testkit; intent — self-containment — preserved; disk copy + meta-test per blueprint).
9. **Via emission geometry** from board.via_catalog (size = drill + 2·annulus); missing type → ModelBoundary naming the --rules M2 seam. `emit()` write-IO failure maps to Fail::Input (taxonomy has no IO channel; noted).
10. **Line budgets** (§6.2 ~900 Python-calibrated): io-kicad src = 3416 physical lines (+ tests 1853; core::decimal 240). Well over +50% — the conditional D-entry per Part VI/blueprint §13 falls to the integrator with these counts (Rust + doc discipline + fn-length refactors are the drivers; no fat to cut without losing D-entries' letter).

## Integrator checklist (beyond the shim swap)

- Flip ceiling-io-kicad coverage to `enforced = 85` at M1 close (D-057); traceability rows T-INGEST-MINI / T-INGEST-FUZZ → landed, T-ROUNDTRIP → landed-partial (M6 note); api-map rows for parse/emit/BoardBundle deviations (§ above).
- t_determinism retarget to mini (`ceiling route mini.kicad_pcb`) needs cli → io-kicad dep + ci/deps.toml row + pins.toml move (D-031 same-commit D-entry) — cli and ci/* were outside this builder's footprint.
- Mirror rulings 1–10 into DECISIONS.md (D-046..D-057 amendments); GAPS untouched (no new gaps; no OpenProblem paths in io-kicad).
- Wire pipeline logging of `BoardBundle.warnings` + `strip_warning` via `run::log::warn_degraded` (D-054's CLI half, M2).
- proptest-regressions/: none committed (no persisted failures; the G4 find was fixed same-session and lives as FAN_MIN_R_NM + the suite).

## Dave batch additions (per §0.4)

- D-055 cross-check verdict (CONFIRMED, 0 nm, KiCad 10.0.3) — closes the blueprint's weakest-point #2.
- KiCad refuses unknown top-level tokens ⇒ §11's "clean mini loads in real KiCad" holds only minus the deliberate witness token (conflict held to blueprint letter, recorded).
- gr_text provenance (D-053) remains unsmoke-tested against kicad-cli DRC (Part IX first contact); sidecar-only fallback stays pre-recorded.

## DRIFT-WATCH (this shift)

- Tempted to extend M0's frozen InputError struct ("additively" per the blueprint) — held: construction sites in run/cli would break outside my footprint; rendered the anatomy instead and flagged for api-map.
- Tempted to let emission fall back to a default 0.8/0.4 via when the catalog is empty — that is invented copper; refused (ModelBoundary), test supplies a catalog.
- Tempted to make strip(append(x)) == x a universal test identity — it is false for mixed-EOL files by construction; asserted the D-046 letter (exact spans + leading ws) with an independent splice oracle instead, identity only on tail-consistent variants.
- Tempted to quietly widen the version window after seeing KiCad 10 locally — held §4.5/D-056.
- The kernel shim is the largest honesty risk of this shift: it duplicates four frozen predicates for ~days. Mitigations: loud header, ignored tripwire test that fails until the swap, semantics copied from the frozen spec, and the test suite re-runs against the real kernel at integration.

## Weakest things shipped (adversarial mini-audit)

1. The shim (above) — if module 1's landed semantics differ from the frozen spec (e.g. Overlap classification), my suite pins MY reading; the integration re-run is the tripwire, and divergence is a Q20 finding, not silently absorbed.
2. Oval/roundrect containment necessary-condition tests use ±2 nm independence slack around snapped anchors; the strict guarantee lives in the crate's own exact construction-time verification (which t_pad_guard_injection exercises negatively). An adversary could ask for a fully independent irrational-center proof — that needs rational arithmetic in testkit (O1 extension), noted for the M1 verify loop.
3. gr_text provenance tolerance by kicad-cli DRC is unproven (blueprint weakest-point #3 stands; fallback pre-recorded).
4. Outline simplicity is O(edges²) exact — fine for FEAS-1-scale outlines, would need the spatial prune for pathological multi-thousand-arc outlines (perf-gated per Part X, not correctness).
