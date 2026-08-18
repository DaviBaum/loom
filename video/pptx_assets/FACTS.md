# FACTS.md — the verified fact sheet for the TwoPrograms-Polygence deck
*Compiled 2026-07-21 by the blueprint architect. Every number a builder puts on a slide MUST
appear here (with its source) or in `C:/Users/Davi/loom/video/LIGHTNING-RADAR-BRIEF.md` (cite the
section). If a number is not in either place, it does not go on a slide. Period.*

Conventions: paths are absolute; "WAVE6" = `C:/Users/Davi/loom/dave/WAVE6.md`; "BENCH" =
`C:/Users/Davi/loom/dave/BENCH.md`; "scoreboard" = `C:/Users/Davi/loom/dave/bench/scoreboard.json`;
"M1-STATUS" = `C:/Users/Davi/loom/ceiling-router-vault/Wave6/M1-STATUS.md`; "BRIEF(radar)" =
`C:/Users/Davi/loom/video/LIGHTNING-RADAR-BRIEF.md`; "THE-PROMPT" =
`C:/Users/Davi/loom/video/THE-PROMPT.md`.

---

## 0. Corrections of record (read before using any summary phrasing)

1. **The internal benchmark split is 17 routed + 4 certified, not "18 routed / 3 certified."**
   The scoreboard of record (BENCH table + scoreboard.json, seed 42) has **21 boards: 17 GREEN**
   (100 % completion, 0 DRC, byte-deterministic) **and 4 CERTIFIED**: 3 route-capacity cut
   certificates (`choke3`, `choke5`, `choke2l` — deliberately impossible boards, proved
   impossible) **plus 1 physics certificate** (`z90cert` — impedance window proved empty, with a
   priced repair: raise dielectric height from 100 000 nm to ≥ 666 734 nm; verifier PASS).
   The "18/3" phrasing floating in earlier documents is not supported by the scoreboard. Slide
   headline to use: **"21 boards, 21 proven verdicts: 17 routed perfect, 4 certified infeasible
   (3 capacity proofs + 1 physics proof)."** Source: BENCH lines 11–39; scoreboard.json.
2. **CNH has 764 nets** (not 765). Source: BENCH-cnh §1
   (`C:/Users/Davi/loom/ceiling-router-vault/Wave6/BENCH-cnh.md`).
3. **Median optimality gap of the 17 GREEN boards is 5.4 %** (computed from the BENCH gap
   column; the 2777.1 % diffpair row is a degenerate-LB outlier and is included in the median,
   which is robust to it). Do not say "~5 %"; say 5.4 % or "≈ 5 %… (median 5.4 %)".
4. **"No shipping router offers route-or-certify" is a positioning claim, not a measured fact.**
   Phrase it checker-safe: "we have not located a shipping router — commercial or open-source —
   that emits checkable infeasibility certificates" (the Phase-0-style scoping hedge). No source
   exists to assert the absolute.
5. **`mentors.md` does not exist yet** (verified 2026-07-21: only THE-PROMPT.md, RAW-REQUEST.md,
   LIGHTNING-RADAR-BRIEF.md are in `C:/Users/Davi/loom/video/`). Mentor cards must be presentable
   WITHOUT credentials; credential slots live in speaker notes only, marked
   `[CREDENTIALS — insert from mentors.md when supplied]`.

---

## 1. The situation (authoritative timeline + ask facts)

Source: THE-PROMPT §2 + `C:/Users/Davi/loom/video/RAW-REQUEST.md` Parts D–E (authoritative).

