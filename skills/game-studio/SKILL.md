---
name: game-studio
description: >-
  Use when someone wants to make a browser game with Claude or asks where their game project stands: "make a web game", "I want to make a game", "where do I start", "from idea to release", "browser game with Claude", "start a game project", "what's next for my game", "where are we on the game", "resume my game", «хочу сделать игру», «хочу сделать веб-игру», «с чего начать», «что дальше по игре», «где мы по игре». Entry point and conductor of web-game-studio: detects a new or existing project, explains the stage map, agrees the working mode, provider accounts and budget once, scaffolds the project, routes to the right one of the plugin's other 17 skills with the reason, verifies every stage handoff and enforces the gates, checkpoints and studio rules. Produces the project scaffold (docs/, design/, art/, audio/, game/, reviews/), docs/BUDGET.md (accounts, keys, caps), the first docs/STATUS.md entry and the CLAUDE.md/AGENTS.md pointer block.
metadata:
  version: "0.1.0"
---

# Game Studio — the conductor

Takes a person — developer or not — from "I want to make a web game" to a released browser game, with agents doing most of the work and the user making the decisions. This skill starts projects, knows where every project stands, sends work to the right stage skill, and holds the shared rules: the gates, the studio rules, the budget and the journal. It does no stage work itself.

`<base>` is the "Base directory for this skill" shown when the skill loads; `references/`, `templates/` and `scripts/` resolve from it, and other skills' files from `<base>/../<skill>/`. Run commands from the project root with `--root .`; plugin scripts stay in the plugin. Talk to the user in the user's language; write project documents in the language agreed at kickoff; keep gate ids, file names and model prompts in English.

## Contract

