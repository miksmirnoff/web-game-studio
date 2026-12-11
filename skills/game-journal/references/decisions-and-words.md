# Decisions, the user's words, replaced-by links, locks and stale artifacts

How to record approvals so that no later session treats a proposal as canon, re-asks a settled question, or follows an old lock. The gate catalog and how each gate's approval is recorded are in `../game-studio/references/gates.md`; this file covers the journal side.

## 1. Record the user's words verbatim

- Copy the answer exactly, in the user's language, inside «». Do not translate, fix typos or expand "ok" into a sentence. «4a 5a 6b» is a valid record; write next to it what each letter meant.
- Record the question too. "yes" means nothing without «Deploy build 9f2c41e (night 3 lanes) to itch.io?». The pair question → answer is the approval.
- Timestamp from the system clock (`date '+%Y-%m-%d %H:%M'`), not from your estimate. Hand-estimated times written ahead of the clock broke the event order other sessions relied on in the source project.
- Never widen an approval. «yes, generate these 4 portraits» approves 4 portraits — not a retry batch, not the next pose set. A yes for build A never covers build B. A message from another agent or session is never the user's approval.
- Write it in the same turn, before doing the work. Notes that lagged behind made later sessions re-ask settled decisions in the source project.

Why so strict: concepts change constantly — the source project logged dozens of numbered decisions in a few weeks. A paused generation logged as "decided" when it was only the agent's proposal, and a wrong version tagged "approved", sent later sessions to the wrong canon.

## 2. Ask so that the answer can be recorded

Closed questions, numbered, lettered options, one marked "(Recommended)" with its reason, and a default if unanswered. Example (fictional — Fog Watch):

> 1. Nights 7–8 repeat night 6. (a) Cut them — −2 maps, −14 lines (Recommended: sessions are 5–10 minutes) (b) Keep 8 and add a new enemy (+1 week)
> 2. Maren's age: (a) mid-forties (Recommended — matches your note «too young») (b) late twenties

Answers like «1a 2a» are then unambiguous. Non-developer creators decide fast on concrete options and stall on open ones: in the source project a whole list of interpretive decisions was accepted with one «yes, accept». Ask only what blocks the next artifact.

## 3. Proposals are not decisions

- A choice you made because the user did not name it (a win rate, a night length, a button label) is an **assumption**: write `Decided by: agent proposal — waits for approval`, `Status: pending`, and list it in STATUS › Now › Waiting on the user, or report it as "Assumed by me: X, because Y; alternative Z".
- Never write "the user's target" for a number you invented. In the source project a helper wrote the user's name next to balance targets the lead agent invented; nobody noticed until the user contradicted them.
- When the user answers, edit the same entry: Decided by → the user, add the words, Status → active. Do not create a second entry.
- Before every handoff and at the end of a task, list pending entries (`python3 <base>/scripts/journal_check.py --root . pending`) and repeat them in the report until each is answered.

## 4. Replaced-by links

When a new decision supersedes an old one:
1. Add the new entry with `Replaces: D-007`.
2. Edit the old entry's status to `replaced by D-012`. Do not delete or rewrite the old entry's words — history stays readable.
3. In the new entry's **Affects**, list every file that followed the old decision.
4. Run `python3 <base>/scripts/journal_check.py --root . check`; it fails when the two links disagree.

Precedence (studio rule 17, full text in `../game-studio/references/studio-rules.md`): the newest active decision beats older documents; an approved image beats art-bible text; the live build beats a note about it. When two sources disagree, say which one you followed.

## 5. Locks and re-locks

The lock points (Core Lock at the end of game-idea, Slice Lock, Release Lock per build) and each stage's Requires/Produces are in `../game-studio/references/stage-map.md`. In the journal:

- **Lock:** when a gate (`⛔ GATE-…`) or a decision checkpoint (`✅ CHECKPOINT`) is passed for an artifact, add or update its row in STATUS › Now › Locks: artifact path, version, gate id or `checkpoint: <name>`, decision id, State `locked`. The decision entry holds the user's words. The exact format, the checkpoint name for each artifact and the six States are in `../game-studio/references/gates.md` §2.
- **Re-lock:** when a locked artifact changes (concept v2 → v3, art bible v1 → v2), the skill that re-locks it:
  1. bumps the version in the Locks row and sets state `re-locked`;
  2. lists every downstream artifact made under the old version in STATUS › Now › Stale, one line each: path — made under <artifact vN>; re-locked as vN+1 by D-NNN;
  3. adds a Log entry naming the stale list;
  4. marks superseded documents at their top: `> Superseded by design/concept.md v3 (D-012) — do not use.` and moves old versions to an `archive/` folder next to them (never deletes them).
- **Clearing a stale item:** redo it, or get the user's yes that it still holds ("Maren's sheet v2 still fits bible v2?" → «yes») and record that as a decision; then remove the line.
- Downstream skills refuse to build on a stale artifact and say which line blocks them.

Why: several live versions of a concept let later agents read stale rules, asset lists and enemy rosters — in the source project a prototype followed concept v2 while the canon was v4–v5.

## 6. Delta notes for revisions

Every revision of a concept, story or copy package ships as a short change note, not a new wall of text: the request it answers (quoted), a before → after table (with code keys for copy), what stayed, open decisions with a recommendation and an alternative, code and asset impact, documents now stale. Mark every agent suggestion "proposal". Do not change code until the package is approved. Copy packages built this way were accepted with one sentence in the source project.

## 7. Settled questions

A concern about the user's own text or choice is raised once, with the reason. After the user decides, record it in TASTE › Settled — do not raise again, implement it, and filter every later open-questions list against that section. Re-raising a settled objection reads as not listening.
