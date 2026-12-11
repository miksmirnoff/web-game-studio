#!/usr/bin/env python3
"""journal_check.py — lint the game journal and list what waits on the user.

Purpose
    A journal only helps the next session if it is current, ordered and honest.
    This script checks the formats owned by the game-journal skill and prints the
    open items a fresh session must see first. It never edits a file.

Usage
    python3 journal_check.py --root DIR check        # lint docs/STATUS.md, DECISIONS.md, TASTE.md
    python3 journal_check.py --root DIR pending      # waiting items, pending decisions, stale artifacts
    python3 journal_check.py stamp                   # current system time in log-heading form
    python3 journal_check.py --help

Inputs
    DIR/docs/STATUS.md (required), DIR/docs/DECISIONS.md, DIR/docs/TASTE.md (optional).
Outputs
    A report on stdout: lines starting with ERROR or WARN, then a one-line verdict.
Checks (check)
    STATUS   `## Now` exists and comes before `## Log`; Now has Stage, Live build,
             Locks, Waiting on the user and Next; Now stays short (<= 40 non-blank
             lines, warning); the Locks State column uses only open, pending,
             locked, re-locked, n/a, stale; the Locks Gate column is one of the
             nine gate ids (GATE-LOCK, GATE-SPEND, GATE-STYLE, GATE-SLICE,
             GATE-SCOPE, GATE-WAVE, GATE-BASELINE, GATE-DEPLOY, GATE-OUTWARD)
             or `checkpoint: <name>` (lowercase); the machine-read headers
             `## Now`, `## Log` and `### Locks` exist in English; log headings `### YYYY-MM-DD HH:MM —
             title` are newest first and not in the future; every log entry has
             Checked, Not checked and Rollback lines; file size <= 30 KB (else
             archive); no positional references ("see above", "the previous
             entry"); nothing that looks like a secret.
    DECISIONS headings `### D-NNN — title`, numbers unique and ascending; each entry
             has a Status (active | pending | replaced by D-NNN); active entries
             decided by the user carry the user's words; Replaces / replaced-by links
             point at existing entries and agree in both directions.
    TASTE    every Rejected / Approved entry ends in a `→ Rule:`.
    Template placeholders (`<…>` left from the scaffold templates, e.g. a log
    heading `### <YYYY-MM-DD HH:MM> — …` or a D-001 with «<verbatim answer>»)
    are warnings, not errors: a fresh scaffold passes; fill them as you go.
Dependencies
    Python 3.9+, standard library only.
Exit codes
    0 no errors (warnings allowed)   1 errors found   2 usage error or STATUS missing
"""
import argparse
import datetime as dt
import os
import re
import sys

HEAD_RE = re.compile(r"^### (\d{4}-\d{2}-\d{2}) (\d{2}:\d{2})\b(?:\s+\S+)?\s+[—-]\s+(.+)$")
DEC_RE = re.compile(r"^### (D-(\d{3,}))\s+[—-]\s+(.+)$")
POSITIONAL_RE = re.compile(
    r"\b(see (above|below)|(the )?(first|previous|next|last|preceding) (section|entry|log entry)( (above|below))?|section (above|below))\b",
    re.IGNORECASE,
)
SECRET_RE = re.compile(
    r"(sk-[A-Za-z0-9_\-]{16,}|\b(api[_ -]?key|secret|token|password|passwd)\b\s*[:=]\s*\S{6,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)",
    re.IGNORECASE,
)
STATUS_MAX_BYTES = 30 * 1024
NOW_MAX_LINES = 40
LOCK_STATES = ("open", "pending", "locked", "re-locked", "n/a", "stale")
# The Gate cell (shared with game-studio/scripts/stage_status.py; keep identical).
GATE_RE = re.compile(r"^(GATE-(LOCK|SPEND|STYLE|SLICE|SCOPE|WAVE|BASELINE|DEPLOY|OUTWARD)"
                     r"|checkpoint: [a-z0-9][a-z0-9 ._-]*)$")
HEADER_NOTE = "machine-read headers stay in English; a translation may follow after ' — '"
PLACEHOLDER_RE = re.compile(r"<[^<>\n]{1,80}>")


