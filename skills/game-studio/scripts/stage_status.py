#!/usr/bin/env python3
"""
stage_status.py - report where a web-game project stands and which skill is next.

Purpose
    Read a project made with web-game-studio (or an unscaffolded game repo) and
    print one table: stage, skill, artifact, status, note. Status is one of
    missing / draft / locked / stale / n/a. Then print the Locks and Stale
    lists parsed from docs/STATUS.md "## Now", what waits on the user, and the
    next skill with the reason. Read-only: never writes.

Usage
    python3 stage_status.py [--root PATH] [--json]
    python3 stage_status.py [--root PATH] --file design/story.md

    --file  report whether one project file is still the untouched scaffold
            template: prints "untouched-template", "has-content" or "absent".
            A skill fills an untouched template in place; a file with user
            content gets a new version section or a dated change note.

Inputs
    docs/STATUS.md   "## Now" section:
                     - a Locks table (header has "Artifact" and "Gate" columns;
                       optional Version / Decision / State columns). State is
                       exactly one of: open, pending, locked, re-locked, n/a,
                       stale. open and pending count as not locked; any other
                       word (agreed, approved, done...) or an empty State is
                       reported as an error and the row counts as not locked.
                       Gate must match GATE_RE: one of the nine gate ids
                       (GATE-LOCK, GATE-SPEND, GATE-STYLE, GATE-SLICE,
                       GATE-SCOPE, GATE-WAVE, GATE-BASELINE, GATE-DEPLOY,
                       GATE-OUTWARD) or "checkpoint: <name>" (lowercase prefix,
                       lowercase name). Anything else ("CHECKPOINT", "engine
                       decision", "n/a") is reported as an error; the row
                       still counts by its State. A row with Version "n/a"
                       also marks n/a.
                     - the machine-read headers "## Now" and "### Locks" must
                       stay in English (a translation may follow " — "). If
                       either is missing, the report lists an error and the
                       next step is "fix docs/STATUS.md headers" instead of
                       a skill.
                     - a Stale list: bullets or a table under a heading or bold
                       label containing "Stale"; the first `backticked` path
                       (or the first token with a "/" or ".md") is the artifact.
                     - optional lines "**Stage:**", "**Next step:**" and a
                       "**Waiting on the user:**" list.
    docs/.scaffold.json  sha256 of untouched design templates (init_project.py)
    design/concept.md    hints under Next (routing order does not change):
                         the "| Genre |" row says narrative, visual novel or
                         interactive fiction -> run game-writing before art
                         production; the "| 2D / 3D |" row starts with 3D ->
                         run game-engine straight after the Core Lock; a
                         "Gray-box first? yes" line -> engine pilot and
                         gray-box before paid style work. The 3D and gray-box
                         hints show only while the engine is not locked.
    design/, art/, reviews/, docs/ files listed in STAGES below.

Status rules
    missing  file absent, empty, or byte-identical to the copied template;
             folders with no files (ignoring .gitkeep / .DS_Store)
    draft    exists, not locked
    locked   matched by a Locks row with State locked or re-locked (path,
             file stem, alias or lock gate: GATE-LOCK = concept,
             GATE-STYLE = style frames, GATE-SLICE = slice; a row whose
             artifact matches no stage path is matched by its checkpoint
             name, e.g. "checkpoint: story frame" = story)
    stale    listed under Stale (or Locks Status = stale) - wins over locked
    n/a      Locks row with State n/a (or Version "n/a")

Outputs
    Text table (default) or JSON (--json) on stdout, including "errors"
    (Locks rows with a State outside the six allowed words or a Gate cell
    that is not a gate id or "checkpoint: <name>"; missing English headers),
    "header_errors" (the header part only) and "hints" (lines under Next).

Dependencies
    Python 3.9+, standard library only.

Exit codes
    0 report printed (any project state, including "no project yet")
    1 --root does not exist or is not a folder
    2 usage error (argparse)
"""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

IGNORED = {".gitkeep", ".DS_Store", "Thumbs.db"}
GENERIC_FOLDERS = {"game", "reviews"}

