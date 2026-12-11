# One letter-case register, one switch

Open this at step 5 (the case question) and in audit pass 3.

## 1. The rule

Capitals everywhere or nowhere. Every heading, label and button takes its case from one design token; strings are stored in their natural sentence case; exceptions are explicit and few.

Why: in the source project dozens of CSS rules set capitals one by one while neighboring labels in the same font showed as written; a walk found about three times as many labels in forced capitals as written ones, and the mix "read as an accident". Forcing capitals then collided with a lowercase brand spelling inside a button (a capitalized verb next to a lowercase brand looked like an error), and dropping capitals on just those buttons made them look like a different button family. The user ruled "either capitals everywhere or nowhere" — and later corrected two Title Case labels the agent had kept from the user's own wording. After the switch, forced-capital labels per window dropped from well over a hundred to 0 — except one banner drawn on a canvas that CSS could not reach.

## 2. Ask once

✅ CHECKPOINT (in SKILL.md step 5): one question with screenshots of two or three screens rendered both ways — "Capitals everywhere or nowhere for buttons, titles and labels?" Default recommendation: nowhere (sentence case) for games with much text or a cozy tone; capitals suit short arcade-style labels. Also ask whether the user's own strings follow the rule; default yes, and say so once.

Record the answer in DECISIONS (the user's words), in `docs/TASTE.md` → UI, in `design/ui-spec.md` §8 and in the `case` field of the `ui-budgets` block. `game-writing` stores strings in sentence case accordingly; this skill owns the switch.

## 3. Implementation (hand to `game-build`)

```css
:root { --label-case: none; --label-track: 0; }          /* or: uppercase; 0.06 */
h1, h2, h3, .label, .btn, .status {
  text-transform: var(--label-case);
  letter-spacing: calc(var(--label-track) * 1em);
}
```

- No rule writes `text-transform: uppercase` directly. Exceptions carry `data-ui-case="exempt"` and their own rule: the logo wordmark, a brand spelling, whole sentences (a long sentence in capitals is hard to read).
- Canvas-drawn text reads the same setting: one helper `applyCase(text)` that checks the setting, used by every `fillText` call. Grep for hard-coded capitals in canvas text.
- Tests that pin a button's case or label change in the same commit as the switch.
- Register beyond capitals: if the switch is `none`, choose sentence case or Title Case for labels once (`register` in the `ui-budgets` block); default sentence case.
- Languages without title-case tradition (Russian, German nouns aside, most others): default to sentence case; never Title Case Every Word. Take the language from `design/concept.md` › Game text language(s).
- A bitmap font that has only capitals is `case: uppercase` by decision: record it like any other answer, and the strings stay in sentence case in `design/script/`.

## 4. Checks

- Source: `python3 <skill-base>/scripts/case_scan.py --root . --src game/src --fail-on-flags` lists every `text-transform` outside the switch, capitals in canvas and engine text calls (`fillText`/`strokeText`, Phaser `this.add.text` / `bitmapText`, PixiJS `new Text(` / `BitmapText`), `toUpperCase()` on displayed text, and capitalized literals in text data. Allow-list deliberate exceptions in a file (`--allow design/case-allow.txt`, one `path:line` per line) and name them in the spec §8.
- Rendered: `ui_report.py findings` flags `case` (a label not following the switch) and `register` (Title Case when the register is sentence case) per screen and window, from the probe.
- Canvas screens: by eye from screenshots, every screen, every banner.
