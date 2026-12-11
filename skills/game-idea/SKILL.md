---
name: game-idea
description: >-
  Use when a game project needs its concept, or someone wants to pin down or change what the game is: "help me come up with a game idea", "brainstorm a game", "game concept", "what kind of game should I make", "lock the concept", «придумай идею игры», «концепт игры». A brand-new project with no docs/STATUS.md starts with game-studio, which hands over here. Runs a short Q&A (at most 8 questions with recommended defaults), brainstorms three directions with different core loops, compares them with one recommendation, runs a minimal-game pass (every mechanic earns its art, map place, UI control and purpose; cut list; pacing rules), checks the title for namesakes, and recommends a gray-box prototype when the loop is unproven. Produces design/concept-directions.md and a versioned design/concept.md that ends with the Core Lock (genre, core loop, camera, 2D/3D, rendering, device classes and input, text language, pacing, premise, purpose, scope) approved at GATE-LOCK.
metadata:
  version: "0.1.0"
---

# Game idea and Core Lock

Turn "I want to make a game" into one locked concept the rest of the studio builds on. The user decides; the agent asks few questions, proposes three genuinely different directions with one recommendation, shrinks the chosen one to the smallest game that delivers its core loop, and stops at `GATE-LOCK` before any paid art or build work.

Talk to the user in the user's language. Write project documents in the user's language unless the user prefers another (keep the template's English headings and row labels; a translation may follow them). Resolve this skill's own paths (`scripts/`, `references/`, `templates/`) from its base directory, shown as `<skill-base>`; run commands from the project root and pass `--root .`.

## Contract

**Requires:**
- The project scaffold from `game-studio`: `docs/STATUS.md`, `docs/DECISIONS.md`, `docs/TASTE.md`, `docs/GLOSSARY.md`, `docs/BUDGET.md` (provider accounts and spending caps, asked once at kickoff). If missing, offer to run the `game-studio` skill first (it creates them). If the user declines, create `design/` only, keep decisions in concept §14 and move them into `docs/DECISIONS.md` once it exists.
- No earlier lock. This is the first stage.

**Produces:**
- `design/concept-directions.md` (from `templates/directions.md`) — the three directions, comparison and recommendation.
- `design/concept.md` (from `templates/concept.md`) — versioned 0.x drafts, 1.0 at the lock.
- DECISIONS entries with the user's words (direction, cuts, pacing, title, Core Lock); TASTE entries for every rejection; the title in GLOSSARY.
- The `Locks` row `| design/concept.md | 1.0 | GATE-LOCK | D-### | locked |` in `docs/STATUS.md` → `## Now`.
- Asks for: ⛔ `GATE-LOCK` (and `GATE-SCOPE` for additions after the lock).

## When to use

- A new game from scratch, a vague idea, or several ideas to choose between.
- An existing concept that was never locked, or a locked concept the user wants to change (re-lock, see `references/core-lock.md`).
- Not for: writing the story frame, chapters and cutscenes → `game-story`; style and art bible → `game-art-direction`; picking the engine → `game-engine`; brand lines, links and analytics → `game-goal-metrics`; adding a feature to a game already in production → `GATE-SCOPE` in the skill that owns that area.

## Inputs

Read first, in this order:
1. `docs/STATUS.md` (stage, locks, waiting items) and `docs/DECISIONS.md` (anything already decided).
2. `docs/TASTE.md` — apply its rules to the directions. `docs/BUDGET.md` — which providers the user has and the caps; they shape the asset method per class. Never ask about money here: if BUDGET has no caps, write "budget not set" in concept §2 and leave it to the `game-studio` kickoff.
3. Any pitch, notes, sketches or reference list the user mentions or that sits in the project. Ask only about what they leave open.
4. An existing `design/concept.md`: if it is locked, treat the request as a change → re-lock procedure; if it is a draft, continue it and bump the minor version.

## Outputs

| File | Template | Written at |
|---|---|---|
| `design/concept-directions.md` | `templates/directions.md` | Step 2 |
| `design/concept.md` | `templates/concept.md` | Step 4, updated in steps 5–8 |
| GATE-LOCK message (chat) | `templates/lock-message.md` | Step 8 |
| Change impact (chat + STATUS) | `templates/change-impact.md` | Re-lock only |

Worked example of a finished concept: `references/fog-watch-concept.md`. Fog Watch is a fictional example: copy its format, never its content (names, setting, numbers) into the user's documents.

## Procedure

### 1. Short Q&A — at most 8 questions, 1–2 batches

Ask from `references/question-bank.md`; every question has options and one marked **Recommended**. Use the AskUserQuestion tool when available (up to 4 questions per call: batch 1, then batch 2).
- Batch 1: the feeling in the first minute; 2–3 reference games; who plays; the creator's goal and its success metric (fun, portfolio, brand, leads, sales, learning).
- Batch 2: platform, input and orientation, and the game's text language(s) (default: the language you talk in); session length; constraints (time, the user's art skills); must-haves and no-gos. Money is not asked here (see Inputs).
- Skip what the user already said, and say you skipped it.
- After each batch, write a DECISIONS entry with the user's words verbatim (original language) and note taste in TASTE ("no gore" → `Text`/`Art`: never …).
- The goal question opens `game-goal-metrics`: fill `design/goal.md` §1–4 now (purpose, metric, brand layer on/off; its opening pass), whatever the goal. If the goal is brand, leads or sales, the default is "the brand lives in one helper character, the story frame or a final card — never in the mechanics"; offer to run the `game-goal-metrics` skill for brand placement before the lock. If the user skips the goal, write `unknown` and ask again at the lock.

