#!/usr/bin/env python3
"""item_check.py - check the item design files before anyone spends credits on them.

Purpose
    The game-items skill keeps its design in markdown tables. This script reads them and
    reports the mistakes that cost the most later:
      index     the item list (design/items/index.md): every item has a function, a type,
                who uses it, upgrade levels, UI slots and a render method; ids are unique;
                the metaphor rule is written; tiered items have an upgrade row.
      counters  the counter matrix and unlock schedule (combat games): every enemy and boss
                has at least --min counters available at its first appearance, and every
                counter is introduced no later than the enemy it answers.
      slots     the UI slot inventory (design/items/ui-slots.md): every slot that shows item,
                tower, reward or character art has a size class, a source (concept / code /
                missing / placeholder), a screenshot, and a decision where one is needed;
                code stand-ins where an approved concept exists are flagged.
      words     prompt and canon files: real-weapon and gore words that trip content filters
                and pull real-gun looks, each with a shape-based replacement.

Usage
    item_check.py index    [design/items/index.md] [--root .] [--json]
    item_check.py counters [design/items/index.md] [--root .] [--min 2] [--json]
    item_check.py slots    [design/items/ui-slots.md] [--root .] [--card 64] [--hud 24] [--json]
    item_check.py words    FILE [FILE ...] [--root .] [--all] [--json]

    --root DIR  game project root (default: current directory). Relative file paths resolve
                from it; the file argument defaults to the path shown in brackets. index
                also checks that every approved item has design/items/<id>.md and that every
                item file has a row.
                           (.md files with ```canon or ```prompt blocks: only those blocks are
                           scanned, so a rule like "no gun shapes" in prose is not flagged)

Table format (headings are matched by their start, case-insensitive; the first table
under the heading is read; the header row names the columns):
    ## Metaphor rule             free text (placeholders in <angle brackets> count as empty)
    ## Items                     | id | name | type | function | used by | levels | ui slots | render method | status |
    ## Upgrade levels            | id | level | what changes visibly | what changes in play | cost |
    ## Counter matrix            | enemy | first appears | <counter 1> | <counter 2> | ...
                                 a cell counts as a counter unless it is empty, -, —, no, n, 0, x, ✗ or ×
    ## Unlock schedule           | counter | unlocked at | answers | ...
    ## Slots                     | slot | screen | rendered px | size class | current source |
                                 | concept exists | target source | crop rule | screenshot | decision |
    Levels such as "night 4" or "level 4" are read as the first integer in the cell.

Outputs
    A report on stdout: ERROR / WARN / OK lines and a summary; --json prints the same as JSON.

Dependencies
    Python 3.9+, standard library only. No network.

Exit codes
    0 no errors (warnings allowed); 1 errors found (or, for words, a hard weapon word found);
    2 usage error, missing file or missing required section.
"""

import argparse
import json
import os
import re
import sys

PLACEHOLDER_RE = re.compile(r"<[^>]*>")
EMPTY_MARKS = {"", "tbd", "?", "…", "..."}
NEGATIVE_CELLS = {"", "-", "—", "–", "no", "n", "0", "x", "✗", "×", "none"}
ITEM_TYPES = {
    "held", "tower", "placeable", "fortification", "projectile", "pickup", "reward", "collectible",
    "currency", "consumable", "upgrade", "cosmetic", "key-item", "key item", "icon-family", "icon family",
    "ability", "trap", "power-up", "power up", "equipment", "objective",
}
SOURCES = {"concept", "code", "missing", "placeholder"}
YES = {"yes", "y", "true", "1", "approved", "✓", "✔"}

