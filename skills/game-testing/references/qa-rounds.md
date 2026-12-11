# QA rounds — finders, triage, lanes, verifier

A QA round finds whole categories a single pass misses (platform issues, drift from the concept). It is expensive — many agents and a large share of a usage limit — so it runs only on a slice the creator has played and kept.

## 1. When a fan-out is waste

- Before `GATE-SLICE`: the concept may still change. In the source project two full QA rounds were spent on a prototype abandoned right after the creator played it.
- While a balance decision is pending: fixes would move frozen numbers.
- While the release check runs (`pgrep -fl predeploy`): edits void it; queue findings instead.
- When one focused scenario would answer the question.

## 2. The round

⛔ GATE-WAVE: number of agents, lenses, model and effort per agent, rough share of the weekly usage limit (one broad game audit in the source project cost about 5% of a weekly limit), machine plan (one browser agent at a time, `nice -n 15`, muted), expected output. Check usage after the wave.

1. **Finders** in parallel, each with one lens and read-only access:
   - click playtest (full flow by real input, two engines);
   - platform (WebKit, phones in emulation, storage, input, fonts, slow network);
   - simulation review (rules, bots, balance report);
   - UI review (with `game-ux-ui`'s audit rules);
   - concept check (the build against `design/concept.md`, story and goal).
   Only the click-playtest and platform finders drive browsers — one at a time.
2. **Findings schema** (one file per finder, merged by the lead): id, severity (blocker / major / minor / polish), area, files, evidence (screenshot path, command output), repro steps, suggested fix, confidence, class (defect / artifact / expected / taste).
3. **Triage** (the lead): fix / ask the user / defer / reject, each with a reason; taste and design-domain items go to the user.
4. **Fix lanes** through `game-build`: each lane owns its files (gameplay; UI and platform; visuals); no two lanes edit one file.
5. **Verifier**: reruns every suite, plays the full flow in two engines, lists stale screenshots, updates `game/tests/COVERAGE.md`.

Source benchmark: one round of five finders produced about 70 findings, about two thirds of them fixed; the verifier then played the whole chapter in both engines without a failed step and flagged stale screenshots.

## 3. After the round

- An ops log (time, action, PIDs) is part of the round's materials; correlate any crash with it before filing (`functionality.md` §11).
- When an interrupted agent leaves failing tests, write one line per failing test — "test wrong" or "code wrong", with the reason — before touching game code.
- Run the independent checker on the round's report (numbers against files, "done" against the disk); mention its result.
- STATUS log: findings count by severity, fixed, deferred, waiting on the user; DECISIONS for every item the user decided.

Template: `../templates/qa-round.md`.
