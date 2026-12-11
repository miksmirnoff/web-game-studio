# Prompt syntax: Nano Banana / Gemini image models

For Nano Banana Pro, 2.x and 3 (direct or via Higgsfield). Lint family: `nano-banana`. Universal rules: `references/prompt-craft.md`. Paths are relative to the skill's base directory.

**Official docs** (verified Dec 2026): model page and API — https://aistudio.google.com/docs/image-generation (the old `ai.google.dev/gemini-api/docs/image-generation` redirects there); prompting guide — https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-nano-banana (rewritten for Nano Banana 3 in Dec 2026). Re-read both when a new model version appears in the catalog.

## Skeleton of a good prompt

Google's formula without references: `Subject + Action + Location/context + Composition + Style` (prompting guide). With references, follow the prompting section of the AI Studio docs page: name each input image, say how it relates to the new image, then describe the new scene. The order that held up across every accepted image in the source project:

1. **Strong verb + object + purpose + format**: "Create a 4:5 full-body frame of the lighthouse keeper for a 2D browser tower-defense game."
2. **Role of each reference**, one sentence each: "Image 1 is Maren's approved sheet: keep her face, hair, build and outfit exactly as drawn."
3. **Subject** in drawable words: face by concrete features, build in head units, outfit with named materials, colors as "a harbor-teal (#2F7F86) rain coat", what is in the hands.
4. **Action or pose.** 5. **Place and background.** 6. **Composition and camera** in photo words (full body, 3/4 view facing the lower right corner of the image, eye level).
7. **Style paragraph last**, verbatim from the art bible (inserted by `canon.py build`).
8. **Exclusions phrased positively** (table below).

Narrative sentences, not tag lists. Name the aspect ratio in the text **and** set it as a parameter.

## Limits (as of Dec 2026 — verify live)

