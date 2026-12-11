#!/usr/bin/env python3
"""strings_check.py — mechanical checks, exports and dead-text scan for the game's strings.

Purpose:  The strings file design/script/strings.csv is the source of truth for every
          player-visible line. This script checks it against design/script/text-rules.json
          and docs/GLOSSARY.md before anything goes into code:
            - fit: each line, with every placeholder at its longest value, word-wrapped
              into its container at the smallest viewport (chars per line x max lines);
              long dialogue lines get a proposed split at sentence boundaries;
            - glyphs: every character exists in the game font (cmap via fontTools when
              a font file is given, else the allowed-character list);
            - letter case: labels stored in sentence case (case is applied by one switch);
            - glossary: banned synonyms, old terms after a rename, input verbs ("tap" in
              source, never "click"), leading "The" in names, US/UK spelling mix;
            - placeholders: unknown {names}, stray braces, [bracket] or TODO markers;
            - schema: unique ids, known containers, states, empty text, the text-rules
              "language" (BCP 47 tag copied from design/concept.md; empty is an error);
            - branching (only when a row has choice_id or next): every next exists or is
              "end", >= 2 options per choice point, every flag read in a condition is
              set by some row, no dead ends.
          Subcommands also export text for review (or the branch graph as JSON) and find
          strings no code references.

Usage:    python3 strings_check.py [--root .] check  --strings design/script/strings.csv \
              --rules design/script/text-rules.json [--glossary docs/GLOSSARY.md] \
              [--json out.json] [--strict]
          python3 strings_check.py export --strings ... --format checker|play-order|graph \
              [--rules ...] [--kinds dialogue,narration] [--screens c0,c1] [--speakers] [--out FILE]
          python3 strings_check.py usage  --strings ... --code game/src [--ext .ts,.js,.json,.html]
          --root DIR (before the command): project root; relative paths resolve from it

Inputs:   strings.csv columns: id, order, screen, context, speaker, container, max_chars,
          author, state, text (id and text required); branching games add, after text,
          choice_id, next, condition, sets_flag:
            choice_id  the choice point this row is an option of (options share it; >= 2)
            next       the id of the row that follows, or "end"; required on option rows;
                       empty on an ordinary row = the next row by order in the same screen
            condition  shown only if true: flag, !flag, joined by " & " (flags [a-z][a-z0-9_]*)
            sets_flag  ";"-separated name or name=value, set when the row is shown or chosen
          text-rules.json: see the skill's templates/text-rules.json.
Outputs:  Markdown report on stdout (verdict line first); JSON with --json.
Deps:     Python 3.9+ standard library; optional fontTools for reading font files
          (pip install fonttools brotli — brotli is needed for .woff2).
Exit:     0 PASS (warnings allowed); 1 errors found (or warnings with --strict);
          2 bad arguments or unreadable input.
"""
import argparse
import csv
import io
import json
import os
import re
import sys
import unicodedata
from collections import Counter, defaultdict

STATES = {"draft", "approved", "locked", "placeholder", "hidden"}
AUTHORS = {"user", "agent", "user-edited", "imported"}
PH_RE = re.compile(r"\{([A-Za-z_]\w*)\}")
WORD_RE = re.compile(r"[A-Za-zÀ-ɏ]+(?:['’][A-Za-z]+)*")
SENT_SPLIT = re.compile(r"(?<=[.!?…])[\"'”’)]*\s+(?=[\"'“‘(]*[A-Z0-9{])")
FLAG_RE = re.compile(r"[a-z][a-z0-9_]*$")
BRANCH_COLS = ("choice_id", "next", "condition", "sets_flag")
# Primary language subtags whose script is not covered by a Latin web font.
NON_LATIN = {"ru", "uk", "be", "bg", "sr", "mk", "kk", "ky", "mn", "el", "ka", "hy", "he", "yi",
             "ar", "fa", "ur", "hi", "mr", "ne", "bn", "ta", "te", "kn", "ml", "gu", "pa", "th",
             "lo", "km", "my", "zh", "ja", "ko", "am"}

