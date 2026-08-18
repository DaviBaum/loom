# CLUELY BRIEF — real-time answer support
*Feed this to Cluely (or scan it live). Every answer is written to be **spoken aloud in 1–4
sentences**. Bold = the question you'll hear. → = the answer. ⤷ = what to say if they push harder.
All numbers are verified (from FACTS.md / the radar brief). Golden rules are at the top — obey them
even mid-answer.*

---

## 0. GOLDEN RULES (never break these, even under pressure)
1. **Never praise yourself.** All pride goes to the *work* ("the system", "the program"), never to
   "I'm good/smart." If complimented, deflect to the work: "the honesty machinery is the part I'd
   point to."
2. **Radar: never claim tracking.** You detect ("something fast crossed here in this window"). You
   do **not** track (continuous position for an interceptor). Claim rung 1, aim for rung 2, never
   claim rung 3. Overclaiming tracking loses the room instantly.
3. **Every radar claim has a tag** — established / novel / speculative / open. If you state a
   claim, say which. The cross-modulation extension is **always** "speculative — may be wrong."
4. **Never overstate the router's reach.** Say "we haven't *located* a shipping router that emits
   infeasibility certificates," not "no router does." Say "17 routed + 4 certified," not "18/3."
5. **Situation: stay composed.** Anger lives in dates, never adjectives. Never call the mentor a
   name — describe what happened ("the meeting was about his background; my project wasn't
   discussed") and let them infer.
6. **Volunteer caveats before they're found.** Saying the weakness first is what makes the strength
   believed. (26 KiCad violations, the 5-vs-22 opens, the 278 GB/s miss, the retraction.)
7. **Two audiences at once:** the research-checker (wants rigor/limits/kill-conditions) and the
   field-head/investor (wants "why this is the future, cheap to build, hard to copy"). Answer both.

---

## 1. THE 8 MOST LIKELY OPENERS (fast cold answers)

**"Give me the one-sentence version of each project."**
→ Ceiling Router: a PCB autorouter that either routes a board perfectly *or* hands you a
mathematical proof that no legal routing exists — plus a priced list of fixes. Lightning Radar: a
passive way to detect stealth and hypersonic threats using only signals already in the sky —
satellites, broadcasters, and lightning — where the novel core is using lightning as a free
tomographic illuminator of the ionosphere.

**"Why are these a big deal?"**
→ Router: every autorouter for 65 years hands you a percentage and a shrug — nobody trusts it, so
the "autoroute" button gathers dust. Mine ships *proofs*, so verification drops from days to
seconds. Radar: it flips air defense from "emit and get shot at" to "stay silent and read the sky,"
and it turns the ionosphere itself into a sensor.

**"Which is further along?"**
→ The Ceiling Router — it's built, ~65,000 lines of Rust, verified on 21 internal boards and 10
real ones, near the paper stage. The Lightning Radar is a fully-designed research program at the
feasibility-study stage — math, hardware, funding path, and honest kill conditions all worked out.

**"What exactly are you asking Polygence for?"**
→ Two mentors, at no additional cost — Faisal for the Ceiling Router, Cody for the Lightning Radar.
Both chosen by name from Polygence's own pool.

**"Why should I believe a student built this?"**
→ Don't take my word for it — everything is checkable. The routing is byte-deterministic and
hash-pinned, an independent verifier re-checks every result, KiCad's own engine confirms the wins,
and the GPU work is bit-identical across 46,080 adversarial tests. The whole design is built so
nothing depends on trusting me.

**"Is the radar actually real, or science fiction?"**
→ The base system is entirely established physics — passive bistatic radar, GPS electron-content
sensing, all textbook. The one novel claim is lightning-as-a-tomographic-illuminator, tagged
*novel*. And there's a separate extension I fence off explicitly as *speculative — may be wrong*.
The tags are the whole point: I never blur what's proven with what's hoped.

**"Can this actually shoot down a hypersonic?"**
→ No — and I'll be the first to say it. This is *detection*, not *tracking*: "something Mach-6
crossed this volume in this minute," which is itself publishable and a credible defense-SBIR pitch.
Tracking good enough to cue an interceptor is explicitly future work I do not claim.

**"How much of this is AI-generated?"**
→ I direct a multi-agent AI pipeline to build, attack, and audit the work — and I'm transparent
about that. But the honesty machinery is exactly why it doesn't matter: every claim is verified by
an independent checker, proven by a theorem you can re-derive, or pinned by a test. Nothing rests
on trusting the process — only on checking the artifacts.

---

## 2. CEILING ROUTER — Q&A

### Basics
**"What's a PCB / what is routing?"**
→ A circuit board is copper sheets separated by fiberglass. Routing is the puzzle of drawing copper
to connect every required pin-group ("net") without any two different nets touching — under rules
for width, spacing, and via sizes. It's a geometric packing problem, and it's NP-hard.

**"Why is it hard?"**
→ Every net you route becomes an obstacle for the next, no ordering is safe, and the last few nets
hold most of the difficulty. Sixty-five years of tools cope with heuristics, but none ever produced
a completion guarantee, an impossibility proof, or an optimality bound.

### The thesis
**"What's actually new here — isn't routing solved?"**
→ Search isn't the problem; *trust* is. Chip routing went 100% automatic the moment every
constraint became machine-checkable. Boards never got checkable output, so experts babysit
thousands of traces by hand. My contribution is "route-or-certify": every answer arrives with a
proof — a verified route, or a checkable certificate of impossibility with priced repairs.

**"What are the three outcomes?"**
→ ROUTED — 100% of nets, zero violations, re-verified by an independent checker on the output file,
plus a certified optimality gap. CERTIFIED INFEASIBLE — a proof no legal routing exists, in integer
arithmetic anyone can redo, plus a priced menu of fixes. UNDECIDED — the honest middle: budget spent,
carries its true reason and a retry hint, never a fake success.

### The four ideas (be ready to defend each)
**"How do you prove a board is impossible?"**
→ A cut certificate. Draw a boundary; some nets *must* cross it because their pins sit on both
sides; at legal width and spacing that boundary has finite capacity. If demand exceeds capacity, no
legal routing exists — for anyone. The beauty is the asymmetry: *finding* the cut is hard (LP
duality, Farkas witnesses), but *checking* it is grade-school addition.
⤷ "And an independent verifier re-derives every certificate before we're allowed to claim it."

**"What's the finiteness theorem (T3.1)?"**
→ Routes are grouped by which side of each obstacle they pass — a "homotopy class," written as a
word. T3.1 proves every extra letter in that word costs at least a fixed minimum length, so under
any cost budget only finitely many words can matter. That converts an infinite search space into a
provably finite one, with an explicit stopping budget — not a heuristic cutoff.
⤷ "It's `length ≥ g_min·(‖word‖−1)`; the test suite checks it to about one part in a trillion
against the closed form."

**"What's the convex-geometry result?"**
→ Pull a route taut and it hugs obstacles like a string around pulleys — straight chords joined by
clearance arcs. Two clean facts: the wrap angles around those pulleys *are* the gradient of length,
and the Hessian has a closed form — the "tangent-chord Laplacian" — that's positive semidefinite. So
path length is *convex* in the clearance radii, which is what makes optimizing widths jointly with
the route tractable.
⤷ "Verified numerically — the proof campaign's closed form to about 4e-11; the summary of record is
'verified to 1e-8.'"

**"Why optimize widths with the route instead of first?"**
→ Because staged is provably dominated. There's a two-net board where freezing widths first makes
it infeasible — our own certifier proves it, 1,850,001 versus 1,750,000 nanometers, exact integers —
but choosing widths *with* the route (0.4 and 0.6 mm) routes it cleanly, 2% off optimal. So it's not
"sometimes better"; it's a constructive counterexample that kills the standard pipeline.

### Results
**"What are the actual results?"**
→ Internally, 21 boards, 21 proven verdicts: 17 routed perfectly, and 4 built to be *impossible* and
proven impossible — three capacity proofs and one physics proof. Median gap about 5.4% from optimal,
all byte-deterministic and hash-pinned. Then 10 real boards off GitHub — and I score those honestly:
routed 1 of 10, fab-clean 0 of 10.

**"Wait — only 1 of 10 real boards? That sounds like it doesn't work."**
→ It's the most honest slide I have, and it's on purpose. A system that reports TIMEOUT and
UNRECORDED about itself is a system whose ROUTED means something. The one full success — a real
764-net industrial board — hit 100% with KiCad's *own* engine confirming zero unconnected. The
misses have two measured causes: a grid-size cap and a sequential search that's ~99% of the runtime.
Both are exactly what the GPU program fixes — that's a roadmap, not an excuse.

**"Tell me about the BGA one."**
→ A 256-ball BGA — hundreds of tiny "dogbone" via escapes fighting for the same few square
centimeters; experts budget days to weeks. We hit 92.6% and then returned an honest UNDECIDED with
its reason. That refusal *is* the feature — no false success. I'll even flag it myself: we count 5
opens, KiCad counts 22 — the audit for that discrepancy is on the books.

### GPU
**"Why a GPU, and how do you keep results deterministic on one?"**
→ The scaling wall is a sequential search — one grid cell at a time, ~99% of the runtime, and big
boards need grids bigger than our cap. The fix is to relax the whole grid at once. And here's the
theorem: over non-negative costs, that relaxation converges to a *unique* answer — the same *bits*
regardless of thread order or tiling. So GPU timing literally cannot change a result. Speed and
determinism, provably.
⤷ "First hardware results on a 3090: 46,080 of 46,080 test vectors bit-identical GPU vs CPU, and all
21 committed hashes unchanged — the normal path provably untouched."

**"You claimed a huge speedup — is that real?"**
→ That's actually my favorite honesty exhibit: our *own* red-team made us retract the first claim,
from 100–400× down to a defensible 40–120× expected, ≥20× gated. And one performance gate is
currently red — 278 gigabytes/second against our 400 target, cause traced. Nothing here asks for
trust; it asks for checking.

### The pitch (for the EDA-head)
**"Why is this the future of electronic design?"**
→ It's a regime change — from heuristics that hope to systems that prove. Verification collapses from
days of human review to seconds of checking a proof, and *that* is the thing that finally unlocks
the autoroute button. Chip routing went automatic the moment every constraint became
machine-checkable — this is that moment for boards.

---

## 3. LIGHTNING RADAR — Q&A

### Basics
**"Why doesn't normal radar work anymore?"**
→ Two threats. Stealth is shaped and coated to kill the echo in the exact bands radars use.
Hypersonics fly Mach 5+ wrapped in plasma. Both exploit one assumption baked into every active
radar: the defender emits. And emitting costs you twice — your transmitter is a beacon you can be
killed by, and the attacker knows your band and shapes the airframe against it.

**"So what's the idea?"**
→ Don't emit — receive what's already there. The sky is full of always-on signals: satellites,
broadcasters, GPS, lightning. Passive receivers read them. Nothing to jam, nothing to home a missile
onto, survives a first strike — and you escape the microwave band the target was shaped against.

**"Why lightning specifically?"**
→ Because of a criterion bought in wartime: illumination has to be un-switch-off-able. Early British
passive radar died when its broadcast transmitters went dark in the blackout. Lightning is ~50
strikes a second worldwide, free, continuous, and nobody's to switch off — and every strike is
already geolocated by existing networks, so it's a source of known position and time for free.

### The mechanism
**"How do you 'see' a hypersonic with lightning?"**
→ Two physically different principles — and this distinction is everything. Direct scatter: the
target reflects an illuminator. But for hypersonics I use the *other* one: the vehicle is never
illuminated at all — you detect the *disturbance* it makes, its plasma wake showing up as an
electron-density anomaly on every signal crossing the region. It doesn't see the vehicle; it sees
the hole the vehicle punches in the sky.

**"Why four modalities?"**
→ Because no single one covers both threats. Microwave has resolution but the plasma mirrors it. HF
beats stealth but is low-res. The perturbation layer catches hypersonics but not a subsonic stealth
plane. Fused across complementary bands, they cover a threat space no single passive modality can —
and every source is free.

### The honest limits (say these proactively)
**"What's the resolution?"**
→ Deliberately limited, and I'll tell you before you ask. There's a hard physics floor — the Fresnel
zone. At sferic frequencies the wavelength is ~30 km, and on a realistic path the first Fresnel zone
is about 106 km. So this images in 100–300 km blobs — fat paintbrushes, not pencil beams. Plus the
illuminator *is the weather*, so refresh is minutes. That's why it's glimpses, never a track.

**"Detection or tracking?"**
→ Detection. "Something fast crossed this volume in this window." That's rung 1 — publishable on its
own. Rung 2, a rough real-time trajectory, is hard-but-reachable future work. Rung 3, track-quality
for an interceptor, I explicitly do not claim. Overclaiming tracking is the fastest way to lose
anyone who knows radar.

**"What kills this project?"**
→ I name them on a slide. Scientific kill: if resolution can't beat the ionosphere's natural
variability — and GPS electron-content sensing is the proven fallback there. Engineering kills:
continental clock synchronization on cheap hardware is genuinely hard, and the weak signal may not
clear the noise floor. A proposal that names its own kill switches is one you can fund.

**"What's the single biggest unknown?"**
→ One number nobody has: does a hypersonic wake at 20–40 km altitude couple into the
Earth-ionosphere waveguide strongly enough to beat the natural churn? It's unmeasured by anyone.
Producing that number is exactly what the testbed exists to do.

### The IP / business (for the field-head)
**"Where's the actual value — anyone can buy antennas."**
→ Exactly — the hardware is all commodity, that's procurement. The moat is the recognition chain:
a plasma-signature library, Doppler tuned for Mach 3–20 (standard filters *throw away* hypersonic
returns as glitches), coherent integration across illuminators, track-before-detect across the
array, and a classifier. Cheap to build, hard to copy.

**"What does it cost / how is it funded?"**
→ A few hundred dollars for a paper-grade node, ~$6,500 for a real one, ~$29,000 for a four-node
fleet. The full counter-hypersonic array is $150–300k — and that's explicitly a later phase, because
the continental baseline is physics, not a budget knob. Funding vehicle is a defense SBIR, honest
odds 25–35% — and only *with* a working prototype in hand.

### The extension (always fence it)
**"What's the cross-modulation idea?"**
→ First — this is *speculative*: the model isn't derived, it's order-of-magnitude, and it may be
wrong. The seed is 90 years old and real: waves that cross in the ionosphere mix. The leap is to use
lightning as a *pump* that heats a patch, so any other signal crossing that patch picks up a mixing
imprint born *only* where the two overlap. Line integrals give blobs; a product of two known fields
localizes to a point. It's two-photon microscopy of the ionosphere — if the kill question survives.

**"Why would that be revolutionary?"**
→ Because it dissolves the resolution wall — blobs become voxels, from the same cheap receivers. But
I only say that with "if it works" attached, because whether an ordinary strike deposits enough
energy to clear the noise floor is an open kill question. The rescue is statistics: millions of these
coincidences a day, stacked, signal-to-noise growing like root-N.

---

## 4. THE MATH — how to answer, not just recite
*For each: what it says in plain words → the formula → what they might challenge → your answer.*

**Bistatic geometry — `R_t + R_r = c·τ`**
→ One pulse gives you the *sum* of the two distances, so the target sits on an ellipsoid with the
transmitter and receiver at the foci — a surface, not a point. That's *why* you need a network: you
intersect many ellipsoids to pin a location. [ESTABLISHED, textbook.]

**Forward scatter / Babinet — `σ_fwd ≈ 4πA²/λ²`**
→ Near the transmitter-receiver line, a target's cross-section is set by its silhouette area A — its
*shadow*. You can't shape away a shadow, which is why forward scatter beats stealth. Challenge: "only
near the baseline" — true, so it's a geometry you arrange, one tool in the fusion, not the whole
system.

**Bistatic Doppler — `f_B = −(1/λ)·v·(û_t+û_r)`**
→ Doppler measures velocity projected onto the bisector of the transmitter-target-receiver angle. The
punchline: a Mach-6 return lands far outside where an airliner-tuned filter listens — so standard
processors *discard* hypersonics as glitches. That's not a physics problem, it's a filter choice —
and fixing it is part of the IP.

**Link budget — `P_r ∝ 1/(R_t²R_r²)`**
→ Received power falls off with both distances squared, so opportunistic signals are weak and you
only close the budget by integrating coherently. Coherent means phase, phase means clocks — that's
why there's an atomic clock on the parts list, and why one nanosecond of clock error smears 30 cm
of range.

**TEC — `Δρ = (K/f²)·TEC`, K ≈ 40.3**
→ The ionosphere delays two frequencies differently (dispersive, 1/f²), so the difference measures
electron content along the ray. 1 TEC unit ≈ 0.16 m of delay at GPS L1. This is mature — it already
catches rocket launches and reentries. [ESTABLISHED — the safe fallback.]

**Tomography — `m = Ax + noise`, `x̂ = argmin ‖Ax−m‖²_Σ + λR(x)`**
→ Each path is a weighted line integral of the density; stack many crossing paths and it's a
Radon-like inverse problem. It's ill-posed, so you regularize — and a compact wake is exactly the
*sparse* case. The machinery is established; the novel part is the *source* (geolocated lightning).

**Fresnel wall — `r_F = √(λd₁d₂/(d₁+d₂))`**
→ You can't resolve anything smaller than the first Fresnel zone. Worked: 10 kHz → 30 km wavelength,
1500 km path → r_F ≈ 106 km. That's the hard ceiling, independent of processing cleverness — the
honest reason it's blobs.

**Cramér-Rao — `F = (1/σ_n²)AᵀA`, `Cov(x̂) ⪰ F⁻¹`**
→ Standard estimation theory gives the smallest detectable density change as a function of geometry
and noise. Computing that envelope is publishable on its own — it's the core Phase-1 deliverable, and
it's how you answer "can it even work?" quantitatively before building anything.

**Extension math — `m_ij ∝ ∫ χ(r)·A_i(r)·B_j(r) dV`** [SPECULATIVE]
→ The measurement is an integral of the unknown against a *product* of two *known* fields — known
because the strike is geolocated and the carrier is fixed. Because it's a product, it's only nonzero
where both fields overlap — that's the localization. Mathematically it's a bilinear inverse, a cousin
of phase retrieval and ptychography, where random illumination plus a sparse target gives provable
recovery. Always add: "this is flavor, not a derived model — deriving it *is* the proposed work."

**Router: T3.1 — `length ≥ g_min·(‖h‖−1)`**
→ Every obstacle-crossing in a route's "word" adds at least a fixed length, so long detours are
expensive and only finitely many are worth searching. It gives an explicit termination budget.

**Router: convexity — `∂L/∂R_v = φ_v`, `∇²L ⪰ 0`**
→ The gradient of taut-path length is literally the wrap angles, and the Hessian is positive
semidefinite, so length is convex in the clearance radii — the reason joint width+route optimization
is tractable rather than hopeless.

**Router: GPU fixpoint — `d* = least fixpoint of d[v]=min(d[v], min_u d[u]+c(u,v))`**
→ With non-negative costs the relaxation lands on one unique answer, the same bits regardless of
schedule — so a GPU can't change the result, only the speed.

---

## 5. THE SITUATION / MENTORS / ASK — Q&A

**"Walk me through the timeline."**
→ Assigned my mentor June 11. First meeting June 27 — 16 days later, and I did the chasing; he never
initiated contact. That meeting was spent on his background; my project wasn't discussed; I left with
no plan. Today, July 21, is the second meeting — nearly a month after that. Net: six weeks to zero
useful direction. Those dates are checkable.

**"That sounds harsh on your mentor."**
→ I'm deliberately not characterizing him — I'm stating what happened, with dates from your own
records. My point isn't blame for its own sake; it's that the clock this was supposed to beat is now
the clock working against me, and that's fixable.

**"Why do you need new mentors — you have one."**
→ Because the six weeks produced no direction, and the window for a publication to matter for college
is closing. I'm not asking for a refund; I'm asking for the service that was purchased — delivered
now, matched properly.

**"Why two mentors instead of the one you were assigned?"**
→ One per project, matched to function — not more people, the *right* people. Faisal for the
paper-shipping function on the router; Cody for the domain function on the radar. I researched your
own mentor pool by name to pick them.

**"Why not a math referee too — a third mentor?"**
→ I considered it and declined it on purpose. That risk — a math error — is real but backstopped for
free: a falsification campaign already caught and fixed a wrong theorem, I caught a mislabeled result
myself, and peer review audits every exactness claim regardless. The risk with *no* backstop is the
paper not getting written — and that's exactly the function I'm asking for. Lean by design.

**"Why should Polygence say yes?"**
→ Because it's the cheapest good outcome you can buy this quarter. You get two publishable, genuinely
novel projects — the exact thing the program exists to produce — happening *inside* your walls
instead of despite them. The cost of yes is mentor-hours; the cost of no is these two programs and
their story finishing somewhere else.

**"What are the concrete next steps?"**
→ This week: assign Faisal and Cody, no extra cost. Within days: kick off the router paper. And
before August 5 — weeks away — we make the AGU abstract decision for the radar together, instead of
me making it alone.

**"What if we can only do one mentor?"**
→ Then Faisal for the Ceiling Router — it's the one that can produce a publication *in time* for
applications, and it's the ask with a hard deadline behind it. The radar can wait on its own clock;
the paper window can't.

---

## 6. THE HARDEST SKEPTIC QUESTIONS (rehearse these)

**"Isn't route-or-certify just DRC / just an LP solver?"**
→ No. DRC checks a finished layout; it never proves a board *unroutable*. And an LP relaxation gives
a bound, not a checkable geometric certificate a human can redo in integer arithmetic — plus we tie
the dual values to *priced repairs*. The combination — routes verified, impossibility certified,
failure priced — is what we haven't located in any shipping tool.

**"How do you know your theorems are actually correct?"**
→ Three ways, and none is "trust me." They're stated formally and pinned by tests to ~1e-12 against
closed forms; an adversarial campaign actively tries to falsify them and already caught and fixed one
wrong theorem; and peer review will audit them regardless. The math risk is residual and backstopped.

**"Passive radar isn't new. What did you actually invent?"**
→ Correct, and I say so on the slide. Three things are the contribution: the specific always-on
source mix, the fusion of direct-scatter with plasma-perturbation across complementary bands, and —
the one genuinely new modality — lightning as a distributed tomographic illuminator. That last one
is tagged *novel* and pending a literature kill-search.

**"A physicist will say the wake is at 20–40 km but the D-region is at 60–90 km."**
→ Right — and that's on my slide before anyone asks. So the mechanism isn't overhead tomography;
it's a perturbation of subionospheric VLF paths, like the observed 'early/fast' events. And whether
the coupling is strong enough is the open kill question the whole testbed exists to measure.

**"This all sounds too advanced for a high-schooler — is it real?"**
→ That's fair to ask, so I built everything to be checkable independent of me. Re-run the router —
it's byte-identical. Run KiCad's own DRC on the output — it confirms the wins. Re-derive the
theorems — the tests already do. Attack the GPU claims — 46,080 vectors say bit-identical. The whole
design assumes you *shouldn't* trust me.

**"What's the weakest part of each project — honestly?"**
→ Router: it only fully routes 1 of 10 real boards today — the scale wall is real, and the GPU fix is
built but one gate is still red. Radar: the headline coupling number is unmeasured by anyone, and the
extension may simply not clear the noise floor. I'd rather you hear those from me than find them.

**"If the GPU speedup got retracted, why should I believe any number?"**
→ Because *we* retracted it — our own red-team, before shipping. That's the strongest possible
signal: a program that corrects its own claims is one whose surviving claims mean something. And the
surviving numbers are the bit-exact ones, which are checkable.

**"Why does Polygence owe you extra mentors — maybe you're just impatient?"**
→ The dates answer that: 16 days and my own chasing to a first meeting that produced nothing, then
nearly a month of stall. I did six unmentored weeks of real work in that gap. This isn't impatience;
it's asking for the service that was bought, at the scale the deadline requires.

---

## 7. LANDMINES — do NOT say these
- ❌ "No router does this." → ✅ "We haven't *located* a shipping router that does."
- ❌ "We can track / intercept hypersonics." → ✅ "We *detect*; tracking is future work I don't claim."
- ❌ "18 routed, 3 certified." → ✅ "17 routed, 4 certified (3 capacity + 1 physics)."
- ❌ Presenting the extension as fact. → ✅ Always "speculative — the model isn't derived, may be wrong."
- ❌ "They called me a prodigy/genius." → ✅ "Polygence's own admission assessment was as strong as
  their process allows" (institutional, once, move on).
- ❌ Naming or insulting the assigned mentor. → ✅ Describe what happened; let them infer.
- ❌ "~60,000 lines" of one repo. → ✅ "≈ 50,000 in the core workspace, ≈ 65,000 across both."
- ❌ Bare SBIR odds. → ✅ "25–35% *with a working prototype in hand*."
- ❌ Claiming a hypersonic detection exists. → ✅ It's the *goal*; validation is on solar flares.

---

## 8. NUMBER CHEAT-SHEET (instant recall)

**Situation:** assigned Jun 11 · first meeting Jun 27 (16 days) · today Jul 21 (~24 days later) ·
~6 weeks to zero direction · ~2 months since enrollment · AGU deadline ≈ Aug 5.

**Router:** ~65,000 lines Rust (≈50k core) · 21 internal boards = 17 routed + 4 certified (3 capacity
+ 1 physics) · median gap 5.4% · 10 real boards = routed 1/10, fab-clean 0/10 · CNH: 764 nets, 100%,
0 violations, 237 s, KiCad 0 unconnected, 26 real violations remaining · ecp5 BGA: 92.6%, 5 opens
(KiCad 22), honest UNDECIDED · GPU: 46,080/46,080 bit-exact, 21/21 hashes unchanged, 19.95 GB
Virgo arena on 24 GB card, 278 GB/s (vs 400 gate) · speedup 40–120× expected/≥20× gated (100–400×
RETRACTED) · dominate: 1,850,001 > 1,750,000 nm.

**Router theorems:** T3.1 `length ≥ g_min·(‖h‖−1)` · convex Hessian = tangent-chord Laplacian,
verified ~1e-8 · GPU = unique least fixpoint, schedule-independent bits.

**Radar:** ~50 strikes/s · Starlink Ku ~12 GHz · HF 3–30 MHz · σ_fwd = 4πA²/λ² · TEC K ≈ 40.3, 1
TECU ≈ 0.16 m · Fresnel r_F ≈ 106 km → 100–300 km blobs · Mach 6 ≈ 2 km/s ≈ 120 km/min · 1 ns ≈
0.30 m · nodes $100–300 / $6,500 / $29,000 / $150–300k · SBIR 25–35% w/ prototype · Luxembourg 1933
· Schumann 7.83 Hz · co-authors: Cohen (GT), Cummer (Duke), WWLLN (UW), MIT Haystack.

**Detection ladder:** rung 1 detection (claim) · rung 2 rough trajectory (aim) · rung 3 track-quality
(never claim).

---
*Delivery: pick the shortest true answer, deliver it, stop. When unsure of a number, give the shape
("about a hundred kilometers", "roughly six weeks") — never invent a precise figure. If you don't
know, say "that's exactly the question the study is designed to answer" — for the radar, that's often
the honest and strongest answer.*
