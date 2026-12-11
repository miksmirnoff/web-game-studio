#!/usr/bin/env python3
"""apply_text_edits.py — apply approved text edits exactly once, then verify.

Purpose:  Hand-pasting 100+ approved lines into code drops or alters lines silently.
          This script applies an edits table to design/script/strings.csv and/or to
          the game's code files with three guarantees:
            1. every edit's old text matches exactly the expected number of times
               (default once) across the targets, or NOTHING is written;
            2. a dry run is the default; --write applies; a unified diff for rollback
               (`patch -p1 -R < file`) and a before/after report are written;
            3. after writing, an independent re-read verifies every edit and counts
               changed lines.
          Two more subcommands verify without editing:
            verify   — every approved/locked line of strings.csv appears in the code
                       (raw, JS/JSON-escaped, placeholders in any common style);
            dumpdiff — compares two dumps of the game's strings (before/after, made
                       with the game's own bundler) and fails if any key changed that
                       is not in the edits table, or an edit did not land as approved.

Usage:    python3 apply_text_edits.py [--root .] apply --edits design/script/edits/edits-v3.csv \
              [--strings design/script/strings.csv] [--code game/src/data/text.ts ...] \
              [--write] [--diff-out docs/patches/text-v3.patch] [--report reviews/…json] \
              [--straight-apostrophes]
          (--root DIR: project root, default the current directory; relative paths
          resolve from it and diff paths are relative to it. Also accepted after
          the command for older calls.)
          python3 apply_text_edits.py verify --strings design/script/strings.csv \
              --code game/src [--states approved,locked] [--ext .ts,.js,.json]
          python3 apply_text_edits.py dumpdiff OLD.json NEW.json --edits edits.csv

Inputs:   Edits table (CSV or JSON list) with columns: id, old, new, why, group and
          optional occurrences (int, default 1), file (restrict to one code file),
          code_old / code_new (the form used in code when it differs, e.g. ${name}).
          If old is empty and --strings is given, old = the current text of that id.
Outputs:  Plan or result on stdout; optional diff and JSON report files.
Deps:     Python 3.9+, standard library only.
Exit:     0 ok (dry run plan, applied and verified, or verify passed); 1 a check
          failed (nothing written if it failed before writing); 2 bad arguments.
Notes:    Non-idempotent by design: a second run fails because the old text is gone.
          Run ../game-journal/scripts/snapshot_patch.sh begin <id> <files> first when
          the project has no git.
"""
import argparse
import csv
import difflib
import io
import json
import os
import re
import sys

EXTS = ".ts,.tsx,.js,.jsx,.mjs,.json,.html,.vue,.svelte,.gd,.cs,.yaml,.yml,.csv,.md"


# ---------------------------------------------------------------- io
def read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return f.read()


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def load_edits(path):
    if path.lower().endswith(".json"):
        data = json.loads(read(path))
        rows = data if isinstance(data, list) else data.get("edits", [])
    else:
        rows = list(csv.DictReader(io.StringIO(read(path))))
    out = []
    for i, r in enumerate(rows, 1):
        r = {k: (v if v is not None else "") for k, v in r.items()}
        if "new" not in r:
            raise ValueError("edit %d has no 'new' column" % i)
        try:
            r["occurrences"] = int(r.get("occurrences") or 1)
        except ValueError:
            raise ValueError("edit %d: occurrences must be an integer" % i)
        r["_n"] = i
        out.append(r)
    return out


def code_files(paths, exts):
    exts = tuple(e if e.startswith(".") else "." + e for e in exts.split(","))
    files = []
    for p in paths or []:
        if os.path.isfile(p):
            files.append(p)
        elif os.path.isdir(p):
            for d, dirs, fs in os.walk(p):
                dirs[:] = [x for x in dirs if x not in ("node_modules", "dist", "build", ".git")]
                files += [os.path.join(d, f) for f in sorted(fs) if f.endswith(exts)]
        else:
            raise ValueError("no such file or folder: %s" % p)
    return sorted(set(files))


def normalize(text, straight_apos, straight_quotes):
    if straight_apos:
        text = text.replace("’", "'").replace("‘", "'")
    if straight_quotes:
        text = text.replace("“", '"').replace("”", '"')
    return text