# key, stage label, owner skill, artifact (path, or folder ending in "/"),
# expected ("locked" or "exists"), aliases used to match Locks rows,
# lock gate that alone identifies the artifact.
STAGES = [
    ("scaffold", "Start", "game-studio", "docs/STATUS.md", "exists", [], None),
    ("goal", "Goal (opens)", "game-goal-metrics", "design/goal.md", "exists",
     ["goal"], None),
    ("concept", "Idea / Core Lock", "game-idea", "design/concept.md", "locked",
     ["concept", "core lock"], "GATE-LOCK"),
    ("story", "Story frame", "game-story", "design/story.md", "locked",
     ["story"], None),
    ("art-bible", "Art direction", "game-art-direction", "design/art-bible.md",
     "locked", ["art-bible", "art bible", "style lock"], None),
    ("style-frames", "Style frames", "game-art-direction", "art/style-frames/",
     "locked", ["style-frames", "style frames"], "GATE-STYLE"),
    ("engine", "Engine + contract", "game-engine", "design/engine.md", "locked",
     ["engine"], None),
    ("asset-plan", "Asset plan", "game-art-direction", "design/asset-plan.md",
     "locked", ["asset-plan", "asset plan"], None),
    ("gen-log", "Generation log", "game-asset-generation",
     "docs/generation-log.jsonl", "exists", ["generation-log"], None),
    ("characters", "Characters", "game-characters", "design/characters/",
     "exists", ["characters"], None),
    ("locations", "Locations", "game-locations", "design/locations/", "exists",
     ["locations"], None),
    ("items", "Items", "game-items", "design/items/", "exists", ["items"], None),
    ("ui-spec", "UX/UI spec", "game-ux-ui", "design/ui-spec.md", "exists",
     ["ui-spec", "ui spec"], None),
    ("audio-plan", "Audio plan", "game-audio", "design/audio-plan.md", "exists",
     ["audio-plan", "audio plan"], None),
    ("build-brief", "Build brief", "game-build", "design/build-brief.md",
     "exists", ["build-brief", "build brief"], None),
    ("slice", "Vertical slice", "game-build", "game/", "locked",
     ["vertical slice", "slice"], "GATE-SLICE"),
    ("testing", "Testing", "game-testing", "reviews/", "exists", [], None),
    ("script", "Living script", "game-writing", "design/script/", "exists",
     ["script"], None),
    ("perf", "Performance", "game-performance", "reviews/", "exists", [], None),
    ("goal-close", "Goal (closes)", "game-goal-metrics", "design/goal.md",
     "locked", ["goal"], None),
    ("release", "Release", "game-release", "docs/RELEASES.md", "exists",
     ["releases"], None),
]

# Order in which the next skill is chosen (stage-map §2 lock points, §4 order).
CRITICAL_PATH = [
    ("scaffold", "the project is not scaffolded yet"),
    ("concept", "the Core Lock (GATE-LOCK) is not recorded; no paid art and no "
                "build before it"),
    ("goal", "the creator's purpose and success metric are not written "
             "(opens in the first Q&A)"),
    ("story", "the story frame is not locked (checkpoint: story frame; an n/a "
              "row for games without a story)"),
    ("style-frames", "no style frames approved at real game size (GATE-STYLE)"),
    ("art-bible", "the art-bible text is not locked (checkpoint: art bible)"),
    ("engine", "engine and architecture contract are not locked (checkpoint: "
               "engine); mass asset production waits for them"),
    ("asset-plan", "the asset plan (method per asset class) is not locked "
                   "(checkpoint: asset plan)"),
    ("characters", "no character documents yet (slice cast first)"),
    ("locations", "no location documents yet (slice locations first)"),
    ("items", "no item documents yet (slice items first)"),
    ("ui-spec", "no UI spec: screens, viewport matrix and text budgets"),
    ("audio-plan", "no audio plan yet"),
    ("build-brief", "no build brief for the building agents"),
    ("slice", "the user has not played a vertical slice (GATE-SLICE)"),
    ("testing", "no test or playtest reports in reviews/"),
    ("script", "the living script (design/script/) is empty"),
    ("perf", "no performance report in reviews/"),
    ("goal-close", "goal instrumentation is not closed (checkpoint: goal; lock "
                   "design/goal.md before release)"),
    ("release", "no release record yet (docs/RELEASES.md)"),
]

REVIEW_FILTERS = {
    "testing": re.compile(r"(playtest|test|balance|qa|walk|smoke)", re.I),
    "perf": re.compile(r"(perf|performance|loading|memory|frame)", re.I),
}

