# The architecture contract — what each section of design/engine.md §6 means and why

Open this at step 6 while filling `templates/engine.md` §6, and whenever a build agent asks "may I change this?". The contract is binding for every agent that touches `game/`. It is short on purpose: a page an agent reads in two minutes before its first edit.

## 1. Why a contract exists

Many agents editing one codebase overwrite each other. In the source project an architect wrote a short binding contract plus typed interface files first; then a handful of module agents and one integrator built a playable prologue and first chapter in two days, with logic tests for every module. A later art wave gave every agent exactly one file and ran without merge conflicts. Without the contract the same work would have been a merge fight.

## 2. Sections, in the order of the template

### 2.1 Stack and language rules (§6.1)
- Name the exact language level. For TypeScript run directly by Node: erasable syntax only — no `enum`, `namespace`, parameter properties or decorators; relative imports with the `.ts` extension; `import type` for types. Type check with zero errors after every change.
- List the banned calls for simulation and data code; `scripts/sim_guard.py` enforces them.
- Engines with their own language: GDScript static typing on; C# with nullable enabled; Lua with a linter. Say which.

### 2.2 Folders and module ownership (§6.2)
- One owner per file or folder **before** any parallel work. An owner may be an agent role ("sim agent"), the integrator, or "the user's data" (values only the user approves).
- Core files (types, constants, RNG, event names) are frozen while a wave runs; changes go through the integrator between waves.
- Cross-module needs go into `game/notes/<module>.md` (what works, API added, events, requests to others, decisions taken), never into another owner's file.
- Extension hooks (`registerPainter`, `registerHudLayer`, `registerScreen`) let a later level or feature plug in without editing shared files.
- Every agent returns a structured report `{summary, files, done, stubs_or_todo, notes_for_others, tests}`; the integrator verifies claims by running the checks, not by reading the report.
- How many agents at once, models and effort: `../game-studio/references/agents-and-budget.md` (at most 4–5 in parallel; ⛔ GATE-WAVE above 3). The wave procedure itself belongs to `game-build`.

### 2.3 Dependency direction (§6.3)
Write it as arrows and keep it acyclic. A typical code-first game:
```
core ← data ← sim
core ← assets ← view
sim, view, audio ← game (screens, flow) ← ui ← main
```
Simulation and data never import view, UI, audio, DOM or the engine's scene graph. That single rule is what lets bots run the game headless and lets the visuals change without touching the rules.

### 2.4 Coordinates, resolution, scale (§6.4)
- One logical resolution, letterboxed; device pixel ratio applied to the backing store (cap at 2 on phones to save memory).
- Pixel art: one logical resolution (e.g. 320×180 or 640×360), integer scaling only (letterbox the remainder), `image-rendering: pixelated` on the canvas, `ctx.imageSmoothingEnabled = false`, bitmap or pixel fonts at whole multiples, UI sizes in whole logical pixels; fractional device pixel ratios (1.25, 1.5) round the scale down. Smoothing or a fractional scale turns hard pixels into blur and uneven pixel widths; `game-build`'s `asset_crop.py --pixel` keeps the files themselves hard.
- Slow layers (parallax, sway, drift under ~2 px per frame) are drawn at fractional coordinates. Rounding positions made a title screen "jerky" in the source project: a layer moving 1 px every 0.5–1.5 s stood, jumped, stood. Idle motion keeps running; input only adds to it. Pixel art is the exception: snap the camera and layers to whole logical pixels; slow drift moves a whole pixel less often instead.
- Overlays (lights, signs, effects) go through the same camera transform as the scene and anchor in image coordinates; screen-space overlays drifted up to ~17 px from the art at the edges under a cutscene zoom.

### 2.5 Simulation contract (§6.5)
The heart of the contract; full text in `deterministic-simulation.md`. Pure, seeded, fixed-step, commands in, events out, a state copy for the view. The same module runs in Node for bots and balance.

A seeded fixed-step simulation with bots is required only when the genre pack says balance matters (real-time, tower defense, roguelite, arcade, puzzle with fail states). Otherwise the contract is deterministic state plus a scripted smoke. The shape by genre (`choosing.md` §5): narrative — story state (current node, flags) plus the strings graph; puzzle — board state plus a solver if one exists; card / turn-based — commands and events with no ticks, `step(ms)` optional, time = turns × an estimated seconds per turn.

### 2.6 Frame pipeline (§6.6)
Write the draw order once (background → map → units sorted by y → projectiles and effects → HUD → overlays). Per frame, compose baked textures plus cheap vector effects; expensive effects (blur, shadows, glow) are baked once, not drawn every frame.

### 2.7 Data files (§6.7)
- Every tunable number lives in data files (levels, waves, units, costs, strings), never inline in code.
- The concept is the source of truth for rules and numbers. Every number the agent invents is tagged `PLACEHOLDER: <why>` in one place; balancing may only touch placeholders unless the user approves otherwise; an approved value becomes "approved, D-nnn". A prototype in the source project carried hundreds of such tags; without them, tuning silently overwrote values the user had agreed.
- One resolver per tuning value (`difficultyFor(mode, level)`) read by the sim, the bots and the UI. Duplicated lookups drifted: a difficulty card showed "×1.1", a value no battle used, and a bot read a different multiplier than the battle.
- Strings come from `design/script/` (owned by `game-writing`) through a generated module; the game never hard-codes player-facing text.