def variants(old):
    """(found_form, transform) pairs: how a string may be written inside code."""
    forms = [
        (old, lambda s: s),
        (old.replace("'", "\\'"), lambda s: s.replace("'", "\\'")),
        (old.replace('"', '\\"'), lambda s: s.replace('"', '\\"')),
        (json.dumps(old)[1:-1], lambda s: json.dumps(s)[1:-1]),
        (json.dumps(old, ensure_ascii=False)[1:-1], lambda s: json.dumps(s, ensure_ascii=False)[1:-1]),
    ]
    seen, out = set(), []
    for f, t in forms:
        if f and f not in seen:
            seen.add(f)
            out.append((f, t))
    return out


def fit_literal(txt, a, b, form, old, rep):
    """When the raw text sits alone inside a quoted literal, escape the new text for that quote."""
    if form != old or a == 0 or b >= len(txt):
        return rep
    q = txt[a - 1]
    if q != txt[b] or q not in "'\"`":
        return rep
    if q == "`":
        return rep.replace("`", "\\`")
    return re.sub(r"(?<!\\)" + re.escape(q), lambda m: "\\" + q, rep)


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def csv_serialize(rows, fields, eol):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=fields, lineterminator=eol, extrasaction="ignore")
    w.writeheader()
    for r in rows:
        w.writerow(r)
    return buf.getvalue()


