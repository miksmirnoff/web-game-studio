# Frame and arc — how to write them, how to simplify them

Open this when you write sections 1–6 of `design/story.md` (logline, retell, primer, frame, arc, chapter pattern), when the user changes the premise, or when the user hands you a simpler plot.

Fog Watch, used in examples here, is the plugin's fictional running example: copy the format, never its names, lines or numbers into the user's documents.

## 1. The frame comes first, plainly

The frame is four plain statements plus the lives line. Write them before any scene, show them to the user, and only then build the beat table. Opposition, deadline and lives are required only in `full` mode; a field that does not fit the game is written `— (n/a: <reason>)` (e.g. "— (n/a: no villain; the puzzles stand in the way)"), which the lint accepts in every mode. Never invent a villain, lives or a deadline just to fill the frame.

| Field | Write | Avoid |
|---|---|---|
| Opposition (villain wants) | One goal in plain words: "The Murk wants to put out every light in Saltmere so it can settle over the town for good." | Mystery motives, "dark plans", two goals, a goal revealed late |
| Stakes (player loses) | Something the player has seen whole on screen first: the town's light, the fleet | An abstraction the player never saw ("balance", "the future") |
| Deadline | A number the HUD shows: "6 nights" | "soon", "before it is too late" |
| Player must | One sentence of action: "keep the lighthouse burning every night and relight one district per night" | A list of tasks |
| Lives = | The stakes in the HUD: "harbor lamps; each creature that reaches the lighthouse puts one out" | A metaphor left over from an older premise |

Why plainly: in the source project the user played the first build and could not tell what the villain wanted; the user then dictated a two-sentence frame that became the title hook. If the first minute does not say who the player is and why the fight matters, players skip every later cutscene.

Opening checklist — the first scene answers these four questions, in this order: who am I, where am I, what went wrong, what happens if I fail and by when. Use a narrator only for the opening and the ending; in between, a guide character in the world gives context (in Fog Watch, Pip).

Deadline as story time. Unless a real-time timer is a deliberate core mechanic, show the deadline as a fixed value per level that drops between levels (Fog Watch: "Nights left: 6" → 1). A real countdown inside battles adds pressure and balance work the story does not need. Keep the numbers in the beat table's "Time left" column and in the fact sheet, and have the build render them from data. In the source project a deadline that seemed to jump between two scenes was in fact consistent with the canon; checking the fact sheet avoided a needless change.

Lives = stakes. Keep one "Lives =" line next to the stakes. Whenever the stakes change, re-derive lives and list every place the old word lives (HUD, defeat screen, result grades, dialogue). In the source project lives started as a metaphor tied to the first premise and had to be re-derived when the stakes changed; a leftover metaphor reads as nonsense, and the HUD and defeat art depend on it.

## 2. The retell test

Write two sentences a player could tell a friend after the intro. Sentence 1: the villain's goal and the stakes with the deadline. Sentence 2: what the player does, the repeating pattern and how it ends.

If you need a third sentence, the arc has too many parts. Cut before you continue. The test is also the clarity check `game-testing` runs later on a first-time player: "can a new player restate the goal after the intro?"

## 3. One causal arc, at most one MacGuffin

- One villain goal, one central stake, one ending that resolves it.
- At most one plot object (MacGuffin). Count every named device that connects levels: stolen items, keys, vehicles, lists, second rescue plans, second villains, prologue fights. More than one → cut or merge.
- No beat exists only to justify a level gimmick. If a level needs a reason, take it from the chapter pattern.
- Every chapter's outcome creates the concrete need of the next chapter, anchored to the same central stake. Write it in the beat table's "Ends on (next need)" column.

Why: agent-written plots accumulate connecting devices. One draft in the source project collected a stolen item, a vehicle, a hidden list, two competing rescue plans, an extra prologue battle and a duel; the user called it confusing and dictated a simple shape. The simple arc removed those devices and most of the planned levels, and clean versions followed within minutes once the user's shape was on the table.

