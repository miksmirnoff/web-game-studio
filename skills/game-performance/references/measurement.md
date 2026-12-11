# Measurement — conditions, the probe, reading the numbers

Open before any timing run. The rule behind everything here is studio rule 9 (`../../game-studio/references/studio-rules.md`): frame times only in a visible GPU browser on AC power, without screenshots during measurement, with the load average next to every number.

## 1. Two kinds of numbers

| Kind | Conditions | Allowed use |
|---|---|---|
| **Measurement** | Visible (headed) browser with a hardware GPU, window in front, AC power, lid open, idle machine (load per core ≤ 0.75), no screenshots, no other browser automation, no sleep during the run, a real device for phone claims | Absolute claims: "night 6 runs at p95 14 ms on a laptop", budget pass/fail |
| **Orientation** | Anything else: headless, software GPU renderer, battery, busy machine, device emulation, Playwright WebKit, embedded preview panes | Same-machine, same-engine before/after comparisons; functional checks; flagging numbers more than 2× over budget, then confirming them in a measurement run |

`perf_probe.mjs` labels every run itself and lists the reasons. Never quote an orientation number as the answer to "is it smooth?".

Why each condition matters (source-project facts, Nov–Dec 2026; browser behavior drifts — re-check):
- **Headless Chromium rasterizes canvas on the CPU (SwiftShader).** One profile showed 13.4 ms of "script" per frame that was really native `restore()` after `drawImage` in software raster; real JS cost was 0.5–1 ms. Headless gave 44–120 fps where a GPU Chrome on a 120 Hz laptop gave 119 fps, p95 9.2 ms.
- **Screenshots stall a page for about 85–100 ms.** The game's quality governor saw those as slow frames and dropped quality; the first finale measurement read 17–32 fps, the real figure was 60 fps.
- **Headless WebKit stalls by itself for 0.1–0.6 s** and ran loader work 2.0–4.4× slower than headless Chromium. It is not Safari and not an iPhone.
- **Hidden embedded preview panes** run requestAnimationFrame at about 1 fps, drop clicks and time out scripts.
- **Machine load**: the same scene gave 61–68 fps on a quiet machine and 47–55 at load average 6–7. A performance test failed 83 of 84 runs under load and passed 84 of 84 quietly.
- **Sleep**: several overnight runs were ruined by the laptop sleeping; read the sleep log before suspecting the code.

## 2. Pre-flight (macOS; Linux in brackets)

```sh
uptime                                    # load average vs core count
pmset -g batt                             # "AC Power"?          [upower -i $(upower -e | grep BAT)]
pgrep -fl 'predeploy|playwright'          # nothing else driving a browser
ps -axo pcpu,comm -r | head               # a video call at the top = the user is busy
```
Close other heavy apps if the user agrees. Mute: the probe passes `--mute-audio` to Chromium and calls `settings.set("music", 0)` / `("sfx", 0)`; WebKit relies on the game muting itself when `navigator.webdriver` is true. One browser on the machine at a time; prefix node with `nice -n 15` as everywhere in the plugin (the browser inherits it; on an otherwise idle machine it costs nothing).

## 3. The probe

```bash
nice -n 15 node <skill-base>/scripts/perf_probe.mjs --root . --url http://localhost:5173/ \
  --channel chrome --goto level --params '{"level":6,"bot":"auto"}' --label night-6 \
  --seconds 90 --warmup 2 --window 10 --long 50 \
  --budget design/perf-budget.json --profile desktop --out reviews/YYYY-MM-DD_perf-<topic>
```

