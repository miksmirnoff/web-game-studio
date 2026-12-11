#!/usr/bin/env python3
"""loop_seam.py - find beat-matched loop points in a music track and bake a seamless,
correlation-corrected crossfade into a loopable file.

Purpose
    Generated music is not written as a loop: naive loops click, drift off the beat or swell
    at every jump. This script (1) tracks the beat, (2) picks a loop start near the beginning
    and a loop end near the end that sit on beats a whole number of bars apart and sound
    alike, (3) refines the start on the bass (+/-12 ms, then sub-sample), (4) bakes an
    equal-power crossfade into the end of the loop whose gain is corrected for how alike the
    two overlapping copies are, and (5) measures the seam against straight playback.

    Why the correction: two copies summed under an equal-power crossfade change level by
    10*log10(1 + rho) dB in the middle (rho = their correlation): +3 dB for identical copies,
    a deep dip for opposite-phase ones. Dividing the gains by sqrt(1 + rho*sin(2*theta))
    (here: the exact per-block form with the local powers) keeps the level flat. In the
    source project uncorrected seams measured +2.5 to -8.3 dB; corrected ones about +/-0.3 dB.

Usage (paths are stored as given, relative to the project root; pass --root DIR before the
command when not running from the root)
    loop_seam.py [--root .] analyze FILE [--bpm N] [--json]
    loop_seam.py find FILE --id ID --loops audio/loops.json [--bpm N] [--beats-per-bar 4]
                 [--min-loop 20] [--min-start 0] [--xfade auto|0.15..0.6] [--points LS,LE] [--json]
    loop_seam.py render --id ID --loops audio/loops.json -o audio/approved/ID.loop.wav
    loop_seam.py offset REFERENCE.wav ENCODED.(mp3|m4a|webm)
    loop_seam.py seams-manifest audio/loops.json -o audio/review/seams-r1.json

    analyze         tempo, beat count, real start (-60 dBFS), end of the music before any
                    fade, ending (cut/fade). Labels for the listening page; never a veto.
    find            choose loop points and crossfade length, write/replace the entry ID in
                    the loops file: {id, source, start, loopStart, loopEnd, xfade, rho, bpm,
                    beatsPerBar, bars, bassCorr, match, seamUncorrectedDb, seamCorrectedDb}.
                    --points LS,LE (seconds) skips the search and only refines and measures.
    render          write the loopable file: from `start` to `loopEnd`, with the corrected
                    crossfade baked into its last `xfade` seconds (32-bit float WAV). Adds
                    {file, fileLoopStart, fileLoopEnd, seamJumpDb} to the entry. The engine
                    plays the file once from 0 and loops fileLoopEnd -> fileLoopStart
                    (Web Audio: source.loop = true; source.loopStart/loopEnd).
    offset          lag of ENCODED against REFERENCE as ffmpeg decodes it (encoder priming).
                    Browsers may trim priming differently: verify loop points in the game.
    seams-manifest  a review_page.py manifest (game-asset-generation) with one audio item per
                    rendered loop and its loop points, so the user hears every seam
                    ("Loop seam" button: the last 4 s before the loop end, then the jump).

Inputs / outputs
    Any audio ffmpeg decodes. Outputs: the loops JSON file, rendered WAV files, manifests.
    Deterministic: the same input and options give the same numbers and files.

Dependencies
    Python 3.9+ standard library; ffmpeg on PATH. No network.

Exit codes
    0 ok; 1 no acceptable loop found or a measured seam above --max-seam-db (default 0.5);
    2 usage error, missing tool or unreadable file.
"""

import argparse
import array
import json
import math
import operator
import os
import shutil
import subprocess
import sys

AR = 11025          # analysis rate for beats and band features
HOP = 128           # analysis hop (about 12 ms)
BR = 2000           # bass refinement rate
BANDS = ["lowpass=f=150", "highpass=f=150,lowpass=f=800", "highpass=f=800,lowpass=f=3000",
         "highpass=f=3000"]
XFADES = [0.15, 0.3, 0.45, 0.6]


def die(msg, code=2):
    sys.stderr.write("loop_seam: %s\n" % msg)
    sys.exit(code)