def is_placeholder(value):
    v = value.strip().strip("«»\"' ")
    return v.startswith("<") and ">" in v


class Report:
    def __init__(self):
        self.errors = []
        self.warns = []

    def error(self, where, msg):
        self.errors.append(f"ERROR {where}: {msg}")

    def warn(self, where, msg):
        self.warns.append(f"WARN  {where}: {msg}")


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def sections(lines, level):
    """Split lines into (title, start_index, body_lines) for headings of exactly `level` #s."""
    prefix = "#" * level + " "
    out, cur, start, body = [], None, 0, []
    for i, line in enumerate(lines):
        if line.startswith(prefix) and not line.startswith(prefix + "#"):
            if cur is not None:
                out.append((cur, start, body))
            cur, start, body = line[len(prefix):].strip(), i, []
        elif cur is not None:
            body.append(line)
    if cur is not None:
        out.append((cur, start, body))
    return out


def strip_comments(text):
    return re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)


def check_status(path, rep, now):
    raw = read(path)
    size = len(raw.encode("utf-8"))
    if size > STATUS_MAX_BYTES:
        rep.warn("STATUS", f"{size / 1024:.1f} KB > 30 KB: move deployed-and-accepted log entries to docs/STATUS-archive.md")
    text = strip_comments(raw)
    lines = text.splitlines()
    top = sections(lines, 2)
    titles = [t.split()[0].lower() if t else "" for t, _, _ in top]
    if "now" not in titles:
        rep.error("STATUS", "no `## Now` section (" + HEADER_NOTE + ")")
        now_body = []
    else:
        now_body = top[titles.index("now")][2]
    if "log" not in titles:
        rep.error("STATUS", "no `## Log` section (" + HEADER_NOTE + ")")
    elif "now" in titles and titles.index("now") > titles.index("log"):
        rep.error("STATUS", "`## Now` must come before `## Log`")

    if now_body:
        joined = "\n".join(now_body).lower()
        for label in ("stage", "live build", "waiting on the user", "next"):
            if label not in joined:
                rep.error("STATUS Now", f"missing '{label}'")
        nonblank = [l for l in now_body if l.strip()]
        if len(nonblank) > NOW_MAX_LINES:
            rep.warn("STATUS Now", f"{len(nonblank)} lines > {NOW_MAX_LINES}: Now is a dashboard, move history to the Log")
        if not any(re.match(r"^###\s+Locks\b", l.strip(), re.I) for l in now_body):
            rep.error("STATUS Now", "no `### Locks` header (" + HEADER_NOTE + ")")
        holes = sum(len(PLACEHOLDER_RE.findall(l)) for l in now_body)
        if holes:
            rep.warn("STATUS Now", f"{holes} template placeholder(s) <…> still to fill")
        check_locks(now_body, rep)

    log_body = []
    if "log" in titles:
        _, start, log_body = top[titles.index("log")]
    entries = sections(log_body, 3)
    prev = None
    for title, _, body in entries:
        m = HEAD_RE.match("### " + title)
        where = f"STATUS log '{title[:60]}'"
        if not m:
            if title.startswith("<"):
                rep.warn(where, "template placeholder heading: put the time from `date` and a title")
            else:
                rep.error(where, "heading must be `### YYYY-MM-DD HH:MM — title`")
            continue
        try:
            stamp = dt.datetime.strptime(f"{m.group(1)} {m.group(2)}", "%Y-%m-%d %H:%M")
        except ValueError:
            rep.error(where, "impossible date or time")
            continue
        if stamp > now + dt.timedelta(minutes=10):
            rep.error(where, "timestamp is in the future: take times from the system clock (`date`)")
        if prev is not None and stamp > prev:
            rep.error(where, "log is not newest first (this entry is newer than the one before it)")
        prev = stamp
        b = "\n".join(body).lower()
        if "not checked" not in b:
            rep.warn(where, "no 'Not checked' line (write 'Not checked: nothing' if truly nothing)")
        if re.search(r"(^|\W)checked\b", b.replace("not checked", "")) is None:
            rep.warn(where, "no 'Checked' line")
        if "rollback" not in b:
            rep.warn(where, "no 'Rollback' line (write 'Rollback: none needed — docs only' when true)")
    if "log" in titles and not entries:
        rep.warn("STATUS", "the log has no entries yet")

    for i, line in enumerate(lines, 1):
        if POSITIONAL_RE.search(line):
            rep.warn(f"STATUS line {i}", "positional reference; refer to an entry by its date and title")
        if SECRET_RE.search(line):
            rep.error(f"STATUS line {i}", "looks like a secret value; write where it lives, never the value")


