---
name: game-writing
description: >-
  Use when a web game needs its words written, fixed or checked: "write the dialogue", "make the text sound human", "it sounds like AI", "UI copy", "proofread the game text", "tooltips", "hints", "store description", "rename this resource", «диалоги», «тексты в игре», «звучит как ИИ», «вычитка». Starts early with a style note and the intro frame; bulk dialogue after the story lock and a playable slice; then the interface pass and outward copy. Captures the user's voice from their own rewrite, finds AI tells by structure, guards glossary terms, fits lines to their boxes at the smallest viewport and applies approved edits exactly once by script. Produces design/script/ (strings.csv as the source of truth, style note, voices, packages) and reviews/YYYY-MM-DD_copy-*.md.
metadata:
  version: "0.1.0"
---

# Game writing

The living script of the game: dialogue, narration, hints, UI copy, tooltips, error messages, credits and store text. This skill turns the story frame into lines that sound like the user and not like a model, keeps every term and callback fixed, makes every line fit its box on the smallest phone, and moves approved text into code by script so nothing is lost or silently changed. It writes and checks; the user approves every package.

## Contract

**Requires**
- For the early entry (style note and intro frame): `design/concept.md` with the Core Lock (`GATE-LOCK` row in the `Locks` table of `docs/STATUS.md`) and at least sections 1–4 of `design/story.md` (frame: opposition, stakes, deadline if any; opening checklist).
- For bulk dialogue: `design/story.md` locked (its `checkpoint: story frame` row in `Locks`, State `locked`) and the vertical slice played (`GATE-SLICE` row), unless the game is text-led (narrative games write the first chapter before character production).
- `docs/STATUS.md`, `docs/DECISIONS.md`, `docs/TASTE.md`, `docs/GLOSSARY.md` (created by `game-studio`, seeded by `game-story`).
- The game's text language(s): `design/concept.md` › At a glance › Game text language(s) (first = primary).
- For fit checks: the smallest row of `design/viewports.json` (written by `game-ux-ui` from the concept's device classes) and, when it exists, per-surface text budgets in `design/ui-spec.md` (`game-ux-ui`).
- Optional: `design/goal.md` (is there a brand layer, where may it appear), `design/characters/*.md`, any lines the user wrote.

**Produces**
- `design/script/`: `text-style.md`, `voices.md`, `intro-frame.md`, `strings.csv` (source of truth for every player-visible string), `text-rules.json`, `whitelist.txt`, `packages/package_vN.md`, `edits/edits_vN.csv`, `exports/`.
- `reviews/YYYY-MM-DD_copy-<topic>.md` (checks, capture, UI proofread, the `game-copy-editor` agent's reports).
- Updates to `docs/GLOSSARY.md` (owned by this skill after `game-story` seeds it), `docs/TASTE.md` (Text), `docs/DECISIONS.md`, `docs/STATUS.md`.
- Text edits in the game's text module — only after the user approved the package.
- Asks for: a `✅ CHECKPOINT` for the style note and for each script package (recorded in DECISIONS; the package row in `Locks` with State `locked`); `⛔ GATE-OUTWARD` only for text that leaves the game or names a company — store text, posts, captions, brand lines; `⛔ GATE-SCOPE` when a line would need a new mechanic, screen, mode or animated beat; `⛔ GATE-SPEND` before any paid text service.

If a required file or lock is missing, say which and offer to run the earlier skill (`game-idea`, `game-story`, `game-ux-ui`). For a small gap — no tone decided, no smallest viewport — ask 1–3 questions, record the answers as decisions, and continue.

## When to use

- Early, right after the story frame exists: the style note and the intro frame, so the user's voice is captured before bulk text exists.
- After the story lock and the slice: all cutscenes, in-level and hub lines, hints, choices.
- The user says the text "sounds like AI", "robotic", "flat", or rewrote a line themselves.
- Any UI copy, tooltip, error message, result text, credits line, store description, post caption or brand line.
- A term, a name or the title changes; a new mechanic needs explaining; lines are clipped on phones.

Use another skill instead:
- The plot, the villain's goal, chapter beats, cutscene list → `game-story`.
- The title and its first namesake search → `game-idea` (this skill re-checks before release).
- Layout, button ranks, the letter-case switch, text budgets per screen → `game-ux-ui`.
- Where brand lines and links may appear at all → `game-goal-metrics`.
- Voice lines (optional route), music, SFX → `game-audio`. Publishing the store page → `game-release`.

## Inputs

Read in this order and quote what you rely on:
1. `docs/STATUS.md` → `## Now`, the `Locks` table, stale artifacts, "Waiting on the user".
2. `design/story.md` → frame (§4), opening checklist, beat table (rules explained before they matter, "Ends on"), cutscene list with line budgets, characters by role with voice notes (§9), fact sheet, text budgets (§14).
3. `docs/GLOSSARY.md`, then `docs/TASTE.md` → Text and "Settled — do not raise again".
4. `docs/DECISIONS.md` → every active decision about tone, names, terms, locked lines; the user's words beat your summary.
5. `design/script/` if it exists → `text-style.md` first; it is the user's voice.
6. `design/concept.md` → Game text language(s), input model, modes; `design/viewports.json` → the smallest window; `design/ui-spec.md` → text budgets; `design/goal.md` → brand layer.
7. The game's text module and scene data, if the game exists.

Talk to the user in the user's language. Write `text-style.md`, `voices.md`, packages and reviews in the user's language unless the user prefers otherwise; in-game text is written in the game's target language(s).

## Outputs

| File | Template | Notes |
|---|---|---|
| `design/script/text-style.md` | `templates/text-style.md` | principles, markers with quotes, never-rules, callbacks, length policy, locked lines |
| `design/script/voices.md` | `templates/voices.md` | one sheet per recurring speaker |
| `design/script/intro-frame.md` | `templates/intro-frame.md` | frame checklist and the intro draft |
| `design/script/strings.csv` | `templates/strings.csv` (header only; sample rows: `references/strings-example.csv`) | `id, order, screen, context, speaker, container, max_chars, author, state, text`; branching games add `choice_id, next, condition, sets_flag` after `text` |
| `design/script/text-rules.json` | `templates/text-rules.json` | language (from the concept), containers measured at the smallest viewport, placeholders, glyphs, case, banned and old terms |
| `design/script/whitelist.txt` | `templates/whitelist.txt` | intentional repetitions and callbacks |
| `design/script/packages/package_vN.md` | `templates/script-package.md` | the reviewable round: changes, questions, invented facts, metrics, blocks in play order |
| `design/script/edits/edits_vN.csv` | `templates/edits.csv` (header only; sample: `references/edits-example.csv`) | approved edits for `apply_text_edits.py` |
| `reviews/YYYY-MM-DD_copy-<topic>.md` | `templates/copy-review.md` | verdict first, findings, Checked / Not checked |
| rename notes | `templates/rename-checklist.md` | in the package or the review |
| brand line, store text, captions | `templates/outward-copy.md` | three variants, `⛔ GATE-OUTWARD` |

Never overwrite user content. A file that is still an untouched copy of its template is filled in place; a file with content gets a new version (packages and edits: a new `_vN` file; `text-style.md`, `voices.md`: a dated change note at the top). If `design/script/` exists, this is a revision: bump versions, keep old packages.

## Procedure

Resolve script paths from this skill's base directory (shown as `<skill-base>`). Run commands from the project root and pass `--root .` (before the subcommand). Run `--help` first if unsure of an option. Fog Watch examples below are fictional: never copy their names, lines or numbers into the user's script.

1. **Load context and pick the entry.** Read the inputs. Say in one line which entry applies: (a) early — style note and intro frame; (b) bulk script; (c) "sounds like AI" on existing text; (d) UI pass; (e) outward copy; (f) rename. Steps below are the full path; skip what the entry does not need.

2. **Set up `design/script/`.** Copy the templates that do not exist yet. `strings.csv` and `edits.csv` are header-only; the fictional Fog Watch samples in `references/strings-example.csv` and `edits-example.csv` show the format and are never copied. In `text-rules.json` set `language` to the primary tag from `design/concept.md` › Game text language(s) (`strings_check.py` fails while it is empty) and `spelling` to `us`/`uk` only for English, else `null`; fill the term lists with the user's terms. If a game language needs letters outside the font's Latin range (Cyrillic, Greek, CJK, Arabic…), set `glyphs.font_files` to the game's font files now — the font check needs fontTools (`python3 -m pip install --user fonttools brotli`, ✅ CHECKPOINT before installing); without it every line in that alphabet fails the glyph check — and run the glyph check from the first package. Measure each text container in the running game (or in `design/ui-spec.md` before the build) at the smallest viewport with the longest placeholder value, and write `chars_per_line`, `max_lines` and a `selector` into `text-rules.json` (example, fictional Fog Watch at 667×375: cutscene box 56 × 2, battle strip 40 × 2, hint 45 × 2). If the game already has text, import it into `strings.csv` with the game's own bundler (`references/strings-pipeline.md` §3) and keep the dump as the baseline.

3. **Style questions and the style note — early, before bulk dialogue.** Ask 3–8 numbered questions with options and a recommended default (tone and where humor lives, narrator scope, line length, repetition of key nouns, edits to the user's own lines, devices to drop, letter case). Use AskUserQuestion when available. Record answers in `text-style.md` and as decisions. Question bank and method: `references/style-capture.md` §2.

4. **Intro frame.** Fill `intro-frame.md` from `design/story.md` §4: who the player is, where, what was good, what broke and who or what broke it, what stands in the way (the villain's goal, if there is one), the player's task and deadline (if any), what failure costs, the factions, the world rule (tied to lives, if any), each ally's job. Write the intro lines (`references/dialogue-craft.md` §1). Show the draft as plain text and ask the user to correct it — best, to rewrite it in their own words. Record the answer as a decision.

5. **When the user rewrites a sample: extract, confirm, then rewrite.** Diff the sample against the old lines; name each principle it shows (context before action; a goal with a reason and stakes; characters introduced through their role; no punchline tags; emotion in direct speech; deliberate repetition). Name the principles back with the quoted line for each, ask the remaining questions, and wait. Record 5–10 markers with one quoted example each in `text-style.md`; copy intentional repetitions into `whitelist.txt`. Only then rewrite the rest by the same logic. Method: `references/style-capture.md` §3.

6. **Voice sheets.** One sheet per recurring speaker in `voices.md`: role-first introduction line, want, job in the plan, how they address people, sentence habits, what they talk about, banned words (including other characters' catchphrases), card subtitle. Example (fictional), Fog Watch: Maren plain and practical, names people; Pip quick and curious, points at things on screen; the Murk slow and soft, calls lights "little fires". `references/dialogue-craft.md` §4.

7. **Write the script (bulk).** Scene by scene in play order, into `strings.csv` with `author=agent`, `state=draft` (or `placeholder` for lines in a character's voice the user has not seen). Cutscenes are exchanges: every line answers the previous one; every scene answers where we are, what is wrong, what we do next; scenes after a level or chapter end on the next need. Branching scripts: option rows share a `choice_id`, each with a `next` (row id or `end`); `condition` and `sets_flag` carry the flags from `design/story.md` section 8a (`references/strings-pipeline.md` §2). Every mechanic, counter and term gets an explaining line before first use and a reminder when it first fires. Hints name what to press, when, and what happens. Keep a running list of every fact you invent. `references/dialogue-craft.md` §2–9.
   ⛔ GATE-SCOPE: if a line needs a mechanic, screen, mode or animated beat the game does not have, stop and show the change, its cost and what it replaces. Default: change the line, not the game.

8. **Structure-based AI-tell pass.**
   ```bash
   python3 <skill-base>/scripts/text_tells.py --root . scan design/script/strings.csv \
     --rules design/script/text-rules.json --kinds dialogue,narration \
     --glossary docs/GLOSSARY.md --whitelist design/script/whitelist.txt --group-by container
   ```
   Fix the top three patterns it names (by hand, scene by scene), re-run with the same options, then read the whole script in play order as a newcomer (`strings_check.py export --format play-order`). A word-list scan that finds nothing proves nothing. Targets, rewrites per pattern and the re-check of your own rewrite: `references/ai-tells.md` §2–4.
   Text not in English: only the language-neutral counts apply (`references/ai-tells.md`, last section). Tell the user in so many words which checks did not run (sentence splitter, imperative and lexical lists) and put them under "Not checked" in the package and the review; never report the text as checked.

9. **Glossary and callbacks.** Every fixed term exact, no banned synonym, every callback still in every scene that uses it, no insider word that collides with UI or browser words. On a rename: display strings only — never save or storage keys, code identifiers or URLs; then scan every screen's counters for near-synonyms. `references/glossary-and-renames.md`, `templates/rename-checklist.md`.

10. **Length and container fit.**
    ```bash
    python3 <skill-base>/scripts/strings_check.py --root . check --strings design/script/strings.csv \
      --rules design/script/text-rules.json --glossary docs/GLOSSARY.md
    ```
    Fix every error. For a branching script the report adds "Branching: N choice points, M endings, 0 dead ends" (missing targets, single-option choices, flags read but never set and dead ends are errors); `strings_check.py export --format graph --out design/script/exports/graph.json` hands the graph to the narrative test pack (`game-testing`). Length follows clarity: no per-line caps in dialogue; lines over about 110 characters split into consecutive boxes at a sentence boundary with the words unchanged (the check proposes the parts). Labels must fit in one go. `references/strings-pipeline.md` §4–5.

11. **Package and review.** Build `packages/package_vN.md`: what changed and why, numbered questions with recommendations, invented facts to confirm or strike, the before/after table (`text_tells.py compare old.txt new.txt`), blocks in play order (`strings_check.py export --format play-order`), changes to the user's own lines as was / now / why. Ask the `game-copy-editor` agent to review the package (paths to this skill folder `<skill-base>`, the package, `strings.csv`, `text-rules.json`, `text-style.md`, `voices.md`, `docs/GLOSSARY.md`, `design/story.md`); fix what holds up. Deliver the package; offer a plain-text export (`strings_check.py export --format checker --out design/script/exports/checker-vN.txt`) for the user's own detector; rewrite by hand only the lines the user flags. Then:
    ✅ CHECKPOINT: the package (blocks in play order, the invented-facts list, the was / now / why table, the open questions). On yes: DECISIONS with the user's words, the Locks row `| design/script/packages/package_vN.md | vN | checkpoint: script package | D-### | locked |`; set approved rows to `state=approved`, decided lines to `locked`.

12. **Apply approved edits — exactly once, then verify.** Only after approval. Snapshot first if there is no git (`bash <skill-base>/../game-journal/scripts/snapshot_patch.sh --root . begin text-vN <files>`, owned by `game-journal`). Dry run, then `--write`:
    ```bash
    python3 <skill-base>/scripts/apply_text_edits.py --root . apply --edits design/script/edits/edits_vN.csv \
      --strings design/script/strings.csv --code game/src/data --straight-apostrophes
    python3 <skill-base>/scripts/apply_text_edits.py --root . apply ... --write --set-state approved \
      --diff-out docs/patches/text-vN.patch --report reviews/YYYY-MM-DD_copy-apply-vN.json
    python3 <skill-base>/scripts/apply_text_edits.py --root . verify --strings design/script/strings.csv --code game/src
    ```
    Then `dumpdiff` against the pre-change dump: nothing outside the edits may move. `references/strings-pipeline.md` §7.

13. **Capture every line in the running game.** With the dev server running and the text hook in the debug API (`../game-engine/references/debug-contract.md`). The script appends `?test=1` itself (the game installs `window.__game` only with it) — no extra flag; if it says Playwright was not found, pass `--playwright game` or run `python3 <skill-base>/../game-studio/scripts/env_check.py --root . --only playwright,browsers`:
    ```bash
    nice -n 15 node <skill-base>/scripts/capture_lines.mjs --root . --url http://localhost:5173/ \
      --strings design/script/strings.csv --rules design/script/text-rules.json \
      --viewport 667x375 --viewport 1300x750 --dpr 2 --out reviews/YYYY-MM-DD_copy-capture
    ```
    Use the smallest row and the laptop row of `design/viewports.json` (here the default rows; a portrait game's smallest row differs). One headless browser, muted; never two browser checks at once. Open the smallest-viewport screenshots and look at them. Overflow, mismatch or unreachable lines are defects. `references/strings-pipeline.md` §8.

14. **Shown versus dead text, then the interface pass.** `strings_check.py usage` → confirm and mark `state=hidden`; never proofread or revive hidden lines without a pass. Then proofread every shown UI string: label ↔ tooltip ↔ mechanic, one spelling variant, per-mode results, no near-synonym counters on one screen. Report in `reviews/YYYY-MM-DD_copy-ui-proofread.md`. `references/ui-and-outward-copy.md` §1–4.

15. **Brand lines, store text, captions.** Only from the real offer and approved wording; three variants, one recommended (`templates/outward-copy.md`).
    ⛔ GATE-OUTWARD: show the exact text and the exact destination (store field, end card, post). Lock the chosen line. `references/ui-and-outward-copy.md` §5–6.

16. **Handoff.** Write the journal entries (see Handoff) and name the next skill with one recommendation.

## Rules that prevent expensive mistakes

1. **Capture the user's voice from their own rewrite, not from adjectives.** Why: the dialogue came back "still AI" round after round, each time after a 0-marker scan; the version written from the user's own intro rewrite was accepted. Apply: steps 3–5; 5–10 markers with quotes; 10-line sample check before each delivery.
2. **Judge AI tells by structure.** Why: the whole script passed a word-list check with 0 markers; the real tells were two-short-sentence lines in 27–37 % of lines, colon reveals, "do X, and Y", one phrase repeated across scenes, many lines opening with "Then" and one shared voice. Apply: step 8; fix the top three, re-run, read in play order.
3. **Write the frame first, in plain words.** Why: after the first playtest the user could not tell what the villain wanted, and every scene written before the frame changed. Apply: step 4; the frame checklist.
4. **No punchline tags; humor from character and situation.** Why: a short ironic tag after a statement repeated across many lines makes one joking narrator of the whole cast; the same tails survived in dozens of hidden lines. Apply: `quip_tails` ≤ 5%; check descriptions, rank texts and hidden lines too.
5. **Length by clarity; split, never cap or truncate.** Why: hard 60–65 character caps produced telegraphic, AI-sounding lines (almost no sentence over 20 words); the user's own lines ran 104–132 characters. Apply: split above about 110 characters at a sentence boundary, words unchanged.
6. **Fit every line at the smallest viewport with the longest name.** Why: a phone battle strip held about 80 characters, and half of its lines were clipped after deploy. Apply: measure containers; `strings_check.py`; capture at the smallest viewport.
7. **Glossary terms and callbacks never change in a rewrite.** Why: "harmless" synonyms broke a timer label, the finale bar and three callbacks at once. Apply: glossary check after every pass; whitelist callbacks.
8. **Renames change display strings only.** Why: renaming a save key wipes every player's progress; one rename put two near-synonymous currencies on one screen. Apply: classify every grep hit; per-screen counter inventory; `old_terms` guard.
9. **Never pipe game text through humanizer services.** Why: one merged lines, moved the victory before the battle and reversed a mechanic; its careful mode still broke about a third of the lines. Apply: rewrite flagged lines by hand; record the rejection.
10. **AI detectors are a weak signal; the user owns them.** Why: they over-flag short plain lines; a detector connector never connected across several sessions. Apply: plain-text export; never report a score you did not measure; never add filler to beat a score.
11. **List every invented fact.** Why: invented details contradicted the mechanics (a grid the game does not have) and other scenes. Apply: the list at the top of every package; nothing invented ships without a yes.
12. **The user's lines are theirs.** Why: silent "polish" removed the user's devices and once retypeset a quote. Apply: trace the author first; was / now / why; flag a policy concern once, then implement and lock.
13. **Inject by script, exactly once, then verify.** Why: hand-pasting 100+ lines drops lines silently; scripted injection made over a hundred replacements with 0 extra changes. Apply: step 12; verify against source, never the minified build.
14. **Separate shown from dead text.** Why: about 7 % of the strings were never shown yet still held old jokes. Apply: `usage`, `state=hidden`, a pass before any revival.
15. **Brand lines come from the company's approved wording.** Why: a line built from the game's metaphor misstated the sponsor's business. Apply: three variants, `⛔ GATE-OUTWARD`, lock the choice.

The full studio rules: `../game-studio/references/studio-rules.md`; gates and how to record them: `../game-studio/references/gates.md`; report format: `../game-studio/references/evidence-and-reports.md`.

## Failure modes → do this instead

| Symptom | Instead |
|---|---|
| The user says "sounds like AI" after a clean scanner run | `text_tells.py`; fix the top three patterns; voice sheets; read in play order |
| "Crumpled script with gaps" although the story is coherent | Play-order export; frame checklist; every scene ends on the next need |
| Players don't know what a counter or currency means | Explaining line before first use plus a reminder when it first fires; check the lines actually fire |
| Every line ends with a little joke | Cut quip tails; humor from character; same pass on descriptions |
| Telegraphic, staccato lines | Remove per-line caps; split long lines at sentence ends |
| Lines clipped with "…" on phones | Measure containers at the smallest viewport; runtime splitter; capture |
| The rewrite brings new repeats and contradictions | Re-run the counter on your own output; claims list; `game-copy-editor` |
| A humanizer or "polish" pass changed terms or the plot | Don't use it; glossary diff; restore from the package |
| A detector score is reported that nobody measured | Probe once; if the tool is down, say so; the user runs the check |
| The user's own wording changed silently | `author` column; was / now / why; ask beyond grammar |
| The same objection comes back on a decided line | `locked` state and "Settled — do not raise again" in TASTE |
| Invented lore contradicts art or mechanics | Invented-facts list at the top of the package |
| Two near-identical currency names on one screen | Per-screen counter inventory after every rename |
| Players lose progress after a rename | Display strings only; migrate keys if they truly must change |
| Desktop players are told to "tap" | One pointer-aware helper on every render path; "click" banned in source |
| Squares instead of apostrophes | Glyph check against the font; `--straight-apostrophes` on import |
| An approved line "missing" per grep of the build | Verify from source; the bundler escapes characters |
| Old quips return when hidden strings are revived | Hidden list; a pass before revival |
| Brand line misstates the business | Write from the approved offer; three variants; GATE-OUTWARD |
| Credits contradict the shipped assets | Credits change in the same release as the asset pipeline |

## Definition of done

- [ ] `text-style.md` (with quoted markers), `voices.md` and `text-rules.json` (containers measured at the smallest viewport) exist and were read this session.
- [ ] The intro passes the frame checklist; the user saw it early.
- [ ] Every mechanic, counter and term has an explaining line before first use and a reminder at first trigger.
- [ ] Every cutscene answers where / what is wrong / what next; scenes after a level or chapter end on the next need; no repeated templates.
- [ ] Branching scripts: `strings_check.py check` reports 0 dead ends, every target exists, every flag read is set; the graph export is in `design/script/exports/`.
- [ ] `text_tells.py` before/after reported; two-short-sentence lines, colon reveals and "do X, and Y" each ≤ 10%; quip tails ≤ 5%; no repeated phrase outside the whitelist; no catchphrase shared by two speakers.
- [ ] Each recurring speaker has a voice sheet; first appearances state the role.
- [ ] Invented facts listed and confirmed; agent-written character lines approved or still `placeholder`.
- [ ] The user's lines touched only per was / now / why; locked lines untouched.
- [ ] `strings_check.py check` PASS: fit, glyphs, glossary, old terms, placeholders, "tap" in source.
- [ ] The package passed its `✅ CHECKPOINT` (DECISIONS, Locks row); edits applied by script; `verify` and `dumpdiff` PASS.
- [ ] For text not in English: the user was told which checks did not run, and they are listed under "Not checked".
- [ ] Every line captured at the smallest and the main viewport with the longest name: no overflow, no mismatch, screenshots looked at.
- [ ] Shown and hidden strings separated; the UI pass done; per-mode texts true in every mode.
- [ ] Outward copy shown with its destination and approved (`GATE-OUTWARD`); credits true to what ships.

## Handoff

Write, in the formats from `../game-journal/templates/`:
- **STATUS** — a log entry: package vN approved and applied (or waiting), files, check verdicts (`strings_check.py`, `text_tells.py` top patterns before/after, `verify`, `dumpdiff`, capture), what was not checked (real phones, the user's detector, reading time), rollback (`patch -p1 -R < docs/patches/text-vN.patch` or the git commit). "Waiting on the user": open questions and invented facts.
- **DECISIONS** — tone and style answers, the approved package, locked lines, renames, brand line, each with the user's words verbatim.
- **TASTE** → Text — every rejection or approval as a rule; rejected tools under "do not offer again".
- **GLOSSARY** — new terms, banned synonyms, old terms after renames, the display → code map.

Next skills (recommend one):
- `game-build` — the text hook for capture, the runtime line splitter, the pointer-aware wording helper, moving canvas literals into the text module.
- `game-ux-ui` — containers that are too small, the letter-case switch, text budgets per screen.
- `game-testing` — clarity walkthrough with the new text, per-mode result texts, "tap" under a mouse profile, visual baselines (new text widening labels is "expected").
- `game-release` — store text and credits ship with the build; the title re-check is done.

## References

- `references/style-capture.md` — questions, extracting principles from the user's rewrite, the user's own lines, taste rules, invented facts. Open at steps 3–5.
- `references/dialogue-craft.md` — intro frame, rules before they matter, exchanges, voices, heroes and names, hints, descriptions, errors, per-mode texts, one text module. Open at steps 4, 6, 7.
- `references/ai-tells.md` — the structural counter, targets, rewrites per pattern, re-checking your rewrite, length policy, detectors and humanizers. Open at step 8 and whenever text "sounds like AI".
- `references/glossary-and-renames.md` — glossary, callbacks, collisions with UI words, renames, leading "The", title re-check. Open at step 9 and on any rename.
- `references/strings-pipeline.md` — `design/script/` layout, `strings.csv` columns, import from code, containers and fit, checks, dead text, applying edits, capture, credits. Open at steps 2 and 10–14.
- `references/ui-and-outward-copy.md` — the interface pass, tooltips, results, brand lines, store text and captions. Open at steps 14–15.
- `references/genre-notes.md` — how text volume and priorities differ for platformer, puzzle, idle, roguelite, narrative and 3D games; voice-over; text accessibility.
- `templates/` — `text-style.md`, `voices.md`, `intro-frame.md`, `strings.csv`, `text-rules.json`, `whitelist.txt`, `script-package.md`, `edits.csv`, `copy-review.md`, `rename-checklist.md`, `outward-copy.md`.
- `references/strings-example.csv`, `references/edits-example.csv` — fictional sample rows; never copy them.
- `scripts/text_tells.py` — structural AI-tell counter: `scan`, `compare` (before/after table), `--json`, `--fail-on-flags`.
- `scripts/strings_check.py` — `check` (language, fit, glyphs, case, glossary, placeholders, input verbs, spelling, branching), `export` (checker text, play-order tables, branch graph JSON), `usage` (dead text).
- `scripts/apply_text_edits.py` — `apply` (exact-once, dry run by default, diff, report), `verify` (approved lines present in source), `dumpdiff` (nothing else moved).
- `scripts/capture_lines.mjs` — headless capture and measurement of every dialogue line per viewport (`--playwright DIR`, `--test-param`/`--no-test-param`).
- Agent `game-copy-editor` — independent review of a package or the live strings; proposes rewrites, never applies them.
- Shared core: `../game-studio/references/gates.md`, `studio-rules.md`, `stage-map.md`, `evidence-and-reports.md`, `agents-and-budget.md`.
