---
name: game-journal
description: >-
  Use when a web game project needs its memory kept or read: status after a step, a decision with the user's words, taste or fixed terms, a handoff to a fresh session, resuming, several sessions on one game, or undoing a change without git. Triggers: "update the status", "log this decision", "where did we stop", "what's waiting on me", "write a handoff", "roll back", "add this to the glossary", «запиши решение», «обнови статус», «где мы остановились», «передай в новую сессию», «откати». Maintains the docs/ journal (STATUS, DECISIONS, CHANGELOG, TASTE, GLOSSARY, BUDGET), HANDOFF blocks, the CLAUDE.md / AGENTS.md pointer and reverse-patch rollback kits.
metadata:
  version: "0.1.0"
---

# Game journal

Keeps the project's memory in files so that any session — this one after a break, a fresh one, a helper, a parallel one — can resume without asking "where were we?", never treats an agent's proposal as the user's decision, and can undo a change without erasing someone else's work. Every other skill of web-game-studio writes into the journal in the formats owned here.

`<base>` below is this skill's base directory ("Base directory for this skill" when it loads); `templates/`, `references/` and `scripts/` resolve from it. Paths starting with a project folder (`docs/`, `design/`, `game/`, `art/`, `audio/`, `reviews/`) are in the user's project; run commands from the project root with `--root .`. Plugin scripts stay in the plugin — never copy them into the project. Talk to the user in the user's language; write journal entries in the user's language unless the user prefers otherwise; keep the user's quoted words in their original language. Keep the STATUS headers and bold labels in English (`## Now`, `## Log`, `### Locks`, `### Stale`, `### Waiting on the user`, `### Next`, `**Updated:**`, `**Stage:**`, `**Live build:**`, `**Release owner:**`, `**Sources frozen:**`, the Locks header row) — the scripts read them; a translation may follow after " — ".

## Contract

**Requires:** a game project folder. `docs/STATUS.md` normally exists (created by `game-studio` via `init_project.py`). If it does not, create the journal from `templates/` (step 1 of the procedure) — or, for a brand-new game, run the `game-studio` skill first.
No lock is required: the journal runs at every stage.

**Produces:** `docs/STATUS.md`, `docs/STATUS-archive.md`, `docs/DECISIONS.md`, `docs/CHANGELOG.md`, `docs/TASTE.md`, `docs/GLOSSARY.md`, `docs/BUDGET.md`, HANDOFF entries, the pointer block in `CLAUDE.md` / `AGENTS.md`, and `docs/patches/<id>.patch` rollback kits. It records the Locks table and stale artifacts for every gate and decision checkpoint (`../game-studio/references/gates.md`) but asks for no gate of its own. Rollbacks of code need the user's yes; a site rollback is `game-release`'s job.

## When to use

- After every meaningful step of any skill (a file changed, a check ran, a result was shown, an approval was given): a STATUS Log entry.
- The user decides, approves, rejects or states a preference: DECISIONS or TASTE, in the same turn.
- Before and after every deploy; before ending a session; on a pause; when the context grows large.
- "Where did we stop?", "what's waiting on me?" — read and summarize STATUS › Now plus pending decisions.
- Undo a change: git if the project has it (`references/git-journal.md`), otherwise `scripts/snapshot_patch.sh`.
- Several sessions on one game: ownership, freeze, landing order (`references/multi-session.md`).

Use another skill instead for: deploying or rolling back the live site (`game-release` — it owns `docs/RELEASES.md`, the fingerprint and the pre-deploy gate); logging paid generations (`game-asset-generation` — `gen_log.py` owns `docs/generation-log.jsonl`); starting a new project (`game-studio`); usage limits and parallel-agent budgets (`../game-studio/references/agents-and-budget.md`).

## Inputs

Read first, in this order: `docs/STATUS.md` (Now), the D-numbers it names in `docs/DECISIONS.md`, then `docs/TASTE.md` / `docs/GLOSSARY.md` / `docs/BUDGET.md` as the task needs. For a rollback also `docs/patches/` (`snapshot_patch.sh list`) or `git log`.

