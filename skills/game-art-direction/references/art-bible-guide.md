# Writing and locking the art bible

Open this when you draft `design/art-bible.md` (template: `templates/art-bible.md`; on a fresh project the scaffold already holds an untouched copy: fill it in place), when you lock it after GATE-STYLE and its checkpoint, and whenever you bump its version.

## What the art bible is

The single source of game **content** for every image prompt: world and era, camera, style paragraphs, palette, line and shading, proportions, sizes, what is never generated, models per class, canon blocks. Model **syntax** (formula order, reference limits, parameters) lives in `game-asset-generation`'s provider adapters, kept apart so a model change does not rewrite the canon. When the two disagree on content, the bible wins.

Write prose in the user's language. Keep canon blocks, the lint block and anything pasted into prompts in English (image models follow English best).

## Lock on an image, not on words

1. Draft sections 1–4 (references, direction, era, view) and the palette before any spend.
2. After GATE-STYLE picks a frame, open the approved style frame at full size and write the style paragraphs **from that image**: medium (gouache, cel, vector, pixel), line (color, weight as % of figure height, presence on which layers), shading (number of tones, edge softness, light direction), color handling (saturation, where accents go), proportions (heads tall).
3. Put the anchor image path and job id in the header. The header line "an approved image beats this text" is not decoration: when text and image disagree later, follow the image and fix the text in the same session.

## Canon blocks

`scripts/canon.py` is the plugin's only canon tool: every skill stores, extracts and inserts canon with it. Format:

````
#### style-characters

```canon id=style-characters
A soft gouache picture-book illustration with ... (no character's skin, hair or clothes)
```

```canon maren
Maren, a woman in her late thirties, ... wearing a [coat] rain coat.
```
````

The second block lives in `design/characters/maren.md` (example, fictional): per-character details and their slots belong there, never in the shared style block, so a build of the shared block needs no `--set`.

- Both info strings parse: `canon id=<id>` (art bible) and `canon <id>` (character, item and location files). Ids are lowercase, `-` separated, unique across `design/art-bible.md`, `design/characters/*.md`, `design/items/*.md` and `design/locations/*.md` (the default sources).
- Shared blocks in the bible: `era`, `camera-characters`, `camera-maps`, `style-characters`, `style-objects`, `style-backgrounds`, `design-language`. Put each under its own heading named like its id, so a heading include pulls exactly that block. Asset blocks (`maren`, `signal-lamp`, `harbor-night`) live in the asset's own design file, written by `game-characters`, `game-items` and `game-locations`.
- Templates insert blocks with `{{canon:<id>}}` or `{{block:<file>#<id-or-heading>}}`; both pull exactly one block. A heading that holds two or more blocks is an error, never "the whole section".
- `[slot]` words (lowercase) are the only parts a prompt may change: pose, view, outfit, item, time of day. Shared bible blocks carry no per-character slots. `canon.py build --set slot=value` fills them and refuses to leave one open (`--allow-open-slots` only for a draft probe before the lock).
- Insert blocks only with `canon.py build`; verify with `canon.py check` before every run (a prompt the tool built passes its own check). Why: a retyped character block kept 31 of 57 sentences verbatim and the face drifted even with the right reference; a single paraphrased garment word ("puffer vest" for "smooth softshell") produced a quilted jacket.
- Keep skin, hair and fabric words out of shared paragraphs: they live in each character's canon block. A shared style paragraph that contained the first hero's skin tone pulled the next hero toward the same skin.
- When an approved edit changes a character, append the edit phrase to its block, in order, and bump the bible version.

```bash
python3 <skill-base>/scripts/canon.py list --root .          # every block, its words, slots and file
python3 <skill-base>/scripts/canon.py get style-characters --root .
```

## Style paragraphs per kind of asset

| Block | Contains | Never contains |
|---|---|---|
| `style-characters` | medium, line, shading, light, proportions | a specific character's identity, skin, hair or clothes |
| `style-objects` | materials, edges, glow placement, shading; ends with "No person, hand or character appears in the image." | skin, hair, body, faces — with the character paragraph, the model added a stranger next to a staff; with the object paragraph and that sentence, three sheets in a row came out clean |
| `style-backgrounds` | softer, darker, lower contrast than characters; nothing shines brighter than the units; line treatment for the board | characters, text, UI |
| `design-language` | the materials and shape vocabulary of one approved exemplar of a subjective word ("futuristic", "cozy") | — |

The design-language block comes from an approved object: for one user "futuristic" turned out to mean the language of one helmet (seamless glossy white, hidden seams, graphite accents, light only from narrow slits); that paragraph then anchored a staff, an outfit and the towers.

## Palette

