# Map design: schematic first, counts in code

Open this when you design a battle map, arena or any level where units walk a path, or when a generated map does not match its level data. Examples marked "Example (fictional)" use the plugin's made-up game Fog Watch (2D tower defense, harbor town, six nights): copy the method, never the content. Other genres: `references/genre-notes.md`.

## 1. Why the schematic comes before any paid image

Path length and pad count decide balance. In the source project the first schematic was rejected as "arena too short, too many pads" and became a three-lane snake of 36 road cells instead of 16, with 10 pads instead of 12 — at zero cost, because no art existed yet. Every later map followed schematic → style frame → user's ok → one generation. Free-form map art never matches a gameplay grid; fixing a balance problem inside a painting costs runs and credits, fixing it in a schematic costs a minute.

## 2. Level data is the single source

Write the level as data first: `design/locations/<id>.level.json` (format: `templates/level.example.json`). Once the game exists, the game's own level file becomes the source and the schematic renderer reads that file, so the schematic, the simulation and the overlay can never drift apart.

Fields:

| Field | Meaning | Notes |
|---|---|---|
| `grid.cols`, `grid.rows`, `grid.cell_px` | Grid size; cell size in the art's pixels | 21:9 landscape map: e.g. 15 × 7 cells |
| `paths[].cells` | Ordered road cells from entrance to goal | Steps only to a side neighbor |
| `paths[].joins` | A second route that merges into another | Ends on a cell of the joined path |
| `entrances`, `goal` | Where enemies enter; what they attack | Each with a `source` line |
| `pads` | Build spots with ids `P1…` | Never on road or separators |
| `props` | lever, trap, stash, hero_start, objective, other | Traps may sit on road; every prop has a `source` |
| `separators` | water, wall, void, cliff cells between road stretches | The image model needs them (see §4) |
| `targets` | `path_cells` range (or per route), `pads`, `pad_reach`, `min_touch_px` | Checked by the script |
| `playfield_viewport` | Smallest viewport area that shows the board, CSS px | From the smallest row of `design/viewports.json` |

Run:

```bash
python3 <skill-base>/scripts/render_schematic.py --root . design/locations/<id>.level.json --out art/locations/<id>/schematic
```

It prints an ASCII schematic, writes `schematic.png`, `schematic.txt`, `schematic-report.json`, and exits 1 on errors (merged lanes, pads on the road, gaps in a path, wrong counts, a path that does not reach the goal). Fix the data, rerun, and only then show the user.

## 3. The schematic checklist (tower defense and other lane maps)

- Main route length: about 30–40 road cells for a three-lane snake on a landscape phone map. Shorter routes leave no time to build; much longer routes make waves drag.
- Pads: about 10 for a mid-campaign map. More pads make placement meaningless; fewer make the map feel scripted. Pads within 1–2 cells of the road; several pads that cover two lanes create the interesting choices.
- At least one empty (non-road) cell between parallel road stretches. The first layout in the source project put two road rows side by side and they read as one wide road.
- A second entrance appears when the story adds a second front, not on every map.
- Lever, trap, objective, stashes and hero start each have a source line in the story or concept ("why does this object exist in this place?"). Drop anything without one.
- Touch: one cell at the smallest supported viewport must be a comfortable tap target, about 44 CSS px or more (WCAG 2.5.5 and platform guidelines). On a 667 × 375 landscape phone a 15-column board gives about 44.5 px and 16 columns would drop below 44 (on 844 × 390, 16 columns give about 53 px). This number constrains the grid before any art exists.
- Color-vision: pad rings and faction colors must differ in brightness or shape too, not only in hue (general practice).

Regenerate the schematic whenever pads or paths change. Move the old one to `schematic/old/` with its version and note the change in the schematic README.

## 4. Writing the route so the image model can draw it

Image models approximate layouts. Rules that made generation work first time on later maps of the source project:

