#!/usr/bin/env bash
# predeploy.sh — the one-command release gate. Ends with READY or NOT READY.
#
# Purpose
#   A deploy is safe only when the exact sources were checked, the build that passed
#   is the build that ships, and nothing changed in between. This script:
#     1. refuses to start while another gate runs (lock per project) and waits while
#        any other headless browser is alive (one browser job at a time per machine);
#     2. keeps the machine awake (caffeinate on macOS) and logs power, load and sleep;
#     3. fingerprints the sources (fingerprint.py) before anything runs;
#     4. runs the configured checks: typecheck, lint, tests;
#     5. builds into a scratch folder OUTSIDE the project and writes its manifest;
#     6. re-fingerprints (a build that writes into the sources fails here);
#     7. checks links and host limits on the built copy (smoke.mjs links);
#     8. serves the built copy on 127.0.0.1 and plays it by clicks/taps in each
#        configured browser and viewport (smoke.mjs run; the steps open the URL with
#        ?test=1, and SMOKE_PROD=1 checks that the same build hides window.__game
#        without it);
#     9. walks every screen in the viewport matrix of the same tested build (with
#        ?test=1) and diffs against the accepted baseline (game-testing's
#        viewport_walk.mjs + visual_diff.py, via the config);
#    10. runs any custom stages from the config;
#    11. fingerprints the sources again: any difference from step 3 means NOT READY;
#    12. writes summary.txt / summary.json (and an optional markdown report).
#   A full gate took about two hours on a laptop in the source project. Run it with the
#   agent harness's background mode (not `cmd &`), on mains power, lid open.
#
# Usage
#   predeploy.sh [--root DIR] [--config FILE] [--stages "checks build links smoke walk"]
#                [--out DIR] [--report FILE] [--expect FP] [--no-wait] [--wait-max SEC]
#   predeploy.sh --help
#
#   --root DIR     project root (default: current directory)
#   --config FILE  default: <root>/game/predeploy.conf, else <root>/predeploy.conf.
#                  Copy templates/predeploy.conf from the game-release skill and edit it.
#                  The file is shell syntax and is sourced: it is project code, review it.
#                  Several hosts: one game/predeploy.<host>.conf each, passed with
#                  --config (same sources, same fingerprint; own HOST_PROFILE and smoke).
#   --stages LIST  override STAGES from the config (space or comma separated). Built-in:
#                  checks build links smoke walk; any other name runs STAGE_<name>_CMD.
#                  The fingerprint stages always run.
#   --out DIR      scratch folder for the build and evidence; must be OUTSIDE the project.
#                  Default: ${XDG_CACHE_HOME:-~/.cache}/web-game-studio/predeploy/<project>-<time>
#   --report FILE  also write a markdown report (e.g. reviews/YYYY-MM-DD_predeploy-<fp8>.md),
#                  path relative to the root; written after the final fingerprint.
#   --expect FP    the source fingerprint the run must start from (>= 8 hex chars). A
#                  mismatch stops at once: NOT READY, nothing else runs.
#   --no-wait      do not wait for other headless browsers or gates; exit 3 if busy.
#   --wait-max SEC how long to wait for a quiet machine (default WAIT_MAX or 1800).
#
# Inputs   the project tree; predeploy.conf; for the smoke and walk stages, Node 18+ and
#          Playwright (resolved from <root>/node_modules or <root>/game/node_modules; see
#          game-testing's setup).
# Outputs  <out>/build/ (the tested build — deploy THIS folder, byte for byte),
#          <out>/build-manifest.json, <out>/fp-start.json, <out>/fp-end.json,
#          <out>/logs/<stage>.log, <out>/smoke/, <out>/walk/, <out>/links.md,
#          <out>/stages.tsv, <out>/summary.txt, <out>/summary.json, optional --report.
#          The summary records fp_cmd: the exact fingerprint command the gate ran (with
#          an untouched predeploy.conf: fingerprint.py --root . source).
#          The last line of stdout and of summary.txt is the verdict:
#            READY <fp12> build <buildfp12> out <out>
#            READY <fp12> build <buildfp12> (partial: smoke, walk not run) out <out>
#            NOT READY <fp12> — <reasons>
#          INT or TERM stops the running stage (its whole process tree) and still writes
#          summary.txt / summary.json with "NOT READY — interrupted".
# Dependencies  bash 3.2+, python3 3.9+, node 18+ (smoke/links/walk), shasum or sha256sum.
#               macOS: caffeinate, pmset (optional). Linux: run it under
#               `systemd-inhibit --what=sleep predeploy.sh …` to keep the machine awake.
# Exit codes
#   0 READY   1 NOT READY   2 usage or config error   3 another gate or browser job is
#   running (with --no-wait, or after --wait-max)
# Contract with other tools
#   While this script runs, its command line contains "predeploy": `pgrep -fl predeploy`
#   (and game-journal's snapshot_patch.sh) treat the sources as frozen. Do not edit them.

set -u

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PLUGIN_SKILLS="$(cd "$SCRIPT_DIR/../.." && pwd)"
FP_PY="$SCRIPT_DIR/fingerprint.py"
SMOKE="$SCRIPT_DIR/smoke.mjs"
export PLUGIN_SKILLS