def check_locks(now_body, rep):
    """The Locks table: State must be one of LOCK_STATES, Gate must match GATE_RE."""
    in_locks, header = False, None
    for line in now_body:
        s = line.strip()
        if s.startswith("###"):
            in_locks = "lock" in s.lower()
            header = None
            continue
        if not in_locks or not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if header is None:
            header = [c.lower() for c in cells]
            continue
        if all(set(c) <= set("-: ") for c in cells):
            continue
        art = cells[0][:40]
        gidx = next((i for i, h in enumerate(header) if h.split(" ")[0] == "gate"), None)
        if gidx is not None and gidx < len(cells) and not is_placeholder(cells[0]):
            gate = cells[gidx].strip("` ")
            if is_placeholder(gate):
                rep.warn("STATUS Locks", f"row '{art}': Gate is a template placeholder")
            elif not GATE_RE.match(gate):
                hint = " — write `checkpoint: <name>`" if gate.strip("*_ ").lower() == "checkpoint" else ""
                rep.error("STATUS Locks", f"row '{art}': Gate '{gate}' is not a gate id or `checkpoint: <name>`{hint}")
        idx = next((i for i, h in enumerate(header) if h in ("state", "status")), None)
        if idx is None or idx >= len(cells):
            continue
        state = cells[idx].strip("`* ").lower()
        if is_placeholder(cells[idx]):
            rep.warn("STATUS Locks", f"row '{art}': State is a template placeholder; write one of {', '.join(LOCK_STATES)}")
        elif state not in LOCK_STATES:
            rep.error("STATUS Locks", f"row '{art}': State '{cells[idx]}' is not one of {', '.join(LOCK_STATES)} (never agreed / approved / done)")


def parse_decisions(path):
    text = strip_comments(read(path))
    lines = text.splitlines()
    decs = []
    for title, start, body in sections(lines, 3):
        m = DEC_RE.match("### " + title)
        if not m:
            decs.append({"bad": title, "line": start + 1})
            continue
        fields = {}
        for line in body:
            fm = re.match(r"^\s*[-*]\s+\*{0,2}([^:*]+?)\*{0,2}:\*{0,2}\s*(.*)$", line)
            if fm:
                fields[fm.group(1).strip().lower()] = fm.group(2).strip()
        decs.append({"id": m.group(1), "num": int(m.group(2)), "title": m.group(3), "fields": fields, "line": start + 1})
    return decs


def check_decisions(path, rep):
    decs = parse_decisions(path)
    seen, last = {}, 0
    for d in decs:
        if "bad" in d:
            rep.error(f"DECISIONS line {d['line']}", f"heading '{d['bad'][:50]}' must be `### D-NNN — decision`")
            continue
        where = f"DECISIONS {d['id']}"
        if d["id"] in seen:
            rep.error(where, "duplicate number")
        if d["num"] <= last:
            rep.error(where, "numbers must ascend (append new decisions at the bottom)")
        last = max(last, d["num"])
        seen[d["id"]] = d
    for d in seen.values():
        where = f"DECISIONS {d['id']}"
        f = d["fields"]
        if is_placeholder(d["title"]) or is_placeholder(f.get("the user's words", "")) \
                or is_placeholder(f.get("date", "")):
            rep.warn(where, "template placeholder entry: fill it with a real decision (or delete this sample entry)")
            continue
        status = f.get("status", "")
        if not status:
            rep.error(where, "no Status (active | pending | replaced by D-NNN)")
            continue
        s = status.lower()
        decided_by = f.get("decided by", "").lower()
        words = f.get("the user's words", f.get("the user’s words", ""))
        if s.startswith("active"):
            if "agent" in decided_by and "proposal" in decided_by:
                rep.error(where, "an agent proposal cannot be active; mark it pending until the user answers")
            elif not words or words in ("«…»", "«...»", "-", "—"):
                rep.error(where, "active decision without the user's words verbatim")
        elif s.startswith("pending"):
            pass
        elif s.startswith("replaced by"):
            m = re.search(r"D-\d{3,}", status)
            if not m or m.group(0) not in seen:
                rep.error(where, f"'{status}' points at a missing decision")
            else:
                newer = seen[m.group(0)]
                if d["id"] not in newer["fields"].get("replaces", ""):
                    rep.error(where, f"{m.group(0)} does not list 'Replaces: {d['id']}'")
        else:
            rep.warn(where, f"unknown status '{status}'")
        for rid in re.findall(r"D-\d{3,}", f.get("replaces", "")):
            if rid not in seen:
                rep.error(where, f"replaces {rid}, which does not exist")
            elif d["id"] not in seen[rid]["fields"].get("status", ""):
                rep.error(where, f"replaces {rid}, but {rid} is not marked 'replaced by {d['id']}'")
    return seen


