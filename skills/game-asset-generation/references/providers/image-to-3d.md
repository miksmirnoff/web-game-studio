# Provider adapter: image-to-3D and text-to-3D

General practice (not from the source project; the source game was 2D). Providers and prices drift fast — verify live.

**Official docs** (verified Dec 2026): Meshy https://docs.meshy.ai/en/api/image-to-3d; Tripo https://developers.tripo3d.com/en/docs/generation-image-to-model/standard; Rodin https://hyper3d.ai/features/api and https://docs.hyper3d.ai/en; Hunyuan3D https://github.com/Tencent-Hunyuan/Hunyuan3D-2; TRELLIS https://github.com/microsoft/TRELLIS. Input images and text or texture prompts: `references/prompting/image-to-3d.md`.

For 3D browser games (Three.js, Babylon.js, PlayCanvas, engine web exports). The approved 2D concept stays the canon; 3D generation turns it into a mesh that still needs checking and usually cleanup. Paths are relative to the skill's base directory.

## Channels

| Channel | Examples (as of Dec 2026) | Notes |
|---|---|---|
| Dedicated 3D services with APIs | Meshy, Tripo, Rodin (Hyper3D) | Image-to-3D and text-to-3D, texturing, remeshing, some auto-rigging; credit-based |
| Model hosts | fal, Replicate (Hunyuan3D, TRELLIS and others) | Per-run pricing; see `references/providers/fal-and-replicate.md` |
| Aggregators | Higgsfield and similar may list 3D or multi-angle models | Check `model list` |
| Local | Open models (e.g. Hunyuan3D, TRELLIS) via ComfyUI or scripts | Needs a strong GPU; check each model's license |
| Low-poly game services | Some pixel/low-poly services offer generate, animate and recolor endpoints | Check output formats and polycount limits |

Free route: CC0 low-poly model packs (license and source URL recorded per file; verify each pack's license live) or simple shapes built in code; prices of the services above: read the pricing page at kickoff and record them in BUDGET (verify live).

For each: the user creates the API key; read it from the environment; list the live models and the parameter schema from the provider's API reference; log the task id before polling.

## Input that works

1. An approved **orthographic** concept: front view (plus side and back when the service accepts multiple views) of the subject alone, neutral pose (A-pose or T-pose for characters), plain flat light background, even soft light, no cast shadow, no text. Generate these views with the image pipeline first (one turnaround sheet → crop the views).
2. One object per job; props and characters separately.

## Checks on every result (before showing it as "done")

- Format: glTF/GLB for the web (FBX/OBJ/USDZ only as a source); textures embedded or alongside.
- Polycount and texture size against the performance budget in `design/engine.md` (e.g. a few thousand triangles for a mobile prop, 1K–2K textures); remesh or decimate when over.
- Scale (meters), up-axis, pivot at the base, facing direction consistent with the engine.
- Topology artifacts: holes, floating fragments, melted fine details (fingers, thin parts), texture seams, baked lighting in the albedo.
- Rig and animation (if the service rigs): joint placement, deformation at shoulders and hips.
- Show turntable renders or a model-viewer page (front, 3/4, side, back) next to the 2D concept; for a quick turntable use the engine's viewer or `<model-viewer>` locally.
- Web delivery: compress with glTF tools (Draco or meshopt geometry, KTX2 textures) — `game-performance` owns the budgets.

## Real price

Services charge credits per task (generation, texturing, remesh, rig are often separate tasks). Read the balance before and after the probe; record each task as its own log line with `kind: "3d"`, `parent_job_id` linking texture/rig tasks to the mesh task. Record the price next to the cap in BUDGET: "≈ $X per credit, <month year> — verify".

## Errors and refusals

Same handling as images: 401/403 stop; insufficient credits stop with one line; validation errors fix inputs; content refusals → `references/prompt-craft.md` §7; two failures in a row → stop. Download outputs at once (task URLs expire).

## Day-one live probe checklist

- [ ] Key set by the user; output formats, polycount options and price per task read from the docs
- [ ] One orthographic input image prepared from approved art
- [ ] ⛔ GATE-SPEND for one mesh (plus texture if separate)
- [ ] GLB downloaded; polycount, texture size, scale and pivot measured; turntable shown next to the concept
- [ ] Balance delta per task recorded
