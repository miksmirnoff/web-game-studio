# Prompt syntax: GPT Image (OpenAI)

For GPT Image 2.5 / 2.6 (Sunburst and Flare), direct or via Higgsfield. Lint family: `gpt-image`. Universal rules: `references/prompt-craft.md`. Paths are relative to the skill's base directory. In one model comparison in the source project, GPT Image 2.6 Sunburst came out cleaner at 100 % than Flare, cheaper, and left empty space for title buttons in backgrounds on its own.

**Official docs** (verified Dec 2026): prompting guide — https://developers.openai.com/api/docs/guides/image-prompting; image generation API — https://developers.openai.com/api/docs/guides/image-generation (`platform.openai.com/docs/guides/image-generation` redirects there).

## Skeleton of a good prompt

OpenAI's guidance: state the subject, the intended use, the composition and the aspect ratio first; for complex requests use labeled sections; any readable form works. A layout that suits game concept art:

```text
Use case: [what the image is, where it is used, with the aspect ratio]
Scene: [background or setting]
Subject: [who or what, named; canon block verbatim]
Details: [materials, hex colors with names, glowing parts, what each view shows]
Composition and camera: [framing, layout, camera, scale; "full body visible, feet included"]
Style: [style paragraph from the art bible, verbatim]
Constraints: [what must not change or appear — one short line]
```

## Limits (as of Dec 2026 — verify live)

- Length: no official limit short of the API maximum (~32,000 characters). The linter uses the studio's guideline: 150–450 words for frames and scenes (80–450 when an approved image carries the design), long sheets up to ~1,000 only if every sentence is visual, edits 30–150.
- Sizes: edges multiples of 16, ratio 1:3 to 3:1 (a 4:1 map needs another model or stitching); details in `references/providers/openai-images.md`.
- `quality`: `low`/`medium` for exploring, `high`/`xhigh` for canon sheets and edits. Aggregators may default to `low` — set it explicitly.
- `background: transparent` with `png` or `webp`; check the file's alpha channel ("a drawn checkerboard is not transparency").

## Constraints may be explicit — in one place

Unlike the Gemini and FLUX families, the guide writes prohibitions directly ("Do not change anything else.", "Do not redesign the character."). So: describe what you want first, then one short `Constraints:` line. For game assets: "Constraints: No text, letters, numbers, logos or watermarks anywhere in the image." The linter accepts code-drawn words on that line and asks to move "NOT:" or "Avoid:" lists into it.

## What the model ignores or misreads

- Recurring characters and brand elements drift between generations unless the approved sheet is passed every time.
- Repeated edits drift: restate critical constraints in each follow-up edit.
- `complexity` on 2.6 defaults to `high` when omitted, and high may change more than asked; set `low` for pinpoint edits (not every aggregator exposes it).

## How references work

- The image being edited is the first input; masks and markup apply to it; the others are references with numbered roles ("Place Pip from image 2 on the railing in image 1").
- Edits: "Change only X", then list what is preserved (face, proportions, outfit, pose, lighting, layout).
- For pixel-exact results, composite the accepted edit into the original in code.
- Add "Original character (no copyrighted characters)" to new designs.

## Checklist

- [ ] Use case first, with format, destination and aspect ratio
- [ ] Sections in order; canon and style blocks verbatim (`canon.py check`)
- [ ] One short Constraints line; no text or logos requested
- [ ] Inputs numbered with roles; the edited image first
- [ ] Quality, size or aspect, background set explicitly
- [ ] `prompt_lint.py <file> --family gpt-image --kind <kind>` passes

## Example (fictional — never copy into the user's documents)

A title-screen backdrop for the plugin's fictional example game (the style paragraph is a placeholder).

```example family=gpt-image kind=generate
Use case: a 16:9 title-screen backdrop for a cozy-spooky 2D browser tower-defense game; the upper left third stays calm and simple: open dusk sky with nothing in it.
Scene: a small harbor town at dusk, seen from the sea: a red-and-white lighthouse on the rocks at the right, warm-lit windows in stacked wooden houses along the quay, fishing boats moored at a short pier.
Subject: low banks of cold blue-gray (#7C8DA6) fog rolling in from the open sea at the left, thin tendrils curling around the pier posts.
Details: the lighthouse beam is a soft warm-yellow (#F5C542) glow, not a hard ray; wet cobblestones reflect the window light; gulls are small distant silhouettes against a deep slate-blue (#1E2430) sky with the first faint stars.
Composition and camera: wide shot from slightly above the water line, horizon at one third from the bottom, lighthouse on the right third, the quay leading the eye from the lower left toward the lighthouse.
Style: [style-backgrounds paragraph from the art bible, verbatim]
Constraints: No text, letters, numbers, logos or watermarks anywhere. No people. Do not add a frame or border.
```
