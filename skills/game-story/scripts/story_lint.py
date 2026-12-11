#!/usr/bin/env python3
"""story_lint.py — mechanical checks for design/story.md (skill: game-story, web-game-studio).

Purpose
    Catch the structural story defects that are cheap to fix on paper and expensive
    after art and dialogue exist: a missing frame field, a retell longer than two
    sentences, more than one plot object, a term used before it is introduced, a
    mechanic without a rule explained before it matters, a chapter that does not end
    on the next need, a deadline that goes up, dead motifs that came back, spoilers
    before the reveal, cutscenes on unlisted backgrounds, too many lines before
    first play, leftover template placeholders.
    It does NOT judge whether the story is good or causal; that is the human review
    in references/story-review.md.

Usage
    python3 story_lint.py [--root .] design/story.md
      --root DIR: project root; relative paths resolve from it (default: current directory)
    python3 story_lint.py design/story.md --json
    python3 story_lint.py design/story.md --scan design/script --scan game/src/data
    python3 story_lint.py design/story.md --strict --max-intro-lines 10
    python3 story_lint.py --self-test      (built-in fixtures; no files needed)

Modes (one anchor on its own line under the title; default full)
    <!-- story:mode full -->       campaign games: every frame field and the primer's first
                                   line (enemies or obstacles) must be filled.
    <!-- story:mode light -->      little or no story: beats, cutscenes and secrets may be
                                   short or absent; opposition, deadline, lives and the
                                   primer's first line are optional.
    <!-- story:mode narrative -->  story-first games (visual novel, narrative adventure):
                                   opposition, deadline, lives and the primer's first line
                                   are optional; the <!-- story:choices --> section is
                                   required (write "— (n/a: linear story)" in it when the
                                   game does not branch).
    In every mode a frame or primer value written "— (n/a: <reason>)" passes (reported
    as info). A bare "—", "n/a" or an empty value is an error where the field is required.

Inputs
    A story file made from templates/story.md. The script finds sections by their
    anchor comments (<!-- story:frame --> etc.), reads bullets by ORDER and table
    columns by POSITION, so headings and labels may be written in any language.
    --scan PATH (repeatable): files or folders (e.g. dialogue, strings) to search for
    dead terms and spoiler words; hits there are warnings, because play order is
    unknown outside the story file.

Outputs
    A Markdown report on stdout (verdict on the first line), or JSON with --json.

Dependencies
    Python 3.9+, standard library only. No network.

Exit codes
    0  no errors (warnings may exist)
    1  errors found (or warnings with --strict)
    2  usage error: file missing or unreadable
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Dict, List, Optional, Tuple

REQUIRED = ["logline", "retell", "primer", "frame", "arc", "pattern", "beats",
            "cutscenes", "characters", "secrets", "glossary", "budgets", "superseded"]
OPTIONAL = ["ledger", "facts", "confusing", "open"]
LIGHT_OPTIONAL = {"beats", "cutscenes", "secrets"}
MODES = ("full", "light", "narrative")
# Frame bullets, read by ORDER. The flag says whether the field is required in every mode
# (True) or only in full mode (False).
FRAME_FIELDS = [("opposition (villain wants)", False), ("stakes (player loses)", True),
                ("deadline", False), ("player must", True), ("lives =", False)]
EMPTY = {"", "—", "-", "–", "n/a", "na", "none"}
NA_RE = re.compile(r"^[—–-]+\s*\(\s*n/?a\s*:\s*(.*?)\s*\)\s*\.?$", re.I)
SCAN_EXT = {".md", ".txt", ".json", ".ts", ".js", ".mjs", ".csv", ".yaml", ".yml", ".tsv"}

ANCHOR_RE = re.compile(r"<!--\s*story:([a-z]+)(?:\s+([a-z]+))?\s*-->")
# The mode is read only from an anchor on a line of its own, so examples inside comments
# or prose never switch it.
MODE_RE = re.compile(r"^\s*<!--\s*story:mode\s+([a-z]+)\s*-->\s*$", re.M)
PLACEHOLDER_RE = re.compile(r"<(?!!--)(?!/?[a-z]+>)[^<>\n]{2,120}>")
COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
NUM_RE = re.compile(r"-?\d+(?:[.,]\d+)?")


class Report:
    def __init__(self) -> None:
        self.items: List[Dict[str, str]] = []

    def add(self, level: str, section: str, msg: str) -> None:
        self.items.append({"level": level, "section": section, "message": msg})

    def err(self, section: str, msg: str) -> None:
        self.add("error", section, msg)

    def warn(self, section: str, msg: str) -> None:
        self.add("warning", section, msg)

    def info(self, section: str, msg: str) -> None:
        self.add("info", section, msg)

    def count(self, level: str) -> int:
        return sum(1 for i in self.items if i["level"] == level)


def is_empty(cell: str) -> bool:
    return cell.strip().strip("*_ ").lower() in EMPTY


def na_reason(cell: str) -> Optional[str]:
    """Reason text of an explicit '— (n/a: <reason>)' value, '' if the reason is blank,
    None if the value is not in that form."""
    m = NA_RE.match(cell.strip().strip("*_ "))
    return None if m is None else m.group(1).strip()


def split_sections(text: str) -> Tuple[Dict[str, str], List[str], int]:
    """Return ({anchor: body}, [mode args], stray mode anchors); a body runs from its
    anchor to the next one. Modes come only from MODE_RE (an anchor on its own line)."""
    sections: Dict[str, str] = {}
    modes = [m.group(1) for m in MODE_RE.finditer(text)]
    matches = [m for m in ANCHOR_RE.finditer(text) if m.group(1) != "mode"]
    stray = sum(1 for m in ANCHOR_RE.finditer(text) if m.group(1) == "mode") - len(modes)
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        sections[m.group(1)] = text[m.end():end]
    return sections, modes, stray


def strip_comments(s: str) -> str:
    return COMMENT_RE.sub("", s)


def parse_table(body: str) -> List[List[str]]:
    """First Markdown table in body; returns data rows (header and separator removed)."""
    rows: List[List[str]] = []
    in_table = False
    header_seen = False
    for line in strip_comments(body).splitlines():
        s = line.strip()
        if s.startswith("|"):
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", s.strip("|"))]
            if not in_table:
                in_table = True
                header_seen = True
                continue  # header
            if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                continue  # separator
            rows.append(cells)
        elif in_table and header_seen:
            break
    return rows


def parse_bullets(body: str) -> List[Tuple[str, str]]:
    """Top-level '- label: value' bullets in order. Returns (label, value)."""
    out: List[Tuple[str, str]] = []
    for line in strip_comments(body).splitlines():
        m = re.match(r"^[-*]\s+(.*)$", line)
        if not m:
            continue
        content = m.group(1).replace("**", "").replace("__", "")
        if ":" in content:
            label, value = content.split(":", 1)
        else:
            label, value = content, ""
        out.append((label.strip(), value.strip()))
    return out


def prose(body: str) -> str:
    lines = []
    for line in strip_comments(body).splitlines():
        s = line.strip()
        if not s or s.startswith("#") or s.startswith("|"):
            continue
        lines.append(s)
    return " ".join(lines)


def count_sentences(text: str) -> int:
    text = text.strip()
    if not text:
        return 0
    parts = [p for p in re.split(r"(?<=[.!?…。！？])\s+", text) if p.strip()]
    return len(parts)


def term_regex(term: str) -> re.Pattern:
    """Whole-word match allowing up to 3 trailing letters (plurals, possessives).
    Words with non-ASCII letters (inflected languages) also lose their last letter,
    so a case ending can change: a heuristic, reported as such in the docs."""
    parts = []
    for word in term.strip().split():
        w = word
        if not word.isascii() and len(word) >= 4 and word[-1].isalpha():
            w = word[:-1]
        parts.append(re.escape(w) + r"\w{0,3}")
    return re.compile(r"(?<!\w)" + r"\s+".join(parts) + r"(?!\w)", re.I)


def split_list(cell: str) -> List[str]:
    return [p.strip() for p in re.split(r"[,;/]", cell) if not is_empty(p)]


BRANCH_RE = re.compile(r"branch|ветвл", re.I)
NO_BRANCH_RE = re.compile(r"(?:\b(?:no|not|non|without)\b|\bбез\b|\bнет\b|\bне\b)[\s-]+"
                          r"(?:\w+[\s-]+)?(?:branch|ветвл)", re.I)


def concept_branches(concept: Optional[str]) -> Optional[bool]:
    """True/False from the concept's 'Story structure' row; None if unknown."""
    if not concept or not os.path.isfile(concept):
        return None
    try:
        with open(concept, encoding="utf-8") as f:
            for line in f:
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                if len(cells) >= 2 and cells[0].lower().startswith("story structure"):
                    return bool(BRANCH_RE.search(cells[1])) and not NO_BRANCH_RE.search(cells[1])
    except (OSError, UnicodeDecodeError):
        return None
    return None


