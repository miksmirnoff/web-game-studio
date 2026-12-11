# Reviewing item images

Open before showing any item, tower, pickup or icon image to the user, and before any approval. Reporting format: `../game-studio/references/evidence-and-reports.md`.

## 1. Show first, then judge together

Show every result the moment it exists — inline image, contact sheet or review page — defects included (studio rule 6). Never describe an image instead of showing it. For several takes, build one grid (`python3 <skill-base>/../game-asset-generation/scripts/contact_sheet.py grid --root . ... --log docs/generation-log.jsonl`) or a review page (`review_page.py`, same owner) with the current approved version next to the new takes.

## 2. Per-image checklist (full size)

Logic-level problems are fixed before showing; taste-level ones are shown and decided by the user.

| Check | Level | What to look for |
|---|---|---|
| Reads as its type | logic | A ranged item has a long axis pointing one way and an emitter at the front; a slowing item shows how it acts; a pickup reads as "worth taking" (round, bright, simple) and differs from hazards in shape and color |
| Function | logic | Grip or mount point, feed path, aim direction, effect exit point; no parts without a job (an extra handle, an extra spool); the game version differs from the everyday object |
| Scale | logic | Size cue matches the canon (held item vs the holder's hand and forearm; tower about 3× its operator, or the ratio the user approved) |
| No person | logic | No hand, figure or face on an item sheet |
| No painted effects or text | logic | No beams, flashes, sparks, letters, numbers, logos; light only inside lamps and slits |
| Era and world | logic | Every part belongs to the setting's era and technology (example, fictional: brass, enamel, canvas, valves — no plastic, no screens) |
| Canon match | logic | Materials, colors and shapes match the canon block and the references; nothing leaked from another reference |
| Background | logic | Flat, the requested color, even corners (edit chains drift) |
| Artifacts | logic | Stray objects, duplicated rows, garbled symbols, extra parts; add recurring ones to the exclusions in the art bible |
| Silhouette distinct | taste | Differs from the other members of its family at cell size |
| Appeal, tone | taste | Serious or cute enough for the game's tone; the user decides |

## 3. At real size (no approval without it)

- Held items: `contact_sheet.py strip --root . ... --heights <desktop hero px>,<smallest-window hero px>` (from the roster's size table) on the map's darkest and lightest ground; the item must still read as its type at the smaller size.
- Towers and placeables: strip at the cell size of the smallest viewport plus `contact_sheet.py silhouette` for the whole family.
- Icons: the strip at 24, 32, 48 (and 64) px at 1× and 2×, as in `icons-and-ui-slots.md` §4.

Why: details that look great at 2k vanish at 36–48 px; a graphite item body disappeared on a phone and was switched to white.

## 4. Keep every take; the user's taste wins

Never overwrite or delete a take. When the agent thinks a take is defective and redoes it, show the original next to the redo with the credits already spent, and record the user's pick and reason. In the source project a take the agent called defective (8.75 credits to redo) became the user's pick. Rejected takes go to `superseded/` with the reason in the item file's "Rejected takes" table and the generation log.

## 5. Report shape for an item review

```
Verdict: <ready for approval / needs one edit / redo>
Image: art/items/<id>/raw/<file>.png (job <id>, <cost>)
Logic checks: type ✓, function ✓, scale ✓, no person ✓, no effects/text ✓, era ✓, canon ✓, background ✓, artifacts ✓
At size: art/items/_review/<id>-strip-v<N>.png — reads as <type> at 36 px on dark ✓ / on light ✓
Taste questions for the user: <one per line, each with a recommendation>
Decided myself — correct me if wrong: <list>
Checked / Not checked: <…>
```

## 6. Approval

Approval is per item and per image. Record: the approved file in `art/items/<id>/approved/`, its job id and the user's words in the item file's Approved images table and in `docs/DECISIONS.md`, the verdict in `docs/generation-log.jsonl`, and for sheets that get cut, the sha256.
