# Provider adapter: ElevenLabs (first choice for sound effects and music)

The audio channel of the source project: a full set of sound effects and music themes in about one day of wall-clock time, picked by ear on review pages. Facts are dated; verify live.

**Official docs** (verified Dec 2026): sound effects API — https://elevenlabs.io/docs/api-reference/text-to-sound-effects/convert; music API — https://elevenlabs.io/docs/api-reference/music/compose; capability pages — https://elevenlabs.io/docs/overview/capabilities/sound-effects and https://elevenlabs.io/docs/overview/capabilities/music/best-practices. Runs: `references/audio-runs.md`. Syntax: `references/prompting/elevenlabs-sfx-music.md`. Paths are relative to the skill's base directory.

## Setup and auth

Two channels:
- **API key (scripts).** The user creates a key in their ElevenLabs account settings and sets it in their shell: `export ELEVENLABS_API_KEY=...`. The agent never types, prints, logs or stores the key; `scripts/elevenlabs_batch.py` reads it from the environment. Header: `xi-api-key`.
- **Connector in a chat app (MCP).** Follow the same protocol by hand. In the source project a restricted connector made SFX and speech but refused music; the full connector was needed. One flow-style API also had quirks: the one-shot generate call took no model parameters (no length control; use add-node then run), estimate-only calls still created empty flows and nodes, the launch response said not to call status but the download link appeared only in status, and a node-update call returned a network error although the change was applied (read the state before retrying).

## Live catalog and parameter schema

Endpoints (public API reference, verified Dec 2026 — re-read before the first run of a project):

| Call | Endpoint | Key fields |
|---|---|---|
| Sound effect | `POST https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128` | `text`; `duration_seconds` 0.5–30 (guessed from the prompt if unset — always set it for a predictable cost); `prompt_influence` 0–1 (default 0.3); `loop` (bool); `model_id` `eleven_text_to_sound_v3` (set it explicitly, as the docs ask; v3 takes 0.1–30 s) — `eleven_text_to_sound_v2` is the API's default but is retired on 2027-03-01; prompt text ≤ 450 characters (plugin limit, not in the docs) |
| Music | `POST https://api.elevenlabs.io/v1/music?output_format=…` | `prompt` or `composition_plan` (not both); `music_length_ms` 3,000–600,000; `force_instrumental`; `model_id` `music_v2_5` (use this), `music_v2`; `music_v1` is deprecated, removed 2027-01-31 — use music_v2_5; prompt ≤ 4,100 characters |
| Usage counter | `GET https://api.elevenlabs.io/v1/user/subscription` | `character_count` (credits used this period), `character_limit`, `can_extend_character_limit` (overage allowed?), `max_credit_limit_extension`, `next_character_count_reset_unix`, `tier`, `status` |

Both generation calls return the audio file in the body (synchronous). Output formats look like `mp3_44100_128`; per the docs some need a higher tier (192 kbps MP3 from Creator, 44.1 kHz PCM/WAV from Pro). Regional API hosts exist (US, EU, India, Singapore). Model ids and ranges change: read the API reference page before the first run of a project.

## Real price

Read `character_count` before and after each take (the runner does this) and log the delta. Do not trust the estimator: in the source project the SFX estimate said 5.5 credits/s and the real charge was ~3.33 (1.6× lower); the music calculator said 13.7 credits/s and the real charge was 15 on pay-as-you-go (~8 % higher).

Official: 40 credits per second when duration is specified (docs, Dec 2026). Measured in the source project: ≈ 3.33 per requested second. Estimate a pilot with the official rate until a probe measures yours (the runner's `--sfx-rate` defaults to 40), then record the measured rate in `docs/BUDGET.md`. Money per credit: read the pricing page at kickoff and record "≈ $X per credit, <month year> — verify" in BUDGET; never invent a rate.

Rates measured in the source project (Dec 2026, one account):

| What | Rate | Billing basis |
|---|---|---|
| Sound effects | ≈ 3.33 credits per second (official: 40) | requested seconds; each take billed in whole credits (measured: 0.5 s = 2, 4 s = 13; the runner rounds each take up, so its estimate runs slightly high) |
| Music, pay-as-you-go | 15 credits per second | delivered seconds (asked 91 s, got 64 s, billed 960) |
| Music, monthly creator plan | 7.5 credits per second | delivered seconds |
| Reference audio input for music | no extra cost | — |

The counter field is named `character_count` for historical reasons; confirm on the probe that it moves by the credits charged. If it does not move, log the cost with source `estimate` and reconcile with the account's usage page.

## Limits

- SFX minimum 0.5 s (shorter sounds: generate 0.5 s and trim from the transient in post, `game-audio`).
- Generation queue ≈ 50 per account (measured once): a launch of 80 started 59, the rest `rate_limit_exceeded`, not charged. Keep ≤ 28 takes per call.
- Music: about half of generations failed server-side with "unexpected error processing this generation", not charged, at every batch size (one day of runs). Some prompts failed far more often (4 of 6).
- Pay-as-you-go stopped at the monthly cap with "insufficient funds" and zero overage on that account; other plans may bill overage. `can_extend_character_limit` tells which.
- Signed download links (flow-style channel) lived about two hours: download at once.
- Free plan: monthly credits, API access to music and the terms for commercial use and attribution differ from paid plans — read the pricing and terms pages before relying on it for a published game, and record what they say (with the date) in `docs/BUDGET.md` (verify live).
- A status payload in the connector channel cost ~1,000 tokens per generation: delegate polling to a helper with `templates/helper-procedure.md`.

## Refusals and errors

| Response | Do |
|---|---|
| 401 / 403 | Key missing, wrong, or without permission for this endpoint. Stop; the user fixes the key |
| 422 validation error (`detail` list) | A field is out of range (duration, length, format for the tier). Stop; fix the job list |
| 429 `rate_limit_exceeded` / queue full | Not charged. Stop; launch smaller groups after downloading |
| "insufficient funds" / quota | Stop. Report the exact shortfall in one line; only the user changes the plan |
| 5xx / "unexpected error processing this generation" | Usually not charged; confirm with the counter; re-run inside the cap; two in a row → stop |
| Network error or timeout | Charge unknown: read the counter and the account history before any re-run |
| A response containing a link with a one-time login code | Never paste it into files or chat; give the plain account page |

## Download

The API returns audio bytes; the runner writes `audio/raw/<batch>/<id>-<take>.mp3`. In the connector channel, extract ids and URLs from status responses by script, match takes by a key present in the download URL (never by a helper's retyped list), download immediately.

## Day-one live probe checklist

- [ ] The user set `ELEVENLABS_API_KEY` (or connected the full connector); nothing secret in files
- [ ] `GET /v1/user/subscription` works; counter, limit and `can_extend_character_limit` recorded in `docs/BUDGET.md`
- [ ] ⛔ GATE-SPEND for one SFX take of 0.5–1 s: `elevenlabs_batch.py jobs.json --only <id> --cap 5` with `"takes": 1`
- [ ] Counter delta per requested second recorded in BUDGET (official 40; the source project measured ~3.33); later dry runs use this measured rate
- [ ] If music is planned: ⛔ GATE-SPEND for one short clip (e.g. 10 s); measure credits per delivered second; check the delivered length
- [ ] Output format, sample rate and leading silence noted for `game-audio`
- [ ] Queue and failure behavior noted after the first real batch
