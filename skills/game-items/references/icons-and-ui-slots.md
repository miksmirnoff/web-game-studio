# Icons and the UI slot inventory

Open in steps 10–11: icon families, readability at 24–48 px, and the inventory of every UI slot that shows item, tower, reward or character art.

## 1. Size classes decide the source

| Class | Rendered size at the smallest viewport | Default source | Why |
|---|---|---|---|
| card | ≥ about 64 CSS px (build cards, shop, reward and unlock cards, codex, dialogs) | approved concept art | the player looks at it; a code stand-in looks unfinished |
| mid | 25–63 px (upgrade buttons, ability buttons, inventory cells) | ask the user, with a screenshot and a recommendation | either can work; it is a taste call |
| hud | ≤ about 24 px (counters, status plates, tiny markers) | code glyph (SVG or canvas) | an illustration turns into noise; code stays sharp at DPR 2 |

- Why: the agent in the source project recommended code glyphs on goal cards to avoid paid runs; the user chose concept art (about 2 credits per image) and agreed to keep code glyphs in small HUD plates. Saving credits is not the agent's call — ask.
- Measure the size in the running build at the smallest row of `design/viewports.json` (example, fictional: 667×375), not in a design file.

## 2. Icon families: one sheet that references approved art

1. List the family's icons in the items index and their slots in `design/items/ui-slots.md`.
2. Build the prompt from `templates/prompts/icon-sheet.txt`: Image 1 = an approved sheet of the objects (item or tower family sheet) with the role "use it only for shapes, materials and colors"; N objects in one row (or a grid) on a flat background; the shared fenced `canon icon-block` from the items index; build it with `../game-art-direction/scripts/canon.py build --root . --kind item` after opening the model guide (`../game-asset-generation/references/prompting/<family>.md`).
3. Leave frames, badges, rings, numbers and states (locked, selected, disabled, cooldown) to code: one icon image serves every state.
4. Expect 1–2 runs per family. In the source project the first goal-icon sheet had defects (rings around a stopwatch, bits of towers leaking in) and the second was clean: 2 runs, 4 credits.
5. Fill `templates/icon-checklist.md` for every sheet before calling it ready.

Why one sheet: line weight, light direction and palette stay consistent across the family; referencing approved art keeps the canon.

## 3. Cut by script, guarded by a hash

```
python3 <skill-base>/scripts/icon_split.py hash --root . art/items/_icons/build/approved/sheet-v2.png
python3 <skill-base>/scripts/icon_split.py split --root . art/items/_icons/build/approved/sheet-v2.png \
  --out art/items/_icons/build/cut-v2 --names lantern,foghorn,beacon,oil --expect 4 \
  --expect-sha256 <hash from the line above, recorded in the item file>
```

- Example names (fictional) come from the plugin's made-up game; use the user's ids.
- Deterministic: the same sheet and parameters give the same files, so a regenerated sheet is cut the same way. `split.json` keeps the parameters for `game-build`.
- The hash guard refuses a sheet that changed after approval; cutting an unaccepted sheet ships unapproved art.
- Holes: light bevels that match the background must not be punched out, while the inside of a ring must be. Icons with big inner gaps needed `--hole-area 10000` instead of the 2,500 default in the source project.
- `--expect N` catches merged neighbors (lower `--join`) and specks (raise `--min-area`).
- Pixel-art projects (the art bible says pixel art): add `--pixel` — no edge blur, hard alpha, scaling only by whole divisors with nearest-neighbor, lossless PNG, palette sheets stay palette PNGs. `--resample nearest` alone keeps soft edges.
- Shipping exports (format, size, atlases) belong to `game-build`. In the source project icons were exported as webp at about 720 px, under 100 KB each.

## 4. Readability at 24–48 px

Build the test strip from the cut-outs on the game's own light and dark UI grounds, at 1× and 2×:

```
python3 <skill-base>/../game-asset-generation/scripts/contact_sheet.py strip --root . \
  art/items/_review/build-icons-strip-v2.png art/items/_icons/build/cut-v2 \
  --heights 24,32,48,64 --grounds "#EDE8DF,#1E2430"
python3 <skill-base>/../game-asset-generation/scripts/contact_sheet.py strip --root . \
  art/items/_review/build-icons-strip-v2@2x.png art/items/_icons/build/cut-v2 \
  --heights 24,32,48,64 --grounds "#EDE8DF,#1E2430" --dpr 2
python3 <skill-base>/../game-asset-generation/scripts/contact_sheet.py silhouette --root . \
  art/items/_review/build-icons-silhouettes-v2.png art/items/_icons/build/cut-v2 --height 48
```

