# Readability and art review at real size

Open this before showing any image for approval, before reporting a batch "done", and when you brief the `game-art-reviewer` agent.

## Why at real size

Full-resolution images that look great at 2k turn into mush at sprite size: dark and thin details vanish, similar enemies merge, and a dark coat merged with a dark map (a look decision in the source project was made on exactly this). Claiming "all 10 poses done" without a per-frame check hid alternating-leg errors, one-handed grips and painted effects; the status had to drop to 4 accepted and 6 to rework.

## Sizes

Take them from the art bible §9 (which takes the window sizes from the rows of `design/viewports.json`, smallest row first). Source-project reference for a 2D tower defense: hero ≈ 100 px tall at 1920×1080 (≈ 9 % of the height), ≈ 36 px on an 844×390 landscape phone; outline ≈ 1.5 % of figure height; card art ≥ ~64 px; HUD glyphs ≤ ~24 px. Platformers usually show the hero larger (10–18 % of the height); puzzle pieces 48–64 px.

## The board

```
python3 <skill-base>/scripts/size_board.py --root . <candidate.png>[@H] ... --heights 100,36 \
  --lineup art/characters/maren/approved/sheet-v1.png@100 art/characters/pip/approved/sheet-v1.png@40 \
  --light "#EDE8DF" --dark "#1E2430" --out art/review/<batch>-board.png --json art/review/<batch>-board.json
```

- Use the real map ground colors for `--light` / `--dark` when a map exists.
- The board shows each candidate at preview size, at every target height on light and dark ground, its black silhouette at the smallest height, and a lineup with approved cast members at their own heights (`@H`).
- The script warns when a figure's mean color nearly matches a ground (contrast < 1.5). Treat that as "check on the real map", not as a verdict.
- For many images at once (poses, icons), use `game-asset-generation`'s contact sheet: `python3 <skill-base>/../game-asset-generation/scripts/contact_sheet.py --help` (owned by `game-asset-generation`).
- Show the board inline, then 100 % crops of risky regions (hands, feet, held items, frame edges, face).

## Checklists

**Character sheet or frame**
- Same face, outfit and proportions as the canon block and the approved parent; heads tall within ~0.3 of the canon.
- Four views at one scale, feet together, empty hands, plain backdrop; no extra row of copies.
- Correct leg forward, both hands on a two-handed item, facing as asked (not mirrored).
- Era: nothing from the "not this" list; no costume or prop from outside the era the bible states (e.g. medieval or fantasy for a 1950s game).
- No text, logos, numbers, effects, cast shadows; no props leaked from references at the frame edges.
- Background color at the corners matches the parent (edit drift).
- Distinct from every approved cast member in the lineup (color, head, footwear, build); silhouette distinct at the smallest size.

**Item, tower, icon**
- Reads as its type at ~36 px on dark and light ground; thin parts thick enough; player items light enough.
- Function: grip point, feed path, firing direction clear; no stray parts; visibly different from the everyday object.
- No person, hand or character on an item sheet. No real-weapon look.

**Map or background**
- The path is visible end to end from every entrance to the goal; near-side buildings low; counts match the schematic (or are marked for code overlay).
- Board calmer and darker than units; nothing shines brighter than the characters.
- Logic: props belong to this place and era; no stairs to nowhere, no windows in the sky; nothing code draws is baked in.

**Every image — AI artifacts**
- Stray objects, garbled letters, extra people or limbs, duplicated rows, recurring artifacts from the bible's list.

## Style match across surfaces

When the user names several surfaces ("the cutscenes don't match the arenas and the UI"), compare every named surface — the source project once compared only two of three and the report missed the UI half. Make one side-by-side sheet at the same scale. Offer:
- Option A, cheap: a code-side fix (outline as a dark tint of the local color at partial strength instead of black, glow, vignette) with before/after crops on two frames.
- Option B, paid: regeneration with a cost estimate and a list of hand markup it would invalidate.
Decide any regeneration before hand markup. After implementing, write a divergence checklist: each feature of the approved option → implemented as shown / differently / not done, with before/after frames, and get the user's acceptance before the build ships.

## Agent review

Delegate a batch review to the `game-art-reviewer` agent (read-only): give it the batch folder, `design/art-bible.md`, the approved canon images, the target heights and the asset type. It returns a verdict per image with board evidence in `reviews/YYYY-MM-DD_art-review-<batch>.md`. Its verdicts are input for you and the user, not approvals: taste-level calls stay with the user; logic-level defects (wrong era, hidden path, text in the image) are fixed before showing.

Reports follow `../game-studio/references/evidence-and-reports.md`: verdict first, evidence (board paths, crops, numbers), Checked / Not checked.
