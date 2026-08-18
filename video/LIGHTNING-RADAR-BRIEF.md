# Passive Multistatic Ionospheric Sensing — Complete Project Knowledge Brief
### (Lightning-Illuminated Radar + the Cross-Modulation Tomography Extension)

---

## 0. What this document is, and how to read it

This is a **complete context transfer**. It contains everything an intelligent system needs in order to *understand* this research project end-to-end: the strategic motivation, the physics, the full mathematics, the engineering, the honest limitations, the funding path, and a speculative theoretical extension. It is **information only**. It deliberately does **not** prescribe how any downstream artifact (a presentation, a paper, a pitch) should be structured, sequenced, or styled — those decisions belong to whoever consumes this brief. Treat every framing here as *subject-matter content to be understood*, not as an outline to be reproduced.

**Epistemic convention (used consistently below).** This project's defining discipline is refusing to blur what is proven with what is hoped. Tags:

- **[ESTABLISHED]** — standard physics/engineering, or an already-published, already-deployed technique. Safe to assert.
- **[NOVEL]** — the genuine research contribution being claimed. Plausible, defensible, but not yet demonstrated by this project.
- **[SPECULATIVE]** — a theoretical leap whose forward model has not been rigorously derived. Order-of-magnitude reasoning only. Explicitly may be wrong.
- **[OPEN / KILL]** — the specific question whose answer determines whether a claim lives or dies. The thing an experiment must measure.

Anyone building on this material should preserve these distinctions. Overclaiming — especially conflating *detection* with *tracking*, or presenting **[SPECULATIVE]** content as **[ESTABLISHED]** — is the single fastest way to lose credibility with the audiences that matter (ionospheric physicists, DoD technical evaluators).

---

## 1. One-paragraph synopsis

Modern air defense is built on **active radar**: emit a powerful microwave signal, listen for the echo. Two threats break that picture — **stealth** (shaped and coated to kill microwave backscatter) and **hypersonics** (Mach 5+, maneuvering, plasma-shrouded). This project inverts the assumption: use **only illuminators of opportunity** — signals already filling the sky for other reasons — received by a purely **passive**, distributed network. Nothing is emitted, so there is nothing to jam or destroy; the receiver escapes the microwave band the target was shaped against; and the system survives a first strike. The architecture fuses **four modalities** spanning two physically distinct detection principles (direct scatter, and detecting the *disturbance a target makes in the ionosphere*). The genuinely novel piece is **lightning-illuminated ionospheric tomography**: ~50 lightning strikes per second worldwide form a free, continuous, unjammable pulse train that lights the lower ionosphere from below, and a hypersonic's plasma wake shows up as a moving electron-density anomaly. A separate **[SPECULATIVE]** extension — *cross-modulation tomography* — proposes turning the ionosphere from the *medium* into the *detector* by exploiting D-region nonlinearity, which would (if it works) convert blob-resolution line-integral tomography into voxel-resolution imaging.

---

## 2. The strategic problem

Two developments made the classical radar picture uncomfortable.

**Stealth.** [ESTABLISHED] Low-observable aircraft defeat radar through *shaping* (faceting/curvature that reflects incident energy away from the source) and *radar-absorbing material*, both engineered for the microwave bands (~2–18 GHz) that fire-control and search radars use. In the directions that matter, backscattered energy is suppressed by orders of magnitude.

**Hypersonics.** [ESTABLISHED] Sustained flight above ~Mach 5, often maneuvering, compresses the engagement timeline and flies trajectories that ballistic-missile early-warning geometry handles poorly. The vehicle is also wrapped in a **plasma sheath** from atmospheric heating, which further complicates any microwave return.

**The shared assumption, and its two costs.** Both threats exploit one thing baked into *every* active radar: the defender emits a powerful signal and listens for a reflection. That assumption has two costs.
1. **The emitter is a beacon.** A high-power transmitter can be geolocated, jammed, and destroyed — anti-radiation missiles exist precisely for this.
2. **The defender chooses the waveform and band** — which means the *attacker* gets to optimize against them. Shape the airframe for the exact frequencies you know the defender uses.

The project's thesis is that you escape *both* costs at once by not emitting at all.

---

## 3. The inversion: illuminators of opportunity

[ESTABLISHED] Use only signals **already present in the sky for other reasons** — communications satellites, broadcast transmitters, navigation satellites, lightning — and a network of **passive receivers**. Consequences:

- Nothing is emitted ⇒ nothing to jam, nothing to home an anti-radiation weapon onto, nothing to switch off.
- The system **survives a first strike** that would blind an active site.
- The decisive counter-stealth point: the defender is **no longer confined to the microwave band** the target was shaped against. You can choose illumination whose *physics* the shaping does not address.

This is "passive bistatic/multistatic radar." It is not new in general; what is new here is the *specific source mix* and the *fusion architecture* (§6–7), and one specific modality (§10).

---

## 4. The founding design criterion (a lesson from history)

[ESTABLISHED] The concept's hardest requirement is best stated as the failure it refuses to repeat. Early British air defense experimented with bistatic detection off broadcast transmitters; it was abandoned in part because **the illumination could be switched off** — in wartime the transmitters go dark (the blackout), and the radar dies with them. Any passive concept leaning on a small number of *switchable* civilian sources inherits that vulnerability.

**The criterion, therefore:** illumination must be *continuous and un-switch-off-able* — sources either always-on for reasons no adversary controls, or so numerous and distributed they cannot be collectively silenced. This single criterion *selected* the final source mix and *eliminated* a long list of exotic candidates (Jovian decametric emission, Schumann resonances as an illuminator, galactic-noise shadowing, pulsar timing, meteor-scatter) as too intermittent, too weak, or too speculative for a real demonstrator.