UK_US = [
    ("colour", "color"), ("colours", "colors"), ("coloured", "colored"), ("favourite", "favorite"),
    ("favourites", "favorites"), ("centre", "center"), ("centres", "centers"), ("defence", "defense"),
    ("defences", "defenses"), ("armour", "armor"), ("armoured", "armored"), ("honour", "honor"),
    ("harbour", "harbor"), ("harbours", "harbors"), ("neighbour", "neighbor"), ("neighbours", "neighbors"),
    ("grey", "gray"), ("travelled", "traveled"), ("travelling", "traveling"), ("cancelled", "canceled"),
    ("organise", "organize"), ("organised", "organized"), ("realise", "realize"), ("realised", "realized"),
    ("recognise", "recognize"), ("apologise", "apologize"), ("analyse", "analyze"), ("catalogue", "catalog"),
    ("metre", "meter"), ("metres", "meters"), ("behaviour", "behavior"), ("labour", "labor"),
    ("flavour", "flavor"), ("jewellery", "jewelry"), ("aluminium", "aluminum"), ("tyre", "tire"),
    ("programme", "program"), ("mould", "mold"), ("sceptical", "skeptical"), ("theatre", "theater"),
    ("levelled", "leveled"), ("fuelled", "fueled"), ("practise", "practice"), ("licence", "license"),
]

TYPO_PATTERNS = [
    (re.compile(r"  +"), "double space"),
    (re.compile(r"\s[,.!?;:]"), "space before punctuation"),
    (re.compile(r"(?<!\.)\.\.(?!\.)"), "double period"),
    (re.compile(r",,|!!!|\?\?"), "repeated punctuation"),
]


# ---------------------------------------------------------------- loading
def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def order_key(r):
    try:
        return (float(r.get("order") or 0), r.get("id") or "")
    except ValueError:
        return (0.0, r.get("id") or "")


def load_strings(path):
    with open(path, encoding="utf-8", newline="") as f:
        raw = f.read()
    lines = raw.splitlines(True)
    skipped = 0
    while lines and lines[0].lstrip().startswith("#"):  # leading comment lines (examples)
        lines.pop(0)
        skipped += 1
    reader = csv.DictReader(io.StringIO("".join(lines), newline=""))
    rows = list(reader)
    cols = reader.fieldnames or []
    if "id" not in cols or "text" not in cols:
        raise ValueError("%s: needs at least 'id' and 'text' columns (has: %s)" % (path, ", ".join(cols)))
    for i, r in enumerate(rows, 2 + skipped):
        r["_line"] = i
        for k in list(r):
            if isinstance(r[k], str):
                r[k] = r[k] if k == "text" else r[k].strip()
    return rows, cols


def parse_glossary(path):
    """Return (exact_forms, banned) from markdown tables. banned: list of (term, case_sensitive, exact)."""
    exact, banned = [], []
    if not path or not os.path.exists(path):
        return exact, banned
    with open(path, encoding="utf-8") as f:
        lines = re.sub(r"<!--.*?-->", "", f.read(), flags=re.S).splitlines()
    header = None
    for ln in lines:
        s = ln.strip()
        if not s.startswith("|"):
            header = None
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if header is None:
            low = [c.lower() for c in cells]
            if "term" in low or "exact form" in low:
                header = low
            continue
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue
        row = dict(zip(header, cells))
        form = row.get("exact form") or row.get("term") or ""
        form = re.sub(r"[`*]", "", form).strip()
        if not form or form.startswith("<"):
            continue
        exact.append(form)
        never = row.get("never write") or row.get("banned synonyms") or ""
        if not never or never.startswith("<"):
            continue
        quoted = re.findall(r"[\"“]([^\"”]+)[\"”]", never)
        if not quoted:
            quoted = [re.sub(r"\(.*?\)", "", x).strip() for x in re.split(r"[,;]", never)]
        for q in quoted:
            q = q.strip()
            if not q:
                continue
            case_sensitive = q.lower() in form.lower() and q != form
            banned.append((q, case_sensitive, form))
    return exact, banned


def font_cmap(paths):
    try:
        from fontTools.ttLib import TTFont  # type: ignore
    except ImportError:
        return None, "fontTools not installed (pip install fonttools brotli); used the allowed-character list instead"
    cps = set()
    for p in paths:
        try:
            font = TTFont(p, lazy=True)
            cps |= set(font.getBestCmap().keys())
        except Exception as e:  # noqa: BLE001 - report and fall back
            return None, "could not read font %s (%s); used the allowed-character list instead" % (p, e)
    return cps, None