- Roles, not just colors: one color family per side (heroes / enemies), neutrals, and **one reserved warning color** used only for gameplay danger — never on characters, props or decoration, or it stops meaning danger.
- Hex always with a name and where it is used; in prompts write hex with a color name and object ("a harbor-teal (#2F7F86) rain coat"); a bare hex is ignored by the models tested.
- Enemies need their own style paragraph or palette column; swapping one phrase left the warm hero palette dragging enemies toward hero colors.
- One "enemy-controlled" marker (glowing eyes, a color band) that flips on defeat or liberation is cheap and readable.
- Run `style_aids.py palette` to derive shades, check shadows really are darker, check the reserved color stands apart, and export `design/palette.json` for UI and tests.
- General practice (not from the source project): the reserved color must also differ in value or shape (icon, outline, pulse) so color-blind players read danger.

## Line, shading and shape per layer

Specify line color and weight and shading per layer (characters, objects, maps, cutscenes, UI) before backgrounds are made. In the source project cutscenes had near-black outlines and hatching while arenas had none; the game felt stitched together and the full fix would have needed paid regeneration plus redoing hand-traced animation paths. A cheap fix that worked: draw outlines as a multiply of a dark tint of the local color at partial strength (0.40–0.56 in that project) instead of black.

Shape language per side: e.g. heroes rounded, enemies wispy with sharp tips. Keep backgrounds calmer than units.

## Proportions and silhouettes

- Write builds in head units ("about three heads tall; shoulders about 1.6 head widths"), never "slim" or "tall". Adjective edits moved a figure 2–8 %; a head-unit measure narrowed the waist ~20 % and legs ~10 %. "Tall" pulled realistic ~7-head figures into a chibi style.
- Under long coats the garment cut sets the silhouette (measurements changed only 0–4 %): change the cut, not the body.
- Every cast member differs from the others in main color, head/hair/headgear, footwear and build — at 36–100 px outfits read only as color. Elites are visibly taller or wider; bosses differ by body type or scale.
- Thin parts thicker and held items lighter than looks natural: dark, thin details vanish at 36 px.

## Readability at real size

Write the on-screen size per asset class for the desktop reference resolution and the smallest supported phone (smallest row of `design/viewports.json`). Source-project values for a 2D tower defense: hero ≈ 100 px at 1080p (≈ 9 % of height), ≈ 36 px on an 844×390 landscape phone, outline ≈ 1.5 % of figure height. Size classes for UI: ≥ ~64 px card and menu slots use concept art; ≤ ~24 px HUD slots use code glyphs; ask in between. See `readability-review.md`.

## Never generate

List everything code or overlay files draw: text, letters, numbers, labels, logos, UI (bars, buttons, frames, range circles, arrows), effects (flashes, beams, explosions, hit sparks), cast shadows under units, and anything the asset plan marks code-drawn (fog effects, portals, pads). Each row gets a positive prompt phrase ("every surface where a letter could appear stays blank"; "the flash is added later by the game engine"; "no floor and no cast shadow: the game adds the shadow").

Why: models garble letters and logos; a baked effect cannot be animated, localized, recolored or mirrored; a portal that code already drew reappeared baked into a background — a wasted run and a duplicate on screen. Logos are overlaid from the real files. If sprites are mirrored, asymmetric emblems flip: overlay per direction or draw every direction.

**Accepted exceptions**: when the user accepts something that breaks a rule (an orange glow, a symbol on a shield), record it with the decision id. Later agents "fix" unrecorded exceptions.

## Models per asset class

Fill from the comparison probe (`model-probe.md`): model id as shown in the job record (a gallery once mislabeled the model), reason, measured unit price with date. One model per character chain; switching models starts a new sheet.

## Trigger words (the lint block)

````
```lint
iridescent | cold rainbow neon -> "soft pearl sheen"
```
````

One line per word that misfired with the chosen model: `word | what it pulled -> replacement`. `prompt_lint.py` fails any prompt containing them. Examples from the source project: "iridescent" pulled cold rainbow neon; "tiny pupils" read as fear or anger; "mobile game" pulled gloss while "browser game" did not; "sheet" plus hex codes pulled labels and swatch panels; brass, canvas and plants pulled rustic. Add a line after every rejection whose cause was a word.

## Versioning, re-lock and stale artifacts

- Bump the version on every content decision with a "what changed" row (expect many versions in the first days). Keep old versions under `design/archive/` (move, never delete).
- A version that changes style, palette, proportions or camera is a **re-lock**: it needs GATE-STYLE on a probe (see `consistency.md`), a ✅ CHECKPOINT on the new text, both `Locks` rows set to `re-locked` with the new version (`art/style-frames/<class>` with GATE-STYLE and `design/art-bible.md` with `checkpoint: art bible`), and a list of downstream artifacts made under the old lock marked **stale** in `docs/STATUS.md` (character sheets, item sheets, maps, prompt files not yet run).
- Content additions that change no shared block (a new character's canon block) bump the minor version and need no re-lock.
- A game with two eras (present day and flashbacks) may add named era blocks such as `era-flashback`; each prompt includes the one its scene needs. The linter's era-line check reads only `era`, so justify its warning in the prompt file's Rules check.
- An untouched template block (text starting with `<` or holding a `<…>` note) is listed as PLACEHOLDER by `canon.py list`; `build` and `check` refuse it. Write it, or delete an optional block such as `design-language`.
