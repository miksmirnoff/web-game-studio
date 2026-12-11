---
name: game-items
description: >-
  Use when a game needs the things its characters hold, build, collect or earn designed or drawn: "design weapons", "design towers", "item concepts", "tower designs", "rewards", "pickups", "collectibles", "power-ups", "inventory icons", "item icons", "upgrade tiers", "why does this gun look like a club", «предметы», «оружие», «башни», «иконки», «награды». Builds the item list from the concept and mechanics (function, type, who uses it, upgrade levels, UI slots), writes a canon block per item, draws each item on its own people-free sheet, checks that it reads as its type and that its mechanism makes sense, gives towers serious scale and materials, inserts held items into approved character frames, makes icon families readable at 24–48 px, and inventories every UI slot as concept art or a code-drawn stand-in. Produces design/items/index.md, design/items/<id>.md, design/items/ui-slots.md and art/items/<id>/.
metadata:
  version: "0.1.0"
---

# Game items

Design every object the player holds, places, collects, spends or sees on a card — weapons and tools, towers and traps, pickups, rewards, currencies, collectibles and their icons — so that each one has a job in play, reads as that job at real size, looks like it works, and is shown as approved art wherever the player looks at it. Items are designed apart from characters and inserted later, so one canon item stays identical across every holder and frame.

Resolve every relative path below from this skill's base directory (`<skill-base>`, shown as "Base directory for this skill" when the skill loads). Talk to the user in the user's language; write project documents in that language unless the user prefers otherwise; write image prompts and canon blocks in English.

## Contract

**Requires**
- `design/concept.md` with the Core Lock recorded (`GATE-LOCK` in the `Locks` table of `docs/STATUS.md`): genre and core loop, camera, 2D/3D, device classes, orientation and input model (§3.3; window sizes in `design/viewports.json`), violence and tone policy, scope and cut list.
- `design/story.md` (story ↔ mechanics map, unlock moments) — for games without a story, the mechanics ledger in the concept is enough.
- `design/art-bible.md` with the style frames passed (`GATE-STYLE` in `game-art-direction`), its text locked (`checkpoint: art bible`) and the canon blocks `era` and `style-objects` (the objects paragraph ends with "No person, hand or character appears in the image.").
- `design/asset-plan.md`: render method per item class and surface (field sprite, card art, HUD glyph, 3D model). Tentative is enough for concept sheets; it must be locked together with `design/engine.md` before any item art that ships (sprites, cut-outs, atlases).
- Approved stand frames in `art/characters/<id>/approved/` for every holder of a held item (scale cue and insertion) — from `game-characters`.
- `docs/TASTE.md`, `docs/GLOSSARY.md`, `docs/BUDGET.md`. `design/ui-spec.md` (from `game-ux-ui`) when it exists, for the slot inventory.

**Produces**
- `design/items/index.md` — the item list, metaphor rule, upgrade levels, shared blocks, counter matrix and unlock schedule, economy, count and cut list. Locks row with gate `checkpoint: items index`.
- `design/items/<id>.md` per item — role, shape, function check, canon block, holders, levels, approved images, exceptions. Locks row with gate `checkpoint: <id> canon`.
- `design/items/ui-slots.md` — every UI slot that shows item, tower, reward or character art, with size class and source.
- `art/items/<id>/` with `prompts/`, `raw/`, `approved/`, `review/`, `superseded/`; family sheets in `art/items/_family-<name>/`, icon sheets and cut-outs in `art/items/_icons/<family>/`, strips and contact sheets in `art/items/_review/`.
- Rows in `docs/generation-log.jsonl` (through `game-asset-generation`).
- Stops: `✅ CHECKPOINT` for the items index, each text concept and each look; `⛔ GATE-SPEND` before every paid run or batch; `⛔ GATE-STYLE` before the first batch of each item class (held items, towers, icons); `⛔ GATE-SCOPE` for any item, tier or currency not in the concept; `⛔ GATE-WAVE` before parallel redraw agents. Definitions: `../game-studio/references/gates.md`.

