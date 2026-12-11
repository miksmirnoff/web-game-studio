#!/usr/bin/env python3
"""seed_glossary.py — copy the glossary seed of design/story.md into docs/GLOSSARY.md.

Purpose
    The story frame introduces the game's names, places, enemies, mechanic words and
    resources in a fixed order (section <!-- story:glossary --> of design/story.md).
    This script appends the terms that docs/GLOSSARY.md does not have yet, in that
    order, so game-writing, game-ux-ui and the build all start from one term list.
    It is append-only: it never edits, reorders or deletes an existing line.

Usage
    python3 seed_glossary.py [--root .] design/story.md docs/GLOSSARY.md --dry-run
      --root DIR: project root; relative paths resolve from it (default: current directory)
    python3 seed_glossary.py design/story.md docs/GLOSSARY.md
    python3 seed_glossary.py design/story.md docs/GLOSSARY.md --source "design/story.md v2"

Inputs
    story file   a file made from templates/story.md; the glossary seed table is read
                 by column position: # | Term | Kind | Meaning | Introduced in | Casing/notes
    glossary     docs/GLOSSARY.md (created by game-studio's init). Missing → created
                 with a minimal header.

Behavior
    Existing terms = first non-numeric cell of every table row in the glossary file
    (case-insensitive). New terms go into the section headed
    "## Story terms (seeded by game-story)": the script creates that section with its
    table at the end of the file once, and later appends rows to that table only.

Outputs
    The updated glossary file (or, with --dry-run, the rows that would be added).
    A one-line summary on stdout: "added N, skipped M (already present)".

Dependencies
    Python 3.9+, standard library only. No network.

Exit codes
    0  success (including "nothing to add")
    1  the story file has no glossary seed rows
    2  usage error: story file missing or unreadable
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from typing import List, Optional, Set

SECTION_TITLE = "## Story terms (seeded by game-story)"
HEADER = "| Term | Kind | Meaning | Introduced in | Casing / notes | Source |"
SEP = "|---|---|---|---|---|---|"
ANCHOR_RE = re.compile(r"<!--\s*story:([a-z]+)(?:\s+[a-z]+)?\s*-->")
COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
EMPTY = {"", "—", "-", "–"}


def read_seed(story_text: str) -> List[List[str]]:
    matches = list(ANCHOR_RE.finditer(story_text))
    body = None
    for i, m in enumerate(matches):
        if m.group(1) == "glossary":
            end = matches[i + 1].start() if i + 1 < len(matches) else len(story_text)
            body = story_text[m.end():end]
            break
    if body is None:
        return []
    rows: List[List[str]] = []
    in_table = False
    for line in COMMENT_RE.sub("", body).splitlines():
        s = line.strip()
        if not s.startswith("|"):
            if in_table:
                break
            continue
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", s.strip("|"))]
        if not in_table:
            in_table = True
            continue
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue
        cells += [""] * (6 - len(cells))
        term = cells[1]
        if term in EMPTY or term.startswith("<"):
            continue
        rows.append(cells[:6])
    return rows


def existing_terms(text: str) -> Set[str]:
    terms: Set[str] = set()
    for line in text.splitlines():
        s = line.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", s.strip("|"))]
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue
        for c in cells:
            if c and not re.fullmatch(r"\d+", c):
                terms.add(c.lower())
                break
    return terms


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Append the story glossary seed to docs/GLOSSARY.md.")
    ap.add_argument("story", help="path to design/story.md")
    ap.add_argument("glossary", help="path to docs/GLOSSARY.md")
    ap.add_argument("--source", default="design/story.md",
                    help="text for the Source column (default: design/story.md)")
    ap.add_argument("--dry-run", action="store_true", help="print the rows, write nothing")
    ap.add_argument("--root", default=".",
        help="project root; relative paths resolve from it (default: current directory)")
    args = ap.parse_args(argv)
    try:
        os.chdir(args.root)
    except OSError as exc:
        print(f"error: --root {args.root}: {exc}", file=sys.stderr)
        return 2


    if not os.path.isfile(args.story):
        print("error: story file not found: %s" % args.story, file=sys.stderr)
        return 2
    try:
        with open(args.story, encoding="utf-8") as f:
            seed = read_seed(f.read())
    except (OSError, UnicodeDecodeError) as exc:
        print("error: cannot read %s: %s" % (args.story, exc), file=sys.stderr)
        return 2
    if not seed:
        print("error: no glossary seed rows under <!-- story:glossary --> in %s" % args.story,
              file=sys.stderr)
        return 1

    text = ""
    if os.path.isfile(args.glossary):
        with open(args.glossary, encoding="utf-8") as f:
            text = f.read()
    have = existing_terms(text)

    new_rows: List[str] = []
    skipped = 0
    seen: Set[str] = set()
    for cells in seed:
        term = cells[1]
        key = term.lower()
        if key in have or key in seen:
            skipped += 1
            continue
        seen.add(key)
        new_rows.append("| %s | %s | %s | %s | %s | %s |"
                        % (term, cells[2], cells[3], cells[4], cells[5], args.source))

    if args.dry_run:
        for r in new_rows:
            print(r)
        print("dry run: would add %d, skipped %d (already present)" % (len(new_rows), skipped))
        return 0
    if not new_rows:
        print("added 0, skipped %d (already present)" % skipped)
        return 0

    if not text:
        text = "# Glossary\n\nFixed terms, names, mechanic words and casing. Newest sections last.\n"
    lines = text.splitlines()
    if SECTION_TITLE in lines:
        idx = lines.index(SECTION_TITLE)
        # find the end of the first table after the section title
        j = idx + 1
        while j < len(lines) and not lines[j].strip().startswith("|"):
            if lines[j].startswith("## "):
                break
            j += 1
        if j < len(lines) and lines[j].strip().startswith("|"):
            while j < len(lines) and lines[j].strip().startswith("|"):
                j += 1
            lines[j:j] = new_rows
        else:
            lines[idx + 1:idx + 1] = ["", HEADER, SEP] + new_rows
    else:
        if lines and lines[-1].strip():
            lines.append("")
        lines += [SECTION_TITLE, "",
                  "Seeded from the story frame in order of introduction. Edit freely; "
                  "the seeding script only appends missing terms.", "",
                  HEADER, SEP] + new_rows
    os.makedirs(os.path.dirname(os.path.abspath(args.glossary)), exist_ok=True)
    with open(args.glossary, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("added %d, skipped %d (already present)" % (len(new_rows), skipped))
    return 0


if __name__ == "__main__":
    sys.exit(main())
