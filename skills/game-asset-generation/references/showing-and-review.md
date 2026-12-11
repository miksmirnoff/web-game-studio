# Showing results and getting verdicts

Open this after every job that produced a file. Paths are relative to the skill's base directory.

Studio rule 6: show every result the moment it exists, defects included; never describe an image or a sound instead of showing it. The user judges pictures and sounds, not words. In the source project the user wanted each image inline as soon as it was ready and answered in one line per layer ("approved, next"), which kept every decision small and cheap.

## 1. Pick the form

| What you have | Show it as | Tool |
|---|---|---|
| One new image (a look, a design sheet, a style probe) | The image inline in chat, at once | Read tool on the file (it renders inline) |
| 2–4 takes of one asset, or old vs new | A real-size strip plus the takes inline, or a review page | `scripts/contact_sheet.py strip`, `scripts/review_page.py` |
| 5+ images (poses, icons, frames, a family) | A labeled contact sheet, then inline crops of anything doubtful | `scripts/contact_sheet.py grid` |
| A cast or an enemy family | A silhouette lineup at game height plus a real-size strip | `scripts/contact_sheet.py silhouette`, `strip` |
| Any audio | A review page with loudness-matched takes and the current sound | `scripts/review_page.py` |
| Video loops | A review page (video items) or a GIF preview; the still as poster | `scripts/review_page.py`; GIF only for previews |
| A choice the user must make among many items | A review page with pick controls and "Copy choices" | `scripts/review_page.py` |

Ask once at the start of the project how the user prefers to see results (each image inline, or contact sheets per batch) and record it in `docs/TASTE.md` → Art. Default: inline per image for looks and designs; contact sheets for poses, frames and icons.

## 2. Images: commands

```bash
S=<skill-base>/scripts    # run from the game project root
# grid of a batch, labels with job id and verdict from the log
python3 $S/contact_sheet.py grid --root . art/review/YYYY-MM-DD_fog-creatures-r1.png art/enemies/fog/raw \
  --cols 4 --cell 256 --title "Fog creatures, round 1" --log docs/generation-log.jsonl
# real game size: hero 100 px on a 1080p desktop, 36 px on an 844x390 phone, light and dark ground
python3 $S/contact_sheet.py strip --root . art/review/maren-at-size.png art/characters/maren/raw/stand-v1-*.png \
  --heights 100,36 --grounds "#efeae0,#252a33"
# silhouettes of the cast at one height (alpha, or keyed from a flat light backdrop)
python3 $S/contact_sheet.py silhouette --root . art/review/cast-silhouettes.png art/characters/*/approved/stand.png --height 120
```
Then open each PNG with the Read tool so it renders inline. Heights come from the art bible (sizes section); if it has none, ask `game-art-direction` for them or use the smallest target screen from `design/concept.md`.

Real-size strips are rendered at 1:1 pixels; tell the user to view them at 100 % zoom. `--dpr 2` renders for a Retina screen. Pixel-art projects (the art bible says pixel art): add `--pixel` to every contact sheet and board — nearest-neighbor at whole scale factors, hard alpha edges, lossless output; a smoothed board hides exactly the defects pixel art has.

`game-art-direction` and `game-characters` ship richer boards (lineups with the approved cast, risky-region crops): `<skill-base>/../game-art-direction/scripts/size_board.py`, `<skill-base>/../game-characters/scripts/lineup_board.py` (owned by those skills; both take `--root .` and `--pixel`). Use them for approvals of looks; the contact sheet here is for fast batch overviews.

## 3. Review pages (images and audio)

```bash
python3 <skill-base>/scripts/review_page.py --root . art/review/YYYY-MM-DD_maren-r2.json \
  -o art/review/2026-02-01_maren-r2.html --open
```
Manifest: start from `templates/review-manifest.example.json`. Per item: id, label, the in-game moment, kind (`image` | `audio` | `video`), the current version (if one exists), variants A–D, and for images the real sizes; for audio a repeat count for frequent sounds (`repeat`, how it feels in play) and loop points for music (`loop`). Write `lang` and `ui` in the user's language when the user does not read English: `"lang": "es"` and `"ui"` with the visible labels (keys in the script header); the copied text keeps the English option words, so parsing stays the same.

The page is one offline HTML file (media embedded; `--link` keeps media as relative links for very large rounds). The user picks a take, "keep current" or "redo" per item, writes a note, presses **Copy choices** and pastes the text into chat:
```
round: maren-r2
maren.sheet (Maren turnaround): B — warmer lantern light
pip.idle (Pip idle): redo — the eyes read as angry
```
Save the pasted block unchanged to `art/review/<round>-choices.txt` (or `audio/review/…`), then parse it into verdicts (`gen_log.py update --verdict … --user-words "…"`). Never re-type the user's choices from memory; never pick on the user's behalf.

**Audio levels.** Listeners pick the louder take unless levels are matched. If `game-audio`'s measurement (`<skill-base>/../game-audio/scripts/audio_check.py`, owned by `game-audio`) gives LUFS-based gains, put them into the manifest as `gain_db` per variant; otherwise the page matches RMS levels in the browser to the current sound (or take A) and labels the result as approximate. Show the current in-game sound next to every take: it anchors the comparison even when it is never kept (in the source project "keep current" was never chosen across the whole set).

**Measurement labels are information, not filters.** Show "cuts off at the end", "fades out", "louder" on the page; never hide a take because of them. A take labeled "cuts off" was still the user's pick.

Rebuilding a page from the same manifest gives a byte-identical file; choices survive in the browser's local storage under the round id.

## 4. What to say with each result

One short block, in the user's language:
1. What it is (asset, take, model, cost of the job).
2. What you checked and found, **defects included**: "the left hand has four fingers; the background drifted slightly lilac (corner sample 240,224,247 vs 237,237,238)".
3. What is concept-only vs final.
4. A question with options and one recommendation: approve / redo with a stated change / solve in code.

Never call a set done without checking every image: "all 10 poses done" once turned into 4 accepted and 6 to rework when the frames were checked (alternating legs, one-handed grips, painted effects).

## 5. Defects: keep every take

- Run the asset checklist (in the requesting skill: characters, locations, items) before showing; fix logic-level defects first (wrong era prop, path hidden, text in the image) — they are not taste.
- Taste-level "defects" are the user's call. Never overwrite or delete a take; show original and redo side by side with the credits each cost. A loop the agent judged defective (a cloud hid the city) and redid for 8.75 credits was the one the user picked.
- Mark the verdict in the log only from the user's words.

## 6. After the verdict

1. `gen_log.py update --job-id … --verdict approved|rejected --user-words "…"`.
2. Approved files: copy (do not move) from `raw/` to `approved/` with a stable name; `game-art-direction` adds the job id to the canon block in the bible.
3. Every rejection → a rule in `docs/TASTE.md` with the user's words and the prompt words that caused it (see `references/prompt-craft.md` §8). For audio, record acceptance per round (in the source project: 6/11 → 5/5 → 83/97 → 14/14 as the rules converged).
4. Decisions that change the plan (a style shift, a cut, a model choice) go to `docs/DECISIONS.md` with the user's words verbatim.
5. Update the asset status in `design/asset-plan.md` (planned → generated → approved → integrated).
