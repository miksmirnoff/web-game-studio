#!/usr/bin/env python3
"""asset_manifest.py - the asset registry's checker, weigher, hasher and audio packer.

Part of the web-game-studio plugin, skill game-build.

Purpose
  Every shipped image, sound, video, font or model goes through one registry with
  stable ids and a code fallback. This script keeps that registry honest and keeps
  the download weight visible: in the source project the build grew from 2.4 MB
  (all code-drawn art) to 9.3 MB when concept art and video came back, and to
  25.2 MB with the HD set, before anyone compared sizes.

Subcommands
  check           Registry vs files vs code: missing files, ids used in code but not
                  registered, registered ids never used, media files outside the
                  registry, entries without a fallback, forbidden asset types (e.g.
                  video after a "no AI video" decision), weight by type vs budgets.
  weight          Weight of a folder (usually the built game) by type, largest files,
                  and a before -> after comparison with a saved report.
  hash            Copy registry files to content-hashed names and write the runtime
                  manifest {id: url}. Idempotent. Lists stale files, never deletes.
  audio           Pack short SFX into one sprite with a marker click at a known time,
                  copy music themes under hashed names with loop points from
                  audio/loops.json, write the audio manifest the game's audio module
                  reads (format of game-audio's web-audio-integration reference).
  provenance-map  Map shipped files back to their approved sources for
                  `gen_log.py provenance --map` (skill game-asset-generation).

Registry format (JSON, path chosen in design/build-brief.md, e.g. game/data/assets.json)
  {"version": 1, "base": "game/public",
   "budgets_mb": {"image": 6, "audio": 8, "video": 0, "total": 20},
   "assets": [{"id": "avatar.maren", "type": "image", "file": "assets/avatars/maren.webp",
               "source": "art/characters/maren/approved/portrait-v2.png",
               "fallback": "code:drawMarenAvatar", "screens": ["dialog"], "note": ""}]}
  base   folder the game serves files from, relative to the project root
  file   path relative to base (what the game requests)
  source the approved original it was made from (for provenance and re-conversion)
  fallback  "code:<function>" | "still:<id>" | "silence" | "none: <reason>"

Usage (from the game project root, or pass --root)
  python3 asset_manifest.py check --registry game/data/assets.json --code game/src
  python3 asset_manifest.py weight game/dist --save reviews/2027-03-02_weight.json --compare reviews/2027-02-20_weight.json
  python3 asset_manifest.py hash --registry game/data/assets.json --out-dir game/dist/assets --manifest game/dist/assets/manifest.json
  python3 asset_manifest.py audio --sfx audio/sfx-pack.json --loops audio/loops.json --music music.title=audio/export/music/music.title.m4a --out-dir game/public/audio --manifest game/data/audio-manifest.json
  python3 asset_manifest.py provenance-map --registry game/data/assets.json --shipped game/dist/assets --out docs/asset-map.json
  Every subcommand has --help.

Depends  Python 3.9+ stdlib. `audio` needs ffmpeg on PATH unless every input is a PCM WAV
         at the target rate and channel count and --format wav. No network.
Exit     0 ok; 1 findings (errors in check, budget exceeded, unmatched files);
         2 bad arguments or unreadable input; 3 missing dependency (ffmpeg).
"""
import argparse
import hashlib
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import wave

TYPES = {
    "image": {".png", ".webp", ".jpg", ".jpeg", ".gif", ".avif", ".svg", ".ktx2", ".basis"},
    "audio": {".mp3", ".m4a", ".aac", ".ogg", ".opus", ".wav", ".flac", ".weba"},
    "video": {".mp4", ".webm", ".mov", ".m4v", ".ogv"},
    "font": {".woff2", ".woff", ".ttf", ".otf"},
    "model": {".glb", ".gltf", ".bin", ".fbx", ".obj", ".usdz", ".drc"},
    "data": {".json", ".atlas", ".fnt", ".xml", ".csv", ".txt"},
    "code": {".js", ".mjs", ".cjs", ".wasm", ".css", ".html", ".map"},
}
MEDIA = {"image", "audio", "video", "font", "model"}
CODE_EXT = ".js,.mjs,.cjs,.ts,.tsx,.jsx,.html,.css,.json,.gd,.cs,.lua,.vue,.svelte"
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".cache", "coverage"}
DEFAULT_REF = (r"\b(?:assets|registry|art|sfx|music)\.(?:get|url|has|load|preload|fallback|image|draw|play|"
               r"playTheme)\(\s*['\"`]([^'\"`$]+)['\"`]")


