# Tracing approved concepts and drawing art in code

Open in step 5 for every class the asset plan marks "code-drawn": units and towers on the field, anything that rotates, upgrades or animates, small HUD glyphs, living scenes. Script: `scripts/trace_part.py` (`grid`, `zones`, `trace`; `--help`).

## 1. Decide per class, not globally

- Needs animation, rotation, upgrade tiers, recolor or many states → code (or a rig).
- Seen large and static (portraits, cards, cutscene backdrops, key illustrations) → the approved image.
- Seen under about 32 px → a simple code glyph.
- A menu button that previews something the field shows (an upgrade branch) is drawn by the same code as the field, so they match.

An "everything in code, no images" rule produced portraits weaker than the concepts and was reversed two days later; a painting shrunk to a HUD plate did not read; a tower drawn from one painting could not rotate or show tiers. When a class is disputed, prototype one asset in code next to the concept image and let the user choose before committing the rule — in a copy of the project, with a cost forecast for the rest (one hero took a session; the forecast for the rest was about four sessions).

## 2. Trace, don't eyeball

Eyeballed shapes drift from the concept and need many correction rounds; traced outlines matched on the first try.

1. Crop the part's box from the approved image and read coordinates: `trace_part.py grid <image> --box x,y,w,h --step 10 --scale 5 --out art/build/trace/<id>-grid.png`.
2. Split into flat zones to pick the part's color: `trace_part.py zones <image> --box … --k 6 --out art/build/trace/<id>-zones.png`.
3. Mask **one part** and trace it: `trace_part.py trace <image> --box … --mask zone:2 --k 6 --epsilon 1.2 --anchors "x1,y1:0,0;x2,y2:1,1" --out art/build/trace/<id>-<part>.json --debug art/build/trace/<id>-<part>-debug.png`. Mask forms: `zone:N`, `color:#hex[:tol]`, `hsv:h0-h1,s0-s1,v0-v1`, `alpha[:min]`, `dark[:max_luma]` (ink lines). `--grow` / `--shrink` close small gaps; `--all` keeps several pieces.
4. One part per mask: one hand, one eye, the hat. A mask that covers all exposed skin yields one merged outline that is useless for a rig.
5. Two anchor points map source pixels into rig units (e.g. shoulder = 0,0 and wrist = 1,0), so the part drops into the rig at any scale.
6. Paste the point list into the drawing code; draw smooth outlines with quadratic curves through segment midpoints, or fit Bézier curves at dev time (fit-curve, MIT) and thin dense lists (simplify-js, BSD-2-Clause) — both tiny, dev-time only.
7. For crisp curves of a whole silhouette, `--svg` runs the Potrace binary (GPL-2.0) on the same mask; only the resulting path data ships.

Start with the hardest case (a two-handed grip). Stylized hands read best as mittens with a hint of fingers; procedurally drawn individual fingers looked broken at game scale. Place the hand in the held item's coordinate frame; prefer grips with the back of the hand to the camera; review grips in every item pose at field size and close-up.

## 3. Tracing a whole painted scene into layers (living backgrounds)

For a painted backdrop that must move (parallax, drifting clouds, lit windows, sea), trace it into layered vector data instead of shipping a video loop. Pipeline that worked: ink mask (luminance below about 30) traced with Potrace as one crisp layer; dilate the ink a few px and inpaint before tracing flat colors with vtracer (stacked mode, spline, `path_precision=0`, traced at about 2/3 of the source width); cut layers by masks (sky as a code gradient with measured colors, clouds as the difference from a cloudless-sky model); store layers and animated features (window centers, screens, neon, water) as JSON in source-pixel coordinates; the renderer reads the JSON and animates. A busy night city came out as 8 layers, about 12k shapes, 0.75 MB gzipped, 87 ms to bake; keep a still image as fallback if the vector file has not loaded within about 2.5 s. Single-pass color tracing gave wobbly outlines; a luminance threshold of 46 let lit windows bleed into walls. Scene rules (clocks, pop-ins, edge-cut layers): `../game-locations/references/living-backgrounds.md`.

## 4. Tool licenses (dev-only)

As of Dec 2026 — verify live on each package page before installing; ask the user first (name, license, size, dev-only).

| Tool | License | Notes |
|---|---|---|
| Potrace (binary; npm `potrace` 2.1.x wrapper) | GPL-2.0 | Fine as a dev tool: only the curves ship, never the tool. The npm wrapper pulls about 10 MB of image libraries |
| vtracer (Python, 1.0) | MIT or Apache-2.0 | `vtracer.Config(...).convert_file(in, out)`; 1.0 has no `convert_image_to_svg_py` |
| fit-curve (npm 0.2) | MIT | Bézier fitting of point lists |
| simplify-js (npm 1.2) | BSD-2-Clause | Point thinning |
| imagetracerjs | public domain | Coarser curves |
| Pillow | MIT-CMU (HPND) | Used by this skill's scripts |