| fact | value |
|---|---|
| Mentor (Hirsch) assigned | **June 11** |
| First meeting | **June 27** — 16 days later, and Dave had to chase it; the mentor never initiated contact. The meeting was about the mentor's background, not Dave or the research; Dave left with no plan. |
| Second meeting | **July 21 (today)** — ~24 days (nearly a full month) after the wasted first one |
| Net | **~6 weeks from assignment to any useful direction — and counting — zero research progress delivered** |
| Enrollment/payment | **~2 months ago** (use this figure ONLY for enrollment/payment, never for the mentor delay) |
| The promise on the record | At the admission interview Dave asked to work on **something new**; Polygence said yes |
| Admission contrast | Polygence's own interviewers rated Dave at admission about as highly as their process allows — frame **institutionally** ("Polygence's own assessment of me at admission"); the interviewers' exact words are **BANNED from slide text** (Tone Law) |
| The harm | College essays are starting; school is about to be back; the window for a publication to matter for applications is closing — "I need to publish something NOW" |
| The ask | **TWO mentors, no additional cost: Faisal → Ceiling Router, Cody → Lightning Radar.** Amin is deliberately dropped (Part E) |
| Why lean is deliberate | Math-error risk is residual: an explicit falsification campaign already caught + repaired a wrong theorem (**the bowtie** — permanent regression `T-BOWTIE both halves` in `C:/Users/Davi/loom/dave/EXPANSION.md`), and Dave himself caught a mislabeled result (2.3(c)) during grading. Peer review is a free downstream backstop for math slips (a slip costs a resubmission cycle, not the project). The unbackstopped failure mode is **the paper not getting written** — exactly what Faisal's function (weekly accountability, benchmark protocol, venue strategy, knowing what kills papers) addresses. Source: RAW-REQUEST Part E |
| Concrete next steps | Assign both mentors **this week**; Ceiling Router paper kickoff **within days**; AGU abstract decision made **with Cody before ~Aug 5** (deadline fact: BRIEF(radar) §15) |

---

## 2. Ceiling Router — mission, laws, scale

- **Mission** (WAVE6 §1): "route ANY real KiCad board perfectly in one go, fast, on the GPU,
  fab-ready out of the box, including DDR delay matching."
- **Route-or-certify contract** (`C:/Users/Davi/loom/ceiling-router/README.md`): for fixed
  placement/stackup/layers, either a 100 %-complete, design-rule-legal, physics-legal routing of
  every net, **or** an independently checkable mathematical certificate that no legal routing
  exists, **plus a priced menu of minimal design changes** that would restore feasibility. Never
  silently abandons a net. Exit codes: 0 routed (checker-verified) · 1 certified-infeasible ·
  2 input error · 3 undecided (honest Unknown) · 4 internal error with repro dump.
- **The four untouchables** (`C:/Users/Davi/loom/ceiling-router-vault/Wave6/BRIEF.md`):
  (1) route-or-certify; (2) homotopy sketches + T3.1 finiteness; (3) the convex-geometry core
  (tangent-chord Laplacian Hessian, verified — see §3.2 below); (4) joint trace synthesis
  dominance (two-net counterexample kills width-first pipelines).
- **The three standing laws** (WAVE6 header + BRIEF): exact i128 legality (floats never decide);
  bit-determinism (same seed ⇒ byte-identical output; GPU == CPU); honest refusal (UNDECIDED
  carries its true reason, never a fake success).
- **Code scale (measured 2026-07-21 by `wc -l` over `crates/**/*.rs`):** dave workspace
  **49,636 lines of Rust**; ceiling-router campaign workspace **14,969 lines** — **≈ 64,600
  lines of Rust total** across the two workspaces. (Do NOT say "60,000+ lines" of one repo;
  say "≈ 50,000 lines" for dave alone or "≈ 65,000 lines across both workspaces".)
- **The honest-refusal law caught a real shipping bug** (WAVE6 H-6; fixed): `build_grid`
  refusals were swallowed and the report fabricated "budget spent: negotiation iteration budget"
  at 0 iterations. Fixed at commit `38e06af` with regression test
  `t_grid_refusal_reason_surfaced` (M1-STATUS §1). This is a TRUE story — use it.