Example (fictional), Fog Watch: cozy and a little spooky; Kingdom Rush and A Short Hike; casual players 10+; portfolio piece on itch.io (300 plays and 5 comments in 30 days); phones and computers, landscape; 5–10 minute sessions; ~8 weeks of evenings, sketches only; must have a lighthouse, no gore, no guns.

### 2. Brainstorm three distinct directions

Follow `references/directions.md` and `references/genre-notes.md`.
- Three **different core loops** (different verbs, controls and tests), not three skins of one loop.
- Each direction: genre and core loop; camera and 2D/3D; setting with an explicit tech era (what exists, what does not); mood words plus a "not this" list; story premise in two sentences; 3–6 characters by role; target player; player goals (win/lose, progression, session arc); how the creator's goal fits; scope S/M/L; top risks.
- A comparison table on the same rows for all three, then **one recommendation** with reasons tied to the user's answers and one line "pick X instead if …".
- Write `design/concept-directions.md`; in chat show the comparison table and the recommendation, with the file link.

### 3. The user picks or merges

- Record the pick in DECISIONS with the user's words; record rejected directions as "Alternatives considered".
- A merge that adds a second core loop or mode is a scope increase: say what it replaces or move it to "Not in v1" (step 5).
- Every reason the user gives for rejecting something goes to TASTE as a rule.

### 4. Write the concept draft

