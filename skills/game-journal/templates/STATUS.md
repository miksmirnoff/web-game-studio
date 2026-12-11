# STATUS — <Game title>

<!-- Keep these headers and bold labels in English — scripts read them; write everything under them in the user's language (a translation may follow after " — "). Machine-read: ## Now, ## Log, ### Locks, ### Stale, ### Waiting on the user, ### Next, **Updated:**, **Stage:**, **Live build:**, **Release owner:**, **Sources frozen:**, and the Locks header row. -->

> Every session reads this file first. The Now section is always current and is rewritten in place; the Log section is newest first and only grows at the top. Times come from the system clock (`date '+%Y-%m-%d %H:%M'`), local time zone: <e.g. UTC+1>. Refer to log entries by date and title, never by position (positional words break as soon as a new entry is added on top). No secrets here: write where a key lives, never its value.

## Now
<!-- A dashboard, not a diary: keep it under ~40 lines. Replace stale lines; history goes to the Log. -->

- **Updated:** <YYYY-MM-DD HH:MM>
- **Stage:** <skill / step, e.g. game-art-direction — style frames>; next lock: <GATE-… or checkpoint>
- **Live build:** <"nothing deployed yet" | fingerprint `<fp>` · deploy id `<id>` · <URL> · deployed <YYYY-MM-DD HH:MM> · details in docs/RELEASES.md>
- **Release owner:** <the one session allowed to deploy, e.g. "main session">
- **Sources frozen:** <no | yes — release check on `<fp>` running until ~HH:MM; queue edits>

### Locks
| Artifact | Version | Gate | Decision | State |
|---|---|---|---|---|
| design/concept.md | — | GATE-LOCK | — | open |
<!-- Format, every checkpoint name and the six States: <game-studio base>/references/gates.md §2.
Gate: one of the nine gate ids (GATE-LOCK, GATE-SPEND, GATE-STYLE, GATE-SLICE, GATE-SCOPE, GATE-WAVE, GATE-BASELINE, GATE-DEPLOY, GATE-OUTWARD) or "checkpoint: <name>" (lowercase), never "CHECKPOINT".
State: exactly one of open, pending, locked, re-locked, n/a, stale — never "agreed", "approved", "done".
e.g. | design/art-bible.md | v2 | checkpoint: art bible | D-014 | re-locked |
e.g. no story: | design/story.md | — | checkpoint: story frame | D-003 | n/a | -->

### Stale (made under an old lock — redo or re-approve before use)
- none
<!-- e.g. - art/characters/maren/raw/pose-*.png — made under art-bible v1; re-locked as v2 by D-014 -->

### Waiting on the user
1. none
<!-- Example (fictional): 1. **Waves per night** — 8 or 10? Recommendation: 8, because a night then lasts about 4–5 minutes and sessions are 5–10 minutes. Blocks: balance pass. -->

### Next
- <one concrete step and the skill that runs it>

### Working agreement
<!-- The user's standing rules about the process, each with the user's words and its decision id. At most 6 lines. -->
- <e.g. Deploy only on a new yes per build — «ask me before every deploy» (D-002)>

### Sessions and file ownership
<!-- Only when more than one session works on the project. One writer per file set. -->
| Session | Workstream | Writes (owns) | State |
|---|---|---|---|
| <main> | <release, journal> | <docs/STATUS.md, docs/RELEASES.md> | <active> |

### Project map
<!-- Only when the layout differs from the standard tree (docs/, design/, art/, audio/, game/, reviews/). -->
- standard layout
- Plugin scripts run from the plugin, not from the project: `<game-journal base>` below means the game-journal skill's base directory (load the skill to see it).

## Log
<!-- Entry format (the newest entry goes directly under this comment):
### YYYY-MM-DD HH:MM — <title> (not deployed | deployed YYYY-MM-DD HH:MM)
- **Trigger:** «<the user's words, verbatim>» | agent step: <what and why>
- **Changed:** <what changed, in player-visible terms where possible>
- **Files:** <paths>
- **Decisions:** <D-0xx | none>
- **Checked:** <check — result, with counts and evidence paths>
- **Not checked:** <what was not verified, e.g. real iPhone, sound by ear | nothing>
- **Rollback:** code: <`git revert <sha>` | `bash <game-journal base>/scripts/snapshot_patch.sh --root . rollback <id>`, then `--apply` | none needed — docs only>; site: <republish deploy `<previous id>` | no deploy>
- **Waiting on the user:** <items added to Now | none>
-->

### <YYYY-MM-DD HH:MM> — Project started (not deployed)
- **Trigger:** «<the user's first request, verbatim>»
- **Changed:** project tree and journal created
- **Files:** docs/STATUS.md, docs/DECISIONS.md, docs/TASTE.md, docs/GLOSSARY.md, docs/BUDGET.md, CLAUDE.md / AGENTS.md
- **Decisions:** <D-001 …>
- **Checked:** `journal_check.py --root . check` — <result>
- **Not checked:** nothing else to check
- **Rollback:** none needed — new files only; site: no deploy
- **Waiting on the user:** <none | the items listed in Now>