- Historical background (safe-to-assert literature facts, for the from-zero slides): maze
  routing = Lee's algorithm, **1961**; negotiated-congestion routing = PathFinder, **1995**;
  both are heuristics with no completion guarantee, impossibility proof, or optimality bound.

---

## 3. Ceiling Router — the four theory items (exact statements)

### 3.1 T3.1 finiteness theorem
Source: `C:/Users/Davi/loom/ceiling-router-vault/Design Notes/M3 module 4 homotopy (SYNTHESIZED).md` §2.
> **T3.1 [proven, tight]:** for ANY pairwise-disjoint simple spine arcs σ_i (outer boundary →
> hole i, per layer), with g_diff(i,j) = dist_D(σ_i, σ_j) and g_twist(i) = bank-to-bank distance
> in the domain cut along σ_i: **every representative of homotopy class h has length
> ≥ g_min · (‖h‖ − 1)**, and (sharper, used for pricing) ≥ Σ_k g_pair(letter_k, letter_{k+1})
> over the reduced word — valid on every PREFIX of a lifted search path. Correctness never
> depends on spine choice or tautness.

Consequences (same note §6): word budget `W(U) = floor(U / g_min) + 1` — under any cost bound U
only finitely many words matter: an **explicit termination budget**. Slide-friendly formula box:
`length(route in class h) ≥ g_min · (‖h‖ − 1)` and `word budget = ⌊U/g_min⌋ + 1`.
Verified test anchor (same note §10, T-T31): disk r = 1 mm, terminals ±3 mm; L(k) table
`{9.478, 15.761, 22.044, 28.328, 34.611, 40.894} mm` for k = 1..6; per-letter increment exactly
2π·1 mm; helper verified to ~1e-12 against closed form.

### 3.2 Tangent-chord Laplacian (the convex-geometry core)
Sources: `C:/Users/Davi/loom/dave/crates/realize/src/funnel.rs` (module doc + `t_t1_fd`);
summary claim in `ceiling-router-vault/Wave6/BRIEF.md` untouchable #3.
- The taut path in a fixed class is **straight tangent chords joined C¹ by clearance-cap arcs**
  (T1.2). **The wrap angles ARE the gradient: ∂L/∂R_v = wrap angle at v** (T1.3).
- **The Hessian of path length in the clearance radii is the tangent-chord Laplacian** (T1.4) —
  closed form, making length a convex function of the radii ⇒ joint width+clearance+routing
  optimization is tractable.
- Verification (honest, layered): the proof campaign's closed-form test hit **4e-11**; the
  shipping algorithmic funnel pins gradient = wraps by finite differences at **1e-6 relative**
  and Hessian = tangent-chord Laplacian at **1e-4 relative** (h = 100 nm central differences,
  FD noise floor ~**1e-8**); eigenvalue pins 0.2526 / 0.7540 live in `t_t1_fd`.
  The standing one-line summary of record (BRIEF): "verified to 1e-8."
- Every tangent FEASIBILITY verdict is exact i128 (`d²` vs `(r ∓ r′)²`) — floats never decide.
Slide-friendly formula box: `∂L/∂R_v = φ_v (wrap angle)` · `∇²L = tangent-chord Laplacian ⪰ 0`
`⇒ L(R) convex ⇒ joint (width, clearance, route) optimization tractable`.

### 3.3 The two-net dominance counterexample (kills width-first pipelines)
Source: `C:/Users/Davi/loom/dave/EXPANSION.md` (w5, "DOMINATE-1", lines ~721–728 and ~894–910);
scoreboard row `dominate`.
- The instance: two nets through a channel edge of length **1.750 mm**.
- **Width-first twin** (widths frozen to nominal first, then route): demand
  **1,850,001 nm > 1,750,000 nm** capacity ⇒ **CERTIFIED INFEASIBLE** (exact integer cut).