# ---------------------------------------------------------------- helpers
def resolve(text, placeholders):
    def rep(m):
        ph = placeholders.get(m.group(1))
        if not ph:
            return m.group(0)
        sample = ph.get("sample")
        if not sample:
            sample = "W" * int(ph.get("max_len", 12))
        return sample
    return PH_RE.sub(rep, text)


def wrap_count(text, cpl):
    """Greedy word wrap; returns (lines, longest_word_over)."""
    lines, cur, over = 0, 0, False
    for para in text.split("\n"):
        lines += 1
        cur = 0
        for w in para.split():
            L = len(w)
            if L > cpl:
                over = True
            if cur == 0:
                cur = L
            elif cur + 1 + L <= cpl:
                cur += 1 + L
            else:
                lines += 1
                cur = L
    return lines, over


def fits(text, box):
    if box.get("chars_per_line") and box.get("max_lines"):
        n, over = wrap_count(text, int(box["chars_per_line"]))
        return n <= int(box["max_lines"]) and not over, n
    if box.get("max_chars"):
        return len(text) <= int(box["max_chars"]), 1
    return True, 1


def propose_split(text, box):
    """Pack sentences into parts that each fit the box; then commas/dashes. None if impossible."""
    sents = [s.strip() for s in SENT_SPLIT.split(text.strip()) if s.strip()]
    pieces = []
    for s in sents:
        if fits(s, box)[0]:
            pieces.append(s)
            continue
        sub = re.split(r"(?<=[,;—])\s+", s)
        if all(fits(x, box)[0] for x in sub):
            pieces.extend(sub)
        else:
            return None
    parts, cur = [], ""
    for pc in pieces:
        cand = (cur + " " + pc).strip() if cur else pc
        if fits(cand, box)[0]:
            cur = cand
        else:
            parts.append(cur)
            cur = pc
    if cur:
        parts.append(cur)
    return parts


def is_label_case_issue(text, proper):
    ws = WORD_RE.findall(text)
    if not ws:
        return None
    caps = [w for w in ws if len(w) >= 2 and w.isupper() and w not in proper]
    if len(caps) >= 2 or (len(ws) == 1 and caps):
        return "stored in CAPS — store sentence case; the case switch applies caps"
    if ws[0][0].islower() and ws[0] not in proper:
        return "starts lower case — labels are stored in sentence case"
    rest = [w for w in ws[1:] if w[0].isupper() and w not in proper and not w.isupper()]
    if len(ws) >= 3 and len(rest) >= 2:
        return "stored in Title Case — store sentence case; capitalize only names"
    return None


# ---------------------------------------------------------------- branching
def has_branching(rows):
    return any((r.get("choice_id") or r.get("next")) for r in rows)


def parse_condition(cond):
    """Flags read by a condition; None if the grammar is wrong."""
    flags = []
    for part in cond.split(" & "):
        name = part.strip()
        if name.startswith("!"):
            name = name[1:]
        if not FLAG_RE.match(name):
            return None
        flags.append(name)
    return flags


def parse_sets(cell):
    out = []
    for part in cell.split(";"):
        part = part.strip()
        if part:
            out.append(part.split("=", 1)[0].strip())
    return out


