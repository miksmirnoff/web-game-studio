# Audio plan — <Game title>

> Written by the `game-audio` skill into `design/audio-plan.md`. The single source of audio direction: what plays where, how it should feel, what it may not sound like, how loud, in which format, and what the user has approved. Written in the user's language; prompt text for audio models stays in English. Version it ("Audio plan v1"); the lock is a `✅ CHECKPOINT`, recorded in `docs/STATUS.md` → `Locks` as `| design/audio-plan.md | v1 | checkpoint: audio plan | D-### | locked |`.

Status: draft | v<N> locked (D-<id>)
Sources read: `design/concept.md` v<N>, `design/story.md` v<N>, `design/ui-spec.md` v<N> (or: screen list from the concept, tentative)

## 1. Intake answers (verbatim, the user's language)

| Question | The user's answer | Decision id |
|---|---|---|
| How should the effects feel? (juicy arcade — recommended / realistic / retro chip / other) | «…» | D-… |
| Music: follow the concept's mood and instruments (recommended) / electronic / orchestral / other? One theme per area or one shared theme? | «…» | D-… |
| Which audio tool may we use (can it make music as well as effects?) and the spending cap | «…» | D-… |
| Reference games or tracks, and what about them (energy, instruments, mood) | «…» | — |
| How should rewards feel? | «…» | — |
| Sounds or instruments you never want | «…» | — |
| Should in-level music (battle, chase, puzzle) build up with the action (needs layers/stems), or the best-sounding fixed tracks? (only if relevant) | «…» | D-… |

## 2. Sonic palette

| | SFX | Music |
|---|---|---|
| Palette (electronic / chip / orchestral / hybrid / acoustic) | <…> | <…> |
| Signature instruments and timbres (allowed) | <…> | <…> |
| Forbidden instruments, sounds and words | <…> | <…> |
| Energy words (3–5) | <…> | <…> |
| Reward feel | <…> | — |

Taste rules live in `docs/TASTE.md` → Sound, scoped "SFX", "music" or "both". Rules the agent carried from one scope to the other are marked "agent's extrapolation" until the user confirms them.

Example (fictional, Fog Watch — never copy into the plan): SFX — warm synth and soft bells, brass lantern clicks, airy mist; forbidden: thud, horn, honk, buzzers, voice-like sounds, spark/crackle on frequent sounds. Music — warm analog pads, music box, soft upright bass, brushed percussion; forbidden: trailer orchestra, taiko, brass swells.

## 3. Music cues

Families depend on the genre: for a narrative game use ambience, UI, story stingers and voice lines instead of battle, weapons and waves. The rows in §3 and §4 are the fictional Fog Watch example (a tower defense): replace them, never copy them.

Anchor theme: `<id>` (approved take: `audio/approved/<file>`, D-…). Shared motif: <describe: 4–8 bars, key, contour> — generated tracks do not keep a motif on their own; check by ear.

| id | Plays where | Mood and energy | Relation to the anchor | Loop / stinger | Target length | Ending | Variants | Priority | Status |
|---|---|---|---|---|---|---|---|---|---|
| music.title | title and menu | cozy-spooky, gentle, curious | is the anchor | loop | 60–90 s | loop on downbeat | 4 | P1 | pending |
| music.night | battle, nights 1–3 | steady pulse, alert, not tense | derived from anchor, same instruments, +tempo | loop | 60–90 s | loop | 2 | P1 | pending |
| music.night.late | battle, nights 4–6 | denser, darker | derived, minor | loop | 60–90 s | loop | 2 | P2 | pending |
| sting.victory | night won | warm, triumphant, bright | anchor motif quoted, major | stinger | 4–6 s | ring out | 2 | P1 | pending |
| sting.defeat | night lost | soft, sad, not punishing | anchor motif slow, minor | stinger | 3–4 s | ring out | 2 | P2 | pending |

## 4. Sound list (SFX)

Families (combat games): UI · placing/building · weapons/abilities · enemies · waves/alerts · rewards · story stingers · ambience. Narrative: UI · ambience · story stingers · puzzle feedback · voice lines (`references/alternatives.md` §5). Play rate: **frequent** (more than once every few seconds) · **occasional** · **key moment**. Priority: **P1** slice · **P2** launch · **P3** nice to have.

