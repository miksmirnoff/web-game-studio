# What goes where — routing every fact to one journal file

Each fact has exactly one home. Other files link to it instead of copying it; copies drift, and a drifted copy is how a later session ends up following a stale rule.

## The routing table

| You have… | It goes to | Format | Not to |
|---|---|---|---|
| A change you just made (code, art, text, config) | `docs/STATUS.md` › Log, new entry at the top | `### YYYY-MM-DD HH:MM — title (not deployed)` + Trigger / Changed / Files / Decisions / Checked / Not checked / Rollback / Waiting | DECISIONS (a change is not a decision) |
| What is true right now (stage, live build, locks, what waits for the user, next step) | `docs/STATUS.md` › Now, rewritten in place | short lines and two small tables | the Log (history) |
| A choice the user made, or a choice you propose | `docs/DECISIONS.md`, next number, at the bottom | `### D-NNN — …` with the user's words verbatim | STATUS (link the D-number from the log entry) |
| The user's reaction to a result: liked, rejected, "too X", "more like this" | `docs/TASTE.md` › Art / Sound / Text / UI / Game feel | `- Rejected … — «words» → Rule: …` | DECISIONS (unless it also changes scope or canon) |
| A name, term, label, spelling or letter case that must stay fixed | `docs/GLOSSARY.md` | one table row | prompts or code comments only |
| A standing rule about how to work ("ask before every deploy", "show me every image") | DECISIONS entry + one line in STATUS › Now › Working agreement | the line cites the D-number | TASTE (that is about the game, not the process) |
| Money or usage caps, approvals with amounts, running totals | `docs/BUDGET.md` | tables; totals pasted from `gen_log.py` | STATUS (link instead) |
| Every paid or generated job | `docs/generation-log.jsonl` via `gen_log.py` (skill game-asset-generation) | one JSON line per job | anywhere by hand |
| A deploy: fingerprint, deploy id, previous id, hashes, approving words | `docs/RELEASES.md` (skill game-release) + one line in STATUS › Now › Live build + a Log entry | release record | CHANGELOG (that is for players) |
| What players will notice in a released build | `docs/CHANGELOG.md`, newest first | New / Changed / Fixed / Known issues | RELEASES |
| A pipeline failure and its fix (refusal phrase, drift, broken download, flaky test) | "Known failures" section of the owning design doc (`design/art-bible.md`, `design/audio-plan.md`, `design/engine.md`) | symptom, example job/run id, cause, fix, date | TASTE |
| A number that now differs from the design doc (balance, timings) | the deviations table in the owning design doc | doc section, doc value, data value, since, why | DECISIONS, unless the user decided it |
| A report (audit, playtest, perf, predeploy) | `reviews/YYYY-MM-DD_<topic>.md` | verdict first; Checked / Not checked | STATUS (link it from the Log entry) |
| What a fresh session needs to continue | HANDOFF block (`templates/HANDOFF.md`) as a STATUS Log entry and the new session's first message | ~15 numbered lines | a long chat summary |
| A rollback recipe without git | `docs/patches/<id>.patch` via `scripts/snapshot_patch.sh` + the command in the Log entry's Rollback line | patch + one command | whole-file backup folders |

Two tests settle most doubts:
- **"Would a later session act differently if it did not know this?"** If yes, it must be in a file now, not only in the chat.
- **"Is this the user's choice or mine?"** The user's choice → DECISIONS with words. Mine → DECISIONS as `pending`, or an "Assumed by me" line in the report; never written as the user's.

## When to write (the triggers)

