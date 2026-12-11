# Items — <Game title>

> Status: **draft** | locked (`checkpoint: items index`, D-<nnn>) · Version: v<N>
> Write this file in the user's language. Keep ids, canon blocks and every prompt in English.
> Check it with `item_check.py index --root .` (and `counters --root .` for combat games).
> Values in angle brackets and lines marked "Example (fictional)" come from the plugin's made-up game Fog Watch: replace them, never keep or copy their content.

## Metaphor rule

> For people and briefs only: image prompts get the positive half through canon blocks, never the "nothing is a weapon" sentence (real-weapon words trip content filters even in a negation).

<One sentence for the player's side and one for the opposing side: what the things are made of and what they never are.
Example (fictional): "Everything on the keeper's side is harbor equipment that makes light or sound: lanterns, foghorns, signal lamps. Nothing on that side is a real-world weapon: no gun shapes, no blades, no explosives." / "The fog side carries nothing; its creatures are the threat.">

## Violence and feedback

Decided in `game-idea` (violence and tone policy). Effects are drawn by code; image prompts never paint them.

| Side | Projectile or effect color | Hit effect | Defeat effect | Drawn by |
|---|---|---|---|---|
| <keeper's side> | <lamp amber (#F2B35E)> | <a warm ring of light> | <the creature thins into mist> | code |
| <opposing side> | <cold violet (#6B5B95)> | <a cold flicker on the lamp> | — | code |

## Items

One row per item, tower, pickup, reward, currency or icon family. `type`: held, tower, placeable, fortification, trap, projectile, pickup, reward, collectible, currency, consumable, upgrade, cosmetic, key-item, ability, equipment, icon-family (combine with `/`). `render method` comes from `design/asset-plan.md` per surface (concept art, sprite from concept, code-drawn, 3D model).

| id | name | type | function | used by | levels | UI slots | render method | status |
|---|---|---|---|---|---|---|---|---|
| <lantern> | <lantern> | <tower> | <steady warm light in a circle pushes fog creatures back; hits floating and crawling> | <the player, on a lamp-post pad> | <3> | <build card, upgrade card, field> | <sprite from concept (field); concept art (cards)> | <text approved> |
| <id> | <name> | <type> | <what it does in play, in one line> | <who or what uses it> | <1 or —> | <every slot that shows it> | <per surface> | <idea / text approved / sheet approved / in game / cut> |

## Upgrade levels

Every level changes the silhouette or a large shape, not only color or numbers.

| id | level | what changes visibly | what changes in play | cost |
|---|---|---|---|---|
| <lantern> | <1> | <one round lamp on a short post> | <radius 2 cells> | <20 oil> |
| <lantern> | <2> | <a taller post, a second lamp, a reflector hood> | <radius 2.5 cells, brighter> | <35 oil> |
| <lantern> | <3> | <a lens drum on top, brass cage> | <radius 3 cells, stuns drifters> | <60 oil> |

## Shared blocks

Canon blocks reused word for word in family and icon sheets (`../game-art-direction/scripts/canon.py` reads them from this file). Delete the ones the game does not need.

```canon tower-block
<Plinth, armor and trim language shared by every tower; glow color and where light comes from; the operator's position and size if towers have operators; height ratio to the operator or hero; blank surfaces. Example (fictional): "Every tower stands on the same square granite plinth with a brass rim and is built from the keeper's equipment: cream enamel panels, brass rivets, rounded corners, light only from round amber lenses. Each tower is about three times as tall as Maren. Every flat surface stays blank.">
```

```canon icon-block
<Shared icon look: one compact object per icon, bold simple silhouette, the same line weight and light direction, light colors with thick parts, plain flat background around each icon.>
```

## Counter matrix

Combat games only. Columns after `first appears` are every counter the player has (towers, tiers that change the role, held items, abilities). A cell counts as a counter unless it is empty, `—`, `no` or `×`. Every enemy and boss needs at least 2 counters available at its first appearance.

| enemy | first appears | <lantern> | <lantern level 2> | <foghorn> |
|---|---|---|---|---|
| <crawler> | <1> | <✓> | <✓ cone> | <✓ slows> |

## Unlock schedule

Introduce each counter together with the enemy it answers; the pause card names both.

| counter | unlocked at | answers | pause card line |
|---|---|---|---|
| <lantern> | <1> | <crawler> | <"Light pushes the fog back."> |

## Economy

Only if the game has currencies, drops or rewards. Every currency needs at least one sink the player cares about.

| currency or reward | sources | sinks | shown in |
|---|---|---|---|
| <oil> | <dropped by every dispelled creature; carry-over bonus per surviving lamp> | <building and upgrading towers> | <HUD counter (code glyph), drop pickup in the field, build cards> |

## Count and cut list

| item | images (sheet + tiers + icons + insertions) | expected runs (×2 for new designs) | method | keep / cut |
|---|---|---|---|---|
| <lantern> | <1 family sheet + 3 tier edits + 1 card icon> | <8> | <sprite from concept> | <keep> |

## Open questions

- <…>
