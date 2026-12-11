---
name: game-audio
description: >-
  Use when a browser game needs music or sound effects: "music for my game", "sound effects", "SFX", "make sounds with ElevenLabs", "loop the music", "audio plan", "the music doesn't loop", "sounds are too loud", "no sound on iPhone", «музыка для игры», «звуки», «озвучка», «сделай звуки в ElevenLabs», «зациклить музыку». Plans music cues and SFX families from the concept, story and UI, captures the user's taste before any generation, runs a paid pilot across every family plus one anchor theme, puts takes on loudness-matched listening pages, turns every rejection into prompt rules, batches by family, derives the other themes from the approved anchor, sets beat-matched loop points with correlation-corrected seams, normalizes and exports web formats, and integrates once (unlock on gesture, ducking, volumes, mute under automation). Produces design/audio-plan.md and audio/ (raw/, approved/, review/, loops.json).
metadata:
  version: "0.1.0"
---

# Game audio

Give the game sound the user has chosen by ear: a plan of every cue and effect, the user's taste written down as prompt rules, generated takes judged on listening pages, loops without audible seams, one loudness target, web formats, and one clean integration. Numbers catch defects; only the user's ears approve. Talk to the user in the user's language; write the plan in it too; write prompts for audio models in English.

## Contract

**Requires**
- `design/concept.md` with `GATE-LOCK` in the `Locks` table of `docs/STATUS.md` (genre, mood, target player, device classes and input model, scope, game text language for voice lines).
- `design/story.md` for cue moments (games without a story: the concept is enough). `design/ui-spec.md` or the concept's screen list for UI sounds (missing → UI rows marked tentative).
- `docs/TASTE.md` (Sound section may be empty), `docs/BUDGET.md` (the audio provider account and cap from the `game-studio` kickoff), `docs/DECISIONS.md`.
- Before **full family batches** (sets that ship): `design/engine.md` and `design/asset-plan.md` locked; recommended after `GATE-SLICE`, because mechanics cut after the slice take their sounds with them. The plan, the taste capture, the pilot and the anchor theme may run earlier.
- Before **integration**: the game build in `game/` with the debug contract (`window.__game`), owned by `game-engine` / `game-build`.

