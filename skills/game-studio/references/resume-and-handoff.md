# Resume, stage handoff, focus control, pause

The conductor's recurring jobs once a project exists.

## 1. Resuming a project (new session, "where are we?", "what's next?")

1. `date '+%Y-%m-%d %H:%M %Z'` — all times you write come from the clock.
2. `python3 <base>/scripts/stage_status.py --root .` (from the project root) — the stage table, Locks (and errors in their State column), Stale, waiting items and the proposed next skill.
3. Read `docs/STATUS.md` `## Now` in full and the newest 2–3 log entries; read the decisions named there in `docs/DECISIONS.md`; grep for open proposals: `grep -n "pending\|waits for approval" docs/DECISIONS.md`.
4. Check what may be running before touching anything: `pgrep -fl 'predeploy|playwright|node '` and the `Sources frozen` line. If a release check is running on a fingerprint, queue edits.
5. If the last session ended mid-task (interrupted turn, network drop, crash): list files modified since the last log entry (`git status` / `git diff --stat`, or `find . -newer docs/STATUS.md -type f -not -path './node_modules/*'`), rerun the quick checks, recompute the fingerprint before any deploy, and note the interruption in STATUS. Never resume from memory — an interrupted turn can leave partial edits or a stale build.
6. Reply in at most 5 lines: stage; what is live; what waits on the user (numbered, with your recommendation each); stale artifacts; the next step and the skill that runs it. Then ask one question or proceed if the next step is reversible and in scope.

If STATUS disagrees with the files (a lock row for a missing file, a "deployed" note the host does not show), the files and the live system win (studio rule 17): say so and fix STATUS.

If there is no `docs/STATUS.md` but there is game code: treat it as an existing repository — kickoff Batch A and question 7 only, `init_project.py` (never overwrites; does not create `game/` when code is at the root), record the layout in `### Project map`, then `game-testing` smoke before new features and `game-idea` to write down the concept the code implies.

## 2. Stage-end handoff verification

Run this at the end of every stage skill (the skill's own Definition of done comes first; this is the conductor's cross-check). Use `templates/stage-handoff-check.md` and paste the filled check into the STATUS log entry.

1. **Produces met.** Every file in the skill's Contract `Produces` exists, is not an untouched template (`stage_status.py` shows `draft` or `locked`, not `missing`), and matches what the user asked for (named elements present; extras listed as "beyond your request").
2. **Gate or checkpoint recorded.** The gate or decision checkpoint the stage asks for passed with the user's words verbatim in DECISIONS, and the Locks row is written (artifact, version, gate id or `checkpoint: <name>`, decision id, State — one of `open`, `pending`, `locked`, `re-locked`, `n/a`, `stale`).
3. **Journal updated.** STATUS `## Now` (stage, next, waiting list) and a log entry with Trigger / Changed / Files / Decisions / Checked / Not checked / Rollback; TASTE has a rule for every rejection in this stage; GLOSSARY has every new fixed term.
4. **Stale listed.** If this stage re-locked anything, every downstream artifact made under the old lock is in `### Stale` with its owner skill.
5. **Independent check.** For concept, story, art bible, asset plan, build brief, script packages and release reports: run the `game-fresh-eyes` agent with the original request and the deliverable paths (`templates/fresh-eyes-brief.md`). Fix or explicitly reject each factual finding with evidence before handing over.
6. **Scratch cleared.** Scripts, logs and evidence moved out of session temp folders into the project.
7. **Route.** Run `stage_status.py`; tell the user the next skill and the reason in one line.

## 3. Focus and scope control

When the user asks for something off the current stage ("can we add a boss rush mode?", "let's do the trailer now", "make the menu prettier" during the concept):

1. Say in one or two lines what it displaces and what it costs: "This adds a mode: about 20 images, one screen, two days of build and testing; it would come before the slice, which waits on it." Use player terms and one number.
2. If it adds a mechanic, mode, screen or feature beyond the concept, or removes content the user did not strike → `⛔ GATE-SCOPE` with options: (a) park it in the concept's later list (Recommended while before the slice), (b) do it now and push X, (c) replace Y with it.
3. Then do what the user decides — immediately, without re-arguing. Record the decision; update the cut list or mechanics ledger; if it touches a locked artifact, run the re-lock procedure (`stage-map.md` §6).
4. Small reversible requests inside the current scope (a word change, a color tweak) need no gate: do them, list them in "Decided by me" if you interpreted anything.

When a request pulls away from the agreed focus, say so once, plainly, before starting — then follow the decision and do not repeat the warning. Never extend a change to screens, levels or items the user did not name without asking; never silently simplify or drop a requested element (an unrequested extension broke outfit customization and came back twice; a background animation silently lost one of two requested trains).

## 4. Pause

When the user says "stop for now" or "pause":
1. Halt in-flight changes at a clean point; do not start new runs.
2. Run the quick checks on the current tree.
3. Ask: "Keep the changes made so far, or roll them back? I'd keep them — checks pass." Record the answer.
4. Write the resume state: a STATUS log entry with where we stopped, what is open, the exact resume steps (commands), pending decisions with recommendations, numbers at pause. For long pauses or before another session takes over, use the `game-journal` HANDOFF block.
5. Add "no edits until the user returns" to `## Now`.

## 5. Handing work to a fresh session or a helper

- Before a large new phase, or when the lead context passes ~500k tokens or 70–80% of its window, propose "continue in a new session (cheaper) or here (+X% usage)".
- Write the brief with the `game-journal` HANDOFF block (file paths, not pasted context; the user's latest words verbatim; do-not-touch paths; gates ahead; "decisions the user did not name are ours").
- The user starts the new session. If sending the brief to another session is blocked, do not work around it — give the user the brief and say "waiting for you to start: <task>" in every status until it starts; keep appending later decisions to the brief.

## 6. Several sessions on one project

Keep the `### Sessions and file ownership` table in STATUS current: workstream, owned files, state, next landing slot, who runs the release check, who deploys (one release owner). Before editing a shared file (strings, CSS, STATUS), list the sessions and the files changed since your last read; if they overlap, post the landing order and wait for the user's OK. Never roll back a shared log by copy — remove only your own section.
