# Script package v<N> — <scope, e.g. "cutscenes C0–C7 and night 1 hints">

> The reviewable script for one round. The user reads this, not the code. Nothing here goes into `strings.csv` as approved, or into code, before the user says yes. Summary and questions in the user's language; lines in the game's language.
>
> Example rows mentioning Fog Watch are fictional: replace them with the user's own content; never keep them.

Date: <YYYY-MM-DD> · Based on: design/story.md v<N>, design/script/text-style.md v<N>, docs/GLOSSARY.md · Lines: <total> (<new> new, <changed> changed, <user-owned untouched>)

## 1. What changed and why (3–6 bullets, in player terms)

- <e.g. The intro now says what the Murk wants and what happens to the fleet if the lighthouse goes dark.>

## 2. Questions for the user (numbered, each with a recommendation)

1. <question> — I'd take <option>, because <reason>.

## 3. Facts I invented — confirm or strike each

Nothing in this list ships without a yes. For every detail that is not new, the source is given.

| # | New fact | Where it appears (line ids) | Does the game show it? | Keep? |
|---|---|---|---|---|
| 1 | <e.g. Maren's grandfather built Pip> | c0.04, card.pip | portrait only | ? |

## 4. Structural counts before / after

Paste the table from `python3 <skill-base>/scripts/text_tells.py --root . compare <old> <new> ...`. Say which metric the rewrite targeted and which did not move.

| Metric | Before | After | Target |
|---|---|---|---|
| two_short_lines | | | <= 10% |
| colon_reveals | | | <= 10% |
| do_x_and_y | | | <= 10% |
| quip_tails | | | <= 5% |
| repeated_ngrams | | | 0 |
| sentence_cv | | | >= 0.45 |

## 5. Block 1 — cutscenes in play order

Paste `python3 <skill-base>/scripts/strings_check.py --root . export --format play-order --kinds dialogue,narration ...`, one table per scene. Context column: what is on screen and what triggers the line.

## 6. Block 2 — battle, hub and other character lines

## 7. Block 3 — hints and tutorial lines

Each hint names what to press, when, and what happens.

## 8. Changes to the user's own lines

| id | Was | Now | Why |
|---|---|---|---|

## 9. Placeholder legend

| Placeholder | Meaning | Longest value used in checks |
|---|---|---|
| {keeper} | <the player-entered name> | 20 characters |

## 10. Checks run

- strings_check.py: <verdict line>
- text_tells.py: <verdict line>; top patterns fixed: <list>
- Read aloud in play order: <done / by whom>
- Independent read (game-copy-editor): <verdict, report path>

Not checked: <e.g. lines in the running game at 667×375 (after injection); the user's own detector>
