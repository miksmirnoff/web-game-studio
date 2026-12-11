# Prompt craft for every model

Open this before writing any generation prompt, together with the model family's syntax file in `references/prompting/`. Paths are relative to the skill's base directory.

The **content** of a prompt (world, era, camera, style paragraphs, palette, character, item and location canon) comes from the art bible, `design/art-bible.md`, owned by `game-art-direction`; for audio, from `design/audio-plan.md`, owned by `game-audio`. The **syntax** (formula order, reference limits, parameter names, length) comes from `references/prompting/<family>.md`. When the two disagree on content, the bible wins; on syntax, the model file wins. Precedence overall: an approved image beats the bible text, the bible text beats a prompt (studio rule 17, `../game-studio/references/studio-rules.md`).

## 1. Write from the model file, never from memory

Before every prompt, including a quick probe: open the model family's file and walk its checklist. Remembered syntax decays between sessions and after context compaction. In the source project the user had to point out syntax drift repeatedly over a few weeks; one check found 4 errors and 3 nits in a prompt the agent considered ready. Re-read the checklist at the start of every session and after compaction.

## 2. The prompt file

Every run has one prompt file, versioned, never edited after it runs (it is part of the log): `art/<class>/<id>/prompts/<purpose>-v<N>.md`, audio: `audio/prompts/<batch>.md` or the job list JSON.

Use `game-art-direction`'s skeleton `../game-art-direction/templates/prompt-skeleton.md` for images and video, or the requesting skill's plain template (`game-characters`, `game-items`, `game-locations`), which `canon.py build` wraps into the same layout (sections: Goal, Prompt, References, Consistency, Rules check, Taste check, Parameters, Expected cost, Notes, Result). Build it with `canon.py`, the plugin's only canon tool, and check it:

```bash
A=<skill-base>/../game-art-direction/scripts      # run from the game project root
python3 $A/canon.py build --root . --template <skeleton or template> \
  --out art/characters/maren/prompts/stand-v1.md --family nano-banana --kind stand \
  --set pose="standing, both hands empty, relaxed" --ref "art/characters/maren/approved/sheet-v1.png|identity"
python3 $A/canon.py check --root . art/characters/maren/prompts/stand-v1.md
python3 $A/prompt_lint.py --root . art/characters/maren/prompts/stand-v1.md   # family and kind come from build
```
(both scripts are owned by `game-art-direction`). Lint errors block the run; each warning needs a one-line justification in the Rules check. `canon.py extract <file>` prints only the text that goes to the model.

## 3. Canon blocks verbatim

Insert style paragraphs, camera phrases, the era line and character/item/location blocks word for word, by script (`canon.py build`). Change only the `[slot]` words. Why: in one sheet prompt the agent retyped the hero's identity block; about half of its sentences survived verbatim, heavy eyelids and a proportion number disappeared, and the face drifted even with the right reference. One paraphrased garment word ("puffer vest" for "smooth softshell") produced a quilted jacket. A shared style paragraph that mentioned the first hero's skin tone pulled the next hero toward it.

If the project has no art bible yet (a first style probe), write the prompt from the concept and the references, and tell the user it is a probe, not canon.

## 4. Length: drawable detail only

Each family file states its band and `prompt_lint.py --family` enforces the same numbers (`--list-families`). For Nano Banana and GPT Image: **150–450 words**, frames from an approved sheet from 80, edits **30–150**; a reference-free design sheet may run to ~1,000 words if every sentence is visual (accepted sheets in the source project were about that long, all visual). FLUX 30–80, Seedream 40–300, pixel models a short subject line.

Read the prompt sentence by sentence and delete every sentence that names no visible attribute: purpose statements, lore, future plans ("weapons added later"), per-view inventories, rationale, closed lists. Rejected prompts of 1,043–1,270 words full of such text came back with bulging lidless eyes, long legs and the wrong camera. Too short fails too: a short "style block + NOT: line" prompt lacked the detail to resemble the reference. Rationale goes into the prompt file's Notes, outside the prompt block.

## 5. Positive phrasing, colors, materials, bodies

- **No negative lists in image prompts** (Gemini, FLUX, Seedream, pixel models). Most models reached through aggregators have no negative-prompt field, and Gemini and FLUX families read "NOT:" lists as content. Write the wanted state: "both hands empty, relaxed"; "a plain flat light-gray (#F4F4F4) background, nothing else in the frame"; "an empty, quiet street"; "every surface where a logo, letter or number could appear stays blank"; "the glow and the beam are added later by the game engine". GPT Image accepts one short `Constraints:` line and local SD/SDXL checkpoints a separate negative node; see their files. Explicit negatives belong in briefs for humans and builders, not in image prompts.
- **Hex with a name and an object:** "a harbor-teal (#2F7F86) rain coat". A bare hex is ignored. Skip hex for incidental colors.
- **Materials by name:** "waxed canvas", "brushed brass", "smooth softshell", not "clothes".
- **Bodies in head units, not adjectives:** "about three heads tall; shoulders about three times the width of the head". "Noticeably slimmer" changed a figure by 2–8 %; a head-unit measure narrowed the waist ~20 %. Under a long coat, change the cut, not the body.
- **Era line in every prompt** when names sound fantasy or old ("near-future harbor town, modern weatherproof workwear"): models take role titles literally and add robes and staffs.
- **Mood words become concrete vocabulary:** "cozy-spooky" → "warm lantern light against cold blue fog, rounded shapes, soft glows, no gore". Keep the translation in the bible and reuse it verbatim.