def check_value(rep: Report, section: str, label: str, value: str, required: bool,
                mode: str) -> bool:
    """Shared rule for frame and primer values. Returns True when the value is usable."""
    reason = na_reason(value)
    if reason is not None:
        if reason:
            rep.info(section, "%s: n/a (%s)" % (label, reason))
        else:
            rep.err(section, "%s: '— (n/a: <reason>)' needs a reason" % label)
        return False
    if is_empty(value):
        if required:
            rep.err(section, "%s is empty; fill it or write '— (n/a: <reason>)'" % label)
        else:
            rep.info(section, "%s left empty (optional in %s mode)" % (label, mode))
        return False
    return True


def lint(path: str, scans: List[str], max_intro_lines: int, max_backgrounds: int,
         max_characters: int, concept: Optional[str] = None) -> Report:
    rep = Report()
    with open(path, encoding="utf-8") as f:
        raw = f.read()
    sections, modes, stray = split_sections(raw)
    mode = "full"
    for m in modes:
        if m not in MODES:
            rep.err("mode", "unknown mode '%s'; use one of: %s" % (m, ", ".join(MODES)))
        else:
            mode = m
    if len(modes) > 1:
        rep.warn("mode", "%d mode anchors; keep one (using '%s')" % (len(modes), mode))
    if stray > 0:
        rep.warn("mode", "%d mode anchor(s) not on a line of their own were ignored; put the "
                 "one you mean on its own line under the title" % stray)
    rep.info("mode", "%s mode" % mode)
    light = mode == "light"

    # --- presence ---------------------------------------------------------
    for name in REQUIRED:
        if name not in sections:
            if light and name in LIGHT_OPTIONAL:
                rep.info(name, "section absent (light mode)")
            else:
                rep.err(name, "section anchor <!-- story:%s --> not found" % name)
    for name in OPTIONAL:
        if name not in sections:
            (rep.info if light else rep.warn)(
                name, "optional section <!-- story:%s --> not found" % name)

    # --- placeholders -----------------------------------------------------
    body_wo_comments = strip_comments(raw)
    ph = sorted(set(PLACEHOLDER_RE.findall(body_wo_comments)))
    if ph:
        shown = ", ".join(ph[:5]) + (" …" if len(ph) > 5 else "")
        rep.err("file", "%d template placeholder(s) left: %s" % (len(ph), shown))

    # --- logline / retell / primer ---------------------------------------
    if "logline" in sections and not prose(sections["logline"]):
        rep.err("logline", "logline is empty")
    if "retell" in sections:
        n = count_sentences(prose(sections["retell"]))
        if n == 0:
            rep.err("retell", "retell test is empty")
        elif n > 2:
            rep.err("retell", "retell takes %d sentences; it must fit in two" % n)
    if "primer" in sections:
        b = parse_bullets(sections["primer"])
        if not b:
            rep.err("primer", "world primer has no bullet lines")
        elif len(b) > 3:
            rep.warn("primer", "world primer has %d lines; keep it to three" % len(b))
        for i, (label, value) in enumerate(b):
            # Line 1 is "Enemies or obstacles": required only in full mode.
            check_value(rep, "primer", "primer line '%s'" % label, value,
                        i > 0 or mode == "full", mode)

    # --- frame ------------------------------------------------------------
    if "frame" in sections:
        b = parse_bullets(sections["frame"])
        if len(b) < len(FRAME_FIELDS):
            rep.err("frame", "frame needs %d bullets in order (%s); found %d"
                    % (len(FRAME_FIELDS), "; ".join(f for f, _ in FRAME_FIELDS), len(b)))
        usable = {}
        for i, (field, always) in enumerate(FRAME_FIELDS):
            if i < len(b):
                usable[field] = check_value(rep, "frame", "frame field %d (%s)" % (i + 1, field),
                                            b[i][1], always or mode == "full", mode)
        if usable.get("deadline") and not NUM_RE.search(b[2][1]):
            rep.warn("frame", "deadline has no number; the HUD needs a number to show")

    # --- choices (optional; required in narrative mode) -------------------------
    choice_rows: List[List[str]] = []
    if "choices" in sections:
        body = sections["choices"]
        choice_rows = [r for r in parse_table(body) if r and not is_empty(r[0])]
        na_lines = [ln.strip() for ln in strip_comments(body).splitlines()
                    if na_reason(ln) is not None]
        if not choice_rows:
            if na_lines and na_reason(na_lines[0]):
                rep.info("choices", "n/a (%s)" % na_reason(na_lines[0]))
                if mode == "narrative" and concept_branches(concept):
                    rep.err("choices", "the concept's Story structure says branching; fill the "
                            "choice table (or change the concept)")
            else:
                rep.err("choices", "choice table has no rows; fill it or write "
                        "'— (n/a: linear story)'")
    elif mode == "narrative":
        rep.err("choices", "narrative mode needs the section <!-- story:choices --> (write "
                "'— (n/a: linear story)' in it when the game does not branch)")

    # --- arc ----------------------------------------------------------------
    if "arc" in sections:
        b = parse_bullets(sections["arc"])
        if not b:
            rep.err("arc", "arc needs the MacGuffin bullet first")
        else:
            value = b[0][1]
            items = split_list(re.sub(r"\(.*?\)", "", value))
            if len(items) > 1 or re.search(r"\s(and|\+|&)\s", value, re.I):
                rep.warn("arc", "more than one plot object named (%s); keep at most one" % value)

    # --- beats ----------------------------------------------------------------
    level_ids: List[str] = []
    key_of: Dict[str, float] = {}
    usage_cells: List[Tuple[float, str, str]] = []  # (order key, where, text)
    beats = parse_table(sections.get("beats", "")) if "beats" in sections else []
    cut_before: Dict[str, float] = {}
    cut_names: Dict[str, str] = {}
    if "beats" in sections and not beats and not light:
        rep.err("beats", "beat table has no rows")
    times: List[Tuple[str, float]] = []
    for i, row in enumerate(beats):
        row = row + [""] * (10 - len(row))
        lid = row[0].strip()
        if is_empty(lid):
            rep.err("beats", "row %d has no level id" % (i + 1))
            continue
        level_ids.append(lid)
        key_of[lid.lower()] = float(i)
        if is_empty(row[2]):
            rep.err("beats", "%s: beat is empty" % lid)
        if not is_empty(row[3]) and is_empty(row[4]):
            rep.err("beats", "%s: mechanic '%s' has no rule explained before it matters"
                    % (lid, row[3]))
        if i < len(beats) - 1 and is_empty(row[7]):
            rep.err("beats", "%s: chapter does not end on the next need" % lid)
        m = NUM_RE.search(row[8])
        if m:
            times.append((lid, float(m.group(0).replace(",", "."))))
        if not NUM_RE.search(row[9]):
            rep.warn("beats", "%s: line budget is not a number" % lid)
        for cid in split_list(row[5]):
            cut_before[cid.lower()] = i - 0.5
            cut_names.setdefault(cid.lower(), cid)
        for cid in split_list(row[6]):
            cut_before.setdefault(cid.lower(), i + 0.5)
            cut_names.setdefault(cid.lower(), cid)
        usage_cells.append((float(i), "beat %s" % lid, " ".join(row[1:7])))
        usage_cells.append((i + 0.5, "beat %s (ends on)" % lid, row[7]))
    for (a, ta), (b2, tb) in zip(times, times[1:]):
        if tb > ta:
            rep.err("beats", "time left goes up from %s (%g) to %s (%g)" % (a, ta, b2, tb))
    if beats:
        rep.info("beats", "%d level rows" % len(level_ids))

    # --- cutscenes -------------------------------------------------------------
    cut_ids: List[str] = []
    intro_lines = 0.0
    if "cutscenes" in sections:
        cb = parse_bullets(sections["cutscenes"])
        backgrounds = [x.lower() for x in split_list(cb[0][1])] if cb else []
        if not backgrounds:
            rep.warn("cutscenes", "first bullet should list the backgrounds")
        elif len(backgrounds) > max_backgrounds:
            rep.warn("cutscenes", "%d backgrounds; portraits over a few backgrounds keep "
                     "art cost low (limit %d)" % (len(backgrounds), max_backgrounds))
        rows = parse_table(sections["cutscenes"])
        if not rows and not light:
            rep.err("cutscenes", "cutscene list has no rows")
        for row in rows:
            row = row + [""] * (6 - len(row))
            cid = row[0].strip()
            if is_empty(cid):
                continue
            cut_ids.append(cid)
            bg = row[3].strip().lower()
            if backgrounds and not is_empty(bg) and bg not in backgrounds:
                rep.err("cutscenes", "%s uses background '%s' not in the backgrounds list"
                        % (cid, row[3].strip()))
            if is_empty(row[4]):
                rep.err("cutscenes", "%s has no purpose (what changes for the player)" % cid)
            k = cut_before.get(cid.lower())
            if k is None:
                for lid in level_ids:
                    if re.search(r"(?<!\w)" + re.escape(lid) + r"(?!\w)", row[1], re.I):
                        k = key_of[lid.lower()]
                        break
            if k is None:
                rep.warn("cutscenes", "%s is not placed: list it in the beat table or name "
                         "a level id in 'When'" % cid)
            else:
                key_of.setdefault(cid.lower(), k)
                usage_cells.append((k, "cutscene %s" % cid, " ".join(row[2:5])))
                lm = NUM_RE.search(row[5])
                if level_ids and k < 0 and lm:
                    intro_lines += float(lm.group(0).replace(",", "."))
            if not NUM_RE.search(row[5]):
                rep.warn("cutscenes", "%s: line budget is not a number" % cid)
        referenced = set(cut_before)
        listed = {c.lower() for c in cut_ids}
        for cid in sorted(referenced):
            if cid not in listed:
                rep.err("beats", "cutscene id '%s' in the beat table is missing from the "
                        "cutscene list" % cut_names.get(cid, cid))

    # --- choices: rows ---------------------------------------------------------
    known = {x.lower() for x in level_ids} | {c.lower() for c in cut_ids}
    for row in choice_rows:
        row = row + [""] * (4 - len(row))
        cp = row[0].strip()
        options = split_list(row[1])
        targets = split_list(row[2])
        if len(options) < 2:
            rep.err("choices", "%s: a choice point needs at least 2 options" % cp)
        if not targets:
            rep.err("choices", "%s: 'Leads to' is empty (level or cutscene ids, or end)" % cp)
        elif len(targets) not in (1, len(options)):
            rep.warn("choices", "%s: %d options but %d targets; give one target per option "
                     "(or one shared target)" % (cp, len(options), len(targets)))
        for t in targets:
            if t.lower() != "end" and known and t.lower() not in known:
                rep.warn("choices", "%s leads to '%s', which is not a level or cutscene id"
                         % (cp, t))
    if choice_rows:
        rep.info("choices", "%d choice point(s)" % len(choice_rows))

    # --- characters ---------------------------------------------------------
    if "characters" in sections:
        rows = parse_table(sections["characters"])
        if not rows:
            rep.err("characters", "no characters listed")
        named = [r for r in rows if r and not is_empty(r[0])]
        if len(named) > max_characters:
            rep.warn("characters", "%d characters; keep the lore small (limit %d)"
                     % (len(named), max_characters))
        for row in named:
            row = row + [""] * (6 - len(row))
            for idx, label in ((1, "role"), (2, "want"), (4, "voice note")):
                if is_empty(row[idx]):
                    rep.err("characters", "%s has no %s" % (row[0], label))
            if is_empty(row[3]):
                rep.warn("characters", "%s has no job in the plan" % row[0])

    # --- function ledger ---------------------------------------------------------
    if "ledger" in sections:
        for row in parse_table(sections["ledger"]):
            row = row + [""] * (3 - len(row))
            if not is_empty(row[0]) and is_empty(row[1]) and is_empty(row[2]):
                rep.err("ledger", "'%s' has neither a gameplay nor a story role: cut it or "
                        "give it a job" % row[0])

    # --- glossary: introduced before use ------------------------------------------
    terms: List[Tuple[str, float]] = []
    if "glossary" in sections:
        rows = parse_table(sections["glossary"])
        if not rows:
            rep.err("glossary", "glossary seed is empty")
        last_key = None
        for row in rows:
            row = row + [""] * (6 - len(row))
            term = row[1].strip()
            if is_empty(term):
                continue
            where = row[4].strip()
            k = key_of.get(where.lower())
            if k is None:
                (rep.info if light else rep.warn)(
                    "glossary", "'%s': 'Introduced in' (%s) is not a known level or "
                    "cutscene id" % (term, where or "empty"))
                continue
            if last_key is not None and k < last_key:
                rep.warn("glossary", "'%s' is listed after a term introduced later; keep the "
                         "seed in order of introduction" % term)
            last_key = k
            terms.append((term, k))
        for term, k in terms:
            rx = term_regex(term)
            for uk, where, text in sorted(usage_cells):
                if uk < k and rx.search(text):
                    rep.err("glossary", "'%s' is used in %s before it is introduced"
                            % (term, where))
                    break

    # --- secrets: no spoilers before reveal -------------------------------------
    spoilers: List[str] = []
    if "secrets" in sections:
        for row in parse_table(sections["secrets"]):
            row = row + [""] * (4 - len(row))
            if is_empty(row[0]):
                continue
            words = split_list(row[3])
            spoilers.extend(words)
            rk = key_of.get(row[2].strip().lower())
            if rk is None:
                rep.warn("secrets", "'%s': 'Revealed in' (%s) is not a known level or "
                         "cutscene id" % (row[0], row[2] or "empty"))
                continue
            for w in words:
                rx = term_regex(w)
                for uk, where, text in sorted(usage_cells):
                    if uk < rk and rx.search(text):
                        rep.err("secrets", "spoiler '%s' appears in %s before the reveal"
                                % (w, where))
                        break

    # --- superseded: dead terms must not come back ---------------------------------
    dead: List[str] = []
    if "superseded" in sections:
        for row in parse_table(sections["superseded"]):
            row = row + [""] * (4 - len(row))
            dead.extend(split_list(row[1]))
        active = {k: v for k, v in sections.items() if k not in ("superseded", "confusing", "open")}
        for w in dead:
            rx = term_regex(w)
            for name, body in active.items():
                if rx.search(strip_comments(body)):
                    rep.err("superseded", "dead term '%s' appears in section '%s'" % (w, name))

    # --- budgets ---------------------------------------------------------------
    if "budgets" in sections:
        b = parse_bullets(sections["budgets"])
        declared = None
        if len(b) < 2:
            rep.err("budgets", "budgets need two bullets first: lines and words before first play")
        else:
            for i, label in ((0, "lines before first play"), (1, "words before first play")):
                if not NUM_RE.search(b[i][1]):
                    rep.err("budgets", "%s is not a number" % label)
            m = NUM_RE.search(b[0][1])
            if m:
                declared = float(m.group(0).replace(",", "."))
                if declared > max_intro_lines:
                    rep.warn("budgets", "%g lines before first play; aim for %d or fewer"
                             % (declared, max_intro_lines))
        if declared is not None and intro_lines > declared:
            rep.err("budgets", "cutscenes before the first level budget %g lines; the "
                    "declared limit is %g" % (intro_lines, declared))
        for row in parse_table(sections["budgets"]):
            row = row + [""] * (4 - len(row))
            if not is_empty(row[0]) and not NUM_RE.search(row[1]):
                rep.warn("budgets", "surface '%s' has no numeric budget" % row[0])

    # --- external scan -----------------------------------------------------------
    for target in scans:
        files: List[str] = []
        if os.path.isdir(target):
            for root, dirs, names in os.walk(target):
                dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d != "node_modules")
                for n in sorted(names):
                    if os.path.splitext(n)[1].lower() in SCAN_EXT:
                        files.append(os.path.join(root, n))
        elif os.path.isfile(target):
            files.append(target)
        else:
            rep.warn("scan", "scan path not found: %s" % target)
        for fp in files:
            try:
                with open(fp, encoding="utf-8") as fh:
                    lines = fh.read().splitlines()
            except (UnicodeDecodeError, OSError):
                continue
            for ln, line in enumerate(lines, 1):
                for w in dead:
                    if term_regex(w).search(line):
                        rep.warn("scan", "%s:%d dead term '%s'" % (fp, ln, w))
                for w in spoilers:
                    if term_regex(w).search(line):
                        rep.warn("scan", "%s:%d spoiler word '%s' (check it is only in the "
                                 "reveal scene)" % (fp, ln, w))
    return rep


