# Worked example — Fog Watch, design/engine.md at the lock

Example (fictional). Open this to see what a finished, locked `design/engine.md` looks like. Fog Watch is the plugin's invented example game; never copy its content, numbers or decisions into the user's documents. Versions are the ones checked for this plugin in Dec 2026 — re-check live for a real project. Everything below the line is the file as it would sit in the user's project; `scripts/contract_check.py --stage lock` passes on it.

---

# Engine and architecture contract — Fog Watch

> Version: v1 · Status: locked (D-011) · Updated: 2026-02-10
> Owner: the `game-engine` skill. Read by every build, test, asset and audio agent before touching `game/`.
> Precedence: where this file and an older document disagree, follow the newest locked version of this file and say so. The newest active decision in `docs/DECISIONS.md` beats both.

## 1. Requirements from the Core Lock
<!-- engine:requirements -->

| Requirement | Value | Source |
|---|---|---|
| 2D / 3D | 2D | concept §3, D-006 |
| Camera | 3/4 top-down, fixed, whole map on one screen | concept §3, D-006 |
| Rendering approach | Painted map backgrounds; sprite characters, creatures and towers; code-drawn HUD, beam and fog effects | concept §3, D-006 |
| Asset method per class (summary) | design/asset-plan.md v1 (agreed; locks after this file) | D-010 |
| Input model | Touch and mouse, tap/click only; no keyboard or gamepad required | concept §3 |
| Device classes and windows | phone, tablet, laptop/desktop; landscape only; windows 667×375, 844×390, 1024×768, 1300×750, 1440×900, 1920×1080 | concept §3.3; design/viewports.json |
| Platforms and browsers | Chromium, Safari/WebKit incl. iOS, Firefox; mobile and desktop browsers | concept §1 |
| Weakest target device | A mid-range Android phone about four years old; an iPhone two generations back | kickoff |
| First-load size budget | 8 MB compressed | §6.13 |
| Physics | None (paths and ranges only) | concept §4 |
| Text weight | Short portrait scenes before and after each night; English only | story v1 |
| Save and progress | Local save after each night | concept §3 |
| Network | None | concept §2 |
| Hosting and distribution | itch.io HTML5 upload (iframe, no custom headers) | goal |
| The user's coding skill | None — the user edits nothing in code; Claude maintains the game after release | kickoff |
| Headless testing needed | Yes — bots by player profile balance 6 nights × 8 waves | concept §12 |
| Engine family named at the Core Lock | 2D web framework or own Canvas 2D + TypeScript | concept §3 |

## 2. Shortlist
<!-- engine:shortlist -->

Facts from `references/engine-matrix.md`, re-checked live on 2026-02-09 with the commands listed there.

| Candidate | Version (checked) | Fits because | Risks for this game | Sim headless in Node? | Download weight | Verdict |
|---|---|---|---|---|---|---|
| Phaser 4 + TypeScript | 4.3.0 | Loader, touch input, audio, scenes, tweens built in; many examples | v4 is new; v3 examples need checking | Yes, rules in a plain TS module | ≈ 1.5 MB min. JS before gzip | pilot |
| Own Canvas 2D + TypeScript | browser API | Zero runtime deps; Node renders review sheets | More code to write (loader, input, audio, UI) | Yes, natively | Code only | runner-up |
| PixiJS 8 + own game layer | 8.23.0 | Fast sprites and effects | We would build scenes, input and audio ourselves | Yes | ≈ 0.9 MB min. JS before tree-shaking | dropped — no need for its renderer at this sprite count |

## 3. AI game builder smoke test
<!-- engine:builder -->

n/a — the user did not want a builder (D-011, question 2).

| Builder (category or product) | Attempts | Settings recorded | Verdict | Stop rule triggered? |
|---|---|---|---|---|
| n/a | 0 | n/a | n/a | n/a |

## 4. Pilot
<!-- engine:pilot -->

| Item | Value |
|---|---|
| Question the pilot answers | Can night 1 (place lamps, fire the beam, 8 waves) run at 60 fps on desktop and ≥ 30 fps on the weakest phone, with the rules headless in Node? |
| Stack piloted | Phaser 4.3.0 + TypeScript + Vite |
| Time box | One working day of agent time — started 2026-02-09 09:30, stopped 2026-02-09 17:10 |
| Result | Played by the user: yes; the user's words: «the beam feels good, go» |
| Measurements | Gray-box bundle 0.6 MB gzip; desktop p90 frame 6 ms; weakest Android p90 21 ms; 200 headless nights in 14 s |
| Card | reviews/2026-02-09_engine-pilot.md |