# ---------------------------------------------------------------- helpers

def die(msg, code=2):
    sys.stderr.write("error: " + msg + "\n")
    sys.exit(code)


def resolve(root, p):
    return p if os.path.isabs(p) else os.path.join(root, p)


def rel(root, p):
    return os.path.relpath(p, root).replace(os.sep, "/")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def type_of(path, declared=None):
    if declared:
        return declared
    ext = os.path.splitext(path)[1].lower()
    for t, exts in TYPES.items():
        if ext in exts:
            return t
    return "other"


def walk(folder, skip=SKIP_DIRS):
    for dirpath, dirnames, filenames in os.walk(folder):
        dirnames[:] = sorted(d for d in dirnames if d not in skip and not d.startswith("."))
        for fn in sorted(filenames):
            if not fn.startswith("."):
                yield os.path.join(dirpath, fn)


def load_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except OSError as exc:
        die("cannot read %s: %s" % (path, exc))
    except json.JSONDecodeError as exc:
        die("invalid JSON in %s: %s" % (path, exc))


def write_text(path, text):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def write_json(path, data):
    write_text(path, json.dumps(data, indent=1, ensure_ascii=False) + "\n")


def mb(n):
    return n / (1024.0 * 1024.0)


def load_registry(root, path):
    reg = load_json(resolve(root, path))
    if not isinstance(reg, dict) or not isinstance(reg.get("assets"), list):
        die("registry must be an object with an `assets` list: " + path)
    base = resolve(root, reg.get("base", os.path.dirname(path) or "."))
    return reg, base


def parse_budgets(reg, extra):
    budgets = dict(reg.get("budgets_mb", {}) or {})
    for item in extra or []:
        if "=" not in item:
            die("--budget must look like image=6")
        k, v = item.split("=", 1)
        budgets[k.strip()] = float(v)
    return budgets


def weigh(files_with_types):
    by_type = {}
    for path, t in files_with_types:
        size = os.path.getsize(path)
        e = by_type.setdefault(t, {"files": 0, "bytes": 0})
        e["files"] += 1
        e["bytes"] += size
    return by_type


def budget_findings(by_type, budgets):
    out = []
    total = sum(v["bytes"] for v in by_type.values())
    for k, limit in sorted(budgets.items()):
        got = total if k == "total" else by_type.get(k, {}).get("bytes", 0)
        if mb(got) > limit + 1e-9:
            out.append("over budget: %s %.2f MB > %.2f MB" % (k, mb(got), limit))
    return out


def weight_table(by_type):
    lines = ["| Type | Files | MB |", "|---|---:|---:|"]
    total_b, total_f = 0, 0
    for t in sorted(by_type, key=lambda k: -by_type[k]["bytes"]):
        v = by_type[t]
        lines.append("| %s | %d | %.2f |" % (t, v["files"], mb(v["bytes"])))
        total_b += v["bytes"]
        total_f += v["files"]
    lines.append("| **total** | %d | %.2f |" % (total_f, mb(total_b)))
    return lines


# ---------------------------------------------------------------- check

