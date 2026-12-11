# Baseline triage — <scope> — <YYYY-MM-DD>

<!-- Before GATE-BASELINE (game-testing references/layout-and-visual.md §3–5). One row per new flag or changed image. Only the user accepts, per viewport; defects are never accepted. -->

**Verdict:** <e.g. "12 new flags: 9 expected (new wave banner), 2 artifacts (not reproduced), 1 defect (pause button covered on 667×375)">
**Runs:** main `reviews/<…>/walk.json` · re-run `<…>` · visual diff `reviews/<…>/report.md`

## Flags and changed images
| # | Viewport | Screen | Kind | Measured | Class | Proof | Screenshot |
|---|---|---|---|---|---|---|---|
| 1 | <phone-s> | <night-build> | <small-target> | <40×40> | <expected> | <edit: compact HUD (D-0NN)> | <shots/phone-s/night-build.png> |
| 2 | <phone-l> | <credits> | <text-offscreen> | <1.3 px> | <artifact> | <not reproduced on the re-run> | <…> |
| 3 | <phone-s> | <pause> | <control-covered> | <by #toast> | <defect> | <reproduced twice> | <…> |

## Accept plan (per viewport)
| Viewport | Accept from | Flags accepted | Defects left |
|---|---|---|---|
| <phone-s> | <main walk> | <…> | <1 — fix first> |

⛔ GATE-BASELINE question: «Accept the new baseline for <viewports> from <runs>? Defects <#> stay on the fix list.»

## The user's answer
«<verbatim>» — <D-0NN>, <time>

## Commands run after the yes
- `viewport_walk.mjs accept … --viewports <…> --decision D-0NN`
- `visual_diff.py accept … --names <…> --decision D-0NN` (add `--retire-missing` when a walk step was renamed or removed: the compare reports those baseline images as missing until then)
- Old baseline archived at: <path>
