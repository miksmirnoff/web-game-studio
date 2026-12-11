# Lever comparison — <symptom> — <YYYY-MM-DD>

<!-- Choosing a balance fix (game-testing references/difficulty.md §10). Every lever is a patch run in the lab; nothing is baked until the user (or the agreed rule) picks one. -->

**Symptom metric:** <e.g. finale tower burnouts per run (instrumented: which enemy destroyed each tower)>
**Verdict:** <recommended lever and why, one alternative>

## Levers
| Lever | Patch file | Runs per cell |
|---|---|---|
| <tower durability ×1.5> | `game/tests/lab/durability-1.5.json` | <200> |

## Lever × level (before → after)
| Lever | Level 1 | Level 2 | … | Finale | Side effects |
|---|---|---|---|---|---|
| <durability ×2> | <…> | <…> | | <75 → 33 burnouts> | <none observed> |

## After choosing
- Economy re-measured: <income vs spend per level>
- Peak enemies on screen: <…> (frame rate at that peak → game-performance)
- Full report re-run: <reviews/…/balance.md>

## Patches
| Patch | Apply | Revert | Status |
|---|---|---|---|
| `game/tests/lab/<…>.json` | `--patch game/tests/lab/<…>.json` (lab) / <data edit> | <…> | <chosen / Not in the game> |
