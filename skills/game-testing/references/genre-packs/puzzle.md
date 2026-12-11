# Genre pack — puzzle

General practice (not from the source project). Use with `../difficulty.md` and `../clarity-and-playtest.md` — in puzzles, clarity is most of difficulty.

## Solvability before difficulty

- Every level is solvable: a solver (breadth-first or A* over states) or a recorded solution replayed headless in CI; the adapter's `run()` returns `won` from the solver for the expert persona.
- Uniqueness when the design needs it (logic puzzles): the solver counts solutions.
- No dead ends unless intended: from every reachable state, a solution still exists or the game offers undo/restart.
- Minimal moves per level: the solver's shortest solution — a stable difficulty proxy.

## Difficulty proxies

Shortest solution length, branching factor (legal moves per state), the number of states the solver explores, how many distinct rules the solution uses, and whether it needs a rule introduced in this level. Plot them by level: the curve should rise with plateaus after each new rule.

## Personas

| Persona | Model |
|---|---|
| novice | Greedy-random: prefers moves that look like progress, random among ties, gives up after a move budget (e.g. 3× the shortest solution); uses a hint when stuck if hints exist |
| average | Limited lookahead (2–3 moves) |
| expert | The solver |

Calibrate the novice's move budget and hint use against observed sessions (time to solve, hints used, restarts).

## Bands (starting proposal)

Novice solves each of the first 5 levels within the budget ≥ 90%; no level after the tutorial where the novice rate drops more than 25 points from the previous one unless it introduces a rule and the next level re-teaches it.

## Human checks

Time to solve per level and hint use per level from 2–3 real players; the retell test for each new rule ("what does the blue tile do?").
