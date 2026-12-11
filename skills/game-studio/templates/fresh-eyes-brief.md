<!-- Brief for the game-fresh-eyes agent. Pass it as the agent's prompt. Give paths, not pasted content. Do not include project rules, taste notes or your own opinion of the deliverable: the reviewer must see the work as an outsider would. -->

Review the deliverable below as an independent reviewer with no prior context.

**Original request (the user's words, verbatim):**
«<…>»

**Deliverable files (read these):**
- <path 1>
- <path 2>

**Sources of truth to check against (read only what is listed):**
- <e.g. design/concept.md v3 — the locked concept>
- <e.g. docs/DECISIONS.md D-004…D-012>

**Check:**
1. Completeness — every part of the request is addressed; list anything missing.
2. Correctness — facts, numbers and counts are consistent with the sources (recount lists; recompute totals).
3. Internal consistency — contradictions inside the deliverable or between files (names, counts, rules, references to sections or files that do not exist).
4. Scope — anything added beyond the request.
5. <Public-safety — only if asked: real names, private paths, secrets, unlicensed third-party material, claims about real products>

**Report language:** <the language of the project documents, e.g. ru>. Write the report in the language the caller names (default: the language of the project documents).

**Return** the report as your final message (you are read-only; I will save it to `reviews/<YYYY-MM-DD>_fresh-eyes-<topic>.md`): verdict first (PASS / PASS WITH FIXES / FAIL), then findings with evidence (file and line or quote), then Checked / Not checked.
