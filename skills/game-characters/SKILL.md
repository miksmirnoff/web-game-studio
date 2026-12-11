---
name: game-characters
description: >-
  Use when a game needs its cast designed or drawn: "design characters", "hero concept", "villain concept", "enemy concept", "character sheet", "turnaround", "poses", "enemy variants", "boss design", "character lineup", «персонажи», «концепт героя», «лист персонажа», «концепт злодея», «враги». Builds the roster from the concept and story, writes one canon text block per character and copies it into every prompt verbatim by script, gets a four-view sheet approved, then chains stand, with-item and action frames from approved images, checks the cast at real game size and as silhouettes, and designs enemy families and variants. Produces design/characters/roster.md, design/characters/<id>.md and art/characters/<id>/.
metadata:
  version: "0.1.0"
---

# Game characters

Design the cast so every character reads at real game size, stays the same person across every image, and can be built by the engine method the project chose. Consistency comes from approved images and canon text copied word for word, not from rewriting descriptions. Talk to the user in the user's language; write prompts in English.

## Contract

**Requires**
- `design/concept.md` with `GATE-LOCK` recorded in the `Locks` table of `docs/STATUS.md` (genre, camera, 2D/3D, device classes and orientation (§3.3), customization scope; window sizes in `design/viewports.json`).
- `design/story.md` (cast, factions, villain goal, speaking characters). Games without a story: the character list in the concept is enough.
- `design/art-bible.md` with the style frames passed (`GATE-STYLE` in `game-art-direction`), its text locked (`checkpoint: art bible`) and the canon blocks `era` and `style-characters`.
- `design/asset-plan.md`: render method per character surface (battlefield, portrait, card, cutscene). Tentative is enough for concept sheets; it must be locked, together with `design/engine.md`, before any pose set, animation frame or sprite sheet that ships.
- `docs/TASTE.md`, `docs/GLOSSARY.md`, `docs/BUDGET.md`.

**Produces**
- `design/characters/roster.md` (template `templates/roster.md`) — Locks row with gate `checkpoint: roster`.
- `design/characters/<id>.md` per character (template `templates/character.md`) — Locks row with gate `checkpoint: <id> canon`.
- `art/characters/<id>/prompts/`, `raw/`, `approved/`, `review/`, `superseded/`; lineup boards in `art/characters/_lineup/`.
- Rows in `docs/generation-log.jsonl` (through `game-asset-generation`).
- Stops: `✅ CHECKPOINT` for the roster, each text concept and each look; `⛔ GATE-SPEND` before every paid run or batch; `⛔ GATE-STYLE` before the first batch of a new class (frame batch, enemy family, variant set); `⛔ GATE-SCOPE` for any character, variant or boss mechanic not in the concept or story. Checkpoints and gates: `../game-studio/references/gates.md`.

If a required file or lock is missing, say which one, offer to run the earlier skill (`game-idea`, `game-story`, `game-art-direction`), or for a small gap ask 1–3 questions and record the answers in `docs/DECISIONS.md`. Shared rules live in the studio core: gates in `../game-studio/references/gates.md`, studio rules in `../game-studio/references/studio-rules.md`, reporting in `../game-studio/references/evidence-and-reports.md`, stage order and stale artifacts in `../game-studio/references/stage-map.md`.

## When to use

- A new cast, one new character, a redesign, variants (gender, age, good/evil), an enemy family, an elite, a boss, a guide or mascot, speaker portraits, a lineup check at real size.

Use another skill instead for:
- weapons, tools, towers, pickups, icons → `game-items` (characters stay empty-handed here);
- maps, backgrounds, cutscene scenes → `game-locations`;
- the style itself, references, model choice per asset class, the art bible → `game-art-direction`;
- provider setup, model syntax, spend protocol, generation log, review pages → `game-asset-generation`;
- turning approved concepts into sprites, atlases, traced vector parts, rigs, cut-outs, portrait animation frames → `game-build`;
- dialogue and character voice → `game-writing`.

