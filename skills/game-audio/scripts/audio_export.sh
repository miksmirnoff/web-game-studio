#!/bin/sh
# audio_export.sh - trim, loudness-normalize and encode approved game audio for the web.
#
# Purpose
#   Turn approved takes (audio/approved/) into web files with one loudness target:
#   - music: trim leading silence (-60 dBFS), two-pass ffmpeg loudnorm to the target LUFS and
#     true-peak ceiling (linear when possible; the script reports when loudnorm had to fall
#     back to dynamic mode, which compresses - then lower the target or accept it by ear);
#   - loop: a file rendered by loop_seam.py; never trimmed, plain linear gain only (dynamic
#     processing would change the seam), loop offset of each encoded file reported;
#   - sfx: trim leading silence, optional cut of very short sounds from the main transient
#     (--short), plain linear gain to the target, limited by the true-peak ceiling (transients
#     stay intact).
#   Then encode into one or more formats and measure every output with audio_check.py.
#
# Usage
#   audio_export.sh [--root DIR] --out DIR [--mode music|loop|sfx] [--lufs N] [--tp N] [--formats LIST]
#                   [--mono] [--short SECONDS] [--fade-ms N] [--no-trim] [--rate HZ]
#                   [--bitrate KBPS] [--force] [--dry-run] FILE...
#   --root DIR: project root; relative paths (--out, FILE) resolve from it (default: current dir).
#   Defaults: --mode music; --lufs -17.5 (music, loop) or -18 (sfx); --tp -1.5 (the export
#   ceiling; audio_check.py accepts <= -1.0 dBTP after encoding - the 0.5 dB is encoder headroom);
#   --formats mp3 (choose from mp3, m4a, webm, ogg, wav; comma-separated); --rate 48000;
#   bitrates: mp3 and m4a 128 kbit/s stereo / 96 mono, webm (Opus) 96 / 64, ogg q4.
#   Example (fictional game):
#     audio_export.sh --mode music --out game/public/audio/music audio/approved/music.title.mp3
#     audio_export.sh --mode loop --formats m4a,webm --out game/public/audio/music audio/approved/music.title.loop.wav
#     audio_export.sh --mode sfx --mono --short 0.2 --out audio/export/sfx audio/approved/ui.hover.mp3
#
# Inputs   any audio ffmpeg decodes.
# Outputs  DIR/<input name without extension>.<ext> per format (never overwritten without
#          --force); a temporary normalized WAV is deleted on exit. Prints one measurement line
#          per output. Content-hashed names and the sprite/manifest are the build's job
#          (game-build); this script only produces clean files.
# Dependencies  POSIX sh, ffmpeg with libmp3lame / aac / libopus / libvorbis as needed,
#          python3 (for audio_check.py next to this script). No network.
#          macOS: brew install ffmpeg. Debian/Ubuntu: apt install ffmpeg.
# Exit codes  0 all files exported; 1 an encode or measurement failed; 2 usage error or a
#          missing tool or encoder.

set -u

HERE=$(cd "$(dirname "$0")" && pwd)
CHECK="$HERE/audio_check.py"
LOOPS="$HERE/loop_seam.py"

usage() { awk 'NR == 1 { next } /^#/ { sub(/^# ?/, ""); print; next } { exit }' "$0"; }
die() { echo "audio_export: $1" >&2; exit "${2:-2}"; }

MODE=music; LUFS=""; TP=-1.5; FORMATS=mp3; MONO=0; SHORT=""; FADE_MS=15; TRIM=1
RATE=48000; BITRATE=""; FORCE=0; DRY=0; OUT=""; ROOT=.

while [ $# -gt 0 ]; do
  case "$1" in
    -h|--help) usage; exit 0 ;;
    --out) OUT=${2:-}; shift 2 ;;
    --root) ROOT=${2:-}; shift 2 ;;
    --mode) MODE=${2:-}; shift 2 ;;
    --lufs) LUFS=${2:-}; shift 2 ;;
    --tp) TP=${2:-}; shift 2 ;;
    --formats) FORMATS=${2:-}; shift 2 ;;
    --mono) MONO=1; shift ;;
    --short) SHORT=${2:-}; shift 2 ;;
    --fade-ms) FADE_MS=${2:-}; shift 2 ;;
    --no-trim) TRIM=0; shift ;;
    --rate) RATE=${2:-}; shift 2 ;;
    --bitrate) BITRATE=${2:-}; shift 2 ;;
    --force) FORCE=1; shift ;;
    --dry-run) DRY=1; shift ;;
    --) shift; break ;;
    -*) die "unknown option $1 (see --help)" ;;
    *) break ;;
  esac
