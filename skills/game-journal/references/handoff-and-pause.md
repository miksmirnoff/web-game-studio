# Handoff to a fresh session, pauses, and resuming after an interruption

Sessions, agents and context windows turn over constantly. The journal exists so that any session can resume from files alone. Usage limits, model choice and parallel agents are covered in `../game-studio/references/agents-and-budget.md`; this file covers the journal side.

## 1. When to hand off

Hand off to a fresh session when **any** of these is true (whichever comes first):
- the lead session's context passes about 70–80% of its window, or roughly 500k tokens on a large-window model;
- a large new phase is about to start (art production, the release loop, a copy pass);
- the user pauses the work or ends the day;
- auto-compaction has already happened once (details are being lost).

Why: every turn re-reads the whole context. In the source project a lead turn at 400–700k tokens cost about 0.2–0.3% of the weekly usage limit, and edits beyond ~700k cost about twice as much as in a fresh session. Long sessions also hit auto-compaction mid-task and silently drop details. Treat these numbers as starting heuristics; they depend on the plan and model.

Offer it as a choice in one line: "Continue in a new session (cheaper, reads STATUS) or here (+~X% usage per turn)? I'd start fresh." The user decides.

## 2. How to hand off

1. Finish or park the current change: no half-edited files. If a change is half done, either finish it, or `snapshot_patch.sh save` it and mark it "not checked" — or roll it back (ask the user which).
2. Update STATUS › Now (stage, live build, locks, stale, waiting, next).
3. Run `python3 <base>/scripts/journal_check.py --root . check` and fix errors; run `pending` and make sure every open item is in Now.
4. Fill `templates/HANDOFF.md` (≈15 numbered lines) and add it as a STATUS Log entry titled `Handoff — <goal>`.
5. Give the same block to the user as one copyable message for the new session, or as the brief file path if the user prefers. Use file paths, not pasted content.
6. The user starts the new session. Never work around a blocked cross-session send; if a prepared session needs the user's click, say "waiting for you to start: <task>" in every report until it starts.
7. Decisions made after the brief was written: append them to the Handoff entry and to DECISIONS, so the new session sees them.

A good handoff lets the new session start with: read STATUS → read the listed D-numbers → do step 1 of "Do". If it needs to ask "where were we?", the handoff failed.

### Briefs for helpers and verifiers
The same block works for a helper agent or a read-only verifier, with two additions:
- **Do not touch** lists forbidden paths (for a verifier: no fixes, no baseline acceptance, no deploys, no hosting changes);
- **Expected source fingerprint** and how to compute it — if it differs, the helper stops and asks instead of checking the wrong code.
Snapshot before launching helpers (git commit, or `snapshot_patch.sh begin` over the files they may touch); after they finish, diff against the snapshot, grep the forbidden paths, rerun the checks.

## 3. Pause

When the user says "stop for now":
1. Halt in-flight edits at a clean point; do not start anything new.
2. Run the quick checks on the current tree (build, smoke) and note results.
3. Ask one question: "Keep the changes made so far, or roll them back? I'd keep them — the checks pass." Record the answer in DECISIONS.
4. Write the HANDOFF block as the Log entry `Paused — <topic>`; add to Now › Next: "no edits until the user returns".
5. Move scripts you wrote, logs and evidence out of temporary folders into the project (`game/tools/`, `reviews/`; plugin scripts stay in the plugin), because session scratch folders are wiped by reboots and cleanups. In the source project lost pilot scripts had to be rewritten, and a preview config pointing into a dead scratch folder silently served a days-old copy.

Continuing to change code while the creator is evaluating it invalidates their judgement.

## 4. Resuming after an interruption

After a network drop, crash or an interrupted turn, do not trust memory:
1. `bash <base>/scripts/snapshot_patch.sh --root . list` (or `git status`) — any snapshot "begun (not saved)" means an edit may be half done.
2. List files modified since the last Log entry: `find game design art audio -newer docs/STATUS.md -type f | head -50` (or `git status`).
3. Rerun the checks for those files; rebuild and recompute the fingerprint before any release step.
4. Add a Log entry `Resumed after interruption` with what you found and re-ran.

Resuming an interrupted agent re-reads its whole context and raises cost — prefer a fresh agent with a brief.

## 5. Proactive status during long work

When work runs in the background or waits behind another job, tell the user at launch what runs, the ETA and when you will report; then post short factual updates every ~30–60 minutes: elapsed time, current step, files changed, whether the live site changed, what the user can decide meanwhile. In the source project the user had to ask "what's the status?" again and again during one long helper task. Never guess outcomes from file names.
