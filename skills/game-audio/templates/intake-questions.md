# Audio intake and taste capture — questions to ask before any generation

<!-- Ask in the user's language, in one batched message (AskUserQuestion when available).
     Each closed question has one option marked (Recommended) with a one-line reason.
     Record the answers verbatim in design/audio-plan.md §1 and DECISIONS; turn every
     preference and every ban into a line in docs/TASTE.md → Sound. Words set the palette;
     the pilot listening page sets the details. -->

## Round 1 — two closed questions (always)

1. **How should the sound effects feel?**
   a) Juicy arcade: bright, punchy, rewarding (Recommended for casual and action games — clicks and rewards that feel good on repeat)
   b) Realistic
   c) Retro chip (8/16-bit)
   d) Other: …

2. **Music style?**
   a) Follow the concept's mood and instruments: <name them from design/concept.md> (Recommended — keeps one identity with the art)
   b) Electronic / synth
   c) Orchestral
   d) Other: …
   And: one main theme that the other tracks grow from (Recommended — a recognizable identity, about half the listening time), or a different theme per area?

Tool and money are NOT asked here: the `game-studio` kickoff recorded the audio provider account and its cap in `docs/BUDGET.md`. Read them. Only if BUDGET has no audio provider, or no cap for it, add one question for exactly the missing item (recommend ElevenLabs when the user has nothing: one tool covers effects and music; show the rough numbers from `references/benchmarks.md` — a pilot of ~10 effects costs a few cents, one anchor theme in 4 variants about 5,300 credits on pay-as-you-go). Whether the key can make music as well as effects is answered by the day-one probe, not by the user.

## Round 2 — open taste questions (short; skip what the concept already answers)

3. Two or three games or tracks whose sound you like — and what about them: the energy, the instruments, the mood? (Prompts never name artists or tracks; the agent turns the qualities into words.)
4. How should a reward feel — a coin, a level-up, a won battle? (e.g. "chimes and a rising sparkle", "a short fanfare", "a soft warm glow")
5. Any sounds or instruments you never want to hear? (e.g. buzzers, horns, voices, heavy orchestra, harsh lasers)
6. Only if the game has escalating action: should the battle music build up with the action (needs layered music — more work and money), or are the best-sounding fixed tracks enough?

## During listening rounds (examples)

- For the frequent sounds (taps, hovers, basic attacks): softer and rounder, or crisper?
- Key moments (win, level-up, wave start): longer and more celebratory than now?
- Boss entrance: inside the same palette, or a deliberate contrast?
- Build the other themes from the one you picked, or keep each area different?

## Recording format (docs/TASTE.md → Sound)

```
- Rejected audio/raw/sfx-pilot-01/lantern.place-b.mp3 — «<the user's words>» → Rule: never "thud"; prefer "crisp bright metallic click-clack, light shimmer" (applies to: prompts — SFX)
- Approved audio/raw/music-anchor/music.title-c.mp3 — «<the user's words>» → Rule: keep warm pads + music box + brushed percussion for all themes (applies to: prompts — music)
- Rule (agent's extrapolation, confirm): no brass swells in boss music either, because brass was rejected in SFX (applies to: prompts — music)
```
