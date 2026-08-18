# M0 round 2 — adversarial determinism & robustness re-audit

#M0 #law-checker #law-numerics #law-stopping

Date: 2026-07-11 (late). Auditor: independent adversarial agent (determinism/robustness
beat, re-verification round 2 after the D-058 fix pass). Read in full: the 462-line
directive, `launch-prompt.txt` (Dave's overrides), [[Home]], [[Reference/Agent Protocol]].
Vault notes relied on: [[Audit/M0 round 1 — determinism]], [[Audit/M0 round 1 — gates]],
[[Audit/M0 round 1 — fidelity]], [[Sessions/2026-07-11 M0 fixes round 1]],
[[Sessions/2026-07-11 M0 build]], [[Design Notes/M0 skeleton design (SYNTHESIZED)]].
Repo audited: `C:\Users\Davi\loom\ceiling-router` @ `da837e5` (main, clean tree before
and after — verified byte-clean at close). All plants ran in an isolated throwaway clone
under the session scratchpad (`tw-det2-isolated`); the real repo was never mutated
(build outputs under gitignored `target/` only).

## Verdict

**M0 gate is honestly green. The round-1 blocking hole is closed and stays closed under
re-attack. Zero blocking findings; zero new repo defects.** Everything was re-run, not
just the fixed item: every attack I mounted was caught by the gate it targets, and this
round also closed round 1's one unverified claim (the seed-derivation goldens are now
independently re-derived, not just repeatable).

## Gates run (all witnessed personally this shift)

1. **`cargo xtask ci` (real repo @ da837e5) — ALL TEN STAGES GREEN in 17.3 s**: fmt ·
   11 text gates (21 LINT-ALLOW escapes, each clause-bearing; checker 114/900) · deps
   closure (22 crates) · clippy -D warnings · test --workspace --locked (all suites,
   incl. the 12 xtask planted self-tests and the rewritten walked t_determinism) ·
   determinism ("run directory byte-exact, 9 artifacts walked, identical file sets";
   seed-1 differs) · schema sanity · coverage (cli 96.9 / core 94.8 / run 90.4 ≥ 85,
   all 22 crates accounted) · cargo-deny licenses · gpu feature check.
