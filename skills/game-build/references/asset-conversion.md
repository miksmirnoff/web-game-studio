# Converting approved art into game files

Open in step 5. Ids and paths in the examples come from the fictional Fog Watch game — never copy them into the user's project. Scripts: `scripts/asset_crop.py` (this skill), `scripts/trace_part.py` (this skill), `../game-items/scripts/icon_split.py` (owned by `game-items`), `../game-asset-generation/scripts/contact_sheet.py` (owned by `game-asset-generation`). Run everything from the game project root with `--root .`; every subcommand has `--help`.

## 0. Ground rules

- **Start from the approved original.** Every conversion reads `art/<class>/<id>/approved/<file>`, never a derived cut-out or a downscaled copy — one character's hair bun was already cut in a derived cut-out, so the crop could not be fixed from it. `asset_crop.py` warns when a source is not under `approved/`.
- **Scripts, not hand edits.** Image models cannot deliver consistent scale, transparency or recolor masks; scripted post-processing is free and repeats exactly when an image is regenerated. A converter is idempotent: rerun it after every replacement.
- **Lossless masters.** Keep the approved PNG; write WebP or other compressed copies by script. Re-encoding a compressed copy degrades the source for later edits or tracing.
- **Intermediates outside the shipped folder.** `art/build/…` for cut-outs, traces, reports; only final files go under the registry's `base` (e.g. `game/public/assets/`).
- **Show it.** Every conversion ends with a sheet the user sees: contact sheet, before / after / concept, real-size strip.

## 1. Cut-outs from a flat light backdrop

```sh
python3 <skill-base>/scripts/asset_crop.py --root . cutout 'art/characters/*/approved/stand-v*.png' \
  --out art/build/cut --trim --height 720 --format webp --report art/build/cut.json
```

- Background = light, colorless pixels connected to the image border (a flood from the edges). A plain color key removes white shoes, eyes and highlights; the flood stops at the outline.
- Enclosed gaps (between arm and body) are removed only when they match the backdrop within `--hole-tol` and are at least `--hole-area` pixels (default 2,500; 10,000 for icons with big light bevels; `0` keeps all holes). The usual failure is the gap under an arm — check it on the sheet.
- The soft floor shadow and the light fringe go with the background; the edge fades by distance to the backdrop color (`--soft`). Inspect edges at 4× on a dark ground for a white fringe.
- Tune: `--light-min` (darker backdrops), `--chroma-max` (tinted backdrops). Semi-transparent parts (wings, glows) need alpha from luminance — cut them separately and composite in code.
- In the source project every enemy and boss figure was cut this way with zero paid calls and exported at 720 px display height.
- In cards, contain the image inside an overflow-hidden frame (`position: absolute; inset: 0; object-fit: cover`) or it overflows the title.

Sheets packed with several figures: cut along empty gaps by connected components (`icon_split.py split` from `game-items` does exactly this with count and hash guards).

## 2. Frames of one view: shared crop and feet anchor

```sh
python3 <skill-base>/scripts/asset_crop.py --root . trim art/build/cut/maren-idle.png art/build/cut/maren-walk1.png \
  art/build/cut/maren-walk2.png --out game/public/assets/sprites/maren --height 110 --format webp \
  --manifest game/public/assets/sprites/maren.json
```

- One union crop rectangle for all frames of a view, one feet anchor taken from the first (idle) frame, one scale to the target height. Per-frame crops made a character jitter on every frame switch.
- The manifest `{file, w, h, ax, ay}` gives the draw offset: draw at `(x - ax, y - ay)` so feet stay on the baseline.
- Target heights come from asset plan §1 (real size per viewport). Example (fictional): Maren is about 100 px tall at 1080p and about 36 px on an 844×390 phone; export at the largest on-screen size × device pixel ratio 2.

## 3. Mirroring and recolor

