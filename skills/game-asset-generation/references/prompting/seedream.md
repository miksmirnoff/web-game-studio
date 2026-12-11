# Prompt syntax: Seedream (ByteDance)

General practice (not from the source project): Seedream was in one three-model comparison there but not chosen, so these rules come from the vendor's guide and host pages. Lint family: `seedream`. Universal rules: `references/prompt-craft.md`. Paths are relative to the skill's base directory.

**Official docs** (verified Dec 2026): Seedream 4.0–4.5 prompt guide — https://docs.byteplus.com/en/docs/ModelArk/seedream-4-0-5-0-prompt-guide (the page renders client-side; the Markdown copy is https://docs.byteplus.com/docs/en/modelark/seedream-4-0-5-0-prompt-guide.md). API reference (parameters, limits, defaults) — https://docs.byteplus.com/docs/en/modelark/image-generation-api.md. Model names and newer versions appear first on hosts such as fal and Higgsfield — read `model get` for the exact id. Versions as of Dec 2026: 5.5, 5.0 pro and 5.0 flash take up to 10 references; 5.0 lite, 4.5 and 4.0 up to 14.

## Skeleton of a good prompt

Natural-language sentences, not keyword lists, in this order: **format and purpose → subject → action → environment → composition → light → style**. Start with the format: "An item concept sheet in landscape 3:2 orientation for a 2D browser game: …". Unstated details fall back to safe, average choices, so state structure, palette and light. Text that must appear goes in double quotes — game assets carry none.

## Limits (as of Dec 2026 — verify live)

- Length: the vendor asks for concise, precise prompts over stacked ornate vocabulary; the API reference allows no more than 600 English words (or 300 Chinese characters). The linter aims for 40–300 words and fails above 600 (long canon sheets written for Nano Banana do not transfer as-is: use a compact canon block agreed with `game-art-direction` and keep it identical across the series). Edits 10–150 words.
- References: up to 10 (5.5, 5.0 pro/flash) or 14 (5.0 lite, 4.5, 4.0) per request — check the host's schema; reference aspect ratio between 1/16 and 16 (API reference).
- **Watermark:** on the direct API, `watermark` defaults to `true` on 5.0 lite, 4.5 and 4.0 ("AI-generated" in the bottom-right corner). Set `"watermark": false` in every direct request; on a host, check its schema for the same field.
- Transparency: some versions generate RGBA directly where the host exposes `background: transparent` (5.x; transparent with jpeg output is an error); check the alpha channel of the file.

Direct API request body (endpoint, auth header and model id from the API reference; the key comes from an environment variable, never from a file):
```json
{"model": "<model id from the API reference>", "prompt": "<text from canon.py extract>", "size": "<allowed value from the API reference>", "watermark": false}
```

## What the model ignores or misreads

- No negative-prompt field on common hosts: a "NOT:" line is content. Write the wanted state.
- Vague pronouns in edits ("that one") and edits that do not say what stays.
- Keyword lists without sentences; overloaded vocabulary (details get dropped — split the work into two passes).
- Public reports: skin smoothed, exaggerated motion in dynamic scenes, occasional false filter hits, a default watermark on the direct API (see Limits; check the corners).

## How references work

- Refer by number **and** content: "Maren from Image 1", "the brass texture from Image 2", and say what to take from each (subject, outfit, style).
- Clean subjects on plain backgrounds compose better than full scenes; one role per image.
- Edits: one change, the element named precisely, then "keep the exact silhouette, camera angle and colors of everything else". When words fail, draw boxes or arrows on a copy of the image and refer to them.

## Checklist

- [ ] Format and purpose first; sentences in order
- [ ] 40–300 words; compact canon block identical across the series
- [ ] References numbered with content and role; within the host's limit
- [ ] Light stated; edits pinned with "keep the exact …"
- [ ] `"watermark": false` set on a direct API call
- [ ] `prompt_lint.py <file> --family seedream --kind <kind>` passes; alpha and corners checked on the file

## Example (fictional — never copy into the user's documents)

```example family=seedream kind=item
An item concept sheet in landscape 3:2 orientation for a 2D browser tower-defense game: the three tiers of the lantern tower in a row, front 3/4 view, same scale, evenly spaced on a plain flat light-gray (#F4F4F4) background.
Image 1 is the approved first lantern tower: match its metal and teal construction, rivet pattern, line weight and shading; the three tiers differ only by their lamp heads.
Tier 1: a squat lantern with a wide warm-yellow (#F5C542) lens. Tier 2: a tall narrow lantern with a rotating teal (#2F7F86) shutter ring. Tier 3: a twin-lamp lantern on a short iron tripod.
Even soft light from the upper left; the towers stand on the plain background with nothing under them. No person, hand or character appears in the image, and every surface stays free of letters and numbers.
[style-objects paragraph from the art bible, verbatim]
```
