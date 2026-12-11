# Asset plan — <Game title>

> Status: draft | locked at a checkpoint (D-<nnn>) | re-checked against engine.md v<N> · Version: v<N>
> Engine family (Core Lock): <e.g. 2D Canvas, code-drawn units> · Viewports: <desktop 1920×1080; smallest phone 844×390>
> Example (fictional): filled rows come from the plugin's teaching game; replace them.
> Rule: mass production of final assets starts only after `design/engine.md` is locked and this plan was re-checked against it.

## 1. Asset classes × method

| Asset class | Method (code / raster final / raster reference / sprites / video / 3D) | Final or reference | Reason | Real size (desktop / phone) | Weight budget | Code fallback |
|---|---|---|---|---|---|---|
| Maren, Pip (battle) | code-drawn from traced sheets | reference | many states; outfit color is customizable | 100 px / 36 px | — | yes (it is code) |
| <class> | <…> | <…> | <…> | <…> | <… KB each> | <…> |

## 2. Customizable attributes

| Attribute | Screens that show the player's version | Rendering (code / rig / recolor mask) |
|---|---|---|
| <outfit color> | <battle, roster, victory card> | <code> |

## 3. Surfaces inventory

| Surface | Shows | Art or code | Size class (card ≥ 64 px / HUD ≤ 24 px / full screen) |
|---|---|---|---|
| <roster card> | <heroes> | <concept art, cut out> | <card> |

## 4. Asset list

| Id | Class | Method | Final / ref | Size (px) | Aspect | Transparency | Framing template | Count | Model | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| maren-sheet | character | raster reference | ref | 2k | 4:3 | flat backdrop | four-view turnaround | 1 | <model> | planned |

Status values: planned · prompt ready · generated · approved · integrated · cut.

## 5. Vertical-slice set

The smallest art for one playable level; nothing else is produced before GATE-SLICE.

- <maren, pip, fog family 1 (regular + elite), 2 towers, night-1 map, card icons for the 2 towers>

## 6. Budget

| Block | Runs | Measured unit price (date, model) | Retry factor | Total | Cap in docs/BUDGET.md |
|---|---|---|---|---|---|
| Slice set | <n> | <… credits, as of …> | ×2 new designs / ×1.25 routine | <…> | <…> |
| Full set (after GATE-SLICE) | <n> | <…> | <…> | <…> | <…> |

## 7. Cut list

| Item | Saves | Cost of cutting (what the player loses) | Status |
|---|---|---|---|
| <gender variants invisible at 36 px> | <n runs> | <…> | proposed / cut by the user (D-…) |

## 8. Layers and approvals

| Layer | Contents | Approved (decision) |
|---|---|---|
| Style frames | <…> | <D-…> |
| Characters | <…> | |
| Items and towers | <…> | |
| Locations | <…> | |
| Motion | <…> | |

## 9. Open questions

- <…>
