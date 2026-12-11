# Item sheets, prompts, variants, edits and insertion

Open in steps 3–9. Provider syntax, aspect-ratio parameters, reference limits, the spend protocol and logging live in `game-asset-generation`: before writing any prompt, open `../game-asset-generation/references/prompting/<family>.md` for the chosen model. Examples marked "(fictional)" come from the plugin's made-up game; never copy them into the user's files. This file covers what goes into an item prompt and how to check what comes out.

## 1. The item-only style paragraph

Keep separate style paragraphs for characters, objects and backgrounds in the art bible. The object paragraph (`canon id=style-objects`) names only materials, edges, glow and shading — no skin, hair, body or proportions — and ends with "No person, hand or character appears in the image."; every item template inserts it last, so every item prompt ends with that sentence.

- Why: with the character style paragraph in an item prompt, the model added a stranger standing next to a staff. With the object paragraph and the sentence, three sheets in a row came out clean.
- If the bible has no `style-objects` block, stop and ask `game-art-direction` for one (or write it with the user from the style anchor and record it there). Never paste the character paragraph into an item prompt.

## 2. A named design language from an approved exemplar

When the user approves an object that embodies a subjective style word ("futuristic", "cozy", "steampunk"), extract its materials and shape vocabulary into a named paragraph (`canon id=design-language` in the art bible) and reuse it verbatim for every later item, tower and outfit.

- Why: for one user, "futuristic" turned out to mean the language of one hero's helmet: seamless glossy white, hidden seams, graphite accents, light only from narrow slits. Medieval and fantasy readings were rejected again and again until that paragraph existed; afterwards it anchored a staff, an outfit and a whole tower line.
- Form: "Design language: <materials>, <seams and edges>, <accent colors>, <where light comes from>. Nothing <rejected genre>." Store the source image's job id next to it.
- Example (fictional): "Harbor kit: cream enamel panels, rounded corners, brass rivets and rims, canvas straps, light only from round amber lenses. Nothing medieval, nothing military, nothing modern-plastic."
- No exemplar yet: the first approved item becomes the exemplar. Until then the `design-language` block in the bible is an unfilled placeholder, and the plugin's item templates leave it out.
- Once the block is filled: copy `templates/prompts/item-sheet.txt` and `variants-sheet.txt` to `art/items/_templates/` (once per project), add a line `{{canon:design-language}}` after the item canon (in the variants sheet: just before `{{canon:era}}`), and build every later item prompt with `--template art/items/_templates/<file>`.

## 3. Writing the item canon block

The fenced `canon <id>` block in `design/items/<id>.md` is the only description of the item that ever reaches a prompt, inserted by `../game-art-direction/scripts/canon.py` (owned by `game-art-direction`).

- Describe by parts and their shapes: body, handle, rest, neck, emitter, lens, plinth, cage, bell. Shapes the model draws reliably: drums, tubes, boxes, rings, hoods, fins, discs.
- Give a size cue against something known ("about as long as a forearm", "about three times as tall as the hero").
- Colors as "name (#hex)" on a named part. A bare hex is often ignored.
- Say where light comes from ("only from the round front lens") — the game draws beams, flashes and sparks.
- Player-side items are light-colored with thickened thin parts. Why: a graphite weapon body was switched to white "because dark weapons disappear on a phone screen"; small dark details vanished at 36 px. Check every item at 36 px on dark and light ground.
- Keep it simple enough to generate: an over-complex weapon idea was rejected as "too hard to generate" before any run. One signature shape beats five mechanisms.
- English, present tense, drawable sentences only. No story, purpose or rules.

## 4. Content-filter-safe vocabulary

Never use real-weapon words in image prompts or canon blocks. Describe parts by shape and the effect with gadget, light and energy vocabulary.

