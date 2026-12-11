# Loading screens and baking

Open when adding or fixing a loader, when the trace shows a bake during play, or before changing any bake code.

Lazy first-use baking (drawing a sprite, map layer or effect into an offscreen canvas the first time it is needed) freezes the game for hundreds of milliseconds at the worst moment. The cure: bake everything a level needs behind a loading screen, in time-boxed slices spread across frames, with a percent that tells the truth. In the source project this took the longest battle frame from 157–1,762 ms to 58–75 ms and frames over 50 ms per battle from 20–49 to 2–5 (0 on a phone); the loader took 2.9–3.5 s on a laptop and 1.5–2.3 s on a phone. The user had asked for "just a loading screen with percent".

## 1. The loader the player sees

- Region or level name, a bar and a percent. Nothing else (no tips unless the user asks — `game-ux-ui` owns text on screens).
- Show it only if the work takes more than ~0.1 s; no minimum display time.
- Animate the bar with a CSS transform (`transform: scaleX(p)`) so it keeps moving even during a long step; the canvas may be busy.
- **Percent counts work units**, not elapsed time and not files. It only grows and ends at exactly 100. Give each task a weight roughly proportional to its cost (benchmark once; see §8).
- Expose progress for tests: `state().perf.loading = { pct, step }` while loading, `null` when done (`debug-hooks.md`). `perf_probe.mjs` checks monotonic and ends-at-100.
- Quick restart from pause reuses the baked set (about 0.08 s in the source project). A retry after a loss may do a full load. Free the set on level exit.

Fog Watch (fictional): "Night 3 — The Lower Docks", bar, "64 %". Tasks: harbor map layers (3), each of 3 tower types × upgrade forms × 8 directions, 5 fog creature types × states, effects, night music start.

## 2. The bake queue (time-sliced)

```js
// game/src/core/bakeQueue.js — run tasks in slices of `budgetMs` per frame.
export function createBakeQueue(tasks /* [{name, weight, run: () => void | Promise<void>}] */) {
  const total = tasks.reduce((s, t) => s + (t.weight || 1), 0);
  let done = 0, i = 0;
  return {
    get pct() { return total ? Math.min(100, Math.floor((done / total) * 100)) : 100; },
    get finished() { return i >= tasks.length; },
    async step(budgetMs) {               // call once per frame
      const t0 = performance.now();
      while (i < tasks.length && performance.now() - t0 < budgetMs) {
        const t = tasks[i];
        await traced(`bake:${t.name}`, t.run); // see tracing.md; split any task that alone exceeds ~2× the budget
        done += t.weight || 1; i++;
      }
      return this.finished;
    },
  };
}
// Loader loop: requestAnimationFrame(async function f(){ await q.step(25); render(q.pct); q.finished ? start() : requestAnimationFrame(f); });
```

Slice budgets that worked (Chromium, laptop and phone):

| Situation | Work per frame |
|---|---|
| Behind the loader | ~25 ms (up to ~60 ms on slow frames is acceptable; the screen is a loader) |
| Live story scenes or menus that must stay animated | ~10 ms |
| Background work during play | 3–5 ms (12 ms while a modal card covers the field) |

Any single task longer than about twice its slice must be split (bake a big sprite in strips or per frame of animation). Baking a live story scene in one piece froze the previous screen for 140–225 ms.

Put expensive art into non-interactive moments (loader, cutscenes, result screens). Per-frame work during play should only composite pre-baked images.

## 3. What to prebake

List bake tasks with their cost (time and MB). Prebake:
- everything that appears in the first minute of the level;
- anything whose bake makes a frame over 50 ms (the trace tells);
- every state: each unit in each animation state, each tower form and direction, cut-ins and super-attack art for both screen sides, card art, synthesized sounds, the music start.

Bake lazily (as background work in 3–5 ms slices) only what is rare and cheap. If phones run tight on memory, bake upgrade forms when the upgrade becomes affordable rather than at load — record that choice in the report's "decided by me" list.

## 4. Scene changes

The previous screen must never freeze longer than ~50 ms when a level or scene starts (acceptance, measured in a GPU browser). Start the loader first, then start the work. A Go button that triggers a 1-second synchronous bake before the loader paints fails this, even if the loader is fast afterwards.

## 5. Pixel identity — part of done for every bake change

Reordering, lazifying, slicing or "optimizing" bakes can change their output: in the source project making tower bakes lazy changed three towers' look; restoring the original order made all eight match again. Shared canvas state (transform, globalAlpha, composite mode, filters) leaks between bakes when a helper forgets to save/restore. A second bake of the same asset in the same Node process gave different pixels.

- Keep a baseline of hashes of every baked output (sprites at field sizes, maps, towers in every form).
- Build before and after in **separate fresh processes**, hash, diff byte-wise; allow a documented tolerance only if unavoidable (e.g. ≤ 0.5 % of pixels, ≤ 5 of 255 levels) and list the assets that use it.
- Write a comment at the bake order: `// order matters: do not change without the pixel check`.
- Intentional visual changes go to `GATE-BASELINE` through `game-testing`.

## 6. Readbacks out of bakes

`getImageData` (and `toDataURL`, `toBlob`, reading a WebGL framebuffer) forces the browser to finish all queued GPU drawing. Choosing glow positions by reading a baked city's pixels added 14–28 ms per bake in WebKit and 36–117 ms in software-rendered Chromium. Grep for every readback; move each to build-time preprocessing (write the data into a JSON) or read once on the first displayed frame. The only sanctioned runtime readback is the WebKit graphics-loss sentinel (one pixel per second, WebKit only).

## 7. Caches and window sizes

Never cache rendered canvases per window size without eviction: one window drag left 46 cached canvases holding 858 MB.
- One cached size per cache key; on a size change, clear the old entry first.
- Quantize the scale: `Math.ceil(view * dpr * 4) / 4`, clamped to 0.5–2.
- Debounce repaints ~0.2 s after resize; check `devicePixelRatio` every frame (moving a window between screens changes it).
- Register every cache in one registry with `clear()` from day one — it makes quality switching and graphics-loss recovery possible later (`webkit-gpu-loss.md` §4).

## 8. Benchmark a procedural asset honestly

Measure bake time **plus the first draw of every form, direction and animation moment**, plus memory. One tower's moving arm was baked on first show: the benchmark said 95 ms and 4.6 MB; the truth was 277 ms and 13.7 MB, two thirds hidden in gameplay. Take the minimum of about 12 rounds in one process; feed the result into the task weights (§2) and the prebake list (§3).

## 9. Network loading behind the same loader

If the level's files are fetched when it starts (lazy loading per level, `assets-and-network.md` §4), the loader covers download + decode + bake. Count bytes as work units for downloads (`Content-Length`), decode with `img.decode()` / `createImageBitmap()` before the first draw, then bake. Preload the next level's bytes during the current one's result screen so the next loader is short.