## 5. Decision
<!-- engine:decision -->

- **Stack:** Phaser 4.3 (WebGL) + TypeScript strict + Vite; game rules in `game/src/sim/` as plain TypeScript; Phaser scenes read state only
- **Why:** built-in loader, touch input, audio and scenes save days for a user who will not code; rules stay headless for balance bots; the pilot met every budget on the weakest phone
- **Runner-up and switch trigger:** own Canvas 2D + TypeScript — switch if Phaser blocks a needed effect or the first load exceeds 8 MB with final art
- **Revisit when:** a 3D mode, a portal SDK or a second platform enters scope
- **Local file or hosted:** hosted static build (itch.io); dev server locally
- **Decision:** D-011 — the user's words: «Phaser it is, the rules separate like you said»

Runtime libraries and dev tools (facts only, no legal analysis):

| Name | Version | License | Ships with the game? | Size |
|---|---|---|---|---|
| phaser | 4.3.0 | MIT | yes | ≈ 1.5 MB min. JS |
| vite | 7.x | MIT | dev only | — |
| typescript | 5.x | Apache-2.0 | dev only | — |
| Nunito (font) | — | OFL-1.1 | yes | 2 × 40 KB woff2 |

## 6. Architecture contract
<!-- engine:contract -->

### 6.1 Stack and language rules
- TypeScript strict, erasable syntax only (no enum, namespace, parameter properties, decorators) so Node runs `src/sim` directly.
- `npx --no-install tsc --noEmit` with zero errors after every change.
- Banned in simulation and data code: `Math.random`, `Date.now`, `new Date`, `performance.now`, timers, DOM, canvas, audio, storage, network. Checked by `scripts/sim_guard.py`.

### 6.2 Folders and module ownership
<!-- engine:ownership -->

| Path | Owner | May import | Notes |
|---|---|---|---|
| game/src/core/ | architect (frozen during waves) | nothing | types, RNG, event names |
| game/src/data/nights.ts | the user's values; placeholders tagged | core | 6 nights, 8 waves each, a new wave every 30 s |
| game/src/data/towers.ts | the user's values; placeholders tagged | core | 3 tower types |
| game/src/sim/ | sim agent | core, data | lamps, fog creatures, oil, beam |
| game/src/scenes/ | render agent | core, sim (read-only), assets | Phaser scenes: map, towers, creatures, fog |
| game/src/ui/ | UI agent | core, scenes | HUD, build menu, results |
| game/src/audio/ | audio agent | core | per game-audio contract |
| game/src/main.ts | integrator | all | wiring, window.__game |

### 6.3 Dependency direction
<!-- engine:deps -->

```
core ← data ← sim
core ← assets ← scenes
sim, scenes, audio ← flow ← ui ← main
```
Simulation and data never import scenes, UI, audio, DOM or Phaser.

### 6.4 Coordinates, resolution and scale
- Logical resolution: 1280×720, letterboxed; origin top-left; y down.
- Device pixel ratio: canvas backing store = CSS size × DPR, capped at 2.
- Slow-moving layers (fog drift) are drawn at fractional coordinates.

### 6.5 Simulation contract
<!-- engine:sim -->

| Item | Value |
|---|---|
| Entry points | createSim({level, seed, bot}) → step(), command(cmd), drainEvents(), state(), run(maxMs) |
| Fixed step | 1/30 s; scenes interpolate between the last two states |
| Frame loop | accumulator; delta clamped to 250 ms; at most 5 steps per frame |
| Randomness | one seeded mulberry32 stream per system (spawns, creature jitter) |
| Bots | reference, lazy, novice, maximum, no-upgrades |
| Tuning values | difficultyFor(night) used by sim, bots and UI |
| Invented numbers | tagged `PLACEHOLDER: <why>` in data until approved |
| Headless command | node <game-engine>/scripts/sim_determinism.mjs --root . --sim game/src/sim/index.ts --seeds 1,2,3 --bots reference,lazy |

### 6.6 Frame pipeline (draw order)
1. map background (baked) 2. pads and lamps 3. creatures sorted by y 4. beam and dispel effects 5. fog layer 6. HUD 7. modals

