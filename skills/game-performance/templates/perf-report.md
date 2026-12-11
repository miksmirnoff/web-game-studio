<!-- Perf report — save as reviews/YYYY-MM-DD_perf-<topic>.md (date from `date '+%Y-%m-%d'`),
     raw output in reviews/YYYY-MM-DD_perf-<topic>/ (perf-<label>.json|md, bundle.json|md).
     Verdict first. Every number links to its raw file. Tag claims [measured] / [by code] / [inferred] / [not checked].
     Write in the user's language. Example lines are fictional (Fog Watch). -->

# Perf — <topic> — <VERDICT: within budget | over budget on N items | orientation only>

**Question:** <the complaint in player terms, e.g. "night 6 stutters when the fog swarm arrives on a phone">
**Build:** <fingerprint / commit> · **Live:** <deploy id> · **Local only:** <changes not deployed>
**Budget:** design/engine.md › Performance budget <vN> (D-0xx)

## What the player gets (3–6 bullets)
- <e.g. Entering night 6 no longer freezes: the longest frame went from 1.6 s to 70 ms [measured]>

## Conditions
| Run | Browser (version) | Headed | GPU renderer | Window @ DPR | Power | Load avg / cores | Kind |
|---|---|---|---|---|---|---|---|
| <night-6> | <Chrome 1xx> | <yes> | <ANGLE (…)> | <1300×750 @2> | <AC> | <1.2 / 10> | <MEASUREMENT> |

## Per level
| Level | Loader s | Go → first live frame s | Longest frame ms (play) | Frames > 50 ms | p95 / p99 ms | fps at peak (enemies) | Baked MB start → end | Tier changes | Raw |
|---|---|---|---|---|---|---|---|---|---|
| <night-6> | <2.8> | <2.9> | <74> | <2> | <15.1 / 22.4> | <58 (60)> | <58 → 71> | <none> | <reviews/…/perf-night-6.json> |

## Long-frame causes
| Cause (trace span or "browser") | Frames | Longest ms | When | Fix | After |
|---|---|---|---|---|---|
| <bake:fog-swarm-sprite> | <2> | <1,610> | <play, wave 7> | <prebaked behind the loader> | <0 frames; loader +0.3 s> |

## Weight
| Type | Before MB | After MB | Delta | Cap |
|---|---|---|---|---|
| <image> | <22.1> | <14.6> | <−7.5> | <24> |
First load (gzip): <x MB> · per level: <…> · flags: <…> · raw: <reviews/…/bundle.md>

## Pixel identity
<Every bake touched: N assets hashed before/after in fresh processes — identical | M differ within tolerance (list) | not run (why)>

## Graphics-loss watchdog (if in scope)
<GPU-kill mid-level: message after x s; Reload → same level; audio suspended; input blocked · on loader: … · path review: done by … , findings …>

## Decided by me (veto-able)
1. <e.g. Upgrade forms of the third tower type bake at load, +6 MB on phones, because they appear in the first minute>

## Verified by experiment
- <…>

## Verified by code only
- <…>

## Not tested on real devices
- <real iPhone (models), real Android, Safari on Mac, Firefox, 120 Hz, portrait, windows below the matrix, real tab switching, 10-minute thermal run>

## Waiting for you
1. <**Measurement slot** — 3–4 minutes of a visible Chrome window on mains power to confirm night 6. Blocks: closing this pass.>

Rollback: <git revert <sha> | bash <plugin>/skills/game-journal/scripts/snapshot_patch.sh --root . rollback <id> (then --apply)> · site: <no deploy | republish deploy <id>>
