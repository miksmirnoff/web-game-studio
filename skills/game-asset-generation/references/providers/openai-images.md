# Provider adapter: OpenAI images (GPT Image) — direct API

General practice (not from the source project), except the Higgsfield prices noted.

**Official docs** (verified Dec 2026): https://developers.openai.com/api/docs/guides/image-generation and the prompting guide https://developers.openai.com/api/docs/guides/image-prompting.

GPT Image models are also reachable through Higgsfield (`references/providers/higgsfield.md`); use the direct API when the user already has an OpenAI account or needs features an aggregator does not expose (masks, markup edits, exact sizes). Syntax: `references/prompting/gpt-image.md`. Paths are relative to the skill's base directory. Facts come from OpenAI's public documentation.

## Setup and auth

- The user creates an API key in their OpenAI platform account and sets `export OPENAI_API_KEY=...`. Scripts read it from the environment; never print or store it. Header: `Authorization: Bearer $OPENAI_API_KEY`.
- Some organizations must verify before image models are available; if the first call says so, tell the user in one line.

## Live catalog and parameter schema

As of Dec 2026 (developers.openai.com/api/docs/guides/image-generation — verify live):
- Model ids: `gpt-image-2.6-sunburst` (detailed work, precise edits), `gpt-image-2.6-flare` (fast iteration), `gpt-image-2.5-sunburst`, `gpt-image-2.5-flare`; older `gpt-image-2`. List what the key can use: `curl -s https://api.openai.com/v1/models -H "Authorization: Bearer $OPENAI_API_KEY" | python3 -c 'import json,sys; print("\n".join(m["id"] for m in json.load(sys.stdin)["data"] if "image" in m["id"]))'`.
- Endpoints: `POST /v1/images/generations` (text → image), `POST /v1/images/edits` (multipart: `image[]` inputs, optional `mask` with alpha, or `markup`), or the Responses API image tool for multi-turn work.
- Parameters: `size` (`1024x1024`, `1536x1024`, `1024x1536`, or custom `WxH` on 2.5/2.6: edges multiples of 16, ratio 1:3–3:1, edge ≤ 3840, 655,360–8,294,400 pixels; above 2560×1440 experimental on 2.5); `quality` `low|medium|high|xhigh|max|auto`; `background` `transparent|opaque|auto` (transparent needs `output_format` `png` or `webp`); `output_format` `png|jpeg|webp`; `output_compression` 0–100 (jpeg/webp); `moderation` `auto|low`; `n`; 2.6 adds `complexity` `low|medium|high` (default `high` when omitted; high may change more than asked; use low for pinpoint edits), GIF output (2–16 frames) and SVG output (from generations, or from edits, which need raster input images).
- Inputs for edits: png/webp/jpg under 50 MB each; the first image is the one edited, the rest are references (up to 16 per an earlier doc snapshot — check).

## Real price

Billing is per token (as of Dec 2026: GPT-Image-2.6 image output $30 per million tokens; token use varies by size and quality). The response's `usage` object reports tokens: cost = tokens × the price on the pricing page, recorded with source `response`. Cross-check the first runs against the organization's usage page (it lags). Through Higgsfield the same models cost about 2 credits (2k, quality high) and 3.25 (4K 16:9) for Sunburst, 2.25 / 3.5 for Flare (as of Dec 2026).

## Limits

- Complex prompts can take up to ~2 minutes; set a long timeout.
- Recurring characters and brand elements may drift between generations: pass the approved sheet as a reference every time.
- Text rendering is the family's strength, but game assets carry no baked text (code draws it).
- Rate limits depend on the account tier; read the `x-ratelimit-*` headers.

## Refusals and errors

| Response | Do |
|---|---|
| 400 with a content-policy / moderation error | Refusal. `references/prompt-craft.md` §7. Log `--status refused`. (`moderation: low` exists; changing it is the user's decision, not a workaround) |
| 400 invalid size / format | Fix the parameters from the list above |
| 401 / 403 | Key or organization verification problem — stop |
| 429 | Rate limit or quota — stop; report |
| 5xx | Count as a failure; two in a row → stop |

## Download

The response carries base64 image data (`b64_json`); decode to `art/<class>/<id>/raw/<name>.png`. Check the alpha channel when you asked for transparency ("a drawn checkerboard is not transparency").

## Day-one live probe checklist

- [ ] Key set by the user; model list includes the planned model
- [ ] ⛔ GATE-SPEND for one image at the planned size and quality
- [ ] `usage` tokens recorded; cost computed from the pricing page and dated
- [ ] Transparency, size and ratio checked on the file
- [ ] One edit with the approved image as input works (if edits are planned)
