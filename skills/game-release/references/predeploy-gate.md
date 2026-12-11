# The pre-deploy gate in depth

How to set up, run and read `scripts/predeploy.sh`. `<skill-base>` is the game-release base directory; commands run from the project root.

## 1. Why one command

In the source project the release check became one command after manual checks got skipped under time pressure. It built outside the project, ran type checks and about a dozen scripted flows, walked every screen at six window sizes against a baseline, played the production build by clicks in two engines, and printed READY or NOT READY with the source fingerprint at start and end. A full run took about two hours on a laptop (checks about an hour, the walk about 40 minutes, production clicks about 35 minutes); one walk window took 6–7 minutes on an idle machine and up to 21 minutes on a busy one. Plan for that: the gate is for release candidates, not for every small edit.

## 2. One-time setup

1. `cp <skill-base>/templates/predeploy.conf game/predeploy.conf` and edit:
   - `GAME_DIR`, the check commands (`TYPECHECK_CMD`, `LINT_CMD`, `TEST_CMD`) — empty means "not configured" and appears under Not checked, it never silently passes;
   - `BUILD_CMD` writing to `"$BUILD_OUT"` (examples for Vite, esbuild, Godot in the file), or `STATIC_DIR` for a game without a build step. The static copy always leaves out the folder's top-level `tests/`, `tools/`, `releases/`, `node_modules/`, `.git/`, `predeploy*.conf` and `*.md` files and OS junk — with `GAME_DIR="."` also `docs/`, `design/`, `art/`, `audio/`, `reviews/` (the build log lists them; `STATIC_EXCLUDE` adds paths) — test baselines in the "tested build" would change its fingerprint on every accept and ship megabytes of screenshots;
   - `HOST_PROFILE` (`itch`, `netlify`, `cloudflare`, `github`, `crazygames`, `generic`);
   - `SMOKE_STEPS` (see §3), `SMOKE_BROWSERS`, `SMOKE_VIEWPORTS`. Sizes from `design/viewports.json` (the one matrix): a modern-phone touch row (phone-l) and the laptop row. A portrait game uses its portrait row, e.g. `390x844@3:touch`; a landscape-only one keeps the template default `1300x750@2 844x390@3:touch`;
   - `WALK_CMD` / `DIFF_CMD` from `game-testing` (check the flags with each script's `--help`); `BASELINE`;
   - `FP_EXCLUDE` only for extra paths the checks write inside the sources; `fingerprint.py` already leaves out `tests/baselines`, `tests/output`, `releases/`, dependency, build and OS junk folders. The gate writes the exact command it ran into the summary as `fp_cmd`; with an untouched config it is `python3 <skill-base>/scripts/fingerprint.py --root . source` — use that command everywhere you compare fingerprints.
   - Two hosts (itch.io plus your own site): one `game/predeploy.<host>.conf` per host, each run with `--config`. Same sources, same fingerprint; only `HOST_PROFILE` and the smoke settings differ; STATUS and RELEASES keep one Live build line per host.
2. Playwright: install it as `game-testing`'s setup says (`../game-testing/SKILL.md`, Inputs — one sentence with the command and the ✅ CHECKPOINT). Firefox only if the target players use it and the user agrees to the download.
3. Copy `<skill-base>/templates/smoke-steps.example.json` to `game/tests/smoke-steps.json` and replace the steps with the game's real path: title → start → first level → one outbound link. Every click names what must happen next (`expect`).
4. A quick dry run without browsers: `bash <skill-base>/scripts/predeploy.sh --root . --stages checks,build,links`. Fix config errors before the first full run.

## 3. Smoke steps that cannot lie

`smoke.mjs run` fails a click when the target is hidden, off-screen or covered at its center (checked with `elementFromPoint`) — a tap on a covered button "passed" on touch in the source project without exercising anything, so the check is a precondition, not a nicety. Rules for writing steps:
- Wait on state, not time: `waitFor` a text or selector, or `expect` a screen or any state path from `__game.state()` (`{"state": {"path": "sim.towers.length", "gte": 1}}`, the walk's `waitState` form); use `sleep` only for deliberate idle time.
- Every `click` and `key` gets an `expect`; a click without one carries the note "no effect asserted" in `report.json`.
- Canvas UI has no DOM text: click with `{"at": [x, y]}` (fractions of the viewport) and prove the tap by its effect on state (`expect.state`), never by a screen that was already showing. Drag-to-play: `{"drag": {"from": …, "to": …}}` (spec in the `smoke.mjs` header, shared with the walk). Touch drags reach a canvas game only when it sets `touch-action: none` on the canvas; otherwise the browser takes the gesture (`pointercancel`) — for a drag-to-play game that is a real defect; for a tap game do not use drag steps on touch windows.
- One build for test and release: the gate walks and smokes the tested build with `?test=1`; the production smoke (`SMOKE_PROD=1`, `--prod`) opens the same build without it and fails if `window.__game` is defined ("Debug API hidden without ?test=1: yes/no" in the report). `"devOnly": true` steps are skipped only when `window.__game` is absent. A config that still sets `DEV_BUILD_CMD` or `WALK_TARGET` gets a Not checked line saying they are ignored.
- Outbound links are stubbed and recorded: assert `{"opened": "<host>"}` and, for tracked links, `{"urlIncludes": "utm_source="}`. Test visits never reach the real site, so campaign analytics stay clean.

## 4. Running it

1. Freeze first. `pgrep -fl predeploy` must be empty; write in STATUS › Now: `Sources frozen: yes — release check on <fp12> until ~HH:MM; queue edits`. Tell other sessions (STATUS › Sessions). One session — the release owner — runs the gate and deploys.
2. ⛔ GATE-WAVE before a full run, unless the user's request already named it ("run the pre-deploy check"): duration (about two hours for a full game), one browser at a time, low priority, power and lid, what it blocks (no source edits until it ends).
3. Machine pre-flight (`../game-studio/references/agents-and-budget.md` §5): `uptime`, `pmset -g batt`, video-call apps. Ask for mains power and an open lid: in the source project a run stalled about 7 hours while the laptop slept on battery, and keep-awake tools do not hold a closed laptop on battery.
4. Start it with the agent harness's background mode, not `cmd &` (a shell-backgrounded job ran at lower priority and starved on a shared lock for 40 minutes):
   ```sh
   bash <skill-base>/scripts/predeploy.sh --root . --report reviews/$(date +%Y-%m-%d)_predeploy-<fp8>.md
   ```
   With `--expect <fp>` the run refuses to start on other sources — use it when a brief pins the fingerprint (the checker agent always does).
5. While it runs: post a short factual update every 30–60 minutes (elapsed, current stage from `<out>/stages.tsv`, ETA from measured stage times, whether the live site changed). Do not edit sources; queue edits as patches (`../game-journal/scripts/snapshot_patch.sh` refuses to run while the gate runs, exit 4).
6. When it ends: read `<out>/summary.txt` (last line is the verdict), then the stage logs for anything not PASS. Update STATUS: `Sources frozen: no`.
7. Stopping it: INT or TERM (Ctrl-C, or stopping the background task) kills the running stage with its whole process tree — browsers included — releases the lock and still writes `summary.txt` / `summary.json` with "NOT READY — interrupted (SIG… during <stage>)". Bash cannot run a trap while a foreground child runs, so the gate starts each stage in the background and waits for it.

## 5. Reading the verdict

| Stage status | Meaning | Next |
|---|---|---|
| PASS | Ran and passed | — |
| SKIPPED | Not configured | Listed under Not checked; configure it or accept the gap in the report |
| FAIL | Ran and failed, or could not run (walk: also "could not compare with the baseline" — a missing or misnamed `BASELINE` folder) | Read `logs/<stage>.log`; a defect → fix after the gate, then a new full run |
| FLAGS | The walk found differences against the baseline | Triage each flag (`references/flag-triage.md`) |
| NOT RUN | An earlier stage left nothing to test (no build) | Fix the earlier stage |

`fingerprint-end FAIL` means the sources changed during the run; `logs/sources-changed.log` lists the files. The run proves nothing about the new sources: queue edits and re-run. In the source project one session's single-file edit voided another session's ~2.5-hour check.

READY means: every configured stage passed on unchanged sources. `READY … (partial: smoke, walk not run)` is a config check, not a release verdict. It never means "works on phones", "sounds right" or "the live site is correct" — the summary's Not checked list says what the gate cannot see.

## 6. What the gate cannot see (repeat it in every report)

- Sound: every automated browser is muted.
- Real iPhone and Android behavior: GPU-process loss, memory ceilings, audio unlock on the first tap, notches and safe areas, browser toolbars. Desktop WebKit is the Safari engine, not an iPhone (`references/post-deploy-and-devices.md` §3).
- Smoothness and GPU-only effects: headless rendering has no GPU (`game-performance` measures in a visible GPU browser).
- The live host: headers, caching, the password wall, CDN behavior — checked after the deploy.
- The targets of outbound links (stubbed by design).
- Meaning and consistency of the text (`game-writing`).

## 7. Approvals around the gate

- **Conditional yes** ("deploy when it says READY"): act only on a literal READY on the same fingerprint. If it was READY only after repeating one flaky stage, or on equivalent but not identical evidence, quote the condition, say what differs and what a literal re-run costs (about 2.5 hours in the source project), and ask one yes/no question.
- **Early deploy by the user's order** ("deploy now, don't wait"): state the risk in one line, deploy the exact build the running gate is testing (same fingerprint), record "deployed before the gate verdict by the user's decision" in RELEASES, keep the gate running without touching sources, and report its verdict with a fix-or-rollback proposal. It happened twice in one day in the source project; the rollback stayed one step away both times.
- **Small edits in a burst**: while the user is reviewing and sending small fixes, apply each with quick checks only (types, the affected screen) and ask "anything else on these screens?" before starting the full gate. Five quick copy edits in a row each invalidated a running chain in the source project.

## 8. Delegating the gate

For a long run, give the `game-release-checker` agent the brief in `<skill-base>/templates/checker-brief.md`: the expected fingerprint (mismatch → it does not start), the exact command, the triage rules, and the forbidden actions (no fixes, no baseline accept, no deploy, no hosting changes). It returns a verdict-first report; the release owner decides what happens next.
