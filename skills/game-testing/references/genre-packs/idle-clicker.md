# Genre pack — idle / clicker

General practice (not from the source project). Use with `../difficulty.md` (sample sizes matter less here: the economy is mostly deterministic).

## Simulate the economy in fast-forward

The adapter runs the economy for simulated hours in seconds: a persona buys according to a policy, the run reports time to each milestone. `won` can mean "reached milestone M within the session target"; put milestone times in extras (`tMilestone1`, `tMilestone2`, …).

## Personas

| Persona | Model |
|---|---|
| novice | Clicks for the first minutes, buys the cheapest visible upgrade, checks back every 30–60 minutes of real time, ignores prestige until prompted |
| average | Buys the best cost-per-income upgrade, returns every 15–30 minutes |
| expert | Optimal purchase order, prestige at the optimal time |

## What to check

- Time to each milestone per persona against the design's pacing curve; no wall where income growth stalls for longer than the design allows.
- Offline progress: closing for 8 hours and reopening gives the intended amount (and caps).
- Number formatting and overflow: values past 1e15 and 1e308 (use a big-number library early); text fit of the longest formatted number at the smallest viewport.
- Prestige: the first reset arrives when the design says and feels worth it (gain multiplier vs time lost).
- Save migration: an old save loads after an update.

## Bands (starting proposal)

Novice reaches the first prestige within the design's target ±25%; no stall over 20 minutes in the first hour of active play.
