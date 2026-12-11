# Prompt syntax: image-to-3D and text-to-3D (Meshy, Tripo, Rodin, Hunyuan3D, TRELLIS)

General practice (not from the source project; its game was 2D). Lint family: `3d` (for text-to-3D and texture prompts). Provider setup, checks on every mesh and real price: `references/providers/image-to-3d.md`. Paths are relative to the skill's base directory.

**Official docs** (verified Dec 2026): Meshy — https://docs.meshy.ai/en/api/image-to-3d and https://docs.meshy.ai/en/api/text-to-3d; Tripo — https://developers.tripo3d.com/en/docs/generation-image-to-model/standard; Rodin (Hyper3D) — https://hyper3d.ai/features/api and the developer reference https://docs.hyper3d.ai/en; Hunyuan3D — https://github.com/Tencent-Hunyuan/Hunyuan3D-2; TRELLIS — https://github.com/microsoft/TRELLIS.

## The image is the prompt

For game assets prefer **image-to-3D from approved art**: the input image carries the design, and text prompts are optional or absent on most image endpoints. The "prompt" work happens upstream, in the image you feed in:

- One subject alone, orthographic or near-orthographic front view (plus side and back when the service accepts multiple views), centered, the whole object in frame.
- Neutral pose for characters (A-pose or T-pose; Meshy exposes `pose_mode`), arms clear of the body.
- Plain flat light background, even soft light, no cast shadow, no text, no motion blur, nothing overlapping the subject.
- Make that input with the image pipeline (an orthographic turnaround sheet, cropped by view) under its own family file and GATE-SPEND.

## Text-to-3D and texture prompts — skeleton

`<object> <shape and proportions>, <materials and colors>, <style: low-poly / stylized / realistic>, <one key detail>`. One object per job; no scene, camera or lighting words (the mesh has no camera).

## Limits (as of Dec 2026 — verify live)

- Meshy: `prompt` and `texture_prompt` ≤ 800 characters each (400 error above; the linter fails above 800); image ≥ 32 px per side, ≤ 20 MB; `target_polycount` ranges depend on the model (e.g. 100–300,000 with remeshing); formats glb, obj, fbx, stl, usdz (3mf on request).
- Tripo: image PNG/JPEG/WebP ≤ 20 MB, ≥ 256 × 256 recommended, clean background, minimal occlusion; `face_limit` (the docs suggest 10,000–50,000 faces for web and mobile), `texture`, `pbr`, `quad`; output GLB (FBX when `quad`).
- Low-poly game modes (as of Dec 2026 — verify live): Meshy Smart Topology (`meshy-t2.5`); Tripo P Series and `smart_low_poly`. Meshy's preview and refine endpoints close on 2027-03-15 — check the docs before scripting them.
- Hunyuan3D 2: shape and texture in two stages; about 6 GB VRAM for shape, 16 GB for shape plus texture (local; figures for 2.0 — version 2.1 exists, check its card). TRELLIS: image or text input, NVIDIA GPU with ≥ 16 GB, GLB and Gaussian outputs, MIT license for most of the code (check submodules).
- Output and task URLs expire (as of Dec 2026: Meshy deletes tasks after 3 days, Tripo keeps them 7 days — verify live): download at once.

## What the models ignore or misread

- Thin parts (fingers, antennae, rails) melt; backs are invented when only a front view is given; lighting baked into the input image ends up in the albedo; text and logos become noise.
- Scene words in text prompts (sky, ground, camera) add junk geometry.

## How references work

- Multi-view inputs (front/side/back of the same approved design) beat a single 3/4 view for consistency.
- A texture can be re-generated on an existing mesh from a reference image or a texture prompt — keep the mesh and iterate the texture.

## Checklist

- [ ] Input image approved, single subject, neutral pose, plain background, no shadows or text
- [ ] Text or texture prompt (if any) ≤ 800 characters, one object, materials named; `prompt_lint.py --family 3d` passes
- [ ] Polycount, formats and texture options set from the live schema
- [ ] Mesh checks from the adapter done and the turntable shown next to the concept

## Example (fictional — never copy into the user's documents)

A texture prompt for a mesh made from an approved lantern-tower concept.

```example family=3d
A squat lantern tower with a wide round warm-yellow lens, teal-painted riveted metal body with chipped edges, dark iron base plate, stylized hand-painted look with soft color gradients.
```