def need_ffmpeg():
    if not shutil.which("ffmpeg"):
        die("ffmpeg not found on PATH (macOS 'brew install ffmpeg', Debian/Ubuntu 'apt install ffmpeg')")


def decode(path, channels=1, rate=None, af=None):
    if not os.path.isfile(path):
        die("no such file: %s" % path)
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-i", path]
    if af:
        cmd += ["-af", af]
    cmd += ["-f", "f32le", "-acodec", "pcm_f32le", "-ac", str(channels)]
    if rate:
        cmd += ["-ar", str(rate)]
    p = subprocess.run(cmd + ["-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        die("ffmpeg could not decode %s: %s" % (path, p.stderr.decode("utf-8", "replace").strip()))
    a = array.array("f")
    a.frombytes(p.stdout[: len(p.stdout) - len(p.stdout) % 4])
    if sys.byteorder == "big":
        a.byteswap()
    return a


def native(path):
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
                        "stream=sample_rate,channels", "-of", "json", path],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        die("cannot read %s" % path)
    s = (json.loads(p.stdout.decode() or "{}").get("streams") or [{}])[0]
    if not s.get("sample_rate"):
        die("no audio stream in %s" % path)
    return int(s["sample_rate"]), int(s["channels"])


def dot(a, b):
    return sum(map(operator.mul, a, b))


def frame_db(sig):
    out = []
    for i in range(0, len(sig) - HOP + 1, HOP):
        seg = sig[i:i + HOP]
        p = dot(seg, seg) / HOP
        out.append(10 * math.log10(p + 1e-10))
    return out


def pearson(x, y):
    n = len(x)
    if n < 2:
        return 0.0
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return sxy / math.sqrt(sxx * syy) if sxx > 0 and syy > 0 else 0.0


def parabolic(ym, y0, yp):
    d = ym - 2 * y0 + yp
    return 0.0 if d == 0 else 0.5 * (ym - yp) / d


class Track:
    """Analysis of one file: bands, onsets, tempo, beats, start and end of the music."""

    def __init__(self, path, bpm=None):
        self.path = path
        self.sr, self.ch = native(path)
        self.A = decode(path, self.ch)                       # full rate, interleaved
        self.frames = len(self.A) // self.ch
        self.dur = self.frames / float(self.sr)
        self.dt = HOP / float(AR)
        full = decode(path, 1, AR)
        self.E = frame_db(full)
        self.B = [frame_db(decode(path, 1, AR, af)) for af in BANDS]
        n = min(len(self.E), *[len(b) for b in self.B])
        self.E = self.E[:n]
        # floor each band 40 dB under its maximum: log energy differences near silence are noise
        self.B = [[max(x, max(b[:n]) - 40.0) for x in b[:n]] for b in self.B]
        self.onset = [0.0] + [sum(max(0.0, b[t] - b[t - 1]) for b in self.B) for t in range(1, n)]
        self.start = self._start()
        self.end_music = self._end_music()
        self.bpm, self.period = self._tempo(bpm)
        self.beats = self._beats()

    def _start(self):
        thr, w = 0.001, max(1, int(self.sr * 0.001)) * self.ch  # -60 dBFS, 1 ms windows
        for i in range(0, len(self.A), w):
            seg = self.A[i:i + w]
            if max(max(seg), -min(seg)) >= thr:
                return (i // self.ch) / float(self.sr)
        die("file is silent: %s" % self.path, 1)

    def _end_music(self):
        active = [e for e in self.E if e > -60]
        if not active:
            return self.dur
        mean = sum(active) / len(active)
        last = 0
        for t, e in enumerate(self.E):
            if e >= mean - 12:
                last = t
        return min(self.dur, (last + 1) * self.dt)

    def _tempo(self, bpm):
        o = self.onset
        if bpm:
            return float(bpm), 60.0 / bpm / self.dt
        lo, hi = int(60.0 / 180 / self.dt), int(math.ceil(60.0 / 60 / self.dt)) + 1
        if len(o) < 4 * hi:
            die("%s is too short for beat analysis (%.1f s; need at least ~5 s of music)" % (self.path, self.dur), 1)
        m = sum(o) / len(o)
        oc = [x - m for x in o]
        best, best_l, scores = -1e18, None, {}
        for L in range(max(2, lo - 1), hi + 2):
            r = dot(oc[:-L], oc[L:]) / (len(oc) - L)
            scores[L] = r
        for L in range(lo, hi + 1):
            b = 60.0 / (L * self.dt)
            w = math.exp(-0.5 * (math.log2(b / 120.0)) ** 2)
            if scores[L] * w > best:
                best, best_l = scores[L] * w, L
        frac = parabolic(scores[best_l - 1], scores[best_l], scores[best_l + 1])
        period = best_l + max(-0.5, min(0.5, frac))
        return round(60.0 / (period * self.dt), 2), period

    def _interp(self, seq, x):
        i = int(x)
        if i < 0 or i + 1 >= len(seq):
            return 0.0
        f = x - i
        return seq[i] * (1 - f) + seq[i + 1] * f

    def _beats(self):
        P, o = self.period, self.onset
        best, phase = -1.0, 0.0
        steps = int(P * 4)
        for s in range(steps):
            phi = s / 4.0
            k, tot = 0, 0.0
            while phi + k * P < len(o):
                tot += self._interp(o, phi + k * P)
                k += 1
            if tot > best:
                best, phase = tot, phi
        # refine the period jointly with the phase: a 0.3 % tempo error drifts a sixth of a
        # beat over 60 beats, which is enough to put the loop end off the beat
        def grid(per, phi):
            return sum(self._interp(o, phi + k * per) for k in range(int((len(o) - phi) / per) + 1))
        best = (-1.0, P, phase)
        for d in range(-60, 61):                      # +/-3 % in 0.05 % steps, phase in 1-frame steps
            per = P * (1 + d * 0.0005)
            for f in range(int(per)):
                sc = grid(per, float(f))
                if sc > best[0]:
                    best = (sc, per, float(f))
        _, P0, ph0 = best
        for d in range(-8, 9):                        # fine: +/-0.1 % and +/-1 frame
            per = P0 * (1 + d * 0.000125)
            for q in range(-4, 5):
                phi = ph0 + q * 0.25
                if phi >= 0:
                    sc = grid(per, phi)
                    if sc > best[0]:
                        best = (sc, per, phi)
        _, P, phase = best
        self.period = P
        self.bpm = round(60.0 / (P * self.dt), 2)
        beats, k = [], 0
        while phase + k * P < len(o):
            beats.append((phase + k * P) * self.dt)
            k += 1
        return beats

    def feats(self, t_end, nframes):
        f1 = int(round(t_end / self.dt))
        f0 = f1 - nframes
        if f0 < 0 or f1 > len(self.E):
            return None
        v = []
        for b in self.B:
            v.extend(b[f0:f1])
        return v, sum(self.E[f0:f1]) / nframes

    def ending(self):
        tail = [e for e in self.E[-int(0.5 / self.dt):]]
        active = [e for e in self.E if e > -60]
        if not tail or not active:
            return None
        mean = sum(active) / len(active)
        return "cut" if max(tail) >= mean - 12 else "fade"


def bass_refine(path, ls, le, sr_win=1.0, max_ms=12.0):
    b = decode(path, 1, BR, "lowpass=f=150:width_type=q:width=0.7071,lowpass=f=150:width_type=q:width=0.7071")
    n = int(sr_win * BR)
    i_le, i_ls = int(round(le * BR)), int(round(ls * BR))
    if i_le - n < 0 or i_ls - n - 30 < 0 or i_le > len(b):
        return ls, None
    a = b[i_le - n:i_le]
    ea = dot(a, a)
    if ea < 1e-8:
        return ls, None
    span = int(max_ms / 1000.0 * BR)
    corr = {}
    for s in range(-span - 1, span + 2):
        lo, hi = i_ls + s - n, i_ls + s
        if lo < 0 or hi > len(b):
            corr[s] = -1.0
            continue
        seg = b[lo:hi]
        es = dot(seg, seg)
        corr[s] = dot(a, seg) / math.sqrt(ea * es) if es > 0 else -1.0
    best = max(range(-span, span + 1), key=lambda s: (corr[s], -abs(s)))
    frac = parabolic(corr[best - 1], corr[best], corr[best + 1])
    shift = (best + max(-0.5, min(0.5, frac))) / BR
    return ls + shift, round(corr[best], 3)


def xfade_blocks(A, ch, sr, ls_i, le_i, n):
    """Per-10 ms block powers Pa (outgoing, before loopEnd), Pb (incoming, before loopStart)
    and cross power Cab, all channels pooled."""
    blk = max(1, int(round(0.01 * sr)))
    a0, b0 = (le_i - n) * ch, (ls_i - n) * ch
    res = []
    for j in range(0, n, blk):
        m = min(blk, n - j)
        sa = A[a0 + j * ch:a0 + (j + m) * ch]
        sb = A[b0 + j * ch:b0 + (j + m) * ch]
        res.append((j + m / 2.0, dot(sa, sa) / len(sa), dot(sb, sb) / len(sb), dot(sa, sb) / len(sa)))
    return res


def lerp_blocks(blocks, t):
    if t <= blocks[0][0]:
        return blocks[0][1:]
    for k in range(1, len(blocks)):
        if t <= blocks[k][0]:
            t0, t1 = blocks[k - 1][0], blocks[k][0]
            f = (t - t0) / (t1 - t0)
            return tuple(blocks[k - 1][i] * (1 - f) + blocks[k][i] * f for i in (1, 2, 3))
    return blocks[-1][1:]


def crossfade(A, ch, sr, ls_i, le_i, n, corrected=True):
    blocks = xfade_blocks(A, ch, sr, ls_i, le_i, n)
    a0, b0 = (le_i - n) * ch, (ls_i - n) * ch
    out = array.array("f", bytes(4 * n * ch))
    ref = [0.0] * n
    for t in range(n):
        th = (math.pi / 2) * (t + 0.5) / n
        c, s = math.cos(th), math.sin(th)
        k = 1.0
        if corrected:
            pa, pb, cab = lerp_blocks(blocks, t)
            pref = c * c * pa + s * s * pb
            den = pref + 2 * c * s * cab
            k = math.sqrt(pref / den) if den > 0.05 * pref and pref > 0 else (2.0 if pref > 0 else 1.0)
            k = min(k, 4.0)
        r = 0.0
        for q in range(ch):
            x, y = A[a0 + t * ch + q], A[b0 + t * ch + q]
            out[t * ch + q] = k * (c * x + s * y)
            r += c * c * x * x + s * s * y * y
        ref[t] = r
    return out, ref


def seam_dev(out, ref, ch, sr):
    """Max |level deviation| in dB of the crossfade against straight playback, 20 ms windows."""
    w = max(1, int(0.02 * sr))
    n = len(ref)
    worst = 0.0
    for j in range(0, max(1, n - w + 1), max(1, w // 2)):
        seg = out[j * ch:(j + w) * ch]
        po, pr = dot(seg, seg), sum(ref[j:j + w])
        if pr > 1e-9 and po > 0:
            d = 10 * math.log10(po / pr)
            if abs(d) > abs(worst):
                worst = d
    return round(worst, 2)


def rho_of(blocks):
    sa = sum(b[1] for b in blocks)
    sb = sum(b[2] for b in blocks)
    sab = sum(b[3] for b in blocks)
    return sab / math.sqrt(sa * sb) if sa > 0 and sb > 0 else 0.0


def load_loops(path):
    if os.path.isfile(path):
        try:
            with open(path, encoding="utf-8") as fh:
                d = json.load(fh)
        except ValueError as e:
            die("cannot parse %s: %s" % (path, e))
        if isinstance(d, list):
            d = {"version": 1, "loops": d}
        d.setdefault("loops", [])
        return d
    return {"version": 1, "loops": []}


def save_loops(path, d):
    d["loops"].sort(key=lambda e: e["id"])
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(d, fh, indent=2, sort_keys=True)
        fh.write("\n")


def cmd_analyze(args):
    tr = Track(args.file, args.bpm)
    res = {"file": args.file, "duration_s": round(tr.dur, 3), "start_s": round(tr.start, 4),
           "end_of_music_s": round(tr.end_music, 3), "bpm": tr.bpm, "beats": len(tr.beats),
           "ending": tr.ending()}
    if args.json:
        print(json.dumps(res, indent=2, sort_keys=True))
    else:
        print("%(file)s  %(duration_s).2f s  start %(start_s).3f s  music ends %(end_of_music_s).2f s  "
              "%(bpm).1f BPM  %(beats)d beats  ending %(ending)s" % res)
        print("Tempo is an estimate (half or double tempo is possible); pass --bpm if you know it.")
    return 0


def choose_points(tr, args):
    bpb = args.beats_per_bar
    bar_frames = int(round(bpb * tr.period))
    win = max(4, 2 * bar_frames)
    xmax = max(XFADES) if args.xfade == "auto" else float(args.xfade)
    t_min = max(tr.start + xmax + 0.05, win * tr.dt, args.min_start)
    beats = tr.beats
    ls_idx = [k for k, t in enumerate(beats) if t >= t_min][:32]
    ls_idx = [k for k in ls_idx if beats[k] <= tr.start + 0.45 * (tr.end_music - tr.start)]
    le_all = [k for k, t in enumerate(beats) if t <= tr.end_music - 0.02]
    le_idx = le_all[-32:]
    best = None
    cache = {}

    def f(t):
        if t not in cache:
            cache[t] = tr.feats(t, win)
        return cache[t]
    for i in ls_idx:
        fi = f(beats[i])
        if not fi:
            continue
        for j in le_idx:
            if (j - i) % bpb or beats[j] - beats[i] < args.min_loop:
                continue
            fj = f(beats[j])
            if not fj:
                continue
            score = pearson(fi[0], fj[0]) - 0.03 * abs(fi[1] - fj[1]) + 0.0005 * (j - i)
            if best is None or score > best[0]:
                best = (score, i, j, pearson(fi[0], fj[0]))
    if best is None:
        die("no loop found: try a smaller --min-loop, --bpm, or --points LS,LE (track %.1f s, "
            "%d beats, music %.1f-%.1f s)" % (tr.dur, len(beats), tr.start, tr.end_music), 1)
    _, i, j, match = best
    return beats[i], beats[j], round(match, 3), (j - i) // bpb


def cmd_find(args):
    tr = Track(args.file, args.bpm)
    if args.points:
        try:
            ls, le = [float(x) for x in args.points.split(",")]
        except ValueError:
            die("--points needs LS,LE in seconds")
        match, bars = None, None
    else:
        ls, le, match, bars = choose_points(tr, args)
    ls, bass_corr = bass_refine(args.file, ls, le)
    sr, ch, A = tr.sr, tr.ch, tr.A
    ls_i, le_i, start_i = int(round(ls * sr)), int(round(le * sr)), int(round(tr.start * sr))
    if le_i > tr.frames:
        die("loop end %.3f s is past the end of the file (%.3f s)" % (le, tr.dur))
    cands = XFADES if args.xfade == "auto" else [float(args.xfade)]
    best = None
    for x in cands:
        n = int(round(x * sr))
        if ls_i - n < start_i or le_i - n <= ls_i:
            continue
        r = rho_of(xfade_blocks(A, ch, sr, ls_i, le_i, n))
        if best is None or r > best[1] + 0.02:
            best = (x, r)
    if best is None:
        die("loop start %.3f s leaves no room for a crossfade after the start at %.3f s; "
            "use a later loop start or --xfade 0.15" % (ls, tr.start), 1)
    x, rho = best
    n = int(round(x * sr))
    out_u, ref = crossfade(A, ch, sr, ls_i, le_i, n, corrected=False)
    out_c, _ = crossfade(A, ch, sr, ls_i, le_i, n, corrected=True)
    entry = {"id": args.id, "source": args.file, "start": round(tr.start, 4), "loopStart": round(ls, 5),
             "loopEnd": round(le, 5), "xfade": x, "rho": round(rho, 3), "bpm": tr.bpm,
             "beatsPerBar": args.beats_per_bar, "bars": bars, "bassCorr": bass_corr, "match": match,
             "seamUncorrectedDb": seam_dev(out_u, ref, ch, sr),
             "seamCorrectedDb": seam_dev(out_c, ref, ch, sr), "sampleRate": sr}
    d = load_loops(args.loops)
    d["loops"] = [e for e in d["loops"] if e.get("id") != args.id] + [entry]
    save_loops(args.loops, d)
    if args.json:
        print(json.dumps(entry, indent=2, sort_keys=True))
    else:
        print("%s: start %.3f  loop %.3f -> %.3f s (%s bars at %.1f BPM)  xfade %.2f s  rho %.2f  "
              "bass corr %s  seam %+.2f dB uncorrected, %+.2f dB corrected -> %s" % (
                  args.id, entry["start"], ls, le, bars if bars is not None else "?", tr.bpm, x, rho,
                  bass_corr, entry["seamUncorrectedDb"], entry["seamCorrectedDb"], args.loops))
        print("Numbers prove level continuity, not musical sense: the user listens to every seam.")
    return 1 if abs(entry["seamCorrectedDb"]) > args.max_seam_db else 0


def cmd_render(args):
    d = load_loops(args.loops)
    ent = next((e for e in d["loops"] if e.get("id") == args.id), None)
    if not ent:
        die("no entry %s in %s (run find first)" % (args.id, args.loops))
    if os.path.exists(args.out) and not args.force:
        die("%s exists (use --force to replace it)" % args.out)
    sr, ch = native(ent["source"])
    A = decode(ent["source"], ch)
    start_i, ls_i, le_i = [int(round(ent[k] * sr)) for k in ("start", "loopStart", "loopEnd")]
    n = int(round(ent["xfade"] * sr))
    out, ref = crossfade(A, ch, sr, ls_i, le_i, n, corrected=True)
    B = A[start_i * ch:le_i * ch]
    B[len(B) - n * ch:] = out
    peak = max(max(B), -min(B))
    # seam jump: level of the last 20 ms before the jump vs the first 20 ms after it,
    # compared with the same step in straight playback at loopStart
    w = int(0.02 * sr) * ch
    fls = (ls_i - start_i) * ch

    def lv(seg):
        p = dot(seg, seg) / max(1, len(seg))
        return 10 * math.log10(p) if p > 0 else -120.0
    jump = lv(B[fls:fls + w]) - lv(B[-w:])
    straight = lv(A[ls_i * ch:ls_i * ch + w]) - lv(A[ls_i * ch - w:ls_i * ch])
    data = B.tobytes() if sys.byteorder == "little" else (lambda c: (c.byteswap(), c.tobytes())[1])(array.array("f", B))
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    p = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", str(ch),
                        "-i", "-", "-c:a", "pcm_f32le", args.out], input=data, stderr=subprocess.PIPE)
    if p.returncode != 0:
        die("ffmpeg could not write %s: %s" % (args.out, p.stderr.decode("utf-8", "replace")))
    ent.update({"file": args.out, "fileLoopStart": round((ls_i - start_i) / float(sr), 5),
                "fileLoopEnd": round((le_i - start_i) / float(sr), 5),
                "seamJumpDb": round(jump - straight, 2), "seamCorrectedDb": seam_dev(out, ref, ch, sr)})
    save_loops(args.loops, d)
    print("%s -> %s  (%.2f s, loop %.3f -> %.3f s in the file, seam %+.2f dB vs straight, peak %.1f dBFS)" % (
        args.id, args.out, len(B) / ch / float(sr), ent["fileLoopStart"], ent["fileLoopEnd"],
        ent["seamCorrectedDb"], 20 * math.log10(peak) if peak > 0 else -120))
    if peak > 0.999:
        print("note: peak above full scale in the float file; audio_export.sh lowers the gain.")
    return 1 if abs(ent["seamCorrectedDb"]) > args.max_seam_db else 0


def cmd_offset(args):
    rate = 8000
    r = decode(args.reference, 1, rate)
    e = decode(args.encoded, 1, rate)
    t0 = 0
    for i, x in enumerate(r):
        if abs(x) > 0.01:
            t0 = i
            break
    n = min(rate, len(r) - t0)
    seg = r[t0:t0 + n]
    er = dot(seg, seg)
    span = int(0.06 * rate)
    corr = {}
    for L in range(-span - 1, span + 2):
        lo = t0 + L
        if lo < 0:
            es = array.array("f", bytes(4 * (-lo))) + e[0:n + lo]
        else:
            es = e[lo:lo + n]
            if len(es) < n:
                es = es + array.array("f", bytes(4 * (n - len(es))))
        ee = dot(es, es)
        corr[L] = dot(seg, es) / math.sqrt(er * ee) if er > 0 and ee > 0 else -1.0
    best = max(range(-span, span + 1), key=lambda L: corr[L])
    frac = parabolic(corr[best - 1], corr[best], corr[best + 1])
    ms = (best + frac) / rate * 1000.0
    print("%s is %+.2f ms against %s as ffmpeg decodes it (corr %.3f). A positive value means the "
          "encoded file starts later (encoder priming); shift loop points by it or verify in the "
          "game." % (args.encoded, ms, args.reference, corr[best]))
    return 0


def cmd_manifest(args):
    d = load_loops(args.loops)
    items = []
    base = os.path.dirname(os.path.abspath(args.out))
    for e in d["loops"]:
        if not e.get("file"):
            continue
        items.append({"id": e["id"], "label": "%s loop seam" % e["id"], "kind": "audio",
                      "moment": "loops %.1f -> %.1f s; listen to the jump several times" % (
                          e["fileLoopEnd"], e["fileLoopStart"]),
                      "loop": {"loop_start": e["fileLoopStart"], "loop_end": e["fileLoopEnd"]},
                      "variants": [{"key": "A", "file": os.path.relpath(os.path.abspath(e["file"]), base),
                                    "note": "seam %+.2f dB vs straight play, xfade %.2f s" % (
                                        e.get("seamCorrectedDb", 0.0), e["xfade"])}]})
    if not items:
        die("no rendered loops in %s (run render first)" % args.loops)
    man = {"title": args.title, "round": args.round or os.path.splitext(os.path.basename(args.out))[0],
           "instructions": "Press Loop seam on each theme. Pick A if the jump is inaudible; "
                           "redo with a note if you hear a click, a bump, a skipped beat or a change of feel.",
           "items": items}
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(man, fh, indent=2)
        fh.write("\n")
    rp = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
                                       "game-asset-generation", "scripts", "review_page.py"))
    print("wrote %s (%d loops). Build the page: python3 %s --root %s %s"
          % (args.out, len(items), rp, args.root, args.out))
    return 0


