# Example (fictional) — Fog Watch, design/concept.md at the Core Lock

Open this when you need to see what a finished, locked concept looks like. It is the plugin's shared fictional example, filled from `templates/concept.md`. Copy its format and level of detail, never its content: names, setting, numbers and choices here are not the user's. The namesake rows show the format only — they are not real search results; run the check yourself for any real title. Everything below the line is the file as it would sit in the user's project.

---

# Fog Watch — Concept

Version: 1.0 | Status: locked | Core Lock: D-006

## Change notes

| Version | What changed | Why | Decision |
|---|---|---|---|
| 0.1 | First draft from direction A (harbor tower defense) | The user picked A | D-003 |
| 0.2 | Direction B's beam becomes one ability (Pip's flare); a fourth tower type is cut | The user wanted B's beam; the build menu keeps three buttons | D-004 |
| 0.3 | Pacing: a new wave every 30 s; 8 waves per night | Estimate showed about 4.8 min per night, so a 5–10 min session holds one or two nights | D-005 |
| 1.0 | Core Lock | The user approved the lock list | D-006 |

## 1. At a glance

| Label | Value |
|---|---|
| Working title | Fog Watch |
| Genre | Tower defense (fixed build pads, waves) |
| Core loop | Place and upgrade lanterns, foghorns and beacons on lamp posts → fog creatures walk the harbor streets → earn oil for each creature dispelled → spend oil during and between waves |
| Camera | 3/4 top-down, fixed, whole map on one screen |
| 2D / 3D | 2D |
| Platform and input | Mobile and desktop browsers; touch and mouse; no keyboard required |
| Game text language(s) | en-US (primary); no translation in v1 |
| Setting and tech era | A small northern harbor town in a retro 1950s feel: oil and early electric lamps, valve radios, steam tugs, brass and canvas. No screens, no phones, no modern cars |
| Mood | Cozy, spooky, warm lamplight against cold fog, small-town kindness |
| Not this | Gore, jump scares, grimdark horror, neon cyberpunk, military hardware |
| Player goal | Keep at least one harbor lamp burning until dawn, six nights in a row |
| Opposition | The Murk — a slow fog that thinks and sends creatures to put out the lights |
| Helper | Pip, the keeper's robot gull: guide, tutorial voice, drops the flare |
| Playable hero(es) | Maren, the lighthouse keeper (the player builds as Maren) |
| Story structure | 6 nights, linear, fixed order, each on its own harbor location; one short portrait scene before and after each night |
| Visual direction (tentative) | Soft painted 2D, warm amber light on blue-gray fog, chunky readable silhouettes |
| Length | 6 nights × 8 waves, about 4–5 min per night ≈ 30 min |
| Scope | M |

## 2. Why this game exists

| Item | Value |
|---|---|
| Creator's goal | Portfolio piece: show that the user can direct a complete, polished small game |
| Success metric | 300 plays on the itch.io page in the first 30 days and 5 written comments |
| What a player should do after playing | Rate or comment on itch.io; follow the creator there |
| Target player | Casual players 10+, little genre experience, playing on a phone or a laptop |
| Where it will be published | itch.io (HTML5, playable in the browser) |
| Time limit | Playable slice in 3 weeks of evenings, release in 8 |
| Budget | See docs/BUDGET.md (caps set at the kickoff) |
| User's own art skills | Sketches only |
| Brand layer | off |
| Goal file | design/goal.md — not opened (portfolio goal; game-goal-metrics runs before release for the itch.io page and analytics) |

## 3. Core Lock

| Item | Value | Status |
|---|---|---|
| Genre and core loop | Tower defense; place/upgrade three tower types on fixed lamp posts, earn oil per dispelled creature, spend it on towers and upgrades | locked |
| Camera | 3/4 top-down, fixed, one-screen map | locked |
| 2D / 3D | 2D | locked |
| Camera control (3D only) | n/a (2D) | locked |
| Target devices for 3D (3D only) | n/a (2D) | locked |
| Rendering approach | Painted map backgrounds; sprite characters, creatures and towers; code-drawn HUD, flare and fog effects | locked |
| Engine family (tentative) | 2D web framework or own Canvas 2D + TypeScript — chosen in game-engine | locked |
| Asset method per asset class (tentative) | See §3.2 | locked |
| Device classes | See §3.3 | locked |
| Game text language(s) | en-US (primary); no translation in v1 | locked |
| Input model | Touch and mouse, tap/click only; no drag required; no keyboard; no gamepad | locked |
| Session length | One night ≈ 4–5 minutes; a 5–10 minute session holds one or two nights; save after each night | locked |
| Pacing rules | See §3.4 | locked |
| Progress persistence | Local save (browser storage) after each night | locked |
| Premise | A fog that thinks rolls into the harbor town of Saltmere and wants every light out. Maren and her robot gull Pip must keep the lighthouse burning for six nights until the fishing fleet comes home. | locked |
| Violence and tone policy | No weapons, no blood; light dispels creatures, which fade into mist; age 10+ | locked |
| Purpose and success metric | Portfolio; 300 plays and 5 comments on itch.io in 30 days | locked |
| Scope and cut list | M; cuts in §8 | locked |