HARD_WORDS = {
    "gun": "a hand-held light projector / signal lamp / gadget (name it by what it does)",
    "guns": "gadgets, projectors (describe each by shape)",
    "rifle": "a long two-handed projector held at the shoulder",
    "pistol": "a small one-handed gadget",
    "pistol grip": "a handle that angles down and back under the body, like the handle of a power drill",
    "revolver": "a small gadget with a round rotating cell",
    "shotgun": "a short two-handed projector that sends a wide spray of light",
    "sniper": "a long, slim, precise projector with a small sighting lens",
    "blaster": "an energy projector / light caster",
    "muzzle": "the emitter at the end of a short neck",
    "trigger": "a small press switch under the index finger",
    "foregrip": "a second handle under the front of the body",
    "ammo": "charges, light pulses, parcels",
    "ammunition": "charges, light pulses, parcels",
    "bullet": "a pulse of light / a bolt of energy (drawn by the game)",
    "bullets": "pulses of light (drawn by the game)",
    "grenade": "a glowing capsule",
    "missile": "a capsule with a light trail (drawn by the game)",
    "weapon": "the item / the gadget / the device",
    "weapons": "the items / the gadgets",
    "firearm": "the gadget",
    "sword": "a long flat emitter fin / a light staff",
    "blade": "a long flat fin / paddle",
    "knife": "a short flat tool",
    "dagger": "a short flat tool",
    "blood": "sparks, mist, confetti (pick the game's defeat effect)",
    "bloody": "sparks, mist, confetti",
    "gore": "a stylized defeat effect",
    "kill": "defeat, dispel, send home",
    "kills": "defeats, dispels",
    "shoot": "cast, emit, launch",
    "shoots": "casts, emits, launches",
    "shooting": "casting, emitting",
}
SOFT_WORDS = {
    "barrel": "fine for a prop (an oil barrel); on a held item say 'a short neck ending in the emitter'",
    "stock": "on a held item say 'a short padded rest that sits against the shoulder'",
    "scope": "say 'a small sighting lens'",
    "magazine": "say 'a charge cell clipped under the body'",
    "cannon": "say 'a heavy projector on a plinth' unless the setting truly has ship cannons",
    "rocket": "say 'a capsule with a light trail'",
    "fire": "fine for flames; for an attack say 'casts', 'emits', 'sends'",
    "fires": "say 'casts', 'emits', 'sends'",
}


class UsageError(Exception):
    pass


def read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError as exc:
        raise UsageError("cannot read %s: %s" % (path, exc))


def norm(cell):
    return re.sub(r"[`*_]", "", cell).strip()


def is_empty(cell):
    c = norm(cell)
    c = PLACEHOLDER_RE.sub("", c).strip()
    return c.lower() in EMPTY_MARKS


def section(text, name):
    """Return the body under the heading named `name`, or None.

    An exact heading match wins; otherwise the first level-2+ heading that starts with
    `name` (so "## Items" is found even when the title is "# Items - <game>").
    """
    lines = text.splitlines()
    heads = []
    for i, line in enumerate(lines):
        m = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", line)
        if m:
            heads.append((i, len(m.group(1)), norm(m.group(2)).lower()))
    want = name.lower()
    pick = next((h for h in heads if h[2] == want), None)
    if pick is None:
        pick = next((h for h in heads if h[1] >= 2 and h[2].startswith(want)), None)
    if pick is None:
        return None
    i, level, _ = pick
    body = []
    for nxt in lines[i + 1:]:
        m2 = re.match(r"^(#{1,6})\s+", nxt)
        if m2 and len(m2.group(1)) <= level:
            break
        body.append(nxt)
    return "\n".join(body)


def split_row(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in re.split(r"(?<!\\)\|", line)]


def first_table(body):
    """Return (header list, rows as dicts) of the first markdown table in body."""
    if body is None:
        return None, []
    lines = body.splitlines()
    for i, line in enumerate(lines):
        if line.strip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|?\s*:?-{2,}", lines[i + 1]):
            header = [norm(h).lower() for h in split_row(line)]
            rows = []
            for row_line in lines[i + 2:]:
                if not row_line.strip().startswith("|"):
                    break
                cells = split_row(row_line)
                cells += [""] * (len(header) - len(cells))
                rows.append({header[k]: cells[k] for k in range(len(header))})
            return header, rows
    return None, []


def first_int(cell):
    m = re.search(r"\d+", norm(cell))
    return int(m.group(0)) if m else None


def all_ints(cell):
    return [int(x) for x in re.findall(r"\d+", norm(cell))]


class Report:
    def __init__(self, name):
        self.name = name
        self.items = []

    def add(self, level, msg):
        self.items.append({"level": level, "msg": msg})

    def errors(self):
        return sum(1 for i in self.items if i["level"] == "ERROR")

    def emit(self, as_json, summary):
        if as_json:
            print(json.dumps({"check": self.name, "findings": self.items, "summary": summary}, indent=2,
                             ensure_ascii=False))
        else:
            for i in self.items:
                print("%-5s %s" % (i["level"], i["msg"]))
            print("summary: %s" % ", ".join("%s=%s" % (k, v) for k, v in summary.items()))
        return 1 if self.errors() else 0


def need(header, cols, where):
    missing = [c for c in cols if c not in (header or [])]
    if header is None:
        raise UsageError("no table found under '## %s'" % where)
    if missing:
        raise UsageError("table '## %s' lacks columns: %s (has: %s)" % (where, ", ".join(missing), ", ".join(header)))