| Option | Use |
|---|---|
| `--channel chrome` | Installed Google Chrome with the real GPU (Playwright's bundled Chromium also uses the GPU when headed; Chrome is closer to players) |
| `--headless` | Orientation only; the label says so |
| `--goto` + `--params` | Enter the level through `window.__game.goto(screenId, params)`; JSON inline or `@file.json`. `params.bot`: a persona the game exports, or `"auto"` (the first exported; registered in `../../game-engine/references/debug-contract.md`). An unknown screen or no `goto` → exit 2, nothing measured |
| `--test-param`, `--no-test-param` | The game installs `window.__game` only with `?test=1`; the probe adds it (default `test=1`). `--no-test-param` times the page as players open it (ready signal and frames only) |
| `--playwright <dir>` | Where Playwright lives if not in `<root>/node_modules` or `<root>/game/node_modules` |
| `--seconds`, `--warmup` | Measured window after the loader finishes plus warm-up. Long enough to reach the peak (Fog Watch, fictional: a night is ~4–5 min; measure waves 7–8 with a bot that speeds time or a debug param that starts late) |
| `--window` | Stats per N seconds (fps, median, p95, p99, longest, long frames, enemies, tier) |
| `--long` | Long-frame threshold, default 50 ms |
| `--quality` | Pin a tier (`settings.set("quality", …)`) for comparisons; leave unpinned to watch the governor |
| `--mobile`, `--viewport`, `--dpr` | Emulation for orientation and layout-dependent costs; not a phone |
| `--profile` | Budget profile in `design/perf-budget.json` (`desktop`, `phone`, …) |
| `--strict` | Exit 3 when the run is only orientation (use in automated suites) |
| `--summarize raw.json` | Recompute the report from a saved run (no browser) |

Turn-based and card games: there is no meaningful "bot plays the level" run; measure draw and play animations, hand re-layout and idle CPU between turns (open the screen with `--goto`, then play by hand in the headed window or let a scripted test hook act).

The probe never screenshots. It records every rAF timestamp inside the page and samples `state().perf` every 250 ms (50 ms during loading), so there are no round trips while measuring. In Chromium it also records Long Animation Frame entries (script attribution) when available. Output: `perf-<label>.json` (environment, raw frames, samples, spans, summary) and `perf-<label>.md` (verdict first).

For the user's own GPU slot: either the user runs the command above in their terminal, or starts the game in their Chrome and you add `?perf=1` behavior to the game that prints the same summary (see `debug-hooks.md` §4). Ask for 3–4 minutes, window in front, AC power, lid open.

## 4. Phones

- **Real devices** are the only measurement. iPhone: Safari Web Inspector (Mac → Develop menu → the device) shows timelines and memory; Android: `chrome://inspect` with USB debugging. Run the game's `?perf=1` overlay or summary to read p95 and longest frame on the device itself.
- **iOS simulator** on a Mac (~30 minutes to set up) checks WebKit behavior and layout, not phone GPU speed.
- **Emulation** (`--mobile`) checks touch paths and layout-dependent costs only.
- Ask for the oldest phone the user can reach; a new phone says nothing about old ones.

## 5. Reading the report

- **p95/p99 vs longest**: p95 tells how smooth it usually is; the longest frame and frames > 50 ms tell about hitches players notice. A good p95 with a 400 ms frame is still a defect.
- **fps at peak entities**: the lowest windowed fps among windows near the peak count; this is the number for "does the finale hold".
- **Loader** (printed only when a loader was observed through `state().perf.loading`): seconds, Go → first live frame, longest frame while loading (the previous screen must not freeze over ~50 ms), percent monotonic and ending at 100.
- **Tier changes**: any change mid-level on a fast machine is a governor bug until proven otherwise.
- **Memory**: `bakedMB` is the game's own count of baked canvases (width × height × 4 bytes); the JS heap is Chromium-only and excludes GPU memory. On iOS the binding limit is total canvas memory (`mobile.md` §3).
- **Gaps over 5 s** mean sleep, a hidden window or a debugger — the run is invalid.

## 6. Recording numbers

Every number in a report carries: browser and version, headed/headless, GPU renderer, window and DPR, power, load average, build fingerprint, live or local. Keep the raw JSON under `reviews/YYYY-MM-DD_perf-<topic>/`; a number without its raw file is `[not checked]`.