def render(rep: Report, path: str, strict: bool) -> str:
    e, w = rep.count("error"), rep.count("warning")
    failed = e > 0 or (strict and w > 0)
    out = ["Verdict: %s — %d error(s), %d warning(s) — %s"
           % ("FAIL" if failed else "PASS", e, w, path), ""]
    for level in ("error", "warning", "info"):
        items = [i for i in rep.items if i["level"] == level]
        if not items:
            continue
        out.append("## %ss" % level.capitalize())
        for i in items:
            out.append("- [%s] %s" % (i["section"], i["message"]))
        out.append("")
    out.append("Checked: mode, section anchors, frame fields, retell length, plot-object count, "
               "choice table, beat rows, cutscene placement and backgrounds, characters, function ledger, "
               "terms introduced before use, spoilers before reveal, dead terms, budgets, "
               "placeholders.")
    out.append("Not checked: whether beats are causal, whether characters act for a reason, "
               "whether the helper stays non-decisive, tone and quality — run the human "
               "review in references/story-review.md.")
    return "\n".join(out)


# --- self-test fixtures ---------------------------------------------------------
_BASE = """# Story — Test
{mode}
## 1
<!-- story:logline -->
A keeper reads old letters to find out why the lighthouse went dark.
## 2
<!-- story:retell -->
The keeper finds her grandfather's letters. Each letter opens a room and its puzzle.
## 3
<!-- story:primer -->
- Enemies or obstacles: {enemies}
- World rule: each solved puzzle opens the next letter.
- Who we are: the keeper and her robot gull.
## 4
<!-- story:frame -->
- Opposition: {villain}
- Stakes: the family story is lost if the letters stay unread.
- Deadline: {deadline}
- Player must: read every letter and solve the room it opens.
- Lives =: {lives}
## 5
<!-- story:arc -->
- MacGuffin: none
- Shape: letters found → rooms opened → the truth told.
- Order: fixed
## 6
<!-- story:pattern -->
A letter asks a question → one room puzzle → the answer opens the next letter.
## 7
<!-- story:beats -->
| Level | Location | Beat | Mechanic | Rule | Before | After | Ends on | Time | Lines |
|---|---|---|---|---|---|---|---|---|---|
| L1 | Attic | the first letter → a locked chest | sliding tiles | C1: the gull shows one slide | C1 | — | the chest holds a key to the study | — | 12 |
| L2 | Study | the key → the last letter | — | — | — | C2 | — | — | 12 |
## 8
<!-- story:cutscenes -->
- Backgrounds: attic, study
- Portraits: keeper, gull
| ID | When | Speakers | Background | Purpose | Lines |
|---|---|---|---|---|---|
| C1 | before L1 | keeper, gull | attic | who, where, what is missing | 6 |
| C2 | after L2 | keeper | study | the truth | 6 |
{choices}
## 9
<!-- story:characters -->
| Id | Role | Want | Job | Voice | First |
|---|---|---|---|---|---|
| keeper | the player character | the truth | solves every room | short, curious | C1 |
## 11
<!-- story:secrets -->
| Secret | Teased | Revealed in | Spoilers |
|---|---|---|---|
| — | — | — | — |
## 13
<!-- story:glossary -->
| # | Term | Kind | Meaning | Introduced in | Notes |
|---|---|---|---|---|---|
| 1 | letter | item | a page that opens a room | C1 | as written |
## 14
<!-- story:budgets -->
- Lines before first play: 6
- Words before first play: 80
## 15
<!-- story:superseded -->
| Idea | Dead terms | Replaced by | Decision |
|---|---|---|---|
| — | — | — | — |
"""

