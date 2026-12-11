# Strings pipeline — source of truth, checks, injection, capture

Open at procedure steps 2, 7 and 10–13: setting up `design/script/`, importing text from an existing game, checking fit, applying approved edits and capturing lines in the running game.

Fog Watch, used in examples here, is the plugin's fictional running example: copy the format, never its names, lines or numbers into the user's documents.

## 1. Layout

```
design/script/
├── text-style.md        the user's voice as rules (templates/text-style.md)
├── voices.md            one voice sheet per recurring speaker (templates/voices.md)
├── intro-frame.md       frame checklist and the intro draft (templates/intro-frame.md)
├── strings.csv          every player-visible string — the source of truth (templates/strings.csv, header only;
│                        sample rows: references/strings-example.csv — fictional, never copied)
├── text-rules.json      language, containers, placeholders, glyphs, case, banned and old terms (templates/text-rules.json)
├── whitelist.txt        phrases repeated on purpose (templates/whitelist.txt)
├── packages/package_vN.md   review packages (templates/script-package.md)
├── edits/edits_vN.csv       approved edits to apply (templates/edits.csv; sample: references/edits-example.csv)
└── exports/                 plain text for the user's checker; graph.json for branching games
reviews/YYYY-MM-DD_copy-<topic>.md   reports (templates/copy-review.md)
```

Canon precedence for text: the approved script (`strings.csv` rows in state `approved`/`locked`) beats the strings in code; the newest active decision beats older documents; the live build beats a note about it. When code and `strings.csv` disagree, the code is wrong unless a later decision says otherwise.

## 2. `strings.csv` columns

| Column | Meaning | Example |
|---|---|---|
| `id` | stable key; the same key the code uses | `c0.02`, `hint.n1.wave`, `hud.nights_left` |
| `order` | play order (number; ties sort by id) | `20` |
| `screen` | cutscene id or screen id — the scene player and capture use it | `c0`, `battle`, `map` |
| `context` | what is on screen and what triggers the line | `the last harbor lamp goes out` |
| `speaker` | speaker name, `Narrator`, or `-` for UI | `Maren` |
| `container` | a container id from `text-rules.json` | `cutscene` |
| `max_chars` | optional per-row override (rarely needed) | |
| `author` | `user`, `agent`, `user-edited`, `imported` | `agent` |
| `state` | `draft`, `placeholder` (agent-written, waiting for the user), `approved`, `locked` (the user decided; never reopen), `hidden` (in code, never shown) | `approved` |
| `text` | the line in the game's language, placeholders as `{name}` | |

### Branching columns (optional, after `text`, in this order)

Add them only when the game has choices (`design/story.md` section 8a). `strings_check.py check` runs the branching checks as soon as one row has `choice_id` or `next`.

| Column | Meaning |
|---|---|
| `choice_id` | the choice point this row is an option of; rows sharing it are shown together (at least 2). Empty on ordinary lines |
| `next` | the id of the row that follows, or `end` (an ending). Required on option rows. Empty on an ordinary row = the next row by `order` in the same `screen` |
| `condition` | optional; the row is shown only if true: `flag`, `!flag`, joined by ` & ` (flag names `[a-z][a-z0-9_]*`) |
| `sets_flag` | optional; `;`-separated `name` or `name=value`, set when the row is shown (or the option chosen) |

Example (fictional):

```
id,order,screen,context,speaker,container,max_chars,author,state,text,choice_id,next,condition,sets_flag
s1.02,20,s1,a letter on the desk,Maren,cutscene,,agent,draft,A letter with my name on it. Do I open it now?,,,,
s1.opt.open,30,s1,option,-,button,,agent,draft,Open it,s1-letter,s2.01,,opened
s1.opt.wait,40,s1,option,-,button,,agent,draft,Wait for Pip,s1-letter,s3.01,,patient
s3.02,210,s3,study,Pip,cutscene,,agent,draft,Now read it with me.,,end,patient,
```

