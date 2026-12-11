---
name: game-ux-ui
description: >-
  Use when a web game needs its screens, HUD and menus designed or reviewed: "UI for my game", "HUD", "menus", "screens", "UX audit", "the interface is cluttered", "mobile layout", "buttons all look the same", "text is cut off on phones", «интерфейс игры», «UX», «экраны», «перегружено». Builds the screen inventory and flows, gives every element a role and every button a rank before styling, sets text budgets and onboarding rules, fixes the viewport matrix, touch targets, one letter-case switch and accessibility basics, and audits the running build in approved passes with measured evidence. Produces design/ui-spec.md (with design/viewports.json) and reviews/YYYY-MM-DD_ui-audit-*.md.
metadata:
  version: "0.1.0"
---

# Game UX/UI

Designs and audits everything the player reads and presses outside the playfield art: screens, flows, HUD, menus, cards, controls. The skill decides what each element *is* before how it looks, keeps text inside measured budgets, makes every layout hold from a small landscape phone to a 1080p monitor, and changes an existing interface only in passes the user approves. It writes the spec and the audits; the build implements them.

## Contract

**Requires**
- `design/concept.md` with the Core Lock recorded (`GATE-LOCK` row in the `Locks` table of `docs/STATUS.md`): genre, camera, §3.3 Devices and input (device classes, orientation, input; smallest supported class; orientation rule), the screen count (§9; the screen list is built in ui-spec §4), win and lose conditions, game text language(s).
- `docs/STATUS.md`, `docs/DECISIONS.md`, `docs/TASTE.md`, `docs/GLOSSARY.md` (created by `game-studio`).
- Optional, read when present: `design/story.md` (text budgets, rules to explain, goal wording), `design/art-bible.md` (palette, design language), `design/goal.md` (brand layer, link placements), `design/items/` and `game-items`' slot inventory, `design/script/text-rules.json` (measured text containers), `design/engine.md` (debug API).
- For audits: a running build (the vertical slice or later) and its URL; the debug API `window.__game` (`game-engine`) makes screens reachable by id.

**Produces**
- `design/ui-spec.md` (template `templates/ui-spec.md`) and `design/viewports.json` (template `templates/viewports.json`; usually already scaffolded by `game-studio` — fill it in place). Locks row `| design/ui-spec.md | v1 | checkpoint: ui spec | D-### | locked |`.
- `design/ui-probe-params.json` (template `templates/ui-probe-params.example.json`) once an audit runs.
- `reviews/YYYY-MM-DD_ui-audit-<pass>.md` with `reviews/YYYY-MM-DD_ui-audit-<pass>/` (screenshots, probe JSON, findings), and `reviews/YYYY-MM-DD_ui-pass<N>.md` per implemented pass.
- Entries in DECISIONS, TASTE → UI, GLOSSARY (HUD terms), STATUS.
- Asks for: `✅ CHECKPOINT` to lock the spec, for the letter case, for each audit plan and each pass; `⛔ GATE-SCOPE` for new screens or removals the user did not strike; `⛔ GATE-WAVE` before a long audit run; `⛔ GATE-BASELINE` (with `game-testing`) before new screenshots become the baseline.

If the Core Lock or §3.3 Devices and input is missing, say so and offer to run `game-idea`; for a small gap (no smallest class, input model unclear) ask 1–3 questions, record the answers in DECISIONS and continue. Gates and checkpoints: `../game-studio/references/gates.md`.

## When to use

- After the Core Lock, before the slice is built: the spec for the slice screens (inventory, roles, budgets, matrix, controls).
- The game runs and the user asks for a UX audit, says the interface is cluttered, confusing, "overloaded", or broken on phones.
- A new screen, card, popup or HUD element is planned; a level has an unusual win condition; text grew after a rewrite or translation.
- Before a release: a pass-3 audit and the accessibility items.

Use another skill instead:
- The words themselves (labels, hints, dialogue, error text) and per-line fit → `game-writing`; this skill sets per-screen budgets and the case switch.
- Icons and UI art at size classes, inventory slots → `game-items`; UI style and palette → `game-art-direction`. Any generated UI art goes through those skills and `game-asset-generation` (before writing an image prompt, open `../game-asset-generation/references/prompting/<family>.md` for the chosen model).
- Loading screens, frame rate, the WebKit graphics-loss watchdog → `game-performance` (this skill holds the failure message copy).
- Walk scripts, baselines, playtests, balance → `game-testing`. Brand placements, tracked links, analytics → `game-goal-metrics`. Implementing the UI → `game-build`.

