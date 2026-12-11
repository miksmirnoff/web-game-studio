# Brainstorming three directions

Open this at step 2. It explains how to make three directions that are genuinely different, how to fill each field, how to compare them, and shows the Fog Watch set (a fictional example: copy the format, never the content). The output file is `design/concept-directions.md` from `templates/directions.md`.

## The distinctness test

Three directions must differ in **core loop** — what the player does again and again — not only in setting, art or story. Before showing them, check each pair:

- Would a player describe the two in different verbs? ("place and upgrade" vs "aim and time" vs "plan a route").
- Would they need different controls, different screens and different tests?
- Would one of them still be the same game with a reskin? If yes, replace it.

Three skins of one loop give the user a false choice; the real decision (which loop) is then made silently by the agent. It is fine for one direction to be the "safe" reading of the user's words and the others to be bolder, as long as each one can deliver the feeling from Q1.

Good ways to get different loops from one prompt:
- Change the verb: defend / explore / solve / race / collect / manage / talk.
- Change who acts: the player directly (action), through units (strategy), through rules (puzzle), through choices (narrative).
- Change the time model: real-time with waves / turn-based / idle with offline progress / one continuous run.

## Filling the fields

| Field | How to fill it well |
|---|---|
| Genre and core loop | Name the genre, then the loop as a cycle: "do X → get Y → spend Y on Z → face harder X". One sentence. |
| Camera and 2D/3D | Pick the cheapest camera that serves the loop. State the asset multiplier in a word ("1 view", "2 drawn views + mirrors"). Default to 2D unless the feeling needs depth. |
| Setting and tech era | Place + era + what exists + what does not. "A northern harbor town, retro 1950s feel: oil lamps, valve radios; no screens, no phones." The era line later becomes vocabulary for art prompts and stops anachronisms (modern phones in a steam-age town). |
| Mood words | 3–5 adjectives a painter or composer could act on: "warm, foggy, kind, slightly eerie". |
| Not this | 3–6 concrete things to avoid: "gore, jump scares, neon cyberpunk". These become the negative list for briefs (image prompts get the positive phrasing — see `game-art-direction`). |
| Story premise | Two sentences: who the player is and what they protect or seek; who or what opposes them and what it wants. No plot devices yet. |
| Characters by role | 3–6, by role first (playable hero, helper, quest giver, enemy force, antagonist), working names second. Every one needs a gameplay job or a story job. |
| Target player | Age, genre experience, device, where they find the game. |
| Player goals | Win / lose condition; what grows between sessions (progression); the arc of one session. |
| How the creator's goal fits | Where the goal lives without touching the mechanics: a portfolio piece needs polish on the first five minutes and a good itch.io page; a brand lives in one helper character, the story frame or a final card. |
| Scope | S / M / L by the table below, with levels and a rough image count. |
| Top risks | 2–3 that would kill this direction: unproven loop, heavy art, hard to read on phones, needs a backend. |

## Scope sizes (general practice, calibrated on the source project)

| Size | Shape | Rough generated images | Typical effort with an agent doing the building |
|---|---|---|---|
| S | One loop, one screen or level type, endless or 3–5 short levels, no story scenes | ≤ 30 | 1–2 weeks of evenings |
| M | One loop, 4–8 levels, a light story with portrait scenes, 2–3 enemy or obstacle types with tiers | 60–150 | 4–8 weeks |
| L | Several modes or a long campaign, many characters, cutscenes, 3D or animation-heavy | 200+ | months |

The source project — one loop, five battles with a story, heroes, cutscenes, music and SFX — took about five weeks of daily directed work and still cut more than half of its first plan. Recommend S or a small M for a first game.

## Comparison table

Score each direction on the same rows (high / med / low, or a number):
- Delivers the feeling from Q1
- Fits the creator's goal (Q4)
- Scope S/M/L and rough generated images (run `scripts/asset_count.py` when the roster is known)
- Time to the first playable gray-box
- Core loop proven elsewhere? (well-known genre loops are proven; new hybrids are not)
- Readable on the smallest window from Q5
- Testing cost (headless bots possible? content volume? viewports?)
- Biggest risk

Then write **one recommendation** with two or three reasons tied to the user's own answers, and one line "pick X instead if …". Do not present three options and ask the user to decide unaided.

## When the user merges

Merging is welcome, but run it through the minimal-game pass immediately: if the merge adds a second core loop or mode, it is a scope increase. Name what it replaces, or put the extra part in "Not in v1". In the source project a second mode built into the first prototype had its own simulation, camera, 47 tests and a major QA bug — and was removed when the user kept only the core loop.

## References: take and not

For the chosen direction, turn the user's references (and 1–3 of yours) into rows: "Game — take: the exact quality; not: what to avoid". A bare list of titles gives a build agent no target; a named quality is an acceptance criterion. Add "never copy characters, maps or UI art" under the table. Good "take" phrases: "wave tempo", "map readability", "enemy readable at first glance", "one new idea per level", "upgrades that change how the tower looks", "portrait dialogue scenes".

## Example (fictional) — Fog Watch, the three directions (abridged)

| Field | A. Harbor Watch (chosen) | B. The Beam | C. Lamplighter's Route |
|---|---|---|---|
| Genre and core loop | Tower defense: place/upgrade three tower types on lamp posts → creatures walk the streets → earn oil → spend between waves | Arcade: rotate the lighthouse beam to burn fog creatures off approaching boats; score and survive | Puzzle: each night a small grid harbor; plan Pip's route to light lanterns in an order that pushes the fog back |
| Camera / 2D-3D | 3/4 top-down, 2D, one screen | Top-down, 2D, one screen around the lighthouse | Top-down grid, 2D |
| Setting and era | Northern harbor town, retro 1950s; no screens | Same | Same |
| Mood / not this | Cozy, spooky, warm vs cold / no gore, no guns | Tense, bright / no gore | Calm, clever / no timers that rush |
| Premise | A fog that thinks wants every light out; keep the lighthouse burning six nights until the fleet comes home | The great lens is broken; the keeper aims a hand beam to guide boats home | The fog swallows a street a night; light the lanterns in the right order to win it back |
| Characters | Keeper, gull, harbormaster, 3 creature types and a boss, the Murk | Keeper, gull, boats, 2 creature types | Gull, keeper, fog |
| Player goals | Survive the night with ≥ 1 lamp; a new tower, tier or creature per night; 4–5 min per night | Endless; beat your score; 2–4 min | 30 hand-made levels; stars for fewest moves; 1–3 min |
| Creator's goal fit | Polished, recognizable genre for a portfolio | Small and juicy; weaker as a "complete game" | Shows design skill; needs many good levels |
| Scope | M, ≈ 120 images | S, ≈ 25 images | M, ≈ 40 images but 30 levels to design |
| Top risks | Style drift in 3/4 view; phone tap accuracy | Thin content; repetitive | Level design time; difficulty curve |

Recommendation given: A, because it delivers "cozy and spooky" over a full session, matches the user's first reference, and reads as a complete game in a portfolio; B instead if the user wants a release in two weeks. The user picked A and asked for B's beam — the minimal-game pass turned it into one ability (the gull's flare) and cut a fourth tower type, so the build menu kept three buttons (concept change note 0.2).

## Other genres — what changes

- Narrative or visual novel: the "core loop" is read → choose → see consequence. Directions differ by choice structure (linear with flavor choices / branching / systemic), not by setting.
- Idle/clicker: directions differ by the economy shape (one currency with prestige / several producers / active play bursts).
- 3D: offer at least one 2D direction alongside, with its cost difference; many 3D ideas work as 2.5D.
