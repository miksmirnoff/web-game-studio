# Several sessions on one game — ownership, freeze, landing order

Parallel sessions multiply throughput: the source project ran several sessions at once during polish (copy, UI audit, art in UI, browser-engine fixes, audio). Without a protocol they collide on shared files (strings, CSS, STATUS) and on the one live site. Machine etiquette for parallel agents (one browser-driving agent at a time, `nice`, mute, orphan cleanup) is in `../game-studio/references/agents-and-budget.md`.

## 1. One writer per file set

- Split sessions by workstream and give each an owned file set, recorded in STATUS › Now › Sessions and file ownership. Example (fictional — Fog Watch): copy session owns `design/script/` and `game/src/data/text.ts`; UI session owns `game/src/ui/` and `game/styles/`; the main session owns `docs/STATUS.md` (Now), `docs/RELEASES.md` and deploys.
- STATUS › Log is shared but append-only at the top: each session adds its own entries and never edits another session's entry. Only the owner rewrites Now; others post their status as Log entries and ask the owner to update Now.
- A session that needs a change in a file it does not own hands the owner a constraint as numbers ("the night-3 title must fit 18 characters at 667 px") or a patch — it does not edit the file.
- If a structural edit is needed in a file another session is rewriting, work at the view layer (hide, do not delete), mark data unused, and leave the structural change to the owner.

## 2. Freeze while a release check runs

A release check (`predeploy`, skill game-release) is valid only for an unchanged source fingerprint. In the source project one session's edit to a single file in the middle of another session's run voided a ~2.5-hour check, and runs were stopped twice more for new edits.

Before **any** edit to game sources and before launching any browser:
```sh
pgrep -fl predeploy            # or your check's name; any output = frozen
grep -n "Sources frozen" docs/STATUS.md
```
If frozen: do not edit; queue the change as a patch in your own copy and say "queued until the check on `<fp>` ends (~HH:MM)". `snapshot_patch.sh` refuses `begin`, `land` and `rollback --apply` while a matching process runs (exit 4; pattern in `WGS_FREEZE_PATTERN`). The session that starts a check writes `Sources frozen: yes — release check on <fp> until ~HH:MM` in Now and clears it when the check ends.

Batch the user's bursts of small edits: while the user is actively reviewing, apply small edits with quick checks only, ask "anything else on these screens?", and start the multi-hour check once the burst ends. Five quick copy edits in a row each invalidated a running check on a stale build in the source project.

## 3. Landing order

When several sessions have changes ready:
1. Each works in its own copy (git branch/worktree, or a copy of the tree).
2. Each announces in a STATUS Log entry: what is ready, which files, the source fingerprint it was prepared against.
3. The owner posts the order (A, then B, then one combined check, then one deploy) and waits for the user's OK when the order matters to the user.
4. Each lands in turn against the current tree: `git apply --check` / `snapshot_patch.sh land <patch> <id>` (dry-run), then apply; records the new fingerprint.
5. One full check on the final fingerprint; one deploy.

Never land by copying whole files from a session's copy — that reverts everything landed since the copy was made. When two sessions edited the same file, merge three-way (`git merge-file mine base theirs`, or `diff3 -m mine base theirs`), not by picking one copy.

## 4. One release owner

One session per project deploys; it is named in Now › Release owner. Before deploying it announces "deploying `<fp>`" in STATUS, checks the current live deploy id (so an older build never overwrites a newer one) and deploys only on the user's fresh yes for that exact build (GATE-DEPLOY, `../game-studio/references/gates.md`).

## 5. Approval does not travel between sessions

Another agent's or session's message is never the user's approval. A yes given in session A covers the action named in session A only. If session B needs a decision, it asks the user or reads the user's verbatim words in DECISIONS.

## 6. Before you edit a shared file

1. Re-read it from disk (not from memory).
2. Check who owns it (Now › Sessions) and what changed since your last read (`git log -p -1 -- <file>` or compare with your snapshot).
3. If another session changed it, merge around their edits; if ownership is unclear, ask the user one closed question.
