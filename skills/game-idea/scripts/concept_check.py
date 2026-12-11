#!/usr/bin/env python3
"""concept_check.py — check design/concept.md against the game-idea definition of done.

Purpose:  Find missing sections, unfilled placeholders, empty table cells and
          lock inconsistencies in a concept made from templates/concept.md.
Usage:    python3 concept_check.py [--root .] design/concept.md [--stage draft|lock] [--json]
            --stage draft  (default) structure and placeholders only
            --root DIR     project root; relative paths resolve from it (default .)
            --stage lock   also requires every Core Lock row "locked", a
                           decision id on the Core Lock line, a cut list, a
                           namesake check, the game text language(s), the
                           smallest device class and the orientation rule,
                           and version >= 1.0
          §3.3 "Devices and input" names device classes (phone, tablet,
          laptop/desktop), never window sizes; window sizes live in
          design/viewports.json (game-ux-ui). Older concepts with the heading
          "Viewport matrix" and a "Viewport matrix" Core Lock row still parse.
Inputs:   a Markdown file following templates/concept.md (headings in English).
Outputs:  a findings list on stdout (text or JSON). Nothing is written.
Deps:     Python 3.9+, standard library only.
Exit:     0 = no errors (warnings allowed), 1 = errors found, 2 = usage/IO error.
"""
import argparse
import os
import json
import re
import sys

REQUIRED_SECTIONS = [
    ("change notes", "Change notes"),
    ("at a glance", "1. At a glance"),
    ("why this game exists", "2. Why this game exists"),
    ("core lock", "3. Core Lock"),
    ("camera cost", "3.1 Camera cost"),
    ("asset method", "3.2 Asset method per asset class"),
    (("devices and input", "viewport matrix"), "3.3 Devices and input"),
    ("pacing rules", "3.4 Pacing rules"),
    ("pitch and premise", "4. Pitch and premise"),
    ("characters by role", "5. Characters by role"),
    ("player goals", "6. Player goals"),
    ("mechanics ledger", "7. Mechanics ledger"),
    ("cut list", "8. Cut list and not in v1"),
    ("content scale", "9. Content scale"),
    ("references", "10. References"),
    ("title", "11. Title"),
    ("prototype plan", "12. Prototype plan"),
    ("risks", "13. Risks"),
    ("decided by the agent", "14. Decided by the agent"),
    ("open questions", "15. Open questions"),
]

GLANCE_LABELS = [
    "working title", "genre", "core loop", "camera", "2d / 3d",
    "platform and input", "setting and tech era", "mood", "not this",
    "player goal", "opposition", "helper", "playable hero(es)",
    "story structure", "visual direction (tentative)", "length", "scope",
]

# Labels required at lock; at draft a missing or empty one is a warning (added in 0.2).
LANGUAGE_LABEL = "game text language(s)"
DEVICE_CLASSES = ("phone", "tablet", "laptop/desktop", "laptop", "desktop")

LOCK_ITEMS = [
    "genre and core loop", "camera", "2d / 3d", "rendering approach",
    "engine family (tentative)", "asset method per asset class (tentative)",
    ("device classes", "viewport matrix"), "input model", "session length", "pacing rules",
    "progress persistence", "premise", "violence and tone policy",
    "purpose and success metric", "scope and cut list",
]

PLACEHOLDER = re.compile(r"\{\{[^}]*\}\}|<\s*(?:fill|todo|tbd)[^>]*>|\bTBD\b|\bTODO\b|\?\?\?", re.I)
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
VERSION = re.compile(r"^Version:\s*([0-9]+(?:\.[0-9]+)?)", re.M)
CORE_LOCK_LINE = re.compile(r"Core Lock:\s*(.+)$", re.M)
DECISION_ID = re.compile(r"\bD-\d{3,}\b")


def strip_comments(text):
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def split_sections(lines):
    """Return list of (level, title, start_idx, end_idx)."""
    heads = []
    in_code = False
    for i, line in enumerate(lines):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        m = HEADING.match(line)
        if m:
            heads.append((len(m.group(1)), m.group(2), i))
    out = []
    for n, (lvl, title, start) in enumerate(heads):
        end = len(lines)
        for lvl2, _t, s2 in heads[n + 1:]:
            if lvl2 <= lvl:
                end = s2
                break
        out.append((lvl, title, start, end))
    return out