- Why: an item sheet with "pistol grip, stock, barrel, muzzle, trigger, blaster" was refused by a provider's safety filter; the same item described by shape passed. The words also pull designs toward real guns. After the rule, no more refusals. (Observed on one image model, as of Dec 2026; a similar prompt passed on another model, so the cause is a hypothesis — avoid the words anyway.)
- Check: `python3 <skill-base>/scripts/item_check.py words --root . design/items/<id>.md art/items/<id>/prompts/<file>.md` (exit 1 on a hard word; soft words such as "barrel" are fine for props like an oil barrel).

| Instead of | Write |
|---|---|
| gun, blaster, weapon | a hand-held light projector, signal lamp, energy caster, gadget, device (name it by what it does) |
| rifle | a long two-handed projector held at the shoulder |
| pistol grip | a handle that angles down and back under the body, like the handle of a power drill |
| stock | a short padded rest that sits against the shoulder |
| barrel, muzzle | a short neck ending in the emitter |
| trigger | a small press switch under the index finger |
| scope | a small sighting lens |
| magazine, ammo, bullets | a charge cell clipped under the body; light pulses; energy bolts (drawn by the game) |
| sword, blade | a long flat emitter fin; a light staff; a paddle |
| grenade, missile, rocket | a glowing capsule; a capsule with a light trail |
| shoot, fire | casts, emits, sends, launches |
| blood, kill | sparks, mist, confetti; defeat, dispel, send home |

Villain items too: rewrite their phrases the same way before their first sheet.

When a run is refused anyway: diff the prompt against the last one that passed, rephrase the trigger word, retry the same operation once. Refusals were free on the provider used in the source project (as of Dec 2026 — verify live in the provider adapter of `game-asset-generation`); a second refusal goes back to the user.

## 5. The item sheet

One item per sheet, no character. Template: `templates/prompts/item-sheet.txt`.

