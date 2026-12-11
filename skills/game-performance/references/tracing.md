# Tracing — attribute every long frame before fixing it

"Measure first, then fix." A guess about the cause of a hitch is wrong often enough to cost a day. In the source project the hypothesis was "cards and first sprite bakes"; the trace showed one large lazy bake of a rarely seen effect sprite (1.1–1.8 s, twice per battle). Another frame with short update and render spent its time in the browser itself (style, layout, paint, decode, garbage collection).

## 1. The dev-only span trace (put it in the game, dev builds only)

```ts
// game/src/core/trace.ts — dev-only spans; a no-op in production and in Node.
const DEV = typeof window !== "undefined" && (import.meta as any).env?.DEV; // or your bundler's flag
const RING = 20000;
const buf: Array<[number, number, string]> = [];
export function traced<T>(name: string, fn: () => T): T {
  if (!DEV) return fn();
  const t0 = performance.now();
  try { return fn(); } finally {
    const d = performance.now() - t0;
    if (d >= 1) { buf.push([t0, d, name]); if (buf.length > RING) buf.splice(0, buf.length - RING); }
  }
}
export function traceSpan(name: string, t0: number) { // for async steps: call at the end with the start time
  if (!DEV) return;
  const d = performance.now() - t0;
  if (d >= 1) buf.push([t0, d, name]);
}
export const trace = { spans: () => buf.slice(), clear: () => { buf.length = 0; } };
// in the debug API (dev builds): window.__game.trace = trace;
```

Wrap: every bake (name it by asset: `bake:tower-lantern`, `bake:map-night6`), image decode (`decode:<file>`), audio decode, texture paints, each loader step, `update`, `render`, cutscene scene builds, save/load. Names must tell a non-developer what the work was.

Keep spans under 1 ms out (noise); keep the ring at about 20,000 entries; strip from production builds by the dev flag.

## 2. Attribution with the probe

`perf_probe.mjs` reads `window.__game.trace.spans()` after the run and, for each frame over `--long`, sums the overlap of every span with that frame's interval. The report lists the top three spans per long frame and a cause table:

| Cause | Frames | Longest ms | When |
|---|---|---|---|
| bake:flare-sprite | 2 | 1,760 | measure |
| browser (no game spans) | 4 | 70 | loading, measure |

- **A named bake in "measure"** → it is lazy; prebake it (`loading-and-baking.md`).
- **`browser`** → not your JS: look for big image decodes on first draw (decode before showing: `await img.decode()`), layout thrash from DOM writes in the frame, style recalculation from class toggles on large trees, garbage-collection spikes from per-frame allocations (arrays, closures, strings in the loop).
- **`update` long** → simulation cost: entity count, pathfinding per frame, O(n²) collisions; cap entities or spatially index.
- **`render` long** → draw cost: per-frame gradients, filters, shadows, too many draw calls; move to bake time.
- **Long frames only at the first appearance of something** → lazy sub-bakes; benchmark bake plus first draw of every state.

In Chromium, Long Animation Frame entries add script-level attribution (function and file) even without game spans (Chrome 123+ as of Dec 2026 — verify live on the Chrome Platform Status page).

## 3. Why not just the DevTools profiler

Use DevTools by hand when the user sits with you: the Performance panel shows frames, GPU and raster threads that spans cannot. For automated runs, the Chrome DevTools Protocol profiler hung on `Profiler.stop` during a long session in the source project and was abandoned; spans are cheap, always on in dev builds and survive long runs.

## 4. After the fix

Re-run the same probe in the same conditions. The trace must show no bake spans during play for that asset. Put "cause → before → after" in the report, with both raw files linked.
