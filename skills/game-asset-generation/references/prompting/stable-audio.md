# Prompt syntax: Stable Audio (Stability AI)

General practice (not from the source project; it used ElevenLabs). An alternative for music and some sound effects, reached through stableaudio.com, the Stability API, fal, Replicate or ComfyUI. Lint family: `stable-audio`. Taste and palette: `design/audio-plan.md` and `docs/TASTE.md` → Sound (`game-audio`). Paths are relative to the skill's base directory.

**Official docs** (verified Dec 2026): Stable Audio 2.5 prompt guide — https://kb.stability.ai/knowledge-base/stable-audio-2.5-prompt-guide; Stable Audio 3.0 prompt guide — https://stability.ai/guides/stable-audio-3-prompt-guide. Check which version the host runs before writing.

## Skeleton of a good prompt

Music, in this order: **genre/style → key instruments → mood → specific details (arrangement, production) → BPM**.

`<genre> instrumental for <use>, <2–4 instruments>, <mood words>, <arrangement or production detail>, <N> BPM`

Sound effects (3.0 guide): describe **source, action and production** — the object or synth, how it is triggered and how long it lasts, mic placement, room and processing — and add the tag `TrackType: SFX`. Optional tags on 3.0: `TrackType: Music | Instrument | SFX`, `Format: Duo`, `Genre: …`.

## Limits (as of Dec 2026 — verify live)

- Length of output: Stable Audio 2.5 up to about three minutes; 3.0 Large up to about six. Set the duration parameter on the host.
- Prompt length: no official limit stated; the linter aims for 8–80 words.
- BPM bands from the 2.5 guide: 60–80 slow; 80–100 relaxed; 100–120 mid; 120–140 upbeat; 140–160 fast.
- 3.0 is built for instrumental work and does not make intelligible vocals.

## What the model ignores or misreads

- Musical key is not covered by the guide; treat it as a hint and check by ear.
- No negative-prompt guidance in the official guides: describe the wanted sound.
- Artist or track names: describe qualities instead (same rule as every audio model in this plugin).

## How references work

- Audio-to-audio and inpainting (2.5) take an approved clip and a prompt; use them to derive variations from an anchor theme, the same way as with ElevenLabs reference audio (`references/audio-runs.md`).
- Loop points and loudness are set in post (`game-audio`).

## Checklist

- [ ] Genre first, instruments, mood, details, BPM (music) or source, action, production and `TrackType: SFX` (effects)
- [ ] Duration set on the host; output measured
- [ ] Inside the locked palette; banned words grepped
- [ ] `prompt_lint.py --family stable-audio` passes

## Example (fictional — never copy into the user's documents)

```example family=stable-audio
A cozy-spooky harbor instrumental for a casual browser game, music box melody, warm analog synth pads, soft upright bass, light brushed percussion, gentle and mysterious with a hopeful lift, intimate close-up recording, 84 BPM
```