| Property | Value | Why |
|---|---|---|
| Views | side view (left, the silhouette reads from it) + the in-game camera view (right) | the side view is the canon shape; the game view is what the sprite needs |
| Aspect ratio | 16:9, named in the text and set as a parameter | the default is often 1:1 |
| Background | plain flat light gray (#F4F4F4), no floor, no cast shadow | clean cut-outs; the game draws shadows |
| References | the style anchor or an approved item of the same family as Image 1, each with one stated role | consistency comes from approved images |
| Closing sentence | "No person, hand or character appears in the image." | stops the model adding a holder |

Build, never type (values are from the fictional example):

```
python3 <skill-base>/../game-art-direction/scripts/canon.py build --root . \
  --template <skill-base>/templates/prompts/item-sheet.txt \
  --out art/items/signal-lamp/prompts/sheet-v1.md --family nano-banana --kind item \
  --set id=signal-lamp --set item_name="Maren's signal lamp" --set genre="2D tower-defense" \
  --set game_view="seen from about 60 degrees above, pointing to the lower right" \
  --set "refs=Image 1 is the approved style anchor; use it only for rendering, outlines and shading." \
  --set "function_chain=The right hand holds the top handle and the left hand holds the handle underneath; the hood and the lens point the way the light is thrown." \
  --ref "art/style-frames/anchor-v1.png|style only"
python3 <skill-base>/../game-art-direction/scripts/canon.py check --root . art/items/signal-lamp/prompts/sheet-v1.md
python3 <skill-base>/../game-art-direction/scripts/prompt_lint.py --root . art/items/signal-lamp/prompts/sheet-v1.md
python3 <skill-base>/scripts/item_check.py words --root . art/items/signal-lamp/prompts/sheet-v1.md
```

`genre` carries the dimension, e.g. "2D tower-defense", "3D low-poly runner" (every item template). The template inserts the item canon, `era` and `style-objects` (plus `design-language` when you add it in your copy, §2); with a filled design language, point `--template` at `art/items/_templates/item-sheet.txt`. `--kind item` gives item sheets the long length band (every sentence must still be visual). Paste the check, lint and words output into the prompt file's Rules check. Never edit a prompt file after it ran; write `-v<N+1>`.

The `function_chain` slot holds the action chain in plain words: how it is held, how it is fed, where the effect leaves ("the conveyor feeds the parcel straight into the bucket at its end"). It makes the model draw a mechanism that works (see `towers-and-placeables.md` §3).

## 6. After two misses: three variants on one sheet

If an item shape misses once or twice, stop single guesses. Generate one sheet with three clearly different designs in the established design language and let the user point. Template: `templates/prompts/variants-sheet.txt`.

- Why: one hero's staff missed five times in a row (a light bulb, a hook, a cotton swab, then medieval rings and banners) in about 11 minutes; a variants sheet ended it in one step. Single-option guessing costs a run per idea and wears the user down.
- The three variants differ in silhouette and main shape, not color. Label them by position (left, middle, right) — never ask the model to write letters; the review page labels them A–C.
- Write what was rejected so far as a positive sentence in the `avoid` slot ("each design reads at once as something that throws light far ahead in one direction, unlike a camping lantern that glows all around").
- After the pick: crop the chosen design, use it as Image 1 for a clean single-item sheet, and rewrite the canon block from it in full.

## 7. Edits: one change, then check everything

Fix one detail with a single-change edit (`templates/prompts/item-edit.txt`), never a full regeneration. End with "Keep everything else exactly the same", name what must survive, then compare silhouette, colors and the background corners with the parent. Edit chains drift (a neutral gray background went lilac over five edits in the source project): redo from the original when drift appears. Edits remove things and change light well; they add objects at exact positions badly.

## 8. Putting the item into a character's hands

Held items are designed alone, approved, then inserted into the holder's approved frame by an edit. Do the same for enemy items.

- Why: designing item and character in one image couples two approvals and multiplies retries; a separate canon item stays identical across holders and frames.
- Template: `../game-characters/templates/prompts/with-item.txt` (owned by `game-characters`): Image 1 = the approved stand frame (empty hands), Image 2 = the approved item sheet. Build it with `python3 <skill-base>/../game-art-direction/scripts/canon.py build --root . --template <skill-base>/../game-characters/templates/prompts/with-item.txt --out art/characters/<character>/prompts/with-<item>-v1.md --family <family> --kind with-item --set id=<character> --set who="<character name>" --set item_id=<item> --set item="<item name>" --set grip="<grip>" --ref "<stand frame>|identity" --ref "<item sheet>|item only"`, then `canon.py check` and `prompt_lint.py` (the template's slots are the `{{slot:…}}` names in it).
- The grip slot describes each hand, the elbow bend, the item's direction and the side of the body, step by step: "Her right hand closes around the top handle with the elbow bent at about 90 degrees; her left hand holds the handle under the drum; the lamp points to the lower right at hip height, on the right side of her body."
- A two-handed grip for a ranged item must look realistic: one hand at the handle, the other supporting the front, the rest against the shoulder for long items. A one-handed hold of a long projector reads as a club.
- If words fail: add an approved frame of another character holding the item as Image 3 with the role "use it only for how the hands hold the item" (this fixed one character whose grip failed by words alone).
- Some grips are out of reach (a two-handed grip seen from behind failed five times in the source project). After two misses of the same defect: accept as concept, record "solve in code" in the character's chain table, and move on.
- Inspect the frame edges for leaked props from other references; record the approved frame in the character file (`design/characters/<id>.md`, chain table) and in the item file's Holders table.

## 9. Per-model notes

Prompt syntax per model lives in `../game-asset-generation/references/prompting/<family>.md`; reference limits and prices in its provider adapters (`../game-asset-generation/references/providers/`). Measured in the source project, as of Dec 2026 — verify live with a probe: a 2k image on Nano Banana Pro through Higgsfield cost about 2 credits; family sheets with edits averaged about 3 credits per run.
