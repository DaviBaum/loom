# BLUEPRINT.md — slide-by-slide plan for `TwoPrograms-Polygence.pptx`
*Author: blueprint architect, 2026-07-21. Spec of record: `C:/Users/Davi/loom/video/THE-PROMPT.md`
(+ RAW-REQUEST Parts D/E). Facts of record: `C:/Users/Davi/loom/video/pptx_assets/FACTS.md` and
`C:/Users/Davi/loom/video/LIGHTNING-RADAR-BRIEF.md`. 60 slides, 8 independent section modules.*

---

## A. The narrative arc (why the deck is shaped this way)

The deck is one continuous argument in four movements:

1. **The account (slides 1–7).** Open composed. Establish what was purchased and promised
   (including the on-record "something new" agreement and, institutionally framed, how highly
   Polygence's own admission assessment ran), then let the **dated timeline** (Jun 11 → Jun 27 →
   Jul 21) and the **closing clocks** (college essays, AGU ≈ Aug 5) state the grievance without
   a single adjective. The pivot lands on slide 5: *I didn't wait — I built two research
   programs.* **This is where the two projects enter the narrative** (§2b of the spec): each one
   is introduced as the answer to one half of the situation — the Ceiling Router as the project
   that can still produce a publication IN TIME, the Lightning Radar as the "something new"
   Polygence already agreed to. The ask is previewed immediately (slide 6) so every later slide
   reads as evidence, and slide 7 sets the dual-audience + epistemic-tag contract so the deep
   dives are graded by the right rules.
2. **Program One, zero → expert → proof (slides 8–28).** Teach PCB routing from nothing, land
   the trust problem, state route-or-certify, then the four ideas WITH the actual math, then the
   system laws, then results in escalating credibility: internal scoreboard → real-board
   gauntlet WITH the honest failures → CNH full success → ecp5 honest refusal → 3D artifact →
   the scaling wall → the GPU theorem and hardware results → the retraction-culture beat → the
   EDA-field pitch → Track-A close naming Faisal.
3. **Program Two, zero → expert → horizon (slides 29–53).** Same discipline, new field: radar
   from nothing, the inversion, the un-switch-off-able criterion, two principles, four
   modalities, the fusion thesis; then the math (geometry, link budget, timing, TEC, tomography,
   Fresnel wall, ladder, Cramér-Rao, kill conditions), the IP, hardware/cost, funding, and the
   paper plan; then the [SPECULATIVE] extension properly fenced, the genius synthesis, the
   epistemic ledger, and Track-B close naming Cody.
4. **The deal (slides 54–60).** Two tracks with dates, the deliberately-lean two-mentor ask,
   mentor cards (credential slots in notes only), the fairness account (purchased vs delivered,
   date-anchored), what Polygence gains, and a firm, composed close with this week's actions.

Emotional throughline: **composed accountability → earned authority → generous confidence.**
The frustration is expressed early, factually, and then *converted* — every subsequent slide is
"what mentored months should have looked like." The audience should end feeling the displeasure
AND wanting to say yes.

## B. Build contract (binding on every section builder)

- One module per section, `C:/Users/Davi/loom/video/pptx_assets/sections/sec_<NN>_<name>.py`,
  `from deckkit import *`, define `build()` that adds slides in order. NEVER call `prs.save()`;
  NEVER edit `deckkit.py`. Local helpers in your own file are fine.
- **Every slide gets `notes=`** on `new_slide()`/`section()` — delivery coaching, not a script
  dump: where to slow down, where to be firm, what to say aloud vs leave on the slide.
- **Every slide gets a visual element** (diagram/table/chips/timeline/figure) unless marked
  `TEXT-ONLY` below. Use deckkit primitives (`panel/box/line/dot/polyline/table/chip/tag/
  mathbox/pic`) and the palette (YELLOW router-accent, CYAN radar-accent, GREEN success/ask,
  RED grievance/kill, PURPLE speculative/GPU, ORANGE warning/honest-limits).
- **Numbers:** only from FACTS.md or LIGHTNING-RADAR-BRIEF.md. If it's not there, it's not on
  the slide. Radar slides carry their epistemic `tag()` chips.
- **Tone Law:** no praise-of-Dave on slides; the words "prodigy" / "genius" / "Amin" appear in
  ZERO visible slide text — no exceptions, not even "genius" about the work (the genius-level
  intensity is carried by the content and coached in speaker notes, where saying it ALOUD is
  fine); grievance = dates + facts, composed but felt. Slides listed with a TONE flag below
  have extra constraints — follow them exactly.
- Self-test per the build-system instructions (import + build + save a throwaway pptx, then
  delete it). Do not reuse the old decks' wording/structure; FACTS-mined numbers only.
- Titles below are the intent; builders may polish phrasing but must preserve meaning and tone
  flags. Do not renumber slides; cross-slide callbacks ("remember this wall") depend on order.

Mandatory-beat checklist → slides: dated timeline + the responsible-redirect context **(3)** ·
admission contrast, institutional, no quotes **(2, 4)** · composed-but-felt annoyance **(3, 4, 58)** · zero-to-expert with real math
**(9–18, 30–42, 47–50)** · genius/revolutionary/future at pitch energy **(27, 51)** ·
dual-audience discipline **(7 + notes everywhere)** · epistemic tags on radar slides **(29–53)** ·
lean two-mentor ask + "one mentor per project is deliberate" **(6, 56)** · mentor cards without
credentials, slots in notes **(28, 53, 57)** · concrete next steps incl. AGU ≈ Aug 5 **(55, 60)**.

---

## C. The slides

### MODULE `sec_10_opening` — the situation, the pivot, the ask preview (slides 1–7)

**1 — Title: "Two Research Programs — and the Mentorship to Finish Them"**
- Purpose: open composed, confident, forward-looking; zero grievance yet.
- Beats: kicker "RESEARCH PORTFOLIO + MENTORSHIP PROPOSAL"; subtitle naming both programs in one
  breath (a certified PCB autorouter approaching the paper stage; a passive-radar research
  program built from first principles) and the destination (two specific mentors, two
  publications); byline "David Baum · Polygence student · 2026".
- Visual: deckkit polyline "trace" motif (the section() style rails) — clean, no figures.
- Notes: one aloud line: "I have two research programs and one concrete proposal. I'll teach you
  both from zero, show you real results, and end with exactly what I'm asking for." Calm tempo.
- TONE: no self-description of any kind; the title sells the work, not the person.

**2 — "What was purchased — and what was promised"**
- Purpose: establish the contract before the breach; land the investment scale and the
  "something new" promise; first half of the admission-contrast beat.
- Beats: (a) my family made a real financial sacrifice for one specific service — mentored
  research that produces a publication in time for college applications; (b) at the admission
  interview I asked to work on **something new — a project I hadn't worked on before — and
  Polygence said yes**; that agreement is on the record and matters at the end of this deck;
  (c) Polygence's own assessment of me at admission was as strong as their process produces —
  *their* judgment, on *their* record (no quoted words, ever); (d) one-line expectation panel:
  prompt, expert mentorship, delivered on a timeline that produces a real result.
- Visual: two stacked panels "PURCHASED" / "PROMISED" with a GREEN check rail; no numbers
  invented for the payment — scale is conveyed by the word "sacrifice" and by the later
  purchased-vs-delivered table.
- Notes: coach — deliver (c) in one sentence, flat tone, and move on; do NOT quote anything;
  if asked, "you have your own interview records." Slow, factual.