### 6.7 Data files
<!-- engine:data -->

| File | Holds | Format | Validated by |
|---|---|---|---|
| game/src/data/nights.ts | 6 nights × 8 waves, spawn times | TS | npm run validate |
| game/src/data/towers.ts | 3 tower types, costs, ranges | TS | npm run validate |
| game/src/data/creatures.ts | fog creatures, health, speed, oil reward | TS | npm run validate |
| design/script/strings.csv → game/src/data/strings.ts | all player-facing text | CSV → generated module | game-writing strings_check.py |

### 6.8 Asset registry
<!-- engine:assets -->

- Stable ids: `avatar.maren`, `figure.pip`, `backdrop.harbor-night`, `tower.lamp-1`; never paths in game code.
- API: `load(id)`, `get(id)`, `preload(ids, 4000)`, `fallback(id)`; a missing file falls back to a code-drawn shape.
- Registry file: game/data/assets.json. Manifest and weight tracking: game-build (`../game-build/scripts/asset_manifest.py`). Size classes: portraits 768 px, map backgrounds 2560 px wide, tower and creature sprites at 2× their largest on-screen size.

### 6.9 Screens and flow
loading → title → harbor → scene → goal → night → result → harbor; ids: title, harbor, scene, goal, night, pause, result, settings, credits (as in `../game-ux-ui/references/fog-watch-example.md` §4)

### 6.10 Debug API and ready signal
<!-- engine:debug -->

```
window.__game = { ready, version, seed(n), goto(screenId, params?), state(), settings: { set(key, value) }, step(ms) }
document.documentElement.dataset.gameReady = "1"
```
- Text hook: `goto("scene", { line, placeholders })`, `state().line`, `state().textFit` (scene text is canvas-drawn).
- GPU hook: `gpuLost(reason)`, `state().gpu`; performance hooks: `state().perf`, settings `quality`.
- One build for test and release: `window.__game` only with `?test=1`; `data-game-ready` and `data-game-version` on `<html>` in every build.

### 6.11 Audio under automation
- `navigator.webdriver` → master gain 0, graph running; contract in `../game-audio/references/web-audio-integration.md`.

### 6.12 Save and storage keys
<!-- engine:storage -->

| Key | Holds | Format version | Since |
|---|---|---|---|
| fogwatch.save.v1 | nights won, best lamps left per night | 1 | v0.1 |
| fogwatch.settings.v1 | music, sfx, reduced motion | 1 | v0.1 |

### 6.13 Performance budget
<!-- engine:budget -->

| Metric | Budget | Device / condition | How measured |
|---|---|---|---|
| First load, compressed | 8 MB | phone on 4G | bundle report |
| Total download | 20 MB | all 6 nights | bundle report |
| Frame time p90 | 18 ms | desktop, night 6 wave 8 | perf probe |
| Frame time p90 | 33 ms | weakest Android | real device |
| Quality step-down | average frame > 22 ms for 2 s → fog layer at half resolution | all | in game |
| Texture memory | 96 MB | phone | bake report |
| Bake / load time | 2.5 s | phone, per night | loading screen timer |

### 6.14 Fonts and text
- Nunito (OFL) ships with the build, declared in `index.html`; loading waits up to 4 s.
- Squeezed canvas text uses `ctx.scale`.

### 6.15 Tools, commands and machine etiquette
| Task | Command |
|---|---|
| Dev server | npm run dev |
| Build static folder | npm run build → game/dist/ |
| Type check | npx --no-install tsc --noEmit |
| Determinism check | node <game-engine>/scripts/sim_determinism.mjs --root . --sim game/src/sim/index.ts |
| Banned-call guard | python3 <game-engine>/scripts/sim_guard.py --root . --path game/src/sim --path game/src/data |
| Contract check | python3 <game-engine>/scripts/contract_check.py --root . --stage lock |

One agent drives a browser at a time; heavy jobs under `nice -n 15`; browsers muted.

## 7. Known failures
<!-- engine:known-failures -->

| Symptom | Example run | Cause | Fix | Date |
|---|---|---|---|---|
| none yet | | | | |

## 8. Change notes
<!-- engine:changes -->

| Version | What changed | Why | Decision |
|---|---|---|---|
| v1 | First locked contract | Pilot passed; the user chose Phaser | D-011 |
