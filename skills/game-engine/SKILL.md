---
name: game-engine
description: >-
  Use when a web game needs its technology chosen or its architecture fixed: "which engine", "Phaser or PixiJS", "Godot or Unity for web", "tech stack for my game", "AI game builder", "can an AI build the whole game", "architecture contract", «какой движок», «на чём делать игру», «Phaser или PixiJS», «стек для игры». Runs after the Core Lock and before mass production of final assets: turns the lock into requirements, shortlists from a dated engine matrix with facts re-checked live, smoke-tests hosted AI game builders on one screen with a stop rule after two wrong outputs, pilots the top choice as a time-boxed gray-box, and writes the binding contract (module ownership, dependency direction, a pure seeded fixed-step simulation, data files, asset registry with code fallback, the window.__game debug API, mute under automation, performance budget, storage keys). Produces design/engine.md (decision + contract, locked) and ships a reference fixture game.
metadata:
  version: "0.1.0"
---

# Game engine

Choose the stack the game is built on and write the contract every build, test and asset agent follows. The choice is made from the locked concept, checked against current facts, and proven by a short pilot the user plays — not by habit and not by the source project's own path. The contract makes the game testable from day one: rules that run headless with a seed, a debug API that reaches every screen, budgets written before art arrives.

Talk to the user in the user's language. Write `design/engine.md` in the user's language unless the user prefers otherwise (keep the `<!-- engine:… -->` anchors and table column order; code identifiers stay in English). Never copy the fictional Fog Watch example content into the user's documents.

## Contract

**Requires**
- `design/concept.md` with the Core Lock recorded: a `GATE-LOCK` row in the `Locks` table of `docs/STATUS.md` (2D/3D, camera, rendering approach, tentative engine family and asset method, device classes, orientation and input model (concept §3.3), pacing, scope).
- `docs/STATUS.md`, `docs/DECISIONS.md`, `docs/TASTE.md`, `docs/BUDGET.md` (created by `game-studio`).
- Optional: `design/asset-plan.md` (tentative), `design/goal.md` (hosting, portal), `design/ui-spec.md`, `design/audio-plan.md`, an existing code project in `game/`.

**Produces**
- `design/engine.md` from `templates/engine.md`: requirements, shortlist, builder test (or n/a), pilot, decision, the architecture contract, known failures, change notes. Locked: Locks row `| design/engine.md | v1 | checkpoint: engine | D-### | locked |`.
- `reviews/YYYY-MM-DD_builder-smoke-<builder>.md` (if a builder was tried) and `reviews/YYYY-MM-DD_engine-pilot.md` (if a pilot ran).
- Decisions in DECISIONS with the user's words; a STATUS log entry.
- Asks: ✅ CHECKPOINT for the builder verdict, each install, and the engine decision (the lock); ⛔ GATE-SPEND for paid builder attempts; ⛔ GATE-WAVE if the pilot runs more than 3 agents; ⛔ GATE-LOCK (re-lock in `game-idea`) if the stack forces a change to a Core Lock item; ⛔ GATE-SCOPE if the stack adds a feature (backend, accounts).

If the concept or its lock is missing, say so and offer `game-idea`. For a small gap (no weakest device named, no size budget), ask 1–3 batched questions with a recommended default and record the answers. Shared rules — link, do not restate: `../game-studio/references/gates.md` (gates and decision checkpoints, Locks states: open, pending, locked, re-locked, n/a, stale), `../game-studio/references/studio-rules.md`, `../game-studio/references/agents-and-budget.md`, `../game-studio/references/evidence-and-reports.md`, `../game-studio/references/stage-map.md`.

Resolve this skill's paths from its base directory ("Base directory for this skill"). Project paths are relative to the game project root. In commands below, `<game-engine>` means this skill's base directory; every script takes `--root <project>` (default: current directory).

## When to use

- After the Core Lock, before mass production of final assets: the stage map runs it after style frames and before the asset plan is locked; for 3D games, portal-SDK games or when an AI game builder is considered, right after the Core Lock.
- The user asks which engine, framework or builder to use, or whether an AI game builder can make the game.
- Parallel build agents are about to start and no contract with file ownership exists.
- An existing project lacks a headless simulation, a debug API or a performance budget, and testing needs them.
- The stack must change (re-lock): a pilot failed, 3D entered scope, a portal requires an SDK.

Use another skill instead:
- Genre, camera, 2D/3D, core loop → `game-idea` (this skill never decides them; it may only ask for a re-lock).
- Asset method per asset class and the asset plan → `game-art-direction` (this skill confirms what the engine can do; the plan is locked after this file).
- Build brief, vertical slice, parallel build waves, converting concepts into game assets, asset manifest → `game-build`.
- Balance bands, walkthroughs, visual baselines → `game-testing`. Measuring frame time, memory, loading → `game-performance`. Hosting, deploys → `game-release`.