- **Joint synthesis** (widths optimized WITH the route): chain row (T2.1′) finds
  "nets [1, 2] demand 1.850 mm across edge of length 1.750 mm" and applies **joint widths
  [net 1: 400,000 nm, net 2: 600,000 nm]** ⇒ **GREEN: 100 %, 0 DRC, wire 44.900 mm vs
  certified LB 44.00 mm (gap 2.0 %)**, hash `a24961c22bc863ea`, deterministic ✓.
- Both directions are pinned permanently in `dave/tests/dominate.rs` (DOMINATE-1).
- Slide phrasing: same board, two pipelines — the standard order **provably fails** (and our
  own certifier proves it), the joint order routes it. Staged pipelines are dominated,
  constructively.

### 3.4 GPU fixpoint/determinism theorem
Source: `C:/Users/Davi/loom/ceiling-router-vault/Wave6/GPU-DESIGN.md` (§ "GAMER-style wavefront
relaxation" + §4.2); independently re-proved by the adversary
(`ceiling-router-vault/Wave6/GPU-ADVERSARY.md`, confirmed list in WAVE6 §3).
> With double-buffered (Jacobi) min-plus relaxation over non-negative edge costs, the converged
> distance field is the **unique least fixpoint of an exact min-plus system** and is therefore
> **schedule-independent** — the same bits regardless of thread order, tile shape, workgroup
> size, or how many extra rounds you run. Every intermediate dist[i] is a left-to-right f64 fold
> of some source→i path; the iterates are monotone non-increasing over a finite set of path-fold
> values, so the fixpoint is a min over an order-independent set — bit-well-defined.
- Path extraction is a **pure function of the converged field** (walk bit-equal predecessor
  candidates in fixed order; strictly positive edge costs guarantee termination).
- Trust boundary (WAVE6 ADV-10): **GPU proposes, CPU disposes** — all accept-deciding conflict
  scans are pinned to CPU `ctx::conflicts`; certificates and verification never move to the GPU.
  A GPU defect can waste time; it can never fake a legal board.
Slide-friendly formula box: `d* = least fixpoint of  d[v] = min(d[v], min_u d[u] + c(u,v))`
`⇒ bits independent of schedule ⇒ GPU timing cannot change any answer`.

---

## 4. Ceiling Router — internal 21-board benchmark (seed 42)

Source: BENCH (table of record) + scoreboard.json. GREEN = 100 % completion AND 0 DRC measured
by dave-verify (quadratic, exact i128, strict-<) on the RE-PARSED EMITTED FILE, never router
state. `det ✓` = same-seed re-route + re-emit byte-compare.

- **21 boards: 17 GREEN + 4 CERTIFIED** (see §0.1 for the split of record).
- All 21 rows `det ✓`. All 21 routing/certificate hashes committed and pinned.
- **Median gap of GREEN rows: 5.4 %** vs certified lower bounds (computed §0.3).
- Highlight rows (exact values from BENCH):

| board | what it shows | result |
|---|---|---|
| escape16 | BGA-style pin escape, 14 vias | GREEN, gap 23.7 %, 2.6 s |
| diffpair | coupled pair + verified skew | GREEN (LB degenerate ⇒ gap column outlier) |
| buried4l | blind/buried via discipline, 4 layers | GREEN, gap 3.4 % |
| busxtalk | crosstalk field steering | GREEN; PSD aggregate drops 9.1 % vs control (BENCH crosstalk table) |
| dominate | the two-net counterexample, live | GREEN 100 %, gap 2.0 % (§3.3) |
| choke3 / choke5 / choke2l | impossible channels | CERTIFIED infeasible (cut certificates) |
| z90cert | impossible impedance window | CERTIFIED: "raise h from 100 µm to ≥ 666.7 µm" — a priced repair (BENCH Level −1 section) |

- Wall times range 44 ms (padneck) to 37.2 s (escape25) — plain CPU (BENCH wall column).

---

## 5. Ceiling Router — the 10-board real-world gauntlet (honest baseline)

Source: WAVE6 §1.1 (2026-07-17, seed 42, `--master on --max-iters 200`, timeout 1500 s), plus
the two BENCH-* vault docs. Ten real open-hardware boards pulled from GitHub (retro computers,
FPGA boards, DDR memory testers, a laptop mainboard, an industrial tester), auto-ingested.

**Score line (state it verbatim, it IS the honesty): located 10/10 · parsed 10/10 ·
ROUTED 1/10 · fab-clean 0/10.**

| # | board | layers | nets | verdict | binding constraint |
|---|---|--:|--:|---|---|
| 1 | omega | 2 | 407 | UNRECORDED (honesty-ledger H-1: result row missing — recorded as a debt, not hidden) | baseline debt |
| 2 | ecp5-mini | 4 | 149 | **UNDECIDED — 92.6 %** (details §5.2) | BGA fanout endgame |
| 3 | orangecrab | 6 | 169 | TIMEOUT (1500 s) | 3.5-mil rules, BGA-381 |
| 4 | jetson-orin | 8 | 799 | TIMEOUT (1500 s) | scale wall: 1 iteration > 600 s at 7.53 M nodes |
| 5 | virgo (laptop mainboard) | 10 | 1517 | UNDECIDED (grid refused pre-clamp) | 36 M-node grid vs 8 M cap |
| 6 | rdimm-ddr4 | 12 | 919 | INCOMPLETE (run in flight at agent cutoff) | 145 µm clamp is coarse |
| 7 | sodimm-ddr5 | 12 | 762 | UNDECIDED (grid refused pre-clamp) | grid cap |
| 8 | lpddr4 | 8 | 670 | TIMEOUT (contention-noisy) | scale wall |
| 9 | zynq-dft | 8 | 302 | INCOMPLETE | run alive at cutoff |
| 10 | cnh | 4 | 764 | **ROUTED — 100 %** (details §5.1) | first full auto-ingest ROUTED |

- The binding constraint on the big boards is the **8,000,000-node lattice cap** and the
  **sequential negotiation A\*** (~99 % of route wall) — WAVE6 §1 item 1. This is the measured
  motivation for the GPU program (DECISION-GPU-FIRST), not an excuse.
- Tone: this table is presented AS the credibility — a system that reports TIMEOUT, UNDECIDED,
  and UNRECORDED about itself is a system whose ROUTED means something.

### 5.1 CNH industrial tester — the full success
Source: `ceiling-router-vault/Wave6/BENCH-cnh.md`.
- Board: CNH Functional Tester (TRISON SOLUTIONS, ships unrouted), 203.2 × 165.1 mm, 4 copper
  layers, **764 nets**, 976 pads, 81 footprints.
- Result: **ROUTED, 100.0 % completion, 0 dave-DRC, 0 opens, 237 s wall**, 5,478.7 mm wire,
  5 vias, certified LB 4,526.35 mm ⇒ **21.0 % gap**.
- **KiCad 10.0.3's own engine on our output file: 0 unconnected** — genuinely zero (power nets
  routed as copper tracks; nothing depends on the stripped pour). The referee is not our code.