done

cd "$ROOT" 2>/dev/null || die "--root $ROOT: no such directory"
[ -n "$OUT" ] || die "--out DIR is required (see --help)"
[ $# -gt 0 ] || die "no input files (see --help)"
case "$MODE" in music|loop|sfx) ;; *) die "--mode must be music, loop or sfx" ;; esac
[ -n "$LUFS" ] || { if [ "$MODE" = sfx ]; then LUFS=-18; else LUFS=-17.5; fi; }
[ "$MODE" = loop ] && TRIM=0
if [ -n "$SHORT" ] && [ "$MODE" != sfx ]; then die "--short is for --mode sfx only"; fi

command -v ffmpeg >/dev/null 2>&1 || die "ffmpeg not found (macOS: brew install ffmpeg; Debian/Ubuntu: apt install ffmpeg)"
command -v python3 >/dev/null 2>&1 || die "python3 not found"
[ -f "$CHECK" ] || die "audio_check.py not found next to this script"

ENCODERS=$(ffmpeg -hide_banner -encoders 2>/dev/null)
OLDIFS=$IFS; IFS=,
for f in $FORMATS; do
  case "$f" in
    mp3) echo "$ENCODERS" | grep -q libmp3lame || die "ffmpeg lacks libmp3lame (needed for mp3)" ;;
    m4a) echo "$ENCODERS" | grep -q ' aac ' || die "ffmpeg lacks the aac encoder (needed for m4a)" ;;
    webm) echo "$ENCODERS" | grep -q libopus || die "ffmpeg lacks libopus (needed for webm/Opus)" ;;
    ogg) echo "$ENCODERS" | grep -q libvorbis || die "ffmpeg lacks libvorbis (needed for ogg)" ;;
    wav) ;;
    *) die "unknown format $f (mp3, m4a, webm, ogg, wav)" ;;
  esac
done
IFS=$OLDIFS

TMP=$(mktemp -d "${TMPDIR:-/tmp}/audio_export.XXXXXX") || die "cannot create a temp folder"
trap 'rm -rf "$TMP"' EXIT INT TERM

run() {
  if [ "$DRY" = 1 ]; then printf '%s\n' "$*"; return 0; fi
  "$@"
}

# python3 -c helpers (floats in POSIX sh)
calc() { python3 -c "import sys; print(round($1, 3))"; }
field() { python3 "$CHECK" measure "$1" --field "$2"; }