def main():
    ap = argparse.ArgumentParser(description="Beat-matched loop points and correlation-corrected seams.",
                                 formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog=__doc__.split("Inputs / outputs")[0])
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("analyze")
    p.add_argument("file")
    p.add_argument("--bpm", type=float)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("find")
    p.add_argument("file")
    p.add_argument("--id", required=True)
    p.add_argument("--loops", required=True)
    p.add_argument("--bpm", type=float)
    p.add_argument("--beats-per-bar", type=int, default=4)
    p.add_argument("--min-loop", type=float, default=20.0, help="shortest loop in seconds (default 20)")
    p.add_argument("--min-start", type=float, default=0.0, help="earliest loop start in seconds (keep an intro)")
    p.add_argument("--xfade", default="auto", help="auto or seconds (0.15-0.6)")
    p.add_argument("--points", help="LS,LE in seconds: skip the search")
    p.add_argument("--max-seam-db", type=float, default=0.5)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("render")
    p.add_argument("--id", required=True)
    p.add_argument("--loops", required=True)
    p.add_argument("-o", "--out", required=True)
    p.add_argument("--force", action="store_true")
    p.add_argument("--max-seam-db", type=float, default=0.5)
    p = sub.add_parser("offset")
    p.add_argument("reference")
    p.add_argument("encoded")
    p = sub.add_parser("seams-manifest")
    p.add_argument("loops")
    p.add_argument("-o", "--out", required=True)
    p.add_argument("--title", default="Loop seams")
    p.add_argument("--round")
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
    need_ffmpeg()
    if args.cmd == "find" and args.xfade != "auto":
        try:
            float(args.xfade)
        except ValueError:
            die("--xfade must be auto or seconds")
    return {"analyze": cmd_analyze, "find": cmd_find, "render": cmd_render, "offset": cmd_offset,
            "seams-manifest": cmd_manifest}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
