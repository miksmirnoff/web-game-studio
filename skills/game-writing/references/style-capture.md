# Style capture — the user's voice as checkable rules

Open at procedure steps 2–4: before the first scene, when the user rewrites a sample, and before every rewrite round. The output is `design/script/text-style.md` (template: `templates/text-style.md`) plus Text rules in `docs/TASTE.md`.

Fog Watch, used in examples here, is the plugin's fictional running example: copy the format, never its names, lines or numbers into the user's documents.

## 1. Why this comes first

In the source project the dialogue came back three times over about two weeks with the same verdict, "still sounds like AI" — after the first playtest, after a full audit a week later, and a week after that. Each round followed a scanner result of 0 markers. What finally worked was the user rewriting the intro personally and the agent extracting principles from that rewrite. A rewritten sample carries taste more precisely than any description; rewriting without extracting principles reproduces the old voice.

So: ask for a sample early, before bulk dialogue exists. The cheapest moment is the intro frame (`templates/intro-frame.md`).

## 2. Elicit before the first full script

Ask in one batch (AskUserQuestion when available; otherwise a numbered list the user can answer with "1a 2b"). 3–8 questions, each with options and one recommended default. Only ask what the files do not answer.

1. Tone of the main plot — serious / light / comic? Where may humor live — only in character and situation (recommended), or also in narration?
2. Narrator — only intro and ending (recommended) / throughout / none?
3. Line length — "as long as clarity needs; long lines split into two boxes" (recommended) / tight and punchy?
4. Key nouns — repeat them for clarity (recommended) / vary them?
5. Your own lines — "fix small language issues and list each change" (recommended) / "do not touch"?
6. Devices to drop — catchphrases, quips at line ends, tag lines like "Lights out!"?
7. Names in dialogue — invented names from the first scene, or by role ("the AI", "the fog") until introduced?
8. Letter case for labels — caps everywhere or nowhere? (One rule; `game-ux-ui` owns the switch.)

Then ask: "Would you rewrite the intro in your own words? Your version becomes the style spec for everything else." Most users who say "it sounds like AI" can do this in 10–20 minutes, and it saves rounds.

If the game promotes a business, also ask now for the one-sentence offer and the approved wording (see `ui-and-outward-copy.md` §5). Never build a brand line from the game's own metaphors.

## 3. When the user rewrites a sample — extract, confirm, then rewrite

1. **Export** the current lines the sample replaces as one plain block (no stage directions) so the user can compare: `strings_check.py export --format checker --screens c0`.
2. **Diff** the sample against the old text line by line. For each change name the principle it shows. Typical principles found in real rewrites:
   - context before action (where we are, what is wrong, before anyone acts);
   - a goal with a reason and stakes ("…, or the fleet hits the rocks");
   - characters introduced through their role ("I keep the Saltmere light");
   - the opposition's goal said plainly (if the game has a villain: what it is);
   - no punchline tags; emotion in direct speech;
   - deliberate repetition of key nouns;
   - full conversational sentences, often 15–25 words.
3. **Name the principles back** to the user in 3–6 bullets with the quoted line that shows each, and ask 3–8 targeted questions (the list in §2 minus what the sample answered). Wait for the answers.
4. **Record** in `text-style.md`: principles; 5–10 style markers, each with one quoted example from the user (sentence shapes, punctuation such as em dash without spaces, deliberate repetitions, emotion in direct speech, never a pun); "never" rules with the reason; intentional repetitions (copy them into `design/script/whitelist.txt`); locked lines. Abstract adjectives like "natural" or "punchy" do not steer a rewrite; a list of observed devices does, and it tells you which repetitions are intentional.
5. **Rewrite the rest by the same logic**, scene by scene, and keep a running list of facts you invent (§6).
6. **Sample check before delivery:** pick 10 new lines at random; for each, tick which markers it follows or breaks. Fix the breaks before the user sees them.
7. **No code change** until the package is approved.

Fog Watch, a sample diff (illustrative):

| Old line | User's rewrite | Principle |
|---|---|---|
| The lamps are out. The fog is here. | Pip, the harbor lamps just went out, all ten of them, and I can't see the end of the pier. | context before action; one full sentence instead of two short ones; names the listener |
| Keep the lighthouse burning, and the fleet comes home. | If the lighthouse goes dark, the boats hit the rocks when they come home in six nights. | stakes and a deadline instead of a "do X, and Y" slogan |
| I am the Murk. Your lights end tonight. | I am the Murk, and I am tired of your little fires. | the villain states what it is and what it wants; "little fires" becomes a callback |

## 4. Treat the user's own lines as theirs

- Fix only clear language errors and strong machine tells. Keep their deliberate devices, even ones a checker flags.
- Every touched line goes into a was / now / why table in the package. Anything beyond grammar or a strong tell becomes a question, not an edit.
- Never retypeset their quotes (an agent once replaced the user's spaced hyphen with an em dash inside a quote and had to restore it).
- Before proposing to cut or change any string, trace who wrote it (`author` column in `strings.csv`). A later session proposed removing an interjection from an error title without knowing it was the user's own word; the user kept it.
- When the user insists on a line you flagged (editorial policy, tone): flag once with the rule and one alternative; if the user repeats the choice, implement it verbatim, mark it `locked`, and add it to "Settled — do not raise again" in `docs/TASTE.md`.

## 5. Turn every reaction into a rule

Each rejection or approval goes into `docs/TASTE.md` → Text, in the format `- Rejected <what> — «the user's words» → Rule: prefer … / never … (applies to: copy)`. Apply the ledger before the next rewrite. Seed rules that recurred in the source project (offer them as questions, not as defaults the user never chose):

- tagline quips and puns at line ends → "no punchlines; humor only from character";
- formula hooks in promo captions → "no mirrors, triplets, colon pointers";
- telegraphic short lines → "length follows clarity; split at sentence boundaries";
- paraphrasing humanizer services → "do not offer again";
- a leading "The" in hero and item names → removed, asked per category;
- mixed letter case → one case everywhere;
- insider metaphors → plain genre words;
- a brand line built from a game metaphor → a line from the real offer;
- an interjection in an error title → kept (the no-interjection rule is for labels and buttons only).

When the user changes one category ("drop 'The' from hero names"), ask one yes/no question for each neighbouring category with the same pattern (items, bosses, places) instead of extending the change silently.

## 6. Invented facts

Concrete details make text human but silently extend the lore. Keep a running list while writing: new fact, where it appears, whether the game shows it. Put it at the top of every package; nothing invented ships without a yes. Lines you wrote in a character's voice without the user's sample stay `state=placeholder` until approved. Example of what goes wrong: a rewrite said a character "runs the power grid" in a game that has no grid; another made two scenes disagree about who controls the city's screens.

## 7. Detector and grammar tools belong to the user

The user may want to run their own AI detector or grammar tool. Hand over paste-ready text (`strings_check.py export --format checker`), ask for flagged lines back, rewrite those by hand, show before → after. If a detector or grammar connector is configured, probe it with one call before planning around it; in the source project one never connected across several sessions. Never report a score you did not measure. Details: `ai-tells.md` §6.
