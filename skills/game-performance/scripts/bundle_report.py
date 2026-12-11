#!/usr/bin/env python3
"""bundle_report.py - weigh a built web game by asset type, group and file; check it against budgets.

Purpose:  Track build weight after every art, audio or code change. Answers: how many MB of
          each type (image, audio, video, js, css, font, data, wasm, 3d, html, other) ship,
          how much is gzip/brotli on the wire, how heavy the first load ("initial" group) is
          versus per-level groups, which files are the heaviest, which images are larger than
          the display needs, which files are uncompressed audio, duplicates or source maps.
          Compares with a previous report to show the delta per type.

Usage:    python3 bundle_report.py --root . --dist game/dist
              [--groups design/bundle-groups.json] [--budget design/perf-budget.json]
              [--compare reviews/<old>/bundle.json] [--json reviews/<day>_perf-bundle/bundle.json]
              [--md reviews/<day>_perf-bundle/bundle.md] [--top 15]

Inputs:   --dist   the built folder that is deployed (byte-identical to what ships), relative
                   to --root (default: current directory).
          --groups optional JSON {"initial": ["index.html", "assets/*.js"], "night-1": ["art/n1/**"]}
                   globs relative to --dist; keys starting with "_" are comments; a file is counted in the first group that matches;
                   unmatched files go to "ungrouped".
          --budget optional JSON; its "bundle" object may hold: total_mb, total_gz_mb,
                   initial_mb, initial_gz_mb, max_file_mb, image_max_px, by_type_mb {type: MB},
                   group_mb {group: MB}. Missing keys are not checked.
          --compare a JSON written earlier by this script.
Outputs:  Markdown report (stdout unless --md), optional JSON (--json). Output is deterministic:
          sorted, no timestamps. 1 MB = 1,000,000 bytes.
Deps:     Python 3.9+, stdlib. Brotli sizes only if the optional "brotli" module is installed.
Exit:     0 within budget (or no budget); 1 over budget; 2 bad arguments or unreadable input.
"""
import argparse
import fnmatch
import gzip
import hashlib
import json
import os
import struct
import sys

try:  # optional
    import brotli  # type: ignore
except Exception:  # pragma: no cover
    brotli = None

TYPES = {
    "image": {".png", ".jpg", ".jpeg", ".webp", ".avif", ".gif", ".svg", ".ico", ".bmp"},
    "audio": {".mp3", ".m4a", ".aac", ".ogg", ".oga", ".opus", ".wav", ".flac", ".aif", ".aiff", ".weba"},
    "video": {".mp4", ".webm", ".mov", ".m4v", ".ogv"},
    "js": {".js", ".mjs", ".cjs"},
    "css": {".css"},
    "html": {".html", ".htm"},
    "font": {".woff2", ".woff", ".ttf", ".otf", ".eot"},
    "data": {".json", ".txt", ".csv", ".xml", ".atlas", ".fnt"},
    "wasm": {".wasm", ".pck", ".data"},
    "3d": {".glb", ".gltf", ".ktx2", ".basis", ".bin", ".obj", ".fbx", ".usdz", ".drc"},
    "map": {".map"},
}
UNCOMPRESSED_AUDIO = {".wav", ".flac", ".aif", ".aiff"}
MB = 1000 * 1000


def kind_of(path):
    ext = os.path.splitext(path)[1].lower()
    for kind, exts in TYPES.items():
        if ext in exts:
            return kind
    return "other"


