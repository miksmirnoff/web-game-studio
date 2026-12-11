---
name: game-art-direction
description: >-
  Use when a web game needs its look decided, locked or defended: "art style", "art direction",
  "art bible", "style guide for the game", "which image model", "make the art consistent",
  "the art looks inconsistent", "lock the style", «стиль игры», «арт-дирекшн», «арт-библия»,
  «какую модель для картинок». Runs after the Core Lock and before character, location and item
  concepts: references with what to take from each, mood words turned into concrete visual
  vocabulary with a "not this" list, an explicit era line, a side-by-side model probe or a free path, 1–3 style
  frames judged at real game size, then an art bible locked on the approved image with verbatim
  canon blocks, a hex palette, proportions, readability sizes and a "never generate" list, plus an
  asset plan that decides per asset class whether art is code-drawn, a raster file, video or 3D.
  Produces design/art-bible.md, design/asset-plan.md and art/style-frames/.
metadata:
  version: "0.1.0"
---

# Game art direction

Decide what the game looks like, prove it on approved images, and write it down so that every later image and every line of drawing code stays on style. This skill turns the user's taste into an art bible that scripts can copy into prompts verbatim, and into an asset plan that says how each kind of asset will be made. It never runs a generation itself: every paid run goes through the `game-asset-generation` skill.

Talk to the user in the user's language. Write `design/` documents in the user's language unless the user prefers otherwise; write image prompts and canon blocks in English.

## Contract

**Requires**
- `design/concept.md` with the Core Lock recorded (`GATE-LOCK` row in the `Locks` table of `docs/STATUS.md`): genre, camera, 2D/3D, rendering approach, tentative engine family, tentative asset method per class, device classes, orientation and input model (concept §3.3).
- `design/story.md` (cast, places, scenes) if the game has a story; `design/goal.md` (purpose; whether a brand layer exists).
- `docs/TASTE.md`, `docs/DECISIONS.md`, `docs/BUDGET.md` (created by `game-studio`).
- Optional: `design/engine.md` (if `game-engine` already ran, the asset plan is checked against it).

**Produces**
- `design/art-bible.md` (from `templates/art-bible.md`) — the look is picked at ⛔ GATE-STYLE; the text written from the picked frame is locked at a ✅ CHECKPOINT.
- `design/asset-plan.md` (from `templates/asset-plan.md`) — locked at a ✅ CHECKPOINT; re-checked (and re-locked if a row changes) after `game-engine`.
- `art/style-frames/` — style frames, boards, `model-comparison.md`, `style-frames.md`, `aids/`, `prompts/`.
- `design/palette.json` (exported by `scripts/style_aids.py`) for UI, code and tests.
- Asks for: GATE-SPEND (through `game-asset-generation`) before a paid model probe and paid style frames (the zero-budget path needs none); GATE-STYLE on 1–3 style frames before any batch in a new style or asset class; checkpoints for the bible text and the asset plan. Each is recorded in DECISIONS with the user's words and as a row in the STATUS `Locks` table with state `locked`: `art/style-frames/<class>` (GATE-STYLE, one row per class), `design/art-bible.md` (`checkpoint: art bible`), `design/asset-plan.md` (`checkpoint: asset plan`). Gate vs checkpoint and the row format: `../game-studio/references/gates.md` §2.

If the Core Lock is missing, say so and offer to run `game-idea`. If only one or two lock items are missing (e.g. the orientation), ask 1–3 questions with a recommended default, record the answers in DECISIONS and continue.

## When to use

- Starting the look of a new game after the Core Lock; choosing an image model; writing the style guide.
- The user says the art is inconsistent, wants to move the style, or prefers an older image.
- A new asset class starts (e.g. the first icons, the first map): re-check the bible and the plan for that class.
- Reviewing a batch of new images against the style (delegate to the `game-art-reviewer` agent).

Use another skill instead for: making the actual sheets and frames of characters (`game-characters`), places and maps (`game-locations`), items, towers and icons (`game-items`); running, paying for and logging generations (`game-asset-generation`); choosing the engine (`game-engine`); turning concepts into game files (`game-build`); UI layout (`game-ux-ui`).

## Inputs

