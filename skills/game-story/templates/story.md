<!--
design/story.md — the story frame of the game (skill: game-story, web-game-studio).

How to fill this file:
- Write it in the user's language. Translate headings, labels and column titles freely.
- Keep three things exactly as they are, because scripts/story_lint.py reads them:
  1. the anchor comments (story:<name> inside HTML comment brackets, one per section);
  2. the ORDER of the bullets in the frame, arc, cutscene and budget sections;
  3. the ORDER of the columns in every table.
- Replace every <placeholder>. Use "—" for "nothing here" in a table cell.
- A frame or primer field that does not fit the game is written  — (n/a: <reason>),
  e.g. "— (n/a: no villain; the puzzles are the opposition)". It passes in every mode.
- Level ids (first column of the beat table) and cutscene ids (first column of the
  cutscene list) are short tokens without spaces: N1, L2, C0, C3a. Other cells refer
  to them by these ids.
- Mode: the anchor under the title; change `full` to `light` or `narrative` if needed.
  Keep it on a line of its own (the lint reads the mode only from there).
    story:mode full       campaign: opposition, deadline, lives and enemies required.
    story:mode light      little or no story: beats, cutscenes, secrets may stay
                          short or empty; opposition, deadline, lives optional.
    story:mode narrative  story-first (visual novel, narrative adventure):
                          opposition, deadline, lives optional; section 8a
                          (choices) required — "— (n/a: linear story)" if linear.
- This file is the canon for plot facts. Dialogue lives in design/script/ (game-writing).
-->

# Story — <game title>
<!-- story:mode full -->

Version: v1 · Status: draft · Locked: — (D-___) · Based on: design/concept.md v<N>

## 1. Logline
<!-- story:logline -->

<One sentence: who the player is, what they protect or achieve, against whom, and why it is urgent.>

## 2. Retell test
<!-- story:retell -->

<Two sentences a player could say to a friend after the intro. If it takes three, the arc is too complex.>

## 3. World primer (three lines)
<!-- story:primer -->

- Enemies or obstacles: <who or what stands in the way and why, one line>
- World rule: <how the core mechanic fits the fiction, and what "lives" mean if there are any, one line>
- Who we are: <the player character and their helper, one line>

## 4. The frame
<!-- story:frame -->

- Opposition — what stands in the way (a villain, a rival, time, the puzzle itself): <its single goal or nature, said plainly — no mystery; e.g. "the villain wants …">
- Stakes — what is lost: <what is lost if the player fails; visible on screen before it is threatened>
- Deadline (if any): <a number the HUD also shows; story time between levels unless a real-time timer is a core mechanic>
- Player must: <the player's task in one sentence>
- Lives = (if any): <what one life is in the fiction; derived from "Stakes">

Opening checklist — the first scene answers, in this order:
1. Who am I? <…>
2. Where am I? <…>
3. What went wrong? <…>
4. What happens if I fail, and by when? <…>

Narrator: intro and ending only; in between, <guide character> gives context.

## 5. The arc
<!-- story:arc -->

- MacGuffin (plot object): <none | exactly one object>
- Shape: <beginning → middle → end in three short clauses, each caused by the previous one>
- Order: fixed <or: free — then no cutscene may reference another chapter>

Turning points (shown on screen, not told):

| Turning point | Shown how (portrait, line, effect) | Where (level or cutscene id) |
|---|---|---|
| <the thing the player fights for, seen whole> | <portrait + greeting line> | <C0> |

## 6. Chapter pattern
<!-- story:pattern -->

<One line used by every chapter, e.g. (tower defense): someone asks for help → one battle → the district lights up and an ally joins with one tool; (narrative with puzzles): a letter asks a question → one room puzzle → the answer opens the next letter.>

## 7. Beat table
<!-- story:beats -->

One row per level (or per chapter for games with many short levels). Column order is fixed.

