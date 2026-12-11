# Art bible — <Game title>

> Status: **draft** | locked (style frame picked at GATE-STYLE, text locked at a checkpoint, D-<nnn>) · Version: v<N> · Style anchor: `art/style-frames/<file>.png` (job <id>)
> Write this document in the user's language; keep every canon block, the lint block and every prompt in English.
> Example (fictional): the filled rows and "e.g." texts come from the plugin's teaching game (a harbor tower-defense). Replace them all; never keep their names, colors or words.

## How to use this file

1. Read the whole file before writing any image prompt, including a quick probe.
2. Insert canon blocks into prompts **by script**, never by retyping: `canon.py build --root . --template <skeleton> --out <prompt file> --set <slot>=<value>` (script owned by `game-art-direction`). Change only the `[bracketed slots]`. Each block sits under its own heading named like its id, so `{{block:design/art-bible.md#<id>}}` pulls exactly that block.
3. Precedence: an approved image beats this text; this text beats a prompt. When text and the anchor image disagree, follow the image and update this file in the same session.
4. Model syntax (formula order, reference limits, parameters) lives in the provider adapter of `game-asset-generation`, not here. This file holds content only.
5. Run `canon.py check --root . <prompt file>` and `prompt_lint.py --root . <prompt file>` before every paid run (the linter reads this file's lint block and era line).
6. Every `<…>` inside a canon fence is template text. `canon.py list` marks such a block PLACEHOLDER, and `build`, `check` and `prompt_lint.py` refuse it: write the block or delete an optional one.

## Versions

| Version | What changed | Decision | Stale downstream artifacts |
|---|---|---|---|
| v1 | Locked on style frame B | D-<nnn> | — |

## 1. References

| # | Reference (described in words; never uploaded to a model) | Governs | Take | Do not take |
|---|---|---|---|---|
| R1 | <e.g. a gouache picture book about a seaside town, user's photo> | rendering, palette | <soft gouache texture, warm lamplight against blue dusk> | <its page layout, its characters> |
| R2 | <…> | <proportions / line / UI / mood> | <…> | <scale, mechanics, camera, IP> |

## 2. Direction

**Direction:** <X> meets <Y>. Take from <X>: <…>. Take from <Y>: <…>. Avoid: <…>.

### Mood words → visual vocabulary

| Mood word (user's) | Reading chosen | Materials / shapes / light / color | Not this (rejected readings) |
|---|---|---|---|
| <cozy> | <reading A> | <rounded roofs, knitted textures, warm window light #F2B35E> | <rustic farmhouse props, sepia> |

### Not this

- <Rejected look in the user's words, e.g. «too toy-like»> → <what it means visually>

## 3. Era and world

#### era

```canon id=era
<One or two sentences that date every image, e.g. "A small harbor town in the 1950s: oil and early electric lamps, valve radios, steam tugs, brass and canvas; nothing medieval or fantasy.">
```

Role names that sound fantasy or old (keeper, wizard, master, guardian): list them here with the wearable or gadget that dates each one to the game's era.

A game with two eras (present day and flashbacks) may add named blocks such as `era-flashback` and include the one each scene needs. The linter checks only the `era` block: justify its era-line warning in the prompt file's Rules check.

## 4. View and dimension

#### camera-characters

```canon id=camera-characters
<e.g. "A flat 2D illustration seen from a three-quarter front view at eye level, one fixed angle, even soft light from the upper left.">
```

#### camera-maps

```canon id=camera-maps
<e.g. "A flat 2D painted game board seen from about 60 degrees above, one fixed angle, the ground plane filling the frame, roads running along the frame's horizontals and verticals.">
```

For builders and humans (not for image prompts): strictly 2D, no 3D models, no 3D scene, no camera rotation or tilt. <Or the 3D equivalent from the Core Lock.>

Pixel art: <no | yes — grid <16/32> px, palette <N> colors> (engine and UI read this line).

3D only: material families <…>, poly budget per class <…>, texel density <…>, render camera and light for style frames <…>.

## 5. Style paragraphs (canon)

Keep skin, hair and fabric out of shared paragraphs: they live in each character's own canon block (`design/characters/<id>.md`).

#### style-characters

```canon id=style-characters
<Written from the approved anchor image: medium, line, shading, color handling, proportions. No character's skin, hair or clothes.>
```

#### style-objects

```canon id=style-objects
<Materials, edges, glow and shading only; no person, skin or body words. Ends with: "No person, hand or character appears in the image.">
```

#### style-backgrounds

```canon id=style-backgrounds
<Softer, darker and lower in contrast than characters; no outlines on the board; nothing shines brighter than the characters.>
```

#### design-language

Optional: delete this block if the game has no design language yet; item templates include it only when it is filled.

```canon id=design-language
<Optional: named design language extracted from an approved exemplar, e.g. "Harbor kit: weathered white enamel, rounded corners, brass-free, light only from small round amber lamps.">
```

## 6. Palette

Reserved warning color: used only for gameplay danger, never on characters, props or decoration. Pair it with a shape or value cue for color-blind players.

| Role | Name | Hex | Side | Where used |
|---|---|---|---|---|
| hero base | lamp amber | #F2B35E | heroes | Maren's coat trim, Pip's eye |
| hero accent | harbor teal | #2F7F86 | heroes | Maren's coat |
| enemy base | fog violet | #6B5B95 | enemies | fog creatures |
| neutral dark | night slate | #1E2430 | world | night sky, deep water |
| neutral light | sea foam | #EDE8DF | world | highlights, UI ground |
| reserved warning | signal red | #E8412C | gameplay | danger telegraph only |

Shadows and highlights: derived by `style_aids.py palette` (shadow = mix(darken(base), shadow hue); highlight = lighten(mix(base, highlight hue))). Exported to `design/palette.json`.

## 7. Line, shading, shape language

| Layer | Line | Shading | Notes |
|---|---|---|---|
| Characters | <e.g. dark tint of the local color, ~1.5 % of figure height> | <two-tone soft cel> | |
| Objects / towers | <…> | <…> | |
| Maps / backgrounds | <no outlines> | <soft painted, lower contrast> | |
| Cutscenes | <…> | <…> | |
| UI (code) | <…> | <…> | must sit with the art above |

| Side | Shapes | Materials | Shadow hue | Highlight |
|---|---|---|---|---|
| Heroes | <rounded> | <…> | <warm> | <soft> |
| Enemies | <wispy, sharp tips> | <…> | <cold> | <hard white> |

Enemy marker that flips on defeat: <e.g. glowing violet eyes>.

## 8. Proportions and silhouettes

| Character / class | Heads tall | Build (in head units) | Silhouette rule |
|---|---|---|---|
| <maren> | <3> | <shoulders 2 head widths> | <watch cap + long coat read at 36 px> |

Rules: builds in head units, never "slim" or "tall"; every cast member differs in main color, head/hair/headgear, footwear and build; elites are visibly bigger or wider; bosses differ by body type or scale.

## 9. Readability at real size

| Asset class | Desktop (1920×1080) | Smallest phone (<844×390>) | Check |
|---|---|---|---|
| Hero unit | ~100 px tall (~9 % of height) | ~36 px | `size_board.py --heights 100,36` |
| Enemy unit | <…> | <…> | lineup with heroes |
| Card art | ≥ 64 px | ≥ 64 px | concept art |
| HUD glyph | ≤ 24 px | ≤ 24 px | code-drawn |

## 10. Never generate (code or overlay files draw these)

| Never in a generated image | Drawn instead by | Positive phrase for prompts |
|---|---|---|
| Text, letters, numbers, labels | code / UI | "every surface where a letter or number could appear stays blank" |
| Logos and brand marks | overlay of the real file | "a blank rounded panel where a mark could go" |
| UI: bars, buttons, frames, range circles, arrows | code | — |
| Effects: flashes, beams, explosions, hit sparks | code | "the flash is added later by the game engine" |
| Cast shadows under units | code | "no floor and no cast shadow: the game adds the shadow" |
| <Anything the asset plan marks code-drawn> | code | |

Accepted exceptions (the user accepted a break of a rule above; later agents must not "fix" these):

| Exception | Where | Decision |
|---|---|---|

## 11. Models per asset class

| Asset class | Model (from the comparison probe) | Why | Measured unit price (date) |
|---|---|---|---|
| <characters> | <model id from the job record> | <…> | <… credits, as of …> |

One model per character chain; switching models starts a new sheet.

## 12. Canon by asset

Identity blocks for characters, items and locations live in their own files (`design/characters/<id>.md`, `design/items/<id>.md`, `design/locations/<id>.md`), written by `game-characters`, `game-items` and `game-locations` as fenced `canon <id>` blocks; `canon.py` reads them there. List here only the asset ids, their accepted job ids and the edit phrases appended after approval.

## 13. Taste rules and trigger words

Taste rules live in `docs/TASTE.md` (Art section). Words that misfired with the chosen model:

```lint
# word | what it pulled -> replacement
iridescent | cold rainbow neon -> "soft pearl sheen"
mobile game | glossy casino look -> "browser game illustration"
```

## 14. Open questions

- <…>
