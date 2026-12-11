#!/usr/bin/env python3
"""case_scan.py - find letter case set outside the one switch, in CSS and in canvas text.

Purpose
    "Capitals everywhere or nowhere": the case of every label must come from one design
    token (--label-case) so the register is consistent and can flip with a one-line change.
    In the source project dozens of CSS rules set capitals one by one, a canvas banner was
    out of reach of CSS, and the mix read as an accident. This scan lists every place that
    sets case on its own, so the build can route it through the switch.

Usage
    python3 case_scan.py --root . [--src game/src] [--src game/index.html] [--switch --label-case]
                         [--allow FILE] [--json] [--fail-on-flags]

Checks
    switch      the switch variable is defined (e.g. `:root { --label-case: none; }`)
    css-case    `text-transform: uppercase|capitalize|lowercase` not written as
                `text-transform: var(<switch>)` (CSS, SCSS, LESS, HTML <style>, JS/TS style strings)
    canvas-caps `fillText(` / `strokeText(` called with a string literal written in capitals
    engine-caps engine text objects created or set with a capitals literal: Phaser
                `this.add.text(x, y, "…")`, `add.bitmapText(x, y, font, "…")`, `.setText("…")`;
                PixiJS `new Text("…")`, `new BitmapText("…")`, `new Text({ text: "…" })`
                (a bitmap font that has only capitals is `case: uppercase` by decision:
                allow-list it and record it in design/ui-spec.md section 8)
    to-upper    `.toUpperCase()` / `.toLocaleUpperCase()` on a line that draws or sets text
                (fillText, strokeText, textContent, innerText, innerHTML, label)
    caps-literal a quoted all-capitals literal of 2+ words assigned to a text-like key
                (text, label, title, caption, button) in JS/TS/JSON data
Allow list
    --allow FILE: one entry per line, `path:line` or `path` (whole file) or a regex prefixed
    with `re:` matched against the flagged source line. Use it for the logo wordmark and
    deliberate exceptions recorded in design/ui-spec.md section 8.
Outputs
    A report on stdout (flags with file:line and the line), or JSON with --json.
Dependencies  Python 3.9+, standard library only.
Exit codes    0 done (or no flags with --fail-on-flags); 1 flags found with --fail-on-flags,
              or the switch is missing with --fail-on-flags; 2 bad arguments.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

EXTS = {".css", ".scss", ".sass", ".less", ".html", ".htm", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx",
        ".vue", ".svelte", ".json"}
SKIP_DIRS = {"node_modules", "dist", "build", ".git", ".cache", "coverage", "vendor"}

RE_TT = re.compile(r"text-transform\s*:\s*([^;\"'}\n]+)", re.I)
RE_TT_JS = re.compile(r"textTransform\s*[:=]\s*['\"]([a-z-]+)['\"]")
RE_DRAW = re.compile(r"\b(fillText|strokeText)\s*\(\s*(['\"`])((?:(?!\2).)*)\2")
_Q = r"(['\"`])((?:(?!\{q}).)*)\{q}"
RE_ENGINE = [
    ("add.text", re.compile(r"\.add\.text\s*\(\s*[^,()]+,\s*[^,()]+,\s*" + _Q.format(q=1))),
    ("bitmapText", re.compile(r"\bbitmapText\s*\(\s*[^,()]+,\s*[^,()]+,\s*[^,()]+,\s*" + _Q.format(q=1))),
    ("setText", re.compile(r"\.setText\s*\(\s*" + _Q.format(q=1))),
    ("new Text", re.compile(r"\bnew\s+(?:PIXI\.)?(?:Bitmap)?Text\s*\(\s*" + _Q.format(q=1))),
    ("new Text({text})", re.compile(r"\bnew\s+(?:PIXI\.)?(?:Bitmap)?Text\s*\(\s*\{[^}]*?\btext\s*:\s*" + _Q.format(q=1))),
]
RE_UPPER = re.compile(r"\.to(Locale)?UpperCase\s*\(")
RE_TEXT_SINK = re.compile(r"fillText|strokeText|textContent|innerText|innerHTML|setText|bitmapText|\blabel\b|\btitle\b|\btext\b|\bText\b")
RE_KEY_LIT = re.compile(r"\b(text|label|title|caption|button|btn)\w*['\"]?\s*[:=]\s*(['\"])((?:(?!\2).)*)\2", re.I)


def is_caps(s: str, min_words: int = 1) -> bool:
    if "${" in s:
        s = re.sub(r"\$\{[^}]*\}", "", s)
    letters = re.sub(r"[^A-Za-z\u00C0-\u00D6\u00D8-\u00F6\u00F8-\u00FF\u0100-\u017E\u0400-\u04FF]", "", s)
    words = [w for w in re.split(r"\s+", s.strip()) if re.search(r"[A-Za-z\u00C0-\u017E\u0400-\u04FF]", w)]
    return len(letters) >= 2 and letters.upper() == letters and letters.lower() != letters and len(words) >= min_words


def load_allow(path: Path | None):
    plain, regexes = set(), []
    if path and path.is_file():
        for ln in path.read_text(encoding="utf-8").splitlines():
            ln = ln.strip()
            if not ln or ln.startswith("#"):
                continue
            if ln.startswith("re:"):
                regexes.append(re.compile(ln[3:]))
            else:
                plain.add(ln)
    return plain, regexes


def iter_files(root: Path, srcs: list[str]):
    for s in srcs:
        p = (root / s).resolve()
        if p.is_file():
            yield p
        elif p.is_dir():
            for f in sorted(p.rglob("*")):
                if f.is_file() and f.suffix.lower() in EXTS and not (set(f.relative_to(p).parts) & SKIP_DIRS):
                    yield f


def scan(root: Path, srcs: list[str], switch: str, allow_file: Path | None) -> dict:
    plain, regexes = load_allow(allow_file)
    flags, switch_defs, files = [], [], 0
    var_ref = re.compile(r"var\(\s*" + re.escape(switch) + r"\b")
    for f in iter_files(root, srcs):
        files += 1
        rel = str(f.relative_to(root)) if str(f).startswith(str(root)) else str(f)
        try:
            text = f.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for i, line in enumerate(text.splitlines(), 1):
            if re.search(re.escape(switch) + r"\s*:", line):
                switch_defs.append(f"{rel}:{i}")
            found = []
            for m in RE_TT.finditer(line):
                val = m.group(1).strip()
                if var_ref.search(val) or val.lower() in ("none", "inherit", "initial", "unset"):
                    continue
                found.append(("css-case", f"text-transform: {val}"))
            for m in RE_TT_JS.finditer(line):
                if m.group(1).lower() not in ("none", "inherit", "initial", "unset"):
                    found.append(("css-case", f"textTransform = {m.group(1)}"))
            for m in RE_DRAW.finditer(line):
                if is_caps(m.group(3)):
                    found.append(("canvas-caps", f'{m.group(1)}("{m.group(3)[:40]}")'))
            for name, rx in RE_ENGINE:
                for m in rx.finditer(line):
                    if is_caps(m.group(2)):
                        found.append(("engine-caps", f'{name}("{m.group(2)[:40]}")'))
            if RE_UPPER.search(line) and RE_TEXT_SINK.search(line):
                found.append(("to-upper", "toUpperCase() on displayed text"))
            if f.suffix.lower() in (".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".json", ".vue", ".svelte"):
                for m in RE_KEY_LIT.finditer(line):
                    if is_caps(m.group(3), min_words=2):
                        found.append(("caps-literal", f'{m.group(1)}: "{m.group(3)[:40]}"'))
            for kind, what in found:
                if rel in plain or f"{rel}:{i}" in plain or any(r.search(line) for r in regexes):
                    continue
                flags.append({"check": kind, "file": rel, "line": i, "what": what, "source": line.strip()[:160]})
    return {"switch": switch, "switch_defined": switch_defs, "files": files, "flags": flags}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Find letter case set outside the --label-case switch.")
    ap.add_argument("--root", default=".", help="game project root (default: current directory)")
    ap.add_argument("--src", action="append", default=None,
                    help="file or folder relative to root; repeatable (default: game)")
    ap.add_argument("--switch", default="--label-case", help="name of the case variable (default --label-case)")
    ap.add_argument("--allow", default=None, help="allow-list file relative to root")
    ap.add_argument("--json", action="store_true", help="print JSON")
    ap.add_argument("--fail-on-flags", action="store_true", help="exit 1 on any flag or a missing switch")
    a = ap.parse_args(argv)
    root = Path(a.root).resolve()
    srcs = a.src or ["game"]
    if not any((root / s).exists() for s in srcs):
        print(f"error: none of {srcs} exists under {root}", file=sys.stderr)
        return 2
    res = scan(root, srcs, a.switch, root / a.allow if a.allow else None)
    if a.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        verdict = "CLEAN" if not res["flags"] and res["switch_defined"] else "FLAGS"
        print(f"{verdict}: {res['files']} files, {len(res['flags'])} flags; switch {a.switch} "
              f"{'defined at ' + ', '.join(res['switch_defined'][:3]) if res['switch_defined'] else 'NOT DEFINED'}")
        by = {}
        for fl in res["flags"]:
            by.setdefault(fl["check"], []).append(fl)
        for kind, items in sorted(by.items()):
            print(f"\n{kind} ({len(items)}):")
            for fl in items:
                print(f"  {fl['file']}:{fl['line']}  {fl['what']}  | {fl['source']}")
    if a.fail_on_flags and (res["flags"] or not res["switch_defined"]):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
