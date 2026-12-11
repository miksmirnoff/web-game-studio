#!/usr/bin/env python3
"""
init_project.py - scaffold a web-game project for the web-game-studio plugin.

Purpose
    Create the project tree from the plugin spec (docs/, design/, art/, audio/,
    game/, reviews/), the journal files (STATUS, DECISIONS, CHANGELOG, TASTE,
    GLOSSARY, BUDGET), the CLAUDE.md / AGENTS.md pointer block, and - when
    the user chose it - `git init`. Never overwrites an existing file. Run it
    only after the user agreed to the scaffold (game-studio procedure, step
    "Scaffold").

Usage
    python3 init_project.py --root PATH --dry-run [--lang CODE] [--name NAME]
    python3 init_project.py --root PATH (--git | --no-git) [--lang CODE]
                            [--name NAME] [--no-design-templates]

Inputs
    --root                 project folder (created if missing, unless --dry-run)
    --dry-run              print what would happen; write nothing
    --git / --no-git       run / skip `git init` (inside an existing git, hg
                           or svn checkout nothing is initialized). Required
                           for a real run: ask the user first (recommended:
                           --git). --dry-run shows both outcomes.
    --lang                 language of project documents (e.g. en, ru, de);
                           written into docs/.scaffold.json and as a comment
                           "Documents in: <lang> (from the kickoff)" under the
                           title of every copied design template
    --name                 project name (default: the folder name); replaces the
                           title placeholder in the journal files and in the
                           title line of every copied design template
    --no-design-templates  do not copy design templates from sibling skills

Template sources (resolved relative to this file: <plugin>/skills/)
    Journal files: game-journal/templates/<NAME>.md ("<Game title>" is
    replaced by --name; in STATUS.md the current local time fills only the
    "**Updated:**" line and the "Project started" log heading - the Live
    build placeholder stays as written). Pointer block:
    game-journal/templates/POINTER.md (the one source; the part from its
    start marker on).
    Design files (copied only when present): see DESIGN_TEMPLATES below,
    including design/viewports.json from game-ux-ui (the viewport matrix the
    browser scripts read). Markdown copies get --name in their title line
    and the "Documents in" comment; the sha256 recorded is of the file as
    written, so an untouched copy is still recognized.
    A missing template is skipped with a note; the owning skill creates the
    file later from its own template.

Outputs
    The tree, printed with markers:  + created  = kept (already existed)
    ~ pointer block inserted at the top  - skipped (template not installed)
    docs/.scaffold.json records the language, name and the sha256 of every
    file written from a template (design and journal), so stage_status.py
    (--file PATH) can tell an untouched template from real work: a skill
    fills an untouched template in place and never overwrites user content.

Dependencies
    Python 3.9+, standard library only. `git` on PATH for --git.

Exit codes
    0 success (also for --dry-run)   1 error (cannot create or write, or a
    required game-journal template is missing)
    2 usage error (argparse; or neither --git nor --no-git on a real run)
"""

import argparse
import datetime as _dt
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

PLUGIN_VERSION = "0.1.0"
SKILL_DIR = Path(__file__).resolve().parents[1]      # .../skills/game-studio
SKILLS_DIR = SKILL_DIR.parent                          # .../skills

# Folders from the plugin spec, section 4.
DIRS = [
    "docs", "docs/patches",
    "design", "design/characters", "design/locations", "design/items",
    "design/script",
    "art", "art/style-frames", "art/characters", "art/locations",
    "art/items", "art/review",
    "audio", "audio/raw", "audio/approved", "audio/review",
    "game",
    "reviews",
]

# Journal files: target -> template file name in game-journal/templates/.
JOURNAL = [
    ("docs/STATUS.md", "STATUS.md"),
    ("docs/DECISIONS.md", "DECISIONS.md"),
    ("docs/CHANGELOG.md", "CHANGELOG.md"),
    ("docs/TASTE.md", "TASTE.md"),
    ("docs/GLOSSARY.md", "GLOSSARY.md"),
    ("docs/BUDGET.md", "BUDGET.md"),
]

