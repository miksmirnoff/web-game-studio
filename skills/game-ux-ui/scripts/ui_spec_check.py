#!/usr/bin/env python3
"""ui_spec_check.py - lint design/ui-spec.md before it is locked or handed to the build.

Purpose
    The UI spec is the contract the build and the audits test against. This check makes
    sure it is complete enough to test: a viewport matrix, a screen inventory where every
    menu and card screen has exactly one primary action, a roles table per screen whose
    roles and ranks come from the fixed vocabulary, a letter-case switch, and a
    machine-readable ui-budgets block that agrees with the tables.

Usage
    python3 ui_spec_check.py --root . [--spec design/ui-spec.md] [--viewports design/viewports.json]
                             [--strict] [--json]
    python3 ui_spec_check.py --root . --print-viewport-args
        prints `--viewport <id>=<W>x<H>@<dpr>:<touch|mouse> ...` from design/viewports.json, else
        from section 1 (defaults dpr 2, input mouse). For one-off commands only: viewport_walk.mjs
        and ui_probe.mjs read design/viewports.json themselves, so never pipe this into them
        (an unquoted $VAR does not split into words in zsh).

Inputs
    design/ui-spec.md made from game-ux-ui/templates/ui-spec.md (section numbers and table
    headers kept). Optional design/viewports.json (templates/viewports.json) is compared
    with section 1.
Outputs
    A report on stdout: PASS / FAIL, then errors and warnings with line numbers.
    --json prints {"verdict", "errors", "warnings", "screens", "viewports"}.
Rules (errors)
    missing sections 1, 4, 5 or the ui-budgets block; invalid JSON in the block; unknown role
    or rank; a button without a rank; a menu or card screen with zero or several primary
    buttons; duplicate screen ids; case switch not "none" or "uppercase".
Rules (warnings; errors with --strict)
    template placeholders left; a screen of section 4 without an elements block; a screen
    missing from ui-budgets.screens or with a different kind; viewports.json differing from
    section 1; a rank on a non-button; duplicate element ids; no touch row while the input
    model mentions touch; section 8 switch differing from the block.
Dependencies  Python 3.9+, standard library only.
Exit codes    0 PASS (warnings allowed unless --strict); 1 FAIL; 2 file missing or unreadable.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROLES = {"button", "heading", "label", "status", "selected", "decor"}
RANKS = {"primary", "secondary", "service", "destructive"}
KINDS = {"menu", "card", "play", "cutscene"}
EMPTY = {"", "—", "-", "–", "n/a"}


def clean(cell: str) -> str:
    return cell.strip().strip("`").strip()


def sections(lines: list[str]) -> dict[str, int]:
    """Map '1', '4', ... to the line index of '## N.' headings."""
    out = {}
    for i, ln in enumerate(lines):
        m = re.match(r"^##\s+(\d+)\.", ln)
        if m:
            out.setdefault(m.group(1), i)
    return out


def table_after(lines: list[str], start: int, stop: int) -> tuple[list[str], list[tuple[int, list[str]]]]:
    """First Markdown table between start and stop: (header, [(line_no, cells)])."""
    header, rows, in_table = [], [], False
    for i in range(start, min(stop, len(lines))):
        ln = lines[i].strip()
        if ln.startswith("<!--"):
            continue
        if ln.startswith("|"):
            cells = [c.strip() for c in ln.strip("|").split("|")]
            if not in_table:
                header, in_table = [clean(c).lower() for c in cells], True
            elif all(re.fullmatch(r":?-{2,}:?", c.strip()) for c in cells if c.strip()):
                continue
            else:
                rows.append((i + 1, cells))
        elif in_table:
            break
    return header, rows


def col(header: list[str], *names: str) -> int | None:
    for n in names:
        for i, h in enumerate(header):
            if h.startswith(n):
                return i
    return None


def parse_window(s: str):
    m = re.search(r"(\d{3,4})\s*[x×]\s*(\d{3,4})", s)
    return (int(m.group(1)), int(m.group(2))) if m else None


def check(spec_path: Path, vp_path: Path | None, strict: bool) -> dict:
    text = spec_path.read_text(encoding="utf-8")
    lines = text.splitlines()
    errors, warnings = [], []
    secs = sections(lines)
    order = sorted((int(k), v) for k, v in secs.items())

    def end_of(num: str) -> int:
        start = secs[num]
        later = [v for k, v in order if v > start]
        return later[0] if later else len(lines)

    ph = [i + 1 for i, ln in enumerate(lines) if "{{" in ln and not ln.strip().startswith("<!--")]
    if ph:
        warnings.append(f"template placeholders left on {len(ph)} line(s), first at line {ph[0]}")

    # Section 1: viewport matrix
    windows = []
    if "1" not in secs:
        errors.append("section '## 1. Targets — viewport matrix and input' is missing")
    else:
        hdr, rows = table_after(lines, secs["1"], end_of("1"))
        wi, ii = col(hdr, "window"), col(hdr, "input")
        for ln, cells in rows:
            if wi is None or wi >= len(cells):
                continue
            w = parse_window(cells[wi])
            if w:
                windows.append({"line": ln, "w": w[0], "h": w[1],
                                "input": clean(cells[ii]).lower() if ii is not None and ii < len(cells) else ""})
        if not windows:
            errors.append(f"section 1 (line {secs['1'] + 1}): no viewport rows with a WxH window")
        body = "\n".join(lines[secs["1"]:end_of("1")]).lower()
        if "touch" in body.split("input model:")[-1] and windows and not any("touch" in w["input"] for w in windows):
            warnings.append("input model mentions touch but no viewport row uses touch input")
    if vp_path and vp_path.is_file() and windows:
        try:
            data = json.loads(vp_path.read_text(encoding="utf-8"))
            vps = {(v["w"], v["h"]) for v in (data.get("viewports", data) if isinstance(data, dict) else data)}
            spec_set = {(w["w"], w["h"]) for w in windows}
            if vps != spec_set:
                warnings.append(f"{vp_path.name} differs from section 1: only in json {sorted(vps - spec_set)}, "
                                f"only in spec {sorted(spec_set - vps)}")
        except (json.JSONDecodeError, KeyError, TypeError) as e:
            warnings.append(f"{vp_path.name} unreadable: {e}")

    # Section 4: screen inventory
    screens: dict[str, dict] = {}
    if "4" not in secs:
        errors.append("section '## 4. Screen inventory and flows' is missing")
    else:
        hdr, rows = table_after(lines, secs["4"], end_of("4"))
        si, ki, pi = col(hdr, "screen id", "screen"), col(hdr, "kind"), col(hdr, "primary")
        if si is None or pi is None:
            errors.append(f"section 4 (line {secs['4'] + 1}): table needs 'Screen id' and 'Primary action' columns")
        else:
            for ln, cells in rows:
                sid = clean(cells[si]) if si < len(cells) else ""
                if not sid or "{{" in sid:
                    continue
                kind = clean(cells[ki]).lower() if ki is not None and ki < len(cells) else ""
                prim = clean(cells[pi]) if pi < len(cells) else ""
                if sid in screens:
                    errors.append(f"line {ln}: duplicate screen id '{sid}'")
                screens[sid] = {"line": ln, "kind": kind, "primary": prim, "elements": 0, "primaries": 0}
                if kind and kind not in KINDS:
                    errors.append(f"line {ln}: screen '{sid}' kind '{kind}' not in {sorted(KINDS)}")
                if kind in ("menu", "card") and prim in EMPTY:
                    errors.append(f"line {ln}: {kind} screen '{sid}' has no primary action")
                if re.search(r"\s/\s|;|\band\b", prim):
                    warnings.append(f"line {ln}: screen '{sid}' primary action '{prim}' looks like more than one")
        if not screens:
            errors.append("section 4: no screens listed")

    # Section 5: elements per screen
    element_ids: dict[str, int] = {}
    if "5" not in secs:
        errors.append("section '## 5. Elements by screen' is missing")
    else:
        end5 = end_of("5")
        blocks = [(i, re.match(r"^###\s+Screen:\s*(.+?)\s*$", lines[i]).group(1).strip("` "))
                  for i in range(secs["5"], end5) if re.match(r"^###\s+Screen:", lines[i])]
        for bi, (start, sid) in enumerate(blocks):
            if "{{" in sid:
                continue
            stop = blocks[bi + 1][0] if bi + 1 < len(blocks) else end5
            hdr, rows = table_after(lines, start + 1, stop)
            ei, ri, rk = col(hdr, "element"), col(hdr, "role"), col(hdr, "rank")
            if ri is None:
                errors.append(f"line {start + 1}: screen block '{sid}' has no table with a Role column")
                continue
            info = screens.setdefault(sid, {"line": start + 1, "kind": "", "primary": "", "elements": 0, "primaries": 0,
                                            "unlisted": True})
            for ln, cells in rows:
                eid = clean(cells[ei]) if ei is not None and ei < len(cells) else ""
                role = clean(cells[ri]).lower() if ri < len(cells) else ""
                rank = clean(cells[rk]).lower() if rk is not None and rk < len(cells) else ""
                if "{{" in eid + role + rank:
                    continue
                info["elements"] += 1
                if eid:
                    if eid in element_ids:
                        warnings.append(f"line {ln}: element id '{eid}' also on line {element_ids[eid]}")
                    element_ids[eid] = ln
                if role not in ROLES:
                    errors.append(f"line {ln}: element '{eid}' role '{role}' not in {sorted(ROLES)}")
                    continue
                if role == "button":
                    if rank in EMPTY:
                        errors.append(f"line {ln}: button '{eid}' has no rank")
                    elif rank not in RANKS:
                        errors.append(f"line {ln}: button '{eid}' rank '{rank}' not in {sorted(RANKS)}")
                    elif rank == "primary":
                        info["primaries"] += 1
                elif rank not in EMPTY:
                    warnings.append(f"line {ln}: '{eid}' is a {role} but has rank '{rank}' (ranks are for buttons)")
            if info.get("unlisted"):
                warnings.append(f"line {start + 1}: screen '{sid}' has an elements block but is not in section 4")
        for sid, info in screens.items():
            if info.get("unlisted"):
                continue
            if info["elements"] == 0:
                warnings.append(f"screen '{sid}' (line {info['line']}): no '### Screen: {sid}' elements block")
                continue
            if info["kind"] in ("menu", "card") and info["primaries"] != 1:
                errors.append(f"screen '{sid}': {info['primaries']} primary buttons in section 5 (needs exactly 1)")
            if info["kind"] == "play" and info["primaries"] > 1:
                errors.append(f"screen '{sid}': {info['primaries']} primary buttons on a play screen (at most 1)")

    # ui-budgets block
    budgets = None
    m = re.search(r"```json\s+ui-budgets\s*\n(.*?)```", text, re.S)
    if not m:
        errors.append("no ```json ui-budgets``` block (section 16)")
    else:
        try:
            budgets = json.loads(m.group(1))
        except json.JSONDecodeError as e:
            errors.append(f"ui-budgets block is not valid JSON: {e}")
    if budgets is not None:
        if budgets.get("case") not in ("none", "uppercase"):
            errors.append(f"ui-budgets.case is '{budgets.get('case')}', must be 'none' or 'uppercase'")
        smap = budgets.get("screens", {}) or {}
        for sid, kind in smap.items():
            if kind not in KINDS:
                errors.append(f"ui-budgets.screens['{sid}'] kind '{kind}' not in {sorted(KINDS)}")
        for sid, info in screens.items():
            if info.get("unlisted"):
                continue
            if sid not in smap:
                warnings.append(f"screen '{sid}' missing from ui-budgets.screens (its word cap will not be applied)")
            elif info["kind"] and smap[sid] != info["kind"]:
                warnings.append(f"screen '{sid}': kind '{info['kind']}' in section 4 but '{smap[sid]}' in ui-budgets")
        if "8" in secs:
            sec8 = "\n".join(lines[secs["8"]:end_of("8")])
            sm = re.search(r"--label-case:\s*`?\s*\{?\{?\s*(none|uppercase)", sec8)
            if sm and sm.group(1) != budgets.get("case"):
                warnings.append(f"section 8 switch is '{sm.group(1)}' but ui-budgets.case is '{budgets.get('case')}'")
        else:
            warnings.append("section '## 8. Letter case' is missing")

    if strict:
        errors, warnings = errors + warnings, []
    return {"verdict": "FAIL" if errors else "PASS", "errors": errors, "warnings": warnings,
            "screens": {k: {kk: vv for kk, vv in v.items() if kk != "unlisted"} for k, v in screens.items()},
            "viewports": windows}


def print_viewport_args(root: Path, spec: Path, vp_path: Path | None) -> int:
    rows = []
    if vp_path and vp_path.is_file():
        try:
            data = json.loads(vp_path.read_text(encoding="utf-8"))
            for v in (data.get("viewports", data) if isinstance(data, dict) else data):
                rows.append((v.get("id") or f"{v['w']}x{v['h']}", v["w"], v["h"], v.get("dpr", 2),
                             v.get("input") or "mouse"))
        except (json.JSONDecodeError, KeyError, TypeError) as e:
            print(f"error: {vp_path} unreadable: {e}", file=sys.stderr)
            return 2
    elif spec.is_file():
        lines = spec.read_text(encoding="utf-8").splitlines()
        secs = sections(lines)
        if "1" in secs:
            nxt = [v for k, v in secs.items() if v > secs["1"]]
            hdr, trs = table_after(lines, secs["1"], min(nxt) if nxt else len(lines))
            ii, wi, di, ni = col(hdr, "id"), col(hdr, "window"), col(hdr, "dpr"), col(hdr, "input")
            for _, cells in trs:
                w = parse_window(cells[wi]) if wi is not None and wi < len(cells) else None
                if not w or "{{" in "".join(cells):
                    continue
                name = clean(cells[ii]) if ii is not None and ii < len(cells) else f"{w[0]}x{w[1]}"
                try:
                    dpr = float(clean(cells[di])) if di is not None and di < len(cells) else 2
                except ValueError:
                    dpr = 2
                inp = "touch" if ni is not None and ni < len(cells) and "touch" in cells[ni].lower() else "mouse"
                rows.append((name, w[0], w[1], dpr, inp))
    if not rows:
        print("error: no viewports in design/viewports.json or section 1 of the spec", file=sys.stderr)
        return 2
    fmt = lambda d: str(int(d)) if float(d).is_integer() else str(d)
    print(" ".join(f"--viewport {n}={w}x{h}@{fmt(d)}:{i}" for n, w, h, d, i in rows))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Lint design/ui-spec.md (game-ux-ui).")
    ap.add_argument("--root", default=".", help="game project root (default: current directory)")
    ap.add_argument("--spec", default="design/ui-spec.md", help="spec path relative to root")
    ap.add_argument("--viewports", default="design/viewports.json", help="viewports JSON relative to root (optional)")
    ap.add_argument("--strict", action="store_true", help="treat warnings as errors (use before locking)")
    ap.add_argument("--json", action="store_true", help="print JSON")
    ap.add_argument("--print-viewport-args", action="store_true",
                    help="print --viewport arguments (one-off use; the walk and the probe read design/viewports.json) and exit")
    a = ap.parse_args(argv)
    root = Path(a.root).resolve()
    spec = root / a.spec
    if a.print_viewport_args:
        return print_viewport_args(root, spec, root / a.viewports if a.viewports else None)
    if not spec.is_file():
        print(f"error: {spec} not found (copy game-ux-ui/templates/ui-spec.md first)", file=sys.stderr)
        return 2
    try:
        res = check(spec, root / a.viewports if a.viewports else None, a.strict)
    except (OSError, UnicodeDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        n_el = sum(s["elements"] for s in res["screens"].values())
        print(f"{res['verdict']}: {a.spec} — {len(res['screens'])} screens, {n_el} elements, "
              f"{len(res['viewports'])} viewports; {len(res['errors'])} errors, {len(res['warnings'])} warnings")
        for e in res["errors"]:
            print(f"  ERROR {e}")
        for w in res["warnings"]:
            print(f"  WARN  {w}")
    return 1 if res["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
