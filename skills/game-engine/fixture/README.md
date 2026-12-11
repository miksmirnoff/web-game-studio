# Fixture — the reference micro-game of web-game-studio

A tiny, dependency-free tower-defense level ("Fixture Watch": fog wisps walk a path, lamps on stone pads dispel them; three waves, a new wave every 30 s). Two jobs: **teach the architecture contract** of `design/engine.md` in about 360 lines, and **be the target** the plugin's headless and browser scripts are tested against before they touch a real game. Copy the ideas, not the files.

| File | Shows |
|---|---|
| `sim.js` | Pure rules: seeded PRNG, fixed step 1/30 s, commands, events, `state()` copies, bots `greedy` and `lazy`, `createSim({level, seed, bot}).run()` → `{won, livesLeft, livesMax, timeMs}`; no DOM, clock or `Math.random`; classic script, `require` and `import { createSim }` all work |
| `game.js` | View and shell: screens, loading with real progress, asset registry with code fallback, accumulator loop (250 ms clamp), interpolation, input, storage keys in try/catch, synth audio muted under `navigator.webdriver`, graphics-loss handler, `window.__game` only under `?test=1`, a HUD in the bottom strip reported through `state().ui` |
| `index.html` | Classic scripts, no build step; `data-game-ready`, `data-game-version`, `data-screen`, `data-gfx-lost` on `<html>` |

## Run it

The fixture is a tap game (`touch-action: manipulation` on the page): drag steps fail on touch windows by design — use them on mouse windows or mark them `mouseOnly` (see `game-testing`).

- Browser: `python3 -m http.server 8000` inside `fixture/`, open `http://localhost:8000/?test=1` (the debug API exists only with `?test=1`; without it the page behaves like a release build: `data-game-ready` and `data-game-version` are set, `window.__game` is undefined). Tap to start, tap stone pads to place lamps (30 oil). `?bot=greedy`, `?bot=lazy` or `?bot=auto` (the first persona, greedy) plays by itself, with or without `test=1`.
- Headless, from the skill's base directory: `node scripts/sim_determinism.mjs --root fixture --sim sim.js --seeds 1,2,3 --bots greedy,lazy --expect greedy=win,lazy=lose` — greedy wins with 8–10 lives left, lazy loses, every repeat identical. `game-testing`'s `balance_sim.mjs check-adapter --sim sim.js` accepts it as an adapter.
- Guard: `python3 scripts/sim_guard.py --root fixture --path sim.js` → 0 hits (on `game.js` it lists what view code may use).

## The debug contract, as implemented

With `?test=1` in the URL (the plugin's browser scripts append it themselves):

```js
window.__game.ready; document.documentElement.dataset.gameReady === "1"   // title screen is interactive
window.__game.version                                    // "fixture-0.1.0"
await __game.goto("level", { level: 1, seed: 3 })        // resolves with state() once drawn; unknown ids throw
await __game.goto("level", { level: 1, bot: "auto" })    // a bot plays: "greedy", "lazy" or "auto" (= greedy); absent = nobody
await __game.goto("level", { level: 1, wave: 2 })        // start at wave 2 (simulated forward, no waiting)
await __game.goto("c0", { line: "d.01", placeholders: { keeper: "WWWWWWWWWWWWWWWWWWWW" } })   // text hook
__game.state()   // { screen, seed, level, version, sim, bot, line, textFit, ui, gpu, settings, persistent, perf, audio }
__game.seed(7)                                           // restarts a running level with seed 7
__game.settings.set("sfx", 0)                            // also music, reducedMotion, quality; key fixture.settings.v1
__game.step(5000)                                        // pauses real time, advances exactly 5 s; resume() undoes
__game.gpuLost("test")                                  // the GPU hook: message, restart; state().gpu = { lost, count, reason }
__game.trace.spans()                                     // [[start, ms, "draw"], …] for frame attribution (game-performance)
```

Screens: `title`, `level`, `result`, `dialogue` (`gfx-lost` while recovering). Any screen id with `{ line }` shows that string from `STRINGS` in the dialogue box and `state().screen` reports that id; `state().textFit = [{ container: "cutscene", lines, overflow }]` because canvas text cannot be measured from the DOM. `state().perf = { enemies, tier, bakedMB, loading: { pct, step } | null }` follows `game-performance`'s debug hooks. `state().ui` lists the title's heading and button and the HUD's three status counters (Lives, Oil, Wave) in CSS px, the canvas equivalent of `data-ui-*` that `game-ux-ui`'s `ui_probe.mjs` reads. All hooks: `references/debug-contract.md` §1.1 (paths in this file are relative to the skill folder).

## Graphics loss

Without extras, `contextlost` (Chromium, Firefox) or `gpuLost()` shows a canvas message; a tap re-bakes the textures and restarts the level. Add `?watchdog=<path to gpu_watchdog.js, relative to the page>` (owned by `game-performance`; resolved against the page URL, so `src/vendor/gpu_watchdog.js` works without `./`; e.g. serve the `skills/` folder and open `game-engine/fixture/?test=1&watchdog=../../game-performance/scripts/gpu_watchdog.js`) to wire its WebKit sentinel, help message (with the repeat note on a second loss) and reload-and-resume instead.

## Scripts that target it

| Script (owner) | Reads |
|---|---|
| `scripts/sim_determinism.mjs` (game-engine) | `createSim().run()`, `state()` |
| `../game-testing/scripts/balance_sim.mjs`, `viewport_walk.mjs` (game-testing) | `createSim`, `personas`, `levels`; `ready`, `goto` with params, `state()`, `step`, `settings.set` |
| `../game-writing/scripts/capture_lines.mjs` (game-writing) | `goto(screen, {line, placeholders})`, `state().line`, `state().textFit` |
| `../game-ux-ui/scripts/ui_probe.mjs` (game-ux-ui) | `goto` per screen, `settings.set`, `state().ui` |
| `../game-release/scripts/smoke.mjs` (game-release) | ready signal, `version`, console errors; `--prod`: no `window.__game` without `?test=1` |
| `../game-performance/scripts/perf_probe.mjs` (game-performance) | `goto("level", {level, bot})`, `state().perf`, `state().gpu`, `settings.set("quality")` |

Under automation the master gain is 0 (WebKit has no `--mute-audio`); `state().audio.played` still counts. Limits on purpose: one level, one tower type, no upgrades, no art files, no fonts, no build step. Storage keys never get renamed.