| Level | Location | Beat (who asks → what happens) | Mechanic introduced | Rule explained before it matters (where) | Cutscene before | Cutscene after | Ends on (next need) | Time left | Line budget |
|---|---|---|---|---|---|---|---|---|---|
| <N1> | <location> | <who asks → what happens> | <one new mechanic or —> | <line/hint id and when, or —> | <C1> | <C2> | <the concrete need that drives the next level> | <6> | <12> |

## 8. Cutscene list
<!-- story:cutscenes -->

- Backgrounds: <bg-a>, <bg-b>, <bg-c>
- Portraits: <speaker ids that need portraits, with expressions if any>

Cutscenes are speaker portraits over a few still backgrounds. Column order is fixed.

| ID | When | Speakers (portraits) | Background | Purpose (what changes for the player) | Line budget |
|---|---|---|---|---|---|
| <C1> | <before N1> | <narrator, hero, guide> | <bg-a> | <frame: who, where, what went wrong, deadline> | <8> |

## 8a. Choices (branching games)
<!-- story:choices -->

Optional; required in narrative mode (write "— (n/a: linear story)" here if the game does not branch). Delete the section for linear campaigns. Options and "Leads to" are comma-separated, one target per option (level id, cutscene id, or `end`). The lines themselves live in `design/script/strings.csv` (columns `choice_id,next,condition,sets_flag`, game-writing).

| Choice point | Options | Leads to | Flags set |
|---|---|---|---|
| <L3-door> | <open the door, wait for the guide> | <L4, C5> | <trusted_guide> |

## 9. Characters by role
<!-- story:characters -->

| Id / name | Role (one phrase) | Want | Job in the plan (player does X; they enable Y) | Voice note | First appearance (+ the line that states the role) |
|---|---|---|---|---|---|
| <hero id> | <the player character> | <…> | <player does the decisive action> | <how they talk, sentence length, what they care about> | <C1> |

## 10. Function ledger
<!-- story:ledger -->

Every character, prop, item and place that will get art needs at least one job.

| Element | Gameplay role | Story role |
|---|---|---|
| <element> | <role or —> | <role or —> |

## 11. Reveals and secrets
<!-- story:secrets -->

Hidden rewards stay hidden: tease without numbers, reveal only where they pay off.

| Secret | Teased where (how) | Revealed in | Spoiler words (must not appear before the reveal) |
|---|---|---|---|
| <secret> | <"?" slot on the hub, a line "this might matter at the end"> | <C9> | <word1, word2> |

## 12. Fact sheet
<!-- story:facts -->

Numbers and facts that dialogue, HUD and data must agree on. Render them from data, not by hand.

| Fact | Value | Source |
|---|---|---|
| <deadline at the start> | <6 nights> | <this file §4> |

## 13. Glossary seed (in order of introduction)
<!-- story:glossary -->

Every player-facing term, name and mechanic word, in the order the player meets it. "Introduced in" is a level id or a cutscene id. scripts/seed_glossary.py copies these rows into docs/GLOSSARY.md.

| # | Term | Kind | Meaning (one line) | Introduced in | Casing / notes |
|---|---|---|---|---|---|
| 1 | <term> | <name · place · enemy · mechanic · resource · item> | <…> | <C1> | <as written> |

## 14. Text budgets
<!-- story:budgets -->

- Lines before first play: <10>
- Words before first play: <120>

Budgets are per surface, never per dialogue line: dialogue length follows the thought and long lines split at sentence ends (game-writing).

| Surface | Budget | Unit | Notes |
|---|---|---|---|
| <cutscene, one scene> | <12> | <lines> | <split lines above the box limit at sentence ends> |

## 15. Superseded ideas
<!-- story:superseded -->

Dead motifs, so no later agent revives them. "Dead terms" must not appear anywhere above.

| Idea | Dead terms | Replaced by | Decision |
|---|---|---|---|
| — | — | — | — |

## 16. What may still read confusing
<!-- story:confusing -->

- <line or beat, and why a new player might stumble>

## 17. Open questions and decisions taken by the agent
<!-- story:open -->

- Decided by the agent (correct me if wrong): <numbered list>
- Open questions for the user: <numbered list, each with a recommended answer>
