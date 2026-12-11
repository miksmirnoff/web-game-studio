# WebKit/Safari graphics loss — detect, tell the player, resume

Open when Safari or an iPhone shows a black field, blank icons or a frozen picture, when a WebKit-only canvas exception appears ("Unable to get image data from canvas", "The object is in an invalid state"), and before the first public release of any canvas-heavy game.

## 1. Facts (as of Dec 2026 — verify live)

| Fact | Confidence |
|---|---|
| In WebKit all 2D canvases are drawn in a separate GPU process (`com.apple.WebKit.GPU`). When the system kills it, every canvas goes blank (pixels read back as 0,0,0,0) — normal and `willReadFrequently` canvases alike. | high (reproduced in Playwright WebKit) |
| WebKit fires no `contextlost` / `contextrestored` for 2D canvases: `'oncontextlost' in HTMLCanvasElement.prototype` is false, `isContextLost` is undefined, the console stays empty, game logic keeps running. caniuse lists no Safari or iOS Safari version with the event (checked Dec 2026); Chrome/Edge 99+ and Firefox 125+ have it. | high |
| `getImageData` may throw during or after the loss. | high |
| After loss, only canvases whose size changes (e.g. on rotation) come back; everything else stays blank until reload. | high |
| Affects Safari on iPhone, iPad and Mac and almost every browser on iPhone (they use WebKit). More likely on older, low-memory devices with many tabs or heavy apps open. | medium |
| Real-device frequency is unknown. In the source project it appeared in about 1 of 3–4 automated WebKit runs and was never observed on a real iPhone. | — |

The source project's reproduction: killing the GPU process mid-battle left 35 of 37 HUD icons blank and a black battlefield until reload.

## 2. Brief the user in player terms first

Use `../templates/platform-issue.md`. The user decides whether a fix is worth it by player impact, not stack traces: who is affected, when, how often (unknown — and how to learn: an optional `gfx_lost` analytics event, `game-goal-metrics`), what the player sees, a 10-minute check on the oldest device, the options and their cost. A check on the user's new iPhone says nothing about older models.

## 3. Detection with `gpu_watchdog.js`

Copy `<skill-base>/scripts/gpu_watchdog.js` into the game (e.g. `game/src/vendor/gpu_watchdog.js`) with a comment naming the plugin version; it is runtime code that ships with the game.

- **Where it runs**: only where `'oncontextlost'` is absent (WebKit). In Chromium and Firefox per-second readbacks would move canvases off the GPU and log "multiple readback" warnings; there, call `wd.watchCanvas(canvas)` for each main canvas and handle `contextlost` the same way.
- **Sentinel**: a 64 × 64 canvas painted opaque white once; one pixel read about once per second at the start of a frame, and on the first frame after the tab becomes visible.
- **Loss rule**: alpha ≠ 255, or two refused reads in a row. One refusal alone is not a loss.
- **Cost**: over 240 reads, median 0 ms, p95 1 ms, max 2 ms. Detection to message took 0.24–1.3 s.
- **Fatal-error path**: route errors through `wd.sure(err)` first, so a loss that surfaces as an exception (e.g. "30 bad frames → fail") gets the graphics-loss message, not the generic error screen.
- Wrap every other `getImageData` in try/catch, and do not "fix" a WebKit-only canvas exception locally: in the source project a catch plus an estimated face frame hid the symptom of a total loss (and differed from the real bake in up to 64 % of face pixels); a second round of work followed. Reproduce the environment event (GPU process kill, memory pressure, tab switch) before choosing a local guard or global recovery.

Wiring:
```js
import { createGpuWatchdog, showLossMessage, reloadAndResume, takeResumePoint } from "./vendor/gpu_watchdog.js";

const resume = takeResumePoint();            // at boot: { screen, level } once, if younger than ~20 s
let lastRepeat = 0;
const wd = createGpuWatchdog({ onLoss(info) { lastRepeat = info.repeat; gpuLost(info.reason); } });

// The game's own loss handler: one handler for every loss source. The debug contract exposes the same
// function as __game.gpuLost under ?test=1; never call it through window.__game (absent in normal play).
function gpuLost(reason) {
  gpu.lost = true; gpu.count++; gpu.reason = String(reason);  // state().gpu = { lost, count, reason }
  loop.stop(); audio.suspend(); input.block();               // nothing runs or sounds under the message
  showLossMessage({ ...strings.gfxLost, repeat: lastRepeat,  // copy from design/ui-spec.md §15 via design/script/
    onReload: () => reloadAndResume({ screen: game.screenId, level: game.levelId }) });
}
// each frame, first line:            wd.tick(now);
// fatal error handler, first line:   if (wd.sure(err)) return;
// Chromium/Firefox:                  wd.watchCanvas(mainCanvas);
// on visibilitychange → visible:     if (wd.lost()) keep audio suspended and the loop stopped
// after boot, only while still on the title: if (resume) game.goto(resume.screen, { level: resume.level });
```