def cmd_check(a):
    root = a.root
    reg, base = load_registry(root, a.registry)
    reg_path = os.path.abspath(resolve(root, a.registry))
    errors, warnings = [], []
    ids, seen = {}, set()
    for i, e in enumerate(reg["assets"]):
        if not isinstance(e, dict) or "id" not in e or "file" not in e:
            errors.append("entry %d needs `id` and `file`" % i)
            continue
        if e["id"] in seen:
            errors.append("duplicate id: %s" % e["id"])
        seen.add(e["id"])
        ids[e["id"]] = e

    files_typed = []
    registered_paths = set()
    for aid, e in ids.items():
        p = os.path.normpath(os.path.join(base, e["file"]))
        registered_paths.add(p)
        t = type_of(p, e.get("type"))
        if not os.path.isfile(p):
            errors.append("missing file: %s -> %s" % (aid, rel(root, p)))
        else:
            files_typed.append((p, t))
        fb = e.get("fallback")
        if not fb:
            (errors if a.require_fallback else warnings).append(
                "no fallback: %s (add code:<fn>, still:<id>, silence, or none: <reason>)" % aid)
        if e.get("source") and "/" in e["source"] and not os.path.exists(resolve(root, e["source"])):
            warnings.append("source not found: %s -> %s" % (aid, e["source"]))
        if t in a.forbid_type:
            errors.append("forbidden type %s still registered: %s" % (t, aid))

    # Files listed by generated manifests (audio sprite, hashed copies) count as registered.
    for m in a.manifest or []:
        mj = load_json(resolve(root, m))
        for f in mj.get("files", []):
            registered_paths.add(os.path.normpath(resolve(root, f)))
            if os.path.isfile(resolve(root, f)):
                files_typed.append((resolve(root, f), type_of(f)))

    # Media files under base that bypass the registry.
    unregistered = []
    if os.path.isdir(base):
        for p in walk(base):
            t = type_of(p)
            if t in MEDIA and os.path.normpath(p) not in registered_paths:
                unregistered.append(p)
                if t in a.forbid_type:
                    errors.append("forbidden type %s on disk: %s" % (t, rel(root, p)))
    for p in unregistered:
        warnings.append("unregistered media file (no id, no fallback): %s" % rel(root, p))

    # Code references.
    code_dirs = [resolve(root, c) for c in (a.code or [])]
    exts = {x.strip().lower() for x in a.ext.split(",") if x.strip()}
    patterns = [re.compile(p) for p in (a.ref_pattern or [DEFAULT_REF])]
    text_blobs = []
    for d in code_dirs:
        if not os.path.exists(d):
            die("code folder not found: " + rel(root, d))
        for p in (walk(d) if os.path.isdir(d) else [d]):
            if os.path.splitext(p)[1].lower() not in exts or os.path.abspath(p) == reg_path:
                continue
            try:
                with open(p, encoding="utf-8", errors="replace") as fh:
                    text_blobs.append((p, fh.read()))
            except OSError:
                continue
    referenced = {}
    for p, txt in text_blobs:
        for pat in patterns:
            for m in pat.finditer(txt):
                referenced.setdefault(m.group(1), set()).add(rel(root, p))
    for rid, where in sorted(referenced.items()):
        if rid not in ids:
            errors.append("id used in code but not registered: %s (%s)" % (rid, ", ".join(sorted(where))))
    unused, dynamic = [], []
    if code_dirs:
        all_text = "\n".join(t for _, t in text_blobs)
        for aid in ids:
            if re.search(r"['\"`]" + re.escape(aid) + r"['\"`]", all_text):
                continue
            prefix = aid.rsplit(".", 1)[0] + "." if "." in aid else None
            if prefix and re.search(r"['\"`]" + re.escape(prefix), all_text):
                dynamic.append(aid)
                continue
            unused.append(aid)
        for aid in unused:
            warnings.append("registered but never referenced in code: %s" % aid)
        for aid in dynamic:
            warnings.append("referenced only through a dynamic prefix (verify): %s" % aid)
    else:
        warnings.append("no --code folder given: missing and unused ids were not checked")

    by_type = weigh(files_typed + [(p, type_of(p)) for p in unregistered])
    budgets = parse_budgets(reg, a.budget)
    errors.extend(budget_findings(by_type, budgets))

    verdict = "FAIL" if errors else "PASS"
    lines = ["# Asset registry check — %s" % verdict, "",
             "Registry: `%s` · base: `%s` · %d ids · code scanned: %s" % (
                 a.registry, rel(root, base), len(ids),
                 ", ".join("`%s`" % rel(root, d) for d in code_dirs) or "none"), ""]
    lines += ["## Errors (%d)" % len(errors)] + ["- " + x for x in errors] + [""]
    lines += ["## Warnings (%d)" % len(warnings)] + ["- " + x for x in warnings] + [""]
    lines += ["## Weight by type (registered + unregistered media)"] + weight_table(by_type)
    if budgets:
        lines += ["", "Budgets (MB): " + ", ".join("%s %.2f" % kv for kv in sorted(budgets.items()))]
    report = "\n".join(lines) + "\n"
    if a.md:
        write_text(resolve(root, a.md), report)
    if a.json:
        write_json(resolve(root, a.json), {"verdict": verdict, "errors": errors, "warnings": warnings,
                                            "weight": by_type, "budgets_mb": budgets,
                                            "unused": unused, "dynamic": dynamic,
                                            "unregistered": [rel(root, p) for p in unregistered]})
    print(report)
    return 1 if errors else 0


