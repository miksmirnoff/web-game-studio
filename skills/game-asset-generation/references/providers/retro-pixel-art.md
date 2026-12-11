# Provider adapter: pixel art (Retro Diffusion and pixel workflows)

General practice (not from the source project). Facts below are from the provider's API guide and examples, verified Dec 2026 — prices and styles drift; verify live.

**Official docs:** user and API guides https://www.retrodiffusion.ai/app/guide and https://www.retrodiffusion.ai/app/guide/api; examples https://github.com/Retro-Diffusion/api-examples. Prompt syntax: `references/prompting/pixel-art.md`.

General image models paint "fake pixel art": soft edges, inconsistent pixel size, hundreds of colors. For a pixel-art game use a pixel-native model or a strict post-process, and decide the grid (e.g. 16 or 32 px tiles) and palette size in the art bible first. Paths are relative to the skill's base directory.

## Retro Diffusion

- **Auth:** API key (starts with `rdpk-`) from the Retro Diffusion account; header `X-RD-Token: $RD_API_KEY`. The user sets it; never print it. An MCP connector also exists for chat apps.
- **Call:** `POST https://api.retrodiffusion.ai/v2/inferences` (v1 still answers) with JSON `{"prompt": "...", "width": 64, "height": 64, "num_images": 1, "prompt_style": "<style id>"}`; poll `GET /v2/inferences/tasks/<task_id>` — log that id first. Send a unique `Idempotency-Key` header on paid calls so a retried request is not charged twice. Options: `remove_bg`, `tile_x`/`tile_y` (not on RD Lite and RD Core styles; for seamless 16–32 px tiles use `rd_craft__texture`), `input_palette`, `seed`, `reference_images` (up to 9 on Core and Pro, 1 on Lite), `input_image` + `strength`.
- **Catalog:** `GET /v2/styles/selector` lists style ids by family (`rd_lite__*`, `rd_core__*`, `rd_pro__*`, `rd_plus__*`, `rd_fast__*`, animation and tile styles) with their size limits.
- **Price (Dec 2026, API guide):** RD Lite $0.05 per image at any size, RD Core $0.10, RD Pro $0.18; RD Plus $0.06 and RD Fast $0.03 are not in the current docs — verify; animations and tilesets more. `"check_cost": true` returns the price without generating (free) — use it to fill the GATE-SPEND line; failed generations are refunded. The account balance before and after the probe is still the real charge.
- **Sizes:** 12–512 px overall, narrower per style; output is already on a pixel grid.

## Pixel workflow with any model

1. Generate at a multiple of the target grid with a prompt that states the grid and palette ("crisp hard-edged pixels on a 32-pixel grid, flat color clusters, a 16-color palette, no anti-aliasing"). See `references/prompt-craft.md` (Other genres).
2. Downscale with **nearest-neighbor** to the exact sprite size.
3. Lock the palette with `python3 <skill-base>/../game-build/scripts/asset_crop.py --root . trim --pixel --palette design/palette.json …` (nearest-neighbor, whole-number scales, dithering off).
4. Clean up by hand or in a pixel editor (Aseprite, LibreSprite, Pixelorama) for key sprites; note "hand-cleaned" in the log note.
5. Scale in the game by whole multiples only, with smoothing off (`image-rendering: pixelated`, `imageSmoothingEnabled = false`).
Never use smoothing upscalers on pixel art.

## Sprite sheets and animation

Pixel-native models with a spritesheet style can draw short walk or idle cycles; frame-to-frame consistency is the weak point. Generate a few key frames, then animate by hand or in code (tweening, palette swaps). Only after the engine and the animation method are locked (the Core Lock; the source project discarded ten finished hero poses when the animation method changed).

## Errors

Insufficient balance → stop, one line to the user. Validation errors → size or style id not allowed for that tier; check the style list. Two failures in a row → stop.

## Day-one live probe checklist

- [ ] Key or connector set up; balance read
- [ ] Style list read; 2–3 candidate styles chosen with `game-art-direction`
- [ ] ⛔ GATE-SPEND for one image per candidate style at the real sprite size
- [ ] Shown at 1× and at the game's integer scale on a contact sheet (`scripts/contact_sheet.py strip --pixel`)
- [ ] Balance delta recorded; palette fit checked
