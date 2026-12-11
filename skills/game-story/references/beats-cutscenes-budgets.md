# Beats, cutscenes, glossary and text budgets

Open this when you fill sections 7–14 of `design/story.md`: the beat table, the cutscene list, characters, the function ledger, secrets, the fact sheet, the glossary seed and the text budgets.

Fog Watch, used in examples here, is the plugin's fictional running example: copy the format, never its names, lines or numbers into the user's documents.

## 1. The beat table: the story serves the mechanics

Build the table from the concept's mechanics ledger (`design/concept.md`), not from plot ideas. One row per level; for games with many short levels, one row per chapter or world.

| Column | How to fill it | Common mistake |
|---|---|---|
| Level | Short id without spaces: N1, L2, W3 | Long names; ids that change between drafts |
| Location | One location per level | Two levels in one location (merge them or turn one into a cutscene) |
| Beat | "who asks → what happens", from the chapter pattern | A beat that needs a new mechanic |
| Mechanic introduced | At most one new mechanic or enemy family per level; "—" if none | Several new rules at once in level 1 |
| Rule explained before it matters | Where the player learns the rule: cutscene id, hint, first-encounter card, and when | "The player will figure it out" |
| Cutscene before / after | Cutscene ids from the cutscene list | Ids that are not in the list |
| Ends on (next need) | The concrete need that drives the next level; "—" only for the last | "And then they go to the next district" |
| Time left | The deadline value shown in the HUD for this level | Values that go up |
| Line budget | Lines of in-level text (hints, barks, one-time reminders) | Leaving it empty and letting text grow |

Rules for the table:
- Every mechanic, resource, threat and lore word the HUD shows must be introduced in the story before its first use, be visible on screen when it is mentioned, and be tied to what the player does. In the source project a mechanic was mentioned in dialogue but its world rule was never stated, so the enemy effect, the loss title, the lives and the currency all made no sense to players; the explaining lines existed in data but never fired.
- Explain a rule right before it matters, then remind once at the moment it first fires in play (a one-time line the first time a creature reaches the lighthouse).
- Never add a mechanic, mode or screen because a beat needs it. Stop at `⛔ GATE-SCOPE` (see `../game-studio/references/gates.md`). In the source project a story-driven chase level was built with its own camera, simulation and test suite, then removed when the user kept only the core loop.
- Function ledger: every character, prop, item and place that will get art has a gameplay role, a story role, or both. The source project's user asked "what is this for?" about a drone companion, a kettle, a food-themed fortification and a whiteboard after seeing the images; each was cut, after art had been paid for.

## 2. Cutscenes: portraits over a few backgrounds

- A cutscene is dialogue with speaker portraits over a still background. Animated scenes, camera moves and per-line illustrations multiply art cost; ask before planning any (`⛔ GATE-SCOPE`).
- Reuse backgrounds: list them once in the first bullet of the cutscene section and keep the count small (Fog Watch: five backgrounds for eight cutscenes). The lint warns above eight.
- Each cutscene has one purpose stated as what changes for the player. Each must answer: where are we, what is wrong here, what do we do next.
- Every character's entrance has a reason in the story; the first appearance contains one line that states the role.
- Turning points get their own beat with a visual (glitch, color change, lights going out), not a narrator sentence. Textless beats need checking frame by frame later; flag them for `game-testing`.
- Lines respond to each other; ban identical line templates across chapters ("X is safe. I'm in!" three times in a row read as machine-written in the source project, and more than half of the cutscenes were rewritten).
- The cutscene list feeds `game-locations` (backgrounds) and `game-characters` (portrait list with expressions). Name expressions only where the scene needs them.

## 3. Characters by role

Columns: id/name, role in one phrase, want, job in the plan ("the player does X; they enable Y"), voice note, first appearance with the line that states the role.

- Keep the cast small: the lint warns above eight named characters. Every named character needs a want and a job.
- The voice note is one line: how they address people, sentence length, what they care about. Two speakers must not sound interchangeable; `game-writing` turns the note into a voice rule.
- The villain may state the role in their own first line ("I am the Murk, and I am tired of your little fires.").
- Card subtitles and boss subtitles derive from the role phrase.

## 4. Reveals and secrets

- Hidden rewards stay hidden. Tease them without numbers (a "?" slot, a line like "someone left a lantern out here"), reveal the effect only in the story moment where it pays off, conditional on what the player collected. In the source project a hub screen explained up front what the hidden collectibles would do in the finale; the user asked for it to stay hidden until the last mission.
- Put the words that would spoil the secret in the "Spoiler words" column. The lint fails if they appear in any beat or cutscene before the reveal; run it with `--scan design/script` once dialogue exists.

## 5. Fact sheet

Numbers and facts that the dialogue, the HUD and the data must agree on: deadlines per level, counts, who controls what, what is broken and what is intact, how many lives. Mark invented numbers `PLACEHOLDER` until balance sets them. After every rewrite, check each fact across scenes; the build renders deadline numbers from the same data as the HUD.

## 6. Glossary seed, in order of introduction

- One row per player-facing name, place, enemy, mechanic word, resource and item, in the order the player meets them. "Introduced in" is a level or cutscene id.
- Prefer plain genre words over insider metaphors, and never use a word that collides with browser or interface vocabulary (window, tab, screen, menu) for an in-world thing. In the source project an in-world device named with a common interface word read like an instruction about the browser, and seven lines had to change.
- Name resources by what they mean in the story, not by the art metaphor; keep the metaphor in the art. Change the name in text before any icon is drawn.
- Check each new name against every other name in the table: no enemy and tower may share a word.
- The lint fails when a term appears in a beat or cutscene before the row's "Introduced in". Its match is a heuristic: whole words plus up to three trailing letters, and for non-ASCII words the last letter may change (case endings). Check flagged hits by eye.
- After approval, `scripts/seed_glossary.py` appends the rows to `docs/GLOSSARY.md`. `game-writing` owns the glossary from then on (banned synonyms, callbacks, casing).

## 7. Text budgets

Two kinds of limits exist, and only one belongs to the story frame:

| Kind | Example | Owner |
|---|---|---|
| Per surface (allowed) | lines before first play, lines per cutscene, words per enemy card, words per menu screen | this skill sets them; `game-ux-ui` checks them per screen |
| Per dialogue line (not here) | "every line under 60 characters" | never; `game-writing` splits long lines at sentence ends to fit the box |

Why no per-line caps: in the source project early caps (most lines under 60 characters, one idea per line, about six lines per cutscene) forced every line into "short statement + short consequence"; in one version almost no sentence exceeded 20 words, and both readers and AI-detection services flagged the rhythm as machine text. The user then decided that length follows clarity and lines above the box limit (about 110 characters there) split into two screens at a sentence boundary.

Starting budgets (adjust with the user; the first two are from the source project's UI gate, the rest are defaults):

| Surface | Budget |
|---|---|
| Lines before first play | ≤ 10 |
| Words on a card (enemy, item, character) | ≤ 40 |
| Words on a menu or hub screen | ≤ 90 |
| Lines per cutscene | 6–10 |
| Lines of hints and barks per level | 4–6, one rule per hint |
| Words before first play | 100–150 (a reading minute for young or casual players is short) |

The lint checks that the line budgets of the cutscenes placed before level 1 do not exceed "Lines before first play".

## 8. Genre differences

See `genre-notes.md` for how much of this table a puzzle, runner, idle or arcade game needs (often only the frame, primer, glossary and budgets, in light mode).
