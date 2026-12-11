# Genre pack — tower defense (in depth)

Calibrated on the source project (a 2D tower defense with heroes, abilities and fixed build pads). Use it with `../difficulty.md` for the method and `../../scripts/balance_sim.mjs` for the runs. The Fog Watch numbers below are fictional examples.

## 1. Balance data in one place

Keep every tunable with its formula in one data file (or module) read by the game, the bots, the validator and the UI through one accessor. Tests read numbers from it; they never hard-code them.

## 2. The critical-path calculation (before any bot)

Do this on paper or in a small script, in order, and when a check fails change one number at the highest failing step:

1. **Reference player**: which towers they build when, how much money they hold at each wave.
2. **Unit tower**: the cheapest basic tower is the value unit. Example: 20 damage per second for 100 coins = 0.2 damage per second per coin.
3. **Tower value**: each tower gives the unit's value ±15% against its best target and 50–70% against its worst. Branches of one tower are equal within ±10%.
4. **Upgrades**: 50–70% of the unit's value per coin (build first, upgrade later); each tier adds about +50% over the previous one.
5. **Enemy reward**: health ÷ 6, rounded to 5 coins.
6. **Enemy speed**: constant across levels. A shorter road gets denser waves, not faster enemies.
7. **Resources at each campaign point**: income per wave and the money the reference player holds before each wave.
8. **Wave margin per wave** (§3).
9. **Session targets**: level and campaign length against the concept.

A common value unit makes counters matter, prevents one dominant tower and keeps changes local.

## 3. Wave margin m = D ÷ H

- **D** — the damage the reference defense can deal to this wave while it walks through range: Σ over towers of (damage per second × seconds the wave spends inside that tower's range), with each tower's efficiency against this wave's enemy types.
- **H** — the wave's total health (threat).
- Targets: **1.8** on the first wave, **1.5** on the wave where a new enemy type appears, **1.2–1.35** on ordinary waves, **1.1–1.2** on the last two, **never under 1.05**, and **no drop larger than 0.15** between consecutive waves.

Example (fictional) — Fog Watch, night 1, wave 1: six wisps × 60 health = H 360. Two lamp towers at 20 damage per second, each wisp group about 16 s in range: D = 2 × 20 × 16 = 640. m = 640 ÷ 360 ≈ 1.78 → on target for a first wave.

The margin is a planning number; the bots confirm or refute it.

## 4. Personas and runs

| Persona | Tower-defense behavior |
|---|---|
| novice | Builds on the pads the tutorial points to; keeps about half a tower's price in reserve; reacts 2–5 s after a wave appears; uses the hero ability about half as often as possible; buys about half the optional upgrades; never calls waves early; never uses advanced mechanics (branches, sell-and-rebuild) |
| average | Spends promptly on the expected build; upgrades the main lane; uses abilities on cooldown |
| expert | Optimal pads and branches, all upgrades, early wave calls when safe, ability timing on bosses |
| diagnostic | idle (builds nothing — must lose), no-upgrades, lazy (two tower types, then stops), hero-only (must not win from level 2 on) |

Standard batch: **4 bots × 200 runs** per level and difficulty (novice, average, expert and one diagnostic chosen for the question). Every playable hero gets its own character × level table each pass (60–100 runs each), within about 10 points of each other.

## 5. Bands (starting proposal, agent-proposed until the user confirms)

| Mode | Persona | Level 1 | Ordinary levels | Finale |
|---|---|---|---|---|
| Easy | novice | ≥ 95% | ≥ 95% | ≥ 95% |
| Default | novice | ≥ 85% first try | ≥ 80% within three tries | 45–60% first try |
| Hard | expert | 85–95% | 65–85% | 45–65% |

Fog Watch (fictional): 6 nights × 8 waves, a new wave every 30 s, about 4–5 minutes per night; the average persona's night length band is 4–5 minutes.

## 6. Mechanics that bend the curve — check before tuning numbers

- **Merging weak enemies into fewer tough ones**: scale their damage sub-linearly (about toughness^0.5) and cap toughness so one pass of the defense can still kill the toughest. Linear scaling double-counts, because a tougher enemy also lives longer under fire: in one case 21 of 24 enemies walked through at half health and every bot won 0%.
- **Per-kill income compounds**: a defense 10% weaker falls behind for good, so win curves are cliffs; a few percent of enemy health swung win rates by 14 points. A guaranteed share of the wave's payout at wave start (25–50%) narrows the gap (no-upgrade bot 0 → 88%) but pushed the expert out of band — try it in a lab patch only; it is an economy change in the user's design domain.
- **Bosses**: towers target the leading enemy. A slow boss overtaken by the next wave escaped targeting; a boss at the front was ignored while the crowd soaked fire. Place bosses behind their escort and where the next wave cannot overtake them; target the boss to fall at 60–85% of the path when attacked alone. Adjust spawn order and the escort window before boss health.
- **Binary scoring**: if one boss leak zeroes the score, outcomes are all-or-nothing (`../difficulty.md` §6).
- **Structures that burn or break**: instrument which enemy destroyed which tower before choosing a lever; tower durability ×2 beat attack-rate and enemy-damage levers in the source project because it changed no other behavior.

## 7. Diagnostics to emit from the adapter

`peakEnemies`, `decisiveWave` (lowest-margin wave), `leaks` (count) and `leakAt` (share of path, in 5% steps, aggregated by the adapter), `damageShare: {towers, hero, abilities, traps}`, `incomeMinusSpend`, `bossBreakthrough` (0/1), `towersLost`, `livesMax`. Set damage-share targets when heroes are meant to matter (the source project's hero did 24–31% against a 10–20% target, and one weapon contributed about 0%).

## 8. Pacing rules

Wave timing is the most expensive rule to change (`../difficulty.md` §8). Compare "a new wave every N seconds" with "the next wave a breather after the field is clear" per level before choosing; `game-idea`'s `pacing_estimate.py` gives the first estimate, the simulation the real one.

## 9. Value per coin of every item

Report damage (or control) per coin versus the unit tower for every tower, upgrade, trap and ability, against its best and worst target. An item at 4× the unit is a dominant strategy; repricing it ripples through every level and changes what it is for — a decision for the user.

## 10. Browser scenarios specific to the genre

Build on a pad, two upgrades and a branch, part of a wave; never two waves on the field when the rule says so (watch every simulation step and read the HUD, with one real click on the related control); the wave-call button and its reward; sell and rebuild; pause during a wave; the loss screen naming the wave and the cause.
