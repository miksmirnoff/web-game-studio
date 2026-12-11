# Alternatives to generated audio

Open this when ElevenLabs is not available, when the user prefers another route, or when the game's style suggests one (retro, tiny download, a composer on the team). General practice, researched for this plugin (not from the source project, which used ElevenLabs only after a procedural era). Prices and terms drift: as of Dec 2026 — verify live. Whatever the source, the method of this skill stays: plan, taste capture, pilot, listening pages loudness-matched, rejections → rules, loops and loudness checks, one integration.

Before writing any prompt or parameter set, open the guide for the chosen model in `../game-asset-generation/references/prompting/` (owned by `game-asset-generation`): `elevenlabs-sfx-music.md` (ElevenLabs effects and music), `stable-audio.md` (Stable Audio), `procedural-sfx.md` (ZzFX / jsfxr). The short version (as of Dec 2026 — verify live): Stable Audio takes a plain English description (genre, instruments, mood, tempo in BPM, structure) plus a duration in seconds, whose field name and limits differ by host (`duration` or `seconds_total`; read the host's schema). ZzFX and jsfxr take no text at all: a ZzFX sound is an array of numbers (volume, randomness, frequency, attack, sustain, release, shape, shapeCurve, slide and so on), a jsfxr sound is a parameter set (waveform, envelope, frequency, slide, filters) saved as JSON or exported as WAV. Design both on their sound designer pages (ZzFX: https://killedbyapixel.github.io/ZzFX/, jsfxr: https://sfxr.me/ — both checked Dec 2026) and paste the result into code or render it to files.

## 1. Choosing a route

| Route | Best for | Cost shape | Watch out |
|---|---|---|---|
| ElevenLabs SFX + Music (default) | Both effects and music from one tool; fast pilots; taste converges in rounds | Credits per second (SFX per requested s, music per delivered s); see `../game-asset-generation/references/providers/elevenlabs.md` | Music is 2–5× the per-second cost of SFX; ~half of music jobs failed (uncharged) in the source project |
| Stable Audio (Stability AI API, or through fal / Replicate) | Music beds, ambiences, longer effects | Per generation: 8 credits ≈ $0.08 per generation on Stability's own API (https://docs.stability.ai/pricing, Dec 2026 — verify live); resellers differ | Runs through the same spend protocol (`game-asset-generation`, adapter `../game-asset-generation/references/providers/fal-and-replicate.md`); check its terms page for commercial use and record them, do not interpret |
| Procedural SFX: ZzFX (MIT) or jsfxr | Retro, arcade, pixel, game jams, tiny bundles | Free; sounds are parameter arrays, a few bytes each | Chip timbre only; the listening-page method still applies (render each parameter set to WAV, show takes A–D). Check jsfxr's license file in its repository before shipping its code (package metadata disagreed when checked) |
| CC0 libraries (e.g. Kenney audio packs, OpenGameArt filtered to CC0, Freesound filtered to CC0) | Placeholders, UI clicks, generic impacts, ambiences | Free | Licenses are per file on mixed sites: record the source URL and license of every file in the plan; CC-BY needs a credit line; avoid NC licenses for anything commercial |
| A composer or sound designer | Signature music, adaptive layers, a unique identity | Fee per minute or per project | Brief them with the audio plan, the taste ledger and the approved anchor references; ask for stems or layers if music must adapt, loop points, and a license in writing |
| Procedural/adaptive music in code (Tone.js or custom) | Music that must react to intensity bar by bar | Development time | Build it only if the user wants adaptive music or generation is ruled out; the source project's procedural engine passed every numeric check and was still replaced within a day once the user heard generated alternatives |

Other music generators exist (several consumer song generators with APIs or exports); their terms for games vary by plan and change often. If the user chooses one, record provider, plan and terms URL with the date per track; do not analyze the terms (studio rule: plans and licenses are the user's call).

## 2. Procedural SFX workflow (retro games)

1. Lock the palette as "chip" in the plan; families and play rates as usual.
2. For each sound, make 4 parameter sets (ZzFX's designer page or jsfxr's presets as starting points), render each to WAV (the libraries can render to a buffer; save through a tiny Node or browser script), name them `<id>-a.wav` … `-d.wav` in `audio/raw/<batch>/`.
3. Same listening page, same choices, same TASTE rules ("too buzzy", "too high" → parameter rules: lower start frequency, softer attack, less noise).
4. Ship either the rendered files (through `audio_export.sh`) or the parameter arrays played live (smallest bundle; still muted under `navigator.webdriver`).

## 3. Library workflow (CC0 / licensed packs)

1. Search per row of the sound list; download candidates into `audio/raw/library/<source>/` with the license next to them (`LICENSE-<file>.txt` or a TSV row: file, source URL, author, license, date).
2. Trim, normalize and audition exactly like generated takes; 4 candidates per sound where possible.
3. Keep the license register in plan §10 (facts only) so `game-release` can build the credits and provenance list.

## 4. Commissioned work

Hand over: `design/audio-plan.md` (cues, sound list with play rates and lengths, loudness targets, formats), `docs/TASTE.md` → Sound, the approved anchor or reference descriptions, the loop and ducking contract. Ask for: WAV masters at 48 kHz, loop points per theme, stems if adaptive, a written license. Run their deliveries through `audio_check.py` and the listening pages like any take.

## 5. Voice lines (optional)

The source project had no voice-over; this route is general practice. Use it when the concept includes voices (a narrative game, a narrator, a radio voice); if it does not, ask ⛔ GATE-SCOPE first.

- **Source of truth:** `design/script/strings.csv` (`game-writing`). Record only lines in state `approved` or `locked` — every later text edit costs a re-record. One audio file per line id: `audio/voice/<lang>/<id>.mp3` (language from `text-rules.json`).
- **Subtitles on by default;** the written line and the spoken line stay identical. Pronunciation of invented names and emphasis live in `design/script/voices.md`.
- **Loudness:** match voice to the SFX level on the listening page and duck music under it like a key moment (`references/web-audio-integration.md`).
- **Options** (as of Dec 2026 — verify license and quality live; record provider, plan, voice and license per line set in plan §10):
  - The user's own recorded voice (or friends'): free; a quiet room and a phone are enough for a pilot; get written consent from every speaker.
  - A free local text-to-speech engine, e.g. Piper (open source, runs offline; voices are downloaded separately and each voice has its own license in its model card — some forbid commercial use or require share-alike). Ask before the download (✅ CHECKPOINT: name, size, license).
  - ElevenLabs text-to-speech (paid): https://elevenlabs.io/docs/capabilities/text-to-speech (checked Dec 2026; commercial use needs a paid plan — verify live). Runs through `game-asset-generation` with ⛔ GATE-SPEND per batch, like any paid take.
- **Method:** same as effects — a pilot of 5–10 lines per speaker in 2–4 voices on one listening page, the user picks the voice, rejections become rules (pace, warmth, accent), then batches by scene.