### 2.8 Asset registry with code fallback (§6.8)
- Stable ids (`avatar.maren`, `figure.pip`, `backdrop.harbor-night`, `sfx.lamp-place`) — never file paths in game code.
- `preload(ids, timeoutMs)` with a timeout; a missing or late file falls back to code-drawn art (or silence) and logs once. The game never stalls on art.
- Art gets replaced several times (concept → HD → re-cut). With stable ids an HD swap in the source project was a file drop plus a converter rerun, no code edits.
- Size classes per asset type come from the largest on-screen size; the manifest, converter and weight report are `game-build`'s (`../game-build/scripts/asset_manifest.py`, `../game-build/scripts/asset_crop.py`).

### 2.9 Screens and flow (§6.9)
List screen ids exactly as `goto()` accepts them. Tests, capture scripts and the user's console all use these ids.

### 2.10 Debug API and ready signal (§6.10)
Full text and the registry of optional hooks: `debug-contract.md`. One build for test and release: `window.__game` is installed only when the URL has `?test=1`, so the release gate tests the exact bytes it deploys; `data-game-ready` and `data-game-version` stay on `<html>` in every build for `game-release`'s production smoke test, which also checks that `window.__game` is absent without the parameter.

### 2.11 Audio under automation (§6.11)
`navigator.webdriver === true` → master gain 0 before the destination, graph still running. Automated browsers otherwise play the game through the user's speakers (in the source project during a video call). The audio module contract is `game-audio`'s (`../game-audio/references/web-audio-integration.md`); loop data lives in `audio/loops.json` (also `game-audio`).

### 2.12 Save and storage keys (§6.12)
- Versioned keys: `<gameid>.save.v1`, `<gameid>.settings.v1`. **Never renamed**, even when the game is renamed: a renamed key wipes every player's progress; renamed analytics tags after launch split the history.
- Storage wrapped in try/catch; on a parse failure copy the raw text to `<key>.bak` and start fresh; without storage (private modes, quotas) play session-only and tell the player once. A `persistent` flag in `state()` lets tests see it.
- A format change bumps the version and adds a migration from every older version still in the wild.

### 2.13 Performance budget (§6.13)
Write it now, measure later (`game-performance`). Numbers the source project used: 60 fps on desktop; step the effects tier down when the average frame exceeds 22 ms for 2 s; per-level bake under 2.5 s on a phone; textures under 96 MB. Weight is the budget people forget: dropping in HD art and video took the shipped build from about 9.3 to 25.2 MB — nearly tripling the first load for phone players — because no size budget existed. Set first-load and total download budgets in MB here, with the device each number applies to.

### 2.14 Fonts and text (§6.14)
Ship licensed font files with the build, declared in `index.html` (bundlers rewrite `url()` inside CSS and broke the build once); hold the loading screen until `document.fonts.load` resolves for each face, capped at about 4 s hosted (2 s from file://); never draw text in a stand-in face. Squeeze canvas text with `ctx.scale`, not `fillText`'s `maxWidth` (WebKit drew nothing). Details: `web-platform-facts.md`.

### 2.15 Tools and etiquette (§6.15)
Every command an agent needs (dev server, build, type check, determinism check, guard, contract check) in one table, so no agent invents its own. One agent drives a browser at a time; heavy jobs under `nice -n 15`; browsers muted.

### 2.16 Known failures (§7)
Every pipeline failure and its fix: symptom, example run, cause, fix, date (`../game-journal/references/what-goes-where.md`).

## 3. Applying the contract inside an engine

| Stack | Where the rules live | Headless runs | Debug API |
|---|---|---|---|
| Own Canvas / PixiJS | `src/sim/` plain TS | Node directly (`sim_determinism.mjs`) | plain JS on `window` |
| Phaser 4 | `src/sim/` plain TS; scenes call `sim.step()` from a fixed-step accumulator and read `state()` | Node directly | set in the boot scene when the first interactive scene starts |
| Three.js / Babylon.js / PlayCanvas | plain TS module; the scene graph mirrors state | Node directly; physics engines only if they run in Node too (Rapier and Havok have WASM builds — check determinism claims per engine) | plain JS on `window` |
| Godot (web) | GDScript classes extending `RefCounted`, not `Node`; one `RandomNumberGenerator` with a seed; stepped from `_physics_process` at a fixed tick rate | `godot --headless --script res://tools/sim_runner.gd` (or a GUT test); not Node | `JavaScriptBridge` callbacks assigned to `window.__game` in web builds |
| Unity (web) | a C# assembly with no `UnityEngine` references; `System.Random(seed)` | edit-mode tests / batch mode; not Node | a `.jslib` plugin that defines `window.__game` and calls into C# with `SendMessage` |
| Construct 3 / GDevelop | event sheets; keep rules in one group/layout | not available — balance through browser runs or spreadsheet models | JS snippet or extension that sets `window.__game` |

Physics engines are rarely deterministic across machines or browsers. Keep outcome-deciding rules (damage, economy, win/lose) out of the physics step where bots must reproduce results, or accept and record that balancing happens in one environment.

## 4. Example (fictional): Fog Watch ownership table

Never copy example content into the user's documents.

| Path | Owner | May import | Notes |
|---|---|---|---|
| `game/src/core/` | architect (frozen during waves) | nothing | types, RNG, event names |
| `game/src/data/nights.ts` | the user's values; agent placeholders tagged | core | 6 nights, 8 waves each, a new wave every 30 s |
| `game/src/sim/` | sim agent | core, data | lamps, fog creatures, oil, beam |
| `game/src/view/` | render agent | core, sim (read-only), assets | map, towers, creatures, fog |
| `game/src/ui/` | UI agent | core, view | HUD, build menu, results |
| `game/src/audio/` | audio agent | core | per `game-audio` contract |
| `game/src/main.ts` | integrator | all | wiring, `window.__game` |
