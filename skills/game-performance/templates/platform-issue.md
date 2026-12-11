<!-- Platform issue brief — player terms first, implementation detail last.
     Put it inside the perf report or save as reviews/YYYY-MM-DD_perf-platform-<issue>.md.
     Write in the user's language. The example is fictional (Fog Watch). -->

# Platform issue — <short name, e.g. "graphics can vanish in Safari and on iPhones">

## Who is affected
<Browsers and devices: e.g. Safari on iPhone, iPad and Mac, and almost every browser on iPhone (they share the engine). More likely on older phones with little memory and many tabs open.>

## When it happens (triggers)
<Browser engine · free device memory · what else is open · OS version · the game's own memory use (baked art, decoded audio) · tab switches>

## What the player sees
<e.g. The harbor turns black and the tower icons go blank in the middle of a night; the fog keeps moving and sounds keep playing; nothing comes back until the page is reloaded.>

## How often
<Known frequency, or "unknown" + how to learn it: e.g. an optional gfx_lost analytics event (game-goal-metrics); seen in about 1 of 3–4 automated test runs, never yet on a real phone.>

## 10-minute check on the oldest device
1. <Open the game on the oldest iPhone available, with 10 other tabs open.>
2. <Play night 6 to wave 8; switch apps for 30 s and back.>
3. <Note: any black or blank graphics? did the message appear? did Reload return to the night?>

## Options
| Option | What the player gets | What it loses | Cost |
|---|---|---|---|
| <A. Detect + message with tips + Reload to the same level (Recommended)> | <Clear help; back in the same night> | <The night restarts from wave 1> | <~half a day + test> |
| <B. Silent reload> | <No message> | <Confusing; can repeat the failure> | <similar> |
| <C. Resume mid-level> | <No lost progress> | <—> | <large: cache resets or seed + input log> |
| <D. Do nothing> | <—> | <Black screen with no explanation> | <0> |

## The user's decision
<«user's words, verbatim»> — D-0xx · show the message: <every time | once per session>

## Tests added
- <GPU-process kill mid-level and on the loader (Playwright WebKit) — message within ~2 s (≈ 1 s when the canvas turns transparent), Reload returns, audio stays suspended>
- <Path review findings → one test each>
