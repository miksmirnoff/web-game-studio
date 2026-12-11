# Question bank — the idea Q&A

Open this at step 1 of the procedure. It holds the eight questions, their options and the recommended defaults, plus how to ask them.

## How to ask

- Ask in the user's language. Keep the option labels short; put the reason for the recommendation in one line.
- At most 8 questions in total, in 1–2 batches. Use the AskUserQuestion tool when it is available; it takes up to 4 questions per call, so batch 1 and batch 2 below are one call each.
- Every question has one option marked **Recommended**. A user who answers "go with your recommendations" has answered all of them — record that sentence verbatim.
- Skip any question the first message already answered, and say so: "You said it's for phones, so I skipped the platform question."
- If the user has an existing pitch, draft or design document, read it first and ask only about what it leaves open.
- After each batch, write the answers into the draft notes for `design/concept.md` §1–§2 and a DECISIONS entry with the user's words. Do not wait until the end.
- In the source project a batch of four multiple-choice questions was answered in a single message, three of them by picking "Recommended". Open questions ("what kind of game do you want?") stall; concrete options with a default move.

## Batch 1 — feeling, references, player, purpose

**Q1. What should the player feel in the first minute?**
Options: cozy and curious / tense and clever / playful and silly / heroic and powerful / calm and meditative.
Recommended: derive from anything the user already said; otherwise "playful and clever" (fits most short browser games).
Why it matters: the feeling picks the genre shortlist and the mood words, and it is the test for every later "is this fun?" question.

**Q2. Name 2–3 games you love or that feel close to what you imagine.**
Options: free text; or "suggest some" — then offer 3 well-known games that match Q1.
Recommended: "suggest some" if the user hesitates.
Why: references turn taste into acceptance criteria. Later each becomes "take X; not Y" (see `directions.md` → "References: take and not").

**Q3. Who plays it?**
Options: kids 6–9 / casual players 10+ (Recommended) / genre fans / game developers and industry people / coworkers or customers of a brand.
Why: target player sets difficulty, reading level, session length and tone policy.

**Q4. Why does this game exist for you?** (opens `game-goal-metrics`)
Options: fun and learning / portfolio piece (Recommended when unsure) / brand awareness / leads for a business / sales of a product / a gift or event.
Follow-up in the same question: "How will you know it worked?" — offer one metric per option, e.g. portfolio → "N plays and N comments on the itch.io page in 30 days"; leads → "N site visits from the game in 30 days".
Why: in the source project the goal stayed unwritten for about four weeks; when it finally became "leads plus brand", link cards, an authors screen and brand plates were retrofitted onto screens already designed, and lead capture collided with earlier decisions about where the brand may appear.
If the answer is brand, leads or sales: also ask, inside this question, "Where may the brand appear?" with default "one helper character, the story frame or a final card — never in the mechanics". Detailed brand questions belong to `game-goal-metrics`.

## Batch 2 — platform, length, constraints, boundaries

**Q5. Where and how will people play?**
Options: phones and computers, touch and mouse (Recommended for web) / computers only, mouse and keyboard / phones only, touch / also gamepad.
Follow-up: phone orientation — landscape (Recommended for most action, strategy and tower defense) / portrait (Recommended for one-thumb puzzle, runner, idle) / both.
Follow-up: the game's own text language(s) — the language we are talking in (Recommended) / another language / several (which one first?). If the user wrote only in one language and said nothing else, record that language without asking and show it in the lock list.
Why: input and the smallest device class constrain camera, hit areas, HUD size and art readability before any art exists. The text language picks the fonts (their letter coverage), line lengths and letter case; `game-writing` copies it into `text-rules.json`, so it must never default silently to English. Record it in concept §1 "Game text language(s)" as BCP 47 tags, first = primary (e.g. `ru (primary); en later`).

**Q6. How long is one sitting?**
Options: 1–3 minutes (arcade, runner, puzzle level) / 5–10 minutes (Recommended) / 20–40 minutes / open-ended (idle).
Why: session length plus the pacing rule decide level length; see `minimal-game.md` → pacing.

**Q7. What are your limits?**
Two sub-answers in one question:
- Time: "a weekend" / "2–4 weeks of evenings" (Recommended default assumption) / "2–3 months".
- Your own art skills: none / sketches / can draw final art / 3D.
Why: scope S/M/L follows from time; the asset method per class follows from art skills and from the provider accounts and caps already in `docs/BUDGET.md`. Money and accounts are asked once, at the `game-studio` kickoff — never ask them again here. If BUDGET has no caps, write "budget not set" in concept §2 and keep the asset method tentative.

**Q8. Must-haves and no-gos?**
Options: free text with prompts — "anything that must be in it (a character, a place, a mechanic)?" and "anything it must never be or show (gore, guns, a style you dislike, real brands)?"
Recommended: "no gore, no real weapons, nothing scary for 10+" when the user has no answer.
Why: no-gos become the "Not this" list and the violence and tone policy; must-haves are checked against the minimal-game pass.

## What the bank deliberately does not ask

Camera, 2D/3D, genre, pacing and title are not asked up front: they come out of the three directions and the minimal-game pass, where the user can compare costs. Story details belong to `game-story`; brand lines and links to `game-goal-metrics`.

## Example (fictional) — Fog Watch answers as recorded

Shows the format only; never copy these answers into the user's documents.

| Q | Answer |
|---|---|
| Q1 feeling | Cozy and a little spooky |
| Q2 references | "Kingdom Rush, and something cozy like A Short Hike" |
| Q3 player | Casual players 10+ |
| Q4 purpose | Portfolio piece on itch.io; metric: 300 plays and 5 comments in 30 days |
| Q5 platform | Phones and computers, touch and mouse, landscape; game text in English (en-US) |
| Q6 session | 5–10 minutes |
| Q7 limits | Evenings for ~8 weeks; sketches only (caps were already in docs/BUDGET.md from the kickoff) |
| Q8 boundaries | Must have a lighthouse; no gore, no guns |

## Other genres — what changes

- Puzzle or idle aimed at phones: recommend portrait in Q5 and 1–3 minute sessions in Q6.
- Narrative games: Q2 references often are books or films; ask for one game too, so the interaction model is anchored.
- 3D: add to Q7 "can you model or rig in 3D?" — without that, 3D raises cost sharply (see `genre-notes.md`).
- Games for kids under 10: Q3 changes reading level and session length; note that the content policy is stricter (no fear, no loss shown harshly).
