# Asset strategy: method per asset class, final vs reference, the asset plan

Open this when you write `design/asset-plan.md` (template: `templates/asset-plan.md`) and whenever the engine, the animation method or the customization scope changes.

## Why decide this before mass production

The animation method dictates what art is needed. In the source project the use of generated art changed three times: skeleton with part sheets → key-pose images → everything drawn in code → painted files back for close-ups → customizable heroes back to code. A set of finished hero poses and a several-hundred-image asset list became obsolete; then the opposite overshoot happened and the build grew about fourfold with concept rasters and video, and about tenfold with an HD set, compared with all-code art. Most of the expensive waste came from art made before the engine and the method were fixed.

Rule: the Core Lock gives a tentative method per class; this skill refines it with the user into the asset plan; **mass production of final assets starts only after `game-engine` has locked `design/engine.md`** and the asset plan has been re-checked against it. Before that, produce only style frames and the concept art the vertical slice needs.

## Methods

| Method | What it is | Good for | Costs and risks |
|---|---|---|---|
| Code-drawn | Shapes drawn by the game's code (Canvas, SVG, shaders), traced or eyeballed from concepts | animated units with many states, anything the player customizes, effects, UI, tiny HUD glyphs | engineering time; looks weaker than paintings in close-ups unless traced from the concept |
| Raster final | A generated or painted image shipped as a file (webp/png), maybe cut out | portraits, cards, popups, boss intros, story scenes, map backdrops, icons ≥ ~64 px | weight; cannot reflect customization; fixed angle |
| Raster reference only | A concept the build traces or matches, never shipped | battle units drawn in code, towers redrawn in code | must say so in the build brief: "images are reference, not files to embed" |
| Sprite sheets / atlases | Frame-by-frame or part-based raster animation for sprite engines | engines built around sprites (Phaser, PixiJS, Godot 2D…) | many frames; generated frames drift; needs the animation method proven in the slice |
| Video | MP4/WebM loops | static-camera ambience in menus or story screens, quick prototypes | weight (5 full-HD loops ≈ 10 MB in the source project), seams, cannot react to story events, late loads |
| 3D | Models from DCC tools, kits or image-to-3D | 3D games; pre-rendered 2D sprites from 3D | pipeline and engine work; texel density and poly budgets |

## Defaults by asset class (adjust to the engine family from the Core Lock)

| Asset class | Default method | Final or reference | Reason |
|---|---|---|---|
| Player-customizable character (any screen showing the player's version) | code, rig or layered recolor masks | concept = reference | a flat painted image cannot show the player's choice; the feature silently disappears on those screens |
| Battle units with many states | code-drawn from traced concepts (Canvas) or sprites (sprite engines) | concept = reference | animation method decides; frames are generated only after the slice proves the method |
| Dialogue portraits, cards, rosters, popups | raster final | final | close-ups need painted detail; code stand-ins looked crooked and weak |
| Story scenes, title background | raster final (one master + state edits) | final | consistency from one master; edits cost one run each |
| Battle map / board | raster final backdrop + code overlays (pads, paths, markers) | final | models do not reproduce exact counts; countable elements go in code |
| Towers / props in play | code-drawn from concepts or sprites | reference or final per engine | many states, gameplay contract (heights, muzzle points) |
| Icons on cards (≥ ~64 px) | raster final, one sheet cut by script | final | the user overruled code glyphs here in the source project |
| HUD glyphs (≤ ~24 px) | code | — | an illustration turns into noise at that size |
| Effects, shadows, range circles, text, logos | code / overlay files | — | never generated (art bible §10) |
| Ambient motion in backgrounds | code layers or video (decide before any hand markup) | — | see `game-locations` |

Every raster gets a code fallback and is loaded through one asset registry with ids (owned by `game-build`).

## Surfaces inventory

List every surface that shows a character or item (battle field, card, roster, dialogue, popup, cutscene, menu, store page) and mark art or code per surface. Close-ups use concept art; small battlefield units stay code or sprites. The same inventory later becomes `game-ux-ui`'s slot list.

## Counting and budget

- Count per character set: views × poses + portraits + variants. Count per location: backdrop + state edits. Count icons by sheet, not by icon.
- Multiply runs by a retry factor: ≈ 2 for new designs and poses (observed ≈ 2 runs per accepted pose), 1.2–1.3 for routine sets.
- Price = measured unit price from the model probe (never the estimator).
- Benchmarks from the source project (credits on one aggregator, as of Dec 2026 — verify live): one hero through sheet, variant, item and three frames ≈ 20–30 credits; one enemy 4–9 runs, 8–18 credits; key poses took about 2 runs each and fewer than half were accepted; a concept-art pass for a small story-driven tower defense is about 800 credits over a few days of active generation; a later full-list estimate came to about 1.7× the balance and did not fit.
- Show the cut list next to the total. Cut first: costumes, gender variants invisible at sprite size, rarely seen poses, decorative animation.
- Mark the **vertical-slice set**: the smallest art that makes one playable level (one hero, one or two enemies, one or two towers, one map, the HUD icons). Produce only this until `GATE-SLICE` passes.
- Before any new asset, check whether an approved one can be reused, cropped or scaled. In the source project four planned objects were dropped once the user asked why already-drawn characters should be drawn again.

## Weight budget

Give each class a weight budget in the plan (e.g. portraits 40–60 KB webp each at display size; backdrops 200–400 KB). Keep lossless masters in `art/<class>/<id>/approved/` and export compressed copies by script; never re-encode a compressed copy (general practice). `game-performance` owns the total budget.

## Example (fictional — never copy into the user's documents): asset plan excerpt

Engine family from the Core Lock: 2D Canvas, code-drawn units (tentative). Viewports: 1920×1080 desktop, 844×390 landscape phone.

| Asset class | Method | Final / ref | Real size | Count | Status |
|---|---|---|---|---|---|
| Maren, Pip the robot gull (battle) | code-drawn from traced sheets | reference | 100 px / 36 px | 2 sheets | style frame approved |
| Fog creatures (3 families × 3 tiers) | code-drawn from sheets | reference | 70–110 px / 25–40 px | 3 sheets (tiers on the same sheet) | planned |
| Towers (3 types × 3 tiers) | code-drawn from one tower sheet per tier | reference | cell 96 px / 34 px | 3 sheets | planned |
| Harbor maps (6 nights, one location each) | raster backdrop 21:9 + code pads and paths | final | full screen | 6 masters | planned |
| Dialogue portraits | raster, cut out | final | 256 px | 4 | planned |
| Story cards between nights | raster, master + edits | final | full screen | 1 + 6 | planned |
| Card icons (towers, upgrades) | raster sheet, cut by script | final | 64–96 px | 2 sheets | planned |
| HUD glyphs, fog effects, lamp beams, text | code | — | ≤ 24 px | — | — |
| Slice set | Maren, Pip, 1 fog family, 2 towers, night 1 map, icons | | | | |

## Genre notes

- **Platformer / runner:** the hero needs the animation method proven first (run, jump, land); background layers as tileable rasters; obstacles code or sprites.
- **Puzzle:** pieces are usually code or a single sprite sheet; backgrounds and characters are decoration — keep them few.
- **Idle / clicker:** dozens of upgrade icons — plan icon families as sheets; numbers and bars always code.
- **Narrative:** portraits and backgrounds are final rasters; plan expression edits (neutral, blink, talk) per speaker.
- **Arcade:** small sprites, strict palette; pixel-art pipeline or code vector shapes.
- **3D:** classes become models, materials, rigs and animations; concept images are reference; decide kit vs custom vs image-to-3D per class and probe one asset through the whole pipeline before counting.
