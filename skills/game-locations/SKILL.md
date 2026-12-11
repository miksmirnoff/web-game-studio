---
name: game-locations
description: >-
  Use when the user wants to design where a game takes place: maps, levels, arenas, battle boards, cutscene and screen backgrounds, or animated "living" backgrounds. Triggers: "design the map", "design the level", "arena layout", "background", "location concept", "cutscene background", "title screen background", "make the background move", «локации», «карта уровня», «фон для заставки», «арена», «живой фон». Runs schematic first (paths visible end to end, spawns, goal, pads or platforms, camera framing) approved by the user, then a style frame, generation through game-asset-generation, countable elements placed in code, related scenes derived from one master, upscales that keep the drawing manner, and living-background rules (enter and exit only through the image edge or real occluders, one continuous scene clock). Produces design/locations/<id>.md, level data and art/locations/<id>/ with schematic, prompts, takes, approved art and a data-over-art overlay.
metadata:
  version: "0.1.0"
---

# Game locations

Design every place the player sees — battle maps and levels, cutscene and screen backgrounds, living backgrounds — so that gameplay layout is decided in cheap data before any paid image, the art matches the data, and the world looks like one era and one style. The image model paints mood; the code owns everything the player counts, walks on or taps.

Resolve every relative path below from this skill's base directory. Talk to the user in the user's language; write project documents in that language unless the user prefers otherwise; write image and video prompts in English.

## Contract

**Requires**
- `design/concept.md` with the Core Lock recorded (`GATE-LOCK` in the `Locks` table of `docs/STATUS.md`): genre and core loop, camera, 2D/3D, device classes, orientation and input model (concept §3.3), asset method per class.
- `design/story.md` (scene and battle list, who is where, what changes) — for games without a story, the level list in `design/concept.md`.
- `design/art-bible.md` with the style frames passed (`GATE-STYLE` in `game-art-direction`), its text locked (`checkpoint: art bible`) and the canon blocks `era`, `camera-maps` and `style-backgrounds`, before any paid location art; `design/asset-plan.md` saying how locations are made (raster concept, code-drawn, video, 3D).
- For mass production of final map art: `design/engine.md` locked (`game-engine`). Schematics and style frames may start right after the Core Lock.

**Produces**
- `design/locations/index.md`, one `design/locations/<id>.md` per location, `design/locations/<id>.level.json` for maps and levels, `design/locations/<id>.living.json` for living backgrounds.
- `art/locations/<id>/` with `schematic/`, `prompts/`, `raw/`, `approved/`, `review/`.
- Stops: `✅ CHECKPOINT` for every map schematic with its style frame (before any paid map); `⛔ GATE-STYLE` for the style-frame images of each new location class before its batch; `⛔ GATE-SPEND` (through `game-asset-generation`); `⛔ GATE-SCOPE` (a prop or mechanic not in the concept; cutting a decorative motion); `⛔ GATE-WAVE` (more than 3 parallel agents). Definitions: `../game-studio/references/gates.md`.
- A `Locks` row per approved schematic: artifact `design/locations/<id>.md`, gate `checkpoint: <id> schematic`, State `locked`. Re-locking a schematic (State `re-locked`) lists art made on the old version as **stale** in STATUS.

If a required file or lock is missing, say which, and offer to run the earlier skill (`game-idea`, `game-story`, `game-art-direction`, `game-engine`). For a small gap, ask 1–3 questions with a recommended default and record the answers.

## When to use

- Designing a map, arena, level, board or track; deciding paths, pads, spawns, platforms.
- Cutscene backgrounds, title, menu, base and ending backgrounds; day/night/defeat states.
- Making a background move, or auditing one that moves wrongly.
- Replacing a kind of background media (video loops, AI art, placeholders) across the game.

Use another skill instead for: the art style itself (`game-art-direction`), characters standing in the scene (`game-characters`), towers, weapons, pickups and icons (`game-items`), running any paid generation (`game-asset-generation`), turning approved art into game assets and code (`game-build`), frame-time and loading problems of a scene (`game-performance`), UI layout over a background (`game-ux-ui`).

## Inputs

