# Genre pack — roguelite

General practice (not from the source project). Use with `../difficulty.md`; variance is the main subject here.

## Runs are seeds

Every run is a seed (map, items, enemies). The adapter takes the seed and a persona and returns `won`, the floor reached and the build taken. Use many seeds (1,000+ per persona for distribution questions; 200 per cell for band verdicts).

## What to measure

- Win rate and floor-reached distribution per persona, per character or class, and per starting item.
- Seed variance: share of seeds the expert loses (unwinnable seeds should be near 0); share of seeds the novice wins (free wins).
- Item and synergy outliers: win rate when an item was picked vs not (a strong outlier is a dominant strategy); never-picked items. Have `run()` return the picks as an array (`picks: ["card-17", "relic-3"]`) and run `balance_sim.mjs run … --group-by picks`: the report gives win rate with and without each value. It is a correlation (winning runs see more picks), so confirm an outlier with a lab patch that removes or weakens the item.
- Run length against the session target; death causes by floor.

## Personas

| Persona | Model |
|---|---|
| novice | Picks items by rarity color or at random, avoids optional fights, does not plan builds |
| average | Picks by a simple value table, takes some risks |
| expert | Builds toward known synergies, plays optimal fights |

The adapter maps these names to the game's bots (`../sim-adapter.md`).

## Bands (starting proposal)

Novice reaches the midpoint in ≥ 50% of runs and wins 5–15% in the first sessions; expert wins 50–80%; no item with a pick-vs-skip win-rate gap over 20 points.

## Deckbuilders and card roguelites

- "Level" = a floor or a single fight, chosen once and kept: bands per floor for whole-run questions, per fight for encounter tuning.
- `timeMs` = turns × an estimated seconds per turn × 1000 (say the estimate in the report; time a few human turns to set it).
- Pick-vs-skip per card or relic with `--group-by picks` (above); also measure deck size at death and the most common killer per floor.
- Unlocks and card pools reach the sim through `patch` (`--patch unlocks-tier2.json`), so a sweep or a before/after needs no code change. Prove `patch` is applied first: a sweep whose values all give identical results says "sweep had no effect".

## Meta-progression

Simulate a sequence of runs with unlocks carried between them (each run's unlocks passed in `patch`): how many runs until the novice's first win (target set with the user), and whether unlocks shift the curve smoothly.
