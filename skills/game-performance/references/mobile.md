# Mobile — low-end devices, DPR caps, memory limits, heat

Open when phones are a target (they almost always are for web games), when a phone stutters, gets hot, reloads the page or shows a black field.

Mostly general practice (not from the source project) — the source project never measured a real phone's frame times or memory ceiling, and said so in its reports. Its "phone" numbers come from phone-sized runs in a desktop browser, not from a real phone: a loader of 1.5–2.3 s, a peak of 88 MB baked art against a 96 MB budget, and zero frames over 50 ms per battle after slicing. Treat them as orientation.

## 1. Pick a tier at boot

Signals (combine; none is reliable alone):
- `navigator.hardwareConcurrency` (cores; ≤ 4 → start low or medium);
- `navigator.deviceMemory` (Chromium only, coarse buckets, secure contexts — as of Dec 2026, verify live on MDN);
- screen size × DPR (a 3× phone at full DPR is a lot of pixels);
- a 1–2 s frame sample on the title screen (p95 of an idle animation).

Start one tier lower on touch devices than the signals suggest and let the governor step up (`quality-governor.md`). Remember the tier per device in `localStorage`, with a manual setting in options.

## 2. Cap DPR

The canvas backing store costs width × height × DPR² × 4 bytes and fill-rate. Cap DPR per tier (high 2, medium 1.5, low 1); never use DPR 3 for a full-screen game canvas. Quantize the scale (`loading-and-baking.md` §7). Check visual effects at DPR 2, zoomed in, in motion (studio rule 9).

## 3. iOS canvas limits (as of Dec 2026 — undocumented by Apple, from developer reports and WebKit bugs; verify on a device)

- A single canvas larger than 16,777,216 pixels (4096 × 4096) fails on iOS Safari ("Canvas area exceeds the maximum limit").
- Total canvas memory per page has a cap; reports range from 224 MB to 576 MB depending on iOS version and device ("Total canvas memory use exceeds the maximum limit"). Over it, new canvases fail to draw.
- Canvases are not always freed promptly: set `canvas.width = canvas.height = 0` before dropping a canvas you will not reuse.
- Memory pressure is also what kills the GPU process (`webkit-gpu-loss.md`): baked art, decoded images and decoded audio all count. Keep baked art per level under the phone budget; decode only the playing music theme (`../../game-audio/references/loudness-and-formats.md` §6).

## 4. Thermal throttling and battery

Phones and fanless laptops slow down after minutes of sustained load. Test a 10-minute session: compare p95 and fps in minute 1 vs minute 10 (the probe's windows show it). Levers: cap the frame rate for slow-paced games (render every second frame when nothing moves fast), pause rAF on menus with no animation and when the tab is hidden, reduce particles and glows on the low tier, avoid full-screen per-frame composites.

## 5. Layout-dependent costs

Bigger windows mean more pixels per frame: measure the largest supported window at DPR 2 as well as the phone sizes. Fill-rate problems scale with pixels; simulation problems scale with entities. The window matrix is `design/viewports.json` (`game-ux-ui`).

## 6. Real-device check before launch

Ask the user for the oldest iPhone and the oldest Android phone they can reach (a friend's phone counts), 10 minutes each:
1. Load the game on mobile data or a throttled Wi-Fi: time to the title, time to the first level.
2. Play the heaviest level to its peak: smooth? hot? any blank or black graphics?
3. Switch to another app for 30 s and back: does the game resume (paused), is the sound right?
4. Open 10 other tabs, return, play again (memory pressure).
5. Rotate the phone (if portrait is blocked, the game pauses and asks to rotate).
6. If the device can connect to a computer: Safari Web Inspector (iPhone) or `chrome://inspect` (Android) timeline for 60 s at the peak; otherwise the game's `?perf=1` summary (`debug-hooks.md` §4).

Write each result with the device model, OS and browser version into the perf report. Anything not checked goes into the "not tested on real devices" list. `game-release` requires a real iPhone and a real Android check before launch.