## Inputs

Read in this order and quote what you rely on:
1. `docs/STATUS.md` → `## Now`: Locks (is `design/ui-spec.md` locked, stale?), "Live: … / local only: …", Waiting on the user.
2. `design/concept.md` → §1 platform, input and game text language(s), §3.3 Devices and input (classes, orientation, input, smallest supported class, orientation rule), §6 player goals, the screen count (§9), the mechanics ledger (every mechanic has a UI control).
3. `docs/TASTE.md` → UI and Text; `docs/DECISIONS.md` → every decision on UI, case, text, links; the newest active decision wins.
4. `design/story.md` (budgets, what must be explained when), `design/art-bible.md`, `design/goal.md`, `design/script/text-rules.json`, `design/engine.md` (debug API, whether the HUD is DOM or canvas).
5. An existing `design/ui-spec.md` (and `design/viewports.json`): if it is the untouched scaffold template (`docs/.scaffold.json` records its hash; check with `python3 <skill-base>/../game-studio/scripts/stage_status.py --root . --file design/ui-spec.md`), fill it in place; if it has the user's content, add a version row in "Change notes" and edit by section.
6. The running build, if any: open it at the smallest window first.

Talk to the user in the user's language. Write the spec and reports in the user's language unless the user prefers otherwise; keep element ids, roles, ranks and check names in English (scripts read them). Example content in this skill is fictional (Fog Watch): never copy it into the user's documents.

## Outputs

| File | Template | Notes |
|---|---|---|
| `design/ui-spec.md` | `templates/ui-spec.md` | 17 numbered sections; keep numbers and table headers; the `ui-budgets` JSON block holds caps, thresholds, case and screen kinds |
| `design/viewports.json` | `templates/viewports.json` | the matrix as data for the probe and the walk |
| `reviews/YYYY-MM-DD_ui-audit-<pass>.md` | `templates/ui-audit.md` | verdict first, findings with roles, plan in passes, "Approve pass 1?" |
| `reviews/YYYY-MM-DD_ui-pass<N>.md` | `templates/batch-report.md` | before/after per window, left as is, live vs local |

Never overwrite user content; dates come from `date '+%Y-%m-%d'`; add `-2` if a report name exists.

## Procedure

Resolve paths from this skill's base directory (`<skill-base>`). Every script takes `--root <project>` (default: current directory) and has `--help`. Steps 1–9 write the spec; 10–13 audit and change an existing interface. Skip what the entry does not need and say which entry applies in one line: (a) spec before the build, (b) audit, (c) "overloaded", (d) "nothing changed" or "it was better before", (e) one element or screen.

1. **Load context.** Read the inputs. Check that nothing else is running before opening a browser: `pgrep -fl 'predeploy|playwright'`. Non-tower-defense game: read `references/genre-notes.md` now.

2. **Targets.** Turn concept §3.3 (device classes, orientation, input) into spec §1 rows from the reference set in `references/viewports-and-touch.md` §1 (`phone-s` 667×375 and `phone-l` 844×390 touch, `tablet` 1024×768 touch, `laptop` about 1300×750, `desktop` 1440×900, `full-hd` 1920×1080 mouse — drop classes the concept does not target, never the smallest window — for a portrait-only game that is `phone-p`). When the orientation rule is portrait or both, add the portrait row `phone-p` 390×844@3 touch; landscape-only games do not get it. Ask the user for a screenshot of their own browser window and add it (CSS px = screenshot px ÷ DPR). Write the same rows into `design/viewports.json` (scaffolded from `templates/viewports.json`; copy the template if it is missing) — the walk and the probe read that file.

3. **Screen inventory and flows.** Spec §4: one row per screen — id, purpose, kind (`menu`; `card` — a pop-up panel over play, not a playing card; `play`; `cutscene`), entry, exit, the one primary action, other actions. Write the flow line from page load to the first play and count the taps. Every mechanic in the concept's ledger has a control on some screen; every screen earns its place. Spec §2–3: units and tokens, layers.
   ⛔ GATE-SCOPE: a screen, mode or popup beyond the concept — show the screen, its cost in art, UI, code and tests, and what it replaces.

