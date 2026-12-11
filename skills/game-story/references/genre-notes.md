# Genre notes — how much story, and in what shape

Open this at step 1 of the procedure, when deciding how much story the game needs, and whenever the game is not a linear campaign with cutscenes.

Fog Watch, used in examples here, is the plugin's fictional running example: copy the format, never its names, lines or numbers into the user's documents.

The source project was a 2D tower-defense campaign with a story, portraits and cutscenes; the rules in SKILL.md come from it. The notes below adapt them to other genres.

General practice (not from the source project).

## 1. Pick a story depth first

| Depth | What `design/story.md` contains | Typical genres |
|---|---|---|
| None | Logline, retell, primer, frame (opposition, deadline and lives may be "— (n/a: <reason>)"), glossary seed, budgets; `<!-- story:mode light -->` | arcade, score attack, pure puzzle |
| Light | The above plus the chapter pattern and a short beat table per world, 1–3 cutscenes (intro, midpoint, ending) | runner, idle/clicker, puzzle with worlds, casual platformer |
| Campaign | The full template | tower defense, platformer with a plot, action-adventure, roguelite hub |
| Narrative-first | The full template plus the choices section (8a, see §4); `<!-- story:mode narrative -->`: opposition, deadline and lives only if the story has them | visual novel, narrative adventure, dialogue-driven mystery, story with embedded puzzles |

Recommend the lightest depth that gives the player a reason to play the next level. Even with no story, the frame (what is at stake, what the player must do) and the glossary (names of things the HUD shows) still matter: every term is introduced before use whatever the genre.

## 2. Notes per genre

- **Tower defense (the source project).** One location = one battle, 4–6 battles, fixed order, chapter pattern "ask → battle → reward and ally", lives tied to the stakes, deadline as story time between battles. Pacing (overlapping waves vs waves after a clear plus a build breather) changes battle length a lot: one rule change made battles 2.1–2.8× longer in the source project, so story length estimates wait for the pacing rule from the Core Lock.
- **Platformer.** Group levels into worlds; one beat-table row per world, one cutscene per world at most. Teach each new move through level design first, and use text only for what the level cannot show. Environmental storytelling (what the background shows) carries more than dialogue; the function ledger still applies to every prop.
- **Puzzle.** A framing device is enough (a character who needs the puzzles solved, a place being restored). Never put a cutscene between consecutive puzzles; reward a world, not a level. The "rule explained before it matters" column maps to puzzle mechanics: introduce, practice, combine, twist (the four-step kishōtenketsu shape works well per world).
- **Runner / endless.** The story lives at the edges: one line at run start, milestone unlocks, a short ending if there is one. No cutscene may interrupt a run. Text budget before first play: two or three lines.
- **Idle / clicker.** Story drips through milestone messages and unlock descriptions; the glossary matters more than the plot because the HUD shows many resources. Name each resource by what it means, and keep near-synonyms (gold, coins, money) out of the same screen.
- **Roguelite.** The world reveals itself across runs: the beat table becomes a reveal table keyed by run count or bosses beaten. Death should fit the fiction. Hub characters get the characters table; keep their facts in the fact sheet because players hear them many times.
- **Narrative / visual novel.** Story is the game, so the text budgets are larger, but the frame still comes first and the retell test still applies to the main route. The opposition may be time, a secret or the player's own doubt; write `— (n/a: <reason>)` for fields that do not exist rather than inventing them. A story with embedded puzzles (read → choose → solve a puzzle → the next scene) is one loop: puzzles go in the beat table's "Mechanic introduced" column. See §4 for branching.
- **Arcade / score attack.** A title-screen line and an attract-mode loop are usually all the story needed. Use light mode.
- **3D games.** Animated cutscenes cost far more in 3D; the "portraits over a few backgrounds" approach still works as dialogue panels over the paused scene or a fixed camera.

## 3. Pacing story against short browser sessions

- Browser sessions are short (Fog Watch targets 5–10 minutes). Keep text per level under about one minute of reading, and keep cutscenes skippable.
- Put a one-line recap on "Continue" for players returning after days ("Night 3: the market is dark, Tobi needs help").
- Never block first play behind more than the "lines before first play" budget.

## 4. Branching stories

- Prefer branch-and-bottleneck: choices change lines and small outcomes, then routes merge at fixed story points. Full branching multiplies writing, art and testing by every branch.
- Fill the choices section (`<!-- story:choices -->`, section 8a of the template): choice point, options, where each leads (level or cutscene id, or `end`), flags set. The lines and the exact graph live in `design/script/strings.csv` (columns `choice_id,next,condition,sets_flag`); `game-writing`'s `strings_check.py check` finds missing targets, unset flags and dead ends, and `export --format graph` hands the graph to the narrative test pack.
- Keep one canonical route for the retell test and the fact sheet; branches may not contradict the fact sheet.
- Free level order is a form of branching: cutscenes may not reference other chapters, and each level is balanced for the weakest possible player state.

## 5. Structure lenses (optional)

Use a lens only to check pacing, never as a template to fill:
- Three acts — setup (frame), confrontation (the repeated chapter pattern), resolution (finale). Most short campaigns already have this shape.
- Kishōtenketsu — introduction, development, twist, conclusion; useful for puzzle worlds and for introducing a mechanic over four levels.
- The hero's journey — usually too heavy for a 30–60 minute web game; borrow only "the call" (someone asks for help) and "the return" (the ending shows the world restored).
