# Engine and architecture contract — {{Game title}}

> Version: v{{N}} · Status: {{draft | locked (D-nnn)}} · Updated: {{YYYY-MM-DD}}
> Owner: the `game-engine` skill. Read by every build, test, asset and audio agent before touching `game/`.
> Precedence: where this file and an older document disagree, follow the newest locked version of this file and say so. The newest active decision in `docs/DECISIONS.md` beats both.
> Keep the `<!-- engine:… -->` anchors and the table columns in order: `scripts/contract_check.py` reads them. Headings and labels may be translated.
> Fill every `{{…}}`. Write "n/a — {{reason}}" where a row does not apply. Example lines in comments are from the fictional Fog Watch example: never copy them.

## 1. Requirements from the Core Lock
<!-- engine:requirements -->

| Requirement | Value | Source |
|---|---|---|
| 2D / 3D | {{2D / 3D / 2.5D}} | {{concept §3, D-nnn}} |
| Camera | {{side / top-down / 3/4 top-down / isometric / follow / orbit}} | {{…}} |
| Rendering approach | {{what code draws, what ships as sprites or images, what is 3D}} | {{…}} |
| Asset method per class (summary) | {{link design/asset-plan.md; tentative or locked}} | {{…}} |
| Input model | {{touch / mouse / keyboard / gamepad; required vs optional}} | {{…}} |
| Device classes and windows | {{classes and orientation from concept §3.3; windows = rows of design/viewports.json, smallest first}} | {{…}} |
| Platforms and browsers | {{Chromium, Safari/WebKit (iOS), Firefox; desktop and phone}} | {{…}} |
| Weakest target device | {{e.g. a mid-range Android phone from ~4 years ago}} | {{…}} |
| First-load size budget | {{MB compressed}} | {{§6.13}} |
| Physics | {{none / simple overlap / rigid bodies / platformer controller}} | {{…}} |
| Text weight | {{little UI text / dialogue-heavy / many languages}} | {{…}} |
| Save and progress | {{none / local save / account}} | {{…}} |
| Network | {{none / leaderboard / multiplayer}} | {{…}} |
| Hosting and distribution | {{itch.io / static host / portal SDK / opened from a local file}} | {{…}} |
| The user's coding skill | {{none / some scripting / developer}} — who maintains the game after release: {{…}} | {{kickoff answer}} |
| Headless testing needed | {{yes — bots balance the game / smoke only}} | {{…}} |
| Engine family named at the Core Lock | {{tentative family}} | {{concept §3}} |

<!-- Example (fictional): | Device classes and windows | phone, tablet, laptop/desktop; landscape only; windows 667×375 … 1920×1080 (design/viewports.json) | concept §3.3, D-006 | -->

## 2. Shortlist
<!-- engine:shortlist -->

Facts from `references/engine-matrix.md`, re-checked live on {{YYYY-MM-DD}} with the commands listed there.

| Candidate | Version (checked) | Fits because | Risks for this game | Sim headless in Node? | Download weight | Verdict |
|---|---|---|---|---|---|---|
| {{candidate 1}} | {{x.y.z (date)}} | {{…}} | {{…}} | {{yes / only if the sim is plain code / no}} | {{MB}} | {{pilot / runner-up / dropped}} |
| {{candidate 2}} | {{…}} | {{…}} | {{…}} | {{…}} | {{…}} | {{…}} |
| {{candidate 3}} | {{…}} | {{…}} | {{…}} | {{…}} | {{…}} | {{…}} |

## 3. AI game builder smoke test
<!-- engine:builder -->

{{n/a — no builder considered | link to reviews/YYYY-MM-DD_builder-smoke-*.md}}

| Builder (category or product) | Attempts | Settings recorded | Verdict | Stop rule triggered? |
|---|---|---|---|---|
| {{…}} | {{1–2}} | {{yes}} | {{right dimension and genre? yes/no}} | {{yes/no}} |

## 4. Pilot
<!-- engine:pilot -->