def image_size(data, ext):
    """Return (width, height) for PNG, GIF, JPEG and WebP headers, else None. No Pillow needed."""
    try:
        if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24:
            return struct.unpack(">II", data[16:24])
        if data[:6] in (b"GIF87a", b"GIF89a") and len(data) >= 10:
            return struct.unpack("<HH", data[6:10])
        if data[:4] == b"RIFF" and data[8:12] == b"WEBP" and len(data) >= 30:
            chunk = data[12:16]
            if chunk == b"VP8X":
                w = 1 + int.from_bytes(data[24:27], "little")
                h = 1 + int.from_bytes(data[27:30], "little")
                return (w, h)
            if chunk == b"VP8L":
                b = data[21:25]
                w = 1 + (((b[1] & 0x3F) << 8) | b[0])
                h = 1 + (((b[3] & 0xF) << 10) | (b[2] << 2) | ((b[1] & 0xC0) >> 6))
                return (w, h)
            if chunk == b"VP8 ":
                w, h = struct.unpack("<HH", data[26:30])
                return (w & 0x3FFF, h & 0x3FFF)
        if data[:2] == b"\xff\xd8":
            i = 2
            while i + 9 < len(data):
                if data[i] != 0xFF:
                    i += 1
                    continue
                marker = data[i + 1]
                if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
                    i += 2
                    continue
                seg = struct.unpack(">H", data[i + 2:i + 4])[0]
                if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                    h, w = struct.unpack(">HH", data[i + 5:i + 9])
                    return (w, h)
                i += 2 + seg
    except Exception:
        return None
    return None


def load_json(path, what):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except Exception as exc:
        raise SystemExit("error: cannot read %s %s: %s" % (what, path, exc))


def match_group(rel, groups):
    for name, patterns in groups:
        for pat in patterns:
            if fnmatch.fnmatchcase(rel, pat) or (pat.endswith("/**") and rel.startswith(pat[:-3] + "/")):
                return name
    return "ungrouped"


def scan(dist, groups):
    files = []
    for dirpath, dirnames, filenames in os.walk(dist):
        dirnames.sort()
        for name in sorted(filenames):
            if name in (".DS_Store",):
                continue
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, dist).replace(os.sep, "/")
            with open(full, "rb") as fh:
                data = fh.read()
            ext = os.path.splitext(name)[1].lower()
            kind = kind_of(name)
            entry = {
                "path": rel,
                "type": kind,
                "bytes": len(data),
                "gzip": len(gzip.compress(data, compresslevel=9, mtime=0)),
                "brotli": len(brotli.compress(data)) if brotli else None,
                "sha256": hashlib.sha256(data).hexdigest(),
                "group": match_group(rel, groups),
            }
            if kind == "image":
                dims = image_size(data[:65536], ext)
                if dims:
                    entry["width"], entry["height"] = int(dims[0]), int(dims[1])
            files.append(entry)
    files.sort(key=lambda f: f["path"])
    return files


def summarize(files):
    def agg(key):
        out = {}
        for f in files:
            k = f[key]
            a = out.setdefault(k, {"files": 0, "bytes": 0, "gzip": 0, "brotli": 0 if brotli else None})
            a["files"] += 1
            a["bytes"] += f["bytes"]
            a["gzip"] += f["gzip"]
            if brotli:
                a["brotli"] += f["brotli"]
        return dict(sorted(out.items()))

    total = {
        "files": len(files),
        "bytes": sum(f["bytes"] for f in files),
        "gzip": sum(f["gzip"] for f in files),
        "brotli": sum(f["brotli"] for f in files) if brotli else None,
    }
    return {"total": total, "by_type": agg("type"), "by_group": agg("group")}


def find_flags(files, bundle_budget):
    flags = []
    max_px = bundle_budget.get("image_max_px")
    max_file = bundle_budget.get("max_file_mb")
    seen = {}
    for f in files:
        ext = os.path.splitext(f["path"])[1].lower()
        if ext in UNCOMPRESSED_AUDIO:
            flags.append(("warn", f["path"], "uncompressed audio in the build; export AAC/MP3 (game-audio audio_export.sh)"))
        if f["type"] == "map":
            flags.append(("warn", f["path"], "source map shipped; exclude from the deployed folder unless intended"))
        if max_px and "width" in f and max(f["width"], f["height"]) > max_px:
            flags.append(("warn", f["path"], "image %dx%d exceeds image_max_px %d" % (f["width"], f["height"], max_px)))
        if ext == ".png" and f["bytes"] > 1 * MB:
            flags.append(("info", f["path"], "PNG over 1 MB; WebP/AVIF is usually 3-10x smaller for painted art"))
        if max_file and f["bytes"] > max_file * MB:
            flags.append(("fail", f["path"], "file %.2f MB exceeds max_file_mb %.2f" % (f["bytes"] / MB, max_file)))
        if f["bytes"] > 0:
            if f["sha256"] in seen:
                flags.append(("warn", f["path"], "duplicate of %s" % seen[f["sha256"]]))
            else:
                seen[f["sha256"]] = f["path"]
    flags.sort(key=lambda x: ({"fail": 0, "warn": 1, "info": 2}[x[0]], x[1], x[2]))
    return [{"level": a, "path": b, "note": c} for a, b, c in flags]


