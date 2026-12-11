# Item — <name> (`<id>`)

> Status: idea | **text approved** | sheet approved | inserted | in game | cut · Canon: v<N> (`checkpoint: <id> canon`, D-<nnn>)
> Write this file in the user's language. The canon block and every prompt stay in English; when the user does not write in English, keep a short translation or summary under the canon block for the checkpoints (`../game-studio/references/gates.md` §2).
> Values in angle brackets are fictional examples (Fog Watch): replace them, never copy their content.
> Precedence: the approved sheet beats this text; this text beats a prompt. When they disagree, follow the image and update this file.

## 1. Role

| Field | Value |
|---|---|
| Type | <held / tower / fortification / pickup / reward / collectible / currency / consumable / upgrade / cosmetic / key-item / icon-family> |
| Function in play | <what it does, in one line, with range or area: "throws a focused cone of light 4 cells ahead"> |
| Reads as | <the type the player must recognize at a glance: "ranged — a focused light thrower", "slows things — a horn", "worth picking up — a drop of oil"> |
| Story role | <why it exists in this world; the concept or story line that places it here> |
| Used by | <character ids from design/characters/, or "the player on a pad", or "dropped by enemies"> |
| Upgrade levels | <1, or the levels from the items index with what changes visibly> |
| UI slots | <every slot that shows it: build card, upgrade card, HUD, inventory, reward screen, codex…> |
| Render method per surface | <field: sprite from concept / code-drawn; cards: concept art; HUD: code glyph — from design/asset-plan.md> |
| Unlock / first appearance | <level or night, and the enemy or moment it answers> |

## 2. Shape and scale

| Field | Value |
|---|---|
| Size vs owner | <"about as long as the holder's forearm"; towers: "about 3× the hero's height"> |
| Parts by shape | <body, handle, rest, neck, emitter, plinth… each described by form, never by a real-weapon word> |
| Materials and colors | <material + color name (#hex) per part; player items light-colored with thick parts> |
| Where light comes from | <"only from the round front lens"; the game draws every beam, flash and spark> |
| Silhouette sentence | <"Its silhouette reads as a short drum with a hood pointing forward, held in two hands."> |
| Design language | <name of the art-bible `design-language` block it follows, or "none yet"> |

## 3. How it works (function check)

Answer every line before the first image; a player reads function from the silhouette.

| Question | Answer |
|---|---|
| Where is it held or mounted? | <right hand on the top handle, left hand under the drum> |
| How is it loaded or fed? | <a brass oil cell clips into the back> |
| Where does it aim, and is the direction obvious? | <the long axis and the hood point at the target> |
| Where does the effect leave the item? | <the front lens; the game draws the beam from this point> |
| Which parts have no function? (remove them) | <none> |
| How does it differ from the everyday object it comes from? | <a focusing lens and hood an ordinary lantern never has> |

## 4. Canon

Inserted into prompts word for word by `../game-art-direction/scripts/canon.py` (owned by `game-art-direction`). Drawable sentences only: shape, parts, materials, colors, size cue, light placement. No story, no purpose, no real-weapon words. Append the phrases of accepted edits at the end.

```canon <id>
<English, present tense. E.g. "A hand-held signal lamp about as long as a forearm: a short cream enamel (#EDE8DF) drum with a deep brass (#B8893B) hood that points forward, one round amber lens (#F2B35E) at the front, a curved brass carry handle on top and a short padded grip underneath. Thick simple parts, rounded corners, no small details.">
```

<Translation or summary in the user's language, if they do not write in English: shown at the checkpoints, never inserted into prompts. Delete this line otherwise.>

## 5. Holders and insertions

| Holder (character id) | Frame | Grip, step by step | Status | Job id |
|---|---|---|---|---|
| <maren> | <stand> | <right hand around the top handle, elbow bent at about 90°; left hand under the drum; the lamp points to the lower right, held at hip height on the right side of the body> | <approved> | <…> |

## 6. Upgrade levels (visual)

| Level | Edit phrase (one change) | Approved file | Job id |
|---|---|---|---|
| <2> | <"add a second lamp above the first and a reflector hood"> | <art/items/<id>/approved/t2.png> | <…> |

## 7. Approved images

| File | What | Job id | sha256 (sheets that get cut) | The user's words |
|---|---|---|---|---|
| <art/items/<id>/approved/sheet-v1.png> | <item sheet> | <…> | <…> | «<verbatim>» |

## 8. Readability

| Check | Result | Evidence |
|---|---|---|
| Reads as its type at real size (strip at <36>/<100> px, light and dark ground) | <pass / fail + why> | <art/items/_review/<id>-strip.png> |
| Silhouette distinct from the other items of its family | <…> | <silhouette sheet path> |
| Icon readable at 24 / 32 / 48 px (if it has an icon) | <…> | <strip path> |

## 9. Accepted exceptions

Breaks of an art-bible rule the user accepted; later agents must not "fix" them. Copy each into the art bible's exceptions table.

| Exception | Where | Decision |
|---|---|---|

## 10. Rejected takes and why

| Take | What was wrong (the user's words) | Rule it became (in docs/TASTE.md) |
|---|---|---|