| Moment | Write |
|---|---|
| After every meaningful step (a file changed, a check ran, an approval was given, a result was shown) | STATUS Log entry; update Now if stage, live build, locks or waiting items moved |
| The user answers a question or states a preference | DECISIONS or TASTE, in the same turn, before doing the work |
| Before a deploy | STATUS Log entry "Pre-deploy — `<fp>`": what will ship, what the check verified, rollback recipe written; Now › Sources frozen |
| After a deploy | Now › Live build; Log entry "Deployed `<fp>`" with deploy id and previous deploy id; CHANGELOG entry; RELEASES record (game-release) |
| A lock is passed or re-locked | Now › Locks row; on re-lock, Now › Stale list (see `decisions-and-words.md`) |
| Before ending a session, on a pause, or when the context is getting large | HANDOFF block (see `handoff-and-pause.md`) |
| After an interrupted turn or crash | Log entry "Resumed after interruption": what was found on disk, checks re-run |

A meaningful step is anything another session would need to know to avoid redoing or undoing it. Reading files, thinking and drafting in chat are not steps; writing a file is.

## Worked example (fictional) — Fog Watch, one afternoon

Example (fictional) — never copy example content into the user's documents. Fog Watch is a 2D tower-defense for mobile and desktop browsers: a lighthouse keeper and her robot gull defend a harbor town from fog creatures over six nights; cozy-spooky; casual players 10+; 5–10 minute sessions; the creator wants a portfolio piece on itch.io.

1. The agent shows three sheets of Maren, the keeper. The user writes: «the second one, but she looks too young». →
   - TASTE › Art: `- Approved art/characters/maren/raw/sheet-v2-b.png — «the second one» → Rule: keep the knee-length rain coat and hand-lamp silhouette (applies to: prompts)`
   - TASTE › Art: `- Rejected Maren's age in sheet-v2-b — «she looks too young» → Rule: prefer "weathered, mid-forties"; never "young", "girl" (applies to: prompts)`
   - STATUS Log: entry "Maren sheet v2 reviewed" with job ids, the verdict, and Waiting on the user: none.
2. The agent proposes cutting nights 7–8 (they repeat night 6). Before the user answers →
   - DECISIONS: `### D-012 — Six nights, not eight`, Decided by: agent proposal — waits for approval, Status: pending.
   - STATUS › Now › Waiting on the user: `1. **Nights 7–8** — cut them? Recommendation: cut (−2 maps, −14 lines). Blocks: story beats.`
3. The user: «cut them, six is enough». →
   - D-012: Decided by: the user; The user's words: «cut them, six is enough»; Replaces: D-007; Status: active. D-007: Status: replaced by D-012.
   - Now › Locks: `design/concept.md | 3.0 | GATE-LOCK | D-012 | re-locked`; Now › Stale: `design/story.md beats 7–8`, `design/script/night7.md`, `design/script/night8.md`.
   - GLOSSARY: row "Night — Night 1 … Night 6".
4. The agent edits `game/src/data/nights.ts` (no git in this project): `snapshot_patch.sh --root . begin 20260206-1720-six-nights game/src/data/nights.ts`, edits, `save`, runs the sim check → STATUS Log entry with Rollback: `bash <game-journal base>/scripts/snapshot_patch.sh --root . rollback 20260206-1720-six-nights`, then `--apply`.

## Genre notes

- **Narrative / visual novel:** GLOSSARY grows large (places, factions, callbacks); record branch-affecting choices as decisions with the branch flag named in Affects. Stale lists after a re-lock often include whole script files.
- **Idle / clicker and other number-heavy games:** balance numbers change daily. Keep them in the deviations table of the balance doc, not as decisions; only targets the user names (e.g. "first prestige around 30 minutes") become decisions.
- **3D, or games with many binary assets:** most changes are binary files, which patches cannot reverse. Prefer git (with Git LFS for large files) or never overwrite an asset: write `name-v3.glb` and switch the asset registry, so a rollback is a one-line text change.
- **Arcade / puzzle:** the journal stays small; Now and DECISIONS matter most; TASTE › Game feel carries most rules (timings, juice, difficulty ramp).
- **Games with a backend (leaderboards, accounts):** record server deploys and schema changes as their own Log entries with their own rollback lines; a client rollback does not undo a server migration.
