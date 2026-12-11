---
name: game-performance
description: >-
  Use when a browser game is slow, stutters, loads too long, runs out of memory, weighs too much or shows a black screen in Safari: "the game is slow", "jank", "stutter", "hitch when the level starts", "loading screen", "fps", "frame drops", "Safari shows a black screen", "icons went blank on iPhone", "memory", "bundle too big", "make it run on phones", «тормозит», «лагает», «экран загрузки», «чёрный экран в Safari», «вес сборки». Measures in the right conditions (visible GPU browser, AC power, no screenshots) with a probe script, traces long frames before fixing, builds a loading screen with an honest percent and sliced baking, sets and checks budgets (weight by type, frame time p95/p99, memory), compresses and lazy-loads assets, adds a WebKit GPU-loss watchdog with a help message and resume, and makes quality governors recover. Produces reviews/YYYY-MM-DD_perf-*.md, design/perf-budget.json and code changes.
metadata:
  version: "0.1.0"
---

# Game performance

Make the game load fast and run smoothly on the devices the user targets, and prove it with numbers taken in conditions that mean something. Measure first, attribute every long frame to a named piece of work, fix the cause, re-measure the same way, and say plainly what was not tested on real devices. Talk to the user in the user's language; write reports in it too; code, budgets and script output stay in English.

## Contract

**Requires**
- A playable build in `game/` that implements the debug contract (`../game-engine/references/debug-contract.md`; owned by `game-engine`, implemented by `game-build`). The game installs `window.__game` only when the URL has `?test=1`; `perf_probe.mjs` adds it. Without the contract the probe can only time the screen the URL opens.
- `design/engine.md` with §6.13 **Performance budget** filled and the engine contract locked in STATUS `### Locks` (`game-engine` writes it). Missing or an untouched template → fill it in place, adding the rows from `templates/perf-budget.md`, and ask the checkpoint in step 2.
- `design/concept.md` locked (`GATE-LOCK`): target device classes, input model, session length (concept §3.3). Window sizes: `design/viewports.json` (game-ux-ui).
- Full measurement passes come after `GATE-SLICE` (a slice the user has played). The budget, the trace hook, the loader and the watchdog may be built earlier.

**Produces**
- `reviews/YYYY-MM-DD_perf-<topic>.md` (`templates/perf-report.md`) with a folder `reviews/YYYY-MM-DD_perf-<topic>/` holding raw probe and bundle output.
- `design/perf-budget.json` (machine-readable budget for the scripts, `templates/perf-budget.example.json`) and `design/bundle-groups.json` (`templates/bundle-groups.example.json`).
- Code changes in `game/` (loader, bake queue, trace, quality governor, watchdog, compression), each with a rollback recipe written before the edit.
- Locks row `| design/perf-budget.json | vN | checkpoint: performance budget | D-### | locked |` (the §6.13 budget of `design/engine.md`, mirrored); player-terms briefs for platform bugs (`templates/platform-issue.md`); the graphics-loss message copy (`templates/failure-message.md`, strings handed to `game-writing`).
- Asks `✅ CHECKPOINT`s for the budget, measurement slots on the user's machine or phone, the failure message, and weight increases; `⛔ GATE-SCOPE` when a fix removes or simplifies content the user did not strike; `⛔ GATE-WAVE` for long or overnight runs; `⛔ GATE-BASELINE` when perf work changes pixels on purpose. Deploys go through `game-release` (`⛔ GATE-DEPLOY`).