### 3.1 Camera cost

| Option | Drawn views per pose | Images for the roster | Readable on the smallest window? | Pick |
|---|---|---|---|---|
| Side view | 1 | 54 | Yes, but harbor streets read poorly from the side | |
| 3/4 top-down, mirrored | 2 | 96 | Yes, at 48 px characters | yes |
| 8 directions, mirrored | 5 | 222 | Yes, but 2.3× the images for little gain at 48 px | |

### 3.2 Asset method per asset class

| Asset class | Method | Why |
|---|---|---|
| Characters (Maren, Pip, 3 creature types × 3 tiers, 1 boss) | Raster sprites from approved concept art | Few, small, need a consistent painted look |
| Maps (6 nights, each on its own harbor location: 6 maps) | Painted backgrounds; pads, paths and fog drawn by code | Paths must match the simulation exactly |
| Towers (3 types × 3 tiers) and Pip's flare | Sprites for towers; flare drawn by code | The flare animates and scales |
| HUD icons ≤ 24 px | Code-drawn glyphs | Tiny; must stay sharp at DPR 2 |
| Keeper's coat colors (cosmetic) | Color mask by code | Anything the player customizes is never one painted image |
| Portrait scenes | Portraits over 4–5 backgrounds | Cheap story scenes |
| Music and SFX | Generated, one anchor theme with variations | No composer; loudness-matched review |

### 3.3 Devices and input

| Device class | Orientation | Input | Role |
|---|---|---|---|
| Phone | Landscape | Touch | Smallest supported; main phone |
| Tablet | Landscape | Touch | Tablet |
| Laptop/desktop | Landscape | Mouse | Main desktop; large screens |

Smallest supported class: phone (a small phone held sideways)
Orientation rule: landscape only; portrait shows a "turn your phone" card

### 3.4 Pacing rules

| Rule | Value | Why |
|---|---|---|
| When the next wave starts | Every 30 s, cleared or not; 20 s to build before wave 1; a "Call now" button brings the next wave early | Short, steady nights; the user chose it over a breather after seeing the estimate |
| Waves per night | 8 | Fits about 4–5 minutes |
| Target length per night | About 4–5 minutes | One or two nights per 5–10 minute session |
| Fast-forward | Yes, 2× | Experienced players |

Estimate (`pacing_estimate.py --waves 8 --spawn 30 --growth 0.05 --clear 15 --interval 30 --breather 15 --prebuild 20 --target 4-5`):

| Rule (8 waves) | Minutes per level | × overlap | Inside 4-5? |
|---|---|---|---|
| overlap (new wave every 30 s) | 4.8 | 1.0 | yes |
| on-clear + 15 s breather | 8.9 | 1.85 | no |

## 4. Pitch and premise

Pitch (five lines):
1. Who the player is: Maren, keeper of the Saltmere lighthouse, with her robot gull Pip.
2. What they build, protect or reach: lanterns, foghorns and beacons that keep the town's streets lit.
3. Who or what opposes them: the Murk and the creatures it sends through the streets.
4. What the opposition wants: every light in the harbor out, so it can settle over the town for good.
5. What is at stake: the town's lights and the fishing fleet, which needs the lighthouse to come home in six nights.

Premise (two sentences): A fog that thinks rolls into the harbor town of Saltmere and wants every light out. Maren and her robot gull Pip must keep the lighthouse burning for six nights until the fishing fleet comes home.

The full story frame is written by `game-story` in `design/story.md`.

## 5. Characters by role

| Role | Working name | Gameplay job | Story job |
|---|---|---|---|
| Playable hero | Maren, the keeper | The player's builder identity; appears in scenes | Carries the stakes; grows from tired to determined |
| Helper | Pip, robot gull | Tutorial voice; drops the flare when the player taps | Comic warmth; explains the world |
| Quest giver | Ines, the harbormaster | Gives the first nights' goals | Represents the town |
| Enemy force | Fog creatures (crawler, wisp, drifter × 3 tiers) | The waves | The Murk's hands |
| Antagonist | The Murk | Sets wave composition per night; its heart is the night-6 boss | A presence; fought only as the boss |

## 6. Player goals

| Item | Value |
|---|---|
| Win | Dawn arrives with at least one harbor lamp burning |
| Lose | All harbor lamps are out |
| Progression | One new tower, tier, ability or creature per night; lamps that survive carry a small oil bonus |
| Session arc | Short scene → 20 s pre-build → 8 waves, one every 30 s → dawn scene → save |
| First minute | Pip shows one lamp post, the player places one lantern, the first crawlers fade in its light |

## 7. Mechanics ledger

