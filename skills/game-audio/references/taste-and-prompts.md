# Taste capture and audio prompt rules

Open this before the intake questions (step 2) and before writing any batch of prompts. Prompt syntax per model and the run mechanics live in `game-asset-generation`: `../game-asset-generation/references/prompting/elevenlabs-sfx-music.md` (owned by `game-asset-generation`) — read it before writing prompts; this file holds the taste side.

## 1. Capture taste before the first generation

- Ask the intake questions in `templates/intake-questions.md`, in the user's language, in one batched message. Three closed questions with a recommended option each, then up to four short open questions (references and what about them, reward feel, banned sounds, adaptive music if relevant).
- Record the answers verbatim in `design/audio-plan.md` §1 and as decisions in `docs/DECISIONS.md`.
- Turn every ban and preference into a line in `docs/TASTE.md` → Sound right away, scoped `SFX`, `music` or `both`.
- Do not try to capture taste in words alone. Words set the palette; the pilot listening page is the real elicitation. In the source project three intake answers ("juicy arcade", "as in the concept", "full connector added") set the whole run, and the pilot did the rest.

Reference tracks and games: never put artist, band, track or game names into prompts. Turn what the user likes into qualities: instruments, tempo, key or mode, energy curve, density, room size, attack and tail.

## 2. Keep SFX taste and music taste apart

The same user rejected orchestral boss effects ("this is a fantasy-film score") yet chose music with traditional strings and drums "as in the concept". A rule learned on effects is not automatically a music rule. When the agent carries a rule across, it writes "agent's extrapolation" next to it and confirms with the user at the next round.

## 3. From rejection to rule

After every listening round, for each rejected or redo item, write one TASTE line with: the user's words verbatim → the prompt words that caused it → the replacement words → scope. Then grep every pending prompt for the banned words before the next batch.

Recurring rejections from the source project (paraphrased) and the rules they became — starting defaults for a casual game, to confirm with the user, never to impose:

| What the user said | Prompt words that caused it | Rule |
|---|---|---|
| "Dull and unpleasant" (placement) | "punchy cartoon thud" | Never "thud"; prefer "crisp, bright mechanical click-clack … light sparkling shimmer" |
| "Should bring pleasant emotions" (upgrade) | "servo whir" | Rewards: "rising sparkly arpeggio … warm, bright major chord" |
| "Too harsh" (enemy defeated) | "falling beeps and a dying servo whine" | Defeats: "rounded bubbly poof"; never "dying", "beeps" for defeats |
| "Sounds like ducks quacking" (shout ability) | "megaphone blast, horn honk" | No horns, honks or voice-like props; describe the energy shape: "short punchy sci-fi sound-wave blast, rising synth chirp into a deep bassy pulse" |
| "More synth — this is a fantasy-film score" (boss) | "taiko, gong, brass swell" | Boss and alarm cues inside the locked palette: "dark synthwave boss stinger: deep analog synth bass drop, saw-wave riser" |
| "Too hissy" / "too harsh" (basic attacks) | "electric spark", "glassy laser" | Frequent sounds: "soft attack, rounded, warm, no noise" |
| "Doesn't sound like a drone / an explosion" | "pop-blast with sparkly crackles" | Concrete events literal first: "quadcopter: propellers spin up, the drone takes off"; "dull low boom with debris" |
| "The old one was better: more rippling" / "needs to be longer, more victorious" | lengths near nominal | Key moments at least the current length, often 1.5–2×, long shimmering tail |
| "Must match the chosen open sound" | pair generated independently | Second half after the first is picked, mirrored prompt |

Starter banned list (SFX, casual games): thud, servo whine, dying, beeps (for defeats), horn, honk, megaphone, voice-like sounds; for frequent sounds also spark, crackle, glassy, laser, zap.
Starter preferred words (SFX): crisp, bright, warm, rounded, soft attack, shimmer, sparkle, chime, rising arpeggio, major chord, airy, bubbly.

Convergence once the rules existed: acceptance rose from about half in the pilot to 85–100 % in every later round; "keep current" was never chosen once generated takes were on the page. Track the same numbers per round in the plan (§8) to show the user the taste is converging.

## 4. Literal or abstract — decide per sound

Before writing any prompt, open the chosen model's syntax guide (`../game-asset-generation/references/prompting/elevenlabs-sfx-music.md` for ElevenLabs; the Stable Audio or procedural-SFX guide in the same folder otherwise). This file holds the taste side; the guide holds length limits, structure and what the model ignores.

- **Physical events stay literal:** name the source and the action first, then stylize: `<literal source and action>, <stylization and timbre>, <energy shape>, <length cue>`. Give such sounds 0.7–0.8 s so the action reads.
- **Props that would talk become abstract:** megaphones, horns, sirens, creatures that "shout" — describe the energy gesture (a blast, a chirp rising into a pulse), never the prop. Before showing takes, listen for anything that resembles a voice or an animal and flag it on the page.

## 5. Palette lock

Fix the palette in the plan (§2) before any prompt: electronic / chip / orchestral / hybrid / acoustic, signature instruments, forbidden instruments — separately for SFX and music. Check every boss, alarm and finale prompt against it before launch: models equate "epic" and "boss" with trailer orchestra.

## 6. Music prompts (taste side)

- Genre and palette → instruments (from the plan) → tempo (BPM) and key → mood and energy curve → structure → ending → "Instrumental".
- Per cue, say how the motif appears ("the title motif quoted on music box, slower, minor").
- Ask for a loopable ending ("ends on the downbeat without a fade") but expect it to be ignored about half the time; loop points are set in post.

## 7. Applying the ledger before every batch

1. Re-read the Sound section of `docs/TASTE.md` (both scopes) and the palette in `design/audio-plan.md` §2.
2. Grep the job list for banned words: `grep -niE "thud|honk|horn|servo|dying|spark|crackle|glassy|laser" audio/jobs/<batch>.json` (extend with the project's own list).
3. Check each frequent sound has "soft attack / rounded / no noise", each key moment a length ≥ the current one and a tail, each boss/alarm cue the palette words.
4. Note in the spend request which rules were applied.