- Length (what the linter enforces): generation 150–450 words; frames derived from an approved sheet 80–450 (they lean on Image 1); edits 30–150; a reference-free turnaround sheet up to ~1,000 words only if every sentence is visual.
- References (docs, as of Dec 2026 — verify live): Nano Banana 3, 2.1 and 2 — up to 10 objects and 4 characters; Nano Banana Pro — 6 objects, 5 characters, 3 style images, "5 images with high fidelity"; 14 inputs in all.
- Aspect ratios: 1:1, 2:3, 3:2, 3:4, 4:3, 4:5, 5:4, 9:16, 16:9, 21:9; newer models add 1:4, 4:1, 1:8, 8:1. Sizes `1K`, `2K`, `4K` (uppercase K), `8K` on Nano Banana 3 (its 4K and 8K are upscales). Nano Banana 3 also has native transparency (`background: transparent`, PNG only) and thinking levels minimal / medium / high; its `temperature` and `top_p` are deprecated.
- Default ratio is 1:1 (or the input image's) — a sheet without a stated ratio came out stretched.

## What the model ignores or misreads

- A "NOT:" or "Avoid:" list is read as content: the unwanted thing tends to appear. Google's guide allows a short exclusion such as "no logos"; the source project still got better results with positive wording.
- Elevated cameras on multi-view sheets (they come out near eye level); requested camera angles are followed loosely (35–40° down came out near eye level).
- Counts of small repeated things (pads, doors, fingers) — code draws them.
- Facing words relative to the character ("her left"): describe facing relative to the frame.

| Instead of | Write |
|---|---|
| no text, no logo | every surface where a logo, letter or number could appear stays blank |
| no background | a plain flat light-gray (#F4F4F4) background, nothing else in the frame |
| no people / no cars | an empty, quiet street |
| no shadow on the floor | no floor under it and no cast shadow: the game adds the shadow |
| no muzzle flash / no effects | the glow and the beam are added later by the game engine |
| no weapon in hands | both hands empty, relaxed |
| not anime | a modern Western TV-cartoon look with [specific features from the bible] |
| not 3D | a flat 2D illustration; its volume is painted with shading |

## How references work

- The approved image you derive from is always Image 1; every image gets a role sentence.
- Same names for characters and items across a series; one image per run.
- A back view needs a back-facing reference alone (the front image turns back views into front views).
- Edit templates (Google's patterns), each ending with a keep clause:
  - "Using the provided image of [subject], change only the [element] to [new element]; keep everything else in the image exactly the same."
  - "Using the provided images, place [element from image 2] onto [element from image 1]. Keep the features of [element from image 1] exactly the same."
  - One figure on a sheet: "Change only figure 3; keep the other three figures exactly the same."

## Asset-type notes

- **Character turnaround (canon):** four full-body views (front, 3/4 front, profile, 3/4 back), eye level, same scale, feet together, arms slightly away from the body, both hands empty, plain flat light-gray background; 4:3; ask for a 2×2 grid if an extra row of copies appears. Derive the game camera by one edit per view.
- **Frames:** 4:5, one pose, the sheet as Image 1 ("exactly like the second figure on the sheet").
- **Maps:** 21:9 at 2K, route in words; code draws pads and doors (`game-locations`).
- **Items and icons:** the people-free style block, ending "No person, hand or character appears in the image."
- **Portraits:** one face template in every prompt (head top 8–10 % from the top edge, chin at ~58 %, head ~45 % of the width, 10–15° turn, light from the upper left).
- Known hard cases (Nano Banana Pro, Dec 2026): crossed-leg step in 3/4 view, left vs right leg, two-handed grip from behind, "moment of firing" paints flashes, mirrored frames. After two misses on the same frame: solve in code.

## Checklist (paste into the prompt file's Rules check)

- [ ] Starts with a verb, the object, the purpose and the format
- [ ] Every reference has a role sentence; Image 1 is the approved parent; within limits
- [ ] Subject in drawable words; hex with name and object; build in head units
- [ ] Pose, place, composition and camera stated; facing relative to the frame
- [ ] Style paragraph last, verbatim (`canon.py check` passes)
- [ ] Exclusions positive; nothing code draws is requested
- [ ] Aspect ratio in the text and as a parameter; resolution set
- [ ] `prompt_lint.py <file> --family nano-banana --kind <kind>` passes

## Example (fictional — never copy into the user's documents)

A frame from an approved sheet for the plugin's fictional example game (about 200 words; the style paragraph is a placeholder here, `canon.py build` inserts the real one).

```example family=nano-banana kind=stand
Create a 4:5 full-body frame of the lighthouse keeper for a 2D browser tower-defense game, standing ready at her post.
Image 1 is Maren's approved turnaround sheet: keep her face, hair, build, proportions and outfit exactly as drawn, and take her pose direction from the second figure on the sheet. Do not redesign the character.
Maren is a lighthouse keeper in her late thirties, about three heads tall, with a sturdy build: shoulders about two head-widths wide and short strong legs.
She has a round face with warm brown skin, thick straight eyebrows, large dark-amber irises with a bright highlight, relaxed slightly lowered lids and a small confident half-smile.
Her hair is black, cut in a short blunt bob that curls outward at the ends under a knitted navy (#22304A) watch cap.
She wears a harbor-teal (#2F7F86) waxed-canvas rain coat that reaches the knee, with lamp-amber (#F2B35E) piping along the seams, a tall stand-up collar, two large square patch pockets and a flared hem.
A cream (#EFE6D2) cable-knit sweater shows at the collar.
She wears dark navy work trousers tucked into tall glossy navy rubber boots with thick ridged soles.
A round brass-rimmed pocket barometer hangs on a short chain at the left side of her chest, and a small brass hand lamp is clipped to her belt.
She dresses in practical 1950s work clothes, with no Victorian, medieval or fantasy costume.
Both hands are empty and relaxed at her sides; her weight is on the back foot, shoulders squared toward the lower right corner of the image.
A plain flat light-gray (#F4F4F4) background with nothing else in the frame; she stands on empty background, without a floor line or a cast shadow, because the game adds its own shadow. Every surface where a logo, letter or number could appear stays blank.
Full body visible from the top of the cap to the boot soles, 3/4 view, eye level, centered with even margins.
[style-characters paragraph from the art bible, verbatim]
```