# ---------------------------------------------------------------- weight

def cmd_weight(a):
    root = a.root
    files = []
    for d in a.dirs:
        full = resolve(root, d)
        if not os.path.exists(full):
            die("not found: " + d)
        for p in (walk(full, skip={".git", "node_modules"}) if os.path.isdir(full) else [full]):
            files.append((p, type_of(p)))
    by_type = weigh(files)
    largest = sorted(((os.path.getsize(p), rel(root, p)) for p, _ in files), reverse=True)[:a.top]
    lines = ["# Build weight — %s" % ", ".join(a.dirs), ""] + weight_table(by_type)
    lines += ["", "Largest files:"] + ["- %.2f MB `%s`" % (mb(s), p) for s, p in largest]
    if a.compare:
        prev = load_json(resolve(root, a.compare))
        pt = prev.get("by_type", {})
        lines += ["", "## Before -> after (vs `%s`)" % a.compare, "| Type | Before MB | After MB | Change |",
                  "|---|---:|---:|---:|"]
        for t in sorted(set(pt) | set(by_type)):
            b0 = pt.get(t, {}).get("bytes", 0)
            b1 = by_type.get(t, {}).get("bytes", 0)
            ch = ("x%.2f" % (b1 / b0)) if b0 else ("new" if b1 else "")
            lines.append("| %s | %.2f | %.2f | %s |" % (t, mb(b0), mb(b1), ch))
        t0 = sum(v.get("bytes", 0) for v in pt.values())
        t1 = sum(v["bytes"] for v in by_type.values())
        lines.append("| **total** | %.2f | %.2f | %s |" % (mb(t0), mb(t1), ("x%.2f" % (t1 / t0)) if t0 else ""))
    findings = budget_findings(by_type, parse_budgets({}, a.budget))
    if findings:
        lines += [""] + ["- " + f for f in findings]
    report = "\n".join(lines) + "\n"
    if a.save:
        write_json(resolve(root, a.save), {"dirs": a.dirs, "by_type": by_type,
                                            "total_bytes": sum(v["bytes"] for v in by_type.values()),
                                            "largest": [{"bytes": s, "file": p} for s, p in largest]})
    if a.md:
        write_text(resolve(root, a.md), report)
    print(report)
    return 1 if findings else 0


# ---------------------------------------------------------------- hash

def hashed_copy(src, out_dir, rel_dir, length):
    h = sha256(src)
    stem, ext = os.path.splitext(os.path.basename(src))
    dst = os.path.join(out_dir, rel_dir, "%s.%s%s" % (stem, h[:length], ext))
    if not (os.path.isfile(dst) and sha256(dst) == h):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
        state = "written"
    else:
        state = "unchanged"
    return dst, h, state


def stale_files(out_dir, produced, keep):
    """Files in the folders we wrote into (not recursive) that this run did not produce."""
    out = []
    for d in sorted({os.path.dirname(p) for p in produced}):
        for fn in sorted(os.listdir(d)):
            ap = os.path.abspath(os.path.join(d, fn))
            if os.path.isfile(ap) and not fn.startswith(".") and ap not in produced and ap not in keep:
                out.append(ap)
    return out