If a required file or lock is missing, say which one and offer to run the earlier skill (`game-idea`, `game-story`, `game-art-direction`, `game-characters`); for a small gap ask 1–3 questions with a recommended default and record the answers in `docs/DECISIONS.md`. Shared rules: gates in `../game-studio/references/gates.md`, studio rules in `../game-studio/references/studio-rules.md`, reporting in `../game-studio/references/evidence-and-reports.md`, stage order and stale artifacts in `../game-studio/references/stage-map.md`, budget and parallel agents in `../game-studio/references/agents-and-budget.md`.

## When to use

- Designing the arsenal or toolset, towers, traps, fortifications, upgrade tiers.
- Pickups, drops, currencies, rewards, collectibles, key items, power-ups, cosmetics.
- Icon families for build menus, inventories, shops, reward cards and ability buttons.
- Putting an item into a character's hands; fixing an item that "looks like a club" or "like a toy".
- Auditing the UI for code-drawn stand-ins and badly cropped art.

Use another skill instead for:
- the characters themselves (empty-handed), enemies and their bodies → `game-characters`;
- maps, build pads, levers and backgrounds → `game-locations`;
- the style, references, model choice per class, the art bible → `game-art-direction`;
- provider setup, prompt syntax per model, spend protocol, logging, review pages → `game-asset-generation`;
- turning approved art into sprites, atlases, code-drawn assets, avatar crops → `game-build`;
- item names, descriptions, tooltips and unlock lines → `game-writing`;
- screen layout, buttons, inventory screens → `game-ux-ui`;
- prices, damage and balance numbers → `game-testing` (balance) with the user.

## Inputs

Read in this order: `docs/STATUS.md` (`## Now`, Locks, stale list), `design/concept.md` (mechanics ledger, violence policy, device classes), `design/viewports.json` (smallest window), `design/story.md` (story ↔ mechanics map), `design/art-bible.md` (`style-objects`, `design-language`, palette, never-generate list, accepted exceptions), `design/asset-plan.md`, `design/characters/roster.md` and the holders' character files, `docs/TASTE.md` (Art), `docs/GLOSSARY.md`, existing `design/items/*.md`, and `design/ui-spec.md` if present.

- No style lock → stop before any paid image and offer `game-art-direction`; the item list and text concepts (steps 1–3) are free and can go ahead.
- No objects style paragraph in the bible → write one with the user from the style anchor (materials, edges, glow, shading, no body words, ending "No person, hand or character appears in the image.") and record it in the bible.
- No violence policy → ask: "How violent can hits be — sparks, confetti, mist, or more?" (default: the gentlest option that fits the tone).
- No approved holder frame → the item sheet can be made; insertion waits for `game-characters`.

## Outputs

| File | Template | Step |
|---|---|---|
| `design/items/index.md` | `templates/items-index.md` | 1–2, updated after every approval |
| `design/items/<id>.md` | `templates/item.md` | 3, updated after every approval |
| `art/items/<id>/prompts/<step>-v<N>.md` | `templates/prompts/item-sheet.txt`, `variants-sheet.txt`, `item-edit.txt` via `canon.py build` | 4–7 |
| `art/items/_family-<name>/prompts/family-v<N>.md` | `templates/prompts/family-sheet.txt` | 8 |
| `art/characters/<holder>/prompts/with-<id>-v<N>.md` | `../game-characters/templates/prompts/with-item.txt` | 9 |
| `art/items/_icons/<family>/` (prompts, approved, `cut-v<N>/` + `split.json`, `review/checklist-v<N>.md`) | `templates/prompts/icon-sheet.txt`, `templates/icon-checklist.md` | 10 |
| `art/items/_review/*.png` (strips, silhouettes, slot sheets) | `contact_sheet.py` | 5, 10, 11 |
| `design/items/ui-slots.md` | `templates/ui-slots.md` | 11 |

