# Music: anchor theme, derived themes, loop points and seams

Open this before the first music generation (SKILL step 8) and before computing loops. Run mechanics, prices and the ElevenLabs adapter live in `game-asset-generation` (`../game-asset-generation/references/audio-runs.md`, `../game-asset-generation/references/providers/elevenlabs.md`, owned by `game-asset-generation`); this file covers the musical method and the post-processing. Run commands from the game project root with `--root .`; `S` is this skill's `scripts/` folder (`S=<skill-base>/scripts`).

## 1. Anchor first

1. Open `../game-asset-generation/references/prompting/elevenlabs-sfx-music.md` (or the chosen model's guide), then write the anchor prompt from the plan: palette, instruments, tempo, key, mood curve, structure, loopable ending, instrumental (`references/taste-and-prompts.md` §6).
2. ⛔ GATE-SPEND: 4 variants of the anchor (title or main theme). Show the option table with the measured rate: in the source project 4 × 88 s = 5,280 credits on pay-as-you-go. A cheaper option: 4 × 30–45 s sketches to pick a direction, then one full-length take of the winner.
3. Measure every take (§3), loudness-match, put them on one page; the user picks one. Record the pick at a `✅ CHECKPOINT`: STATUS `Locks` row `| audio/approved/<anchor file> | v1 | checkpoint: anchor theme | D-### | locked |`, DECISIONS with the user's words.

Why: independently prompted tracks drift in instruments and mood; approving the anchor first let the comments flow into all other themes and halved listening time (about half an hour instead of an hour).

## 2. Derive the other themes

Open `../game-asset-generation/references/prompting/elevenlabs-sfx-music.md` (or the chosen model's guide) before writing a music prompt or composition plan.

- **One derived probe first:** one theme (usually the main battle theme) generated from the anchor, shown next to the anchor; ask "build the rest this way?" (decision checkpoint). Approve the method by ear, not by numbers.
- **How to derive, by channel capability (verify live on the day-one probe):**
  - Reference audio input — the anchor file as the reference (one connector channel in the source project accepted it; the reference added nothing to the cost).
  - No reference input (the public music endpoint took a text prompt or a composition plan as of Dec 2026 — verify at elevenlabs.io/docs/api-reference): reuse the anchor's prompt or composition plan — same instruments, tempo family and key — and change only the mood, density and section plan per cue; describe the motif in words in every prompt.
- **Then the remaining themes,** 2 variants each, inside the approved cap.
- Do not promise a leitmotif. With reference audio, one probe came back as the reference raised a semitone at half the expected tempo (correlation 0.90 with the anchor's note profile): the model seems to rework the reference rather than write a new theme (hypothesis). Themes with a different mood (boss, defeat, finale) did not carry the common melody. Say so to the user up front.
- Expect failures: about half of music generations failed server-side in the source project ("unexpected error processing this generation"), uncharged, at every batch size. Run in small groups, re-run confirmed uncharged failures inside the cap.

## 3. Measure every output before the page

Requested length and "no fade-out" were mostly ignored with reference audio: 12 of 20 outputs came out at the reference's 88 s against 65–91 s requested; 7 ended on full sound and 11 faded to silence. Music is billed on delivered length.

```bash
python3 $S/loop_seam.py --root . analyze audio/raw/music-anchor-01/music.title-a.mp3      # BPM, start, end of music, ending
python3 $S/audio_check.py --root . measure audio/raw/music-anchor-01/*.mp3                # LUFS, true peak, lead-in, ending
```
Put the facts on the page as labels (`audio_check.py match --labels`): delivered length, ending (cut / fade), lead-in, LUFS. Labels inform; they never hide a take. Choose loop points only after the user's pick.

## 4. Loop points and the corrected crossfade

Generated tracks are not written as loops: naive loops click, drift off the beat or swell at every jump. Procedure per picked looping theme:

```bash
# from the game project root
python3 $S/loop_seam.py --root . find audio/approved/music.title.mp3 --id music.title --loops audio/loops.json
#   options: --bpm 84 (if known; tempo estimates can be half or double), --beats-per-bar 3 for waltz time,
#   --min-loop 30, --min-start 8 (keep an intro that plays once), --points LS,LE (your own points)
python3 $S/loop_seam.py --root . render --id music.title --loops audio/loops.json -o audio/approved/music.title.loop.wav
python3 $S/loop_seam.py --root . seams-manifest audio/loops.json -o audio/review/seams-r1.json   # then review_page.py
```

What `find` does:
1. Tracks the beat (band onsets, autocorrelation tempo with a joint period/phase refinement — a 0.3 % tempo error drifts a sixth of a beat over 60 beats).
2. Picks a loop start in the first part and a loop end before the fade, a whole number of bars apart, whose preceding two bars sound most alike (band-energy correlation plus a level match).
3. Refines the loop start on the bass (below 150 Hz): ±12 ms, then sub-sample by interpolation.
4. Picks the crossfade length among 0.15 / 0.3 / 0.45 / 0.6 s by the highest correlation between the overlapping copies.
5. Measures the seam: level of the crossfade against straight playback, uncorrected and corrected.

The correction: two copies `a` (before the loop end, fading out) and `b` (before the loop start, fading in) under equal-power gains cos θ and sin θ give power `cos²θ·Pa + sin²θ·Pb + 2·sinθ·cosθ·Cab`, where `Cab` is their cross power (`ρ·√(Pa·Pb)`). Straight playback would have `cos²θ·Pa + sin²θ·Pb`. The script divides by the square root of the ratio, block by block (10 ms, interpolated) — for equal powers this is the classic `1/√(1 + ρ·sin 2θ)`. Identical copies (ρ = 1) otherwise bulge +3 dB in the middle; opposite-phase copies dip deeply (a test with ρ ≈ −0.9 measured −9.6 dB uncorrected, +0.07 dB corrected). In the source project seams measured +2.5 to −8.3 dB uncorrected and about ±0.3 dB corrected across 13 themes.

What `render` writes: the file from `start` (lead-in trimmed) to `loopEnd`, with the corrected crossfade baked into its last `xfade` seconds; the jump `fileLoopEnd → fileLoopStart` then continues exactly where the music was heading. The first pass plays untouched up to `loopEnd − xfade`. Engine side (Web Audio):

```js
const src = ctx.createBufferSource();
src.buffer = buffer;                 // decoded loop file
src.loop = true;
src.loopStart = entry.fileLoopStart; // seconds, from audio/loops.json
src.loopEnd = entry.fileLoopEnd;
src.connect(musicGain);
src.start(0);                        // plays the intro once, then loops loopEnd -> loopStart
```

Exit code 1 from `find` or `render` means no loop was found or the measured seam exceeds 0.5 dB: try `--bpm`, `--beats-per-bar`, a different `--min-loop`, or `--points` from listening.

## 5. Encoded files shift loop points

MP3 and AAC encoders add priming samples; decoders trim them only when the file carries gapless information and the decoder honors it. `audio_export.sh --mode loop` reports the offset of each encoded file against the rendered WAV as ffmpeg decodes it (`loop_seam.py offset`). Browsers may differ: after integration, verify the seam in the game in Chrome and in Safari (WebKit), and on a real iPhone before launch. If an offset appears, shift `fileLoopStart`/`fileLoopEnd` by it in the manifest (the build's manifest script owns that, `game-build`).

## 6. The seam page and "done"

Build the seam page (`references/listening-rounds.md` §6) and ask the user to listen to every seam. "Done" requires each seam heard, or the unheard ones listed in plan §9 and in STATUS "Waiting on the user".

## 7. Motif across cues

One short motif (4–8 bars) reused in transformed versions links story beats and makes a small soundtrack feel authored: full on the title, warm on victory, slow and minor on defeat, first notes as stingers, bent into minor for the villain, full strength in the finale. With generated music, describe the motif and key in every prompt or seed from the anchor, and check by ear — generated tracks do not keep a motif on their own. (This rule comes from a procedural soundtrack; confidence for generated music is medium.)

## 8. Theme switches

Crossfade themes over 0.5–2 s on the music bus. Keep only the playing theme decoded, plus the outgoing one during the crossfade; release the outgoing buffer afterwards (`references/loudness-and-formats.md` §6). Prefetch the next theme's bytes without decoding. In the source project the first battle theme from file arrived 11.4 s after a reload while the title theme kept playing — plan a fallback (keep the current theme, or a synthesized bed) for slow networks.
