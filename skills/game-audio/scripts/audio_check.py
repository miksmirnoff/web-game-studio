#!/usr/bin/env python3
"""audio_check.py - measure game audio files, gate them on numbers, loudness-match review pages.

Purpose
    Numbers catch defects; only the user's ears approve. This script finds the defects:
    integrated loudness (LUFS), true peak, sample peak, clipping, DC offset, leading and
    trailing silence, the main transient, tail level, how a track ends (cut or fade),
    duration, channels, sample rate, codec, and (with --bands) the share of energy above
    300 Hz (audible on phone speakers) and above 6 kHz (hiss and fatigue on frequent sounds).
    It also writes loudness-matching gains into a review-page manifest so the user does not
    pick the louder take by accident.

Usage (global option before the command: --root DIR = project root, default the current
directory; relative paths resolve from it)
    audio_check.py [--root .] measure FILE... [--json] [--bands] [--field NAME]
    audio_check.py check FILE... --profile music|loop|sfx [--lufs -17.5] [--lufs-tol 1.5]
                   [--tp-max -1.0] [--lead-max S] [--min-dur S] [--max-dur S]
                   [--channels N] [--end-max-db -20] [--json]
    audio_check.py match MANIFEST.json (-o OUT.json | --in-place) [--target LUFS] [--labels]

    measure  one line per file (or JSON with --json). --field prints one bare value for one
             file (used by audio_export.sh), e.g. --field lead_s.
    check    pass/fail per file against a profile; exit 1 if any file fails.
               music: LUFS target -17.5 +/-1.5, true peak <= -1.0 dBTP, lead silence <= 0.05 s,
                      no clipping.
               loop:  as music, lead silence <= 0.01 s (a rendered loop starts on the music).
               sfx:   true peak <= -1.0 dBTP, lead silence <= 0.02 s, no clipping, the last
                      1 ms at least 20 dB under the peak (the tail decays or fades instead of
                      being cut - a cut end clicks). LUFS is checked only when --lufs is
                      given (SFX levels differ by role).
             Every threshold can be overridden by its flag.
    match    for every audio item of a review_page.py manifest (game-asset-generation):
             reference = --target LUFS if given, else the item's "current" sound, else take A.
             Writes "gain_db" per variant and "current_gain_db", so the page plays all takes
             at the reference loudness. --labels appends measured facts to each variant's
             "note" (length, LUFS, true peak, ending) - information for the user, never a veto.

Inputs
    Any audio file ffmpeg can decode (mp3, m4a/aac, ogg/opus, webm, wav, flac).

Outputs
    stdout (text or JSON); for match, a manifest file. Nothing else is written.

Notes
    - Clips shorter than the 400 ms loudness window are padded with silence to 3 s before
      measuring (unpadded, a 50 ms clip measures "nan"). Padding does not change the gated
      integrated value of longer files, but a very short clip reads lower than it sounds:
      compare short SFX with each other, not with music.
    - Start = first 1 ms window above -60 dBFS (a -45 dB threshold found a wrong start in the
      source project: 1.13 s instead of 0.50 s). Transient = first sample within 20 dB of peak.
    - Clipping = two or more consecutive samples at >= 0.999 full scale in one channel.

Dependencies
    Python 3.9+ standard library; ffmpeg and ffprobe on PATH. No network.

Exit codes
    0 ok / all passed; 1 at least one file failed a check; 2 usage error, missing tool,
    unreadable file or bad manifest.
"""

import argparse
import array
import json
import math
import operator
import os
import re
import shutil
import subprocess
import sys

SILENCE_DB = -60.0
PROFILES = {
    "music": {"lufs": -17.5, "lufs_tol": 1.5, "tp_max": -1.0, "lead_max": 0.05, "end_max_db": None},
    "loop": {"lufs": -17.5, "lufs_tol": 1.5, "tp_max": -1.0, "lead_max": 0.01, "end_max_db": None},
    "sfx": {"lufs": None, "lufs_tol": 1.5, "tp_max": -1.0, "lead_max": 0.02, "end_max_db": -20.0},
}


