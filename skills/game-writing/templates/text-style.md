# Text style — <Game title>

> The user's voice as rules an agent can check. Read it at the start of every writing session and before every rewrite. Written in the user's language; quoted examples stay in the game's language. Change a rule only when the user changes it, and note the decision id.
>
> Example rows mentioning Fog Watch are fictional: replace them with the user's own content; never keep them.

Version: v<N> · Game language(s): <e.g. English (US)> · Based on: <the user's sample, e.g. "intro rewrite, package v2"> · Decisions: D-___

## 1. Principles (from the user's own sample)

<!-- 3-6 principles, each named back to the user and confirmed. Fill from the diff of the user's rewrite. -->
1. **Context before action.** Say where we are and what is wrong before anyone acts. — «<quoted line from the user's sample>»
2. **A goal with a reason and stakes.** Every ask says why and what happens if we fail. — «…»
3. **Characters introduced through their role.** First line of each character states what they do. — «…»
4. **No punchline tags.** Humor comes from character and situation, never from a short quip after a statement. — «…»

## 2. Style markers (5-10, each with one quoted example)

| # | Marker | Example from the user | Check |
|---|---|---|---|
| 1 | <e.g. conversational full sentences, 12-25 words common> | «…» | most lines are one or two full sentences |
| 2 | <e.g. emotion in direct speech, not in narration> | «…» | no "she said sadly" |
| 3 | <e.g. key nouns repeated on purpose, no synonyms> | «…» | glossary terms never swapped |
| 4 | <e.g. em dash without spaces> | «…» | `—` with no spaces |
| 5 | <e.g. never a pun> | — | read the last sentence of every line |

<!-- Fog Watch example row: | 1 | Maren speaks in plain, practical sentences and names people | «Pip, the harbor lamps just went out, all ten of them.» | no abstract nouns in her lines | -->

## 3. Never (with the reason the user gave)

- <e.g. Tagline quips at line ends ("Cute.", "Not in a good way.") — the user: «…»>
- <e.g. Interjections in buttons and labels (allowed in error titles)>

## 4. Intentional repetitions and callbacks

Phrases repeated on purpose. Every de-AI pass keeps them; copy each one into `design/script/whitelist.txt`.

| Phrase | Scenes | Why |
|---|---|---|
| <e.g. "little fires"> | <C1, C6, C7> | <the Murk's word for lights; Maren throws it back in C7> |

## 5. Length policy

- Length follows clarity; no per-line character cap in dialogue.
- Container limits come from `design/script/text-rules.json` (measured at the smallest viewport: <e.g. 667×375>).
- Lines over ~<110> characters split into consecutive boxes at a sentence boundary; words unchanged; each part shown at least ~2.5 s.
- Hints and UI: one action per sentence, verb first, cause before effect.

## 6. Letter case and typography

- Labels are stored in sentence case; the display case is one switch: <caps everywhere / sentence case everywhere> (D-___).
- Allowed characters: <e.g. ASCII plus — – … × − · “ ”; apostrophes straight>. Source: the game font's glyphs.
- Numbers: <e.g. "6 nights", minus sign − for losses, × for multipliers>.
- Input verb in source: "tap"; one helper converts to "click" for mouse users.

## 7. Locked lines

Lines the user decided. Never reopen, never "improve". Also marked `state=locked` in `strings.csv`.

| id | Line | Decision |
|---|---|---|
| <c0.01> | «…» | D-___ |

## 8. The user's own lines

- Edit policy: <"fix small language errors and list each change" (recommended) / "do not touch">.
- Every touched line goes into a was / now / why table in the package.

## 9. Rejected tools and approaches — do not offer again

- <e.g. Paraphrasing "humanizer" services — rewrote meaning and swapped fixed terms (D-___)>

## 10. Open questions

1. <question with options and a recommended default>
