# Review checklist for location art

Run this on every generated or edited location image before the user sees it, then show the image anyway — defects included — with your findings. The `game-art-reviewer` agent (owned by `game-art-direction`) can run it independently; it reports and never fixes. Report format: `../game-studio/references/evidence-and-reports.md`.

## 1. Before showing: inspect at full size

Logic-level problems (fix or flag before presenting; the user should not be the one to find them):

- [ ] **Path** (maps): trace the road from every entrance to the goal; nothing covers it; near-side buildings are low.
- [ ] **Counts** (maps): pads, entrances, levers, traps, stashes vs the schematic. Missing ones → code overlay list.
- [ ] **Lanes**: parallel road stretches stay separate; no merged square or loop.
- [ ] **Era**: every prop in the world's version; "would a stranger date this image to the game's era?"
- [ ] **Logic**: entrances lead somewhere; no stairs into the sky; roofs where roofs belong; no windows hanging in the sky; nothing from another location carried over.
- [ ] **Code-drawn elements absent**: no baked portal, beam, UI frame, logo, pad ring that the code also draws.
- [ ] **Empty zones** kept: sky for effects, bottom third for text.
- [ ] **Recurring artifacts** from the art bible's list absent; garbled letters, extra people or limbs, duplicated rows, wrong background color.
- [ ] **Camera** matches the bible (maps) or the sprite placed on it (scenes).
- [ ] **Scale**: figures against doors and furniture; no foreground junk band.
- [ ] **Style**: line weight and color, shading, palette match the bible's layer and the neighboring approved locations at 100 %.
- [ ] **Must-keep story elements** present (redos, upscales).

Taste-level observations (a cloud that hides part of the city, an unusual color): note them, do not "fix" them; let the user decide.

## 2. How to show

- Inline image at once; for several takes a review page or contact sheet (`../game-asset-generation/scripts/review_page.py`, `../game-asset-generation/scripts/contact_sheet.py`, owned by `game-asset-generation`).
- Side by side: schematic | generated map | overlay. For redos: original | redo, with the credits already spent.
- A phone-size crop next to the full image (the board must read at a glance on the smallest viewport).
- Living backgrounds: a GIF or short clip, plus the `scene_audit.py` verdict.
- One question per screenshot, each with a recommendation. Never use internal component names without a crop of the element in context.

## 3. Decide the next step (recommend one)

| Finding | Recommendation |
|---|---|
| Close enough; a few pads missing | Accept; overlay in code; record the exception |
| Era or logic miss on one object | One edit: remove or replace that object |
| Road hidden or lanes merged | Regenerate once with stronger separators and the visibility sentence; after 2–3 close results, adapt the data or overlay |
| Manner drifted (redo / upscale) | Redo from the accepted file as image 1 with the manner described from it |
| Surfaces disagree (arena vs cutscene vs UI) | Probe option A (code fix) vs option B (paid regeneration) on two frames |

## 4. After the user's verdict

- Approved file → `art/locations/<id>/approved/` (never overwrite; keep every take in `raw/`).
- Verdict, the user's pick and words → generation log (`../game-asset-generation/scripts/gen_log.py --root .`, owned by `game-asset-generation`) and the location sheet's takes table.
- Every rejection reason → `docs/TASTE.md` as a rule; the same reason twice → also a line in the art bible.
- An accepted break of a bible rule → the bible's accepted-exceptions list, so later agents do not "fix" it.

## 5. Audit report template (scenes, living backgrounds)

`reviews/YYYY-MM-DD_location-audit-<id>.md`:

```
Verdict: <PASS | FAIL | PASS with exceptions> — <one line>

| Severity | What | Where (screenshot path) | Fix cost | Removal cost | Invalidated by a pending decision? | Recommendation |
|---|---|---|---|---|---|---|

Readers covered: <title, night-3-intro, ending>
Viewports covered: <every viewport of the matrix, e.g. 1920×1080 … 667×375>
Checked: <...>
Not checked: <...>
```