# Design templates: target -> (owner skill, accepted template names in order).
DESIGN_TEMPLATES = [
    ("design/goal.md", "game-goal-metrics", ["goal.md", "GOAL.md"]),
    ("design/concept.md", "game-idea", ["concept.md", "CONCEPT.md"]),
    ("design/story.md", "game-story", ["story.md", "STORY.md"]),
    ("design/art-bible.md", "game-art-direction", ["art-bible.md", "ART-BIBLE.md"]),
    ("design/asset-plan.md", "game-art-direction", ["asset-plan.md", "ASSET-PLAN.md"]),
    ("design/audio-plan.md", "game-audio", ["audio-plan.md", "AUDIO-PLAN.md"]),
    ("design/ui-spec.md", "game-ux-ui", ["ui-spec.md", "UI-SPEC.md"]),
    ("design/engine.md", "game-engine", ["engine.md", "ENGINE.md"]),
    ("design/build-brief.md", "game-build", ["build-brief.md", "BUILD-BRIEF.md"]),
    ("design/viewports.json", "game-ux-ui", ["viewports.json"]),
    ("docs/RELEASES.md", "game-release", ["RELEASES.md", "releases.md"]),
]

# Title placeholders used by the design templates of the sibling skills.
TITLE_TOKENS = ["{{Game title}}", "{{WORKING_TITLE}}", "{{GAME_TITLE}}",
                "<Game title>", "<game title>"]

EMPTY_FILES = ["docs/generation-log.jsonl"]

GITIGNORE = """# web-game-studio defaults (secrets never go into the repository)
.env
.env.*
node_modules/
.DS_Store
"""

CODE_MARKERS = ["package.json", "index.html", "src", "project.godot",
                "Assets", "ProjectSettings", "game.project", "vite.config.js",
                "vite.config.ts"]

POINTER_MARK = "web-game-studio:pointer"      # matches :start and the fallback marker


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def in_vcs(root: Path) -> str:
    """Return the VCS name if root is inside a checkout, else ''."""
    probe = root if root.exists() else root.parent
    for p in [probe] + list(probe.parents):
        for name in (".git", ".hg", ".svn"):
            if (p / name).exists():
                return name.lstrip(".")
    return ""


class Plan:
    """Collects actions so --dry-run and the real run print the same tree."""

    def __init__(self, root: Path, dry: bool):
        self.root = root
        self.dry = dry
        self.marks = {}     # relative path -> marker
        self.notes = []

    def mark(self, rel: str, m: str):
        self.marks[rel] = m

    def mkdir(self, rel: str):
        p = self.root / rel
        if p.is_dir():
            self.mark(rel + "/", "=")
            return
        if p.exists():
            raise OSError(f"{rel} exists and is not a folder")
        if not self.dry:
            p.mkdir(parents=True, exist_ok=True)
        self.mark(rel + "/", "+")

    def write_new(self, rel: str, data: bytes) -> bool:
        p = self.root / rel
        if p.exists():
            self.mark(rel, "=")
            return False
        if not self.dry:
            p.parent.mkdir(parents=True, exist_ok=True)
            with open(p, "xb") as fh:          # "x": never overwrite
                fh.write(data)
        self.mark(rel, "+")
        return True


def find_template(skill: str, names):
    folder = SKILLS_DIR / skill / "templates"
    for n in names:
        cand = folder / n
        if cand.is_file():
            return cand
    return None


def pointer_block() -> str:
    """The block from game-journal/templates/POINTER.md, from its start marker on."""
    src = find_template("game-journal", ["POINTER.md"])
    if src is None:
        return ""
    text = src.read_text(encoding="utf-8")
    start = text.find("<!-- " + POINTER_MARK)
    if start >= 0:
        text = text[start:]
    return text.rstrip("\n") + "\n"


def stamp_status(text: str, date_min: str) -> str:
    """Fill the clock only in **Updated:** and the "Project started" heading."""
    out = []
    for line in text.splitlines(keepends=True):
        if "**Updated:**" in line or ("Project started" in line and line.startswith("### ")):
            line = line.replace("<YYYY-MM-DD HH:MM>", date_min)
        out.append(line)
    return "".join(out)