# ---------------------------------------------------------------- apply
def run_apply(args):
    edits = load_edits(args.edits)
    errors, warns, plan = [], [], []
    for e in edits:
        e["new"] = normalize(e["new"], args.straight_apostrophes, args.straight_quotes)
        if e.get("code_new"):
            e["code_new"] = normalize(e["code_new"], args.straight_apostrophes, args.straight_quotes)
        if not e["new"] and not args.allow_empty:
            errors.append("edit %d (%s): empty new text (use --allow-empty to blank a line)" % (e["_n"], e.get("id")))
        curly = [c for c in e["new"] if c in "‘’“”"]
        if curly:
            warns.append("edit %d (%s): curly quotes in new text — check the font set or pass --straight-apostrophes"
                         % (e["_n"], e.get("id")))

    originals, updated = {}, {}

    # strings.csv
    csv_rows, csv_fields, eol = None, None, "\n"
    if args.strings:
        raw = read(args.strings)
        eol = "\r\n" if "\r\n" in raw else "\n"
        rd = csv.DictReader(io.StringIO(raw))
        csv_rows, csv_fields = list(rd), rd.fieldnames or []
        if "id" not in csv_fields or "text" not in csv_fields:
            raise ValueError("%s needs 'id' and 'text' columns" % args.strings)
        if csv_serialize(csv_rows, csv_fields, eol) != raw:
            warns.append("%s: CSV formatting will be normalized on write (quoting or line ends); "
                         "unrelated rows may show in the diff once" % args.strings)
        by_id = {}
        for r in csv_rows:
            by_id.setdefault(r["id"], []).append(r)
        for e in edits:
            rid = e.get("id", "")
            rs = by_id.get(rid, [])
            if len(rs) != 1:
                errors.append("edit %d: id '%s' found %d times in %s (need exactly 1)" % (e["_n"], rid, len(rs), args.strings))
                continue
            cur = rs[0]["text"]
            if e.get("old") and e["old"] != cur:
                errors.append("edit %d (%s): old text differs from %s\n    file: %r\n    edit: %r"
                              % (e["_n"], rid, args.strings, cur, e["old"]))
                continue
            if not e.get("old"):
                e["old"] = cur
            plan.append({"edit": e["_n"], "id": rid, "file": args.strings, "line": None,
                         "old": cur, "new": e["new"], "why": e.get("why", ""), "group": e.get("group", "")})
        originals[args.strings] = raw

    # code files
    files = [f for f in code_files(args.code, args.ext)
             if not args.strings or os.path.abspath(f) != os.path.abspath(args.strings)]
    contents = {f: read(f) for f in files}
    spans = {f: [] for f in files}
    for e in edits:
        if not files:
            break
        old = e.get("code_old") or e.get("old")
        new = e.get("code_new") or e.get("new")
        if not old:
            errors.append("edit %d (%s): no old text for code (fill 'old' or pass --strings)" % (e["_n"], e.get("id")))
            continue
        targets = [f for f in files if not e.get("file") or os.path.normpath(f) == os.path.normpath(e["file"])]
        if e.get("file") and not targets:
            errors.append("edit %d (%s): file %s is not among --code targets" % (e["_n"], e.get("id"), e["file"]))
            continue
        hits = []
        for f in targets:
            txt = contents[f]
            seen = set()
            for form, tf in variants(old):
                start = 0
                while True:
                    i = txt.find(form, start)
                    if i < 0:
                        break
                    key = (i, i + len(form))
                    if key not in seen:
                        seen.add(key)
                        hits.append((f, i, i + len(form), fit_literal(txt, i, i + len(form), form, old, tf(new)), form))
                    start = i + 1
        if len(hits) != e["occurrences"]:
            where = ", ".join("%s:%d" % (h[0], line_of(contents[h[0]], h[1])) for h in hits[:6])
            errors.append("edit %d (%s): old text found %d times in code, expected %d%s%s" % (
                e["_n"], e.get("id"), len(hits), e["occurrences"], (" — " + where) if where else "",
                " (already applied? the new text is present)" if not hits and any(new in contents[f] for f in targets) else ""))
            continue
        for f, a, b, rep, form in hits:
            spans[f].append((a, b, rep, e))
            plan.append({"edit": e["_n"], "id": e.get("id", ""), "file": f, "line": line_of(contents[f], a),
                         "old": form, "new": rep, "why": e.get("why", ""), "group": e.get("group", "")})
    for f, lst in spans.items():
        lst.sort(key=lambda s: s[0])
        for x, y in zip(lst, lst[1:]):
            if y[0] < x[1]:
                errors.append("edits %d and %d overlap in %s line %d" % (x[3]["_n"], y[3]["_n"], f, line_of(contents[f], y[0])))

    mode = "WRITE" if args.write else "DRY RUN"
    if errors:
        print("Verdict: NOT APPLIED — %d problem(s); nothing was written." % len(errors))
        for m in errors:
            print("- " + m)
        for m in warns:
            print("- warning: " + m)
        return 1

    print("# Text edits — %s" % mode)
    print()
    print("| # | id | where | was | now | why |")
    print("|---|---|---|---|---|---|")
    for p in plan:
        where = "%s:%s" % (p["file"], p["line"]) if p["line"] else p["file"]
        print("| %d | %s | %s | %s | %s | %s |" % (p["edit"], p["id"], where, p["old"].replace("|", "/"),
                                                  p["new"].replace("|", "/"), p["why"].replace("|", "/")))
    for m in warns:
        print("- warning: " + m)
    if not args.write:
        print()
        print("Verdict: DRY RUN OK — %d edits, %d replacements planned. Re-run with --write to apply." % (len(edits), len(plan)))
        return 0

    # write
    if csv_rows is not None:
        by_id = {r["id"]: r for r in csv_rows}
        for e in edits:
            if e.get("id") in by_id:
                by_id[e["id"]]["text"] = e["new"]
                if args.set_state and "state" in csv_fields:
                    by_id[e["id"]]["state"] = args.set_state
        updated[args.strings] = csv_serialize(csv_rows, csv_fields, eol)
    for f, lst in spans.items():
        if not lst:
            continue
        txt = contents[f]
        for a, b, rep, _ in sorted(lst, key=lambda s: -s[0]):
            txt = txt[:a] + rep + txt[b:]
        originals[f] = contents[f]
        updated[f] = txt
    for f, txt in updated.items():
        write(f, txt)

    # diff
    root = os.path.abspath(args.root)
    diff_parts, changed_lines = [], 0
    for f in sorted(updated):
        rel = os.path.relpath(os.path.abspath(f), root)
        d = list(difflib.unified_diff(originals[f].splitlines(True), updated[f].splitlines(True),
                                      "a/" + rel, "b/" + rel))
        changed_lines += sum(1 for ln in d if ln.startswith("-") and not ln.startswith("---"))
        diff_parts.extend(d)
    if args.diff_out:
        os.makedirs(os.path.dirname(os.path.abspath(args.diff_out)), exist_ok=True)
        with open(args.diff_out, "w", encoding="utf-8") as fh:
            fh.writelines(x if x.endswith("\n") else x + "\n" for x in diff_parts)

    # independent verification: re-read from disk
    problems = []
    if csv_rows is not None:
        again = {r["id"]: r["text"] for r in csv.DictReader(io.StringIO(read(args.strings)))}
        for e in edits:
            if e.get("id") in again and again[e["id"]] != e["new"]:
                problems.append("%s: strings.csv text is not the approved new text" % e["id"])
    for f, lst in spans.items():
        if not lst:
            continue
        txt = read(f)
        for a, b, rep, e in lst:
            if rep not in txt:
                problems.append("%s: new text missing in %s" % (e.get("id"), f))
    n_code_edits = sum(len(v) for v in spans.values())
    n_csv = len(edits) if csv_rows is not None else 0
    if args.report:
        os.makedirs(os.path.dirname(os.path.abspath(args.report)), exist_ok=True)
        with open(args.report, "w", encoding="utf-8") as fh:
            json.dump({"applied": plan, "changed_lines": changed_lines, "problems": problems,
                       "diff": args.diff_out}, fh, ensure_ascii=False, indent=2)
    print()
    if problems:
        print("Verdict: WRITTEN BUT VERIFY FAILED — %d problem(s). Roll back with: patch -p1 -R -d %s < %s"
              % (len(problems), args.root, args.diff_out or "<diff>"))
        for m in problems:
            print("- " + m)
        return 1
    print("Verdict: APPLIED AND VERIFIED — %d edits; %d code replacements; %d strings.csv rows; "
          "%d changed lines in %d files." % (len(edits), n_code_edits, n_csv, changed_lines, len(updated)))
    if changed_lines > n_code_edits + n_csv:
        print("Note: more changed lines than replacements — multi-line strings or CSV normalization; read the diff.")
    if args.diff_out:
        print("Rollback: patch -p1 -R -d %s < %s" % (args.root, os.path.join(args.root, args.diff_out)))
    return 0


