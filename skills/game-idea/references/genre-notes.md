# Genre notes

Open this while drafting directions (step 2) and during the minimal-game pass (step 5). Each genre: core loop, what drives scope, typical asset counts for a small web game, camera default, pacing rules to lock, and testing implications.

General practice (not from the source project), except the tower-defense entry, which is calibrated on it. Asset counts are rough planning ranges for a small (S) to medium (M) browser game made with generated art, not industry statistics. `game-testing` ships genre packs for tower defense (in depth), platformer, puzzle, runner, idle/clicker, roguelite and narrative; arcade and 3D use its genre-neutral core.

## Tower defense

- **Core loop:** place and upgrade defenses on a path → waves of enemies → earn currency → spend between or during waves.
- **Scope drivers:** number of levels (each needs a map, a path, wave scripts, a balance pass), enemy types × tiers, tower types × tiers, bosses, heroes, special abilities.
- **Typical assets (M):** 3–6 maps; 3 enemy types × 3 tiers; 2–4 tower types × 3 tiers; 1–2 heroes; 10–20 HUD icons; 4–6 music cues; 30–60 SFX.
- **Camera default:** 3/4 top-down or straight top-down, fixed, whole map on one screen. Fixed build pads over free placement (easier balance, easier to hit on phones).
- **Pacing to lock:** wave start rule and breather, waves per level, early call, fast-forward. This is the genre where the source project's late pacing change made battles 2.1–2.8× longer.
- **Testing:** very bot-friendly — a seeded headless simulation with player-profile bots gives win-rate bands per level. Test tap accuracy on pads at the smallest window.
- **One location = one battle** keeps art and balance cost linear; size a first campaign at 4–6 levels.

## Platformer

- **Core loop:** run and jump through a level → avoid hazards and enemies → reach the exit; collect for score or unlocks.
- **Scope drivers:** level count and length (hand-built levels are the main cost), movement abilities (each new ability changes every level's geometry), enemy behaviors, tile sets.
- **Typical assets (S–M):** 1–3 tile sets; hero with 6–10 animations (idle, run, jump, fall, land, hurt, die, plus ability poses), each 4–8 frames; 3–6 enemies with 2–4 animations; parallax backgrounds (2–4 layers per world).
- **Camera default:** side view, scrolling. One drawn view per pose; frame-by-frame animation is the cost, not views.
- **Pacing to lock:** level length in seconds, checkpoint spacing, lives vs infinite retries.
- **Testing:** feel needs a human (jump arc, coyote time, input buffering); bots can check reachability with recorded inputs. Touch controls for platformers are hard — decide early whether phones are supported.

## Puzzle

- **Core loop:** read the board → plan → act → see the result; solve to unlock the next level.
- **Scope drivers:** number of hand-designed levels (design time dominates), mechanics introduced (one at a time), hint system.
- **Typical assets (S):** one board style, 10–30 pieces or tiles, 5–15 icons, 1–3 backgrounds; art is cheap, levels are expensive.
- **Camera default:** straight top-down or flat UI; portrait for phones.
- **Pacing to lock:** move or time limits (or none), undo, hints, levels per world, the order in which mechanics appear.
- **Testing:** a solver script that proves every level solvable and counts the minimum moves gives a difficulty curve; a human checks the "aha".

## Runner (endless or level-based)

- **Core loop:** move forward automatically → dodge or jump obstacles → collect → speed rises until failure.
- **Scope drivers:** obstacle variety, biome sets, power-ups, meta progression (unlock shop).
- **Typical assets (S):** hero with 4–6 animations; 8–20 obstacle and pickup sprites; 1–3 biome tile and background sets.
- **Camera default:** side view or behind-the-hero 3D; portrait for one-thumb phone play.
- **Pacing to lock:** speed ramp, obstacle density ramp, run-length target, revive rule.
- **Testing:** seeded obstacle generation; bots check that no impossible pattern spawns; human checks reaction-time fairness at top speed.

## Idle / clicker

- **Core loop:** tap or wait → earn currency → buy producers and upgrades → earn faster → prestige and restart with a bonus.
- **Scope drivers:** economy design (curves, prestige layers), number of producers and upgrades, offline progress, save robustness. Art is light; math and UI are the work.
- **Typical assets (S):** 10–30 producer or upgrade icons, 1–3 backgrounds, a few effects; numbers and UI dominate.
- **Camera default:** flat UI; portrait.
- **Pacing to lock:** time to first upgrade (seconds), time to first prestige, offline cap, active vs idle reward ratio.
- **Testing:** a headless economy simulation (time-stepped) plots progress curves; check big-number formatting and save/load across versions.

## Roguelite

- **Core loop:** start a run → fight or solve rooms → pick upgrades → die or win → keep some meta-progress → start again.
- **Scope drivers:** number of upgrades and their interactions, enemy and room variety, meta-progression, procedural generation.
- **Typical assets (M):** 1 hero with combat animations; 6–12 enemies; 30–80 upgrade icons; 2–4 biomes.
- **Camera default:** top-down or side view.
- **Pacing to lock:** run length, rooms per floor, meta-progress per run, death cost.
- **Testing:** seeded runs; bots measure run-length variance and win rate across upgrade picks; watch for one dominant build.

## Narrative (visual novel, interactive story)

- **Core loop:** read → choose → see the consequence → read on. With embedded puzzles (a narrative puzzle adventure): read → choose → solve a puzzle → the next scene — still one loop (`minimal-game.md` §4); the puzzles stay in v1.
- **Scope drivers:** word count, branch count (each branch multiplies writing and art), character portraits with expressions, backgrounds.
- **Typical assets (M):** 3–6 characters × 3–6 expressions; 5–15 backgrounds; few UI elements. Text is the main asset — plan it with `game-writing`.
- **Camera default:** portraits over backgrounds.
- **Pacing to lock:** words between interactions, choice frequency, minutes per chapter (words ÷ 200 per minute of reading, plus puzzle time).
- **Story structure (§1):** write "branching" when choices change the route; `game-story` then fills its choices section and `game-writing` keeps the graph in `strings.csv`.
- **Testing:** `game-writing`'s `strings_check.py` exports the branch graph; a graph walk proves every branch and every ending reachable; text fit at the smallest window.

## Arcade (score attack, one screen)

- **Core loop:** survive and score in short rounds; difficulty ramps; beat your best.
- **Scope drivers:** enemy patterns, power-ups, juice (screen shake, particles, sound) — polish is the content.
- **Typical assets (S):** 1 player sprite, 4–10 enemies, 5–10 effects, 1–2 backgrounds, many short SFX.
- **Camera default:** one fixed screen, top-down or side.
- **Pacing to lock:** round length, ramp, continue rule.
- **Testing:** seeded spawns; bots for survival-time distribution; a human for feel.

## 3D (any genre in 3D)

- **What changes:** every character is a model plus a rig plus animations; environments are modeled or kit-bashed; lighting and camera control add work; bundle size and mobile GPU limits matter.
- **Scope drivers:** number of rigged characters, animation count, environment size, camera control (fixed or player-controlled).
- **Typical assets (S–M):** 2–6 rigged characters with 5–10 animations each; 1–3 environment kits; textures per material.
- **Advice:** offer a 2D or 2.5D alternative with its cost difference; prefer a fixed or follow camera; check that image-to-3D or asset-library models fit the art direction before committing (see `game-art-direction`, `game-engine`).
- **Testing:** performance on real phones early; WebGL context loss and memory ceilings; the testing core applies, genre packs adapt.