Read first, in this order:
1. `docs/STATUS.md` — stage, `Locks`, what waits on the user.
2. `design/concept.md` — genre, camera, 2D/3D, device classes, orientation and input model (§3.3; window sizes in `design/viewports.json`); device and orientation decide aspect.
3. `design/story.md` — every scene and battle, who is present, what changed, endings.
4. `design/art-bible.md` and `design/asset-plan.md` — style per layer (map, cutscene, UI), camera phrases, aspect, forbidden words, recurring artifacts, accepted exceptions.
5. `docs/TASTE.md` and `docs/DECISIONS.md` — rejections that are now rules.
6. Approved character art in `art/characters/*/approved/` — the view each sprite is drawn in (camera matching).
7. Existing level data in `game/` if the game exists — it is the source of truth for routes and pads.

Missing story → ask: which places, in which order, what happens in each (1–3 questions). Missing art bible → stop before paid art and offer `game-art-direction`; schematics can still be made.

## Outputs

| File | Template |
|---|---|
| `design/locations/index.md` | `templates/locations-index.md` |
| `design/locations/<id>.md` | `templates/location-sheet.md` |
| `design/locations/<id>.level.json` | `templates/level.example.json` |
| The schematic README in the project (`art/locations/<id>/schematic/README.md`) + `schematic.png`, `schematic.txt`, `schematic-report.json`, `overlay.png` | `templates/map-schematic.md`, `scripts/render_schematic.py` |
| `art/locations/<id>/prompts/<name>-v<N>.md` | `templates/map-prompt.md`, built by `../game-art-direction/scripts/canon.py` |
| `design/locations/<id>.living.json` | `templates/living-scene.example.json` |
| `reviews/YYYY-MM-DD_location-audit-<id>.md` | `references/review-checklist.md` §5 |

Create a design file from its template when it is absent; when it exists, update it in place (version line or dated change note) and never overwrite the user's content. Examples come from the plugin's fictional game Fog Watch (marked "Example (fictional)"): they show format only — never copy their names, numbers or text into the user's files.

## Procedure

Run commands from the game project root with `--root .`; `<skill-base>` is this skill's base directory. Canon blocks are inserted and checked only by `../game-art-direction/scripts/canon.py`, prompts are linted by `../game-art-direction/scripts/prompt_lint.py` (both owned by `game-art-direction`).

1. **Inventory places.** From the story and concept, list every place the player sees in `design/locations/index.md`: maps, cutscene backgrounds, screen backgrounds, living backgrounds, with their readers (every screen that shows them). Aim for few cutscene masters reused under speaker portraits; prefer a new state of a known place over a new place. Example (fictional): one map per night (six nights) and five scene backgrounds — `harbor-dusk`, `lighthouse-room`, `pier-night`, `town-night`, `harbor-dawn` — reused under speaker portraits.

2. **Capture taste for places** (one batched round, each question with a recommended default): Which real places or games feel like this world? Should old districts look old, or old shapes rebuilt with today's or the setting's technology? Should backgrounds move, and is it fine to cut a motion that looks wrong? Should often-seen screens show a different moment each time? Record answers in `docs/TASTE.md` (Art).

3. **Write the location sheet** (`templates/location-sheet.md`) for the next place: setting sentence with era and technology level, written as the canon block `canon <id>-setting` (the map prompt inserts it); story beat; what changed here; every element with its source line and its in-world version (example, fictional: "gas lamps on iron posts", not "street lamps"); the "drawn by code" list (beams, portals, UI windows, fog overlays, logos, pad rings) and the empty zones they need. Drop any element without a source.

4. **Maps and levels: write the level data first.** Backgrounds without play space (visual-novel scenes, menus, cutscene plates): no level data, no schematic and no schematic checkpoint — write the style frame (step 6; keep step 7's GATE-STYLE for the first background of a class), then go to step 12, which builds the prompt like step 8 and generates through step 9. For maps and levels, create `design/locations/<id>.level.json` from `templates/level.example.json` (or read the game's level file). Fill grid, routes, entrances, goal, pads, props with source lines, separators between road stretches, targets, and the smallest playfield viewport. Example (fictional), night 3: 15 × 7 cells, a 34-cell route from the north alley, an east-alley route joining the middle lane, 10 pads, the fishmonger's oil barrels as an objective, a hidden lost lantern, a canal and a sea wall between lanes; one cell is 44.5 CSS px on the smallest window (667×375). Other genres (general practice; details in `references/genre-notes.md`):
   - **Platformer:** the schematic is a tile grid or graybox in the level editor, measured against the jump height and distance in tiles; collision is data; parallax layers must tile horizontally.
   - **Puzzle board:** the board, cells and pieces are drawn by code; the background only frames it; the schematic is the per-level layout data plus a recorded solution.
   - **Runner:** lanes and chunk templates with obstacle and pickup slots; the art never places obstacles; backgrounds are seamless parallax.
   - **3D scene:** a graybox blockout with spawn points, objectives, navmesh and the camera rig, approved from the game camera; generated images become concept art, skyboxes and textures.
   `render_schematic.py` checks grid lane maps (tower defense, grid tactics, lane arenas); for the other genres write the same checks as a list in the location sheet and verify them by playing the graybox.