- Mirror only symmetric designs: paired details symmetric, single details centered. Draw asymmetric marks (letters, emblems, logos) in code after mirroring. Never mirror a character whose design is asymmetric — the user will notice the reversed emblem.
- Recolor zones (main / secondary / accent) are planned on the design sheet and tested as masks on the first character before the others are designed. Anything the player customizes is rendered by code, rigs or masks, never baked into one painted image.

## 4. Avatars: per-image crops

Why: one crop template for all characters clipped 8 of 14 round avatars (hair, buns, antennas); the fix came late and touched 18 files.

```sh
# 1. prove the old fixed template's failures (optional, for the report)
python3 <skill-base>/scripts/asset_crop.py --root . check 'art/characters/*/approved/portrait-v*.png' --cutout \
  --template 0.25,0.05,0.5,0.4 --frame circle
# 2. per-image crops + contact sheet
python3 <skill-base>/scripts/asset_crop.py --root . avatar 'art/characters/*/approved/portrait-v*.png' --cutout \
  --frame circle --margin 0.03 --size 256 --format webp --out game/public/assets/avatars \
  --report art/build/avatars.json --sheet art/review/avatars-sheet.png --sheet-sizes 48,96
```

- The head region is found automatically (the narrowest row between the head and the shoulders); antennas, buns and hats above the neck stay inside. When the report says `whole (...)`, pass `--head top:0.3` or a box per image (`--boxes boxes.json`, `{file: [x, y, w, h]}` read from `trace_part.py grid`).
- The frame is the smallest circle (or square) around the head pixels with `margin × diameter` clearance on every side; the output is square at `--size` (2× the largest CSS size).
- "head touches the source edge" means the approved file itself is cut: ask for the original or a regeneration; do not ship it.
- Slot inventory and crop rule per slot: `design/items/ui-slots.md` (`game-items`). Where a character breaks the ring on purpose (hair, hats), draw ring highlights beneath the portrait layer.
- Show the sheet at phone and laptop size; review composited avatars as 3–4× zoomed crops.

## 5. Dialogue portraits: one face template

Portraits generated or cropped separately jump in size between speakers. Normalize all of them to one template and apply the same transform to their animation frames.

1. Read landmarks on a grid: `python3 <skill-base>/scripts/trace_part.py --root . grid art/characters/maren/approved/portrait-v2.png --box 200,150,400,400 --step 10 --scale 3 --out art/build/trace/maren-face-grid.png` — note eye line y, chin y, face left and right x at about 1 % precision (a coarse grid once misread the eye line at 42 % instead of 35 %, and open eyes showed through closed lids).
2. Write `art/build/landmarks.json` (`templates/landmarks.example.json`).
3. `python3 <skill-base>/scripts/asset_crop.py --root . portrait --landmarks art/build/landmarks.json --out game/public/assets/portraits --format webp --report art/build/portraits.json`
4. Template used in the source project: 768 px square, eyes at 0.49 of the height, eye-to-chin 0.165, face width 0.32, scale by the geometric mean of the height and width fits. The script warns when hair is pushed above the frame and when a source is upscaled.
5. Blink and talk: `game-characters` generates single-change edits (eyes closed, mouth open). Composite only the changed band over the neutral portrait with a feathered mask so everything else stays pixel-identical; code drives timing — blink every 2.5–6 s for about 120 ms, mouth toggles every 120–160 ms while a line types; skip blinks for hidden eyes. Check each frame overlaid on the neutral one at 100 %, and flicker-test the cycle before integration. GIFs are for approval previews only (a full-screen GIF weighed 20–60 MB).
6. Cutscenes: about five neutral portraits plus a few backgrounds covered all dialogue in the source project; fully illustrate only 2–4 key scenes (intro, win, loss, ending). Animate portraits in code (slide in, breathe, blink, bounce on speech).

## 6. Icons

