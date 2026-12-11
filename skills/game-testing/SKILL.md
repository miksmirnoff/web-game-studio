---
name: game-testing
description: >-
  Use when a browser game needs testing on any of three axes — difficulty, functionality or clarity: "test my game", "playtest", "balance", "difficulty", "is it too hard", "too easy", "QA", "does it work on mobile", "check it in Safari", "visual regression", "the screenshots changed", "the animation looks off", «протестируй игру», «баланс», «сложность», «плейтест», «слишком сложно», «проверь на телефоне». Runs a seeded headless simulation with novice, average and expert personas against written win-rate bands; smoke and interaction tests in Chromium and WebKit across the viewport matrix, with slow-network and phone runs; screenshot baselines with a pixel diff; a first-time-player walkthrough and a real human playtest protocol; forensic audits of vague animation complaints. Produces dated reports in reviews/, design/balance.md with its target bands, and accepted baselines in game/tests/baselines/.
metadata:
  version: "0.1.0"
---

# Game testing

Prove three things about the game, each with the right instrument: it is as hard as intended for the player it is for (difficulty — bots against written bands), it works everywhere it must (functionality — scripted runs in two engines, phones, slow networks, visual baselines), and a first-time player understands what to do and why (clarity — a walkthrough and a real human). Testing starts with the vertical slice, not at the end. Talk to the user in the user's language and write reports in it. The Fog Watch examples are fictional: never copy their content or numbers into the user's documents.

## Contract

**Requires**
- A playable build in `game/` with the debug contract (`../game-engine/references/debug-contract.md`; `window.__game` installed only when the URL has `?test=1` — the walk adds it). Owned by `game-engine` and `game-build`. Without it: URL-only smoke and human play only — ask `game-build` for the hooks.
- For difficulty: `design/concept.md` with the Core Lock (target player, session length, pacing rules, device classes, input model) and, when the genre needs one, the sim adapter `game/tools/sim-adapter.mjs` (`references/sim-adapter.md`). A seeded fixed-step simulation with bots is required only when the genre pack says balance matters (real-time, tower defense, roguelite, arcade, puzzle with fail states). Otherwise the contract is deterministic state plus a scripted smoke.
- For full passes (balance tuning, QA fan-outs, layout walks of all screens, polish checks): the row `| game/ | build <fp8> | GATE-SLICE | D-### | locked |` in STATUS `### Locks`. GATE-SLICE is asked by `game-build`; full passes need its row `locked`. Smoke and the first human play come before it.
- Optional: `design/ui-spec.md` (screens, thresholds, text budgets), `design/script/` and `text-rules.json` (`game-writing`), `design/goal.md` (outbound links), `audio/loops.json` (`game-audio`).

**Produces**
- `reviews/YYYY-MM-DD_<topic>.md` plus a raw folder `reviews/YYYY-MM-DD_<topic>/` for every pass (smoke, walk, balance, playtest, walkthrough, QA round, audit).
- `design/balance.md` (targets, tuning log, open decisions; `templates/balance.md`) and `design/balance-targets.json` (bands read by the simulator).
- Test assets inside the game folder: `game/tests/walk.json`, `game/tests/baselines/walk-flags.json`, `game/tests/baselines/screens/<viewport id>/`; `game/tools/sim-adapter.mjs` only if `game-build` has not created it.
- Gates: ⛔ GATE-BASELINE (every baseline change), ⛔ GATE-WAVE (more than 3 parallel agents or a long automated run — gates.md §1), ⛔ GATE-SCOPE (a fix that adds a mechanic). Decision checkpoints: difficulty bands (Locks row `checkpoint: balance targets`), the novice-vs-expert fork, changes in the user's design domain, real-device slots.

If a required file or lock is missing, say which and offer the earlier skill; for a small gap ask 1–3 questions and record the answers in `docs/DECISIONS.md`. Shared core — link, do not restate: `../game-studio/references/gates.md`, `../game-studio/references/studio-rules.md`, `../game-studio/references/agents-and-budget.md` (machine etiquette), `../game-studio/references/evidence-and-reports.md` (report shape, tags, vocabulary), `../game-studio/references/stage-map.md`.

