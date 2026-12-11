# Prompt syntax: image-to-video (Kling, Seedance and similar)

For animated backgrounds, menu loops and short cutscene shots. Lint family: `video`. The loop recipe and its checks are in `references/video-loops.md`; prices in `references/providers/higgsfield.md`. Source: the source project's Kling 3.0 loops plus the vendors' guides. Paths are relative to the skill's base directory.

**Official docs** (verified Dec 2026): Kling image-to-video guide — https://kling.ai/quickstart/image-to-video-guide; Seedance 2.0 prompt guide — https://docs.byteplus.com/docs/en/modelark/seedance-2-0-prompt-guide.md. Kling's camera-movement and start/end-frame guides are linked from the first page. Host flags on Higgsfield (sound, aspect, duration, end frame): https://github.com/higgsfield-ai/cli/blob/main/MODELS.md.

## Skeleton of a good prompt

The image already sets the scene, so the prompt describes what moves (Kling: "Subject + Movement, Background + Movement"; Seedance: subject, action, scene, light, camera, style, constraints).

1. **Camera first, one move per shot:** "Static camera, locked off, no zoom, no pan." (Seedance: "fixed shot"; one camera movement per shot — combined moves get unstable.)
2. **Each motion with subject, verb, direction and path, in time order:** "Fog drifts slowly from left to right across the water."
3. **What stays still:** "The lighthouse, the houses and the pier stay perfectly still."
4. **Speed and scale cues** that fit the world ("boats move slowly, at walking pace"): an audit in the source project found background vehicles moving at 220–310 km/h equivalents.
5. **Light continuity:** "The light level stays constant from the first frame to the last."

Simple words and sentences; every requested element appears in the prompt — never drop one silently.

## Limits (as of Dec 2026 — verify live)

- Length: 40–120 words (the linter warns outside, fails below 20 or above 200). Seedance's guide asks for concise prompts, not a full script.
- Duration: Kling 3.0 makes 3–15 s clips (whole seconds; Higgsfield default 5); price scales with it (Kling 3.0 pro ≈ 8.75 credits for 5 s, ≈ 17.5 for 10 s via Higgsfield; Seedance at 1080p ≈ 80 per run — measured in the source project, Dec 2026, unknown if sound was on).
- **Sound is on by default** on Higgsfield (Kling `--sound` = on, Seedance `--generate_audio` = true) and other hosts charge more for it. A silent loop passes `--sound off` / `--generate_audio false`.
- **End image:** the same still for a seamless loop (field names vary: Higgsfield `--end-image`; other hosts `end_image`, `image_tail`, `last_frame`, `end_image_url`, `tail_image_url` — read `model get`).
- Aspect: on Higgsfield a flag, `--aspect_ratio`, default 16:9, only 16:9, 9:16 or 1:1 — set it explicitly and check the output size (whether it crops a start image of another ratio is unverified). Mode/quality standard vs pro.

## What the model ignores or misreads

- Exact timings ("0–3 seconds") are unstable (Seedance guide); use order words instead.
- Camera creep despite "static"; timid motion when start = end frame; objects drifting so the seam jumps (start frame only).
- Faces and hands deform — keep characters out of loops; vehicles run backwards or off their tracks; requested elements go missing.
- Some APIs expose a negative-prompt field; aggregators may not. Write constraints as plain sentences ("keep it free of subtitles and logos").

## How references work

- **Start image:** the approved still, with movable objects removed by an image edit if they must enter during the clip.
- Seedance multi-reference prompts name assets as "Image 1", "Video 1", "Audio 1" and bind each to an instruction. Host limits differ (Higgsfield: at most 9 images, 12 files in all); give only the assets the shot needs.

## Seedance vs Kling

Both accept image-to-video with text motion prompts. In the source project Seedance at 1080p cost about 9× a Kling 3.0 pro 5 s clip and was rejected for background loops. Choose by a side-by-side probe on the same still when quality matters more than cost (⛔ GATE-SPEND for each probe).

## Checklist

- [ ] Same approved still as start and end frame (loops)
- [ ] Camera stated first; one move at most
- [ ] Every motion: subject, verb, direction, path, order; nothing requested is missing
- [ ] What stays still is listed; speeds plausible; no characters in loops
- [ ] Duration, aspect ratio and mode set explicitly; sound or audio off for silent loops; price per clip known from a probe
- [ ] `prompt_lint.py <file> --family video` passes

## Example (fictional — never copy into the user's documents)

A 5 s title loop for the plugin's fictional example game.

```example family=video
Static camera, locked off, no zoom, no pan. Low banks of blue-gray fog drift slowly from left to right across the dark water and around the pier posts. The lighthouse beam sweeps once, slowly, clockwise across the sky. Warm window lights in the houses flicker gently. Small waves lap at the rocks. The lighthouse, the houses, the pier, the boats and the rocks stay perfectly still. The light level stays constant from the first frame to the last.
```
