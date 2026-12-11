# Debug hooks the performance scripts read

The debug contract and its registry of optional hooks are owned by `game-engine`: `../../game-engine/references/debug-contract.md` (implemented in `../../game-engine/fixture/` and by `game-build` in the game). `window.__game` is installed only when the URL has `?test=1`; `perf_probe.mjs` adds the parameter itself. This file keeps the field details of the performance hooks; the list lives in the contract.

This skill adds **optional** extensions. Every script degrades gracefully when one is missing (the report says what it could not see).

## 1. `state().perf`

```js
state().perf = {
  enemies: 42,            // entities alive now (enemies, bullets — whatever the cap counts)
  tier: "high",           // current quality tier (string)
  bakedMB: 61.3,          // the game's own sum of baked canvases: Σ width × height × 4 / 1e6
  audioMB: 18.2,          // decoded audio held now (optional)
  loading: { pct: 64, step: "bake:tower-lantern" } // while a loader runs; null when done
}
```
- `loading.pct` only grows and ends at 100; `null` (or absent) when the level is live.
- `perf_probe.mjs` samples it every 250 ms (50 ms while loading) inside the page.
- Keep `state()` cheap: it is called often. Compute `bakedMB` incrementally when caches change.

## 2. `window.__game.trace`

`{ spans(): Array<[startMs, durMs, name]>, clear() }` in `performance.now()` time, dev builds only (`tracing.md`). An array is accepted too. The probe reads it once at the end of the run.

## 3. Settings keys

| Key | Values | Used by |
|---|---|---|
| `music`, `sfx` | 0–1 | every browser script mutes with 0 |
| `quality` | tier name, or `"auto"` | pin the tier for screenshot runs and comparisons |
| `governor` | `true` / `false` (optional) | disable adaptive quality for A/B comparisons |

## 4. `?perf=1` (optional, for the user's own browser and real phones)

When the URL has `?perf=1`, the game keeps a frame-time ring buffer and shows a small corner overlay (fps, p95, longest frame of the last 10 s, tier, enemies) plus a "copy summary" button that copies a JSON line with the same fields as the probe's windows, the user agent and the refresh rate. This lets the user measure on a real device and paste the result into chat. The overlay must not be in production builds unless the user wants it; it must not take screenshots or read pixels.

## 5. Graphics-loss hooks (the contract's optional GPU hook)

`game-engine` defines them (`../../game-engine/references/debug-contract.md` §1.2):
- `window.__game.gpuLost(reason)` (under `?test=1`) — exposes the game's own loss handler: stops the loop and audio, blocks input, shows the message. Tests call it to exercise the message and resume path in browsers where the GPU process cannot be killed.
- `state().gpu = { lost, count, reason }` — `perf_probe.mjs` reports a loss during a run as an error.
- The message overlay built by `showLossMessage()` carries `data-gfx-lost="1"`, so tests can assert it. Its Reload button takes focus but ignores Space and Enter for 1 s after the message appears (`keyGuardMs`), so a key pressed out of game habit does not reload before the player reads the message.

## 6. Notes for `game-engine` and `game-testing`

- The hook registry in `../../game-engine/references/debug-contract.md` §1.1 lists `state().perf` (with `loading`), `trace` and the `quality` and `governor` settings as optional hooks owned by this skill; the game names the ones it implements in `design/engine.md` §6.10. Without them the probe still measures frames; it cannot see the loader, entities, tiers, memory or causes.
- `perf_probe.mjs` never calls `step()`: timing needs real time.
- Who wires `gpu_watchdog.js`: the game imports its copy from `game/src/vendor/gpu_watchdog.js` and passes `onLoss: (info) => gpuLost(info.reason)` — its own loss handler, the same function `__game.gpuLost` exposes under `?test=1`; never route it through `window.__game`, which does not exist in normal play, where the watchdog matters most.
- `game-testing`'s `viewport_walk.mjs` takes screenshots: it may pin `settings.set("quality", …)` but must never be used for timing.
