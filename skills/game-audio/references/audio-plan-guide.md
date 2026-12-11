# Building the audio plan

Open this at step 1 of the procedure. Output: `design/audio-plan.md` from `templates/audio-plan.md`. The plan is the brief for every generation, every listening round and the integration. Paths are relative to the skill's base directory; project paths are relative to the game project root.

## 1. Where the rows come from

| Source | What it gives the plan |
|---|---|
| `design/concept.md` | Genre, mood, target player, setting, session length, any instruments or references named there; the Core Lock (viewports, input model) |
| `design/story.md` | Moments that need a cue: intro, chapter starts, villain entrances, boss, win, loss, finale, cutscene beats and their durations |
| `design/characters/*.md`, `design/items/*.md` | Abilities, towers, weapons and pickups that need their own sound; which sounds belong to which character |
| `design/locations/*.md` | One theme per area (if wanted), ambiences |
| `design/ui-spec.md` (or the screen list in the concept) | Every control that clicks, hovers, ticks or counts, and how often it fires |
| `game/` (if a build exists) | Sounds the code already calls (grep for the play function and list every id); current files to compare against |

If `design/ui-spec.md` does not exist yet, list UI sounds from the concept's screens and mark the rows "tentative"; `game-ux-ui` may add or cut rows later.

## 2. Music cues

Typical cue catalog (keep only what the game uses):

| Cue | Kind | Typical length | Notes |
|---|---|---|---|
| Title / menu | loop | 60–90 s | Usually the anchor theme |
| Map / level select | loop | 60–90 s | Often a calmer variant of the anchor |
| Battle / play, by stage or intensity | loop | 60–120 s each | Variants (early / late / boss) rather than one track forever |
| Boss | loop | 60–90 s | May leave the shared motif behind; say so to the user |
| Victory | stinger | 3–6 s | Motif quoted, major, rings out |
| Defeat | stinger | 3–4 s | Motif slow or minor; soft, not punishing for casual games |
| Cutscene stingers | stinger | 2–8 s | One per story beat that needs weight; few |
| Finale / credits | loop or one-shot | 60–120 s | Motif at full strength |
| Ambience beds | loop | 30–60 s | Wind, harbor, crowd; can replace music in quiet scenes |

For each theme write: where it plays, mood and energy, how the anchor or motif appears (full, quoted, minor/slow, first notes), loop or stinger, target length, ending, variants to generate, priority.

**Adaptive vs fixed.** Generated tracks are monolithic stereo files. If the concept promises music that builds with the action, ask before generating (decision checkpoint): what a fixed track cannot keep (intensity layers, layer entries on bar lines, beat-synced stingers, a guaranteed shared motif), what layered music would cost (stems or several mixes per theme, more engine work, `GATE-SCOPE`), and mitigations that are only hypotheses (a filter or volume curve by intensity; two mixes per theme). In the source project a procedural engine had layers rising wave by wave; the user chose generated fixed tracks knowing that — an informed trade, not a silent loss.

## 3. SFX families

| Family | Example (fictional): Fog Watch | Typical play rate |
|---|---|---|
| UI | tap, hover, open panel, close panel, buy, can't afford, counter tick, text tick | frequent |
| Placing / building | place tower, upgrade, sell, invalid spot | occasional |
| Weapons / abilities | lantern beam shot, gull sonic cry, super ability | frequent (basic) / key (super) |
| Enemies | fog creature spawn, hit, dissolve, boss entrance, boss hit | frequent / key |
| Waves / alerts | night start, wave incoming, life lost, last wave | occasional / key |
| Rewards | coin pickup, night won, level up, unlock | occasional / key |
| Story stingers | harbor gate open/close, lighthouse lights up, villain reveal | occasional / key |
| Ambience | harbor waves, wind, distant bell | loop |

## 4. Play rate decides prompt and length

Classify every sound before writing its prompt. The rules point in opposite directions, so classification comes first.

| Play rate | Definition | Prompt | Length |
|---|---|---|---|
| frequent | fires more than once every few seconds | soft attack, rounded, warm, no noise; no spark, crackle, glassy, laser, zap | generate 0.5 s (model minimum), cut to 0.06–0.3 s from the main transient in post |
| occasional | a few times a minute | literal source first, then stylization | 0.5–1.5 s; concrete actions 0.7–0.8 s so the action reads |
| key moment | rewards, supers, wave start/end, win, lose | impact, rising run, big major chord (rewards), long shimmering tail | at least as long as the current sound, often 1.5–2×; win ~3.5–4 s, lose ~3 s, super ~2.5–3 s, wave cues ~2–2.5 s |

Why: frequent sounds with noisy bright transients were "too hissy" and "too harsh" when fired many times per second; key moments set near nominal length were rejected six times as less rippling, less victorious and less significant than the old ones, and all were accepted once lengthened (win 4 s instead of 2, super 3 s instead of 1.6). Extend music ducking to the new length of every key sound.

## 5. Pairs

Open/close, on/off, equip/unequip, appear/disappear: write both rows, mark `Pair of`, and order the list so the first half is generated and picked first. The second half is generated afterwards with a mirrored prompt ("same soft teal chime as the opening sound, descending, air flowing out"). A reversed copy of the picked half (`ffmpeg -i open.mp3 -af areverse close-e.mp3`) is a free extra take E; in the source project the user picked a generated take, so the reverse is an option, not the answer.

## 6. Priority and scope

- **P1** — sounds the vertical slice needs (one level start to finish): UI basics, the main tower or weapon, the main enemy, one reward, win and lose, the anchor theme and one battle theme.
- **P2** — the rest of the launch content.
- **P3** — nice to have; first to cut.

Every sound must earn its place like every mechanic (studio rule 3): when the user cuts a mechanic, cut its sounds in the plan too. Typical sizes: a story-driven tower defense can need over a hundred effects and a dozen themes; a minimal casual game often needs 25–40 effects and 3–5 themes. Show the user the count and the rough cost before production (`references/benchmarks.md`).

## 7. Genre notes

- **Platformer / runner / arcade:** frequent sounds dominate (jump, land, coin, hit); pilot more frequent sounds than key moments; test with the review page's ×N repeat at the real rate; short music loops (30–60 s) are acceptable if the seam is clean.
- **Puzzle / idle / clicker:** gentle, low-fatigue sounds; the counter tick and the tap may fire hundreds of times per session — soft, rounded, quiet, with pitch spread; music calm and long (90–180 s) to avoid audible repetition.
- **Narrative / visual novel:** few SFX, more music and ambience; the anchor-theme method matters most; text ticks must be very soft or optional. Voice lines are an optional route (`references/alternatives.md` §5): one file per `strings.csv` id, subtitles on by default.
- **Rhythm / music games:** audio comes before the engine (`game-studio` routes `game-audio` first); tempo, beat grid and latency calibration become locked design inputs; generated music needs exact BPM — measure it (`scripts/loop_seam.py analyze`) and prefer tracks with a steady grid.
- **Retro / pixel games:** procedural chip SFX (ZzFX, jsfxr) may beat generated audio on fit and weight (`references/alternatives.md`).
- **3D games:** positional audio (PannerNode with HRTF or equal-power) and distance attenuation; mono sources pan cleanly, stereo sources need care (`references/web-audio-integration.md` §7).
