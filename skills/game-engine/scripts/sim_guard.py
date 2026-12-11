#!/usr/bin/env python3
"""sim_guard.py - find calls that break a deterministic, headless simulation.

Purpose:  The architecture contract says simulation and data code never read the wall clock,
          never use unseeded randomness and never touch the DOM, rendering, audio, storage or
          the network, and never import view/UI modules. One stray Math.random makes balance
          runs unrepeatable; one `document` makes the sim crash in Node. This script greps the
          folders the contract names and lists every hit with file and line.

Usage:    python3 sim_guard.py --root . --path game/src/sim --path game/src/data
              [--forbid-import view,ui,render,audio,gfx,scenes] [--exclude "*.test.*"] [--json]
          Example on the plugin's fixture (classic script, one file):
              python3 scripts/sim_guard.py --root fixture --path sim.js

Inputs:   Folders or files under --root. Languages by extension: JavaScript/TypeScript
          (.js .mjs .cjs .jsx .ts .tsx .mts .cts), GDScript (.gd), C# (.cs), Lua (.lua).
          A line containing "sim-guard: allow" is skipped (say why in the same comment).
Outputs:  Hits as "path:line  rule  code" (or JSON with --json); a summary line.
Deps:     Python 3.9+, standard library only. No network.
Exit:     0 no hits; 1 hits found; 2 bad arguments or a path that does not exist.
"""
import argparse
import fnmatch
import json
import re
import sys
from pathlib import Path

JS = (".js", ".mjs", ".cjs", ".jsx", ".ts", ".tsx", ".mts", ".cts")
RULES = {
    "js": [
        ("unseeded random", r"\bMath\.random\s*\("),
        ("crypto random", r"\bcrypto\.(getRandomValues|randomUUID)\s*\("),
        ("wall clock", r"\bDate\.now\s*\(|\bnew\s+Date\s*\(|\bperformance\.now\s*\("),
        ("timer", r"\b(setTimeout|setInterval|requestAnimationFrame|queueMicrotask)\s*\("),
        ("DOM / browser global", r"\b(window|document|navigator|location|localStorage|sessionStorage|indexedDB)\s*[\.\[]"),
        ("rendering", r"\.getContext\s*\(|\bOffscreenCanvas\b|\bImage\s*\(|\bPath2D\b"),
        ("audio", r"\b(AudioContext|webkitAudioContext|HTMLAudioElement)\b|\bnew\s+Audio\s*\("),
        ("network", r"\bfetch\s*\(|\bXMLHttpRequest\b|\bWebSocket\b"),
    ],
    "gd": [
        ("unseeded random", r"\b(randf|randi|randf_range|randi_range|randfn|randomize)\s*\("),
        ("wall clock", r"\bTime\.get_(ticks_msec|ticks_usec|unix_time_from_system|datetime\w*)\s*\(|\bOS\.get_ticks"),
        ("scene tree / input", r"\bget_tree\s*\(|\bInput\.|\bget_viewport\s*\("),
        ("rendering", r"\b(queue_redraw|draw_\w+)\s*\("),
    ],
    "cs": [
        ("unseeded random", r"\bUnityEngine\.Random\b|\bRandom\.(Range|value|insideUnitCircle|onUnitSphere)\b|\bnew\s+(System\.)?Random\s*\(\s*\)"),
        ("wall clock", r"\bTime\.(time|deltaTime|realtimeSinceStartup|unscaledTime)\b|\bDateTime\.(Now|UtcNow)\b|\bStopwatch\b"),
        ("engine objects / input", r"\b(GameObject|Transform|Input|Camera|AudioSource)\.\w|\bFindObjectOfType\b"),
    ],
    "lua": [
        ("unseeded random", r"\bmath\.random\s*\("),
        ("wall clock", r"\bos\.(time|clock)\s*\(|\bsocket\.gettime\s*\("),
    ],
}
COMMENT = {"js": "//", "gd": "#", "cs": "//", "lua": "--"}
IMPORT_RE = {
    "js": re.compile(r"""(?:\bfrom\s+|\bimport\s*\(\s*|\brequire\s*\(\s*|^\s*import\s+)["']([^"']+)["']"""),
    "gd": re.compile(r"""\b(?:preload|load)\s*\(\s*["']([^"']+)["']"""),
    "cs": re.compile(r"""^\s*using\s+([\w.]+)\s*;"""),
    "lua": re.compile(r"""\brequire\s*\(?\s*["']([^"']+)["']"""),
}