def build_graph(rows):
    """Branch graph over the screens that use choice_id/next. Returns a dict with nodes,
    edges, choice points, endings, problems (list of (row, kind, msg, is_error)), dead ends."""
    live = [r for r in rows if (r.get("state") or "") != "hidden"]
    by_id = {r.get("id"): r for r in live}
    hidden_ids = {r.get("id") for r in rows if (r.get("state") or "") == "hidden"}
    screens = {r.get("screen") or "" for r in live if any(r.get(c) for c in BRANCH_COLS)}
    screens |= {by_id[r["next"]].get("screen") or "" for r in live
                if r.get("next") and r["next"] in by_id}
    graph_rows = sorted([r for r in live if (r.get("screen") or "") in screens], key=order_key)
    succ = {}
    per_screen = defaultdict(list)
    for r in graph_rows:
        per_screen[r.get("screen") or ""].append(r)
    for lst in per_screen.values():
        for a, b in zip(lst, lst[1:]):
            succ[a.get("id")] = b.get("id")
    choices = defaultdict(list)
    for r in graph_rows:
        if r.get("choice_id"):
            choices[r["choice_id"]].append(r.get("id"))
    problems = []

    def expand(tid):
        t = by_id.get(tid)
        if t is not None and t.get("choice_id"):
            return [(o, "option") for o in choices[t["choice_id"]]]
        return [(tid, None)]

    edges, endings, set_flags, read_flags = [], [], set(), []
    for r in live:
        for name in parse_sets(r.get("sets_flag") or ""):
            if not FLAG_RE.match(name):
                problems.append((r, "branching", "flag name '%s' — use [a-z][a-z0-9_]*" % name, True))
            set_flags.add(name)
        cond = (r.get("condition") or "").strip()
        if cond:
            flags = parse_condition(cond)
            if flags is None:
                problems.append((r, "branching", "condition '%s' — use flag, !flag, joined by ' & '" % cond, True))
            else:
                read_flags.extend((f, r) for f in flags)
    for r in graph_rows:
        rid = r.get("id")
        nxt = (r.get("next") or "").strip()
        if r.get("choice_id") and not nxt:
            problems.append((r, "branching", "option row of choice '%s' has no next" % r["choice_id"], True))
        if nxt == "end":
            endings.append(rid)
            edges.append({"from": rid, "to": "end", "kind": "next", "condition": ""})
            continue
        if nxt:
            if nxt in hidden_ids:
                problems.append((r, "branching", "next '%s' is a hidden row" % nxt, True))
                continue
            if nxt not in by_id:
                problems.append((r, "branching", "next '%s' does not exist (use a row id or end)" % nxt, True))
                continue
            targets, kind = expand(nxt), "next"
        elif r.get("choice_id"):
            continue
        elif rid in succ:
            targets, kind = expand(succ[rid]), "order"
        else:
            continue
        for tid, k in targets:
            edges.append({"from": rid, "to": tid, "kind": k or kind,
                          "condition": (by_id[tid].get("condition") or "").strip()})
    for cid, opts in choices.items():
        if len(opts) < 2:
            problems.append((by_id[opts[0]], "branching", "choice point '%s' has %d option; needs at least 2" % (cid, len(opts)), True))
    for f, r in read_flags:
        if f not in set_flags:
            problems.append((r, "branching", "flag '%s' is read but no row sets it" % f, True))
    # reachability from the first row by order
    out_edges = defaultdict(list)
    for e in edges:
        out_edges[e["from"]].append(e["to"])
    start = graph_rows[0].get("id") if graph_rows else None
    seen, stack = set(), [start] if start else []
    while stack:
        n = stack.pop()
        if n in seen or n == "end":
            continue
        seen.add(n)
        stack.extend(out_edges.get(n, []))
    dead = []
    for r in graph_rows:
        rid = r.get("id")
        if rid in seen and not (r.get("next") or "").strip() and rid not in succ and not r.get("choice_id"):
            dead.append(rid)
            problems.append((r, "branching", "dead end: last row of screen '%s' with no next (add next or end)" % (r.get("screen") or "-"), True))
    unreachable = [r.get("id") for r in graph_rows if r.get("id") not in seen]
    nodes = [{"id": r.get("id"), "screen": r.get("screen", ""), "speaker": r.get("speaker", ""),
              "text": r.get("text", ""), "choice_id": r.get("choice_id", "") or "",
              "condition": (r.get("condition") or "").strip(),
              "sets_flag": parse_sets(r.get("sets_flag") or "")} for r in graph_rows]
    return {"start": start, "nodes": nodes, "edges": edges,
            "choice_points": {k: v for k, v in choices.items()}, "endings": endings,
            "flags_set": sorted(set_flags), "flags_read": sorted({f for f, _ in read_flags}),
            "dead_ends": dead, "unreachable": unreachable, "problems": problems}


