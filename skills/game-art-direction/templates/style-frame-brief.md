# Style frames — brief and GATE-STYLE board

> Saved as `art/style-frames/style-frames.md`. Frames live in `art/style-frames/`. Model: <from model-comparison.md>.

## Subject and moment (identical for every frame)

- Subject: <the main hero, standing, three-quarter front view, empty hands>
- Second element (optional cross-section): <one enemy + one tower + a strip of the night-1 map, composed into a mock game frame at 1920×1080>
- Same pose, same camera, same background in every frame — only the style paragraph changes.

## Frames (1–3)

| Frame | Direction (from the bible draft) | Style paragraph (exact text, draft block id) | Prompt file | What it cannot show |
|---|---|---|---|---|
| A | <picture-book gouache, warm lamplight> | `style-characters-a` | `art/style-frames/prompts/frame-a-v1.md` | <animation, fog effects (code)> |
| B | <…> | `style-characters-b` | | |
| C | <…> | | | |

## Board shown at GATE-STYLE

- Columns: current canon (if any) · A · B · C
- Rows: full size · real size on desktop (<100 px>) · real size on the smallest phone (<36 px>) · silhouette · mock game frame
- Built with: `python3 <game-art-direction>/scripts/size_board.py --root . art/style-frames/frame-a.png art/style-frames/frame-b.png ... --heights <100,36> --out art/style-frames/style-board-v1.png` (pixel art: add `--pixel`)

## Message to the user (in the user's language)

"Here are <N> style frames of the same moment, side by side at full size and at the size the player will see (<100> px on a laptop, <36> px on a phone). I recommend <B> because <one reason tied to the direction or readability>. Which one becomes the style of the game? You can also say what to change in one of them."

## Result

- Picked: <frame> · the user's words: «…» · decision: D-<nnn>
- Locks row per class in `docs/STATUS.md`: `| art/style-frames/<class> | v1 | GATE-STYLE | D-<nnn> | locked |`
- Rejected frames and why (→ `docs/TASTE.md` Art section): <…>
