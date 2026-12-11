# Quality governors that can recover

Open when the game lowers quality by frame time (adaptive quality, a "watchdog", dynamic resolution), or when quality changes appear in a probe report.

A governor that only steps down, or that judges its own slow frames, makes the game look worse for the whole visit on fast machines. In the source project:
- A governor (2 s window, mean > 22 ms → one step down) dropped a fast machine from high to medium for the whole visit after the first battle, because sprite bakes produced 100–250 ms frames.
- After that fix a second loop appeared: a downgrade triggers a rebake of the arena at the new resolution, whose frames trigger another downgrade — high → medium → low in 4–5 s, with 71 and 92 frames over 50 ms in WebKit. In Chromium on a laptop it fired mid-battle in every arena.
- In another run it dropped during a cutscene and never came back, so the story city was baked at half resolution and looked blurry for the rest of the visit.

## 1. Tiers

| Tier | DPR cap | Particles | Light map | Glows |
|---|---|---|---|---|
| high | 2 | 600 | full | all |
| medium | 1.5 | 350 | half | key only |
| low | 1 | 150 | quarter | none |

Numbers are a starting point for a 2D canvas game; set yours in the budget. Pick the starting tier from the device (`mobile.md` §1), then let the governor adjust.

## 2. Rules

1. **Exclude known heavy frames** from the average: bakes, loader steps, and any frame over ~90 ms unless such frames make up more than half of the window (then it really is slow).
2. **Hold during intentional slow work**: expose `holdGovernor(seconds)` and call it before bakes, loading screens, scene builds, audio decodes, and for ~1 s after.
3. **Do not judge during your own rebake** after a tier change; resume judging when the rebake finishes plus ~1 s.
4. **Require sustained slowness**: several seconds (e.g. 3–4 s) over the threshold, not one bad window.
5. **At most one change per scene** (level, cutscene).
6. **Recover**: after ~10 s of stable frames well under budget (e.g. p95 < 70 % of the target), step back up one tier — or re-evaluate at every scene start.
7. **Scope per screen type**: story screens, menus and cutscenes do not inherit a gameplay downgrade; give them their own tier or always render them at full density (they are cheap).
8. **Log every change** with time, from, to and the triggering numbers; expose the tier in `state().perf.tier` so `perf_probe.mjs` reports changes.
9. **Pin for visual runs**: `settings.set("quality", "medium")` so screenshot runs (which stall frames) do not trigger downgrades.

## 3. Sketch

```js
// game/src/core/governor.js — windowed, excludes heavy frames, holds, recovers.
export function createGovernor({ tiers = ["low", "medium", "high"], start = "high", targetMs = 22,
  windowMs = 2000, sustainMs = 3500, recoverMs = 10000, heavyMs = 90, onChange }) {
  let tier = tiers.indexOf(start), holdUntil = 0, slowSince = null, okSince = null, changedThisScene = false;
  const frames = []; // [t, dt]
  return {
    get tier() { return tiers[tier]; },
    hold(seconds) { holdUntil = Math.max(holdUntil, performance.now() + seconds * 1000); },
    newScene() { changedThisScene = false; frames.length = 0; slowSince = okSince = null; },
    frame(t, dt) {
      if (t < holdUntil) return;
      frames.push([t, dt]);
      while (frames.length && frames[0][0] < t - windowMs) frames.shift();
      const heavy = frames.filter((f) => f[1] > heavyMs).length;
      const use = heavy > frames.length / 2 ? frames : frames.filter((f) => f[1] <= heavyMs);
      if (use.length < 10) return;
      const mean = use.reduce((s, f) => s + f[1], 0) / use.length;
      if (mean > targetMs) { okSince = null; slowSince ??= t; } else { slowSince = null; if (mean < targetMs * 0.7) okSince ??= t; else okSince = null; }
      const change = (d) => { tier += d; changedThisScene = true; frames.length = 0; slowSince = okSince = null;
        this.hold(1); onChange?.(tiers[tier - d], tiers[tier], mean); };   // the rebake that follows must call hold() too
      if (slowSince !== null && t - slowSince > sustainMs && tier > 0 && !changedThisScene) change(-1);
      else if (okSince !== null && t - okSince > recoverMs && tier < tiers.length - 1) change(+1);
    },
  };
}
```

## 4. Checks

- Probe a fast machine through a whole level with the governor on: zero tier changes expected.
- Force a downgrade in play (a debug setting), then visit the title and a cutscene: they render at full density.
- Probe with an artificial slow phase (a debug param that adds load) and confirm the tier recovers within ~15 s after it ends.
- Report every tier change the probe saw; a change on a fast machine is a defect until explained.

When the user defers the full fix ("not now"), list the one-way downgrade as an open item in the report and STATUS; in a new project build these rules in from the start — retrofitting costs more.