## 4. The chapter pattern

Define one pattern for every chapter and fill it per level. Fog Watch: someone from a dark district asks for help → one night of defense there → the district lights up and the person joins with one tool.

- Progression comes from the chapter pattern itself (winning a level, solving a room, reaching the next scene); do not add a second progression system the core loop does not need. In the source project, tying progression to winning the level (the district lights up, an ally joins) removed a whole planned subsystem (dialogue checks with trust values and personal items). In a narrative game, the choices are the loop: keep their flags in the choices table (section 8a), not in a separate stat system.
- One location = one level for a first web game; 4–6 levels for a story campaign (the source project settled on a handful of battles, down from about three times as many planned levels).
- Fixed order unless free order is a core goal. Free order means no cutscene may reference another chapter and every level must be balanced for the weakest player state.
- The ally who joins says what they will do for the goal. Allies collected like tokens with no stated purpose read as machine-written.

## 5. Show the turning points

List every turning point of the premise (what is lost, who changes sides, what is revealed) in the arc section's table with how it is shown: a portrait, a greeting line, a visual effect. Give the thing the player fights for a face and one greeting line in the opening, so later lines can echo it. Do not tell a turn in narration later; show it the moment it happens. The source project's user asked twice for the protected character to appear whole before it was corrupted; players care about recovering something only if they saw it whole.

## 6. Helpers enable; the player decides

In every scene with a helper, ally or guide, write "the player does X; the helper enables Y" in the characters table. The helper opens a path, gives a tool or buys time; the player performs the decisive action. A reviewer pass in the source project caught a helper finishing a race, defending a floor and launching the final device herself; if the helper wins, the player feels robbed.

## 7. Entertainment first

Fun > story > the creator's goal > education. No corporate message, product feature, price, slogan or lesson inside the fiction (dialogue, world, villain). If the game serves a brand, the brand appears only where `game-goal-metrics` placed it (usually one helper role, UI chrome, end cards), and any line that names the company is marketing copy handled by `game-writing` with the owner's sign-off. In the source project the first concept rewrite drifted into teaching and compliance sections and cost a full rewrite after the user said the game must be fun first.

## 8. When the user simplifies the plot: adopt the simpler arc entirely

When the user dictates a simpler shape ("one villain, one goal, no side plot"), treat it as the new canon, not as edits to your draft.

1. Write the user's shape down verbatim as a decision (`docs/DECISIONS.md`, the user's words in quotes).
2. Rebuild sections 1–7 from that shape. Do not graft surviving devices from the old draft onto it.
3. Move every dropped device to "Superseded ideas" with its dead terms, so the lint and later agents keep them out.
4. Re-check each remaining beat with "why would this character do this?" against the new villain goal.
5. List artifacts made under the old story as stale (see §9).

Also purge inherited motifs: before writing a new scene, quote the canon lines it depends on (villain goal, helper role). In the source project a final cutscene reused a gag from a draft in which the villain had a different motive; the user rejected it.

## 9. Re-lock after a change

If the story changes after the story lock (`✅ CHECKPOINT`, game-story step 11) (premise, villain goal, stakes, lives, level order, a character's role), before continuing:

| What changed | Stale artifacts to list in STATUS |
|---|---|
| Villain or villain goal | villain portraits and lines, enemy roster and names, boss design, finale cutscene |
| Stakes or lives | HUD lives icon and label, defeat screen, result grades, every line using the old word |
| Level order or count | cutscene list, location scenes, balance baselines, time-left numbers |
| A character's role | character sheet, card subtitles, first-appearance line |
| A glossary term | strings, icons named after it, glossary rows (mark replaced, never delete) |

Show the table and the cost to the user before rebuilding, record the decision, bump the story version, ask the story-lock `✅ CHECKPOINT` again, and update the Locks row to the new version with State `re-locked` (see `../game-studio/references/stage-map.md`).