[ "$DRY" = 1 ] || mkdir -p "$OUT" || die "cannot create $OUT"
FAIL=0
for IN in "$@"; do
  [ -f "$IN" ] || { echo "audio_export: no such file: $IN" >&2; FAIL=1; continue; }
  NAME=$(basename "$IN"); NAME=${NAME%.*}
  CH_OPT=""; [ "$MONO" = 1 ] && CH_OPT="-ac 1"
  CHANS=$(python3 "$CHECK" measure "$IN" --field channels) || { FAIL=1; continue; }
  [ "$MONO" = 1 ] && CHANS=1

  # 1. pre-filter: trim leading silence or cut from the transient
  PRE="anull"
  if [ -n "$SHORT" ]; then
    T0=$(field "$IN" transient_s); [ -n "$T0" ] || T0=0
    S0=$(calc "max(0.0, $T0 - 0.002)")
    FST=$(calc "max(0.0, $SHORT - $FADE_MS / 1000.0)")
    PRE="atrim=start=$S0:duration=$SHORT,asetpts=PTS-STARTPTS,afade=t=out:st=$FST:d=$(calc "$FADE_MS / 1000.0")"
  elif [ "$TRIM" = 1 ]; then
    L0=$(field "$IN" lead_s); [ -n "$L0" ] || L0=0
    S0=$(calc "max(0.0, $L0 - 0.001)")
    PRE="atrim=start=$S0,asetpts=PTS-STARTPTS"
  fi
  STAGE="$TMP/$NAME.stage.wav"
  # shellcheck disable=SC2086
  run ffmpeg -nostdin -v error -y -i "$IN" -af "$PRE" $CH_OPT -ar "$RATE" -c:a pcm_f32le "$STAGE" || { FAIL=1; continue; }

  # 2. loudness
  NORM="$TMP/$NAME.norm.wav"
  if [ "$DRY" = 1 ]; then
    echo "(dry run: measure $STAGE, then normalize to $LUFS LUFS / $TP dBTP)"
  elif [ "$MODE" = music ]; then
    P1=$(ffmpeg -nostdin -hide_banner -i "$STAGE" -af "loudnorm=I=$LUFS:TP=$TP:LRA=20:print_format=json" -f null - 2>&1)
    ARGS=$(printf '%s' "$P1" | python3 -c '
import json, sys
t = sys.stdin.read(); j = json.loads(t[t.rfind("{"):t.rfind("}") + 1])
print("measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s" % (
    j["input_i"], j["input_tp"], j["input_lra"], j["input_thresh"], j["target_offset"]))') \
      || { echo "audio_export: loudnorm pass 1 failed on $IN" >&2; FAIL=1; continue; }
    P2=$(ffmpeg -nostdin -hide_banner -y -i "$STAGE" -af "loudnorm=I=$LUFS:TP=$TP:LRA=20:$ARGS:linear=true:print_format=json" \
         -ar "$RATE" -c:a pcm_f32le "$NORM" 2>&1) || { echo "audio_export: loudnorm pass 2 failed on $IN" >&2; FAIL=1; continue; }
    KIND=$(printf '%s' "$P2" | python3 -c '
import json, sys
t = sys.stdin.read(); print(json.loads(t[t.rfind("{"):t.rfind("}") + 1]).get("normalization_type", "?"))')
    [ "$KIND" = dynamic ] && echo "note: $NAME - loudnorm used dynamic mode (the target needs more gain than the true-peak ceiling allows); it compresses slightly. Listen, or lower --lufs."
  else
    IL=$(field "$STAGE" lufs); ITP=$(field "$STAGE" true_peak_db)
    [ -n "$IL" ] || { echo "audio_export: cannot measure loudness of $IN" >&2; FAIL=1; continue; }
    [ -n "$ITP" ] || ITP=-99
    GAIN=$(calc "min($LUFS - ($IL), $TP - ($ITP) - 0.3)")
    LIMITED=$(calc "1 if ($LUFS - ($IL)) > ($TP - ($ITP) - 0.3) else 0")
    [ "$LIMITED" = 1 ] && echo "note: $NAME - gain limited by the true-peak ceiling; it ends below $LUFS LUFS."
    ffmpeg -nostdin -v error -y -i "$STAGE" -af "volume=${GAIN}dB" -c:a pcm_f32le "$NORM" || { FAIL=1; continue; }
  fi

  # 3. encode
  OLDIFS=$IFS; IFS=,
  for f in $FORMATS; do
    IFS=$OLDIFS
    DEST="$OUT/$NAME.$f"
    if [ -e "$DEST" ] && [ "$FORCE" = 0 ]; then
      echo "audio_export: $DEST exists (use --force)" >&2; FAIL=1; continue
    fi
    case "$f" in
      mp3) BR=${BITRATE:-$([ "$CHANS" = 1 ] && echo 96 || echo 128)}; ENC="-c:a libmp3lame -b:a ${BR}k" ;;
      m4a) BR=${BITRATE:-$([ "$CHANS" = 1 ] && echo 96 || echo 128)}; ENC="-c:a aac -b:a ${BR}k -movflags +faststart" ;;
      webm) BR=${BITRATE:-$([ "$CHANS" = 1 ] && echo 64 || echo 96)}; ENC="-c:a libopus -b:a ${BR}k" ;;
      ogg) ENC="-c:a libvorbis -q:a 4" ;;
      wav) ENC="-c:a pcm_s16le" ;;
    esac
    ER=$RATE; [ "$f" = webm ] && ER=48000
    # shellcheck disable=SC2086
    run ffmpeg -nostdin -v error -y -i "$NORM" $ENC -ar "$ER" "$DEST" || { echo "audio_export: encode failed: $DEST" >&2; FAIL=1; continue; }
    if [ "$DRY" = 0 ]; then
      python3 "$CHECK" measure "$DEST" || FAIL=1
      if [ "$MODE" = loop ] && [ "$f" != wav ]; then
        python3 "$LOOPS" offset "$NORM" "$DEST" || FAIL=1
      fi
    fi
    IFS=,
  done
  IFS=$OLDIFS
done

[ "$DRY" = 1 ] && echo "(dry run: nothing written)"
exit $FAIL
