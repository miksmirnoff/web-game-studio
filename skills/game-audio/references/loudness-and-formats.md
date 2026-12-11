# Loudness, checks, formats, weight and memory

Open this before post-processing (step 8) and before choosing formats. Commands run from the game project root; `S` is this skill's `scripts/` folder.

## 1. Targets

| What | Target | Why |
|---|---|---|
| Music, integrated | one target for every theme: −17.5 LUFS (range −17 to −18), ±1.5 LU | Themes must not jump against each other or against SFX. The source project used −17.5 in game; its procedural themes measured −16.5 to −18.5; generated takes arrived at −10.7 to −19 |
| Comparison pages | matched to whatever is in the game now (about −17.2 LUFS there), or to the current sound per item | Louder takes win A/B listening unfairly |
| True peak after encoding | ≤ −1.0 dBTP (export at −1.5 to leave room for the encoder) | Generated music peaked near 0 dBFS, some takes above |
| Leading silence | music ≤ 0.05 s; rendered loops ≤ 0.01 s; SFX ≤ 0.02 s | Generated music had 0.3–0.8 s of silence at the start; SFX that start late feel laggy |
| SFX | −18 LUFS before mixing, then relative gains per family in the engine manifest (General practice, not from the source project — set the mix by ear) | Short clips measure lower than they sound: compare SFX with SFX, not with music |
| Ends of SFX | the last 1 ms at least 20 dB under the peak | A cut end clicks; trimmed sounds get a 10–30 ms fade |

## 2. Numbers catch defects

```bash
python3 $S/audio_check.py --root . measure audio/approved/*.mp3 --bands      # facts per file
python3 $S/audio_check.py --root . check  game/public/audio/music/*.m4a --profile music
python3 $S/audio_check.py --root . check  game/public/audio/music/*.loop.m4a --profile loop
python3 $S/audio_check.py --root . check  audio/export/sfx/*.mp3 --profile sfx --max-dur 4.5
```
`measure` reports duration, channels, rate, codec, bitrate, integrated LUFS, LRA, true peak, sample peak, clipped samples, DC offset, lead and trail silence, main transient, tail levels, ending (music-length sounds only), and with `--bands` the energy share above 300 Hz and above 6 kHz.

- **Phone speakers** reproduce little below ~300 Hz: an important sound with almost no energy above 300 Hz disappears on a phone (`share_above_300hz` near 0).
- **Fatigue:** frequent sounds with a high share above 6 kHz tend to read as hissy; compare against the current sound before showing.
- Start detection uses −60 dBFS in 1 ms windows; a −45 dB threshold found the wrong start in the source project (1.13 s instead of 0.50 s).
- Clips shorter than the loudness window are padded with silence before measuring (a 50 ms clip measured "nan" otherwise).

Passing checks is not approval. A procedural engine in the source project passed every check — levels, clipping, bands audible on phone speakers, harmony, seams, a long self-test — and its own documentation said what it could not tell: whether the music was good. After weeks of "levels measured, nobody listened", all of it was replaced in one day once the user heard alternatives. Keep a "not verified by ear" list (plan §9) until the user has listened.

## 3. Export

```bash
# music: trim lead-in, two-pass loudnorm to -17.5 LUFS / -1.5 dBTP, encode
sh $S/audio_export.sh --root . --mode music --formats m4a --out game/public/audio/music audio/approved/music.night.mp3
# loops rendered by loop_seam.py: no trim, linear gain only, encoded loop offset reported
sh $S/audio_export.sh --root . --mode loop --formats m4a,webm --out game/public/audio/music audio/approved/music.title.loop.wav
# sfx: trim lead-in, linear gain to -18 LUFS limited by the peak ceiling, mono
sh $S/audio_export.sh --root . --mode sfx --mono --out audio/export/sfx audio/approved/lantern.place.mp3
# very short frequent sounds: cut 0.08 s from the main transient with a 15 ms fade
sh $S/audio_export.sh --root . --mode sfx --mono --short 0.08 --out audio/export/sfx audio/approved/ui.tap.mp3
```