## 4. Recovery: reload and return, not repaint in place

If baked graphics live in many module-level caches, an in-place repaint is not "minimal": a reload is. The user approved "the minimal option" described as repainting icons and rebaking the field; reading the code found about 15 caches without a reset (textures, particle atlas, baked maps, tiles, silhouettes, faces, portraits, concept images, battle sets) — a partial repaint would have left invisible elements. A reload resets everything and is testable. The cost — the level restarts from its beginning — was said in the same delivery message; say any deviation from what the user approved in the same message, never later.

- Resume note `{screen, level, t}` in `sessionStorage`; after boot, resume once, only within ~20 s and only while still on the title.
- Handle `sessionStorage` being unavailable (private modes, embedded iframes): no resume, the message still works.
- On a second loss within ~30 s, `info.repeat` > 0: show an extra line ("this happened again — closing other tabs usually helps").
- Mid-level resume needs cache resets or a deterministic seed plus an input log — a separate large job (`GATE-SCOPE`).
- From day one, register every canvas cache in one registry with `clear()`; it makes in-place recovery and quality switching possible later.

## 5. The message (the user owns the wording)

Skeleton (`../templates/failure-message.md`): title / hedged cause ("the game may be using too much memory on this device") / 2–3 tips (close other tabs; close memory-heavy apps; on a phone, try a laptop) / consequence ("the level starts again from the beginning") / one Reload button. Stop the loop and audio, block input beneath, keep audio suspended on tab return. Show it every time — the user in the source project chose that over a silent auto-reload the agent had already built and verified (about 75 minutes of work removed the same day), and kept a casual title over the agent's suggestion. Ask "show it every time?" and let the user edit the words; the copy and behavior are recorded in `design/ui-spec.md` §15 (`game-ux-ui`) and the strings go to `design/script/` through `game-writing`.

## 6. Test, then have every path reviewed

**GPU-kill test** (Playwright WebKit on macOS; sketch — verify the process names on your machine):
1. Start the game in Playwright WebKit (headed or headless), enter a level, wait for play.
2. Find only the test browser's GPU process: `ps -axo pid,command | grep 'ms-playwright' | grep 'com.apple.WebKit.GPU'` — its path is inside the Playwright cache folder. Never kill processes of the user's own Safari.
3. `kill -9 <pid>`; assert within ~2 s (the "two refused reads" path at the default `intervalMs` 1000 takes about 2 s; ≈ 1 s when the canvas turns transparent): `[data-gfx-lost="1"]` exists, `state().audio` (if exposed) is suspended, a tap on the field changes nothing.
4. Click Reload; assert the game returns to the same level (from its start) and the message is gone.
5. Repeat on the loading screen, and with a tab hide/show while the message is up.
6. On Linux WebKit builds, the GPU work may live in a differently named process — find it by parent PID and adapt.

`game-testing` keeps this test in its suite after the first run.

**Independent path review**: recovery code runs rarely, so its bugs survive normal tests. After implementing, have a fresh helper (or the `game-fresh-eyes` agent) trace each path and add a test per finding. Checklist from the four holes found in the source project's first version:
- every wait is bounded (an unbounded wait for the return-after-reload would have thrown a player who had left the title back into the level);
- every flag is reset on every branch (a `reloading` flag never reset left a frozen game with no message);
- `sessionStorage` unavailable (a "lost twice in a row" message appeared wrongly);
- `visibilitychange` while stopped: audio stays suspended (it resumed under the message);
- input blocked under the overlay, including keyboard shortcuts handled on `window`;
- losses that surface as errors before the detector's first read.

Record which paths are verified by experiment and which only by code reading.

## 7. Report

"Verified by experiment": GPU-kill mid-level and on the loader in Playwright WebKit, message time, Reload return. "Code only": rare paths. "Not tested": real Safari on Mac, real iPhones and iPads (name the models), real tab switching, low-memory conditions. Recommend the real-device check (`mobile.md` §6) before promising the fix.
