# Benchmarks — anonymized numbers for planning

From one 2D canvas tower-defense with a story, built over several weeks by a non-developer directing Claude Code (Nov–Dec 2026). Machine and browser behavior drift; use these as orders of magnitude, not targets. "Phone" means phone-sized runs in a desktop browser unless a real device is named.

## Effects of fixes

| Change | Before → after |
|---|---|
| Prebake behind a sliced loader | Longest battle frame 157–1,762 ms → 58–75 ms; frames > 50 ms per battle 20–49 → 2–5 (phone-sized runs 0) |
| Loader length after the change | 2.9–3.5 s laptop, 1.5–2.3 s phone-sized; quick restart from pause 0.08 s |
| Memory cost of prebaking | +2–36 MB per arena (59–132 MB laptop, 38–85 MB phone-sized) |
| Entity cap 60 | Finale 60 fps, p95 19 ms at 60–75 enemies (WebKit, laptop window at DPR 2) |
| Merging combat text, capping particles | 30 → 2 popups, 434 → 122 particles in one dense scene; 10–20 % faster frames there |
| Readback moved out of a bake | Removed +14–28 ms (WebKit) / +36–117 ms (software Chromium) per bake |

## Costs of mistakes

| Mistake | Cost |
|---|---|
| One lazy bake of a large effect sprite | 1.1–1.8 s freeze, twice per battle |
| Baking a live story scene in one piece | 140–225 ms freeze of the previous screen |
| Benchmark without first draws | Measured 95 ms / 4.6 MB vs real 277 ms / 13.7 MB |
| Canvas cache per window size, no eviction | 858 MB after one window drag |
| Governor judging its own rebakes | high → medium → low in 4–5 s |
| Measuring with screenshots in headless | 17–32 fps reported vs 60 real; real GPU Chrome 119 fps, p95 9.2 ms |
| Decoded audio, all effects plus themes | ~80 MB (112 MB during a theme crossfade) vs ~45 MB for synthesized audio |

## Weight

| Stage of the build | Weight |
|---|---|
| All art drawn in code | 2.4 MB |
| Concept art and video added | 9.3 MB |
| HD art | 25.2 MB (images 21.7 MB, video 10.3 MB) |
| Video replaced by vector scenes | 30–32 MB total; vector scenes 17.9 MB on disk, 4.65 MB gzip |

## Graphics-loss watchdog

| Item | Number |
|---|---|
| Sentinel read cost over 240 reads | median 0 ms, p95 1 ms, max 2 ms |
| Detection to message | 0.24–1.3 s |
| Caches without a reset found by reading the code | about 15 |
| Holes found by an independent path review | 4, plus one missed error path |

## Time

| Item | Time |
|---|---|
| A visible GPU Chrome run on the user's machine | 3–4 minutes of the user's time |
| iOS simulator setup and run | ~30 minutes |
| A silent auto-reload built and verified, then replaced by the user's message design | ~75 minutes, same day |
| The release check that includes the perf suite (owned by `game-release`) | about 2 hours, one browser at a time |

Model usage: performance work is mostly scripts and one lead session; the costly part is browser time on the machine, not tokens. Long or overnight runs go through `GATE-WAVE` (`../../game-studio/references/agents-and-budget.md`).