5. **Render and check the schematic.**
   ```bash
   python3 <skill-base>/scripts/render_schematic.py --root . design/locations/<id>.level.json --out art/locations/<id>/schematic
   ```
   Fix every error (merged lanes, pads on the road, gaps, wrong counts, path not reaching the goal) and every warning you cannot justify. Fill `templates/map-schematic.md` and save it in the project as `art/locations/<id>/schematic/README.md`, including the route in words.

6. **Write the style frame** in the location sheet §7: camera phrase and aspect from the bible, contrast vs characters, road darkest and calmest, pads light with a clear ring, palette, time of day, props to include and avoid, "no characters, no lettering", effects drawn by code. For the first location of a class (first map, first cutscene background), make 1–3 style frames through `game-asset-generation` and put them next to the canon at real game size.

7. ✅ **CHECKPOINT:** show the schematic image, its ASCII, the counts table and the style-frame paragraph in one message and wait for an explicit "ok". If the user does not write in English, put a short translation or summary in their language under the English style-frame paragraph (rule: `../game-studio/references/gates.md` §2). Record the decision with the user's words in `docs/DECISIONS.md` and add the Locks row (`design/locations/<id>.md`, gate `checkpoint: <id> schematic`, State `locked`). Any change to routes or pads later → new schematic version, new approval (State `re-locked`); art made on the old version is stale.
   ⛔ **GATE-STYLE:** for the first location of a class only — the 1–3 style-frame images side by side with the canon at real game size, before that class's batch.

8. **Write the prompt.** Before writing it, open `../game-asset-generation/references/prompting/<family>.md` for the chosen model (the art bible's model for maps and backgrounds). Build it, never type canon: `python3 <skill-base>/../game-art-direction/scripts/canon.py build --root . --template <skill-base>/templates/map-prompt.md --out art/locations/<id>/prompts/map-v<N>.md --family <family> --kind generate --set asset=<id> --set world=… --set route=… …` (every slot is listed in the template's header). It inserts the setting, `era`, `camera-maps` and `style-backgrounds` blocks verbatim; you supply `route` — the play-space sentences (path maps: road visibility and build spots; see the template comment) — separators, era version of every prop, empty zones and positive exclusions. No code-drawn element, no logo. Then run `canon.py check --root . <file>` and `prompt_lint.py --root . <file>` and paste both into the prompt file. Details: `references/prompting-locations.md`.

9. **Generate through `game-asset-generation`.** Run that skill for the job; it owns provider setup, the generation log and review pages.
   ⛔ **GATE-SPEND:** provider, model, number of runs, unit price from the probe (not the estimator), total and cap, retry policy. Budget a map at 1 run and cap it at 3. As of Dec 2026 — verify live: about 2 credits per 2k image and 4 per 4k on the model the source project used.

10. **Verify and show at once.** Run `references/review-checklist.md` §1 at full size (path traced end to end, counts, merged lanes, era, logic, baked code elements, empty zones, recurring artifacts, camera, scale, style). Then show the image immediately — defects included — side by side with the schematic and a phone-size crop, with one recommendation. Never describe an image instead of showing it.

11. **Place countable elements in code.** Accept a map that is close enough. Overlay missing pads, levers, markers and path hints in code (pad sprite cut from the same image, own shadow, light matched to a neighbor). Stop rules: count/layout edits — 1 failed edit; whole-map regenerations — 2–3 close results; then overlay or bend the level data to the picture and rerun step 5. Prove the match:
    ```bash
    python3 <skill-base>/scripts/render_schematic.py --root . design/locations/<id>.level.json --out art/locations/<id>/schematic \
      --overlay art/locations/<id>/approved/map-v1.png --crop X,Y,W,H
    ```
    Show `overlay.png` with the list of elements code draws; record them as accepted exceptions in the sheet.

