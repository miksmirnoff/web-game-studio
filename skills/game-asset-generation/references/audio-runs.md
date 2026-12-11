# Audio runs: sound effects and music through ElevenLabs

Open this before any audio generation. `game-audio` owns the audio plan (`design/audio-plan.md`: sound list with families and play rates, music cues, sonic palette, intake answers), the listening rounds' taste rules, post-processing (trimming, loudness, loop points) and integration. This file covers the runs themselves. Syntax: `references/prompting/elevenlabs-sfx-music.md`. Provider facts: `references/providers/elevenlabs.md`. Paths are relative to the skill's base directory.

## 1. Inputs

- `design/audio-plan.md` with the three intake answers (effects character, music style, tool access and spending limit), the sound list (id, label, moment, family, play rate frequent/occasional/key, nominal length, pair partner) and the music cues. Missing → run `game-audio` first.
- `docs/TASTE.md` → Sound (separate rules for SFX and for music).
- `docs/BUDGET.md` → the ElevenLabs cap.

## 2. Order (what worked in the source project)

1. **Probe** one capability at a time (one short SFX; one short music clip if music is planned): does the key or connector make music? set duration? where is the file? does any response contain secrets? A restricted connector made sound effects but refused music; the user had to connect the full one mid-plan.
2. **Measure the rate** from the usage counter (per requested SFX second; per delivered music second on the user's plan).
3. **SFX pilot:** 8–12 sounds spanning every family and both frequent and rare events, 4 takes each, one review page. In the source project the pilot cost about 160 credits and revealed the user's taste: acceptance went from about half in the pilot to over 85 % for the rest of the set, and to every take in the redo round, once rejections became prompt rules.
4. **Taste rules** from every rejection (`game-audio`), then the rest **by family**, 15–25 sounds per review page; paired sounds (open/close) only after their first half is picked, with a mirrored prompt.
5. **Redo only rejects**, until every sound has a pick.
6. **Music anchor:** the title or main theme first, 4 variants; the user picks one.
7. **One derived theme** from the anchor (reference audio or a shared motif description); the user approves the method by ear.
8. **Remaining themes,** 2 variants each, inside the approved cap. Approving the anchor first halved listening time (about half an hour instead of an hour).

Integration happens once, after every sound and theme has a pick (`game-audio`).

## 3. Running a batch with `elevenlabs_batch.py`

```bash
export ELEVENLABS_API_KEY=...        # the user sets it; never echo, log or write it
S=<skill-base>/scripts    # run from the game project root; pass --root .
R=40          # official SFX rate (Dec 2026); after the one-take probe use the rate measured on this account
python3 $S/elevenlabs_batch.py audio/jobs/sfx-pilot-01.json --root . --dry-run --sfx-rate $R --cap 2000
#   ⛔ GATE-SPEND with the dry-run table (takes, requested seconds, credits) and the cap
python3 $S/elevenlabs_batch.py audio/jobs/sfx-pilot-01.json --root . --cap 2000 --sfx-rate $R
python3 $S/gen_log.py summary --root . --by batch
```
Job list format: `templates/elevenlabs-jobs.example.json` and the script header. The script:
- refuses a live run without `--cap`, over the cap, over the remaining balance when the plan cannot exceed it, or with more than 28 takes per call;
- runs takes one at a time, writes a `started` record before each request, saves `audio/raw/<batch>/<id>-<take>.mp3`, reads the usage counter after each take and logs the real cost;
- stops on any 4xx (auth, validation, quota, rate limit), on a network error, after two consecutive failures, or when the next take would pass the cap;
- resumes: a re-run skips finished takes; failed ones only with `--retry-failed` (a re-run may cost money; the user's yes first, unless the provider did not charge);
- writes `audio/raw/<batch>/_batch-<batch>.json` with the counter before/after and spend.

Endpoints and field names were checked against the public API docs as of Dec 2026 but the script has not been run against the live API in this plugin release: probe with one take before trusting it (`--only <id>` and a job with `"takes": 1`).

If the user works through an ElevenLabs connector in a chat app instead of an API key, follow the same protocol by hand: probe, estimate, cap, ≤ 28 takes per launch, ids from the tool responses by script, counter before and after.

## 4. Facts that shape the plan (as of Dec 2026, one account — re-measure)

- SFX: official 40 credits per second when duration is specified (docs, Dec 2026); measured in the source project ~3.33 credits per **requested** second, each take billed in whole credits (measured: 0.5 s = 2, 4 s = 13; the runner rounds each take up, so its estimate runs slightly high); minimum 0.5 s. The estimate mode said 5.5 credits/s. Estimate a pilot with the official rate (the runner's default) until a probe measures the user's rate; record that rate in BUDGET.
- Music: billed per **delivered** second: 15 credits/s pay-as-you-go, 7.5 on a monthly creator plan; the calculator understated by ~8 %. Asked 91 s, got 64 s, billed for 64.
- About half of music generations failed server-side ("unexpected error processing this generation") at every batch size, not charged. Plan re-runs inside the cap.
- The queue held about 50 generations; extra items were rejected (`rate_limit_exceeded`, not charged). Launch ≤ 28 takes per call; download before the next launch.
- A pay-as-you-go account stopped at its monthly cap ("insufficient funds", zero overage). The usage endpoint reports whether the plan can exceed its limit (`can_extend_character_limit`); check before a big batch.
- With reference audio, music mostly ignored the requested duration (12 of 20 matched the reference's length) and "no fade-out" (7 cut, 11 faded). Measure every output (`game-audio`).
- Output: MP3, 0.3–0.8 s of leading silence, −10.7 to −19 LUFS, peaks near 0 dBFS. Normalize comparison copies before the review page (`game-audio`), or the louder take wins.
- Responses from the usage endpoint once carried a subscription URL with a one-time login code. Never paste such links into files or chat; give the plain page.

## 5. Budget arithmetic for the option table

- SFX: `takes × ceil(rate × seconds)`. Example (fictional pilot): 10 sounds × 4 takes × about 1 s ≈ 10 × 4 × 40 = 1,600 credits at the official rate, ≈ 160 at the rate the source project measured. Show the official figure until the probe.
- Music: `variants × seconds × rate`. Example: anchor theme 4 × 88 s × 15 = 5,280 credits on pay-as-you-go; on a creator plan half that. A soundtrack of a dozen themes at ~80 s, one variant each, is ~14,000 credits pay-as-you-go — more than a 10,000-credit monthly allowance. Show the user these numbers before promising a soundtrack.
- The whole audio set of the source project cost about ten dollars; music was ~10× the effects.

## Other genres

- **Arcade / runner:** frequent sounds dominate; keep them short (trim to 0.06–0.3 s from the transient in post) and soft-attack; pilot more frequent sounds than key moments.
- **Narrative / visual novel:** few SFX, more music and ambience; the anchor-theme method matters most; consider voice only as a separate decision (text-to-speech is out of scope here).
- **Puzzle / idle:** gentle, low-fatigue sounds; test with the review page's ×N repeat at the real repeat rate.
