# Audit — <the user's complaint, in their words> — <YYYY-MM-DD>

<!-- Read-only audit of a vague visual or animation complaint (game-testing references/forensic-audit.md). No game edits during the audit. -->

**Verdict:** <e.g. "The loop seam is clean; the jump comes from two objects spawning inside the view (findings 1–2). Three fix options below.">
**Complaint:** «<verbatim>» · **Engine, DPR, GPU used:** <…> · **Motion watched:** <yes / no — "motion not watched">

## Parameters the user named
### <parameter 1, e.g. "trains move crooked">
| # | What the player sees | Where (scene, second, viewport) | Evidence | Cause (code line) | Class |
|---|---|---|---|---|---|

## Measurements
| Measure | Value | Calibration (normal motion / known jump) | File |
|---|---|---|---|
| <seam changed px at 10.0 s> | <…> | <…> | <…> |

## Coverage (what was actually looked at)
- Scenes, seconds, viewports: <…>
- Runtime trace: <where the scene is actually shown>

## Fix options (ranked)
| # | Option | Fixes findings | Cost (hours / credits) | Risk |
|---|---|---|---|---|
| 1 | <…> | <1, 2> | <…> | <…> |

## Second look
<what the second agent found that this audit missed>

## Not checked
- <…>

## Decisions for you
1. <which option — recommendation and why>
2. Keep the measurement scripts as permanent checks in game/tests/? <recommendation>