- Music uses ffmpeg's two-pass `loudnorm` in linear mode. If the target needs more gain than the true-peak ceiling allows, `loudnorm` falls back to dynamic mode (light compression) and the script says so: listen, or lower `--lufs`.
- Loops and SFX get plain linear gain: dynamic processing would change a seam or soften transients.
- Very short sounds: the SFX model's minimum is 0.5 s. Request 0.5 s, then cut from the main transient (first sample within 20 dB of the peak), not from the file start: the first trims in the source project kept a quiet lead-in and needed +16–18 dB of gain. Seven of the most frequent sounds ended at 0.06–0.3 s.
- Mono for SFX halves the size and avoids the stereo-panner level jump (`references/web-audio-integration.md` §7); keep stereo where the width matters (ambience, big rewards).
- Content-hashed names, the SFX sprite and the manifest are produced by the build (`game-build`, `../game-build/scripts/asset_manifest.py`).

## 4. Formats for the web (as of Dec 2026 — verify live)

General practice, researched for this plugin (not from the source project):

| Format | Support | Use |
|---|---|---|
| MP3 | Every current browser, `<audio>` and `decodeAudioData` | Universal baseline; ~128 kbit/s stereo music, 96 mono SFX |
| AAC in MP4 (`.m4a`) | Every current browser | Universal baseline; slightly better quality per bit than MP3; the source project shipped AAC 128 kbit/s music (~1.4 MB per 88 s) and an MP3 SFX sprite |
| Opus in WebM (`.webm`) | Chrome, Edge, Firefox; Safari's support arrived in steps (`<audio>` first, `decodeAudioData` later and inconsistent across versions; reports say consistent from Safari 17.4; caniuse lists full iOS support from 18.4) | Optional smaller variant (~96 kbit/s stereo) behind feature detection with an MP3/AAC fallback |
| Ogg Vorbis/Opus | Not dependable in Safari | Avoid as the only format |
| WAV | Universal, large | Working files only |

Verify before relying on Opus: caniuse.com/opus and the WebKit bug tracker; test `decodeAudioData` on the oldest iPhone the game targets. `canPlayType` answers for the `<audio>` element, not for `decodeAudioData` (one Safari version said yes to WebM Opus and then failed to decode it), so always keep the try-and-fall-back:

```js
async function loadAudio(ctx, base) {           // base without extension
  const opus = document.createElement('audio').canPlayType('audio/webm; codecs="opus"') !== '';
  const tries = opus ? ['.webm', '.m4a'] : ['.m4a'];
  for (const ext of tries) {
    try { return await ctx.decodeAudioData(await (await fetch(base + ext)).arrayBuffer()); } catch (e) {}
  }
  return null;                                   // caller uses the fallback (synth or silence)
}
```

## 5. Sprites and the decoder offset

Many short SFX as separate files cost requests and decode time. The source project packed every effect (about two minutes of audio) into one MP3 sprite of a few MB, downloaded in idle time after page open and decoded before the first gesture. MP3 decoders add a variable priming delay that shifts every offset in a sprite. Fix: insert a short marker click at a known time (0.05 s); after decoding, search the first 0.15 s for it and shift all offsets by the difference. The sprite builder belongs to the build (`game-build`); this skill hands over the exported files and the plan's per-sound options (max voices, minimum gap, pitch spread, takes for random choice).

## 6. Decoded memory

Decoded Web Audio buffers are 32-bit float PCM at the context's rate:

`bytes = seconds × sampleRate × channels × 4` → stereo 48 kHz ≈ 23 MB per minute; an 88 s theme ≈ 32 MB.

In the source project decoded file audio took tens of MB, about 40 % more during a theme switch, and roughly double what synthesis had used; the iPhone figure was never measured. Mobile Safari kills pages that hold too much. Rules: keep only the playing theme decoded (plus the outgoing one during a crossfade), prefetch the next themes' bytes without `decodeAudioData`, release buffers after use, measure on the weakest target device or record "not measured on <device>" in plan §5 and hand it to `game-performance`.

## 7. Weight

Report the added download weight when audio ships: music ~1.4–1.5 MB per theme at AAC 128 kbit/s, SFX sprite a few MB. Show it at `GATE-DEPLOY` through `game-release`; `game-performance` owns the loading budget.
