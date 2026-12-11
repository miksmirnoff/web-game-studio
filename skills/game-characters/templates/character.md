# Character: <Name> (`<id>`)

<!-- Create design/characters/<id>.md from this template (if the file exists, update it in place;
     never overwrite the user's content). Write prose in the user's language; the canon block
     and the face recipes are prompt text and stay in English.
     Never retype a canon block into a prompt: ../game-art-direction/scripts/canon.py inserts it
     verbatim. Lines marked "Example (fictional)" show the format only: delete them, never copy
     their content into the user's files. -->

| Field | Value |
|---|---|
| Id | `<id>` (lowercase, hyphens; used in file names and the generation log) |
| Role | hero / villain / enemy (family, tier) / boss / guide / NPC |
| Side | heroes / villains / neutral |
| Speaks | yes / no (if yes: expression sheet and portrait) |
| Status | draft → text approved → sheet approved → chain done → locked |
| Canon version | v1 |
| Locked by | D-0xx (see docs/DECISIONS.md) |

## Purpose

- Story function: <what the character does in the story, one sentence>
- Gameplay function: <what the player does with or against it, one sentence>
- Silhouette idea: <the one shape that makes it readable at sprite size>

Example (fictional, Fog Watch, `maren`): story — keeps the last working lighthouse burning for six nights; gameplay — the player builds and upgrades as Maren and appears as her in scenes; silhouette — flared knee-length rain coat plus a tall turned-up collar, a solid trapezoid at 48 px.

## Distinctness row

Values no other cast member shares. Fill before writing the canon block; compare with the roster's distinctness table.

| Main color | Head / hair / headgear | Footwear | Build (head units) | Heads tall | Signature wearable or gadget |
|---|---|---|---|---|---|
| <name (#hex)> | <...> | <...> | <shoulders ≈ N head-widths> | <N> | <...> |
| Example (fictional): harbor teal (#2F7F86) with lamp-amber piping | short black bob under a navy watch cap | tall navy rubber boots | sturdy, shoulders ≈ 2 head-widths | 3 | brass pocket barometer on a chain |

## Era line

Every prompt template inserts the art bible's world `era` block (`{{canon:era}}`). When this character's role name sounds old or fantasy, add one more era sentence about the character's own clothes as the last sentence of the canon block below, so it travels with the character.

Example (fictional): "She dresses in practical 1950s work clothes, with no Victorian, medieval or fantasy costume."

## Details and their reasons

Every visible detail needs a reason (role, mechanic or story beat). Remove details without one.

| Detail | Reason |
|---|---|
| <detail> | <reason> |
| Example (fictional): brass pocket barometer | story: she reads the fog before it comes; UI: the barometer needle is the wave timer |

## Canon block

English, drawable sentences only: face, hair, build in head units, outfit with materials, colors as "name (#hex)" plus the object, signature item, blank surfaces. No purpose, lore or plans. No weapon or tool in the hands. Edit phrases that changed the approved look are appended at the end, in order.

```canon <id>
<Name> is a <age> <role>, about <N> heads tall, with <build in head units>.
<Face: shape, skin, brows, iris size and color, lid position, mouth.>
<Hair: color, cut, how it sits.>
<Outfit: garments with materials, colors as "name (#hex)", cut.>
<Footwear.>
<Signature wearable or gadget.>
```

The prompt templates already add blank surfaces, empty hands, the backdrop and the view layout; keep those out of the canon block.

<Translation or summary in the user's language, if they do not write in English: shown at the checkpoints, never inserted into prompts. Delete this line otherwise.>

## Face recipes

| Mood | Recipe (concrete features, English) |
|---|---|
| neutral | <iris size and color, lid position, brow angle, mouth shape> |
| friendly | large warm irises with a highlight filling most of the eye, relaxed slightly lowered lids, soft closed smile |
| angry (villains) | narrowed eyes, brows drawn down and together, a tight cruel grin |

## Render method per surface

From design/asset-plan.md. Anything the player customizes is code, rig or mask on every surface that shows the player's version.

| Surface | Method (code / sprite sheet / rig / raster / mask recolor) | Size on screen |
|---|---|---|
| battlefield unit | <...> | <px desktop / px smallest phone> |
| dialogue portrait | <...> | <...> |
| selection or card | <...> | <...> |
| cutscene | <...> | <...> |

## Customizable attributes

<none / list: coat color (mask recolor), hat (separate layer) ...>

## Approved images

| Step | File | Job id | Parent job id | Approved with (the user's words) |
|---|---|---|---|---|
| sheet | art/characters/<id>/approved/sheet-v1.png | <...> | — | «...» |
| stand | art/characters/<id>/approved/stand-v1.png | <...> | <sheet job id> | «...» |

Only images in this table may be used as references. Superseded images move to `art/characters/<id>/superseded/` with a line in the history.

## Chain status

| Frame | Parent | Item (game-items id) | Status | Concept-only or final | Notes ("solve in code" after two misses) |
|---|---|---|---|---|---|
| stand | sheet | — | planned | concept | |
| with item | stand | <item-id> | planned | concept | |
| action: <pose> | with item | <item-id> | planned | concept | |

## Expressions and portrait (speaking characters)

| Mood | File | Job id | Status |
|---|---|---|---|
| neutral | | | |

## Variants

| Variant id | What differs | Own face features (3–4) | Sheet | Status |
|---|---|---|---|---|
| <id>-<variant> | <...> | <jaw, nose, lips, eyes> | | |

## Rejected (mirrored to docs/TASTE.md)

- <what was rejected> — «the user's words» → rule: <prefer ... / never ...>

## History

- v1 — <what changed>, D-0xx

## Open questions

- <...>