Errors: a `next` that is neither a row id nor `end`, a choice point with one option, a flag read in a `condition` that no row sets, a dead end (the last row of a screen, reachable from the first row, with no `next`). The report adds `Branching: N choice points, M endings, 0 dead ends`. `strings_check.py export --format graph --out design/script/exports/graph.json` writes nodes, edges (with the target's condition), choice points and endings for the narrative test pack in `game-testing`.

### Language and fonts

`text-rules.json` › `language` is the primary tag from `design/concept.md` › Game text language(s); the check fails while it is empty, and `spelling` applies to English only. When a game language uses letters outside the font's Latin range (Cyrillic, Greek, CJK, Arabic…), set `glyphs.font_files` from the first package so the glyph check reads the real font; the check warns while it is missing.

### Localization (general practice, not from the source project)

The source project shipped one language. If translation is plausible: add `text_<lang>` columns later and keep `text` as the source language; keep placeholders named, never positional; avoid sentences assembled from fragments; leave about 30% slack in label and button containers, since translations of short English strings often run 20–35% longer; check glyph coverage of the font for every target script (`glyphs.font_files`, above).

The CSV is written with standard quoting (comma-separated, double quotes around fields that contain commas or quotes). Edit it through `apply_text_edits.py` or carefully by hand; spreadsheets may change quotes and line ends.

## 3. Importing text from an existing game

When the game already has text in code:

1. Find the text modules (`grep -rlE "fillText|textContent|i18n|strings|dialog" game/src`). Ask `game-build` to move stray literals into one module first if there are many (`dialogue-craft.md` §10).
2. Dump the strings exactly as the game builds them, with the game's own bundler, so substitutions and computed variants come out right. Example for a TypeScript game with esbuild:
   ```bash
   # design/script/exports/dump-entry.ts imports the text modules and prints JSON
   cat > design/script/exports/dump-entry.ts <<'EOF'
   import * as text from "../../../game/src/data/text";
   console.log(JSON.stringify(text, null, 2));
   EOF
   npx esbuild design/script/exports/dump-entry.ts --bundle --platform=node --format=esm \
     --outfile=design/script/exports/dump.mjs && node design/script/exports/dump.mjs > design/script/exports/dump-before.json
   ```
   Other stacks: any script that imports the text module the way the game does and prints JSON works. Never grep the minified production bundle to check text: bundlers escape characters like “ ” … as `“`-style sequences, so a naive grep reports false "missing line" results.
3. Convert the dump to `strings.csv` rows (id = dump key, `author=imported`, `state=approved` for what is live, `order` by game flow). Fill `screen`, `speaker` and `context` from the scene data. Plan about an hour for ordering and context notes per two hundred lines.
4. Keep `dump-before.json`: it is the baseline for `apply_text_edits.py dumpdiff` after injection.

## 4. Containers and fit

Measure each container in the running game at the smallest viewport (the smallest row of `design/viewports.json`; Fog Watch: 667×375) with the longest placeholder values: how many characters fit per line, and how many lines the box shows. Write them into `text-rules.json` → `containers`, with a `selector` for DOM text so capture can measure it, and a `measured` note.

Why: on a 667×375 phone the source project's battle message strip had about 225 px for text — about 80 characters in two lines — and 32 of 64 lines were clipped with an ellipsis after deploy, losing story information. Cutscene boxes held about 110 characters in two lines; hints about 90.

Rules:
- Containers with `"split": true` (dialogue, narration) take long lines and show them in parts. The runtime splitter on the real element: fit check → split by sentence → a smaller font step for one long sentence → split at a comma or dash → join tiny tail fragments; each part shown at least about 2.5 s. Ask `game-build` for this splitter; test it offline over all lines (parts re-joined must equal the line — zero mismatches is the bar).
- Never shorten the user's words to fit and never truncate with an ellipsis.
- Labels, buttons, HUD and names do not split: they must fit in one go, in the longest language.

`strings_check.py check` models fit with a greedy word wrap at `chars_per_line × max_lines` and proposes split parts. It is an estimate; capture (§7) is the measurement.

## 5. `strings_check.py check` — what it catches

```bash
python3 <skill-base>/scripts/strings_check.py --root . check --strings design/script/strings.csv \
  --rules design/script/text-rules.json --glossary docs/GLOSSARY.md \
  --json reviews/YYYY-MM-DD_copy-check.json
```

| Check | Error or warning | Fix |
|---|---|---|
| fit | error for non-splitting containers; warning with proposed parts for splitting ones; error when one sentence cannot fit even alone | rephrase, or ask the user for a smaller font step |
| glyphs | error: character not in the font (cmap via fontTools when `font_files` is set; else ASCII + `allowed_extra`) | replace; curly apostrophes → `'` |
| placeholders | error: unknown `{name}`, stray brace, TODO markers in approved lines; warning: `[bracket]` placeholders | add to `placeholders` or fix |
| glossary | error: a "Never write" form from `docs/GLOSSARY.md`, a `banned_terms` entry or an `old_terms` leftover | use the fixed term; per-row `exceptions` for in-story uses the user approved |
| input verbs | error: "click" in source | write "tap"; the helper converts |
| case | warning: a label stored in CAPS or Title Case | store sentence case; the case switch displays it |
| names | warning: a name starting with "The" | drop the article (ask per category) |
| spelling | warning: the other variant (US/UK) | pick one variant for the game |
| typography | warning: double spaces, space before punctuation | fix |

Exit 0 = PASS (warnings allowed), 1 = errors (or warnings with `--strict`).

Allowed characters: derive from the game font's glyphs. The source project allowed ASCII plus − × … · “ ” — – with straight apostrophes; external tools inserted curly apostrophes in 13 intro lines that the font rendered as fallback glyphs.

## 6. Shown versus dead text

```bash
python3 <skill-base>/scripts/strings_check.py --root . usage --strings design/script/strings.csv \
  --code game/src --text-module game/src/data/text.ts
```

It lists ids no code references (dead-text candidates) and ids found only by their last key segment (ambiguous — search by hand). Confirm each candidate with a targeted search, then set `state=hidden`. In the source project about 7 % of the strings in the text module were in code but never shown — idle chatter, taunts, backstories, loss reasons — and they still carried the old quip tails. Proofread shown text only; keep the hidden list; require a pass before any hidden line is revived. Referenced is not the same as triggered: a play-through or capture proves a line fires.

## 7. Applying approved edits

Only after the user approved the package. Write the edits table (`templates/edits.csv`): `id, old, new, why, group`, plus `code_old`/`code_new` when the code writes placeholders differently (`${keeper}`), `file` to restrict to one file, `occurrences` for intentional duplicates.

```bash
# no git? snapshot first (owned by game-journal)
bash <skill-base>/../game-journal/scripts/snapshot_patch.sh --root . begin text-v3 design/script/strings.csv game/src/data/text.ts
# dry run: every old text must match exactly once, or nothing is written
python3 <skill-base>/scripts/apply_text_edits.py --root . apply --edits design/script/edits/edits_v3.csv \
  --strings design/script/strings.csv --code game/src/data --straight-apostrophes
# apply, with a rollback diff and a report
python3 <skill-base>/scripts/apply_text_edits.py --root . apply --edits design/script/edits/edits_v3.csv \
  --strings design/script/strings.csv --code game/src/data --straight-apostrophes --set-state approved \
  --write --diff-out docs/patches/text-v3.patch --report reviews/YYYY-MM-DD_copy-apply-v3.json
bash <skill-base>/../game-journal/scripts/snapshot_patch.sh --root . save text-v3
```

The script escapes new text for the quote style of the literal it lands in, refuses overlapping edits, and fails on a second run (old text gone) — by design. Then verify independently:

```bash
# every approved/locked line of strings.csv is present in the source
python3 <skill-base>/scripts/apply_text_edits.py --root . verify --strings design/script/strings.csv --code game/src
# nothing outside the edits moved (dumps made with the game's bundler, §3)
python3 <skill-base>/scripts/apply_text_edits.py --root . dumpdiff design/script/exports/dump-before.json \
  design/script/exports/dump-after.json --edits design/script/edits/edits_v3.csv
```

Source-project benchmark: over a hundred scripted replacements; the verifier's count of changed strings against the pre-change dump matched the edits (a few strings held two edits), none extra; problems 0. Teach the verifier every later approved change (add old names to `old_terms`) so leftovers count as errors.

## 8. Capturing every line in the running game

```bash
nice -n 15 node <skill-base>/scripts/capture_lines.mjs --root . --url http://localhost:5173/ \
  --strings design/script/strings.csv --rules design/script/text-rules.json \
  --viewport 667x375 --viewport 1300x750 --dpr 2 --out reviews/YYYY-MM-DD_copy-capture
```

Use the smallest row and the laptop row of `design/viewports.json` (here the default rows; a portrait game's smallest row differs).

The script appends `?test=1` to the URL (the game installs `window.__game` only with it; `--test-param k=v` or `--no-test-param` change that) and resolves Playwright from `--playwright DIR`, then `<root>/node_modules`, then `<root>/game/node_modules`; install it as a dev dependency of the game (`cd game && npm i -D playwright && npx playwright install chromium webkit`, ✅ CHECKPOINT before the download). It plays each dialogue line in headless Chromium (muted), screenshots it, measures lines, overflow and the box against the window, and compares the text on screen with the approved line. It needs one text hook in the game's debug API: `window.__game.goto(screenId, { line: id, placeholders })` that opens the screen with that line fully shown (ask `game-build`; the contract and this hook are listed in `../game-engine/references/debug-contract.md`). Canvas-drawn text needs `__game.state().textFit`. Without the hook, lines are reported "unreachable".

Use headless Chromium for line capture, not an app's built-in browser pane: with the pane hidden, frames barely render and clicks in cutscenes land only intermittently. One browser at a time; close it when done (`../game-studio/references/agents-and-budget.md`). Then open the screenshots of the smallest viewport and look at them — a script cannot judge whether a line reads well where it sits.

In the source project every cutscene line was rendered at 1300×750 and 667×375 with a 20-character name: at most two lines per box, no overflow, after the splitter landed.

## 9. Letter case, input verbs, canvas text

- One letter-case register for all labels, applied by one switch (`text-transform: var(--label-case)` or the canvas equivalent reading the same setting); labels stored in sentence case; only the logo wordmark is exempt. `game-ux-ui` owns the switch; this skill stores text accordingly and flags CAPS or Title Case in source. Why: mixed caps and sentence case side by side looks unfinished, and per-component uppercase rules make a later change touch dozens of files.
- "tap" in source, converted by one pointer-aware helper on every render path (`dialogue-craft.md` §6).
- No string literals in render code; canvas text comes from the text module too.

## 10. Credits and about screens

Claims about how the game was made ("music made in code", "art by …") change in the same release as the asset change — not before, not after. Grep code and docs for such claims whenever `game-audio`, `game-asset-generation` or `game-build` changes a pipeline, prepare the text diff with the asset change, and get the user's wording approved. In the source project a credit line said all sound was made in code while the authors window credited an audio-generation tool; the pre-release check caught it. Author and bio facts come only from the user or a page you actually read; professional-network profiles are usually behind a sign-in wall for agent browsers — ask the user for the text.
