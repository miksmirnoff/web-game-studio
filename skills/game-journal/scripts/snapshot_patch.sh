#!/usr/bin/env bash
# snapshot_patch.sh — rollback without git: snapshot files before an edit, store the
# change as a reverse-applicable patch, prove it, and roll back by reverse patch.
#
# Purpose
#   A game project without version control still needs an undo history. Whole-file
#   backups are dangerous: restoring a copy erases every later edit to that file,
#   including other sessions' work. This script stores each change as a diff
#   (diff -ruN) and rolls back with `patch -R`, dry-run first, so later edits to
#   other lines survive. Binary files (images, audio, models) cannot be patched; they
#   are restored whole ONLY when their hash proves nobody touched them since.
#
# Usage
#   snapshot_patch.sh [--root DIR] [--force] begin <id> <path>...
#   snapshot_patch.sh [--root DIR] save <id>
#   snapshot_patch.sh [--root DIR] list
#   snapshot_patch.sh [--root DIR] [--force] rollback <id> [--apply]
#   snapshot_patch.sh [--root DIR] [--force] land <patchfile> <id> [--apply]
#   snapshot_patch.sh --help
#
#   begin    Snapshot the files you are about to edit, create or delete (paths are
#            relative to the project root; a directory expands to its files). Call it
#            BEFORE editing. Calling it again with the same id adds paths not yet
#            snapshotted.
#   save     Write docs/patches/<id>.patch (diff -ruN before -> now, text files only),
#            record after-hashes, prove the patch on a scratch copy (forward and
#            reverse), and warn older patches that touch the same files.
#   list     Show every snapshot id with its state, file count and warnings.
#   rollback Without --apply: `patch -R --dry-run` on the live tree plus a full
#            reverse on a scratch copy, then a report. With --apply: the real
#            rollback, then hash verification. Never copies whole text files back.
#   land     Apply a patch prepared elsewhere (another session, a helper's copy) to
#            the current tree: dry-run first; with --apply it snapshots the touched
#            files under <id>, applies, and saves, so the landing itself can be undone.
#
# Options
#   --root DIR   Project root (default: current directory). Patches live in
#                DIR/docs/patches/.
#   --force      Skip the release-gate freeze check (only when the user says so).
#   WGS_FREEZE_PATTERN (env)  Extended regex matched against running process command
#                lines; a match means a release check is running and sources are
#                frozen. Default: 'predeploy'.
#
# Inputs   files under the project root; for land, a unified diff made with -p1 paths
#          (a/<path> b/<path>), e.g. `diff -ruN a b` or `git diff`.
# Outputs  docs/patches/<id>.patch            the change (text files), the record
#          docs/patches/<id>.before/<path>    pre-change copies (used only for files
#                                             that were deleted, and binaries whose
#                                             hash proves they are untouched)
#          docs/patches/<id>.files            TSV: state  kind  before_hash  path
#          docs/patches/<id>.after            TSV: after_hash  kind  path
#          docs/patches/<id>.log              events with system-clock timestamps
#          docs/patches/<id>.warnings         later changes that touched the same files
# Dependencies  bash 3.2+, diff, patch, cp, find, awk, and sha256sum or shasum.
#               Tested with macOS (BSD) diff and patch; GNU diff/patch use the same flags.
# Exit codes
#   0 ok   1 usage error   2 bad state (unknown id, not saved, protected path, ...)
#   3 conflict: the dry-run or proof failed; nothing was changed; merge by hand
#   4 frozen: a release check is running (see WGS_FREEZE_PATTERN); nothing was changed
#   5 verification failed after a real apply (report printed; inspect the files)
#
# Limits   Paths containing tab or newline characters are not supported. Journal
#          files (docs/STATUS.md, DECISIONS, CHANGELOG, TASTE, GLOSSARY, BUDGET,
#          RELEASES, generation log, docs/patches/) are refused: never roll a shared
#          log back; write a new entry instead.

set -u

ROOT="."
FORCE=0
FREEZE_PATTERN="${WGS_FREEZE_PATTERN:-predeploy}"

usage() { sed -n '2,/^set -u/p' "$0" | sed -e '/^set -u/d' -e 's/^# \{0,1\}//'; }
die() { code="$1"; shift; printf 'snapshot_patch: %s\n' "$*" >&2; exit "$code"; }
note() { printf '%s\n' "$*"; }
now() { date '+%Y-%m-%d %H:%M:%S %Z'; }