def cmd_index(args):
    text = read(args.file)
    rep = Report("index")
    meta = section(text, "Metaphor rule")
    if meta is not None:  # blockquote lines are notes, not the rule
        meta = "\n".join(l for l in meta.splitlines() if not l.lstrip().startswith(">"))
    if meta is None or is_empty(PLACEHOLDER_RE.sub("", meta).replace(">", "").strip()):
        rep.add("WARN", "metaphor rule is empty: write one sentence per side (what the player's things are, what they are never)")
    header, rows = first_table(section(text, "Items"))
    cols = ["id", "name", "type", "function", "used by", "levels", "ui slots", "render method", "status"]
    need(header, cols, "Items")
    ids = {}
    for n, r in enumerate(rows, 1):
        rid = norm(r["id"])
        label = rid or "row %d" % n
        if is_empty(rid):
            rep.add("ERROR", "row %d: no id" % n)
            continue
        if not re.match(r"^[a-z0-9][a-z0-9-]*$", rid):
            rep.add("ERROR", "%s: id must be lowercase letters, digits and hyphens" % rid)
        if rid in ids:
            rep.add("ERROR", "%s: duplicate id (rows %d and %d)" % (rid, ids[rid], n))
        ids[rid] = n
        for c in ["name", "type", "function", "used by", "ui slots", "render method"]:
            if is_empty(r[c]):
                rep.add("ERROR", "%s: '%s' is empty" % (label, c))
        if is_empty(r["levels"]):
            rep.add("WARN", "%s: 'levels' is empty (write 1 or '—' when the item has no upgrades)" % label)
        if is_empty(r["status"]):
            rep.add("WARN", "%s: 'status' is empty" % label)
        t = norm(r["type"]).lower()
        if t and not is_empty(t):
            parts = [p.strip() for p in re.split(r"[/,]", t) if p.strip()]
            unknown = [p for p in parts if p not in ITEM_TYPES]
            if unknown:
                rep.add("WARN", "%s: unknown type '%s' (known: %s)" % (label, "/".join(unknown),
                                                                     ", ".join(sorted(ITEM_TYPES))))
        lv = first_int(r["levels"])
        if lv and lv > 1:
            up_header, up_rows = first_table(section(text, "Upgrade levels"))
            if up_header and "id" in up_header:
                have = [u for u in up_rows if norm(u.get("id", "")) == rid]
                if len(have) < lv:
                    rep.add("WARN", "%s: %d levels but %d rows in 'Upgrade levels' (each level needs a visible change)"
                            % (label, lv, len(have)))
            else:
                rep.add("WARN", "%s: %d levels but no 'Upgrade levels' table" % (label, lv))
        if args.root:
            item_file = os.path.join(args.root, "design", "items", rid + ".md")
            status = norm(r["status"]).lower()
            if ("approved" in status or "locked" in status or "canon" in status) and not os.path.isfile(item_file):
                rep.add("ERROR", "%s: status '%s' but %s does not exist" % (label, status, item_file))
    if args.root:
        folder = os.path.join(args.root, "design", "items")
        if os.path.isdir(folder):
            for f in sorted(os.listdir(folder)):
                if f.endswith(".md") and f not in ("index.md", "ui-slots.md") and f[:-3] not in ids:
                    rep.add("WARN", "design/items/%s has no row in the Items table" % f)
    if not rows:
        rep.add("ERROR", "the Items table has no rows")
    elif not rep.items:
        rep.add("OK", "%d items, every row complete" % len(rows))
    return rep.emit(args.json, {"items": len(rows), "errors": rep.errors()})