| Mechanic | Purpose for the player | Art needed | Place on the map/screen | UI control | Test impact | v1? |
|---|---|---|---|---|---|---|
| Towers: lantern, foghorn, beacon (3 types × 3 tiers) | Main decisions | 9 tower sprites | Fixed lamp posts | Build menu on the lamp post | Balance per tier | yes |
| Upgrade | Spend oil to grow | Tier sprites (above) | On the tower | Upgrade button on the tower | Value-per-oil check | yes |
| Flare (Pip) | One active skill, timing fun | Code-drawn flare | Anywhere on the path | Tap Pip, then the fog; cooldown | Cooldown tuning | yes |
| Call next wave early | Speed for skilled players | None | — | "Call now" button | Bot profile with early calls | yes |
| Harbor lamps (lives) | Show stakes | 3 lamp sprites (lit, dim, out) | End of each path | None | Loss condition | yes |
| Fast-forward 2× | Respect time | None | — | Toggle | Sim speed parity | yes |
| Lost lanterns (hidden, one per map) | Curiosity; a small bonus on the last night | 1 sprite | One hidden spot per map | Tap to collect | Finale bonus check | yes |
| Boat escort night | Variety | Boat sprites, new path type | Water lane | — | New mode, new bots | cut |
| Free tower placement | Sandbox feel | — | Anywhere | Drag | Pathing and touch accuracy | cut |
| Fourth tower type (signal mirror) | More choice | 3 tower sprites | Lamp posts | Fourth build button | Balance | cut |

## 8. Cut list and not in v1

### Cut
- Boat escort night — a second mode with its own rules and tests; one core loop in v1 — D-004
- Free tower placement — fixed pads read better and are easier to hit on phones — D-004
- Fourth tower type (signal mirror) — cut for the flare, to keep three build buttons — D-004

### Not in v1
- Endless mode — reconsider if completion rate on itch.io is above 40 %
- Coat color customization beyond 3 presets — reconsider after release

## 9. Content scale

| Group | Types | Tiers | Poses/frames | Skins | Method | Images |
|---|---|---|---|---|---|---|
| Heroes (Maren, Pip) | 2 | 1 | 6 | 3 (recolor) | Sprites | 24 |
| Creatures | 3 | 3 | 3 | 1 | Sprites | 54 |
| Boss (heart of the Murk) | 1 | 1 | 3 | 1 | Sprites | 6 |
| Towers | 3 | 3 | 1 | 1 | Sprites, not directional | 9 |
| Harbor lamps | 1 | 3 | 1 | 1 | Sprites | 3 |

Levels: 6 nights, each on its own map (6 maps). Screens: title, map hub, night, result, scenes, settings, credits. Music cues: 4. SFX families: 6. Rough total of generated images: ≈ 125 including style frames, portraits and backgrounds (a rough count for the budget; the final list is made in the asset plan after `game-engine`).

## 10. References

| Game | Take | Not this |
|---|---|---|
| Kingdom Rush | Wave tempo, the pleasure of build and upgrade, map readability | Its art style, its heroes, its UI art |
| Plants vs. Zombies | Enemies readable at first glance; one new idea per level | Its lane grid and humor |
| A Short Hike | Cozy tone, kind small-town characters | Exploration and climbing |
| Bloons TD 6 | Upgrades that visibly change the tower | Its density of systems |

Never copy characters, maps or UI art from a reference.

## 11. Title

Shortlist (2–3 styles, recommendation first):
- Fog Watch (plain, says what the player does) — recommended
- Lamplight Harbor (place-led, cozy)
- Keep the Lights (action-led)

| Candidate | Where searched | Closest match (canonical link) | Genre / premise of the match | Verdict |
|---|---|---|---|---|
| Fog Watch | Steam, itch.io, App Store, Google Play, web portals, web | (example row — record the real canonical URL or "no close match") | — | clear |

Decision: Fog Watch — D-006.

## 12. Prototype plan

Core loop proven? Yes — the tower-defense loop is well known; the flare is a small addition.
Gray-box first? No — go straight to a vertical slice of night 1 after `game-engine`; the flare is tested inside the slice.

## 13. Risks

| Risk | Likelihood | Impact | What we do |
|---|---|---|---|
| 3/4 view characters drift in style across poses | med | Rework of sprites | Style lock on approved images in game-art-direction |
| Phone players mis-tap pads on the smallest phone | med | Frustration | Pads ≥ 44 px hit area; tested in game-ux-ui |
| Nights feel the same | med | Drop-off after night 3 | One new creature or tier per night |

## 14. Decided by the agent — correct me if wrong

1. Night 6 keeps 8 waves; the boss arrives with the last wave, so the finale feels bigger without a longer night.
2. Lives are called "harbor lamps" — the stakes are the town's lights.

## 15. Open questions

1. Should the dawn scene show the town waking up (one extra background)? — Recommended: no for v1; reuse the night background with a warm grade.