## Inputs

Read in this order: `docs/STATUS.md` (`## Now`, Locks), `design/concept.md`, `design/story.md`, `design/art-bible.md`, `design/asset-plan.md`, `docs/TASTE.md` (Art section), `docs/GLOSSARY.md` (names), existing `design/characters/*.md`.

- No style anchor yet → stop and run `game-art-direction`; characters made before a style lock get thrown away.
- No on-screen unit size → derive it from the game's own map, crowd size and smallest viewport (never from a reference game) and confirm it with the user.
- No customization answer → ask: "Will the player change outfits, colors or parts of any character?" It decides whether that character can be a painted file at all.

## Outputs

| File | Template | Written in step |
|---|---|---|
| `design/characters/roster.md` | `templates/roster.md` | 1 |
| `design/characters/<id>.md` | `templates/character.md` | 2, updated after every approval |
| `art/characters/<id>/prompts/<step>-v<N>.md` | built from `templates/prompts/*.txt` by `../game-art-direction/scripts/canon.py` | 3–8 |
| `art/characters/<id>/raw/`, `approved/`, `review/` | — | 3–8 |
| `art/characters/_lineup/lineup-v<N>.png` | `scripts/lineup_board.py` | 3, 6 |

Create a design file from its template when it is absent; when it exists, update it in place (add a version line or a dated change note) and never overwrite the user's content. Prompt files are part of the log: never edit one after it ran; write `-v<N+1>`.

Examples in this skill and its references come from the plugin's fictional game Fog Watch (marked "Example (fictional)"). They show format and level of detail only: never copy their names, numbers or text into the user's files.

## Procedure

Run commands from the game project root with `--root .`. `<skill-base>` is the "Base directory for this skill" shown when the skill loads; resolve every `scripts/`, `templates/` and `references/` path from it. Canon blocks are stored, inserted and checked only by `../game-art-direction/scripts/canon.py` (owned by `game-art-direction`); prompts are linted by `../game-art-direction/scripts/prompt_lint.py` (same owner).

### 1. Roster (free)
1. Fill `design/characters/roster.md` from the concept and story: id, name, role, story function, gameplay function, silhouette idea, speaks, variants, render method per surface. Example (fictional): `maren` (hero; the player builds as Maren), `pip` (robot gull guide; drops the flare), enemy families `crawler`, `wisp` and `drifter` with three tiers each, boss `murk-heart`, NPC `ines` (harbormaster, portrait only).
2. Fill the sizes table (example, fictional: hero ≈ 136 px at 1920×1080, ≈ 48 px on the smallest window, 667×375), the distinctness table, the proportions table, the enemy-family and boss tables, the speaker list and the customizable attributes. Method: `references/roster-and-canon.md`.
3. Count the work: per character sheets + expression sheet + frames + portraits, runs × 2 for new designs and poses. Propose a cut list (costume sets, variants invisible at sprite size, rarely seen poses).
4. Ask the taste questions not yet answered in `docs/TASTE.md` (era, tone, violence, anime or not, mascot type, boss spectacle) in one batch, each with a recommended default.
5. ✅ CHECKPOINT: the roster with sizes, distinctness, count and cut list. On a yes: DECISIONS entry with the user's words; Locks row `design/characters/roster.md`, gate `checkpoint: roster`, State `locked`.

⛔ GATE-SCOPE: any character, variant or boss mechanic not in the concept or story — show the addition, its cost (sheets, frames, portraits, code, tests) and what it replaces.

### 2. Text concept per character (free)
1. Create `design/characters/<id>.md` from `templates/character.md`.
2. Fill the distinctness row first (values no other cast member has), then the era line, the details-with-reasons table and the face recipes.
3. Write the canon block in English inside a fenced block whose info string is `canon <id>`: face, hair, build in head units, outfit with materials, colors as "name (#hex)" on an object, one signature wearable or gadget, nothing in the hands. Drawable sentences only. Writing guide and the fictional example: `references/roster-and-canon.md`.
4. ✅ CHECKPOINT: the text concept with its distinctness row against the cast. Approval here is free and catches design rejections before any credits. Record the user's words in the character file and DECISIONS. If the user does not write in English, put a short translation or summary in their language under the English canon (rule: `../game-studio/references/gates.md` §2).

