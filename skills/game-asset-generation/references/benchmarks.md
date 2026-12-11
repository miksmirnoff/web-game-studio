# Effort and cost benchmarks

Open this when you prepare a budget conversation or an options table. All numbers are anonymized observations from one small 2D browser game (as of Dec 2026). Credits are the provider's units at that time; prices drift — use these for orders of magnitude and planning, then measure with a probe. Only numbers that change a decision are kept: unit costs, ratios, retry factors and limits. Paths are relative to the skill's base directory.

## Images (Higgsfield credits; mostly Nano Banana Pro at 2k)

| Item | Observed |
|---|---|
| Whole concept-art pass for a small 2D game (heroes with variants, a few enemy families with elites and bosses, a tower family, a handful of maps, cutscenes, two video loops) | about 800 credits over a few days of active generation |
| One HD redo day (avatars, full figures, animation frames, 4K backgrounds, loops) | ≈ 255 credits |
| One hero through the full pipeline (sheet, variant, item, three frames) | ≈ 20–30 credits |
| One enemy (regular or elite) | 4–9 runs, 8–18 credits |
| Key poses of one hero | about 2 runs per pose; fewer than half accepted as concept |
| Portrait animation states (blink, talk) | about 2 credits per edit |
| Dialogue portraits | ≈ 2 credits each |
| Model style test (2 models × 2 assets) | 11 credits |
| A tower family sheet | about a dozen iterations ≈ 36 credits |
| Hardest map | 5 runs, 20 credits; pads still drawn in code |
| Icon sheet | 2 runs, 4 credits |
| Retry factor | ≈ 2 runs per accepted pose or new design; 20–30 % for routine sets |
| First full asset list made before the engine and the art method were locked | several hundred images, an estimate about 1.7× the balance — it did not fit, then became obsolete when the build method changed |

## Video (Higgsfield credits)

| Item | Observed |
|---|---|
| Kling 3.0 pro, 5 s / 10 s | ≈ 8.75 / ≈ 17.5 per clip |
| Probe + redo of one loop | ≈ 21 |
| A redo the user rejected in favor of the original | 8.75 (wasted) |
| Seedance, 1080p | ≈ 80 per run (≈ 9× a Kling 5 s clip) |
| Weight of one 1920×1080 loop | ≈ 1.2 MB MP4 + 0.8 MB WebM |

## Audio (ElevenLabs credits)

| Item | Observed |
|---|---|
| SFX rate | Official: 40 credits per second when duration is specified (docs, Dec 2026). Measured in the source project: ≈ 3.33 per requested second; a 4-take pilot of about ten sounds ≈ 160 credits there (≈ 1,600 at the official rate) |
| A full SFX set for a small game, 4 takes per sound | ≈ 2,000 credits, about a fifth of a 10,000-credit monthly allowance |
| Music, pay-as-you-go | 15 credits per delivered second: a 4-variant anchor theme of 88 s = 5,280 credits |
| Music, creator plan | 7.5 credits per delivered second |
| Music vs effects | music cost about 10× the effects; the whole audio set about ten dollars |
| Acceptance per round | about half in the pilot → nearly all once rejections became prompt rules |
| Failures | about half of music generations failed server-side (free); a launch above the queue started only about three quarters of its takes |

## Prompts and iteration

| Item | Observed |
|---|---|
| Rejected prompt length | 1,000+ words with rationale |
| Accepted reference-free turnaround sheets | about 1,000 words, all visual |
| Guideline | per model family (`references/prompting/`); Nano Banana 150–450 words, edits 30–150 |
| Canon paraphrase | about half the sentences survived a retyped canon block; the face drifted |
| Filter refusals | up to 3 in a row for one innocent phrase; not charged |
| Mood convergence | a kind AI avatar took 4 iterations; a villain vehicle 3 rejected versions before a visual target, then one |

## How to use these numbers with the user

- Lead with the **probe** price, not these tables: "One frame of Maren cost 2 credits just now; the 12 fog-creature frames you approved would be about 24 credits, up to ~48 if every design needs a second try."
- Give the whole-pass order of magnitude early (in `game-studio`'s budget talk): a concept-art pass for a small 2D game is about 800 image credits; a full SFX set about 2,000 audio credits; music depends on plan and length.
- Point out where the money went in the source project: redoing work after the art method changed, not the generations themselves.