---

## 5. The two detection principles (do not conflate them)

The architecture stacks **two physically distinct** ways of seeing a target. Confusing them is the most common way to misunderstand the whole system.

**Principle A — Direct scatter.** [ESTABLISHED] The target reflects an illuminator; a receiver detects the reflection via bistatic range-Doppler. Used here at *two deliberately opposite* wavelength regimes for complementary reasons (high-band microwave for resolution; low-band HF because shaping fails there).

**Principle B — Indirect ionospheric perturbation.** [ESTABLISHED physics, [NOVEL] application to this target class] The target is *never illuminated or reflected at all.* Instead you detect the **disturbance the target makes in the ionosphere**: a hypersonic drags a plasma sheath and leaves an ionized wake, appearing as a **local electron-density anomaly** against sensing signals that pass through the region. This principle does not detect the vehicle — it detects **the hole the vehicle punches in the sky.**

---

## 6. The four modalities in full

### 6.1 Starlink passive radar — direct scatter, high band [ESTABLISHED]
Thousands of LEO satellites continuously downlink Ku-band (~12 GHz) with structured OFDM pilot tones: a persistent, multi-aspect, already-on illuminator blanketing the sky. As bistatic transmitters they give **high angular/range resolution** and dense coverage.
- **Counter-stealth mechanism: forward scatter.** When a receiver sits so the target crosses near the Tx–Rx line, the target's *forward* radar cross-section is set by its **physical silhouette** (Babinet's principle — the shadow it casts), which **cannot be shaped away** the way backscatter can (see §9.1).
- **Honest boundary:** Starlink is **not** the hypersonic layer. Ku-band's ~2.5 cm wavelength is absorbed/scattered by the hypersonic plasma sheath — the same physics as the reentry communications blackout; the plasma is a *mirror* at these frequencies. And Mach-5+ Doppler falls outside processing windows/clutter filters built for aircraft, which *reject* such returns as noise. Starlink drops out of the hypersonic role entirely. → the aircraft/stealth, high-resolution layer.

### 6.2 HF off foreign broadcasters and OTH-B — direct scatter, low band [ESTABLISHED]
At the opposite extreme, HF (~3–30 MHz, 10–100 m wavelengths) puts illumination in the **resonance region**, where wavelength ≈ airframe dimensions. Two consequences:
1. Stealth shaping and radar-absorbing material are tuned for GHz microwaves and **stop helping** when the wavelength is meters — the target scatters like a resonant structure regardless of faceting.
2. HF skywave **refracts off the ionosphere and reaches over the horizon**, giving 1000+ km standoff.
Illuminators: always-on international shortwave broadcasters (5–20 MHz), megawatt-class foreign over-the-horizon backscatter radars (Russian *Konteyner* class and analogues); US Navy VLF stations (Cutler, Jim Creek; 24/7, tens of MW) extend the mix lower for plasma-trail work; sferics are a bonus channel during storms. → the stealth-defeating, long-range, low-resolution layer.

### 6.3 GNSS TEC — indirect perturbation [ESTABLISHED]
Navigation satellites broadcast two frequencies continuously. Because ionospheric refractive delay is **frequency-dependent**, the differential delay between carriers measures **total electron content (TEC)** along each satellite-to-receiver ray (math in §9.4). A dense mesh of rays images ionospheric electron density in near-real-time. This is **mature** — it routinely detects the ionospheric signatures of rocket launches, reentries, and earthquakes. A hypersonic plasma sheath/wake is exactly the localized anomaly TEC processing was built to catch, read straight off dual-frequency GPS/Galileo with **no dedicated illuminator.** → the plasma-perturbation layer, and the *most immediately credible* because the physics is already deployed for adjacent phenomena. This is the **safe fallback** for the hypersonic-perturbation claim.

### 6.4 Lightning-illuminated ionospheric tomography — indirect perturbation [NOVEL]
~50 lightning strikes fire per second worldwide, each radiating a broadband EM pulse (a **sferic**) with strong VLF/HF content that propagates globally in the **Earth-ionosphere waveguide** and reflects off the lower ionosphere. Treat this global, continuous, distributed, unjammable pulse train as a **tomographic source lighting the ionosphere from below**, and reconstruct the electron-density field from how sferics *from known strike locations* (geolocated by existing lightning networks) are modified en route to each receiver. A hypersonic disturbance appears as a perturbation in the reconstruction.
- This is the piece with **no located prior literature** for the *continuous multi-path tomographic-imaging + transient-detection* framing — the genuine novelty of the whole stack, and therefore both highest-upside and highest-risk. It is what makes the project a research *contribution* rather than a systems integration. (Careful scoping of the novelty vs prior single-path work is essential — see §15.)

---

## 7. Why fuse all four — the architectural thesis

[ESTABLISHED reasoning] No single band or mechanism covers both threats:
- Microwave (Starlink) has resolution but is defeated by *both* stealth shaping and hypersonic plasma.
- HF defeats stealth and reaches over the horizon but is low-resolution.
- The two perturbation modalities see hypersonics precisely *where the direct modalities fail*, but say nothing about a subsonic stealth aircraft that leaves no plasma.

**Fusing a direct-scatter layer with a plasma-perturbation layer, each spanning complementary bands, covers a threat space no single passive modality can** — and every source is an illuminator of opportunity, so the whole system is passive, low-cost, covert, un-blackout-able, and un-jammable. That pairing is the architectural thesis.