def cmd_counters(args):
    text = read(args.file)
    rep = Report("counters")
    header, rows = first_table(section(text, "Counter matrix"))
    need(header, ["enemy", "first appears"], "Counter matrix")
    counters = [h for h in header if h not in ("enemy", "first appears", "notes", "note")]
    if not counters:
        raise UsageError("the Counter matrix has no counter columns")
    u_header, u_rows = first_table(section(text, "Unlock schedule"))
    unlock = {}
    answers = {}
    if u_header is None:
        rep.add("WARN", "no 'Unlock schedule' table: every counter is assumed available from level 1")
    else:
        need(u_header, ["counter", "unlocked at"], "Unlock schedule")
        for r in u_rows:
            name = norm(r["counter"]).lower()
            at = first_int(r["unlocked at"])
            if at is None:
                rep.add("ERROR", "unlock schedule: '%s' has no level number in 'unlocked at'" % name)
                continue
            unlock[name] = at
            if "answers" in u_header and not is_empty(r.get("answers", "")):
                answers[name] = [a.strip().lower() for a in re.split(r"[,;/]", norm(r["answers"])) if a.strip()]
            if name not in counters:
                rep.add("WARN", "unlock schedule lists '%s', which is not a Counter matrix column" % name)
    for c in counters:
        if c not in unlock and u_header is not None:
            rep.add("WARN", "counter '%s' has no unlock row: assumed available from level 1" % c)
    enemies = {}
    for r in rows:
        name = norm(r["enemy"]).lower()
        if is_empty(name):
            continue
        first = first_int(r["first appears"])
        if first is None:
            rep.add("ERROR", "%s: no level number in 'first appears'" % name)
            continue
        enemies[name] = first
        ok = [c for c in counters if norm(r.get(c, "")).lower() not in NEGATIVE_CELLS
              and unlock.get(c, 1) <= first]
        later = [c for c in counters if norm(r.get(c, "")).lower() not in NEGATIVE_CELLS
                 and unlock.get(c, 1) > first]
        if len(ok) < args.min:
            rep.add("ERROR", "%s (first at %d): %d counter(s) available %s, need %d%s" % (
                name, first, len(ok), ok or "", args.min,
                ("; later: %s" % ", ".join("%s@%d" % (c, unlock[c]) for c in later)) if later else ""))
        else:
            rep.add("OK", "%s (first at %d): %d counters %s" % (name, first, len(ok), ", ".join(ok)))
    for c, targets in sorted(answers.items()):
        for t in targets:
            if t not in enemies:
                rep.add("WARN", "'%s' answers '%s', which is not in the Counter matrix" % (c, t))
            elif c in unlock and unlock[c] > enemies[t]:
                rep.add("WARN", "'%s' unlocks at %d but answers '%s', which first appears at %d: introduce them together"
                        % (c, unlock[c], t, enemies[t]))
    return rep.emit(args.json, {"enemies": len(enemies), "counters": len(counters), "errors": rep.errors()})


def size_class(px, card, hud):
    if px is None:
        return None
    if px >= card:
        return "card"
    if px <= hud:
        return "hud"
    return "mid"


def cmd_slots(args):
    text = read(args.file)
    rep = Report("slots")
    header, rows = first_table(section(text, "Slots"))
    cols = ["slot", "screen", "rendered px", "size class", "current source", "concept exists",
            "target source", "crop rule", "screenshot", "decision"]
    need(header, cols, "Slots")
    counts = {s: 0 for s in sorted(SOURCES)}
    for n, r in enumerate(rows, 1):
        label = "%s @ %s" % (norm(r["slot"]) or "row %d" % n, norm(r["screen"]) or "?")
        sizes = all_ints(r["rendered px"])
        px = min(sizes) if sizes else None
        cls = size_class(px, args.card, args.hud)
        declared = norm(r["size class"]).lower()
        decided = not is_empty(r["decision"])
        if px is None:
            rep.add("ERROR", "%s: no rendered size in px (measure it at the smallest viewport)" % label)
        elif declared and not is_empty(declared) and declared != cls:
            rep.add("WARN", "%s: %d px is class '%s', declared '%s'" % (label, px, cls, declared))
        cur = norm(r["current source"]).lower()
        if cur not in SOURCES:
            rep.add("ERROR", "%s: current source '%s' must be one of %s" % (label, cur, ", ".join(sorted(SOURCES))))
        else:
            counts[cur] += 1
        concept = norm(r["concept exists"]).lower() in YES
        target = norm(r["target source"]).lower()
        if cur in ("code", "placeholder") and concept and cls != "hud" and not decided:
            rep.add("ERROR", "%s: %s stand-in although an approved concept exists - recommend concept art and ask"
                    % (label, cur))
        if cur == "missing" and not decided:
            rep.add("ERROR", "%s: nothing is shown here yet - decide concept, code or cut" % label)
        if cls == "mid" and not decided:
            rep.add("ERROR", "%s: %d px is between HUD and card size - ask the user with a screenshot and a recommendation"
                    % (label, px))
        if target == "concept" and cls == "hud":
            rep.add("WARN", "%s: concept art at %d px usually turns into noise - code glyph recommended" % (label, px))
        if is_empty(r["screenshot"]):
            rep.add("WARN", "%s: no screenshot - every question about a slot needs a crop in context" % label)
        if re.search(r"avatar|portrait|round|face", label, re.I) and is_empty(r["crop rule"]):
            rep.add("WARN", "%s: avatar-like slot without a crop rule (crop per image from its opaque bounds)" % label)
    if not rows:
        rep.add("ERROR", "the Slots table has no rows")
    elif not rep.errors():
        rep.add("OK", "%d slots checked" % len(rows))
    summary = {"slots": len(rows)}
    summary.update(counts)
    summary["errors"] = rep.errors()
    return rep.emit(args.json, summary)


