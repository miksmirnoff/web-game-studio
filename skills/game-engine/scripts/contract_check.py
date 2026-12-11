#!/usr/bin/env python3
"""contract_check.py - check design/engine.md (engine decision + architecture contract).

Purpose:  Before the engine decision is locked and before any parallel build agents start, make
          sure the contract is complete and internally consistent: every section anchor present,
          no unfilled {{placeholders}}, one owner per path, a decision id with the user's words,
          numeric performance budgets, versioned storage keys, and the debug contract named.

Usage:    python3 contract_check.py --root . [--file design/engine.md] [--stage draft|lock] [--json]
          --stage draft (default): structure only; placeholders and gaps are warnings.
          --stage lock: everything above must pass; run it before recording the lock.

Inputs:   <root>/design/engine.md made from this skill's templates/engine.md (anchors
          <!-- engine:... --> and the table columns in template order).
Outputs:  A report on stdout (PASS / FAIL, then errors and warnings), or JSON with --json.
Deps:     Python 3.9+, standard library only. No network.
Exit:     0 PASS (warnings allowed); 1 FAIL (errors, or an untouched template at --stage lock);
          2 bad arguments or file missing.
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
TEMPLATE = SKILL_DIR / "templates" / "engine.md"

ANCHORS = ["requirements", "shortlist", "builder", "pilot", "decision", "contract", "ownership",
           "deps", "sim", "data", "assets", "debug", "storage", "budget", "known-failures", "changes"]
PLACEHOLDER = re.compile(r"\{\{.*?\}\}", re.S)
DECISION_ID = re.compile(r"\bD-\d{3,}\b")


def section(text, anchor):
    """Text from the anchor to the next anchor (or end)."""
    m = re.search(r"<!--\s*engine:%s\s*-->" % re.escape(anchor), text)
    if not m:
        return None
    nxt = re.search(r"<!--\s*engine:[\w-]+\s*-->", text[m.end():])
    return text[m.end(): m.end() + nxt.start()] if nxt else text[m.end():]


def table_rows(block):
    """Data rows of the first markdown table in block, as lists of stripped cells."""
    rows, started = [], False
    for line in (block or "").splitlines():
        s = line.strip()
        if s.startswith("|") and s.endswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if not started:
                started = True          # header row
                continue
            if all(re.fullmatch(r":?-{3,}:?", c) for c in cells if c):
                continue
            rows.append(cells)
        elif started and rows:
            break
    return rows


def strip_comments(text):
    return re.sub(r"<!--(?!\s*engine:).*?-->", "", text, flags=re.S)


def check(text, stage):
    errors, warnings = [], []
    lock = stage == "lock"
    flag = errors.append if lock else warnings.append

    header = "\n".join(text.splitlines()[:8])
    if not re.search(r"Version:\s*v\d+", header):
        flag("header: no 'Version: vN' line")
    status_locked = re.search(r"Status:\s*locked\s*\(\s*D-\d{3,}\s*\)", header)
    if lock and not status_locked:
        errors.append("header: Status must read 'locked (D-nnn)' at --stage lock")

    for a in ANCHORS:
        if section(text, a) is None:
            errors.append(f"missing anchor <!-- engine:{a} --> (keep the template's anchors)")

    body = strip_comments(text)
    ph = [p for p in PLACEHOLDER.findall(body)]
    if ph:
        sample = ", ".join(p.replace("\n", " ")[:40] for p in ph[:5])
        flag(f"{len(ph)} unfilled placeholder(s), e.g. {sample}")

    dec = strip_comments(section(text, "decision") or "")
    if not DECISION_ID.search(dec):
        flag("decision: no decision id (D-nnn)")
    words = re.search(r"«([^»]*)»", dec)
    if not words or not words.group(1).strip() or "{{" in words.group(1):
        flag("decision: the user's words «…» are missing or empty")
    if not re.search(r"\*\*Stack:\*\*\s*\S", dec):
        flag("decision: no 'Stack:' line")

    owners = {}
    rows = table_rows(strip_comments(section(text, "ownership") or ""))
    if not rows:
        flag("ownership: no rows in the ownership table")
    for r in rows:
        if len(r) < 2:
            continue
        path, owner = r[0].strip("` "), r[1]
        if not path or "{{" in path:
            continue
        if path in owners:
            errors.append(f"ownership: '{path}' has two owners ({owners[path]} and {owner})")
        owners[path] = owner
    for p, o in owners.items():
        for q, o2 in owners.items():
            if p != q and q.endswith("/") and p.startswith(q) and o != o2:
                warnings.append(f"ownership: '{p}' ({o}) sits inside '{q}' ({o2}); say which wins")

    deps = section(text, "deps") or ""
    if "sim" in deps.lower() and not re.search(r"never import", deps, re.I):
        warnings.append("deps: say explicitly that simulation never imports view, UI, audio or DOM")

    sim = strip_comments(section(text, "sim") or "")
    if not re.search(r"fixed step", sim, re.I):
        flag("sim: no fixed step stated")
    if not re.search(r"seed", sim, re.I):
        flag("sim: no seeded randomness stated")

    dbg = section(text, "debug") or ""
    for needle in ("__game", "gameReady"):
        if needle not in dbg:
            errors.append(f"debug: '{needle}' not named (contract in references/debug-contract.md)")

    keys = table_rows(strip_comments(section(text, "storage") or ""))
    real_keys = [r for r in keys if r and "{{" not in r[0] and r[0].strip("` ")]
    if not real_keys:
        flag("storage: no storage keys listed")
    for r in real_keys:
        k = r[0].strip("` ")
        if not re.search(r"v\d+$", k):
            warnings.append(f"storage: key '{k}' has no version suffix (e.g. .v1); migrations get harder")

    budget = table_rows(strip_comments(section(text, "budget") or ""))
    if not budget:
        flag("budget: no performance budget rows")
    for r in budget:
        if len(r) >= 2 and not re.search(r"\d", r[1]):
            flag(f"budget: '{r[0]}' has no number")

    return errors, warnings


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog=__doc__)
    ap.add_argument("--root", default=".", help="game project root (default: current directory)")
    ap.add_argument("--file", default="design/engine.md", help="contract file relative to --root")
    ap.add_argument("--stage", choices=["draft", "lock"], default="draft")
    ap.add_argument("--json", action="store_true", help="print JSON instead of text")
    args = ap.parse_args()

    path = Path(args.root) / args.file
    if not path.is_file():
        print(f"not found: {path} (run the game-engine skill; template: {TEMPLATE})", file=sys.stderr)
        return 2
    data = path.read_bytes()
    text = data.decode("utf-8", errors="replace")
    untouched = TEMPLATE.is_file() and hashlib.sha256(data).digest() == hashlib.sha256(TEMPLATE.read_bytes()).digest()

    errors, warnings = check(text, args.stage)
    if untouched:
        (errors if args.stage == "lock" else warnings).insert(0, "file is the untouched template: fill it in place")
    verdict = "FAIL" if errors else "PASS"
    if args.json:
        print(json.dumps({"file": str(path), "stage": args.stage, "verdict": verdict,
                          "untouched_template": untouched, "errors": errors, "warnings": warnings}, indent=2))
    else:
        print(f"{verdict} - {path} (stage {args.stage}): {len(errors)} error(s), {len(warnings)} warning(s)")
        for e in errors:
            print(f"  ERROR    {e}")
        for w in warnings:
            print(f"  warning  {w}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