Read first, in this order: `docs/STATUS.md` (Now and Locks), `design/concept.md`, `design/goal.md`, `design/story.md`, `docs/TASTE.md` (Art section), `docs/BUDGET.md` (accounts and caps agreed at kickoff — do not ask the budget again; ask for a cap only if a provider you need has none), `design/engine.md` if present, any existing `design/art-bible.md`, `design/asset-plan.md` and `art/` folders. Before writing either design file, check it: `python3 <skill-base>/../game-studio/scripts/stage_status.py --root . --file design/art-bible.md` (and `--file design/asset-plan.md`). `untouched-template` → fill it in place; `has-content` → add a new version section, never overwrite; `absent` → copy the template.

Examples in this skill's files (a fictional harbor tower-defense) are teaching material: never copy their names, colors or text into the user's documents.

Shared core you must follow (do not restate it to the user): `../game-studio/references/gates.md` (how to ask and record a gate), `../game-studio/references/studio-rules.md`, `../game-studio/references/stage-map.md` (locks and stale artifacts), `../game-studio/references/evidence-and-reports.md`, `../game-studio/references/agents-and-budget.md`. Journal formats: `../game-journal/templates/`.

Resolve script and reference paths from this skill's base directory (`<skill-base>` below). Scripts stay in the plugin; run them from the game project root with `--root .`.

## Outputs

| File | Template | Notes |
|---|---|---|
| `design/art-bible.md` | `templates/art-bible.md` | versioned; old versions moved to `design/archive/` |
| `design/asset-plan.md` | `templates/asset-plan.md` | draft → locked at the checkpoint → re-checked after `game-engine` |
| `art/style-frames/model-comparison.md` | `templates/model-comparison.md` | scoring table, the user's pick |
| `art/style-frames/style-frames.md` | `templates/style-frame-brief.md` | frames, board, GATE-STYLE result |
| `art/style-frames/prompts/*.md` | `templates/prompt-skeleton.md` | built by `scripts/canon.py build`; never edited after a run |
| `art/style-frames/aids/` | — | `swatch-plain.png`, `swatch-labeled.png`, `mannequins.png` |
| `design/palette.json` | — | `scripts/style_aids.py palette --json design/palette.json` |

## Procedure