Install Python tools in an isolated virtual environment inside the project's tool folder, never into the shipped game.

## 5. Drawing kit, worked example, preview tool

Before more than one agent draws code art (or before you draw a whole family):
1. A shared drawing kit: palette tokens, outline helper, shading helper, rig runtime (parts, pivots, clips), a humanoid helper.
2. One fully worked example per asset type — hero with item and recolor, a common enemy, one structure, one map — at the quality bar. Agents copy its quality and conventions; without it each invents its own style.
3. A headless preview: the same drawing code renders in Node through one canvas factory (e.g. `@napi-rs/canvas` with a global `Path2D`), writing review sheets to `art/build/` — all views and clips, field sizes on light and dark ground, side by side with the concept, a lineup at true heights, bake time and texture memory. Reviewing code art by playing is slow; sheets let the user approve quickly.
4. A generator collects every art module's exports into one registry file, so no agent edits a shared index.

Field-size hash guard: hash every clip of every unit at field sizes (e.g. 110 / 72 / 36 px) into a baseline; fail and name the difference when a close-up edit changes what players actually see. Accept a new baseline only after the user approved the sheets.

## 6. Readability canon at the smallest size

Battle sprites are seen at about 36 px on phones: close-up detail turns into noise. Write into the art kit: one light direction (e.g. top-left); a clean contour in a darker shade of the local color, not black; one clean color mass per body part and one bright accent; allies in circles and rounded squares, enemies in rectangles and sharp triangles; detail tiers by on-screen height (< 60 px, up to about 180 px, close-up). Close-up passes share rigs, clips and recolor channels and must not change field sprites (hash guard); keep the close-up bake within +30 %.

## 7. Animation in code

No image-model walk cycles for a code-built game: generate one clean sheet per character (front 3/4 and back 3/4), animate cut-out parts (head, torso, arms, legs, item) in code, mirror for other directions. Idle bob, squash and stretch, hit flash and knockout are code. Before adopting a skeletal runtime or a WebGL renderer, check its license and revenue thresholds, measure whether the current renderer already meets the frame budget under worst load, and pilot it on one asset (one boss).

## 8. Motion and overlay rules

- **Fractional coordinates for slow motion.** Never round positions of parallax, sway or drift layers to whole pixels: at 1 px per 0.5–1.5 s a rounded layer stands, jumps, stands. Grep drawing helpers for `Math.round` and `| 0` on positions. Merge strips that move together into one canvas (strips at fractional offsets show seams). Idle motion keeps running regardless of input; input only adds to it. Check a 10–20 s clip, not a still. Not in pixel art: there positions snap to whole logical pixels (`../game-engine/references/architecture-contract.md` §2.4).
- **Overlays through the scene camera.** Lights, signs, vehicles and effects drawn over a scene go through the caller's camera transform, anchored to a hand-checked list of points in image coordinates. Screen-space overlays drifted up to about 17 px from the art under a cutscene zoom; randomly placed "lights" landed on water and changed every showing. Acceptance: render with identity and with the cutscene camera, every light sits on a window or lamp, two showings identical, anchors hold after 20 s of drift.
- **Path followers on painted tracks.** Sprite on the path axis with zero sideways offset; axis = midpoint of both traced edges; smooth curve with no kink above 5°; heading from two points on the curve. Where scale changes more than about 15 % over one sprite length (steep perspective), draw perspective-correct quads or drop vehicles from that path — no parameter fixed a 46 % change, and the user removed the vehicles.
- **One scene clock.** A living background shown on many screens runs on one clock outside the screens, started at a random phase from precomputed safe windows; 11 of 12 screens restarting at second zero made every cutscene show the same train in the same place.
- **Canvas blur.** No `ctx.filter` (inconsistent across engines; check current Safari support before relying on it): downscale by 2 per step with an overlapping 1-3-3-1 kernel from four offset draws, upscale by 2 per step with high-quality smoothing. Non-overlapping 2×2 averages quantized the image into 16 px blocks visible at device pixel ratio 2. Keep blur strength as one named constant; check soft effects zoomed 3–5× at DPR 2 in a GPU browser before showing — a fix checked without GPU or zoom cost an extra deploy round-trip.
- **Portable Canvas subset.** Paths, Path2D, gradients, clip, globalAlpha, common composite modes, roundRect, drawImage, transforms; `shadowBlur` only while baking; per frame only compose baked textures plus cheap vector effects.

## Example (fictional), Fog Watch

The lantern and the foghorn rotate toward targets and have three tiers, so they are code-drawn from the approved tower sheet: each tower's plinth, body and lens traced as separate parts (`--mask zone:N` per part), anchored plinth-center = (0,0) and lens-center = (0,-1). Maren and Pip on the field are code rigs at 36–110 px; their dialogue portraits are the approved paintings through `asset_crop.py portrait`. The harbor backdrop of night 1 is a raster with code-drawn lamp-post pads and fog on top, anchored in image coordinates.