# ---------------------------------------------------------------- check
def run_check(args):
    rows, cols = load_strings(args.strings)
    rules = load_json(args.rules) if args.rules else {}
    containers = rules.get("containers", {})
    placeholders = rules.get("placeholders", {})
    exact_forms, gl_banned = parse_glossary(args.glossary)
    proper = set(rules.get("proper_nouns", [])) | set(rules.get("acronyms", []))
    for f in exact_forms:
        for w in WORD_RE.findall(f):
            if w[0].isupper():
                proper.add(w)
    errors, warns, infos = [], [], []

    def E(r, kind, msg):
        errors.append({"id": r.get("id", "?"), "line": r.get("_line"), "check": kind, "msg": msg})

    def W(r, kind, msg):
        warns.append({"id": r.get("id", "?"), "line": r.get("_line"), "check": kind, "msg": msg})

    # glyph set
    gl = rules.get("glyphs", {})
    allowed = set()
    if gl.get("ascii", True):
        allowed |= {chr(c) for c in range(0x20, 0x7F)}
    allowed |= set(gl.get("allowed_extra", ""))
    allowed.add("\n")
    cmap_note = None
    if gl.get("font_files"):
        cps, cmap_note = font_cmap(gl["font_files"])
        if cps is not None:
            allowed = {chr(c) for c in cps} | {" ", "\n"}

    banned = [(t, cs, "glossary: use \"%s\"" % ex) for t, cs, ex in gl_banned]
    for b in rules.get("banned_terms", []):
        banned.append((b["term"], bool(b.get("case_sensitive")), "banned: use \"%s\"" % b.get("use", "?")))
    for o in rules.get("old_terms", []):
        banned.append((o["term"], bool(o.get("case_sensitive")), "renamed to \"%s\" (%s)" % (o.get("now", "?"), o.get("since", ""))))
    exceptions = rules.get("exceptions", {})
    verbs = rules.get("input_verbs", {})
    forbid_verbs = verbs.get("forbidden_in_source", [])
    spelling = (rules.get("spelling") or "").lower()
    pairs = UK_US if spelling == "us" else [(b, a) for a, b in UK_US] if spelling == "uk" else []
    case_rule = rules.get("case", {})
    case_kinds = set(case_rule.get("check_kinds", ["label"])) if case_rule.get("store_as", "sentence") == "sentence" else set()
    no_the_kinds = set(rules.get("no_leading_the_kinds", ["name"]))
    split_at = int(rules.get("split_at", 110))
    language = (rules.get("language") or "").strip()
    lang_primary = language.split("-")[0].lower()
    if args.rules and not language:
        errors.append({"id": "text-rules", "line": None, "check": "schema",
                       "msg": "language is empty — set language from design/concept.md (Game text language(s), primary tag)"})
    if pairs and language and lang_primary != "en":
        warns.append({"id": "text-rules", "line": None, "check": "spelling",
                      "msg": "spelling '%s' applies to English only; set it to null for %s" % (spelling, language)})
        pairs = []
    if lang_primary in NON_LATIN and not gl.get("font_files"):
        warns.append({"id": "text-rules", "line": None, "check": "glyphs",
                      "msg": "%s needs glyphs outside the Latin range: set glyphs.font_files to the game's font files so the glyph check reads the real font (needs fontTools: python3 -m pip install --user fonttools brotli)" % language})

    seen = Counter(r.get("id", "") for r in rows)
    for i, (k, v) in enumerate(seen.items()):
        if v > 1:
            errors.append({"id": k, "line": None, "check": "schema", "msg": "duplicate id x%d" % v})

    shown = 0
    spell_seen = defaultdict(set)
    for r in sorted(rows, key=order_key):
        rid, text = r.get("id", ""), r.get("text") or ""
        state = r.get("state") or "draft"
        author = r.get("author") or ""
        cid = r.get("container") or ""
        if not rid:
            E(r, "schema", "empty id")
        if state not in STATES:
            W(r, "schema", "unknown state '%s' (use %s)" % (state, ", ".join(sorted(STATES))))
        if author and author not in AUTHORS:
            W(r, "schema", "unknown author '%s' (use %s)" % (author, ", ".join(sorted(AUTHORS))))
        if state == "hidden":
            continue
        shown += 1
        if not text.strip():
            E(r, "schema", "empty text in a shown string")
            continue
        if text != text.strip():
            W(r, "typography", "leading or trailing whitespace")
        box = containers.get(cid)
        if containers and not box:
            E(r, "schema", "unknown container '%s'" % cid)
            box = {}
        box = dict(box or {})
        if r.get("max_chars"):
            try:
                box = {"max_chars": int(r["max_chars"]), "kind": box.get("kind"), "split": False}
            except ValueError:
                W(r, "schema", "max_chars is not a number")
        kind = box.get("kind", "")

        # placeholders
        for m in PH_RE.finditer(text):
            if placeholders and m.group(1) not in placeholders:
                E(r, "placeholder", "unknown placeholder {%s}" % m.group(1))
        stripped = PH_RE.sub("", text)
        if "{" in stripped or "}" in stripped:
            E(r, "placeholder", "stray or unresolved brace")
        if re.search(r"\[[^\]]{2,40}\]", text):
            W(r, "placeholder", "bracket placeholder like [name] — use a {placeholder} the game resolves")
        if re.search(r"\b(TODO|TBD|XXX|FIXME|PLACEHOLDER)\b", text):
            (E if state in ("approved", "locked") else W)(r, "placeholder", "marker text left in the line")
        if state == "placeholder":
            infos.append("%s: agent-written placeholder waiting for the user's approval" % rid)

        # fit
        resolved = resolve(text, placeholders)
        ok, n = fits(resolved, box) if box else (True, 1)
        if not ok:
            if box.get("split"):
                parts = propose_split(resolved, box)
                if parts is None:
                    E(r, "fit", "one sentence does not fit the %s box even alone — rephrase or allow a smaller font step" % cid)
                else:
                    W(r, "fit", "%d chars with longest placeholders → shows as %d parts: %s" % (
                        len(resolved), len(parts), " | ".join(parts)))
            else:
                lim = ("%s chars x %s lines" % (box.get("chars_per_line"), box.get("max_lines"))) \
                    if box.get("chars_per_line") else "%s chars" % box.get("max_chars")
                E(r, "fit", "needs %d lines / %d chars with longest placeholders; %s box holds %s" % (
                    n, len(resolved), cid or "this", lim))
        elif box.get("split") and len(resolved) > split_at:
            infos.append("%s: %d chars, over the split threshold %d — check the runtime split shows it in parts" % (
                rid, len(resolved), split_at))

        # glyphs
        bad = sorted(set(ch for ch in text if ch not in allowed))
        if bad:
            desc = ", ".join("%s U+%04X %s" % (ch if ch.strip() else "(space)", ord(ch), unicodedata.name(ch, "?")) for ch in bad)
            hint = " — normalize curly apostrophes to '" if any(ch in "’‘" for ch in bad) else ""
            E(r, "glyphs", "not in the font set: %s%s" % (desc, hint))

        # case
        if kind in case_kinds:
            issue = is_label_case_issue(text, proper)
            if issue:
                W(r, "case", issue)

        # leading The
        if kind in no_the_kinds and re.match(r"^The\s", text):
            W(r, "names", "name starts with 'The' — drop the article unless it is part of a place or unique boss name")

        # banned / old terms
        allow = set(x.lower() for x in exceptions.get(rid, []))
        for term, cs, why in banned:
            if term.lower() in allow:
                continue
            flags = 0 if cs else re.I
            if re.search(r"(?<![\w])" + re.escape(term) + r"(?![\w])", text, flags):
                E(r, "glossary", "\"%s\" — %s" % (term, why))
        for v in forbid_verbs:
            if re.search(r"\b" + re.escape(v) + r"\b", text, re.I):
                E(r, "input-verb", "\"%s\" in source — write \"%s\"; the pointer helper converts at render" % (
                    v, verbs.get("source_word", "tap")))

        # spelling
        for wrong, right in pairs:
            if re.search(r"\b" + wrong + r"\b", text, re.I):
                W(r, "spelling", "\"%s\" → \"%s\" (%s spelling)" % (wrong, right, spelling.upper()))
                spell_seen[right].add(rid)

        for rx, label in TYPO_PATTERNS:
            if rx.search(PH_RE.sub("x", text)):
                W(r, "typography", label)

    branch_line = None
    if has_branching(rows):
        g = build_graph(rows)
        for r, kind, msg, is_err in g["problems"]:
            (E if is_err else W)(r, kind, msg)
        branch_line = "Branching: %d choice points, %d endings, %d dead ends" % (
            len(g["choice_points"]), len(g["endings"]), len(g["dead_ends"]))
        if g["unreachable"]:
            infos.append("branching: %d row(s) in branching screens are not reachable from %s by order or next: %s" % (
                len(g["unreachable"]), g["start"], ", ".join(g["unreachable"][:8]) + (" …" if len(g["unreachable"]) > 8 else "")))

    errors.sort(key=lambda e: (e["check"], e["id"]))
    warns.sort(key=lambda e: (e["check"], e["id"]))
    verdict = "PASS" if not errors and not (args.strict and warns) else "FAIL"
    print("# Strings check — %s" % args.strings)
    print()
    print("Verdict: %s — %d errors, %d warnings (%d strings, %d shown, %d hidden)" % (
        verdict, len(errors), len(warns), len(rows), shown, len(rows) - shown))
    if branch_line:
        print(branch_line)
    if cmap_note:
        print()
        print("Note: " + cmap_note)
    for title, lst in (("Errors", errors), ("Warnings", warns)):
        if lst:
            print()
            print("## %s" % title)
            print()
            print("| id | csv line | check | finding |")
            print("|---|---|---|---|")
            for e in lst:
                print("| %s | %s | %s | %s |" % (e["id"], e["line"] or "-", e["check"], e["msg"].replace("|", "/")))
    if infos:
        print()
        print("## Notes")
        for x in infos:
            print("- " + x)
    print()
    print("Checked: schema and language, fit by word-wrap model at the container sizes in the rules, glyph set, "
          "label case, glossary and old terms, input verbs, placeholders, spelling variant, typography%s." % (
              ", branching graph" if branch_line else ""))
    print("Not checked: real rendering (run capture_lines.mjs at the smallest viewport), whether lines fire in play, "
          "meaning and voice (read in play order), structure (text_tells.py).")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"verdict": verdict, "errors": errors, "warnings": warns, "notes": infos,
                       "strings": len(rows), "shown": shown, "branching": branch_line},
                      f, ensure_ascii=False, indent=2)
    return 0 if verdict == "PASS" else 1


