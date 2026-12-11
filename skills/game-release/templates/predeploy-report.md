# Pre-deploy gate — <READY | NOT READY> — sources `<fp12>`

> Save as reviews/YYYY-MM-DD_predeploy-<fp8>.md (predeploy.sh --report writes the first half; fill the rest). Evidence the report cites goes into reviews/YYYY-MM-DD_predeploy-<fp8>/ — never leave it only in the scratch folder. Written in the user's language; tags from game-studio/references/evidence-and-reports.md.

<Verdict line copied from the last line of summary.txt>

## Run
- Started <YYYY-MM-DD HH:MM>, finished <HH:MM> (<min>); machine: <laptop/desktop>, power <AC/battery>, load at start <x>; sleep events during the run: <n>
- Source fingerprint start `<64>` · end `<64>` (<n> files) · git <sha | no git>
- Tested build `<build fp>` · <n> files · <MB> · folder `<scratch>/build` (deploy this folder)
- Run by: <session / game-release-checker agent> · brief: <path | none>

## Stages
| Stage | Status | Time | Evidence | Note |
|---|---|---|---|---|
| checks: typecheck / lint / test | <PASS / FAIL / SKIPPED> | <s> | logs/<stage>.log | |
| build (outside the project) | | | build-manifest.json | |
| links and host limits (<profile>) | | | links.md | |
| smoke (<browsers> × <viewports>, production build) | | | smoke/report.md | [measured] <n>/<n> steps, <n> console errors |
| walk (<n> viewports) + diff vs baseline | <PASS / FLAGS / FAIL> | | walk/walk.md | |
| <custom stage> | | | | |
| fingerprint start = end | | | fp-start.json, fp-end.json | |

## Flags (triage every one: expected / artifact / defect)
| # | Viewport | Screen | Flag (measured) | Class | Evidence (edit, repeat run, screenshot) | Note |
|---|---|---|---|---|---|---|
| 1 | <667×375> | <dialogue> | <text box height +18 px> | <expected> | <key n3.intro.02 changed; shots/phone-s/dialogue.png> | |

Proposed baseline plan (⛔ GATE-BASELINE): <accept viewports A, B from the main run and C from the repeat | nothing to accept>

## Checked / Not checked
- Checked: <each stage above with counts and environment: engine, window, DPR, headless>
- Not checked: sound by ear (muted under automation); real iPhone and Android (GPU-process loss, audio unlock, safe areas); the live host (headers, password wall, CDN); smoothness and GPU-only effects; outbound link targets (stubbed); <stages not configured>; <dev-only steps in the production run>

## Decided by me (veto-able)
1. <e.g. re-ran the full-hd viewport once to check a suspected artifact>

## Waiting for you
1. **<Accept the baseline for 2 viewports?>** — I'd accept, because all 14 flags are explained by the night-3 text package or proven artifacts. Blocks: GATE-DEPLOY.

Rollback ready: site <command / previous id>; source <git / snapshot id>
