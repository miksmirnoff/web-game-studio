# Budgets — what to fix in numbers before the build, and starting values

The performance budget is written with the engine contract (`game-engine`, §6.13 "Performance budget" of `design/engine.md`) and mirrored in `design/perf-budget.json` for the scripts. This skill measures against it. A written budget gives every later audit a threshold; "make it faster" does not.

## 1. What to budget

| Item | Why | Starting point (adjust with the user) |
|---|---|---|
| Frame time per device class | Smoothness players feel | Desktop: 60 fps, p90 ≤ 18 ms, p95 ≤ 20 ms, p99 ≤ 33 ms. Phone: p90 ≤ 33 ms, p99 ≤ 50 ms |
| Longest frame in play | Hitches players notice | ≤ 100 ms; frames > 50 ms ≤ 3 per level (0 is achievable) |
| Loader time per level | Patience | ≤ 3.5 s laptop; bake ≤ 2.5 s per level on a phone |
| Freeze of the previous screen on a scene change | Perceived responsiveness | ≤ ~50 ms |
| Baked art memory per level | Phones lose the page or the GPU process under pressure | Phone ≤ 96 MB, desktop ≤ 200 MB (source project: a phone-sized run peaked at 88 of 96 MB) |
| Decoded audio | Often bigger than art | Only the playing theme (+ the outgoing one in a crossfade) — see `../../game-audio/references/loudness-and-formats.md` §6 |
| Entities alive at once | Readability and CPU | Cap (e.g. 60), typical peak 25–45 |
| First-load weight | Mobile networks | ≤ 8 MB compressed before the title is interactive (≈ 6–7 s at 10 Mbit/s) |
| Total weight | Storage, slow connections | ≤ 25 MB |
| Weight per level | Lazy loading | ≤ 2.5 MB per level, loaded when it starts |
| Weight by type | Catches the class that grew | Caps for image, audio, video, js |
| Quality tiers | Low-end devices | DPR cap per tier (high 2, medium 1.5, low 1), particle cap, light-map size, glow count |
| Forbidden per-frame calls | Cheap insurance | §3 |
| Measurement protocol | What counts as a measurement | `measurement.md` §1 |

The numbers above are starting values from one 2D canvas game and general practice; mark them "agent's proposal" until the user agrees.

Fog Watch (fictional) — the budget as JSON: `../templates/perf-budget.example.json`.

## 2. Frame-time metrics

- Use **p90/p95/p99 frame time** plus **longest frame** and **frames over 50 ms**, not average fps alone. Average fps hides hitches. The engine template's p90 is the smoothness number; p99 and the longest frame are the hitch numbers.
- Leave headroom over the display interval: rAF timestamps jitter by a fraction of a millisecond, so a p90 budget of exactly 16.7 ms fails on a perfectly smooth 60 Hz game. Use ~18 ms for "60 fps".
- On 120 Hz displays the frame interval is ~8.3 ms; budgets in ms still apply (a 20 ms p95 means dropped frames there too). Record the refresh rate.
- Report fps per 10 s window with the entity count, so "slow at the peak" is visible.

## 3. Forbidden per frame (canvas 2D games)

- `ctx.filter`, `shadowBlur`, creating gradients per particle, `getImageData`/`toDataURL`, creating canvases or `OffscreenCanvas` per frame — bake them.
- DOM writes every frame (HUD numbers): update the DOM only on simulation events; never read layout (`getBoundingClientRect`) after writing in the same frame.
- Allocations in the loop (arrays, closures, strings) — reuse objects; garbage-collection spikes show as `browser` long frames.
- At most one full-screen composite of a light map or vignette per frame. A full-frame prebaked vignette cost 0.4 ms per frame against 2.4 ms for a stretched small texture without a GPU, but raised title memory from 12.6 to 20.5 MB at 1080p and from 50 to 82 MB at 4K — a measured trade, decided per game.

WebGL/WebGPU equivalents (general practice, not from the source project): budget draw calls, texture memory and shader count; avoid `readPixels`, synchronous `getError` in the loop, and shader compiles mid-play (warm them up behind the loader).

## 4. Entity caps and feedback density

- Cap simultaneous enemies (or bullets, particles, physics bodies). Before a cap, peaks of 190–358 live enemies were unreadable and too heavy for phones; with a cap of 60 the finale ran at 60 fps (p95 19 ms) with 60–75 enemies in WebKit on a laptop. Phones were not measured — and the report said so.
- Simulation reports `peakAlive`; when over the cap, merge regular units into elites of their family rather than spawning more.
- Merge floating combat text by radius (~90 px) and time window (~0.4 s), at most ~6 live popups, particle cap ~600, scale bursts down when many kills coincide (2/n of the burst for n simultaneous kills, at least 15 %). One 30-enemy scene went from 30 popups to 2 and from 434 particles to 122, and dense fights got 10–20 % faster.
- Measure frame time at the peak with the bot that lets the most enemies live.

## 5. Genre notes

| Genre | What dominates | Budget emphasis |
|---|---|---|
| Tower defense / strategy | Entity count late in the last level, effects | Entity cap, combat-text merging, p95 at peak |
| Platformer / runner / arcade | Steady frames and input latency | Zero frames > 50 ms during a run; p99 ≤ 25 ms desktop; preload sections at checkpoints |
| Puzzle | Little CPU; first load and idle cost | First-load weight; pause rAF when idle |
| Idle / clicker | Long sessions, battery, offline-progress math | Memory growth over 30 min; CPU when idle; cap catch-up loops |
| Narrative / visual novel | Big images and audio | Per-chapter weight; decode before the scene; no blank frame between scenes |
| 3D | Draw calls, textures, shader compiles | Texture MB, draw calls per frame, compressed textures, warm-up behind the loader |

## 6. When the budget changes

Re-locking the budget is a checkpoint (`../../game-studio/references/gates.md`): record the old and new numbers and why; list reports measured against the old budget as stale in STATUS if they are used for release decisions.
