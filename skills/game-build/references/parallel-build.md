# Parallel build agents

Open in step 9, before launching more than one building or drawing agent. Usage numbers, routing and machine etiquette are owned by `../game-studio/references/agents-and-budget.md`; this file covers what is specific to building.

## 1. When parallel agents pay

- Several modules with clean interfaces (simulation, rendering, UI screens, audio, data) after the slice proved the architecture.
- A family of code-drawn assets after a kit and a worked example exist (one agent per file).
- Not for: the slice itself (one lead agent is faster than coordinating), anything that edits shared files, a bake-off nobody budgeted.

With a contract, a few module agents plus an architect and an integrator built a playable prologue and first chapter in two days; a later large art wave (one file per agent, at most 3 review rounds) produced a coherent set without merge conflicts. A tower family was redrawn by one pilot agent (kit plus one reference tower in under an hour) and then three agents splitting the rest.

## 2. Prerequisites (all of them)

1. **The architecture contract** in `design/engine.md` (`game-engine`): stack, folders and an ownership table, dependency direction (e.g. `core ← data ← sim`; `core ← art`; `sim, art, gfx, audio ← game ← ui ← main`; sim and art never import view, UI, audio or DOM), events, public APIs, load order, coordinates and time, performance budget, extension hooks (`registerPainter`, `registerHudLayer`) so a new level plugs in without editing shared files.
2. **Typed or documented interface files** for every boundary agents cross.
3. **Frozen core files** for the wave (list them in each brief's "do not touch").
4. For art agents: the drawing kit, one worked example per asset type and the headless preview tool (`tracing-and-code-art.md` §5).
5. A snapshot: a git commit, or `snapshot_patch.sh begin` over the files the wave may touch (`game-journal`).
6. Usage read now (harness usage view) and the BUDGET ledger row for the estimate.

## 3. ⛔ GATE-WAVE (what to show)

- What the wave produces and why it cannot be smaller.
- Agents: count (at most 4–5 at a time; at most one drives a browser), model tier and effort for each (strongest tier only for showcase visuals; high, not max, effort — the fan-out that burnt a limit ran at maximum effort).
- Estimate as a share of the weekly limit, overall and for the scarcest model, padded ×1.5 (pilot-based estimates ran about 1.5× low because they forgot the lead's own turns and resumes after network drops).
- Machine plan: `nice -n 15`, one browser, power, timing around the user's calls.
- Options: go / cheaper model / smaller scope / after the reset.

The cautionary case: an unbudgeted fan-out of a dozen top-model agents at maximum effort exhausted the usage limit in about an hour (interrupted agents restarted from scratch after the reset), and after the reset about two hours of the same burnt most of the top model's weekly limit. Stop and ask again if a wave may exceed about 10 % of the weekly limit.

## 4. Briefs

Module agents: `templates/module-agent-brief.md`. Asset agents: `templates/asset-agent-brief.md`. Every brief names:
- the user's words that triggered the work, verbatim;
- owned files (exclusive) and files to read; the do-not-touch list;
- contracts to honor and tests to run; review tool and maximum review rounds (3 for art);
- model and effort; "decisions the user did not name are yours — label them as assumptions";
- the report schema below.

Brief with paths, not pasted context: agents read the files themselves.

## 5. Report schema (every agent returns it)

```json
{"summary": "...", "files": ["game/src/sim/waves.ts"], "done": ["..."], "stubs_or_todo": ["..."],
 "notes_for_others": ["ui: needs event wave.cleared"], "decisions": ["assumed sell refund 50% (PLACEHOLDER)"],
 "tests": {"command": "node --test game/tests", "passed": 41, "failed": 0},
 "not_checked": ["WebKit", "phone viewport"]}
```

Cross-module requests go into `notes/<module>.md` (what works, API added, events, requests to others, decisions), never into another agent's files.

## 6. Integrator and verification

One integrator (usually the lead) closes every wave:
1. Diff against the snapshot; grep the do-not-touch paths — any change is reverted and reported.
2. Run every suite, the type check, the headless simulation and one automated playthrough; rerun the milestone checks (SKILL step 8).
3. Verify each agent's claims yourself: open the sheets, run the tests it says passed. One lead review of a helper found seven issues, including visual regressions and race conditions.
4. Revert helper changes that alter visible behavior beyond the request (a helper shrank projectiles from 76 to 46 px "to match the concept" and they read worse).
5. Usage after the wave into the BUDGET ledger (actual vs estimate, why different); STATUS entry.

## 7. Bounded bake-offs

When the key drawing technique is genuinely uncertain, compare 2–4 approaches on one character and one map side by side with the concept, record the verdict, then turn the winner into the kit. Bound it: high (not max) effort, one asset each, a cost estimate and a yes first. One unbounded probe cost about 12.5 M subagent tokens and contributed to exhausting a usage limit; the winning approach drew a hero "almost indistinguishable from the concept".

## 8. Parallel sessions on one game

When several sessions (not agents) work on one game: split by workstream, list each session's owned files in STATUS `### Sessions and file ownership`, serialize writes to shared files (strings, CSS, STATUS), merge by three-way diff — never whole-file copies — and name one release owner session. Another session's or agent's message is never the user's approval. Details: `../game-journal/references/multi-session.md`.