**Produces**
- `design/audio-plan.md` (`templates/audio-plan.md`), locked at a `✅ CHECKPOINT` (Locks row `| design/audio-plan.md | vN | checkpoint: audio plan | D-### | locked |`); the anchor theme locked the same way (row `| audio/approved/<anchor file> | v1 | checkpoint: anchor theme | D-### | locked |`).
- `audio/raw/<batch>/` (takes, via `game-asset-generation`), `audio/review/<round>.json|.html` and `<round>-choices.txt`, `audio/approved/`, `audio/loops.json`, exported web files (in the game's asset folder or `audio/export/`).
- Rules in `docs/TASTE.md` → Sound; decisions in `docs/DECISIONS.md`; spend in `docs/BUDGET.md` and `docs/generation-log.jsonl` (through `game-asset-generation`).
- Asks ⛔ GATE-SPEND for every probe and batch, ⛔ GATE-SCOPE for adaptive/layered music or voice lines not in the concept; `✅ CHECKPOINT` lines for the audio plan, adaptive vs fixed, the anchor pick, the derivation method, loop seams by ear and the integration. Deploys go through `game-release` (⛔ GATE-DEPLOY).

If a required file or lock is missing, say which one and offer the earlier skill (`game-idea`, `game-story`, `game-ux-ui`, `game-engine`), or for a small gap ask 1–3 questions and record the answers in DECISIONS. Shared rules live in the studio core — link, do not restate: `../game-studio/references/gates.md`, `../game-studio/references/studio-rules.md`, `../game-studio/references/agents-and-budget.md`, `../game-studio/references/evidence-and-reports.md`, `../game-studio/references/stage-map.md`. Costs, provider setup and run mechanics: the `game-asset-generation` skill.

Resolve this skill's paths from its base directory ("Base directory for this skill", `<skill-base>`). Project paths are relative to the game project root: run commands from there and pass `--root .` (before the subcommand). In the shell, set `S=<skill-base>/scripts` and `G=<skill-base>/../game-asset-generation/scripts` (owned by `game-asset-generation`) before the commands below.

## When to use

- Planning the game's sound, choosing a style, generating effects or music, a listening round, redoing rejected sounds, making a track loop, fixing loudness, picking formats, wiring audio into the game, "no sound on iPhone", "tests play music through my speakers".
- Rhythm and music games: run this skill before `game-engine` (tempo and beat grid are design inputs).

Use another skill instead for: provider setup, prices, the spend protocol, job runs and the generation log → `game-asset-generation`; the asset registry, sprite and manifest code → `game-build`; loading budget and device memory measurement → `game-performance`; browser test runs → `game-testing`; deploys and credits in a release → `game-release`; dialogue and voice-over scripts → `game-writing`.

## Inputs

Read first, in this order:
1. `docs/STATUS.md` → `Now`, `Locks` (Core Lock? engine and asset plan locked? slice played?), waiting items.
2. `docs/TASTE.md` → Sound (both scopes), `docs/BUDGET.md` → audio provider, cap and running totals.
3. `design/concept.md` (mood, references, instruments named there), `design/story.md` (moments), `design/ui-spec.md`, `design/characters/`, `design/items/`, `design/locations/` (who and what makes sound).
4. `design/audio-plan.md` if it exists (resume: which rows are pending, which rounds are open).
5. `docs/generation-log.jsonl` → `python3 $G/gen_log.py --root . list --status started` (audio jobs to fetch, never to re-create).
6. In an existing build: grep the code for the sound-play calls and list every id the game already uses.

Missing: no concept lock → run `game-idea`. Money and accounts were asked once at the kickoff: never ask them again. Only if BUDGET has no audio provider or no cap for it, ask for that one item (offer three amounts, one recommended) and record it in BUDGET and DECISIONS.

## Outputs

| File | Template or tool |
|---|---|
| `design/audio-plan.md` | `templates/audio-plan.md`; guide `references/audio-plan-guide.md` |
| Intake questions (sent to the user) | `templates/intake-questions.md` |
| Job lists `audio/jobs/<batch>.json` | `templates/pilot-jobs.example.json` (format of `$G/elevenlabs_batch.py`) |
| Listening pages `audio/review/<round>.html` | manifest from `templates/listening-round.example.json` → `$S/audio_check.py match` → `$G/review_page.py` |
| `audio/loops.json`, rendered loops | `$S/loop_seam.py`; example `templates/loops.example.json` |
| Exported web files | `$S/audio_export.sh`, checked by `$S/audio_check.py check` |
| Integration record | `templates/integration-checklist.md` in the STATUS entry |

## Procedure

### 1. Draft the audio plan (free)
Fill `design/audio-plan.md` from the concept, story, characters, items, locations and UI (`references/audio-plan-guide.md`). Check it with `python3 <skill-base>/../game-studio/scripts/stage_status.py --root . --file design/audio-plan.md`: `untouched-template` (the scaffold's copy of `templates/audio-plan.md`) — fill it in place; `has-content` — bump its version instead of overwriting. Families depend on the genre: the lists below are a combat game's; a narrative game uses ambience, UI, story stingers and voice lines instead of battle, weapons and waves.
- **Music cues:** title, menu, map, battle variants (by stage or intensity) or chapter themes, boss, victory, defeat, cutscene stingers, finale, ambiences — each with where it plays, mood, relation to the anchor, loop or stinger, target length, ending, variants, priority.
- **SFX by family:** UI · placing/building · weapons/abilities · enemies · waves/alerts · rewards · story stingers · ambience (narrative: UI · ambience · story stingers · puzzle feedback · voice lines) — each with label, in-game moment, play rate (frequent / occasional / key moment), nominal length, pair partner, priority (P1 slice / P2 launch / P3 nice).
- Example (fictional), Fog Watch: `ui.tap` (frequent, trimmed to ~0.08 s), `lantern.place` (occasional, 0.8 s), `fog.dissolve` (frequent in battle), `night.won` (key, 4 s), `music.title` (anchor, loop), `music.night` (derived), `sting.victory`. Never copy example rows into the user's plan.
- Show the count and a rough cost (`references/benchmarks.md`): a minimal casual game often needs 25–40 effects and 3–5 themes; a story game with many families can need over a hundred effects and a dozen themes.

### 2. Capture taste before any generation (free)
Send `templates/intake-questions.md` in the user's language, batched (AskUserQuestion when available): two closed questions with a recommended option — effects feel (juicy arcade / realistic / retro chip), music style (follow the concept / electronic / orchestral; one shared theme or one per area); the tool comes from `docs/BUDGET.md` (ask only what BUDGET lacks) — then short open questions: reference games or tracks and what about them, how rewards should feel, banned instruments and sounds, and (only if relevant) whether battle music must build with the action.
- Record answers verbatim in plan §1 and DECISIONS; fill the palette (plan §2) separately for SFX and music.
- Write every ban and preference into `docs/TASTE.md` → Sound now, scoped `SFX` / `music` / `both` (`references/taste-and-prompts.md`).
- Adaptive music asked for or implied → `✅ CHECKPOINT`: what fixed tracks cannot keep (layers, beat-synced stingers, a guaranteed motif), what layers would cost, mitigations labeled as hypotheses (a filter or volume curve by intensity). Record the choice.

⛔ GATE-SCOPE: layered or adaptive music, or voice lines, when the concept does not include them — the change, its cost (stems or extra mixes, engine work, tests, credits), what it replaces. Voice lines that the concept includes follow the optional route in `references/alternatives.md` §5.

✅ CHECKPOINT: audio plan v1 — the cue list, the SFX list by family with play rates and priorities, the palette per scope and the count with its rough cost. If the user does not write in English, add a short translation of the English prompt words under it (`../game-studio/references/gates.md` §2). On yes: DECISIONS with the user's words and the Locks row (see Contract). Later rounds that add, cut or re-scope rows bump the version (State `re-locked`).

### 3. Probe the provider (through `game-asset-generation`)
Run the `game-asset-generation` skill's day-one probe for the audio provider (ElevenLabs first: `../game-asset-generation/references/providers/elevenlabs.md`): can this key or connector make music as well as effects, set duration, where the file comes from, does any response carry secrets, the real credits per second from the counter (never the estimator). Note capabilities and the measured rates in plan §10 and BUDGET.
⛔ GATE-SPEND: the probe — one short SFX take (and one short music clip if music is planned), the dated rate or "unknown until charged", the balance now.

### 4. Pilot: every family plus the anchor theme
The scripts need `ffmpeg`. If it is missing, run `python3 <skill-base>/../game-studio/scripts/env_check.py --root . --only ffmpeg` and ask before installing (✅ CHECKPOINT: what, about how big, the install command it prints).
- Pick 8–12 sounds covering every family and both frequent and key-moment sounds, 4 takes each, plus the anchor theme (title or main theme) in 4 variants. Example (fictional): `templates/pilot-jobs.example.json`.
- Before writing the prompts, open the prompting guide for the chosen model: `../game-asset-generation/references/prompting/elevenlabs-sfx-music.md` for ElevenLabs; for another route, its guide in `../game-asset-generation/references/prompting/` (Stable Audio, procedural SFX) and `references/alternatives.md`. Then write prompts from the plan and the ledger (`references/taste-and-prompts.md` §4–§7): literal source first for physical events, abstract energy shapes for voice-like props, soft and rounded for frequent sounds, long and rich for key moments, palette words for boss and alarm cues. Grep for banned words.
- Dry run: `python3 $G/elevenlabs_batch.py audio/jobs/sfx-pilot-01.json --root . --dry-run --sfx-rate <measured, or the official 40 before a probe> --music-rate <measured>` (`references/benchmarks.md`).
⛔ GATE-SPEND: options table (SFX pilot; anchor 4 × 60–90 s vs 4 × 30–45 s sketches), credits, ≈ money, listening minutes, balance after, cap, retry policy (uncharged failures re-run inside the cap; rejected takes need a new yes). ≤ 28 takes per launch.
- Run through `game-asset-generation` (`$G/elevenlabs_batch.py … --root . --cap <approved>`).
- **Listening page at once** (`references/listening-rounds.md` §3):
  ```bash
  python3 $S/audio_check.py --root . match audio/review/pilot-r1.json -o audio/review/pilot-r1.matched.json --labels
  python3 $G/review_page.py audio/review/pilot-r1.matched.json -o audio/review/pilot-r1.html --open
  ```
  Current sound next to takes A–D, loudness-matched, ×N for frequent sounds, pick / keep current / redo + note, "Copy choices". Never describe sounds instead of showing them; never pick for the user.
- Save the pasted block unchanged as `audio/review/pilot-r1-choices.txt`; picks → `audio/approved/`; verdicts and the user's words into the generation log; the anchor pick → `✅ CHECKPOINT` (with a translation of its prompt for a non-English user, `../game-studio/references/gates.md` §2), then its Locks row (see Contract) + DECISIONS.

### 5. Every rejection becomes prompt words
For each redo or reject, and each comment on a pick: a TASTE line with the user's words → the prompt words that caused it → replacement words → scope (`references/taste-and-prompts.md` §3). Examples from the source project (anonymized): a "thud" prompt gave a dull, unpleasant placement sound; "horn honk" came out like ducks quacking; taiko, gong and brass sounded like an epic-fantasy film score; the user wanted pleasant, bright, synth instead of orchestra. Record acceptance per round in plan §8 — with rules in place it rose from about half to 85–100 % per round.

### 6. Batch the rest by family; redo only rejects
- One batch and one listening page per family (15–25 sounds per page). Apply the ledger to every prompt before each batch.

⛔ GATE-SPEND: per family batch and per redo round — sounds × takes, credits from the measured rate, cap left, retry policy.
- Paired sounds (open/close): second halves only after the first halves are picked, prompts mirrored; the reversed picked half as free take E (`ffmpeg -i open.mp3 -af areverse audio/raw/<batch>/gate.close-e.mp3`).
- Redo rounds regenerate only items marked redo, 4 new takes each, prompts rewritten from the comment, until every row is picked or cut. Relaunching anything beyond an approved batch needs a new yes.

### 7. Key moments long and rich — never shortened
Rewards, supers, wave start/end, victory, level-up: at least the length of the current sound, often 1.5–2× (win ~3.5–4 s, lose ~3 s, super ~2.5–3 s, wave cues ~2–2.5 s), prompted as impact → rising run → big bright chord → long shimmering tail. Extend music ducking to each key sound's full length (plan §7). Frequent sounds go the other way: soft, short, trimmed in post.

### 8. Music: anchor → derived themes → loops (`references/music-and-loops.md`)
⛔ GATE-SPEND: the derived probe (1–2 takes), then each batch of remaining themes — themes × variants × seconds × the measured per-delivered-second rate, cap left.

1. Derived probe: open `../game-asset-generation/references/prompting/elevenlabs-sfx-music.md` (or the chosen model's guide) first; one theme (usually the main battle theme) from the anchor — reference audio if the channel accepts it, otherwise the anchor's prompt or composition plan with the same instruments, tempo family and key. Show it next to the anchor; `✅ CHECKPOINT` "build the rest this way?" — approve by ear.
2. Remaining themes, 2 variants each. Expect about half of music jobs to fail (uncharged) and lengths and "no fade" to be ignored: measure every output (`python3 $S/loop_seam.py --root . analyze …`, `audio_check.py --root . measure`) and label the page; labels never hide a take.
3. After the user picks: loop points per looping theme, then the seam page:
   ```bash
   python3 $S/loop_seam.py --root . find audio/approved/music.title.mp3 --id music.title --loops audio/loops.json
   python3 $S/loop_seam.py --root . render --id music.title --loops audio/loops.json -o audio/approved/music.title.loop.wav
   python3 $S/loop_seam.py --root . seams-manifest audio/loops.json -o audio/review/seams-r1.json
   python3 $G/review_page.py audio/review/seams-r1.json --open
   ```
   ✅ CHECKPOINT: the user listens to every seam. Unheard seams are listed in plan §9 and STATUS "Waiting on the user".

### 9. Loudness and formats (`references/loudness-and-formats.md`)
```bash
sh $S/audio_export.sh --root . --mode music --formats m4a --out game/public/audio/music audio/approved/music.night.mp3
sh $S/audio_export.sh --root . --mode loop --formats m4a,webm --out game/public/audio/music audio/approved/music.title.loop.wav
sh $S/audio_export.sh --root . --mode sfx --mono --short 0.08 --out audio/export/sfx audio/approved/ui.tap.mp3
python3 $S/audio_check.py --root . check game/public/audio/music/*.m4a --profile music
python3 $S/audio_check.py --root . check audio/export/sfx/*.mp3 --profile sfx
```
- One music target (−17.5 LUFS), true peak ≤ −1 dBTP after encoding (`audio_export.sh` normalizes to −1.5 dBTP so the encoder's overshoot stays inside; `audio_check.py` checks −1.0), lead-in trimmed, short SFX cut from the main transient with a fade.
- Formats (as of Dec 2026 — verify live): MP3 or AAC (`.m4a`) as the universal baseline; Opus in WebM only as an optional smaller variant behind a decode-and-fall-back (Safari's Opus support arrived in steps).
- Compute weight and decoded memory (`seconds × rate × channels × 4` bytes); hand device measurement to `game-performance`.

### 10. Integrate once (`references/web-audio-integration.md`, with `game-build`)
When every row and cue is picked or cut: one change, one rollback recipe written first, one self-check, one release check (`templates/integration-checklist.md`). The audio module must:
- unlock on the first gesture — `pointerdown`, `pointerup`, `touchend`, `keydown` — and resume from any state other than `running` (iOS `interrupted`), queueing up to 3 sounds;
- follow the user's decision on the iPhone silent switch (`navigator.audioSession.type = "playback"` plays through it; Safari-only, verify on a real device);
- duck music under key moments for their full length; separate master / music / SFX volumes, persisted, plus mute;
- set master gain 0 when `navigator.webdriver` is true (tests stay silent, code paths stay active);
- compensate stereo SFX through a panner, fall back when a file fails, and expose `window.__game.state().audio`.
Update the credits in the same build that ships the audio. Deploy only through `game-release`.

### 11. Report and hand off
Report verdict first (`../game-studio/references/evidence-and-reports.md`): what was generated and picked (counts per family), acceptance per round, spend vs cap (counter delta), pages built, checks run with results, what was not verified by ear, what waits on the user.

### Genre notes
- **Platformer / runner / arcade:** pilot more frequent sounds (jump, land, coin); test with ×N at the real rate; music loops may be 30–60 s if seams are clean.
- **Puzzle / idle / clicker:** low-fatigue taps and counters with pitch spread; calm, longer music (90–180 s) to hide repetition.
- **Narrative / visual novel:** few SFX, more music and ambience; the anchor method matters most; voice lines follow the optional route in `references/alternatives.md` §5 (`GATE-SCOPE` only if the concept did not include them).
- **Rhythm games:** audio before the engine; measure each track's BPM with `loop_seam.py analyze` and lock it in the plan; steady grids only.
- **Retro / pixel:** procedural chip SFX (ZzFX, jsfxr) may fit better and weigh less (`references/alternatives.md`).
- **3D:** mono sources for positional audio; distance attenuation; stereo only for music and ambience beds.

## Rules that prevent expensive mistakes

1. **Numbers catch defects; only the user's ears approve.** Why: a full procedural set of effects and themes passed every check (levels, clipping, phone bands, seams, a long self-test), nobody listened for weeks, and all of it was replaced within a day once the user heard alternatives. How: a listening page in the first audio session; "not verified by ear" list until the user listens.
2. **Taste before tokens, pilot before the list.** Why: a pilot of about ten sounds (a few cents) revealed the taste that blind generation of the full list would have multiplied into rejections. How: intake questions, then 8–12 sounds across every family plus the anchor, then rules, then batches.
3. **Every rejection becomes banned and preferred prompt words.** Why: once rules existed, acceptance rose from about half to 85–100 % per round; "thud", "horn honk", taiko/gong/brass each caused a rejection. How: TASTE line per redo with cause words and replacement words, grep before every batch.
4. **Loudness-match every comparison.** Why: generated music arrived 3–6 LU louder than the game's themes; listeners pick the louder take. How: `audio_check.py match` before every page; one music target in game.
5. **Literal for physical events, abstract for voice-like props.** Why: "sparkly pops" did not read as a drone or an explosion; "megaphone, horn honk" sounded like ducks. How: `<literal source and action>, <stylization>, <energy shape>, <length>`; flag any take that sounds like a voice or animal.
6. **Frequent sounds soft; key moments long.** Why: spark/glassy/laser transients were "too hissy" and "too harsh" at high rates; six key sounds set to nominal length were rejected and all accepted at 1.5–2× (win 4 s instead of 2, super 3 s instead of 1.6). How: play-rate column first; never shorten a key moment; extend ducking.
7. **Lock the palette, and keep SFX taste apart from music taste.** Why: models default to trailer orchestra for "epic"; the same user rejected orchestral boss effects but chose strings and drums for music. How: palette per scope in the plan; cross-scope rules marked "agent's extrapolation" until confirmed.
8. **Anchor theme first, then derive; do not promise a leitmotif.** Why: approving the anchor first halved listening time; a derived probe came back as the reference a semitone up at half tempo, and boss/defeat themes lost the melody. How: anchor 4 variants → one derived probe approved by ear → the rest, 2 variants each.
9. **Measure every music output; set loop points per track.** Why: requested length was ignored more than half the time and "no fade" in most endings; music is billed on delivered length. How: `loop_seam.py analyze` + labels; loop points only after the pick.
10. **Correlation-corrected seams, then the user's ears.** Why: equal-power crossfades of similar copies bulge, of opposite-phase copies dip: seams went from +2.5/−8.3 dB to about ±0.3 dB once corrected — and still waited for the user's ears. How: `loop_seam.py find` + `render` + seam page.
11. **Spend from measured rates under a cap, never relaunch without a yes.** Why: the estimator was off 1.6× (SFX) and 8 % (music); music cost 2–5× SFX per second and a full soundtrack could exceed a monthly allowance; a batch of rejected takes relaunched without asking was recorded as a mistake. How: `game-asset-generation`'s spend protocol; options table; counter delta per batch. Plans and tiers are the user's call — one line of fact if one blocks.
12. **Integrate once.** Why: each integration touched the engine, the build and the asset contract; on a project with an hours-long release check two integrations meant two checks. How: staging in `audio/approved/` until every row is decided; one patch, one rollback, one check.
13. **The game mutes itself under automation.** Why: test browsers played the game through the speakers during the user's video call. How: master gain 0 when `navigator.webdriver` is true; Chromium `--mute-audio`; tests read audio state.
14. **Unlock on finger-up and queue the first sounds.** Why: unlocking only on `pointerdown` lost the first sound in WebKit and could leave an iPhone silent. How: listeners for `pointerup`/`touchend`/`keydown` too, resume from `interrupted`, queue ≤ 3 sounds; test on a real iPhone.

## Failure modes → do this instead

"Rule N" in this table means this skill's rule N above, not a studio rule.

| Symptom | Instead |
|---|---|
| Weeks of synthesized audio, nobody has listened | Listening page in the first audio session; ears approve (rule 1) |
| 100+ sounds generated, many rejected | Pilot of 8–12 across families, rules, then batches |
| The user picks the loudest take, regrets it | `audio_check.py match` before every page |
| Choices lost or misread from chat | "Copy choices"; save the pasted block unchanged |
| "Dull and unpleasant" placement | Ban "thud"; crisp, bright click-clack with shimmer |
| Ability "sounds like ducks" | No horns/honks/voices; abstract energy gesture |
| Boss "sounds like a film score" | Palette words for boss and alarm cues |
| "Too hissy" / "too harsh" basic attacks | Soft attack, rounded, warm, no noise; check share above 6 kHz |
| Win or level-up "worse than the old one" | Key moment ≥ current length, long tail; extend ducking |
| Close sound doesn't match open | Generate it after open is picked, mirrored prompt |
| Music lengths and endings random | Measure every output; loop points after the pick |
| Loop pulses or clicks every cycle | `loop_seam.py find/render`; user hears the seam page |
| Loop drifts after encoding | `audio_export.sh --mode loop` reports the offset; verify in Chrome, Safari and a real iPhone |
| Battle music no longer builds up | Ask before replacing adaptive music; layers need `GATE-SCOPE` |
| Tiny UI sound needs +16 dB | Cut from the main transient (`--short`), not from the file start |
| First tap silent on iPhone | Unlock on pointerup/touchend; queue sounds; silent-switch decision |
| Test browsers play music aloud | Master gain 0 under `navigator.webdriver`; `--mute-audio` |
| Positional SFX jump in loudness | Mono export or pan-dependent gain |
| Page killed on phones | Decode only the playing theme; measure on the device |
| Two integrations, two long checks | One integration after every row is decided |
| Budget off, partial batch at the monthly cap | Measured rates, counter delta, check plan behavior before launch (`game-asset-generation`) |
| A long memo about the provider's plan | One line of fact; the user decides |
| Credits name a tool not yet in the build | Change credits in the build that ships the audio |

## Definition of done

- [ ] `design/audio-plan.md` locked at its `✅ CHECKPOINT` (Locks row `checkpoint: audio plan`, State `locked`): intake answers verbatim, palette per scope, every cue and every sound with family, play rate, length, pair, priority; adaptive-music decision recorded.
- [ ] `docs/TASTE.md` → Sound updated after every round; acceptance per round in the plan.
- [ ] Every probe and batch had a ⛔ GATE-SPEND yes with an amount; spend reconciled by counter delta; no relaunch beyond an approved batch without a recorded yes.
- [ ] Every sound and theme has the user's pick (or cut) in a saved choices file — none chosen by the agent.
- [ ] Short sounds cut from the transient with a fade; key moments at least their previous length; ducking covers them.
- [ ] Music: lead-in trimmed, one loudness target, true peak ≤ −1 dBTP after encoding; `audio_check.py check` passed for every exported file.
- [ ] Loop points for every looping theme with seams within ±0.3 dB; every seam heard by the user or listed as unheard.
- [ ] Formats chosen with a fallback; weight and decoded memory computed (device measurement handed to `game-performance` or marked unmeasured).
- [ ] Integrated in one change with a rollback recipe: unlock on finger-up, silent-switch decision, ducking, volumes, mute under `navigator.webdriver`, fallback, audio stats; credits match the build.
- [ ] No keys, signed URLs or login links in any file, log or message.

## Handoff

- **STATUS:** log entry per round and for the integration (what was generated, picked, spent vs cap, pages, checks, not verified by ear, rollback); `Locks` rows for `design/audio-plan.md` (`checkpoint: audio plan`) and the anchor theme (`checkpoint: anchor theme`), State `locked`; waiting items (picks, seams).
- **DECISIONS:** intake answers, palette, adaptive vs fixed, anchor pick, derivation method, silent-switch behavior, a cap only if one was missing — with the user's words.
- **TASTE:** Sound rules scoped SFX / music / both, with the user's words and cause → replacement words.
- **GLOSSARY:** names of sounds or themes that appear in the game (settings labels, credits).
- **Next:** `game-build` wires the manifest and sprite; `game-testing` checks audio state under automation; `game-performance` measures weight and decoded memory on devices; `game-release` ships it with credits and the provenance register.

## References

- `references/audio-plan-guide.md` — building the plan: cue catalog, SFX families, play rates and lengths, pairs, priorities, adaptive vs fixed, genre notes.
- `references/taste-and-prompts.md` — intake, SFX vs music taste, rejection → rule table, starter banned/preferred words, literal vs abstract, palette lock, applying the ledger.
- `references/listening-rounds.md` — pilot composition, building pages, reading choices, family batches, pairs, redo rounds, seam pages.
- `references/music-and-loops.md` — anchor and derived themes, measuring outputs, loop points and the corrected crossfade, encoded offsets, motif, theme switches.
- `references/loudness-and-formats.md` — targets, checks, export commands, web formats (dated), sprites and decoder offset, decoded memory, weight.
- `references/web-audio-integration.md` — unlock, silent switch, mute under automation, volumes and ducking, fallback and stats, a reference module, panner compensation, libraries, one integration, credits.
- `references/alternatives.md` — Stable Audio, procedural chip SFX, CC0 libraries, composers, the optional voice-lines route; license register. Prompt syntax per model: `../game-asset-generation/references/prompting/` (open before writing any prompt).
- `references/benchmarks.md` — anonymized costs, acceptance, failures, sizes and memory; the estimate for the fictional Fog Watch example.
- `templates/` — `audio-plan.md`, `intake-questions.md`, `pilot-jobs.example.json`, `listening-round.example.json`, `loops.example.json`, `integration-checklist.md`.
- `scripts/` — `audio_check.py` (measure, check, match), `loop_seam.py` (analyze, find, render, offset, seams-manifest), `audio_export.sh` (trim, normalize, encode); each has `--help` and a header with usage, inputs, outputs and exit codes.