2. **T-DETERMINISM re-attack (the round-1 handoff requirement), both halves RED:**
   - D2a (byte-diff): planted a pid-bearing `stage{k}/extra.json` written after every
     stage_result → `cargo xtask determinism` exit 1: "decision artifact differs between
     runs: … stage0/extra.json (§3.2 byte-compare)"; pinned `t_determinism` FAILED:
     "artifact stage0/extra.json must be byte-identical (§3.2)".
   - D2b (file-set asymmetry): planted pid-NAMED `extra_{pid}.json` → exit 1 naming
     both directions ("only in first run: [stage0/extra_12352.json …]; only in re-run:
     [stage0/extra_44424.json …]"). Corollary finding 3 (missing artifact) is covered by
     the same set-equality check and by `t_planted_unwalked_artifact_violation`, which I
     read line-by-line: extra / present-but-differing / missing / unmasked-log-diff /
     report-diff-outside-RESOURCES / zero-artifact all red against the REAL
     `compare_runs`; masked-telemetry-only diffs pass. Control: clean tree green.
   - Fix-code review: masks match by name at root only (nested `log.jsonl` compares
     strictly — safe direction); `masked_log` still enforces seq-from-0 order; report
     mask is exactly the RESOURCES section; `pipeline::artifact_hashes` walks
     dynamically and excludes exactly {log.jsonl, report.md} at root; three independent
     walkers as D-058 claims; pin moved in `ci/pins.toml` with same-commit D-058
     (D-031 sanctioned edit) — pins gate green on HEAD.
3. **Seed derivation §3.2 — independently re-derived from scratch** (round 1 could not
   verify this): hand-written Python ChaCha12 block function + hashlib sha256, zero
   shared code with the repo — all 12 golden fingerprints at seed 0 MATCH
   (`sha256(le64(seed) ‖ module_utf8) → ChaCha12 keystream first-u64 LE`); seed 1 moves
   the stream. The derivation is pure byte arithmetic: no time, locale, path-separator,
   or platform input anywhere. Non-perturbation is structural (pure function of
   (seed, label)) + `t_seed_new_module_no_perturbation`.
4. **Law 2 as a Cargo fact — three attacks in the throwaway, all caught by
   `cargo xtask deps` (exit 1, offender named):** checker + `rand_chacha` (forbidden
   external); master + `ceiling-checker` (router reaching checker internals); checker +
   `ceiling-run` (internal dep plus five transitively-exposed externals — jsonschema,
   rand_chacha, rand_core, sha2, windows-sys — each named individually).
5. **CLI robustness battery (real binaries, every Appendix H path):**
   `stage0..stage5 --run` / `bench` (bare and with flags) / `calibrate` → exit 3 with
   §7.6-form UNDECIDED lines naming the owning milestone; `check` with 0 or 2 artifact
   flags → 2; `check` proper shape against the stub → 3 (honest); missing file / wrong
   extension / directory-as-board → 2 with InputError naming file + nearest supported
   alternative; unknown subcommand / bad `--seed` / no args → 2; `--help` → 0; hidden
   `--panic-self-test` → 4 via catch_unwind with repro dump verified on disk
   (`artifacts/repro/panic/repro.txt`); `ceiling-checker.exe` bad args → 2, stub → 3.
   **No panic escaped on any path** (the self-test's stderr trace is the deliberate
   panic being caught; exit code and repro dump are correct).
6. **JSONL validation on write AND read — 6/6 adversarial probes red-team-pass**
   (throwaway test `adversary_probe_r2.rs`): unknown event kind rejected by the
   write-side validator AND `read_log`; wrong-typed conditional payload (string
   `wall_ms`) rejected both sides; out-of-range `stage: 6` rejected; `warning_degraded`
   without a `§` clause rejected; `read_artifact` rejects unknown/lying/absent `schema`
   ×3; seq gap (0→2) rejected on read.
7. **Windows/EOL hygiene:** fresh clone under global `core.autocrlf=true` → 157 tracked
   files `i/lf`, working tree lf except the ps1 (crlf by policy); board formats `-text`.
   Direct byte count over every emitted artifact of a fresh run: **zero CR bytes** (a
   first-pass `od|grep` false-positive was chased down and disproven by direct count).
   Long-path re-check: 429-char report path written fine on this host
   (LongPathsEnabled=1; round-1 F6 default-host caveat stands as recorded).
8. **Planted lint battery regression (fixes regress other gates — re-proven):** four
   simultaneous plants (missing header in persist; `x < 1e-9` in master; `.round() as
   i64` in realize; checker inflated to 915 lines) → `cargo xtask lints` exit 1 naming
   all five expected violations (the literal trips both rules), checker itemized
   915/900 per file.
9. **Records:** STATE.md carries the fix-round DONE entry and the corrected LINT-ALLOW
   count (21, matches the gate); DECISIONS.md = 41 entries (D-001..D-040 + D-058, with
   the D-041..D-057 reservation line); GAPS.md unchanged and correct (§2.14 five +
   G-T6-CONST + G-HIGHS-RAY); docs/design (m0-skeleton + api-map) / docs/schemas ×3 /
   docs/perf present; `.gitignore` has /target and /artifacts; toolchain pinned 1.97.0.

## Findings

**Zero blocking. Zero new repo defects.** The recorded-debt minors from round 1 were
re-checked and are all still open exactly as recorded (none regressed, none silently
closed): `#[path]` smuggling not yet banned (gates-F1/det-F1 — no `#[path` pattern in
`xtask/src/lints.rs`); `now_ms(`/`Stopwatch::start(` call sites not yet banned (det-F2);
`log_event/1` tolerates unknown extra fields (det-F3); the stale D-015 `COORD_ABS_MAX`
i128 claim awaits the D-041 amendment as M1's first act (fidelity-F3/det-F4 — escalates
to blocking if M1 code lands against 2^40); write-side log validation debug-only, per
D-010 (det-F5); tolerance-literal laundering through a let-binding (gates-2/fidelity-F6);
pins coupling checks HEAD + working tree only (gates-4). All have named owners and
milestones; carrying them unchanged is the recorded plan, not drift.

### New finding (minor, campaign process — not a repo defect)

