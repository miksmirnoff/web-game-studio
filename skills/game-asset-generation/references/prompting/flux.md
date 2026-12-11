# Prompt syntax: FLUX (Black Forest Labs)

General practice (not from the source project). Reached through fal, Replicate, Higgsfield, BFL's own API or locally (`local-comfyui.md`). Lint family: `flux`. Universal rules: `references/prompt-craft.md`. Paths are relative to the skill's base directory.

**Official docs** (verified Dec 2026): FLUX.2 prompting guide — https://docs.bfl.ai/guides/prompting_guide_flux2. FLUX 3 and 3.1 (as of Dec 2026 — verify live): endpoint `/v1/flux-3-image`, header `x-key`, no `seed` parameter, 2–10 reference images — https://docs.bfl.ai/flux_3/flux3_image_generate; the prompting rules below still apply.

## Skeleton of a good prompt

**Subject + Action + Style + Context**, most important first: main subject, key action, critical style, essential context, then secondary details. Earlier words weigh more. Structured JSON prompts (fields such as `scene`, `subjects`, `style`, `color_palette`, `lighting`, `composition`, `camera`) work as well as prose and suit production series: one JSON template per asset type, only the subject fields change.

## Limits (as of Dec 2026 — verify live)

- Length (BFL's bands, enforced by the linter as warnings): 10–30 words for quick concepts, **30–80 for most work**, 80+ only for complex scenes; the linter fails below 10 and above 200. Much shorter than the Gemini family: use a compact canon block agreed with `game-art-direction` and keep it identical across the series.
- Aspect ratio and size are parameters (`width`/`height` or `aspect_ratio` on the host), not prompt words: write them under `## Parameters`.
- References ([pro] API): input plus output ≤ 9 MP; up to 8 references at 1 MP output, 7 at 2 MP. Other variants differ — read the host's schema.

## What the model ignores or misreads

- **Negative prompts are not supported**: "no blur" invites blur. Write "sharp focus throughout", "text-free", "solid #F4F4F4 background".
- A bare hex code is applied loosely: signal it with a keyword ("color #2F7F86") and tie it to one object.
- Text is drawn when quoted with placement and style — game assets carry no baked text.

## How references work

- State each image's role: "Maren from image 1, the metal finish from image 2, the harbor background from image 3".
- Edits (Kontext style): one change per instruction plus what stays — "Change the scarf color to cream (color #EDE6D6) while keeping the face, pose, proportions and all other colors exactly the same." Removals: "Remove the crate, replace it with plain cobblestones, keep everything else unchanged."

## Checklist

- [ ] Subject first; 30–80 words (or a JSON template)
- [ ] Wanted states only; no negatives
- [ ] Hex tied to objects with "color #…"
- [ ] Size or aspect under `## Parameters`
- [ ] References within the variant's limit, roles stated; one change per edit with explicit keeps
- [ ] `prompt_lint.py <file> --family flux --kind <kind>` passes

## Example (fictional — never copy into the user's documents)

A fog creature for the plugin's fictional example game (59 words; size set as a parameter).

```example family=flux kind=generate
A small fog creature for a 2D browser tower-defense game: a round, soft-edged body of cold blue-gray mist (color #7C8DA6) with two glowing pale-cyan eyes and short wispy arms, drifting forward. Cozy-spooky cartoon style, clean dark outlines, soft painted shading. Full body, 3/4 view facing lower right, centered on a solid light-gray background (color #F4F4F4), text-free, sharp focus throughout.
```

Edit example:

```example family=flux kind=edit
Change the scarf color to cream (color #EDE6D6) while keeping the face, pose, proportions and all other colors exactly the same.
```
