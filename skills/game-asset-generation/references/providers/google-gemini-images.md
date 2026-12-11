# Provider adapter: Google Gemini image models (Nano Banana family) — direct API

**Official docs** (verified Dec 2026): https://aistudio.google.com/docs/image-generation (the old `ai.google.dev/gemini-api/docs/image-generation` redirects there).

The source project used Nano Banana Pro through Higgsfield for nearly all concept art (`references/providers/higgsfield.md`). Use the direct API when the user has a Google AI Studio or Vertex AI account. Syntax: `references/prompting/nano-banana-gemini.md`. Paths are relative to the skill's base directory.

## Setup and auth

- AI Studio: the user creates an API key and sets `export GEMINI_API_KEY=...` (header `x-goog-api-key`). Vertex AI uses Google Cloud auth (`gcloud auth application-default login`, run by the user) and a project with billing.
- Never print or store keys.

## Live catalog and parameter schema

As of Dec 2026 (verified on the page above — re-check live):

| Model id | Name | Notes |
|---|---|---|
| `gemini-nano-banana-3` | Nano Banana 3 | newest; transparency, layer decomposition, segmentation, up to 8K |
| `gemini-nano-banana-2.1` | Nano Banana 2.1 | 1K/2K/4K; extra ratios 1:4, 4:1, 1:8, 8:1 |
| `gemini-3-pro-image` | Nano Banana Pro | premium, "thinking"; complex scenes and multi-reference work |
| `gemini-3.1-flash-image` | Nano Banana 2 | previous generation |
| `gemini-3.1-flash-lite-image` | Nano Banana 2 Lite | cheapest drafts; not for multi-reference or multi-turn edits |
| `gemini-2.5-flash-image` | Nano Banana | legacy |

- List models: `curl -s "https://generativelanguage.googleapis.com/v1beta/models" -H "x-goog-api-key: $GEMINI_API_KEY"`.
- Request shape: the current docs show an Interactions endpoint (`POST https://generativelanguage.googleapis.com/v1beta/interactions`, with an `Api-Revision` header) with `response_format: {"type": "image", "aspect_ratio": "16:9", "image_size": "2K"}`; earlier docs used `models/<id>:generateContent` with `generationConfig.imageConfig {aspectRatio, imageSize}`. Use whichever the live docs show for the chosen model. `image_size` uses an uppercase K (`1K`, `2K`, `4K`).
- References (docs, as of Dec 2026 — verify live): Nano Banana 3, 2.1 and 2 take up to 10 object images and up to 4 character images; Nano Banana Pro takes 6 object, 5 character and 3 style images ("5 images with high fidelity"); up to 14 inputs in all.
- Nano Banana 3 only: 4K and 8K are upscales of a native 1K or 2K image; native `background: transparent` (PNG output only); thinking levels `minimal`, `medium`, `high`; `temperature` and `top_p` are deprecated.
- Aspect ratios: 1:1, 3:2, 2:3, 3:4, 4:3, 4:5, 5:4, 9:16, 16:9, 21:9 (plus the long ratios on newer models). The default is the input image's ratio or 1:1 — always set it.

## Real price

Billed per output token, which depends on model and resolution (docs, Dec 2026 — verify live):

| Model | 1K | 2K | 4K | 8K |
|---|---|---|---|---|
| Nano Banana 3 | 1,120 | 1,680 | 3,780 | 11,340 |
| Nano Banana 2 and 2.1 | 1,120 | 1,680 | 2,520 | — |
| Nano Banana Pro | 1,120 | 1,120 | 2,000 | — |
| Nano Banana (2.5 Flash) | 1,290 (one size) | — | — | — |

Each input image adds about 1,120 tokens. The response's `usageMetadata` gives token counts; cost = tokens × the price on the pricing page (source `response`), cross-checked with the Cloud billing report. Through Higgsfield: Nano Banana Pro ≈ 2 credits at 2k, ≈ 4 at 4k (as of Dec 2026).

## Limits and behavior

- Every image carries an invisible SynthID watermark (documented).
- The model may return fewer images than asked; characters can drift between edits — pass approved images as references every time.
- For transparent assets on models that support it, avoid "checkerboard" or "white background" in the prompt (edge artifacts).
- Hard cases measured in the source project (Nano Banana Pro): crossed-leg step in 3/4 view, left vs right leg, two-handed grip seen from behind, recoil from behind (silhouette change ~2.4 %), "moment of firing" adds painted flashes, mirrored frames, elevated camera ignored on multi-view sheets, an extra row of copies on single-row sheets (ask for a 2×2 grid).

## Refusals and errors

| Response | Do |
|---|---|
| Blocked by safety (finish reason such as `SAFETY` / `IMAGE_SAFETY`, or no image part) | Refusal; `references/prompt-craft.md` §7; log `--status refused` |
| 400 invalid argument | Wrong field name or value for this model/endpoint; check the live docs |
| 403 / 401 | Key, project or billing problem — stop |
| 429 `RESOURCE_EXHAUSTED` | Quota or rate — stop and report |
| 5xx | Failure; two in a row → stop |

## Download

Image parts come back as base64 inline data; decode to `art/<class>/<id>/raw/`. Ignore intermediate "thought" images if the response includes them.

## Day-one live probe checklist

- [ ] Key or Vertex auth set up by the user; model list shows the planned id
- [ ] ⛔ GATE-SPEND for one 2K image with one reference
- [ ] Aspect ratio and size of the file match the request
- [ ] Token usage recorded; price per image computed and dated
- [ ] One edit ("change only …; keep everything else exactly the same") on the approved image works