4. **Elements by screen — roles before styling.** Spec §5: for each screen a `### Screen: <id>` block listing every element with its role (`button`, `heading`, `label`, `status`, `selected`, `decor`) and, for buttons, a rank (`primary`, `secondary`, `service`, `destructive`). Exactly one primary per menu or card screen. Keep the UI build contract paragraph of the template (`data-ui-*` on DOM elements, `__game.state().ui` for canvas UI; the same words are in `game-build`'s build brief). `references/roles-and-ranks.md` §2–5.

5. **Roles table, ranks table, letter case.** Spec §6–7: one form per role; only buttons look pressable; ranks differ in color and size. Spec §8 and the `case` field of the `ui-budgets` block:
   ✅ CHECKPOINT: show two or three screens (mock-ups or screenshots) with capitals and without, ask "capitals everywhere or nowhere?" and whether the user's own strings follow the rule (default yes). Record the words in DECISIONS and TASTE → UI. `references/letter-case.md`.

6. **Text budgets.** Spec §9 and the `caps` in the `ui-budgets` block: ≤ 10 dialogue lines and ≤ 5 taps before the first play, ≤ 40 words per in-play card, goal card two sentences, ≤ 90 words per menu screen, ≤ 2 pausing cards per minute, font floors — adjust with the user, then measure (step 10 tools, or a first-session log with `ui_report.py session`). `references/text-and-onboarding.md` §1–2. Design floors (ui-spec, `ui_report.py`): 13 px mouse, 11 px touch. Hard floors (the walk's flags): 11.5 px mouse, 10 px touch. A font between the two is a finding, not a gate failure.

7. **Onboarding and goals.** Spec §10: every rule, counter and resource explained before it matters and reminded when it first fires; disabled controls explain why; new enemy types announced once. If a level is won or lost by a counter, a timer or a bar, a goal card opens at every start of that level, the HUD counter carries a word, and the first wave banner repeats the goal. Propose every new line or card as exact text and place; `game-writing` writes the final words. `references/text-and-onboarding.md` §4–5.

8. **HUD, controls, touch, accessibility, failure messages.** Spec §11–15: HUD strips and hide order (`references/viewports-and-touch.md` §3, §6), the controls table with mouse/keyboard, touch and (if decided) gamepad columns (§8), targets ≥ 44 px under touch and ≥ 24 px under a mouse, outbound links inert near primary controls under touch (§7, placements from `design/goal.md`), the accessibility decisions with their WCAG 2.2 and Game Accessibility Guidelines items (`references/accessibility.md`), and the player-facing failure message copy (`references/text-and-onboarding.md` §7).

9. **Check and lock the spec.**
   ```bash
   python3 <skill-base>/scripts/ui_spec_check.py --root . --strict
   ```
   Fix every error and warning (or explain a warning in §17). Show the user the screen inventory, the roles and ranks tables, the case rule and the budgets — short, with one mock-up or screenshot per kind of screen.
   ✅ CHECKPOINT: the user approves the spec for the slice screens → DECISIONS (the user's words), Locks row `| design/ui-spec.md | v1 | checkpoint: ui spec | D-### | locked |`. A later re-lock lists downstream artifacts made under the old version as `stale` in STATUS (layouts built, string containers measured, baselines).

10. **Audit: evidence (read-only).** Say in one line that the audit changes nothing until a pass is approved. Record what you audit ("live: <deploy id>; local only: …").
    ⛔ GATE-WAVE: if the run will take more than about 30 minutes or use more than 3 parallel agents — agent count, model and effort, share of the usage limit, machine plan (`../game-studio/references/agents-and-budget.md`).
    Copy `templates/ui-probe-params.example.json` to `design/ui-probe-params.json` if it is missing and fill worst-case `goto` params per screen. Then, one browser at a time, muted (both scripts read `design/viewports.json` and append `?test=1` to the URL themselves):
    ```bash
    nice -n 15 node <skill-base>/../game-testing/scripts/viewport_walk.mjs walk --root . \
      --url http://localhost:5173/ --steps game/tests/walk.json \
      --out reviews/YYYY-MM-DD_ui-audit-pass1/walk          # owned by game-testing; --help for steps
    nice -n 15 node <skill-base>/scripts/ui_probe.mjs --root . --url http://localhost:5173/ \
      --screens title,harbor,goal,night,pause,result \
      --params design/ui-probe-params.json --out reviews/YYYY-MM-DD_ui-audit-pass1/probe
    python3 <skill-base>/scripts/ui_report.py findings --root . reviews/YYYY-MM-DD_ui-audit-pass1/probe \
      --out reviews/YYYY-MM-DD_ui-audit-pass1/findings
    python3 <skill-base>/scripts/case_scan.py --root . --src game/src
    ```
    Screen ids come from your spec §4 (the ones above are from the fictional example). Without `game/tests/walk.json` (`game-testing` writes it later), run the walk without `--steps`: smoke mode, the first screen in every window. The walk gives screenshots, console errors and text metrics across the matrix; the probe adds roles, shapes, ranks, case, contrast, link clearance and first focus. Design floors (ui-spec, `ui_report.py`): 13 px mouse, 11 px touch. Hard floors (the walk's flags): 11.5 px mouse, 10 px touch. A font between the two is a finding, not a gate failure. `--params` seeds worst-case content per screen (longest names, maximum upgrades). Open and look at every screenshot you cite; canvas UI is judged by eye. Optionally hand the same inputs to the `game-ux-auditor` agent for an independent pass. `references/audit-in-passes.md` §2–3.

11. **Audit: report and plan.** Write `reviews/YYYY-MM-DD_ui-audit-<pass>.md` from `templates/ui-audit.md`: verdict, worst five in player terms, findings with the element's role, text volume, the plan in passes (1 layout at small windows → 2 roles and ranks → 3 register and details), "To decide with the user", what each removal would cost the player, Checked / Not checked. In chat: the verdict, the top findings with screenshots, one question.
    ✅ CHECKPOINT: "Approve pass 1?" — record the words; nothing changes before.

12. **Implement one pass.** Snapshot first (git commit, or `bash <skill-base>/../game-journal/scripts/snapshot_patch.sh --root . begin <YYYYMMDD-HHMM-ui-passN> <files>` then `save <id>`, owned by `game-journal`; exit 4 means a release check is running — queue the change). Change only the listed items. Re-run the same probes in every window with worst-case content; write `templates/batch-report.md` with before/after screenshots and "live vs local".
    ⛔ GATE-BASELINE: new screenshots become the walk baseline only after every flag is sorted into expected / artifact / defect per window (`game-testing` runs `viewport_walk.mjs accept`).
    ✅ CHECKPOINT: the user reacts to this pass before the next is proposed.

13. **"Overloaded", "nothing changed", "it was better before".**
    - Overloaded: strike-out sheet of all screens (`text-and-onboarding.md` §3); remove exactly what is struck plus the same slot's variants, list similar unstruck lines and ask, name what the player loses.
      ⛔ GATE-SCOPE: before removing anything the user did not strike, or extending a change to a screen the user did not name.
    - Regression reports: establish which build (deployed — which deploy — or local) and which screen (list every screen that renders the element, or ask for a screenshot) before touching code. `audit-in-passes.md` §6.
    - Asking about one element: attach its screenshot (crop and full screen) and name its role.

14. **Handoff.** Journal entries (see Handoff) and the next skill with one recommendation.

## Rules that prevent expensive mistakes

1. **Roles before styling; only pressable things look pressable.** Why: an audit that measured size, overlap, contrast and text length passed screens where every button had one rank and titles looked like buttons; the user still found them confusing, and the hierarchy fix took a separate pass. Apply: steps 4–5; name every element's role in every audit.
2. **Exactly one primary action per screen.** Why: players scan for the biggest, brightest button; two or none means hesitation on every visit. Apply: spec §4–5; `primary-count` in the report.
3. **One shape means one thing.** Why: a counter in a button-shaped plate gets tapped; four different numbers in identical yellow plates confused players. Apply: roles table §6; `looks-pressable` and `ranks-look-same`; units on every number.
4. **Quantify overload, then cap it.** Why: 22 taps and 249 words before the first battle, 8 pausing cards in the first one — numbers turned "too much text" into a target the writers could hit. Apply: step 6; recount after every rewrite.
5. **Remove exactly what the user strikes, and name what the player loses.** Why: struck taglines and cause plates made screens calmer, but the loss screen also stopped saying which wave won — the user needed to see that trade. Apply: strike-out sheet; same-slot variants; ask about similar lines; `⛔ GATE-SCOPE` for the rest.
6. **Test the whole matrix, smallest window first, with worst-case content.** Why: rows that fit 844×390 and 1440×900 broke at 667×375 and 1024×768 (a button 46 px off-screen, a label cut to two letters); the widest HUD appears only at maximum upgrades. Apply: step 2, `--params`, container queries.
7. **Re-capture every window after any shared layout change.** Why: a labeled counter widened a strip by 53 px and slid under the lives on one phone size only. Apply: probe all windows after each pass.
8. **Explain every rule before it matters; goal card when the win is not the genre default.** Why: an unlabeled "1/30" did not say what to survive; players assume the default goal and feel cheated. Apply: step 7; goal card on every start, labeled counter, banner repeat.
9. **One letter-case switch: capitals everywhere or nowhere.** Why: dozens of per-rule capitals made the mix "read as an accident", and a canvas banner escaped CSS. Apply: step 5; `case_scan.py`; the user's own strings follow the rule.
10. **Touch targets ≥ 44 px; small brand plates near primary buttons are not links.** Why: a plate 6–7 px under Start on a phone would take a mis-tapping player out of the game mid-battle and record a fake visit. Apply: spec §13; `link-near-primary`; real-phone check before release.
11. **Audits are read-only and run in approved passes.** Why: the user required "nothing changes until I approve the plan"; the hierarchy problem surfaced only after pass 1 was live, and pass-by-pass delivery made it cheap. Apply: steps 10–12.
12. **Before fixing a regression report, find the build and the screen.** Why: the user praised an "old" screen the new build already had (they were on the site); a change applied to the wrong one of two similar screens cost a deploy cycle. Apply: step 13; "live vs local" in every status.
13. **Never add on-screen text unasked; propose exact strings.** Why: text that helps the builder reads as clutter to the player. Apply: step 7; `game-writing` writes the final words.
14. **Never truncate story or hint text.** Why: a briefing and a key hint shipped cut by an ellipsis on phones after a rewrite. Apply: `truncated` in the report; page by sentence (`game-writing`).
15. **Accessibility is a baseline, not a polish item.** Why: contrast, color-only states and tiny targets exclude players silently, and fixing them late touches every screen. Apply: spec §14 with WCAG 2.2 and Game Accessibility Guidelines items; list what was not checked.

The full studio rules: `../game-studio/references/studio-rules.md`; report format and vocabulary: `../game-studio/references/evidence-and-reports.md`; machine etiquette and parallel agents: `../game-studio/references/agents-and-budget.md`.

## Failure modes → do this instead

| Symptom | Instead |
|---|---|
| Audit passes sizes, overlap and contrast, yet "the buttons all look the same" | Roles and ranks tables; role column in every finding; `ui_report.py` role checks |
| "Overloaded" | Strike-out sheet; remove whole elements; list lost information; propose new text before adding |
| Button half off-screen or label cut to two letters on a small phone | Full matrix, container-query tight forms, runtime fit steps, worst-case content |
| A fix for one window breaks another | Re-probe every window after shared changes; compare element boxes |
| Story or hint line ends in "…" on phones | Test every text surface at the smallest window; page by sentence (`game-writing`) |
| Mixed capitals; a lowercase brand inside a capitalized button | One `--label-case` switch; exceptions marked; `case_scan.py` |
| Players lose a timer level without knowing why | Goal card on every start, labeled counter, banner repeat; numbers from data |
| A mouse player is told to "tap" | One pointer-aware wording function for every string |
| A mis-tap on a phone opens a website mid-play | Links inert under coarse pointers near primary controls; new tab; pause on hide |
| "Nothing changed" after a deploy | Which build, which screen; list every screen rendering the element; screenshot that one |
| The audit turned into edits before approval | Read-only line first; checkpoint per pass; snapshot before edits |
| Roles all "guessed" in the report | Ask `game-build` to add `data-ui-*` attributes; judge canvas UI by eye |
| Searching for a ready-made "game UX audit" tool | None measures a live game screen; use the probe, the walk and your eyes, mapped to the guidelines |

## Definition of done

- [ ] `design/ui-spec.md` passes `ui_spec_check.py --strict`; `design/viewports.json` matches §1 and includes the user's own window.
- [ ] Every screen has a purpose, entry, exit and exactly one primary action (play screens at most one); every element has a role; every button a rank.
- [ ] The roles table gives each role one form; no heading, label or status uses the button shape.
- [ ] The letter-case answer is recorded (DECISIONS, TASTE, spec §8, `ui-budgets.case`).
- [ ] Text budgets set with the user; measured values next to caps; first-session counts within caps or the exception approved.
- [ ] Every rule and counter has an explanation before it matters; non-default win conditions have a goal card, a labeled counter and a banner repeat.
- [ ] Controls table covers mouse/keyboard and touch, and gamepad when the decision is yes.
- [ ] Touch targets, gaps, font floors, contrast and link clearance meet the thresholds in every window (or exceptions are approved).
- [ ] Accessibility decisions recorded with guideline items; "Not checked" names what was not tested.
- [ ] For audits: findings name the role; the plan is in passes; each pass approved before edits; batch reports show before/after per window and "live vs local".
- [ ] Every screenshot cited was looked at; the report ends with Checked / Not checked.

## Handoff

Write, in the formats from `../game-journal/templates/`:
- **STATUS** — a log entry: spec version and lock (Locks row `design/ui-spec.md`, state `locked` or `re-locked`), audit verdict and pass state, checks run with verdict lines, what was not checked, rollback (git commit or `snapshot_patch.sh` id), "Live: … / local only: …". Stale artifacts after a re-lock.
- **DECISIONS** — spec lock, case rule, budgets, each approved pass, removals, each with the user's words verbatim.
- **TASTE** → UI — every rejection or approval as a rule ("thin hover outlines rejected", "no taglines on result screens").
- **GLOSSARY** — HUD terms and counter labels (one word per resource).

Next skills (recommend one):
- `game-build` — implement the spec: tokens, roles as `data-ui-*`, case switch, goal cards, pointer-aware wording, controls; the slice.
- `game-writing` — final words for labels, hints, goal cards, failure messages within the budgets; container sizes.
- `game-testing` — viewport walk and baselines across the matrix; clarity walkthrough; goal-card checks.
- `game-goal-metrics` — link placements and gaps; `game-performance` — loading screen and the failure message wiring.

## References

- `references/roles-and-ranks.md` — role and rank vocabulary, one shape = one meaning, inventory format, `data-ui-*` contract, audit questions, screen patterns. Steps 4–5, pass 2.
- `references/text-and-onboarding.md` — budgets, first-session log, strike-out removals, explaining rules, goal cards, input-aware wording, failure message copy. Steps 6–7, 13.
- `references/viewports-and-touch.md` — matrix, units, container queries, worst-case content, mobile browser specifics, phone HUD, targets and links, controls table, input checklist. Steps 2–3, 8, pass 1.
- `references/accessibility.md` — WCAG 2.2 and Game Accessibility Guidelines mapped to game UI, reduced motion, what to record. Step 8, pass 3.
- `references/letter-case.md` — the case switch, the question, implementation, checks. Step 5.
- `references/audit-in-passes.md` — audit shape, evidence tools, findings, implementing a pass, regression reports. Steps 10–13.
- `references/genre-notes.md` — platformer, puzzle, runner, idle, roguelite, card / deckbuilder, narrative, arcade, pixel art, 3D; inventory and map screens. Step 1.
- `references/fog-watch-example.md` — Example (fictional): filled spec excerpts.
- `templates/` — `ui-spec.md`, `viewports.json`, `ui-probe-params.example.json`, `ui-audit.md`, `batch-report.md`.
- `scripts/ui_spec_check.py` — lints the spec (sections, roles, ranks, one primary, budgets block).
- `scripts/ui_probe.js` / `scripts/ui_probe.mjs` — in-page measurement of roles, shapes, text, case, contrast, targets, links, focus; runner across the matrix (`--root`, `--playwright`, `?test=1`; hooks it reads: `../game-engine/references/debug-contract.md`).
- `scripts/ui_report.py` — `findings` (probe → findings and text volume), `session` (first-session counts), `budgets` (effective caps).
- `scripts/case_scan.py` — letter case set outside the switch in CSS and canvas text.
- Agent `game-ux-auditor` — independent role-based audit across the matrix; reports only.