### 3. Turnaround sheet
1. Before writing the prompt, open `../game-asset-generation/references/prompting/<family>.md` for the chosen model (the art bible's model per asset class; `nano-banana-gemini.md`, `gpt-image.md`, `seedream.md`, `flux.md`, `pixel-art.md`, `comfyui-local.md`). The templates follow the Nano Banana order; adapt the order to the guide, never the canon text.
2. Build the prompt, never type it (example values are fictional; `canon.py list --root .` shows the block ids and any `[slot]` a style block needs — fill each with `--set`):
   `python3 <skill-base>/../game-art-direction/scripts/canon.py build --root . --template <skill-base>/templates/prompts/sheet.txt --out art/characters/maren/prompts/sheet-v1.md --family nano-banana --kind sheet --set id=maren --set who="Maren, the lighthouse keeper" --set role=hero --set genre="2D tower-defense" --ref "art/style-frames/anchor-v1.png|style only"`
   The template inserts `{{canon:<id>}}`, the bible's `era` block and `style-characters` — exactly those blocks, nothing else. `genre` carries the dimension, e.g. "2D tower-defense", "3D low-poly runner".
   3D game: in a copy of the template (`art/characters/_templates/sheet.txt`, passed to `--template`), replace the four-view sentence with "orthographic front, side and back views in a neutral A-pose, no perspective" (`references/genre-notes.md`, 3D row); for a character without hands drop "both hands empty" and justify the lint warning.
3. Run `python3 <skill-base>/../game-art-direction/scripts/canon.py check --root . <file>` (every block 100 % verbatim) and `python3 <skill-base>/../game-art-direction/scripts/prompt_lint.py --root . <file>` (family and kind come from the file); paste both outputs into the prompt file's Rules check and justify each warning. Fill Consistency and Taste check.
4. Hand the prompt to `game-asset-generation` (provider syntax, aspect ratio as a parameter, logging). First sheet of the project: one probe to measure the real price.

⛔ GATE-SPEND: provider, model, number of jobs, unit price from the probe, total, the cap from `docs/BUDGET.md`, retry policy.

5. Show the result the moment it exists, defects included. Then build the at-size board with the approved cast:
   `python3 <skill-base>/scripts/lineup_board.py --root . --out art/characters/maren/review/sheet-v1-board.png --view maren=1 --height 136 --height 48 --dark "<map's darkest hex>" maren=art/characters/maren/raw/sheet-v1-a.png <approved others>` (pixel-art projects: add `--pixel`)
6. Review with the checklist in `references/review-at-size.md`.

✅ CHECKPOINT: the sheet at full size and on the at-size board, one image at a time. On a yes: copy to `approved/sheet-v1.png`, fill the Approved images table (job id, the user's words), set the log verdict, status "sheet approved".

7. Fix one deviating detail with a single-change edit (`templates/prompts/edit.txt`), never a full regeneration. After any edit, compare all views and the background corners with the parent.

### 4. Expressions (speaking characters only)
Open the model guide again if the model changed, then build `templates/prompts/expressions.txt` with `canon.py build --kind expressions` and four moods from the face recipes, sheet as Image 1; `check` and `prompt_lint.py` as in step 3. Confirm the speaker list before portraits; portrait framing and states: `references/sheets-and-chains.md`.

### 5. The chain: stand → with item → action
Each child is made from its approved parent as Image 1 (`stand.txt`, `with-item.txt`, `action.txt`), built with `canon.py build --kind stand | with-item | action`, then `check` and `prompt_lint.py` as in step 3 (the model guide is open before every prompt you write). The with-item frame needs the item's approved sheet from `game-items` as Image 2 and its canon as a fenced `canon <item-id>` block in `design/items/<item-id>.md`. If these frames will ship as assets (not concept), `design/engine.md` and the asset plan must be locked first.
1. Probe the hardest pose alone before any pose batch.
2. Stop after two misses of the same defect on the same frame: mark the frame "concept only — solve in code" in the chain table and move on.
3. Poses and frames may be approved as a batch through a contact sheet (`../game-asset-generation/scripts/contact_sheet.py`, owned by `game-asset-generation`).

⛔ GATE-STYLE: before the first frame batch of a character class: 1–3 approved frames side by side with the style anchor and the approved sheet, at real game size.
⛔ GATE-SPEND: before each frame batch, with the retry policy in the same question.

### 6. Lineup and silhouettes
After each approval, rebuild the lineup with every approved character, enemy and boss at desktop and phone height, on light and dark ground, plus silhouettes; `--rel` keeps enemies and bosses at their relative size and `--iou` adds a silhouette-similarity hint. Save `art/characters/_lineup/lineup-v<N>.png`, show it, and fix collisions before the next character. Method: `references/review-at-size.md`.

### 7. Enemy families and bosses
Per family: one base sheet (`⛔ GATE-STYLE` before the family's batch), then the elite as a new sheet with the same head text and a bigger body in head units (an edit only when the change is armor or accessories). Bosses: big and tough with their family's attack unless the user asks for and budgets a mechanic. Details: `references/enemies-and-variants.md`.

### 8. Variants
Gender, age or good/evil variants come from the approved base sheet with a limited role (outfit, gear, colors, render, camera, layout); each gets its own canon fence `canon <id>-<variant>` with its own face, built from `variant-sheet.txt` with `canon.py build --kind variant` (model guide open first; `check` and `prompt_lint.py` as in step 3). Good/evil states are edits of one accepted image. Check each variant against its own concept.

### 9. Lock and hand off
✅ CHECKPOINT: the character's canon (text, approved sheet, chain status). If the user does not write in English, put a short translation or summary in their language under the English canon (rule: `../game-studio/references/gates.md` §2). On a yes, add the Locks row `design/characters/<id>.md`, gate `checkpoint: <id> canon`, State `locked`; append edit phrases that changed the look to the canon block, and write the Handoff below. When a canon is re-locked, list the frames, portraits and code made from the old version as stale in STATUS.

## Rules that prevent expensive mistakes

1. **Copy canon verbatim, by script.** Retyping drifts: in one retyped identity block only 31 of 57 sentences survived, heavy lids, the hair shape and a proportion number disappeared, and the face drifted even with the right reference. One paraphrased garment word turned a smooth softshell into a quilted jacket. Build with `canon.py build`, then run `canon.py check`.
2. **The approved image is reference 1; chain from it.** Text alone re-rolls the face and costume each time. Make every child from its latest approved parent and log the parent job id. One model per character chain; a model switch starts a new sheet.
3. **Never mix old-look references with new-look text.** Image references outweigh text: an old sheet passed with a new description produced a blend that kept the old trousers and frown. A redesign is a fresh sheet without old images, with the user's explicit yes.
4. **Empty hands; items on their own sheets.** A weapon named or baked into the sheet locks the design, leaks into every pose and blocks swapping. Write "both hands empty", never name the item; `game-items` draws it with the same style and scale cue.
5. **Some poses are out of reach; cap the retries.** Image models failed five times each on a crossed-leg step in 3/4 view, a two-handed grip seen from behind, and a clean firing pose (they paint muzzle flashes). Ten key poses took 21 runs and only 4 were accepted, as concept. After two misses of the same defect, accept as concept and solve it in code (tweening, mirroring, effects).
6. **Customizable means code, rig or mask.** A painted image cannot show the outfit the player picked; in the source project heroes switched to painted concepts and had to switch back. Every surface that shows the player's version is code-drawn, rigged or recolored by masks; test 2–3 non-default outfits.
7. **Hands as mittens when shapes go into code.** Procedural fingers looked broken at game scale; "mittens with a hint of fingers" read well. Write it into canon for traced or code-drawn characters; solve grips by pose and angle.
8. **Judge at real size, next to the cast, on the smallest screen.** Details that look great at 2k vanish at 36 px; a dark coat merged with a dark map. A report of "all 10 poses done" became 4 accepted and 6 to rework after a per-frame check. No approval without the at-size board.
9. **Distinct by body, head, footwear and color, not outfit alone.** At 36–100 px outfits read only as color. Fill the distinctness row first; never give a style reference the role "proportions" (a new hero came out as the first hero's clone).
10. **Bodies in head units, not adjectives.** "Noticeably slimmer" changed a figure by 2–8 %; a head-unit measurement narrowed the waist by about 20 %. "Tall" pulls realistic 7-head figures; a requested 3.5-head figure came out about 4.7 heads. Measure after generation.
11. **Every reference gets one stated role.** Anything named in a role is copied wholesale; references also leak props (one hero's broken rifle appeared in another hero's frame). Style-only, identity-only and pose-only role phrases: `references/sheets-and-chains.md`. Inspect frame edges for leaked props.
12. **One change per edit, then check the whole image.** Chained edits drift: a sheet background went from neutral gray to lilac over five edits. End every edit with "keep everything else exactly the same", name the traits that must survive, sample the corners, and redo from the original when drift appears.
13. **State the era when names sound fantasy or old.** Role names are read literally: two characters with magical-sounding titles came out medieval twice. In the fictional example, "lighthouse keeper" pulls a Victorian costume, so the bible's era block dates everything to the 1950s and the keeper's canon ends with one sentence about 1950s work clothes.
14. **Variants get their own faces.** A female variant made from the base frame got the male face and coat; players notice identical faces at once. List 3–4 face features per variant (jaw, nose, lips, eyes) and check each against its own concept.
15. **Every detail has a function; reuse before drawing.** The user asks "why is this here?" about unexplained details (a kettle on a belt, a fin). Keep the details-with-reasons table. Before a new asset, check whether an approved image can be cropped or scaled.

The rest (spend, gates, show-every-result, taste ledger, canon precedence) is in `../game-studio/references/studio-rules.md`.

## Failure modes → do this instead

| Symptom | Do this instead |
|---|---|
| Face or outfit drifts although the right reference was used | Rebuild the prompt with `canon.py build`; `canon.py check` must show 100 % per block |
| Redesigned character keeps old trousers or expression | Drop old images; fresh sheet from the new canon (reference-free, explicit yes) |
| New hero looks like a clone of the first | Style-only reference role; distinctness row; head units; different headgear and footwear |
| Weapon shows up in every pose | Regenerate the sheet empty-handed; item from `game-items`, combined later by edit or in code |
| Five attempts at one pose, still wrong | Stop at two; "concept only — solve in code"; probe a pose that changes the silhouette drastically |
| Looks great at 2k, mush in game; enemies indistinguishable | At-size lineup on light and dark ground plus silhouettes; thicker thin parts, bigger elites |
| Elite looks like the regular | New sheet with the same head text and a body in head units, wider aspect ratio |
| Female variant has the male face | Base sheet only for outfit and render; new face in words; check against its own concept |
| Background turns lilac after several edits | Redo from the original; exact background hex in edits; fix white balance in code if needed |
| Player-chosen outfit missing on some screen | Surface table in the character file; code, rig or mask on every surface that shows the player's version |
| Character came out medieval or fantasy | Era line in every prompt; one contemporary signature gadget |
| Painted muzzle flash, light beam or text in the art | "The item is dark and calm: the game adds every light effect"; blank surfaces |
| Content filter refuses an innocent edit | Diff against prompts that passed, rephrase the trigger ("stripe down" → "piping along the outer seam"), retry the same operation once |
| Two designs from words missed | Ask the user for an image close to what they mean; describe its type in words; never upload third-party art |
| The user says "nothing changed" | Confirm which screen, asset and file they mean, and that they see the new build (cache, another screen, a code-drawn unit vs the concept); show both side by side |

## Definition of done

- [ ] Roster locked (`checkpoint: roster`): roles, functions, silhouette ideas, sizes, distinctness, proportions, enemy families, bosses, speaker list, customizable attributes, count and cut list.
- [ ] Each character file has an approved text concept, an era line, details with reasons, face recipes and a fenced English canon block.
- [ ] Each sheet: four views at eye level, same scale, empty hands, plain light backdrop, explicit aspect ratio; approved with the user's words and job id.
- [ ] Before every prompt, the model's guide in `../game-asset-generation/references/prompting/` was open; every prompt file was built by `canon.py build`, `canon.py check` showed 100 % verbatim and `prompt_lint.py` showed no errors; Rules check, Taste check and Consistency are filled.
- [ ] Every reference was approved and current, with a stated role; no old-look image was passed with new-look text.
- [ ] The current lineup board (desktop and phone height, light and dark ground, silhouettes) was shown and collisions were fixed.
- [ ] Chain frames are approved or marked "concept only — solve in code" after two misses; the list of code-solved poses is in the character file.
- [ ] Enemy elites are visibly bigger than regulars; bosses differ by body type or scale; variants have their own faces.
- [ ] No text, logos, numbers, effects or cast shadows in the art; customizable characters use code, rig or masks on every surface.
- [ ] Every image was shown when it was generated; every run, including refusals, is in the generation log with its parent job id and verdict.
- [ ] STATUS, DECISIONS, TASTE and GLOSSARY are updated (see Handoff).

## Handoff

- `docs/STATUS.md`: a log entry (characters approved, files, checks run, not checked); Locks rows `checkpoint: roster` and `checkpoint: <id> canon` with State `locked` (or `re-locked`); stale artifacts after a re-lock; waiting-on-the-user items.
- `docs/DECISIONS.md`: roster approval, each look approval, cut-list choices, "solve in code" acceptances, with the user's words verbatim.
- `docs/TASTE.md` (Art): every rejection as a rule with the user's words; trigger words and their replacements.
- `docs/GLOSSARY.md`: character names, enemy family names, casing.
- Next: `game-items` (scale cue: the approved stand frame), `game-locations` (unit size and the darkest map tone for contrast), `game-build` (approved images, flat-backdrop cut-outs, traced parts, mitten hands, the solve-in-code list, the surface × method table), `game-writing` (speaker list, voices, face moods).

## References

- `references/roster-and-canon.md` — building the roster, taste questions, distinctness, head units, era line, face recipes, writing the canon block; the full fictional example. Open in steps 1–2.
- `references/sheets-and-chains.md` — sheet spec, reference role phrases, the chain step by step, edits, hard poses and retry caps, filter refusals, expressions and portraits. Open in steps 3–5.
- `references/review-at-size.md` — the lineup board, sizes, per-image and per-pose checklists, silhouettes, "nothing changed". Open before any approval.
- `references/enemies-and-variants.md` — enemy families, elites, bosses, variants, good/evil states, guides and mascots, non-humanoid characters. Open in steps 7–8.
- `references/code-handoff.md` — what goes to code and why, customization, mittens, tracing, cut-outs, animation methods (sprite sheets, skeletal, code). Open before step 5 and at handoff.
- `references/genre-notes.md` — how the procedure changes for platformer, puzzle, runner, idle, narrative, arcade, pixel art and 3D games.
- `../game-asset-generation/references/prompting/<family>.md` — prompt syntax per model. Open before writing any prompt (steps 3–8).
- `../game-art-direction/scripts/canon.py` (owned by `game-art-direction`) — `list`, `get`, `build`, `check`, `extract`; and `../game-art-direction/scripts/prompt_lint.py` — the prompt linter; run each with `--help`.
- `scripts/lineup_board.py` — real-size lineup with silhouettes; `--root`; run with `--help`.
