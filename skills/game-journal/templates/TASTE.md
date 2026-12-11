# TASTE — <Game title>

> The taste ledger. Every reaction of the user to a result — rejected or approved — becomes a rule here, with the user's own words. Read the relevant section BEFORE every generation, rewrite, UI change or sound batch, and apply it to prompts, copy and UI. A rule written once is never re-litigated: if the user changes their mind, edit the rule and note the new words. Rules are about preference; pipeline failures (refusals, drift, broken downloads) are not taste — they go to the "Known failures" section of the owning design doc (art bible, audio plan, engine).

<!-- Entry format:
- Rejected <what, file or job id> — «<the user's words>» → Rule: prefer <…> / never <…> (applies to: prompts | copy | UI | code)
- Approved <what, file or job id> — «<the user's words>» → Rule: keep <…> (applies to: …)
Preferred and banned words for prompts and copy go into the rule itself, quoted.
The "e.g." lines below are fictional examples (Fog Watch); never copy them into the project.
-->

## Art
- none yet
<!-- e.g. - Rejected art/characters/maren/raw/sheet-v2-a.png — «too cute, she looks twelve» → Rule: prefer "weathered, late thirties, practical rain coat"; never "chibi", "big eyes" (applies to: prompts) -->

## Sound
- none yet
<!-- e.g. - Rejected audio/review/fog-hit-b.wav — «too harsh, like a buzzer» → Rule: prefer soft, rounded, airy hits; never buzzers, sirens, harsh square-wave tones (applies to: prompts) -->

## Text
- none yet
<!-- e.g. - Approved design/script/night1.md, Pip's line 3 — «yes, dry and short, more like that» → Rule: keep Pip's lines under two short sentences, deadpan (applies to: copy) -->

## UI
- none yet
<!-- e.g. - Rejected thin outlines on cards — «looks like a wireframe» → Rule: never 1 px outlines or hover frames on cards; separate by fill and shadow (applies to: UI, code) -->

## Game feel
- none yet
<!-- e.g. - Rejected night 2 pacing — «nothing happens for a minute» → Rule: first enemy within 10 seconds of a night starting (applies to: code, balance) -->

## Settled — do not raise again
<!-- Concerns the agent raised once that the user decided against. Implement as decided; never bring them back. -->
- none yet
<!-- e.g. - The title screen line «The fog remembers» stays, although the agent found it vague — «keep it, I like it» (D-019) -->