def personalize_design(text: str, name: str, lang: str) -> str:
    """Put the project name into the title line and note the documents language."""
    lines = text.splitlines(keepends=True)
    for i, line in enumerate(lines):
        if line.startswith("# "):
            new = line
            for tok in TITLE_TOKENS:
                new = new.replace(tok, name)
            lines[i] = new if new.endswith("\n") else new + "\n"
            lines.insert(i + 1, f"<!-- Documents in: {lang} (from the kickoff) -->\n")
            return "".join(lines)
    return text


def print_tree(root: Path, marks: dict):
    print(f"{root}/")
    for rel in sorted(marks, key=lambda r: r.rstrip("/").split("/")):
        depth = rel.rstrip("/").count("/")
        name = rel.rstrip("/").split("/")[-1] + ("/" if rel.endswith("/") else "")
        print(f"  {marks[rel]} {'  ' * depth}{name}")
    print("  legend: + created  = kept  ~ pointer inserted / record merged  - skipped")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description="Scaffold a web-game project (web-game-studio). Never overwrites.")
    ap.add_argument("--root", default=".", help="project folder (default: .)")
    ap.add_argument("--dry-run", action="store_true", help="print, write nothing")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--git", dest="git", action="store_true", default=None,
                   help="run git init (ask the user first; recommended)")
    g.add_argument("--no-git", dest="git", action="store_false",
                   help="skip git init; rollback by reverse patches (game-journal)")
    ap.add_argument("--lang", default="en",
                    help="language of project documents (default: en); noted under "
                         "each design template's title")
    ap.add_argument("--name", default="",
                    help="project name for journal and design-template titles "
                         "(default: the folder name)")
    ap.add_argument("--no-design-templates", action="store_true",
                    help="do not copy design templates from sibling skills")
    args = ap.parse_args(argv)
    if args.git is None and not args.dry_run:
        ap.error("choose --git or --no-git: ask the user first "
                 "(recommended: --git, the project's undo history)")

    root = Path(args.root).expanduser().resolve()
    name = args.name.strip() or root.name
    now = _dt.datetime.now().astimezone()
    values = {"PROJECT": name, "DATE": now.strftime("%Y-%m-%d %H:%M %Z").strip(),
              "DATE_MIN": now.strftime("%Y-%m-%d %H:%M"), "LANG": args.lang}
    plan = Plan(root, args.dry_run)

    try:
        if not root.exists():
            if not args.dry_run:
                root.mkdir(parents=True)
            plan.notes.append(f"root created: {root}")
        elif not root.is_dir():
            print(f"error: {root} is not a folder", file=sys.stderr)
            return 1

        code_found = [m for m in CODE_MARKERS if (root / m).exists()]
        for d in DIRS:
            if d == "game" and code_found and not (root / "game").exists():
                plan.notes.append(
                    "existing code found at the root (" + ", ".join(code_found)
                    + "): game/ not created; record 'game/ = repository root' "
                    "in STATUS > Project map")
                continue
            plan.mkdir(d)

        # Journal files (game-journal owns the formats; one source).
        journal_src = []
        copied = {}
        for rel, tname in JOURNAL:
            src = find_template("game-journal", [tname])
            if src is None:
                print(f"error: game-journal/templates/{tname} not found; reinstall "
                      "the web-game-studio plugin", file=sys.stderr)
                return 1
            text = src.read_text(encoding="utf-8").replace("<Game title>", name)
            if tname == "STATUS.md":
                text = stamp_status(text, values["DATE_MIN"])
            data = text.encode("utf-8")
            journal_src.append(f"{rel} <- game-journal/templates/{tname}")
            if plan.write_new(rel, data):
                copied[rel] = {"source": f"game-journal/templates/{tname}",
                               "sha256": sha256_bytes(data)}

        for rel in EMPTY_FILES:
            plan.write_new(rel, b"")

        # Design templates (optional).
        if not args.no_design_templates:
            for rel, skill, names in DESIGN_TEMPLATES:
                src = find_template(skill, names)
                if src is None:
                    if not (root / rel).exists():
                        plan.mark(rel, "-")
                        plan.notes.append(
                            f"{rel}: {skill}/templates/{names[0]} not installed; "
                            f"{skill} creates it later")
                    else:
                        plan.mark(rel, "=")
                    continue
                data = src.read_bytes()
                if rel.endswith(".md"):
                    data = personalize_design(data.decode("utf-8"), name,
                                              args.lang).encode("utf-8")
                if plan.write_new(rel, data):
                    copied[rel] = {"source": f"{skill}/templates/{src.name}",
                                   "sha256": sha256_bytes(data)}

        # Scaffold record (merge-add only; existing keys are never changed).
        meta_rel = "docs/.scaffold.json"
        meta_path = root / meta_rel
        meta = {"plugin": "web-game-studio", "version": PLUGIN_VERSION,
                "lang": args.lang, "name": name,
                "created": now.isoformat(timespec="seconds"), "templates": {}}
        if meta_path.is_file():
            try:
                old = json.loads(meta_path.read_text(encoding="utf-8"))
            except ValueError:
                old = None
            if isinstance(old, dict):
                merged = dict(old)
                merged.setdefault("templates", {})
                for k, v in copied.items():
                    merged["templates"].setdefault(k, v)
                if copied and not args.dry_run:
                    meta_path.write_text(json.dumps(merged, indent=2, sort_keys=True)
                                         + "\n", encoding="utf-8")
                plan.mark(meta_rel, "~" if copied else "=")
            else:
                plan.mark(meta_rel, "=")
                plan.notes.append(f"{meta_rel} is not valid JSON; left untouched")
        else:
            meta["templates"] = copied
            plan.write_new(meta_rel, (json.dumps(meta, indent=2, sort_keys=True)
                                      + "\n").encode("utf-8"))

        # Pointer block in CLAUDE.md and AGENTS.md: game-journal's POINTER.md
        # (the part from its start marker on), else the game-studio fallback.
        # Inserted once at the top of an existing file; the rest is kept.
        block = pointer_block()
        if not block:
            print("error: game-journal/templates/POINTER.md not found; reinstall "
                  "the web-game-studio plugin", file=sys.stderr)
            return 1
        for fname in ("CLAUDE.md", "AGENTS.md"):
            p = root / fname
            if not p.exists():
                plan.write_new(fname, block.encode("utf-8"))
                continue
            text = p.read_text(encoding="utf-8", errors="replace")
            if POINTER_MARK in text:
                plan.mark(fname, "=")
                continue
            if not args.dry_run:
                p.write_text(block.rstrip("\n") + "\n\n" + text, encoding="utf-8")
            plan.mark(fname, "~")

        # Git (and a .gitignore only when absent).
        vcs = in_vcs(root)
        if args.git is None:            # dry-run without a choice
            plan.notes.append(
                "git: not chosen yet - ask the user. --git (recommended) "
                + ("finds an existing " + vcs + " checkout and initializes nothing"
                   if vcs else "runs `git init` and adds a .gitignore")
                + "; --no-git uses the reverse-patch kit from game-journal")
        elif args.git:
            if vcs:
                plan.notes.append(f"git: already inside a {vcs} checkout; not initialized")
            elif shutil.which("git") is None:
                plan.notes.append("git: not found on PATH; install it or use the "
                                  "no-git rollback kit (game-journal)")
            else:
                plan.write_new(".gitignore", GITIGNORE.encode("utf-8"))
                if args.dry_run:
                    plan.notes.append("git: would run `git init`")
                else:
                    res = subprocess.run(["git", "init", "-q"], cwd=str(root),
                                         capture_output=True, text=True)
                    if res.returncode != 0:
                        print("error: git init failed: " + res.stderr.strip(),
                              file=sys.stderr)
                        return 1
                    plan.notes.append("git: initialized (no commit made; commit "
                                      "the scaffold once the user agrees)")
                plan.mark(".git/", "+")
        else:
            plan.notes.append("git: skipped" + (f" (inside a {vcs} checkout)" if vcs else
                              " (--no-git): use the no-git rollback kit from game-journal"))

    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(("DRY RUN - nothing written\n" if args.dry_run else "") +
          f"web-game-studio scaffold, documents language: {args.lang}")
    print_tree(root, plan.marks)
    if journal_src:
        print("journal sources:")
        for line in journal_src:
            print("  " + line)
    if plan.notes:
        print("notes:")
        for n in plan.notes:
            print("  - " + n)
    print("next: write the first STATUS entry and the working agreement, then run "
          "stage_status.py --root " + str(root))
    return 0


if __name__ == "__main__":
    sys.exit(main())