hash_file() {
  # prints sha256 of $1, or "-" when the file does not exist
  if [ ! -f "$1" ]; then printf -- '-'; return; fi
  if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" | awk '{print $1}'
  elif command -v shasum >/dev/null 2>&1; then shasum -a 256 "$1" | awk '{print $1}'
  else die 2 "need sha256sum or shasum"; fi
}

is_binary() {
  # a file is binary when it contains a NUL byte
  [ -f "$1" ] || return 1
  if tr -d '\000' < "$1" | cmp -s - "$1"; then return 1; fi
  return 0
}

protected() {
  case "$1" in
    docs/STATUS.md|docs/STATUS-archive.md|docs/DECISIONS.md|docs/CHANGELOG.md|\
    docs/TASTE.md|docs/GLOSSARY.md|docs/BUDGET.md|docs/RELEASES.md|\
    docs/generation-log.jsonl|docs/patches|docs/patches/*) return 0 ;;
  esac
  return 1
}

check_id() {
  case "$1" in
    ''|*[!A-Za-z0-9._-]*|.*) die 1 "id must use only letters, digits, '.', '_' or '-' (e.g. 20261210-1405-fog-ui): '$1'" ;;
  esac
}

freeze_check() {
  [ "$FORCE" -eq 1 ] && return 0
  hits=$(ps -A -o pid= -o args= 2>/dev/null | grep -E -- "$FREEZE_PATTERN" | grep -v -E 'grep|snapshot_patch' || true)
  if [ -n "$hits" ]; then
    printf 'A release check appears to be running (pattern: %s):\n%s\n' "$FREEZE_PATTERN" "$hits" >&2
    printf 'Sources are frozen until it ends. Queue your change; do not edit. (--force only on the user'"'"'s word)\n' >&2
    exit 4
  fi
}

P=""   # docs/patches dir, set in main
log_event() { printf '%s\t%s\n' "$(now)" "$2" >> "$P/$1.log"; }

norm_path() {
  # sets NP: $1 without leading ./ ; refuses absolute paths and .. components
  # (called directly, not in $( ), so that die exits the script)
  p="$1"
  while case "$p" in ./*) true ;; *) false ;; esac; do p="${p#./}"; done
  p="${p%/}"
  case "$p" in
    /*) die 1 "use paths relative to the project root, not absolute: $1" ;;
    ..|../*|*/../*|*/..) die 1 "path leaves the project root: $1" ;;
    '') die 1 "empty path" ;;
  esac
  NP="$p"
}