12. **Cutscene and screen backgrounds.** Open the model guide, build the prompt from `templates/map-prompt.md` with the scene camera instead of `camera-maps` (see the template header), then generate one master; derive states (dawn, fogged, freed, defeat, ending) as edits of the master, one change per edit; mirror win and loss endings; reserve the text and portrait zone; match the camera to the sprite placed on the background; keep selectable heroes out of shared scenes; use a cut or flash, never a crossfade, between framings. See `references/scenes-and-cutscenes.md`.

13. **Redos and upscales.** Open the model guide first (edits and upscales have their own rules there). Use the accepted local file as image 1 ("keep composition, elements and style"), describe the drawing manner from that file (same outline weight and color, same flat colors, detail only inside existing forms), list the must-keep story elements, test one background, compare at 100 %, then derive the rest. Never pay to recover an asset that exists locally.

14. **Living backgrounds.** Choose the method with the user (still + code effects, video loop, traced code scene) before any hand markup — `references/living-backgrounds.md` §1. Write `design/locations/<id>.living.json`, then:
    ```bash
    python3 <skill-base>/scripts/scene_audit.py --root . design/locations/<id>.living.json --json reviews/YYYY-MM-DD_scene-audit-<id>.json
    python3 <skill-base>/scripts/asset_usage.py --root . game --pattern "<sceneModule>|<id>"   # every reader
    python3 <skill-base>/scripts/loop_diff.py --root . last.png first.png --max-mean 3        # video seam
    ```
    In the game, all scenes read one clock. `scripts/scene_clock.mjs` is runtime code that ships with the game (the one kind of plugin file that is copied): copy it into the game's source (e.g. `game/src/vendor/scene_clock.mjs`), note the plugin version in a comment at its top, and use `getSharedClock({ safeStarts })`. Capture frames in each reader and viewport through `game-testing` (one browser agent at a time, muted).

15. **Surfaces disagree?** When arenas, cutscenes and UI look stitched together, build a side-by-side sheet at one scale, probe option A (code fix: tinted outlines, glow, vignette) and option B (paid regeneration, with the markup it invalidates) on two frames, and ask before any hand markup.

16. **Replacing a medium.** Before replacing video loops, AI art or placeholders anywhere, run `python3 <skill-base>/scripts/asset_usage.py --root . game` with the kind's pattern and `--files`, mark every hit in scope or out of scope in the plan, and after the change rerun with `--expect-zero`.

17. **Close the loop.** Approved files to `approved/` (never overwrite; all takes stay in `raw/`), verdicts into the generation log, the sheet's status and takes table updated, rejections into `docs/TASTE.md`, then the Handoff below.

When more than 3 agents would work in parallel (for example several maps or a code redraw of many backgrounds): ⛔ **GATE-WAVE:** agent count, models and effort, share of the usage limit, machine plan. See `../game-studio/references/agents-and-budget.md`.

## Rules that prevent expensive mistakes

The studio rules and gate behavior live in `../game-studio/references/studio-rules.md` and `../game-studio/references/gates.md`. The ones that matter most here:

