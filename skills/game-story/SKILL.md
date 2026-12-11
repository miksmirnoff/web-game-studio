---
name: game-story
description: >-
  Use when the user wants the story frame of a web game: "write the story", "plot for my game", "story frame", "villain", "chapters", "what happens in each level", "cutscene list", «сюжет игры», «сюжетная рамка», «история для игры». Also use after the concept's Core Lock and before character, location or cutscene art, and whenever the user simplifies or changes the plot. Not for final dialogue (game-writing). Produces design/story.md (logline, two-sentence retell test, world primer, the frame (opposition, stakes, deadline and the player's task; modes full, light and narrative), one causal arc, a repeated chapter pattern, a per-level beat table, cutscenes as portraits over a few backgrounds, characters by role, secrets, fact sheet, text budgets) and seeds docs/GLOSSARY.md in order of introduction.
metadata:
  version: "0.1.0"
---

# Game story

Turns a locked concept into a story frame the whole team builds from: what stands in the way, what the player loses, by when, and what the player does about it, laid out level by level so that every rule is explained before it matters and every chapter ends on the next need. The frame is short on purpose. The story serves the mechanics, the lore stays small, and the lines themselves are written later by `game-writing`.

## Contract

**Requires**
- `design/concept.md` with the Core Lock recorded: a `GATE-LOCK` row for the concept in the `Locks` table of `docs/STATUS.md` (genre, core loop, camera, pacing rule, mechanics ledger with cut list, 5-line pitch with the opposition (a villain, if there is one)).
- `docs/STATUS.md`, `docs/DECISIONS.md`, `docs/TASTE.md` (created by `game-studio`).
- Optional: `design/goal.md` (whether a brand layer exists and where it may appear), `docs/GLOSSARY.md`, any plot, scenes or lines the user already wrote.

**Produces**
- `design/story.md` (`Status: locked`, version `vN`), from `templates/story.md`.
- New rows in `docs/GLOSSARY.md`, appended by `scripts/seed_glossary.py`.
- Decisions in `docs/DECISIONS.md`, a log entry and a `Locks` row in `docs/STATUS.md`.
- Asks for the `✅ CHECKPOINT` story lock (before any location, cutscene or story-character art; a decision checkpoint, not the Core Lock gate) and, when the story would need something the concept does not have, `⛔ GATE-SCOPE`.

