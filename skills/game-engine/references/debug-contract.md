# The debug contract — window.__game and the ready signal

Open this at step 7 (§6.10 of the contract) and whenever a test script cannot reach a screen. This skill defines the contract and keeps the one registry of optional hooks (§1.1); `game-build` implements it in the game; `game-testing`, `game-writing`, `game-ux-ui`, `game-audio`, `game-release` and `game-performance` rely on it and link here instead of restating it. The plugin's `fixture/` implements every member the browser scripts read (all but `state().choices`).

One build serves test and release: `window.__game` exists only when the page URL has `?test=1` (§3).

Why: tests that wait fixed delays are slow and flaky; tests that wait on state are fast and exact. A seeded `goto` makes every screen reachable in one call, so walkthroughs, text capture and smoke tests do not have to play the game to get there.

## 1. The API

```js
// installed only when new URLSearchParams(location.search).get("test") === "1" (§3)
window.__game = {
  ready: false,                 // true once the first interactive screen is shown
  version: "0.3.1+9f3c2a",      // build version or source fingerprint
  seed(n) {},                   // set the seed used by the next (or current) level
  goto(screenId, params) {},    // open a screen; returns a Promise resolving after it is drawn
  state() {},                   // a plain, JSON-serializable snapshot
  settings: { set(key, value) {} },
  step(ms) {},                  // optional: pause real time, advance exactly ms of fixed steps
};
document.documentElement.dataset.gameReady = "1";   // set together with ready = true, in every build
```

| Member | Required | Semantics |
|---|---|---|
| `ready` | yes | Becomes `true` after fonts, the first screen's assets and audio setup are done and the first interactive screen is on screen. Never `true` on the loading screen. |
| `data-game-ready="1"` on `<html>` | yes | Same moment as `ready`; lets scripts wait without evaluating JS. |
| `version` | yes | The build's version or fingerprint; `game-release` compares it with the deployed build. |
| `seed(n)` | yes | Deterministic: the same seed and the same commands reproduce a level. Restarts the current level if one is running. |
| `goto(screenId, params?)` | yes | Ids from the contract's §6.9. Params: the registry in §1.1. Throws (or rejects) on an unknown id — never silently stays put. Resolves after the screen has been drawn at least once; then `state().screen` equals the id passed (`viewport_walk.mjs` waits on exactly that). |
| `state()` | yes | At least `{ screen }`. Recommended: `seed`, `level`, `version`, a summary of the simulation (lives, resources, progress such as wave or distance, over, won), `settings`, `persistent`. Extensions: §1.1. Must be a JSON copy: changing it changes nothing. |
| `settings.set(key, value)` | yes | Keys at least `music` and `sfx` (0 mutes; scripts call both), plus `reducedMotion`; `quality` if the game has tiers. Persisted under the settings key. |
| `step(ms)` | optional | Pauses the real-time loop and advances whole fixed steps covering `ms`; returns `state()`. A `resume()` (optional) returns to real time. Lets tests reach "wave 5" without waiting. |
| `data-game-version` on `<html>` | yes | The same value as `version`, set in every build; the version source when the page is opened without `?test=1`. |
| `data-screen` on `<html>` | optional | The current screen id, for DOM-only checks. |

### 1.1 Registry of optional hooks (one table each, with owners)

Other skills define the fields of their hooks; this file lists them so a game, a fixture and every script agree. List the ones the game implements in §6.10 of `design/engine.md`. A script that needs a hook the game lacks reports "not measured: <hook> missing" and carries on.

`goto` params:

| Param | Meaning | Owner (defines) | Used by |
|---|---|---|---|
| `level` | level / night / chapter number or id | game-engine | all |
| `seed` | seed for that run | game-engine | walk, perf, balance |
| `wave` | start at wave N (real-time games) | game-engine | walk, perf |
| `line`, `placeholders` | text hook: open the screen with that string id fully shown (typewriter finished), placeholders replaced | game-writing | `capture_lines.mjs` |
| `bot` | a bot plays the level: a persona id the game exports (`personas`) or `"auto"` = the first exported persona; absent = nobody plays | game-performance, with names from game-testing's personas | `perf_probe.mjs` |