- TONE: CRITICAL — no praise quotes; institutional framing only ("Polygence's own assessment of
  me at admission").

**3 — "What actually happened: June 11 · June 27 · July 21" (THE timeline slide)**
- Purpose: the mandated dated-timeline beat; the grievance in checkable form.
- Context beat (one line above the rail — the responsible-redirect story, spec §2): I came in
  with a paper idea, did the diligence, and found it **wasn't original enough to publish** — so
  the responsible move was to change direction, and changing direction required my mentor. That
  is why the meeting I was chasing below was **time-critical from day one**.
- Beats (exact dates, FACTS §1): **Jun 11** mentor assigned → **Jun 27** first meeting, 16 days
  later, and I had to chase it (the mentor never initiated contact); the meeting was about him —
  his background filled the session, my project was not discussed, I left with no plan →
  **Jul 21 (today)** second meeting, ~24 days — nearly a full month — after that wasted first
  one → net line: **~6 weeks from assignment to any useful direction, zero research progress
  delivered — and counting.**
- Visual: horizontal date rail (deckkit line + dots + date boxes), gap spans annotated "16 days
  (chased)" and "~24 days (stalled)"; RED accent.
- Notes: the most important delivery coaching in the deck — even voice, no editorializing; read
  the dates and let them sit; the phrase to say once: "these dates are checkable." Do NOT say
  "a month before first contact" (it was 16 days; the month is between the meetings).
- TONE: CRITICAL — composed accountability; facts carry all the anger; no name-calling; the
  self-absorption is *inferred* from "the session was about him; my project wasn't discussed."

**4 — "What the delay costs: the windows are closing"**
- Purpose: the harm, concretely; complete the admission-contrast beat; the publish-NOW imperative.
- Beats: clock cards — NOW (college essays begin; school returns) → **≈ Aug 5** (AGU abstract
  deadline for Program Two, FACTS §7 venue row) → fall (the realistic submission window for
  Program One's paper) → application deadlines (results must EXIST by then — name the season,
  not invented month figures); contrast strip:
  "Polygence's assessment of me at admission" vs "what has been delivered since June 11" — the
  gap is the point; closing line: **I need to publish something now. This risk is the program's
  doing, and the program can still fix it.**
- Visual: 4 clock cards with arrows + a two-cell contrast strip.
- Notes: firm here — this is the one slide where the displeasure is named out loud: "I want to
  be direct: this has been unacceptable, and I'm saying so with dates rather than adjectives."
  Then immediately pivot forward.
- TONE: felt but composed; "unacceptable" is allowed; no sarcasm, no exclamation marks.

**5 — "What I did with the six weeks: I built two research programs"** (the pivot; the projects enter)
- Purpose: §2b entry point — grievance becomes evidence; both projects introduced as the two
  halves of the remedy.
- Beats: left panel PROGRAM ONE — Ceiling Router: a PCB autorouter that must route perfectly or
  prove nobody can; ≈ 65,000 lines of Rust across two workspaces; 21-board internal benchmark
  (17 routed perfect + 4 certified infeasible); real open-hardware boards incl. a 100 % KiCad-
  confirmed success; GPU engine bit-exact on real hardware (46,080/46,080); **status: nearing
  the paper-writing stage — the in-time publication** (FACTS §2–6). Right panel PROGRAM TWO —
  Lightning Radar: passive sensing of stealth + hypersonics from signals already in the sky; the
  novel core: lightning as a free, continuous, unjammable tomographic illuminator; full research
  program with math, hardware plan, funding path, and named kill conditions; **status: the
  "something new" Polygence agreed to — hugely valuable to me personally, on its own honest
  clock** (FACTS §7). Bottom line: "That is six unmentored weeks. The question this deck
  answers: what should mentored weeks look like?"
- Visual: two program panels (YELLOW / CYAN) with status ribbons; small thumbnails allowed
  (`cnh_full.png`, `waveguide3d.png` at low height) for visual pull.
- Notes: energy rises here; pride goes to the WORK ("the system", "the program"), never the self.
- TONE: no self-praise; let the counts speak.

**6 — "The ask, up front: two mentors, no additional cost"**
- Purpose: state the full ask before the deep dives so everything after reads as evidence.
- Beats: Track A — Ceiling Router → research paper in time for applications → **Faisal**;
  Track B — Lightning Radar → feasibility study done right → **Cody**; both at no additional
  cost; one line on leanness: "One mentor per project — a deliberate choice, defended near the
  end"; one line on fairness: "the remedy that makes the last six weeks right, not an upsell";
  closer: "The rest of this presentation is me earning this."
- Visual: two track cards with mentor nameplates (names + project only — NO credentials);
  GREEN accent.
- Notes: name both mentors aloud, slowly; flag that you researched Polygence's own mentor pool
  to choose them (details come at the mentor cards); do not oversell here.
- TONE: confident, not pleading; "remedy," not "compensation demand."

**7 — "How to read this deck: two audiences, one honesty standard"**
- Purpose: install the dual-audience contract + the epistemic-tag legend before any content.
- Beats: persona A — the research checker (wants precise novelty claims, stated limits, kill
  conditions; hates overclaiming); persona B — the head of the field (EDA head for Program One,
  radar head for Program Two; wants to hear why this is the future and why it's hard to copy);
  promise: every claim in this deck is built to satisfy BOTH at once; tag legend chips:
  [ESTABLISHED] GREEN · [NOVEL] YELLOW · [SPECULATIVE] PURPLE · [OPEN/KILL] RED — "on the radar
  slides, every claim carries its tag; that discipline is the credibility" (BRIEF §0).
- Visual: two persona panels + the four tag chips (deckkit `tag()`).
- Notes: say: "if at any point I blur what's proven with what's hoped, that's a bug — call it."
- TONE: sets rigor without self-congratulation.

### MODULE `sec_20_router_zero` — PCB routing from zero to the thesis (slides 8–13)

**8 — SECTION DIVIDER: "Program One — The Ceiling Router"** (deckkit `section()`, YELLOW)
- Sub: "An autorouter that must either route your board perfectly — or hand you a checkable
  proof that nobody can. From zero to the math, then real boards."
- Notes: reset tempo; "assume I know nothing about electronics — good, that's where we start."

**9 — "From zero: what a printed circuit board is"**
- Beats: copper/fiberglass sandwich; pads, traces, vias, nets defined in one line each; the
  boards in this deck: 2–12 copper layers, 149–1,517 nets (FACTS §5 table).
- Visual: cross-section diagram built from deckkit panels (layer stack, via bar, pad callout).
- Notes: 30 seconds max; the only goal is vocabulary.

**10 — "The routing problem, precisely"**
- Beats: GIVEN placement + netlist + rules (width, clearance, via sizes) / FIND geometry
  connecting every net violating nothing; success is binary — 99 % legal = illegal; a fab will
  happily manufacture a short circuit; framing: a geometric packing problem where every routed
  net becomes a wall for the next.
- Visual: top-view mini-board diagram (two nets, obstacle, clearance halo) in deckkit shapes.
- Notes: emphasize the binary-ness; this is what makes "proof" the right currency later.

**11 — "Why it's hard — and 65 years of coping (1961 → today)"**
- Beats: NP-hard; no safe net ordering; the last few nets hold most of the difficulty; Lee maze
  search
  (1961) → rip-up & retry → negotiated congestion (PathFinder, 1995 — the best known scheme; we
  keep it and add guarantees); all of it heuristic: no completion guarantee, no impossibility
  proof, no optimality bound (FACTS §2 background).
- Visual: maze-wavefront grid (deckkit boxes with step numbers) + one-line era timeline; plant
  the callback: "one cell at a time — an inherently sequential chain. Remember that; it returns
  as the scaling wall."
- Notes: keep the history to 40 seconds; the callback line is load-bearing for slide 25.

**12 — "The real problem is trust, not search"**
- Beats: what routers say today: a completion percentage — never WHICH nets failed, WHY they
  failed, or whether completing was even possible (no invented example statistic on the slide);
  thousands of output traces each needing human review; one missed violation = a respin (weeks +
  real money); the industry's equilibrium: the autoroute button gathers dust; the tell: chip
  routing went fully automatic — because every constraint there is machine-checkable; diagnosis
  panel:
  **a trust problem** — if output carried machine-checkable proofs, verification would cost
  seconds, not days.
- Visual: two contrast panels + diagnosis banner.
- Notes: this is the pitch fulcrum for the EDA-head persona; slow down on the chip comparison.

**13 — "The thesis: route-or-certify — three honest outcomes, nothing else"**
- Beats (FACTS §2): ROUTED — 100 % of nets, 0 violations, re-verified by an independent exact
  checker on the emitted FILE, plus a certified optimality gap; CERTIFIED INFEASIBLE — a proof
  no legal routing exists, in integer arithmetic anyone can redo, **plus a priced repair menu**;
  UNDECIDED — the honest middle, carrying its true reason and a retry hint, never a fake success
  (test-enforced). Positioning line (checker-safe, FACTS §0.4): "we have not located a shipping
  router, commercial or open-source, that offers the second outcome at all."
- Visual: three outcome pillars (GREEN/RED/ORANGE).
- Notes: "three outcomes" said slowly; flag that the honest-refusal law later catches a real bug
  in our own code — promise the story.

### MODULE `sec_30_router_ideas` — the four ideas, with the math (slides 14–18)

**14 — "Four ideas make the contract possible"** (map slide)
- Beats: 1 infeasibility certificates (the proof of "no") · 2 homotopy + T3.1 (the license to
  stop searching) · 3 the convex-geometry core (the geometry that makes width+route joint
  optimization tractable) · 4 joint synthesis dominance (why the standard pipeline is beaten,
  with a counterexample) — one line each + how they interlock (certificates need the search to
  be exhaustive-up-to-classes; T3.1 bounds the classes; convexity prices the widths; dominance
  justifies doing it jointly).
- Visual: 4-box diagram with connecting arrows.
- Notes: this is the "you can check me" tour map for the research checker.

**15 — "Idea 1: proving a board impossible — the cut certificate"**
- Beats: draw a boundary; some nets MUST cross (pins on both sides); the boundary has finite
  room at legal width + clearance; demand > capacity ⇒ no legal routing exists, in integer
  nanometers; asymmetry: FINDING the cut is hard (LP duality / Farkas witnesses), CHECKING it is
  grade-school arithmetic — that asymmetry is why a proof is valuable; the same duals price the
  smallest repairs — "failure with a price list, not a shrug." Real certificate example
  (FACTS §4): z90cert — impedance window proved empty, repair priced: "raise dielectric height
  100 µm → ≥ 666.7 µm."
- Visual: cut diagram (nets crossing a dashed boundary) + mathbox `demand > capacity ⇒
  INFEASIBLE (exact integers)`.
- Notes: for the checker: "every certificate is re-derived by an independent verifier before we
  are allowed to claim it."

**16 — "Idea 2: homotopy classes + the T3.1 finiteness theorem"**
- Beats (FACTS §3.1): routes that slide into each other without crossing an obstacle = one
  class, encoded as a reduced word; **T3.1: every route in class h has length ≥ g_min·(‖h‖−1)**
  (and the sharper per-letter sum, valid on every prefix); therefore under any cost bound U only
  words with the explicit budget `⌊U/g_min⌋ + 1` matter — the infinite space of detours becomes
  provably finite; the constants g are certified lower bounds (smaller-is-safe doctrine).
- Visual: two-classes diagram (same endpoints, obstacle between) + mathbox with the two
  formulas; optional: the verified L(k) test anchor as a small table (FACTS §3.1).
- Notes: "this is the statement a theory reviewer can sit down and check — and the test suite
  already checks it to ~1e-12 against a closed form."

**17 — "Idea 3: the convex-geometry core (tangent chords, wrap angles, a Laplacian)"**
- Beats (FACTS §3.2): pull a route taut in its class — tangent chords joined C¹ by clearance
  arcs (string around pulleys); let clearance radii vary: **the wrap angles ARE the gradient
  ∂L/∂R_v (T1.3)**; the Hessian is the **tangent-chord Laplacian (T1.4)** — closed form, PSD ⇒
  length is CONVEX in the radii ⇒ joint width/clearance/route optimization is tractable;
  verification honesty: closed-form campaign test 4e-11; shipping funnel FD-pins gradient 1e-6 /
  Hessian 1e-4 (noise floor ~1e-8), eigenvalues 0.2526/0.7540 pinned; feasibility verdicts exact
  i128.
- Visual: NEW figure `convex_taut.png` (taut path + length-vs-radius convex inset); mathbox
  `∂L/∂R_v = φ_v · ∇²L = tangent-chord Laplacian ⪰ 0 ⇒ L convex`.
- Notes: "a genuinely new little piece of geometry — and the lever for Idea 4." For the checker:
  quote the exact verification ladder, including that 1e-8 is the FD noise floor.

**18 — "Idea 4: joint synthesis — and the counterexample that kills width-first"**
- Beats (FACTS §3.3, all real numbers): standard EDA picks widths FIRST (tables), then routes;
  the `dominate` board: channel edge 1.750 mm; width-first freeze ⇒ demand 1,850,001 nm >
  1,750,000 nm ⇒ **our own certifier proves it infeasible**; joint synthesis proves widths
  0.4 mm + 0.6 mm still meet the constraints ⇒ **GREEN: 100 %, 0 DRC, 44.900 mm vs LB 44.00 mm
  (2.0 % gap)**; both directions pinned forever in `tests/dominate.rs`; conclusion: staged
  pipelines are dominated, constructively — and the failure side is itself a certificate.
- Visual: side-by-side channel diagrams (width-first blocked ✗ / joint routed ✓) with the real
  numbers on each side.
- Notes: "small enough to check by hand" — invite them to.

### MODULE `sec_40_router_proof` — system, results, GPU, Track-A close (slides 19–28)

**19 — "The system that enforces honesty (≈ 50,000 lines of Rust in the core workspace)"**
- (Number discipline: ≈ 50,000 is the dave workspace ALONE — FACTS §2; slide 5's ≈ 65,000 is
  both workspaces combined. Keep the qualifier so the two slides never look contradictory.)
- Beats (FACTS §2): pipeline stage chips: parse+physics → certify-first → route (negotiated,
  exact acceptance) → realize+emit → independent verify (re-parses the FILE) → fab gate (KiCad's
  own DRC as outside referee — measured: 7 Pass / 9 Fail / 1 Unavailable on the 21-board leg);
  the three laws panel: exact i128 legality (a float can never declare copper legal) ·
  byte-determinism (same seed ⇒ identical bytes, 21/21 hash-pinned on every merge) · honest
  refusal (a fabricated reason fails the build) — **and the law caught a real bug in our own
  shipping code: a swallowed grid refusal was being reported as "budget spent"; found, fixed,
  pinned by a regression test** (FACTS §2).
- Visual: stage chips + laws panel.
- Notes: the bug story is told with a small smile — "the system is designed to catch even us."

**20 — "Internal benchmark: 21 boards, 21 proven verdicts"**
- Beats (FACTS §4, use the corrected split): **17 routed perfect** (100 %, 0 DRC, byte-
  deterministic) + **4 certified infeasible** (3 capacity cut proofs — boards built to be
  impossible and PROVED impossible — + 1 physics proof with a priced repair); median gap of
  routed boards **5.4 %** vs certified lower bounds; every board deterministic ✓; highlight
  table (escape16 / diffpair / buried4l / busxtalk / dominate / chokes / z90cert rows from
  FACTS §4).
- Visual: 4 stat chips (17 routed · 4 certified · 5.4 % median gap · byte-exact) + highlight
  table; optional `bm4.png` texture.
- Notes: explain CERTIFIED once more in one sentence; "the impossible boards are the point —
  failing with a proof is a feature no router ships."

**21 — "Then we left our own sandbox: 10 real boards, scored honestly"**
- Beats (FACTS §5): ten open-hardware boards straight from GitHub (retro computers, FPGA
  boards, DDR testers, a laptop mainboard, an industrial tester), auto-ingested with each
  board's own rules; the score line verbatim: **located 10/10 · parsed 10/10 · ROUTED 1/10 ·
  fab-clean 0/10**; the verdict table (board / layers / nets / verdict / binding constraint)
  including TIMEOUT, UNDECIDED, INCOMPLETE, UNRECORDED rows; the two binding constraints named:
  the 8 M-node grid cap and sequential search (~99 % of route wall) — "measured, root-caused,
  and the reason for the GPU program you'll see in a minute."
- Visual: NEW figure `gauntlet_verdicts.png` (status strip per board) or deckkit table;
  ORANGE/RED accents unhidden.
- Notes: KEY TONE MOMENT — present the failures at the same volume as the success: "a system
  that says TIMEOUT and UNRECORDED about itself is a system whose ROUTED means something."
  Both personas are watching this slide.

**22 — "Full success on a real industrial board — confirmed by KiCad itself"**
- Beats (FACTS §5.1): CNH Functional Tester, ships unrouted; 4 layers, **764 nets**; result:
  **100 % routed, 0 our-DRC, 0 opens, 237 s**, 21.0 % certified gap; **KiCad 10's own engine on
  our output file: 0 unconnected — the referee is not our code**; honest caveat on-slide: 26
  KiCad-real violations remain under the board's own rules, root-caused to three missing rule
  classes, each assigned to a named milestone.
- Visual: `cnh_full.png` large + result chips (100 % · 0+0 · 237 s · ≤ 21 % from optimal).
- Notes: "first board through the fully automatic path end-to-end"; say the caveat out loud —
  do not let them find it first.

**23 — "The hard one: a 256-ball BGA and an honest refusal at 92.6 %"**
- Beats (FACTS §5.2): why BGAs are brutal (dogbone escape, hundreds of stub+via pairs fighting
  for the same room); ecp5-mini with its real 5-mil rules: **92.6 % complete, 5 opens, 948 s,
  honest UNDECIDED carrying its reason and a retry hint** (up from 91.9 % last wave; opens
  6 → 5); side-by-side with the shipped human routing (3,883 segments / 210 vias / days-to-weeks
  of expert work); the openly-flagged discrepancy: dave counts 5 opens, KiCad counts 22 signal
  unconnected — the connectivity-semantics audit is on the books; line: **the refusal is the
  feature — no false success, ever.**
- Visual: `ecp5_human.png` + `ecp5_dave.png` side-by-side with caption stats; small dogbone
  inset (deckkit dots).
- Notes: "UNDECIDED at 92.6 % is not a marketing failure; it's the product working."

**24 — "The artifact itself, in three dimensions"**
- Beats: real solver output exploded by copper layer; every trace passed the independent exact
  checker; the whole artifact regenerates byte-identically from its seed.
- Visual: `pcb3d.png` full-bleed height.
- Notes: pause slide — let them look for 10 seconds; then one sentence on determinism.
- TEXT-LIGHT (image + one caption line).

**25 — "The scaling wall — and the theorem that lets a GPU through it"**
- Beats (FACTS §5, §3.4): the wall measured on real boards: the laptop mainboard needs a
  **36-million-node grid** vs the 8 M cap; one search iteration > 600 s at 7.53 M nodes; ~99 %
  of route wall is the one-cell-at-a-time chain (callback to slide 11); the fix: whole-grid
  min-plus (Jacobi) relaxation — every cell updates simultaneously; **the theorem: over
  non-negative costs the converged field is the unique least fixpoint — the same bits regardless
  of schedule, tile shape, or round count; GPU warp timing mathematically cannot change an
  answer** (independently re-proved by our red-team); the trust boundary: GPU proposes
  (steering), CPU disposes (exact acceptance, certificates, verification) — a GPU bug can waste
  time, never fake a legal board.
- Visual: sequential-chain vs parallel-sweep diagram (deckkit grids) + mathbox with the fixpoint
  statement (FACTS §3.4 formula box).
- Notes: this slide carries the deck's deepest math after 16–17; slow down; the checker persona
  gets the fixpoint argument, the field head gets "consumer GPU, provable bits."

**26 — "First hardware results — and a retraction we made ourselves"**
- Beats (FACTS §6): RTX 3090 results: **46,080/46,080 adversarial vectors GPU == CPU to the
  bit** · exact-scan **list-equality on 21/21 boards** · **21/21 committed hashes byte-identical**
  after the whole GPU landing (the default path provably untouched) · 36 M-node arena proven at
  **19.95 GB on the 24 GB card**; the honesty exhibits: measured 278 GB/s vs the 400 GB/s gate —
  RED, cause traced, remedy pre-registered; and the headline: **our own adversarial red-team
  RETRACTED the original 100–400× speedup claim** — the claims of record are 4–6× end-to-end at
  bench scale, 10–15× on route(), **≥ 20× gated / 40–120× expected (a model until measured)** on
  the big boards; the red-team's verdict on the design was SOUND-WITH-AMENDMENTS with **16
  normative amendments applied (ADV-01…ADV-16)**, and it re-proved the determinism theorem
  independently (FACTS §6).
- Visual: NEW figure `speedup_honesty.png` (the claim ladder with the struck-through 100–400×)
  + result chips.
- Notes: "the process is the credibility — nothing here asks you to trust us, only to check the
  artifacts." This is the strongest checker-persona slide in Program One; deliver it proudly.

**27 — "Why this is the future of electronic design"** (pitch energy, EDA-head audience)
- Beats: the regime change stated plainly — **from heuristics that hope to systems that prove**;
  the contract change collapses verification cost from days to seconds, which is what actually
  unlocks the autoroute button; the historical rhyme: chips went 100 % automated the moment
  constraints became machine-checkable — this is that moment for boards; certificates turn
  failure into engineering data (priced repairs); determinism turns output into a reproducible
  artifact; the moat: a proof stack + exactness discipline + adversarial process that took a
  year of theorems to build — cheap to run, hard to copy; closing line: "every router routes;
  this one is the first that can be *believed*."
- Visual: before/after contract panels + one bold banner line; keep numbers off — this slide is
  thesis, the numbers came before.
- Notes: full pitch energy licensed by the spec — "revolutionary" and "the future of the field"
  are appropriate HERE, about the work; never about the presenter.
- TONE: intensity at the work, zero self-reference.

**28 — "Track A is ready for a mentor: the ask is Faisal"**
- Beats: where it stands — system built and verified, results measured, theorems written,
  related-work scoping begun; what the paper claims (route-or-certify with checkable proofs ·
  T3.1 · the convexity core · the dominance counterexample · deterministic GPU search inside a
  certifying pipeline); the honest missing piece — exactly what mentorship is FOR: weekly
  accountability, benchmark/evaluation protocol, venue strategy, the surgical feedback that
  separates a strong project from an accepted paper; timeline: draft in weeks if mentorship
  starts now; mentor plate: **Faisal — Ceiling Router** — "chosen by name from Polygence's own
  mentor pool after my own review of profiles, labs, and publications."
- Visual: status checklist + Faisal nameplate card (name + project + fit-role only).
- Notes: `[CREDENTIALS — insert 2–3 specifics from mentors.md when supplied: affiliation, lab,
  publications, why each maps to THIS paper]` — speak them aloud here; the slide stays clean.
- TONE: the fit argument is about function, not flattery.

### MODULE `sec_50_radar_zero` — radar from zero to the fusion thesis (slides 29–36)

**29 — SECTION DIVIDER: "Program Two — The Lightning Radar"** (deckkit `section()`, CYAN)
- Sub: "Passive sensing of stealth and hypersonics using only signals that already fill the
  sky — the new project Polygence agreed I could pursue. Taught from zero, tagged honestly."
- Notes: bridge aloud: "Program One proves I finish things. Program Two is the one I was
  promised — and it runs on physics honesty rather than speed." Remind: every claim from here
  carries an epistemic tag.

**30 — "How radar works — and the two threats that broke it"**
- Beats (BRIEF §2): classical radar: emit a microwave pulse, listen for the echo (no invented
  founding year — the brief gives none); stealth
  [ESTABLISHED]: shaping + absorbers engineered for the ~2–18 GHz bands radars actually use —
  backscatter suppressed by orders of magnitude; hypersonics [ESTABLISHED]: Mach 5+,
  maneuvering, wrapped in a plasma sheath; both exploit ONE shared assumption — **the defender
  emits**; the two costs of emitting: (1) the emitter is a beacon (anti-radiation missiles
  exist for it), (2) the defender's chosen band is the attacker's optimization target.
- Visual: emit/echo diagram with deflected-echo stealth sketch; tag chips on claims.
- Notes: from-zero pacing; the "two costs" is the load-bearing structure for the inversion.

**31 — "The inversion: don't emit — receive what's already there"**
- Beats (BRIEF §3): illuminators of opportunity + purely passive distributed receivers
  [ESTABLISHED]; nothing emitted ⇒ nothing to jam, nothing to home on, survives a first strike;
  the decisive counter-stealth point: the defender escapes the microwave band the target was
  shaped against; honest scoping: passive bistatic radar is not new — what is new here is the
  source mix, the fusion architecture, and one specific modality (coming).
- Visual: sky-panel of always-on sources (satellites, broadcasters, GNSS, lightning) raining
  onto passive nodes.
- Notes: the scoping sentence is for the checker — say it crisply.

**32 — "The founding criterion — a lesson bought in wartime Britain"**
- Beats (BRIEF §4): early British bistatic experiments died in part because the illumination
  could be **switched off** (wartime blackout) — any concept leaning on a few switchable
  civilian sources inherits that death; the criterion: illumination must be continuous and
  **un-switch-off-able** — always-on for reasons no adversary controls, or too numerous to
  silence; this single criterion SELECTED the final source mix and ELIMINATED the exotic
  candidates: Jovian decametric emission, Schumann resonances as illuminator, galactic-noise
  shadowing, pulsar timing, meteor scatter — disciplined down-selection, not gadget collecting.
- Visual: criterion banner + "eliminated" strike-list column vs "selected" column.
- Notes: "we killed our own five most romantic ideas with one requirement" — deliver dry;
  this slide buys enormous credibility with both personas.

**33 — "Two physically different ways to see a target — never conflate them"**
- Beats (BRIEF §5): Principle A — direct scatter [ESTABLISHED]: the target reflects an
  illuminator (bistatic range-Doppler), used at two deliberately opposite wavelength regimes;
  Principle B — ionospheric perturbation [ESTABLISHED physics, NOVEL application]: the target
  is never illuminated at all — you detect **the hole it punches in the sky** (plasma
  sheath/wake = local electron-density anomaly); confusing A and B is the #1 way to
  misunderstand the system.
- Visual: two principle panels with mini-diagrams (reflection path vs perturbed crossing rays).
- Notes: this distinction is the spine of the whole radar act — 20 extra seconds here.

**34 — "Modalities 1 & 2: direct scatter at opposite extremes"**
- Beats (BRIEF §6.1–6.2): Starlink Ku ~12 GHz [ESTABLISHED] — thousands of always-on LEO
  downlinks; counter-stealth via **forward scatter**: near the Tx–Rx line the cross-section is
  set by the silhouette (Babinet) — `σ_fwd ≈ 4πA²/λ²` — a shadow cannot be shaped away; honest
  boundary ON the slide: the plasma sheath mirrors Ku-band (reentry-blackout physics) and
  Mach-5+ Doppler lands outside aircraft filters ⇒ **Starlink is NOT the hypersonic layer**;
  HF 3–30 MHz [ESTABLISHED] — 10–100 m wavelengths ≈ airframe size ⇒ resonance region, shaping
  stops working; skywave bends over the horizon (1000+ km); illuminators: shortwave
  broadcasters, megawatt foreign OTH radars, Navy VLF stations.
- Visual: split panel; mathbox for σ_fwd; tag chips.
- Notes: the honest-boundary sentence is mandatory aloud — it is the anti-overclaim proof.

**35 — "Modalities 3 & 4: the proven fallback and the novel core"**
- Beats (BRIEF §6.3–6.4): GNSS-TEC [ESTABLISHED] — dual-frequency delay is dispersive ⇒
  measures total electron content per ray; mature — routinely catches rockets, reentries,
  earthquakes; **the safe fallback**; Lightning tomography [NOVEL] — ~50 strikes/second
  worldwide, each a broadband sferic riding the Earth–ionosphere waveguide; every strike
  geolocated by existing networks (WWLLN/GLD360) ⇒ sources of known position and time, free;
  many strikes × many receivers = an ever-refreshing mesh of crossing paths ⇒ tomography of the
  lower ionosphere; a wake appears as a moving anomaly; honest scope: no located prior
  literature for the continuous multi-path tomographic-imaging framing — **the genuine novelty
  of the whole stack** (pending the Phase-0 kill-search).
- Visual: `waveguide3d.png` + "read it like this" legend panel; tag chips prominent.
- Notes: point at the picture while teaching the waveguide; name the [NOVEL] tag out loud.

**36 — "Why fuse all four: the architectural thesis"**
- Beats (BRIEF §7): no single band or mechanism covers both threats — microwave has resolution
  but dies to both shaping and plasma; HF beats stealth but is low-resolution; perturbation
  modalities see hypersonics exactly where direct scatter fails but say nothing about a
  subsonic stealth aircraft; **fusing a direct-scatter layer with a plasma-perturbation layer
  across complementary bands covers a threat space no single passive modality can** — and every
  source is an illuminator of opportunity: passive, cheap, covert, un-blackout-able, unjammable.
- Tag discipline: the component facts (each modality's strengths/limits) carry [ESTABLISHED];
  the SPECIFIC fusion-as-architecture claim carries [NOVEL] — BRIEF §19 files it there, and the
  slide-52 ledger repeats it, so the tags on this slide must match or the ledger contradicts us.
- Visual: 2×2 coverage matrix (threats × principle/band) with the fused row highlighted.
- Notes: "that pairing is the thesis of the whole system" — say it verbatim.

### MODULE `sec_60_radar_math` — the math, the walls, the plan (slides 37–46)

**37 — "The math I: ellipsoids, Doppler, and the silhouette theorem"**
- Beats (BRIEF §9.1): one pulse measures a range SUM ⇒ `R_t + R_r = c·τ` ⇒ a prolate spheroid
  (foci Tx/Rx) — one pair locates you on a surface, not a point ⇒ why multistatic networks;
  bistatic Doppler `f_B = −(1/λ) v·(û_t + û_r)` — velocity projected on the bistatic bisector —
  the reason a Mach-6 return looks like a glitch to a Mach-0.8 filter; Babinet/forward scatter
  recap formula.
- Visual: `ellipsoid3d.png` + mathbox (three formulas, FACTS §7 rows).
- Notes: teach the ellipsoid with your hands; the Doppler line sets up the IP slide (43).

**38 — "The math II: link budget, timing, and why an atomic clock"**
- Beats (BRIEF §9.2–9.3): the bistatic radar equation (full form in mathbox); the
  `1/(R_t²R_r²)` falloff is the sensitivity driver ⇒ with weak opportunistic illuminators,
  **coherent integration gain is load-bearing** (gain ≈ N; processing gain ≈ B·T); timing:
  `δR = c·δt` — **1 ns of clock error ≈ 30 cm of range error** ⇒ chip-scale atomic clock on the
  master node, GPSDOs elsewhere; discipline: clean synchronization must be demonstrated BEFORE
  any target claim.
- Visual: mathbox stack + a timing-error bar (1 ns → 30 cm).
- Notes: "the CSAC line-item exists because of this equation" — hardware slide will call back.

**39 — "The math III: TEC and tomography — from delays to an image"**
- Beats (BRIEF §9.4–9.5): dispersive delay `Δρ = (K/f²)·TEC`, K ≈ 40.3; dual-frequency
  combination isolates TEC; 1 TECU ≈ 0.16 m at GPS L1; every modality's measurement is a
  weighted line integral `m_p = ∫ κ δn_e dl`; voxelize ⇒ `m = Ax + noise` (Radon-like A);
  ill-posed ⇒ regularized inversion `x̂ = argmin ‖Ax−m‖²_Σ + λR(x)` with Tikhonov / TV /
  sparsity priors — a compact wake is exactly the sparse case; [ESTABLISHED] machinery — the
  contribution is the SOURCE and the quantified envelope.
- Visual: mathbox stack + crossing-rays-over-voxel-grid diagram (NEW figure `tomo_mesh.png`).
- Notes: keep moving; the wall comes next and needs the room.

**40 — "The honest wall: physics caps this at ~100–300 km blobs"**
- Beats (BRIEF §9.6): Fresnel-zone floor `r_F = √(λd₁d₂/(d₁+d₂))`; the worked number: sferic
  energy peaks ~10 kHz ⇒ λ = 30 km; D ≈ 1500 km ⇒ **r_F ≈ 106 km** — fat paintbrushes, not
  pencil beams — a hard ceiling independent of processing cleverness; the cadence reality: the
  illuminator IS the weather — minute-scale, storm-dependent refresh; **Mach 6 ≈ 120 km/minute
  ≈ one full resolution cell per refresh** ⇒ you get "these paths went anomalous in this
  one-minute window," a handful of times — **glimpses: never a shape, never a track**; and a
  line integral has NO depth (you cannot localize along a ray) — remember this wall, the
  extension exists to dissolve it.
- Visual: NEW figure `fresnel_blob.png` (to-scale blob vs wake vs per-minute travel) + mathbox
  with the worked number.
- Notes: TONE — deliver the ceiling proudly, not apologetically: "I am telling you the physics
  limit before you ask because the audiences that matter always ask."

**41 — "Detection vs tracking: the ladder we refuse to blur"**
- Beats (BRIEF §8): definitions (detection = "something fast crossed this volume in this
  interval"; tracking = continuous position, bounded error, interceptor-grade); a LARGE
  difficulty step between them; the ladder: rung 1 plausible now — post-event detection in HF
  data, itself publishable and a credible SBIR pitch; rung 2 hard but reachable — real-time +
  rough trajectory (Phase-II tier); rung 3 nobody has it — track-quality intercept data; posture:
  **claim rung 1, earn rung 2, never claim rung 3** — overclaiming tracking loses exactly the
  audience that knows the difference.
- Visual: three-rung ladder panels (GREEN/ORANGE/RED).
- Notes: this is the single most protective slide in the deck for the checker persona.

**42 — "The quantitative heart: the detectability envelope"**
- Beats (BRIEF §9.7): Cramér-Rao view: `F = (1/σ_n²)AᵀA`, `Cov(x̂) ⪰ F⁻¹`; diag(F⁻¹) = minimum
  resolvable perturbation per voxel as a function of ray geometry and noise; computing this
  envelope — min detectable δn_e vs receiver count and geometry, benchmarked against natural
  ionospheric variability — **is a publishable deliverable on its own** and the quantitative
  heart of the feasibility study; [OPEN/KILL] panel: **the one number nobody has** — does a
  hypersonic wake at 20–40 km couple into the waveguide strongly enough to beat natural churn?
  — with the altitude subtlety stated: vehicles fly BELOW the D-region the sferic waveguide
  senses (~60–90 km), so the mechanism is a perturbation of subionospheric VLF paths
  (early/fast-event-like), not overhead tomography.
- Visual: mathbox + a red-bordered [OPEN/KILL] panel.
- Notes: "a physicist in the room will probe exactly this altitude point — so it's on my slide
  before they ask."

**43 — "Risks and kill conditions — stated bluntly"**
- Beats (BRIEF §14): scientific kill: if tomography can't resolve a hypersonic-scale
  perturbation against natural variability, the headline novelty collapses to a well-integrated
  fusion of known techniques — still real, not news; **GNSS-TEC is the safe fallback** (proven
  on rockets/reentries); engineering kill 1 — synchronization: continental time/phase coherence
  on commodity front-ends must be shown FIRST; engineering kill 2 — SNR: opportunistic
  illuminators are weak; the signature may not clear the floor at four nodes; programmatic
  risk — scope: execute ONE end-to-end detection convincingly, not five gestures; honest
  self-assessment: of my portfolio this has the widest gap between concept elegance and first
  measurement.
- Visual: four kill-condition cards, all [OPEN/KILL]-tagged; no softening graphics.
- Notes: read them levelly; "a proposal that names its own kill switches is a proposal you can
  fund."
- TONE: bluntness is the design; do not decorate.

**44 — "Where the IP actually lives: the recognition chain"**
- Beats (BRIEF §11): antennas and SDRs are commodity — **everything upstream of the processing
  is procurement**; the defensible, potentially sole-source IP is the signal-processing chain
  that recognizes a fast plasma object in messy multi-source low-SNR data: (1) hypersonic
  plasma-signature library (simulation + reentry data), (2) Doppler processing tuned for
  Mach 3–20 — aircraft-tuned clutter filters DISCARD hypersonic returns as glitches, (3)
  multi-illuminator coherent integration, (4) track-before-detect across the array, (5) ML
  plasma/aircraft/meteor classifier; cheap to build, hard to copy.
- Visual: 5-stage chain diagram with a "commodity vs IP" dividing line.
- Notes: field-head persona slide: "the moat is the recognition, not the hardware."

**45 — "Hardware realism and the funding path"**
- Beats (BRIEF §12–13): lean node ≈ **$6,500** (2× RTL-SDR V4 + SpyVerter; CSAC on the master,
  GPSDOs elsewhere; loops/whips + preamps); four-node lean fleet ≈ **$29,000**; the true
  counter-hypersonic array: 8–16 nodes, **500–2000 km baselines**, **$150,000–300,000** —
  explicitly Phase-II (the baseline is physics, not a tuning parameter); the paper path is
  nearly free: **$100–300 VLF-only nodes** (sferics live at audio rates); software all
  open-source (GNU Radio, KrakenSDR stack, pyAPRiL, GNSS-SDR, VARION/GRITI); funding vehicle:
  **DoD SBIR Phase I**, honest odds **25–35 % — WITH a working prototype in hand, contingent on
  the prototype, not the idea**; Phase-I feasibility vs Phase-II array bifurcation; the Palantir
  thread: a won relationship to reopen after graduation (institutional age friction, not merit).
- Visual: cost ladder chips ($100–300 → $6.5K → $29K → $150–300K with phase labels) + funding
  panel.
- Notes: the dollar figures carry the "cheap to build" half of the pitch; say the 25–35 % with
  its condition attached — never bare.

**46 — "The publication plan: phases, public data, a co-author, a deadline"**
- Beats (BRIEF §15): Phase 0 — the kill-search (1–2 weeks, FIRST): state the novelty precisely
  against single-path VLF sounding (Stanford lineage; Cummer & Inan, late-1990s Radio Science);
  if it can't be separated, the paper dies here — finding the gap is half the contribution;
  Phase 1 — forward model + synthetic wake + the Cramér-Rao envelope (sparse Bayesian tomography,
  physics-informed priors) — publishable alone; Phase 2 — validate on a KNOWN event: solar-flare
  SIDs with GOES X-ray ground truth (2026 ≈ solar max — events are frequent) — the credibility
  jump; Phase 3 — hypersonics named as future work (naming reads confident; claiming reads
  crank); Phases 0–2 need NO hardware — WWLLN/GLD360, Blitzortung, IGS TEC, GOES are public;
  the co-author force-multiplier: approach ONE named ionospheric physicist (Morris Cohen, the
  WWLLN group, Steve Cummer, MIT Haystack) with the FINISHED Phase-1 study — one real co-author
  sharpens the science and IS the credibility; venue: **AGU Fall Meeting (7–11 Dec 2026),
  abstract deadline ≈ Aug 5** — weeks away — else Radio Science / JGR Space Physics + preprint.
- Visual: four phase cards with arrows + a deadline flag on Aug 5.
- Notes: land the bridge: "deciding the AGU abstract is precisely the first conversation I
  should be having WITH a mentor — that's the Cody ask, three slides from now."

### MODULE `sec_70_radar_ext` — the extension, the synthesis, Track-B close (slides 47–53)

**47 — "The extension — fenced, labeled, and 90 years of seed physics first"**
- Beats (BRIEF §16.1): big [SPECULATIVE] banner: forward model not derived;
  order-of-magnitude only; explicitly may be wrong; then the [ESTABLISHED] seed trio:
  **Luxembourg effect (1933)** — one station's modulation bleeding onto another through the
  nonlinear D-region; **HAARP** — the same effect engineered deliberately; **natural early/fast
  VLF events** — strong sferics already measurably perturb crossing paths; the takeaway line
  verbatim: **two waves that cross in the D-region mix.**
- Visual: three seed cards ([ESTABLISHED] tags) under a [SPECULATIVE] banner for what follows.
- Notes: the fence IS the credibility: "watch how carefully I label the leap — that's the
  difference between a research program and a crank."
- TONE: label discipline absolute; no blurring.

**48 — "The leap: sferics as pumps — a product of two fields localizes"**
- Beats (BRIEF §16.2–16.4): stop using sferics as one-way probes; every sferic briefly HEATS a
  patch of D-region (the pump); any other signal crossing that patch — a Navy VLF carrier,
  another sferic — picks up an intermodulation imprint generated ONLY in the intersection
  volume; line integrals give blobs; **products of two known fields give point-like samples** —
  the wall from slide 40 dissolves; the analogy: **two-photon microscopy of the ionosphere —
  lightning as the laser, the D-region as the sample**; if it works: voxels instead of blobs
  (~50 sferics/s × a dozen carriers ⇒ millions of voxel interrogations/day from the same cheap
  receivers), fluorescence-like target-selective contrast (the wake glows in the mixing channel;
  ambient churn stays dark), and a brand-new observable — per-voxel relaxation times (µs
  electron cooling → tens-of-seconds chemistry) = planetary-scale pump-probe spectroscopy.
- Visual: `voxel3d.png` + three "if it works" revolution bullets; [SPECULATIVE] tags on every
  panel.
- Notes: highest ceiling in the deck — let the energy show, and keep saying "if the kill
  question survives."

**49 — "The extension math flavor: a bilinear inverse with free random illumination"**
- Beats (BRIEF §16.5): mathbox chain: `δσ ∝ χ·|E_pump|²` (heating → conductivity) →
  `J_cross ∝ χ·|E_pump|²·E_probe` (the mixing term) → `m_ij ∝ ∫ χ(r)·A_i(r)·B_j(r) dV` (both
  fields KNOWN — strike geolocated, carrier fixed) → recovery `χ̂ = argmin ‖χ‖₁ s.t.
  measurements match`; the problem class: bilinear inverse — neighbors are phase retrieval and
  ptychography, where randomized illumination + a sparse object ⇒ compressed-sensing recovery
  with provable guarantees; here illumination is randomized FOR FREE (lightning) and a wake is
  maximally sparse in space-time — exactly the regime where the guarantees bite.
- Visual: mathbox stack + small neighbors panel; [SPECULATIVE] tag persistent.
- Notes: for the checker: "flavor, not a derived model — deriving it IS the proposed work."

**50 — "The extension's own kill question — and the statistical rescue"**
- Beats (BRIEF §16.6–16.7): [OPEN/KILL]: does an ordinary sferic deposit enough energy per
  crossing volume for the intermod product to clear receiver noise?; both halves of the honest
  answer: the existence proof — early/fast events show STRONG strikes already do it (top of the
  strike distribution) — and the rescue — millions of coincidences per day, matched-filtered and
  stacked (SNR ~ √N), may lift the weak ones; this number is the first experiment, and it is the
  difference between a revolution and a dead end; footer, named-only [SPECULATIVE] horizon:
  full-waveform waveguide holography; Schumann-resonance eigenmode seismology.
- Visual: kill panel (RED border) + √N stacking sketch (deckkit polyline noise → stacked line);
  two horizon name-cards.
- Notes: "I will not pretend to know this number. Nobody knows it. Producing it is the project."

**51 — "The regime change: why this is the future of the radar field"** (pitch energy,
radar-head audience — the strict Tone Law keeps the WORD "genius" off every slide; the
genius-level case is made by these ten points and may be said aloud)
- Beats (BRIEF §17, both halves): base — escapes both costs of active radar at once; obeys a
  criterion written in blood (un-switch-off-able); fuses two physical principles across
  complementary bands to cover what no single modality can; IP in the recognition, not the
  hardware — cheap to build, hard to copy; honest about the ladder, which is WHY it's credible;
  extension — turns the medium into the detector; converts the fatal flaw (line integrals) into
  the feature (product localization); contrast that ignores clutter; a brand-new observable;
  same cheap receivers — the upgrade is conceptual; the unifying line, verbatim and large:
  **"It is not more power aimed at the problem — it is a change of physical regime that turns
  the hard target into the easy one."**
- Visual: 5+5 synthesis grid + banner line; tags retained on the extension half.
- Notes: full pitch energy at the WORK; the presenter never appears in a sentence.
- TONE: intensity yes; self-reference zero.

**52 — "The epistemic ledger: every claim wears its tag"**
- Beats (BRIEF §19): four-row table — [ESTABLISHED] (bistatic math, Babinet, TEC, tomography,
  Fresnel, Cramér-Rao, Luxembourg/HAARP seeds) · [NOVEL] (lightning as distributed tomographic
  illuminator; the fusion architecture) · [SPECULATIVE] (the entire cross-modulation extension +
  horizon ideas) · [OPEN/KILL] (wake-waveguide coupling; resolution vs variability; continental
  sync; sferic energy per crossing volume); why the ledger exists: overclaiming — detection
  conflated with tracking, speculation presented as fact — is the fastest way to lose
  ionospheric physicists and DoD evaluators.
- Visual: the ledger table with colored tag chips.
- Notes: "this ledger is the answer to 'is this person serious?' — walk it slowly."
- TONE: the discipline speaks; no sentence about the presenter's virtues.

**53 — "Track B is ready for a mentor: the ask is Cody"**
- Beats: where it stands — architecture designed, math worked, kill conditions named, phases
  planned, all runnable on public data (no hardware to start); what it is NOT — a claim to
  detect hypersonics tomorrow; what a mentor is FOR here — the Phase-0 kill-search against the
  VLF literature, forward-model rigor (waveguide-mode propagation), keeping the ledger honest,
  the AGU/Radio Science pathway, and the co-author approach (a mentor makes the
  finished-artifact introduction credible); the clock — the AGU abstract decision belongs in a
  mentored conversation before ≈ Aug 5; mentor plate: **Cody — Lightning Radar** — chosen by
  name from Polygence's own pool after my own review of profiles, labs, and publications; this
  is the "something new" Polygence agreed to in my admission interview — it starts with a mentor.
- Visual: status checklist + Cody nameplate card (name + project + fit-role only).
- Notes: `[CREDENTIALS — insert 2–3 specifics from mentors.md when supplied]`; say them aloud;
  keep the slide clean.

### MODULE `sec_80_deal` — the deal (slides 54–60)

**54 — SECTION DIVIDER: "The Proposal — two mentors, two papers, no additional cost"**
  (deckkit `section()`, GREEN)
- Sub: "What I'm asking for, why it is fair, and why saying yes is the best outcome Polygence
  can buy this quarter."
- Notes: land-the-plane tempo: calm, specific, checkable.

**55 — "Two tracks, two clocks, both already moving"**
- Beats: timeline table — Track A (Ceiling Router · Faisal): mentors on this week → claims
  scoped vs literature → full draft in weeks (no invented week-count on the slide) →
  submission + public preprint before application deadlines; Track B (Lightning Radar · Cody): AGU abstract decision together before
  ≈ Aug 5 → Phase-0 kill-search → Phase-1 envelope by fall → Phase-2 flare validation /
  presentation on its own honest clock; every deliverable checkable (drafts, data, code, the
  ledger — open for inspection at any point).
- Visual: 2×4 plan table (deckkit `table`).
- Notes: stress the asymmetry on purpose: Track A is the in-time paper; Track B is done RIGHT,
  not rushed — that division is the responsible design.

**56 — "Why exactly one mentor per project — lean by design"**
- Purpose: the mandated "deliberate, defensible choice" beat (FACTS §1 reasoning row).
- Beats: the obvious add-on would be a second, math-referee mentor for Program One — considered
  and deliberately declined; why the math-error risk is residual: the proofs already survived an
  explicit falsification campaign that **caught and repaired a wrong theorem** (permanent
  regression test in the suite), and I caught a mislabeled result myself during grading; why
  it's backstopped for free: peer review audits every exactness claim regardless — a math slip
  costs a resubmission cycle, not the project; the failure mode with NO backstop: **the paper
  not getting written** — nobody reviews a paper that doesn't exist; that is precisely the
  mentor function I'm requesting (accountability, protocol, venue strategy, reviewer-kill
  awareness); conclusion: one mentor per project is the disciplined ask, not the discounted one.
- Visual: two-column risk table ("risk → backstop" vs "risk → NO backstop") with the ask
  pointing at the unbackstopped cell.
- Notes: NEVER name the dropped mentor (Tone Law: "Amin" appears nowhere); phrase as "a second
  math-referee mentor." If asked why not three, this slide IS the answer — deliver it as
  engineering, not concession.
- TONE: CRITICAL — no name; reads as discipline, not need.

**57 — "The mentors, chosen by name, matched to function"**
- Beats: two cards — **Faisal — Ceiling Router**: the paper-shipping function: weekly
  accountability, benchmark/evaluation protocol, venue strategy, what makes reviewers kill
  systems papers; **Cody — Lightning Radar**: the domain function: VLF/ionosphere literature
  command for the kill-search, forward-model rigor, venue pathway, the co-author introduction;
  the diligence line: I researched Polygence's own mentor pool — profiles, labs, publications —
  and chose these two specific people by name; the match is done, ready to activate.
- Visual: two mentor cards (name, project tag, function bullets) — presentable exactly as-is,
  NO credential text on the slide.
- Notes: `[CREDENTIALS — this is the slide where mentors.md specifics get spoken: 2–3 items per
  mentor — affiliation, lab, publications, and the one-line reason each item maps to the
  project. Deck stays clean if mentors.md is still absent.]`
- TONE: fit = function; zero flattery of self, measured praise of the mentors is fine.

**58 — "The account: what was purchased next to what was delivered"**
- Purpose: the fairness/guilt lever at full strength, composed delivery (spec §6).
- Beats: two-column table anchored to dates — purchased: expert mentorship promptly matched /
  delivered: assigned June 11, first meeting June 27 — 16 days, and I did the chasing;
  purchased: guidance at the time-critical redirect / delivered: a first meeting spent on my
  mentor's background — my project was not discussed, I left with no plan; purchased: support
  for the agreed new project / delivered: ~24 more days of stall before today's second meeting;
  purchased: a publication timeline my family paid a great deal for — a real sacrifice /
  delivered: ~6 weeks since assignment, zero program-delivered research progress (~2 months
  since enrollment and payment); the framing line: I'm not asking for a refund — I'm asking for
  **the service that was purchased, delivered now, matched properly, at the scale the situation
  requires. Two mentors across two projects is the remedy that makes this right — not an
  upsell.**
- Visual: purchased/delivered table (RED accent on delivered column), dates in every delivered
  cell.
- Notes: slowest slide in the deck; even voice; let the table sit in silence for a beat before
  the framing line; the displeasure should be *felt* here through pure fact density.
- TONE: CRITICAL — maximum lever, zero rant; dates in every cell; no adjectives beyond
  "sacrifice."

**59 — "What Polygence gains by saying yes"**
- Beats: two publishable, genuinely novel projects in flight — the exact outcomes the program
  exists to produce; the success story happens **inside Polygence's walls instead of despite
  them** — mentored through Polygence, on the record; a certified autorouter paper + a
  passive-radar feasibility study is a story worth telling applicants; the cost asymmetry: the
  cost of yes is mentor-hours; the cost of no is this outcome — and its story — walking away.
- Visual: gains panel + cost-asymmetry scale diagram (deckkit boxes).
- Notes: generous tone — invite them onto the winning side; no threat language, the asymmetry
  states itself.

**60 — "The close: this week, within days, before August 5"**
- Beats: the one-line summary: six unmentored weeks produced everything you just saw — give
  these programs the mentorship that was purchased, and they finish inside Polygence; the three
  dated next steps: **this week** — assign Faisal (Ceiling Router) and Cody (Lightning Radar),
  no additional cost; **within days** — Track A paper kickoff; **before ≈ Aug 5** — the AGU
  abstract decision for Track B, made with Cody instead of alone; thank-you line + open offer:
  happy to walk through any slide, any proof, any dataset, at any depth.
- Visual: GREEN section-style banner + three dated action chips.
- Notes: close warm and firm; do not resummarize the grievance; the last sentence looks forward.
  If the admission enthusiasm comes up naturally, reference it lightly and institutionally,
  aloud only, and move on.
- TONE: confidence from the work; final words forward-looking.

---

## D. Per-module summary for the build fleet

| module | slides | count | key assets | new figures |
|---|---|--:|---|---|
| sec_10_opening | 1–7 | 7 | (thumbnails optional) | — |
| sec_20_router_zero | 8–13 | 6 | — | — |
| sec_30_router_ideas | 14–18 | 5 | — | convex_taut.png |
| sec_40_router_proof | 19–28 | 10 | cnh_full, ecp5_dave, ecp5_human, pcb3d, bm4(opt) | gauntlet_verdicts.png, speedup_honesty.png |
| sec_50_radar_zero | 29–36 | 8 | waveguide3d | — |
| sec_60_radar_math | 37–46 | 10 | ellipsoid3d | tomo_mesh.png, fresnel_blob.png |
| sec_70_radar_ext | 47–53 | 7 | voxel3d | — |
| sec_80_deal | 54–60 | 7 | — | — |
| **total** | | **60** | | 5 new |

---

## Review log — adversarial blueprint review, 2026-07-21

Attack axes: spec coverage (all six request-parts, THE-PROMPT §§0–7, RAW-REQUEST Parts B/D/E),
Tone Law, fact-backing (FACTS.md / BRIEF), narrative flow, epistemic honesty. Each issue below
was fixed directly in the slide entries above.

1. **(major, spec coverage — slide 3)** THE-PROMPT §2's responsible-redirect story ("my
   original idea wasn't original enough to publish → responsibly changing direction required my
   mentor → that step was time-critical") appeared on no slide, leaving the 16-day chase without
   its stakes. **Fix:** added a one-line context beat above the date rail on slide 3; checklist
   line updated ("dated timeline + the responsible-redirect context (3)").
2. **(major, facts — slide 26)** "the red-team also found six real design holes pre-code" —
   the number six exists nowhere in FACTS.md. **Fix:** replaced with the FACTS §6 fact:
   SOUND-WITH-AMENDMENTS verdict, 16 normative amendments applied (ADV-01…ADV-16), independent
   re-proof of the determinism theorem retained.
3. **(major, tone — slide 51 + build contract)** Slide 51's title printed the word "genius."
   The strictest binding reading of the Tone Law bans "prodigy"/"genius"/"Amin" from ALL
   visible slide text — no about-the-work carve-out for the printed word (the spec's §4
   "crazy genius" intensity is an energy requirement, satisfiable aloud and in notes). Printing
   the word also risks reading as implicit self-praise, the exact failure of the first build.
   **Fix:** retitled slide 51 ("The regime change: why this is the future of the radar field"),
   noted that the word may be spoken but never printed, and tightened the build-contract Tone
   Law line (removed the "(-about-Dave)" loophole). Slide 27 was already clean.
4. **(minor, facts — slide 11)** Title said "64 years of coping (1961 → today)"; 1961 → 2026 is
   65 years. Also "the last 5 %" was an invented statistic. **Fix:** "65 years"; "the last few
   nets hold most of the difficulty."
5. **(minor, facts — slide 12)** Hypothetical "routed 95.2 %" and "chips ARE ~100 %
   auto-routed" put invented numbers on a slide (FACTS law: every number must trace to FACTS or
   the BRIEF). **Fix:** rephrased both without figures ("a completion percentage — never which
   nets, why, or whether completing was even possible"; "chip routing went fully automatic").
6. **(minor, facts — slides 30, 32)** "radar since 1940" and "1940s Britain" — the BRIEF gives
   no dates for either (§2, §4 deliberately date-free). **Fix:** "classical radar" with an
   explicit no-invented-year note; title now "wartime Britain" (matches the BRIEF's "in wartime
   the transmitters go dark").
7. **(minor, facts — slide 4)** "Nov–Jan (applications)" was an invented month range. **Fix:**
   "application deadlines (results must EXIST by then)" — season language only.
8. **(minor, facts — slide 55)** "full draft ≈ 8 weeks" was an invented figure (spec/FACTS give
   "kickoff within days," no draft week-count). **Fix:** "full draft in weeks," no number.
9. **(minor, epistemic — slide 36)** No tag specified for the fusion thesis; BRIEF §7 header
   says [ESTABLISHED reasoning] but the §19 ledger files the specific fusion-as-architecture
   claim under [NOVEL] — a builder could tag slide 36 in a way that contradicts the slide-52
   ledger. **Fix:** explicit tag-discipline beat: components [ESTABLISHED], the fusion
   architecture claim [NOVEL], must match slide 52.
10. **(minor, clarity — slide 19)** "≈ 50,000 lines of Rust" beside slide 5's "≈ 65,000 lines"
    could read as a contradiction; FACTS §2 requires the workspace qualifier. **Fix:** title now
    "in the core workspace" + a number-discipline note pointing at FACTS §2.

**Verified correct — no change needed (recorded to preempt future auditors):**
- The 21-board split **17 routed + 4 certified** is used throughout, per FACTS §0.1's
  correction of record; THE-PROMPT §3's "18 routed, 3 proved impossible" phrasing is the stale
  summary FACTS explicitly corrects against the scoreboard of record.
- Slide 13's positioning claim uses the checker-safe located-hedge (FACTS §0.4), not an
  absolute.
- Timeline slide 3 uses the Part D dates verbatim (Jun 11 · Jun 27 + 16 days/chased · Jul 21 +
  ~24 days), the ~6-weeks figure for the mentor-delay harm, and the ~2-months figure only for
  enrollment/payment (slide 58) — Part D reconciliation respected.
- Two mentors only, Faisal + Cody; "Amin" appears in zero slide text; slide 56 argues the lean
  ask without naming the dropped mentor (Part E respected).
- All radar numbers on slides 29–53 traced to BRIEF sections (spot-checked: σ_fwd, link budget,
  1 ns ≈ 30 cm, K ≈ 40.3, 106 km Fresnel, 120 km/min cadence, $6.5K/$29K/$150–300K, 25–35 %
  with-prototype odds, Aug 5 AGU, Luxembourg 1933, √N stacking); epistemic tags mandated on
  every radar slide and the ledger (52) matches BRIEF §19.
- All router numbers traced to FACTS (spot-checked: 764 nets CNH, 92.6 %/5 opens ecp5, 5.4 %
  median gap, 1,850,001 > 1,750,000 nm dominate, 46,080/46,080 GPU bit-exactness, 278 vs
  400 GB/s RED, retracted 100–400×).
- Admission contrast lands institutionally on slides 2/4 with quoted words banned; the
  grievance is date-anchored and composed but explicitly felt (3, 4, 58); the close corners the
  ask with fairness (58) + association value (59) + dated actions (60).