## Inputs

Read first, in this order, and quote what you rely on:
1. `docs/STATUS.md` → `## Now`, `Locks` (Core Lock present? `design/engine.md` already locked? stale rows?), `Waiting on the user`.
2. `design/concept.md` → Core Lock table, device classes and input model (§3.3; window sizes in `design/viewports.json`), pacing, scope, §2 purpose and publishing target, the user's skills.
3. `docs/DECISIONS.md` → active decisions on platform, hosting, tools, budget; the user's own words beat summaries.
4. `design/asset-plan.md` (if present) → which classes are code-drawn, sprites, video, 3D.
5. `design/goal.md` (if present) → host, portal, analytics constraints. `docs/BUDGET.md` → caps per provider (a paid builder needs one).
6. `docs/TASTE.md` → Game feel and Art sections (e.g. "strictly 2D").
7. An existing `game/` folder → what stack is already there; treat working code as a draft, not as a decision.

## Outputs

| File | Template | Notes |
|---|---|---|
| `design/engine.md` | `templates/engine.md` | The scaffold usually created it as an untouched template (check: `python3 <game-engine>/../game-studio/scripts/stage_status.py --root . --file design/engine.md`): fill it in place. If it holds user content, add a new version and a change-note row; never overwrite user content. Status `draft` → `locked (D-nnn)` |
| `reviews/YYYY-MM-DD_builder-smoke-<builder>.md` | `templates/builder-smoke-test.md` | Only if a hosted AI game builder is tried |
| `reviews/YYYY-MM-DD_engine-pilot.md` | `templates/pilot-card.md` | Only if a pilot runs |
| `docs/DECISIONS.md`, `docs/STATUS.md` | `../game-journal/templates/` formats | Builder verdict, installs, engine decision, lock |

A finished example: `references/fog-watch-engine.md` (Example, fictional).

## Procedure

1. **Orient.** Read the Inputs. If the Core Lock is missing, stop and offer `game-idea`. If `design/engine.md` is already locked and the user asks to change the stack, go to step 10 (re-lock). Tell the user in two lines what this step produces and how many decisions it will ask for (usually three: builder yes/no, pilot, final choice).

2. **Requirements.** Fill `design/engine.md` §1 from the Core Lock and DECISIONS (`references/choosing.md` §1). Ask only for what is missing, batched, each with a default (weakest target device, first-load size budget, who maintains the game, whether bots must balance it). Never re-ask the budget: read `docs/BUDGET.md`.

3. **Shortlist from the dated matrix.** Open `references/engine-matrix.md`. Drop candidates that fail a hard filter (`references/choosing.md` §2). Keep two or three. Re-check every fact you write — version, license line, size, renderer, export constraints such as Godot's threaded web export needing COOP/COEP headers — with the live commands in the matrix (`npm view <pkg> version`, the engine's docs page), and write the date. Fill §2. "Own Canvas 2D + TypeScript" is one documented path, not the default for everyone.

4. **Hosted AI game builder (only if the user wants one or names one).** Open `references/ai-game-builders.md`. Fill `templates/builder-smoke-test.md` before the first attempt: the fallback stack, the settings (2D chosen explicitly, public remix off), 2–3 references, and the prompt with the lock list written as explicit negatives ("no 3D models, no 3D camera, no perspective"). This skill writes no image prompts; if the test needs a new reference image, run `game-asset-generation` and, before writing the prompt, open `../game-asset-generation/references/prompting/<family>.md` for the chosen model.
   ⛔ GATE-SPEND: if attempts cost credits — credits per attempt × 2, the cap from `docs/BUDGET.md`.
   Run at most two attempts. Two wrong outputs (wrong dimension, camera or genre) → stop rule: record it and switch to the fallback. In the source project a builder kept producing 3D for a strictly 2D concept and about two days were lost; the agent's own 2D slice was then playable in under 24 hours.
   ✅ CHECKPOINT: the outputs next to the concept reference at game size, the verdict line and the fallback — "continue with the builder for a pilot, or switch to <fallback>?"

5. **Recommend.** Score the survivors (`references/choosing.md` §3), then give one recommendation, the runner-up and the reason in plain words; note genre differences (§5 of that file). Propose the pilot question and time box in the same message, or say why the pilot can be skipped (`references/pilot.md` §3).