cmd_begin() {
  [ $# -ge 2 ] || die 1 "usage: begin <id> <path>..."
  id="$1"; shift; check_id "$id"
  freeze_check
  [ -f "$P/$id.patch" ] && die 2 "'$id' is already saved; start a new id for a new change"
  tmpl=$(mktemp "${TMPDIR:-/tmp}/wgs-list.XXXXXX")
  for raw in "$@"; do
    norm_path "$raw" || { rm -f "$tmpl"; exit 1; }; rel="$NP"
    if [ -d "$ROOT/$rel" ]; then
      (cd "$ROOT" && find "$rel" -type f ! -name '.DS_Store' ! -path '*/node_modules/*' ! -path '*/.git/*' | LC_ALL=C sort) >> "$tmpl"
    else
      printf '%s\n' "$rel" >> "$tmpl"
    fi
  done
  mkdir -p "$P/$id.before"
  touch "$P/$id.files"
  added=0; skipped=0
  while IFS= read -r rel; do
    [ -n "$rel" ] || continue
    if protected "$rel"; then note "skip (journal file, never rolled back by patch): $rel"; skipped=$((skipped+1)); continue; fi
    if awk -F '\t' -v p="$rel" '$4==p{f=1} END{exit !f}' "$P/$id.files"; then continue; fi
    if [ -f "$ROOT/$rel" ]; then
      kind=text; is_binary "$ROOT/$rel" && kind=binary
      mkdir -p "$P/$id.before/$(dirname "$rel")"
      cp -p "$ROOT/$rel" "$P/$id.before/$rel" || die 2 "cannot copy $rel"
      printf 'existing\t%s\t%s\t%s\n' "$kind" "$(hash_file "$ROOT/$rel")" "$rel" >> "$P/$id.files"
    else
      printf 'new\tunknown\t-\t%s\n' "$rel" >> "$P/$id.files"
    fi
    added=$((added+1))
  done < "$tmpl"
  rm -f "$tmpl"
  [ "$added" -gt 0 ] || { [ -s "$P/$id.files" ] || { rm -rf "$P/$id.before" "$P/$id.files"; die 2 "nothing to snapshot"; }; }
  log_event "$id" "begin: $added path(s) added, $skipped skipped"
  note "snapshot '$id': $added path(s) added ($(wc -l < "$P/$id.files" | tr -d ' ') total). Edit now; then run: save $id"
}

# Build scratch trees a/ (before) and b/ (now) holding the text files of an id.
# Writes the list of modified text paths (existed before and after) to $3.
build_trees() {
  id="$1"; tmp="$2"; modlist="$3"
  mkdir -p "$tmp/a" "$tmp/b"; : > "$modlist"
  while IFS="$(printf '\t')" read -r state kind bh rel; do
    [ -n "$rel" ] || continue
    nowkind="$kind"
    if [ "$state" = new ]; then nowkind=text; is_binary "$ROOT/$rel" && nowkind=binary; fi
    [ "$nowkind" = text ] || continue
    if [ "$state" = existing ]; then
      mkdir -p "$tmp/a/$(dirname "$rel")"; cp -p "$P/$id.before/$rel" "$tmp/a/$rel"
    fi
    if [ -f "$ROOT/$rel" ]; then
      mkdir -p "$tmp/b/$(dirname "$rel")"; cp -p "$ROOT/$rel" "$tmp/b/$rel"
    fi
    if [ "$state" = existing ] && [ -f "$ROOT/$rel" ]; then printf '%s\n' "$rel" >> "$modlist"; fi
  done < "$P/$id.files"
}

# Keep only the diff sections of paths listed in $2 (modified files; create/delete
# sections are handled by the script itself, because BSD patch cannot reverse them).
filter_patch() {
  awk -v listfile="$2" '
    BEGIN { while ((getline l < listfile) > 0) keep["diff -ruN a/" l " b/" l] = 1 }
    /^diff -ruN / { k = ($0 in keep) }
    k { print }' "$1"
}

cmd_save() {
  [ $# -eq 1 ] || die 1 "usage: save <id>"
  id="$1"; check_id "$id"
  [ -f "$P/$id.files" ] || die 2 "unknown id '$id' (run begin first)"
  [ -f "$P/$id.rolledback" ] && die 2 "'$id' was rolled back; start a new id"
  tmp=$(mktemp -d "${TMPDIR:-/tmp}/wgs-save.XXXXXX")
  build_trees "$id" "$tmp" "$tmp/mod.list"
  (cd "$tmp" && diff -ruN a b > "$tmp/full.patch"); rc=$?
  [ "$rc" -le 1 ] || { rm -rf "$tmp"; die 2 "diff failed"; }
  cp "$tmp/full.patch" "$P/$id.patch"
  # after-hashes and kinds
  : > "$P/$id.after"
  changed=0
  while IFS="$(printf '\t')" read -r state kind bh rel; do
    [ -n "$rel" ] || continue
    ah=$(hash_file "$ROOT/$rel")
    k="$kind"; if [ "$state" = new ]; then k=text; is_binary "$ROOT/$rel" && k=binary; fi
    printf '%s\t%s\t%s\n' "$ah" "$k" "$rel" >> "$P/$id.after"
    [ "$ah" = "$bh" ] || changed=$((changed+1))
  done < "$P/$id.files"
  # prove: forward from before-copies must give the current text files, reverse must give them back
  mkdir -p "$tmp/proof"; (cd "$tmp/a" && find . -type f -exec sh -c 'mkdir -p "$0/$(dirname "$1")" && cp -p "$1" "$0/$1"' "$tmp/proof" {} \;)
  ok=1
  if [ -s "$tmp/full.patch" ]; then
    patch -p1 -f -E -s -d "$tmp/proof" < "$tmp/full.patch" >/dev/null 2>&1 || ok=0
    if [ "$ok" -eq 1 ]; then
      ( cd "$tmp/b" && find . -type f | LC_ALL=C sort ) > "$tmp/b.lst"
      while IFS= read -r f; do
        [ "$(hash_file "$tmp/proof/$f")" = "$(hash_file "$tmp/b/$f")" ] || ok=0
      done < "$tmp/b.lst"
      filter_patch "$tmp/full.patch" "$tmp/mod.list" > "$tmp/mod.patch"
      if [ -s "$tmp/mod.patch" ]; then
        patch -p1 -R -f -s -d "$tmp/proof" < "$tmp/mod.patch" >/dev/null 2>&1 || ok=0
        while IFS= read -r f; do
          [ "$(hash_file "$tmp/proof/$f")" = "$(hash_file "$tmp/a/$f")" ] || ok=0
        done < "$tmp/mod.list"
      fi
    fi
  fi
  rm -rf "$tmp"
  [ "$ok" -eq 1 ] || die 3 "proof failed: the stored patch does not reproduce the change; keep the before-copies and inspect $P/$id.patch"
  # warn older saved patches that touch the same files
  for other in "$P"/*.after; do
    [ -f "$other" ] || continue
    oid=$(basename "$other" .after); [ "$oid" = "$id" ] && continue
    [ -f "$P/$oid.rolledback" ] && continue
    while IFS="$(printf '\t')" read -r _ _ rel; do
      if awk -F '\t' -v p="$rel" '$3==p{f=1} END{exit !f}' "$P/$id.after"; then
        w="later change '$id' also touched $rel: roll back '$id' first, or expect a hand merge"
        grep -qxF "$w" "$P/$oid.warnings" 2>/dev/null || printf '%s\n' "$w" >> "$P/$oid.warnings"
      fi
    done < "$other"
  done
  log_event "$id" "save: $changed changed path(s), patch $(wc -l < "$P/$id.patch" | tr -d ' ') lines, proof ok"
  note "saved '$id': $changed changed path(s); patch: docs/patches/$id.patch (proved forward and reverse on a scratch copy)"
  note "rollback recipe for STATUS: bash <game-journal base>/scripts/snapshot_patch.sh --root . rollback $id   (dry-run), then add --apply"
  [ -f "$P/$id.warnings" ] && { note "warnings:"; sed 's/^/  /' "$P/$id.warnings"; }
  return 0
}

cmd_list() {
  found=0
  for f in "$P"/*.files; do
    [ -f "$f" ] || continue
    found=1
    id=$(basename "$f" .files)
    if [ -f "$P/$id.rolledback" ]; then st="rolled back"
    elif [ -f "$P/$id.patch" ]; then st="saved"
    else st="begun (not saved)"; fi
    n=$(wc -l < "$f" | tr -d ' ')
    first=$(head -n 1 "$P/$id.log" 2>/dev/null | cut -f1)
    w=0; [ -f "$P/$id.warnings" ] && w=$(wc -l < "$P/$id.warnings" | tr -d ' ')
    printf '%s\t%s\t%s file(s)\tstarted %s\twarnings %s\n' "$id" "$st" "$n" "${first:-?}" "$w"
  done
  [ "$found" -eq 1 ] || note "no snapshots in docs/patches/"
}

cmd_rollback() {
  apply=0; id=""
  for a in "$@"; do case "$a" in --apply) apply=1 ;; *) [ -z "$id" ] && id="$a" || die 1 "usage: rollback <id> [--apply]" ;; esac; done
  [ -n "$id" ] || die 1 "usage: rollback <id> [--apply]"
  check_id "$id"
  [ -f "$P/$id.patch" ] || die 2 "'$id' is not saved (run save first) or unknown"
  [ -f "$P/$id.rolledback" ] && die 2 "'$id' was already rolled back ($(cat "$P/$id.rolledback"))"
  [ "$apply" -eq 1 ] && freeze_check
  tmp=$(mktemp -d "${TMPDIR:-/tmp}/wgs-rb.XXXXXX")
  : > "$tmp/mod.list"; : > "$tmp/plan"; conflicts=0; touched_since=0
  while IFS="$(printf '\t')" read -r state kind bh rel; do
    [ -n "$rel" ] || continue
    ah=$(awk -F '\t' -v p="$rel" '$3==p{print $1}' "$P/$id.after")
    k=$(awk -F '\t' -v p="$rel" '$3==p{print $2}' "$P/$id.after")
    cur=$(hash_file "$ROOT/$rel")
    [ "$ah" = "$bh" ] && continue                      # unchanged by this change
    since=0; [ "$cur" = "$ah" ] || { since=1; touched_since=$((touched_since+1)); }
    if [ "$state" = existing ] && [ "$ah" != "-" ] && [ "$k" = text ]; then
      printf '%s\n' "$rel" >> "$tmp/mod.list"
      [ "$since" -eq 1 ] && note "  note: $rel changed after this patch was saved; reverse patch will merge around later edits"
    elif [ "$since" -eq 1 ]; then
      note "  CONFLICT: $rel ($k, $( [ "$state" = new ] && echo created || { [ "$ah" = "-" ] && echo deleted || echo replaced; } ) by this change) was changed again later; restoring it whole would erase that work"
      conflicts=$((conflicts+1))
    elif [ "$state" = new ]; then printf 'remove\t%s\n' "$rel" >> "$tmp/plan"
    else printf 'restore\t%s\n' "$rel" >> "$tmp/plan"; fi
  done < "$P/$id.files"
  filter_patch "$P/$id.patch" "$tmp/mod.list" > "$tmp/mod.patch"
  # 1) dry-run on the live tree
  if [ -s "$tmp/mod.patch" ]; then
    note "dry-run: patch -p1 -R --dry-run (modified text files: $(wc -l < "$tmp/mod.list" | tr -d ' '))"
    if ! patch -p1 -R -f --dry-run -d "$ROOT" < "$tmp/mod.patch"; then conflicts=$((conflicts+1)); note "  CONFLICT: reverse patch does not apply cleanly"; fi
  fi
  # 2) full reverse on a scratch copy of the touched files
  if [ -s "$tmp/mod.patch" ] && [ "$conflicts" -eq 0 ]; then
    while IFS= read -r rel; do mkdir -p "$tmp/s/$(dirname "$rel")"; cp -p "$ROOT/$rel" "$tmp/s/$rel"; done < "$tmp/mod.list"
    patch -p1 -R -f -s -d "$tmp/s" < "$tmp/mod.patch" >/dev/null 2>&1 || { conflicts=$((conflicts+1)); note "  CONFLICT: reverse failed on a scratch copy"; }
  fi
  while IFS="$(printf '\t')" read -r act rel; do note "  plan: $act $rel"; done < "$tmp/plan"
  if [ "$conflicts" -gt 0 ]; then
    rm -rf "$tmp"
    note "NOT SAFE: $conflicts conflict(s). Nothing was changed. Merge by hand: read docs/patches/$id.patch, undo its hunks around the later edits, then record the result as a new change."
    exit 3
  fi
  if [ "$apply" -eq 0 ]; then
    rm -rf "$tmp"
    note "SAFE TO ROLL BACK '$id' ($touched_since path(s) changed later and will be merged). Nothing was changed. Run again with --apply to roll back."
    return 0
  fi
  # real rollback
  if [ -s "$tmp/mod.patch" ]; then
    patch -p1 -R -f -d "$ROOT" < "$tmp/mod.patch" || { rm -rf "$tmp"; die 5 "reverse patch failed during apply; inspect *.rej files next to the sources"; }
  fi
  while IFS="$(printf '\t')" read -r act rel; do
    case "$act" in
      remove) rm -f "$ROOT/$rel" ;;
      restore) mkdir -p "$ROOT/$(dirname "$rel")"; cp -p "$P/$id.before/$rel" "$ROOT/$rel" ;;
    esac
  done < "$tmp/plan"
  # verify: files untouched since the save must now match their before-hash exactly
  bad=0
  while IFS="$(printf '\t')" read -r state kind bh rel; do
    [ -n "$rel" ] || continue
    ah=$(awk -F '\t' -v p="$rel" '$3==p{print $1}' "$P/$id.after")
    [ "$ah" = "$bh" ] && continue
    cur=$(hash_file "$ROOT/$rel")
    if [ "$cur" = "$bh" ] && [ "$bh" = "-" ]; then note "  removed (created by this change): $rel"
    elif [ "$cur" = "$bh" ]; then note "  restored exactly: $rel"
    elif grep -qxF "$rel" "$tmp/mod.list"; then note "  merged (later edits kept): $rel"
    else note "  MISMATCH: $rel"; bad=$((bad+1)); fi
  done < "$P/$id.files"
  rm -rf "$tmp"
  printf '%s\n' "$(now)" > "$P/$id.rolledback"
  log_event "$id" "rollback applied ($touched_since merged, $bad mismatch)"
  [ "$bad" -eq 0 ] || die 5 "$bad file(s) do not match after rollback"
  note "ROLLED BACK '$id'. Next: rebuild and re-check; the live site is unchanged until a new deploy (site rollback = republish the previous deploy id). Write a STATUS log entry."
}

cmd_land() {
  apply=0; pf=""; id=""
  for a in "$@"; do
    case "$a" in --apply) apply=1 ;; *) if [ -z "$pf" ]; then pf="$a"; elif [ -z "$id" ]; then id="$a"; else die 1 "usage: land <patchfile> <id> [--apply]"; fi ;; esac
  done
  [ -n "$pf" ] && [ -n "$id" ] || die 1 "usage: land <patchfile> <id> [--apply]"
  check_id "$id"
  [ -f "$pf" ] || die 2 "no such patch file: $pf"
  [ -e "$P/$id.files" ] && die 2 "id '$id' already exists"
  freeze_check
  case "$pf" in /*) ;; *) pf="$PWD/$pf" ;; esac
  tmp=$(mktemp "${TMPDIR:-/tmp}/wgs-land.XXXXXX")
  awk '
    /^--- / { old=$0; sub(/^--- /,"",old); sub(/\t.*$/,"",old) }
    /^\+\+\+ / { nw=$0; sub(/^\+\+\+ /,"",nw); sub(/\t.*$/,"",nw);
                 p = (nw == "/dev/null") ? old : nw; sub(/^[^\/]*\//,"",p); print p }' "$pf" | LC_ALL=C sort -u > "$tmp"
  [ -s "$tmp" ] || { rm -f "$tmp"; die 2 "no file headers found in $pf (expected a unified diff with a/ b/ paths)"; }
  note "files in patch:"; sed 's/^/  /' "$tmp"
  while IFS= read -r rel; do
    protected "$rel" && { rm -f "$tmp"; die 2 "patch touches a journal file ($rel); write journal entries by hand instead"; }
  done < "$tmp"
  if ! patch -p1 -f --dry-run -d "$ROOT" < "$pf"; then
    rm -f "$tmp"
    note "NOT SAFE: the patch does not apply to the current tree (the sources changed since it was prepared). Nothing was changed. Re-prepare it against the current sources."
    exit 3
  fi
  if [ "$apply" -eq 0 ]; then rm -f "$tmp"; note "dry-run clean. Run again with --apply to land it as '$id'."; return 0; fi
  set -- ; while IFS= read -r rel; do set -- "$@" "$rel"; done < "$tmp"; rm -f "$tmp"
  cmd_begin "$id" "$@" >/dev/null || exit $?
  patch -p1 -f -E -d "$ROOT" < "$pf" || die 5 "patch failed during apply; inspect *.rej files; roll back with: rollback $id"
  log_event "$id" "land: applied $(basename "$pf")"
  cmd_save "$id"
}

# ---- main
while [ $# -gt 0 ]; do
  case "$1" in
    -h|--help) usage; exit 0 ;;
    --root) [ $# -ge 2 ] || die 1 "--root needs a directory"; ROOT="$2"; shift 2 ;;
    --force) FORCE=1; shift ;;
    *) break ;;
  esac
done
[ $# -ge 1 ] || { usage; exit 1; }
[ -d "$ROOT" ] || die 1 "project root not found: $ROOT"
ROOT=$(cd "$ROOT" && pwd)
P="$ROOT/docs/patches"
mkdir -p "$P"
cmd="$1"; shift
case "$cmd" in
  begin) cmd_begin "$@" ;;
  save) cmd_save "$@" ;;
  list) cmd_list ;;
  rollback) cmd_rollback "$@" ;;
  land) cmd_land "$@" ;;
  *) usage; exit 1 ;;
esac