If a journal file is missing, create it from its template and say so in one line. A file still identical to its scaffold template (`python3 <base>/../game-studio/scripts/stage_status.py --root . --file docs/BUDGET.md` prints `untouched-template`) is filled in place; a file with user content is never overwritten — add to it. If STATUS exists but in another format (an existing project), do not rewrite history: add the `## Now` section at the top, start `## Log` with today's entry, and leave the old content under a heading `## Earlier notes (pre-journal format)`.

## Outputs

| File | Template | Owner of the format |
|---|---|---|
| `docs/STATUS.md` | `templates/STATUS.md` | this skill |
| `docs/DECISIONS.md` | `templates/DECISIONS.md` | this skill |
| `docs/CHANGELOG.md` | `templates/CHANGELOG.md` | this skill |
| `docs/TASTE.md` | `templates/TASTE.md` | this skill |
| `docs/GLOSSARY.md` | `templates/GLOSSARY.md` | this skill (seeded by `game-story`) |
| `docs/BUDGET.md` | `templates/BUDGET.md` | this skill (totals from `gen_log.py`) |
| HANDOFF entry / first message of a new session | `templates/HANDOFF.md` | this skill |
| Pointer block in `CLAUDE.md` and `AGENTS.md` | `templates/POINTER.md` | this skill |
| `docs/patches/<id>.patch` + metadata | `scripts/snapshot_patch.sh` | this skill |
| `docs/STATUS-archive.md` | header line in `references/journal-hygiene.md` | this skill |

What goes into which file, with a worked example: `references/what-goes-where.md`.

## Procedure

### 1. Set up or repair the journal (first run in a project)
1. `ls docs/` — find which journal files exist. Create the missing ones from `templates/`, replacing `<Game title>` and the placeholders you can fill; leave the rest as placeholders.
2. Insert `templates/POINTER.md` (the block between its marker lines — the one source of the pointer) at the top of `CLAUDE.md` and of `AGENTS.md` in the project root; create the files if absent; never remove other content. If the block is already there, replace it whole between the markers.
3. Version control: if `git rev-parse --is-inside-work-tree` fails and no decision about git exists, ask once (one closed question, recommendation "yes"): "Turn on git as the project's undo history? (Recommended)". Record the answer as a decision. With git: follow `references/git-journal.md`. Without: follow `references/rollback-without-git.md` (the script runs from the plugin: `bash <base>/scripts/snapshot_patch.sh --root . …`).
4. Fill STATUS › Now: stage, live build ("nothing deployed yet"), release owner, Locks rows for locks already recorded, Waiting on the user, Next.
5. Run `python3 <base>/scripts/journal_check.py --root . check` and fix every ERROR. On a fresh scaffold, template placeholders are WARNs; fill them as the project moves.