def check_taste(path, rep):
    for i, line in enumerate(strip_comments(read(path)).splitlines(), 1):
        if re.match(r"^\s*-\s+(Rejected|Approved)\b", line) and "Rule:" not in line:
            rep.warn(f"TASTE line {i}", "entry without '→ Rule:'; every reaction must become a rule")


def cmd_check(root):
    docs = os.path.join(root, "docs")
    status = os.path.join(docs, "STATUS.md")
    if not os.path.isfile(status):
        print(f"ERROR: {status} not found (run the game-studio skill to start the project, or copy templates/STATUS.md)")
        return 2
    rep = Report()
    check_status(status, rep, dt.datetime.now())
    dec = os.path.join(docs, "DECISIONS.md")
    if os.path.isfile(dec):
        check_decisions(dec, rep)
    else:
        rep.warn("DECISIONS", "docs/DECISIONS.md missing")
    taste = os.path.join(docs, "TASTE.md")
    if os.path.isfile(taste):
        check_taste(taste, rep)
    for line in rep.errors + rep.warns:
        print(line)
    verdict = "JOURNAL OK" if not rep.errors else "JOURNAL NEEDS FIXES"
    print(f"{verdict}: {len(rep.errors)} error(s), {len(rep.warns)} warning(s)")
    return 0 if not rep.errors else 1


def cmd_pending(root):
    docs = os.path.join(root, "docs")
    status = os.path.join(docs, "STATUS.md")
    if not os.path.isfile(status):
        print(f"ERROR: {status} not found")
        return 2
    lines = strip_comments(read(status)).splitlines()
    top = sections(lines, 2)
    now_body = next((b for t, _, b in top if t.lower().startswith("now")), [])
    subs = sections(now_body, 3)

    def items(name):
        for t, _, b in subs:
            if t.lower().startswith(name):
                return [l.rstrip() for l in b if re.match(r"^\s*(\d+\.|[-*])\s+\S", l)]
        return []

    def show(label, rows):
        print(f"{label}:")
        rows = [r for r in rows if not re.match(r"^\s*(\d+\.|[-*])\s+(none|nothing)\b", r, re.I)]
        if rows:
            for r in rows:
                print(f"  {r.strip()}")
        else:
            print("  none")

    show("Waiting on the user", items("waiting on the user"))
    show("Stale artifacts", items("stale"))
    show("Next", items("next"))
    dec = os.path.join(docs, "DECISIONS.md")
    pend = []
    if os.path.isfile(dec):
        for d in parse_decisions(dec):
            if "id" in d and d["fields"].get("status", "").lower().startswith("pending"):
                pend.append(f"{d['id']} — {d['title']}")
    show("Decisions pending (agent proposals waiting for the user's answer)", [f"- {p}" for p in pend])
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=".", help="game project root (default: current directory)")
    ap.add_argument("command", choices=["check", "pending", "stamp"])
    args = ap.parse_args(argv)
    if args.command == "stamp":
        print(dt.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %Z"))
        return 0
    root = os.path.abspath(args.root)
    if args.command == "check":
        return cmd_check(root)
    return cmd_pending(root)


if __name__ == "__main__":
    sys.exit(main())