def word_re(w):
    return re.compile(r"(?<![A-Za-z-])" + re.escape(w).replace(r"\ ", r"\s+") + r"(?![A-Za-z-])", re.I)


def cmd_words(args):
    rep = Report("words")
    hard = soft = 0
    hard_res = sorted(HARD_WORDS.items(), key=lambda kv: -len(kv[0]))
    for path in args.files:
        text = read(path)
        lines = text.splitlines()
        scan = set(range(1, len(lines) + 1))
        if not args.all and path.endswith(".md"):
            inside, fence, picked = False, "", set()
            for ln, line in enumerate(lines, 1):
                m = re.match(r"^\s*(`{3,}|~{3,})\s*(\S*)", line)
                if m and not inside and m.group(2).lower() in ("canon", "prompt"):
                    inside, fence = True, m.group(1)
                    continue
                if inside and line.strip().startswith(fence) and not line.strip()[len(fence):].strip():
                    inside = False
                    continue
                if inside:
                    picked.add(ln)
            if picked:
                scan = picked
        for ln, line in enumerate(lines, 1):
            if ln not in scan:
                continue
            taken = []
            for w, repl in hard_res:
                for m in word_re(w).finditer(line):
                    if any(m.start() < e and s < m.end() for s, e in taken):
                        continue
                    taken.append((m.start(), m.end()))
                    hard += 1
                    rep.add("ERROR", "%s:%d '%s' -> %s" % (path, ln, m.group(0), repl))
            for w, why in SOFT_WORDS.items():
                for m in word_re(w).finditer(line):
                    if any(m.start() < e and s < m.end() for s, e in taken):
                        continue
                    soft += 1
                    rep.add("WARN", "%s:%d '%s': %s" % (path, ln, m.group(0), why))
    if not rep.items:
        rep.add("OK", "no weapon or gore words in %d file(s)" % len(args.files))
    return rep.emit(args.json, {"files": len(args.files), "hard": hard, "soft": soft})


def main(argv=None):
    p = argparse.ArgumentParser(description="Check item design tables and prompt vocabulary.")
    sub = p.add_subparsers(dest="cmd")
    a = sub.add_parser("index", help="check the Items table of design/items/index.md")
    a.add_argument("file", nargs="?", default="design/items/index.md")
    a.add_argument("--json", action="store_true")
    b = sub.add_parser("counters", help="check the Counter matrix and Unlock schedule")
    b.add_argument("file", nargs="?", default="design/items/index.md")
    b.add_argument("--min", type=int, default=2, help="counters needed at first appearance (2)")
    b.add_argument("--json", action="store_true")
    c = sub.add_parser("slots", help="check the UI slot inventory")
    c.add_argument("file", nargs="?", default="design/items/ui-slots.md")
    c.add_argument("--card", type=int, default=64, help="card size class from this many px (64)")
    c.add_argument("--hud", type=int, default=24, help="HUD size class up to this many px (24)")
    c.add_argument("--json", action="store_true")
    d = sub.add_parser("words", help="find real-weapon and gore words in prompts and canon files")
    d.add_argument("files", nargs="+")
    d.add_argument("--all", action="store_true",
                   help="scan whole .md files (default: only ```canon and ```prompt blocks when a file has them)")
    d.add_argument("--json", action="store_true")
    for sp in (a, b, c, d):
        sp.add_argument("--root", default=".", help="game project root (default: current directory)")
    args = p.parse_args(argv)
    if args.cmd:
        rooted = lambda q: q if os.path.isabs(q) else os.path.join(args.root, q)
        if args.cmd == "words":
            args.files = [rooted(f) for f in args.files]
        else:
            args.file = rooted(args.file)
    try:
        if args.cmd == "index":
            return cmd_index(args)
        if args.cmd == "counters":
            return cmd_counters(args)
        if args.cmd == "slots":
            return cmd_slots(args)
        if args.cmd == "words":
            return cmd_words(args)
    except UsageError as exc:
        sys.stderr.write("item_check: %s\n" % exc)
        return 2
    p.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
