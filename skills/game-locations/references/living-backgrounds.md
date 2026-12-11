# Living backgrounds

Open this when a background should move: drifting fog, boats crossing a bay, a lighthouse beam, trains, lit windows. Decide the method first (§1); every method then needs the audit in §6. Talk to the user in their language; show motion as a GIF or a short clip, never describe it.

## 1. Choose the method before any hand markup

| Method | Good for | Costs and risks |
|---|---|---|
| Still image + code-drawn effects | Most games; beams, fog, glow, rain drawn over a still | Cheapest; effects must stay out of the prompt |
| Image-to-video loop | Prototype; a static-camera ambience that never reacts to the story | Heavy (about 2 MB per 1920×1080 loop across MP4 and WebM); seams; cannot react to events; late loads |
| Code-drawn scene traced from concept art | Scenes that react to story (lights change color, an airship falls) or when weight matters | Engineering time; needs the full audit below; style must match the other layers |

In the source project all video loops were later replaced by traced code scenes (about 10 MB of video removed). A traced night city came out at about 0.75 MB gzip with a bake under 0.1 s. Target about 0.5–1.2 MB gzip per scene, with a still-image fallback if the scene has not loaded within about 2.5 s.

Ask the user early: "Should backgrounds move? Is it fine to cut a decorative motion that looks wrong?" Record the answer in `docs/TASTE.md`.

## 2. Video loop recipe (if you ship video)

Before writing the video prompt, open `../game-asset-generation/references/prompting/video-kling-seedance.md` (camera first, one motion per clip) and lint the prompt with `../game-art-direction/scripts/prompt_lint.py --family video`.

1. Pass the same still as start frame and end frame; keep the camera static. With a start frame only, an airship drifted about 68 px in 10 s and the seam jumped; with identical start and end frames the seam vanished (mean difference about 2/255) but motion became timid.
2. Remove from the still every object that must move (parked trains, moored boats) by an edit, so the loop starts with empty tracks and the poster frame matches the video.
3. Prompt every motion explicitly: "clouds drift slowly left; a train enters from the dark distance on the viaduct and leaves before the end; screen content stays inside the screen; buildings and the lighthouse stay still."
4. Loop only character-free backgrounds.
5. Never silently drop a requested moving element from the prompt; if one cannot work, say so.
6. Check: seam with `python3 <skill-base>/scripts/loop_diff.py --root . last.png first.png --max-mean 3` (extract frames with the ffmpeg lines in its header); travel direction; vehicles on their tracks; nothing leaves a screen frame (a hand came out of an in-scene display once).
7. Probe one scene first; show it as a GIF for approval; export MP4 and WebM with the still as poster.
8. Cost as of Dec 2026 — verify live: about 8.75 credits per 5 s clip on the video model used; a set of four night clips cost about 17.5 credits each including redos.

## 3. Traced code scene recipe (outline)

1. Separate ink and color. Ink layer: luminance below about 30, traced as one crisp shape with Potrace. Color flats: dilate the ink mask a few px, inpaint it away, then trace flats with vtracer at about 2/3 of the source width (traced at 2560 from a 3840×2160 source). The vtracer Python API differs between versions — check `help(vtracer)` after installing. Single-pass color tracing gives wobbly outlines; a luminance mask below 46 let lit windows bleed into walls.
2. Sky as a fill from the top row to the horizon; clouds as the difference from a cloudless-sky model.
3. Cut layers with masks that follow object contours; store as layered JSON; animate in code.
4. Install Python tracing dependencies in an isolated venv.
5. Keep canvas pixel readback (`getImageData`) out of baking and per-frame code: it forces a flush, +14–28 ms in WebKit and +36–117 ms in headless Chromium without a GPU. Measure bake time including the first draw (some Node canvas libraries draw lazily). Performance budgets belong to `game-performance`.

## 4. Motion rules

**Enter and exit only through the image edge or a real occluder.** Every moving object appears and disappears off the edge of the source image, or behind an object whose mask follows its contour — never an alpha fade in mid-air. In the source project trains faded in mid-air in 0.19–0.26 s; occluder polygons larger than the objects cut carriages with a straight edge in the air; a yacht appeared with 79 % of its hull visible and a freighter vanished with 91 % visible. Accept only 0 % visible at spawn and despawn. Measure against the image edge, not the viewport, then confirm in each viewport of the matrix (e.g. 1920×1080, 1440×900, 1024×768, 844×390 and a portrait phone if supported).

**Never scroll a layer that the image edge has cut.** Clouds cut by the right edge were scrolled as if whole and drifted across the sky with a straight cut edge in front, visible for 25–41 s; five such clouds in four pictures. Flag every layer whose bounding box touches the source edge; keep flagged layers in place with subtle breathing, or extend the art.

