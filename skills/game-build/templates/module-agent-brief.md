# Module agent brief — <module name>

> One brief per building agent. Paths, not pasted context: the agent reads the files itself.
> Fill every field; launch only after ⛔ GATE-WAVE. Example values are fictional.

**The user's words that started this work (verbatim):** «<…>»
**Model / effort:** <capable mid tier / high>   **Max review rounds:** <2>   **Time box:** <…>

## Read first
1. `design/build-brief.md` (precedence §2, Definition of Done §4)
2. `design/engine.md` — architecture contract: ownership table, dependency direction, interfaces, events
3. <interface files, e.g. game/src/contracts/sim.ts, game/src/contracts/events.ts>
4. <concept or ui-spec sections by link>

## You own (exclusive — only you write these)
- <game/src/sim/waves.ts>
- <game/tests/waves.test.ts>
- <notes/waves.md>

## Do not touch
- <game/src/core/* (frozen for this wave)>, <every file owned by another agent>, <design/*>, <docs/*>, save and storage keys
- Need something from another module? Write it in `notes/<your module>.md` under "Requests"; do not edit their files.

## Task
<What to build, in 3–8 lines, with the milestone's Definition of Done items this covers.>

## Rules
- Simulation code never touches window, document, canvas, `Date` or `Math.random`; seeded RNG and fixed step only.
- Every number you invent goes into the data files with `PLACEHOLDER: <why>`.
- Decisions the user did not name are yours: label them as assumptions in the report.
- Run under `nice -n 15`; no browsers unless this brief says so (then muted, one at a time).

## Checks to run before reporting
- <node --test game/tests> — all pass
- <type check> — 0 errors
- <headless sim: node game/tools/sim.mjs --level 1 --seeds 3> — ends

## Report (return exactly this JSON)
```json
{"summary": "", "files": [], "done": [], "stubs_or_todo": [], "notes_for_others": [],
 "decisions": [], "tests": {"command": "", "passed": 0, "failed": 0}, "not_checked": []}
```
