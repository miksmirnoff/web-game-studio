# Prompt syntax: ElevenLabs sound effects and music

Lint families: `elevenlabs-sfx`, `elevenlabs-music`. In the source project acceptance rose from 6 of 11 takes in the pilot to every take in the last redo round once each rejection became a prompt rule. The sonic palette and taste rules for a game come from `design/audio-plan.md` and `docs/TASTE.md` → Sound (`game-audio`). Runs: `references/audio-runs.md`. Paths are relative to the skill's base directory.

**Official docs** (verified Dec 2026): sound effects — https://elevenlabs.io/docs/overview/capabilities/sound-effects; music prompting — https://elevenlabs.io/docs/overview/capabilities/music/best-practices; API — https://elevenlabs.io/docs/api-reference/text-to-sound-effects/convert and https://elevenlabs.io/docs/api-reference/music/compose.

## Sound effects

**Skeleton:** `<literal source and action>, <stylization and timbre>, <energy shape over time>, <length cue>`; set `duration_seconds` explicitly. Audio words help: impact, whoosh, ambience, one-shot, loop, stem, drone, glitch.

- **Concrete things literal first.** A drone launch prompted as "pop-blast with sparkly crackles" was rejected ("doesn't sound like a drone"); "quadcopter: propellers spin up, the drone takes off" was accepted. Give such sounds 0.7–0.8 s so the action reads.
- **Voice-like props abstract.** "Megaphone blast, horn honk" sounded like ducks; "short punchy sci-fi sound-wave blast, rising synth chirp into a deep bassy pulse" was accepted. Flag any take that sounds like a voice or an animal before showing it.
- **Frequent sounds soft.** Anything that plays every few seconds (hover, ticks, basic attacks): "soft attack, rounded, warm". "Electric spark" was "too hissy", "glassy laser" "too harsh".
- **Rewards bright and long.** Key moments (win, super, wave start) at least as long as the current sound, often 1.5–2×: lengthening win to 4 s and super to 3 s turned rejections into picks.
- **Stay in the palette.** Models equate "boss" or "epic" with a trailer orchestra; for an electronic palette, "dark synthwave boss stinger: deep analog synth bass drop, saw-wave riser" was accepted.
- **Pairs mirror the chosen half.** Generate "close" after "open" is picked: "same soft teal chime as the opening sound, descending".
- **One sound per prompt.** The docs accept sequences but recommend generating parts separately and combining them in an editor.

**Limits (as of Dec 2026 — verify live):** prompt ≤ 450 characters (plugin limit, not in the docs; the linter fails above); API `duration_seconds` 0.5–30 (v3: 0.1–30) (shorter sounds: request 0.5 s and trim from the transient in post); `prompt_influence` 0–1, default 0.3 (higher = more literal, less variety: keep the default for pilots, raise it for redo rounds); `loop: true` for ambiences; model `eleven_text_to_sound_v3`, set explicitly (the API still defaults to `eleven_text_to_sound_v2`, retired on 2027-03-01). Cost: official 40 credits per second when duration is set; the source project measured ≈ 3.33 — estimate with 40 until a probe measures the user's rate.

**What the model ignores or misreads:** duration words in the text when `duration_seconds` is unset (it guesses); "epic" and "boss" (orchestra); props that make voices (it voices them).

**Starting banned list** (one project's taste for a casual game — confirm with the user before adopting): thud, servo whine, dying, beeps (for defeats), horn, honk, voice-like sounds; spark, crackle, glassy, laser for frequent sounds.

## Music

**Skeleton:** genre and era → instruments (allowed signature ones from the plan) → tempo (BPM) and key → mood and energy curve → structure in order ("start with…, then bring in…") → loop and ending → "instrumental".

- Unanswered questions (genre, mood, instruments, tempo, era) default to the model's most average choice; the docs say the model holds a stated BPM and key; still check both on the output.
- Anchor theme first (4 variants), then derive the rest from it (reference audio or a shared motif description) after one derived probe the user approves by ear. Say how the motif appears per cue ("the title motif on solo music box, slower, minor").
- Ask for a loopable ending ("ends on the downbeat without a fade") but expect it ignored about half the time; loop points are set in post (`game-audio`).
- With reference audio the requested length was mostly ignored (12 of 20 matched the reference instead): measure every output; music is billed on delivered length.
- `force_instrumental: true` (API) or "instrumental only" (text): music has lyrics by default.
- Do not name artists, bands or tracks; describe the qualities.

**Limits (as of Dec 2026 — verify live):** `music_length_ms` 3,000–600,000; models `music_v2_5` (use this), `music_v2`; `music_v1` is deprecated, removed 2027-01-31 — use music_v2_5; `prompt` and `composition_plan` are exclusive (sections 3–120 s each in a plan). The linter aims for 20–120 words.

## Checklist

- [ ] Duration or length set explicitly (cost predictability)
- [ ] Literal for physical events; abstract for voice-like props
- [ ] Play rate respected (soft for frequent, rich and long for key moments)
- [ ] Inside the locked palette; banned words grepped
- [ ] Music: anchor first; tempo, key, instruments, structure, ending, instrumental
- [ ] `prompt_lint.py --family elevenlabs-sfx|elevenlabs-music` passes (or the job list was checked by `elevenlabs_batch.py --dry-run`)

## Examples (fictional — never copy into the user's documents)

Each block is one job's text; duration and play rate go into the job list, not the prompt.

```example family=elevenlabs-sfx
A lantern set down on a stone ledge, crisp bright metallic click-clack, then a light warm shimmer as the flame catches, short soft tail.
```

```example family=elevenlabs-sfx
A tiny warm rounded blip with a soft attack, gentle and quiet.
```

```example family=elevenlabs-sfx
A rounded bubbly poof of mist dispersing, soft airy whoosh fading upward, pleasant and light.
```

```example family=elevenlabs-sfx
A rising sparkly arpeggio on bells and warm synth pads into a big bright major chord with a long shimmering tail.
```

```example family=elevenlabs-music
Cozy-spooky harbor theme, warm analog synth pads, music box melody, soft upright bass, light brushed percussion, 84 BPM, D minor with a hopeful turn to F major. Start with the music box alone, then bring in the pads and bass; builds slightly in the middle, ends on the downbeat without a fade so it can loop. Instrumental only.
```