**One continuous scene clock with a random safe start phase.** The title, almost every cutscene and the ending all started the city at t = 0, so several post-battle cutscenes showed the same train in the same place. Use one clock for the whole session (`scripts/scene_clock.mjs`, copied into the game's source; `getSharedClock()`), started once at a random phase chosen from safe windows (no half-finished one-shot event, no two vehicles about to meet), never reset per screen. Pause it only when the whole game pauses.

**Incommensurable periods, hashed events.** With every motion on one 60 s phase, seven passes repeated in the same order every minute and all screens, beacons and neon pulsed in lockstep. Give each element its own period from a prime-ish set (23, 29, 31, 37, 41 … s), phase offsets, and rare irregular events decided by a hash of the cycle index (`clock.event(name, period, probability)`).

**Exact loop only for video capture.** When a code scene must be recorded as a seamless video, switch to exact-loop mode: every motion a function of phase u = (t mod LOOP) / LOOP with whole cycle counts (`createSceneClock({ exactLoop: 60 })` throws on a period that does not divide the loop), and prove it with zero differing pixels between frames t and t + LOOP (`loop_diff.py --identical`). Do not ship exact-loop mode in game.

**Believable speeds, sparse schedules.** Trains crossed in 3.4–7.6 s, about 220–310 km/h assuming 20 m cars, and pulled the eye from dialogue. Target roughly 60–110 km/h for city traffic behind dialogue (a recommendation, not user-validated), fewer passes, and recompute the schedule after changing speeds: slowing the trains made the old schedule put two trains on one track. Make the gap between opposing starts on one track longer than the pass duration.

**Cut rather than over-polish.** A broken decorative motion hurts more than an absent one. Present fix cost against removal cost, and whether a pending art decision would invalidate the fix. In the source project a train-motion repair was estimated at one large session plus one or two more; removal was one schedule edit (4 of 7 passes removed) and shipped the same day. Remove through data (comment the schedule entries, keep paths and masks) so restoring is a one-line change; verify frame by frame that only the removed elements changed. Act only on the user's choice (⛔ GATE-SCOPE).

## 5. The spec file

Write `design/locations/<id>.living.json` (format: `templates/living-scene.example.json`): source size, fit (cover/contain) and anchor, pixels per meter, layers with bounding boxes and motion type, occluders (contour or rect), movers (track, sprite size, start and end center positions, duration, period, phase, speed band), periods of other effects, clock model, readers. Leave out `viewports`: the audit reads every row of `design/viewports.json` (the project's one viewport matrix, ids such as `phone-s` and `laptop`); list `{"id", "w", "h"}` rows only to audit other windows. Keep it in sync with the scene code — ideally export it from the scene data.

## 6. Audit

1. `python3 <skill-base>/scripts/scene_audit.py --root . design/locations/<id>.living.json --json reviews/YYYY-MM-DD_scene-audit-<id>.json` — edge-cut layers, spawn visibility per viewport, rectangular occluders, speeds, same-track overlaps, lockstep periods, clock model, readers. Exit 1 on errors.
2. Readers: `python3 <skill-base>/scripts/asset_usage.py --root . game --pattern "<sceneModuleName>|<scene-id>"`. An audit covered most cutscenes, but the living city was also shown by the title, more cutscenes (some silently swapped to the day city at runtime) and the ending; a reviewer caught the missed ending. Include runtime substitutions, late-load fallbacks and quality-downgrade paths.
3. In the build: capture frames at several seconds in each reader, on each row of `design/viewports.json` (`game-testing`, `../game-testing/scripts/viewport_walk.mjs`; one browser agent at a time, muted). Show a GIF or a contact sheet.
4. Compare frames byte-wise (`loop_diff.py`), never with an alpha-only diff helper: `ImageChops.difference(a, b).getbbox()` on RGBA looks only at alpha and calls any two opaque images identical.
5. Report with fix cost and removal cost per defect, the readers and viewports covered, and what was not checked (`../game-studio/references/evidence-and-reports.md`).

## 7. Taste, not only defects

The agent flagged a large cloud drifting past an office window and hiding the city as a defect and redid the loop (8.75 credits); the user picked the original with the cloud. Keep every take, show the original next to the redo with the credits already spent, and let the user choose on taste-level issues. Fix logic-level issues (a vehicle running backwards, an object off its track) before showing.

## 8. Replacing a medium everywhere

When the user asks to replace one kind of asset (video loops, AI art, placeholders) on some screens, inventory every use first: video backgrounds were replaced on the title and lobby but stayed in cutscenes that used the same backgrounds, and the user found them after release. `asset_usage.py game --pattern "\.(mp4|webm)\b" --files "*.mp4,*.webm"` lists references and files; mark each in scope / out of scope in the plan; after the change rerun with `--expect-zero` and confirm a full playthrough makes zero requests for that kind.
