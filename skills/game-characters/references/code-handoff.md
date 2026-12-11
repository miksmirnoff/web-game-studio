# What goes to code, and how concepts reach the build

Open before step 5 (the chain) and at handoff. Paths are relative to the skill base. The build work itself (crops, atlases, tracing, rigs, compositing) belongs to `game-build`; this file covers the decisions the character step must make and record.

## 1. Decide per surface, early

The animation method dictates what art is needed. In the source project it changed three times: skeleton with part sheets, then key poses, then everything drawn in code. Ten finished hero poses and a long planned asset list became obsolete. Then the opposite overshoot: code-drawn portraits and cutscenes looked weaker than the approved concepts, so painted files came back for close-ups, and the build grew about 4× (about 10× with the HD set).

So: for every character, fill the "Render method per surface" table in its file from `design/asset-plan.md`, and produce no pose set, animation frame or sprite sheet that ships until `design/engine.md` and the asset plan are locked and a vertical slice proves the method. A typical split that worked:

| Surface | Usual method | Why |
|---|---|---|
| Battlefield units (small, animated, many states) | code-drawn, sprite sheet or rig | animation, mirroring, recolor, effects |
| Customizable characters | code, rig or mask recolor on every surface | a painted image cannot show the player's choice |
| Dialogue portraits, cards, popups, boss intros | painted raster files | close-ups need the concept's quality |
| Story scenes | painted backgrounds plus portraits | few images, high impact |

Every raster has a code fallback and is loaded through one asset registry with ids (`game-build`).

## 2. Customizable characters

Anything the player re-outfits or recolors is code-drawn, rigged or layered with recolor masks on every screen that shows the player's version. In the source project the heroes were switched to painted concepts and then had to be switched back because the characters could change outfits. Steps:
1. List the customizable attributes in the roster (attribute, choices, method, surfaces).
2. For each surface that shows the player's character, pick code, rig or masks; a painted portrait either gets masks for the customizable parts or shows a fixed default by design (say so in the UI spec).
3. Test with 2–3 non-default choices before calling the character done.
Example (fictional): Maren's coat color (3 presets) is a mask recolor on the battlefield unit and the selection card.

## 3. Hands as mittens

Procedurally drawn individual fingers looked broken at game scale; the creator asked for mittens with a hint of fingers. For characters whose shapes will be traced into code or drawn by code, write this into the canon block ("simple mitten-shaped hands with a hint of fingers") and solve grips by pose and angle: place the hand in the held item's coordinate frame and prefer grips with the back of the hand to the camera. Start with the hardest case (a two-handed grip) and review grips in every item pose at field size and close-up size.

## 4. Tracing instead of eyeballing

When code art must match approved concepts, shapes are traced from the approved image (labeled grid, color zones, vector tracing, two anchor points into rig units) rather than redrawn by eye; eyeballed shapes needed many correction rounds while traced outlines matched on the first try. Hand `game-build` the approved sheet, the views to trace, and the parts list (head, torso, arms, legs, coat hem). Before redrawing a whole set, prototype one character in a copy of the project and show before / prototype / concept side by side with a cost forecast: one hero took a session, and the forecast for the rest was about four sessions.

## 5. Poses solved in code

Frames marked "concept only — solve in code" go to `game-build` as a list: frame, what the model could not draw, what code should do (mirror, tween between key poses, add the muzzle flash or beam, bob, squash). Effects, shadows, range circles, text and logos are always code or overlays, never painted.

## 6. Cut-outs from the flat backdrop

Concepts on an even light backdrop can be cut out locally without paid background removal: flood from the image border through light, colorless pixels, then remove enclosed patches that match the backdrop (the usual failure is the gap between arm and body). In the source project every enemy and boss figure was cut this way with no generation at all and exported as WebP at 720 px display height, under 1 MB in total. Inspect edges at 4× for a white fringe. `game-build` owns the production crop script; `scripts/lineup_board.py` uses the same keying only to build review boards.

Keep lossless masters: archive approved images as the original PNG and make compressed copies by script.

## 7. Animation methods (general practice, not from the source project)

| Method | Art the character step must provide | Fits |
|---|---|---|
| Code-drawn (Canvas or vector) | approved sheet + traced parts + mitten hands | many states, recolor, small units, tiny bundles |
| Frame-by-frame sprite sheets (packed into atlases, e.g. TexturePacker or the engine's packer) | key poses as concept; final frames drawn or generated per frame at one scale and facing | pixel art, short loops, few characters |
| Skeletal / cut-out (Spine, DragonBones, Rive, engine bone tools) | a parts sheet: head, torso, upper and lower limbs, hands, separate layers with overlap at joints, same light | many animations from one set of parts, smooth motion, outfit swaps by part |
| 3D models | orthographic front / side / back views in a neutral A- or T-pose, empty hands | 3D games; see `genre-notes.md` |

Image models do not produce consistent frame-by-frame animation reliably; plan generated images as key poses and references, and let the engine or an artist produce the in-between frames.

## 8. Handoff list for game-build

- Approved images per character (paths from the Approved images table) and the surface × method table.
- Views to trace and the parts list; mitten-hand note.
- The solve-in-code list.
- Unit heights per viewport and the relative scale of enemies and bosses.
- Customizable attributes and their masks.
- Speaker list and portrait framing block for portrait normalization.
- Any brand mark overlays and whether a character must not be mirrored.
