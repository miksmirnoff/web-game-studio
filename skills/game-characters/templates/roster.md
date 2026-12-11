# Roster

<!-- Create design/characters/roster.md from this template (if it exists, update it in place and
     add a version line; never overwrite the user's content). Prose in the user's language. One row
     per character the game shows anywhere (battlefield, portrait, card, cutscene). Characters not
     in design/concept.md or design/story.md need GATE-SCOPE before they are added. Rows marked
     "Example (fictional)" show the format only: delete them, never copy their content. -->

Version: v1 · Status: draft / locked (checkpoint: roster, D-0xx) · Source: design/concept.md vN, design/story.md vN

## Cast

| Id | Name | Role | Story function | Gameplay function | Silhouette idea | Speaks | Variants | Render method (battle / close-up) | Status |
|---|---|---|---|---|---|---|---|---|---|
| Example (fictional): maren | Maren | hero | keeps the lighthouse burning for six nights | the player builds as Maren; appears in scenes | flared coat + tall collar | yes | coat color (3 presets) | sprite + mask recolor / raster portrait | text approved |
| Example (fictional): pip | Pip | guide | Maren's robot gull, explains each new rule | drops the flare when the player taps | round riveted-tin body, oversized wings, one amber lens eye | yes | — | sprite / raster portrait | draft |

## On-screen sizes

From design/asset-plan.md or the art bible; derived from this game's own map and crowd size, never from a reference game.

| Unit | Height at 1920×1080 | Height on the smallest viewport (<w×h>) | Outline weight |
|---|---|---|---|
| hero (example, fictional) | ≈ 136 px (≈ 13 % of height) | ≈ 48 px (667×375) | ≈ 1.5 % of height |
| regular enemy | | | |
| boss | | | |

## Distinctness table

| Id | Main color | Head / hair / headgear | Footwear | Build | Heads tall | Signature wearable or gadget |
|---|---|---|---|---|---|---|
| Example (fictional): maren | harbor teal (#2F7F86) with lamp-amber piping | black bob, navy watch cap | tall navy rubber boots | sturdy | 3 | brass pocket barometer |

Shared team traits (stated explicitly in every prompt of that side): <e.g. warm lamplight accents, brass fittings>.

## Proportions

| Group | Heads tall | Notes |
|---|---|---|
| lead hero | 2.5–3 | |
| other heroes | 3 | each with its own build |
| regular enemies | | |
| bosses | | bigger by body type or scale, not only by color |

## Enemy families

One silhouette, one recognizable detail, one attack, one trait per type. The elite is the same family, visibly bigger and armored.

| Family | Regular | Elite | Health | Speed | Armor | Damage | One trait | Countered by | Silhouette |
|---|---|---|---|---|---|---|---|---|---|
| Example (fictional): crawler | crawler | crawler-shell | medium | slow | low | low | climbs rocks and walls | lantern, beacon | low wide dome |
| Example (fictional): wisp | wisp | wisp-dense | low | fast | none | low | slips past slow towers | lantern, foghorn | small teardrop |

## Bosses

Default: big, tough, same attack as its family. A unique mechanic only if the user asks and it is budgeted (GATE-SCOPE).

| Id | Look (body type or scale that differs from its family) | Family | Battle | Entry point | Health multiple | Spectacle (camera move, title card, music change) |
|---|---|---|---|---|---|---|
| Example (fictional): murk-heart | a fog whale three lanes wide | drifter | night 6 | last wave | ×12 | slow camera pull-back, title card, music change |

## Speaker list (portraits)

Every speaking character × every variant and state that speaks. Confirm before the portrait batch.

| Speaker | Variant / state | Moods needed | Portrait file | Status |
|---|---|---|---|---|
| Example (fictional): maren | default | calm, worried, glad | | |

## Portrait framing

<!-- Inserted verbatim into portrait prompts by ../game-art-direction/scripts/canon.py ({{canon:portrait-framing}} in templates/prompts/portrait.txt). Keep it English and keep the fence name. -->

```canon portrait-framing
The top of the head sits about 9 percent below the top edge, the chin about 58 percent down, the head fills about 45 percent of the frame width, turned 10 to 15 degrees toward the viewer, gaze at the viewer, soft light from the upper left.
```

## Customizable attributes

| Character | Attribute | Choices | Method (code / rig / mask) | Surfaces affected |
|---|---|---|---|---|
| Example (fictional): maren | coat color | 3 presets | mask recolor | battlefield, selection, portrait |

## Count and cut list

| Character | Sheets | Expression sheets | Frames (stand, with item, actions) | Portraits | Runs (× ≈ 2 for new designs and poses) |
|---|---|---|---|---|---|
| Example (fictional): maren | 1 | 1 | 3 | 1 | ≈ 12 |

Cut first: costume sets, variants invisible at sprite size, rarely seen poses.

| Cut item | Why | Cut everywhere (concept, story, UI, code)? |
|---|---|---|
| | | |

## Lineup boards

| Version | File | Contents | The user's verdict |
|---|---|---|---|
| v1 | art/characters/_lineup/lineup-v1.png | <ids on the board> | |
