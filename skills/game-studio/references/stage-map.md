# Stage map — all 18 skills, lock points, order, stale artifacts

The plugin moves a project from "I want to make a web game" to a released browser game through 18 skills: this conductor (`game-studio`) and 17 others. Most are stages; four run as loops across stages (`game-asset-generation`, `game-journal`, `game-goal-metrics`, `game-testing`). This file is the routing table `game-studio` uses and every skill's `## Contract` refers to.

Two kinds of stops appear below (full definitions in `gates.md`): **gates** (`⛔ GATE-XXX`, nine fixed ids) and **decision checkpoints** (`✅ CHECKPOINT`, every other approval that locks an artifact). Both are recorded in DECISIONS with the user's words and, when they lock a file, in the Locks table (§5).

## 1. The map at a glance

```
START     game-studio ─ kickoff, accounts and budget, scaffold
CORE      game-idea (+ game-goal-metrics opens: purpose, metric)  ⛔ GATE-LOCK  = Core Lock
FRAME     game-story (✅ story frame) · game-writing (style note, intro frame) · game-art-direction (⛔ GATE-STYLE on style frames, ✅ art-bible text)
STACK     game-engine (✅ engine decision + architecture contract) → game-art-direction (✅ asset plan)
CONTENT   game-characters · game-locations · game-items · game-audio · game-ux-ui   — slice content first
              └─ every paid asset through game-asset-generation (⛔ GATE-SPEND)
SLICE     game-build (build brief, vertical slice)  ⛔ GATE-SLICE  = Slice Lock
PRODUCE   rest of content · game-writing (bulk script) · game-testing (full) · game-performance
RELEASE   game-goal-metrics closes (instrumentation, links) · game-release  ⛔ GATE-DEPLOY per build
ALWAYS    game-journal (STATUS, DECISIONS, TASTE…) · game-studio (routing, gates, focus)
```

## 2. Lock points (binding)

The numbers in the §3 table are skill ids, not the order of work. The order of work is §4; three lock points override everything:

1. **Core Lock — end of `game-idea`, `⛔ GATE-LOCK`.** Locks: genre and core loop, camera, 2D/3D, rendering approach (code-drawn / sprites / 3D models), engine family (tentative, refined in `game-engine`), asset method per asset class (tentative, refined in the asset plan), device classes, orientation and input model (touch / mouse / keyboard / gamepad), game text language(s), pacing rules, the creator's purpose and success metric, scope and cut list. Before it: no paid art, no build. After it: concept art for style frames and slice content may start; **mass production of final assets starts only after `design/engine.md` and `design/asset-plan.md` are locked**. Why: in the source project a full asset list and several pose sets were thrown away because art came before the engine and the art-to-game method; the concept changed genre or camera four to five times in six days while art already existed.
2. **Slice Lock — `⛔ GATE-SLICE`.** A playable vertical slice the user has played (title, intro or one cutscene, one full level or battle, one result screen) comes before balance work, QA fan-outs and polish. Why: two QA rounds (about two days of agent time) polished a prototype whose concept was then rewritten.
3. **Release Lock — `⛔ GATE-DEPLOY`**, per build, every time.

Continuous loops with early entry points:
- `game-goal-metrics` opens in the first Q&A (purpose, success metric, whether a brand layer exists at all) and closes before release (instrumentation, tracked links, consent).
- `game-writing` starts early with a style note and the intro frame; bulk dialogue comes after the story frame and the slice.
- `game-testing` starts with the slice (smoke, first human play), not at the end; the full balance and layout passes come after `GATE-SLICE`.
- `game-performance`: the performance budget is written with the engine contract (`game-engine`, `game-build`); measurement against it comes later.
- `game-asset-generation` runs whenever a content skill needs a paid asset; `game-journal` runs after every step.

## 3. Every skill: Requires → Produces

"Requires" lists files that must exist and locks that must be recorded in STATUS `### Locks`. If a requirement is missing, the skill says so and offers to run the earlier skill; for small gaps it asks 1–3 questions and records the answers.

**Scaffolded templates.** `init_project.py` copies design and journal templates into the project and records each file's sha256 in `docs/.scaffold.json`. A skill whose output file already exists checks it first: `python3 <game-studio base>/scripts/stage_status.py --root . --file design/story.md` prints `untouched-template`, `has-content` or `absent`. Untouched template → fill it in place. User content → add a new version section or a dated change note; never overwrite user content. "Never overwrite" in every skill means exactly this.