---

## 8. The central honesty: detection vs tracking (the capability ladder)

[ESTABLISHED framing — the most important honesty in the program]

- **Detection** = "something fast crossed this volume in this interval."
- **Tracking** = "continuous position with bounded error, good enough to cue an interceptor."

They are separated by a **large** difficulty step, and the source mix determines which is achievable. Sferics are *intermittent* (they fire when/where storms are), so lightning illumination alone yields **glimpses, not tracks**. Continuous illuminators (HF broadcasters, OTH-B, Navy VLF) are what convert glimpses into tracks — which is why they are in the mix.

**The realistic ladder:**
1. *Plausible now* — post-event **detection** of a hypersonic plasma signature in HF data ("something Mach 6 passed through here between 14:32 and 14:33"). Itself a publishable result and a credible SBIR pitch.
2. *Hard but reachable* — real-time detection with a **rough trajectory** (Phase II-tier).
3. *Very hard, nobody has it* — **track-quality** data supporting an intercept solution.

Correct posture: demonstrate that opportunistic illumination + distributed receivers *detect* hypersonic plasma signatures; state plainly that *tracking* requires Phase-II investment in dedicated illuminators and array scaling. **Overclaiming tracking is the fastest way to lose the exact audience that knows the difference.**

---

## 9. The mathematics

Everything in this section that is not tagged [SPECULATIVE] is standard and safe to assert. Symbols are defined at first use; a glossary is in §18.

### 9.1 Bistatic geometry, Doppler, and forward scatter [ESTABLISHED]

Place a transmitter (Tx) and receiver (Rx) at positions **p_T**, **p_R**, separated by baseline `L = |p_T − p_R|`. For a target at **p**, define ranges `R_t = |p − p_T|` and `R_r = |p − p_R|`.

**Iso-range surface.** The measurable quantity from a pulse is the *bistatic range sum*
```
        R_t + R_r = c · τ            (τ = Tx→target→Rx propagation time)
```
A constant sum of distances to two foci is an **ellipse** (in 3-D, a prolate spheroid) with foci at Tx and Rx. **One Tx–Rx pair therefore locates the target on an ellipse, not at a point.** Intersecting the ellipses from *many* pairs yields a location — this is why multistatic geometry and several nodes are required (§9.7).

**Bistatic Doppler.** With target velocity **v**, and unit vectors `û_t` (target→Tx), `û_r` (target→Rx),
```
        f_B = (1/λ) d/dt (R_t + R_r) = −(1/λ) v · (û_t + û_r)
```
i.e. Doppler measures the projection of velocity onto the **bisector of the bistatic angle** β (the angle Tx–target–Rx). This matters for §11: a filter tuned for Mach 0.8 will discard the `f_B` of a Mach-6 target as an out-of-band glitch.

**Forward scatter and Babinet (the shaping-proof term).** As β → 180° (target near the Tx–Rx line), the target's forward-scatter cross-section approaches
```
        σ_fwd ≈ 4π A² / λ²
```
where `A` is the target's **physical silhouette (shadow) area**. Crucially, `σ_fwd` depends on the *shadow*, not the surface treatment — **shaping and absorber cannot reduce it.** This is the mechanism by which a geometry that would be "stealthy" in backscatter is *not* stealthy in forward scatter.

### 9.2 The bistatic radar equation (link budget) [ESTABLISHED]

Received power for the direct-scatter modalities:
```
        P_r = (P_t G_t G_r λ² σ_B) / ((4π)³ R_t² R_r² L_sys)
```
`P_t` transmit power, `G_t,G_r` antenna gains, `σ_B` bistatic RCS, `L_sys` system losses. The `1/(R_t² R_r²)` fall-off is the core sensitivity driver and, with weak opportunistic illuminators, the reason **coherent integration gain** (§9.3) is load-bearing.

### 9.3 Timing, coherence, and integration gain [ESTABLISHED]

Bistatic range is inferred from time-difference-of-arrival, so timing error maps directly to range error:
```
        δR = c · δt          (c·1 ns ≈ 0.30 m)
```
A nanosecond of clock error is ~30 cm of range error. **Coherent** combination across pulses/nodes requires **phase coherence** over the integration window `T`; the achievable gain over a single pulse is
```
        (coherent) SNR gain ≈ N          (N = pulses integrated coherently)
        (processing gain)   ≈ B · T      (time-bandwidth product)
```
This is *why* the demonstrator disciplines timing with a chip-scale atomic clock on the master node and GPS-disciplined oscillators elsewhere (§12), and why clean synchronization must be shown *before* any target claim (§14).

### 9.4 GNSS-TEC: the dispersive-delay measurement [ESTABLISHED]

The ionosphere's excess group delay is dispersive (∝ 1/f²). For carrier frequency `f`, the range delay contributed by electron content is
```
        Δρ(f) = (K / f²) · TEC ,     K = e²/(8π²ε₀ m_e) ≈ 40.3 m³/s²
```
where `TEC = ∫ n_e dl` along the ray (line integral of electron density; unit 1 TECU = 10¹⁶ el/m²). At GPS L1 (1.575 GHz), **1 TECU ≈ 0.16 m** of delay.

