# Audio benchmarks from the source project (anonymized)

Use these numbers in budget talks and option tables, labeled as one project's figures. Only numbers that change a decision are kept: unit rates, ratios, failure rates, limits and sizes. Prices and rates are as of Dec 2026 on one account — re-measure with a one-take probe on the user's plan (`game-asset-generation`). Money conversions are approximate.

## Scope and time

| Item | Figure |
|---|---|
| Procedural era | A full set of code-synthesized effects and layered themes passed a long numeric self-test, lived for weeks without anyone listening, and was replaced within a day once the user heard generated alternatives |
| Generated replacement | About one day of wall-clock time from the first audio request to the deployed build |
| Listening | One page per family plus pilot and redo rounds; music took about half the listening time with the anchor approved first |

## Taste convergence

| Round | Accepted |
|---|---|
| SFX pilot (about ten sounds × 4 takes) | about half |
| Pilot redo, then the main family batches with rules applied | 85–100 % per round |
| Redo round (key moments lengthened, rules applied) | all |
| "Keep current" chosen | never, once generated takes were on the page |

## Cost and rates

| Item | Figure | Notes |
|---|---|---|
| SFX rate | Official: 40 credits per second when duration is specified (ElevenLabs docs, Dec 2026). Measured in the source project: ≈ 3.33 credits per requested second on its plan, each take billed in whole credits (measured: 0.5 s = 2, 4 s = 13; the runner rounds each take up, so its estimate runs slightly high) | Estimate with the official rate until a probe measures yours, then record the measured rate in `docs/BUDGET.md`. The estimate mode said 5.5 (1.6× above the measured rate) |
| Music rate | 15 credits per delivered second on pay-as-you-go, 7.5 on a monthly creator plan | The calculator was ~8 % too low; billed on delivered, not requested, length (requested 91 s, delivered 64 s, billed 960) |
| SFX pilot | a few cents | Cheap enough to run before any list is final |
| A complete SFX set for a story game | about a fifth of a 10,000-credit monthly allowance | Effects are cheap |
| Music anchor, 4 × 88 s | ~5,280 credits (pay-as-you-go) | One anchor costs more than all the effects |
| Whole audio set | about ten dollars | Music ≈ 10× the effects |

## Failures and limits

| Item | Figure |
|---|---|
| Music server-side failures | About half of music jobs ("unexpected error processing this generation"), not charged, at every batch size |
| Queue | Launches of ~28 jobs all started; a launch of 80 had about a quarter rejected with `rate_limit_exceeded` (not charged) |
| Monthly cap on pay-as-you-go | Hard stop, "insufficient funds", no overage: most of a launch was rejected at the cap |
| Status payload in a connector channel | ~1,000 tokens per generation |
| Relaunched without asking | A batch of rejected takes — recorded as a mistake; relaunches need a new yes |

## Files, weight, memory

| Item | Figure |
|---|---|
| Generated music as delivered | MP3 192 kbit/s, 48 kHz, 0.3–0.8 s leading silence, −10.7 to −19 LUFS, peaks near 0 dBFS, a few above |
| Music in game | −17.5 LUFS target; listening pages at ~−17.2 |
| SFX sprite | about 24 KB per second of effects at 192 kbit/s MP3 |
| Music on disk | ~1.4–1.5 MB per theme at AAC 128 kbit/s |
| Decoded memory | ≈ 23 MB per decoded minute of 48 kHz stereo (seconds × rate × channels × 4 bytes); a theme switch briefly holds two themes (about 40 % above the steady state); iPhone never measured |
| First battle theme from file after a reload | over 10 s on a cold load (the title theme kept playing until then) — preload the next theme |
| Loop seams | uncorrected +2.5 … −8.7 dB; correlation-corrected within ±0.3 dB |
| Short SFX trims | frequent sounds cut to 0.06–0.3 s; a trim that kept a quiet lead-in needed +16–18 dB |
| Key moments lengthened | 1.5–2× (win 2 → 4 s, super 1.6 → 3 s); all accepted afterwards |

## Example (fictional) — Fog Watch estimate

Shows the format of an estimate; never copy its numbers into the user's plan — compute them from the user's own sound list and measured rates.

| Batch | Jobs | Rate | Credits |
|---|---|---|---|
| SFX pilot: 10 sounds × 4 takes, 0.5–4 s (`templates/pilot-jobs.example.json`) | 40 takes, ~53 requested s | official 40/s; measured 3.33/s, rounded up per take | ~2,120 at the official rate; ~190 at the measured one (dry run of the first 7 sounds: 84) |
| Anchor: 4 × 88 s | 4 | 15/s (pay-as-you-go) | ~5,280 (≈ 2,640 on a creator plan) |
| Remaining SFX: 30 sounds × 4 | 120 takes, ~135 requested s | official 40/s; measured 3.33/s | ~5,400 at the official rate; ~450 at the measured one |
| 4 more themes × 2 variants × 80 s | 8 | 15/s | ~9,600 (half on a creator plan) |
| Redo allowance (~15 % of SFX, 2 themes) | — | — | ~2,500 |

Until the day-one probe has measured the SFX rate on the user's plan, show the official-rate column. Show this as an option table at ⛔ GATE-SPEND (e.g. 1 vs 2 variants per theme, 80 s vs 60 s themes) and compare with the cap in `docs/BUDGET.md` and the remaining balance before proposing.
