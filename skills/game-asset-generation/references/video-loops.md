# Video: living backgrounds and short clips

Open this before any image-to-video job. Prompt syntax: `references/prompting/video-kling-seedance.md`. Prices: `references/providers/higgsfield.md`. Paths are relative to the skill's base directory.

## 1. Decide first: video loop or code scene

Ask before the first clip (the decision belongs to the asset plan in `game-art-direction` and to `game-locations`):

| Choose a video loop when | Choose a code-drawn scene when |
|---|---|
| A prototype, a menu or title backdrop, a static ambience | Scenes must react to story events or game state |
| The camera is fixed and nothing needs to change on cue | Weight matters on mobile (video adds megabytes) |
| The look must match a painted concept exactly | Motion must be tuned, timed or localized |

Numbers from the source project: one 1920×1080 loop weighed about 1.2 MB as MP4 plus 0.8 MB as WebM; they were later replaced by traced vector scenes (about 0.75 MB gzip for the busiest one). A full-screen GIF weighs 20–60 MB, 5–10× more than video of the same view: use GIF only for approval previews.

## 2. The seamless-loop recipe (image-to-video)

1. **Start from an approved still** (the location's approved backdrop). Remove from the still, by an image edit, anything that must move (parked vehicles, boats, the moon if it should rise), so the loop starts with empty tracks and the poster matches the first frame.
2. **Same still as start frame and end frame.** With only a start frame, an airship drifted ≈ 68 px in 10 s and the seam jumped. With the same image as start and end frame, the seam vanished (mean difference ≈ 1.8–2.2/255) but motion became timid (1.5–3/255 change). Plan motion that reads even when small.
3. **Static camera**, said explicitly. Set the host flags explicitly too, from `model get`: aspect ratio (Higgsfield Kling defaults to 16:9), duration, and **sound off** — Higgsfield turns audio on by default (Kling `--sound on`, Seedance `--generate_audio true`) and a silent loop should not pay for it:
   ```bash
   higgsfield generate create kling3_0 --prompt "$(cat "$T")" --image <still.png> --end-image <still.png> \
     --aspect_ratio 16:9 --duration 10 --sound off --json > <jobs>/loop-v1.create.json
   # Seedance: ... seedance_2_0 ... --generate_audio false
   ```
   Job types and flag names as of Dec 2026 (https://github.com/higgsfield-ai/cli/blob/main/MODELS.md) — confirm with `higgsfield model get kling3_0 --json` before the run.
4. **Name every motion with its direction and path:** "fog drifts slowly from left to right across the water; the lighthouse beam sweeps once clockwise; small boats enter from the dark distance on the right and leave the frame before the end; window lights flicker gently; the lighthouse, houses and pier stay perfectly still".
5. **Loop only character-free backgrounds.** Characters, hands and faces are animated in code or portraits.
6. **Never drop a requested element silently.** If the user asked for two boats, the prompt has two boats; if the model cannot, say so.
7. **One probe scene first** (⛔ GATE-SPEND), then the set.

## 3. Checks before showing

- Seam: mean pixel difference between the last and the first frame, target < ~3/255. `game-locations` and `game-audio` own seam tooling for their media; for a quick check: `ffmpeg -i loop.mp4 -vf "select=eq(n\,0)" -frames:v 1 first.png` and `ffmpeg -sseof -0.1 -i loop.mp4 -frames:v 1 last.png`, then compare with Pillow (`ImageChops.difference` on **RGB** images; on RGBA it compares only alpha and two opaque images always look identical).
- Motion errors seen in the source project: a hand coming out of an on-screen display, a vehicle running backwards, vehicles off their tracks, a requested element missing. Watch the whole clip at full size.
- Duration, resolution, aspect ratio and frame rate match the request (`ffprobe -v error -show_entries stream=width,height,duration,r_frame_rate loop.mp4`); no audio stream unless one was asked for.

## 4. Showing and shipping

- Show as a review-page video item or a GIF preview; ask the user to watch it live, not just stills.
- Keep every take (the user may prefer the one you think is flawed).
- Export MP4 (H.264) and WebM, with the still as poster image and as a fallback if the video fails to load. Weight goes into the asset plan; heavy video is a decision checkpoint for `game-build` and `game-performance`.

## 5. Longer living backgrounds

Short 5–10 s loops read as cheap or "AI video" on screens the player watches for long. The user in the source project asked for 60-second loops with continuous drift instead of 5-second clips, and for clouds that drift across instead of dissolving and reappearing. Video models cap clip length; past that, prefer a code scene with incommensurable motion periods (`game-locations`).

## Other genres

- **Platformer / runner:** parallax layers are usually better as separate seamless images scrolled in code than as video.
- **Narrative / visual novel:** a few looping ambiences (rain on a window, a fire) are cheap wins; keep them short and subtle, still as poster.
- **3D games:** video rarely belongs in the world; use it for menus, trailers and cutscenes.
