# M3 fixtures FEAS-1 (SYNTHESIZED)

#M3 #law-traceability #law-checker #law-stopping

Date: 2026-07-12. Judge/synthesis companion to [[Design Notes/M3 module 4 homotopy (SYNTHESIZED)]] (verdict + scoring in its §0) and [[Design Notes/M3 module 5 transport (SYNTHESIZED)]]. Owns: the FEAS-1/INFEAS-1 generators (§8.3), the FARKAS-2CH gate fixture, the λ heat-map artifact, the Stage-1 wall-clock gate, and the t_determinism retarget ceremony.

## 1. gen_feas1 — §8.3 verbatim through the module-2 emitter (D-M3-11)

`crates/fixtures/src/bin/gen_feas1.rs`, deterministic (no RNG), emits **three committed files**: `feas1.kicad_pcb`, `feas1.netmap.yaml`, `feas1.rules.yaml`. Fixtures are code, reviewed like code (§8.3); committed outputs + regeneration meta-test.

**Board recipe pins (exact ints; mm shown; Appendix G fragments are NORMATIVE and must appear literally):**
- `(version 20240108)`; outline rectangular 30×30 mm; 2 copper layers 1 oz (0.035) both; stackup EXACTLY the Appendix G fragment: `(layer "F.Cu" (type "copper") (thickness 0.035))` / dielectric core 0.8, FR4, `(epsilon_r 4.5)`, `(loss_tangent 0.02)` / `(layer "B.Cu" ...)`.
- **QFN16 at (15, 15)**, 0.5 mm pitch, pads 0.25×0.6 mm, roundrect rratio 0.25 (matches the D-049 default): 4 pads per side; pad-center ring at **±1.75 mm** (JUDGE CORRECTION: Appendix G's normative example pad is `(pad "3" smd roundrect (at -1.75 0.25 90) (size 0.25 0.6) ... (net 5 "N5_DP"))` — the ring is ±1.75, not ±1.95 as one proposal had it; pad 3 sits on the west side at y = 0.25 with rotation 90); per-side center offsets {−0.75, −0.25, +0.25, +0.75}; E/W side pads rotated 90 (long axis radial), N/S pads rotation 0/180 per the same rule; the 16 exact `(at x y rot)` pairs live as a literal table in the generator source and `t_feas1_parses` pins pad 3's literal verbatim.
- Connectors: J1 west 2-pad at (2, 14)/(2, 16); J2 east 2-pad at (28, 14)/(28, 16); pads 1.0×1.6 mm rect. Power block PB 4-pad at (7, 7), 2 mm grid, pads 1.2×1.2 mm.
- **Keepout** (Appendix G verbatim): `(zone (layer "F.Cu") (keepout (tracks not_allowed) (vias not_allowed)) (polygon (pts (xy 20 6) (xy 26 6) (xy 26 10) (xy 20 10))))` — 6×4 mm offset top-right in y-down; hard obstacle L0 + via exclusion on all spans touching L0 (exercises the new core::model via-exclusion home).
- **Nets** (8): N1–N4 = QFN east/north pads → J2 (class SIG, 50 Ω ± 10% on layer 0); N5/N6 = adjacent QFN south pads, diff pair (class DIFF, 90 Ω ± 10%, skew ≤ 50 µm — pad 3 carries `(net 5 "N5_DP")` per Appendix G); N7 = power block → QFN pad 13 (class PWR, 2.0 A, ΔT ≤ 20 K); N8 = ground stub. N7's QFN→PB route shares the central QFN→J2 channel with N1–N4 so the SIG–PWR–SIG arrangement with s(SIG,SIG) + w_PWR < 2·s(SIG,PWR) appears there — the §8.3 chain-DAG exercise, planted now, consumed by M4/M6.
- `feas1.netmap.yaml`: N1–N4 → SIG; N5/N6 → DIFF (90 Ω, skew 50 µm); N7 → PWR (2.0 A, ΔT 20 K); N8 → GND. `feas1.rules.yaml`: the deliberately non-transitive table — s(SIG,SIG) = 0.15, s(SIG,PWR) = 0.3, s(PWR,PWR) = 0.4, all–wall 0.2 mm.
- M3 expectations (full ROUTED outcome is M6+): parses clean through `io_kicad::parse_bytes` with **zero warnings**; 8 nets, 24 pads (16+2+2+4), keepout + exclusion typed; the five stackup numbers exact; Stage 1 runs end-to-end under budget with T-GK-FEAS green and the heat map written.

## 2. gen_infeas1 — written at M3, parse-smoke only (judge scope ruling)

Same generator code path (~20 lines of deltas): keepout grown + a second keepout leaving a single **0.9 mm** channel between the QFN region and J2, which N1–N4 + the pair must cross (§8.3: chain demand at box-minimum widths = 1.38 mm > 0.9 mm). **M3 asserts parse-clean only.** The proposal's "Stage-1 must emit a Farkas certificate" smoke is DROPPED at M3: it depends on M2's Stage-0 boxes landing and on chain-demand arithmetic the M3 flow currency does not fully capture — the certificate-emission expectation belongs to FARKAS-2CH (self-contained, below) at M3 and to INFEAS-1's own gate at M6. Recorded as a traceability planned-row, not a landed claim.

## 3. FARKAS-2CH — the T-FARKAS-CUT fixture, re-derived (JUDGE CORRECTION)

The test-program proposal's flow arithmetic (4 × 450 000) silently assumed usage = w + s, which contradicts the honest under-estimate lemma `use_n = w_min + min(s_wall, ½·min_m s_nm)` (at its s = 150k the lemma gives 375k ⇒ Σ = 1.5M < 1.6M ⇒ the flow relaxation is FEASIBLE and the fixture never stalls). Fix: **raise s(SIG,SIG) to 300 000 nm** in the fixture's own rules.yaml, restoring use = 300k + min(200k, 150k) = **450 000** under the lemma.

**Fixture** (generated + committed like FEAS-1): board 20×10 mm, 2 layers; keepout wall x ∈ [9.5, 10.5] mm on BOTH layers + all via spans (no bypass — the emitted cut is all-layer, satisfying the emission-gate restriction); channel 1 y ∈ [2.0, 2.9] (free length **900 000 nm**), channel 2 y ∈ [6.0, 6.7] (**700 000 nm**). Nets N1–N4 (SIG), west pads x = 2 mm, east x = 18 mm, y ∈ {2, 4, 6, 8} mm. `farkas2ch.rules.yaml`: w_min = 300 000 (boxes injected test-side through the E.3 types — no M2 dependency), s(SIG,SIG) = 300 000, s_wall = 200 000.

**Derived arithmetic (all int nm, enumerated in-test):**
- Flow currency: use_n = 450 000; Σ = **1 800 000 > 1 600 000** = κ(ch1) + κ(ch2); deficit 200 000 (12.5% — comfortable stall margin).
- Geometric per-channel need for k nets: n(k) = 300 000·k + 300 000·(k−1) + 2·200 000 = **600 000·k + 100 000**: n(1) = 700 000, n(2) = 1 300 000, n(3) = 1 900 000, n(4) = 2 500 000.
- All five assignments (k in ch1, 4−k in ch2): (4,0) 2.5M > 900k ✗; (3,1) 1.9M > 900k ✗; (2,2) 1.3M > 900k ✗; (1,3) 1.9M > 700k ✗; (0,4) 2.5M > 700k ✗. Max routable = 2 of 4 (n(1) = 700k ≤ 900k; ≤ 700k — **channel 2 exactly tight at one net**, preserved pin).
- Certificate values: `free_length_nm == 1 600 000` exactly (exact clipping); `demand_nm == 2 500 000` (min-over-assignments = the (4,0) split; demand_kind "lb_v1"; uniform clearances ⇒ this LB equals the true chain-DAG dem — asserted in-test as the M6-consistency witness); u-gap/κᵀλ ratio ≈ 1.125 pinned within 5%; λ support ⊆ the two channels' dual arcs.
- **FARKAS-2CH-FEAS twin**: channel 1 widened to 2.5 mm ⇒ (3,1) assignment feasible (1.9M ≤ 2.5M) and flow currency feasible (Σκ = 3.2M > 1.8M) ⇒ NO certificate; planted fabricated ray on the twin refused by the geometric gate → Unknown. Full assertion list in the transport note §11.

## 4. `io_kicad::compose::write_board` — first-consumer rule (D-050 executed)

Repo fact at design time (`0f37b34`): write_board exists only as the D-050 frozen doc contract in io-kicad's lib.rs; M2 is in flight and may land it (its NEXT includes netmap/rules YAML + apply_netmap). **Reconciliation is the first M3 foundation commit**: inspect merged main; if M2 landed `compose::write_board(&Board, &[Net]) -> Vec<u8>` and YAML ingestion, consume them; else M3 implements write_board in io-kicad as D-050's named first consumer (canonical full-file writer building the S-expression text — distinct from the pass-through EditPlan emitter; numbers through the D-049 codec; layer names from the ingest table) and the fixtures carry their own YAML pair read by the generators/tests directly. Either way the generator output MUST round-trip through `io_kicad::parse_bytes` with structural pins — the module-2 parser is the gate the emitted text must pass.

## 5. λ heat-map artifact (D-M3-12; homing ruled)

**Homing ruling** (xtask-subcommand and --emit-heatmap flag both rejected): `ceiling stage1` ALWAYS writes `artifacts/<run>/stage1/lambda_heatmap_L<k>.png` per layer. Split: `transport::heatmap_field(grid, lam) -> (w, h, Vec<u8> RGBA)` — pure, advisory float path (800×800, per-pixel triangle lookup by f64 orient, fixed 256-entry viridis-like const table, λ log-scaled over [λ_min>0, λ_max], zero-λ dark base); PNG ENCODING in **cli** via the `png` crate (pure Rust, MIT/Apache; deps row cli-only — transport and every certificate-path closure stay png-free). Because the PNG lives in the artifact dir it **joins T-DETERMINISM's byte-compare structurally** (fixed encoder settings) — the decisive argument for this homing. No new CLI flag ⇒ no flag-law burden. At M3 close the FEAS-1 L0 PNG is copied once to `docs/design/feas1-lambda.png` (Part XI: "visual sanity is a real tool; it is not a test").

## 6. Stage-1 wall-clock gate (D-M3-13)

`Instant::now` is banned outside run::log (D-012) ⇒ the budget is measured from the log: new `xtask perf` stage runs `ceiling stage1` on FEAS-1 three times (release profile), reads `stage_end.wall_ms` for stage1 via `read_log`, gates **median < 5 000 ms**. CI-blocking at M3 close per the gate wording; same-host assumption documented (D-009 shape); trend tracking starts now (§8.6's >2× rule advisory until M6). Debug-profile unit tests never gate wall-clock. Sizing sanity: GRID_R_MAX = max(2·0.5 mm, 42.43 mm/400 ≈ 106 µm) = 1 mm ⇒ O(1–2k) cells/layer ⇒ GK on ~10³–10⁴ resources is comfortably sub-second in Rust; the budget guards regression, not feasibility.

**Sequencing dependency (recorded):** the e2e stage1 run needs Stage 0 real (M2). M3 integration (session 2) runs after M2 merges; if M2 slipped, the pre-recorded fallback is a test-side injected physics_boxes artifact driving stage1 in isolation, with the e2e gate + retarget flagged in the session note — never a silently-skipped gate.

## 7. t_determinism retarget → FEAS-1 (D-031 ceremony)

Per the M1 handoff: retarget mini → FEAS-1 with the real parser + Stage 1 in the loop (per §3.2's letter). The M1 integrator pre-arranged the board path OUTSIDE the pinned fn body; if the retarget still touches the pinned body, the D-031 ceremony executes (pins.toml + DECISIONS same-commit). The determinism gate then walks stage0+stage1 artifacts including transport.json and the heat-map PNGs (D-058 directory walk); seed-1 must differ. The §7.6 UNDECIDED report line restamps to **M4-M7** (t_report_skeleton re-pins verbatim — the M1 integrator's standing instruction).

## 8. Test list (fixtures-owned)

- `t_feas1_regen` — committed feas1.kicad_pcb + both YAMLs byte-identical to regeneration (fixtures-are-code; generator determinism).
- `t_feas1_parses` — typed pins through parse_bytes: 8 nets, 24 pads, keepout + via exclusion on L0 spans, five stackup numbers (35000/800000 nm, eps_r 4500 milli, tan 20000 micro per the D-049 int model), **pad-3 literal `(at -1.75 0.25 90)` with net 5 "N5_DP"**, zero warnings.
- `t_infeas1_parses` — parse-clean; single 0.9 mm channel geometry pinned (channel width by exact clipping = 900 000).
- `t_farkas2ch_regen` / covered by T-FARKAS-CUT (transport note §11) for behavior.
- `t_heatmap` — PNGs exist, decode, dimensions 800×800, ≥ 2 distinct colors on a nonconstant field (C4), byte-identical across two runs.
- `xtask perf` self-test — planted slow log (wall_ms 6000) fails the gate; real FEAS-1 passes (a gate never seen failing is not a gate — M0 lint discipline).
- t_determinism (retargeted, hash-pinned) + t_seed_pin extension (Homotopy/Transport streams; no perturbation of existing fingerprints).

## 9. Records, deps, build order

- **D-M3-11** generators through write_board (first-consumer rule + M2 reconciliation); YAML pair committed; INFEAS-1 parse-smoke scope; FARKAS-2CH re-derivation (s = 300k) recorded with the lemma-consistency rationale; t_determinism retarget ceremony.
- **D-M3-12** heat map: pure renderer in transport, png encode in cli (dep D-entry), always-written artifact joining T-DETERMINISM, docs copy at close. **GPU ruling recorded here** (cross-cutting): NO kernel at M3 — D-004's "wgpu lands M3 with the first kernel" was a forecast, not a requirement; Part X gates kernels on profiled evidence and Stage 1 on FEAS-1 is ~2k cells/layer; the wgpu dep does NOT land; `--features gpu` seam keeps compiling; first-kernel candidacy re-evaluated at M4/M5 with profiles.
- **D-M3-13** perf gate mechanics (log-derived, release, median-of-3, same-host, xtask perf stage).
- deps.toml: fixtures → {core, run, io-kicad} (+ testkit dev); cli += png + transport + homotopy. Coverage: fixtures → enforced = 85 at M3 close (or at M2's close if M2 got there first — reconcile, don't double-claim).
- Build order: generators land in the session-1 foundation shift (FARKAS-2CH and the synthetic C1–C5 have no M2 dependency; FEAS-1 parses without Stage 0); e2e wiring, perf gate, heat map, retarget land in session-2 integration after the M2 reconciliation.
- Dave batch (§0.4, session end): M-STAGE1-NOMINAL framing (capacity at w_min); D-007 filled at M3 (pull-forward FYI); heat-map homing (artifact, not xtask); GPU no-kernel-at-M3 confirmation; the SMALLER-rule note (letter satisfied verbatim; the certified vis-LB is what min() selects).

## 10. Weakest points (pre-audit honesty)

1. FARKAS-2CH's stall behavior depends on GK + the θ_est < 1 stall rule detecting a 12.5% deficit — designed comfortable, but if GK routes it "feasibly" the test fails loudly on missing certificate (the detector, not the fixture, would be wrong — that is the test working).
2. The pad-3 literal pin makes the generator brittle against innocent formatting changes — deliberate: Appendix G is normative and T-INGEST-MINI set the precedent that literals catch composition mistakes.
3. INFEAS-1 ships behavior-untested until M6 (parse-smoke only) — scoped honestly; its 1.38 mm chain-demand claim is only checkable with the M4 chain DAG + M6 checker, and pretending otherwise at M3 would be test theater.