def check_budget(summary, bundle_budget):
    rows = []

    def add(name, actual_bytes, limit_mb):
        if limit_mb is None:
            return
        actual = actual_bytes / MB
        rows.append({"check": name, "actual_mb": round(actual, 3), "limit_mb": limit_mb, "ok": actual <= limit_mb})

    t = summary["total"]
    add("total", t["bytes"], bundle_budget.get("total_mb"))
    add("total gzip", t["gzip"], bundle_budget.get("total_gz_mb"))
    init = summary["by_group"].get("initial")
    if bundle_budget.get("initial_mb") is not None or bundle_budget.get("initial_gz_mb") is not None:
        add("initial", init["bytes"] if init else 0, bundle_budget.get("initial_mb"))
        add("initial gzip", init["gzip"] if init else 0, bundle_budget.get("initial_gz_mb"))
    for kind, limit in sorted((bundle_budget.get("by_type_mb") or {}).items()):
        a = summary["by_type"].get(kind)
        add("type " + kind, a["bytes"] if a else 0, limit)
    for group, limit in sorted((bundle_budget.get("group_mb") or {}).items()):
        a = summary["by_group"].get(group)
        add("group " + group, a["bytes"] if a else 0, limit)
    return rows


def mb(n):
    return "-" if n is None else "%.2f" % (n / MB)


