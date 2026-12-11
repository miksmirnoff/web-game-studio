# Roles, ranks and "one shape means one thing"

Open this at step 4 (elements by screen), step 5 (roles and ranks tables) and in audit pass 2.

## 1. Why roles come before styling

Players read shape before words. If a title, a character's name and a "change character" button are all drawn as the same raised plate, players tap the title and cannot find the main action. In the source project the first audit measured sizes, overlaps, contrast and text length on every screen, fixed every measurable problem — and the user still found the screens confusing: buttons of different importance had one size and one color, and titles looked like buttons. The audit had never asked what each element *is*. Fixing hierarchy afterwards took a separate pass of about a dozen edits. Writing the roles table first costs an hour.

## 2. The vocabulary (fixed; scripts read it)

| Role | What it is | May look pressable? |
|---|---|---|
| `button` | Does something when pressed. Has a rank. | Yes — the only role that may |
| `heading` | Names the screen or a section | No |
| `label` | Explains or names something; body text | No |
| `status` | Shows a value that changes: counters, timers, lives, currency, cooldowns | No |
| `selected` | Marks the chosen option among several | No (it marks a button that is chosen) |
| `decor` | Logo, art, brand plate, ornaments | No (an outbound brand link is a `button` with rank `service`) |

Ranks (buttons only):

| Rank | Use | Form | Per screen |
|---|---|---|---|
| `primary` | The one action the screen exists for: Play, Continue, Retry, Start night | Largest, brightest fill | Exactly one on menu and card screens; at most one on play screens |
| `secondary` | Useful alternatives: Settings, Map, Upgrade | A distinct second color, smaller | Any |
| `service` | Navigation and housekeeping: Back, Close, Credits, outbound links | Dark or ghost, small | Any |
| `destructive` | Loses progress or data: Quit level, Reset save, Sell | Danger color; a second tap within 2 s confirms | Any |

A close cross only closes a dialog. Leaving a screen uses an exit or back icon. One icon means one action everywhere in the game.

## 3. One shape means one thing

Write the roles table in `design/ui-spec.md` §6 before any screen is styled. Each role owns one visual form and no other role may borrow it. A good default set (adapt to the art bible):

| Role | Form |
|---|---|
| button | Raised slab with a fill and an edge; hover = fill change; pressed = shifts down |
| heading | Text without a plate; larger size, display face |
| label | Plain text in the body color |
| status | Flat pill or chip with an icon or unit, no raised edge |
| selected | An accent edge stripe or a check mark on the chosen button — never the primary-action color |
| decor | Art only; no hover reaction, no hand cursor |

Taste notes from practice, worth asking about once: thin 1 px outlines and hover borders around cards often read as "AI-made"; state shown with a fill change and an edge marker reads better. When a short window runs out of space, compress secondary blocks (legends, captions) instead of rearranging the main content.

## 4. Inventory format

For each screen of the inventory, one block in `design/ui-spec.md` §5. Example (fictional, Fog Watch — do not copy into a project):

```
### Screen: hub
| Element id | Role | Rank | Text or content | Shape (variant) | Notes |
|---|---|---|---|---|---|
| hub.start | button | primary | Start night | slab-primary | first Tab stop |
| hub.map | button | secondary | Map | slab-secondary | |
| hub.oil | status | — | Oil 120 | pill + oil icon | number always with its icon |
| hub.name | label | — | Harbor | — | not a plate |
```

Element ids are `<screen>.<name>`, stable across versions (audits key findings by them).

## 5. Making roles measurable in the build

The DOM cannot tell a title from a button by itself. The spec asks the build (`game-build` puts it into `design/build-brief.md`) to mark every UI element. Example (fictional):

```html
<button data-ui-id="hub.start" data-ui-role="button" data-ui-rank="primary">Start night</button>
<h2 data-ui-id="hub.name" data-ui-role="heading">Harbor</h2>
<div data-ui-id="hub.oil" data-ui-role="status">Oil 120</div>
<img data-ui-id="title.logo" data-ui-role="decor" data-ui-case="exempt" alt="Fog Watch">
```

`scripts/ui_probe.js` reads these attributes; elements without them get a guessed role and the report says so. For UI drawn on a canvas, the DOM sees nothing: `window.__game.state().ui` returns `[{id, role, rank, text, x, y, w, h, slab}]` in CSS pixels and the probe merges it (the hook is registered in `../game-engine/references/debug-contract.md` §1.1; the plugin's fixture implements a minimal one). Without it canvas screens are judged by eye from the screenshots — say so under "Not checked"; with zero measured elements `ui_report.py` returns NOTHING MEASURED. The wording both the spec and the build brief carry is the UI build contract paragraph of `templates/ui-spec.md` §5.

## 6. Questions for every screenshot (audit pass 2)

1. What is clickable here? Does anything that is not clickable look clickable?
2. What is the one main action? Is it the largest and brightest button? Is there exactly one?
3. Can you tell the ranks apart without reading the words?
4. Does any shape mean two things on this screen or across screens (a pill that is a counter here and a button there)?
5. Is the selected option marked without borrowing the primary color?
6. Does every number carry a unit or an icon (time, charges, cost, bonus)? Four different meanings in identical yellow plates confused players in the source project.
7. Does the first Tab land on the primary action? (On a title screen it once went to an outbound logo link.)

`ui_report.py findings` measures 2–4 and 7 for DOM elements (`primary-count`, `looks-pressable`, `ranks-look-same`, `button-flat`, `first-focus`); questions 1, 5 and 6 and all canvas UI need your eyes on the screenshot.

## 7. Clear violations vs taste

Fix clear violations once the pass is approved: a title on a plate, two primaries, a counter styled as a button. List the ambiguous ones under "To decide with the user" instead of changing them silently — for example all prices styled as primary in a shop, colored banners over the playfield, or whether HUD labels under icons stay after onboarding.

## 8. Recurring components

The logo lockup, buttons, cards and dialog frames are single shared components with a scale parameter. When one is reused or changed, screenshot the screens that should not change, before and after, and compare them (`../game-testing/scripts/visual_diff.py`, owned by `game-testing`). In the source project an end card reused the title's lockup as a shared component and the title's screenshots stayed byte-identical — the proof that nothing else moved.

## 9. Screen patterns that worked

- **Character or loadout select:** one character in frame, large, with arrows, swipe, arrow keys and indicator dots — not a row of small figures over a busy background (the row "blended into the background"). Slide and fade the outgoing figure in about half a second.
- **Focus panels:** blur and dim the backdrop behind a character showcase or an inspection panel; restore it on close. Use a multi-step downscale with a smooth kernel — a block-average blur shows squares. Check at 100 % zoom in a GPU browser.
- **Cutscene overlays:** dialogue windows, portraits and text boxes either fully clear the scene's focal object or fully cover it on purpose. A dialogue window once half-hid a landmark, whose edge peeked out and looked like a layout bug.
- **Empty slots** look intentionally empty (icon + label), never like a failed image.