State and settings extensions:

| Member | Owner | Fields |
|---|---|---|
| `state().line`, `state().textFit` | game-writing | `{id, text}`; `[{container, lines, overflow}]` — `textFit` only for canvas text (the DOM cannot measure it); container names match `design/script/text-rules.json` |
| `state().ui` | game-ux-ui | `[{id, role, rank, text, x, y, w, h, slab}]` in CSS px — canvas-drawn UI with the same vocabulary as the `data-ui-*` attributes (`../game-ux-ui/templates/ui-spec.md` §5); optional `fontPx`, `shape`, `href`, `truncated`, `caseExempt` |
| `state().perf`, `__game.trace`, `settings.set("quality" \| "governor", …)` | game-performance | as in `../game-performance/references/debug-hooks.md` |
| `gpuLost(reason)`, `state().gpu` | game-performance (hook defined here) | `{lost, count, reason}`; the loss message carries `data-gfx-lost="1"` |
| `state().audio` | game-audio | `{state, muted, theme, source: "file" \| "synth" \| "none", played, dropped}` — tests read these instead of listening |
| `state().choices` (narrative games) | game-writing | `{node, options: [{id, text}], flags: {…}}` |

```js
await __game.goto(screenId, { line: "c1.03", placeholders: { keeper: "WWWWWWWWWWWWWWWWWWWW" } });  // text hook
await __game.goto("night", { level: 6, bot: "auto" });                                           // a bot plays night 6
__game.state().ui      // [{ id: "title.play", role: "button", rank: "primary", text: "Play", x: 300, y: 380, w: 200, h: 56, slab: true }]
__game.gpuLost("test") // exercises the loss message and resume path
```

### 1.2 Graphics loss

The game imports its copy from `game/src/vendor/gpu_watchdog.js` and passes `onLoss: (info) => gpuLost(info.reason)` — its own loss handler, the same function `__game.gpuLost` exposes under `?test=1`; never route it through `window.__game`, which does not exist in normal play, where the watchdog matters most. (The snippet ships inside the game, the one exception to "scripts stay in the plugin"; copy it from `../game-performance/scripts/gpu_watchdog.js` and note the plugin version.)

On a graphics loss the game stops its loop and audio, shows a short message with one action, and returns the player to the start of the current level (or the hub) — never a silent reload. WebKit fires no `contextlost` for 2D canvases (as of Dec 2026), so detection there needs the watchdog; Chromium and Firefox fire `contextlost`, which the game handles the same way. The hook works with or without `?test=1`; only the `__game.gpuLost` entry point for tests needs it.

## 2. Mute under automation

When `navigator.webdriver` is true, the game sets its master gain to 0 before the destination and keeps the graph running. Chromium scripts also pass `--mute-audio`; WebKit has no such flag, so the game must do it itself. Every browser script in the plugin relies on this.

## 3. One build: the debug API appears only with `?test=1`

- Every build — dev, test and release — contains the debug API code. `window.__game` is installed only when the page URL has the query parameter `test=1` (`new URLSearchParams(location.search).get("test") === "1"`). Without it nothing is exposed and no cheat is reachable. There is no other switch (no build flag, no webdriver detection).
- `data-game-ready="1"` and `data-game-version` on `<html>` are set in every build, with or without `test=1`.
- Mute under automation (`navigator.webdriver`, §2) is unchanged and independent of `test=1`.
- Why one build: the release gate walks and smokes the byte-identical build it deploys. With a separate test build the gate would check bytes that never ship; with no API in release, every `goto` step of the gate would fail. `game-release`'s production smoke opens the URL without the parameter and fails if `window.__game` is defined.

## 4. How the plugin's scripts use it

Every script below that needs `window.__game` appends `test=1` to the URL itself (`--test-param k=v` changes it, `--no-test-param` opens the URL as given) and prints the URL it opened. Open the game by hand with `?test=1` only when you need `__game`.

