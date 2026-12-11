# UI audits in passes

Open this when the user asks for a UX audit, says the interface is cluttered or confusing, before a release, or after a large UI change.

## 1. Shape of an audit

Diagnosis and edits are separate. An audit is read-only: it produces screenshots, measured findings and a ranked plan split into passes, and changes nothing until the user approves a pass. Then one pass is implemented, shown (and, if the user wants, deployed), the user reacts, and only then the next pass is proposed.

Why: the user of the source project asked for a separate audit session in which nothing could change until the plan was approved. That audit took 539 frames in six windows on one source fingerprint and produced a three-pass plan with hour estimates. The role and hierarchy problem surfaced only after pass 1 was live — pass-by-pass delivery made it cheap to absorb.

| Pass | Scope | Typical findings |
|---|---|---|
| 1 — Layout at small windows | Overflow, off-window, covered, clipped and truncated elements, tap targets, gaps, font floors — at the smallest windows first, then the whole matrix | Button half off-screen at 667×375; label cut to two letters; top strip under the lives |
| 2 — Roles and ranks | Each element's role, one primary per screen, ranks visibly different, one shape = one meaning, numbers with units, nothing hover-only, first focus | Titles drawn as buttons; all buttons one rank; counters in button-like plates |
| 3 — Register and details | Letter case, text volume against budgets, input verbs, onboarding and goal cards, accessibility items, outbound links near controls, focus order, small consistency items | Mixed capitals; "Tap" under a mouse; 120 words on the hub; link 8 px from Start |

Small games may merge passes 2 and 3; never merge pass 1 with anything — layout fixes change every screenshot that later passes judge.

## 2. Before starting

1. One line in chat: "This audit is read-only; nothing changes until you approve a pass." (Decision checkpoint, recorded in STATUS.)
2. Fingerprint what you audit: the deployed build or the local one, and which. Write "live: <deploy id / build>; local only: <changes>" at the top of the report. Do not audit while a release check runs (`pgrep -fl 'predeploy|playwright'`), and never edit sources during the audit.
3. Long runs: an audit across six windows with many screens can take hours of machine time. If it will run longer than about 30 minutes or use more than 3 parallel agents, ask `⛔ GATE-WAVE` first (`../game-studio/references/agents-and-budget.md`). One browser at a time, `nice -n 15`, muted.

## 3. Evidence

| What | Tool | Notes |
|---|---|---|
| Screenshots, console errors, failed requests, DOM text metrics (smallest font, words, off-screen, clipped, small targets, tight gaps, covered controls, mixed case) per window and step, flags against a baseline | `../game-testing/scripts/viewport_walk.mjs walk` (owned by `game-testing`) | Windows: the walk reads `design/viewports.json` itself (no `--viewport` arguments needed); it appends `?test=1` to the URL; a steps file whose `goto` steps carry worst-case `params` — without `game/tests/walk.json` run it without `--steps` (smoke mode); `--help` shows the step actions |
| Roles, shapes, ranks, case against the switch, contrast, link clearance, first focus | `scripts/ui_probe.mjs --root .` (runs `scripts/ui_probe.js` in the page; windows from `design/viewports.json`; worst-case params from `design/ui-probe-params.json`, copied from `templates/ui-probe-params.example.json` if missing) | Elements need `data-ui-*` attributes for real roles; otherwise roles are guessed and the report says so. The walk does not measure roles; run both |
| Findings table and text volume | `scripts/ui_report.py findings` | Groups the same finding across windows; severities blocker / major / minor / polish |
| First-session counts | `scripts/ui_report.py session` | From a first-session log (`text-and-onboarding.md` §2) |
| Case set outside the switch | `scripts/case_scan.py` | Source scan; catches canvas text CSS cannot reach |
| Spec completeness | `scripts/ui_spec_check.py` | Before locking the spec and before an audit |
| Canvas HUD and arena | Your eyes on screenshots, zoomed | DOM tools cannot see canvas; inspect frames per screen |
| Independent pass | agent `game-ux-auditor` | Reads the spec, runs the scripts, looks at every screenshot, writes a report; never edits |

Look at every screenshot you cite. A measurement without the picture misses what players see; a picture without a measurement turns into opinions.

Layout gates that flicker train everyone to ignore them. If you build a recurring gate (with `game-testing`): measure layout boxes rather than coarse pixel probes; give pairs at the threshold a 0.75 px margin; flag an existing pair only if it got more than 1 px tighter; key flags by the sorted pair of element ids, not "nearest neighbor" (which changed between runs and produced dozens of false "new" flags); judge new flags against an accepted baseline (`⛔ GATE-BASELINE`, owned by `game-testing`).

## 4. Findings

Use the plugin's findings table (`../game-studio/references/evidence-and-reports.md` §4) — severity, what the player sees, where (screen, window), evidence (screenshot path), class (defect / artifact / expected / taste), fix proposal, effort, needs new art? — plus the element's **role** for every finding. A finding without a role is how hierarchy problems slip through.

Severity guide: blocker = the player cannot act or loses progress (primary button off-screen, covered, unreachable); major = misreads likely (two primaries, label looks pressable, truncated rule text, words over cap, contrast below 4.5:1, link under a finger near Start); minor = friction (tight gaps, small text above the hard floor, first focus wrong); polish = consistency.

Plan items carry: what, files, hours, needs new art?, touches balance or story? End the report with the plan and one question: "Approve pass 1?"

## 5. Implementing a pass

1. ✅ CHECKPOINT: the user approves the pass (record the words in DECISIONS).
2. Before editing: with git, a clean commit; without git, `bash <skill-base>/../game-journal/scripts/snapshot_patch.sh --root . begin <YYYYMMDD-HHMM-ui-pass1> <files>` (owned by `game-journal`) and `... save <id>` afterwards.
3. Change only what the pass lists. Extending a change to a screen the user did not name, or removing text the user did not strike, is `⛔ GATE-SCOPE`.
4. Re-run the same probes in every matrix window, with worst-case content; compare with the audit's numbers.
5. Batch report (`templates/batch-report.md`): before/after screenshots per window, what was left as is and why, what is live vs local, the next pass proposal. New screenshots become the baseline only through `⛔ GATE-BASELINE`.

## 6. Regression reports: "nothing changed", "it was better before"

Before touching code:
1. Which build is the user looking at — the deployed site (which deploy) or the local build? In the source project the user praised an "old" title screen that the new build already contained: the site still had the pre-change version.
2. Which screen? Search the UI for every place that renders the element and list them in one line ("the change-character panel in the hub, or the character select before a new game?"), or ask for a screenshot. One request applied to the wrong one of two similar screens cost an extra deploy cycle and some trust.
3. Compare the user's screenshot with both builds; screenshot the named screen after the fix and attach it to the report.
4. End every status with "live: X; local only: Y".

## 7. When the user asks about one element

Attach a screenshot of that element in context (crop plus the full screen) when asking about it, and name its role and the alternatives. Never describe a UI element instead of showing it.
