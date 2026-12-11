# The minimal-game pass

Open this at step 5, after the user picked a direction. It covers the earn-your-place test, the mechanics ledger, the cut list, one core loop, camera cost and roster math, pacing rules, and when to recommend a gray-box prototype.

## Why this pass exists

Every mechanic multiplies art, map space, UI, balance and testing. In the source project the plan lost about two thirds of its levels and half of its enemies, and about nine mechanics (extra modes, allies, a companion, boss extras, most fortification types) were cut in a few days — after most had been designed, documented and partly prototyped. Cutting on paper costs minutes; cutting after building costs days.

## 1. The earn-your-place test

For each mechanic in the chosen direction, fill one ledger row (concept §7). A mechanic stays in v1 only if all four are answered:

| Column | Question |
|---|---|
| Purpose for the player | What decision or feeling does it add that the core loop lacks? |
| Art needed | Which sprites, animations, effects, icons? (count them) |
| Place on the map/screen | Where does it live? Does it compete for space on the smallest window? |
| UI control | Which button, gesture or menu? Does the player have to learn it? |

Plus a **Test impact** column (new bot behavior, new balance checks, new viewport states) and **v1?** = yes / later / cut.

Rules of thumb:
- Combat games — default enemies: a horde with simple looks and attacks; tiers by recolor and size. Default bosses: they just attack and have a lot of health. Default build options: one or two types with tiers before a third type.
- One active ability at most in v1.
- Progression follows the core loop (winning a level, solving a room, reaching the next scene); do not add a separate progression system the loop does not need (trust values, crafting, gifts). In the source project, a planned dialogue-check subsystem was dropped once progression came from winning the level.
- The same applies to characters, props and items: anything with no gameplay job and no story job is cut before it is drawn. In the source project the user caught orphans only when looking at images ("what is this drone for?") — each was cut after it had been paid for.

## 2. Minimal vs extended

Show the user two columns: the **minimal** set (recommended for a first web game) and the **extended** set (what the idea could grow into). Then a list "remove X, Y, Z?" with a recommendation for each. Cheap additions that serve the creator's goal (an end card, a credits screen, a share link) are not scope creep — plan them; the cut bias applies to gameplay systems.

## 3. Cut list and "Not in v1"

- **Cut** — removed on purpose, with the decision id. A later agent must not reintroduce it without `GATE-SCOPE`. When the user cuts something, cut it everywhere it appears: concept, story notes, asset estimates, prompts.
- **Not in v1** — good ideas that wait until the core loop is validated, each with a condition to reconsider ("if completion rate > 40 %").

## 4. One core loop in the first prototype

One core loop means the genre's own loop, the cycle the player repeats every minute — not one verb. "Read → choose → solve a puzzle → the next scene" is one loop for a story with embedded puzzles (a narrative puzzle adventure): the puzzles are steps of the story loop, they live in the same screens, controls and save, and they stay. What must wait is a **second mode** with its own simulation, camera, controls, bots and tests — tower defense plus a racing level, a puzzle game plus real-time combat. The user picks one loop for the first playable; the second mode goes to "Not in v1". In the source project such a mode became the most expensive part of the prototype and was then removed.

Test for a hybrid: if the second activity reuses the loop's screens, controls and save, and the player meets it every session, it is part of the loop; if it needs its own camera, controls or simulation, it is a second mode.

## 5. Camera cost and roster math

Show each camera option with its multiplier (run `scripts/asset_count.py roster.json --cameras side,three-quarter,eight`):

| Camera | Drawn views per pose | Note |
|---|---|---|
| Side view | 1 (mirror for facing) | Cheapest; easiest style consistency |
| Straight top-down | 1 (rotate by code) | Good for vehicles and objects; faces look odd |
| 3/4 top-down | 2 drawn (front-3/4, back-3/4) + 2 mirrors | The usual compromise |
| 8 directions | 5 drawn + 3 mirrors, or 8 if asymmetric | Full 8 drawn ≈ 4× the poses of 2 drawn + mirrors |
| 3D | 1 model + rig per character | Images become animations; needs 3D skills or a 3D pipeline |

Roster images = types × tiers × poses × drawn views × skins (redrawn skins multiply, recolored skins do not). Source numbers: three tiers of each of 16 enemies would have been 48 enemy designs — reduced to 9 (3 types × 3 tiers); recoloring costumes kept 72 sheets instead of 144 in two views. At about 100 px on screen, costumes read only by color, so recolor is enough.

Recommend a camera with the table, then follow the user's choice. In the source project the agent recommended side view, the user chose top-down, and "2 drawn views + mirrors" was the compromise. Do not re-argue after the lock.

## 6. Pacing rules — decide them now

Pacing rules decide level length, difficulty and balance for every level. Settle them with the user before levels are built, with numbers. The wave example below is the source project's (a tower defense); other genres lock the equivalent rules from the table at the end of this section and estimate them their own way (a narrative game: words ÷ 200 per minute of reading plus the puzzle time).

Why: in the source project the agent picked overlapping waves on a timer so that 10–12 waves fit a 7–10 minute target. After playing, the user required each wave to start 30 seconds after the previous wave was cleared ("the breather is for upgrading"). Battles became 2.1–2.8× longer, a full run nearly doubled, balance checks that had passed began to fail, and a full-game rebalance followed.

How:
1. Ask: "Between waves, do you want a quiet build phase? How long? Or continuous pressure?" Recommended for casual players: a breather after each cleared wave plus a "call next wave now" button.
2. Estimate both rules with `scripts/pacing_estimate.py` using guesses for spawn and clear times; show the table.
3. Pick the wave count that lands inside the session length from Q6. Never promise a level length before the pacing rule is chosen.
4. Record the rule, the wave count, the target length and fast-forward/early-call in concept §3.4.
5. When a headless simulation exists (`game-testing`), re-run the comparison on one real level before building all levels.

Pacing rules for other genres (decide the equivalent now):

| Genre | Pacing rules to lock |
|---|---|
| Tower defense | Wave start rule (timer overlap vs on-clear + breather), breather length, early call, fast-forward, waves per level |
| Platformer | Level length in seconds, checkpoint spacing, lives vs infinite retries, death penalty |
| Puzzle | Moves/time limit or none, undo, hints, levels per world, when a new mechanic is introduced (one at a time) |
| Runner | Speed ramp curve, obstacle density ramp, run length target, revive rule |
| Idle/clicker | Time to first upgrade, prestige timing, offline progress cap, active vs idle ratio |
| Roguelite | Run length, rooms per floor, meta-progression per run, death → restart cost |
| Narrative | Words between interactions, choice frequency, minutes per chapter (reading time = words ÷ 200 per minute), puzzle length if puzzles are embedded |
| Arcade | Round length, difficulty ramp, continue rule |

## 7. When to recommend a gray-box prototype

Recommend a gray-box (shapes and colors only, one level, the core loop and nothing else) **before any paid art** when:
- the loop is a new hybrid or an unusual twist on a genre;
- the user is unsure the loop is fun ("I think it would be fun if…");
- the feel depends on timing or physics (platformer jump, runner speed, beam aiming);
- the pacing rule is in doubt.

Skip it when the loop is a well-known genre loop and the twist is small (fictional example, Fog Watch: classic tower defense plus one flare ability — tested inside the vertical slice instead).

What the gray-box must answer, written in concept §12 as one question: "Is placing and upgrading three tower types fun for five minutes?" Build it after `game-engine` picks the stack (via `game-build`), or as a throwaway one-screen test in a hosted AI game builder. Paid art for the core cast waits until the user has played it. Concept art for mood boards is allowed before that, labeled "not locked".