def die(msg, code=2):
    sys.stderr.write("audio_check: %s\n" % msg)
    sys.exit(code)


def need_tools():
    for t in ("ffmpeg", "ffprobe"):
        if not shutil.which(t):
            die("%s not found on PATH (install ffmpeg: macOS 'brew install ffmpeg', "
                "Debian/Ubuntu 'apt install ffmpeg', Windows 'winget install ffmpeg')" % t)


def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return p.returncode, p.stdout, p.stderr.decode("utf-8", "replace")


def probe(path):
    code, out, err = run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
                          "stream=codec_name,sample_rate,channels,bit_rate:format=duration,bit_rate",
                          "-of", "json", path])
    if code != 0:
        die("cannot read %s: %s" % (path, err.strip().splitlines()[-1] if err.strip() else "ffprobe failed"))
    data = json.loads(out.decode("utf-8") or "{}")
    streams = data.get("streams") or []
    if not streams:
        die("no audio stream in %s" % path)
    s = streams[0]
    fmt = data.get("format") or {}
    br = s.get("bit_rate") or fmt.get("bit_rate")
    return {
        "codec": s.get("codec_name"),
        "sample_rate": int(s.get("sample_rate") or 0),
        "channels": int(s.get("channels") or 0),
        "bitrate_kbps": round(int(br) / 1000) if br and str(br).isdigit() else None,
        "duration_probe": float(fmt.get("duration") or 0.0),
    }


def loudness(path):
    code, _, err = run(["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-i", path, "-af",
                        "apad=whole_dur=3,ebur128=peak=true", "-f", "null", "-"])
    if code != 0:
        die("ffmpeg could not measure %s" % path)
    tail = err[err.rfind("Summary:"):] if "Summary:" in err else err
    m_i = re.search(r"I:\s+(-?[\d.]+|-?inf|nan)\s+LUFS", tail)
    m_tp = re.search(r"True peak:\s+Peak:\s+(-?[\d.]+|-?inf)\s+dBFS", tail, re.S)
    m_lra = re.search(r"LRA:\s+(-?[\d.]+)\s+LU", tail)

    def num(m):
        if not m:
            return None
        try:
            v = float(m.group(1))
        except ValueError:
            return None
        return None if math.isnan(v) or math.isinf(v) else round(v, 2)
    return num(m_i), num(m_tp), num(m_lra)


def decode(path, channels, rate=None, af=None):
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-i", path]
    if af:
        cmd += ["-af", af]
    cmd += ["-f", "f32le", "-acodec", "pcm_f32le", "-ac", str(channels)]
    if rate:
        cmd += ["-ar", str(rate)]
    cmd += ["-"]
    code, out, err = run(cmd)
    if code != 0:
        die("ffmpeg could not decode %s: %s" % (path, err.strip()))
    a = array.array("f")
    a.frombytes(out[: len(out) - len(out) % 4])
    if sys.byteorder == "big":
        a.byteswap()
    return a


def db(x):
    return round(20 * math.log10(x), 2) if x > 0 else None


def power(seg):
    n = len(seg)
    return sum(map(operator.mul, seg, seg)) / n if n else 0.0


def rms_db(seg):
    p = power(seg)
    return round(10 * math.log10(p), 2) if p > 0 else None


def peak_abs(seg):
    return max(max(seg), -min(seg)) if len(seg) else 0.0


def clip_count(a, ch, thr=0.999):
    if peak_abs(a) < thr:
        return 0
    count = 0
    for c in range(ch):
        run_len = 0
        for x in a[c::ch]:
            if x >= thr or x <= -thr:
                run_len += 1
                if run_len == 2:
                    count += 2
                elif run_len > 2:
                    count += 1
            else:
                run_len = 0
    return count