_CHOICES = """<!-- story:choices -->
| Choice point | Options | Leads to | Flags set |
|---|---|---|---|
| L1-chest | open now, wait for the gull | L2, C2 | patient |
"""

SELF_TESTS = [
    ("narrative frame without a villain, deadline or lives passes", "PASS",
     dict(mode="<!-- story:mode narrative -->", enemies="— (n/a: no enemies; the rooms are puzzles)",
          villain="— (n/a: no villain; time and silence stand in the way)",
          deadline="— (n/a: no deadline)", lives="— (n/a: puzzles cannot be lost)",
          choices=_CHOICES)),
    ("linear narrative with an n/a choice section passes", "PASS",
     dict(mode="<!-- story:mode narrative -->", enemies="—", villain="—", deadline="—",
          lives="—", choices="<!-- story:choices -->\n— (n/a: linear story)\n")),
    ("narrative mode without the choice section fails", "FAIL",
     dict(mode="<!-- story:mode narrative -->", enemies="—", villain="—", deadline="—",
          lives="—", choices="")),
    ("full mode with an empty frame fails", "FAIL",
     dict(mode="", enemies="—", villain="—", deadline="—", lives="—", choices="")),
    ("full mode with n/a values and a reason passes", "PASS",
     dict(mode="<!-- story:mode full -->", enemies="— (n/a: puzzles only)",
          villain="— (n/a: the clock is the opposition)", deadline="6 nights",
          lives="— (n/a: no lives)", choices="")),
    ("n/a without a reason fails", "FAIL",
     dict(mode="<!-- story:mode light -->", enemies="—", villain="— (n/a: )",
          deadline="—", lives="—", choices="")),
]


