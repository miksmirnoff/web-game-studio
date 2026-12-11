# Difficulty — targets, personas, simulation, tuning

How to make "is it too hard?" a measured question with a finish line. The method comes from a multi-week 2D tower-defense project tuned by a non-developer creator with Claude Code, so its numbers are tower-defense numbers: open `genre-packs/<genre>.md` before you write bands — it says what a "level", a "win" and a "persona" mean in that genre. Script: `../scripts/balance_sim.mjs` (run it with `--help`).

**No simulation?** A seeded fixed-step simulation with bots is required only when the genre pack says balance matters (real-time, tower defense, roguelite, arcade, puzzle with fail states). Otherwise the contract is deterministic state plus a scripted smoke. Without a sim, the difficulty axis is a scripted check (the walk reaches every level or chapter and its fail state through `goto` and real input) plus human play, and the report carries the line "Not checked: difficulty by simulation (the game has no sim)".

## 1. Questions before the first pass (ask once, batched, with defaults)

| Question | Why | Default if unanswered |
|---|---|---|
| Who should beat the default difficulty on the first try: a first-time casual player or someone who plays this genre often? | Decides whose band the default mode serves | The concept's target player; for casual games, the novice |
| How long should one level and the whole game take? | Every pacing change is checked against it | The concept's session length |
| Out of ten players, how many should win level 1 first try, and how many the finale? | Turns taste into bands | Propose §2 bands, labeled as yours |
| Which browser and device do you play on? | Visual checks must match that engine and DPR | Ask; never assume |
| May I run muted test browsers, one at a time, while you work? | The machine is shared | Yes, muted, `nice -n 15` |
| Will you play the slice before I tune? | Bots cannot judge feel | Recommend yes |

Record the answers in DECISIONS; difficulty rules in the user's own words go to TASTE → Game feel ("look at the balance of the whole game, not only the level I lost").

## 2. Target bands

Write bands before tuning, per difficulty × persona × level, in `design/balance-targets.json` (machine) and the targets table of `design/balance.md` (human). Each band has a `source`: `user` or `agent-proposed`. The report repeats the source; an agent band never appears as the user's decision.

Starting proposal when the user gave no numbers (casual audience, default mode serves the novice). Tower-defense example — other genres start from their pack (a roguelite "level" is a run, not a stage):

| Mode | Persona | Level 1 | Middle levels | Finale |
|---|---|---|---|---|
| Easy | novice | ≥ 95% | ≥ 95% | ≥ 95% |
| Default | novice | ≥ 85% first try | falls smoothly (e.g. 60–80 → 45–65%), ≥ 80% within three tries | 45–60% first try, ≥ 80% within three |
| Default | average | ≥ 95% | 75–95% | 60–85% |
| Default | expert | ≥ 98% | ≥ 95% | ≥ 90% |
| Hard | expert | 85–95% | 65–85% | 45–65% |
| Roguelite run (default) | novice | — | whole-run win rate 5–15%; median run reaches about a third of the floors | — |

Shape rules: no cliff (more than ~25 points) between adjacent levels; the finale is the hardest level but reachable; time per level inside the concept's range.

When the last feedback was "too hard", lean every unconfirmed band and every steep parameter to the soft side; after "too easy", to the hard side. In the source project a helper picked the hard edge of an unconfirmed band right after the user had said the game was too hard, and level 1 became a coin flip.

✅ CHECKPOINT: show the bands with their source and ask for a yes or new numbers. Locks row: `| design/balance-targets.json | vN | checkpoint: balance targets | D-### | locked |`.

Example (fictional) — Fog Watch: 6 nights, 3 tower types, 8 waves per night, a new wave every 30 s, a night lasts about 4–5 minutes. Proposed bands: novice night 1 ≥ 85%, nights 2–5 from 75% down to 50%, night 6 45–60% first try; expert ≥ 95% everywhere on default; length band 4–5 minutes per night for the average persona.

## 3. Metrics the report must show

| Metric | Definition | What it tells you |
|---|---|---|
| First-try win rate | wins ÷ runs per cell, with the 95% interval | The headline number |
| Within three tries | 1 − (1 − p)³ (a lower bound: players learn) | Whether a wall is passable |
| Minutes | mean simulated minutes per run (p50, p90) | Pacing against the concept |
| Worst decile | lives left at the 10th percentile | How close the bad runs are |
| Outcome split | loss / damaged win / perfect win | Binary outcomes (§6) |
| Decisive wave | the wave with the lowest margin | Which wave to change |
| Leak points | where on the path enemies get through (5% steps) | Map or tower placement problem |
| Damage share | by source (towers, hero, abilities, traps) | Whether a hero or item does its job |
| Income vs spend | per wave | Economy starvation or flood |
| Peak live enemies | max on the field | Also a performance input for `game-performance` |
| Boss breakthrough | share of runs where the boss leaks | Boss placement and escort |