`game-items` cuts icon sheets with `icon_split.py` and keeps parameters in `split.json`. The build exports each icon at 2× its largest CSS size (a 48 px slot → 96 px), registers it, and gives it a code glyph fallback. HUD slots ≤ ~24 px are code glyphs by default; cards ≥ ~64 px show concept art; ask in between with a screenshot. Pixel-art games: native size or integer multiples, nearest-neighbor scaling (`--pixel`, §8).

## 7. Atlases and sprite sheets (general practice, not from the source project)

- Pack after trimming, so the packer's trim data matches yours; keep 2 px padding and 1 px edge extrusion against bleeding under filtering; one atlas per screen or level group so a level loads only what it uses.
- Tools: the engine's own packer (Phaser, PixiJS and Godot read common JSON atlas formats), TexturePacker (commercial), free-tex-packer (open source). Check the license and ask before installing (dev-only).
- WebGL2 and modern browsers do not need power-of-two textures, but mipmapping and some compressed formats still prefer them; keep atlas sides ≤ 4096 px for older phones (verify against the engine's docs).
- Frame-by-frame animation from image models drifts between frames and goes stale when an outfit changes (ten early field poses became obsolete with one costume change). Prefer cut-out parts animated in code or a skeletal rig; use generated frames only as key-pose references.

## 8. Size classes and formats

Set target pixel sizes per class from the largest on-screen size, then convert. Used in the source project: portraits 768 px; full figures about 1,800 px tall; backgrounds 2,560 px wide; loops 1920×1080. Generated art arrives at 2k–4k: never ship it raw.

- Images: WebP (lossy for paintings, quality 80–90; lossless for flat art with hard edges); AVIF where the engine supports a fallback (general practice).
- **Pixel art** (the art bible says so): every `asset_crop.py` call gets `--pixel` — nearest-neighbor, whole-number scale factors only (a requested size is rounded down to a whole multiple or divisor and the factor is printed), alpha thresholded with no soft edge, lossless PNG or lossless WebP, palette kept (a P-mode PNG stays P-mode). Without it, LANCZOS and lossy WebP turned a two-color 16×16 test sprite into hundreds of colors. `--resample nearest` alone switches only the filter. Generated "pixel" sprites carry noise and off-palette colors: add `--palette design/palette.json` (or a palette PNG) to quantize them to the project palette with dithering off; the line per file reports `colors N/M` and a WARN when a source color is far from every palette color (regenerate rather than ship it). In the game: the runtime rule in `../game-engine/references/architecture-contract.md` §2.4 (integer scaling, smoothing off).
- Video: WebM with an MP4 (H.264) fallback, a still poster image and a still fallback if the video fails to load.
- Report `dist/` weight before → after with `asset_manifest.py weight` (see `registry-and-weight.md`).

## 9. Video only where it earns its weight

AI video loops in menus were called out by the user as AI-looking and removed a week after they shipped; five 1080p loops weighed 6.2 MB MP4 + 4.1 MB WebM, loaded late on slow connections and could not react to story events. Default: prefer code scenes or traced layered scenes for living backgrounds (`../game-locations/references/living-backgrounds.md`); keep video for a prototype or a static-camera ambience the asset plan explicitly approves, with its weight on the checkpoint. When the user removes video, remove it everywhere (skill step 7).

## 10. Logos and text

Brand marks, letters and numbers are composited from the real vector or PNG files in code, never drawn by an image model (models distort them). Asymmetric marks go on after mirroring.

## 11. When converted art does not match the approved look

Before any paid regeneration: render the same moment and show 2–3 post-processing variants side by side (outline as a tinted multiply of the local color at 0.40–0.56 strength instead of near-black lines, small strokes removed, glow strength as one number), each labeled with what it does and what it cannot show. If the implementation then differs from the chosen variant, list each difference (implemented as shown / differently / not done, with before/after frames) and ask before shipping. In the source project the shipped look silently differed from the chosen probe and the list came only after deploy.
