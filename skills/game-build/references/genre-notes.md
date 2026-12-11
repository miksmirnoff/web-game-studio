# Genre notes for the build

The skill's defaults come from a 2D tower defense with a story (Fog Watch is the fictional example). Where another genre changes the slice or the conversion work, follow the line below. Mostly general practice (not from the source project).

| Genre | Vertical slice | Conversion and build differences |
|---|---|---|
| Tower defense / strategy | One map, 2–3 enemy types, 2 towers, one full battle with every wave, win and loss | Field units and towers code-drawn or rigged (rotation, tiers); maps raster with pads and paths overlaid by code from level data; headless bots from the first milestone |
| Platformer | One level start to finish with the full core move set, one hazard type, checkpoint, death and restart | Tilesets (Tiled or LDtk data, autotiling) and sprite-sheet animation are common; collision boxes in data, never derived from art each frame; jump and coyote-time constants are tuning values with one resolver (starting points, general practice: coyote time and jump buffer about 0.1 s, jump cut on release, a camera dead zone with a little look-ahead, snapped to whole pixels in pixel art; the user tunes them at GATE-SLICE); trim frames with one shared anchor per animation (`asset_crop.py trim`) |
| Puzzle | 5–10 puzzles covering the core rule and one twist, plus the hint path | A solver or validator script proves each level is solvable before art; art is mostly icons and tiles at small sizes — code glyphs often beat paintings |
| Runner / arcade | One full run with death, score, restart in under 5 s | Seeded spawn tables; frame-time budget first; parallax layers at fractional coordinates (whole logical pixels in pixel art); very short SFX in one sprite |
| Idle / clicker | The first 10 minutes of progression, including one prestige-like reset if designed | Numbers dominate: one resolver per formula, big-number formatting, offline progress with a clamped clock; icon families cut from one sheet (`game-items`) |
| Narrative / visual novel | Intro plus one chapter with one choice and its consequence | Portrait kit over few backgrounds is the main pipeline (`asset_crop.py portrait`, blink and talk bands); the text hook `__game.goto(screen, {line})` is mandatory for line capture; saves per choice |
| Card / deck builder | One encounter with a starter deck, one reward pick; the simulation is commands and events (turns), no ticks | Card art through per-image crops into a fixed card frame (`asset_crop.py avatar --frame square` or a card-frame box); text fit at the smallest card size is a test, not a hope |
| Pixel art (any genre) | As the genre | Draw or generate at native resolution; every `asset_crop.py` call with `--pixel` (nearest-neighbor, whole-number scales, hard alpha, lossless, palette kept); never downscale paintings into pixel art; in the game, integer scaling and smoothing off (`../game-engine/references/architecture-contract.md` §2.4) |
| 3D | One scene with final camera, controls and one interaction | glTF/GLB pipeline and budgets in `3d-pipeline.md`; meshes from approved orthographic views; KTX2 textures on phones |
| Multiplayer / backend | Out of scope of this plugin's defaults | The deterministic simulation still helps (lockstep, replays); hosting and accounts need their own decision with the user |

For every genre: the slice is played by the user before balance, QA fan-outs or polish (`GATE-SLICE`), and every shipped file goes through the asset registry.