# ---------------------------------------------------------------- verify
def text_regex(text):
    out = []
    i = 0
    while i < len(text):
        m = re.match(r"\{([A-Za-z_]\w*)\}", text[i:])
        if m:
            out.append(r"(?:\{%s\}|\$\{[^}]*\}|%%s|%%d|\{\d+\}|\{\{%s\}\})" % (m.group(1), m.group(1)))
            i += len(m.group(0))
            continue
        c = text[i]
        if c == "'":
            out.append(r"(?:'|\\')")
        elif c == '"':
            out.append(r'(?:"|\\")')
        elif c == "\n":
            out.append(r"(?:\n|\\n)")
        elif ord(c) > 127:
            h = "%04x" % ord(c)
            out.append(r"(?:%s|\\u%s|\\u%s|&#%d;)" % (re.escape(c), h, h.upper(), ord(c)))
        else:
            out.append(re.escape(c))
        i += 1
    return re.compile("".join(out))


def run_verify(args):
    rows = list(csv.DictReader(io.StringIO(read(args.strings))))
    states = set(s for s in args.states.split(",") if s)
    files = code_files(args.code, args.ext)
    corpus = [(f, read(f)) for f in files if os.path.abspath(f) != os.path.abspath(args.strings)]
    missing, found, skipped = [], 0, 0
    for r in rows:
        if (r.get("state") or "") not in states:
            skipped += 1
            continue
        t = r.get("text") or ""
        if not t.strip():
            continue
        rx = text_regex(t)
        if any(rx.search(txt) for _, txt in corpus):
            found += 1
        else:
            missing.append((r.get("id", ""), t))
    print("Verdict: %s — %d of %d %s lines found in %d code files (%d rows skipped by state)" % (
        "PASS" if not missing else "FAIL", found, found + len(missing), "/".join(sorted(states)), len(corpus), skipped))
    for rid, t in missing:
        print("- missing %s: %s" % (rid, t))
    if missing:
        print("Search the source, not the minified build; bundlers escape non-ASCII characters.")
    return 1 if missing else 0