Check the file with `python3 <skill-base>/../game-studio/scripts/stage_status.py --root . --file design/concept.md`: `untouched-template` (the scaffold's copy of `templates/concept.md`) — fill it in place; `absent` — copy the template; `has-content` — continue it and bump the version, never overwrite user content. Fill §1–§6, §10, §13–§15 from the chosen direction. Version 0.1, Status draft, a change-note row per meaningful edit (0.2, 0.3 …). Keep the §1 "At a glance" block updated in the same edit whenever any decision changes a field.

### 5. Minimal-game pass

Follow `references/minimal-game.md`.
1. **Mechanics ledger (§7):** every mechanic must earn its art, its place on the map or screen, its UI control and a purpose for the player; add test impact and `v1? = yes / later / cut`. Characters and props follow the same rule: no gameplay job and no story job → cut.
2. Show **minimal vs extended** and a "remove X, Y, Z?" list with a recommendation per item. Recommend minimal.
3. **Cut list and "Not in v1" (§8)**, each cut with its decision id. One core loop in the first playable — the genre's loop, so "read → choose → solve a puzzle" is one loop; a second mode with its own camera, controls or simulation waits (`references/minimal-game.md` §4).
4. **Camera cost (§3.1) and content scale (§9):** write a roster JSON (format in the script header) and run `python3 <skill-base>/scripts/asset_count.py --root . design/roster.json --cameras side,three-quarter,eight`; paste the table; recommend a camera; follow the user's choice.
5. **Pacing rules (§3.4) — decide now:** ask about the genre's pacing rules (table in `references/minimal-game.md` §6). Narrative games: words per choice and minutes per chapter (reading time = words ÷ 200 per minute, plus puzzle time). For wave games, estimate both rules with guessed times, then pick the wave count that fits the session length:
   ```bash
   python3 <skill-base>/scripts/pacing_estimate.py --waves 8 --spawn 30 --growth 0.05 --clear 15 \
     --interval 30 --breather 15 --prebuild 20 --target 4-5
   ```
   A late switch from overlapping waves to "next wave after a cleared one plus a breather" made battles 2.1–2.8× longer in the source project and forced a full rebalance.
6. Fill §3.2 asset method per class and §3.3 devices and input: device classes (phone, tablet, laptop/desktop) with orientation, input and role, the smallest supported class and the orientation rule — no window sizes (`game-ux-ui` turns the classes into `design/viewports.json`).

Example (fictional), Fog Watch: the user wanted direction B's beam, so the gull's flare became one ability and a fourth tower type was cut to keep three build buttons. Boat escort and free placement were cut. Camera 3/4 top-down: 96 images vs 54 side view vs 222 for 8 directions. Pacing: a new wave every 30 s, 8 waves ≈ 4.8 min per night (on-clear + 15 s breather would be 8.9 min), so a 5–10 minute session holds one or two nights.

### 6. Title namesake check

Before a title goes into the lock, art, UI or links, follow `references/title-check.md`: a shortlist of 10–12 names in 2–3 styles with a recommendation; `python3 <skill-base>/scripts/namesake_links.py "<names>" --genre "<genre>"`; search Steam, itch.io, App Store, Google Play, web portals and the open web with WebSearch/WebFetch (load via ToolSearch); follow redirects to canonical links; fill the §11 table with `clear / risky / taken`. A same-genre game with a near-identical name forced a late rename in the source project. If the user wants to keep a working title for now, write "working title" and note that the check must happen before the name enters art, UI or links.

### 7. Prototype recommendation

Fill §12. If the loop is unproven (new hybrid, timing- or physics-driven feel, the user unsure, pacing in doubt), recommend a gray-box prototype of the core loop — shapes only, one level — before any paid art, and write the one question it must answer. It is built after `game-engine` picks the stack (via `game-build`) or as a throwaway one-screen test. Concept art for mood is allowed meanwhile, labeled "not locked". For a well-known loop with a small twist, skip it and test the twist in the vertical slice.

### 8. Core Lock

1. Run `python3 <skill-base>/scripts/concept_check.py --root . design/concept.md` (draft stage) and fix every error. Read the whole concept once against the user's answers; list anything you decided yourself in §14 ("decided by the agent — correct me if wrong").
2. Show the lock message from `templates/lock-message.md` — one screen, values copied from §3, with the camera cost and pacing tables, cut list and "Not in v1".

⛔ GATE-LOCK: show genre and core loop, camera, 2D/3D, rendering approach, engine family (tentative), asset method per class (tentative), device classes and input model, game text language(s), session length, pacing rules, premise, violence and tone policy, purpose and success metric, scope, cut list, title status and prototype plan. Ask "Lock these as written?" and wait for the user's own yes in chat.

3. On yes: set every §3 row to `locked`, header `Version: 1.0 | Status: locked | Core Lock: D-###`, add the 1.0 change note; write the DECISIONS entry with the user's words; add the `Locks` row and a `## Log` entry to STATUS (format and details: `references/core-lock.md`).
4. Run `python3 <skill-base>/scripts/concept_check.py --root . design/concept.md --stage lock`. Report the lock only after it prints PASS.
5. On "change: …": apply, bump the minor version, re-run the check, show the lock message again.

## Rules that prevent expensive mistakes

1. **Lock genre, camera and 2D/3D before any art.** Camera dictates every sprite angle, map and UI. A concept in the source project changed genre or camera several times in one week, after style work had started; whole angle and pose sets were thrown away. Re-confirm "genre and camera locked?" in so many words at the lock.
2. **Three directions = three core loops.** Reskins give a false choice and let the agent decide silently. Apply the distinctness test in `references/directions.md`.
3. **Fun first.** Default priority: fun > story > goal layer > teaching. A first concept that drifted into teaching and compliance sections cost a full rewrite. Keep business framing in §2 and in `design/goal.md`, not in the creative sections.
4. **A sponsoring brand lives in one helper character, the story frame or a final card — never in the mechanics** unless the user decides otherwise. Product features in the plot read as an ad and age badly; in the source project real payment flows were written into the plot and removed. If the user decides otherwise, record their words in DECISIONS.
5. **Capture the purpose and one metric in the first round.** A goal stated four weeks late meant brand cards, links and an authors screen were retrofitted onto finished screens. `unknown` is allowed only if written and re-asked at the lock.
6. **Propose the smallest game.** Each mechanic must earn its art, map place, UI control and purpose. The source plan lost about two thirds of its levels and half of its enemies, and about nine mechanics were cut after they were designed — present the cuts before building, not after.
7. **One core loop in the first playable — the genre's loop.** Puzzles embedded in a story loop are part of it; a second mode with its own simulation, camera and tests is not. A second mode in the source prototype was removed entirely once the user kept only the core loop.
8. **Decide pacing rules now, with numbers.** A late breather rule made battles 2.1–2.8× longer and nearly doubled a full run; never promise a level length before the pacing rule is chosen.
9. **Show the camera's asset multiplier and the roster grid.** 3 types × 3 tiers instead of a tier set for every enemy cut enemy designs about fivefold; recolor instead of redraw halved the costume sheets.
10. **Namesake check before the title is locked.** A same-genre near-identical name found late forced a rename that touched UI, links and tests. Cite canonical store links (store ids can redirect).
11. **Ask few questions, batched, with a recommended default; record the user's words verbatim.** A batch of four was answered in one message with three "Recommended" picks; silent assumptions came back as rework. A concept's decision log grows to dozens of entries — number them from the start.
12. **Gray-box before paid art when the loop is unproven.** Fun is a property of the loop, not of the art.
13. **References as "take / not".** A bare list of titles gives a build agent no target. Never copy characters, maps or UI art.
14. **Re-lock lists stale work.** The premise was rewritten three times in the source project, each time invalidating every enemy, defense and the finale. Use `templates/change-impact.md` before continuing.

Shared rules (gates, journal, canon precedence, spending): `../game-studio/references/studio-rules.md`, `../game-studio/references/gates.md`.

## Failure modes → do this instead

| Symptom | Do this instead |
|---|---|
| Ten open questions, no answers; the user stalls | At most 8 questions in 1–2 batches, options with a Recommended default |
| Three directions that are the same game in different settings | Distinctness test: different verbs, controls, tests |
| Concept full of KPIs, compliance and "what it teaches" | Fun first; business in §2 / `design/goal.md` |
| Brand character pitches; product features in the plot | Brand in one helper, the story frame or a final card |
| Genre or camera changes after style frames exist | Core Lock with explicit yes; re-lock with `change-impact.md` |
| Mechanics designed, documented, prototyped, then cut | Ledger with art / map / UI / purpose; cut list before building |
| A second mode in the first prototype | One core loop; extra modes in "Not in v1" |
| Levels 2–3× longer than planned after the first play | Pacing rules decided with numbers before levels are built |
| "What is this drone for?" after it was drawn | No gameplay job and no story job → cut before generation |
| A same-name game found after release planning | Namesake check with canonical links before the title is locked |
| The user asks for "lots of levels" in a first game | Show S/M/L with image counts; recommend 4–6 levels or an S scope |
| Lock taken from a vague "sounds good" to the directions | GATE-LOCK is its own question with the full lock list |

## Definition of done

- [ ] Q&A answered (≤ 8 questions); answers in DECISIONS with the user's words.
- [ ] `design/concept-directions.md`: three directions with different core loops, all fields, comparison table, one recommendation.
- [ ] The user's pick (or merge) recorded; rejection reasons in TASTE.
- [ ] `design/concept.md` filled from the template: at-a-glance block complete, purpose and metric (or `unknown` re-asked), pitch and two-sentence premise, 3–6 characters by role, player goals.
- [ ] Mechanics ledger complete; minimal vs extended shown; cut list and "Not in v1" written.
- [ ] Camera cost table with image counts; roster grid in §9.
- [ ] Pacing rules in §3.4 with an estimate (`pacing_estimate.py` for wave games; a reading-time count for narrative — words ÷ 200 per minute; runner: reaction window = obstacle spacing ÷ speed at top speed, never below the novice reaction time in `../game-testing/references/genre-packs/runner.md`) or a simulation.
- [ ] Device classes with the smallest supported class and the orientation rule; input model; game text language(s); asset method per class (tentative).
- [ ] Title: namesake table with canonical links and verdicts, or "working title" with the check scheduled before the name enters art, UI or links.
- [ ] Prototype plan: gray-box yes/no with its question.
- [ ] GATE-LOCK passed with the user's words; concept v1.0; STATUS Locks row; `concept_check.py --stage lock` prints PASS.

## Handoff

- **STATUS** (`## Now`): stage "Concept locked"; Locks row; waiting on the user (open questions from §15); next step. `## Log` entry: what changed, files, check result, not checked (e.g. "namesake check covered stores X, Y only").
- **DECISIONS**: direction pick, merges and cuts, pacing rule, title, Core Lock — each with the user's words and alternatives.
- **TASTE**: every rejection as a rule (`Art`, `Text`, `Game feel` sections).
- **GLOSSARY**: the title with exact spelling and casing; the core mechanic words if they are named (e.g. "harbor lamps" = lives).
- **Next skills:** `game-goal-metrics` (open pass) if the goal is brand, leads or sales and it has not run; `game-story` for the story frame; `game-engine` early for the stack decision (it refines the tentative engine family and enables the gray-box); `game-art-direction` for style frames. Concept art may start after the Core Lock; mass production of final assets waits for `game-engine` and the asset plan. Stage map: `../game-studio/references/stage-map.md`.

## References

| File | Open when |
|---|---|
| `references/question-bank.md` | Step 1: the eight questions, options, defaults, Fog Watch answers |
| `references/directions.md` | Step 2–3: distinctness test, field guidance, scope sizes, comparison, merges, Fog Watch directions |
| `references/genre-notes.md` | Steps 2 and 5: core loop, scope drivers, typical asset counts, pacing, testing per genre |
| `references/minimal-game.md` | Step 5 and 7: ledger, cuts, one loop, camera cost, roster math, pacing rules per genre, gray-box |
| `references/title-check.md` | Step 6: shortlist styles, namesake search procedure, canonical links |
| `references/core-lock.md` | Step 8 and any re-lock: lock items and options, recording, re-lock and stale artifacts |
| `references/fog-watch-concept.md` | Any time: a complete locked concept (fictional) — imitate the format, never the content |
| `scripts/concept_check.py` | Steps 8.1 and 8.4: `--stage draft` / `--stage lock`; exit 0 = pass |
| `scripts/asset_count.py` | Step 5: image counts per camera option from a roster JSON |
| `scripts/pacing_estimate.py` | Step 5: level length under overlap vs on-clear + breather |
| `scripts/namesake_links.py` | Step 6: search URLs and queries per store, empty results table (no network) |
| `../game-studio/references/gates.md` | How to ask a gate and record the yes |
| `../game-studio/references/studio-rules.md` | The studio rules behind this skill |
| `../game-studio/references/evidence-and-reports.md` | How to report the lock (verdict first, checked / not checked) |
