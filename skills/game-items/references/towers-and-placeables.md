# Towers, placeables and mechanisms

Open in steps 6 and 8 (towers, turrets, traps, fortifications, buildings, vehicles the player places) and at hand-off to `game-build`.

## 1. Scale and materials make a machine feel serious

If player-side units look toy-like against the game's tone, fix scale ratios and materials, not the object choice.

- Make the machine about 3× its operator's height (or the hero's, when towers have no operator). Build it in the heroes' gadget technology — the same materials, trim and light sources as their approved items — on a shared plinth, and keep the metaphor in one big signature object on top.
- Why: the first tower line in the source project was "too toyish for the sci-fi tone": each tower was only about twice its operator's height and the operator looked cheerful. Rebuilding took about an hour and 5 edits; the accepted family sheet (two rows of towers) took about a dozen iterations at about 3 credits each.
- Example (fictional): the lantern, foghorn and beacon stand about 3× Maren's height on square granite plinths with brass rims, in the "harbor kit" (cream enamel, brass, amber lenses). The lantern's signature object is the lamp in its cage, the foghorn's is the bell, the beacon's is a tall lens drum.
- Cozy or toy-like games may want the opposite: then write "toy-like" into the tower block on purpose and keep the ratio consistent.

## 2. One shared tower block, one family sheet, then single-tower edits

1. Write the shared block (the fenced `canon tower-block` in `design/items/index.md`): plinth, armor or panels, trim, glow color and where light comes from, operator position and size if any, height ratio, blank surfaces. It is inserted word for word.
2. Write one canon block per tower (`design/items/<id>.md`) with one main-object phrase and its parts.
3. Generate all towers of the family together on one sheet (`templates/prompts/family-sheet.txt`) with approved gadget or item sheets as references. Copy the template to `art/items/_family-<name>/prompts/family-skeleton.txt`, put one `{{canon:<id>}}` line per member where `{{slot:members}}` stands, open the model guide (`../game-asset-generation/references/prompting/<family>.md`), then build it with `python3 <skill-base>/../game-art-direction/scripts/canon.py build --root . --template art/items/_family-<name>/prompts/family-skeleton.txt --out art/items/_family-<name>/prompts/family-v1.md --family <family> --kind item --set ...` and run `canon.py check` and `prompt_lint.py` on the result.
4. Fix towers one at a time with single-tower edits on the approved sheet; track the background color through the edit chain.
5. Describe tier growth with numbers, not adjectives ("level 2 is about 1.2× the height of level 1 and adds a reflector hood"); "taller" alone is applied weakly.

- Why one sheet: towers generated separately or without references drift in scale, line weight and seriousness.
- Check before showing: same family, distinct silhouettes at cell size (`python3 <skill-base>/../game-asset-generation/scripts/contact_sheet.py silhouette --root .`), no real-weapon shapes, operator visible if there is one, tiers growing in one direction.
- Slicing: a sheet is sliced into one tile per tower with `scripts/icon_split.py split --root .` (a wide 4K family sheet sliced cleanly as a 4 × 2 grid in the source project). Record the accepted sheet's sha256 first.

## 3. Mechanism plausibility: can the player tell how it works?

Check every weapon, tower, trap and tool for functional logic — how it is held or mounted, loaded or fed, aimed, and where its effect leaves — remove parts with no function, and make the game version visibly different from the everyday object.

- Why: players read function from silhouette, and the user catches what the agent does not. Real rejections from the source project: "the catapult can't shoot, the belt blocks its view"; "unclear how the bucket picks up parcels"; "the 3D printer still looks ordinary"; "an extra spool on the side"; "an extra handle appeared on the shield".
- Before showing an item, answer the function-check table in its item file (grip or mount point, feed path, aim direction obvious, exit point of the effect, stray parts, difference from the everyday object). Fix by edit before presenting.
- Put the action chain into the prompt in plain words ("the conveyor feeds the parcel straight into the bucket at its end"; "the horn bell points forward and an air tank behind it feeds it through a curved pipe").
- Make the upgraded or weaponized version visibly different: an open frame, a three-axis arm, a long hot nozzle, a lens drum. If it still looks like the ordinary object, the player will not believe it fights.

## 4. The gameplay contract (hand-off to game-build)

Write it in each tower's item file and the build brief: footprint in cells, height in px at the reference viewport, the emitter point (where shots, beams or sound rings start) per facing, states (idle, active, cooldown, disabled, upgraded), aim directions if it rotates. Positions are data, never measured from pixels at run time.

When a tower family is redrawn later (in code, or with new art), freeze that contract:
- Freeze hitboxes, emitter points, heights, ids, forms, aim directions and states, and set numeric budgets for bake time, memory and draw time.
- Why: visual upgrades that move an emitter or change a height change gameplay. In the source project an automated check compared emitter point and height at many points per tower across all forms, 16 directions and several fire moments: no difference. Bake time went down about 10 %, memory up 9 % (worst ×1.14) against a +30 % budget, draw time under 0.04 ms against a 0.1 ms budget.
- Measure budgets as the minimum of about 12 rounds, base and new alternating in one process (separate runs on a busy machine differed by up to 2×).
- Revert any helper change that alters visible behavior beyond the request: a helper shrank flying projectiles to their on-tower size (40–50 % smaller) to match the concept; smaller projectiles read worse and nobody had asked. List remaining deviations for the user with a cost and a recommendation.

## 5. Redrawing a family in code: pilot kit, then parallel agents

For code-drawn towers or units derived from concept art (`game-build` owns the technique):
1. One agent builds a shared kit (common parts, palette, helpers) and one complete reference asset. In the source project this pilot took one agent under an hour.
2. Slice the concept sheet into one tile per asset (`icon_split.py split`).
3. Parallelize the rest — each agent in its own copy of the project, the kit frozen, the contract from §4 in the brief. Give each agent two or three towers.
4. Each agent returns a "concept | before | after" sheet plus an in-game-size row; the lead accepts or rejects each asset and moves files into the project.

⛔ GATE-WAVE before more than 3 parallel agents (count, models, effort, share of the usage limit, machine load). Rules: `../game-studio/references/agents-and-budget.md`.

## 6. Fortifications, traps and other placeables

- One fortification or trap with one upgrade (see `item-system.md` §8). Draw its intact, damaged and burned-out states as edits of one approved image, or in code.
- Objectives and lives (example, fictional: harbor lamps lit, dim, out) are placeables too: three states as edits of one image, readable at their real size from the map camera.
- Build pads, levers and markers belong to the map's data and are drawn by code over the background (`game-locations`). A pad must be a comfortable tap target on touch screens (about 44 CSS px at the smallest viewport — general practice).

## 7. Other genres

- **Strategy and builders:** buildings follow the same rules: one shared base block, a family sheet, footprint and entrance as data, construction stages as edits.
- **Vehicles (racers, runners):** side view plus the game camera on one sheet; wheels and moving parts as separate layers if code animates them.
- **3D games:** the item sheet becomes the brief for a modeller or an image-to-3D run (adapter in `game-asset-generation`); the contract (pivot, emitter point, scale in meters) is written before modeling.