def self_test() -> int:
    import tempfile
    failures = 0
    with tempfile.TemporaryDirectory() as tmp:
        for name, want, fields in SELF_TESTS:
            fp = os.path.join(tmp, "story.md")
            with open(fp, "w", encoding="utf-8") as f:
                f.write(_BASE.format(**fields))
            rep = lint(fp, [], 10, 8, 8)
            got = "FAIL" if rep.count("error") else "PASS"
            ok = got == want
            failures += not ok
            errs = "; ".join(i["message"] for i in rep.items if i["level"] == "error")
            print("%s  %s (expected %s, got %s)%s" % ("ok  " if ok else "BAD ", name, want, got,
                                                    "" if ok or not errs else " — " + errs))
        failures += _template_tests(tmp)
    print("Self-test: %s" % ("all passed" if not failures else "%d failed" % failures))
    return 1 if failures else 0


def _template_tests(tmp: str) -> int:
    """The shipped template's header must give mode 'full' and no [mode] warning, both
    untouched and with a filled full-mode body under it."""
    tpl = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "templates", "story.md")
    try:
        with open(tpl, encoding="utf-8") as f:
            text = f.read()
    except OSError as exc:
        print("BAD   template header: cannot read %s (%s)" % (tpl, exc))
        return 1
    m = MODE_RE.search(text)
    head = (text[:m.end()] + "\n" if m else text).replace("<game title>", "Test")
    body = _BASE.split("\n", 2)[2].format(
        mode="", enemies="fog creatures that put out the lamps",
        villain="the fog wants the harbor dark", deadline="6 nights",
        lives="the harbor lamps", choices="")
    failures = 0
    for name, content, want in (("untouched template", text, None),
                                ("template header + filled full-mode body", head + body, "PASS")):
        fp = os.path.join(tmp, "story.md")
        with open(fp, "w", encoding="utf-8") as f:
            f.write(content)
        rep = lint(fp, [], 10, 8, 8)
        mode_items = [i for i in rep.items if i["section"] == "mode"]
        mode_ok = (any(i["message"] == "full mode" for i in mode_items)
                   and not any(i["level"] != "info" for i in mode_items))
        got = "FAIL" if rep.count("error") else "PASS"
        ok = mode_ok and (want is None or got == want)
        failures += not ok
        print("%s  %s: mode full, no [mode] warning%s%s" % (
            "ok  " if ok else "BAD ", name, "" if want is None else ", " + want,
            "" if ok else " — got %s; %s" % (got, "; ".join(i["message"] for i in mode_items))))
    return failures


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Lint design/story.md (game-story skill).")
    ap.add_argument("story", nargs="?", help="path to design/story.md")
    ap.add_argument("--self-test", action="store_true",
                    help="run the built-in fixtures (villain-less narrative passes, empty full "
                         "frame fails) and exit")
    ap.add_argument("--concept", default="design/concept.md",
                    help="concept file, read for its 'Story structure' row in narrative mode "
                         "(default design/concept.md; skipped if missing)")
    ap.add_argument("--scan", action="append", default=[],
                    help="file or folder to search for dead terms and spoiler words")
    ap.add_argument("--json", action="store_true", help="print JSON instead of Markdown")
    ap.add_argument("--strict", action="store_true", help="warnings also fail (exit 1)")
    ap.add_argument("--max-intro-lines", type=int, default=10,
                    help="warn above this many lines before first play (default 10)")
    ap.add_argument("--max-backgrounds", type=int, default=8,
                    help="warn above this many cutscene backgrounds (default 8)")
    ap.add_argument("--max-characters", type=int, default=8,
                    help="warn above this many named characters (default 8)")
    ap.add_argument("--root", default=".",
        help="project root; relative paths resolve from it (default: current directory)")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    if not args.story:
        ap.error("the story file is required (or use --self-test)")
    try:
        os.chdir(args.root)
    except OSError as exc:
        print(f"error: --root {args.root}: {exc}", file=sys.stderr)
        return 2

    if not os.path.isfile(args.story):
        print("error: story file not found: %s" % args.story, file=sys.stderr)
        return 2
    try:
        rep = lint(args.story, args.scan, args.max_intro_lines, args.max_backgrounds,
                   args.max_characters, args.concept)
    except (OSError, UnicodeDecodeError) as exc:
        print("error: cannot read %s: %s" % (args.story, exc), file=sys.stderr)
        return 2
    failed = rep.count("error") > 0 or (args.strict and rep.count("warning") > 0)
    if args.json:
        print(json.dumps({"file": args.story, "verdict": "FAIL" if failed else "PASS",
                          "errors": rep.count("error"), "warnings": rep.count("warning"),
                          "items": rep.items}, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        print(render(rep, args.story, args.strict))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
