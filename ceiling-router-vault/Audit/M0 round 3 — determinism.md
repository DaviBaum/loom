# M0 round 3 — adversarial determinism & robustness re-audit

#M0 #law-checker #law-numerics #law-stopping

Date: 2026-07-12. Auditor: independent adversarial agent (determinism/robustness beat,
re-verification round 3 after the fix pass for round-3 fidelity F1). Tier A ingestion:
the 462-line directive in full (all pages), `launch-prompt.txt` (Dave's overrides),
[[Home]], [[Reference/Agent Protocol]]. Vault notes relied on:
[[Sessions/2026-07-11 M0 fixes round 2]] (incl. its appended round-3 fix pass — the fix
under audit), [[Audit/M0 round 3 — fidelity]], [[Audit/M0 round 2 — determinism]] (both
shifts), [[Audit/M0 round 2 — fidelity]], [[Audit/M0 round 1 — determinism]],
[[Audit/M0 round 1 — gates]], [[Sessions/2026-07-11 M0 build]],
[[Decisions/D-059 Part XII 60-line function standard]],
[[Design Notes/M0 skeleton design (SYNTHESIZED)]].

Repo audited: `C:\Users\Davi\loom\ceiling-router` @ **40fbf59** (main, `git status
--porcelain` empty before AND after every gate run — the real repo was never mutated).
All plants ran in a uniquely named throwaway clone in the session scratchpad
(`tw-det4-r3-c9e1`, per the round-2 unique-name protocol). Everything re-run, not just
the fixed item — fixes regress other gates.

## Verdict

**M0 gate is honestly green at 40fbf59. The round-3 F1 fix (fn-length escape hatch now
requires its D-###) is real, catches its target violation through the real entry point,
and regressed nothing: every gate re-attacked this shift went red on its plant and green
on its control.** Zero blocking findings. One NEW minor finding (ci/deps.toml edits lack
the DECISIONS.md git-coupling that ci/pins.toml has — a silent Law-2 whitelist widening
rides CI-green; below). All carried minors re-checked, still open exactly as recorded.

## Gates run (all witnessed personally this shift)

1. **`cargo xtask ci` (real repo @ 40fbf59) — ALL TEN STAGES GREEN in 17.3 s, exit 0**:
   fmt · 12 text gates incl. fn-length + discipline (21 LINT-ALLOW escapes, each
   clause-bearing; checker 114/900) · deps closure (22 crates) · clippy -D warnings ·
   test --workspace --locked (incl. the extended `t_planted_fn_length_violation`) ·
   determinism ("run directory byte-exact (9 artifacts walked, identical file sets)";
   seed-1 differs) · schema sanity (3 schemas) · coverage (cli 97.2 / core 94.8 /
   run 90.4 ≥ 85; 22 crates accounted) · cargo-deny licenses · gpu feature check.
   Tree byte-clean after. Transcript: scratchpad `ci-real-r3det.log`.
2. **T-DETERMINISM re-attack, both halves RED, control green** (throwaway):
   - D2a byte-diff: pid-bearing `stage{k}/extra.json` planted after every stage_result →
     `cargo xtask determinism` exit 1 "decision artifact differs between runs: …
     stage0/extra.json (§3.2 byte-compare)"; pinned `t_determinism` FAILED on the same
     plant ("artifact stage0/extra.json must be byte-identical (§3.2)").
   - D2b file-set asymmetry: pid-NAMED `extra_{pid}.json` → exit 1 naming both
     directions (only-in-first-run / only-in-re-run lists, all six stages).
   - Control (plant reverted): exit 0, "9 artifacts walked, identical file sets".
   - Gate code re-read this shift (xtask/src/determinism.rs): recursive walk, file-set
     equality both directions, vacuous pass refused, masks exactly {ts_ms, wall_ms,
     rss_bytes} + RESOURCES section, by name at run root only; nested log.jsonl would
     compare strictly (safe direction).
3. **Law 2 as a Cargo fact — attacks in the throwaway, target violations caught,
   control green (22 crates):**
   - checker + `rand_chacha` → `cargo xtask deps` exit 1: "ceiling-checker: external
     closure dependency `rand_chacha` not in its ci/deps.toml whitelist (D-006)".
   - master + `ceiling-checker` (router reaching checker internals) → exit 1:
     "ceiling-master: internal closure dependency `ceiling-checker` not in whitelist".
   - NEW probe — whitelist widening: master + checker in BOTH Cargo.toml and
     ci/deps.toml, NO DECISIONS.md edit → `cargo xtask deps` exit 0 AND
     `cargo xtask lints` exit 0. See finding F1 below (minor).
4. **fn-length round-3 fix re-attacked end-to-end (the fixed item), all four probes:**
   - P1 bare 68-line product fn in crates/master → `cargo xtask lints` exit 1 naming fn
     and count ("is 68 physical lines (> 60) … policy D-059").
   - P2 §-only escape (`LINT-ALLOW(fn-length): §7.3 …`) → exit 1, BOTH violations named:
     fn-length gate red on the fn AND discipline gate "fn-length escape must cite its
     licensing DECISIONS entry" — the round-3 F1 target violation now goes red.
   - P3 legitimate hatch (`D-059 <why>`) → exit 0, suppressed AND counted (escapes 22).
   - P4 fabricated `D-999` citation → exit 0 (rides green): the F-R2B-1 residual, open
     exactly as the D-059 amendment records it (form-only check; existence cross-check
     is the pre-recorded escalation). Control: exit 0, 21 escapes = STATE.md's count.
   - (My first P2 plant was written cp1252 by my own tooling and broke the gate's UTF-8
     read — an auditor-side bug, re-run in UTF-8; noted for honesty.)
5. **Four-plant lint battery regression** (header stripped from persist · `v < 1e-9`
   comparison in master, trips BOTH tolerance-literal rules · `.round(` in realize ·
   checker inflated to 915/900 itemized per file) → `cargo xtask lints` exit 1, 5/5
   violation classes named in one run; control green (checker 114/900).
6. **CLI robustness battery (real binaries, 20 paths, every Appendix H command)** —
   exit codes exactly per §3.3/§7.6, no panic escaped on any path:
   route noop board → 3 with the §7.6 UNDECIDED final line verbatim; stage0/3/5 --run →
   3 naming the owning milestone; bench (bare + flags) → 3 (M8); calibrate → 3 (M2,
   §6.3.7); check with 0 or 2 artifact flags → 2; check proper shape vs stub → 3
   (honest); missing file / wrong extension / directory-as-board → 2 with InputError
   naming file + nearest supported alternative; unknown subcommand / bad --seed /
   no args → 2 (clap); --help → 0; `route --panic-self-test` → 4 via catch_unwind,
   repro dump on disk (`artifacts/repro/panic/repro.txt` under the invoking cwd, named
   on stderr); `ceiling-checker.exe` bad args → 2, proper shape → 3.
7. **JSONL schema validation on write AND read — 7/7 adversarial probes pass with
   positive controls** (throwaway `crates/run/tests/adversary_probe_det4.rs`, written
   from scratch this shift): unknown event kind rejected by write-side validator AND
   `read_log`; wrong-typed payload (string `wall_ms`) rejected both sides; out-of-range
   `stage: 6` rejected, `stage: 5` control accepted; typed writer refuses
   `warning_degraded` without a `§` clause and accepts with one; `read_log` rejects a
   seq gap (0→2), accepts contiguous control; `read_artifact` rejects lying/unknown/
   absent `schema` ×3, accepts valid control; **`write_artifact` refuses a
   schema-invalid payload — artifact write-validation is release-independent** (the
   debug-only carve-out is the log writer only, per D-010; reader always validates).
8. **Seed derivation §3.2 — independently re-derived from scratch a THIRD time**
   (my own Python ChaCha djb-variant + hashlib sha256, zero shared code with the repo
   or prior auditors' scripts; KAT self-test first per the round-2b protocol: ChaCha20
   zero-key block `76b8e0ad…` and ChaCha12 zero-key block `9bf49a6a…` both MATCH
   published vectors): **all 12 golden fingerprints at seed 0 MATCH**
   (`sha256(le64(seed) ‖ module_utf8) → ChaCha12 keystream first-u64 LE`); seed 1 moves
   the stream. Pure byte arithmetic — no time, locale, path-separator, or platform
   input anywhere in the derivation. Script: scratchpad `seed_rederive_det4.py`.
9. **Windows/EOL hygiene**: `git ls-files --eol` → **157/157 tracked files `i/lf w/lf`**
   under global `core.autocrlf=true` (committed `.gitattributes` wins; board formats
   `-text`, ps1/cmd/bat crlf by policy); direct byte count over every artifact of a
   fresh route run: **zero CR bytes in 9 files** (log.jsonl and report.md included).
   run_id reproduced identically from three different locations this shift (real-repo
   CI target dir, throwaway determinism dir, my scratchpad `--out`): same 64-hex id —
   `--out`/cwd excluded from decision inputs as D-011/D-040 record.
10. **Records**: DECISIONS.md = 42 `## D-` entries incl. the dated D-059 amendment
    (hole, two-ended enforcement, honest form-only residual); STATE.md round-3 DONE
    entry + DRIFT-WATCH line (record-only fix refused); GAPS.md unchanged (§2.14 five +
    G-T6-CONST + G-HIGHS-RAY, honest-wrapper column); docs/design + docs/schemas ×3 +
    docs/perf present; .gitignore /target /artifacts; .gitattributes explicit eol
    policy; toolchain pinned 1.97.0.

## Findings

### F1 (minor, NEW) — ci/deps.toml lacks the same-commit DECISIONS.md coupling that ci/pins.toml has

D-006: "Editing this file requires a same-commit DECISIONS.md entry." Nothing enforces
it. Witnessed in the throwaway: adding `ceiling-checker` to ceiling-master in BOTH
`crates/master/Cargo.toml` and `ci/deps.toml` with no DECISIONS.md edit → `cargo xtask
deps` exit 0, `cargo xtask lints` exit 0 — a silent Law-2 whitelist widening rides the
whole CI green. Contrast D-031: a `ci/pins.toml` edit without a DECISIONS.md edit goes
red via `pins_git_coupling` (HEAD + working tree). Minor, not blocking, because the
deps gate DOES catch its target violation (a dep not in the whitelist — attacks A and B
above), D-006 does not overclaim machine enforcement (unlike the round-3-F1 case), and
the widening is diff-visible in a file whose header states the rule. **Recommend
(cheap, mechanism already in the codebase): generalize `pins_git_coupling` to
`ci/deps.toml` (and arguably `ci/coverage.toml`), plus a planted self-test.** Same
honesty family as F-R2B-1.

### Carried minors — re-checked this shift, all still open exactly as recorded, none regressed

- F-R2B-1 fabricated `D-999` fn-length citation rides green — re-witnessed (probe P4);
  pre-recorded escalation in the D-059 amendment stands.
- `#[path]` smuggling not banned; `now_ms(`/`Stopwatch::start(` call sites not banned
  (no such patterns in xtask/src/lints.rs — re-grepped).
- `log_event.json` has no `additionalProperties` (0 occurrences; stage_result 1,
  run_manifest 3) — unknown extra fields tolerated on log events.
- Round-3 fidelity F2: `is_test_path` = `contains("/tests/")` breadth — re-read in
  lints.rs:78, unchanged; rides with the M1 evasion re-test.
- Write-side log validation debug-only (D-010; reader always validates — re-witnessed,
  and artifact writes validate release-independent, probe 7).
- Tolerance-literal laundering via let-binding; pins coupling depth (HEAD + working
  tree only); D-015/D-041 2^40 stale i128 claim (M1's mandatory first act — escalates
  to blocking when M1 kernel code lands); bench covering test → M8.

## Repro pointers

- Throwaway with all plants/reverts: session scratchpad `tw-det4-r3-c9e1/` (real repo
  never held a plant; throwaway left with only the untracked probe test).
- Transcripts: scratchpad `ci-real-r3det.log`, `det-attack-{a,b}.out`,
  `det-control.out`, `law2-{a,b,c,control}.out`, `law2-c-lints.out`,
  `fnlen-{bare,sec,hatch,d999,control}.out`, `lint-battery{,-control}.out`,
  `cli-out/` (20-path battery + panic dump), `seed_rederive_det4.py`,
  `adversary_probe_det4.rs` (7/7).

## Handoff

- M0 stays honestly green at 40fbf59; the round-3 fix regressed nothing; nothing here
  blocks M1.
- F1 (deps.toml coupling) is a small xtask patch reusing `pins_git_coupling`; cheapest
  landed together with the already-queued F-R2B-1 existence cross-check and the
  `#[path]`/`now_ms` bans, before or during M1.
- The D-041 supersession remains M1's mandatory first act (standing watch item since
  round 1; escalates to blocking when M1 kernel code lands against 2^40).