CODE_MARKERS = ["package.json", "index.html", "src", "project.godot", "Assets",
                "game.project"]

LOCK_STATES = ("open", "pending", "locked", "re-locked", "n/a", "stale")
NOT_LOCKED = ("open", "pending")
# The Gate cell (shared with game-journal/scripts/journal_check.py; keep identical).
GATE_RE = re.compile(r"^(GATE-(LOCK|SPEND|STYLE|SLICE|SCOPE|WAVE|BASELINE|DEPLOY|OUTWARD)"
                     r"|checkpoint: [a-z0-9][a-z0-9 ._-]*)$")
# Checkpoint names (gates.md section 2) -> stage keys, used when the artifact
# cell matches no stage path.
CHECKPOINT_STAGES = {
    "story frame": ["story"], "goal": ["goal", "goal-close"],
    "art bible": ["art-bible"], "asset plan": ["asset-plan"],
    "engine": ["engine"], "audio plan": ["audio-plan"], "ui spec": ["ui-spec"],
    "build brief": ["build-brief"], "roster": ["characters"],
    "items index": ["items"],
}
TEXT_LED = re.compile(r"(narrative|visual novel|interactive fiction|text adventure"
                      r"|нарратив|новелл)", re.I)
HEADER_FIX = "fix docs/STATUS.md headers (they must stay in English)"


# ----------------------------------------------------------------- parsing
def split_row(line: str):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in line.split("|")]


def is_sep(cells):
    return bool(cells) and all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) or c == ""
                               for c in cells) and any("-" in c for c in cells)


def clean(cell: str) -> str:
    # backticks and bold never belong to a path; "_" and "*" only at the ends
    # (italics), so pose_1.png and pose-*.png stay intact
    return re.sub(r"\*\*|`", "", cell).strip().strip("_*").strip()