# ---------------------------------------------------------------- export
def run_export(args):
    rows, _ = load_strings(args.strings)
    if args.format == "graph":
        if not has_branching(rows):
            sys.stderr.write("error: no row has choice_id or next — nothing to graph\n")
            return 2
        g = build_graph(rows)
        g = {k: v for k, v in g.items() if k != "problems"}
        g["source"] = args.strings
        text = json.dumps(g, ensure_ascii=False, indent=2) + "\n"
        if args.out:
            if os.path.dirname(args.out):
                os.makedirs(os.path.dirname(args.out), exist_ok=True)
            with open(args.out, "w", encoding="utf-8") as f:
                f.write(text)
            print("wrote %s (%d nodes, %d edges, %d endings)" % (args.out, len(g["nodes"]), len(g["edges"]), len(g["endings"])))
        else:
            sys.stdout.write(text)
        return 0
    rules = load_json(args.rules) if args.rules else {}
    kinds = set(x for x in (args.kinds or "").split(",") if x)
    screens = set(x for x in (args.screens or "").split(",") if x)
    cont = rules.get("containers", {})
    sel = []
    for r in sorted(rows, key=order_key):
        if (r.get("state") or "") == "hidden" and not args.include_hidden:
            continue
        if kinds and cont.get(r.get("container", ""), {}).get("kind") not in kinds:
            continue
        if screens and r.get("screen") not in screens:
            continue
        sel.append(r)
    out = []
    if args.format == "checker":
        last = None
        for r in sel:
            scr = r.get("screen") or "-"
            if last is not None and scr != last:
                out.append("")
            last = scr
            t = (r.get("text") or "").strip()
            spk = r.get("speaker") or ""
            out.append(("%s: %s" % (spk, t)) if args.speakers and spk and spk != "-" else t)
    else:
        last = None
        for r in sel:
            scr = r.get("screen") or "-"
            if scr != last:
                out.append("")
                out.append("### %s" % scr)
                out.append("")
                out.append("| # | id | speaker | line | context | chars |")
                out.append("|---|---|---|---|---|---|")
                last = scr
            t = (r.get("text") or "").strip().replace("|", "/")
            out.append("| %s | %s | %s | %s | %s | %d |" % (
                r.get("order", ""), r.get("id", ""), r.get("speaker", "") or "-", t,
                (r.get("context") or "").replace("|", "/"), len(t)))
        out = out[1:] if out and out[0] == "" else out
    text = "\n".join(out) + "\n"
    if args.out:
        if os.path.dirname(args.out):
            os.makedirs(os.path.dirname(args.out), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text)
        print("wrote %s (%d lines)" % (args.out, len(sel)))
    else:
        sys.stdout.write(text)
    return 0


