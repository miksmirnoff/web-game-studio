# Asset agent brief — <asset id>

> One agent, one asset file. Launch only after ⛔ GATE-WAVE and only when the drawing kit, a worked example
> of this asset type and the preview tool exist. Example values are fictional.

**The user's words (verbatim):** «<…>»
**Model / effort:** <strongest tier for showcase art, otherwise mid tier / high>   **Max review rounds:** 3

## Inputs
- Approved concept: <art/items/lantern/approved/sheet-v3.png> (reference only — never embedded)
- Traced parts: <art/build/trace/lantern-*.json> (`trace_part.py`; one part per mask)
- Worked example to match in quality and conventions: <game/src/art/towers/example-tower.ts>
- Drawing kit: <game/src/art/kit/*> (read only)
- Target sizes: <field 36 / 72 / 110 px; close-up 256 px>; light direction <top-left>; palette tokens <…>
- Taste rules: `docs/TASTE.md` › Art (apply every line)

## You own
- <game/src/art/towers/lantern.ts>
- Review sheets in <art/build/review/lantern/> (never inside game/)

## Do not touch
- The kit, the registry generator, other asset files, field-size hash baseline, gameplay contract (height, emitter point, states, hitboxes)

## Checklist before reporting
- [ ] Silhouette matches the concept on the side-by-side sheet (concept | before | after)
- [ ] Readable at the smallest field size on the map's lightest and darkest ground
- [ ] Every state and tier drawn; tiers change the silhouette, not only the color
- [ ] Bake time and texture memory within the budget in `design/engine.md`
- [ ] Field-size hashes unchanged unless this asset's field sprite was the task
- [ ] No text, logos or numbers painted in (composited by code)

## Preview commands
- <node game/tools/preview.mjs unit lantern art/build/review/lantern/unit.png>
- <node game/tools/preview.mjs compare lantern art/items/lantern/approved/sheet-v3.png art/build/review/lantern/compare.png>

## Report
```json
{"summary": "", "files": [], "sheets": [], "done": [], "stubs_or_todo": [], "decisions": [],
 "budget": {"bake_ms": 0, "texture_kb": 0}, "not_checked": []}
```
