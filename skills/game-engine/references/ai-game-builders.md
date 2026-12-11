# Hosted AI game builders — smoke test first, stop after two wrong outputs

Open this when the user wants to "just give the art and story to an AI and get a game", names a hosted AI game builder, or asks whether one could replace building in code. Template: `templates/builder-smoke-test.md`.

## 1. What happened in the source project

The user expected an AI game builder to turn the concept and the art into the game. A full handoff package was prepared first — an English concept, a design document and a few dozen reference images — roughly seven hours of work. The builder kept producing a 3D scene for a strictly 2D concept, even after "strictly 2D" was stated, the 2D model was selected and the references were labeled as 2D illustrations. It was never confirmed that the package was used. About two days were lost. The agent then built the 2D game in its own code: the first level was playable after about 14 hours and the first chapter in under 24.

Lessons: probe before packaging; fix the stop rule and the fallback before the first attempt; describe the view as drawing conventions, not camera numbers.

## 2. When a builder is worth a try

- The user wants a quick mood prototype or a throwaway one-screen test of the core loop.
- The genre is one builders handle by default (simple arcade or 3D scenes).
- The user accepts the builder's hosting, export and data terms (state the facts; the user decides).

Not worth it when the game needs a headless simulation for balance, a strict 2D style from approved art, exact control over files, or a debug API for testing — builders rarely offer these. Say so in one line, then run the test if the user still wants it.

## 3. The one-screen smoke test

1. **Fallback first.** Pick the fallback stack (usually the top candidate from the shortlist) and write it into the card before attempt 1.
2. **One screen, one mechanic, 2–3 references.** The core loop on one screen; no menus, no story, no level list.
3. **Settings explicit.** Choose the 2D (or 3D) model or mode by hand — never "Default"; turn public remixing off; note every setting so failures can be diagnosed.
4. **The lock list as explicit negatives.** For a 2D concept: "flat 2D sprites drawn in a three-quarter top-down view, no perspective, no 3D models, no 3D camera, no camera rotation". Avoid camera angles in degrees and the words "dimensional", "sculpted", "volumetric" — they were associated with 3D output in the source project (a hypothesis, not isolated; the stop rule does not depend on it).
5. **Judge against the concept at game size.** Screenshot next to the concept reference: right dimension? right camera? right genre and mechanic? does the art follow the references or did the builder redraw it?
6. **Stop rule.** Two wrong outputs (one attempt plus one correction counts as two) → stop, record the verdict, switch to the fallback. Do not "try one more phrasing".
7. **Only after a pass**: ask the builder questions in §5, then run a bounded pilot (`pilot.md`) in it like any other candidate.

✅ CHECKPOINT after the test: show both screenshots with the reference, the verdict line and the fallback; ask "continue with the builder for a pilot, or switch to <fallback>?"

Spend: builders usually charge credits per generation. Each paid attempt is a paid run → ⛔ GATE-SPEND with the credits per attempt × 2 and the cap from `docs/BUDGET.md` (never ask the budget question again; if BUDGET has no cap for this provider, ask for one).

## 4. Facts seen about the category (as of Nov–Dec 2026, medium confidence — verify on the builder you use)

- A model selector with Default / 3D / 2D, where the default may be 3D; an experimental real-time 3D mode.
- Length presets that can top out around ten levels — compare with the concept's level count.
- A public remix setting that may let others copy the game.
- Prompts and attachments go to model providers; training opt-out may be by email only.
- Attachment formats and size limits may be unpublished; credit pricing with a small free tier.

These come from one product in one month. Treat them as a checklist, not as facts about any builder. Data-sharing terms are stated as facts with their source; they are never analyzed and never a gate (`../game-studio/references/gates.md` §4).

## 5. Questions to settle before any paid art for a builder

- Are uploaded images used as final sprites, or only as references the builder redraws?
- Does it support our animation method (key poses, sprite sheets, cut-out rigs)?
- Attachment formats and size limits?
- Can a project switch between 2D and 3D? Is the default 3D?
- Can the code be exported and hosted elsewhere? Who owns the output (facts only)?
- Can we add the debug API and a seeded simulation, or test it only by hand?

Hold paid art generation for the builder until these are answered: images made for one pipeline can be useless in another.

## 6. Recording

- `reviews/YYYY-MM-DD_builder-smoke-<builder>.md` from the template, with screenshots in `art/review/`.
- `design/engine.md` §3: one row per builder tried, with the verdict and whether the stop rule fired.
- DECISIONS: the user's choice after the checkpoint, verbatim.
- TASTE (Game feel or Art): a rejection such as "3D output for a 2D concept" becomes a rule: "Strictly 2D; switch tools after two wrong outputs."