If a required file or lock is missing, say which one and offer the earlier skill (`game-engine`, `game-build`, `game-idea`), or for a small gap ask 1–3 questions and record the answers in DECISIONS. Gates and checkpoints: `../game-studio/references/gates.md`. Studio rules (rule 9 "measure in the right conditions" is this skill's core): `../game-studio/references/studio-rules.md`. Machine etiquette, one browser at a time, `nice`, keep-awake, sleep log: `../game-studio/references/agents-and-budget.md` §5. Report shape and evidence tags: `../game-studio/references/evidence-and-reports.md`. Order of work: `../game-studio/references/stage-map.md`.

Resolve this skill's paths from its base directory ("Base directory for this skill"). Run commands from the game project root; every script takes `--root .`. Below, `<skill-base>` is this skill's base directory.

## When to use

- Complaints: slow, stutter, hitch on level start or mid-level, long or frozen loading, low fps, phone gets hot, Safari or iPhone shows a black field or blank icons, memory warnings, page reloads itself on iPhone, build too heavy, slow first load on mobile networks.
- Planned work: writing or checking the performance budget, adding a loading screen, slicing bakes, compressing assets, lazy loading per level, adding the graphics-loss watchdog before the first public release of a canvas-heavy game, a perf pass before release.

Use another skill instead for: layout, overlaps and text fit across windows → `game-ux-ui` and `game-testing` (`../game-testing/scripts/viewport_walk.mjs` is for layout and screenshots, never timing); engine choice and the debug contract → `game-engine`; the asset registry, sprites, atlases and manifest code → `game-build`; audio formats, loudness, sprites and the decoded-memory formula → `game-audio` (`../game-audio/references/loudness-and-formats.md`, `../game-audio/templates/integration-checklist.md`, `audio/loops.json`); the release check and deploys → `game-release`; balance bots → `game-testing`.

## Inputs

Read first, in this order:
1. `docs/STATUS.md` → `## Now` (live build vs local, Locks, Sources frozen, waiting items). Run `pgrep -fl 'predeploy|playwright'`; if a release check runs, do not edit sources — queue the change.
2. `design/engine.md` → §6.13 Performance budget (and §6.10 debug API: which optional hooks exist); `design/perf-budget.json` if it exists.
3. `design/concept.md` (device classes, session length), `design/viewports.json` (windows), `design/asset-plan.md` (what is code-drawn, raster, video, 3D), `design/audio-plan.md` (audio weight and decoded memory).
4. Earlier `reviews/*_perf-*.md` (last numbers, open items, the "not tested" list).
5. The code: grep for bake and cache code, `getImageData`, `ctx.filter`, `shadowBlur`, per-frame DOM writes, `devicePixelRatio`, `new Image(`, `decodeAudioData`, and the quality or watchdog module.

Missing complaint details → ask at most three questions at once, each with a default: which device and browser, which screen or moment, live site or local build (compare the user's screenshot with both — the user may be looking at an older deploy).

## Outputs

| File | Template or tool |
|---|---|
| `reviews/YYYY-MM-DD_perf-<topic>.md` | `templates/perf-report.md` |
| Raw probe output `reviews/YYYY-MM-DD_perf-<topic>/perf-<label>.json|md` | `scripts/perf_probe.mjs` |
| Bundle report `reviews/YYYY-MM-DD_perf-<topic>/bundle.json|md` | `scripts/bundle_report.py` |
| Rows added to `design/engine.md` §6.13 Performance budget + `design/perf-budget.json` | `templates/perf-budget.md`, `templates/perf-budget.example.json` |
| `design/bundle-groups.json` (first load vs per level) | `templates/bundle-groups.example.json` |
| Graphics-loss watchdog in the game | `scripts/gpu_watchdog.js` (copied into `game/src/vendor/`) + `templates/failure-message.md` |
| Platform bug brief (inside the perf report or its own `reviews/…_perf-platform-<issue>.md`) | `templates/platform-issue.md` |

`reviews/` files are new per pass. If `design/engine.md` §6.13 is an untouched template, fill it in place; if it has user content, add a dated change note and record the change in DECISIONS.

## Procedure

### 0. Before touching code
- Record the build you measure: fingerprint or commit, and whether it is the live deploy or local. Every report says "live: <deploy> · local only: <changes>".
- Snapshot before any edit: with git, a clean commit; without git, `bash <skill-base>/../game-journal/scripts/snapshot_patch.sh --root . begin <YYYYMMDD-HHMM-perf-slug> <files>` (owned by `game-journal`), then `… --root . save <id>` after editing.

### 1. Turn the complaint into a measurable question
Write one line in player terms: "On a mid-range phone, night 6 stutters when the fog swarm arrives" — device, screen, moment, symptom. Decide what will prove it fixed (a number from the budget). For a black screen or blank icons in Safari, go to step 8 first.

### 2. Budget before measuring (`references/budgets.md`)
- Read §6.13 Performance budget in `design/engine.md` (`game-engine` owns the section; its table uses frame time p90, first-load and total MB, texture memory, bake time, the quality step-down). Add the rows it lacks from `templates/perf-budget.md`: frame p95/p99 per device class, longest-frame limit, loader time, previous-screen freeze limit (~50 ms), memory per level (phones well under ~100 MB of baked art), enemy or entity cap, weight by type and first-load size, quality tiers, forbidden per-frame calls, measurement protocol.
- Write the same numbers to `design/perf-budget.json` (`templates/perf-budget.example.json`) so both scripts check them.

✅ CHECKPOINT: the budget table (desktop and phone profiles, weight caps, enemy cap) with one recommended set and the reason. Record in DECISIONS with the user's words; Locks row `| design/perf-budget.json | vN | checkpoint: performance budget | D-### | locked |`. Budget numbers the user did not name are labeled "agent's proposal" until answered.

Example (fictional — never copy example content into the user's documents): Fog Watch, a 2D tower-defense with 6 nights, 8 waves per night, a new wave every 30 s, nights of about 4–5 minutes, mobile and desktop browsers, released on itch.io. Proposed: desktop p90 ≤ 18 ms and p95 ≤ 20 ms; phone p90 ≤ 33 ms; no frame over 100 ms in play; loader ≤ 3.5 s on a laptop, bake ≤ 2.5 s per night on a phone; ≤ 60 fog creatures alive; first load ≤ 8 MB compressed, 25 MB in total; each night's art ≤ 2.5 MB, loaded when the night starts.

### 3. Weigh the build (no browser, cheap)
```bash
python3 <skill-base>/scripts/bundle_report.py --root . --dist game/dist \
  --groups design/bundle-groups.json --budget design/perf-budget.json \
  --compare reviews/<previous>_perf-<topic>/bundle.json \
  --json reviews/YYYY-MM-DD_perf-<topic>/bundle.json --md reviews/YYYY-MM-DD_perf-<topic>/bundle.md
```
Read the type table, the first-load group, the heaviest files and the flags (oversized images, WAV in the build, duplicates, source maps). Exit 1 = over budget. Run it after every art, audio or video change and show the delta.

✅ CHECKPOINT: any increase that breaks a weight cap before HD art, video or audio ships — show MB by type before and after and the first-load seconds on a slow connection; shown again at `GATE-DEPLOY` by `game-release`.

### 4. Measure in the right conditions (`references/measurement.md`)
Two kinds of numbers, never mixed:
- **Orientation** — headless, emulated phones, Playwright WebKit, busy machine, battery. Use only for same-machine before/after comparisons and functional checks; report only clearly bad numbers (over 2× the budget).
- **Measurement** — a visible, GPU-backed browser, window in front, AC power, lid open, idle machine, no screenshots, no other browser automation. Headless Chromium rasterizes canvas in software; a screenshot stalls a headless page about 0.1 s; a hidden embedded pane runs rAF at about 1 fps; a sleeping laptop ruins a run.

Machine pre-flight (`../game-studio/references/agents-and-budget.md` §5): `uptime`, `pmset -g batt`, `pgrep -fl 'predeploy|playwright'`. Then per level or screen:
```bash
nice -n 15 node <skill-base>/scripts/perf_probe.mjs --root . --url http://localhost:5173/ \
  --channel chrome --goto level --params '{"level":6,"bot":"auto"}' --label night-6 \
  --seconds 90 --budget design/perf-budget.json --profile desktop \
  --out reviews/YYYY-MM-DD_perf-<topic>
```
`bot` is a persona the game exports, or `"auto"` (the first one; debug contract). An unknown `--goto` screen or a missing `goto` is exit 2 with nothing measured. If a browser script says Playwright not found, run `python3 <skill-base>/../game-studio/scripts/env_check.py --root .`. The probe labels its own run `MEASUREMENT` or `ORIENTATION` with the reasons (software GPU renderer, battery, hidden page, sleep inside the run, load per core over 0.75, emulation, WebKit). Exit 1 = over budget; `--strict` exits 3 on orientation. Measure the level with the most entities alive (the bot that lets the most enemies live), and the scene changes (Go → first live frame).

✅ CHECKPOINT: a measurement slot on the user's side when the numbers matter — "3–4 minutes of a visible Chrome window on mains power, lid open" and, for phone claims, the oldest phone available or an iOS simulator (~30 minutes). Never present orientation numbers as the answer.

⛔ GATE-WAVE: before an overnight or multi-hour series of probes — runs, duration, machine plan (power, keep-awake with `caffeinate`, one browser at a time), what it produces. Check the sleep log afterwards (`pmset -g log | grep -E ' Sleep | Wake '`).

### 5. Trace before fixing (`references/tracing.md`)
Never fix a guessed cause. Add the dev-only span trace (`traced(name, fn)` into a ring buffer, exposed as `window.__game.trace.spans()`), wrap bakes, decodes, texture paints, loading steps, update and render, and re-run the probe. The report gets a table: cause → longest frame → when (loading / warmup / play). Frames with no game spans are `browser` (style, layout, paint, decode, GC, raster). In the source project the working hypothesis was "cards and first sprite bakes"; the trace showed a single lazy bake of a large effect sprite, 1.1–1.8 s, twice per battle.

### 6. Fix by cause, one cause at a time
| Cause in the trace | Fix (reference) |
|---|---|
| Lazy first-use bake mid-play | Prebake behind the loader in per-frame slices (`references/loading-and-baking.md` §2–§4) |
| Loader freezes the previous screen, percent jumps or stalls | Work-unit percent, ~25 ms slices, CSS-animated bar (§1–§3) |
| `getImageData` in a bake or frame | Precompute at build time or read once on the first displayed frame (§6) |
| Memory climbs after window resizes | One cached size per key, quantized scale, debounced repaint (§7) |
| Too many entities or particles | Entity cap; merge popups and cap particles (`references/budgets.md` §4) |
| Per-frame `ctx.filter`, gradients per particle, `shadowBlur`, DOM writes every frame | Move to bake time; DOM only on simulation events (`references/budgets.md` §3) |
| Heavy download blocks the first screen | Compress, split per level, preload the next screen, still fallback with identical framing (`references/assets-and-network.md`) |
| Decoded audio memory | Only the playing theme decoded (`../game-audio/references/loudness-and-formats.md` §6) |
| Quality drops and stays low | Governor rules (step 7) |

After each fix: re-run the same probe in the same conditions; run the pixel-identity check for every bake you touched (`references/loading-and-baking.md` §5) — reordering or lazifying bakes silently changed the look of three towers in the source project. If pixels change on purpose, ⛔ GATE-BASELINE through `game-testing`.

⛔ GATE-SCOPE: a fix that removes or simplifies content the user did not strike (fewer backdrop details, video replaced by stills, lower art resolution visible at real size, fewer enemies) — show before/after at real size and what the player loses.

### 7. Quality governors that recover (`references/quality-governor.md`)
If the game adapts quality to frame time: exclude known heavy frames (bakes, loader steps, frames over ~90 ms), hold judgement during intentional slow work and during its own rebake, require several seconds of sustained slowness, at most one change per scene, step back up after stable frames, and scope tiers per screen type so story screens never inherit a gameplay downgrade. A one-way governor once blurred the story screens for the rest of a visit; a self-triggered rebake cascade dropped high → medium → low in 4–5 s. Log every tier change; the probe reports them.

### 8. WebKit/Safari graphics loss (`references/webkit-gpu-loss.md`)
In WebKit (Safari on Mac, iPhone, iPad, and almost every browser on iPhone) the GPU process can die: every 2D canvas goes blank for good, no `contextlost` event, no console error, `getImageData` may throw. Do this before the first public release of a canvas-heavy game:
1. Brief the user in player terms first (`templates/platform-issue.md`): who is affected, triggers, what the player sees, frequency (unknown — say so), the fix options with cost.
2. Copy `<skill-base>/scripts/gpu_watchdog.js` into `game/src/vendor/` (note the plugin version in a comment). Call `wd.tick(now)` at the start of every frame; route the fatal-error path through `wd.sure(err)`; in Chromium and Firefox use `wd.watchCanvas(canvas)` instead of readbacks. The watchdog's `onLoss` calls the game's own loss handler (`onLoss: (info) => gpuLost(info.reason)`) — the function the debug contract exposes as `__game.gpuLost` under `?test=1`; never route it through `window.__game`, absent in normal play. The handler also sets `state().gpu = { lost, count, reason }`.
3. On loss (`gpuLost`): stop the loop, suspend audio and keep it suspended on tab return, block input, show the message with one Reload; Reload stores `{screen, level}` in `sessionStorage`; at boot `takeResumePoint()` returns it once if younger than ~20 s and the game routes back (level from its start, or the hub). With many module-level caches, a reload is the minimal reliable recovery.

✅ CHECKPOINT: the message — title, hedged cause, 2–3 tips, what the player loses ("the level starts again"), the button label, and "show it every time?" (draft with `templates/failure-message.md`). The user owns the wording; the copy and behavior are recorded in `design/ui-spec.md` §15 (`game-ux-ui`), the strings in `design/script/` (`game-writing`). In the source project a silent auto-reload was built and verified, then replaced the same day because the user wanted a message with tips, every time.

⛔ GATE-SCOPE: resuming mid-level (cache resets or a seed plus input log) — a large job; say what it costs.

4. Test: in Playwright WebKit, kill only the test browser's GPU process mid-level and on the loader; assert the message within ~2 s (≈ 1 s when the canvas turns transparent), audio stays suspended, taps do not reach the game, Reload returns to the same level. Then have an independent reviewer (a fresh helper or the `game-fresh-eyes` agent) trace every recovery path (`references/webkit-gpu-loss.md` §6).

### 9. Mobile: low-end devices, DPR caps, heat (`references/mobile.md`)
Pick a quality tier at boot from cores, memory hints and a short frame sample; cap the canvas backing store by DPR per tier (2 / 1.5 / 1); keep baked art per level well under the phone budget; respect iOS canvas limits (per-canvas area and a total canvas memory cap); test a 10-minute session for thermal throttling (fps at minute 1 vs minute 10). A new phone says nothing about old ones.

✅ CHECKPOINT: the real-device check before launch — the oldest iPhone and Android phone available, 10 minutes each, with the list in `references/mobile.md` §6.

### 10. Report and hand off
Fill `templates/perf-report.md`: verdict first; conditions block; per-level table (loader, Go → first live frame, longest frame, frames > 50 ms, p95/p99, fps at peak entities, memory start/end, tier changes); cause table; pixel-identity result; weight by type with delta; and three closing lists — **verified by experiment**, **verified by code only**, **not tested on real devices**. Tag every claim `[measured]` / `[by code]` / `[not checked]` (`../game-studio/references/evidence-and-reports.md`).

### Genre notes
- **Tower defense / strategy:** the peak is the last waves of the last level; cap entities and merge combat text. Example (fictional) — Fog Watch: measure night 6, waves 7–8.
- **Platformer / runner / arcade:** input latency and steady frames matter more than loader time; zero hitches during a run; preload the next section during a checkpoint.
- **Puzzle / idle / clicker:** idle CPU and battery matter: pause rAF when nothing moves; cap offline-progress math; long sessions → test memory growth over 30 minutes.
- **Card / turn-based:** no "bot plays the level" timing — measure draw and play animations, hand re-layout and idle CPU between turns.
- **Narrative / visual novel:** heavy images and audio, little CPU: per-chapter lazy loading, image decode before a scene starts, no blank frame between scenes.
- **3D (WebGL/WebGPU):** draw calls, texture memory and shader compile hitches; compressed textures (KTX2), glTF geometry compression, shader warm-up behind the loader; context loss events exist there — handle it: `preventDefault()` on `webglcontextlost` (or the engine's event), pause the game and audio, show the failure message (`templates/failure-message.md`), rebuild textures, buffers and shaders on `webglcontextrestored` and return to the same level; the WebKit watchdog (step 8) is for 2D canvas.

## Rules that prevent expensive mistakes

1. **Numbers only from a visible GPU browser on AC power, without screenshots.** Why: a first headless report read 17–32 fps where the game ran 60; a real GPU Chrome later gave 119 fps, p95 9.2 ms; the screenshots themselves stalled the page and tripped the game's quality governor. How: `perf_probe.mjs` (headed, `--channel chrome`), its MEASUREMENT/ORIENTATION label, load average and power next to every number.
2. **Trace before fixing.** Why: the guessed cause was wrong; the real one was a 1.1–1.8 s lazy bake of one rarely seen effect. How: dev-only spans, cause table, then fixes.
3. **Prebake behind a loader, in slices, with an honest percent.** Why: after slicing, the longest battle frame went from up to 1.76 s to about 75 ms and frames over 50 ms per battle from 20–49 to 2–5; the loader took about 3 s on a laptop. How: work units, ~25 ms per frame, percent only grows and ends at 100, CSS-animated bar.
4. **Prebaking trades hitches for memory — budget both.** Why: baked arenas added 2–36 MB each; a phone-sized run peaked at 88 MB against a 96 MB budget. How: asset groups with bake time and MB; prebake what appears in the first minute or causes a frame over 50 ms; free on level exit; reuse on quick restart.
5. **Measure procedural assets as bake plus first draw of every state.** Why: a benchmark said 95 ms and 4.6 MB; the truth with lazy sub-sprites was 277 ms and 13.7 MB. How: render every form, direction and animation moment once in the benchmark; minimum of ~12 rounds.
6. **No pixel readbacks in bakes or frames.** Why: `getImageData` forces the GPU to finish queued work: +14–28 ms per bake in WebKit, +36–117 ms in software-rendered Chromium. How: precompute at build time or read once on the first displayed frame; the one sanctioned readback is the WebKit sentinel.
7. **Pixel identity is part of done for any bake change.** Why: lazifying tower bakes changed three towers' look; a second bake in the same process differed. How: hash baked outputs before and after, each build in a fresh process, documented tolerance.
8. **Never cache rendered canvases per window size without eviction.** Why: one window drag left 46 cached canvases holding 858 MB. How: one size per key, quantized scale, debounce ~0.2 s.
9. **Quality governors must recover.** Why: a one-way downgrade blurred story screens for the whole visit; rebakes triggered further downgrades. How: step 7.
10. **WebKit can blank every canvas silently — detect it yourself.** Why: killing the GPU process left 35 of 37 icons blank and a black battlefield; WebKit fires no `contextlost` for 2D canvases (as of Dec 2026). How: `gpu_watchdog.js` sentinel (median read cost 0 ms, max 2 ms over 240 reads), message, resume.
11. **Show a message, never reload silently; the user owns the wording.** Why: the user chose a help message with tips, shown every time, over a working silent reload. How: step 8 checkpoint.
12. **Recovery code needs an independent path review.** Why: a review of the first version found an unbounded resume wait, a flag never reset (frozen game, no message), a wrong message without storage, and audio resuming under the message. How: `references/webkit-gpu-loss.md` §6 checklist, a test per finding.
13. **Track weight per asset type after every art change.** Why: a build grew from 2.4 MB (code-drawn) to over 30 MB once HD art and video arrived, and the title screen waited 2.5 s for one 2.8 MB file. How: `bundle_report.py` with groups, a still fallback with identical framing, preload the next screen.
14. **End every report with verified / code only / not tested.** Why: automation WebKit is not iPhone Safari; overclaiming ships unsolved mobile bugs. How: three lists in every report; real devices named.

## Failure modes → do this instead

| Symptom | Instead |
|---|---|
| fps 17–32 and quality "low" in a test report | Separate perf runs: headed GPU browser, no screenshots, AC power, idle machine (rule 1) |
| Overnight run numbers look random | Check the sleep log; keep-awake with power; discard runs that overlap a sleep |
| Fix shipped for the guessed cause, hitch remains | Trace first; cause table (rule 2) |
| 0.5–1.8 s freeze when a level starts or mid-level | Prebake behind the sliced loader (rule 3) |
| Loader bar stuck at 0 %, then jumps to 100 % | Percent counts work units; bar animated by CSS transform; first slice in the first frame |
| Benchmarks say cheap, gameplay hitches | Bake + first draw of every state (rule 5) |
| Art subtly changed after a speed refactor | Pixel-identity check in fresh processes (rule 7) |
| Memory climbs to hundreds of MB after resizes | Cache eviction per size (rule 8) |
| Quality drops on a fast machine and never comes back | Governor exclusions, hold, recovery, per-screen tiers (rule 9) |
| Black field and blank icons in Safari, empty console | Sentinel watchdog, message, resume (rules 10–11) |
| try/catch around a rare canvas exception, problem returns bigger | Reproduce the environment event (GPU process kill, memory pressure, tab switch) before patching the line |
| Recovery overlay shows, but audio returns after a tab switch | Keep audio suspended while lost; path review (rule 12) |
| "It was better before" after a fix | Establish which build the user sees: live deploy vs local; compare both |
| First screen waits for one heavy file | Still fallback after ~2.5 s, crossfade, clocks start at the first live frame |
| Bundle doubles after an art batch, nobody noticed | `bundle_report.py --compare` after every art change (rule 13) |
| "Works on my new iPhone" | Oldest phone available; the new one says nothing about old ones |
| Viewport walk used to judge smoothness | It takes screenshots: layout only; timing only with `perf_probe.mjs` |

## Definition of done

- [ ] Performance budget (`design/engine.md` §6.13) agreed and mirrored in `design/perf-budget.json`; Locks row `| design/perf-budget.json | vN | checkpoint: performance budget | D-### | locked |`.
- [ ] Bundle report with weight by type, first-load group and delta; within caps or the increase approved at a checkpoint.
- [ ] Every level loads behind a loader whose percent only grows and ends at 100; no lazy first-use bakes left (trace shows no bake spans during play).
- [ ] Longest frame, frames > 50 ms, p90/p95/p99 per level measured with `perf_probe.mjs` labeled MEASUREMENT; orientation numbers labeled as such.
- [ ] Previous screen never freezes over ~50 ms on a scene change (measured).
- [ ] Peak entities within the cap; fps measured at the peak.
- [ ] Memory per level logged at start and end; phone peak under budget; decoded audio counted (link to `game-audio`).
- [ ] Pixel-identity check passed for every bake the work touched.
- [ ] No `getImageData` in bake paths or the frame loop, except the WebKit sentinel.
- [ ] Quality governor excludes bake frames, holds during its own rebakes, recovers, logs changes; story screens stay at full density (or listed as open).
- [ ] WebKit watchdog wired; the user approved the message and its frequency; the GPU-kill test shows the message within ~2 s (≈ 1 s when the canvas turns transparent); Reload returns to the same level or hub; audio and input stay stopped; independent path review done.
- [ ] Report written with verified / code only / not tested lists; rollback recipe for every code change.

## Handoff

- **STATUS:** log entry per pass — what changed for the player, numbers with conditions, files, checks, not checked (real devices named), rollback; `Live` vs `local only` line; Locks row `design/perf-budget.json` (`checkpoint: performance budget`); waiting items (measurement slots, message wording, open trade-offs).
- **DECISIONS:** budget, weight increases, message wording and frequency, scope cuts, mid-level resume (if asked) — with the user's words.
- **TASTE:** UI section — the user's reactions to the loader and the failure message (e.g. "message every time, casual title").
- **Decided by me (veto-able):** prebake vs lazy per asset group, slice sizes, tier thresholds — listed in the report.
- **Next:** `game-testing` adds the GPU-kill test and the perf probe to its suites; `game-release` runs the release check and asks `GATE-DEPLOY`; `game-goal-metrics` may add `loading_done` and `gfx_lost` events to learn real-world frequency.

## References

- `references/measurement.md` — orientation vs measurement, conditions, the probe's options and output, asking the user for a GPU slot, reading results.
- `references/tracing.md` — the dev-only span trace, attribution, the cause table, why not the DevTools profiler.
- `references/loading-and-baking.md` — honest-percent loader, bake queue with time slices, prebake list, restart reuse, pixel identity, readbacks, cache eviction, benchmarking bakes.
- `references/budgets.md` — what to budget and starting numbers per device class and genre, forbidden per-frame calls, entity caps, combat-text merging.
- `references/assets-and-network.md` — image formats (dated support), atlases, audio and video weight, lazy loading per level, preloading, still fallbacks, HTTP compression and caching, 3D textures.
- `references/quality-governor.md` — tiers, the governor rules, a code sketch, the checks.
- `references/webkit-gpu-loss.md` — facts, integration of `gpu_watchdog.js`, the message, resume, the GPU-kill test, the path-review checklist.
- `references/mobile.md` — device tiers, DPR caps, iOS canvas limits, thermal throttling, the real-device checklist.
- `references/debug-hooks.md` — the optional perf extensions of the debug contract that the scripts read.
- `references/benchmarks.md` — anonymized numbers from the source project for planning.
- `templates/` — `perf-report.md`, `perf-budget.md`, `perf-budget.example.json`, `bundle-groups.example.json`, `platform-issue.md`, `failure-message.md`.
- `scripts/` — `perf_probe.mjs` (frame times, loader, memory, attribution, run validity), `bundle_report.py` (weight by type and group, flags, budget, delta), `gpu_watchdog.js` (runtime sentinel, message, resume); each has `--help` or a usage header.
