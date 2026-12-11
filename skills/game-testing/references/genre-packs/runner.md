# Genre pack — endless or level runner

General practice (not from the source project). Use with `../difficulty.md`.

## Fairness of generated chunks

- Every generated chunk sequence is passable: simulate the expert at the current speed over 10,000 seeded chunk sequences; any death of the expert is an unfair sequence — log its seed.
- Reaction windows: for each obstacle, the time between it becoming visible and the last moment to react, at the current speed and the smallest viewport (a narrow phone shows less ahead). Flag windows under the novice's reaction time.
- Speed ramp: plot reaction windows over run time; the ramp should end before windows fall below the expert's limit.

## Personas

| Persona | Model |
|---|---|
| novice | Reaction 350–500 ms, sometimes picks the wrong lane under pressure (5–10% per decision) |
| average | Reaction 250 ms, rare errors |
| expert | Reaction 150 ms, no errors |

## What to report

Distance or time distribution per persona (median, p10, p90), cause of death by obstacle type, first death time for the novice (target: after the first 30–60 s for casual), share of runs ending at the same obstacle type (a sign of one unfair pattern).

In the adapter: `won` is always false, `timeMs` the run length, `extras.distance` and `extras.firstDeathMs` per run, the cause of death as a string field → `--group-by cause`; bands use `metric: "extras.distance.p50"` (and `.p10`). Win-rate columns read 0 % by design in an endless game — ignore them.

## Browser checks

Swipe and tap recognition on touch viewports; pause on tab switch and on phone lock; resume does not kill the player.
