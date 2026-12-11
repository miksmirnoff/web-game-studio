# Model comparison — <asset class(es)>

> Saved as `art/style-frames/model-comparison.md`. Decision: D-<nnn> · Spend approved: GATE-SPEND «<user's words>»

## Content tested

- Asset 1: <main hero turnaround sheet, empty hands, plain light backdrop>
- Asset 2: <one object sheet or one background slice>
- Draft bible version: v<N> (direction, era line, palette)

## Prompts (each in the model's own documented syntax)

| Model (id from the job record) | Adapter used | Prompt file asset 1 | Prompt file asset 2 | Lint |
|---|---|---|---|---|
| <model A> | `../game-asset-generation/references/providers/<file>.md` | `art/style-frames/prompts/probe-hero-A-v1.md` | `…` | PASS |
| <model B> | | | | |

## Results

Boards: `art/style-frames/probe/<asset>-board.png` (real size 100 / 36 px) · crops: `art/style-frames/probe/crops/`

| Criterion | Model A | Model B | Model C |
|---|---|---|---|
| Identity holds across views | ✓ / ~ / ✗ | | |
| Style match to the direction | | | |
| Camera and aspect obeyed | | | |
| Detail quality at 100 % | | | |
| Empty hands, no extra props | | | |
| No text, letters, logos | | | |
| Clean backdrop or real alpha | | | |
| Readable at real size | | | |
| Objects: silhouette, gadget-not-weapon, glow | | | |
| Measured unit price (balance delta) | | | |
| Time per job | | | |

## Recommendation

<One model per asset class, one reason each. Example: "Model A for characters: identity held in all four views and the faces stayed readable at 36 px; Model B for backgrounds: cleaner at 100 % and cheaper per 4k image.">

## The user's pick

| Asset class | Model | The user's words |
|---|---|---|
| <characters> | <…> | «…» |