Create a design file from its template when it is absent; when it exists, update it in place (version line or dated change note) and never overwrite the user's content. Prompt files are part of the generation log: never edit one after it ran; write `-v<N+1>`. Never delete a take; move rejected ones to `superseded/`.

Examples come from the plugin's fictional game Fog Watch (marked "Example (fictional)"): they show format only — never copy their names, numbers or text into the user's files.

## Procedure

Run commands from the game project root with `--root .`. Item scripts: `<skill-base>/scripts/item_check.py`, `<skill-base>/scripts/icon_split.py` (both `--help`). Canon blocks and prompt files: `<skill-base>/../game-art-direction/scripts/canon.py`, linting: `<skill-base>/../game-art-direction/scripts/prompt_lint.py` (both owned by `game-art-direction`). Strips and grids: `<skill-base>/../game-asset-generation/scripts/contact_sheet.py` (owned by `game-asset-generation`).

### 1. Item list from the concept and mechanics (free)
1. Create `design/items/index.md` from `templates/items-index.md`. For each verb of the core loop (attack, defend, earn, spend, protect, collect, express) list the items it needs; one row each with function, type, who uses it, upgrade levels, UI slots, render method per surface. Method and the filled fictional table: `references/item-system.md` §1–2.
2. Example (fictional): `lantern`, `foghorn` and `beacon` (3 tower types, 3 tiers each, on lamp posts), `signal-lamp` (the hand lamp Maren holds in scenes and portraits), `oil` (currency and field drop), `harbor-lamp` (lives: lit, dim, out), `lost-lantern` (one hidden collectible per map), `flare` (Pip's tap ability, code-drawn).
3. Write the metaphor rule for each side (for people and briefs; prompts get only its positive half) and the violence and feedback table (effects drawn by code). Fill role → item → range → effect color → hit and defeat effect → "reads as" (`references/item-system.md` §3–5). A ranged role gets an item that reads as ranged.
4. Combat games: fill the counter matrix and unlock schedule, then run `python3 <skill-base>/scripts/item_check.py counters --root .` — every enemy and boss needs ≥ 2 counters at its first appearance. Games with currencies or rewards: fill the Economy table (`references/item-system.md` §9). Non-combat games: rewards and collectibles per `references/genre-notes.md`.
5. Count the work (sheets + tiers + icons + insertions, × 2 runs for new designs) and propose a cut list.
6. Ask the open taste questions in one batch, each with a recommended default (`references/item-system.md` §11).
7. Run `python3 <skill-base>/scripts/item_check.py index --root .` and show the list.

✅ CHECKPOINT: the item list with metaphor rule, counters, economy, count and cut list. If it shows English canon blocks (`tower-block`, `icon-block`), add a short translation or summary in the user's language under them when the user does not write in English (`../game-studio/references/gates.md` §2). On a yes: DECISIONS entry with the user's words; Locks row `design/items/index.md`, gate `checkpoint: items index`, State `locked`.

⛔ GATE-SCOPE: any item, tier, currency or ability not in the concept — show it, its cost (sheets, icons, UI slot, code, balance) and what it replaces.

### 2. Shared blocks (free)
Fill the `tower-block` and `icon-block` canon blocks in the index if the game has those families. If the user has approved an object that embodies their style word, extract a `design-language` block into the art bible (`references/item-sheets.md` §2) and store its source job id; from then on item prompts are built from your template copies that include it (step 4).

### 3. Text concept per item (free)
1. Create `design/items/<id>.md` from `templates/item.md`. Fill role, shape and scale (size cue against the holder), materials and colors as "name (#hex)", where light comes from, the silhouette sentence.
2. Answer the function check (held or mounted where, fed how, aims where, effect leaves where, stray parts, difference from the everyday object) — `references/towers-and-placeables.md` §3.
3. Write the canon block in English inside a fenced block whose info string is `canon <id>`: parts by shape, light colors and thick parts for player items, no real-weapon words (`references/item-sheets.md` §3–4).
4. Run `python3 <skill-base>/scripts/item_check.py words --root . design/items/<id>.md`; fix every hard hit.
5. ✅ CHECKPOINT: the text concept next to the items it must differ from. Approval here is free and catches rejections before credits; record the user's words. If the user does not write in English, put a short translation or summary in their language under the English canon (rule: `../game-studio/references/gates.md` §2).

### 4. Item sheet — one item, no person (paid)
1. Before writing the prompt, open `../game-asset-generation/references/prompting/<family>.md` for the chosen model (the art bible's model for objects). The templates follow the Nano Banana order; adapt the order to the guide, never the canon text.
2. Build the prompt from `templates/prompts/item-sheet.txt` with `canon.py build --root . --family <family> --kind item`, then run `canon.py check --root . <file>`, `prompt_lint.py --root . <file>` and `item_check.py words --root . <file>`; paste the outputs into the prompt file's Rules check. Exact commands: `references/item-sheets.md` §5. The template inserts the item canon, `era` and `style-objects` (plus `design-language` when you add it). If the art bible has a filled `design-language` block, copy the template to `art/items/_templates/`, add `{{canon:design-language}}` after the item canon in your copy and build from it; otherwise leave it out (an unfilled placeholder block must never reach a prompt).
3. Hand the prompt to `game-asset-generation` (provider syntax, aspect ratio as a parameter, logging). First item sheet of the project: one probe to measure the real unit price.

⛔ GATE-SPEND: provider, model, number of jobs, unit price from the probe, total, the cap from `docs/BUDGET.md`, retry policy (free refusals retried once).
4. Show the result the moment it exists, defects included. Review it with `references/review-checklist.md` §2 before calling it ready.

✅ CHECKPOINT: the sheet at full size and on the real-size strip (step 5), one image at a time.

### 5. Type readability at real size
Build the strip: `python3 <skill-base>/../game-asset-generation/scripts/contact_sheet.py strip --root . art/items/_review/<id>-strip-v<N>.png art/items/<id>/raw/<file>.png --heights <desktop hero px>,<smallest-window hero px> --grounds "<map's lightest hex>,<map's darkest hex>"` (heights from the roster's size table; example, fictional: 136,48). The item must read as its type at the smaller size: a ranged item shows a long axis and a front emitter; a slowing item shows how it acts; a pickup reads as worth taking and differs from hazards. If it reads as something else ("a club", "a camping lantern"), it is not approved — go to step 7.

### 6. Mechanism plausibility
Look at the sheet as a player: can you tell how it is held, how it is fed, where it aims, where the effect leaves, and how it grabs, throws or shoots? Remove parts without a job by a single-change edit; describe the action chain in words in the next prompt. Check towers and traps the same way (`references/towers-and-placeables.md` §3).

### 7. Misses, variants and edits
- One detail wrong → single-change edit from `templates/prompts/item-edit.txt` (`--kind edit`; "Keep everything else exactly the same"); compare silhouette, colors and background corners with the parent.
- Two misses on the shape → stop single guesses; one sheet with three clearly different designs from `templates/prompts/variants-sheet.txt`, shown with A–C labels added by the review page; after the pick, a clean single-item sheet from the chosen variant and a rewritten canon block (`references/item-sheets.md` §6–7).
- ✅ CHECKPOINT: the item's canon (text and approved sheet). If the user does not write in English, put a short translation or summary in their language under the English canon (rule: `../game-studio/references/gates.md` §2). On a yes: copy to `art/items/<id>/approved/`, fill the Approved images table (job id, the user's words), set the log verdict, add the Locks row `design/items/<id>.md`, gate `checkpoint: <id> canon`, State `locked`.

### 8. Towers and placeables: scale and materials
Make each machine about 3× its operator's (or hero's) height, built from the heroes' gadget technology on a shared plinth, with one big signature object. Generate the whole family on one sheet (`templates/prompts/family-sheet.txt` plus one `{{canon:<id>}}` line per member, built with `canon.py build --kind item` after opening the model guide) with approved item sheets as references, then fix towers one at a time by single edits. Check: same family, distinct silhouettes at cell size (`contact_sheet.py silhouette`), tiers that grow in one direction, no real-weapon shapes. Write the gameplay contract (footprint, height, emitter point, states) in each tower's file. Details: `references/towers-and-placeables.md`.

⛔ GATE-STYLE: before the tower family's first batch, if towers are a new class: 1–3 frames next to the style anchor and an approved character, at cell size.
⛔ GATE-SPEND: the family sheet and each edit batch.

If the family will be redrawn in code by several agents (pilot kit first, then one agent per few towers, contract frozen — `references/towers-and-placeables.md` §4–5):

⛔ GATE-WAVE: agent count, models and effort, rough share of the usage limit, machine load plan.

### 9. Insertion into approved character frames
For each holder and frame that needs the item: open the model guide, then build `../game-characters/templates/prompts/with-item.txt` (owned by `game-characters`) with `canon.py build --kind with-item`, Image 1 = the approved empty-handed stand frame and Image 2 = the approved item sheet; describe each hand, the elbow bend, the item's direction and the side of the body step by step. If words fail, add an approved frame of another character holding the item as Image 3 "only for how the hands hold it". Stop after two misses of the same defect: accept as concept and mark "solve in code" in the character's chain table. Record the frame in both files (`references/item-sheets.md` §8).

⛔ GATE-SPEND: before each insertion batch.

### 10. Icons readable at 24–48 px
1. For each icon family: open the model guide, then build `templates/prompts/icon-sheet.txt` with `canon.py build --kind item` and an approved item or family sheet as Image 1; N objects in a row on a flat background; frames, numbers and states left to code. `check`, `prompt_lint.py` and `item_check.py words` as in step 4.

⛔ GATE-STYLE: the first icon sheet is the style frame of the icon class: show it next to the approved source sheet at 24–48 px before more families.
⛔ GATE-SPEND: runs × unit price from the probe, total, cap (expect 1–2 runs per family).

2. ✅ CHECKPOINT: the icon sheet and its strip. On a yes, record the sheet's sha256 (`icon_split.py hash --root . <sheet>`), then cut: `python3 <skill-base>/scripts/icon_split.py split --root . <sheet> --out art/items/_icons/<family>/cut-v<N> --names <ids> --expect <N> --expect-sha256 <hash>` (pixel-art projects: add `--pixel`).
3. Build the test strip from the cut-outs at 24, 32, 48 and 64 px on the UI's light and dark grounds, at 1× and with `--dpr 2`, plus a silhouette lineup; open each PNG with the Read tool so it renders inline. Pass criteria and commands: `references/icons-and-ui-slots.md` §4.
4. Fill `templates/icon-checklist.md` into `art/items/_icons/<family>/review/checklist-v<N>.md`.

### 11. UI slot inventory
1. Create `design/items/ui-slots.md` from `templates/ui-slots.md`. List every slot on every screen that shows item, tower, reward or character art; measure its rendered size at the smallest viewport; mark the current source as concept, code, placeholder or missing; screenshot each slot in context.
2. Run `python3 <skill-base>/scripts/item_check.py slots --root .`. Every code stand-in where an approved concept exists, every missing slot and every mid-size slot (25–63 px) becomes a question for the user — with its screenshot and a recommendation (concept art on cards ≥ 64 px, code glyphs in the HUD ≤ 24 px).
3. Write the crop rule per slot (per image, from its opaque bounds, margin ≥ 0.03 of the frame diameter, from the original approved file); `game-build` produces the crops.
4. Build a contact sheet of all slots at phone and laptop size and show it. Details: `references/icons-and-ui-slots.md` §5–7.

### 12. Lock and hand off
Record the locks, update the art bible (design-language blocks, accepted exceptions), and write the Handoff below. When an item canon is re-locked, list the insertions, icons, cut-outs and code made from the old version as **stale** in STATUS.

## Rules that prevent expensive mistakes

1. **One item per sheet, no person in it.** Use the objects style paragraph (no skin, hair or body words) and end with "No person, hand or character appears in the image." With the character paragraph, the model added a stranger next to a staff; with the object paragraph and the sentence, three sheets in a row came out clean. Designing item and character in one image couples two approvals and multiplies retries.
2. **The item comes from the mechanic and must read as its type.** Choose ranged, melee, area or support from the core loop before any pose, and prove it at real size. After a genre switch a hero still carried a blade; keeping it would have saved about 10 images (about 20 credits) but the user insisted on a light gadget — and the first one "looked like a club". Sunk cost is not a design reason.
3. **Gadget, light and energy words — never firearm words.** "Pistol grip, stock, barrel, muzzle, trigger, blaster" got an item sheet refused by a content filter; the same item described by shape passed, and no refusals followed. Check every canon block and prompt with `item_check.py words`; use the replacement table in `references/item-sheets.md` §4.
4. **Every item must look like it works.** Answer the function check before the first image and again before showing a result. Real rejections: "the catapult can't shoot, the belt blocks its view", "unclear how the bucket picks up parcels", "the printer still looks ordinary", an extra spool, an extra handle.
5. **Towers about 3× their operator, in the heroes' technology, on one sheet.** A tower line at 2× the operator with a cheerful operator was "too toyish"; the fix took about an hour and 5 edits, and the accepted family sheet took about a dozen iterations at about 3 credits each. Shared tower block verbatim, one signature object each, all members generated together, then single-tower edits.
6. **Two misses → three variants on one sheet.** A staff missed five times in about 11 minutes (a light bulb, a hook, a cotton swab, medieval rings); one variants sheet ended it. Variants differ in silhouette, not color; labels come from the review page, never from the model.
7. **Anchor style words in an approved object.** "Futuristic" meant one helmet's language (seamless glossy white, hidden seams, light only from narrow slits) — medieval and fantasy readings were rejected until that paragraph existed. Extract a named design-language block and reuse it verbatim.
8. **Light colors, thick parts, judged at real size.** A graphite item body disappeared on a phone screen and was switched to white. Every level changes the silhouette, not only the color. No approval without the 36–100 px strip on dark and light ground; icons need the 24–48 px strip.
9. **Insert held items by edit with a step-by-step grip.** Image 1 = the approved empty-handed frame, Image 2 = the approved item sheet; each hand, elbow, direction and side of the body in words. A grip-only reference from another character fixed a grip that words could not. Two misses on the same grip → concept only, solve in code.
10. **Every enemy gets two counters at first sight.** Introduce each counter with the enemy it answers; check with `item_check.py counters`. In the source project the user had to ask for two towers that could hit flyers.
11. **Concept art in cards, code glyphs in the HUD, ask in between — and inventory every slot.** The agent's default of code glyphs to save credits was overruled on cards; code placeholders stayed in menus "and crooked" until the user sent ten screenshots, and one crop template clipped more than half of the round avatars (the late fix touched many files and images). Crop per image from its own bounds, from the original approved file.
12. **Icon families: one sheet from approved art, cut by script, guarded by a hash.** One sheet keeps line weight and palette; the first sheet had leaking tower bits and rings, the second was clean (2 runs, 4 credits). `icon_split.py` with `--expect` and `--expect-sha256` makes the cut repeatable and refuses unapproved sheets.
13. **Freeze the gameplay contract when art is redone; revert play-feel changes nobody asked for.** Height, emitter point, states and hitboxes are data. A helper shrank projectiles by about 40 % to match a concept and they read worse; a redraw checked against the frozen contract at many points per tower showed no difference and stayed within budget.
14. **Keep every take and record every accepted exception.** The take the agent called defective became the user's favorite once; unrecorded exceptions (an orange glow, a symbol on a shield, a staff that looks a bit like a rocket) get "fixed" by later agents. Exceptions go into the item file and the art bible.

The rest (spend, gates, show every result, taste ledger, canon precedence, one browser at a time) is in `../game-studio/references/studio-rules.md`.

## Failure modes → do this instead

| Symptom | Do this instead |
|---|---|
| A stranger or a hand appears on the item sheet | Objects style paragraph only + "No person, hand or character appears in the image." |
| Item sheet refused by the content filter | `item_check.py words`; describe parts by shape; retry the same operation once; a second refusal goes to the user |
| "Looks like a club / an iron / a cotton swab" | Silhouette sentence with a long axis and an emitter; after two misses, the three-variant sheet |
| Ranged item reads as melee, or a light thrower as a camping lantern | Front emitter, hood or lens that points one way, two-handed grip; check the 36 px strip |
| "It couldn't fire like that"; the item looks like the ordinary object | Function check, action chain in the prompt, a visibly different working part |
| Towers look like toys | 3× the operator, heroes' gadget materials, shared block, one family sheet |
| Towers drift in scale and style | Generate the family together with approved references; single-tower edits after |
| Medieval or fantasy items when the user wanted "futuristic" | Design-language paragraph from an approved exemplar |
| Dark thin items vanish on phones | Light body, thick parts, strip on the map's darkest ground |
| Weapon or item leaks into every character pose | Characters stay empty-handed; item inserted by edit only where needed |
| Grip looks wrong after insertion | Step-by-step grip; grip-only Image 3; two misses → concept, solve in code |
| A battle nothing can win (flyers, armor) | Counter matrix, ≥ 2 counters at first appearance, unlock with the enemy |
| Tier 2 looks like tier 1 | Each level adds or enlarges one big part; numbers, not "taller" |
| Icons with rings, halos or bits of neighbors | Flat background, clear spacing, approved sheet as Image 1; second run; cut by script |
| Light bevels punched out of icons / ring centers filled | Tune `--hole-area` (10,000 for big inner gaps) and re-cut |
| Code-drawn crooked towers or cropped avatars in menus | UI slot inventory, concept art in card slots, per-image crops from the original file |
| User cannot answer a question about "branch buttons" | Ask with a crop in context, when the player sees it, and a recommendation |
| Redrawn tower shoots from a different point | Frozen contract, invariant check, budgets; revert helper play-feel changes |
| Agent "fixes" an exception the user accepted | Accepted-exceptions table in the item file and the art bible |

## Definition of done

- [ ] `design/items/index.md` locked (`checkpoint: items index`): metaphor rule, violence and feedback, every item with function, type, user, levels, UI slots and render method; `item_check.py index` shows no errors.
- [ ] Combat games: counter matrix and unlock schedule pass `item_check.py counters`. Games with currencies or rewards: every currency has a source and a sink.
- [ ] Each item file has an approved text concept, a function check with no open answers, and a canon block that passes `item_check.py words`.
- [ ] Each item has an approved people-free sheet (side view + game camera); before each prompt the model's guide in `../game-asset-generation/references/prompting/` was open; every prompt file was built by `canon.py build`, and `canon.py check` (100 % verbatim), `prompt_lint.py` (no errors) and `item_check.py words` outputs are pasted into it.
- [ ] Each item reads as its type on the real-size strip (dark and light ground); towers are about 3× their operator (or the ratio the user approved), share one block and have distinct silhouettes at cell size; every level changes the silhouette.
- [ ] Held items are inserted into every holder frame that needs them, or marked "solve in code" after two misses.
- [ ] Icon families: sheet referenced approved art, sha256 recorded, cut by `icon_split.py` with `--expect`, strip at 24–48 px (1× and 2×) shown and passed, checklist filled.
- [ ] `design/items/ui-slots.md` lists every slot; `item_check.py slots` shows no errors; concept art in card slots where a concept exists, code glyphs in HUD slots, mid-size slots decided by the user; slot contact sheet shown.
- [ ] Every image was shown when it was generated; every run, including refusals, is in the generation log with its verdict; no take deleted.
- [ ] STATUS, DECISIONS, TASTE, GLOSSARY and the art bible are updated (see Handoff).

## Handoff

- `docs/STATUS.md`: a log entry (items approved, files, checks run and results, not checked); Locks rows `checkpoint: items index` and `checkpoint: <id> canon` with State `locked` (or `re-locked`); stale artifacts after a re-lock; waiting-on-the-user items (slot decisions, variant picks).
- `docs/DECISIONS.md`: item list and cut list, metaphor and violence choices, each look approval, slot source decisions, accepted exceptions, "solve in code" acceptances — with the user's words verbatim.
- `docs/TASTE.md` (Art): every rejection as a rule with the user's words ("too toy-like" → "towers about 3× their operator, heavy materials"); banned and preferred words for item prompts.
- `docs/GLOSSARY.md`: item, tower, currency and collectible names with casing (`game-writing` owns the final player-facing names).
- `design/art-bible.md`: design-language blocks, item exceptions, recurring artifacts.
- Next: `game-build` (approved sheets, `split.json` cut-outs, the gameplay contract per tower, the slot inventory with crop rules, render method per surface), `game-ux-ui` (slot inventory and size classes, inventory and shop screens), `game-writing` (item names, unlock lines, tooltips), `game-testing` (counter matrix for balance bots), `game-characters` (approved items for further with-item frames).

## References

- `references/item-system.md` — item list from mechanics, fields, metaphor, violence and feedback, type per role, upgrade levels, counter matrix, fortifications, economy and rewards, count and cut list, taste questions; the filled fictional table. Open in steps 1–3.
- `references/item-sheets.md` — objects style paragraph, design language, writing the canon block, content-filter-safe vocabulary, the item sheet command, variants, edits, insertion into character frames. Open in steps 3–9.
- `references/towers-and-placeables.md` — scale and materials, the tower block and family sheet, mechanism plausibility, the gameplay contract, code redraws with parallel agents, fortifications. Open in steps 6 and 8.
- `references/icons-and-ui-slots.md` — size classes, icon family sheets, cutting, the 24–48 px strip, the slot inventory, crops, replacing a kind of art, asking with screenshots, densities. Open in steps 10–11.
- `references/review-checklist.md` — per-image checks, real-size checks, keeping takes, the review report, approval records. Open before showing or approving any item image.
- `references/genre-notes.md` — platformer, puzzle, runner, idle, roguelite, narrative, arcade, strategy and 3D; rewards and collectibles for non-combat games.
- `templates/` — `items-index.md`, `item.md`, `ui-slots.md`, `icon-checklist.md`, `prompts/item-sheet.txt`, `prompts/variants-sheet.txt`, `prompts/family-sheet.txt`, `prompts/icon-sheet.txt`, `prompts/item-edit.txt`.
- `../game-asset-generation/references/prompting/<family>.md` — prompt syntax per model; open before writing any prompt (steps 4, 7–10).
- `../game-art-direction/scripts/canon.py` and `prompt_lint.py` (owned by `game-art-direction`) — build, check and lint every prompt; run with `--help`.
- `scripts/item_check.py` — `index`, `counters`, `slots`, `words` (all take `--root`); run with `--help`.
- `scripts/icon_split.py` — `split` (cut a sheet into transparent PNGs with count and hash guards), `hash` (both take `--root`); run with `--help`.
