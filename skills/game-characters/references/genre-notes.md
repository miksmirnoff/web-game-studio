# Genre notes: where the character procedure changes

The procedure (roster → text concept → sheet → chain → lineup) holds for every genre. The source project was a 2D tower defense like the plugin's fictional Fog Watch; the notes below are general practice (not from the source project) for where the advice differs.

| Genre | What changes |
|---|---|
| Tower defense (like the fictional Fog Watch) | Many small units on one screen: silhouettes and family colors matter more than faces. Heroes ≈ 9 % of screen height, enemies smaller; portraits carry the personality. Enemy families × tiers keep the horde readable. |
| Platformer | One hero seen from the side for most of the game: the side-profile view of the sheet becomes the main reference, and the stand frame faces right. The hero is larger on screen (often 12–20 % of the height), so faces and hands are visible. Run, jump, fall and land poses need a clear silhouette per pose; side views are easier for image models than 3/4 steps, but in-betweens still come from the engine, a rig or an artist. |
| Runner | One hero, a few states (run, jump, slide, hit) and many obstacles: spend on the hero's silhouette at speed and on obstacle readability, not on a big cast. Customizable skins are common: plan masks or a rig from day one. |
| Puzzle | Often one mascot or none. The expression sheet matters more than poses (reactions to success and failure). Keep the mascot readable at icon size for the store page. |
| Idle / clicker | Many upgrade tiers of the same character or building: make tiers as palette swaps, masks or layered accessories in code, not as new generations. A small cast, many states. |
| Narrative / visual novel | Portraits and expressions are the main asset; full-body chains are optional. Use one portrait framing template for everyone, 6–10 expressions per speaker, and variants for outfits per chapter as edits of the approved bust. The speaker list is the roster. |
| Arcade | Tiny sprites (16–48 px): design the silhouette first and judge at the target size with `scripts/lineup_board.py --height 32`. Faces become a few pixels; color and shape carry identity. |
| Roguelite | Many enemy types: lean harder on families and tiers, recolors and accessory layers; give each family one readable telegraph pose. |
| 3D | The sheet becomes a modeling reference: orthographic front, side and back in a neutral A-pose, empty hands, plain backdrop, no perspective. Image-to-3D generators exist (`game-asset-generation` documents an adapter); expect to clean topology and rig in a 3D tool or an engine pipeline. Customization is done with materials and swappable meshes. The lineup is done with rendered turntables at the game's camera distance. |

## Pixel art

Two paths: design the character at high resolution with this skill, then redraw or convert it as pixel art at the target size (by hand, or with a pixel-art model that takes a reference); or generate directly with a pixel-art model at the target size and a locked palette. Either way: lock the palette (indexed colors), keep sprites at whole-pixel scales, disable smoothing in the engine, and judge at 1× and at the integer zoom the game uses (`lineup_board.py --pixel`). Turnaround sheets at sprite size are hard for most models; make each view a separate run with the previous approved view as Image 1.

## Very small screens

If the smallest viewport makes the hero shorter than about 32 px, simplify the canon: fewer garment pieces, a bolder signature shape, larger head ratio, and no details that rely on lines thinner than 2 px at that size.
