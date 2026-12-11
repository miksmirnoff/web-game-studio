# Story questions — one batch, recommended answers marked

Ask only what `design/concept.md`, `design/goal.md`, `docs/DECISIONS.md` and `docs/TASTE.md` do not already answer. At most five questions at once, each with 2–4 concrete options and one marked "Recommended". Use the AskUserQuestion tool when it is available. Ask in the user's language. Write each answer into `design/story.md` and `docs/DECISIONS.md` (the user's words verbatim) right away.

> Example rows mentioning Fog Watch are fictional: replace them with the user's own content; never keep them.

## Batch A — the frame (ask first)

1. **Story depth.** How much story should the game have?
   - None — a one-screen setup, then play
   - Light — an intro, a line per level, an ending
   - Campaign — a cutscene before and after each level (Recommended for a story-driven tower defense like Fog Watch)
   - Narrative-first — the story is the game, with choices
2. **The opposition and the stakes, in one sentence.** Who or what stands in the way (a villain, a rival, time, the puzzle itself), and what does the player lose if it wins?
   - Offer the agent's one-line proposal built from the concept pitch, marked Recommended, and one alternative. If nothing opposes the player, the field is written `— (n/a: <reason>)`.
3. **Deadline.** Is there one?
   - Story time that drops between levels, shown in the HUD (Recommended)
   - A real-time timer inside levels (a core mechanic; affects balance)
   - No deadline
4. **Tone of the plot.**
   - Serious plot; humor only from characters and situations (Recommended)
   - Light and playful throughout
   - Comedy first
5. **Your own ideas.** Do you already have a plot shape, scenes or lines you want kept? (Free text; if yes, they become canon and the agent builds around them.)

## Batch B — structure (ask after the frame is approved, only if still open)

1. **Level order.** Fixed order (Recommended for a story) / free choice on a map.
2. **Narrator.** Intro and ending only, a guide character in between (Recommended) / narrator throughout / no narrator.
3. **Allies.** Does each chapter add a person who joins with one tool (Recommended for Fog Watch-style campaigns) / no allies / one companion for the whole game.
4. **Secrets.** Hidden collectibles that pay off at the end (teased, never explained early) / none (Recommended for a first game unless the concept lists them).
5. **Cast size.** Keep it to the characters the concept names plus one per chapter (Recommended) / add more.

## Example of a filled answer line in DECISIONS

```
### D-008 — Story frame: the Murk wants to put out every light; six nights; serious tone
- Why: the user picked the frame and tone options in batch A.
- The user's words: «<verbatim answer, in the user's language>»
- Alternatives considered: real-time timer; comedy tone
- Replaces: —
- Status: active
```