def lang_of(p: Path):
    s = p.suffix.lower()
    if s in JS:
        return "js"
    return {".gd": "gd", ".cs": "cs", ".lua": "lua"}.get(s)


def code_part(line: str, lang: str) -> str:
    """Drop a trailing line comment (rough: ignores comment markers inside strings)."""
    mark = COMMENT[lang]
    idx = line.find(mark)
    if lang == "js":
        # keep '://' in URLs
        while idx > 0 and line[idx - 1] == ":":
            idx = line.find(mark, idx + 2)
    return line if idx < 0 else line[:idx]


def scan_file(path: Path, rel: str, forbid, hits):
    lang = lang_of(path)
    if not lang:
        return 0
    text = path.read_text(encoding="utf-8", errors="replace")
    in_block = False
    for n, raw in enumerate(text.splitlines(), 1):
        if "sim-guard: allow" in raw:
            continue
        line = raw
        if lang in ("js", "cs"):
            if in_block:
                end = line.find("*/")
                if end < 0:
                    continue
                line, in_block = line[end + 2:], False
            line = re.sub(r"/\*.*?\*/", "", line)
            start = line.find("/*")
            if start >= 0:
                line, in_block = line[:start], True
        line = code_part(line, lang)
        if not line.strip():
            continue
        for name, pat in RULES[lang]:
            if re.search(pat, line):
                hits.append({"file": rel, "line": n, "rule": name, "code": raw.strip()[:160]})
        if forbid:
            for m in IMPORT_RE[lang].finditer(line):
                target = m.group(1)
                parts = re.split(r"[/\\.]", target.lower())
                bad = [f for f in forbid if f in parts]
                if bad:
                    hits.append({"file": rel, "line": n, "rule": f"forbidden import ({bad[0]})",
                                 "code": raw.strip()[:160]})
    return 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("--root", default=".", help="game project root (default: current directory)")
    ap.add_argument("--path", action="append", required=True,
                    help="folder or file under --root holding simulation or data code (repeatable)")
    ap.add_argument("--forbid-import", default="view,ui,render,renderer,audio,gfx,scenes,dom",
                    help="comma list of module/folder names the simulation must not import ('' to disable)")
    ap.add_argument("--exclude", action="append", default=[], help="glob of files to skip (repeatable)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    root = Path(args.root)
    forbid = [f.strip().lower() for f in args.forbid_import.split(",") if f.strip()]
    hits, scanned = [], 0
    for p in args.path:
        target = root / p
        if not target.exists():
            print(f"not found: {target}", file=sys.stderr)
            return 2
        files = [target] if target.is_file() else sorted(x for x in target.rglob("*") if x.is_file())
        for f in files:
            rel = str(f.relative_to(root)) if f.is_relative_to(root) else str(f)
            if any(fnmatch.fnmatch(f.name, g) or fnmatch.fnmatch(rel, g) for g in args.exclude):
                continue
            if "node_modules" in f.parts:
                continue
            scanned += scan_file(f, rel, forbid, hits)

    if args.json:
        print(json.dumps({"scanned_files": scanned, "hits": hits, "verdict": "FAIL" if hits else "PASS"}, indent=2))
    else:
        for h in hits:
            print(f"{h['file']}:{h['line']}  {h['rule']}  {h['code']}")
        print(f"{'FAIL' if hits else 'PASS'} - {len(hits)} hit(s) in {scanned} file(s)")
        if scanned == 0:
            print("note: no source files with a known extension were found", file=sys.stderr)
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
