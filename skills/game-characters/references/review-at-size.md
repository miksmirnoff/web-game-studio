# Review at real size: lineups, silhouettes, checklists

Open before any approval and before reporting anything as done. Paths are relative to the skill base.

## 1. Why real size

Full-resolution images that look great at 2k turn into mush at sprite size: dark and thin details vanish, similar enemies become indistinguishable, and a dark coat merges with a dark map (one look choice in the source project was decided on exactly this). Claiming "all 10 poses done" without a per-frame check hid alternating-leg errors, one-handed grips and painted effects; the status had to be lowered to 4 accepted and 6 to rework.

## 2. The lineup board

```
python3 <skill-base>/scripts/lineup_board.py --root . --out art/characters/_lineup/lineup-v3.png \
  --height 136 --height 48 --dark "#1E2A33" --zoom 3 --iou --rel wisp=0.6 --rel crawler=0.8 \
  --view maren=2 --view pip=2 \
  maren=art/characters/maren/approved/sheet-v1.png \
  pip=art/characters/pip/approved/sheet-v2.png \
  wisp=art/characters/wisp/approved/sheet-v1.png \
  crawler=art/characters/crawler/approved/sheet-v1.png
```

Example values (fictional): ids, heights and colors come from the plugin's made-up game; use the user's roster.

- Heights: the hero's unit height from the roster's size table, on desktop and on the smallest viewport. Every figure is scaled to that row height unless `--rel` says otherwise: `--rel wisp=0.6 --rel murk-heart=2.5` draws a small enemy at 0.6× and a boss at 2.5× the hero, so relative scale reads as in the game. Take the multipliers from the roster's size table.
- `--dark`: the darkest tone of the map or background where the characters stand (from `game-locations` or the art bible). Light ground shows outline weight; dark ground shows what disappears.
- `--view N`: picks the N-th figure from the left of a sheet (1 = front, 2 = three-quarter front: the view the player sees most in a side-on or isometric game).
- `--zoom 3`: an enlarged copy of the smallest size, clearly labeled as not real size, for discussing pixels.
- `--pixel`: pixel-art projects (the art bible says pixel art) add it — nearest-neighbor only, each height rounded down to a whole multiple or divisor of the sprite (the factor is printed), hard alpha, lossless board.
- `--iou`: pairwise overlap of black silhouettes at the smallest size. A heuristic only, not a pass/fail rule: a value close to 1 means two figures share a silhouette; check those pairs by eye.
- The board is for the user and the agent; view it at 100 % zoom. Show it inline. It is not a game asset.

Build a board after every approved sheet and before every look approval, with the whole approved cast. Save versions as `lineup-v<N>.png` and list them in the roster.

## 3. Per-image checklist (sheets and look approvals)

- [ ] Same face, hair, outfit and colors as the canon block (read it next to the image)
- [ ] Four views, same scale, eye level, feet together, arms slightly away, both hands empty
- [ ] Plain light backdrop; corner colors match the parent's (sample them)
- [ ] No text, letters, numbers, logos, effects, floor or cast shadow
- [ ] Era reads right (no medieval or fantasy drift unless intended)
- [ ] Heads tall measured: within half a head of the target
- [ ] Readable at the smallest size on dark and light ground; thin parts thick enough
- [ ] Silhouette differs from every other cast member at the smallest size
- [ ] Every detail has its reason in the character file
- [ ] Pixel size and aspect ratio match what was requested

## 4. Per-pose checklist (chain frames)

Crop and enlarge the risky regions: hands, feet, held item, frame edges.

- [ ] Correct leg forward; legs not mirrored
- [ ] Both hands on the item where the pose needs it; item in the expected hand
- [ ] Facing as asked (relative to the frame)
- [ ] No painted effects (flash, beam, glow beyond the item's own calm light)
- [ ] Same face and outfit as the sheet; no leaked props from references at the frame edges
- [ ] Plain backdrop, same corner color as the parent
- [ ] Silhouette changed enough to read as a different pose at the smallest size

## 5. Reading the lineup

| You see | Do |
|---|---|
| Two figures only differ by color | change headgear, footwear or build in head units, not the outfit |
| A figure vanishes on dark ground | lighter held items and edges, thicker outline, a rim light in the style paragraph |
| The elite reads as the regular | new sheet with a bigger body (see `enemies-and-variants.md`) |
| Faces turn into noise at the smallest size | simplify the face recipe: larger irises, fewer lines |
| A boss looks like a regular | different body type or scale, not only color |
| Hands read as broken claws | mitten hands with a hint of fingers |

Make thin parts thicker and held items lighter than looks natural; a stronger enemy must be visibly taller or wider.

## 6. When the user says "nothing changed"

Do not argue and do not re-run. Confirm, with a screenshot or the file name:
1. Which screen or asset they mean (battlefield unit, portrait, card, cutscene). A code-drawn battlefield unit does not change when the concept image changes.
2. Which file the game actually loads for that surface (the asset registry in `game-build`), and whether it is the approved one.
3. Whether they see the new build (browser cache, an old deploy, another tab).
4. Whether the change is visible at that size at all.
Then show before and after side by side at the size they look at.

## 7. Reporting

Verdict first, then evidence (board path, checklist results, numbers), then "Checked / Not checked", per `../game-studio/references/evidence-and-reports.md`. Never describe an image instead of showing it.