| id | Label | In-game moment | Family | Play rate | Nominal s | Requested s | Pair of | Current file | Prompt (English) | Takes | Priority | Status | Picked |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ui.tap | Button tap | every button press | UI | frequent | 0.08 | 0.5 (trim) | — | — | A tiny warm rounded click with a soft attack, gentle and bright, no noise. | 4 | P1 | pending | — |
| lantern.place | Place lantern tower | placing a tower | placing | occasional | 0.8 | 0.8 | — | — | A brass lantern set down on a stone ledge, crisp bright metallic click-clack, then a light warm shimmer as the flame catches, short soft tail. | 4 | P1 | pending | — |
| night.won | Night won | end of a won night | rewards | key moment | 4 | 4 | — | — | A rising sparkly arpeggio on bells and warm synth pads into a big bright major chord with a long shimmering tail. | 4 | P1 | pending | — |
| gate.open / gate.close | Harbor gate | story door | story | occasional | 1.2 | 1.2 | gate.close ↔ gate.open | — | (close: after open is picked, mirror its prompt) | 4 | P2 | pending | — |

Status values: pending · in pilot · picked <take> · redo (note) · cut. Every row needs family, play rate, nominal length and pair partner before it is generated.

## 5. Loudness, format and mix targets

| Item | Target | Check |
|---|---|---|
| Music integrated loudness | −17.5 LUFS ±1.5 (one target for all themes) | `scripts/audio_check.py check --profile music` |
| Music and SFX true peak | ≤ −1.0 dBTP after encoding | `audio_check.py` |
| Leading silence | music ≤ 0.05 s, loops ≤ 0.01 s, SFX ≤ 0.02 s | `audio_check.py` |
| SFX normalization | −18 LUFS before mixing; relative gains per family set in the engine manifest | `scripts/audio_export.sh --mode sfx` |
| Short SFX (< 0.4 s) | generated at 0.5 s, cut from the main transient to <n> s with a 10–30 ms fade | `audio_export.sh --short` |
| Formats | <MP3 or AAC baseline; Opus/WebM as optional smaller variant with fallback> | `audio_export.sh --formats` |
| Loop seams | within ±0.3 dB of straight playback, and heard by the user | `scripts/loop_seam.py` |
| Decoded memory, peak during a theme switch | <MB>, measured on <device> / not measured | `references/loudness-and-formats.md` §6 |

## 6. Adaptive music decision

Decision: fixed tracks | layered/stems | procedural (D-…). What a fixed stereo track cannot keep: intensity layers, beat-synced stingers, layer entries on bar lines, a guaranteed shared motif. Mitigations (hypotheses, untested): filter or volume curve by intensity; two mixes per theme. Size per track: ~1.4 MB per 88 s at AAC 128 kbit/s.

## 7. Integration contract (filled before the one integration change)

- Unlock: resume the AudioContext on pointerdown, pointerup, touchend and keydown; from any state other than `running` (including iOS `interrupted`); queue up to 3 sounds until resume resolves.
- Silent switch on iPhone: <navigator.audioSession.type = "playback" | respect the switch> (D-…), tested on a real iPhone: yes / no.
- Mute under automation: master gain 0 when `navigator.webdriver` is true.
- Volume settings: master, music, SFX; persisted; defaults <…>.
- Ducking: music −<n> dB under key moments, for the key sound's full length plus <n> ms release.
- Delivery: SFX sprite with marker click / separate files; themes one file each; manifest generated by script (owner: `game-build`).
- Fallback when a file fails: <synthesized | silence>.
- Debug stats in `window.__game.state().audio`: state, muted, theme, played, dropped, source (file / synth / none).

## 8. Rounds and approvals

| Round | Page | Items × takes | Credits (counter delta) | Accepted | Rejected → TASTE rules | Choices file |
|---|---|---|---|---|---|---|
| sfx-pilot | `audio/review/sfx-pilot.html` | 10 × 4 | <…> | <a>/<n> | <list> | `audio/review/sfx-pilot-choices.txt` |

Acceptance per round (convergence): <a/n → a/n → …>

## 9. Not verified by ear

<!-- Everything that passed the numbers but the user has not yet heard: seams, sounds in the game mix, first tap on an iPhone. Remove a line only when the user has listened. -->
- <…>

## 10. Known failures (pipeline, not taste)

<!-- Provider behavior seen in this project: failed music generations, ignored lengths, queue rejections, encoder offsets. Taste goes to docs/TASTE.md. -->
- <…>
