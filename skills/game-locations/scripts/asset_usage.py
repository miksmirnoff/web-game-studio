#!/usr/bin/env python3
"""
asset_usage.py - list every place a kind of asset or a shared scene is used.

Purpose
  Part of the game-locations skill (web-game-studio plugin). Two jobs:
  1. Before replacing a kind of asset (video loops, AI backgrounds, code placeholders),
     list EVERY reference to it, so the plan marks each one "in scope" or "out of scope"
     instead of fixing only the screens the user named.
  2. Before changing or auditing a shared scene, list every reader of it (title,
     cutscenes, ending, fallbacks), so each one gets checked.
  After the change, run it again with --expect-zero to prove nothing is left.

Usage
  python3 asset_usage.py game/src --pattern "\\.(mp4|webm)\\b"
  python3 asset_usage.py game --pattern "harborNight|harbor-night" --ext .ts,.js,.json
  python3 asset_usage.py game --pattern "\\.mp4" --files "*.mp4,*.webm" --md reviews/usage-video.md
  python3 asset_usage.py game/src --pattern "\\.(mp4|webm)\\b" --expect-zero
  Every form takes --root DIR (game project root, default: current directory); FOLDER
  and --md resolve from it.

Inputs
  FOLDER       folder to scan (the game's source, data and public folders)
  --pattern    regular expression, repeatable; a line matching any pattern is listed
  --ext        comma list of file extensions to scan
               (default .ts,.tsx,.js,.mjs,.cjs,.jsx,.json,.html,.css,.vue,.svelte,.gd,.tscn,.cs)
  --files      comma list of glob patterns for asset FILES to inventory (size and
               whether any scanned text mentions the file name)
  --exclude    comma list of folder names to skip (default node_modules,.git,dist,build,.cache)

Outputs
  Markdown on stdout (or --md PATH): table of matches (file, line, text, scope column to
  fill in) and, with --files, a table of asset files with size and "referenced" yes/no.
  Sorted, deterministic.

Dependencies
  Python 3.9+ standard library only.

Exit codes
  0 done (or zero matches with --expect-zero)   1 matches found with --expect-zero
  2 bad input or usage
"""

import argparse
import fnmatch
import os
import re
import sys

DEFAULT_EXT = ".ts,.tsx,.js,.mjs,.cjs,.jsx,.json,.html,.css,.vue,.svelte,.gd,.tscn,.cs"
DEFAULT_EXCLUDE = "node_modules,.git,dist,build,.cache"


def split_list(text):
    return [t.strip() for t in (text or "").split(",") if t.strip()]


def walk(root, exclude):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in exclude)
        for name in sorted(filenames):
            yield os.path.join(dirpath, name)


def main(argv=None):
    ap = argparse.ArgumentParser(description="List every reference to an asset kind or a shared scene.")
    ap.add_argument("folder", help="folder to scan, relative to --root")
    ap.add_argument("--root", default=".", help="game project root (default: current directory); relative paths resolve from it")
    ap.add_argument("--pattern", action="append", required=True, help="regex; repeatable")
    ap.add_argument("--ext", default=DEFAULT_EXT, help="file extensions to scan (comma list)")
    ap.add_argument("--files", help="glob patterns of asset files to inventory (comma list)")
    ap.add_argument("--exclude", default=DEFAULT_EXCLUDE, help="folder names to skip (comma list)")
    ap.add_argument("--md", help="write the markdown report here instead of stdout")
    ap.add_argument("--expect-zero", action="store_true", help="exit 1 if any reference remains")
    ap.add_argument("--max-line", type=int, default=140, help="truncate matched lines to this length")
    args = ap.parse_args(argv)
    rooted = lambda q: q if not q or os.path.isabs(q) else os.path.join(args.root, q)
    args.md = rooted(args.md)
    args.root = rooted(args.folder)  # below, "root" is the folder being scanned

    if not os.path.isdir(args.root):
        sys.stderr.write("asset_usage: not a folder: %s\n" % args.root)
        return 2
    try:
        patterns = [re.compile(p) for p in args.pattern]
    except re.error as exc:
        sys.stderr.write("asset_usage: bad --pattern: %s\n" % exc)
        return 2
    exts = tuple(e if e.startswith(".") else "." + e for e in split_list(args.ext))
    exclude = set(split_list(args.exclude))
    file_globs = split_list(args.files)

    matches = []
    texts = []
    assets = []
    for path in walk(args.root, exclude):
        rel = os.path.relpath(path, args.root)
        base = os.path.basename(path)
        if file_globs and any(fnmatch.fnmatch(base, g) for g in file_globs):
            assets.append((rel, os.path.getsize(path)))
        if not path.endswith(exts):
            continue
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                content = fh.read()
        except OSError:
            continue
        texts.append(content)
        for no, line in enumerate(content.splitlines(), 1):
            if any(p.search(line) for p in patterns):
                shown = line.strip()
                if len(shown) > args.max_line:
                    shown = shown[: args.max_line - 3] + "..."
                matches.append((rel, no, shown))

    out = []
    out.append("# Asset usage: %s" % ", ".join("`%s`" % p for p in args.pattern))
    out.append("")
    out.append("Folder: `%s` | files with matches: %d | matching lines: %d"
               % (args.folder, len({m[0] for m in matches}), len(matches)))
    out.append("")
    if matches:
        out.append("| File | Line | Text | Scope (in / out / ask) |")
        out.append("|---|---|---|---|")
        for rel, no, shown in matches:
            out.append("| %s | %d | `%s` |  |" % (rel, no, shown.replace("|", "\\|").replace("`", "'")))
    else:
        out.append("No references found.")
    if file_globs:
        out.append("")
        out.append("## Asset files (%s)" % ", ".join(file_globs))
        out.append("")
        if assets:
            joined = "\n".join(texts)
            total = 0
            out.append("| File | KB | Referenced by name |")
            out.append("|---|---|---|")
            for rel, size in assets:
                total += size
                ref = "yes" if os.path.basename(rel) in joined else "no"
                out.append("| %s | %.1f | %s |" % (rel, size / 1024.0, ref))
            out.append("")
            out.append("Total: %d file(s), %.1f KB" % (len(assets), total / 1024.0))
        else:
            out.append("No asset files match.")
    out.append("")
    out.append("Not covered: names built at runtime from parts (e.g. `'loop-' + id + '.mp4'`); "
               "search for the parts too, then confirm with a full playthrough that makes zero requests "
               "for the replaced kind.")
    report = "\n".join(out) + "\n"
    if args.md:
        with open(args.md, "w", encoding="utf-8") as fh:
            fh.write(report)
        print("asset_usage: %d matching line(s); report written to %s" % (len(matches), args.md))
    else:
        sys.stdout.write(report)
    if args.expect_zero and matches:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