### 2. Around every change — rollback point and Log entry
0. Before editing: with git, make sure the tree is committed; without git, `bash <base>/scripts/snapshot_patch.sh --root . begin <YYYYMMDD-HHMM-slug> <every file you will edit, create or delete>`, and after editing `… save <id>` (it proves the patch forward and reverse). Check `pgrep -fl predeploy` first; exit 4 means sources are frozen.
1. Get the time from the clock: `date '+%Y-%m-%d %H:%M'` (or `python3 <base>/scripts/journal_check.py stamp`).
2. Add an entry directly under `## Log` (newest first): `### YYYY-MM-DD HH:MM — <title> (not deployed | deployed …)` with Trigger (the user's words verbatim, or "agent step: …"), Changed, Files, Decisions, Checked (with counts and evidence paths), Not checked, Rollback (code and site), Waiting on the user.
3. Update Now only where something moved: stage, live build, locks, stale list, waiting items, next step.
4. Refer to other entries by date and title, never by position.

### 3. Recording a decision
1. Ask a closed question with lettered options and one "(Recommended)" with its reason (`references/decisions-and-words.md` §2).
2. Write `### D-NNN — <decision>` at the bottom of `docs/DECISIONS.md` with the next free number: Date, Decided by, Question asked, **The user's words** «verbatim», Why, Alternatives considered, Applies to, Affects, Replaces, Status.
3. If you are proposing rather than recording: `Decided by: agent proposal — waits for approval`, `Status: pending`, and add it to Now › Waiting on the user. When the user answers, edit the same entry.
4. Superseding: new entry `Replaces: D-MMM`; old entry `Status: replaced by D-NNN`. Both edits, same turn.
5. Link the D-number from the Log entry of the step that made or applied it.

### 4. Recording taste and terms
1. Every reaction to a shown result → one TASTE line in its section (Art, Sound, Text, UI, Game feel): `- Rejected|Approved <what> — «words» → Rule: prefer … / never … (applies to: prompts | copy | UI | code)`.
2. A concern the user decided against → TASTE › Settled; never raise it again.
3. Every new name, mechanic word, UI label, item or letter-case choice → one GLOSSARY row with its decision id.
4. Read the relevant TASTE section and GLOSSARY before the next generation, rewrite or UI change — and say in one line which rules you applied.

### 5. Locks, re-locks and stale artifacts
1. When a gate or a decision checkpoint is passed for an artifact, update its Locks row in the format of `../game-studio/references/gates.md` §2: the artifact path, version, Gate (one of the nine gate ids, or `checkpoint: <name>` with the name listed there — never `CHECKPOINT`), decision id, State (`open`, `pending`, `locked`, `re-locked`, `n/a`, `stale` — never "agreed", "approved" or "done"). `journal_check.py` fails on any other Gate or State.
2. When a locked artifact is re-locked, bump its version, set `re-locked`, and list every downstream artifact made under the old version in Now › Stale (path — made under vN; re-locked as vN+1 by D-NNN). Mark superseded documents at their top and archive them; never delete.
3. Clear a stale line only after redoing the artifact or recording the user's yes that it still holds.

### 6. Around every deploy (with `game-release`)
1. Before: Log entry "Pre-deploy — `<fp>`" (what will ship, what the check verified and could not, rollback recipe written); Now › Sources frozen while the check runs.
   ⛔ GATE-DEPLOY: the deploy question itself belongs to `game-release`; record the user's verbatim yes for this exact build in the Log entry and in `docs/RELEASES.md`. A yes for an earlier build never covers this one.
2. After: Now › Live build (fingerprint, deploy id, URL, time); Log entry "Deployed `<fp>`" with deploy id and previous deploy id; a `docs/CHANGELOG.md` entry in player terms; clear Sources frozen.
3. If the user ordered the deploy before the check finished, write "deployed before the check verdict by the user's decision" and post the verdict as a new entry when it ends.

### 7. Rolling back a change
1. Ask what to undo and confirm it names a recorded change (Log entry title, patch id or commit).
2. With git: `git revert <sha>` (`references/git-journal.md`). Without git: `bash <base>/scripts/snapshot_patch.sh --root . rollback <id>` — a dry-run that changes nothing and prints a plan.
3. Show the plan (SAFE / NOT SAFE, files merged around later edits).
   Stop and ask unless the user's request already named this rollback (a code rollback is not in the gate catalog, but it is the user's call): name the change, the files, and what later work is kept or lost; get the user's yes. On NOT SAFE (exit 3), do not force: propose a hand merge recorded as a new change.