**Money.** Accounts, API keys and spending caps per provider are asked once at kickoff and live in `docs/BUDGET.md`. Stage skills never ask the budget question again: they read BUDGET, ask `GATE-SPEND` per run, and ask for a cap only when BUDGET has none for that provider.

**Project paths added by later skills** (besides the tree in `docs/`, `design/`, `art/`, `audio/`, `game/`, `reviews/`). Only `design/viewports.json` is scaffolded (from `game-ux-ui`'s template, sha recorded, filled in place); the others are created by their owner when it has the numbers:

| Path | Owner skill | What it holds |
|---|---|---|
| `design/viewports.json` | `game-ux-ui` | the viewport matrix every browser script reads |
| `design/ui-probe-params.json` | `game-ux-ui` | parameters for the UI probe |
| `design/balance.md`, `design/balance-targets.json` | `game-testing` | balance notes; difficulty target bands (`checkpoint: balance targets`) |
| `game/tools/sim-adapter.mjs` | `game-build` (template from `game-testing`) | the bridge from the game's simulation to the balance bots |
| `design/perf-budget.json`, `design/bundle-groups.json` | `game-performance` | the performance budget mirrored from `design/engine.md`; bundle groups for the weight report |
| `game/src/vendor/` | `game-performance` (and any skill that ships a runtime snippet) | snippets copied into the game, e.g. the GPU watchdog, with the plugin version noted |
| `game/predeploy.conf`, `game/releases/` | `game-release` | the pre-deploy gate's settings; the tested release builds |

| # | Skill | Requires | Produces (and the stop it asks for) |
|---|---|---|---|
| 0 | `game-studio` | nothing (new) · `docs/STATUS.md` (existing) | Project scaffold, `docs/BUDGET.md` (accounts, keys, caps), working agreement in STATUS, pointer block in `CLAUDE.md`/`AGENTS.md`, first STATUS entry; routing. `⛔ GATE-WAVE` when it launches waves, `⛔ GATE-SCOPE` for off-focus requests |
| 1 | `game-idea` | scaffold; kickoff answers (language, BUDGET) | `design/concept.md` with the lock list and cut list; title shortlist (✅). `⛔ GATE-LOCK` (Core Lock) |
| 2 | `game-story` | concept locked (`GATE-LOCK`) | `design/story.md` (logline, causal arc, chapters, beats per level, world primer, story↔mechanics map, cutscene list, text budgets), `docs/GLOSSARY.md` seed. ✅ story frame |
| 3 | `game-art-direction` | concept locked; story frame locked (or `n/a`) | `art/style-frames/` (`⛔ GATE-STYLE`), `design/art-bible.md` (✅ art-bible text), `design/asset-plan.md` (✅ asset plan, after `design/engine.md`) |
| 4 | `game-asset-generation` | the requesting skill's brief; art bible or audio plan for style; `docs/BUDGET.md` caps | Files in `art/` or `audio/`, `docs/generation-log.jsonl` lines, review pages and contact sheets. `⛔ GATE-SPEND` (probe, then each batch) |
| 5 | `game-characters` | concept locked; art bible + `GATE-STYLE` for the class; asset plan (for finals) | `design/characters/<id>.md`, `art/characters/<id>/`. ✅ design approvals one by one; `⛔ GATE-SPEND` |
| 6 | `game-locations` | concept and story locked; art bible; asset plan | `design/locations/<id>.md`, `art/locations/<id>/`. ✅ map schematic, then `⛔ GATE-SPEND` |
| 7 | `game-items` | concept locked; characters (for scale); art bible; asset plan | `design/items/<id>.md`, `art/items/<id>/`, UI slot inventory. ✅ item designs; `⛔ GATE-SPEND` |
| 8 | `game-audio` | concept locked; `docs/TASTE.md` Sound section (may be empty); BUDGET audio cap | `design/audio-plan.md` (✅ audio plan), `audio/` (raw, approved, review). `⛔ GATE-SPEND` per batch; ✅ listening rounds |
| 9 | `game-ux-ui` | concept locked (device classes, orientation and input model) | `design/ui-spec.md`, `reviews/YYYY-MM-DD_ui-audit-*.md`. ✅ ui spec (Locks row); ✅ per audit batch |
| 10 | `game-engine` | concept locked (rendering approach, 2D/3D, targets) | `design/engine.md` (decision + architecture contract + performance budget). ✅ engine decision, builder smoke test, installs |
| 11 | `game-build` | concept, engine and asset plan locked; slice content approved; `design/ui-spec.md` for slice screens | `design/build-brief.md`, code in `game/`, asset registry. `⛔ GATE-SLICE`; `⛔ GATE-WAVE` for parallel build agents |
| 12 | `game-testing` | a playable build implementing the debug contract; slice locked for full passes | `reviews/YYYY-MM-DD_*.md` (playtest, balance, walk), visual baselines. `⛔ GATE-BASELINE`, `⛔ GATE-WAVE`; ✅ balance targets (Locks row) |
| 13 | `game-writing` | story frame (bulk) or concept (style note); `docs/GLOSSARY.md`; `design/ui-spec.md` text budgets | `design/script/` (source of truth for strings), `reviews/YYYY-MM-DD_copy-*.md`. ✅ per script package; `⛔ GATE-OUTWARD` for store text |
| 14 | `game-release` | slice locked; testing reports; goal closed (instrumentation, links) | `docs/RELEASES.md`, `reviews/YYYY-MM-DD_predeploy-*.md`, deployed build. `⛔ GATE-DEPLOY`, `⛔ GATE-OUTWARD` |
| 15 | `game-performance` | playable build; performance budget in `design/engine.md` | `reviews/YYYY-MM-DD_perf-*.md`, budgets met or deviations listed. ✅ performance budget (Locks row) |
| 16 | `game-goal-metrics` | opens: kickoff; closes: playable build with outbound links | `design/goal.md` (purpose, metric, placements, tracked links, analytics events, consent). ✅ goal and metric (Locks row); `⛔ GATE-OUTWARD` only when text is published or sent |
| 17 | `game-journal` | scaffold | The `docs/` journal: STATUS, DECISIONS, CHANGELOG, TASTE, GLOSSARY, BUDGET, handoff blocks, rollback without git |

## 4. Recommended order and its exceptions

Default route after kickoff (what `scripts/stage_status.py` uses to pick the next skill):

1. `game-idea` → Core Lock; `game-goal-metrics` purpose questions inside it.
2. `game-story` → ✅ story frame (or an `n/a` row for games without a story).
3. `game-art-direction` → style frames (`⛔ GATE-STYLE`), ✅ art-bible text.
4. `game-engine` → ✅ engine decision and contract.
5. `game-art-direction` → ✅ asset plan (method per class confirmed against the engine).
6. `game-characters`, `game-locations`, `game-items` → slice content first.
7. `game-ux-ui` → screen inventory, viewport matrix, text budgets for slice screens.
8. `game-audio` → audio plan (production may wait until after the slice).
9. `game-build` → build brief, vertical slice → `⛔ GATE-SLICE`.
10. `game-testing` → smoke and first human play with the slice; full passes after.
11. `game-writing` → bulk script after the story frame and the slice.
12. `game-performance` → measure against the budget.
13. `game-goal-metrics` → close: instrumentation, tracked links, consent.
14. `game-release` → pre-deploy gate, `⛔ GATE-DEPLOY`.

Exceptions (decide with the user and record a decision):
- **Stale artifacts first.** If STATUS lists stale artifacts, redo or re-approve them before new work that depends on them.
- **Engine before art for unusual stacks.** For 3D games, games inside a portal SDK, or when an AI game builder is considered, run `game-engine` straight after the Core Lock — the builder or engine may dictate asset formats. In the source project an AI game builder kept producing 3D for a 2D concept and cost about two days. `stage_status.py` prints this as a hint under Next when the concept's 2D / 3D row says 3D.
- **Gray-box first.** When concept §12 says "Gray-box first? yes", run `game-engine` (pilot) and `game-build`'s gray-box before paid style work; concept art for mood is allowed meanwhile, labeled "not locked". `stage_status.py` keeps its route and prints this as a hint under Next.
- **Audio-led games.** Rhythm and music games run `game-audio` (anchor theme, tempo) before `game-engine` and the build.
- **Text-led games.** Narrative and visual-novel games run `game-writing` (style note, frame scene, first chapter) before art production; the story frame locks before characters. `stage_status.py` keeps its route but prints this as a hint under Next when the concept's Genre row says narrative, visual novel or interactive fiction.
- **No story.** Puzzle, arcade, idle games: record `design/story.md` as `n/a` (Locks row with State `n/a` and a decision id); `game-writing` still owns UI copy and tutorials.
- **No characters / locations / items.** Mark the class `n/a` in Locks the same way (e.g. an abstract puzzle has no characters).
- **The user wants everything at once.** Recommend the slice with a reason and an estimate; if the user insists, record it and still put a playable milestone in front of the user early.
- **Existing repository.** Keep its structure; map it in STATUS `### Project map`; treat existing working code as a draft slice and run `game-testing` smoke before new features.

Genre notes on the slice: tower-defense / strategy — one map, 2–3 enemy types, 2 towers, one full battle; platformer — one level start to finish with the core move set; puzzle — 5–10 puzzles covering the core rule and one twist; runner / arcade — one full run with death and restart; idle / clicker — the first 10 minutes of progression including one prestige-like reset if the design has it; narrative — intro plus one chapter with one choice; 3D — one scene with final camera, controls and one interaction.

## 5. The Locks table and the Stale list

Both live in `docs/STATUS.md` under `## Now` (the full STATUS format is owned by `game-journal`). The Locks format — header, Gate cell, the checkpoint name for every artifact, the six States, the `n/a` row — is defined once in `gates.md` §2; this section only shows it filled. Example (fictional — Fog Watch; never copy example rows into the user's STATUS):

```
### Locks
| Artifact | Version | Gate | Decision | State |
|---|---|---|---|---|
| design/concept.md | 2.0 | GATE-LOCK | D-004 | re-locked |
| design/story.md | v1 | checkpoint: story frame | D-006 | locked |
| art/style-frames/characters | v1 | GATE-STYLE | D-008 | locked |
| design/art-bible.md | v1 | checkpoint: art bible | D-009 | locked |
| design/engine.md | v1 | checkpoint: engine | D-011 | locked |
| design/asset-plan.md | v1 | checkpoint: asset plan | D-012 | locked |
| design/goal.md | 1.0 | checkpoint: goal | D-013 | pending |
| design/perf-budget.json | v1 | checkpoint: performance budget | D-014 | locked |
| game/ | build 9f3c0a1b | GATE-SLICE | D-018 | locked |
| design/items/index.md | — | checkpoint: items index | D-005 | n/a |

### Stale (made under an old lock — redo or re-approve before use)
- `design/characters/pip.md` — made under concept 1.0; re-locked as 2.0 by D-004 — owner: game-characters
```

- The vertical slice row names the build fingerprint the user played.
- `scripts/stage_status.py` reports a Gate cell or State outside `gates.md` §2 as an error (the row still counts by its State); `open` and `pending` count as not locked. It matches a row to a stage by path first, then by its checkpoint name.

## 6. Re-lock and stale artifacts

When the user changes something locked (genre, camera, premise, villain, style, engine, asset method, a character's design):

1. The skill that owns the locked artifact shows a change-impact table before continuing: every downstream artifact made under the old lock, what happens to it (redo / re-approve / keep), and its cost (credits, sessions, usage). Example (fictional): switching Fog Watch from side view to top-down makes stale Maren's pose set, the harbor map, the tower sprites and the build brief — about 40 images and one build session.
2. The owning stop for the new version: `⛔ GATE-LOCK` for a Core Lock item, `⛔ GATE-STYLE` for style frames, `✅ CHECKPOINT` for every other artifact; DECISIONS entry with `Replaces: D-…`.
3. Update the Locks row (version, decision, State `re-locked`).
4. Add every affected artifact to `### Stale` with what it was made under, the decision that made it stale and the owner skill.
5. A stale artifact is removed from the list only when it is redone, or when the user says it may stay as is (record that decision).
6. Superseded documents get a "Superseded by …" line at the top and move to an archive folder; every pointer (brief, README, art bible) is updated.

Downstream dependencies to check on re-lock:

| Re-locked | Usually stale |
|---|---|
| Concept: genre, camera, 2D/3D | art bible, style frames, asset plan, every character pose set, maps, items at scale, ui-spec layouts, engine decision, build brief, balance targets |
| Concept: premise, villain, stakes | story, glossary, cutscene list, enemy designs, location props, script, lives metaphor in UI |
| Concept: pacing rule | balance targets and reports, level data, battle length in story and UI copy |
| Story | location list, cutscenes, script, glossary |
| Art bible / style | style frames and every unapproved asset of the class; approved assets only if the user says so |
| Engine or asset method | asset plan, build brief, any frames or sprites made for the old method |
| Character design | that character's derived frames, portraits, items held, UI crops |
| UI spec (viewport matrix, text budgets) | layouts, script lines over budget, visual baselines |