**Requires:** nothing for a new project. For an existing one: `docs/STATUS.md` (or game files to scaffold around).
**Produces:** the project tree of the plugin layout; `docs/STATUS.md` (first entry, working agreement, Locks, Stale), `docs/DECISIONS.md` (kickoff decisions with the user's words), `docs/BUDGET.md` (accounts and keys, caps per provider, usage share, routing, machine notes), `docs/TASTE.md`, `docs/GLOSSARY.md`, `docs/CHANGELOG.md`, the pointer block in `CLAUDE.md` and `AGENTS.md`; on every later call a routing decision and, at stage ends, a handoff check in the STATUS log. Gates it asks for itself: `GATE-WAVE` (waves it launches), `GATE-SCOPE` (off-focus requests); it verifies that every other gate and decision checkpoint was recorded.

## When to use

- The user wants to start a game, or says "game" without a project yet.
- A new session opens on an existing game project, or the user asks "where are we / what's next".
- A stage skill finished and the work must move on (handoff check and routing).
- The user asks for something off the current stage (scope and focus control).
- Before a multi-agent wave or a long automated run (budget and machine).

Use another skill instead when the request is clearly one stage's work and the project is past kickoff: invent or change the concept → `game-idea`; story → `game-story`; style → `game-art-direction`; any paid generation → `game-asset-generation`; journal formats, rollback without git → `game-journal`; deploy → `game-release`. Even then, run step A (orient) first if this session has not read STATUS yet.

## Inputs

1. `docs/STATUS.md` `## Now` (stage, live build, Locks, Stale, waiting items, next, working agreement) and the newest log entries.
2. `docs/DECISIONS.md` — active decisions named in STATUS; anything `pending`.
3. `docs/BUDGET.md` — accounts, caps, usage share, routing.
4. Output of `python3 <base>/scripts/stage_status.py --root .`.
5. The shared core in `references/` (gates, studio rules, stage map, agents and budget, evidence and reports) — open a file when a step names it; a kickoff needs only `references/kickoff.md`.

Missing STATUS but game files present → existing-repository path (step C3). Nothing present → new project (step B).

## Outputs

| File | Template | Written when |
|---|---|---|
| Environment report (shown, not saved) | `scripts/env_check.py` | Kickoff, before the scaffold |
| Project tree (docs/, design/, art/, audio/, game/, reviews/) | `scripts/init_project.py` | Kickoff, after consent |
| `docs/STATUS.md`, `DECISIONS.md`, `TASTE.md`, `GLOSSARY.md`, `BUDGET.md`, `CHANGELOG.md` | `../game-journal/templates/` (owned by `game-journal`; the one source) | Kickoff (script) |
| First STATUS entry and working agreement | `templates/first-status-entry.md` | Kickoff |
| Pointer block in `CLAUDE.md` / `AGENTS.md` | `../game-journal/templates/POINTER.md` (the one source) | Kickoff (script inserts it at the top; never duplicates) |
| Handoff check in the STATUS log | `templates/stage-handoff-check.md` | End of every stage |
| Brief for the independent reviewer | `templates/fresh-eyes-brief.md` | Before handing over key deliverables |
| `GATE-WAVE` request and ledger row | `templates/wave-plan.md` → `docs/BUDGET.md` | Before waves and long runs |

## Procedure

### A. Orient (every invocation)

1. Run `date '+%Y-%m-%d %H:%M %Z'`. Every time you write comes from the clock.
2. Run `python3 <base>/scripts/stage_status.py --root .` (add `--json` if you parse it). It prints each stage's artifact with status `missing / draft / locked / stale / n/a`, the Locks and Stale lists from STATUS, errors in the Locks table, the waiting items and the next skill with its reason. Read-only, exit 0. Fix any error it prints: State is one of `open`, `pending`, `locked`, `re-locked`, `n/a`, `stale`; Gate is a gate id or `checkpoint: <name>` (`references/gates.md` §2); `## Now` and `### Locks` stay in English — if they were translated, it says "fix docs/STATUS.md headers" instead of naming a skill.
3. Decide the path: `no game project here yet` → B; `existing files, not scaffolded` → C3; `web-game-studio project` → C.

### B. New project — kickoff

1. **Stage map.** Send the stage map in at most 12 lines (text in `references/kickoff.md` §1, translated, adapted to the user's idea). If the user is still describing the idea, send only the map and wait; otherwise put Batch A in the same message, after the map.
2. **Working mode — two batches of at most 4 questions** (the question tool's limit; `references/kickoff.md` §2), each with a recommended default, via AskUserQuestion when available:
   - Batch A: 1 how hands-on the user wants to be; 2 provider accounts and keys already there (one multi-select); 3 spending caps (set from the user's budget / ask per batch / no money — the free route) — the recommendation follows the idea and what the user already said (`references/kickoff.md` §2); 4 undo history (git recommended, or reverse patches). Caps go into `docs/BUDGET.md` in the provider's unit plus money "as of <month year> — verify", never above the user's stated budget. A budget of about zero makes the free route the default per asset type (code-drawn art, CC0 packs, procedural SFX, itch.io or GitHub Pages); paid defaults (Higgsfield for images and video, ElevenLabs for audio) only when the user has or wants an account. This is the only time the budget is asked: stage skills read BUDGET and ask `GATE-SPEND` per run.
   - Batch B: 5 usage share and helper agents, as "I recommend X because Y — ok?" (API-billed users: a money cap instead); 6 machine constraints; 7 language of project documents (the game's own text language is asked in `game-idea`); 8 update frequency; sent as one recommendation line with "ok?" unless the user wants to choose (`references/kickoff.md` §2).
   State without asking: every deploy needs its own yes; every result is shown the moment it exists; uncharged failures are retried inside an approved batch; plans and licenses are the user's business. Silence = the defaults, except money: no paid run before a cap exists.
3. **Record.** One DECISIONS entry per answer group (D-001…), the user's words verbatim in the original language.
4. **Environment check, then scaffold — consent first.** Run `python3 <base>/scripts/env_check.py --root <project>` and tell the user in plain words what is missing and which stage needs it (exit 1 only means something is missing: a report, not a failure); install nothing — each install, when its stage comes, is a ✅ CHECKPOINT naming the tool, the download size and dev-only (`references/kickoff.md` §3). Then show `python3 <base>/scripts/init_project.py --root <project> --dry-run --lang <code> --name "<working title>"`, ask one closed question ("Create this structure in `<project>`? Nothing existing is overwritten; git: yes/no"), then run it without `--dry-run` with `--git` or `--no-git` from the answer to kickoff question 4 — the script refuses a real run without one of them. A request that already names the folder ("start a game project in ~/games/fog") is the yes for the folder, not for git. The script never overwrites, copies journal templates from `../game-journal/templates/` and design templates from sibling skills when installed (skipping missing ones with a note), inserts the pointer block, writes `docs/.scaffold.json` (sha256 of every file written from a template) and prints the tree. With git on and the user's agreement, commit the scaffold.
5. **First STATUS entry.** From `templates/first-status-entry.md`: fill `## Now` (stage `game-studio — kickoff done; next lock: GATE-LOCK`, working agreement with decision ids, waiting items, next = `game-idea`) and the "Project started" log entry with the user's first request verbatim. Fill `docs/BUDGET.md` (accounts and keys — where each key lives, never its value; caps; usage share; routing table from `references/agents-and-budget.md` §3; machine notes). The scaffolded files are untouched templates: fill them in place.
6. **Check.** Run `stage_status.py` again: scaffold present, next skill `game-idea`. Confirm `CLAUDE.md` and `AGENTS.md` contain the pointer block.
7. **Route.** Tell the user in two lines what `game-idea` will do (purpose and player questions, three directions, concept brief, Core Lock; nothing paid before the lock) and invoke the `game-idea` skill. It opens `game-goal-metrics` (purpose, success metric).

### C. Existing project — resume

1. Follow `references/resume-and-handoff.md` §1: STATUS `## Now` in full, the named decisions, `grep -n "pending\|waits for approval" docs/DECISIONS.md`, running checks (`pgrep -fl 'predeploy|playwright'`, the `Sources frozen` line). Queue edits while a release check runs.
2. **Interrupted last turn?** List files changed since the last log entry (`git status` or `find . -newer docs/STATUS.md -type f`), rerun quick checks, recompute the fingerprint before any deploy, note the interruption in STATUS. Never resume from memory.
3. **Existing repository without STATUS:** ask kickoff Batch A and question 7 only; run `init_project.py` (it does not create `game/` when code sits at the root); record "game/ = repository root" in `### Project map`; route to `game-testing` for a smoke pass and to `game-idea` to write down the concept the code implies.
4. **Report in at most 5 lines:** stage; what is live; waiting on the user (numbered, a recommendation each); stale artifacts; next step and its skill. Ask one question, or proceed when the next step is reversible and in scope.
5. When STATUS and the files disagree, the files and the live system win (studio rule 17): say so and fix STATUS.

### D. Route to the next skill

1. Take the next skill from `stage_status.py` and check it against `references/stage-map.md` §4 (order and its exceptions: stale artifacts first; engine first for 3D, portal SDKs or AI builders; audio first for rhythm games; text first for narrative games; n/a rows for classes the game does not have).
2. Check the target skill's Requires: missing file or lock → say which, and offer to run the earlier skill; for a small gap, ask 1–3 questions and record the answers.
3. Hold the lock points: no paid art and no build before `GATE-LOCK`; no mass production of final assets before `design/engine.md` and `design/asset-plan.md` are locked; no balance, QA fan-out or polish before `GATE-SLICE`; every deploy behind `GATE-DEPLOY`.
4. Tell the user the next skill and the reason in one line, update STATUS `### Next`, invoke the skill by name.

Example (fictional — Fog Watch, a 2D tower-defense for phone and desktop browsers, portfolio piece for itch.io; never copy example content into the user's documents): concept locked as 2.0 (D-004), story locked, art bible `open`, Pip's sheet stale because it was drawn under concept 1.0, when Pip was still a real bird. `stage_status.py` → `game-characters`, because a stale artifact comes first. Say: "Next: redo Pip's sheet in game-characters — it shows a real bird, the locked concept has a robot gull; then the style lock in game-art-direction." After the style lock and the engine decision, the route goes to the slice content: Maren, the harbor map, two towers, three fog creatures.

Genre notes: a puzzle game marks characters and story `n/a` and goes from the asset plan to `game-ux-ui` and the slice (5–10 puzzles); a 3D game, or a concept with "Gray-box first? yes", runs `game-engine` straight after the Core Lock (`stage_status.py` prints a hint for both); a narrative game runs `game-writing` (style note, first chapter) before character production — `stage_status.py` prints this as a hint under Next when the concept's Genre says narrative, visual novel or interactive fiction; a rhythm game runs `game-audio` before the engine.

### E. Stage end — verify the handoff

When a stage skill reports done, run `templates/stage-handoff-check.md` (details in `references/resume-and-handoff.md` §2):
1. Every Produces file exists and is real work (`stage_status.py` shows `draft` or `locked`, not `missing` or "untouched template").
2. The gate or decision checkpoint passed with the user's words verbatim in DECISIONS; the Locks row is written with an allowed State.
3. STATUS `## Now` and a log entry (Trigger / Changed / Files / Decisions / Checked / Not checked / Rollback) are updated; TASTE has a rule per rejection; GLOSSARY has new terms.
4. If the stage re-locked anything: every downstream artifact made under the old lock is in `### Stale` with its owner skill (`references/stage-map.md` §6).
5. For concept, story, art bible, asset plan, build brief, script packages and release reports: run the `game-fresh-eyes` agent with `templates/fresh-eyes-brief.md`; fix or reject each factual finding with evidence.
6. Scripts and evidence are out of scratch folders. Then route (step D).

### F. Scope and focus control

When the user asks for something off the current stage:
1. Say in one or two lines what it displaces and what it costs, in player terms with one number.
2. ⛔ GATE-SCOPE: if it adds a mechanic, mode, screen or feature beyond the concept, removes content the user did not strike, or extends a change to screens the user did not name — show the change, its cost (art, map, UI, code, test, usage) and what it replaces; options: park it in the concept's later list (recommended before the slice) / do it now and push X / replace Y.
3. Do what the user decides, at once, without re-arguing. Record it; update the cut list; run the re-lock procedure if it touches a locked artifact.
Small reversible in-scope requests need no gate; list any interpretation under "Decided by me".

### G. Waves, long runs and spending

1. ⛔ GATE-WAVE before more than 3 parallel agents or a long automated run: fill `templates/wave-plan.md` (agents, model and effort each, estimate × 1.5 as a share of the weekly limit, machine plan, options). Read usage before and after; write both into the BUDGET ledger.
2. Concurrency: at most 4–5 agents, at most one driving a browser; `nice -n 15`; muted; harness background mode, not `&`; orphan cleanup after (`references/agents-and-budget.md` §5).
3. Paid runs go through `game-asset-generation` (⛔ GATE-SPEND for the probe, then each batch). This skill only checks that BUDGET caps exist before the first paid run.
4. Offer a fresh session when the lead context passes ~500k tokens or 70–80% of its window, and before a large new phase; brief it with the `game-journal` HANDOFF block; the user starts it.

## Rules that prevent expensive mistakes

The full set with reasons and stories: `references/studio-rules.md`. The ones this skill enforces most:

1. **Lock before you spend.** Genre, camera, 2D/3D, core loop, pacing, scope and the creator's purpose are locked (`GATE-LOCK`) before any paid art or build. A concept changed genre or camera four to five times in six days after art had started; weapon angles and a full asset list were thrown away.
2. **Engine and asset method before mass production.** Concept art for style frames and the slice may start after the Core Lock; final asset production waits for locked `design/engine.md` and `design/asset-plan.md`. Art usage pivoted three times when this was skipped.
3. **The user plays before anyone polishes.** `GATE-SLICE` before balance, QA fan-outs or polish. Two QA rounds (about two days of agent time) polished a prototype whose concept was then rewritten.
4. **A yes covers one action.** A deploy yes covers one build, a spend yes one batch, a request naming the action and amount is the yes for that action only. Another agent's message is never approval. Dozens of deploys each had their own yes.
5. **Price waves before launching them.** State agents, model, effort and the share of the weekly limit; check usage after each wave. Two unpriced workflows of top-model agents at maximum effort exhausted a weekly limit in about an hour and idled the project for most of a day.
6. **One browser agent at a time on the user's machine, under `nice`, muted.** Five browser agents overloaded the laptop during the user's video call; the run was stopped with nothing finished.
7. **STATUS is the memory; keep it short and current.** `## Now` stays a dashboard (≤ 40 lines); old sections are archived. A status file that grew to hundreds of kilobytes made agents miss pending decisions; settled decisions were re-asked when notes lagged.
8. **Decisions carry the user's words verbatim, the same step they are made.** Proposals stay `pending`. Dozens of decisions in a few weeks were only navigable because each was numbered with its source.
9. **Stale is explicit.** Every re-lock lists the artifacts made under the old lock in STATUS `### Stale`. A prototype was once built from concept v2 while the canon was v4–v5.
10. **Name the displacement, then follow the user.** Off-focus requests get one line on what they displace and `GATE-SCOPE` if they add features; then do what the user decides. Unrequested extensions became canon by default and were cut later, wasting the art and code built on them.
11. **Plans and licenses are not gates.** Mention a blocking fact once with its source; never write license memos or block a release on a tier question.
12. **Verify, then report verdict first.** Check every factual claim against files or output; end with Checked / Not checked, Decided by me, Waiting for you. An independent checker found a dozen untraced claims in one report.
13. **Gate ids mean exactly one thing.** The nine gates keep their catalog meaning; every other approval that locks an artifact is a `✅ CHECKPOINT` with Gate `checkpoint: <name>` in Locks. A borrowed id makes a story lock look like a second Core Lock.

## Failure modes → do this instead

| Symptom | Cause | Do this instead |
|---|---|---|
| Art or sound generated before anyone agreed the genre or camera | Kickoff jumped straight to "show me something" | Run `game-idea` to the Core Lock first; offer free sketches or code mock-ups meanwhile |
| A new session re-asks settled questions or re-proposes rejected ideas | STATUS or DECISIONS not read, or decisions not written | Step A every session; DECISIONS in the same step; grep `pending` before asking |
| `stage_status.py` says `missing` for a file that exists | It is byte-identical to the copied template | Fill it via its owner skill; the status updates itself |
| Lock row exists but the next skill still asks for it | State column says `open`, `pending` or a word outside the six allowed ones | Run the gate or checkpoint; set State `locked` with the decision id |
| A stage skill asks for the budget again | BUDGET has no cap for that provider, or the skill did not read BUDGET | Read `docs/BUDGET.md`; ask only for the missing provider's cap, once |
| Polishing or balancing a build the user never played | Slice Lock skipped | Stop, ship the slice, ask the three questions, wait for the verdict |
| Weekly usage gone in hours | Waves without estimates, top model at max effort everywhere | `GATE-WAVE` with the wave plan; routing table; check after each wave |
| The user's laptop unusable, music through the speakers | Several browser agents, normal priority, unmuted | One browser agent, `nice -n 15`, `--mute-audio`, game mutes under webdriver |
| Long check stalled for hours | Laptop slept on battery | Power, `caffeinate`, read `pmset -g log` before suspecting code |
| A side request quietly became a week of work | No displacement line, no `GATE-SCOPE` | Name the cost and what it displaces; park or swap by the user's choice |
| The next skill starts on artifacts made under an old lock | Re-lock did not list stale artifacts | Re-lock procedure: change-impact table, Stale list, owner skills |
| Status questions from the user during silent runs | No ETA or progress updates | Announce ETA at launch; factual updates every 30–60 minutes |
| A brief to another session is blocked | Harness permission check | Do not work around it; give the user the brief and wait |

## Definition of done

Kickoff:
- [ ] Stage map sent (≤ 12 lines) in the user's language.
- [ ] Both question batches asked (at most 4 questions each); answers recorded as decisions with the user's words; BUDGET accounts and keys (locations only), caps in unit and money (never above the stated budget, or the free route), usage share, routing and machine notes filled.
- [ ] `env_check.py` run; missing tools told in plain words with the stage that needs them; nothing installed without a ✅ CHECKPOINT.
- [ ] Scaffold created after consent; nothing overwritten; git decided by the user (`--git` / `--no-git`; initial commit if agreed).
- [ ] First STATUS entry with working agreement, Locks (concept `open`), Next = `game-idea`; pointer block present in `CLAUDE.md` and `AGENTS.md`.
- [ ] `stage_status.py` run after the scaffold; output matches.

Every routing call:
- [ ] STATUS read and `stage_status.py` run this session; running checks respected.
- [ ] Next skill named with its reason; Requires checked; lock points held.
- [ ] Waiting-on-user list repeated with recommendations; stale artifacts named.

Every stage end:
- [ ] Handoff check filled in the STATUS log; any "no" resolved or accepted by the user.
- [ ] `game-fresh-eyes` run on key deliverables; findings resolved.

## Handoff

- **STATUS:** `## Now` stage and Next updated; log entry per kickoff, resume with changes, stage handoff and scope decision; Locks and Stale kept current.
- **DECISIONS:** kickoff decisions (working mode, accounts and budget, usage, machine, language, git); every scope decision; agent proposals as `pending`.
- **BUDGET:** accounts and keys, caps, usage share, routing, machine; wave ledger rows (estimate, actual, why).
- **TASTE / GLOSSARY:** only what the user said during kickoff about taste or names (e.g. "no horror gore", the working title).
- **Next skill:** `game-idea` after kickoff; afterwards the one `stage_status.py` and `references/stage-map.md` point to.

## References

- `references/kickoff.md` — the 12-line stage map, the two question batches with defaults, the budget and free route, a filled fictional example (Fog Watch), environment check, scaffold and first-entry steps.
- `references/resume-and-handoff.md` — resuming, interrupted turns, the stage-end check in detail, focus control, pause, fresh sessions, several sessions on one project.
- `references/stage-map.md` — all 18 skills with Requires/Produces, lock points, order and exceptions, genre notes on the slice, Locks and Stale formats, re-lock dependencies. *Shared core.*
- `references/gates.md` — the nine gates, decision checkpoints (`✅ CHECKPOINT`), the Locks table format and checkpoint names, how to ask, what counts as a yes, how to record. *Shared core.*
- `references/studio-rules.md` — the 17 studio rules with reasons and anonymized stories. *Shared core.*
- `references/agents-and-budget.md` — budget talk, usage heuristics, `GATE-WAVE`, model routing, parallel sessions, machine etiquette and commands. *Shared core.*
- `references/evidence-and-reports.md` — report shape, evidence tags, defect / artifact / expected / taste, verify-before-sending, progress updates. *Shared core.*
- `scripts/env_check.py` — Python, Pillow, Node, npm, Playwright and its browsers, ffmpeg, git: present or missing, what for, install command; `--root`, `--json`, `--only`, `--playwright DIR`; exit 1 means something is missing; read-only, installs nothing.
- `scripts/init_project.py` — scaffold (also `design/viewports.json`); `--root`, `--dry-run`, `--git` or `--no-git` (required for a real run), `--lang`, `--name` (into journal and design-template titles), `--no-design-templates`; never overwrites.
- `scripts/stage_status.py` — stage table, Locks (State and Gate errors, English headers), Stale, waiting items, next skill and hints (text-led, 3D, gray-box first); `--root`, `--json`; `--file <path>` says whether a file is an untouched template; read-only.
- Agent `game-fresh-eyes` — independent reviewer with no project context; verdict first; read-only tools; the caller saves its report to `reviews/`.