def norm(title):
    t = title.lower()
    t = re.sub(r"^[0-9.]+\s*", "", t)
    return t.strip()


def find_section(sections, key):
    keys = key if isinstance(key, tuple) else (key,)
    for lvl, title, s, e in sections:
        if any(norm(title).startswith(k) for k in keys):
            return (lvl, title, s, e)
    return None


def parse_tables(lines):
    """Yield tables as lists of rows (each a list of cell strings), header first."""
    tables, cur = [], []
    for line in lines:
        st = line.strip()
        if st.startswith("|") and st.endswith("|"):
            cells = [c.strip() for c in st.strip("|").split("|")]
            if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                continue
            cur.append(cells)
        else:
            if cur:
                tables.append(cur)
                cur = []
    if cur:
        tables.append(cur)
    return tables


def get_row(table, label):
    """Find a row by its English label; a translation may follow, e.g. 'Genre — ...'.
    A tuple of labels means alternatives (new name first)."""
    if isinstance(label, tuple):
        for lab in label:
            row = get_row(table, lab)
            if row is not None:
                return row
        return None
    if label in table:
        return table[label]
    for key, row in table.items():
        if key.startswith(label + " ") or key.startswith(label + "—") or key.startswith(label + "("):
            return row
    return None


def main():
    ap = argparse.ArgumentParser(description="Check a game concept file (game-idea).")
    ap.add_argument("concept", help="path to design/concept.md")
    ap.add_argument("--stage", choices=["draft", "lock"], default="draft")
    ap.add_argument("--json", action="store_true", help="print JSON instead of text")
    ap.add_argument("--root", default=".",
        help="project root; relative paths resolve from it (default: current directory)")
    args = ap.parse_args()
    try:
        os.chdir(args.root)
    except OSError as exc:
        print(f"error: --root {args.root}: {exc}", file=sys.stderr)
        return 2


    try:
        with open(args.concept, encoding="utf-8") as f:
            raw = f.read()
    except OSError as exc:
        print(f"error: cannot read {args.concept}: {exc}", file=sys.stderr)
        return 2

    text = strip_comments(raw)
    lines = text.splitlines()
    sections = split_sections(lines)
    findings = []

    def add(sev, where, msg):
        findings.append({"severity": sev, "where": where, "message": msg})

    # Header: version and core lock line
    vm = VERSION.search(text)
    version = float(vm.group(1)) if vm else None
    if version is None:
        add("error", "header", "no 'Version: N.N' line")
    clm = CORE_LOCK_LINE.search(text)
    core_lock_value = clm.group(1).strip() if clm else ""
    if not clm:
        add("error", "header", "no 'Core Lock:' marker in the header")

    # Sections
    for key, label in REQUIRED_SECTIONS:
        if not find_section(sections, key):
            add("error", label, "section missing")

    # Placeholders anywhere
    for i, line in enumerate(lines, 1):
        if PLACEHOLDER.search(line):
            add("error", f"line {i}", f"unfilled placeholder: {line.strip()[:80]}")

    def section_tables(key):
        sec = find_section(sections, key)
        if not sec:
            return []
        _l, _t, s, e = sec
        # only the section's own text before its first subsection
        own_end = e
        for lvl2, _t2, s2, _e2 in sections:
            if s < s2 < e:
                own_end = s2
                break
        return parse_tables(lines[s:own_end])

    def kv_table(key, label):
        tabs = section_tables(key)
        if not tabs:
            add("error", label, "table missing")
            return {}
        rows = tabs[0][1:]
        return {r[0].lower(): r for r in rows if r}

    # At a glance
    glance = kv_table("at a glance", "1. At a glance")
    for lab in GLANCE_LABELS:
        row = get_row(glance, lab)
        if row is None:
            add("error", "1. At a glance", f"label missing: {lab}")
        elif len(row) < 2 or not row[1]:
            add("error", "1. At a glance", f"empty value: {lab}")
    row = get_row(glance, LANGUAGE_LABEL)
    if row is None or len(row) < 2 or not row[1]:
        add("error" if args.stage == "lock" else "warn", "1. At a glance",
            "Game text language(s) is missing or empty — ask it (default: the language "
            "you talk in with the user); text-rules.json copies the primary tag")

    # Why this game exists — 'unknown' allowed but warned
    why = kv_table("why this game exists", "2. Why this game exists")
    for k, row in why.items():
        val = row[1] if len(row) > 1 else ""
        if not val:
            add("error", "2. Why this game exists", f"empty value: {k}")
        elif val.strip().lower() == "unknown":
            key_goal = k.startswith("creator's goal") or k.startswith("success metric")
            sev = "error" if (args.stage == "lock" and key_goal) else "warn"
            add(sev, "2. Why this game exists", f"'{k}' is unknown — ask again before the lock")

    # Core Lock
    lock = kv_table("core lock", "3. Core Lock")
    for item in LOCK_ITEMS + [LANGUAGE_LABEL]:
        name = item[0] if isinstance(item, tuple) else item
        soft = item == LANGUAGE_LABEL and args.stage != "lock"
        row = get_row(lock, item)
        if row is None:
            add("warn" if soft else "error", "3. Core Lock", f"item missing: {name}")
            continue
        if len(row) < 3 or not row[1]:
            add("warn" if soft else "error", "3. Core Lock", f"empty value: {name}")
            continue
        status = row[2].strip().lower()
        if status not in ("proposed", "locked"):
            add("error", "3. Core Lock", f"status must be proposed|locked: {name} = '{row[2]}'")
        elif args.stage == "lock" and status != "locked":
            add("error", "3. Core Lock", f"not locked: {name}")

    # Tables that need at least one filled data row and no empty cells
    for key, label, min_rows in [
        ("camera cost", "3.1 Camera cost", 1),
        ("asset method", "3.2 Asset method per asset class", 1),
        (("devices and input", "viewport matrix"), "3.3 Devices and input", 1),
        ("pacing rules", "3.4 Pacing rules", 1),
        ("characters by role", "5. Characters by role", 1),
        ("player goals", "6. Player goals", 5),
        ("mechanics ledger", "7. Mechanics ledger", 1),
        ("references", "10. References", 2),
    ]:
        tabs = section_tables(key)
        if not tabs:
            add("error", label, "table missing")
            continue
        header, rows = tabs[0][0], tabs[0][1:]
        if len(rows) < min_rows:
            add("error", label, f"needs at least {min_rows} row(s), has {len(rows)}")
        for r in rows:
            # 'Pick' column in camera cost may be empty except one row
            for ci, cell in enumerate(r):
                col = header[ci].lower() if ci < len(header) else str(ci)
                if not cell and not (key == "camera cost" and col == "pick"):
                    add("error", label, f"empty cell '{header[ci] if ci < len(header) else ci}' in row '{r[0]}'")
    # Devices and input: classes, not window sizes; smallest class and orientation rule
    sec = find_section(sections, ("devices and input", "viewport matrix"))
    if sec:
        _l, _t, s3, e3 = sec
        body = "\n".join(lines[s3 + 1:e3])
        if re.search(r"\b\d{3,4}\s*[x×]\s*\d{3,4}\b|\bpx\b", body, re.I):
            add("warn", "3.3 Devices and input", "window sizes found — name device classes only; "
                "CSS px live in design/viewports.json (game-ux-ui)")
        tabs = parse_tables(lines[s3:e3])
        if tabs and tabs[0] and tabs[0][0] and tabs[0][0][0].lower().startswith("device class"):
            for r in tabs[0][1:]:
                if r and r[0] and not any(c in r[0].lower() for c in DEVICE_CLASSES):
                    add("warn", "3.3 Devices and input",
                        f"device class '{r[0]}' — use phone, tablet or laptop/desktop")
        for label in ("smallest supported class", "orientation rule"):
            m = re.search(r"^\s*" + re.escape(label) + r"[^:\n]*:\s*(.*)$", body, re.I | re.M)
            if not m or not m.group(1).strip():
                add("error" if args.stage == "lock" else "warn", "3.3 Devices and input",
                    f"'{label.capitalize()}:' line missing or empty")
    # Characters count 3-6 (warn)
    tabs = section_tables("characters by role")
    if tabs:
        n = len(tabs[0]) - 1
        if n and not 3 <= n <= 6:
            add("warn", "5. Characters by role", f"{n} characters; the default range is 3–6")
    # Camera pick
    tabs = section_tables("camera cost")
    if tabs and args.stage == "lock":
        hdr = [h.lower() for h in tabs[0][0]]
        if "pick" in hdr:
            pi = hdr.index("pick")
            if not any(len(r) > pi and r[pi] for r in tabs[0][1:]):
                add("error", "3.1 Camera cost", "no option marked in the Pick column")
    # Mechanics ledger v1 column values
    tabs = section_tables("mechanics ledger")
    if tabs:
        hdr = [h.lower() for h in tabs[0][0]]
        if "v1?" in hdr:
            vi = hdr.index("v1?")
            for r in tabs[0][1:]:
                if len(r) > vi and r[vi].lower() not in ("yes", "later", "cut"):
                    add("error", "7. Mechanics ledger", f"v1? must be yes|later|cut in row '{r[0]}'")
            if sum(1 for r in tabs[0][1:] if len(r) > vi and r[vi].lower() == "yes") > 8:
                add("warn", "7. Mechanics ledger", "more than 8 mechanics in v1 — is this the smallest game?")

    # Cut list: at least one bullet under Cut or Not in v1 at lock stage
    sec = find_section(sections, "cut list")
    if sec:
        _l, _t, s, e = sec
        bullets = [ln for ln in lines[s:e] if ln.strip().startswith("- ")]
        if not bullets:
            add("error" if args.stage == "lock" else "warn", "8. Cut list and not in v1",
                "no items — a lock needs at least one cut or 'not in v1' entry")

    # Pitch: five numbered lines with text after the colon
    sec = find_section(sections, "pitch and premise")
    if sec:
        _l, _t, s, e = sec
        pitch = [ln for ln in lines[s:e] if re.match(r"^\s*[1-5]\.\s", ln)]
        if len(pitch) < 5:
            add("error", "4. Pitch and premise", f"pitch has {len(pitch)} of 5 lines")
        for ln in pitch:
            if ":" in ln and not ln.split(":", 1)[1].strip():
                add("error", "4. Pitch and premise", f"empty pitch line: {ln.strip()}")
        prem = [ln for ln in lines[s:e] if ln.lower().startswith("premise")]
        if not prem or not prem[0].split(":", 1)[-1].strip():
            add("error", "4. Pitch and premise", "premise line missing or empty")

    # Title: namesake table rows with a verdict at lock stage
    tabs = section_tables("title")
    if args.stage == "lock":
        checked = [r for t in tabs for r in t[1:] if r and r[-1].lower() in ("clear", "risky", "taken")]
        if not checked:
            add("error", "11. Title", "no namesake check recorded (verdict clear|risky|taken)")

    # Change notes: at least one row; versions consistent
    tabs = section_tables("change notes")
    if not tabs or len(tabs[0]) < 2:
        add("error", "Change notes", "no change-note rows")
    elif version is not None:
        versions = []
        for r in tabs[0][1:]:
            try:
                versions.append(float(r[0]))
            except (ValueError, IndexError):
                add("error", "Change notes", f"bad version cell: '{r[0] if r else ''}'")
        if versions and max(versions) != version:
            add("error", "Change notes", f"header version {version} != newest change note {max(versions)}")

    # Lock stage: header consistency
    if args.stage == "lock":
        if version is not None and version < 1.0:
            add("error", "header", f"version {version} < 1.0 at lock")
        if not DECISION_ID.search(core_lock_value):
            add("error", "header", "Core Lock line has no decision id (D-###)")
        if not re.search(r"Status:\s*locked", text):
            add("error", "header", "Status is not 'locked'")

    errors = sum(1 for f in findings if f["severity"] == "error")
    warns = sum(1 for f in findings if f["severity"] == "warn")
    verdict = "PASS" if errors == 0 else "FAIL"
    if args.json:
        print(json.dumps({"verdict": verdict, "stage": args.stage, "errors": errors,
                          "warnings": warns, "findings": findings}, ensure_ascii=False, indent=2))
    else:
        print(f"{verdict} — stage {args.stage}: {errors} error(s), {warns} warning(s)")
        for f in findings:
            print(f"  [{f['severity']}] {f['where']}: {f['message']}")
    return 0 if errors == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