def render_md(report, top):
    s = report["summary"]
    lines = []
    budget_rows = report["budget"]
    fails = [r for r in budget_rows if not r["ok"]] + [f for f in report["flags"] if f["level"] == "fail"]
    verdict = "OVER BUDGET" if fails else ("WITHIN BUDGET" if budget_rows else "NO BUDGET GIVEN")
    lines.append("# Bundle report - %s" % verdict)
    lines.append("")
    lines.append("Folder: `%s` - %d files, %s MB raw, %s MB gzip%s." % (
        report["dist"], s["total"]["files"], mb(s["total"]["bytes"]), mb(s["total"]["gzip"]),
        ("" if s["total"]["brotli"] is None else ", %s MB brotli" % mb(s["total"]["brotli"]))))
    lines.append("")
    if budget_rows:
        lines.append("## Budget")
        lines.append("")
        lines.append("| Check | Actual MB | Limit MB | Result |")
        lines.append("|---|---|---|---|")
        for r in budget_rows:
            lines.append("| %s | %.2f | %.2f | %s |" % (r["check"], r["actual_mb"], r["limit_mb"], "ok" if r["ok"] else "OVER"))
        lines.append("")
    prev = report.get("compare")
    lines.append("## By type")
    lines.append("")
    lines.append("| Type | Files | Raw MB | Gzip MB | Share | Delta MB |")
    lines.append("|---|---|---|---|---|---|")
    total = s["total"]["bytes"] or 1
    for kind, a in s["by_type"].items():
        delta = "-"
        if prev is not None:
            old = prev.get("by_type", {}).get(kind, {}).get("bytes", 0)
            delta = "%+.2f" % ((a["bytes"] - old) / MB)
        lines.append("| %s | %d | %s | %s | %d%% | %s |" % (kind, a["files"], mb(a["bytes"]), mb(a["gzip"]), round(100 * a["bytes"] / total), delta))
    if prev is not None:
        for kind in sorted(set(prev.get("by_type", {})) - set(s["by_type"])):
            lines.append("| %s | 0 | 0.00 | 0.00 | 0%% | %+.2f |" % (kind, -prev["by_type"][kind]["bytes"] / MB))
        lines.append("")
        lines.append("Total delta vs previous: %+.2f MB raw, %+.2f MB gzip." % (
            (s["total"]["bytes"] - prev["total"]["bytes"]) / MB, (s["total"]["gzip"] - prev["total"]["gzip"]) / MB))
    lines.append("")
    if len(s["by_group"]) > 1 or "ungrouped" not in s["by_group"]:
        lines.append("## By group (first load vs lazy per level)")
        lines.append("")
        lines.append("| Group | Files | Raw MB | Gzip MB |")
        lines.append("|---|---|---|---|")
        for g, a in s["by_group"].items():
            lines.append("| %s | %d | %s | %s |" % (g, a["files"], mb(a["bytes"]), mb(a["gzip"])))
        lines.append("")
    lines.append("## Heaviest %d files" % top)
    lines.append("")
    lines.append("| File | Type | Group | Raw MB | Gzip MB | Pixels |")
    lines.append("|---|---|---|---|---|---|")
    for f in sorted(report["files"], key=lambda f: (-f["bytes"], f["path"]))[:top]:
        px = "%dx%d" % (f["width"], f["height"]) if "width" in f else ""
        lines.append("| %s | %s | %s | %s | %s | %s |" % (f["path"], f["type"], f["group"], mb(f["bytes"]), mb(f["gzip"]), px))
    lines.append("")
    if report["flags"]:
        lines.append("## Flags")
        lines.append("")
        for fl in report["flags"]:
            lines.append("- [%s] `%s` - %s" % (fl["level"], fl["path"], fl["note"]))
        lines.append("")
    lines.append("Not checked by this script: decode time, GPU memory of decoded images, HTTP compression actually served by the host (check response headers), per-level load order.")
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Weigh a built web game by type, group and file; check budgets.")
    ap.add_argument("--root", default=".", help="game project root (default: current directory)")
    ap.add_argument("--dist", required=True, help="built folder relative to --root, e.g. game/dist")
    ap.add_argument("--groups", help="JSON of group -> globs (relative to --dist)")
    ap.add_argument("--budget", help="perf budget JSON with a 'bundle' object (relative to --root)")
    ap.add_argument("--compare", help="previous bundle JSON from this script (relative to --root)")
    ap.add_argument("--json", help="write the JSON report here (relative to --root)")
    ap.add_argument("--md", help="write the Markdown report here (relative to --root); default stdout")
    ap.add_argument("--top", type=int, default=15, help="how many heaviest files to list")
    try:
        args = ap.parse_args(argv)
    except SystemExit as exc:
        return 0 if exc.code == 0 else 2

    root = os.path.abspath(args.root)
    rp = lambda p: p if os.path.isabs(p) else os.path.join(root, p)  # noqa: E731
    dist = rp(args.dist)
    if not os.path.isdir(dist):
        print("error: build folder not found: %s" % dist, file=sys.stderr)
        return 2
    try:
        groups = []
        if args.groups:
            g = load_json(rp(args.groups), "groups")
            groups = [(k, list(v)) for k, v in g.items() if not k.startswith("_")]
        budget = load_json(rp(args.budget), "budget") if args.budget else {}
        bundle_budget = budget.get("bundle", {}) if isinstance(budget, dict) else {}
        prev = load_json(rp(args.compare), "previous report")["summary"] if args.compare else None
    except SystemExit as exc:
        print(str(exc), file=sys.stderr)
        return 2
    except (KeyError, TypeError, AttributeError) as exc:
        print("error: malformed input: %s" % exc, file=sys.stderr)
        return 2

    files = scan(dist, groups)
    if not files:
        print("error: no files in %s" % dist, file=sys.stderr)
        return 2
    summary = summarize(files)
    report = {
        "dist": os.path.relpath(dist, root).replace(os.sep, "/"),
        "summary": summary,
        "budget": check_budget(summary, bundle_budget),
        "flags": find_flags(files, bundle_budget),
        "files": files,
        "brotli_available": brotli is not None,
    }
    if prev is not None:
        report["compare"] = prev
    md = render_md(report, args.top)
    if args.json:
        out = rp(args.json)
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        data = dict(report)
        data.pop("compare", None)
        with open(out, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=1, sort_keys=True)
            fh.write("\n")
    if args.md:
        out = rp(args.md)
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(md)
    else:
        sys.stdout.write(md)
    over = any(not r["ok"] for r in report["budget"]) or any(f["level"] == "fail" for f in report["flags"])
    return 1 if over else 0


if __name__ == "__main__":
    sys.exit(main())