Because the delay is frequency-dependent, the **geometry-free (dual-frequency)** combination isolates TEC:
```
        Δρ₁ − Δρ₂ = K · TEC · (1/f₁² − 1/f₂²)   ⇒   TEC = (Δρ₁ − Δρ₂) / [K (1/f₁² − 1/f₂²)]
```
A localized wake adds `δTEC = ∫ δn_e dl` on the rays that cross it. A dense mesh of slant-TEC rays → tomographic inversion for `n_e(r)` (§9.5). (For context: the ionospheric plasma frequency is `f_p ≈ 8.98 √(n_e[m⁻³])` Hz; HF skywave refracts where `f ≈ f_p`, whereas VLF/sferics reflect off the *conductivity gradient* of the D-region, i.e. the waveguide wall, not a plasma-frequency cutoff.)

### 9.5 Tomographic forward model and inversion [ESTABLISHED]

Linearize about a background electron density. The perturbation measured on path `p` (whatever the modality — TEC delay, sferic amplitude/phase) is a weighted line integral of the density perturbation:
```
        m_p = ∫_p  κ(r) · δn_e(r) · dl                     (continuous)
```
with `κ` a modality-dependent sensitivity kernel. Discretize space into voxels `x_j = δn_e` at voxel `j`; then
```
        m = A x + noise ,     A_{pj} = (path length / weight of path p in voxel j)
```
`A` is the **projection (geometry) matrix** — a Radon-like operator. Recovering `x` is an **ill-posed inverse problem** (limited angles, uneven ray coverage), so it is regularized:
```
        x̂ = argmin_x  ‖A x − m‖²_Σ  +  λ R(x)
```
with `R` a regularizer — Tikhonov (`‖x‖²`), total-variation (`‖∇x‖₁`, edge-preserving), or a **sparsity** prior (`‖x‖₁`) when the anomaly is spatially compact. `Σ` is the noise covariance. This is the workhorse; its **resolution and detectability are set by the ray geometry and noise** (§9.6–9.7).

### 9.6 Resolution limits — the Fresnel-zone wall [ESTABLISHED]

You cannot resolve features smaller than the **first Fresnel zone** of the sensing path. For a path with segment lengths `d₁` (source→scatterer) and `d₂` (scatterer→receiver), the first Fresnel-zone radius is
```
        r_F = √( λ d₁ d₂ / (d₁ + d₂) )
```
At the midpoint of a total path `D` (`d₁ = d₂ = D/2`): `r_F = ½ √(λ D)`.

**Work the sferic numbers.** Sferic energy peaks around `f ≈ 10 kHz` ⇒ `λ = c/f = 3×10⁸ / 10⁴ = 30 km`. For a representative propagation path `D ≈ 1500 km`:
```
        r_F = ½ √(30 km × 1500 km) = ½ √(45000) km ≈ ½ (212 km) ≈ 106 km.
```
So sferic tomography images with **~100–300 km "pixels"** — *fat paintbrushes, not pencil beams.* This is a **hard physical ceiling**, independent of processing cleverness.

**Temporal cadence.** The illuminator *is the weather.* Over a region like CONUS, strike rates swing from thousands/minute in storm season to ~zero on quiet winter days. With a small number of receivers, the limiting quantity is **how many strikes actually cross the imaged volume within useful range.** Realistic refresh: **minutes** during active storms, far worse when quiet. A Mach-6 vehicle travels ~2 km/s ≈ **120 km per minute** — roughly a full resolution cell per refresh. **Consequence: you see "these paths through this region went anomalous during this one-minute window," a handful of times as the target crosses the ~10⁶ km² footprint your baselines span — never a shape, never a track.** That is exactly the *glimpse-grade detection* rung of §8.

### 9.7 Detectability envelope — Cramér-Rao view [ESTABLISHED]

For the linear-Gaussian model `m = A x + n`, `n ~ 𝒩(0, σ_n² I)`, the Fisher information and the estimator-covariance bound are
```
        F = (1/σ_n²) Aᵀ A ,      Cov(x̂)  ⪰  F⁻¹ = σ_n² (AᵀA)⁻¹
```
The diagonal of `F⁻¹` gives the **minimum resolvable perturbation** per voxel as a function of ray geometry (`A`) and noise (`σ_n`). Computing this envelope — *minimum detectable electron-density change vs receiver count and geometry, benchmarked against the ionosphere's natural variability* — is a **publishable deliverable on its own** and the quantitative heart of the feasibility study (§15).

**The one number nobody has.** [OPEN / KILL] Whether a hypersonic wake at ~20–40 km altitude **couples into the Earth-ionosphere waveguide strongly enough** to beat the ionosphere's natural churn is *unmeasured*. That sensitivity number is the thing the whole testbed exists to produce. Note also an altitude subtlety: the sferic waveguide senses the D-region lower boundary (~60–90 km), while hypersonic vehicles fly *below* that (~20–40 km) — so the relevant mechanism is closer to a **perturbation of subionospheric VLF paths** (as in lightning-induced "early/fast" events, §16.1) than to pure overhead D-region tomography.

---

## 10. The novel modality in depth — and its honest resolution reality

[NOVEL] The claim is not "sferic D-region sounding" (that exists — single-path). The claim is: **sferics + global strike-geolocation networks are an untapped, continuous, distributed tomographic sounding source for the lower ionosphere, usable to image *localized transient* perturbations across many crossing paths simultaneously.**

The mechanism: each geolocated strike is a source of *known position and known time*; each receiver records the sferic's amplitude/phase, modified by the D-region it traversed. Many strikes × many receivers = a dense, ever-refreshing **mesh of crossing paths**; invert the mesh (§9.5) for the lower-ionosphere electron-density field; a moving anomaly (a wake) appears against that field.