The adapter returns any of these as extra numeric fields; `balance_sim.mjs` averages them into the diagnostics table. Keep a "How to read it" section in every report — the user reads the report, not the code.

Measure every playable character every pass (character × level table, 60–100 runs each); aim for all characters within about 10 points. In the source project the reference hero was the first one — and the weakest from level 2 on — so waves tuned to it were trivial for the others (95–100%). Never choose the reference character because it is first.

## 4. Personas and the novice bot

The three names are game-testing's; the adapter maps each to one of the game's own bots and exports the names it supports (`personas`; `sim-adapter.md`). Pass only personas the adapter exports.

| Persona | Plays like (genre-neutral) | Tower-defense example | Use |
|---|---|---|---|
| novice | A first-time player: follows the tutorial's hint, keeps a safety margin, reacts in seconds, uses special moves about half as often as possible, ignores advanced mechanics | builds where the tutorial points, keeps about half a tower's price, buys about half the optional upgrades | The default difficulty's main band |
| average | Plays sensibly: spends promptly, takes the expected upgrades, uses abilities when ready | buys the expected upgrades, abilities on cooldown | Pacing and the middle band |
| expert | Optimal play for the genre | optimal placement, all upgrades, early wave calls | The hard mode and "can it be beaten at all" |
| diagnostic: idle, no-upgrades, lazy | Edge behavior | lazy = two tower types, then stops | Finds free wins and dominant strategies |

Calibrate the novice to real play: watch 1–2 first plays (or ask the user to) and write the observed habits as parameters. The habit numbers above came from two playtests — too few to be universal; re-calibrate per game.