6. **Bounded pilot.** Fill `templates/pilot-card.md` and show it: one question, a fixed time box (default one working day of agent time for 2D, two for 3D), gray-box only, pass criteria fixed in advance.
   ✅ CHECKPOINT: every install before it happens, in plain words — "I'd install <name> (about <size>, used only while building / ships in the game) — ok?"; keep version and license in the DECISIONS entry; install inside the project.
   ⛔ GATE-WAVE: only if the pilot runs more than 3 parallel agents.
   Build the core loop with the contract from day one: rules in a pure module, `window.__game` with the ready signal, mute under `navigator.webdriver`. Measure (frame time in a visible GPU browser on AC power, no screenshots while timing), then hand the user a link to play. Record the words verbatim. Stop at the time box even if unfinished. Fill §4.

7. **Write the architecture contract** (§5–§8 of `templates/engine.md`), following `references/architecture-contract.md` section by section:
   - Decision and runner-up with a measurable switch trigger; local file vs hosted (`references/web-platform-facts.md` §1); runtime libraries and dev tools with license lines (facts only).
   - Module ownership: one owner per path before any parallel work; dependency direction; core frozen during waves.
   - Simulation contract: A seeded fixed-step simulation with bots is required only when the genre pack says balance matters (real-time, tower defense, roguelite, arcade, puzzle with fail states). Otherwise the contract is deterministic state plus a scripted smoke. With a simulation: pure, seeded, fixed step (1/30 s for tower defense, 1/60 s for fast action), commands in, events out, `state()` copies, bots by player profile (`references/deterministic-simulation.md`). Narrative: story state (current node, flags) and the strings graph; puzzle: board state plus a solver if one exists; card / turn-based: `references/choosing.md` §5.
   - Data files with `PLACEHOLDER: <why>` tags for invented numbers; one resolver per tuning value.
   - Asset registry with stable ids and code fallback; size classes; manifest owned by `game-build`.
   - Debug API and ready signal exactly as `references/debug-contract.md` — one build for test and release; `window.__game` is installed only when the URL has `?test=1`; the optional text hook (`goto(screenId, { line, placeholders })`, `state().line`, `state().textFit`) when `game-writing` will capture lines; the optional GPU hook (`gpuLost(reason)`, `state().gpu`) and performance hooks (`state().perf`, settings `quality`) when `game-performance` will watch for graphics loss and measure.
   - Audio muted under webdriver (link `../game-audio/references/web-audio-integration.md`; loop data in `audio/loops.json` is `game-audio`'s).
   - Performance budget with numbers per device; storage keys, versioned and never renamed; fonts.

8. **Check.** Run, and paste the output into the STATUS entry:
   ```bash
   python3 <game-engine>/scripts/contract_check.py --root . --stage draft
   python3 <game-engine>/scripts/sim_guard.py --root . --path game/src/sim --path game/src/data     # if pilot code exists
   node <game-engine>/scripts/sim_determinism.mjs --root . --sim game/src/sim/index.js --seeds 1,2,3 --bots <two personas>
   ```
   `--sim` takes the rules entry itself or `game-testing`'s balance adapter (`game/tools/sim-adapter.mjs`); both export `createSim({level, seed, bot})`. A TypeScript sim: point `--sim` at the built JS or at the adapter (`../game-testing/references/sim-adapter.md` §4) — Node 18 cannot load `.ts`. Endless games: add `--cap-ok` and a `--max-ms` that covers the longest run you care about. Without a simulation (deterministic state plus a scripted smoke, step 7), skip the last command and the fixture demonstration below.
   If no game code exists yet and the game will have bots, run the last two against the plugin's fixture to show the user what "headless and deterministic" means (`fixture/README.md`). Re-read `design/engine.md` against the Core Lock: every requirement answered, no contradiction with the asset plan.

9. **Lock.**
   ✅ CHECKPOINT: engine decision — show the stack, the reason, the pilot result, the runner-up and switch trigger, the budget table and the storage keys on one screen; ask one closed question ("Lock Phaser 4 + TypeScript with this contract? (a) Lock (Recommended — the pilot met every budget) (b) Pilot the runner-up (c) Wait").
   On yes: DECISIONS entry with the user's words verbatim; header `Status: locked (D-nnn)`; change-note row; `contract_check.py --stage lock` must PASS; STATUS Locks row `| design/engine.md | v1 | checkpoint: engine | D-### | locked |`; log entry with checks run, not checked, rollback (previous version of the file). Tell `game-art-direction` the asset plan can now be re-checked and locked.

10. **Re-lock (stack change after a lock).** Stop dependent work. List every artifact made under the old contract (asset plan rows, build brief, slice code, sprite formats, test scripts) with redo cost. Keep the old version recoverable first (git commit, or `bash <game-engine>/../game-journal/scripts/snapshot_patch.sh --root . begin <id> <files>`, owned by `game-journal`).
   ⛔ GATE-LOCK: only if the change touches 2D/3D, camera or rendering approach — that is a Core Lock change, run through `game-idea` with the impact table.
   ✅ CHECKPOINT: otherwise — the new stack, the reason, the impact table with redo cost.
   On yes: bump the version, write the decision with `Replaces: D-nnn`, set the Locks row to `re-locked`, and list the invalid artifacts as `stale` in STATUS.

## Rules that prevent expensive mistakes

1. **Engine and asset method before mass production.** No full asset list, pose sets or sprite sheets until this file and the asset plan are locked. In the source project a list of several hundred planned images became obsolete when the art-to-game method changed after art had started.
2. **Smoke-test any AI game builder on one screen before packaging anything.** Most of a day went into a full package for a builder that then kept producing 3D for a 2D concept; about two days were lost in total. Probe first, package only after a pass.
3. **Fix the stop rule and the fallback before the first attempt.** Two wrong outputs → switch. "One more phrasing" is how two days disappear; the fallback's 2D slice took under 24 hours.
4. **Describe the view as drawing conventions and write the lock list as negatives.** "Flat 2D sprites in a three-quarter top-down view, no perspective, no 3D models" — not camera degrees, not "volumetric" or "sculpted" (associated with 3D output; a hypothesis, the stop rule does not depend on it).
5. **Pilots are bounded.** One question, a time box, pass criteria fixed first. One open-ended technique bake-off used millions of subagent tokens and helped exhaust a usage limit.
6. **Rules run headless, seeded, fixed-step — when balance matters.** A seeded fixed-step simulation with bots is required only when the genre pack says balance matters (real-time, tower defense, roguelite, arcade, puzzle with fail states). Otherwise the contract is deterministic state plus a scripted smoke. One battle simulated in about 0.1 s; 200 runs in 20–30 s on one thread — enough to rebalance every level by bot profile. One `Math.random` or `Date.now` in the rules makes every balance run unrepeatable: run `sim_guard.py` and `sim_determinism.mjs`.
7. **Contract and exclusive file ownership before any parallel agents.** With it, a handful of module agents built a playable prologue and chapter in two days and an art wave ran one file per agent without merge conflicts.
8. **Make the game testable from day one.** `window.__game` with `ready`, `goto`, `state`, `seed`, `settings.set`, installed only under `?test=1` so the tested build is the release build, plus `data-game-ready="1"` in every build; tests wait on state, never fixed delays. Mute under `navigator.webdriver`: automated browsers otherwise play the game through the user's speakers (it happened during a video call).
9. **Write the performance budget now, in numbers.** HD art and video dropped in without a budget took the build from about 9.3 to 25.2 MB — nearly tripling a phone player's first load.
10. **Never rename storage keys.** A renamed key wipes every player's progress; keep keys, folder names and deploy URLs when the game is renamed.
11. **Separate approved numbers from invented ones.** Tag invented values `PLACEHOLDER: <why>`; balance only touches placeholders; one resolver per tuning value (a UI card once showed a multiplier no battle used).
12. **Stable asset ids with a code fallback.** An HD swap then becomes a file drop plus a converter rerun; a missing file never stalls the game.
13. **Facts are dated and verified live.** Versions, sizes and export constraints change monthly; write "as of <date>" next to each. The vendor plan or license the user pays for is a one-line fact, never a gate or a memo.
14. **Own Canvas 2D + TypeScript is one path, not the default.** It fit the source project (2D, code-drawn art, agents doing the work, Canvas 2D at 60 fps); a user who wants an editor, physics or thousands of sprites needs something else.

## Failure modes → do this instead

| Symptom | Cause | Do this instead |
|---|---|---|
| Builder keeps returning 3D after "strictly 2D" | Builder defaults; camera numbers and volumetric words | Explicit 2D setting, view as drawing conventions, stop after two wrong outputs, switch to the fallback |
| Days spent packaging a concept for a tool that never used it | Full handoff before a probe | One-screen smoke test first; package only after a pass |
| Engine picked from habit or the agent's favorite | No requirements, no shortlist | Requirements from the Core Lock → hard filters → scored shortlist → pilot |
| Pilot runs for days and never ends | No question, no time box | Pilot card with one question, time box and pass criteria; stop at the box |
| Balance runs differ between identical runs | `Math.random` / clock in rules; physics deciding outcomes | Seeded PRNG, fixed step, `sim_guard.py`, rules outside the physics step |
| Bots cannot run without a browser | Rules written inside scenes or nodes | Rules as a plain module (TS, `RefCounted` GDScript, plain C# assembly) |
| Parallel agents overwrite each other | No ownership table | Contract §6.2 before any wave; core frozen; notes files; integrator |
| Tests sleep fixed seconds and still flake | No ready signal or state API | `window.__game` + `data-game-ready`; wait on state |
| Test browsers play sound on the user's speakers | No mute under automation | Master gain 0 when `navigator.webdriver`; `--mute-audio` for Chromium |
| First load triples after HD art | No weight budget | Budget in §6.13; size classes; weight report before deploy |
| Players lose progress after a rename | Storage key renamed | Keys are identifiers: never renamed |
| Threaded WebAssembly export fails on the host | COOP/COEP headers missing | Single-threaded export, or a host that sets the headers (checked before choosing) |
| A version or size in the decision is wrong a month later | Fact copied from memory | Re-check live, write the date |

## Definition of done

- [ ] `design/engine.md` §1 answers every requirement from the Core Lock; nothing in it contradicts the concept or the asset plan.
- [ ] §2 lists 2–3 candidates with facts re-checked live and dated.
- [ ] Builder: smoke-test card and verdict recorded, or §3 says n/a.
- [ ] Pilot: card with question, time box, criteria, measurements and the user's words; or §4 says why it was skipped.
- [ ] §5 names the stack, the reason, the runner-up with a switch trigger, local vs hosted, and runtime/dev-tool license lines.
- [ ] §6 complete: ownership with one owner per path, dependency direction, simulation contract, data files, asset registry, screen ids, debug API (and the text, GPU and performance hooks if needed), mute rule, storage keys, performance budget with numbers.
- [ ] `contract_check.py --stage lock` PASS; if game code exists, `sim_guard.py` 0 hits and `sim_determinism.mjs` PASS.
- [ ] DECISIONS entry with the user's words; STATUS Locks row `locked`; log entry with Checked / Not checked / Rollback.

## Handoff

- **STATUS** (`## Log`, newest first): stack chosen, pilot result, checks run with output, what was not checked (e.g. "real iPhone not measured"), rollback (previous `design/engine.md` version). `Locks`: `| design/engine.md | vN | checkpoint: engine | D-### | locked |`; on a re-lock, `re-locked` and the stale list.
- **DECISIONS**: builder verdict, each install, the engine decision — each with the user's words verbatim.
- **TASTE** (Game feel, Art): rejections from the builder test or pilot as rules ("Strictly 2D; switch tools after two wrong outputs").
- **GLOSSARY**: screen ids and resource names if the game shows them to players.
- **Next**: `game-art-direction` re-checks and locks the asset plan against this file; `game-ux-ui` for slice screens; `game-build` writes the build brief and builds the vertical slice on this contract (`GATE-SLICE`); `game-testing`, `game-writing`, `game-performance` and `game-release` read the debug contract and the budget from here. Stage map: `../game-studio/references/stage-map.md`.

## References

| File | Open when |
|---|---|
| `references/choosing.md` | Steps 2–5: requirements, hard filters, scoring, rules of thumb, genre notes |
| `references/engine-matrix.md` | Step 3: the dated comparison matrix and the live-check commands |
| `references/ai-game-builders.md` | Step 4: the one-screen smoke test, stop rule, builder questions |
| `references/pilot.md` | Steps 5–6: the bounded pilot, its rules and outcomes |
| `references/architecture-contract.md` | Step 7: every contract section with its reason; applying it in Phaser, Godot, Unity, no-code tools |
| `references/deterministic-simulation.md` | Step 7: pure seeded fixed-step rules, PRNG, frame loop, bots, cross-browser determinism |
| `references/debug-contract.md` | Step 7 and any test failure: `window.__game` (only with `?test=1`), ready signal, the registry of optional hooks with their owners, engine bridges |
| `references/web-platform-facts.md` | Step 7: file:// vs hosted, fonts, WebKit quirks, headers, storage, tooling |
| `references/fog-watch-engine.md` | A complete locked `design/engine.md` (Example, fictional) |
| `fixture/README.md` | The reference micro-game: the contract in about 360 lines; the target for the plugin's scripts |
| `scripts/contract_check.py` | Checks `design/engine.md` (draft or lock) |
| `scripts/sim_guard.py` | Finds clock, randomness, DOM and forbidden imports in sim/data code (JS/TS, GDScript, C#, Lua) |
| `scripts/sim_determinism.mjs` | Runs seeds × bots twice headless; traps `Math.random`/`Date.now`; PASS/FAIL |
