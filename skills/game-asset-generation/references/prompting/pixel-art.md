# Prompt syntax: pixel art (Retro Diffusion and pixel-native models)

General practice (not from the source project; its game was not pixel art). Lint family: `pixel`. Provider setup, prices and the post-process workflow for general models: `references/providers/retro-pixel-art.md`. Universal rules: `references/prompt-craft.md`. Paths are relative to the skill's base directory.

**Official docs** (verified Dec 2026): Retro Diffusion user and API guides — https://www.retrodiffusion.ai/app/guide and https://www.retrodiffusion.ai/app/guide/api; API examples — https://github.com/Retro-Diffusion/api-examples.

## Skeleton of a good prompt

**Describe the subject only** — what it is, its colors and materials, its pose or state, what it holds. The `prompt_style` id (e.g. `rd_core__platformer`, `rd_lite__topdown`, `rd_core__isometric`) carries the pixel look, the perspective and the outline treatment, and the width and height set the grid. Pick the style to match the camera locked in the art bible.

`<subject>, <2–4 visual traits: colors, clothing or material>, <pose or state>, <one prop or detail>`

## Limits (as of Dec 2026 — verify live)

- Length: short. The linter aims for 3–40 words and warns when style words appear ("pixel art", "16-bit", "sprite"): the style id already says it.
- Size: `width` and `height` 12–512 px overall, narrower per style (some 64–512 or 128–512; most RD Pro styles up to 256; `ui_panel` 256 only). Read `GET /v2/styles/selector` for the live list.
- References: up to 9 `reference_images` on RD Core and RD Pro, 1 on RD Lite; `input_image` with `strength` (0–1, default 0.75) for image-to-image.
- Options instead of prompt words: `remove_bg` (transparent output), `tile_x`/`tile_y` (seamless tiling — not available on RD Lite and RD Core styles), `input_palette` (lock to the project palette), `seed`, `check_cost: true` (free price check).
- Seamless 16–32 px terrain and wall tiles: the `rd_craft__texture` style (truly seamless tiles; `rd_craft__item` makes square transparent item icons).

## What the model ignores or misreads

- The `negative` field exists in the schema but no current model uses it: write what you want.
- `bypass_prompt_expansion` lowers quality unless the prompt already uses the style's caption format — leave it off.
- Long scene descriptions on small sprites: at 32–64 px only silhouette, 2–3 colors and one prop survive.

## How references work

- Use the approved sprite or style sheet as a reference image so a family of sprites shares outline, palette and shading; on RD Lite only one fits — use RD Core for families.
- Animation styles (e.g. walking cycles) need an input image of the approved still.
- With general image models (Nano Banana, GPT Image), use their family file instead and state the grid and palette in words ("crisp hard-edged pixels on a 32-pixel grid, a 16-color palette"), then downscale with nearest-neighbor. Lock the palette with `python3 <skill-base>/../game-build/scripts/asset_crop.py --root . trim --pixel --palette design/palette.json …` (nearest-neighbor, whole-number scales, dithering off).

## Checklist

- [ ] Style id chosen to match the locked camera; size inside the style's range
- [ ] Subject only, no style words; colors and one prop named
- [ ] Palette locked (`input_palette` or a post-process); `remove_bg` for sprites
- [ ] Shown at 1× and at the game's integer scale (`scripts/contact_sheet.py strip --pixel`, nearest-neighbor at whole factors)
- [ ] `prompt_lint.py <file> --family pixel` passes

## Example (fictional — never copy into the user's documents)

A 64×64 sprite with `prompt_style: rd_core__platformer`, `remove_bg: true`.

```example family=pixel
a lighthouse keeper in a teal rain coat and navy watch cap, holding a small glowing brass hand lamp, standing ready
```

A chain step from that approved still (`kind=action`): the same style id and size, the approved sprite under `## Parameters` as `reference_images` (or as `input_image` with `strength` about 0.6), and only the new pose in the prompt. Consistency comes from the reference, so the linter skips the keep, redesign and era checks for this family.

```example family=pixel kind=action
the same lighthouse keeper raising the glowing brass hand lamp high above her head, side view, coat flapping
```
