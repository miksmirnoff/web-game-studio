# <Topic> — <YYYY-MM-DD>

<!-- Verification report for any testing pass (game-testing). Shape: the game-studio skill, references/evidence-and-reports.md. Write it in the user's language. Every number links to a raw file in reviews/YYYY-MM-DD_<topic>/. -->

**Verdict:** <one line: PASS / FAIL / NOT OK, and the one thing that matters most>

## What changed (in what the player sees)
- <…>

## Checked
| Check | Environment | Result | Evidence |
|---|---|---|---|
| <smoke> | <chromium headless, 667×375@2 touch + 1300×750@2, muted, load 2.1> | <ready, 0 errors> | <reviews/…/walk.md> |

## Claims
| # | Claim | Tag | Evidence |
|---|---|---|---|
| 1 | <night 6 novice first-try 52% ±7> | [measured] | <reviews/…/balance.json> |
| 2 | <the beam damage reads from data> | [by code] | <game/src/sim/beam.js:41> |
| 3 | <the beam is clear to new players> | [inferred] | <walkthrough + 1 playtest> |
| 4 | <works on a real iPhone> | [not checked] | <the user, 5-minute checklist> |

## Not checked
- Real phones and the Safari app · sound by ear · frame rate and smoothness · GPU-only effects · live hosting · whether the words make sense · <task-specific gaps>

## Decided by me (veto-able)
1. <…>

## Waiting for you
1. **<question>** — I'd <recommendation> because <reason>; alternative: <…>. Blocks: <…>.

## Independent check
<game-balance-analyst / game-fresh-eyes verdict, what was fixed after it>