## 6. References: a stated role for each

- Number them in order and give each a role sentence: "Image 1 is Maren's approved sheet: keep her face, hair, build and outfit exactly. Image 2 is used only for the rendering, outlines and shading."
- Never give a style reference the role "proportions" (a second hero came out with the first hero's body).
- Objects, vehicles and non-human enemies get a **people-free** style reference: a four-figure character sheet used as a style reference for an airship leaked ghost heads and sneakers into it.
- Reference only images on the current canon list. An old-look image plus new-look text produced a blend; a redesign starts as a fresh sheet without image inputs (reference-free runs need the user's yes).
- Never upload or name a third-party game, studio, franchise or character. Describe the quality you want in neutral words (scale, menace, material) and design original details.
- After a run with a character reference, check the frame edges for leaked props.
- Stay within the model's documented reference limits (they drift; the model files list them with dates).

## 7. Content-filter refusals

Refusals were free on the providers used in the source project, so a rephrased retry is cheap; switching approach is not.

1. Stop. Do not switch provider or model silently, and do not change the operation (an edit stays an edit: after one refusal the agent made a new sheet instead, and the approved face and jacket drifted).
2. Diff the refused prompt against similar prompts that passed. Find the suspicious phrase.
3. Rephrase that phrase only and retry the same operation once. Examples that worked: "a thin violet stripe down the outer side of each leg" was refused three times ("stripe down" ≈ "strip down"); "a narrow violet piping line along the outer seam" passed. Firearm words (gun, rifle, pistol grip, stock, barrel, muzzle, trigger, ammo, blaster, weapon) triggered refusals and also pulled designs toward real guns: describe by shape and function — "a handle that angles down and back under the body, like the handle of a power drill"; "a short neck ending in the emitter".
4. Second refusal: try another approved reference (an in-game frame instead of the sheet) or reuse the wording of a previously passed edit.
5. Still refused: report to the user with the trigger hypothesis and options (reword the design, another model — the user decides).
6. Log every refusal with `--status refused --refusal-trigger "<phrase>"` and add the phrase to the trigger list in the bible's lint block or `docs/TASTE.md`.

## 8. Apply the taste ledger

Before every prompt, read `docs/TASTE.md` (sections Art, Sound, Text, UI, Game feel; format in `../game-journal/templates/TASTE.md`). Fill the prompt file's Taste check: which rules apply, and the grep result for known trigger words. When a new asset type starts (the first tower, the first map, the first music cue), restate the relevant taste rules to the user in one line before the first run.

After every verdict, turn each rejection into a rule with the user's words: `- Rejected <what> — «user's words» → Rule: prefer … / never … (applies to: prompts)`. Keep words that pulled the model the wrong way, with replacements. From the source project (examples, not defaults for every game): "iridescent" pulled cold rainbow neon; "tiny pupils" read as fear; "mobile game" pulled gloss while "browser game" did not; "sheet" plus hex codes pulled labels and swatch panels; brass, canvas and ferns read rustic.

Keep image taste and sound taste apart: the same user rejected orchestral boss sound effects and chose music with traditional strings and drums. When you carry a rule across domains, label it "agent's extrapolation".

## 9. Edits

- One change per edit, then "keep everything else exactly the same". Name the signature traits that must survive ("the crooked smile, the scar over the left brow").
- Fix one figure on a sheet with "change only figure 3; keep the other three figures exactly the same".
- Chained edits drift: a sheet's neutral gray background went lilac over five edits. Sample the corners after each edit; put the exact background hex into edit prompts; when drift appears, redo from the approved original, not from the last edit.

## 10. Never generate what code draws

Text, logos, numbers, UI, health bars, range circles, muzzle flashes, projectiles, cast shadows, outlines that must change with state: code draws them, or overlays the real files (logos from the brand folder). Models garble lettering; a baked effect cannot be animated, localized, recolored or mirrored. The bible lists what code draws; prompts never ask for it.

## Other genres

- **Pixel art:** prompt the grid and palette explicitly ("crisp hard-edged pixels on a 32-pixel grid, flat color clusters, a 16-color palette"); downscale with nearest-neighbor; lock the palette with `python3 <skill-base>/../game-build/scripts/asset_crop.py --root . trim --pixel --palette design/palette.json …` (nearest-neighbor, whole-number scales, dithering off); never use smoothing upscalers. Provider: `references/providers/retro-pixel-art.md`.
- **3D:** generate orthographic turnaround views on a plain background as the input to image-to-3D; see `references/providers/image-to-3d.md`.
- **Visual novel / narrative:** portraits and backgrounds are most of the spend; one face template for every portrait (eye line, chin, head width, gaze, light) written into each prompt.
- **Idle / clicker, card games:** large icon and card families — one sheet per family with an approved sheet as Image 1, cut by script, rather than one run per icon.
- **Platformer / runner:** side views and parallax layers; state the horizon line and layer depth in every background prompt; make loops seamless horizontally (generate wider, crop and test tiling).
