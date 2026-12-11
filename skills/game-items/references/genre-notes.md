# Genre notes: how items change by game type

The procedure is the same for every genre (list → text concept → sheet → readability → slots). What changes is which items exist, which size class dominates and what "reads as its type" means. The source project was a 2D tower defense; most notes below are general practice (not from the source project).

## Tower defense (like the fictional Fog Watch)

Towers, held items where heroes fight, an active ability, one currency, lives as an objective, one collectible per map. The counter matrix and unlock schedule are mandatory. Towers dominate the art budget; build cards are concept art, HUD counters are code glyphs.

## Platformer

- Pickups (coins, gems, health, keys) must read in motion at small size: round, bright, slightly animated by code (bob, sparkle), always different from hazards in shape and color — a player who confuses a gem with a spike stops trusting the screen.
- Power-ups need one strong silhouette each and a visible change on the character (handled in `game-characters` as a variant or by code tint).
- Collectibles per level: show found / missing in the level-select card (code-drawn slots, concept art only for the found ones).
- Pixel-art platformers: draw items at native size on the game grid; no painted sheets downscaled into pixels.

## Puzzle

- "Items" are mostly pieces, tiles, boosters and rewards. Pieces are usually code-drawn (many states, exact sizes); concept art goes to boosters, rewards and the meta layer (stars, chests, collections).
- Every piece type must differ in shape as well as color (color-vision deficiency is common among puzzle players).
- Rewards: stars or medals per level, a small collection album; keep currencies to one plus an optional premium one only if the game sells something.

## Runner

- Pickups and obstacles must be told apart at speed from the far end of the lane: pickups glow and float, obstacles are dark and grounded.
- Magnets, shields and multipliers: one icon family sheet, states and timers by code.
- Cosmetic boards or outfits are customizable → masks or code (studio rule 4), not one painted image per color.

## Idle / clicker

- Upgrade icons are the main art: often dozens per tier. Plan icon families of 8–12 per sheet, one shared icon block, and a tier frame drawn by code. Run the 24–48 px strip for every family.
- Numbers and currencies dominate the HUD; keep currency glyphs code-drawn and consistent.
- Rewards and milestones: a few large concept illustrations (unlock cards) carry the feeling of progress; do not illustrate every one of hundreds of upgrades.

## Roguelite / RPG

- Many items: rarity via code-drawn frames and colors plus a shape cue; one concept per item, icons cut from family sheets.
- Item text (names, effects, flavour) belongs to `game-writing`; the item file keeps only the function line and the glossary term.
- An inventory screen needs a detail view (concept art) and a grid view (icons at one size class) — hand the layout to `game-ux-ui`.
- Equipment shown on the character: a held item is inserted by edit for concept frames; in the game it is a separate sprite layer attached to a hand point, so swapping costs no new character art.

## Narrative / adventure / visual novel

- Key items have a story function: list the scene that introduces each and the scene where it pays off (story ↔ mechanics map from `game-story`).
- An examine view shows the item large (concept art); the inventory shows the icon. Both come from one approved sheet.
- Rewards are often story beats (a letter, a photo, a key); keep their look consistent with the location's era.

## Arcade / shooter

- Projectiles, power-ups and pickups are mostly code-drawn effects; the concept art is the player's ship or tool and a few power-up icons.
- Content-filter-safe wording matters most here: describe ships and tools by shape and energy vocabulary (`item-sheets.md` §4).
- Faction colors for shots (player vs enemy) plus a shape difference (round vs elongated) keep dense screens readable.

## Strategy / builder

- Buildings and units follow the tower rules: shared base block, family sheet, footprint as data, construction stages as edits (`towers-and-placeables.md`).
- Resource icons: one family sheet, code glyphs in the HUD.

## 3D games

- The item sheet (side view + game camera) is the brief for a modeller or an image-to-3D run (adapter in `game-asset-generation`); write pivot point, attach point to the hand, emitter point and scale in meters before modeling.
- Icons are rendered from the approved model in one lighting setup, not generated separately — they will always match.
- Readability is checked from the game camera at the smallest viewport, not on the model sheet.

## Non-combat games: rewards and collectibles

When nothing is fought, items are rewards, collectibles, tools and cosmetics:
- Every reward needs a moment (when it is earned), a place (where it is shown afterwards) and a reason (what it unlocks or says).
- Collectible sets: a visible set with empty slots motivates completion; show progress by code (empty silhouettes, counters).
- The "reads as its type" check becomes "reads as worth having": warm, bright, simple silhouettes; avoid making rewards look like hazards or UI buttons.
- Reward feel comes from code and sound (pop, fly-to-counter, short chime), budgeted in `game-ux-ui` and `game-audio`.