def cmd_hash(a):
    root = a.root
    reg, base = load_registry(root, a.registry)
    out_dir = resolve(root, a.out_dir)
    url_root = resolve(root, a.url_root) if a.url_root else out_dir
    manifest_path = os.path.abspath(resolve(root, a.manifest))
    produced, entries, missing = set(), {}, []
    counts = {"written": 0, "unchanged": 0}
    for e in reg["assets"]:
        src = os.path.join(base, e["file"])
        if not os.path.isfile(src):
            missing.append(e["id"])
            continue
        dst, h, state = hashed_copy(src, out_dir, os.path.dirname(e["file"]), a.length)
        counts[state] += 1
        produced.add(os.path.abspath(dst))
        entries[e["id"]] = {"url": a.prefix + rel(url_root, dst), "type": type_of(src, e.get("type")),
                            "bytes": os.path.getsize(dst), "sha256": h}
        if e.get("fallback"):
            entries[e["id"]]["fallback"] = e["fallback"]
    write_json(manifest_path, {"version": 1, "generated_by": "asset_manifest.py hash — do not edit by hand",
                               "registry": a.registry, "assets": entries,
                               "files": sorted(rel(root, p) for p in produced)})
    stale = stale_files(out_dir, produced, {manifest_path})
    print("hashed %d (%d written, %d unchanged) -> %s; manifest %s" % (
        len(entries), counts["written"], counts["unchanged"], rel(root, out_dir), rel(root, manifest_path)))
    for aid in missing:
        print("MISSING file for id %s - not in the manifest" % aid)
    if stale:
        print("stale files in the output folder (not deleted; move them out after review):")
        for p in stale:
            print("  " + rel(root, p))
    return 1 if missing else 0


# ---------------------------------------------------------------- audio sprite

def have_ffmpeg():
    return shutil.which("ffmpeg") is not None


def read_pcm(path, rate, channels):
    """Return 16-bit little-endian PCM bytes at rate/channels."""
    if path.lower().endswith(".wav"):
        try:
            with wave.open(path, "rb") as w:
                if (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (rate, channels, 2):
                    return w.readframes(w.getnframes())
        except wave.Error:
            pass
    if not have_ffmpeg():
        die("ffmpeg is needed to decode %s (or give PCM WAV at %d Hz, %d ch)" % (path, rate, channels), 3)
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-i", path, "-f", "s16le", "-acodec", "pcm_s16le",
           "-ar", str(rate), "-ac", str(channels), "-"]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if res.returncode != 0:
        die("ffmpeg could not decode %s: %s" % (path, res.stderr.decode(errors="replace").strip()))
    return res.stdout


def click(rate, channels, ms=2.0, amp=0.5):
    n = max(2, int(rate * ms / 1000.0))
    frames = bytearray()
    for i in range(n):
        v = int(amp * 32767 * math.sin(2 * math.pi * 1000.0 * i / rate) * (1.0 - i / n))
        frames += struct.pack("<h", v) * channels
    return bytes(frames)


def silence(rate, channels, seconds):
    return b"\x00\x00" * channels * int(round(rate * seconds))


