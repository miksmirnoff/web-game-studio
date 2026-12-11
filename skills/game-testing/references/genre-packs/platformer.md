# Genre pack — platformer

General practice (not from the source project). Use with `../difficulty.md` (bands, noise, whole curve, rule changes) and `../layout-and-visual.md`.

## Determinism first

Physics must run on a fixed timestep with no frame-time-dependent paths, or the same inputs give different jumps on a fast and a slow machine. Prove it: record an input log (frame → buttons), replay it twice headless, compare final positions byte for byte. The adapter (`../sim-adapter.md`) replays input logs instead of thinking: `bot` names a recorded run or a simple policy.

## Personas

| Persona | Model |
|---|---|
| novice | Replays of real first attempts (record the user and testers with an input logger) plus reaction delay 250–400 ms and jump timing jitter ±3 frames |
| average | Reaction 180–250 ms, jitter ±2 frames, takes the obvious route |
| expert | Frame-perfect solver or the designer's speed route |

## What to measure per level and section

- Deaths per section and where (a heatmap over the level), first-try completion, completion within N attempts, time per section.
- Timing windows: for each required jump, the frame window in which pressing works (coyote time and jump buffering widen it). Flag any required window under ~6 frames at 60 fps for a casual audience.
- Reachability: every required platform reachable with the standard move set from where the player can stand (a solver or a sampled jump-arc check); no soft locks (states with no way forward and no death).
- Checkpoint spacing: the longest stretch a player must repeat after a death, in seconds.

## Bands (starting proposal, agent-proposed)

Novice: level 1 completed within 3 attempts ≥ 90%; no section with median deaths > 5 before the midpoint; checkpoint repeats ≤ 30 s. Expert: every level within 1–2 attempts.

## Browser checks

Input latency feel needs a human on a real device (keyboard, touch controls, gamepad if supported). Touch controls: thumb zones at the smallest landscape phone, no control under the system gesture areas.