**Audit the bots before believing them.** Log per run: spend by category, structures rebuilt, hero deaths and positions, ability use. Swap components between bots (bot A with bot B's upgrade logic) to isolate a cause. Add one regression test per bot fix. Source-project case: the reference bot repaired every broken wall (75 per battle, most of its budget), parked its hero on the road (19 deaths per battle) and threw the hero into crowds (22 deaths); the maximum bot overvalued one tower and lost a finale it should always win (10%). After the bot fixes: 19 walls, 9 deaths, and the maximum bot always won.

Real-time bots in the browser play worse at ×4 speed and vary with frame rate even when the simulation is deterministic; a novice may idle up to 90 s in preparation, which is not a hang. Measure balance headless; use browser bots only for flow tests.

## 5. Running, sample sizes and noise

- Seeds 1..N, the same for before and after, so differences are differences in the game.
- About 100 runs per cell for direction while tuning, 200+ for a verdict, 20–30 (`--quick`) only for early prototypes. Binomial noise near 50%: about ±10 points at 100 runs, ±7 at 200. Never act on a 1–5 point difference; when variants differ by less than the noise, pick by other criteria.
- Cost: a headless battle took about 0.1 s; 200 runs took 20–30 s on one thread; a full 200-run report took about 5 CPU minutes with no model usage. Up to 4 workers (`--workers 4`), under `nice -n 15`.
- One command regenerates the report; the tuning log in `design/balance.md` records every number change as old → new → why, with the before/after table.

## 6. Reading the result

1. Bands: which cells fail, and by how much compared with the ± interval (the report marks borderline cells).
2. Curve: plot first-try win rate by level per persona. A cliff between adjacent levels is a defect even when both cells pass.
3. **Binary outcomes** (losses and perfect wins with under 10% between): no number tweak produces graded results. Source case: on one level regular enemies never reached the exit and the boss reaching it zeroed the score; moving pads, +5–10% health per wave and payout cuts to ×0.85 or ×0.7 changed nothing across 16 variants; only a steep late-wave health ramp worked — and it broke the easy mode. Change the rule first (let regular enemies leak a little, cap boss damage, ramp late waves), test it with bots, then tune numbers.
4. Diagnostics: the decisive wave, leak points, damage share and income point to the lever.
5. Two personas in conflict: if every probe that lowers the expert below 100% drops the novice near zero (source: finale expert 67% / novice 2%; another probe novice 19% / expert 100%), one curve cannot serve both — offer the fork (§9).

## 7. One complaint, the whole curve

"The finale is too hard" means a full bots × levels × difficulties re-run and an intended curve, not a patch of the finale. Shared numbers (tower durability, enemy damage, density) move every level. Source case: novice first-try win rates were 100 / 95 / 27 / 0 / 0% across five battles while the expert won nearly everything; after a whole-game pass they were 100 / 67 / 58 / 45 / 50% (96 / 93 / 83 / 87% within three tries), tower burnouts in the finale fell from 75 to 19 and the share of strong enemies in it from 48% to 17%.

Order: state the intended curve → change shared numbers → then per-level composition → publish before/after for every cell (first try, within three, minutes, peaks).

## 8. Rule and pacing changes

Wave timing, spawn schedules, timers and win conditions invalidate tuned numbers. Implement the user's rule exactly, then in the same turn:
1. Run an in-memory experiment per level (`--patch`) before applying a global rule.
2. Report level length with the formula `waves × wave length + (waves − 1) × breather`, win rates and peaks, before and after (`balance_sim.mjs compare`).
3. List the tuned numbers that are now stale, and the level types where the rule breaks, in player terms ("in 7.5 minutes the player sees only 4 of 12 waves").
4. Offer compensations (fewer, bigger waves; shorter breathers) and let the user choose.

Source case: "start the next wave a fixed breather after the field is clear" made battles 1–3 2.1–2.8× longer, the game ran well past its length target, early battles trivial (separated waves halve peak pressure and double income per wave), and passing checks fell from 33 to 28 of 48. On timer-driven levels the same rule meant the player saw 4 of 12 waves and every bot won. Use `../templates/rule-change-impact.md`.

## 9. Modes, multipliers and the fork

- Per-level difficulty factors, found by bisecting each level against its band, read through one accessor (e.g. `difficultyFor(level, mode)`) by the engine, the bots and the UI text ("Enemy health ×1.2–2.1"); unit-test that the UI string derives from it. Duplicated constants make the UI lie.
- Win rate against a multiplier is a cliff. Source case, level 1: ×2.1 → 100%, ×2.2 → 90%, ×2.25 → 62%; finale: ×1.18 → 85%, ×1.2 → 67%, ×1.22 → 51%; one global ×1.3 gave 100% on level 1 and 10% at the finale. Sweep in steps of about 0.05 near the target (`--sweep key=start:end:step`; `--harder lower` when a smaller value is harder) and take the value one step softer than the hardest in-band value — the script's "soft side" pick.
- The fork: default = novice band, hard = expert band, easy = novice ≥ 95%. Show 2–3 probe results, the recommendation, one softer alternative with its numbers. After the split the hard mode is closed to the novice (level 1: 100 → 1%) — that is the intended result. ✅ CHECKPOINT.

## 10. Levers: lab first, bake once

When a symptom has several possible fixes:
1. Instrument the root cause if the game's events do not expose it (source: "which enemy destroyed this tower" had to be added first).
2. Run each lever as a patch (`--patch game/tests/lab/<lever>.json`, 60–200 runs) on all levels; tabulate effect and side effects (`../templates/lever-comparison.md`).
3. Recommend one with one alternative. Source case, finale tower burnouts: durability ×1.5 → 75 → 48; ×2 → 33; faster attack → 55 but one enemy traveled further; enemy damage ×0.6 → 49 and weaker against other matchups. Durability ×2 won because it changed no other behavior.
4. Bake only the chosen values into the game's data, re-run the full report, re-measure economy, peak enemies and the frame rate at that peak (`game-performance`).
5. Keep rejected options as patches labeled "Not in the game" in `design/balance.md`; prove each applies with `patch --dry-run` and document apply and revert.

## 11. The user's design domain

Wave lists, level structure, pacing exceptions, item roles, prices that ripple through every level, and economy sources are creative choices with large follow-up cost. Measure them, present the table and the cost of adopting, and list them under Open decisions — do not ship them. Examples from the source project: merging waves (−4 to −5 minutes per battle at nearly equal win rates) stayed a measured option; a trap item turned out to be the strongest anti-crowd weapon per coin (4× the unit tower), and repricing it would have re-tuned all five battles and changed what the item was for.

While a balance decision is pending, freeze balance: run the balance report before and after each bug fix; if a target cell moves, revert the fix, keep it as a diff with its tests parked, and add one line to the pending decision.

## 12. Tests around balance

- Simulation tests use small lab maps with numbers computable by hand and read tunables from the data files. A data validator reports broken rules as ERROR and numbers outside the balance corridor as WARNING after every data change. Source: one durability value was hard-coded in nine test places and broke after every pass.
- When a rule change breaks tests, list each one as "what it pinned → what it checks now" and prove the new assertions can fail by mutating a copy of the code (revert the rule, shorten a timer by one second). Sort test bugs from real defects before touching game code: of 17 failing tests left by an interrupted agent, most were test bugs (a shared mutable fixture, events not drained) and one was real (damage-over-time not cleared on death).

## 13. Report checklist

- Targets table with source; the run command and seeds; the per-difficulty tables; bands; cliffs; binary cells; diagnostics; character table; "How to read it".
- Tuning log entry: number old → new → why; before/after for every cell.
- Open decisions with measured tables and costs; experiments not in the game.
- Not checked: real players, rendering and input, real-time browser behavior, persona correctness beyond the audited logs.
- Run the `game-balance-analyst` agent; mention its result in the report.
