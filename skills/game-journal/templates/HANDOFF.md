<!-- HANDOFF block: what a fresh session needs, in about 15 lines.
Write it (1) as a STATUS log entry titled "Handoff — <goal>", and (2) as the first message of the new session.
Fill every line; write "none" rather than deleting a line. Use file paths, not pasted content.
Keep appending decisions made after you wrote it until the new session has started. -->

### <YYYY-MM-DD HH:MM> — Handoff — <goal of the next session> (not deployed)
1. **Read first:** docs/STATUS.md (Now), then docs/DECISIONS.md <D-0xx…D-0yy>, docs/TASTE.md <section>, <other files>.
2. **Goal:** <one sentence: what the next session must finish>.
3. **The user's latest words:** «<verbatim>» (<YYYY-MM-DD HH:MM>)
4. **State:** stage <…>; live build `<fp>` / deploy `<id>` | nothing deployed; source fingerprint now `<fp>` (<how computed>).
5. **In flight:** <nothing half-done | patch `<id>` begun, not saved — files … | release check running until ~HH:MM>
6. **Waiting on the user:** <numbered labels from Now | none>
7. **Do:** <the steps, in order, with the skill to run>
8. **Do not touch:** <paths and why, e.g. game/src/sim/ — a determinism check must still pass>
9. **Decisions the user did not name are ours:** label them as assumptions and ask; never write them as the user's.
10. **Checks before reporting:** <commands, expected results>
11. **Done when:** <testable criteria>
12. **Budget left:** <money per provider; usage share left; max agents>
13. **Gates ahead:** <e.g. GATE-SPEND before the batch; GATE-DEPLOY for any deploy — a yes given to this session does not carry over>
14. **Known failures to avoid:** <one line each, or "see design/art-bible.md › Known failures">
15. **Report back:** verdict first; Checked / Not checked; decided by me; waiting for you — and a STATUS log entry.