- **Describe the route in words**, with features models draw reliably: roads along the frame's horizontals and verticals; turns named by thirds of the frame ("runs right along the top third, turns down, runs back left along the middle").
- **Separate road stretches with non-walkable features**: water (canals, harbor basins), walls, voids, cliffs, bridges over water. Weak separators such as awnings or market stalls let the model merge two parallel roads into a square or a loop.
- **One ground plane.** Each map is one wide image on one level. Two stacked levels under one fixed camera break readability, pathing and pad placement; when a story beat spans floors, pick the floor where the fight happens and put the rest in a cutscene. (A finale across a top floor and a roof became one top-floor map with the ceiling cut away.)
- **A steeper camera than the characters.** About 60° top-down orthographic for the board while character sprites stay in three-quarter view; the steeper angle makes the ground read like a game board. Fix the camera phrase and aspect in the art bible (21:9 at 2k is about 3100 px wide, enough for 1080p landscape).
- **Path visible end to end**: put this sentence in every map prompt — "The road is visible along its whole length from each entrance to the goal; nothing overlaps it; roofs, awnings and trees never cover it; buildings on the near side of the road are low." Elevated cameras let roofs hide the road, and the player can then neither read routes nor place towers.
- **The schematic is for approval and code, not for the model.** A flat schematic given as a secondary reference was redrawn in the model's own isometric perspective with a diagonal canal. If you do pass it as a reference, make it image 1 and still verify counts.

## 5. Board readability

- The road is the darkest, calmest surface: plain, no pattern, no glints, no props on it, the same tone on bridges.
- Pads are light, with a clear colored ring.
- Margins are darker, cooler and lower in contrast.
- Nothing on the board shines brighter than the characters; the board has no outlines that compete with units.
- Clear ground at stashes, hero start, lever and traps.
- Check a phone-size render: lane, pads and goal readable at a glance.

## 6. Counts belong to code

Models do not reproduce exact counts: runs in the source project returned 6–9 pads out of 10; an "add two pads" edit removed two or changed nothing; buildings covered the road. One district took 5 runs (about 20 credits) and still ended with pads overlaid in code, like most of the arenas.

So:

1. After every run, count pads, entrances, levers and traps against the schematic.
2. Stop rules (one table for this skill):

| Situation | Cap | Then |
|---|---|---|
| Edit to fix a count or a layout detail | 1 failed edit | Overlay in code |
| Whole-map regenerations converging on the target | 2–3 close results | Adapt the road to the picture or overlay in code |
| Same defect in a scene after edits | 2 attempts | Ask the user: code fix, accept, or a new direction |

3. Edits are good for removing objects and changing light; they are bad at adding objects at coordinates.
4. Overlay a missing pad cleanly: cut a pad sprite from the same image, place it over ground where a bench or crate was, give it its own shadow, match its light to a neighboring pad. A block copied from a neighboring passage reads as a patch.
5. Prove it: `render_schematic.py --overlay art/locations/<id>/approved/map-v2.png --crop x,y,w,h` writes `overlay.png` with the grid, road, pads and props drawn over the art. Show it to the user with the list of elements code will draw.
6. When the picture is close and the road can bend to it, change the level data to match the picture (then re-run the schematic checks and tell the user what changed in the route length).

## 7. Re-derive everything when a location changes

When a level moves to a new setting, walk every lever, trap, entrance, objective and boss ability and mark it fits / replace / remove. In the source project a traffic-light lever carried over onto a rooftop park, a boss threw cars on a map without cars, and wind turbines from another scene appeared on roofs; the user caught all of them after credits were spent. A dull venue was replaced so each arena became its local character's workplace — the place then justified its props.

## 8. Example (fictional): Fog Watch walk-through

Never copy these names or numbers into the user's files; the level data is `templates/level.example.json`.

1. Story frame says: night 3, the fog comes into the fish market from two alleys; the fishmonger asks Maren to save his stalls and oil barrels.
2. Level data: 15 × 7 grid, north-alley route 34 cells, east-alley route joining the middle lane (24 cells), 10 pads, the oil barrels as an objective, a lost lantern hidden in a corner, canal and sea wall as separators, smallest board area 667 × 375 (44.5 px per cell).
3. `render_schematic.py` → PASS; ASCII and PNG ready.
4. Style-frame paragraph written (night, warm lamps, cold fog, road darkest, pads light stone with a teal ring, an empty market, blank signs, lighthouse beam drawn by code).
5. ✅ CHECKPOINT: schematic image + ASCII + style-frame paragraph in one message; the user says "make the east alley longer". Data → v2, rerun, show again, the user approves; record D-0xx and the Locks row `checkpoint: fish-market schematic`.
6. Open the model guide, build the prompt with `canon.py`, check and lint it. ⛔ GATE-SPEND via `game-asset-generation`: one 2k run.
7. Result: 9 of 10 pads, road fully visible, a fiberglass speedboat in the canal (era miss). One edit: "replace the speedboat with a small 1950s wooden motor launch" (removing and replacing work). P7 drawn in code.
8. Overlay sheet shows data and picture coincide except P7 → recorded in the location sheet's accepted exceptions.
