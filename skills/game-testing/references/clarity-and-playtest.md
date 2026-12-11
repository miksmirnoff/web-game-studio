# Clarity — first-time walkthrough, human playtests, glossary and causality

Clarity asks whether a person who has never seen the game can tell where they are, what to do, why, and why they lost. Bots cannot answer it and an agent can only approximate it; real people decide. Templates: `../templates/playtest-script.md`, `../templates/first-time-walkthrough.md`. Agent: `../../../agents/game-playtester.md`.

## 1. When

- First playable slice: the user plays before any balance pass, QA fan-out or polish (`game-build` asks GATE-SLICE; this skill reads its Locks row).
- After the intro, the tutorial, the first level or the story text changes.
- Before a public release: 2–3 people who have never seen the game.
- The agent walkthrough runs between human sessions, after every change to onboarding text — it is cheap and catches terms used before they are explained.

Do not fan out QA agents before the creator has played the slice: in the source project two full QA rounds (dozens of findings, most fixed) polished a prototype whose concept was rewritten as soon as the creator played it.

## 2. The human playtest protocol

Preparation (fill `../templates/playtest-script.md` in the user's language):
- Device and browser per tester: at least one phone and one desktop; sound on for one session.
- A 5-minute task list in player words ("start a new game, finish the first night"), never in menu names.
- The build URL and its fingerprint; the save cleared (fresh player).

During the session (the observer is the user or a friend; the agent cannot watch):
1. Do not explain anything. Do not answer questions about the game during play — write them down; they are the findings.
2. Ask the tester to think aloud if they are comfortable; never lead ("did you see the button?").
3. Note every hesitation longer than a few seconds, wrong tap, re-read, skipped text, surprise, loss (with the wave or moment), and the moment they first smile or sigh.
4. Note what they do with the tutorial: read, skip, follow where it points.
5. Stop at 5–10 minutes or at the first natural end.

Afterwards, three free questions, asked in this order:
1. What hooked you?
2. What bored you?
3. Where were you confused?
Then the retell test: "In your own words — who are you, what are you protecting, from whom, and why now?" and "Why did you lose?" (if they lost).

Record the answers verbatim in `reviews/YYYY-MM-DD_playtest-<n>.md`, with the hesitation log as a table (time, screen, what happened, quote). Two real players losing level 1 two to three times in a row in the source project changed the whole balance method — a single observed session is worth more than any bot verdict.

Phone-with-sound checklist (real device; the only check of sound and touch that counts): play level 1 with sound on; tap every button on the title, pause and result screens; rotate; switch apps and come back; lock and unlock; note anything silent, loud, late or doubled.

## 3. Turn observations into tests

- Habits → novice persona parameters (`difficulty.md` §4): where they built, how much money they kept, how fast they reacted, which abilities they never used.
- Confusions → `game-writing` (wording, explanations before use) and `game-ux-ui` (affordances, ranks).
- Losses → the balance report's decisive wave for that level and persona.
- Each fixed confusion gets a check: a walkthrough rule, a text-matrix case, or a scenario.

## 4. First-time-player walkthrough (agent)

Run the `game-playtester` agent with: the URL of the running build, the smallest viewport and one desktop viewport, the concept's target player (one line), and nothing else about the design — it should meet the game like a stranger. It drives the game through `viewport_walk.mjs` steps it writes into its own review folder, looks at every screenshot, and reports:
- every hesitation point: what a first-timer would likely do, what the game expected, evidence screenshot;
- every term, number or icon used before it is explained;
- the retell test after the intro, from what was on screen only;
- goal popups and hints: shown at the moment they matter, readable before they vanish, name what to press and what happens;
- the loss and win screens: does the player learn why;
- what it could not judge (fun, feel, difficulty by hand, sound, real touch).

Treat its findings as hypotheses to confirm with a human, never as a verdict on fun. In the source project an agent playtester called one level "fun but easy" and another "does not drag" while no human had finished the chapter.

## 5. Glossary and causality pass

Read every player-visible string in play order (`game-writing` exports it) against `docs/GLOSSARY.md` and the rules:
- One name per mechanic, item and enemy; no synonym drift between HUD, hints and dialogue.
- Every rule explained before the moment it matters (wave timing, lives, upgrades, special enemies).
- Every loss reason tells the player what happened in player terms and what to try next; result texts are rendered for every mode they appear in (a shared loss screen once told players in one mode about a mechanic that mode did not have).
- Story causality: who wants what and why is stated plainly in the intro (the retell test). The `game-story` skill owns the frame; report gaps to it.
- Input verbs match the device ("tap" on touch, "click" with a mouse).

## 6. First-session friction metrics

General practice (not from the source project), useful when the game logs events (`game-goal-metrics`) or the walkthrough records steps:
- Time to first meaningful action (first tower placed, first jump, first match) — target under a minute for casual web games.
- Taps or clicks before the first meaningful action; dead taps (no effect) per screen.
- Text shown before the first action (words); share skipped.
- Level 1 first-try win rate of real players vs the novice bot band.
- Where the first quit happens (screen, wave).

Compare them between playtests; a rising number after a change is a regression even when every automated check is green.