ROOT="."
CONFIG=""
STAGES_ARG=""
OUT=""
REPORT=""
EXPECT=""
NO_WAIT=0
WAIT_MAX_ARG=""

usage() { sed -n '2,/^set -u/p' "$0" | sed -e '/^set -u/d' -e 's/^# \{0,1\}//'; }
die() { code="$1"; shift; printf 'predeploy: %s\n' "$*" >&2; exit "$code"; }
ts() { date '+%Y-%m-%d %H:%M:%S %z'; }
say() { printf '[%s] %s\n' "$(date '+%H:%M:%S')" "$*"; }

while [ $# -gt 0 ]; do
  case "$1" in
    --root) ROOT="${2:-}"; shift 2 ;;
    --config) CONFIG="${2:-}"; shift 2 ;;
    --stages) STAGES_ARG="${2:-}"; shift 2 ;;
    --out) OUT="${2:-}"; shift 2 ;;
    --report) REPORT="${2:-}"; shift 2 ;;
    --expect) EXPECT="${2:-}"; shift 2 ;;
    --no-wait) NO_WAIT=1; shift ;;
    --wait-max) WAIT_MAX_ARG="${2:-}"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) die 2 "unknown argument: $1 (see --help)" ;;
  esac
done

[ -d "$ROOT" ] || die 2 "root not found: $ROOT"
if [ -n "$EXPECT" ]; then
  case "$EXPECT" in *[!0-9a-fA-F]*) die 2 "--expect needs hex characters only: $EXPECT" ;; esac
  [ "${#EXPECT}" -ge 8 ] || die 2 "--expect needs at least 8 hex characters (got ${#EXPECT})"
fi
ROOT="$(cd "$ROOT" && pwd -P)"
if [ -z "$CONFIG" ]; then
  if [ -f "$ROOT/game/predeploy.conf" ]; then CONFIG="$ROOT/game/predeploy.conf"
  elif [ -f "$ROOT/predeploy.conf" ]; then CONFIG="$ROOT/predeploy.conf"
  elif ls "$ROOT"/game/predeploy.*.conf >/dev/null 2>&1; then
    die 2 "host config(s) found ($(cd "$ROOT/game" && ls predeploy.*.conf | tr '\n' ' ' | sed 's/ $//')) — pass one with --config game/predeploy.<host>.conf"
  else die 2 "no predeploy.conf in $ROOT/game/ or $ROOT/ — copy templates/predeploy.conf from the game-release skill"; fi