1. **Schematic before any paid map image.** Path length and pad count decide balance. The first schematic in the source project was rejected as too short with too many pads and went from 16 road cells and 12 pads to a 36-cell three-lane snake with 10 pads — at zero cost. Generate the schematic from data so it stays in sync with the simulation.
2. **Countable elements live in code, not in the picture.** Models returned 6–9 pads out of 10; "add pads" edits removed pads or changed nothing; one district took 5 runs (about 20 credits) and still needed pads drawn by code, as most arenas did. Verify counts after each run; overlay instead of chasing.
3. **Separate road stretches with water, walls, voids or cliffs, and leave one empty cell between lanes.** Awnings as separators let the model merge two parallel roads into a square or a loop; two adjacent road rows read as one wide road.
4. **The path is visible end to end.** For path maps, put the visibility sentence in the map prompt's `route` and trace the path before showing; elevated cameras let roofs hide the road, and then the player cannot read routes or place towers.
5. **One wide image on one ground plane, with a steeper camera than the characters.** About 60° top-down for the board makes the ground read like a board; two stacked floors under one fixed camera break pathing and pad placement.
6. **State the era on every element.** A list of traditional nouns turned a near-future "old town" into a historical one with wooden boats and a rope bridge; one world sentence loses to dozens of period-coded nouns.
7. **Keep code-drawn elements out of prompts.** A glowing doorway effect the code already drew reappeared baked into a background: a wasted run and a duplicate on screen. Leave empty zones; lay logos on as files.
8. **Derive related scenes as edits of one master.** Edits keep the world consistent and cost one run each; mirrored endings tell the outcome at a glance.
9. **Upscales lock line weight and manner.** "More detail" switched the drawing manner to thin pen lines and grayer houses and dropped a story-critical shadow. Accepted file as image 1, manner described from it, must-keep list.
10. **Few cutscene backgrounds, reused under speaker portraits.** Every extra background is a generation, a style check, a text-zone check and maybe an animation audit.
11. **Moving objects enter and exit only through the image edge or a real occluder.** Objects faded in mid-air in about 0.2 s; a yacht appeared 79 % visible; rectangular occluders cut carriages with a straight edge in the air. Accept 0 % visible at spawn and despawn in every viewport.
12. **Never scroll a layer the image edge has cut.** Edge-cut clouds drifted across the sky with a straight cut edge for 25–41 s. Let them breathe in place or extend the art.
13. **One continuous scene clock with a random safe start phase; incommensurable periods.** Almost every cutscene plus the title and ending restarted at t = 0, so the same train stood in the same place in several cutscenes; a shared 60 s phase made lights pulse in lockstep. Exact loops only for capturing video.
14. **Re-derive every prop, lever, trap and ability when a location changes.** A traffic-light lever followed a level onto a rooftop; a boss threw cars on a map with no cars. The user caught them after credits were spent.
15. **Keep every take; separate defects from taste.** A "defective" loop with a cloud hiding the city was the user's favorite; the redo cost 8.75 credits. Fix logic-level issues before showing; let the user choose on taste.

## Failure modes → do this instead

| Symptom | Do this instead |
|---|---|
| Map rejected as too short / too many pads after paid art | Level data → `render_schematic.py` → schematic checkpoint before any run |
| Generated map has 6–9 pads of 10; "add pads" edit fails | Stop after one failed count edit; overlay in code; prove with `--overlay` |
| Two parallel roads merged into a square or loop | Water, walls or voids between stretches; roads along frame axes; ≥ 1 empty cell between lanes |
| Schematic used as reference came back isometric with a diagonal canal | Describe the route in words; the schematic is for approval and code |
| Road hidden by roofs and trees | Visibility sentence in every prompt; near-side buildings low; trace before showing |
| Board competes with units on a phone | Road darkest and calmest, pads ringed, margins pushed back; phone-size check |
| Wrong-era objects ("futuristic" district came out historical) | Era version on every prop; "would a stranger date this to the game's era?" |
| Props from another level (traffic lights on a roof) | Source line per element; fits / replace / remove pass after a setting change |
| HD redo in a different manner; story element gone | Accepted file as image 1; manner described from it; must-keep list; test one first |
| Agent proposes paying to recover a lost output | Use the local approved files |
| Portal, beam or logo baked into the background | "Drawn by code" and "empty zone" lines in every prompt |
| Background perspective clashes with the sprite on it | Choose the camera from the sprite's view |
| Dialogue lands on a figure's feet after a recomposition | Overlay the text box layout at desktop and phone crops; check in the build |
| Video loop jumps at the seam | Same still as start and end frame; static camera; `loop_diff.py --max-mean 3` |
| Same moment on every screen | One shared clock, random safe start, never reset per screen |
| Objects pop in mid-air; straight-edged cuts | Spawn off the image edge or behind contour masks; `scene_audit.py` |
| Cut cloud drifts across the sky | Edge-cut layers breathe in place |
| Lights pulse in lockstep; scene repeats each minute | Prime-ish periods, hashed events |
| Fix verified on one screen, broken on another | `asset_usage.py` for every reader, including fallbacks |
| Video still on some screens after "replace video" | Inventory every use; `--expect-zero` after the change |
| Cutscenes look stitched onto arenas and UI | Per-layer line and shading spec; probe code fix vs regeneration on two frames |
| A decorative motion needs session after session of fixes | Offer removal with both costs (GATE-SCOPE); remove through data |

## Definition of done