def measure(path, bands=False):
    if not os.path.isfile(path):
        die("no such file: %s" % path)
    info = probe(path)
    ch, sr = info["channels"], info["sample_rate"]
    a = decode(path, ch)
    frames = len(a) // ch if ch else 0
    dur = frames / float(sr) if sr else 0.0
    lufs, tp, lra = loudness(path)
    pk = peak_abs(a)
    thr = 10 ** (SILENCE_DB / 20.0)
    w = max(1, int(sr * 0.001)) * ch
    lead = None
    for i in range(0, len(a), w):
        if peak_abs(a[i:i + w]) >= thr:
            lead = i // ch / float(sr)
            break
    trail = None
    if lead is not None:
        j = len(a)
        while j > 0:
            if peak_abs(a[max(0, j - w):j]) >= thr:
                break
            j -= w
        trail = max(0.0, (len(a) - j) // ch / float(sr))
    transient = None
    if pk > 0:
        t_thr = pk * 0.1  # within 20 dB of peak
        for i, x in enumerate(a):
            if x >= t_thr or x <= -t_thr:
                transient = (i // ch) / float(sr)
                break
    overall = rms_db(a)
    last = lambda sec: a[max(0, len(a) - int(sr * sec) * ch):]
    tail02 = rms_db(last(0.2))
    end20 = db(peak_abs(last(0.02)))
    end1 = peak_abs(last(0.001))
    end1_rel = round(20 * math.log10(end1 / pk), 2) if end1 > 0 and pk > 0 else -120.0
    sound_end = len(a) - int((trail or 0) * sr) * ch
    end_half = a[max(0, sound_end - int(sr * 0.5) * ch):sound_end]
    rel = (rms_db(end_half) - overall) if (overall is not None and rms_db(end_half) is not None) else None
    ending = None
    if rel is not None and (sound_end // ch) / float(sr) - (lead or 0) >= 3.0:  # music-length sounds only
        ending = "cut" if rel >= -12 and (trail or 0) < 0.25 else "fade"
    res = {
        "file": path, "duration_s": round(dur, 3), "channels": ch, "sample_rate": sr,
        "codec": info["codec"], "bitrate_kbps": info["bitrate_kbps"],
        "lufs": lufs, "lra": lra, "true_peak_db": tp, "sample_peak_db": db(pk),
        "clipped_samples": clip_count(a, ch), "dc_offset": round(math.fsum(a) / len(a), 5) if len(a) else 0.0,
        "lead_s": round(lead, 4) if lead is not None else None,
        "trail_s": round(trail, 4) if trail is not None else None,
        "transient_s": round(transient, 4) if transient is not None else None,
        "rms_db": overall, "tail_200ms_db": tail02, "end_20ms_peak_db": end20, "end_1ms_rel_db": end1_rel,
        "ending": ending, "ending_rel_db": round(rel, 2) if rel is not None else None,
        "silent": lead is None,
    }
    if bands:
        full = power(decode(path, 1))
        for name, hp in (("share_above_300hz", 300), ("share_above_6khz", 6000)):
            # 4th-order Butterworth high-pass (two biquads, Q 0.5412 and 1.3066)
            p = power(decode(path, 1, af="highpass=f=%d:width_type=q:width=0.5412,"
                                         "highpass=f=%d:width_type=q:width=1.3066" % (hp, hp)))
            res[name] = round(p / full, 3) if full > 0 else None
    return res


def fmt_line(r):
    def f(v, unit="", nd=1):
        return "n/a" if v is None else ("%.*f%s" % (nd, v, unit))
    s = "%s  %ss  %dch %dHz %s  LUFS %s  TP %s  peak %s  lead %s  trail %s  end %s  clip %d" % (
        r["file"], f(r["duration_s"], "", 2), r["channels"], r["sample_rate"], r["codec"],
        f(r["lufs"]), f(r["true_peak_db"]), f(r["sample_peak_db"]), f(r["lead_s"], "s", 3),
        f(r["trail_s"], "s", 2), r["ending"] or "n/a", r["clipped_samples"])
    if "share_above_300hz" in r:
        s += "  >300Hz %s  >6kHz %s" % (r["share_above_300hz"], r["share_above_6khz"])
    if r["silent"]:
        s += "  SILENT"
    return s


def check_one(r, lim):
    fails = []
    if r["silent"]:
        return ["file is silent (nothing above %.0f dBFS)" % SILENCE_DB]
    if lim["lufs"] is not None:
        if r["lufs"] is None:
            fails.append("LUFS not measurable")
        elif abs(r["lufs"] - lim["lufs"]) > lim["lufs_tol"]:
            fails.append("LUFS %.1f outside %.1f +/- %.1f" % (r["lufs"], lim["lufs"], lim["lufs_tol"]))
    if lim["tp_max"] is not None and r["true_peak_db"] is not None and r["true_peak_db"] > lim["tp_max"]:
        fails.append("true peak %.1f dBTP above %.1f" % (r["true_peak_db"], lim["tp_max"]))
    if r["clipped_samples"]:
        fails.append("%d clipped samples" % r["clipped_samples"])
    if lim["lead_max"] is not None and r["lead_s"] is not None and r["lead_s"] > lim["lead_max"]:
        fails.append("leading silence %.3f s above %.3f s" % (r["lead_s"], lim["lead_max"]))
    if lim.get("end_max_db") is not None and r["end_1ms_rel_db"] > lim["end_max_db"]:
        fails.append("last 1 ms only %.1f dB under the peak (cut off, may click; limit %.1f)"
                     % (r["end_1ms_rel_db"], lim["end_max_db"]))
    if lim.get("min_dur") is not None and r["duration_s"] < lim["min_dur"]:
        fails.append("duration %.2f s below %.2f s" % (r["duration_s"], lim["min_dur"]))
    if lim.get("max_dur") is not None and r["duration_s"] > lim["max_dur"]:
        fails.append("duration %.2f s above %.2f s" % (r["duration_s"], lim["max_dur"]))
    if lim.get("channels") and r["channels"] != lim["channels"]:
        fails.append("%d channels, expected %d" % (r["channels"], lim["channels"]))
    if abs(r["dc_offset"]) > 0.01:
        fails.append("DC offset %.3f" % r["dc_offset"])
    return fails


def cmd_measure(args):
    res = [measure(f, args.bands) for f in args.files]
    if args.field:
        if len(res) != 1:
            die("--field needs exactly one file")
        if args.field not in res[0]:
            die("unknown field %s (fields: %s)" % (args.field, ", ".join(sorted(res[0]))))
        v = res[0][args.field]
        print("" if v is None else v)
        return 0
    if args.json:
        print(json.dumps(res, indent=2, sort_keys=True))
    else:
        for r in res:
            print(fmt_line(r))
    return 0


def cmd_check(args):
    lim = dict(PROFILES[args.profile])
    for k in ("lufs", "lufs_tol", "tp_max", "lead_max", "end_max_db"):
        v = getattr(args, k)
        if v is not None:
            lim[k] = v
    lim["min_dur"], lim["max_dur"], lim["channels"] = args.min_dur, args.max_dur, args.channels
    out, bad = [], 0
    for f in args.files:
        r = measure(f)
        fails = check_one(r, lim)
        bad += bool(fails)
        out.append({"file": f, "pass": not fails, "fails": fails, "measured": r})
    if args.json:
        print(json.dumps(out, indent=2, sort_keys=True))
    else:
        for o in out:
            print(("PASS " if o["pass"] else "FAIL ") + o["file"] + ("" if o["pass"] else "  - " + "; ".join(o["fails"])))
        print("%d of %d passed (profile %s). Numbers find defects; the user's ears approve." %
              (len(out) - bad, len(out), args.profile))
    return 1 if bad else 0


def cmd_match(args):
    if not args.out and not args.in_place:
        die("match needs -o OUT.json or --in-place")
    try:
        with open(args.manifest, encoding="utf-8") as fh:
            man = json.load(fh)
    except (OSError, ValueError) as e:
        die("cannot read manifest: %s" % e)
    base = os.path.dirname(os.path.abspath(args.manifest))
    cache = {}

    def m(rel):
        p = rel if os.path.isabs(rel) else os.path.join(base, rel)
        if p not in cache:
            cache[p] = measure(p)
        return cache[p]
    n = 0
    for it in man.get("items", []):
        if it.get("kind") != "audio":
            continue
        vs = it.get("variants") or []
        if not vs:
            continue
        ref = args.target
        if it.get("current"):
            cur = m(it["current"])
            if ref is None:
                ref, it["current_gain_db"] = cur["lufs"], 0.0
            elif cur["lufs"] is not None:
                it["current_gain_db"] = round(max(-24.0, min(12.0, ref - cur["lufs"])), 1)
        if ref is None:
            ref = m(vs[0]["file"])["lufs"]
        for v in vs:
            r = m(v["file"])
            if ref is not None and r["lufs"] is not None:
                g = max(-24.0, min(12.0, ref - r["lufs"]))
                v["gain_db"] = round(g, 1)
                if g != ref - r["lufs"]:
                    sys.stderr.write("audio_check: %s needs %.1f dB, clamped to %.1f dB\n"
                                     % (v["file"], ref - r["lufs"], g))
            if args.labels:
                facts = ["%.1f s" % r["duration_s"]]
                if r["lufs"] is not None:
                    facts.append("%.1f LUFS" % r["lufs"])
                if r["true_peak_db"] is not None:
                    tp_after = r["true_peak_db"] + v.get("gain_db", 0.0)
                    facts.append("TP %.1f" % r["true_peak_db"] + (" (over 0 when matched)" if tp_after > 0 else ""))
                if r["ending"]:
                    facts.append("ends: " + r["ending"])
                if r["lead_s"] and r["lead_s"] > 0.05:
                    facts.append("lead-in %.2f s" % r["lead_s"])
                label = ", ".join(facts)
                note = v.get("note") or ""
                if label not in note:
                    v["note"] = (note + " | " if note else "") + label
            n += 1
    dest = args.manifest if args.in_place else args.out
    with open(dest, "w", encoding="utf-8") as fh:
        json.dump(man, fh, indent=2, ensure_ascii=False, sort_keys=False)
        fh.write("\n")
    print("matched %d takes -> %s" % (n, dest))
    return 0


def main():
    ap = argparse.ArgumentParser(description="Measure, check and loudness-match game audio files.",
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__.split("Inputs")[0])
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("measure", help="measure files")
    p.add_argument("files", nargs="+")
    p.add_argument("--json", action="store_true")
    p.add_argument("--bands", action="store_true", help="also energy share above 300 Hz and 6 kHz")
    p.add_argument("--field", help="print one value for one file (e.g. lead_s, lufs, true_peak_db)")
    p = sub.add_parser("check", help="pass/fail against a profile")
    p.add_argument("files", nargs="+")
    p.add_argument("--profile", choices=sorted(PROFILES), required=True)
    p.add_argument("--lufs", type=float)
    p.add_argument("--lufs-tol", type=float)
    p.add_argument("--tp-max", type=float)
    p.add_argument("--lead-max", type=float)
    p.add_argument("--end-max-db", type=float, help="last 1 ms relative to the peak, dB (sfx: -20)")
    p.add_argument("--min-dur", type=float)
    p.add_argument("--max-dur", type=float)
    p.add_argument("--channels", type=int)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("match", help="write loudness-matching gains into a review_page manifest")
    p.add_argument("manifest")
    p.add_argument("-o", "--out")
    p.add_argument("--in-place", action="store_true")
    p.add_argument("--target", type=float, help="reference LUFS instead of the current sound")
    p.add_argument("--labels", action="store_true", help="append measured facts to each take's note")
    ap.add_argument("--root", default=".",
        help="project root; relative paths resolve from it (default: current directory)")
    args = ap.parse_args()
    try:
        os.chdir(args.root)
    except OSError as exc:
        print(f"error: --root {args.root}: {exc}", file=sys.stderr)
        return 2

    if not args.cmd:
        ap.print_help()
        return 2
    need_tools()
    return {"measure": cmd_measure, "check": cmd_check, "match": cmd_match}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
