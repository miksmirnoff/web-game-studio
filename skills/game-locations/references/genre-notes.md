# Genre notes for locations

General practice (not from the source project). The source project was a 2D tower defense; the rules that carry over unchanged are: a schematic from data approved before paid art, countable and collidable things in code, era stated on every prop, code-drawn elements kept out of prompts, one master with derived states, and the living-background rules. What changes per genre is what the "schematic" is and which part of the picture the game actually reads.

## The universal split

| The image may hold | The code must hold |
|---|---|
| Mood, light, skyline, decoration, texture | Anything the player collides with, counts, steps on, taps, or must find |
| Non-interactive props | Interactive props (or a code hotspot laid over painted ones) |
| Parallax decoration | Platforms, hazards, pickups, lanes, puzzle cells |

If a rule of play depends on a pixel being in the right place, that thing is data plus a sprite, not part of a painting.

## Platformer levels

- **Schematic = a tile grid or a graybox in the level editor** (Tiled or LDtk are common free choices; many engines have their own). Approve it by playing it with placeholder blocks, not by looking at it.
- **Metrics first**: write the player's jump height and distance, run speed and the camera's visible area in tiles before laying out a level; every gap and ledge is measured against them. A gap one tile wider than the jump is an untested level.
- **Collision is tiles or shapes in data**, never pixels in a painted background. Paint and generate decoration around the collision layer.
- **Tilesets over one painting**: generate a tileset sheet (ground, edges, corners, slopes) with one approved style frame as image 1, cut it by script, test autotiling rules on a small room. Seamless tiles need a provider or tool that makes real seamless tiles; check edges by tiling 3 × 3.
- **Parallax layers must tile horizontally** or be wider than the scroll range. A layer whose content is cut by the image edge cannot scroll (same rule as edge-cut clouds). Test each layer tiled twice side by side.
- **Readability**: the gameplay band (where the player can be) has the highest contrast; backgrounds are darker or lighter and lower in contrast; hazards have a unique color or shape language used nowhere in decoration.

## Puzzle boards

- **The board is drawn by code entirely**: cells, pieces, highlights, counts. A background only frames the board.
- Schematic = the board size and the per-level layouts in data; prove solvability with a solver or a recorded solution (`game-testing`).
- Keep the board area calm and the frame decorative; reserve space for the move counter and hints in the schematic.
- Touch: the smallest cell at the smallest viewport is the binding constraint, as with tower-defense pads (about 44 CSS px).

## Runner tracks

- **Schematic = lanes and chunk templates**: number of lanes, chunk length, obstacle and pickup slots per chunk, difficulty tags. Procedural assembly picks chunks; art never decides where obstacles are.
- Backgrounds are parallax layers that tile seamlessly; the track surface is a tile or a code-drawn strip.
- Speed ramps change how far ahead the player must see: check that obstacles become visible early enough at top speed on the smallest viewport.

## Idle / clicker

- Few locations, seen for a long time: one main background with state changes (upgrades visibly change the place) beats many scenes. Plan the states as edits of one master.
- Tappable buildings or objects are code hotspots over the art, with their own highlight.
- Living-background rules matter more here, because the player stares at one screen for minutes: incommensurable periods, no visible repeat within ten minutes.

## Narrative / visual novel

- Backgrounds are the main location asset: few masters, many time-of-day and state edits, eye-level camera matched to standing sprites, a reserved text box zone. See `references/scenes-and-cutscenes.md`.

## Arcade (single screen)

- One arena per mode; the play area is code or tiles; the background frames it and must not compete with sprites. Spawn points and walls are data.

## 3D scenes

- **Schematic = a graybox blockout** in the engine: simple boxes for walls, floors, cover, spawn points and objectives, a navmesh for enemies, the camera rig placed. The user approves it by playing or by a short capture from the game camera.
- Generated images serve as concept art, skyboxes, matte paintings beyond the playable area and textures; models come from modeling, kits or image-to-3D (see `game-asset-generation`, image-to-3D adapter). Check scale against the player capsule.
- Lighting is part of readability: the path or objective is lit, the rest falls off.
- Performance budgets (draw calls, texture memory) are set in `game-engine` and checked by `game-performance`; a 3D location that looks right but misses the budget on a phone is not done.
