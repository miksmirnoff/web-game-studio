# The journal with git — commits, tags and rollbacks

General practice (not from the source project). The source project never adopted git and paid for it with hand-made rollback kits in many status entries; the plugin makes git the default and the patch kit (`references/rollback-without-git.md`) the fallback.

## Explaining git to a non-developer

Say it in one line, in the user's language: "Git is the project's undo history: every change gets a checkpoint, and any checkpoint can be restored. It stays on your computer; nothing is published." Ask once; default yes when no version control exists (`game-studio` offers `git init` at project start). Record the answer as a decision.

## Mapping journal ↔ git

| Journal | Git |
|---|---|
| One STATUS Log entry per change | One commit per change. Subject = the Log entry title; body = Changed / Checked / Not checked lines and the D-numbers. Commit the journal update in the same commit as the change. |
| Rollback line in the Log entry | `git revert <sha>` (creates a new commit that undoes it; keeps history) — never `git reset --hard` on shared work |
| Deploy record (RELEASES.md) | Annotated tag per deploy: `git tag -a deploy-<host deploy id> -m "<fp> — «<user's yes>»"` on the exact commit that was built |
| Source fingerprint | The tree hash of the committed sources: `git rev-parse HEAD^{tree}`, valid only when `git status --porcelain` is empty. With uncommitted changes, commit first or use the fingerprint script of game-release. |
| Snapshot before a helper runs | A commit (or a branch `helper/<task>`); review with `git diff <snapshot>..` |
| Prepared change from another session | A branch or a patch file; land with `git apply --check` then `git apply`, or merge the branch |
| Pause | Commit (or `git stash` if the user wants partial work kept aside), then the HANDOFF entry |

Commit message example:
```
Six nights, not eight (D-012)

Changed: removed nights 7-8 from game/src/data/nights.ts; story beats 7-8 marked stale
Checked: balance sim 200 runs per persona - win rates within bands
Not checked: phone layout of the night-select screen
```

## Rules

- Commit before and after every change the agent makes; never leave the user's work uncommitted at the end of a session.
- Do not commit secrets: add `.env`, key files and local config to `.gitignore` before the first commit. STATUS and briefs name where a key lives, never its value.
- Large binary assets: keep raw generations out of git or use Git LFS (`git lfs track "*.png" "*.wav" "*.glb"`); commit only approved finals. Check repository size before the first push if the user hosts it remotely.
- One writer per branch at a time; parallel sessions use separate branches or worktrees and land through one queue (see `references/multi-session.md`).
- A code revert does not change the live site. A site rollback republishes the previous deploy id (skill game-release), on the user's word.
- Still write the STATUS Log entry: git history says what changed, the journal says why, what was checked and what waits for the user.
