# DECISIONS — <Game title>

> Numbered, append-only: new decisions go at the bottom with the next free number; numbers are never reused or renumbered. The newest **active** decision beats older documents. Write a decision in the same step it is made. The user's words are copied verbatim, in the language the user used, inside «». An agent proposal is never active: it stays `pending` until the user answers. When a decision is superseded, edit BOTH entries: the old one gets `Status: replaced by D-NNN`, the new one gets `Replaces: D-MMM`. Nothing is deleted.

<!-- Entry format:
### D-NNN — <the decision in one line>
- **Date:** YYYY-MM-DD HH:MM
- **Decided by:** the user | agent proposal — waits for approval
- **Question asked:** «<the closed question, as asked>»
- **The user's words:** «<verbatim answer>»
- **Why:** <the reason, the user's if given>
- **Alternatives considered:** <options not taken, one line each>
- **Applies to:** <document and version, e.g. design/concept.md v3>
- **Affects:** <sections, files, assets that must follow it>
- **Replaces:** <D-MMM | none>
- **Status:** active | pending | replaced by D-NNN
-->

### D-001 — <first decision, e.g. the creator's purpose>
- **Date:** <YYYY-MM-DD HH:MM>
- **Decided by:** the user
- **Question asked:** «<question>»
- **The user's words:** «<verbatim answer>»
- **Why:** <reason>
- **Alternatives considered:** <alternatives>
- **Applies to:** <design/goal.md v1>
- **Affects:** <files>
- **Replaces:** none
- **Status:** active

<!-- Filled example (fictional — Fog Watch; never copy it into the project):
### D-007 — Eight nights
- **Date:** 2026-02-02 10:40
- **Decided by:** the user
- **Question asked:** «How many nights: 6, 8 or 10? I'd take 6, because sessions are 5–10 minutes.»
- **The user's words:** «8, I want a longer arc»
- **Why:** a longer story arc
- **Alternatives considered:** 6 nights (recommended); 10 nights
- **Applies to:** design/concept.md v2
- **Affects:** design/story.md chapter plan, art/locations/harbor-* (night variants)
- **Replaces:** none
- **Status:** replaced by D-012

### D-012 — Six nights, not eight
- **Date:** 2026-02-06 17:15
- **Decided by:** the user
- **Question asked:** «Nights 7 and 8 repeat night 6. Cut them (−2 maps, −14 lines of dialogue) or keep 8?»
- **The user's words:** «cut them, six is enough»
- **Why:** nights 7–8 added length without new mechanics
- **Alternatives considered:** keep 8 and add a new enemy type (+1 week)
- **Applies to:** design/concept.md v3
- **Affects:** design/story.md beats 7–8 (remove), design/script/night7.md, night8.md (dead text), balance targets
- **Replaces:** D-007
- **Status:** active
-->
