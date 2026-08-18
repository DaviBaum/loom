# Usage Watchdog Protocol

Purpose: never let the Claude 5-hour usage window kill the Ceiling Router build mid-flight.
Pause the workflow BEFORE the limit, resume at the precise window reset, lose nothing.
Executed by the orchestrator session's self-paced /loop (ScheduleWakeup); this file is the
single source of truth for its behavior. Dave watches it live via:
`Get-Content C:\Users\Davi\loom\usage-watchdog\watchdog.log -Wait`

## Components
- `probe.ps1` — one status line per run: `{ts, five_hour_pct, five_hour_resets_at, weekly_pct, weekly_resets_at, ok}` → appended to `watchdog.log`, mirrored to `last.json`.
- `state.json` — `{mode, workflows[{task_id, run_id, script_path}], thresholds, resume_at, drill}`. Updated by the orchestrator on every launch/pause/resume. Pause/resume applies to ALL workflows listed. Any future session can resume every workflow mechanically from this file alone.
- The workflow journal (`<transcript dir>\journal.jsonl`) — completed agent() calls are cached there; resume = `Workflow{scriptPath, resumeFromRunId}`; completed agents return instantly from cache, only the in-flight agent re-runs.

## Decision procedure (every wakeup)
1. Run `probe.ps1`. On probe failure (network/auth): retry once; still failing → log ERROR, wakeup in 300 s (do NOT pause the workflow on probe failure alone).
2. Burn rate = slope of `five_hour_pct` over the last ≤6 log lines (%/min).
3. If `mode == "paused"`: if now ≥ `resume_at` → resume `Workflow{script_path, resumeFromRunId: run_id}`, update `task_id` in state, `mode = "monitoring"`, log `RESUMED`. Else wakeup at `min(3600 s, seconds_until(resume_at) + 90 s)`.
4. If `mode == "monitoring"`: PAUSE when `five_hour_pct ≥ 97` OR `pct + burn_rate × next_interval ≥ 99` — AND, fleet-aware (lesson of 2026-07-12 10:18Z: 4 concurrent max-effort agents spiked burn 0.8→2.0 %/min between 5-min ticks and clipped 100%): when ≥3 subagents are in flight, pause at `pct ≥ 92` and cap the near-wall check interval at 180 s.
   TaskStop(task_id) → `mode = "paused"`, `resume_at = five_hour_resets_at + 2 min`, log `PAUSED`.
5. Stall check (monitoring only): no new journal event AND no new repo/vault file writes for > 45 min while a stage agent is in flight → log `STALL`, TaskStop + resume from cache (proven procedure: the judge restart of 2026-07-11).
6. Weekly limits (lesson of 2026-07-12 ~16:45Z: the Fable-scoped weekly cap killed both fleets while the 5-hour window sat at 20% — the probe's `weekly_pct` tracks weekly_all, but the MODEL-scoped cap can bite first and the probe must treat either as binding): `weekly_pct ≥ 85` → visible WARNING every wakeup; `weekly_pct ≥ 90` → PAUSE all workflows with `resume_at = weekly_resets_at + 2 min` (long hops). If agents die with a model-limit error while both probe percentages look low, treat it as a scoped-cap hit: pause, resume at the weekly reset.
7. Adaptive cadence: pct < 80 → 1800 s; 80–93 → 600 s; > 93 → 300 s; paused → timer hops per step 3. If projected time-to-97% < chosen interval, use half the projected time (floor 60 s).

## Phone alerts (PushNotification — pushes to Dave's phone when Remote Control is paired)
Send a push on: PAUSED (with resume time), RESUMED, STALL intervention, each milestone gate result (green or red), weekly usage ≥ 85%, any InternalError/theorem-alert, and anything requiring Dave's decision. Never for routine ticks. Message ≤200 chars, lead with the actionable fact.
Dave's phone-side disaster command (works from the Claude app once paired): send "resume per usage-watchdog/state.json" to this session.

## Resume-fidelity rules
- Only COMPLETED agent calls are cached. Stopping mid-agent re-runs that agent from scratch on resume — acceptable by design; usage exhaustion would have killed it anyway.
- Special case, initial M0 builder: if the interrupted agent was the M0 builder and the repo has no completed build commit history, archive the partial repo to the session scratchpad and let the re-run builder start clean. Later agents commit incrementally and reconcile via git (spec §15.2 discipline).
- Every workflow launch/resume MUST update `state.json` (task_id changes each relaunch; run_id and script_path persist).

## Fleet-launch discipline (lesson of the 2026-07-12 freeze)
Never LAUNCH a new multi-agent workflow when `five_hour_pct > 75` — queue the launch in state.json (`pending_launches`) and fire it right after the reset instead. Launching 4 agents at 83% is what produced the hard-100: the spike outran the tick cadence, the session's own turns then failed, no wakeup was armed, and the loop stayed dark ~5.5 h until a user message revived it. Pausing early costs minutes; a dark loop costs hours.

## Known edge (mitigated, not hidden)
If usage bursts to 100% between wakeups, wakeup turns themselves fail until the window resets and the in-session loop chain may break. Mitigations: projected-burn pause (step 4) is designed to fire early; and even in the worst case nothing is lost — the journal persists, and one manual message after reset ("resume the workflow per usage-watchdog/state.json") restores everything. That command is the full disaster-recovery procedure.

## Drill (2026-07-11)
Full cycle demonstrated on a throwaway 2-stage workflow: pause mid-stage-2 via TaskStop → timed wakeup → resume from cache (stage 1 cached, stage 2 re-ran) → completion. See `watchdog.log` lines tagged DRILL.