**The honest reality (repeat, because it is load-bearing):** by §9.6 this is a **blob** instrument — ~100–300 km pixels, minute-scale and storm-dependent cadence, glimpse-grade detection, and a **line integral has no depth** (you cannot localize *along* a ray). This last point is the *fundamental wall* that motivates the speculative extension in §16.

---

## 11. The processing stack — where the real IP lives

[ESTABLISHED that this is the defensible IP] The antennas and SDRs are **commodity**. The defensible, potentially sole-source intellectual property is the **signal-processing chain that recognizes a fast plasma object in messy, multi-source, low-SNR data.** Components:

1. **Hypersonic plasma-signature library** — built from simulation + reentry data, because no clean labeled corpus exists.
2. **Doppler processing tuned for Mach 3–20**, not Mach 0.8. Standard clutter filters *reject* hypersonic Doppler as glitches — a hypersonic is invisible to an aircraft-tuned processor not because the energy is absent but because **the filter discards it** (see `f_B`, §9.1).
3. **Multi-illuminator coherent integration** — combine returns from several transmitters for SNR (gain ≈ N, §9.3).
4. **Track-before-detect across the full array** — fuse sub-threshold hits from many nodes into one trajectory *before* any single node declares a detection (essential when per-node SNR is marginal).
5. **ML classifier** separating plasma vs aircraft vs meteor signatures.

This chain — *recognition of "fast plasma object" from opportunistic multi-source data* — is the patentable contribution. **Everything upstream of it is procurement.**

---

## 12. Hardware and software

[ESTABLISHED — real, assembled from maintained projects; none of it vaporware]

**Per lean node (~$6,500):** 2× RTL-SDR Blog V4 + a SpyVerter upconverter for HF coverage (replacing a pricier USRP B210); a Microchip CSAC SA65 chip-scale atomic clock on the master node for the timing discipline coherent multistatic processing demands (GPS-disciplined oscillators on the others); loop/whip antennas + preamps.
**Lean fleet:** four nodes ≈ **$29,000**.
**True counter-hypersonic array:** 8–16 nodes, wide (500–2000 km) baselines, ~$15K/node at the heavier spec ⇒ **$150,000–300,000** — a **Phase-II** budget, not Phase-I. (The baseline is *not a tuning parameter*; it must match the continental scale of the target — §9.1.)
**Software (entirely open-source):** GNU Radio (DSP substrate); KrakenSDR `heimdall_daq_fw` + `krakensdr_pr` (coherent multi-channel capture, passive-radar processing); `pyAPRiL` (passive-radar primitives — clutter cancellation, cross-ambiguity); GNSS-SDR (TEC); VARION / GRITI (ionospheric tomographic reconstruction).

**A separate, cheaper hardware path for the *research paper* (§15):** VLF-only receiver nodes — a wire loop or mini-whip + preamp, GPS-disciplined soundcard/SDR sampling (sferics live at 3–30 kHz, i.e. *audio* rates), GPS-PPS time-stamping — cost **$100–300 each**. Two minimum for path diversity, four ideal. Dramatically cheaper than the $6.5K radar node because it is VLF-only.

---

## 13. Funding and program path

[ESTABLISHED] Intended vehicle: a **DoD SBIR Phase I** contract. Process: register on SAM.gov, work the DSIP portal, match a solicited topic, structure the proposal to that topic's evaluation criteria. Honest odds with a *working prototype in hand* were assessed at **25–35%** — respectable for SBIR, and contingent on the prototype, not the idea. Phase I funds feasibility; the counter-hypersonic array is explicitly **Phase-II** scope (the cost bifurcation in §12).

A relationship thread: a **Palantir contact ("JJ")** re: a fellowship, which fell through on the fellowship's educational/age requirement (institutional friction of engaging a minor as a full-time W-2 employee — *not* a merit judgment). Correct read: a **won relationship to reopen after graduation**, not a closed door. The radar concept was the calling card in that outreach.

---

## 14. Risks and kill conditions

[OPEN / KILL — stated bluntly]

- **Scientific kill (the novel modality):** if lightning-illuminated tomography cannot achieve the spatial/temporal resolution to resolve a hypersonic-scale perturbation against the ionosphere's substantial natural variability, the headline novelty collapses to "a well-integrated fusion of known passive techniques" — still real, but not news. **GNSS-TEC is the safe fallback** for the perturbation claim (its physics is proven on rockets/reentries).
- **Engineering kill — synchronization:** holding time/phase coherence across a continental array with commodity front-ends is genuinely hard; the concept can quietly fail here even if the physics is right. Clean sync must be demonstrated *first*.
- **Engineering kill — SNR:** opportunistic illuminators are weak and uncontrolled; the plasma signature may not clear the noise floor without integration gains a four-node testbed cannot deliver.
- **Programmatic risk — scope discipline:** the concept sprawls across five modalities; the highest-leverage move is executing **one** end-to-end detection convincingly rather than gesturing at the full stack. Of the portfolio, this project has the **widest gap between the elegance of the concept and the difficulty of the first real measurement.**

---

## 15. The research-paper reframe (how this becomes a credible publication)

[ESTABLISHED strategy] The version that impresses serious researchers is **not** "I detected a hypersonic" — at blob resolution you can't, and claiming it is the fastest way to be dismissed by ionospheric physicists. The socks-off paper is the rigorous **detectability study**: *sferics + global strike-geolocation networks are an untapped, continuous, distributed tomographic sounding source for the lower ionosphere — here is the quantified envelope of what localized transient perturbations it can resolve, and here is the pipeline validated against a known real event.*