(`contact_sheet.py` is owned by `game-asset-generation`.) Open each PNG with the Read tool so it renders inline, and show it to the user with the verdict per icon.

Pass criteria:
- At 24 px every icon is recognizable by its silhouette alone; at 32–48 px its main parts read.
- No part thinner than about 2 px at the smallest size; dark parts survive the dark ground and light parts the light ground (in the synthetic test of this skill a near-black icon vanished on the dark ground at every size).
- Icons differ in shape, not only in color; compare them in grayscale (general practice for color-vision deficiency).
- Silhouettes of one family do not collide (two round blobs are one icon to the player).
- Then place the icons into their real slots and screenshot them at the smallest viewport and on desktop: a strip passes, the slot is the final test.

Pixel-art games: draw icons at their native size (16, 24 or 32 px) or an exact integer multiple and scale by whole numbers with nearest-neighbor (cut with `icon_split.py --pixel`); never downscale a painted icon into pixel art (general practice).

## 5. The UI slot inventory

Wherever an approved concept exists for an object, show it in menus, cards, rosters and dialogs instead of a code-drawn stand-in, and crop each image by its own bounds.

- Why: code placeholders from the build stayed in the UI — "and crooked" — until the user sent ten screenshots. One crop template for all characters clipped more than half of the round avatars. One character's hair bun was cut off in a derived cut-out, so the original approved file had to be used. The fix touched many files and added images, late.

How to build it (template `templates/ui-slots.md`):
1. List every screen (`design/ui-spec.md` from `game-ux-ui`, or walk the build).
2. Find code stand-ins in the source: search for the drawing functions and placeholder names, e.g. `python3 <skill-base>/../game-locations/scripts/asset_usage.py --root . game --pattern "placeholder|drawTower|fallbackIcon" --md reviews/YYYY-MM-DD_slot-sources.md` (owned by `game-locations`; adapt the pattern to the code).
3. Screenshot each slot in context at the smallest viewport (through `game-testing`'s viewport walk, or by hand). One browser at a time, muted.
4. Fill size class, current source, whether a concept exists, target source, crop rule, screenshot, decision.
5. Run `python3 <skill-base>/scripts/item_check.py slots --root .`. Every error is either fixed or turned into a question for the user.
6. Build a contact sheet of all slot crops at phone and laptop size (`contact_sheet.py grid`) and show it before anything ships.

Crops: for round or square frames, crop each image from the opaque bounding box of the head (or the object), with a margin of at least 0.03 of the frame's diameter; check against the original approved file, not a derived cut-out. Avatar crops are produced by `game-build` (`../game-build/scripts/asset_crop.py`); this skill writes the crop rule per slot.

## 6. Replacing a kind of art everywhere

When the user asks to replace one kind of art (placeholders, AI art, video) on some screens, inventory every slot of that kind, mark each in scope or out of scope, and show the list before changing anything. Why: in the source project video backgrounds were replaced on the title and lobby but stayed in cutscenes that used the same backgrounds; the user found them after release. After the change, verify zero remaining uses (`asset_usage.py --expect-zero`).

## 7. Asking about a slot

Every question about a specific UI element comes with a crop of it in context, when the player sees it, and a recommendation — never internal component names. Why: questions about "branch buttons" and "goal icons" came back as "send screenshots, I don't understand", and the screenshots were late because the browser was busy with another check. Capture the crops before asking, while the browser is free.

## 8. Densities and formats

General practice (not from the source project):
- Raster icons: export at 2× the largest CSS size they are shown at (a 48 px slot → 96 px image), so DPR 2 screens stay sharp; let the browser downscale for DPR 1.
- Code glyphs: SVG paths or canvas drawing scaled by the device pixel ratio; one stroke width rule for the whole HUD.
- Keep the master cut-outs (about 720 px) in `art/`; generate shipping sizes in the build step.