**Concurrent auditors collided in a shared scratchpad throwaway.** My first throwaway
clone (`tw2`) was mutated mid-experiment by another concurrent agent running its own
determinism attacks (plants appeared and changed between two of my reads; its
`det-attack-*.out` transcripts landed in my clone; its first run blocked on MY build
lock). Nothing reached the real repo or the vault, but shared mutation invalidates both
agents' experiments and could, at worst, let one agent's plant leak into another's
"clean control" run. I abandoned `tw2` and re-ran everything in a uniquely named clone
(`tw-det2-isolated`). **Recommend an Agent Protocol line: throwaway experiment dirs must
be uniquely named per agent (e.g. suffix a nonce), never a shared conventional name like
`tw/`.**

## What round 2 closed vs round 1

- Round-1 blocking finding 1 + corollary 3: FIXED and re-attack-proven red (D2a, D2b).
- Round-1 "could not verify" item (independent seed-golden cross-check): now verified
  by from-scratch re-derivation, 12/12 match.
- Everything else re-run green: no regression from the D-058 fix anywhere.

## Repro pointers

- Isolated throwaway with all attacks: session scratchpad `tw-det2-isolated/` (D2a/D2b
  plants + reverts, Law-2 attacks A/B/C, lint plants, `adversary_probe_r2.rs` 6/6).
- Independent seed derivation: session scratchpad `seed_rederive.py` (pure
  hashlib + hand-rolled ChaCha12; prints MATCH per module).
- Real-repo gate transcript: session scratchpad `ci-real.log` (ALL TEN STAGES GREEN,
  17.3 s, 2026-07-11).

## Handoff

- M0 stays honestly green; nothing here blocks M1 launch.
- M1 must still apply D-041 first (the standing watch item), and the M1 audit round
  should re-test `#[path]` smuggling and literal laundering once real numeric code
  exists (the round-1 fix-order suggestion stands).
- Orchestrator: consider the unique-throwaway-name protocol line above before the next
  parallel audit wave.

---

# Round 2b — re-verification after the fn-length fix pass (f515f61)

Date: 2026-07-12. Auditor: independent adversarial agent (determinism/robustness beat),
re-verification after fix round 2 ([[Sessions/2026-07-11 M0 fixes round 2]], commits
8b0c51b + f515f61, D-059). The section above this line is the previous shift's record at
da837e5 and is preserved untouched; everything below is this shift's own witness.
Read in full this shift: the 462-line directive (all pages), `launch-prompt.txt`, [[Home]],
[[Reference/Agent Protocol]]. Vault notes relied on: [[Sessions/2026-07-11 M0 fixes round 2]],
[[Sessions/2026-07-11 M0 fixes round 1]], [[Audit/M0 round 1 — determinism]], the round-2
sections above, [[Audit/M0 round 2 — fidelity]]. Repo audited:
`C:\Users\Davi\loom\ceiling-router` @ **f515f61** (main, clean before AND after —
`git status --porcelain` empty at close). All plants ran in an isolated, uniquely named
throwaway clone in the session scratchpad (`tw-det3-r2b-a7f3`, per the round-2 unique-name
protocol recommendation); the real repo was never mutated.

## Verdict