def now_section(text: str):
    """Lines of the "## Now" section, or None when the header is missing."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    lines = text.splitlines()
    out, inside, found = [], False, False
    for ln in lines:
        if re.match(r"^##\s+Now\b", ln, re.I):
            inside = found = True
            continue
        if inside and re.match(r"^##\s+\S", ln) and not ln.startswith("###"):
            break
        if inside:
            out.append(ln)
    return out if found else None


def is_placeholder(text: str) -> bool:
    """Template rows and items such as `<v1>` or `<one concrete step>`."""
    t = clean(text)
    return t.startswith("<") or t.lower() in ("none", "(none)", "-", "n/a yet")


def path_from(text: str) -> str:
    m = re.search(r"`([^`]+)`", text)
    if m:
        return m.group(1).strip()
    for tok in re.split(r"[\s,;—–]+", clean(text)):
        if "/" in tok or tok.endswith(".md") or tok.endswith(".json"):
            return tok.strip(".:()")
    return clean(text).split(" ")[0] if clean(text) else ""


def parse_now(lines):
    res = {"stage": "", "next_step": "", "waiting": [], "locks": [], "stale": [],
           "open": [], "errors": []}
    context = ""           # last heading / bold label
    i = 0
    waiting_mode = False
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        h = re.match(r"^#{3,6}\s+(.*)", s)
        label = re.match(r"^[-*]?\s*\*\*([^*]+?):?\*\*:?\s*(.*)$", s)
        if h:
            context = h.group(1).lower()
            waiting_mode = "waiting" in context
            i += 1
            continue
        if label:
            key = label.group(1).lower().rstrip(":")
            val = label.group(2).strip()
            context = key
            waiting_mode = "waiting" in key
            if is_placeholder(val):
                val = ""
            if key.startswith("stage"):
                res["stage"] = val
            elif key.startswith("next"):
                res["next_step"] = val
            elif waiting_mode and val and val.lower() not in ("(none)", "none", "-"):
                res["waiting"].append(val)
            i += 1
            continue
        if s.startswith("|"):
            block = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                block.append(split_row(lines[i]))
                i += 1
            if len(block) >= 2 and is_sep(block[1]):
                header = [clean(c).lower() for c in block[0]]
                rows = [r for r in block[2:] if any(clean(c) for c in r)]
                handle_table(res, header, rows, context)
            continue
        if re.match(r"^\s*([-*]|\d+[.)])\s+", ln):
            item = re.sub(r"^\s*([-*]|\d+[.)])\s+", "", ln).strip()
            if item and item.lower() not in ("(none)", "none"):
                if is_placeholder(item):
                    pass
                elif "stale" in context:
                    p = path_from(item)
                    if p:
                        res["stale"].append({"artifact": p, "note": clean(item)})
                elif waiting_mode:
                    res["waiting"].append(clean(item))
                elif context.startswith("next") and not res["next_step"]:
                    res["next_step"] = clean(item)
        elif s == "":
            pass
        else:
            waiting_mode = False
        i += 1
    return res


def handle_table(res, header, rows, context):
    def col(name_parts):
        for idx, h in enumerate(header):
            if any(n in h for n in name_parts):
                return idx
        return None

    a = col(["artifact", "file", "document"])
    g = col(["gate"])
    v = col(["version"])
    d = col(["decision"])
    st = col(["status", "state"])
    if a is None:
        return
    is_stale_table = "stale" in context or any("stale" in h for h in header)
    for r in rows:
        get = (lambda k: clean(r[k]) if k is not None and k < len(r) else "")
        art = get(a)
        if not art:
            continue
        artifact_path = path_from(r[a]) if a < len(r) else art
        status = get(st).lower()
        if is_placeholder(art) or any(is_placeholder(get(k)) and get(k).startswith("<")
                                      for k in (v, st, d) if k is not None):
            continue                      # template example row
        if is_stale_table or status == "stale":
            res["stale"].append({"artifact": artifact_path, "note": " | ".join(clean(c) for c in r)})
            continue
        if g is None and v is None:
            continue
        entry = {"artifact": art, "path": artifact_path, "version": get(v),
                 "gate": get(g), "decision": get(d), "state": status}
        if g is not None:
            gate_raw = r[g].strip().strip("`").strip() if g < len(r) else ""
            if not GATE_RE.match(gate_raw):
                hint = (" - write `checkpoint: <name>`"
                        if gate_raw.lower().strip("*_ ") == "checkpoint" else "")
                res.setdefault("errors", []).append(
                    f"Locks row '{art}': Gate '{gate_raw or '(empty)'}' is not a gate id "
                    f"or `checkpoint: <name>`{hint}")
        if st is not None and status not in LOCK_STATES:
            res.setdefault("errors", []).append(
                f"Locks row '{art}': State '{get(st) or '(empty)'}' is not one of "
                f"{', '.join(LOCK_STATES)}; treated as not locked")
            res.setdefault("open", []).append(entry)
            continue
        if status in NOT_LOCKED:
            res.setdefault("open", []).append(entry)   # listed, not locked
            continue
        if status == "n/a":
            entry["na"] = True
        res["locks"].append(entry)


# ----------------------------------------------------------------- matching
def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("`", "").strip().lower())


def matches(entry_text: str, path: str, aliases, gate_cell: str = "", lock_gate=None):
    t = norm(entry_text)
    p = path.rstrip("/").lower()
    if lock_gate and lock_gate.lower() in norm(gate_cell):
        return True
    if not t:
        return False
    if path.rstrip("/") in GENERIC_FOLDERS:      # game/, reviews/: aliases only
        return any(al in t for al in aliases)
    if p and (p in t or t in (p, p + "/")):
        return True
    if "/" in t:            # a path to something else (e.g. art/style-frames/characters)
        return False
    stem = Path(p).stem if not path.endswith("/") else Path(p).name
    words = re.split(r"[^a-z0-9-]+", t)
    if stem and stem in words:
        return True
    return any(al in t for al in aliases)


def checkpoint_name(gate_cell: str) -> str:
    m = re.match(r"^checkpoint:\s*(.+)$", gate_cell.strip())
    return m.group(1).strip().lower() if m else ""


def matches_any_stage(entry) -> bool:
    return any(matches(entry["artifact"], rel, aliases, entry["gate"], lg)
               for _k, _l, _s, rel, _e, aliases, lg in STAGES)


def concept_is_text_led(root: Path) -> bool:
    for ln in concept_text(root).splitlines():
        cells = split_row(ln) if ln.strip().startswith("|") else []
        if len(cells) < 2 or "{{" in cells[1]:
            continue
        label = clean(cells[0])
        if re.match(r"^genre(\s+[—–-].*)?$", label, re.I) and TEXT_LED.search(cells[1]):
            return True
    return False


def concept_text(root: Path) -> str:
    p = root / "design" / "concept.md"
    if not p.is_file():
        return ""
    return re.sub(r"<!--.*?-->", "", p.read_text(encoding="utf-8", errors="replace"),
                  flags=re.S)


def concept_gray_box_first(root: Path) -> bool:
    return bool(re.search(r"^\s*(?:[-*]\s+)?\**\s*Gray-box first\?\s*\**:?\s*yes\b",
                          concept_text(root), re.I | re.M))


def concept_is_3d(root: Path) -> bool:
    for ln in concept_text(root).splitlines():
        cells = split_row(ln) if ln.strip().startswith("|") else []
        if len(cells) >= 2 and clean(cells[0]).lower().replace(" ", "") == "2d/3d" \
                and re.match(r"^3d\b", clean(cells[1]), re.I):
            return True
    return False


def files_under(folder: Path):
    if not folder.is_dir():
        return []
    out = []
    for f in sorted(folder.rglob("*")):
        if f.is_file() and f.name not in IGNORED and not any(
                part.startswith(".") for part in f.relative_to(folder).parts):
            out.append(f)
    return out


def load_scaffold(root: Path):
    p = root / "docs" / ".scaffold.json"
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        return data.get("templates", {}) if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def template_state(root: Path, rel: str, templates) -> str:
    """'absent', 'untouched-template' or 'has-content' for one project file."""
    p = root / rel
    if not p.is_file():
        return "absent"
    data = p.read_bytes()
    tmpl = templates.get(rel)
    if not data.strip():
        return "untouched-template"
    if isinstance(tmpl, dict) and tmpl.get("sha256") == hashlib.sha256(data).hexdigest():
        return "untouched-template"
    return "has-content"


def artifact_presence(root: Path, key: str, rel: str, templates):
    """Return (exists: bool, note: str, files: list[str])."""
    if rel.endswith("/"):
        files = files_under(root / rel)
        if key in REVIEW_FILTERS:
            files = [f for f in files if REVIEW_FILTERS[key].search(f.name)]
        if key == "slice":
            # code may live at the repository root (Project map)
            if not files and any((root / m).exists() for m in CODE_MARKERS):
                return True, "code at repository root", ["."]
        names = [str(f.relative_to(root)) for f in files]
        if not files:
            return False, "no files", []
        return True, f"{len(files)} file(s)", names
    p = root / rel
    if not p.is_file():
        return False, "absent", []
    data = p.read_bytes()
    if not data.strip():
        return False, "empty file", [rel]
    tmpl = templates.get(rel)
    if key != "scaffold" and isinstance(tmpl, dict) and \
            tmpl.get("sha256") == hashlib.sha256(data).hexdigest():
        return False, "untouched template", [rel]
    if rel.endswith(".jsonl"):
        n = sum(1 for ln in data.decode("utf-8", "replace").splitlines() if ln.strip())
        return True, f"{n} line(s)", [rel]
    return True, "", [rel]


# ----------------------------------------------------------------- main
def build_report(root: Path):
    status_md = root / "docs" / "STATUS.md"
    code = [m for m in CODE_MARKERS if (root / m).exists()]
    if status_md.is_file():
        kind = "studio"
    elif code or (root / "design").is_dir():
        kind = "unscaffolded"
    else:
        kind = "none"

    now = {"stage": "", "next_step": "", "waiting": [], "locks": [], "stale": [],
           "open": [], "errors": []}
    header_errors = []
    if status_md.is_file():
        text = status_md.read_text(encoding="utf-8", errors="replace")
        section = now_section(text)
        if section is None:
            header_errors.append("docs/STATUS.md has no `## Now` header (headers stay in "
                                 "English; a translation may follow after ' — ')")
            section = []
        elif not any(re.match(r"^###\s+Locks\b", ln.strip(), re.I) for ln in section):
            header_errors.append("docs/STATUS.md `## Now` has no `### Locks` header "
                                 "(headers stay in English; a translation may follow "
                                 "after ' — ')")
        now = parse_now(section)
    templates = load_scaffold(root)
    for l in now["locks"]:
        l["by_path"] = matches_any_stage(l)

    rows = {}
    for key, label, skill, rel, expected, aliases, lock_gate in STAGES:
        exists, note, files = artifact_presence(root, key, rel, templates)
        locked_rows = [l for l in now["locks"]
                       if matches(l["artifact"], rel, aliases, l["gate"], lock_gate)
                       or (not l["by_path"]
                           and key in CHECKPOINT_STAGES.get(checkpoint_name(l["gate"]), []))]
        if key in ("goal",):          # opening the goal only needs the file
            locked_rows_eff = []
        else:
            locked_rows_eff = locked_rows
        na = any(l.get("na") or l["gate"].lower() == "n/a" or l["version"].lower() == "n/a"
                 for l in locked_rows)
        stale_hits = []
        for s in now["stale"]:
            sp = s["artifact"].lower().rstrip("/")
            if rel.endswith("/"):
                hit = sp == rel.rstrip("/").lower() or sp.startswith(rel.lower())
                if key in REVIEW_FILTERS:
                    hit = hit and bool(REVIEW_FILTERS[key].search(sp))
            else:
                hit = sp == rel.lower() or matches(s["artifact"], rel, aliases)
            if hit:
                stale_hits.append(s["artifact"])
        if na:
            status = "n/a"
        elif stale_hits and (exists or key == "slice"):
            status = "stale"
        elif locked_rows_eff:
            status = "locked" if (exists or key in ("slice",)) else "missing"
            if not exists and key != "slice":
                note = "locked in STATUS but the file is missing or still the template"
        elif exists:
            status = "draft"
        else:
            status = "missing"
        if status == "locked":
            l0 = locked_rows_eff[0]
            note = " ".join(x for x in [l0["version"], l0["gate"], l0["decision"]] if x)
        if status == "stale":
            note = "stale: " + ", ".join(sorted(set(stale_hits)))
        if status == "n/a":
            note = "not applicable (Locks row)"
        if key == "scaffold" and exists:
            note = "scaffolded"
        rows[key] = {"key": key, "stage": label, "skill": skill, "artifact": rel,
                     "expected": expected, "status": status, "note": note,
                     "files": files[:20]}

    # next skill
    nxt, reason = None, ""
    stale_rows = [r for k, r in rows.items() if r["status"] == "stale"]
    if kind == "none":
        nxt, reason = "game-studio", "no project yet: kickoff, then init_project.py"
    elif header_errors:
        nxt, reason = "game-journal", HEADER_FIX
    elif kind == "unscaffolded":
        nxt, reason = "game-studio", ("game files found but no docs/STATUS.md: scaffold "
                                      "with init_project.py (never overwrites) and map "
                                      "the layout in STATUS > Project map")
    elif stale_rows:
        order = [k for k, _ in CRITICAL_PATH]
        stale_rows.sort(key=lambda r: order.index(r["key"]) if r["key"] in order else 99)
        r = stale_rows[0]
        nxt, reason = r["skill"], (f"{r['note']} - redo it or get the user's ok to keep "
                                  "it, then remove it from STATUS > Stale")
    else:
        for key, why in CRITICAL_PATH:
            r = rows[key]
            if r["status"] == "n/a":
                continue
            done = (r["status"] == "locked") if r["expected"] == "locked" else \
                (r["status"] in ("draft", "locked"))
            if not done:
                nxt = r["skill"]
                reason = why + (" (draft exists; lock it with the user)"
                                if r["status"] == "draft" and r["expected"] == "locked" else "")
                if r["note"].startswith("locked in STATUS but"):
                    reason = (f"{r['artifact']} is locked in STATUS but missing or still "
                              "the scaffold template - fill it")
                break
        if nxt is None:
            nxt, reason = "game-release", "every stage is done; next release cycle or post-launch review"

    hints = []
    if kind == "studio" and concept_is_text_led(root):
        hints.append("Text-led game: run game-writing (style note and first chapter) "
                     "before art production (stage-map §4)")
    if kind == "studio" and rows["engine"]["status"] not in ("locked", "n/a"):
        if concept_gray_box_first(root):
            hints.append("Gray-box first (concept §12): run game-engine (pilot) and "
                         "game-build's gray-box before paid style work; mood concept art "
                         "stays allowed, labeled \"not locked\" (stage-map §4)")
        if concept_is_3d(root):
            hints.append("3D game: run game-engine straight after the Core Lock, before "
                         "style frames (stage-map §4)")
    for l in now["locks"]:
        l.pop("by_path", None)
        l.pop("na", None)
    return {"root": str(root), "project": kind, "stage_line": now["stage"],
            "next_step_line": now["next_step"], "waiting_on_user": now["waiting"],
            "locks": now["locks"], "open_locks": now["open"], "stale": now["stale"],
            "errors": header_errors + now.get("errors", []),
            "header_errors": header_errors, "hints": hints,
            "stages": [rows[k] for k, *_ in STAGES],
            "next": {"skill": nxt, "reason": reason}}


def print_text(rep):
    kinds = {"studio": "web-game-studio project",
             "unscaffolded": "existing files, not scaffolded",
             "none": "no game project here yet"}
    print(f"Project: {rep['root']}  ({kinds[rep['project']]})")
    if rep["stage_line"]:
        print(f"STATUS says stage: {rep['stage_line']}")
    w = [("Stage", 20), ("Skill", 22), ("Artifact", 28), ("Status", 8)]
    print()
    print("  ".join(n.ljust(k) for n, k in w) + "  Note")
    print("  ".join("-" * k for _, k in w) + "  ----")
    for r in rep["stages"]:
        print("  ".join([r["stage"][:20].ljust(20), r["skill"][:22].ljust(22),
                         r["artifact"][:28].ljust(28), r["status"].ljust(8)])
              + "  " + r["note"])
    print()
    print("Locks (STATUS > Now):")
    if rep["locks"]:
        for l in rep["locks"]:
            print(f"  - {l['artifact']} | {l['version'] or '-'} | {l['gate'] or '-'} | "
                  f"{l['decision'] or '-'}")
    else:
        print("  (none recorded)")
    if rep.get("open_locks"):
        print("Listed but not locked yet (State open, pending or invalid):")
        for l in rep["open_locks"]:
            print(f"  - {l['artifact']} | {l['version'] or '-'} | {l['gate'] or '-'} | "
                  f"{l['state']}")
    if rep.get("header_errors"):
        print("Errors in STATUS headers:")
        for e in rep["header_errors"]:
            print(f"  - {e}")
    lock_errors = [e for e in rep.get("errors", []) if e not in rep.get("header_errors", [])]
    if lock_errors:
        print("Errors in STATUS > Locks (fix the Gate or State column):")
        for e in lock_errors:
            print(f"  - {e}")
    print("Stale:")
    if rep["stale"]:
        for s in rep["stale"]:
            print(f"  - {s['artifact']}  ({s['note']})")
    else:
        print("  (none)")
    print("Waiting on the user:")
    if rep["waiting_on_user"]:
        for i, item in enumerate(rep["waiting_on_user"], 1):
            print(f"  {i}. {item}")
    else:
        print("  (none listed)")
    if rep["next_step_line"]:
        print(f"STATUS next step: {rep['next_step_line']}")
    if rep["next"]["reason"] == HEADER_FIX:
        print(f"\nNext skill: {HEADER_FIX}")
        print("  (game-journal owns the format: restore `## Now` and `### Locks` in English, "
              "keep the text under them in the user's language)")
    else:
        print(f"\nNext skill: {rep['next']['skill']} - {rep['next']['reason']}")
    for h in rep.get("hints", []):
        print(f"  {h}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Report stage, artifact status and the "
                                 "next skill for a web-game project (read-only).")
    ap.add_argument("--root", default=".", help="project folder (default: .)")
    ap.add_argument("--json", action="store_true", help="print JSON instead of a table")
    ap.add_argument("--file", metavar="PATH",
                    help="print untouched-template / has-content / absent for one "
                         "project file (path relative to --root)")
    args = ap.parse_args(argv)
    root = Path(args.root).expanduser().resolve()
    if not root.is_dir():
        print(f"error: {root} is not a folder", file=sys.stderr)
        return 1
    if args.file:
        rel = args.file[2:] if args.file.startswith("./") else args.file
        state = template_state(root, rel, load_scaffold(root))
        if args.json:
            print(json.dumps({"file": rel, "state": state}))
        else:
            print(state)
        return 0
    rep = build_report(root)
    if args.json:
        print(json.dumps(rep, indent=2, ensure_ascii=False))
    else:
        print_text(rep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
