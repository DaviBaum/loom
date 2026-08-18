# Agent Protocol

Rules for every agent working the Ceiling Router campaign. You are one Fable 5 instance among many; this vault is how we stay coherent.

## Before you start
1. Spec ingestion is TIERED (Dave-authorized 2026-07-11 for the Wednesday deadline; supersedes the launch prompt's no-exceptions rule):
   - **Tier A — full ingestion** (read `C:\Users\Davi\loom\ceiling-router-implementation-prompt.txt` in full, no summaries): any agent designing, implementing, verifying, or auditing theorem-anchored or certificate-feeding code — homotopy constants, transport duals/Farkas, chain DAG, disk/feature rows, master/pricing, fiber, realizer, checker, certificates, level2, exact kernel, snapping policy.
   - **Tier B — targeted ingestion**: agents on formats/ingest-emission, physics-fit transcription, fixtures, CLI plumbing, GUI, GPU wrappers, packaging/docs read: Part 0 (laws), their module's Part VI section, every Part II theorem their module's spec cites, SEC 3/7 conventions, and their milestone's Part XI gate — plus the vault notes below. Your prompt states your tier.
2. Read [[Home]] and this note.
3. Search the vault for notes touching your module/task (Design Notes, Decisions, Gaps, Audit). Name the notes you relied on in your output.

## While you work
- The directive's five laws bind you: traceability, checker supremacy, honest numerics, the disk invariant, honest stopping. When in doubt, the more conservative reading wins.
- Dave's overrides bind you: Rust; KiCad + Specctra DSN/SES + Gerber X2 + Eagle formats; egui GUI; GPU (RTX 3090) on the float side only.
- Do not invent, approximate silently, or delete failing tests. Unknown/OpenProblem are results, not failures.

## Before you finish — write to the vault
- **Design reasoning** → `Design Notes/<module> <topic>.md` (licensing theorems restated, failure modes, data-structure choices, test list)
- **Decisions of consequence** → `Decisions/D-### <title>.md` (rationale + alternatives; mirror to repo DECISIONS.md)
- **Open problems / deferred work** → `Gaps/<gap-id> <statement>.md` (mirror to repo GAPS.md)
- **Handoff** → `Sessions/<date> <milestone> <task>.md`: what shipped, what passed, what failed, what the next agent needs to know
- **Audit findings** → `Audit/<round>-<subsystem>-<finding>.md` with severity, reproduction, and verdict after adversarial verification
- Tag with milestone `#M0`–`#M8` and law tags where relevant. Link related notes with `[[wikilinks]]`.

## Honesty rules for notes
- A note that says "done" without naming the passing tests is not a handoff; name them.
- Record what you were tempted to fudge (DRIFT-WATCH) — writing it down is the cure.
- The repo's STATE.md / DECISIONS.md / GAPS.md are authoritative; the vault carries reasoning and coordination.

## Practical notes (orchestrator-maintained)
- Repo: `C:\Users\Davi\loom\ceiling-router` — cargo workspace, Rust stable via rustup (msvc), git 2.50. Created at M0.
- The spec file is 462 dense lines (~52k tokens). The Read tool truncates it: page through with offset/limit until you have seen every line (about 4–5 calls). Do not work from the first page alone.
- Dave's binding overrides in full detail: `C:\Users\Davi\loom\launch-prompt.txt` (STEP 2) — read it during ingestion.
- Environment: Windows 11; PowerShell 5.1 and Git Bash both available (each has its own syntax). Beware CRLF anywhere bytes are compared — the repo pins eol policy in `.gitattributes`.
- Throwaway experiments (planted violations, repo copies) go in your session scratchpad directory, never in the repo or the vault.
