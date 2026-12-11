# Rollback without git — reverse patches, never whole-file copies

Git is the default (see `references/git-journal.md`). Use this procedure only when the user declined git or the project lives somewhere git cannot run. `<base>` is the game-journal skill's base directory; paths that start with `docs/`, `game/` and so on are in the user's project. Run every command from the project root.

## Why not just keep copies of the old files

A whole-file backup encodes the file as it was at backup time. Once anyone — another session, a helper, the user — edits the same file, restoring the copy silently erases their work. In the source project one rollback recipe built on file copies would have erased a whole UI-audit pass made by a parallel session; copying "prepared" files from an old scratch copy reverted other sessions' changes the same way. A reverse patch undoes only your own hunks and leaves later edits to other lines in place; when it cannot, it refuses instead of overwriting.

Without version control the source project needed hand-made backups, checksums and recipes in many status entries, often dozens of files per change. The script below does that bookkeeping.

## Set-up (once per project)

1. The script stays in the plugin; run it as `bash <base>/scripts/snapshot_patch.sh --root . …`. Do not copy it into the project. A fresh session gets `<base>` by loading the game-journal skill; the STATUS Rollback lines use the same `<game-journal base>` pattern.
2. Run commands from the project root. Patches live in `docs/patches/`, so the rollback material survives the session even though the script lives in the plugin.
3. IDs: `YYYYMMDD-HHMM-<slug>`, e.g. `20260206-1720-six-nights`. Letters, digits, `.`, `_`, `-` only.

## The procedure for every change

```sh
# 0. Is a release check running? (the script also checks; exit 4 = frozen)
pgrep -fl predeploy
# 1. BEFORE editing: snapshot every file you will edit, create or delete
bash <base>/scripts/snapshot_patch.sh --root . begin 20260206-1720-six-nights game/src/data/nights.ts game/src/data/waves/
#    forgot one? call begin again with the same id BEFORE touching that file
# 2. edit
# 3. AFTER editing: store the change and prove it
bash <base>/scripts/snapshot_patch.sh --root . save 20260206-1720-six-nights
#    -> docs/patches/20260206-1720-six-nights.patch, proved forward and reverse on a scratch copy
# 4. STATUS Log entry, Rollback line:
#    code: `bash <game-journal base>/scripts/snapshot_patch.sh --root . rollback 20260206-1720-six-nights` (dry-run), then `--apply`
```

## Rolling back

```sh
bash <base>/scripts/snapshot_patch.sh --root . rollback 20260206-1720-six-nights          # dry-run: changes nothing
bash <base>/scripts/snapshot_patch.sh --root . rollback 20260206-1720-six-nights --apply  # only after a clean dry-run and the user's yes
```

The dry-run runs `patch -R --dry-run` on the live tree **and** a full reverse on a scratch copy, then prints a plan:
- `SAFE TO ROLL BACK` — every hunk reverses; files changed later are merged around (listed as "note: … changed after this patch was saved").
- `NOT SAFE … CONFLICT` (exit 3) — a later edit overlaps your hunks, or a binary/created/deleted file was changed again later. Nothing was changed. Do not force it. Merge by hand: read the patch, undo its hunks around the later edits, and record that as a new change (`begin` → edit → `save`).
- Frozen (exit 4) — a release check is running; wait for it. `--force` only on the user's word.

After `--apply` the script verifies hashes: files nobody touched since the save must equal their pre-change hash exactly ("restored exactly"); merged files are reported as "merged (later edits kept)". Then:
1. Rebuild and re-run the checks — a code rollback changes the sources, not the live site.
2. The site stays on the deployed build until a new deploy. A **site rollback** is a different action: republish the previous deploy id recorded in `docs/RELEASES.md` (skill game-release) — instant and exact, and only on the user's word.
3. Write a STATUS Log entry "Rolled back <id>". Never roll the journal back.

### Rollback order when changes overlap
`save` warns older patches when a newer change touches the same files (`list` shows the warning count; the warning text is in `docs/patches/<id>.warnings`). Roll back newest first. If you must undo only an old change, expect a hand merge.

## Binary files (images, audio, fonts, 3D models)

Patches cannot express binary changes. The script stores the pre-change copy and restores it **only** when the current file's hash equals the hash recorded at `save` — proof that nobody touched it since. Otherwise it reports a conflict. Better still, never overwrite a binary asset: save `maren-sheet-v3.png` next to v2 and switch the reference in the asset registry, so the rollback is a one-line text change.

## Landing a change prepared elsewhere

A helper or another session prepares a change in its own copy and hands over a patch (`diff -ruN a b > change.patch`, with `a/` and `b/` as the two trees, or `git diff`). Land it against the **current** sources, not by copying its files over yours:

```sh
bash <base>/scripts/snapshot_patch.sh --root . land change.patch 20260207-0930-copy-pass          # dry-run
bash <base>/scripts/snapshot_patch.sh --root . land change.patch 20260207-0930-copy-pass --apply  # snapshot, apply, save
```

If the dry-run fails, the sources changed since the patch was prepared: ask its author to re-prepare it against the current tree (and the current source fingerprint), never "fix" it by copying files.

## What is never rolled back by patch or copy

`docs/STATUS.md`, `STATUS-archive.md`, `DECISIONS.md`, `CHANGELOG.md`, `TASTE.md`, `GLOSSARY.md`, `BUDGET.md`, `RELEASES.md`, `generation-log.jsonl` and `docs/patches/` itself. The script refuses them. These are shared histories: if an entry is wrong, add a correcting entry (or remove only your own entry by hand). Nothing is deleted; superseded material is archived with a pointer line.

## Without the script (manual fallback)

```sh
# before editing: copy the files with their relative paths
S=docs/patches/manual-<id>; mkdir -p "$S/a/game/src/data"
cp -p game/src/data/nights.ts "$S/a/game/src/data/"
# after editing: build b/ the same way from the current files, then
(cd "$S" && diff -ruN a b) > docs/patches/<id>.patch
# rollback: always dry-run first
patch -p1 -R --dry-run < docs/patches/<id>.patch && patch -p1 -R < docs/patches/<id>.patch
```
Note: BSD/macOS `patch` does not delete files a patch created or recreate files it deleted when reversing; handle those by hand, which is why the script exists. Keep snapshots inside the project (as above), never in a temporary folder.

## Exit codes of `snapshot_patch.sh`
0 ok · 1 usage · 2 bad state (unknown id, not saved, journal file) · 3 conflict, nothing changed · 4 frozen by a running release check · 5 verification failed after a real apply.