fi
case "$CONFIG" in /*) ;; *) CONFIG="$ROOT/$CONFIG" ;; esac
[ -f "$CONFIG" ] || die 2 "config not found: $CONFIG"

# ---- defaults, then the project's config ---------------------------------------
GAME_DIR="game"; TYPECHECK_CMD=""; LINT_CMD=""; TEST_CMD=""; BUILD_CMD=""; STATIC_DIR=""
STATIC_EXCLUDE=""; DEV_BUILD_CMD=""; WALK_TARGET=""; FP_INCLUDE=""; FP_EXCLUDE=""; HOST_PROFILE="generic"
SMOKE_STEPS=""; SMOKE_BROWSERS="chromium"; SMOKE_VIEWPORTS="1300x750@2 844x390@3:touch"
SMOKE_PROD=1; SMOKE_ALLOW_HOSTS=""; SMOKE_IGNORE_CONSOLE=""; SMOKE_TIMEOUT=20000; COI=0
WALK_CMD=""; DIFF_CMD=""; BASELINE=""; STAGES="checks build links smoke walk"
BUSY_PATTERN="ms-playwright|headless_shell|chrome-headless-shell"; WAIT_MAX=1800
STOP_AFTER_BUILD_FAIL=1; NICE="nice -n 15"
# shellcheck disable=SC1090
. "$CONFIG" || die 2 "config failed to load: $CONFIG"
[ -n "$STAGES_ARG" ] && STAGES="$(printf '%s' "$STAGES_ARG" | tr ',' ' ')"
[ -n "$WAIT_MAX_ARG" ] && WAIT_MAX="$WAIT_MAX_ARG"
LEFTOVER_DEV=0
{ [ -n "$DEV_BUILD_CMD" ] || [ -n "$WALK_TARGET" ]; } && LEFTOVER_DEV=1
GAME_ABS="$ROOT/$GAME_DIR"; [ "$GAME_DIR" = "." ] && GAME_ABS="$ROOT"
[ -d "$GAME_ABS" ] || die 2 "GAME_DIR not found: $GAME_ABS"
command -v python3 >/dev/null 2>&1 || die 2 "python3 is required"

hash12() {
  if command -v shasum >/dev/null 2>&1; then printf '%s' "$1" | shasum -a 256 | cut -c1-12
  else printf '%s' "$1" | sha256sum | cut -c1-12; fi
}

# ---- scratch folder outside the project -----------------------------------------
STAMP="$(date '+%Y%m%d-%H%M%S')-$$"
if [ -z "$OUT" ]; then
  OUT="${WGS_PREDEPLOY_OUT:-${XDG_CACHE_HOME:-$HOME/.cache}/web-game-studio/predeploy}/$(basename "$ROOT")-$STAMP"
fi
mkdir -p "$OUT" || die 2 "cannot create $OUT"
OUT="$(cd "$OUT" && pwd -P)"
case "$OUT/" in "$ROOT"/*) rmdir "$OUT" 2>/dev/null; die 2 "--out must be outside the project ($OUT is inside $ROOT): the gate must not change the project" ;; esac
mkdir -p "$OUT/logs"
: > "$OUT/stages.tsv"

# ---- one gate per project, one browser job per machine ---------------------------
LOCK_BASE="${TMPDIR:-/tmp}"; LOCK_BASE="${LOCK_BASE%/}"
LOCK="$LOCK_BASE/wgs-predeploy-$(hash12 "$ROOT").lock"
SERVER_PIDS=""
CAF_PID=""
CHILD=""        # the running stage command (started in the background so a signal is not deferred)
CUR_STAGE="preflight"
SUMMARY_DONE=0
kill_tree() {   # $1 pid: stop the process and all its descendants, children first
  for c in $(pgrep -P "$1" 2>/dev/null); do kill_tree "$c"; done
  kill -TERM "$1" 2>/dev/null
}
cleanup() {
  [ -n "$CHILD" ] && kill_tree "$CHILD"
  for p in $SERVER_PIDS; do kill_tree "$p"; done
  [ -n "$CAF_PID" ] && kill "$CAF_PID" 2>/dev/null
  if [ -f "$LOCK/pid" ] && [ "$(cat "$LOCK/pid" 2>/dev/null)" = "$$" ]; then rm -rf "$LOCK"; fi
}
on_signal() {   # $1 INT|TERM: stop the stage now, still leave a summary behind
  trap '' INT TERM
  say "interrupted by SIG$1 during $CUR_STAGE — stopping it"
  [ -n "$CHILD" ] && kill_tree "$CHILD"; CHILD=""
  if [ "$SUMMARY_DONE" = 0 ] && [ -d "$OUT/logs" ] && type write_summary >/dev/null 2>&1; then
    printf '%s\t%s\t%s\t%s\n' "$CUR_STAGE" "INTERRUPTED" 0 "SIG$1" >> "$OUT/stages.tsv"
    REASONS="interrupted by SIG$1 during $CUR_STAGE — the gate did not finish${REASONS:+; $REASONS}"
    VERDICT="NOT READY"; FINAL="NOT READY ${FP12:-unknown} — interrupted (SIG$1 during $CUR_STAGE)"
    write_summary
  fi
  exit 130
}
trap cleanup EXIT
trap 'on_signal INT' INT
trap 'on_signal TERM' TERM

if ! mkdir "$LOCK" 2>/dev/null; then
  other="$(cat "$LOCK/pid" 2>/dev/null || echo)"
  if [ -n "$other" ] && kill -0 "$other" 2>/dev/null; then
    die 3 "another gate is running on this project (pid $other, $(cat "$LOCK/info" 2>/dev/null)); sources are frozen until it ends"
  fi
  rm -rf "$LOCK"; mkdir "$LOCK" 2>/dev/null || die 3 "cannot take the lock $LOCK"
fi
echo "$$" > "$LOCK/pid"
echo "root $ROOT since $(ts) out $OUT" > "$LOCK/info"

# The gate itself and its ancestors never count as "busy" (a parent command line may match).
SELF_PIDS="$$ $PPID"
_p="$PPID"; _i=0
while [ "$_i" -lt 12 ]; do
  _p="$(ps -o ppid= -p "$_p" 2>/dev/null | tr -d ' ')"
  { [ -z "$_p" ] || [ "$_p" -le 1 ]; } && break
  SELF_PIDS="$SELF_PIDS $_p"; _i=$((_i + 1))
done
busy_pids() {
  [ -n "$BUSY_PATTERN" ] || return 0
  # shellcheck disable=SC2046
  pgrep -f "$BUSY_PATTERN" 2>/dev/null | grep -v -x $(for p in $SELF_PIDS; do printf -- '-e %s ' "$p"; done)
}
busy_reason() {
  # Another project's gate, or any headless browser alive, means "not quiet".
  for l in "$LOCK_BASE"/wgs-predeploy-*.lock; do
    [ -d "$l" ] || continue
    [ "$l" = "$LOCK" ] && continue
    p="$(cat "$l/pid" 2>/dev/null || echo)"
    if [ -n "$p" ] && kill -0 "$p" 2>/dev/null; then echo "another gate (pid $p)"; return 0; fi
  done
  bp="$(busy_pids | head -2 | tr '\n' ' ')"
  if [ -n "$bp" ]; then
    # shellcheck disable=SC2086
    echo "headless browser alive: $(for p in $bp; do ps -o pid=,command= -p "$p" 2>/dev/null | cut -c1-120; done | tr '\n' ';')"; return 0
  fi
  return 1
}

START_TS="$(ts)"
START_SEC=$SECONDS
say "predeploy on $ROOT — out $OUT"
{
  echo "started $START_TS"
  echo "config $CONFIG"
  echo "uname $(uname -sm)"
  echo "load $(uptime 2>/dev/null | sed 's/.*load average[s]*: //')"
  if command -v pmset >/dev/null 2>&1; then echo "power $(pmset -g batt 2>/dev/null | head -1)"; fi
} > "$OUT/logs/preflight.log"
if command -v pmset >/dev/null 2>&1 && pmset -g batt 2>/dev/null | head -1 | grep -q "Battery Power"; then
  say "WARNING: on battery power — a laptop can sleep and stall the run for hours; plug in and keep the lid open"
fi
waited=0
while reason="$(busy_reason)"; do
  [ "$NO_WAIT" = 1 ] && die 3 "machine busy: $reason (use without --no-wait to wait)"
  [ "$waited" -ge "$WAIT_MAX" ] && die 3 "machine still busy after ${WAIT_MAX}s: $reason"
  [ $((waited % 60)) -eq 0 ] && say "waiting for a quiet machine: $reason"
  sleep 10; waited=$((waited + 10))
done
echo "waited_for_quiet_s $waited" >> "$OUT/logs/preflight.log"

if command -v caffeinate >/dev/null 2>&1; then
  caffeinate -dimsu -w $$ >/dev/null 2>&1 &
  CAF_PID=$!
  echo "keep_awake caffeinate pid $CAF_PID" >> "$OUT/logs/preflight.log"
else
  echo "keep_awake none (Linux: run under systemd-inhibit)" >> "$OUT/logs/preflight.log"
fi

# ---- helpers ---------------------------------------------------------------------
REASONS=""
NOT_CHECKED=""
add_reason() { REASONS="${REASONS}${REASONS:+; }$*"; }
add_nc() { NOT_CHECKED="${NOT_CHECKED}${NOT_CHECKED:+
}- $*"; }
[ "$LEFTOVER_DEV" = 1 ] && add_nc "DEV_BUILD_CMD/WALK_TARGET are no longer used: the gate walks the tested build with ?test=1 (remove them from $(basename "$CONFIG"))"
record() { printf '%s\t%s\t%s\t%s\n' "$1" "$2" "$3" "$4" >> "$OUT/stages.tsv"; say "$1: $2 (${3}s)${4:+ — $4}"; }

fp_args() {
  local IFS=' '   # the caller splits our output on newlines; split the config on spaces
  set --
  for i in $FP_INCLUDE; do set -- "$@" --include "$i"; done
  # fingerprint.py's default include is game/ (else the root): pass GAME_DIR only when it differs,
  # so an untouched config runs exactly `fingerprint.py --root . source`. GAME_DIR="." with a
  # game/ folder present: pass "." too, or the default would fingerprint game/ instead of the root.
  if [ -z "$FP_INCLUDE" ] && [ "$GAME_DIR" != "game" ] && { [ "$GAME_DIR" != "." ] || [ -d "$ROOT/game" ]; }; then set -- "$@" --include "$GAME_DIR"; fi
  for e in $FP_EXCLUDE; do set -- "$@" --exclude "$e"; done
  printf '%s\n' "$@"
}
FP_CMD="python3 <game-release>/scripts/fingerprint.py --root . source$(fp_args | tr '\n' ' ' | sed -e 's/ $//' -e 's/^./ &/')"
fingerprint_to() {  # $1 = output json; prints the full fingerprint
  # shellcheck disable=SC2046
  ( IFS='
'; python3 "$FP_PY" --root "$ROOT" source $(fp_args) --save "$1" ) | awk '/^fingerprint /{print $2}'
}

write_summary() {  # summary.txt + summary.json from the current state (also used after a signal)
  TOTAL=$((SECONDS - ${START_SEC:-0}))
  {
  echo "$VERDICT — release gate on sources ${FP12:-n/a}"
  echo
  echo "root        $ROOT"
  echo "started     ${START_TS:-n/a}"
  echo "finished    ${END_TS:-$(ts)} ($((TOTAL / 60)) min $((TOTAL % 60)) s)"
  echo "fp start    ${FP_START:-n/a}"
  echo "fp end      ${FP_END:-n/a}"
  echo "fp_cmd      ${FP_CMD:-}"
  echo "build       ${BFP:-n/a}"
  echo "build dir   ${BUILD_OUT:-n/a}"
  echo "manifest    $OUT/build-manifest.json"
  [ -f "$OUT/logs/build-manifest.log" ] && sed -En 's/^(files|bytes|largest)/build \1/p' "$OUT/logs/build-manifest.log"
  echo "sleep events during the run: ${SLEEPS:-n/a}"
  echo
  echo "Stages (name, status, seconds, note)"
  sed 's/^/  /' "$OUT/stages.tsv"
  echo
  echo "Not checked"
  printf '%s\n' "$NOT_CHECKED"
  echo
  echo "$FINAL"
  } > "$OUT/summary.txt"

  python3 - "$OUT" "$VERDICT" "${FP_START:-}" "${FP_END:-}" "${BFP:-}" "${START_TS:-}" "${END_TS:-$(ts)}" "$TOTAL" "${SLEEPS:-0}" "$REASONS" "$NOT_CHECKED" "${FP_CMD:-}" <<'PY' > "$OUT/summary.json"
import json, sys
out, verdict, fs, fe, bfp, st, et, total, sleeps, reasons, nc, fp_cmd = sys.argv[1:13]
stages = []
for line in open(f"{out}/stages.tsv", encoding="utf-8"):
    p = line.rstrip("\n").split("\t")
    if len(p) >= 3:
        stages.append({"stage": p[0], "status": p[1], "seconds": int(p[2] or 0), "note": p[3] if len(p) > 3 else ""})
print(json.dumps({"verdict": verdict, "fingerprint_start": fs, "fingerprint_end": fe, "fp_cmd": fp_cmd, "build": bfp,
                  "build_dir": f"{out}/build", "started": st, "finished": et, "seconds": int(total),
                  "sleep_events": int(sleeps or 0), "reasons": [r for r in reasons.split("; ") if r],
                  "not_checked": [x[2:] for x in nc.splitlines() if x.startswith("- ")],
                  "stages": stages}, indent=1))
PY
  SUMMARY_DONE=1
}

run_cmd() {  # $1 stage-name $2 dir $3 command
  log="$OUT/logs/$1.log"
  t0=$SECONDS
  CUR_STAGE="$1"
  echo "\$ $3" > "$log"; echo "started $(ts)" >> "$log"
  # In the background + wait: bash defers a trap until a foreground child exits, but not `wait`.
  ( cd "$2" && $NICE bash -c "$3" ) >> "$log" 2>&1 &
  CHILD=$!; wait "$CHILD"; rc=$?; CHILD=""
  echo "finished $(ts) exit $rc" >> "$log"
  LAST_DUR=$((SECONDS - t0))
  return $rc
}

export ROOT GAME_DIR OUT

# ---- fingerprint before -------------------------------------------------------------
FP_START="$(fingerprint_to "$OUT/fp-start.json")"
[ -n "$FP_START" ] || die 2 "fingerprint failed (see fingerprint.py --help; check FP_INCLUDE)"
FP_COUNT="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1])).get("count", ""))' "$OUT/fp-start.json" 2>/dev/null)"
[ "$FP_COUNT" = "0" ] && die 2 "source fingerprint covers 0 files (check GAME_DIR / FP_INCLUDE)"
FP12="$(printf '%s' "$FP_START" | cut -c1-12)"
echo "fp $FP_START since $START_TS out $OUT" > "$LOCK/info"
record fingerprint-start PASS 0 "$FP12"
if [ -n "$EXPECT" ]; then
  exp="$(printf '%s' "$EXPECT" | tr 'A-F' 'a-f')"
  case "$FP_START" in
    "$exp"*) record expect PASS 0 "matches $EXPECT" ;;
    *) record expect FAIL 0 "sources are $FP12, expected $EXPECT"
       add_reason "sources differ from the expected fingerprint $EXPECT — not started"
       STAGES="" ;;
  esac
fi

BUILD_OUT="$OUT/build"
BUILD_OK=0
URL=""
STATIC_EXCLUDED=""
export BUILD_OUT

has_stage() { case " $STAGES " in *" $1 "*) return 0 ;; esac; return 1; }

SERVED_URL=""
serve_dir() {  # $1 dir $2 name -> sets SERVED_URL (not a subshell: the pid must be kept)
  pf="$OUT/$2.port"; rm -f "$pf"; SERVED_URL=""
  if [ "$COI" = 1 ]; then node "$SMOKE" serve --dir "$1" --port-file "$pf" --coi > "$OUT/logs/serve-$2.log" 2>&1 &
  else node "$SMOKE" serve --dir "$1" --port-file "$pf" > "$OUT/logs/serve-$2.log" 2>&1 &
  fi
  SERVER_PIDS="$SERVER_PIDS $!"
  i=0; while [ ! -s "$pf" ] && [ $i -lt 50 ]; do sleep 0.2; i=$((i + 1)); done
  [ -s "$pf" ] && SERVED_URL="http://127.0.0.1:$(cat "$pf")/"
}

# ---- checks -------------------------------------------------------------------------
if has_stage checks; then
  for pair in "typecheck:TYPECHECK_CMD" "lint:LINT_CMD" "test:TEST_CMD"; do
    name="${pair%%:*}"; var="${pair#*:}"; eval "cmd=\${$var}"
    if [ -z "$cmd" ]; then record "$name" SKIPPED 0 "not configured ($var)"; add_nc "$name — not configured"; continue; fi
    if run_cmd "$name" "$GAME_ABS" "$cmd"; then record "$name" PASS "$LAST_DUR" ""
    else record "$name" FAIL "$LAST_DUR" "see logs/$name.log"; add_reason "$name failed"; fi
  done
fi

# ---- build outside the project ------------------------------------------------------
if has_stage build; then
  pre_build="$(fingerprint_to "$OUT/fp-before-build.json")"
  rm -rf "$BUILD_OUT"; mkdir -p "$BUILD_OUT"
  if [ -n "$BUILD_CMD" ]; then
    run_cmd build "$GAME_ABS" "$BUILD_CMD"; rc=$?
  else
    src="$ROOT/${STATIC_DIR:-$GAME_DIR}"
    t0=$SECONDS; CUR_STAGE="build"
    echo "static copy of $src (no BUILD_CMD)" > "$OUT/logs/build.log"
    # The tested build is what players get: never ship test evidence, tools, configs or notes.
    # A copy of the project root also leaves out the studio folders (as fingerprint.py does).
    ROOTCOPY=0; [ -d "$src" ] && [ "$(cd "$src" && pwd -P)" = "$ROOT" ] && ROOTCOPY=1
    python3 - "$src" "$BUILD_OUT" "$STATIC_EXCLUDE" "$ROOTCOPY" >> "$OUT/logs/build.log" 2>&1 <<'PY'
import fnmatch, os, shutil, sys
src, dst, extra = sys.argv[1], sys.argv[2], sys.argv[3].split()
TOP = {"tests", "tools", "releases", "node_modules", ".git"}
ROOT_ONLY = {"docs", "design", "art", "audio", "reviews"} if sys.argv[4] == "1" else set()
JUNK = {".DS_Store", "Thumbs.db", "desktop.ini", "node_modules", ".git"}
def skip(rel):
    parts = rel.split("/")
    if parts[0] in TOP and len(parts) >= 1 and os.path.isdir(os.path.join(src, parts[0])): return "default"
    if parts[0] in ROOT_ONLY and os.path.isdir(os.path.join(src, parts[0])): return "default (project root)"
    if len(parts) == 1 and (fnmatch.fnmatch(parts[0], "predeploy*.conf") or parts[0].lower().endswith(".md")): return "default"
    if any(p in JUNK for p in parts): return "default"
    for pat in extra:
        p = pat.strip("/")
        if rel == p or rel.startswith(p + "/") or fnmatch.fnmatch(rel, p): return "STATIC_EXCLUDE"
    return None
excluded = {}
for dirpath, dirnames, filenames in os.walk(src):
    reld = os.path.relpath(dirpath, src).replace(os.sep, "/")
    reld = "" if reld == "." else reld + "/"
    keep = []
    for d in sorted(dirnames):
        why = skip(reld + d)
        if why:
            n = sum(len(f) for _, _, f in os.walk(os.path.join(dirpath, d)))
            excluded[reld + d + "/"] = (why, n)
        else: keep.append(d)
    dirnames[:] = keep
    for f in sorted(filenames):
        rel = reld + f
        why = skip(rel)
        if why: excluded[rel] = (why, 1); continue
        os.makedirs(os.path.join(dst, reld), exist_ok=True)
        shutil.copy2(os.path.join(dirpath, f), os.path.join(dst, rel), follow_symlinks=False)
for rel, (why, n) in sorted(excluded.items()):
    print(f"excluded {rel} ({n} file{'s' if n != 1 else ''}; {why})")
PY
    rc=$?; LAST_DUR=$((SECONDS - t0))
    STATIC_EXCLUDED="$(awk '/^excluded /{print $2}' "$OUT/logs/build.log" | tr '\n' ' ' | sed 's/ $//')"
  fi
  if [ "$rc" -ne 0 ]; then record build FAIL "$LAST_DUR" "see logs/build.log"; add_reason "build failed"
  elif [ ! -f "$BUILD_OUT/index.html" ]; then record build FAIL "$LAST_DUR" "no index.html at the root of the build"; add_reason "build has no index.html (does BUILD_CMD write to \$BUILD_OUT?)"
  else
    python3 "$FP_PY" build "$BUILD_OUT" --out "$OUT/build-manifest.json" > "$OUT/logs/build-manifest.log" 2>&1
    BFP="$(awk '/^build /{print $2}' "$OUT/logs/build-manifest.log")"
    record build PASS "$LAST_DUR" "build ${BFP%"${BFP#????????????}"}, $(awk '/^files /{print $2}' "$OUT/logs/build-manifest.log") files, $(awk '/^bytes /{print $2}' "$OUT/logs/build-manifest.log") bytes${STATIC_EXCLUDED:+; static copy left out: $STATIC_EXCLUDED}"
    BUILD_OK=1
  fi
  mid="$(fingerprint_to "$OUT/fp-after-build.json")"
  if [ "$mid" != "$pre_build" ]; then
    record build-left-sources-alone FAIL 0 "the build changed source files"
    add_reason "the build command changed source files (generated files inside the sources? exclude them with FP_EXCLUDE or write them elsewhere)"
    python3 "$FP_PY" diff "$OUT/fp-before-build.json" "$OUT/fp-after-build.json" > "$OUT/logs/build-changed-sources.log" 2>&1
  fi
fi
if [ "$BUILD_OK" != 1 ] && [ -d "$BUILD_OUT" ] && [ -f "$BUILD_OUT/index.html" ] && ! has_stage build; then BUILD_OK=1; fi

needs_build() {  # $1 stage
  if [ "$BUILD_OK" != 1 ]; then record "$1" "NOT RUN" 0 "no tested build"; add_reason "$1 not run (no build)"; return 1; fi
  return 0
}

# ---- links and host limits ---------------------------------------------------------
if has_stage links && needs_build links; then
  t0=$SECONDS
  node "$SMOKE" links --dir "$BUILD_OUT" --host "$HOST_PROFILE" --out "$OUT/links.md" > "$OUT/logs/links.log" 2>&1
  rc=$?
  if [ $rc -eq 0 ]; then record links PASS $((SECONDS - t0)) "host profile $HOST_PROFILE"
  else record links FAIL $((SECONDS - t0)) "see links.md"; add_reason "link or host-limit errors"; fi
  add_nc "targets of outbound links (listed in links.md, never visited)"
fi

# ---- serve the tested build ---------------------------------------------------------
if { has_stage smoke || has_stage walk; } && [ "$BUILD_OK" = 1 ]; then
  command -v node >/dev/null 2>&1 || die 2 "node is required for the smoke and walk stages"
  serve_dir "$BUILD_OUT" build; URL="$SERVED_URL"
  [ -n "$URL" ] || add_reason "could not serve the build (see logs/serve-build.log)"
fi
export URL

# ---- smoke by real input -------------------------------------------------------------
if has_stage smoke && needs_build smoke; then
  set -- run --root "$ROOT" --url "$URL" --out "$OUT/smoke" --manifest "$OUT/build-manifest.json" --playwright "$GAME_ABS" --timeout "$SMOKE_TIMEOUT"
  for b in $SMOKE_BROWSERS; do set -- "$@" --browser "$b"; done
  for v in $SMOKE_VIEWPORTS; do set -- "$@" --viewport "$v"; done
  for h in $SMOKE_ALLOW_HOSTS; do set -- "$@" --allow-host "$h"; done
  [ -n "$SMOKE_STEPS" ] && set -- "$@" --steps "$ROOT/$SMOKE_STEPS"
  [ "$SMOKE_PROD" = 1 ] && set -- "$@" --prod
  [ -n "$SMOKE_IGNORE_CONSOLE" ] && set -- "$@" --ignore-console "$SMOKE_IGNORE_CONSOLE"
  t0=$SECONDS; CUR_STAGE="smoke"
  echo "started $(ts)" > "$OUT/logs/smoke.log"
  $NICE node "$SMOKE" "$@" >> "$OUT/logs/smoke.log" 2>&1 &
  CHILD=$!; wait "$CHILD"; rc=$?; CHILD=""
  echo "finished $(ts) exit $rc" >> "$OUT/logs/smoke.log"
  case $rc in
    0) record smoke PASS $((SECONDS - t0)) "$SMOKE_BROWSERS × $SMOKE_VIEWPORTS" ;;
    1) record smoke FAIL $((SECONDS - t0)) "see smoke/report.md"; add_reason "smoke failed" ;;
    *) record smoke FAIL $((SECONDS - t0)) "could not run (Playwright missing or game never ready) — logs/smoke.log"; add_reason "smoke could not run" ;;
  esac
  [ -z "$SMOKE_STEPS" ] && add_nc "player flows beyond load + idle (no SMOKE_STEPS file)"
  [ "$SMOKE_PROD" = 1 ] || add_nc "that the build hides window.__game without ?test=1 (SMOKE_PROD=0)"
fi

# ---- walk the viewport matrix against the baseline -----------------------------------
if has_stage walk && needs_build walk; then
  if [ -z "$WALK_CMD" ]; then
    record walk SKIPPED 0 "not configured (WALK_CMD)"; add_nc "screen walk across the viewport matrix — not configured"
  else
    STAGE_OUT="$OUT/walk"; mkdir -p "$STAGE_OUT"
    WURL="$URL"   # the tested build; the walk adds ?test=1 itself
    BASELINE_ABS=""; [ -n "$BASELINE" ] && BASELINE_ABS="$ROOT/$BASELINE"
    if URL="$WURL" STAGE_OUT="$STAGE_OUT" BASELINE="$BASELINE_ABS" run_cmd walk "$ROOT" "$WALK_CMD"; then
      if [ -n "$DIFF_CMD" ]; then
        d0=$LAST_DUR
        URL="$WURL" STAGE_OUT="$STAGE_OUT" BASELINE="$BASELINE_ABS" run_cmd walk-diff "$ROOT" "$DIFF_CMD"; drc=$?
        if [ "$drc" -eq 0 ]; then
          record walk PASS $((d0 + LAST_DUR)) "no new flags against the baseline"
        elif [ "$drc" -eq 2 ]; then
          record walk FAIL $((d0 + LAST_DUR)) "could not compare with the baseline (visual_diff exit 2) — see logs/walk-diff.log"
          add_reason "walk could not be compared with the baseline (missing or unreadable baseline?)"
        else
          record walk FLAGS $((d0 + LAST_DUR)) "new flags vs baseline — triage each (expected / artifact / defect); see logs/walk-diff.log"
          add_reason "walk flags to triage (GATE-BASELINE)"
        fi
      else
        record walk PASS "$LAST_DUR" "walk ran; no DIFF_CMD, so nothing was compared with a baseline"
        add_nc "comparison with the visual baseline (DIFF_CMD not configured)"
      fi
    else
      record walk FAIL "$LAST_DUR" "a failed step, an error or new layout flags — read walk/walk.md and logs/walk.log"
      add_reason "walk failed or found new layout flags (triage each; a baseline change needs GATE-BASELINE)"
      [ -n "$DIFF_CMD" ] && add_nc "pixel comparison with the visual baseline (DIFF_CMD not run: the walk failed first)"
    fi
  fi
fi

# ---- custom stages -----------------------------------------------------------------
for s in $STAGES; do
  case "$s" in checks|build|links|smoke|walk) continue ;; esac
  var="STAGE_${s}_CMD"; eval "cmd=\${$var:-}"
  if [ -z "$cmd" ]; then record "$s" FAIL 0 "unknown stage (no $var in the config)"; add_reason "stage $s has no command"; continue; fi
  STAGE_OUT="$OUT/$s"; mkdir -p "$STAGE_OUT"
  if URL="$URL" STAGE_OUT="$STAGE_OUT" run_cmd "$s" "$ROOT" "$cmd"; then record "$s" PASS "$LAST_DUR" ""
  else record "$s" FAIL "$LAST_DUR" "see logs/$s.log"; add_reason "$s failed"; fi
done

for p in $SERVER_PIDS; do kill_tree "$p"; done; SERVER_PIDS=""
CUR_STAGE="fingerprint-end"

# Built-in stages left out of STAGES / --stages: a READY must not hide them.
for s in checks build links smoke walk; do
  has_stage "$s" || add_nc "$s — stage not run (not in STAGES or --stages)"
done

# ---- fingerprint after -----------------------------------------------------------------
FP_END="$(fingerprint_to "$OUT/fp-end.json")"
if [ "$FP_END" = "$FP_START" ]; then record fingerprint-end PASS 0 "unchanged $FP12"
else
  record fingerprint-end FAIL 0 "sources changed during the run"
  python3 "$FP_PY" diff "$OUT/fp-start.json" "$OUT/fp-end.json" > "$OUT/logs/sources-changed.log" 2>&1
  add_reason "sources changed during the run (see logs/sources-changed.log) — the checks no longer apply; queue edits and re-run"
fi

END_TS="$(ts)"
TOTAL=$((SECONDS - START_SEC))
SLEEPS=0
if command -v pmset >/dev/null 2>&1; then
  s19="$(printf '%s' "$START_TS" | cut -c1-19)"
  SLEEPS="$(pmset -g log 2>/dev/null | awk -v s="$s19" 'substr($0,1,19) >= s && $4 == "Sleep" {n++} END {print n+0}')"
fi

add_nc "sound by ear (browsers are muted under automation)"
add_nc "a real iPhone and a real Android phone (desktop WebKit misses GPU-process loss, audio unlock and safe areas)"
add_nc "the live host: headers, password wall, CDN behavior — checked after the deploy"
add_nc "smoothness and GPU-only effects (headless rendering is not a GPU browser)"

if [ -z "$REASONS" ]; then VERDICT="READY"; else VERDICT="NOT READY"; fi
BFP12=""; [ -n "${BFP:-}" ] && BFP12="$(printf '%s' "$BFP" | cut -c1-12)"
PARTIAL=""; for s in smoke walk; do has_stage "$s" || PARTIAL="$PARTIAL${PARTIAL:+, }$s"; done
if [ "$VERDICT" = READY ]; then FINAL="READY $FP12 build $BFP12${PARTIAL:+ (partial: $PARTIAL not run)} out $OUT"; else FINAL="NOT READY $FP12 — $REASONS"; fi

write_summary

if [ -n "$REPORT" ]; then
  case "$REPORT" in /*) RP="$REPORT" ;; *) RP="$ROOT/$REPORT" ;; esac
  mkdir -p "$(dirname "$RP")"
  {
    echo "# Pre-deploy gate — $VERDICT — sources \`$FP12\`"
    echo
    echo "$FINAL"
    echo
    echo "- Started $START_TS, finished $END_TS ($((TOTAL / 60)) min); sleep events: $SLEEPS"
    echo "- Source fingerprint start \`$FP_START\`, end \`${FP_END:-n/a}\`"
    echo "- Fingerprint command (fp_cmd): \`$FP_CMD\` — run it from the project root to compare"
    echo "- Tested build \`${BFP:-n/a}\` in \`$BUILD_OUT\` (deploy this folder byte for byte)"
    echo "- Evidence: \`$OUT\` (copy what the report cites into \`reviews/<date>_predeploy-$(printf "%s" "$FP_START" | cut -c1-8)/\`)"
    echo
    echo "| Stage | Status | Seconds | Note |"
    echo "|---|---|---|---|"
    awk -F'\t' '{printf "| %s | %s | %s | %s |\n", $1, $2, $3, $4}' "$OUT/stages.tsv"
    echo
    echo "## Flags (triage each: expected / artifact / defect)"
    echo
    echo "| # | Viewport | Screen | Flag | Class | Evidence | Note |"
    echo "|---|---|---|---|---|---|---|"
    echo
    echo "## Checked / Not checked"
    echo
    echo "Not checked:"
    printf '%s\n' "$NOT_CHECKED"
  } > "$RP"
fi

echo
cat "$OUT/summary.txt" | sed -n '/^Stages/,$p'
[ "$VERDICT" = READY ] && exit 0
exit 1
