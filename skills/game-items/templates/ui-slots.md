# UI slot inventory — <Game title>

> Version: v<N> · Measured on: <smallest row of design/viewports.json, e.g. 667×375> and <main desktop, e.g. 1300×750>
> Every place in the UI that shows item, tower, reward or character art. Written in the user's language; ids in English.
> Check it with `item_check.py slots --root .`.
> Rows in angle brackets are fictional examples (Fog Watch): replace them, never keep their content.

## How to fill

1. List every screen from `design/ui-spec.md` (or walk the build) and every slot on it that shows art: build and upgrade cards, shop, inventory, reward and unlock cards, codex, roster, dialog portraits, HUD counters, map markers, tooltips.
2. Measure the rendered size in CSS px at the smallest viewport (the smallest number decides the class). Size classes: **card** ≥ 64 px → concept art; **hud** ≤ 24 px → code glyph; **mid** 25–63 px → ask the user with a screenshot and a recommendation.
3. `current source`: `concept` (approved concept art), `code` (code-drawn stand-in or glyph), `placeholder` (temporary art from the build), `missing` (empty or generic).
4. `concept exists`: yes when an approved image of this object exists anywhere in `art/*/approved/`.
5. Screenshot each slot in context (a crop with the surrounding screen) into `reviews/shots/`. Ask about slots only with the crop, never with component names.
6. `decision`: the decision id and the choice, when the user decided (or when the class needs a decision).

## Slots

| slot | screen | rendered px | size class | current source | concept exists | target source | crop rule | screenshot | decision |
|---|---|---|---|---|---|---|---|---|---|
| <build card: lantern> | <build menu> | <72> | <card> | <code> | <yes> | <concept> | <trim to opaque bounds, 6 % margin> | <reviews/shots/build-menu-667.png> | <D-031 concept art> |
| <HUD: oil counter> | <battle HUD> | <18> | <hud> | <code> | <yes> | <code> | <—> | <reviews/shots/hud-667.png> | <—> |
| <dialog portrait: maren (round)> | <cutscene> | <56> | <mid> | <placeholder> | <yes> | <concept> | <per image: opaque head bounds + 0.03 of the diameter> | <reviews/shots/dialog-667.png> | <D-032 concept, round crop> |

## Contact sheet

After every change: all slots on one sheet at phone and laptop size (`../game-asset-generation/scripts/contact_sheet.py grid`, owned by `game-asset-generation`), shown to the user before shipping. Path of the latest sheet: `<art/items/_review/slots-v<N>.png>`

## Replacing a kind of art

When the user asks to replace one kind of art (placeholders, AI art, video) on some screens, list every slot of that kind here, mark it in scope / out of scope, and show the list before changing anything.
