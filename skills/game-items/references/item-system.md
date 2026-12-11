# Designing the item list as a system

Open in steps 1–3 of the procedure: before any item image exists. Everything here is free to change; after the first paid sheet it is not. The "Fog Watch" column and tables are the plugin's fictional example (Example (fictional)): copy the format, never the content.

## 1. Where items come from

Derive items from the core loop and the mechanics, never from a wish list. Read the concept's mechanics ledger and the story's story↔mechanics map, then ask for each verb of the core loop: what does the player hold, place, collect, spend or unlock to do it?

| Loop verb | Item kinds it creates | Example (fictional): Fog Watch |
|---|---|---|
| Attack, defend, block | held items, towers, traps, fortifications, projectiles | lantern, foghorn and beacon (3 tower types); signal lamp (held in scenes) |
| Earn, collect | currencies, drops, pickups, collectibles | oil (currency and field drop), lost lanterns (collectible) |
| Spend, grow | upgrades, tiers, shop entries | 3 tiers per tower type |
| Protect, lose | objectives, lives | harbor lamps (lit, dim, out) |
| Use a power | abilities, consumables, cooldown buttons | Pip's flare (code-drawn) |
| Express yourself | cosmetics | Maren's coat colors (color mask by code) |

Every item must earn its art, its place on the screen, its UI control and a purpose (studio rule 3). An item that appears in no mechanic is cut; one that appears in a mechanic but in no UI slot is a bug in the UI spec.

## 2. Fields per item (the Items table)

| Field | Why it is needed |
|---|---|
| Function | What it does in play, in one line with range or area. Decides the type it must read as. |
| Type | Held, tower, pickup, reward, currency… Decides the sheet format, the review checks and the size class. |
| Used by | Who holds, places or drops it. Held items need the holder's approved stand frame for insertion. |
| Levels | Each level needs a visible change and usually one more image. |
| UI slots | Every place it is shown. Each slot later gets a size class and a source (concept or code). |
| Render method per surface | From `design/asset-plan.md`: field sprite from concept, code-drawn, concept art on cards, 3D model. Anything the player customizes is code, masks or a rig. |
| Status | idea → text approved → sheet approved → inserted → in game, or cut. |

Example (fictional) — Fog Watch items table, filled:

| id | name | type | function | used by | levels | UI slots | render method | status |
|---|---|---|---|---|---|---|---|---|
| lantern | lantern | tower | steady warm light in a circle pushes fog creatures back | the player, on a lamp post | 3 | build card, upgrade card, field | sprite from concept (field); concept art (cards) | text approved |
| foghorn | foghorn | tower | a sound cone slows every creature in it | the player, on a lamp post | 3 | build card, upgrade card, field | sprite from concept; sound rings by code | text approved |
| beacon | beacon | tower | burns oil high and reaches farther than a lantern | the player, on a lamp post | 3 | build card, upgrade card, field | sprite from concept; beam by code | text approved |
| signal-lamp | signal lamp | held | the hand lamp Maren holds in scenes and portraits (no mechanic; a story prop) | maren | 1 | dialogue portrait, scenes | concept art; inserted into Maren's frames | text approved |
| oil | oil | currency/pickup | dropped by every dispelled creature, spent on towers | everyone | — | HUD counter, build cards, field drop | code glyph (HUD); concept (cards, drop) | text approved |
| harbor-lamp | harbor lamp | objective | the lives: one goes out when a creature reaches it | the town | 3 states | field, HUD | sprites lit / dim / out; HUD by code | text approved |
| lost-lantern | lost lantern | collectible | one hidden per map; together they light the sea wall in the finale | the player | 1 | map screen, reward card | concept art | idea |
| flare | flare | ability | Pip drops a flare where the player taps; cooldown | pip | 1 | ability button | code-drawn flare; glyph by code | in game |

## 3. One metaphor for the whole arsenal

Choose one unifying idea for everything the player fights or builds with, derive each unit's effect from what the object does in real life, and write it as a canon sentence in the items index and the art bible.

- Why: a shared metaphor makes the world coherent, gives each unit an instant name, joke and unlock line, keeps the tone light, and makes prompts simpler. In the source project the "pure action" alternative (beams, rockets, turrets) was rejected, and designs without the rule drifted into real-gun looks (a coin launcher came out looking like a submachine gun).
- Form: object → what it does in everyday life → what it does in battle → hits air / ground / armor / crowds → unlock area → catchphrase for its unlock card.
- Example (fictional): "Everything on the keeper's side is harbor equipment that makes light or sound. Nothing on that side is a real-world weapon: no gun shapes, no blades, no explosives." Lantern → lights the street → pushes fog back in a circle. Foghorn → warns ships → its blast slows everything in the fog. Beacon → guides ships from far away → reaches farther than any lantern.
- The opposing side may use a contrasting language (cold technology, organic shapes) — write its sentence too.
- The rule is for people and briefs. Never paste its "never" half into an image prompt: real-weapon words trip content filters even inside a negation, and negative lists pull the named thing in. Prompts get the positive half through the canon blocks and the design-language paragraph ("harbor equipment that makes light or sound").

## 4. Violence level and faction feedback

Take the violence and tone policy from the concept (`game-idea` decides it). Record per side: projectile or effect color, hit effect, defeat effect. All of it is drawn by code; image prompts never paint it.

- Why: blood narrows the audience and clashes with any sponsor or brand; faction-colored effects improve readability. The source project used warm yellow and violet for the heroes' shots, crimson for enemies, and enemies burst into confetti, stars or sparks.
- Pair each color with a brightness or shape difference so the board still reads for color-blind players (general practice).
- Example (fictional): the keeper's side uses lamp-amber (#F2B35E) rings of light; creatures thin into mist; no weapons, no blood (age 10+).