# ---------------------------------------------------------------- usage
GENERIC = {"text", "title", "label", "desc", "description", "name", "body", "line", "lines", "hint",
           "button", "msg", "message", "tip", "tooltip", "header", "subtitle", "caption", "value"}


def run_usage(args):
    rows, _ = load_strings(args.strings)
    exts = tuple(e if e.startswith(".") else "." + e for e in args.ext.split(","))
    corpus = []
    skip = set(x.strip() for x in (args.skip or "").split(",") if x.strip())
    for root in args.code:
        if os.path.isfile(root):
            files = [root]
        else:
            files = []
            for d, dirs, fs in os.walk(root):
                dirs[:] = [x for x in dirs if x not in ("node_modules", "dist", "build", ".git") and x not in skip]
                files += [os.path.join(d, f) for f in fs if f.endswith(exts)]
        for fp in files:
            if os.path.abspath(fp) in {os.path.abspath(p) for p in args.text_module or []}:
                continue
            try:
                with open(fp, encoding="utf-8", errors="replace") as f:
                    corpus.append((fp, f.read()))
            except OSError:
                pass
    res = {"referenced": [], "ambiguous": [], "unreferenced": []}
    for r in sorted(rows, key=order_key):
        rid = r.get("id", "")
        found = [fp for fp, txt in corpus if rid and rid in txt]
        if found:
            res["referenced"].append((rid, found[0]))
            continue
        segs = [s for s in re.split(r"[._:/\-]", rid) if s]
        deep = next((s for s in reversed(segs) if s.lower() not in GENERIC and len(s) >= 4), None)
        hit = None
        if deep:
            rx = re.compile(r"\b" + re.escape(deep) + r"\b")
            hit = next((fp for fp, txt in corpus if rx.search(txt)), None)
        if hit:
            res["ambiguous"].append((rid, "segment '%s' in %s" % (deep, hit)))
        else:
            res["unreferenced"].append((rid, (r.get("state") or "")))
    print("# String usage — %s against %s" % (args.strings, ", ".join(args.code)))
    print()
    print("Verdict: %d referenced, %d ambiguous (confirm by hand), %d unreferenced (dead-text candidates)" % (
        len(res["referenced"]), len(res["ambiguous"]), len(res["unreferenced"])))
    for title, key in (("Unreferenced — mark state=hidden after a targeted search", "unreferenced"),
                       ("Ambiguous — search the code by hand", "ambiguous")):
        if res[key]:
            print()
            print("## " + title)
            for rid, note in res[key]:
                print("- %s — %s" % (rid, note or "-"))
    print()
    print("Not checked: whether referenced strings are ever triggered in play (capture or playtest), "
          "keys built at runtime from fragments (search for template strings).")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=2)
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd")
    c = sub.add_parser("check", help="run all mechanical checks")
    c.add_argument("--strings", required=True)
    c.add_argument("--rules", help="design/script/text-rules.json")
    c.add_argument("--glossary", help="docs/GLOSSARY.md")
    c.add_argument("--json")
    c.add_argument("--strict", action="store_true", help="warnings also fail")
    e = sub.add_parser("export", help="plain text for the user's checker, or play-order tables")
    e.add_argument("--strings", required=True)
    e.add_argument("--rules")
    e.add_argument("--format", choices=["checker", "play-order", "graph"], default="checker",
                   help="graph: the branch graph as JSON (nodes, edges with conditions, choice points, endings)")
    e.add_argument("--kinds", help="container kinds, e.g. dialogue,narration (needs --rules)")
    e.add_argument("--screens", help="comma list of screen ids")
    e.add_argument("--speakers", action="store_true", help="checker format: prefix 'Speaker: '")
    e.add_argument("--include-hidden", action="store_true")
    e.add_argument("--out")
    u = sub.add_parser("usage", help="find strings no code references (dead text)")
    u.add_argument("--strings", required=True)
    u.add_argument("--code", nargs="+", required=True, help="code folders or files")
    u.add_argument("--ext", default=".ts,.tsx,.js,.jsx,.mjs,.json,.html,.vue,.svelte,.gd,.cs")
    u.add_argument("--text-module", nargs="*", help="the strings module itself (excluded from the search)")
    u.add_argument("--skip", help="folder names to skip")
    u.add_argument("--json")
    p.add_argument("--root", default=".",
        help="project root; relative paths resolve from it (default: current directory)")
    args = p.parse_args(argv)
    try:
        os.chdir(args.root)
    except OSError as exc:
        print(f"error: --root {args.root}: {exc}", file=sys.stderr)
        return 2

    if not args.cmd:
        p.print_help()
        return 2
    try:
        return {"check": run_check, "export": run_export, "usage": run_usage}[args.cmd](args)
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as ex:
        sys.stderr.write("error: %s\n" % ex)
        return 2


if __name__ == "__main__":
    sys.exit(main())
