# Story review — the passes to run before the story lock (✅ CHECKPOINT)

Open this at step 9 of the procedure, after every section of `design/story.md` is filled, and again after any rewrite. Run the passes in this order; write fixes into the story file and one line per fix into the "What changed and why" note you show the user.

## Pass 1 — mechanical lint (2 minutes)

```bash
python3 <skill-base>/scripts/story_lint.py --root . design/story.md
python3 <skill-base>/scripts/story_lint.py --root . design/story.md --scan design/script   # once dialogue exists
```

Fix every error. Read every warning and either fix it or note why it stays. The lint reads sections by their anchor comments, bullets by order and table columns by position, so headings may be in any language. What it checks: frame fields, retell length, plot-object count, empty beats, mechanics without a rule explained, chapters without a next need, time left going up, cutscene ids and backgrounds, character fields, orphan ledger elements, terms used before introduction, spoilers before the reveal, dead terms, budgets, leftover placeholders.

What it cannot check is everything below.

## Pass 2 — the retell, cold

Cover the file. From memory, say the story in two sentences. If you need the file or a third sentence, the arc is still too complex (see `frame-and-arc.md` §3). Better: ask the `game-fresh-eyes` agent (owned by `game-studio`) to read only sections 1–5 and retell them; compare its retell with section 2.

## Pass 3 — causal chain only

Read the beat table top to bottom, looking only at "Ends on (next need)" and the next row's "Beat". For each pair ask: does the outcome of this level create exactly this need? Is the need anchored to the central stake? In the source project the user asked for chapters "as logically connected as possible"; after the rewrite a reviewer pass that looked only for gaps in this chain still found three. Run this pass as its own read, not mixed with other checks.

## Pass 4 — "why would they?"

For every beat and every villain action ask two questions:
1. Why would this character do this, given their want?
2. Does this make a later beat unnecessary?

Typical catches from the source project: enemies must stay corrupted until the finale, otherwise freeing a district would fix them and the finale is pointless; a villain does not attack the thing it wants to keep; three rescue devices for one problem are two too many — one is enough for the player. List every world rule (what the villain's influence does, what winning a level changes) and test each against the villain's single goal and the ending.

## Pass 5 — helper never decisive

For each scene with a helper, ally or guide, read the characters table's job column and the beat: the player performs the decisive action; the helper opens a path, gives a tool or buys time. Reject any beat where a helper finishes the fight, wins the race or completes the goal.

## Pass 6 — lives, deadline and fact sheet

- "Lives =" matches the current stakes; the same word appears in the primer and the glossary.
- Time left drops between levels in a way the story explains.
- Every number in the cutscene purposes matches the fact sheet.

## Pass 7 — shown, not told

Each turning point in the arc table has a visual beat and a cutscene id. The thing the player fights for appears whole, with a greeting line, before it is threatened.

## Pass 8 — fiction stays fiction

No product feature, price, slogan, corporate message or lesson inside dialogue, world or villain. Brand presence, if any, only where `design/goal.md` puts it. No tagline jokes in purposes or character notes; humor comes from character and situation.

## Pass 9 — canon and superseded ideas

Quote the canon lines each cutscene depends on (villain goal, helper role) and check the purpose against them. Every idea dropped in this or earlier versions sits in "Superseded ideas" with its dead terms.

## Pass 10 — spoilers

Read every tease: no numbers, no effect named. Every spoiler word sits in the secrets table so the lint can guard it.

## Pass 11 — "what may still read confusing"

Write 2–5 bullets in section 16: the places a first-time player might stumble, each with the reason. Show them to the user at the gate and ask the user to mark lines. Do not hide doubts to make the gate look clean.

## Report format

Verdict first, then the fixes, then the footer from `../game-studio/references/evidence-and-reports.md`:

```
Story review v2 — ready for the story lock (lint: 0 errors, 1 warning kept: 9 characters, the user asked for all of them)
Fixed: 3 causal gaps (N2→N3, N4→N5, N5→N6), 1 helper-decisive beat (N5), 2 terms used before introduction (oil, drifter)
Checked: lint, cold retell, causal chain, why-would-they, helper, lives/deadline/facts, shown-not-told, fiction, canon, spoilers
Not checked: how the lines will sound (game-writing), whether a first-time player understands the intro in play (game-testing)
```