**Phase 0 — the kill-search (~1–2 weeks, do first).** There *is* a real body of D-region VLF remote-sensing work: subionospheric propagation off fixed narrowband transmitters, WWLLN-based studies, the Stanford VLF lineage, and single-path sferic D-region sounding (e.g. Cummer & Inan, late 1990s, *Radio Science*). The novelty must be stated **precisely** against that literature: *sferics as a **distributed tomographic illuminator**, geolocated by lightning networks, to image **localized transient** perturbations* — versus path-averaged measurements from fixed transmitters. If you cannot cleanly separate from prior work, the paper dies here. **Finding exactly where the gap is *is* half the contribution.**

**Phase 1 — forward model + sensitivity study (the core; definitely achievable).** Build a sferic-propagation forward model (mode theory / LWPC-class, or FDTD), inject a synthetic localized D-region density bump, run the inverse (§9.5), and produce the **detectability envelope** (§9.7): minimum resolvable perturbation size/magnitude vs receiver count and geometry, benchmarked against natural variability. Formulate the inversion as **sparse Bayesian tomography with physics-informed priors** to lean on computational strengths. Publishable on its own.

**Phase 2 — validation on real data (this is the credibility jump).** You will never catch a hypersonic, but nature hands you **known, logged, well-characterized** D-region perturbations: **solar flares / Sudden Ionospheric Disturbances** (GOES X-ray flux = ground truth; 2026 is near solar maximum, so events are frequent), **solar eclipses**, **lightning-induced electron precipitation**. Run the pipeline on real sferic data during one of these and show it **reconstructs the known event.** Method validated on real data against an *independent* measurement = the leap from "simulation toy" to "this works."

**Phase 3 — write hypersonic/anthropogenic detection as *future work*.** Name it as the horizon requiring the array + a target of opportunity. Naming it reads as confident; *claiming* it reads as a crank.

**Two force-multipliers (each worth more than any single experiment):**
- **Lean on public data** so Phases 0–2 need *no hardware*: WWLLN / GLD360 strike catalogs, public VLF receiver networks (Blitzortung, Stanford AWESOME lineage), IGS GNSS-TEC, GOES flare logs. Cheap VLF nodes (§12) are a *bonus, not a blocker*.
- **Get one real co-author** — a named ionospheric physicist both sharpens the science and *is* the credibility. Natural targets: Morris Cohen (Georgia Tech; runs receiver networks, supports accessible VLF science; regionally close to Memphis), the WWLLN group (Univ. Washington), Steve Cummer (Duke), MIT Haystack. Approach with a **finished artifact** (the Phase-1 sensitivity study), not a concept. *Verify current affiliations before contacting.*

**Venue.** Natural home: **AGU Fall Meeting** (7–11 Dec 2026) — but the **abstract deadline is ~5 August 2026**, tight. An AGU abstract is a *promise* of work you'll present in December; submit only if confident Phase 1–2 results will exist by then. Otherwise target **Radio Science** or **JGR Space Physics**, with a preprint on ESSOAr/arXiv, everything open-source with data.

---

## 16. THE EXTENSION — Cross-Modulation Tomography  [SPECULATIVE throughout]

> This section is a *theoretical leap*. The seed physics is real and cited; the proposed instrument and its forward model are **not** rigorously derived. Everything here is order-of-magnitude and explicitly may be wrong. It is included because it is the highest-ceiling idea in the project and reframes the fundamental limitation of §10.

**The core reframe:** turn the ionosphere from the **medium** into the **detector.**

### 16.1 The seed (real physics) [ESTABLISHED]
The D-region is **nonlinear**: a strong radio wave heats its electrons, which changes the local conductivity, which **modulates other waves passing through the same volume.**
- **The Luxembourg effect (1933):** a powerful station's modulation was detected bleeding onto *other* stations sharing the ionosphere — cross-modulation via the nonlinear D-region. Known for ~90 years.
- **HAARP:** deliberately heats the ionosphere to modulate it — the same effect, *engineered on purpose.*
- **Natural "early/fast" VLF events:** strong sferics measurably perturb subionospheric VLF transmitter paths — nonlinear D-region mixing, *already observed in data.*

The takeaway: **two waves that cross in the D-region mix.**

### 16.2 The leap: sferics as *pumps*, not one-way probes [SPECULATIVE]
Stop using sferics only as passive probes. Use them as **pumps.** Every sferic briefly heats a patch of D-region along its wavefront; any *other* signal crossing that patch — a Navy VLF carrier, an OTH-B sweep, *another sferic* — picks up an **intermodulation imprint.** The imprint is generated **only in the intersection volume** of the two waves. So instead of measuring line integrals along paths (which is *why* you get blobs), you measure **products of two known fields** — and a product **localizes.**

### 16.3 The analogy: two-photon microscopy [SPECULATIVE, illustrative]
This is exactly the trick **two-photon microscopy** used to shatter optical-imaging limits: nonlinearity confines signal to where two beams overlap, giving 3-D sectioning a single beam physically cannot. **This is two-photon microscopy of the ionosphere, with lightning as the laser and the D-region as the sample.**