Resolve this skill's files from its base directory (`<skill-base>` below). Project paths are relative to the game root; every script takes `--root <project>` (default: the current folder). Scripts stay in the plugin; never copy them into `game/`.

## When to use

- The slice exists and needs a smoke run, a first human play, or a check "does it work on my phone".
- "Too hard", "too easy", a level feels like a wall, a pacing or rule change, a new difficulty mode, a new character or tower.
- After any change: a focused scenario for that change; before a release: the full walk and baseline compare.
- New screenshots differ from the baseline; a text pass moved layouts; "the blur is pixelated", "the loop jumps", "the train moves crooked".
- The user asks whether a new player understands the goal, the rules or the story.

Use another skill instead for: the one-command release gate, fingerprint and deploy → `game-release` (it runs this skill's walk and diff inside its gate); frame time, loading, memory and the GPU-loss watchdog → `game-performance`; UI rules, button ranks and the audit plan → `game-ux-ui`; dialogue line fit → `game-writing` (`capture_lines.mjs`); analytics and link test code → `game-goal-metrics` (`../game-goal-metrics/templates/instrumentation-snippets.md` §4); loudness and loops → `game-audio`; fixing what tests find → `game-build`.

## Inputs

Read in this order:
1. `docs/STATUS.md` → `## Now`: Locks (slice locked?), Waiting on the user, Stale, Sources frozen. Run `pgrep -fl 'predeploy|playwright'` — a running check or browser means wait.
2. `design/concept.md` → genre, target player, session and level length, pacing rules, device classes and input model, difficulty modes. The window matrix itself is `design/viewports.json` (`game-ux-ui`).
3. `design/engine.md` → debug contract, how to start the build locally, the sim entry.
4. `design/balance.md`, `design/balance-targets.json` and the latest `reviews/*balance*`, `*walk*`, `*playtest*` reports, if they exist.
5. `docs/DECISIONS.md` (pending balance decisions: `grep -n "waits for approval" docs/DECISIONS.md`), `docs/TASTE.md` → Game feel, `docs/GLOSSARY.md`.
6. `design/ui-spec.md` thresholds, `design/script/text-rules.json`, `design/goal.md` link placements.

Setup, once per project: Install Playwright as a dev dependency of the game: `cd game && npm i -D playwright && npx playwright install chromium webkit` (✅ CHECKPOINT before the download: name, about 300–500 MB of browsers, dev-only). The browser scripts find it in `<root>/node_modules` or `<root>/game/node_modules` (`--playwright <dir>` for elsewhere). If a browser script says Playwright not found, run `python3 <skill-base>/../game-studio/scripts/env_check.py --root .`.

Before the first balance or visual pass, ask once, batched, each with a default (`references/difficulty.md` §1): who should beat the default difficulty on the first try; how long a level and the whole game should take; win-rate numbers if the user has any; which browser and device the user plays on; whether muted test browsers may run while the user works (one at a time); whether the user will play the slice before tuning (recommend yes). Record answers in DECISIONS and the rules in TASTE → Game feel.

## Outputs

| File | Template or tool |
|---|---|
| `design/balance.md` | `templates/balance.md` |
| `design/balance-targets.json` | `templates/balance-targets.example.json` → `scripts/balance_sim.mjs` |
| `game/tools/sim-adapter.mjs` | `templates/sim-adapter.example.mjs`; contract `references/sim-adapter.md` |
| `game/tests/walk.json` | `templates/walk-steps.example.json` → `scripts/viewport_walk.mjs` |
| `game/tests/baselines/walk-flags.json`, `game/tests/baselines/screens/` | `viewport_walk.mjs accept`, `visual_diff.py accept` (after ⛔ GATE-BASELINE) |
| `reviews/YYYY-MM-DD_playtest-<n>.md` | `templates/playtest-script.md` |
| `reviews/YYYY-MM-DD_walkthrough-<n>.md` | agent `game-playtester`, `templates/first-time-walkthrough.md` |
| `reviews/YYYY-MM-DD_balance-<pass>.md` | `balance_sim.mjs` output + `templates/test-report.md`; checked by agent `game-balance-analyst` |
| `reviews/YYYY-MM-DD_rule-change-<name>.md`, `…_levers-<symptom>.md` | `templates/rule-change-impact.md`, `templates/lever-comparison.md` |
| `reviews/YYYY-MM-DD_baseline-<scope>.md` | `templates/baseline-triage.md` |
| `reviews/YYYY-MM-DD_qa-round-<n>.md`, `…_audit-<topic>.md` | `templates/qa-round.md`, `templates/forensic-audit.md` |
| `game/tests/COVERAGE.md` | `templates/coverage.md` |

If `init_project.py` scaffolded a file as an untouched template, fill it in place; if it has user content, add a dated version section. Never overwrite user content.

## Procedure

### 0. Preflight (every testing session)

- Machine (`../game-studio/references/agents-and-budget.md` §5): `uptime`, `pmset -g batt` on a laptop, `pgrep -fl 'predeploy|playwright'`. At most one agent drives browsers; prefix runs with `nice -n 15`; every browser muted; long runs on mains power with the computer kept awake.
- Serve the build over local HTTP (the project's dev server, or `python3 -m http.server 8080` inside the built folder). Do not test in a hidden preview pane (it throttles animation to about 1 frame per second); a local file path is converted to a proper `file://` URL by the walker, but HTTP is closer to production.
- Pick the pass from the situation:

| Situation | Pass | Section |
|---|---|---|
| First playable build, or any change | Smoke | 1 |
| Slice ready, the user has not played | First human play | 2 |
| "Too hard / too easy", new level, rule or pacing change, new mode | Difficulty | 3 |
| A feature changed, before a release, "does it work on mobile / Safari" | Functionality | 4 |
| Screens changed, a text pass, art or scene redraw | Layout and baselines | 5 |
| "Will a new player get it?", new tutorial, new story text | Clarity | 6 |
| "Looks off", "loop jumps", "blur pixelated" | Forensic audit | 7 |
| Before a public release, after the slice is locked | QA round | 8 |

### 1. Smoke (day one of the slice, then after every change)

```sh
nice -n 15 node <skill-base>/scripts/viewport_walk.mjs walk --root . --url http://localhost:5173/ --only phone-s,laptop
nice -n 15 node <skill-base>/scripts/viewport_walk.mjs walk --root . --url http://localhost:5173/ --only phone-s,laptop --browser webkit
```
`--only` takes viewport ids of `design/viewports.json` (or of the built-in default when it is missing) or `WxH`. Without `--steps` the walk loads (adding `?test=1`), waits for the ready signal, mutes, takes one shot per viewport and measures it. Pass = ready in every viewport, 0 page and console errors, 0 failed same-origin requests. Then **open the screenshots** — a green run with a blank canvas is a failure. Missing ready signal → ask `game-build` for the debug contract. Details: `references/functionality.md` §1.

### 2. First human play — observation protocol

Bots cannot judge fun, pacing or clarity; the slice goes to a human before any balance pass, QA fan-out or polish. In the source project two full QA rounds were spent on a prototype that was abandoned after the creator played it, and a balance pass tuned on a perfect bot had to be redone when two real first-time players lost level 1 two to three times in a row. GATE-SLICE itself is asked by `game-build` at the end of the slice; this skill never asks it.

1. Read the Locks row `game/ | build <fp8> | GATE-SLICE`. Not `locked` → smoke and this protocol only; send the user to `game-build` for the gate.
2. Fill `templates/playtest-script.md` (the observation protocol): device and browser (phone and desktop), a 5-minute task list, three free questions (what hooked you, what bored you, where were you confused), the phone-with-sound checklist.
3. Ask the user to watch 1–2 other people play without explaining anything and to note every hesitation, wrong tap, re-read and loss (`references/clarity-and-playtest.md` §2). Save it as `reviews/YYYY-MM-DD_playtest-<n>.md`.
4. If the user prefers to build everything first: recommend the slice once with the reason, record the choice, then self-play level 1 and run the bots anyway.
5. Turn the observed habits into the novice persona (step 3.3 below) before tuning anything.

### 3. Difficulty

1. **Genre, then targets.** Open `references/genre-packs/<genre>.md` first: it defines a level, a win and the personas for the genre. No sim in this genre (see Contract) → the difficulty axis is a scripted check (the walk reaches every level and its fail state) plus human play, with the line "Not checked: difficulty by simulation (the game has no sim)"; skip to step 3.11. Otherwise write bands per difficulty × persona × level into `design/balance.md` and `design/balance-targets.json` (`references/difficulty.md` §2; its table is a tower-defense example). If the user gave no numbers, propose them, mark every band `agent-proposed`, and say "a different bar is a re-run, not a rebuild".
   ✅ CHECKPOINT: the bands table with its source column → DECISIONS (the user's words), Locks row `| design/balance-targets.json | vN | checkpoint: balance targets | D-### | locked |`.
2. **Adapter.** Check the adapter; create it from the template only if it is missing (`game-build` normally creates it; `templates/sim-adapter.example.mjs`, `references/sim-adapter.md`). Prove it is deterministic:
   `node <skill-base>/scripts/balance_sim.mjs check-adapter --root . --sim game/tools/sim-adapter.mjs`
   Pass only personas the adapter exports; it maps novice / average / expert to the game's own bots.
3. **Personas.** novice (habits observed in real first plays), average (plays sensibly, takes the expected upgrades), expert (optimal play for the genre) — plus diagnostic ones when needed (idle, no upgrades). **Audit what the bots do before believing them**: read per-run logs for spend, deaths, rebuilds and positions; a bot that repairs every wall or parks the hero on the road looks exactly like a balance problem (`references/difficulty.md` §4).
4. **Run** (200 seeds per cell for verdicts, `--quick` = 30 for direction):
   ```sh
   nice -n 15 node <skill-base>/scripts/balance_sim.mjs run --root . --sim game/tools/sim-adapter.mjs \
     --levels 1-6 --personas novice,average,expert --runs 200 --targets design/balance-targets.json \
     --label pass-1 --out reviews/YYYY-MM-DD_balance-pass-1
   ```
   Exit 1 = a band fails (normal mid-tuning). The report flags cliffs (>25-point drops between adjacent levels) and binary-outcome cells.
5. **Read the whole curve**, never one level: first-try and within-three win rates, minutes, the decisive wave, leaks, damage share, peak enemies, every playable character (`references/difficulty.md` §3). When the user flags one level, re-measure every level and mode.
6. **Binary outcomes** (losses and perfect wins, nothing between) mean a rule problem: change the scoring or leak rule in a lab patch before touching numbers.
7. **Levers in a lab, not in the game.** Run each candidate as `--patch game/tests/lab/<variant>.json`; for multipliers `--sweep enemyHp=1.0:1.4:0.05` and take the soft-side pick; compare with `balance_sim.mjs compare before/balance.json after/balance.json`. Bake only the chosen values, then re-run everything. Use `templates/lever-comparison.md`.
8. **Design-domain changes** (wave lists, level structure, pacing exceptions, prices that ripple, item roles, economy sources) are measured, kept as patches and listed under Open decisions — ✅ CHECKPOINT with the measured table and the follow-up cost. A new mechanic as a fix is ⛔ GATE-SCOPE. While a balance decision is pending, revert any bug fix that moves a target cell and park it as a patch.
9. **Any pacing or rule change is a balance change.** Implement the user's rule exactly, re-simulate per level in the same turn, and report length (waves × wave length + (waves − 1) × breather), win rates, peaks, stale numbers and broken level types with `templates/rule-change-impact.md`. One "breather after each cleared wave" rule made battles 2.1–2.8× longer and passing checks fell from 33 to 28 of 48.
10. **Novice vs expert.** If no single curve serves both, prove it with 2–3 probes and offer the fork: default = novice band, hard = expert band, easy = novice ≥ 95%. ✅ CHECKPOINT.
11. **Check.** Run the `game-balance-analyst` agent on the report folder before sending numbers to the user; fix every claim it cannot trace to a file.
12. Genre specifics stay open from step 1 (tower defense in depth: wave margins, unit-tower pricing, 4 bots × 200 runs; roguelite and deckbuilders: pick-vs-skip with `--group-by`).

### 4. Functionality

1. **One focused scenario per change**, kept in the project: a steps file under `game/tests/` that reaches the feature through the real player path and asserts its effect with `expect` (state) — not a dev shortcut that skips the loading and transitions players wait through. Grow `game/tests/COVERAGE.md` (`templates/coverage.md`).
2. **Two engines, desk and phone:** every scenario in Chromium and WebKit at a desktop size and the smallest touch phone. Fail on any console or page error; open the screenshots.
3. **Phones:** touch viewports (`:touch`) emulate pointer and hover queries; check orientation rules, tap targets, the rotate overlay. Emulation is not a phone — schedule a real iPhone and a real Android pass before a public launch (decision checkpoint for the user's time; `references/functionality.md` §5).
4. **Slow network:** `--network slow-3g` (Chromium only) on the load path; the loading screen must show real progress and the game must start; record `readyMs`. Deeper loading work → `game-performance`.
5. **Outbound links** are stubbed and recorded by the walker; assert the URLs and campaign tags, never visit them (code: `game-goal-metrics` snippets §4).
6. **Sound** is never judged by automation: assert audio state from `state()`; the user listens (checklist in `../game-audio/templates/integration-checklist.md`).
7. **Release build:** one build for test and release — the walk and the smoke open it with `?test=1`, so late screens are reached with `goto` on the build that ships; the production smoke checks that `window.__game` is absent without it (`game-release`'s `smoke.mjs run --prod`, run by its gate).

### 5. Layout walk and visual baselines

1. Write `game/tests/walk.json` visiting every screen (`templates/walk-steps.example.json`; `goto` may pass the text hook `{line, placeholders}` from `game-writing`; after `frames` via step, `call resume`). Run the full matrix — `design/viewports.json`, else the walk's six default windows (the report header names the source):
   `nice -n 15 node <skill-base>/scripts/viewport_walk.mjs walk --root . --url http://localhost:5173/ --steps game/tests/walk.json --baseline game/tests/baselines/walk-flags.json`
2. Thresholds (project-measured, close to WCAG 2.2 and platform guidance; confirm with `design/ui-spec.md`): targets ≥ 44 px touch / ≥ 24 px mouse, gaps ≥ 8 / ≥ 4 px, nothing off-screen, clipped or covered, one letter-case register. Design floors (ui-spec, `ui_report.py`): 13 px mouse, 11 px touch. Hard floors (the walk's flags): 11.5 px mouse, 10 px touch. On canvas UI the walk cannot see font sizes; use `<skill-base>/../game-ux-ui/scripts/ui_probe.mjs` (it reads `state().ui`). A font between the two is a finding, not a gate failure.
3. New flags are re-run once automatically; flags that do not reproduce are listed as likely capture artifacts. A window whose `state().gpu.lost` is true after a shot or at its end is re-run once; a second loss adds the flag `gpu-lost` and fails the walk, because its frames are broken. Triage every remaining flag as expected (name the edit), artifact (prove by a repeat) or defect, in `templates/baseline-triage.md`.
4. ⛔ GATE-BASELINE: per viewport, the flags sorted into expected / artifact / defect with screenshots; only the user accepts, viewport by viewport, from clean runs. Then:
   `node <skill-base>/scripts/viewport_walk.mjs accept --root . --report reviews/YYYY-MM-DD_viewport-walk-chromium/walk.json --baseline game/tests/baselines/walk-flags.json --viewports phone-s,laptop --decision D-0NN`
5. Art redraws and scoped scene changes: pixel compare against stored screens (never an alpha-only bounding box). First run without a triage:
   `python3 <skill-base>/scripts/visual_diff.py compare --root . --baseline game/tests/baselines/screens --current reviews/YYYY-MM-DD_viewport-walk-chromium/shots --out reviews/YYYY-MM-DD_visual-diff`
   Read the report, fill class and note in `<out>/triage.todo.json` (each entry carries the sha256 of the image it judges; `templates/baseline-triage.md` for the human table), save it as `<out>/triage.json`, then re-run the same command with `--triage reviews/YYYY-MM-DD_visual-diff/triage.json`. A triage file belongs to one comparison: an entry for another image is stale and stays untriaged. Run `python3 <skill-base>/scripts/visual_diff.py self-test` once per machine. Accept with `visual_diff.py accept … --decision D-0NN` after the same gate.
6. **GPU-only effects** (blur, glow, canvas scaling) and motion are judged in a GPU browser of the user's engine family at DPR 2, zoomed to a 4× crop, and watched in motion — never from headless shots. If you could not watch it, the report starts with "motion not watched" and gives the user the local URL. Details: `references/layout-and-visual.md`.

### 6. Clarity

1. Run the `game-playtester` agent on the running build (URL, smallest viewport, the concept's target player) for a first-time-player walkthrough: every hesitation, every term used before it is explained, the retell test after the intro ("who am I, what do I protect, from whom, why now?"), goal popups read at the moment they matter.
2. Glossary and causality pass: every mechanic word matches `docs/GLOSSARY.md`; every rule is explained before it matters; every loss tells the player why in player terms; result texts are rendered for every mode they can appear in.
3. Repeat the human protocol with 2–3 people when the intro, tutorial or first level changes. Agent verdicts are hypotheses; humans decide. Details: `references/clarity-and-playtest.md`.

### 7. Forensic audit of vague complaints

"It looks off", "the loop jumps", "moves crooked" → a read-only audit before any fix: render frames at exact seconds (`frames` steps with `via: step`, or offline in Node when drawing is a pure function of time), overlay paths, measure the suspected defect numerically against known-good motion and known jumps, A/B one parameter at a time, trace what runtime actually shows. Number the findings, tie each to a frame and a code line, rank fix options with costs, and let the user pick (`references/forensic-audit.md`, `templates/forensic-audit.md`).

### 8. QA round (after GATE-SLICE only)

⛔ GATE-WAVE: agent count (finders by lens: click playtest, platform, simulation, UI, concept drift), model and effort, share of the usage limit, one browser agent at a time. Then triage (fix / ask the user / defer / reject), fix lanes owned by files (through `game-build`), and a verifier that reruns every suite and plays the full flow in two engines (`references/qa-rounds.md`, `templates/qa-round.md`).

### 9. Report and hand off

Write `reviews/YYYY-MM-DD_<topic>.md` in the shape of `../game-studio/references/evidence-and-reports.md`: verdict first; every claim tagged `[measured]` (with browser, viewport, DPR, GPU or headless, load average), `[by code]`, `[inferred]` or `[not checked]`; every number linked to a raw file in the topic folder; a Checked / Not checked footer; Waiting for you with one recommendation each. Run the independent check (`game-balance-analyst` for balance numbers, `game-fresh-eyes` for other reports), fix what it finds, then send a short chat summary with the report path.

## Rules that prevent expensive mistakes

1. **Humans before tuning.** No balance pass, QA fan-out or polish before the user has played the slice. Why: two QA rounds were spent on a prototype that was then abandoned; one tuning pass was redone after real players lost level 1 repeatedly. Apply: step 2; full passes only after `game-build`'s GATE-SLICE row is `locked`.
2. **Never tune on a perfect bot alone.** Calibrate a novice persona to observed first plays (keeps a safety margin, reacts in seconds, uses special moves half as often, follows the tutorial's hint — in tower defense: keeps a cash buffer, builds where the tutorial points) and give it its own bands. Why: a pass tuned on a bot that spent every coin at once failed both real playtests. Apply: step 3.3.
3. **Write targets before tuning; label your own.** Bands per difficulty × persona × level, marked user or agent-proposed. Why: without numbers "too hard" has no finish line, and an unconfirmed band presented as the user's misrepresents a decision. Apply: step 3.1.
4. **Audit the bots before changing numbers.** Why: one bot repaired 75 walls a battle and lost its hero 19 times by parking it on the road; after the bot fixes the same game read as balanced. Apply: per-run logs, one regression test per bot fix.
5. **A complaint about one level re-measures the whole curve.** Why: shared numbers move every level; the novice's win rates were 100 / 95 / 27 / 0 / 0% — a walk, then a wall; a whole-game pass gave 100 / 67 / 58 / 45 / 50%. Apply: step 3.5, before/after for every cell.
6. **Any pacing or rule change is a balance change.** Why: one rule made battles 2.1–2.8× longer and the game ran well past its length target. Apply: step 3.9, the same turn.
7. **Binary outcomes are a rule problem.** Why: 16 number variants changed nothing on a level where one boss leak zeroed the score. Apply: step 3.6.
8. **Set multipliers on the soft side of steep cliffs.** Why: enemy health ×2.1 → 100%, ×2.2 → 90%, ×2.25 → 62% on one level; one global multiplier made level 1 trivial and the finale 10%. Apply: per-level factors read through one accessor, `--sweep`, the soft-side pick.
9. **Do not act on noise.** About ±10 points near 50% at 100 runs, ±7 at 200. Apply: fixed seeds 1..N, 200 runs for verdicts, report bands not last digits.
10. **Wait on game state, never on fixed delays; a test that could not hit its target fails.** Why: a walk waited 2.7 s for a card that arrived at 3.2 s and ran one screen behind for the rest of the run; a touch test "passed" while a modal covered its target. Apply: `expect` on every action; the walker checks `elementFromPoint` before each click.
11. **Only the user accepts a baseline, per viewport, from clean runs.** Why: one text pass produced dozens of flags, all expected — a blind accept would also have hidden real regressions; a close button measured mid-animation looked too small. Apply: step 5.4.
12. **GPU effects and motion are checked in a GPU browser at DPR 2, zoomed, in motion.** Why: a blur was signed off twice after headless checks and was still pixelated on the user's screen; each false "fixed" cost a deploy round. Apply: step 5.6.
13. **Silent and polite on the user's machine.** Why: test browsers once played game sound during the user's calls; parallel browser sessions made one walk window take 21 minutes instead of 6–7 and produced false flags. Apply: step 0; log every process you kill — two "crashes" were the agent's own kills one second earlier.
14. **Report what was not checked.** Why: sound and a real phone stayed unverified for weeks while reports looked complete. Apply: the fixed blind-spot list in every report — real phones and the Safari app, sound, GPU and motion, live hosting, copy meaning.

## Failure modes → do this instead

| Symptom | Cause | Do this instead |
|---|---|---|
| Real first-time players lose level 1 after a "balanced" pass | Tuned on an optimal bot | Novice persona from observed play, own bands (step 3.3) |
| The agent playtester says "fun but easy"; the user then questions the whole concept | Agent verdict treated as human judgment | Human play of the slice first (step 2) |
| No number tweak gives graded results | All-or-nothing scoring rule | Change the rule in a lab patch (step 3.6) |
| Hero dies 20 times per battle in sims | Bot bug | Audit bot decisions, add bot tests (step 3.3) |
| Finale fixed, early levels still trivial | One level tuned alone | Whole-curve re-run (step 3.5) |
| Battles doubled in length after a "small" rule | Pacing changes pressure and income | Re-simulate per level, report options (step 3.9) |
| Difficulty mode is a coin flip on level 1 and trivial at the end | One global multiplier | Per-level factors, sweep, soft side (step 3.7) |
| Chasing 3-point differences | Sampling noise | 200 seeded runs, bands (Rule 9) |
| Report states targets as the user's | Unlabeled agent bands | `agent-proposed` on every band (step 3.1) |
| Walker skips screens without failing | Fixed delays race the UI | `expect` on state; fail the step (step 4.1) |
| "Close button too small" flag that is fine at rest | Captured mid-animation | Auto re-run; triage as artifact (step 5.3) |
| NOT OK with dozens of flags after a copy pass | New words shift known flags | Attribute each flag to its edit; GATE-BASELINE per viewport (step 5.4) |
| "Identical" verdict on two different images | Alpha-only bounding box of an RGBA difference | `visual_diff.py` (all channels) and its self-test (step 5.5) |
| "Blur fixed" twice, still pixelated for the user | Headless engine, no GPU, DPR 1 | GPU browser, DPR 2, 4× crop (step 5.6) |
| Safari or iPhone failure found after launch | Only desktop WebKit tested | Real-device pass before launch (step 4.3) |
| "WebKit crash" with no console error | The agent killed test browsers | Ops log of kills; correlate first (Rule 13) |
| Test visits pollute campaign analytics | Real outbound clicks | Stubbed hosts, asserted URLs (step 4.5) |
| QA round on a prototype that is then rewritten | Fan-out before the creator played | GATE-SLICE row `locked` (by `game-build`) before ⛔ GATE-WAVE (step 8) |

## Definition of done

- [ ] Smoke passes in Chromium and WebKit at the smallest phone and a laptop size: ready, 0 page and console errors, screenshots opened and looked at.
- [ ] The user played the current slice; three answers recorded; full passes ran only with the `game/ | build <fp8> | GATE-SLICE` row `locked` (asked by `game-build`).
- [ ] Bands exist for every difficulty × persona × level, each marked `user` or `agent-proposed`; the checkpoint is recorded (`checkpoint: balance targets` row) — or, for a genre without a sim, the scripted check and the Not checked line.
- [ ] The adapter passed `check-adapter`; bots were audited for this pass; the novice persona is calibrated to at least one observed human play.
- [ ] ≥ 200 seeded runs per cell for verdicts; the whole curve shown for all levels and modes; no unexplained cliff; every playable character measured or listed as open.
- [ ] Every pacing or rule change has a per-level before/after table and a stale-number list; design-domain changes are patches under Open decisions, not baked in.
- [ ] Each change has its own scenario; `game/tests/COVERAGE.md` is current.
- [ ] The walk ran on the full matrix; every new flag triaged; baseline changes accepted by the user per viewport with a decision id; the old baseline archived.
- [ ] Visual diffs used `visual_diff.py` (self-test passed); GPU effects checked at DPR 2 in a GPU browser, or "motion not watched" at the top.
- [ ] A first-time walkthrough and, after intro or tutorial changes, a human playtest are recorded with hesitations and the retell answer.
- [ ] Every report: verdict first, claims tagged, raw files saved, Checked / Not checked, independent check done and mentioned.
- [ ] STATUS log entry written; balance decisions and baseline accepts in DECISIONS with the user's words.

## Handoff

- **STATUS** (log entry): pass run, verdict, report path, environment (browser, viewports, DPR, GPU or headless, load average), Not checked; Waiting on the user: band confirmation, forks, design-domain decisions, baseline accepts, real-device slots. Add balance targets and baselines to Stale when the concept's pacing or the UI spec is re-locked.
- **DECISIONS**: confirmed bands, the fork, accepted baselines (with viewports), the slice verdict — the user's words verbatim.
- **TASTE** → Game feel: difficulty and pacing rules in the user's words ("look at the whole game, not only the level I lost").
- **GLOSSARY**: terms the walkthrough found inconsistent (through `game-writing`).
- **Next**: fixes → `game-build`; text fixes → `game-writing`; UI fixes → `game-ux-ui`; speed findings (long frames, peak enemies on screen from the balance report) → `game-performance`; the gate, blind-spot list and accepted baselines → `game-release`; the difficulty curve real players should confirm → `game-goal-metrics`.

## References

- `references/difficulty.md` — targets and personas, the novice bot, metrics, bot audit, whole-curve, rule changes, levers, multipliers, sample sizes, design-domain decisions.
- `references/sim-adapter.md` — the `createSim` adapter contract, determinism, engines other than plain JS, real-time bots.
- `references/functionality.md` — smoke, focused scenarios, waits and preconditions, WebKit and phones, slow network, outbound links, sound, production build, crash correlation.
- `references/layout-and-visual.md` — the walk's steps, thresholds and flags; baselines and GATE-BASELINE; `visual_diff.py`; GPU and DPR rules; text matrices.
- `references/clarity-and-playtest.md` — first-time walkthrough, the human playtest protocol, glossary and causality pass, first-session friction metrics.
- `references/forensic-audit.md` — offline frame rendering, path overlays, seam measurement, A/B of one parameter.
- `references/qa-rounds.md` — finders, triage, lanes, verifier, when a fan-out is waste.
- `references/tool-facts.md` — dated facts about Playwright, WebKit, headless rendering and image libraries (verify live).
- `references/genre-packs/` — `tower-defense.md` (in depth), `platformer.md`, `puzzle.md`, `runner.md`, `idle-clicker.md`, `roguelite.md`, `narrative.md`.
- Agents: `../../agents/game-playtester.md` (first-time walkthrough), `../../agents/game-balance-analyst.md` (balance report review).
