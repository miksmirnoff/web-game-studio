# Forensic audit of vague visual and animation complaints

"It looks off", "the trains move crooked", "the loop is badly looped", "the blur is still broken" — vague complaints usually hide several defects with different causes, and the fix direction belongs to the user. Answer with a read-only audit before any patch. Template: `../templates/forensic-audit.md`.

## 1. Rules

1. Read-only first: no edits to the game while auditing. Build an **audit copy** (a scratch copy of the scene code with its constants exported and toggles added) instead of editing the game.
2. Measure the suspected defect numerically, and calibrate the measure against known-good motion and known-bad jumps before trusting it.
3. A/B one parameter at a time.
4. Trace what runtime actually shows, not what the data says it should show.
5. Number the findings; tie each to a frame (time, viewport) and a code line.
6. Rank fix options with costs (code hours, paid regeneration with credit estimates); the user picks.
7. Have a second agent hunt for what the audit missed.

Source case: the user said trains "move crooked" and loops are "badly looped". The seam measurement showed the loop seam was clean (527–1,393 changed pixels of 2.07 M around each boundary, against 1,770–7,124 at known jumps). The real defects were spawns inside the view and identical start states. A second agent then found the scene audit had counted one scene in 8 cutscenes while the player actually showed it in 12, because a runtime effect remapped destinations — eight more findings came from that.

## 2. Frames at exact seconds

- In the browser: `frames` steps with `via: "step"` (`__game.step(ms)` advances the simulation deterministically) at the seconds in question, at the user's viewport and DPR.
- Offline: when scene drawing is a pure function of time with no DOM (the architecture `game-engine` recommends), render any second in Node with a canvas library (Skia-based `@napi-rs/canvas` or `canvas`) at up to 3840×2160 — in the source project the first frame took 0.55–0.9 s and later frames hundredths of a second. No GPU: fine for geometry and timing, not for judging GPU effects.
- Contact sheet the frames (`../../game-asset-generation/scripts/contact_sheet.py`) and show them to the user.

## 3. Overlays

Draw motion paths (positions per frame), spawn and despawn points, occlusion masks and the visible window over the art. A path that enters the view mid-screen, two objects that start in the same state, or a mask edge that cuts a sprite is visible at a glance on an overlay and invisible in the moving scene.

## 4. Loop seams

Diff frames at t − 0.05 s and t + 0.05 s around each loop boundary and size the largest connected changed region:
```sh
python3 <skill-base>/scripts/visual_diff.py compare --root . --baseline <frame_before.png> --current <frame_after.png> \
  --tolerance 8 --max-changed 1 --out reviews/YYYY-MM-DD_audit-<topic>/seam-<n>
```
Read `changed_pixels` and `largest_blob` from its `report.json`. Calibrate: the same measurement on two ordinary consecutive frames (normal motion) and on a known jump. A seam that measures like ordinary motion is not the defect — look elsewhere. Audio loop seams belong to `game-audio` (`loop_seam.py`).

## 5. Runtime tracing

Log scene ids, overlays, loaders and quality governors drawn over the scene during a full playthrough (a test hook that records them into `state()`), and list every place the scene is actually shown. Compare with what the data claims.

## 6. GPU-only symptoms

Blur, glow, scaling and smoothness: follow `layout-and-visual.md` §6 (GPU browser of the user's engine family, DPR 2, 4× crop, motion watched or measured). State the engine, DPR and GPU in every finding.

## 7. Report

One section per parameter the user named, then: findings table (number, what the player sees, where — frame and viewport —, evidence path, cause with code line, class), coverage (which scenes, times and viewports were actually looked at), ranked fix options with costs, Not checked, Decisions for you. Offer to keep the audit's measurement scripts and thresholds as permanent checks in `game/tests/` — on the user's word only (fixed defects come back with later edits unless something measures them).