| Item | Value |
|---|---|
| Question the pilot answers | {{e.g. "Can we place, upgrade and fight one wave at 60 fps on the weakest phone, with the sim running headless?"}} |
| Stack piloted | {{…}} |
| Time box | {{e.g. one working day of agent time}} — started {{YYYY-MM-DD HH:MM}}, stopped {{…}} |
| Result | {{played by the user? yes/no; their words: «…»}} |
| Measurements | {{bundle MB, p90 frame ms on desktop and phone, headless runs per second}} |
| Card | {{reviews/YYYY-MM-DD_engine-pilot.md}} |

## 5. Decision
<!-- engine:decision -->

- **Stack:** {{engine or framework + version, language, bundler, renderer (Canvas 2D / WebGL / WebGPU)}}
- **Why:** {{three lines tied to the requirements}}
- **Runner-up and switch trigger:** {{candidate}} — switch if {{measurable trigger}}
- **Revisit when:** {{e.g. 3D enters scope, a portal SDK is required, budget missed twice}}
- **Local file or hosted:** {{hosted static build / must open from file:// (accept the limits in references/web-platform-facts.md)}}
- **Decision:** {{D-nnn}} — the user's words: «{{verbatim}}»

Runtime libraries and dev tools (facts only, no legal analysis):

| Name | Version | License | Ships with the game? | Size |
|---|---|---|---|---|
| {{…}} | {{…}} | {{MIT / Apache-2.0 / OFL / proprietary}} | {{yes / dev only}} | {{…}} |

## 6. Architecture contract
<!-- engine:contract -->

### 6.1 Stack and language rules
- {{language and strictness, e.g. TypeScript strict, erasable syntax only (no enum, namespace, parameter properties, decorators) so Node runs the files directly}}
- {{type check command and "zero errors after every change"}}
- Banned in simulation and data code: `Math.random`, `Date.now`, `new Date`, `performance.now`, timers, DOM, canvas, audio, storage, network. Checked by `scripts/sim_guard.py`.

### 6.2 Folders and module ownership
<!-- engine:ownership -->

One owner per file or folder before any parallel work. Cross-module requests go to `game/notes/<module>.md`; the integrator merges and runs all checks at the end of every wave. Core files are frozen while a wave runs.

| Path | Owner | May import | Notes |
|---|---|---|---|
| {{game/src/core/}} | {{architect (frozen during waves)}} | {{nothing}} | {{types, constants, RNG, events}} |
| {{game/src/sim/}} | {{sim agent}} | {{core, data}} | {{pure; headless}} |
| {{game/src/data/}} | {{design data (user-approved values)}} | {{core}} | {{levels, waves, units, strings}} |
| {{game/src/view/}} | {{render agent}} | {{core, sim (read-only), assets}} | {{draws state, never changes it}} |
| {{game/src/ui/}} | {{UI agent}} | {{core, view}} | {{screens, HUD, menus}} |
| {{game/src/audio/}} | {{audio agent}} | {{core}} | {{contract: game-audio's web-audio-integration}} |
| {{game/src/main.ts}} | {{integrator}} | {{everything}} | {{wires modules, debug API}} |

<!-- Example (fictional): | game/src/sim/waves.ts | sim agent | core, data | wave clock: a new wave every 30 s, 8 waves per night | -->

### 6.3 Dependency direction
<!-- engine:deps -->

```
{{core ← data ← sim
core ← assets ← view
sim, view, audio ← game (screens, flow) ← ui ← main}}
```
Simulation and data never import view, UI, audio, DOM or the engine's scene graph.

### 6.4 Coordinates, resolution and scale
- Logical resolution: {{e.g. 1280×720 world units, letterboxed}}; origin {{top-left}}; y {{down}}.
- Device pixel ratio: canvas backing store = CSS size × DPR, capped at {{2}}.
- Slow-moving layers are drawn at fractional coordinates (no rounding) so drift stays smooth — except pixel art: the camera and every layer snap to whole logical pixels (parallax: round after multiplying by its factor).
- {{n/a — not pixel art | Pixel art: one logical resolution (e.g. 320×180 or 640×360), integer scaling only (letterbox the remainder), `image-rendering: pixelated` on the canvas, `ctx.imageSmoothingEnabled = false`, bitmap or pixel fonts at whole multiples, UI sizes in whole logical pixels; fractional device pixel ratios (1.25, 1.5) round the scale down.}}

### 6.5 Simulation contract
<!-- engine:sim -->

A seeded fixed-step simulation with bots is required only when the genre pack says balance matters (real-time, tower defense, roguelite, arcade, puzzle with fail states). Otherwise the contract is deterministic state plus a scripted smoke: fill the rows that apply and write "n/a — {{reason}}" in the others (Fixed step, Frame loop and Bots for a narrative game).

| Item | Value |
|---|---|
| Entry points | {{createSim({level, seed, bot}) → step(), command(cmd), drainEvents(), state(), run(maxMs) → {won, livesLeft, timeMs} · narrative: story state {node, flags} + the strings graph (`strings_check.py export --format graph`) · puzzle: board state + solver if any · card / turn-based: commands and events, `step(ms)` optional, time = turns × seconds per turn}} |
| Fixed step | {{1/30 s (tower defense default) / 1/60 s (fast action)}}; render interpolates between the last two states |
| Frame loop | accumulator; real delta clamped to {{250}} ms; at most {{5}} steps per frame |
| Randomness | one seeded PRNG ({{mulberry32 / sfc32}}) passed in; never `Math.random` |
| Bots | {{names and what each does, e.g. greedy, lazy, novice, reference}} |
| Tuning values | read through one resolver ({{e.g. difficultyFor(mode, level)}}) by sim, bots and UI |
| Invented numbers | tagged `PLACEHOLDER: <why>` in data until the user approves them |
| Headless command | {{node <game-engine>/scripts/sim_determinism.mjs --root . --sim game/src/sim/index.js --seeds 1,2,3 --bots greedy,lazy · or n/a — scripted smoke only}} |

### 6.6 Frame pipeline (draw order)
{{1. background (baked) 2. map and pads 3. units sorted by y 4. projectiles and effects 5. HUD 6. overlays and modals}}

### 6.7 Data files
<!-- engine:data -->

| File | Holds | Format | Validated by |
|---|---|---|---|
| {{game/src/data/levels.*}} | {{maps, paths, pads}} | {{JSON / TS}} | {{validator command}} |
| {{game/src/data/waves.*}} | {{wave composition and timing}} | {{…}} | {{…}} |
| {{game/src/data/units.*}} | {{towers, enemies, costs}} | {{…}} | {{…}} |
| {{design/script/strings.csv → game strings}} | {{all player-facing text}} | {{CSV → generated module}} | {{game-writing strings_check.py}} |

### 6.8 Asset registry
<!-- engine:assets -->

- Every shipped image, sprite sheet, video and sound is loaded by a stable id (`{{avatar.maren, figure.pip, backdrop.harbor-night}}`), never by a path written in game code.
- API: `{{load(id) / get(id) / preload(ids, timeoutMs) / fallback(id)}}`. A missing or late asset falls back to code-drawn art or silence; the game never stalls on art.
- Registry file: {{game/data/assets.json (game-build's default)}}. Manifest and weight tracking: `game-build` (`../game-build/scripts/asset_manifest.py`). Size classes: {{portraits 768 px, figures ~1800 px tall, backgrounds 2560 px — adjust to the largest on-screen size}}.

### 6.9 Screens and flow
{{loading → title → map → level → result → … ; ids used by goto(): title, map, level, result, dialogue, settings, credits}}

### 6.10 Debug API and ready signal
<!-- engine:debug -->

One build for test and release; the page installs this only when its URL has `?test=1` (full text and the hook registry: `game-engine`'s `references/debug-contract.md`):
```
window.__game = { ready, version, seed(n), goto(screenId, params?), state(), settings: { set(key, value) }, step?(ms) }
document.documentElement.dataset.gameReady = "1"   // when the first interactive screen is shown, in every build
```
- Optional text hook: `goto(screenId, { line, placeholders })` shows that line fully; `state().line = { id, text }`, `state().textFit = [{ container, lines, overflow }]` for canvas text.
- Optional GPU hook: `gpuLost(reason)` → `state().gpu = { lost, count, reason }`; the loss message carries `data-gfx-lost="1"`.
- Optional performance hooks (fields owned by `game-performance`): `state().perf = { enemies, tier, bakedMB, loading }`, `trace` (under `?test=1`), settings `quality` (and `governor`).
- Optional `goto` param `bot` (persona id or `"auto"`), `state().ui` for canvas UI (`game-ux-ui`), `state().audio` (`game-audio`): {{which ones this game implements}}.
- Without `?test=1`: no `window.__game`; `data-game-ready` and `data-game-version` stay on `<html>` (the production smoke checks both).

### 6.11 Audio under automation
- When `navigator.webdriver` is true the master gain is 0 before the destination; the audio graph still runs so tests cover it. Contract: `../game-audio/references/web-audio-integration.md`.

### 6.12 Save and storage keys
<!-- engine:storage -->

Keys are never renamed, even when the game is renamed: a renamed key wipes every player's progress.

| Key | Holds | Format version | Since |
|---|---|---|---|
| {{gameid.save.v1}} | {{progress}} | {{1}} | {{v0.1}} |
| {{gameid.settings.v1}} | {{volumes, reduced motion, language}} | {{1}} | {{v0.1}} |

On a parse failure the raw text is copied to `<key>.bak` and the game starts fresh; without storage the game plays session-only and says so once.

### 6.13 Performance budget
<!-- engine:budget -->

`game-performance` measures against these numbers (visible GPU browser, AC power, no screenshots while timing).

| Metric | Budget | Device / condition | How measured |
|---|---|---|---|
| First load, compressed | {{8}} MB | {{phone on 4G}} | {{bundle report}} |
| Total download | {{25}} MB | {{all assets}} | {{bundle report}} |
| Frame time p90 | {{about 18 ms (desktop; see `../game-performance/references/budgets.md`)}} | {{desktop, worst-case moment (busiest wave, boss, crowded screen)}} | {{perf probe}} |
| Frame time p90 | {{33}} ms | {{weakest target phone}} | {{real device}} |
| Quality step-down | {{average frame > 22 ms for 2 s → lower effects tier}} | {{all}} | {{in game}} |
| Texture memory | {{96}} MB | {{phone}} | {{bake report}} |
| Bake / load time | {{2.5}} s | {{phone, per level}} | {{loading screen timer}} |

### 6.14 Fonts and text
- Font files ship with the build ({{names, license}}), declared in `index.html`; the loading screen waits up to {{4}} s for them; no text is drawn in a stand-in face.
- Squeezed canvas text uses `ctx.scale`, not the `maxWidth` argument of `fillText` (WebKit draws nothing in some cases).

### 6.15 Tools, commands and machine etiquette
| Task | Command |
|---|---|
| Dev server | {{npm run dev}} |
| Build static folder | {{npm run build → dist/}} |
| Type check | {{npx --no-install tsc --noEmit}} |
| Determinism check | {{node <game-engine>/scripts/sim_determinism.mjs --root . --sim …}} |
| Banned-call guard | {{python3 <game-engine>/scripts/sim_guard.py --root . --path game/src/sim --path game/src/data}} |
| Contract check | {{python3 <game-engine>/scripts/contract_check.py --root . --stage lock}} |

One agent drives a browser at a time; heavy jobs run under `nice -n 15`; every browser is muted (`../game-studio/references/agents-and-budget.md`).

## 7. Known failures
<!-- engine:known-failures -->

| Symptom | Example run | Cause | Fix | Date |
|---|---|---|---|---|
| {{none yet}} | | | | |

## 8. Change notes
<!-- engine:changes -->

| Version | What changed | Why | Decision |
|---|---|---|---|
| v1 | {{first locked contract}} | {{…}} | {{D-nnn}} |