def cmd_audio(a):
    root = a.root
    cfg = load_json(resolve(root, a.sfx)) if a.sfx else {"sounds": []}
    sounds = cfg["sounds"] if isinstance(cfg, dict) else cfg
    rate, ch = a.rate, a.channels
    bps = 2 * ch
    out_dir = resolve(root, a.out_dir)
    manifest_path = os.path.abspath(resolve(root, a.manifest))
    url_root = resolve(root, a.url_root) if a.url_root else out_dir
    if a.format == "mp3" and not have_ffmpeg():
        die("--format mp3 needs ffmpeg on PATH (or use --format wav)", 3)
    produced = set()
    manifest = {"version": 1, "generated_by": "asset_manifest.py audio — do not edit by hand",
                "marker": None, "buffers": {}, "sfx": {}, "music": {}}
    if sounds:
        pcm = bytearray(silence(rate, ch, a.marker))
        pcm += click(rate, ch)
        pcm += silence(rate, ch, a.gap)
        for s in sounds:
            for k in ("id", "file"):
                if k not in s:
                    die("each sound needs `id` and `file`: %s" % s)
            data = read_pcm(resolve(root, s["file"]), rate, ch)
            if not data:
                die("empty audio: " + s["file"])
            offset = len(pcm) / float(bps * rate)
            pcm += data
            dur = len(data) / float(bps * rate)
            pcm += silence(rate, ch, a.gap)
            entry = {"buffer": "sprite", "offset": round(offset, 4), "duration": round(dur, 4)}
            for k in ("gain", "minGap", "pitchSpread", "key", "maxVoices", "takes"):
                if k in s:
                    entry[k] = s[k]
            manifest["sfx"][s["id"]] = entry
        tmp = tempfile.mkdtemp(prefix="sprite-")
        try:
            wav_path = os.path.join(tmp, "sfx-sprite.wav")
            with wave.open(wav_path, "wb") as w:
                w.setnchannels(ch)
                w.setsampwidth(2)
                w.setframerate(rate)
                w.writeframes(bytes(pcm))
            src = wav_path
            if a.format == "mp3":
                src = os.path.join(tmp, "sfx-sprite.mp3")
                res = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", wav_path, "-codec:a",
                                      "libmp3lame", "-b:a", a.bitrate, src],
                                     stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                if res.returncode != 0:
                    die("ffmpeg encode failed: " + res.stderr.decode(errors="replace").strip())
            dst, _, state = hashed_copy(src, out_dir, "", a.length)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        produced.add(os.path.abspath(dst))
        manifest["marker"] = a.marker
        manifest["buffers"]["sprite"] = a.prefix + rel(url_root, dst)
        print("sprite: %d sounds, %.1f s, %.2f MB -> %s (%s)" % (
            len(sounds), len(pcm) / float(bps * rate), mb(os.path.getsize(dst)), rel(root, dst), state))
    loops = {}
    if a.loops:
        lj = load_json(resolve(root, a.loops))
        for l in lj.get("loops", []):
            loops[l["id"]] = l
    for item in a.music or []:
        if "=" not in item:
            die("--music must be id=path")
        mid, path = item.split("=", 1)
        src = resolve(root, path)
        if not os.path.isfile(src):
            die("music file not found: " + path)
        dst, _, state = hashed_copy(src, out_dir, "", a.length)
        produced.add(os.path.abspath(dst))
        manifest["buffers"][mid] = a.prefix + rel(url_root, dst)
        entry = {"buffer": mid}
        lp = loops.get(mid)
        if lp:
            entry["fileLoopStart"] = lp.get("fileLoopStart", lp.get("loopStart"))
            entry["fileLoopEnd"] = lp.get("fileLoopEnd", lp.get("loopEnd"))
        elif a.loops:
            print("note: no loop points for %s in %s - it will play once or loop whole" % (mid, a.loops))
        manifest["music"][mid] = entry
        print("music: %s -> %s (%s)" % (mid, rel(root, dst), state))
    manifest["files"] = sorted(rel(root, p) for p in produced)
    write_json(manifest_path, manifest)
    stale = stale_files(out_dir, produced, {manifest_path})
    print("manifest -> %s" % rel(root, manifest_path))
    if stale:
        print("stale files in the output folder (not deleted; move them out after review):")
        for p in stale:
            print("  " + rel(root, p))
    return 0


# ---------------------------------------------------------------- provenance map