### 16.4 Why it would be revolutionary (if it works) [SPECULATIVE]
- **Voxels instead of blobs.** Linear tomography can *never* localize *along* a path; wave-wave mixing gives **point-like samples at crossing volumes.** ~50 sferics/s × a dozen continuous carriers × pairwise sferic coincidences = **millions of voxel interrogations per day, from the same cheap receivers.**
- **Target-selective contrast.** A hypersonic wake is not just extra electrons — it is a region of **anomalous heating susceptibility and anomalous recovery chemistry.** It would **glow in the mixing channel while the ambient ionosphere stays dark**: background-suppressed detection, like **fluorescence.** The wake self-selects by its nonlinearity; the ionosphere's ordinary churn contributes almost nothing to this channel.
- **A new observable.** D-region recovery after a pump spans **microseconds** (electron-temperature relaxation) to **tens of seconds** (attachment chemistry). Pump-probe pairs at varying delays map the **relaxation time of every voxel** — **planetary-scale pump-probe spectroscopy.** Nobody has that instrument.

### 16.5 The math flavor [SPECULATIVE — flavor, not a derived model]

**Heating → conductivity.** A pump field `E_p` heats electrons; the electron energy balance (Joule heating vs collisional cooling) gives a temperature perturbation scaling like
```
        δT_e / T_e  ∝  |E_p|² / E_h²
```
for some characteristic heating field `E_h`. The D-region conductivity depends on `T_e` (via collision frequency), so
```
        δσ  ∝  (∂σ/∂T_e) · δT_e  ≡  χ · |E_p|²
```
where `χ` bundles the local nonlinear susceptibility (this is the field to be imaged).