- [ ] Every place has a row in `design/locations/index.md` and a sheet with setting sentence, era version per element and a source line per interactive element.
- [ ] Every map's schematic and style frame were approved (`checkpoint: <id> schematic` locked, decision recorded) before generation; new location classes passed GATE-STYLE; the schematic matches the current level data; `render_schematic.py` passes (grid lane maps), or the location sheet's check list was verified by playing the graybox (other genres, step 4).
- [ ] Before every prompt the model's guide in `../game-asset-generation/references/prompting/` was open; every prompt file was built by `canon.py build`; `canon.py check` and `prompt_lint.py` outputs are pasted into it with no errors.
- [ ] Each map is one wide image on one plane; camera and aspect match the bible.
- [ ] Path maps: the whole path is visible from every entrance to the goal; near-side buildings are low.
- [ ] Pad, lever, trap, objective and stash counts match the data; missing ones are drawn by code; `overlay.png` shows data and picture coincide.
- [ ] Phone-size view: lane, pads and goal readable at a glance; one cell ≥ 44 CSS px at the smallest viewport for touch games.
- [ ] Logic pass done: no carried-over props, wrong-era objects, impossible geometry, recurring artifacts.
- [ ] No code-drawn element or logo is baked into any generated image.
- [ ] Cutscene masters and derived states recorded; text zone reserved and checked at desktop and phone crops; camera matches the sprites.
- [ ] Arena, cutscene and UI compared side by side; mismatches fixed or recorded as accepted exceptions.
- [ ] Living backgrounds (if any): `scene_audit.py` passes; one shared clock; every reader checked in each viewport; seams measured for video; no crossfade between framings.
- [ ] Replaced media: zero remaining references (`--expect-zero`) and zero requests in a full playthrough.
- [ ] Every take kept in `raw/` and logged with job id, cost, verdict and the user's pick.

## Handoff

- **STATUS** (`docs/STATUS.md`, newest first): what was designed or generated, files, checks run with results (schematic report, scene audit), what was not checked, waiting on the user; `Locks` rows `checkpoint: <id> schematic` (State `locked` or `re-locked`); stale artifacts after a re-lock. Format: `../game-journal/templates/`.
- **DECISIONS**: each schematic and style-frame approval, accepted exceptions (pads drawn by code), cuts of decorative motion — with the user's words verbatim.
- **TASTE**: every rejection as a rule (preferred and banned words for location prompts).
- **GLOSSARY**: place names and their spelling.
- **Art bible**: new recurring artifacts, per-layer line and shading rules, accepted exceptions (through `game-art-direction`).
- **Next**: `game-items` for pads' towers, props and icons on these maps; `game-build` for level data, overlays, scene code and the shared clock; `game-ux-ui` for UI slots that show location art and the text zones; `game-testing` for the viewport walk across readers and the balance check of the routes; `game-performance` for scene weight, bake and draw budgets.

## References

Paths inside the reference files are relative to this skill's base directory, like the paths here.

- `references/map-design.md` — level data format, schematic checklist, writing routes the model can draw, board readability, counts in code, stop rules, fictional walk-through.
- `references/prompting-locations.md` — prompt anatomy, era on every prop, code-drawn exclusions, reference roles, redos and upscales, what edits can do, recurring artifacts, dated cost facts.
- `references/scenes-and-cutscenes.md` — few masters reused, derived states, emotional logic, camera matched to sprites, text zones, transitions, one style across arenas, cutscenes and UI.
- `references/living-backgrounds.md` — choosing still / video / code scene, video loop recipe, tracing outline, motion rules (edges, occluders, clock, periods, speeds), audit, removal option, replacing a medium.
- `references/genre-notes.md` — platformer levels, puzzle boards, runner tracks, idle, visual novel, arcade, 3D scenes.
- `references/review-checklist.md` — the pre-show inspection, how to show results, next-step table, audit report template.
- Shared core: `../game-studio/references/gates.md`, `studio-rules.md`, `evidence-and-reports.md`, `agents-and-budget.md`, `stage-map.md`.
- Model guides: `../game-asset-generation/references/prompting/<family>.md` — open before writing any prompt (steps 8, 12, 13). Canon and lint: `../game-art-direction/scripts/canon.py`, `prompt_lint.py` (owned by `game-art-direction`).
- Scripts (all Python ones take `--root`): `scripts/render_schematic.py` (schematic, checks, overlay), `scripts/scene_audit.py` (living-scene spec audit), `scripts/loop_diff.py` (byte-wise frame diff for seams and exact loops), `scripts/asset_usage.py` (every reference and reader), `scripts/scene_clock.mjs` (runtime clock copied into the game; `node <skill-base>/scripts/scene_clock.mjs --self-test`).