def cmd_provenance_map(a):
    root = a.root
    reg, base = load_registry(root, a.registry)
    by_sha = {}
    for e in reg["assets"]:
        p = os.path.join(base, e["file"])
        if os.path.isfile(p) and e.get("source"):
            by_sha.setdefault(sha256(p), e)
    outputs = {}
    log_path = resolve(root, a.log)
    if os.path.isfile(log_path):
        with open(log_path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    r = json.loads(line)
                except json.JSONDecodeError:
                    continue
                o = r.get("output")
                if o and os.path.isfile(resolve(root, o)):
                    outputs.setdefault(sha256(resolve(root, o)), o)
    mapping, unmatched = {}, []
    for d in a.shipped:
        full = resolve(root, d)
        for p in (walk(full, skip={".git"}) if os.path.isdir(full) else [full]):
            if type_of(p) not in MEDIA:
                continue
            e = by_sha.get(sha256(p))
            if not e:
                unmatched.append(rel(root, p))
                continue
            src = e["source"]
            sp = resolve(root, src)
            if os.path.isfile(sp):
                src = outputs.get(sha256(sp), src)
            mapping[rel(root, p)] = src
    write_json(resolve(root, a.out), mapping)
    print("mapped %d shipped files -> %s" % (len(mapping), a.out))
    if unmatched:
        print("no registry entry with a source for (code-drawn, third-party or unregistered?):")
        for u in unmatched:
            print("  " + u)
    return 1 if (unmatched and a.strict) else 0


# ---------------------------------------------------------------- CLI

def main(argv=None):
    ap = argparse.ArgumentParser(description="Asset registry checks, build weight, content hashing, "
                                             "SFX sprite packing and provenance mapping.")
    ap.add_argument("--root", default=".", help="game project root (default: current directory)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("check", help="registry vs files vs code; weight vs budgets")
    p.add_argument("--registry", required=True, help="registry JSON (e.g. game/data/assets.json)")
    p.add_argument("--code", action="append", help="code folder or file to scan (repeat)")
    p.add_argument("--ext", default=CODE_EXT, help="code file extensions (comma list)")
    p.add_argument("--ref-pattern", action="append",
                   help="regex with one group capturing an asset id in code (repeat; default matches "
                        "assets.get('id'), assets.preload('id'), sfx.play('id') ...)")
    p.add_argument("--forbid-type", action="append", default=[],
                   help="asset type that must not ship any more (e.g. video); repeat")
    p.add_argument("--manifest", action="append",
                   help="generated manifest whose `files` count as registered (e.g. the audio manifest); repeat")
    p.add_argument("--require-fallback", action="store_true", help="a missing fallback is an error")
    p.add_argument("--budget", action="append", help="TYPE=MB, overrides budgets_mb (repeat)")
    p.add_argument("--md", help="write the markdown report here")
    p.add_argument("--json", help="write the JSON report here")

    p = sub.add_parser("weight", help="weight of a folder by type; before -> after")
    p.add_argument("dirs", nargs="+", help="folders or files (usually the built game)")
    p.add_argument("--save", help="save this measurement as JSON (to compare later)")
    p.add_argument("--compare", help="earlier JSON from --save")
    p.add_argument("--budget", action="append", help="TYPE=MB or total=MB (repeat)")
    p.add_argument("--top", type=int, default=10, help="how many largest files to list")
    p.add_argument("--md", help="write the markdown report here")

    p = sub.add_parser("hash", help="content-hashed copies + runtime manifest")
    p.add_argument("--registry", required=True)
    p.add_argument("--out-dir", required=True, help="where hashed files go (e.g. game/dist/assets)")
    p.add_argument("--manifest", required=True, help="runtime manifest JSON path")
    p.add_argument("--url-root", help="folder URLs are relative to (default: --out-dir)")
    p.add_argument("--prefix", default="", help="string prepended to every URL (e.g. assets/)")
    p.add_argument("--length", type=int, default=10, help="hash characters in file names")

    p = sub.add_parser("audio", help="SFX sprite with a marker click + music under hashed names")
    p.add_argument("--sfx", help='JSON {"sounds":[{"id","file","gain","minGap","pitchSpread","key",'
                                 '"maxVoices"}]} in sprite order')
    p.add_argument("--loops", help="audio/loops.json from game-audio (loop points per music id)")
    p.add_argument("--music", action="append", help="id=path of an exported theme (repeat)")
    p.add_argument("--out-dir", required=True)
    p.add_argument("--manifest", required=True, help="audio manifest JSON path")
    p.add_argument("--url-root", help="folder URLs are relative to (default: --out-dir)")
    p.add_argument("--prefix", default="")
    p.add_argument("--format", choices=["mp3", "wav"], default="mp3")
    p.add_argument("--bitrate", default="128k")
    p.add_argument("--rate", type=int, default=48000)
    p.add_argument("--channels", type=int, choices=[1, 2], default=1)
    p.add_argument("--gap", type=float, default=0.08, help="silence between sounds in seconds")
    p.add_argument("--marker", type=float, default=0.05, help="marker click time in seconds")
    p.add_argument("--length", type=int, default=10)

    p = sub.add_parser("provenance-map", help="shipped file -> approved source, for gen_log.py provenance")
    p.add_argument("--registry", required=True)
    p.add_argument("--shipped", action="append", required=True, help="shipped folder or file (repeat)")
    p.add_argument("--out", required=True, help="e.g. docs/asset-map.json")
    p.add_argument("--log", default="docs/generation-log.jsonl")
    p.add_argument("--strict", action="store_true", help="exit 1 if a shipped media file has no source")

    a = ap.parse_args(argv)
    a.root = os.path.abspath(a.root)
    return {"check": cmd_check, "weight": cmd_weight, "hash": cmd_hash, "audio": cmd_audio,
            "provenance-map": cmd_provenance_map}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