**The intermodulation source.** A probe field `E_probe` crossing the heated patch sees a perturbed current `J = (σ₀ + δσ) E_probe`; the **cross term** is
```
        J_cross  ∝  χ · |E_p|² · E_probe
```
a nonlinearity quadratic in the pump and linear in the probe. It radiates **intermodulation products** at combinations of the pump-modulation and probe frequencies (the Luxembourg imprint: the pump's modulation appearing on the probe carrier). The measured intermod signal for pump `i`, probe `j` is a volume integral
```
        m_{ij}  ∝  ∫  χ(r) · A_i(r) · B_j(r) · dV
```
with `A_i ∝ |E_p,i|²` (pump-intensity field, known — the strike is geolocated) and `B_j` (probe field, known — a fixed carrier). Because the integrand is a **product of two known fields**, it is appreciable **only where both are** — the **intersection volume** — which is the localization mechanism.

**The inverse problem.** Recover `χ(r,t)` from many products `{m_{ij}}` of two known fields. This is a **bilinear inverse problem** — the measurement is bilinear in the two fields (linear in the unknown `χ`, but structured through *products* of partially-structured illumination). Its mathematical neighbors are **phase retrieval** (recover `x` from `|aᵀx|²`) and **ptychography** (recover an object from *overlapping* structured illuminations). In those problems, **randomized illumination + a sparse object ⇒ compressed-sensing recovery** with provable guarantees. Here the illumination is randomized *for free* (lightning is random in space and time), and a wake is **maximally sparse in space-time** — precisely the regime where such guarantees bite:
```
        χ̂ = argmin_χ  ‖χ‖₁   s.t.   m_{ij} = ∫ χ A_i B_j dV   ∀ (i,j)
```

**Pump-probe relaxation.** After the pump, `δT_e(t)` decays with the electron energy-relaxation time `τ_e` (µs); conductivity recovery also involves attachment/recombination chemistry with `τ_chem` (seconds). Sampling the imprint vs pump-probe **delay `Δt`** measures the per-voxel impulse response `h(r, Δt)` — **relaxation-time spectroscopy** distinguishing a wake (anomalous `τ`) from ambient plasma.

### 16.6 The kill question (and the statistical rescue) [OPEN / KILL]
**Does an ordinary sferic deposit enough energy per crossing volume for the intermod product to clear receiver noise?** Encouraging: "early/fast" VLF events prove *strong* strikes already perturb crossing paths measurably — existence proof at the *top* of the strike distribution. The rescue for *weak* crossings: the **statistics of millions of coincidences per day** — matched-filtered and stacked (SNR ~ √N) — may lift the sub-threshold ones out of the noise. This is the number a first experiment must measure; it is the difference between a revolution and a dead end.

### 16.7 Two further speculative ideas (named, not developed) [SPECULATIVE]
- **Full-waveform waveguide holography** — treat the entire Earth-ionosphere waveguide as a holographic cavity and invert the *full* multiply-reflected sferic waveform (not just first arrivals) for a volumetric field.
- **Schumann-resonance eigenmode seismology** — read global perturbations to the Schumann-resonance eigenmodes (the cavity's normal modes, ~7.83 Hz and harmonics) as a whole-cavity "seismograph" for large-scale ionospheric change.

---

## 17. Why it's genius (synthesis)

**The base project.**
1. **It escapes both costs of active radar at once** — passivity removes the beacon (nothing to jam/kill), and band-agility removes the attacker's ability to shape against a known frequency.
2. **It obeys a hard-won design criterion** — illuminators that *cannot be switched off*, the exact failure that killed earlier passive attempts.
3. **It fuses two physically distinct detection principles across complementary bands**, covering a threat space (subsonic stealth *and* plasma-shrouded hypersonics) that **no single modality can.**
4. **The IP is in the recognition, not the hardware** — commodity antennas, defensible DSP ("fast plasma object from opportunistic multi-source data"). Cheap to build, hard to copy.
5. **It is honest about the detection/tracking ladder** — which is *why* it is credible to the audience that knows the difference.

**The extension (if the kill question survives).**
6. **It turns the medium into the detector** — the ionosphere stops being noise you correct for and becomes the sensing element.
7. **It converts the fatal flaw into the feature** — the line-integral wall that forces blobs is *dissolved* by product-localization into voxels.
8. **It gives contrast that ignores clutter** — the wake self-selects by its nonlinearity; ambient churn goes dark (fluorescence-like).
9. **It opens a brand-new observable** — planetary-scale relaxation-time spectroscopy nobody can currently measure.
10. **It reuses the same cheap receivers** — the upgrade is *conceptual*, not a bigger budget.

The unifying idea: **it is not more power aimed at the problem — it is a change of physical regime that turns the hard target into the easy one.**

---

## 18. Glossary

- **Sferic** — the broadband radio pulse (strong in VLF/HF) radiated by a lightning stroke.
- **VLF / HF** — Very Low Frequency (3–30 kHz) / High Frequency (3–30 MHz).
- **D-region** — lowest ionospheric layer (~60–90 km); reflects VLF, absorbs HF; strongly day/night dependent.
- **E / F regions** — higher ionospheric layers (~90–150 km / ~150–400 km).
- **Earth-ionosphere waveguide** — the spherical shell between ground and lower ionosphere in which VLF propagates globally with low loss.
- **Bistatic / multistatic radar** — Tx and Rx separated (bistatic); many separated nodes (multistatic).
- **Illuminator of opportunity** — a transmitter used for sensing that exists for an unrelated reason.
- **Forward scatter** — bistatic geometry with the target near the Tx–Rx line; RCS set by silhouette (Babinet), not surface treatment.
- **RCS** — radar cross-section; `σ_B` bistatic, `σ_fwd` forward-scatter.
- **Doppler (bistatic)** — frequency shift from target motion, projected on the bistatic-angle bisector.
- **Fresnel zone** — the region around a ray path that dominates propagation; sets the resolution floor.
- **TEC / TECU** — total electron content along a ray; 1 TECU = 10¹⁶ electrons/m².
- **OTH-B** — over-the-horizon backscatter radar (HF, ionospheric refraction for long range).
- **WWLLN / GLD360 / Blitzortung** — global lightning geolocation networks.
- **GOES X-ray flux** — satellite measurement used as ground truth for solar flares / SIDs.
- **SID** — Sudden Ionospheric Disturbance (D-region ionization spike from a solar flare).
- **LWPC** — Long-Wave Propagation Capability (waveguide-mode VLF propagation model).
- **Cramér-Rao bound** — the minimum variance of an unbiased estimator; here, the detectability envelope.
- **Ptychography / phase retrieval** — inverse problems recovering an object from (overlapping) intensity/product measurements; mathematical neighbors of the cross-modulation inverse.
- **Compressed sensing** — recovering a sparse signal from few measurements via ℓ1 minimization under incoherent/random sampling.
- **Pump-probe spectroscopy** — perturb ("pump"), then interrogate ("probe") at varying delay to measure relaxation dynamics.
- **CSAC / GPSDO** — chip-scale atomic clock / GPS-disciplined oscillator (timing discipline).

---

## 19. Epistemic ledger (what is what)

**[ESTABLISHED] — safe to assert as physics/engineering fact**
- The stealth/hypersonic problem and the two costs of active radar (§2).
- Passivity and band-agility of illuminators of opportunity (§3); the switch-off design criterion (§4).
- The two detection principles (§5).
- Starlink forward-scatter counter-stealth *and* its plasma-sheath/Doppler boundary (§6.1); HF resonance-region shaping defeat + over-horizon skywave (§6.2); GNSS-TEC perturbation sensing (§6.3, §9.4).
- All of §9 except where tagged: bistatic geometry/Doppler/Babinet (§9.1), radar equation (§9.2), timing/integration (§9.3), TEC math (§9.4), tomographic forward/inverse (§9.5), Fresnel-zone resolution incl. the ~100–300 km number (§9.6), Cramér-Rao envelope (§9.7).
- The detection-vs-tracking ladder (§8); IP-in-the-DSP (§11); hardware/software realism (§12); SBIR path (§13).
- The seed physics of D-region nonlinearity: Luxembourg effect, HAARP, early/fast VLF events (§16.1).

**[NOVEL] — the research contribution being claimed (plausible, undemonstrated)**
- Sferics as a *distributed, continuous tomographic illuminator* for imaging *localized transient* lower-ionosphere perturbations (§6.4, §10) — pending the Phase-0 kill-search (§15).
- The specific *fusion* of direct-scatter + plasma-perturbation modalities as a counter-stealth-and-hypersonic architecture (§7).

**[SPECULATIVE] — theoretical leap, forward model not derived; may be wrong**
- The entire cross-modulation tomography extension (§16): sferics-as-pumps, product-localization to voxels, target-selective "glow," pump-probe relaxation spectroscopy, and the bilinear-inverse math (§16.5); plus waveguide holography and Schumann-resonance seismology (§16.7).

**[OPEN / KILL] — the questions that decide the claims**
- Does a hypersonic wake at 20–40 km couple into the waveguide strongly enough to beat natural variability? (§9.7, §14) — decides the base novelty; GNSS-TEC is the fallback.
- Can lightning tomography resolve a hypersonic-scale perturbation at all, given the Fresnel/cadence limits? (§10, §14).
- Can commodity front-ends hold continental time/phase coherence? (§9.3, §14).
- Does a single sferic deposit enough energy per crossing volume for the intermod product to clear noise — and if not, does stacking millions of coincidences rescue it? (§16.6) — decides the extension.

---

*End of brief. Everything above is context about the project. What to build from it — and what to include or omit — is left entirely to the reader.*
