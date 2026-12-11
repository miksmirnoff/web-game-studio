# UI audit — {{pass 1: layout at small windows / pass 2: roles and ranks / pass 3: register and details / full}}

<!-- File: reviews/YYYY-MM-DD_ui-audit-<pass>.md (date from `date '+%Y-%m-%d'`); screenshots and raw output in
     reviews/YYYY-MM-DD_ui-audit-<pass>/. Read-only: this audit changed nothing. Write it in the user's language;
     keep check ids, roles and ranks in English. Replace every {{…}}. -->

**Verdict:** {{NEEDS FIXES / NO BLOCKER OR MAJOR FINDINGS / NOTHING MEASURED}} — {{n}} blocker · {{n}} major · {{n}} minor · {{n}} polish · {{n}} taste — {{one line in player terms, e.g. "on small phones the Start button is half off-screen and the title looks like a button"}}

| Item | Value |
|---|---|
| Build audited | {{live: deploy id / URL — or local: fingerprint}}; local only: {{changes not deployed}} |
| Spec | `design/ui-spec.md` v{{N}} (`ui_spec_check.py`: {{PASS / FAIL}}) |
| Windows | {{667×375@2 touch, 844×390@3 touch, 1024×768@2 touch, 1300×750@2 mouse, 1440×900@2 mouse, 1920×1080 mouse}} |
| Screens | {{title, harbor, scene, goal, night, pause, result}} ({{n}} screenshots) |
| Browser | {{Chromium headless / WebKit headless}}, muted, one at a time |
| Tools | {{viewport_walk.mjs, ui_probe.mjs, ui_report.py findings, ui_report.py session, case_scan.py}} |
| Guidelines | WCAG 2.2 (SC 1.4.3, 1.4.11, 1.4.1, 2.5.8, 2.5.5, 2.4.7), Game Accessibility Guidelines (basic) |

## Worst five (what the player meets)

1. {{e.g. On a small phone the Retry button starts outside the screen — players who lose cannot retry. result, 667×375 — reviews/…/phone-s/result.png}}

## Findings

| # | Severity | What the player sees | Where (screen, window) | Element (role, rank) | Evidence | Class | Guideline | Fix proposal | Effort | Needs new art? |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | {{major}} | {{Title "Harbor" looks like a button}} | {{harbor, all windows}} | {{harbor.name (heading)}} | {{reviews/…/laptop/harbor.png; ui_report: looks-pressable}} | {{defect}} | {{—}} | {{text without a plate}} | {{0.5 h}} | {{no}} |

## Text volume

| Screen | Kind | Window | Words | Cap | Smallest font px | Pass |
|---|---|---|---|---|---|---|
| {{harbor}} | {{menu}} | {{667×375}} | {{58}} | {{90}} | {{11}} | {{yes}} |

First session (`ui_report.py session`): taps before first play {{n}} / cap {{n}}; dialogue lines {{n}} / {{n}}; pausing cards per minute {{n}} / {{n}}.

## Plan

| Pass | Items (finding #) | Files | Hours | Needs new art? | Touches balance or story? |
|---|---|---|---|---|---|
| {{1 — layout}} | {{1, 4, 7}} | {{game/src/ui/hud.css}} | {{3}} | {{no}} | {{no}} |
| {{2 — roles and ranks}} | {{2, 3, 5}} | {{…}} | {{4}} | {{no}} | {{no}} |
| {{3 — register and details}} | {{6, 8}} | {{…}} | {{2}} | {{no}} | {{no}} |

## To decide with the user

1. {{Ambiguous element — screenshot path — options — recommendation with reason}}

## Information a removal would cost the player

- {{e.g. removing the loss cause line: the player no longer sees which wave won}}

## Checked / Not checked

- Checked: {{windows × screens, scripts with their verdict lines, screenshots looked at (count)}}
- Not checked: {{canvas UI without state().ui — judged by eye only; contrast over art; real iPhone and Android; Safari; screen readers; color-blind players; finger accuracy on real phones}}

**Approve pass 1?** {{(a) Yes, as planned (Recommended — layout fixes change every screenshot the later passes judge) (b) Yes, without items … (c) Not now}}
