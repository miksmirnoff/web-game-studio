# Prompt syntax: local models in ComfyUI (FLUX and SD/SDXL basics)

General practice (not from the source project). Lint families: `flux` for FLUX checkpoints, `sdxl` for Stable Diffusion / SDXL checkpoints. Server setup, the run recipe and costs: `references/providers/local-comfyui.md`. Paths are relative to the skill's base directory.

**Official docs** (verified Dec 2026): ComfyUI docs — https://docs.comfy.org/; text-to-image basics — https://docs.comfy.org/tutorials/basic/text-to-image; FLUX tutorials — https://docs.comfy.org/tutorials/flux/flux-1-text-to-image and https://docs.comfy.org/tutorials/flux/flux-2-dev; server routes — https://docs.comfy.org/development/comfyui-server/comms_routes. Each checkpoint or LoRA also has its own model card (license, trigger words, recommended settings): read it before the first run.

## Where the prompt lives

The prompt is a field in the workflow, not a separate request: the positive text goes into the `CLIP Text Encode` node (FLUX workflows: the text-encode node of that model family), negatives into a second encode node wired to the sampler's negative input (SD/SDXL only). Record which node ids hold the positive prompt, negative prompt, seed, size and reference image in `art/workflows/<name>.md` next to the API-format JSON.

## FLUX checkpoints

Use `flux.md` unchanged: subject first, 30–80 words, no negatives (FLUX has no negative input), hex tied to objects. Size is the latent's width and height (start at 1024 × 1024 or the asset's ratio at about 1 MP).

## SD / SDXL checkpoints — skeleton

`<subject and action>, <key traits and materials>, <setting or plain background>, <composition>, <style words from the model card>`

- Short, concrete phrases separated by commas or short sentences; the text encoder reads about 75 tokens per chunk and later chunks weigh less — the linter aims for 10–60 words and warns above 75.
- Negatives belong in the **negative prompt node**, short: "blurry, extra fingers, text, watermark" (the linter fails a "NOT:" line in the positive prompt).
- Emphasis syntax `(word:1.2)` raises a term's weight; keep weights between 0.8 and 1.4.
- LoRA trigger words from the model card go at the start of the positive prompt.
- SDXL base size is 1024 × 1024 (or ratios near 1 MP); SD 1.5 512 × 512. Off-size latents duplicate subjects.

## What local models ignore or misread

- Long prose (chunks past the first lose weight); exact counts; text in the image.
- A style learned by a LoRA overrides prompt style words — test the LoRA's strength (0.6–1.0) on the model-comparison probe.

## How references work

- Image references need extra nodes (image-to-image with a denoise strength, IP-Adapter or ControlNet); none of them follows "Image 1 is …" sentences. Note the node and its strength in the workflow notes.
- Consistency across a series comes from the same checkpoint, LoRA, seed policy and the canon block text, plus a reference node — test them in the model-comparison probe (`game-art-direction`).

## Checklist

- [ ] Model card read: license, trigger words, recommended sampler and size
- [ ] Positive prompt in the right node; negatives (SD/SDXL only) in the negative node
- [ ] Size at the model's native resolution; seed recorded
- [ ] `prompt_lint.py <file> --family sdxl` (or `--family flux`) passes

## Example (fictional — never copy into the user's documents)

Positive prompt for an SDXL checkpoint; the negative node holds "blurry, text, watermark, extra limbs".

```example family=sdxl
a small round fog creature made of soft blue-gray mist, two glowing pale-cyan eyes, short wispy arms, drifting forward, full body, centered on a plain light-gray background, cozy cartoon illustration, clean dark outlines, soft painted shading
```