4. Run with `--apply`, rebuild, re-run the checks, write a Log entry "Rolled back <id>". Say plainly that the live site is unchanged until a new deploy; a site rollback is republishing the previous deploy id (`game-release`, on the user's word).

### 8. Several sessions on one game
1. Record each session's workstream and owned files in Now › Sessions and file ownership; one writer per file set; one release owner.
2. Before editing game sources: `pgrep -fl predeploy` and Now › Sources frozen. If a check is running, queue the change as a patch; do not edit.
3. Land prepared changes against the current tree with `snapshot_patch.sh land <patch> <id>` (dry-run first) or `git apply --check`; never by copying files over.
4. Details and the landing order: `references/multi-session.md`.

### 9. Handoff, pause, end of session
1. Hand off when the context passes ~70–80% of the window (or ~500k tokens), before a large new phase, on a pause, or at the end of the day — whichever comes first. Offer "new session (cheaper) or here" in one line; the user decides.
2. Finish or park the current change (save or roll back — ask), update Now, run `journal_check.py --root . check` and `pending`.
3. Fill `templates/HANDOFF.md` (~15 lines), add it as a Log entry `Handoff — <goal>`, and give the same block to the user as one copyable message. The user starts the new session.
4. On a pause, ask "keep the changes so far or roll them back?" with a recommendation, then write the handoff and "no edits until the user returns" in Next. Details: `references/handoff-and-pause.md`.

### 10. "Where did we stop?"
1. Run `python3 <base>/scripts/journal_check.py --root . pending` and read Now.
2. Answer in 3–5 lines: stage, what is live, what waits for the user (numbered, each with a recommendation), the next step. Then ask the first waiting question.

## Rules that prevent expensive mistakes

1. **Write it now, in a file.** Decisions, taste and status go to the journal in the same turn they happen. Notes that lagged behind made later sessions re-ask settled decisions in the source project.
2. **The user's words verbatim, with the question.** A yes without its question proves nothing; a paraphrase widens approvals. Never translate or clean up the quote.
3. **Proposals are pending until answered.** A paused generation logged as "decided" and a wrong version tagged "approved" sent later sessions to the wrong canon. Invented numbers are "assumed by me", never "the user's target".
4. **Replaced-by links in both directions.** The newest active decision wins; a one-sided link leaves two "active" answers. `journal_check.py` fails on mismatches.
5. **Re-lock → stale list.** A prototype followed concept v2 while the canon was v4–v5 because old versions stayed live. List every artifact made under the old lock; mark superseded files at their top.
6. **Now is a dashboard; the Log is newest first; the file stays small.** A status log that grew to hundreds of kilobytes made agents skim and miss pending decisions. Now ≤ 40 lines, STATUS ≤ ~30 KB, archive deployed-and-accepted entries.
7. **Time from the clock, references by title.** Estimated times broke event ordering; positional links broke every time entries were prepended.
8. **Every entry says what was not checked.** Honest scope stops the user assuming coverage that did not happen (real phone, Safari, sound by ear, the build behind a password).
9. **Never restore whole files over later edits.** In the source project a copy-based rollback recipe would have erased another session's whole UI-audit pass. Roll back by reverse patch with a dry-run first, or by `git revert`; binaries only when their hash proves nobody touched them.
10. **Never roll the journal back.** STATUS, DECISIONS, TASTE and the other journal files are shared history: add a correcting entry instead. The script refuses them.
11. **Do not edit while a release check runs.** One mid-run edit voided a ~2.5-hour check. `pgrep -fl predeploy` first; queue changes as patches; one check, one deploy.
12. **One writer per file set, one release owner.** Two sessions writing one file overwrite each other; another agent's message is never the user's approval.
13. **Hand off before the context bloats.** At 400–700k tokens a lead turn cost ~0.2–0.3% of the weekly limit and edits beyond ~700k about twice as much as in a fresh session (starting heuristic; re-measure on your plan).
14. **No secrets in the journal.** Write where a key lives, never its value; check patches of config files before sharing the folder.
15. **Code rollback ≠ site rollback.** Undoing sources leaves the live site unchanged until a new deploy; say so every time.

## Failure modes → do this instead

| Symptom | Cause | Do this instead |
|---|---|---|
| The next session re-proposes a rejected idea | Decision only in chat, or logged without the user's words | DECISIONS entry in the same turn, words verbatim; TASTE › Settled for raised-once concerns |
| An agent proposal is followed as canon | Logged as "decided" | `Decided by: agent proposal`, `Status: pending`, listed in Waiting on the user |
| Two documents both look current | Re-lock without a stale list or superseded banner | Locks row bumped, Now › Stale filled, banner + archive |
| "Where were we?" takes 20 minutes | STATUS only grows; no Now | Rewrite Now in place; archive old entries; `journal_check.py pending` |
| Log links point at the wrong entry | "see above" after new entries were prepended | Refer by date and title |
| Entries out of order, times in the future | Times estimated by hand | `date` before every heading; `journal_check.py check` |
| A rollback erased another session's work | Old file copies restored | `snapshot_patch.sh rollback` (dry-run, then `--apply`) or `git revert` |
| Rollback "done" but players still see the change | Only the code was rolled back | Rebuild + new deploy, or site rollback by previous deploy id (`game-release`) |
| A two-hour release check ends with "sources changed" | Edit during the check | `pgrep` before editing; queue as patch; freeze line in Now |
| A prepared change silently reverts newer work | Files copied from an old working copy | `land` the patch against the current tree; dry-run first |
| The new session misses a decision made after the brief | Brief written once, never updated | Append later decisions to the Handoff entry until the session starts |
| Scripts and evidence vanished | Left in a session scratch folder | Move scripts you wrote for this project to `game/tools/`, evidence to `reviews/`, patches to `docs/patches/` before ending (plugin scripts stay in the plugin) |
| A key shows up in a shared folder | Pasted into STATUS or captured in a config patch | Reference its location only; check `docs/patches/` before sharing |

## Definition of done

- [ ] Every change of this session has a STATUS Log entry with Trigger, Changed, Files, Decisions, Checked, Not checked, Rollback, Waiting.
- [ ] Now is current: stage, live build, release owner, sources frozen, Locks, Stale, Waiting on the user (each with a recommendation), Next.
- [ ] Every decision of this session is in DECISIONS with the question and the user's words; proposals are `pending`; replaced-by links agree.
- [ ] Every reaction is a TASTE rule; every new term is in GLOSSARY.
- [ ] A rollback path exists for every change: a git commit, or a saved and proved `docs/patches/<id>.patch`.
- [ ] `python3 <base>/scripts/journal_check.py --root . check` reports no ERROR; STATUS ≤ ~30 KB or archived.
- [ ] Before ending or pausing: a HANDOFF entry exists and the user has the copyable block.
- [ ] No secrets in journal files or patches; nothing important left in temporary folders.

## Handoff

- This skill is the handoff: write the Log entry, update Now, and name the next skill in Now › Next (usually the one `../game-studio/references/stage-map.md` lists after the current stage).
- Report to the user verdict first, then Checked / Not checked, "decided by me", and "waiting for you" (numbered, with a recommendation) — format in `../game-studio/references/evidence-and-reports.md`.
- Spending totals in BUDGET come from `python3 <base>/../game-asset-generation/scripts/gen_log.py --root . summary` (owned by `game-asset-generation`) — paste its output with the time you ran it.

## References

- `references/what-goes-where.md` — routing table for every kind of fact, when to write, a fictional worked example (Fog Watch), genre notes. Open when unsure which file a fact belongs in.
- `references/decisions-and-words.md` — recording the user's words, closed questions, proposals vs decisions, replaced-by links, locks, re-locks and stale artifacts, delta notes, settled questions.
- `references/handoff-and-pause.md` — when and how to hand off, helper and verifier briefs, pause, resuming after an interruption, status updates during long work.
- `references/rollback-without-git.md` — `snapshot_patch.sh` step by step, conflicts, binaries, landing prepared patches, manual fallback.
- `references/git-journal.md` — how the journal maps onto git: commits, deploy tags, revert, fingerprint from the tree hash, large assets.
- `references/multi-session.md` — ownership, freeze during a release check, landing order, one release owner, three-way merges.
- `references/journal-hygiene.md` — size caps and archive, clock times, references by title, secrets, scratch folders, the end-of-task sync check.
- `scripts/snapshot_patch.sh` — `begin | save | list | rollback [--apply] | land`; run with `--help`.
- `scripts/journal_check.py` — `check | pending | stamp`; lints the journal and lists open items.
- Shared core (do not restate): `../game-studio/references/gates.md`, `studio-rules.md`, `agents-and-budget.md`, `stage-map.md`, `evidence-and-reports.md`.
