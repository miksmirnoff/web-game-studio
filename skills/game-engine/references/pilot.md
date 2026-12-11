# The bounded pilot — a gray-box of the core loop in the top candidate

Open this at step 5. Template: `templates/pilot-card.md`.

## 1. Why a pilot, and why bounded

A comparison table cannot tell whether the core loop feels right, whether the weakest phone keeps up, or whether the rules really run headless in this stack. A short pilot answers that before art and code pile up on the choice. In the source project the agent's own 2D gray-box became playable within a day (first level after about 14 hours, the first chapter in under 24), which is the scale to aim for.

Unbounded pilots cost more than they save: one open-ended technique bake-off on top models used about 12.5 M subagent tokens and helped exhaust a usage limit. So every pilot has one question, a time box and pass criteria fixed before it starts.

## 2. Rules

1. **One question.** "Can we place, upgrade and fight one wave at 60 fps on the weakest phone, with the rules running headless?" — not "let's try Phaser".
2. **Gray-box only.** Shapes and flat colors; no final art, no story, no polish. Code-drawn placeholders through the asset registry's fallback path, so real art can drop in later without code changes.
3. **The contract from day one.** Even a pilot separates the rules into a pure module, exposes `window.__game` with the ready signal, and mutes under `navigator.webdriver` — that is half of what the pilot tests.
4. **Time box.** Default one working day of agent time for a 2D game, two for 3D. Stop at the box even if unfinished; "unfinished at the box" is a result.
5. **Pass criteria fixed in advance** (`templates/pilot-card.md` §2): end-to-end loop, `sim_determinism.mjs` PASS, `sim_guard.py` 0 hits, debug contract works, bundle weight, frame time on desktop and on the weakest phone, no console errors in WebKit.
6. **The user plays it.** A link or a local URL the user opens; record the words verbatim. Frame-time numbers come from a visible GPU browser on AC power without screenshots during timing (`../game-studio/references/studio-rules.md`).
7. **Installs are a checkpoint.** Before `npm install`, `brew install` or any download: ✅ CHECKPOINT in plain words — "I'd install <name> (about <size>, used only while building / ships in the game) — ok?"; version and license go into the DECISIONS entry. Install inside the project, never into a temporary folder that a later cleanup deletes (a `node_modules` symlinked into a scratch folder broke a build after a session ended).
8. **One agent, or a small wave.** A pilot is normally one build agent plus a check. More than 3 parallel agents needs ⛔ GATE-WAVE.
9. **Runner-up only on failure.** Do not pilot every candidate. Pilot the runner-up only when the top choice fails a criterion that the runner-up plausibly passes.

## 3. When to skip the pilot

Skip it (and record why in `design/engine.md` §4) when all are true: a common genre in a mainstream stack the agent knows well, 2D, no unusual hosting, and the user prefers to go straight to the vertical slice. The slice then carries the pilot's pass criteria. Example (fictional): Fog Watch could skip it; its `fog-watch-engine.md` runs it anyway because the beam ability's frame cost on phones was unknown.

## 4. Outcomes

| Outcome | Next |
|---|---|
| All criteria pass, the user likes it | ✅ CHECKPOINT: engine decision → lock `design/engine.md` |
| Fails on weight or phone frame time | Try the lighter runner-up, or cut effects into a low tier; re-measure |
| Fails on headless rules | Move rules into a plain module; if the stack prevents it, accept browser-only testing as a recorded decision, or switch |
| The loop itself is not fun | Not an engine problem: back to `game-idea` (⛔ GATE-LOCK re-lock if the loop changes) |
| Time box hit, unclear | Show what exists; ask for one more bounded box or a decision |

Keep or throw away the code: decide at the end. Pilot code that already follows the contract can become the slice's skeleton in `game-build`.