**M0 gate is honestly green at f515f61. The fn-length fix pass regressed nothing: every
gate re-attacked this shift went red on its plant and green on its control.** Zero
blocking findings. One new minor finding (the fn-length escape hatch accepts a
nonexistent D-###, below).

## Gates run (all witnessed personally this shift, everything re-run — not just the fix)

1. **`cargo xtask ci` (real repo @ f515f61) — ALL TEN STAGES GREEN in 17.5 s, exit 0**:
   fmt · 12 text gates incl. fn-length (21 LINT-ALLOW escapes; checker 114/900) · deps
   closure (22 crates) · clippy -D warnings · test --workspace --locked · determinism
   ("run directory byte-exact (9 artifacts walked, identical file sets)"; seed-1 differs)
   · schema sanity (3 schemas) · coverage (cli 97.2 / core 94.8 / run 90.4 ≥ 85; 22
   crates accounted, pending list carries milestones, gui/xtask exempt with justification)
   · cargo-deny licenses · gpu feature check.
2. **T-DETERMINISM re-attack, both halves RED, control green** (throwaway):
   - D2a byte-diff: pid-bearing `stage{k}/extra.json` planted after every stage_result →
     `cargo xtask determinism` **exit 1** "decision artifact differs between runs: …
     stage0/extra.json (§3.2 byte-compare)"; pinned `t_determinism` **FAILED**.
   - D2b file-set asymmetry: pid-NAMED `extra_{pid}.json` → **exit 1** naming both
     directions ("only in first run: [stage0/extra_44728.json …]; only in re-run:
     [stage0/extra_41552.json …]").
   - Control (plant reverted): exit 0, "9 artifacts walked, identical file sets".
   - The 8b0c51b refactor's byte-identical claim holds: the walked compare passes on the
     refactored pipeline, and `t_seed_pin` goldens are untouched.
3. **Law 2 as a Cargo fact — three attacks, all caught by `cargo xtask deps` (exit 1,
   offender named), control green (22 crates)**: checker + `rand_chacha` (forbidden
   external); master + `ceiling-checker` (router reaching checker internals); checker +
   `ceiling-run` (internal dep AND its transitively exposed externals — jsonschema,
   rand_chacha, rand_core, sha2, windows-sys — each named individually).
4. **Five-plant lint battery (regression: does the new fn-length gate coexist with the
   old gates?) — `cargo xtask lints` exit 1 naming all six expected violations, control
   green**: missing header (persist, Law 1) · `v < 1e-9` in master (trips BOTH
   float-compare and negative-exponent-literal rules, §3.1/Law 3) · `.round() as i64` in
   realize (§7.2 snap policy) · checker inflated to 915/900 with per-file itemization
   (Law 2 hard budget) · planted 68-line product fn in master ("fn `planted_long_fn` is
   68 physical lines (> 60) … policy D-059").
5. **fn-length escape-hatch discipline probed both ways**: escape comment with NO D-###
   token → exit 1 (discipline gate red — good); escape citing **nonexistent D-999** →
   **exit 0, all gates green** (new minor finding F-R2B-1 below).
6. **CLI robustness battery (real binaries, 20 paths, every Appendix H command)**:
   `route` noop board → 3 with the §7.6 UNDECIDED line verbatim; `stage0/3/5 --run` → 3
   naming the owning milestone; `bench` (bare + flags) → 3 (M8); `calibrate` → 3 (M2,
   §6.3.7); `check` with 0 or 2 artifact flags → 2 (Appendix H usage); `check` proper
   shape vs stub → 3 (honest); missing file / wrong extension / directory-as-board → 2
   with InputError naming file + nearest supported alternative; unknown subcommand / bad
   `--seed` / no args → 2 (clap); `--help` → 0; `route --panic-self-test` → **4** via
   catch_unwind with repro dump on disk (`artifacts/repro/panic/repro.txt` under the
   invoking cwd); `ceiling-checker.exe` bad args → 2, proper shape → 3. **No panic
   escaped on any path.** (Note: `--panic-self-test` is a `route` flag, not a top-level
   flag — bare `ceiling --panic-self-test` is a clap error, exit 2, also fine.)
7. **JSONL schema validation on write AND read — 6/6 adversarial probes pass with
   attributable controls** (throwaway `crates/run/tests/adversary_probe_r3.rs`; all
   handcrafted events carry a schema-valid 64-hex run_id so every rejection is
   attributable to the planted defect, and positive controls prove the accept path):
   unknown event kind rejected by write-side validate AND `read_log`; wrong-typed
   payload (string `wall_ms`) rejected; out-of-range `stage: 6` rejected; typed writer
   refuses `warning_degraded` without a `§` clause (and accepts it WITH one);
   `read_log` rejects a seq gap (0→2) and a lying `schema` version, accepts the valid
   control line; `read_artifact` rejects unknown/absent/nonconforming `schema` ×3.
   Discovered en route: the schema also pins `run_id` to `^[0-9a-f]{64}$` — stricter
   than round 2 recorded.
8. **Seed derivation §3.2 — independently re-derived from scratch AGAIN** (fresh
   implementation, not the previous auditor's script): hand-rolled ChaCha12 block
   function + hashlib sha256, first self-validated against published known-answer
   vectors (ChaCha20 zero-key block `76b8e0ada0f13d90…`, ChaCha12 zero-key block
   `9bf49a6a0755f953…`), then **all 12 golden fingerprints at seed 0 MATCH**
   (`sha256(le64(seed) ‖ module_utf8) → ChaCha12 keystream first-u64 LE`); seed 1 moves
   the stream. Pure byte arithmetic — no time, locale, path-separator, or platform input.
   (Honesty note: my first run MISMATCHED 12/12 — the bug was in MY diagonal-round
   indices, caught by the known-answer self-test. The KAT step is what makes an
   independent re-derivation evidence rather than noise; recommended protocol for future
   re-derivations.)
9. **Windows/EOL hygiene**: `git ls-files --eol` → 157/157 tracked files `i/lf w/lf`
   under global `core.autocrlf=true` (committed `.gitattributes` wins; board formats
   `-text`, ps1 crlf); direct byte count over every artifact of a fresh `route` run:
   **zero CR bytes**; run layout and run_id reproduced identically from a different cwd
   and `--out` (run_id excludes `--out` per D-011/D-040 — witnessed: same 64-hex id from
   CI's target dir and my scratchpad run).
10. **Records**: STATE.md carries the fix-round-2 DONE entry + fn-length DRIFT-WATCH
    line; DECISIONS.md ends at D-059 (dated, rationale, alternatives; D-041..D-057
    reservation intact); GAPS.md unchanged (§2.14 five + G-T6-CONST + G-HIGHS-RAY, table
    form, honest-wrapper column); tolerances module carries Consumed-by/Safe-direction
    per constant (machine-enforced); `core/ids.rs` is blake2b-256; toolchain pinned
    1.97.0; docs/design + docs/schemas ×3 + docs/perf present; `.gitignore` /target
    /artifacts.

## Findings

### F-R2B-1 (minor) — fn-length escape accepts a D-### that does not exist
Verified in the throwaway: a 68-line product fn under
`// LINT-ALLOW(fn-length): D-999 probing escape discipline` passes `cargo xtask lints`
(exit 0) although **D-999 exists nowhere in DECISIONS.md**. The discipline gate enforces
the escape's SHAPE (a `D-###` token — the no-token variant goes red) but not the
reference's existence, unlike the gap-id gate, which cross-checks every `GapId` against
GAPS.md. A future agent could therefore "pay" for a long fn with a fabricated decision
and CI stays green; the only tripwires are the printed ledger count and diff review.
Minor, not blocking: the target violation (an undocumented long fn) is still caught, the
escape is visible in the diff and counted, and the ledger is at zero fn-length escapes.
**Recommend (cheap, symmetric with the gap-id gate): cross-check every `LINT-ALLOW(…): D-###`
reference against DECISIONS.md's `## D-###` headings, with a planted self-test.**

### Recorded-debt minors from rounds 1–2 — re-checked, all still open exactly as recorded
`#[path]` smuggling not banned (no `#[path` pattern in xtask/src/lints.rs); `now_ms(` /
`Stopwatch::start(` call sites not banned; `log_event/1` has no `additionalProperties`
(stage_result has 1, run_manifest 3); D-015 2^40/i128 doc claims await D-041 as M1's
first act (escalates to blocking if M1 numeric code lands against 2^40); write-side log
validation debug-only (D-010; reader always validates — re-witnessed in probe 7);
tolerance-literal laundering; pins depth. Carrying them unchanged is the recorded plan.

## Repro pointers
- Isolated throwaway with all attacks/reverts and transcripts: session scratchpad
  `tw-det3-r2b-a7f3/` (det-attack.out, det-attack-b.out, det-control.out, law2-{a,b,c,
  control}.out, lint-battery.out, lint-control.out, escape-probe{,2}.out,
  `crates/run/tests/adversary_probe_r3.rs` 6/6).
- Independent seed re-derivation with KAT self-test: scratchpad `seed_rederive_r2b.py`.
- CLI battery outputs: scratchpad `cli-battery/`.

## Handoff
- M0 is honestly green at f515f61; the fn-length fix regressed nothing; nothing here
  blocks M1.
- F-R2B-1 is a one-function xtask patch + planted self-test; cheapest landed together
  with the already-queued `#[path]`/`now_ms` ban patch before or during M1.
- The D-041 amendment remains M1's mandatory first act (standing watch item).
