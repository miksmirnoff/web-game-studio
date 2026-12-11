# Prompting locations: maps, backgrounds, redos and upscales

Open this before writing any location prompt or edit, together with `../game-asset-generation/references/prompting/<family>.md` for the chosen model (open that guide first). The generation itself (provider setup, GATE-SPEND, probe, batch, generation log, review pages) is the `game-asset-generation` skill; style canon is `design/art-bible.md` from `game-art-direction`. Prompts are written in English; talk to the user in their language.

## 1. Prompt anatomy (template: `templates/map-prompt.md`)

Order matters; most models weight the first lines.

1. **World sentence** — era, technology level, place type, time of day.
2. **Canon blocks** — the location's `canon <id>-setting` block, the bible's `era`, the camera block for the layer and `style-backgrounds`, inserted verbatim by `../game-art-direction/scripts/canon.py build` from `templates/map-prompt.md`. Never paraphrase them per prompt; `canon.py check` proves they survived.
3. **Camera phrase** — fixed in the bible per layer (`camera-maps`: ~60° top-down orthographic; scenes: matched to the sprites placed on them).
4. **Route in words** (maps) — from the schematic README; separators named.
5. **Path visibility sentence** (maps) — see `references/map-design.md` §4.
6. **Board readability** (maps) — road darkest and calm, pads light with a ring, margins pushed back.
7. **Era on every prop** — see §2.
8. **Empty zones** — sky for a code-drawn beam, bottom third for dialogue, a window area for a code-drawn screen.
9. **What must not appear**, phrased positively when the model has no negative field ("an empty street with no people and no lettering anywhere"). Some models, including those reached through Higgsfield, have no negative-prompt field as of Dec 2026 — verify in the provider adapter of `game-asset-generation`.

`canon.py build` writes each prompt as `art/locations/<id>/prompts/<name>-v<N>.md`; run `canon.py check --root .` and `prompt_lint.py --root .` on it. Never edit a sent prompt; build the next version.

## 2. State the era on every element

A world sentence at the top is not enough. A list of traditional elements (shophouses, paper lanterns, boats, tiled roofs) produced a historical town with wooden boats and a rope bridge: dozens of period-coded nouns outvoted one "near future" sentence.

Write each major prop in its in-world version:

| Instead of | Write (example, fictional: Fog Watch, retro 1950s) |
|---|---|
| lanterns | brass hurricane lamps and gas lamps on iron posts |
| fishing boats | 1950s wooden motor launches with small wheelhouses |
| old stone houses | stone houses with tin roofs, enamel shop signs left blank, valve radios in lit windows |
| harbor crane | a steam dockside crane with a riveted iron jib |
| boat in the canal | a small steam tug with a black funnel |

"Old town" means old forms rebuilt with the setting's technology, not a period piece; put the modern skyline beyond the map edges if the world has one. Review question before showing: would a stranger date this image to the game's era?

## 3. Keep code-drawn elements out of prompts

Before writing a prompt, list everything the code draws or animates on this screen: portals, beams, UI windows and frames, dialogue boxes, logos, fog overlays, pad rings, selection markers, effects. Remove them from the prompt and leave an empty zone for each. A glowing doorway effect that code already drew reappeared baked into a background — one wasted paid run and a duplicate on screen. Never generate logos; lay the logo file on top after generation.

Each prompt file has two lines: `Drawn by code: …` and `Leave empty zone for: …`.

## 4. References and their roles

- Image 1 is always the approved anchor: the style frame, the approved neighboring map, or — for a redo or upscale — the accepted file itself.
- Name each reference's role in the prompt ("image 1 sets style and palette; image 2 is the same harbor from the pier side").
- A reference that is a different kind of picture (a flat schematic, a photo) gets redrawn in the model's own manner; use it only when you can verify the result.

## 5. Redos and upscales: lock line weight and manner

"More detail" was read by the model as a different illustration manner: thin pen lines, grayer and beiger houses — and it dropped a story-critical villain shadow. Characters anchor style through their faces; backgrounds have no such anchor and drift more.

When upscaling, detailing or redoing approved art:

1. Use the accepted local file as image 1 with "keep composition, elements and style".
2. Describe the manner from the accepted image, even where the bible text disagrees: "same outline weight and color, same flat saturated colors, same simple shapes; add detail only inside existing forms".
3. List the must-keep story elements from the location sheet (§9 there).
4. Test one background first; compare it at 100 % with the source for line, palette and shape language; only then derive the rest.
5. Update the bible in the same session where it contradicts accepted images (canon precedence: approved image > bible text > prompt).
6. Never pay to recover or re-imagine an asset that exists locally. When an output was lost to a connection drop, the fix was the local approved files, not a paid rerun.

## 6. Derive related scenes from one master

Generate one master per place, then derive night, dawn, fogged, freed, defeat and ending states as edits of the master: one change per edit ("change the light to dawn", "remove the fog bank"). Edits of one master keep the world consistent and cost one run each. Details: `references/scenes-and-cutscenes.md`.

## 7. Edits: what works

| Edit type | Reliability | Use |
|---|---|---|
| Remove an object | Good | Stray props, recurring artifacts, parked vehicles before a video loop |
| Change light / time of day | Good | Derived states |
| Replace one object with another of similar size | Fair | Era fixes (fiberglass speedboat → wooden motor launch) |
| Add objects at coordinates, fix counts | Poor | Do it in code instead |
| Several changes at once | Poor | One change per edit |

Some removal edits trip safety filters for no visible reason (2 of 3 attempts on one recurring artifact in the source project). When that happens, clean it in code or in an image editor instead of retrying.

## 8. Recurring artifacts

Keep a list in the art bible ("Recurring artifacts") and add each repeat: stray objects (wind turbines reappeared on towers and outside an office window across a series), garbled letters or logo-like marks, extra people or limbs, wrong background color, duplicated rows of buildings, windows hanging in the sky, stairs leading nowhere. Each entry becomes a positive exclusion phrase in prompts plus a cleanup step.

## 9. Cost facts (as of Dec 2026 — verify live)

From the source project, via Higgsfield; probe the real price with `game-asset-generation` before planning (balance delta, not the estimator):

| Job | Measured cost |
|---|---|
| Map or background image, 2k | about 2 credits per run |
| Map image, 4k | about 4 credits per run |
| 4K background edit or rerun | about 3.25 credits |
| Hardest map (5 runs) | about 20 credits, still finished with pads in code |
| Image-to-video loop, 5 s | about 8.75 credits per clip |

Planning rule: budget a new map at 1 run when the schematic, style frame and route-in-words rules are followed (two maps succeeded first time), and cap it at 3 runs before switching to code overlays.
