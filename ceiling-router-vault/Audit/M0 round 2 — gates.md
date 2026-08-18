# M0 round 2 — gates (adversarial gate re-audit, post fix round 2)

#M0 #law-numerics #law-stopping

Date: 2026-07-12. Auditor: independent adversarial gate auditor, re-verification round 2
after the fix passes (D-058 determinism walk, D-059 fn-length gate). Tier A ingestion:
full 462-line directive (all pages), `launch-prompt.txt` (Dave's overrides), [[Home]],
[[Reference/Agent Protocol]]. Vault notes relied on:
[[Sessions/2026-07-11 M0 fixes round 2]], [[Sessions/2026-07-11 M0 fixes round 1]],
[[Sessions/2026-07-11 M0 build]], [[Audit/M0 round 1 — gates]],
[[Audit/M0 round 2 — fidelity]], [[Audit/M0 round 2 — determinism]],
[[Design Notes/M0 skeleton design (SYNTHESIZED)]].
Repo audited: `C:\Users\Davi\loom\ceiling-router` @ HEAD `f515f61` (main, tree clean
before and after every run — verified by `git status --porcelain` at open and close;
the real repo and the vault were never mutated; build outputs under gitignored
`target/` only). All plants ran in a uniquely named throwaway clone
`<session scratchpad>\tw-gates2-f515f61` per the round-2 determinism auditor's
protocol recommendation. EVERYTHING re-run, not just the fixed items.

## Verdict

**M0 gate: honestly green. Zero blocking findings.** Every gate re-run independently
passes on the committed tree, and every planted violation — including the two new
attack classes this round (HashMap-iteration-order nondeterminism; a >60-line product
fn against the new D-059 gate) — is caught by the gate that targets it, with the
offender named. Controls (plants removed) are green. The two fix passes did not
regress any other gate. One carried minor re-confirmed still open (recorded debt, not
drift).

## Gates run independently (all from the committed tree @ f515f61)

| Gate | Result |
|---|---|
| `cargo build --workspace --locked` | PASS (22 crates) |
| `cargo test --workspace --locked` | PASS — 64 passed, 0 failed across 61 suites |
| `cargo clippy --workspace --all-targets --locked -- -D warnings` | PASS |
| `cargo fmt --all --check` | PASS |
| `cargo xtask ci` (gate of record) | PASS — ALL TEN STAGES GREEN in 42.6 s |
| `cargo xtask lints` (13 text gates: headers, tolerance-doc, tolerance-literal, snap-policy, ASSUMES_GAP, gap-ids, checker-lines, **fn-length (new, D-059)**, determinism-bans, LINT-ALLOW discipline, pins, trace) | PASS — 21 LINT-ALLOW escapes, each clause-bearing; fn-length escapes: 0 |
| Checker line-count gate (T-CHECK-SIZE) | PASS — 114/900; independently recounted by `wc -l` over all 5 checker .rs files incl. tests + bin = 114 |
| T-DETERMINISM (`cargo xtask determinism` standalone AND ci stage 6; hash-pinned `t_determinism` under stage 5) | PASS — "run directory byte-exact (9 artifacts walked, identical file sets)"; D-009 masks telemetry only; seed-1 run differs |
| Coverage accounting (llvm-cov + ci/coverage.toml, ci stage 8) | PASS — cli 97.2 / core 94.8 / run 90.4 ≥ 85; all 22 crates accounted (enforced/pending/exempt) |
| deps whitelist closure, schema sanity, cargo-deny licenses, gpu feature check | PASS (ci stages 3/7/9/10) |

Record spot-checks: D-059 present in DECISIONS.md (dated, rationale, alternatives);
STATE.md carries the fix-round-2 DONE entry, the fn-length DRIFT-WATCH line, and the
LINT-ALLOW count 21 (matches the live gate); `.gitattributes` explicit eol policy incl.
`-text` on board formats; toolchain pinned 1.97.0.

## Attacks on the gates (throwaway `tw-gates2-f515f61`; one plant at a time; reverted + control after each)

| # | Planted violation | Expected | Observed |
|---|---|---|---|
| A | `x < 1e-9` comparison in `crates/master/src/lib.rs` (feasibility-path crate) | tolerance-literal lint fails | **RED as required** — exit 1, BOTH rules fire (float-literal-in-comparison + negative-exponent), file:line named |
| A′ | Laundered: `let t = 0.000001; x < t` in master | (carried round-1 minor) | **still NOT caught** — exit 0; recorded debt unchanged (D-029 dylint escalation) |
| B | `(x * 2.0).round() as i64` in `crates/realize/src/lib.rs` | snap-policy lint fails | **RED as required** — exit 1, "`.round(` outside run/src/snap.rs — §7.2" |
| C | Checker inflated to 914 physical lines (filler in check.rs) | line gate fails | **RED as required** — exit 1, "914/900", itemized per file |
| D | **HashMap iteration order** leaked into a NEW emitted artifact (`stage0/order.json` written from `std::collections::HashMap::keys()` in `pipeline::run_stages`) | T-DETERMINISM fails | **RED as required, BOTH halves**: `cargo xtask determinism` exit 1 — "decision artifact differs between runs: … stage0/order.json (§3.2 byte-compare)"; pinned `t_determinism` FAILED at t_determinism.rs:116 — "artifact stage0/order.json must be byte-identical (§3.2)". This is the exact attack class round 1's blocking finding proved invisible (unenumerated artifact); the D-058 directory walk now catches it. |
| E | 67-line product fn planted in `crates/sketch/src/lib.rs` | fn-length gate (D-059, new this fix round) fails | **RED as required** — exit 1, "fn `planted_long_fn` is 67 physical lines (> 60) — Part XII standards … policy D-059" |
| — | Controls: all plants reverted, throwaway tree clean | lints + determinism green | **GREEN** (lints exit 0; determinism exit 0, 9 artifacts walked) |

## Findings

### 1. minor (carried from round 1 gates finding 2, re-confirmed still open) — tolerance-literal lint still evadable by laundering through a `let` binding

`let t = 0.000001; x < t` in a feasibility-path crate passes `cargo xtask lints`
(re-proven this round, attack A′, exit 0). Unchanged status: pre-declared by the
builder (design note, STATE.md DRIFT-WATCH, D-029 records dylint as the escalation
path), mitigated in layers (Nm newtypes, clippy cast-deny matrix, float_cmp deny).
Not a gate failure — the gate catches the straightforward form of its target
violation class (attack A) — but the route stays open for pure-float threshold
comparisons until real numeric code lands. The round-1 recommendation stands: bring
dylint forward or extend the syn visitor before/at M1, when master/fiber grow real
float code.

### Nothing else

No new defects. The fn-length gate's own recorded limitations (macro-expanded fns
invisible to syn spans; tests/xtask exempt by D-059 policy) were declared in the
fixer's mini-audit and D-059 itself — recorded, not silent, and the deps whitelist
makes the xtask-dodge functionally worthless. The carried minors from the other beats
(#[path] smuggling, now_ms ban, log additionalProperties, pins coupling depth, D-041
supersession as M1's first act) remain open exactly as recorded with named owners;
none are on the gate-coverage critical path at M0.

## What round 2 (gates beat) closed vs round 1

- Round-1 blocking finding 1 + corollary 3 (enumerated-list determinism comparison):
  **verified fixed with a fresh attack variant** — not the pid-payload replay the
  fixer already proved, but HashMap iteration order (my brief's named target class),
  caught by both the xtask gate and the pinned test, each naming the offending
  artifact.
- New gate added since round 1 (fn-length, D-059) attacked and proven live: red on a
  planted violation, green on control, zero escapes in force.
- All round-1-green gates re-run at f515f61: no regression from either fix pass.

## Repro pointers

- Throwaway with all plants/reverts: session scratchpad `tw-gates2-f515f61/`
  (attack transcripts: tw-attackA/Aprime/B/C/D/E.out, tw-control*.out in the session
  /tmp; every plant is marked "planted by gate auditor round 2" in the diff history).
- The real repo never held a plant; tree byte-clean at close (`git status` empty,
  HEAD f515f61).

## Handoff

- M0 gate is honestly green under re-attack; nothing on the gates beat blocks M1.
- M1 builders inherit: fn-length gate binds new product fns from first commit
  (escape = D-###); t_determinism edits remain the D-031 pin-coupled kind; the
  laundering route (finding 1) should be closed when the first real float thresholds
  appear — that is the moment it stops being theoretical.
