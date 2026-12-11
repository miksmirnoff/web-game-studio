# Rule change impact — <rule name> — <YYYY-MM-DD>

<!-- For any pacing or rule change (game-testing references/difficulty.md §8). Implement the user's rule exactly, then fill this in the same turn. -->

**The rule, in the user's words:** «<…>» (<D-0NN or chat, date>)
**Verdict:** <e.g. "Implemented. Levels 1–3 become 2.1–2.8× longer; the whole game 30 → 52 min against a 35-min target; 3 options below">

## Length per level
Formula: waves × wave length + (waves − 1) × breather

| Level | Waves | Before (min) | After (min) | × | Target |
|---|---|---|---|---|---|

## Difficulty per level (balance_sim compare, seeds 1..<N>)
| Level | Persona | Win before → after | Peak enemies before → after | Note |
|---|---|---|---|---|

## Where the rule breaks (in player terms)
- <e.g. "on timer-driven levels the player sees only 4 of 12 waves and never meets the late enemies">

## Stale numbers
- <tuned values that assumed the old rule>

## Options for the follow-up pass
| Option | Effect (measured) | Cost | Recommendation |
|---|---|---|---|
| <fewer, bigger waves> | <…> | <…> | <recommended because …> |
| <shorter breather> | <…> | <…> | |
| <exception for level type X> | <…> | <…> | |

## Tests rewritten
| Test | Pinned before | Checks now | Mutation that makes it fail |
|---|---|---|---|

## Waiting for you
1. <one question, one recommendation>