1. **Check the contract.** Confirm the Core Lock row in STATUS. Note the smallest and the desktop rows of `design/viewports.json` (the scaffold's defaults until game-ux-ui fills it), the engine family and the tentative asset methods. Ask the user once how they want to see results: every image inline as it lands (default for looks) or contact sheets per batch.

2. **Elicit references and boundaries (free).** Ask one batched round from `references/style-discovery.md` §1: 2–6 references and which aspect each governs, mood words, era, violence, cute vs creepy, customization of the player's character. Fill the References table (take / do not take) in a draft `design/art-bible.md`. Describe outside references in words only; never upload or name them to a model.

3. **Translate mood into vocabulary (free).** For each mood word write 2–3 concrete readings (materials, shapes, light, color), let the user pick, and write the direction line: "X meets Y. Take from X … Take from Y … Avoid …" plus the "Not this" list in the user's words. Do this before any image: the source project went through four style directions in one evening because the words were never pinned down.

4. **Pin the era and the view (free).** Write the `era` canon block and the camera blocks. List every role or place name that sounds fantasy or old and give each a wearable or gadget that dates it to the game's era (fictional example: "keeper" pulls medieval towers and torches, so the era line names a 1950s harbor with oil and early electric lamps, and the keeper carries a brass hand lamp). Write the "View and dimension" paragraph with explicit negatives for builders. Pixel-art direction: write the line "Pixel art: yes" with the grid unit and palette size; from then on every board and sheet in this skill takes `--pixel`, and sprite prompts go to `../game-asset-generation/references/prompting/pixel-art.md` (`prompt_lint.py --family pixel`). If `docs/BUDGET.md` has no pixel-native provider, recommend one in one line (a pixel model such as Retro Diffusion, with the alternatives: hand pixel work, or a general model plus `asset_crop.py --pixel --palette`); ask its cap only if the user picks it (a cap is asked only when BUDGET has none for that provider).

5. **Make the free aids.** Draft the palette table with roles and one reserved warning color, then run:
   `python3 <skill-base>/scripts/style_aids.py --root . palette --bible design/art-bible.md --out art/style-frames/aids --json design/palette.json`
   `python3 <skill-base>/scripts/style_aids.py --root . mannequin --figure hero:3:1.6 --figure sidekick:1.5:1.3 --out art/style-frames/aids/mannequins.png`
   Show the labeled swatch and the mannequins inline. Fix any FAIL (a shadow lighter than its base, a reserved color too close to another) before going on.

6. **Model comparison probe.** No money for generation in `docs/BUDGET.md`, or the user prefers it: take the zero-budget path in `references/model-probe.md` §Zero-budget (frames drawn by code, from CC0 packs with the license per file, from the user's own drawings, or from a local model after a hardware check) and skip the paid probe; GATE-STYLE in step 7 applies to those frames the same way. Paid path: follow `references/model-probe.md`: 2–3 candidate models from the live catalog, the same brief (hero sheet + one object or background slice). Before writing each prompt, open `../game-asset-generation/references/prompting/<family>.md` for that model. The bible is still a draft here: build from its draft blocks (era, camera, a draft `style-characters` from the direction line) with `canon.py build --family <family> --kind sheet`, mark the file "draft canon" in its Goal, and lint with `prompt_lint.py`; `--allow-open-slots` only if a slot is truly undecided.
   ⛔ GATE-SPEND: via `game-asset-generation` — provider, models, number of jobs, unit price (unknown until the first run; say so), total, cap from `docs/BUDGET.md`.
   Show each result the moment it lands, then a side-by-side board at real size (`python3 <skill-base>/scripts/size_board.py --root . … --heights <desktop>,<phone>`, plus `--pixel` for pixel art) and 100 % crops. Fill `art/style-frames/model-comparison.md`, recommend one model per asset class with a reason, record the pick in DECISIONS.

7. **Style frames.** Write `art/style-frames/style-frames.md` from `templates/style-frame-brief.md`: 1–3 frames of the same subject and moment with the chosen model, differing only in the style paragraph (draft blocks `style-characters-a/b/c`). Optionally add a cross-section mock game frame (hero, one enemy, one tower, a strip of map at game resolution); style mismatches between classes show up only in one frame.
   ⛔ GATE-SPEND: via `game-asset-generation` for the frames batch (none on the zero-budget path; a local model download is a ✅ CHECKPOINT with its name and size).
   Build the board with `scripts/size_board.py` (columns: current canon if any and each frame; rows: full, desktop size, phone size, silhouette).
   ⛔ GATE-STYLE: show the 1–3 frames side by side with the canon (if any) at real game size; one recommendation with its reason; ask the user to pick or name one change. Record the user's words verbatim in DECISIONS, the rejected readings in `docs/TASTE.md`, and one `Locks` row per asset class the frame covers: `| art/style-frames/<class> | v1 | GATE-STYLE | D-### | locked |`.

8. **Lock the art bible on the approved image.** Open the picked frame at full size and write the live `style-characters` block from it (medium, line, shading, light, proportions); copy the winning draft block, never paraphrase it. Then fill the rest from `references/art-bible-guide.md`: `style-objects` (no skin or body words, ends with "No person, hand or character appears in the image."), `style-backgrounds`, `design-language` if an exemplar exists, palette with hex, line and shading per layer, shape language per side, proportions in head units, silhouette rules, readability sizes per class, the "never generate" list with positive phrases, models per asset class with measured prices, the `lint` block of trigger words. Header: status locked, version, anchor image path and job id, "an approved image beats this text". Give every canon block its own heading named like its id. Run `python3 <skill-base>/scripts/canon.py list --root .` to confirm every block parses and none is marked PLACEHOLDER (write it, or delete the optional `design-language` block). Re-export `design/palette.json` if the palette changed.
   ✅ CHECKPOINT: show the bible's canon blocks, palette, proportions, sizes and never-generate list next to the picked frame; one recommendation. If the user does not write in English, add a short translation or summary in their language under the English canon (`../game-studio/references/gates.md` §2). Record the user's words in DECISIONS and the row `| design/art-bible.md | vN | checkpoint: art bible | D-### | locked |` in STATUS `Locks`.

9. **Asset plan.** Follow `references/asset-strategy.md`. For every asset class decide with the user: method (code-drawn / raster final / raster reference / sprites / video / 3D), final vs reference, real size on desktop and phone, count, model, status; customizable attributes and the screens that show them; the surfaces inventory; the vertical-slice set; the budget (count × measured unit price × retry factor) and the cut list. Ask per class with one recommendation each. Tie every row to the engine family from the Core Lock and mark rows that `game-engine` may change.
   ✅ CHECKPOINT: show the class × method table, the slice set, the budget and the cut list; record the user's words in DECISIONS and the row `| design/asset-plan.md | vN | checkpoint: asset plan | D-### | locked |` in STATUS `Locks`. When `design/engine.md` locks, re-check the marked rows: unchanged → note "re-checked against engine.md vN"; changed → new version, state `re-locked`, stale artifacts listed. Mass production waits for both locks.

10. **Hand off.** Write the handoff below. Concept work for the vertical-slice set may start in `game-characters`, `game-locations`, `game-items`; mass production of final assets waits for `game-engine` and the locked plan.

11. **Keep the style alive (on demand).**
   - New batch from any art skill → delegate review to the plugin's `game-art-reviewer` agent (pass it this skill's folder path so it finds the scripts) with the batch folder, the bible, approved canon images and target heights; read its report in `reviews/YYYY-MM-DD_art-review-<batch>.md`; show the user the boards, not just the verdicts.
   - The user asks to move the style → `references/consistency.md` §5: copy the canon prompt, change only the style paragraph, one probe (⛔ GATE-SPEND), show old vs new at full and real size (⛔ GATE-STYLE). Only if new wins: bump the bible version, re-lock, list stale downstream artifacts in STATUS.
   - The user prefers an earlier image → trace it to its prompt version in `docs/generation-log.jsonl` and continue from that prompt; reviewer "improvements" become an A/B option, never the default.
   - Surfaces do not match (arena vs cutscene vs UI) → `references/readability-review.md` "Style match across surfaces": cheap code-side probe first, paid regeneration second, decided before any hand markup.

## Rules that prevent expensive mistakes

1. **Lock the style on approved images, not words.** Days of style documents written before any approved image became obsolete the moment the user approved a different look. Words draft the direction; GATE-STYLE on 1–3 frames locks it; the bible's style paragraph is written from the picked image. When text and image disagree, the image wins and the text is fixed the same session.
2. **Pin mood words to materials and a "not this" list before spending.** "Solarpunk" became rustic brass and ferns; "futuristic" alone changed nothing. Four directions died in one evening. Offer 2–3 concrete readings, write "X meets Y … Avoid …", reuse it verbatim.
3. **State the era in every prompt.** Fantasy-sounding role names made the model draw medieval costume twice in a row; period nouns made a district historical. One canon era line, inserted by script, plus one gadget per character that dates it to the game's era.
4. **Compare models on identical content at real size before choosing.** 2 models × 2 assets cost about 11 credits in the source project; a wrong model found mid-batch costs the batch. Each model in its own syntax; one model per character chain.
5. **Copy canon blocks by script, never by hand.** A retyped block kept about half of its sentences and the face drifted; one paraphrased garment word changed the jacket. `canon.py build` to insert (one block per include, never a whole section), `canon.py check` before every run. It is the only canon tool in the plugin.
6. **Drawable detail only, at the family's length.** 1,000+-word prompts full of purpose and lore buried the style paragraph and returned flat vector, bulging eyes and the wrong camera. Nano Banana and GPT Image 150–450 words (edits 30–150), FLUX 30–80, pixel models a short subject line: the family file and `prompt_lint.py --family` agree. Negative lists are an error for Gemini, FLUX and Seedream; GPT Image takes one short `Constraints:` line; SD/SDXL negatives go in their own node.
7. **Never generate what code will draw.** Text, logos, numbers, UI, effects, cast shadows and anything the asset plan marks code-drawn stay out of images, phrased positively ("every surface where a letter could appear stays blank"). A baked portal duplicated the one code drew and wasted a run.
8. **Judge every image at real size, on the smallest phone, next to the cast.** Images that look great at 2k turn to mush at 36 px; an unchecked "10 poses done" was really 4 accepted. `size_board.py` before every approval.
9. **Decide method per asset class before mass production.** Three pivots in how art was used made a several-hundred-image list and a set of finished poses obsolete and grew the build about tenfold. Concepts for the slice only until `game-engine` locks the stack.
10. **Anything the player customizes is rendered by code, rigs or masks.** Painted heroes silently dropped the outfits the player picked and had to go back to code.
11. **Change the style with one probe beside the canon.** A style shift propagated to every document before testing was reverted after the first image; a probe would have cost one generation. Freeze the old canon until the new one wins GATE-STYLE.
12. **The user's liked image is canon.** Trace it to its prompt and continue from there; three prompt versions with reviewer tweaks were thrown away when the user asked for the original. Keep every take; the agent's "defect" was once the user's favorite.
13. **Give every reference a stated role; never reference superseded or third-party images.** "Match its proportions" cloned the first hero's body; a character sheet used for a vehicle leaked ghost heads and sneakers; an old-look sheet with new-look text produced a blend. Use people-free references for objects.
14. **Reserve one warning color and give each side its own color and shape language.** A reserved color stays meaningful only if nothing else uses it; pair it with a value or shape cue for color-blind players (general practice).
15. **Turn every rejection into a rule before the next run.** Repeated rejections ("medieval again", "toy-like", "anime") each cost 2–6 runs. Rule in `docs/TASTE.md` with the user's words; misfiring words into the bible's `lint` block.

## Failure modes → do this instead

| Symptom | Do this instead |
|---|---|
| A "technical" test image is made before any references | Stop; references and direction first (steps 2–4); the first paid run is the model probe |
| The user rejects direction after direction | Write 2–3 concrete readings per mood word and a "not this" list; ask what feels wrong (face, clothes, era, rendering, mood) |
| Characters with magical-sounding roles come out medieval | Era line verbatim in every prompt; one era-dating gadget per character |
| Model chosen by reputation; style breaks mid-batch | Model probe on identical content at real size; one model per chain |
| Prompt grows past 1,000 words with lore and plans | Delete every sentence with nothing drawable; move notes out of the prompt block |
| "NOT:" list and the unwanted thing appears anyway | Positive phrasing (`references/prompt-discipline.md`) |
| Face drifts with the right reference | Canon retyped: rebuild with `canon.py build`, verify with `canon.py check` |
| A heading include pulls several blocks | One heading per block; include by id: `{{canon:<id>}}` or `{{block:<file>#<id>}}` |
| Great at 2k, mush in game; enemies indistinguishable | `size_board.py` at desktop and phone heights with a lineup and silhouettes |
| Logo or text garbled in the art | Blank surfaces; overlay the real file in code |
| Poses and sprite sheets made before the engine is chosen | Asset plan first; slice set only; mass production after `game-engine` |
| Painted hero ignores the outfit the player picked | Customizable → code, rig or recolor masks on every screen that shows it |
| Style shift rewritten everywhere, then reverted | One probe beside the canon; GATE-STYLE; then propagate |
| Reviewer "improvements" broke the look the user liked | Continue from the prompt of the liked image; tweaks only as A/B |
| New hero looks like a clone of the first | Style-only reference role; distinctness row; builds in head units |
| Same rejection keeps returning | Rule in TASTE with the user's words; word in the `lint` block |
| Background drifts lilac after several edits | One change per edit; sample corners; redo from the original |

## Definition of done

- [ ] References table with take / do not take; direction line with avoid list; "Not this" list in the user's words.
- [ ] `era` and camera canon blocks; fantasy-sounding names anchored; View and dimension paragraph.
- [ ] Palette with roles, hex and one reserved warning color; `style_aids.py palette` PASS; `design/palette.json` exported; mannequins shown.
- [ ] Model comparison done on identical content at real size (or the zero-budget source chosen and its licenses recorded); pick per asset class recorded with the user's words.
- [ ] 1–3 style frames shown side by side at real size; GATE-STYLE passed; the user's words in DECISIONS; one `art/style-frames/<class>` row per class in `Locks`.
- [ ] Art bible locked at its checkpoint: style paragraphs written from the approved image; every canon block under its own heading, parsed by `canon.py list` and none marked PLACEHOLDER; line and shading per layer; proportions in head units; readability sizes per class; "never generate" list; models with measured prices; `lint` block; version row; `Locks` row `locked`.
- [ ] Every prompt made here was built by `canon.py build`, passed `canon.py check` and `prompt_lint.py` for its family.
- [ ] Asset plan locked at its checkpoint: every class has method, final/reference, real size, count, status; customizable attributes; surfaces inventory; slice set; budget with retry factor; cut list; rows tied to the engine family; re-check after `game-engine` noted.
- [ ] Every image made in this skill was shown to the user when it landed, and is logged in `docs/generation-log.jsonl` by `game-asset-generation`.
- [ ] Rejections turned into TASTE rules; misfiring words in the `lint` block.
- [ ] What was not checked is listed in STATUS (e.g. "styles not yet tested on maps").

## Handoff

- **STATUS** (`## Log`, newest first): style locked (bible vN, anchor image), models per class, asset plan status, spend so far vs cap, what was not checked, next skill. `Locks` table, three kinds of row: `| art/style-frames/<class> | v1 | GATE-STYLE | D-### | locked |` (one per class), `| design/art-bible.md | vN | checkpoint: art bible | D-### | locked |`, `| design/asset-plan.md | vN | checkpoint: asset plan | D-### | locked |` (re-checked after `game-engine`). Allowed states: open, pending, locked, re-locked, n/a, stale. On a re-lock, list stale artifacts.
- **DECISIONS**: model pick per class, style frame pick, each asset-class method, cuts — each with the user's words verbatim.
- **TASTE** (Art): every preference and rejection as a rule with the user's words.
- **GLOSSARY**: names of the direction, the design language and any named palette colors the team will use in talk.
- **Next**: `game-characters`, `game-locations`, `game-items` for slice-set concepts (they read the bible, build every prompt with `<skill-base>/../game-art-direction/scripts/canon.py build` and lint it with `prompt_lint.py`, and use `game-art-reviewer`); `game-engine` if not yet run (the asset plan feeds it); `game-ux-ui` receives the palette, the reserved color and the size classes.

## Genre notes

- **Platformer / runner:** bigger hero on screen (10–18 % of height); test the run pose in the style frame; tileable parallax backgrounds.
- **Puzzle:** pieces at 48–64 px; shape and value carry meaning, never color alone.
- **Idle / clicker / card:** the icon style paragraph matters more than characters; probe an icon sheet as the second asset.
- **Narrative:** portraits and backgrounds are final rasters; add a face-framing template early (`game-characters`).
- **Arcade / pixel art:** fix the pixel grid and palette size in the direction line; use a pixel-art model (`../game-asset-generation/references/prompting/pixel-art.md`, `--family pixel`) or hand pixel work; boards and contact sheets with `--pixel` (nearest-neighbor, integer scales).
- **3D:** style frames are renders of a 3D probe at game camera; the bible names material families, texel density and poly budget.

## References

- `references/style-discovery.md` — the question round, references, mood → vocabulary, era line, view, free aids, rejection pattern library, genre notes. Open at steps 2–5.
- `references/model-probe.md` — design, scoring and dated facts of the model comparison. Open at step 6.
- `references/art-bible-guide.md` — every bible section, canon block format, palette, proportions, never-generate list, versioning and re-lock. Open at step 8.
- `references/asset-strategy.md` — methods, defaults per asset class, counting and budget, a fictional example plan, genre notes. Open at step 9.
- `references/consistency.md` — chains, reference roles, edits, style-change protocol, reverts, retry caps. Open before any run with references or any style change.
- `references/prompt-discipline.md` — length, positive phrasing, vocabulary, filter-safe words, the prompt file. Open before writing any prompt.
- `references/readability-review.md` — sizes, the board, checklists, cross-surface style match, agent review. Open before any approval.
- Scripts (each has `--help`; all take `--root <project>`): `scripts/canon.py` — the plugin's one canon tool: `list`, `get`, `build`, `check`, `extract`; `scripts/prompt_lint.py` — lint a prompt per model family (`--list-families`; `--examples` checks a guide's examples); `scripts/style_aids.py` (palette shades, swatches, palette.json, mannequins); `scripts/size_board.py` (real-size readability board).
