# Procedural sound effects (jsfxr, ZzFX): parameters, not prompts

General practice (not from the source project). For retro, arcade and prototype games, or as free placeholders before a paid audio batch: the sound is synthesized in the browser from a handful of numbers, so there is no prompt, no spend and no download — and no GATE-SPEND. Paths are relative to the skill's base directory.

**Official docs** (verified Dec 2026): jsfxr — https://github.com/chr15m/jsfxr (web designer https://sfxr.me, Unlicense); ZzFX — https://github.com/KilledByAPixel/ZzFX (designer https://killedbyapixel.github.io/ZzFX, MIT).

## How it works

- **jsfxr** (a port of sfxr): start from a preset — `pickupCoin`, `laserShoot`, `explosion`, `powerUp`, `hitHurt`, `jump`, `blipSelect`, `synth`, `tone`, `click`, `random` — then adjust named parameters: `wave_type`, envelope `p_env_attack`, `p_env_sustain`, `p_env_punch`, `p_env_decay`, pitch `p_base_freq`, `p_freq_ramp`, `p_freq_dramp`, vibrato, arpeggio, duty, repeat, phaser and filters (`p_lpf_freq`, `p_hpf_freq`), `sound_vol`. In code: `sfxr.generate("pickupCoin")`, `sfxr.play(sound)`, or `sfxr.toAudio(definition)` from a saved JSON or a short base58 string from sfxr.me.
- **ZzFX** (under 1 KB): one function with about 20 positional parameters, played as `zzfx(...[volume, randomness, frequency, ...])`. Design in the web designer, then paste the generated array into the game's sound table. The micro build's signature lists the defaults; read the repository's README for the order before editing numbers by hand.

## The workflow

1. Write the sound list in `design/audio-plan.md` as usual (`game-audio`): id, event, play rate, family.
2. For each id, pick a preset in the designer, shape it by ear, and **save the parameter set** (jsfxr JSON or base58 string; the ZzFX array) into `audio/procedural/<id>.json` — the parameters are the asset.
3. Build a listening page with every sound playable side by side (`scripts/review_page.py` plays audio files; for procedural sounds export a WAV from the designer for the review, or play them from a small test page), loudness-matched by ear.
4. Record the user's picks and rejections in `docs/TASTE.md` → Sound as rules ("lower pitch for frequent hits", "no square waves on UI"), exactly like generated audio.
5. Log nothing in `docs/generation-log.jsonl` (no job, no spend); list the sounds in the asset manifest as "procedural" so the provenance register shows them as code-made.

## What to watch

- Randomness parameters make each play differ — good for frequent hits, bad for UI confirmations.
- Square and saw waves get harsh fast on phone speakers; check on a real phone.
- Browsers block audio until a user gesture: unlock the audio context on the first tap (`game-audio`).

## Skeleton (what a saved sound looks like)

ZzFX — the parameters by position; a skipped or trailing position keeps its default, so a sound is often a short array. The first nine, in the library's order:

```js
// Example values — design the real sound in the ZzFX designer and paste its array.
zzfx(...[
  0.5,   // volume
  0,     // randomness (0 for UI confirmations: every play identical)
  880,   // frequency in Hz
  0,     // attack (s)
  0.02,  // sustain (s)
  0.08,  // release (s)
  0,     // shape (0 = sine)
  1,     // shapeCurve
  0,     // slide
  // ... the remaining parameters (deltaSlide, pitchJump, noise, bitCrush, delay, decay, tremolo, filter and more)
  // follow in the order the README lists; leave them out to keep the defaults.
]);
```

jsfxr — a named parameter set; start from a preset in sfxr.me, shape it, and save the full JSON the designer exports. The fields a soft UI blip changes from `blipSelect`:

```json
{"_note": "Example values - design the real sound at sfxr.me and save its exported JSON",
 "wave_type": 2, "p_env_attack": 0, "p_env_sustain": 0.05, "p_env_decay": 0.15,
 "p_base_freq": 0.55, "p_lpf_freq": 0.8, "sound_vol": 0.2}
```
(`wave_type` 2 = sine in jsfxr's numbering; values are 0–1 fractions of each slider's range.)

## Example (fictional — never copy into the user's documents)

A soft UI blip saved as `audio/procedural/ui.hover.json`: jsfxr preset `blipSelect`, `wave_type` sine, short decay, a higher `p_lpf_freq` cut to remove harshness, `sound_vol` lowered for a sound that plays often — the JSON above, as the designer exported it.