| Script (owner) | Uses |
|---|---|
| `scripts/sim_determinism.mjs` (game-engine) | Not the browser API: the headless `createSim(...).run()` |
| `../game-writing/scripts/capture_lines.mjs` (game-writing) | `ready`, `settings.set("music"/"sfx", 0)`, `goto(screen, {line, placeholders})`, `state().line`, `state().textFit` |
| `../game-testing/scripts/viewport_walk.mjs` (game-testing) | `ready`, `goto` with params per step, `state().screen`, `step` |
| `../game-ux-ui/scripts/ui_probe.mjs` (game-ux-ui) | `ready`, `goto` with params per screen, `settings.set` to mute, `state().ui` |
| `../game-testing/scripts/balance_sim.mjs` (game-testing) | headless `createSim` with bots and target bands |
| `../game-release/scripts/smoke.mjs` (game-release) | ready signal, `version`, console errors; `--prod`: `window.__game` absent without `?test=1` |
| `../game-performance/scripts/perf_probe.mjs`, `gpu_watchdog.js` (game-performance) | `goto("level", {level, bot})`, `state().perf`, `settings.set("quality")`, `gpuLost(reason)`, `state().gpu` |

Every script degrades gracefully without `__game` (URL-only steps, fewer checks) and says so in its report.

Input the scripts send: `click` and `drag` steps (walk and smoke share one `drag` spec) arrive as real touch events in Chromium touch windows and as mouse events elsewhere, WebKit touch windows included. Handle taps and drags with Pointer Events (`pointerdown`, `pointermove`, `pointerup`), which fire for mouse, pen and touch alike: a touch-only handler fails the tests in desktop and WebKit windows, a mouse-only handler fails real phones. `step(ms)` pauses the real-time loop until `resume()`; a walk that used `step` calls `resume` before any real-time wait.

## 5. Bridges for engines without plain JavaScript

Sketches — check the engine's current docs before relying on them. Every bridge reads the same `test` query parameter (§3) and sets `data-game-ready` / `data-game-version` regardless.

**Phaser / PixiJS / own code** — in the boot code, `if (new URLSearchParams(location.search).get("test") === "1") window.__game = api;`; set `ready` in the first interactive scene's `create()`.

**Godot 4 web export** (GDScript, `JavaScriptBridge` exists only in web builds):
```gdscript
var _cb_goto  # keep references, or the callbacks are freed
func _ready():
    if not OS.has_feature("web"): return
    if str(JavaScriptBridge.eval("new URLSearchParams(location.search).get('test')")) != "1": return
    var win = JavaScriptBridge.get_interface("window")
    JavaScriptBridge.eval("window.__game = { ready: false, version: '%s', settings: {} };" % ProjectSettings.get_setting("application/config/version"))
    _cb_goto = JavaScriptBridge.create_callback(_js_goto)
    win.__game.goto = _cb_goto      # receives args as an array
func _js_goto(args):
    get_tree().change_scene_to_file("res://screens/%s.tscn" % str(args[0]))
```
`goto` from Godot cannot return a Promise directly; resolve readiness through `state().screen` and `data-game-ready`, which the scripts already poll.

**Unity web** — a `.jslib` plugin defines `window.__game` (only under `?test=1`) and forwards calls with `SendMessage("DebugBridge", "Goto", json)`; C# writes state back by calling a jslib function that stores a JSON string the `state()` getter parses.

**Construct 3 / GDevelop** — a JavaScript block or extension on the first layout assigns `window.__game` under `?test=1` and sets `data-game-ready` always.

## 6. Acceptance (step 8 of the skill, and every build)

- [ ] `ready` and `data-game-ready="1"` appear only on an interactive screen.
- [ ] Without `?test=1`, `window.__game` is undefined; with it, the full API is there; `data-game-ready` and `data-game-version` are set either way.
- [ ] `goto` reaches every screen id in §6.9 and rejects an unknown id.
- [ ] `seed(n)` + the same commands reproduce a level (compare `state()` after `step`).
- [ ] `settings.set("music", 0)` and `("sfx", 0)` silence the game; under webdriver it is silent anyway.
- [ ] `state()` is JSON-serializable and a copy.
- [ ] Every hook from §1.1 that a skill on this project will use is present (text hook, `state().ui`, performance and GPU hooks, `state().audio`, `bot`).