# ---------------------------------------------------------------- dumpdiff
def flatten(obj, prefix=""):
    out = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            out.update(flatten(v, "%s.%s" % (prefix, k) if prefix else str(k)))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out.update(flatten(v, "%s[%d]" % (prefix, i)))
    else:
        out[prefix] = obj
    return out


def run_dumpdiff(args):
    old = flatten(json.loads(read(args.old)))
    new = flatten(json.loads(read(args.new)))
    edits = load_edits(args.edits) if args.edits else []
    expect = {}
    for e in edits:
        key = e.get("dump_key") or e.get("id")
        expect[key] = e.get("code_new") or e.get("new")
    changed = sorted(k for k in set(old) | set(new) if old.get(k) != new.get(k))
    problems = []
    for k in changed:
        if k not in expect:
            problems.append("unexpected change: %s\n    was: %r\n    now: %r" % (k, old.get(k), new.get(k)))
    for k, v in expect.items():
        if k not in new:
            problems.append("edit key missing in new dump: %s" % k)
        elif old.get(k) == new.get(k):
            problems.append("edit did not land: %s still %r" % (k, new.get(k)))
        elif v is not None and new.get(k) != v:
            problems.append("landed differently: %s\n    approved: %r\n    in dump:  %r" % (k, v, new.get(k)))
    print("Verdict: %s — %d keys changed, %d edits expected, %d problem(s)" % (
        "PASS" if not problems else "FAIL", len(changed), len(expect), len(problems)))
    for m in problems:
        print("- " + m)
    return 1 if problems else 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--root", dest="root_global", default=None,
                   help="project root; relative paths resolve from it (default: current directory)")
    sub = p.add_subparsers(dest="cmd")
    a = sub.add_parser("apply", help="apply an edits table (dry run unless --write)")
    a.add_argument("--edits", required=True)
    a.add_argument("--strings", help="design/script/strings.csv")
    a.add_argument("--code", nargs="*", help="code files or folders holding the strings")
    a.add_argument("--ext", default=EXTS)
    a.add_argument("--write", action="store_true")
    a.add_argument("--diff-out", help="unified diff for rollback (patch -p1 -R)")
    a.add_argument("--report", help="JSON report of every replacement")
    a.add_argument("--root", default=None, help="same as the global --root (kept for older commands)")
    a.add_argument("--straight-apostrophes", action="store_true", help="convert curly apostrophes in new text")
    a.add_argument("--straight-quotes", action="store_true", help="convert curly double quotes in new text")
    a.add_argument("--allow-empty", action="store_true")
    a.add_argument("--set-state", help="set strings.csv state of edited rows (e.g. approved)")
    v = sub.add_parser("verify", help="every approved line of strings.csv is present in code")
    v.add_argument("--strings", required=True)
    v.add_argument("--code", nargs="+", required=True)
    v.add_argument("--ext", default=EXTS)
    v.add_argument("--states", default="approved,locked")
    v.add_argument("--root", default=None, help="same as the global --root")
    d = sub.add_parser("dumpdiff", help="nothing outside the edits changed between two string dumps")
    d.add_argument("old")
    d.add_argument("new")
    d.add_argument("--edits", help="edits table; id (or dump_key) = dump key")
    d.add_argument("--root", default=None, help="same as the global --root")
    args = p.parse_args(argv)
    if not args.cmd:
        p.print_help()
        return 2
    args.root = os.path.abspath(getattr(args, "root", None) or args.root_global or ".")
    try:
        os.chdir(args.root)
    except OSError as exc:
        sys.stderr.write("error: --root %s: %s\n" % (args.root, exc))
        return 2
    if args.cmd == "apply" and not args.strings and not args.code:
        sys.stderr.write("error: give --strings and/or --code\n")
        return 2
    try:
        return {"apply": run_apply, "verify": run_verify, "dumpdiff": run_dumpdiff}[args.cmd](args)
    except (OSError, ValueError, json.JSONDecodeError) as ex:
        sys.stderr.write("error: %s\n" % ex)
        return 2


if __name__ == "__main__":
    sys.exit(main())