If the concept or its lock is missing, say so and offer to run `game-idea` first. For a small gap (say, the villain's goal is vague), ask 1–3 questions, record the answers as decisions, and continue.

## When to use

- The concept is locked and the game needs a plot, chapters, a villain, cutscenes or a reason to play the next level.
- The user changed the premise, villain, stakes or level order, or dictated a simpler plot.
- A later skill found a story gap (a term with no explanation, a chapter with no reason), and the fix belongs in the frame.

Use another skill instead:
- No concept or no Core Lock yet → `game-idea`.
- Dialogue, narration, hints, UI copy, voice rules, AI-tell checks → `game-writing` (it starts from this file).
- Character sheets and portraits → `game-characters`; backgrounds and maps → `game-locations`.
- Brand lines, end cards, calls to action → `game-goal-metrics`, then `game-writing`.
- The title and its namesake search → `game-idea` (`game-writing` re-checks it before release).

## Inputs

Read these first, in this order, and quote what you rely on:
1. `docs/STATUS.md` → the `## Now` section and the `Locks` table. Stop if the concept is not locked (see Contract).
2. `design/concept.md` → at-a-glance block, pitch, Core Lock, pacing rule, mechanics ledger, cut list, violence and tone line, references.
3. `docs/DECISIONS.md` → every active decision about premise, villain, tone, levels; the user's own words beat your summary of them.
4. `docs/TASTE.md` → the Text and Game feel sections; story rejections recorded earlier.
5. `design/goal.md` if present → is there a brand layer, and where may it appear. If absent, assume none in the fiction.
6. `docs/GLOSSARY.md` if present → terms already fixed (keep them).
7. Any story material the user wrote → it becomes canon, and you build around it.

Talk to the user in the user's language. Write `design/story.md` in the user's language unless the user prefers otherwise; glossary terms are written in the game's target language(s).

## Outputs

| File | Made from | Notes |
|---|---|---|
| `design/story.md` | `templates/story.md` | Keep the anchor comments `<!-- story:... -->`, the order of bullets in frame/arc/cutscene/budget sections and the order of table columns; the lint reads them. Headings and labels may be translated. |
| `docs/GLOSSARY.md` | `scripts/seed_glossary.py` | Append-only section "Story terms (seeded by game-story)". |
| `docs/DECISIONS.md` | `../game-journal/templates/` format | One decision per approved frame, simplification, and lock. |
| `docs/STATUS.md` | `../game-journal/templates/` format | Log entry and `Locks` row; stale list after a re-lock. |
| `docs/TASTE.md` | `../game-journal/templates/` format | Story rejections turned into rules. |

A complete worked example is in `references/fog-watch-story.md`; it passes the lint. Fog Watch is fictional: copy the format and level of detail, never its names, lines or numbers into the user's documents.

## Procedure

Resolve this skill's paths from its base directory (shown as `<skill-base>` below); run commands from the project root and pass `--root .`.

1. **Load context.** Read the inputs above. Write down in one short block what the concept already fixes (genre, loop, levels, mechanics in order, villain, tone) and what is open. Then check `design/story.md` with `python3 <skill-base>/../game-studio/scripts/stage_status.py --root . --file design/story.md`: `untouched-template` (the scaffold's copy of `templates/story.md`) — fill it in place. If it holds the user's content, this is a revision: take a snapshot first (a git commit, or `bash <skill-base>/../game-journal/scripts/snapshot_patch.sh --root . begin story-v<N+1> design/story.md`, owned by `game-journal`; `save` after the edit), then edit in place and bump `Version:`. Never overwrite user content and never keep `story_v<N>.md` copies.

2. **Pick the story depth.** None / light / campaign / narrative-first (see `references/genre-notes.md`). Recommend the lightest depth that gives the player a reason to play the next level. Example (fictional), Fog Watch: campaign. The template carries `<!-- story:mode full -->` on its own line under the title (campaign); change `full` to `light` for none or light (beat table, cutscene list and secrets may stay short) or to `narrative` for narrative-first (opposition, deadline and lives only if the story has them; the choices section 8a is required). The lint reads the mode only from an anchor on its own line. If the user decides the game needs no story file at all, record the decision and the Locks row `| design/story.md | — | checkpoint: story frame | D-### | n/a |`, then hand off.

3. **Ask the open questions in one batch.** Use `templates/story-questions.md`, batch A: at most five questions, 2–4 options each, one marked Recommended, and only what the files do not answer. Record each answer at once as a decision with the user's words verbatim (format in `../game-journal/templates/`).

4. **Write the frame first.** In `design/story.md` (see step 1), fill sections 1–4: logline, the two-sentence retell, the three-line world primer, and the frame (opposition, stakes, deadline as a number, player must, lives =), plus the opening checklist. A field the game does not have is written `— (n/a: <reason>)`; never invent a villain, lives or a deadline to fill the frame. Method and examples: `references/frame-and-arc.md` §1–2.
   Example (fictional), Fog Watch frame: "The Murk wants to put out every light in Saltmere so it can settle over the town for good. If the lighthouse goes dark, the fleet coming home in six nights hits the rocks. Keep the lighthouse burning and relight one district per night. Lives = harbor lamps."

5. **Frame check-in.** Show the user sections 1–4 as plain text (not a summary) and ask for a yes or corrections in words. Record the answer as a decision. Do not build the beat table on an unconfirmed frame: every later section derives from it. If the user rewrites the frame or simplifies it, apply step 13 now.

6. **Arc and chapter pattern.** Fill sections 5–6: the MacGuffin line (none or exactly one), the arc shape in three causal clauses, fixed or free order, the turning points with how each is shown on screen, and one chapter pattern used by every level. Method: `references/frame-and-arc.md` §3–6.

7. **Beat table.** Fill section 7 from the concept's mechanics ledger, one row per level (or per world for games with many short levels). At most one new mechanic and one new enemy family per level, each with the place where its rule is explained before it matters; each row ends on the next need; time left never goes up; a line budget per level. Method: `references/beats-cutscenes-budgets.md` §1.
   ⛔ GATE-SCOPE: if a beat would need a mechanic, mode, screen or animated scene that the concept does not have, stop and show the change, its cost (art, map, UI, code, test) and what it replaces. Default: change the beat, not the game.

8. **Cutscenes, characters, ledger, secrets, facts.** Fill sections 8–12: cutscenes as speaker portraits over a short backgrounds list, each with one purpose and a line budget; characters by role with want, job ("the player does X; they enable Y") and a voice note; the function ledger for every element that will get art; reveals and secrets with spoiler words; the fact sheet with every number (mark invented ones `PLACEHOLDER`). Method: `references/beats-cutscenes-budgets.md` §2–5.

9. **Glossary seed and text budgets.** Fill section 13 with every player-facing term in order of introduction (each "Introduced in" is a level or cutscene id) and section 14 with lines and words before first play plus per-surface budgets. Method: `references/beats-cutscenes-budgets.md` §6–7.

10. **Review.** Run the passes in `references/story-review.md`:
    ```bash
    python3 <skill-base>/scripts/story_lint.py --root . design/story.md
    ```
    Fix every error; read every warning. Then do the human passes: cold retell, causal chain only, "why would they?", helper never decisive, lives/deadline/facts, shown-not-told, fiction stays fiction, canon and superseded ideas, spoilers. For an independent read, ask the `game-fresh-eyes` agent (owned by `game-studio`) to retell sections 1–5 without seeing your notes. Write 2–5 bullets in section 16 "What may still read confusing" and the agent's own decisions in section 17.

11. **Story lock.**
    ✅ CHECKPOINT: show the whole `design/story.md` (the file, not a summary), the lint verdict line, the "What may still read confusing" list and the "decided by the agent" list. Ask: "Lock this story as v<N>? Location, cutscene and story-character art will be made from it." Wait for the user's own yes.

    On yes: record the user's words verbatim in `docs/DECISIONS.md`, set `Status: locked · Locked: D-___` in the file, and add the `Locks` row `| design/story.md | v<N> | checkpoint: story frame | D-### | locked |` to `docs/STATUS.md`. How checkpoints and gates are recorded: `../game-studio/references/gates.md`.

12. **Seed the glossary.**
    ```bash
    python3 <skill-base>/scripts/seed_glossary.py --root . design/story.md docs/GLOSSARY.md --dry-run
    python3 <skill-base>/scripts/seed_glossary.py --root . design/story.md docs/GLOSSARY.md --source "design/story.md v<N>"
    ```
    The script appends only missing terms and never edits existing lines.

13. **When the user simplifies or changes the plot (any time).** Adopt the simpler arc entirely: record the user's shape verbatim, rebuild sections 1–7 from it without grafting old devices, move each dropped idea to "Superseded ideas" with its dead terms, re-run step 10, and ask the step 11 `✅ CHECKPOINT` again (Locks State `re-locked`). If a lock already existed, list stale artifacts in STATUS before rebuilding (table in `references/frame-and-arc.md` §9).

14. **Handoff.** Write the STATUS log entry and the handoff notes (see Handoff below), then name the next skill to the user with one recommendation.

## Rules that prevent expensive mistakes

1. **State the frame up front, plainly.** What the opposition wants (a villain, if there is one), what the player loses, the deadline as a number, what the player must do; the first scene answers who, where, what went wrong, what if I fail and by when. Why: in the source project the user played the first build and could not tell what the villain wanted, and dictated the frame afterwards; every cutscene written before it had to change. Apply: frame first (step 4), check-in before the beat table (step 5).

2. **One causal arc a player can retell in two sentences, with at most one MacGuffin.** Why: one agent draft collected a pile of connecting devices; the user called it confusing, and the simplified arc removed them along with most of the planned levels. Apply: the retell section and the MacGuffin line; the lint fails a three-sentence retell and warns on two plot objects.

3. **When the user simplifies the plot, adopt the simpler arc entirely.** Why: grafting surviving devices onto the user's shape brings the confusion back; once the user gave the shape, clean versions took minutes, not days. Apply: step 13; dropped ideas go to "Superseded ideas" with dead terms the lint guards.

4. **The story serves the mechanics.** Every beat maps to a level and a mechanic from the concept; no beat exists to justify a gimmick; no mechanic is added for the plot without `⛔ GATE-SCOPE`. Why: a story-driven chase level was built with its own simulation and test suite, then removed when the user kept only the core loop. Apply: build the beat table from the mechanics ledger.

5. **One chapter pattern.** Tower defense: someone asks for help → one battle → the district lights up and an ally joins with one tool. Narrative with puzzles: a letter asks a question → one room puzzle → the answer opens the next letter. Progression follows the pattern; no second progression system the core loop does not need. Why: a repeated pattern is easy to understand, write and build as data, and in the source project it removed a whole planned dialogue-check subsystem. Apply: section 6, used by every beat row.

6. **Each chapter ends on the next need.** Why: loosely linked chapters read as a level list; after a rewrite for "logically connected" chapters, a review pass still found gaps, and allies collected like tokens forced a rewrite of more than half of the cutscenes. Apply: the "Ends on" column, then the causal-chain-only review pass.

7. **Every term is introduced before it is used, and every rule before it matters.** Why: a mechanic and its world rule were mentioned but never explained, so the enemy effect, the loss title, the lives and the currency made no sense to players. Apply: the glossary seed in order of introduction, the "Rule explained before it matters" column; the lint fails a term used before its row's "Introduced in".

8. **Lives express the stakes.** Keep "Lives =" next to "Player loses"; re-derive it whenever the stakes change and list every place the old word lives. Why: a lives metaphor left over from an older premise reads as nonsense, and the HUD and defeat art depend on it.

9. **No corporate or teaching messages inside the fiction.** Fun first; brand lines live only where `design/goal.md` puts them and go through `game-writing` and the owner. Why: the first concept rewrite drifted into teaching and compliance sections and cost a full rewrite. Apply: review pass 8.

10. **Hidden rewards stay hidden.** Tease without numbers; reveal only where the reward pays off. Why: a hub screen that explained the finale bonus up front had to be rewritten at the user's request. Apply: the secrets table with spoiler words; the lint catches spoilers before the reveal.

11. **Keep the lore small.** A cast of at most about eight named characters, a function ledger for every element that gets art, a fact sheet for every number. Why: the source project cut a drone companion, a kettle, a themed fortification and a whiteboard only after their images existed. Apply: sections 9–12; the lint warns on orphans and a large cast.

12. **Helpers enable; the player decides.** Why: a reviewer caught a helper finishing a race and launching the final device herself; the player feels robbed. Apply: the "Job in the plan" column and review pass 5.

13. **Show turning points on screen.** Give the thing the player fights for a face and a greeting before it is lost, and show the turn as a beat with a visual. Why: the user asked twice to see the protected character whole before its corruption; a late narrated reveal reads as exposition.

14. **Budgets per surface, never per dialogue line.** Why: early per-line caps produced a staccato rhythm (almost no sentence over 20 words) that readers and AI-detection services flagged as machine text. Apply: section 14; `game-writing` splits long lines at sentence ends.

15. **Check every new scene against the canon.** Quote the villain's goal and the helper's role before writing a beat; mark superseded drafts. Why: a final cutscene reused a gag from a draft in which the villain had another motive, and the user rejected it.

The full studio rules (decisions, taste ledger, canon precedence, evidence) are in `../game-studio/references/studio-rules.md`.

## Failure modes → do this instead

"Rule N" in this table means this skill's rule N above, not a studio rule.

| Symptom | Instead |
|---|---|
| A narrative or puzzle game gets an invented villain, lives or deadline to pass the lint | `<!-- story:mode narrative -->` or `light`; write `— (n/a: <reason>)` |
| The user, after playing: "what does the villain even want?" | Frame first with the four plain statements; frame check-in before any table (steps 4–5) |
| "It all sounds confusing" | Two-sentence retell, at most one MacGuffin, adopt the user's simpler shape entirely (rules 2–3) |
| A level exists only because the plot needs a chase or a puzzle | Change the beat, not the game; `⛔ GATE-SCOPE` for any new mode |
| Recruitment, trust or negotiation systems appear in the plan, and the core loop does not need them | Progression follows the chapter pattern (rule 5); in a narrative game, choices and flags go in section 8a |
| Chapters read like a list of levels | "Ends on (next need)" for every row; causal-chain-only review |
| A HUD word or mechanic has no explanation | Glossary seed in order of introduction; rule explained before it matters; lint |
| The HUD lives icon no longer matches the story | "Lives =" re-derived; stale list in STATUS (rule 8) |
| Product features, slogans or lessons in the plot | Fiction stays fiction; brand only per `design/goal.md` (rule 9) |
| The map screen explains the secret ending | Tease only; spoiler words in the secrets table; lint `--scan` |
| The user asks "what is this for?" about a prop in finished art | Function ledger before any art (rule 11) |
| The helper wins the final fight | "Player does X; helper enables Y" per scene (rule 12) |
| An old villain motive resurfaces in a new scene | Canon quote before each scene; superseded ideas with dead terms (rule 15) |
| Dialogue capped at short lines sounds robotic | Budgets per surface only (rule 14) |
| Deadline numbers disagree between scenes | Fact sheet; time-left column; the build renders numbers from data |
| The agent writes final dialogue here | Stop at purposes and line budgets; `game-writing` writes the lines |

## Definition of done

- [ ] `design/story.md` exists with every anchored section filled (or light / narrative mode declared) and no template placeholders.
- [ ] `story_lint.py` verdict PASS; remaining warnings explained in section 17.
- [ ] The frame has all five fields filled or written `— (n/a: <reason>)` where the mode allows; a deadline, if any, is a number; "Lives =", if any, matches "Stakes".
- [ ] The retell is two sentences; the MacGuffin line names none or one object.
- [ ] Every level row has a beat, an "Ends on" need (except the last), a rule explained for each new mechanic, a time left that never rises and a line budget.
- [ ] Every cutscene has a purpose, a listed background and a line budget; the backgrounds list is short.
- [ ] Every character has a role, a want, a job and a voice note; no helper takes the decisive action.
- [ ] The function ledger has no orphan; the fact sheet holds every number; invented numbers are marked `PLACEHOLDER`.
- [ ] Secrets are teased without numbers and revealed only at the payoff.
- [ ] The glossary seed is in order of introduction, and `docs/GLOSSARY.md` has the rows.
- [ ] Text budgets are set per surface, and the cutscenes before level 1 fit "Lines before first play".
- [ ] Human review passes done; "What may still read confusing" written and shown.
- [ ] Story lock `✅ CHECKPOINT` passed: the user's words in DECISIONS, the `Locks` row (`checkpoint: story frame`, State `locked`) in STATUS, `Status: locked` in the file.

## Handoff

Write, in the formats from `../game-journal/templates/`:
- **STATUS** — a log entry: story vN locked, files, lint verdict, review passes run, what was not checked (how lines will sound; whether players understand the intro in play), and the rollback (the snapshot patch id or the git commit). Under "Waiting on the user": open questions from section 17. After a re-lock, the stale artifacts.
- **DECISIONS** — the frame, the depth, the simplifications and the lock, each with the user's words verbatim.
- **TASTE** — every story rejection as a rule, e.g. `- Rejected a plot with a stolen item and a chase — «user's words» → Rule: one causal arc, no connecting devices (applies to: copy)`.
- **GLOSSARY** — seeded by step 12.

Next skills (recommend one):
- `game-writing` — the style note and the intro scene from the frame and the opening checklist now; bulk dialogue after the vertical slice. It gets the beat table's line budgets, the characters' voice notes, the fact sheet and the glossary.
- `game-characters` — the roster from section 9 and the portrait list (with expressions) from section 8.
- `game-locations` — one location per level from section 7 and the cutscene backgrounds from section 8.
- `game-ux-ui` — the per-surface text budgets and the HUD terms (deadline, lives, currency).
- `game-testing` — the retell test as a clarity check on the first playable build.

## References

- `references/frame-and-arc.md` — writing the frame, the retell, the arc and the chapter pattern; simplifying a plot; the re-lock stale table. Open at steps 4–6 and 13.
- `references/beats-cutscenes-budgets.md` — the beat table column by column, cutscenes, characters, secrets, fact sheet, glossary seed, text budgets. Open at steps 7–9.
- `references/story-review.md` — the eleven review passes and the report format. Open at step 10.
- `references/genre-notes.md` — story depth and shape for platformer, puzzle, runner, idle, roguelite, narrative, arcade and 3D games; branching; structure lenses. Open at step 2.
- `references/fog-watch-story.md` — a complete, lint-clean `design/story.md` for the fictional Fog Watch example. Open when unsure how detailed a section should be; never copy its content.
- `templates/story.md` — the story file (the scaffold places an untouched copy at `design/story.md`).
- `templates/story-questions.md` — the question batches with recommended answers.
- `scripts/story_lint.py` — mechanical checks; modes `full | light | narrative` from the anchor; `--scan <dir>` for dead terms and spoilers in dialogue; `--json`; `--strict`; `--self-test` proves the mode rules on built-in fixtures.
- `scripts/seed_glossary.py` — append-only glossary seeding; `--dry-run`.
- Shared core: `../game-studio/references/gates.md`, `studio-rules.md`, `stage-map.md`, `evidence-and-reports.md`, `agents-and-budget.md`.