- Honest caveat (use it): **26 KiCad-real violations under the board's own rules**, all
  root-caused to rule classes dave doesn't yet model (13 footprint-internal keepouts, 11
  hole-clearance, 2 hole-to-hole) — assigned to named milestones (WAVE6 M5.4 / M6 P1).
- Also beats the wave-5 manual-surgery run (5,478.7 mm / 5 vias vs 5,521.2 mm / 8 vias).

### 5.2 ecp5-mini — the honest refusal at a 256-ball BGA
Source: `ceiling-router-vault/Wave6/BENCH-ecp5-mini.md`.
- Board: ECP5 Mini rev 0.2 (Josh Johnson, open hardware), 4 layers, 149 nets, real 5-mil rules.
- Result: **UNDECIDED (honest refusal) at 92.6 % completion**, 5 opens, 31 dave-DRC, 7.3 % gap,
  182 vias, 1,642.6 mm wire, 948 s. Refusal reason carried verbatim ("budget spent … to
  proceed: raise --max-iters, enable --master, or split the board").
- Trajectory: wave-5 manual surgery 79.1 % → 91.9 % (master 400); auto-ingest now **92.6 %**,
  opens down 6 → 5. Opens stuck at the BGA fanout endgame — say so.
- Honest discrepancy, flagged openly (H-8): dave counts 5 opens; KiCad counts 22 signal
  unconnected — a pad-entry connectivity-semantics audit is on the books.
- Comparison point for the shipped human routing of the same board (numbers mined from the old
  deck `build_pptx.py` line 609, which rendered the shipped file): **human: 3,883 segments,
  210 vias** (days-to-weeks of expert work) vs **dave: 1,413 segments, 177 vias** in that run.
  Use only as texture with the caveat "shipped-file statistics"; the current run of record is
  the 92.6 % one above.

---

## 6. Ceiling Router — GPU results (Wave-6 M0/M1, RTX 3090, 2026-07-18)

Source: M1-STATUS (integration gate of record) + WAVE6 §3.

- **Bit-exactness: 46,080 / 46,080 adversarial test vectors GPU == CPU to the bit**
  (bit-compare matrix, 0 mismatches, re-confirmed at the gate; commit `ecc0de6`).
- **Exact conflict scan: list equality (order AND multiplicity) with the trusted CPU scanner
  `ctx::conflicts` on all 21 / 21 committed boards** (dense cases: escape25 19,510 records;
  channel 103,043; fanout2l 17,911).
- **G-BIT: 21 / 21 committed routing hashes byte-identical** after the entire wave-6 M0+M1
  landing — the default path provably untouched (field-level comparator vs the committed
  scoreboard; only wall-clock telemetry moved).
- **Big-grid proof at laptop-mainboard scale: 36 M-node (Virgo) arena, 19,954,405,488 bytes
  actual residency proven on the 24 GB card** (WDDM-safe); config-gated 64 M-node cap; the
  flag-off 8 M cap untouched.
- Test totals at the gate: dave-gpu 31/31 green (GPU feature build), dave-run 15/15, fabgate
  10/10, space 43/43, router 40/40, xtask ci all gates green.
- **Honest RED, shown proudly:** measured sweep bandwidth 278 GB/s effective vs the 400 GB/s
  gate at virgo-36M — cause traced (kernel traffic vs model, not dispatch overhead), the
  pre-committed CUDA trigger NOT tripped, pre-registered remedy (workgroup-f64 tiling; probes
  already PASS). Rounds-to-converge measured: 1071 (1 M window) / 1672 (4 M) / 3301 (36 M),
  PROVISIONAL until M4 tunes.
- **Speedup claims of record (WAVE6 §3 — all older figures retracted):** bench-scale ≈ 4–6×
  end-to-end / 10–15× on route(); Virgo-class **≥ 20× guaranteed-by-gate, 40–120× expected**
  (PROVISIONAL — a model until measured). **The "100–400×" figure is RETRACTED — by our own
  adversarial red-team.** The adversary's verdict on the GPU design: SOUND-WITH-AMENDMENTS,
  16 normative amendments applied (ADV-01…ADV-16). Use the retraction as the culture beat.
- Stage-6 fab gate exists and was measured: full 21-board `--fabgate` leg = 7 Pass / 9 Fail /
  1 Unavailable (M1-STATUS §1, M0b) — KiCad's own DRC wired in as the outside referee.

---

## 7. Lightning Radar — route every number to BRIEF(radar)

FACTS does not restate the radar brief; cite `LIGHTNING-RADAR-BRIEF.md` sections directly.
Quick index of the numbers builders will need (all verified present in the brief):

| topic | numbers | BRIEF § |
|---|---|---|
| Threat bands | stealth shaped for ~2–18 GHz; hypersonics Mach 5+ | §2 |
| Lightning source | ~50 strikes/second worldwide; sferics strong in VLF/HF | §1, §6.4 |
| Starlink | Ku ~12 GHz, OFDM pilots; plasma-sheath boundary (NOT the hypersonic layer) | §6.1 |
| HF | 3–30 MHz, 10–100 m wavelengths, resonance region, 1000+ km skywave | §6.2 |
| Bistatic geometry | R_t + R_r = c·τ ⇒ prolate spheroid; f_B = −(1/λ) v·(û_t + û_r); σ_fwd ≈ 4πA²/λ² | §9.1 |
| Link budget | P_r = P_t G_t G_r λ² σ_B / ((4π)³ R_t² R_r² L_sys) | §9.2 |
| Timing | δR = c·δt; 1 ns ≈ 0.30 m; coherent gain ≈ N; processing gain ≈ B·T; CSAC + GPSDO | §9.3, §12 |
| TEC | Δρ = (K/f²)·TEC, K ≈ 40.3 m³/s²; 1 TECU = 10¹⁶ el/m² ≈ 0.16 m @ L1 (1.575 GHz) | §9.4 |
| Tomography | m_p = ∫ κ δn_e dl; m = Ax + n; x̂ = argmin ‖Ax−m‖²_Σ + λR(x) | §9.5 |
| Fresnel wall | r_F = √(λd₁d₂/(d₁+d₂)); 10 kHz ⇒ λ = 30 km; D = 1500 km ⇒ r_F ≈ 106 km; ~100–300 km pixels | §9.6 |
| Cadence | minute-scale, storm-dependent; Mach 6 ≈ 2 km/s ≈ 120 km/min ≈ one cell per refresh ⇒ glimpses, never a shape, never a track | §9.6 |
| Cramér-Rao | F = (1/σ_n²)AᵀA; Cov(x̂) ⪰ F⁻¹; envelope = publishable deliverable | §9.7 |
| The kill number | wake at ~20–40 km vs waveguide sensing the D-region lower boundary ~60–90 km ⇒ subionospheric-VLF-path mechanism (early/fast-like), not overhead tomography | §9.7, §14 |
| Detection ladder | 3 rungs; claim rung 1, earn rung 2, never claim rung 3 | §8 |
| Processing IP | 5-part chain; Doppler tuned Mach 3–20 (aircraft filters DISCARD hypersonic returns); track-before-detect; ML classifier; everything upstream is procurement | §11 |
| Hardware | lean node ~$6,500 (RTL-SDR V4 ×2 + SpyVerter, CSAC SA65 master, GPSDO others); 4-node fleet ≈ $29,000; 8–16-node array, 500–2000 km baselines, $150,000–300,000 (Phase-II, baseline NOT a tuning parameter); VLF-only nodes $100–300 | §12 |
| Software | GNU Radio, KrakenSDR heimdall/krakensdr_pr, pyAPRiL, GNSS-SDR, VARION/GRITI — all open-source | §12 |
| Funding | DoD SBIR Phase I; honest 25–35 % odds WITH a working prototype; Phase-I/Phase-II bifurcation; Palantir "JJ" = won relationship to reopen after graduation | §13 |
| Kill conditions | scientific kill + GNSS-TEC fallback; sync kill (show coherence FIRST); SNR kill; scope discipline (ONE end-to-end detection) | §14 |
| Paper plan | Phase 0 kill-search (Cummer & Inan late-1990s Radio Science, Stanford VLF lineage); Phase 1 forward model + envelope; Phase 2 flare validation (GOES ground truth, 2026 ≈ solar max); Phase 3 future-work naming | §15 |
| Public data | WWLLN / GLD360, Blitzortung, Stanford AWESOME lineage, IGS GNSS-TEC, GOES — Phases 0–2 need NO hardware | §15 |
| Co-author targets | Morris Cohen (Georgia Tech), WWLLN group (U. Washington), Steve Cummer (Duke), MIT Haystack — approach with the FINISHED Phase-1 artifact | §15 |
| Venue | AGU Fall Meeting 7–11 Dec 2026, abstract deadline ≈ **Aug 5, 2026**; fallback Radio Science / JGR Space Physics + ESSOAr/arXiv preprint | §15 |
| Extension seed | Luxembourg effect **1933** (~90 years old), HAARP, natural early/fast VLF events — [ESTABLISHED] | §16.1 |
| Extension math | δσ ∝ χ·|E_p|²; J_cross ∝ χ·|E_p|²·E_probe; m_ij ∝ ∫ χ A_i B_j dV; bilinear inverse ↔ phase retrieval/ptychography; χ̂ = argmin ‖χ‖₁ | §16.5 |
| Extension kill + rescue | single-sferic energy per crossing volume; existence proof = early/fast events at the top of the strike distribution; √N stacking of millions of daily coincidences | §16.6 |
| Relaxation observable | τ_e microseconds (electron temperature) → τ_chem tens of seconds (attachment chemistry); pump-probe delay maps h(r, Δt) | §16.4–16.5 |
| Horizon ideas (named only) | full-waveform waveguide holography; Schumann-resonance eigenmode seismology (~7.83 Hz + harmonics) — [SPECULATIVE] | §16.7 |
| Genius synthesis | 5 base + 5 extension points; unifying line: "not more power aimed at the problem — a change of physical regime that turns the hard target into the easy one" | §17 |
| Epistemic ledger | the four tags and exactly what carries each | §19 |

**Law: the epistemic tags [ESTABLISHED] / [NOVEL] / [SPECULATIVE] / [OPEN/KILL] must appear ON
the radar slides** (deckkit `tag()` chips), and speaker notes must coach why (protects against
ionospheric physicists + DoD technical evaluators; conflating detection with tracking or
SPECULATIVE with ESTABLISHED is the fastest way to lose them — BRIEF §0).

---

## 8. Asset inventory (existing figures — reuse allowed)

All in `C:/Users/Davi/loom/video/pptx_assets/`:

| file | content | natural slide |
|---|---|---|
| `pcb3d.png` | real routed board exploded in 3D by copper layer | router 3D slide |
| `cnh_full.png` | CNH board render (real routed output) | CNH result |
| `ecp5_dave.png` | dave's ecp5-mini routing render | ecp5 result |
| `ecp5_human.png` | the shipped human ecp5 routing render | ecp5 side-by-side |
| `bm4.png` | benchmark board render (unassigned; optional texture) | internal results |
| `ellipsoid3d.png` | bistatic iso-range ellipsoid in 3D | radar math I |
| `waveguide3d.png` | Earth–ionosphere waveguide 3D (strike, sferic path, wake) | modality 4 |
| `voxel3d.png` | cross-modulation intersection-voxel 3D | extension mechanism |

New figures: see `NEW-FIGURES.md` (max 6, dark bg #0b0e13, deckkit palette).

---

## 9. Tone Law reminders that bind every number above

- The words **"prodigy"**, **"genius" (about Dave)**, and **"Amin"** appear in ZERO visible
  slide text. ("genius" about the WORK is permitted by the spec's §4 framing — apply it to
  ideas, never to the presenter.)
- Anger = dates + facts + firm professional language. The June 11 / June 27 / July 21 rail and
  the purchased-vs-delivered table do the work. No adjectives doing a fact's job.
- Numbers that are debts (UNRECORDED, TIMEOUT, RED 278 GB/s, RETRACTED 100–400×, 26 KiCad-real,
  5-vs-22 discrepancy) are shown deliberately: the honesty IS the pitch.