## 5. Each role's item comes from the mechanic and must read as its type

Decide the item type from the core mechanic before any pose or frame is drawn, then prove the item reads as that type at game size.

- Ranged roles get items whose silhouette has a long axis pointing at the target and a visible emitter at the front; melee roles get items whose reach is visible; area roles radiate; slowing or support roles show how they act (a horn's bell, a net's frame).
- Why: after a genre switch to tower defense, one hero still carried a blade. The agent proposed keeping it to avoid redoing about 10 images (about 20 credits); the user insisted on a futuristic light gadget, and the first replacement "looked like a club". A sunk-cost argument is not a design reason: redraw.
- Fill this table while the item list is drafted:

| Role | Item | Attack range | Effect color | Hit effect | Defeat effect | Reads as |
|---|---|---|---|---|---|---|
| Example (fictional): lantern tower | lamp in a cage | 2–3 cells, circle | lamp amber | glow | mist | a light that shines all around |
| Example (fictional): foghorn tower | horn bell | 3 cells, cone | pale blue rings | slow | — | something loud pointing one way |
| Example (fictional): beacon tower | lens drum on a tall post | 5 cells, line | lamp amber | warm ring | mist | a light that reaches far in one direction |

## 6. Upgrade levels must change the silhouette

Each level adds or enlarges one big part (a second lamp, a taller post, a hood, a cage); color or number changes alone are invisible at 36–48 px. Plan levels as one family sheet, then single-change edits. Write the visible change and the gameplay change side by side in the Upgrade levels table.

## 7. Counter matrix and unlock schedule (combat games)

Introduce each tower, held item or ability together with the enemy it answers, and keep an explicit table of who hits air, armor and crowds.

- Why: paired introduction teaches counters without a tutorial; the coverage table prevents battles nothing can win. In the source project the user had to ask for two towers that could hit flyers.
- Rule: every enemy and boss has at least 2 counters available at its first appearance. Check with `scripts/item_check.py counters design/items/index.md`.
- Unlock one or two counters per area; each gets a pause card (counter, one line from its operator or guide, purpose) and a wave built to show it off.
- Example (fictional): crawlers (night 1) are answered by the lantern and the level-2 lantern (its reflector hood adds a forward cone); wisps (night 2) by both lantern levels; the foghorn arrives on night 3 for crowds, the beacon on night 4 with the drifters, which the beacon and the foghorn answer; the flare dive (night 5) and the beacon answer the heart of the Murk on night 6.

## 8. Secondary build systems stay minimal

Offer one fortification or trap with one upgrade. Define what breaks it and what happens when it burns out; cost it with the same value method as towers.

- Why: four to six fortification ideas each needed art, UI, counters and balance; the user collapsed them to one live cable that shocks and burns out after 3 waves, upgradeable once to a barricade that holds enemies.

## 9. Economy, rewards and collectibles

General practice (not from the source project) — the source project's only economy method was value per coin, which `game-testing` covers.

- Keep currencies to one or two for a small game. Every currency needs at least one source and one sink the player cares about; write both in the Economy table.
- Rarity or quality tiers: draw the tier frame, glow and color in code around one concept image per item; add a shape cue (corner notches, frame thickness) so tiers survive color blindness.
- Reward feel ("juice"): the moment of earning is mostly code and sound — the pickup pops, flies to its counter, the counter bumps, a short bright sound plays. Budget it in `game-ux-ui` and `game-audio`, not as extra images.
- Collectibles need a slot that shows found and missing ones (silhouette or "?" by code), a reason to collect (story pay-off, cosmetic, achievement), and a hiding rule that does not block progress.
- Inventory UX (if the game has an inventory): one icon per item at one size class, a detail view with the concept art, stack counts drawn by code. Hand the screen to `game-ux-ui`.

## 10. Count and cut list

Estimate images before the first run (benchmarks from one project, as of Dec 2026 — measure the real unit price with a probe through `game-asset-generation`):

| Asset | Typical effort |
|---|---|
| New held item | 2–6 runs to an approved sheet; one staff took 5 misses in about 11 minutes, then a three-variant sheet; about 12 credits in all |
| Tower family (one sheet) | about a dozen iterations at about 3 credits each; a rework from "toy-like" took about an hour and 5 edits |
| Icon family | 2 runs (4 credits): the first sheet had defects, the second was clean |
| Card icon (concept art) | about 2 credits per image at 2k |
| Insertion into a character frame | 1–3 runs per holder and frame |

Propose cuts the player would not miss: tiers that do not change play, items invisible at their size, an extra tower type where an ability does the job (example, fictional: a fourth tower type was cut for Pip's flare to keep three build buttons).

## 11. Taste questions (one batch, each with a recommended default)

Ask the ones `docs/TASTE.md` does not answer yet:
1. Should the player's items look like real equipment, or everyday objects turned into gadgets? (Default: everyday objects turned into gadgets — one metaphor.)
2. How violent can hits be: sparks, confetti, mist, or more? (Default: the concept's policy.)
3. How serious should towers feel next to the heroes: toy-like or heavy machines? (Default: heavy, about 3× the operator.)
4. What does "<the user's style word: futuristic, cozy, gritty>" mean to you? Show me one object you love. (Turn the approved exemplar into a design-language paragraph.)
5. Which device matters most? (Decides thickness, light colors, icon sizes.)

Record every answer as a rule in `docs/TASTE.md` (Art) with the user's words.
