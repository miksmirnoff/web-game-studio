#!/usr/bin/env python3
"""
canon.py - the one canon tool: store, extract and insert canon blocks verbatim,
then prove a prompt still carries them word for word.

Purpose
  Canon blocks are the only text that describes the look of the game in a
  prompt: art-bible style paragraphs, camera phrases and the era line, plus the
  identity blocks of characters, items and locations. Retyped blocks drift (in
  the source project a retyped character block kept roughly half of its
  sentences and the face changed). This script lists and prints blocks, builds
  prompt files from a template with the blocks pasted in by machine, and checks
  that every block a prompt uses is still verbatim.

Canon block format (in any source file; both info strings are accepted)
    ```canon id=style-characters        ```canon maren
    A soft gouache picture-book ...      Maren, a woman in her thirties ...
    ```                                  ```
  Ids: letters, digits, "_", "-", ".". An id must be unique across all sources.
  Lower-case words in square brackets such as [pose] or [skin] are slots: the
  only parts a prompt may change. Longer fences (````) and ~~~ fences work too.
  A block whose text starts with "<" or holds an angle-bracket note such as
  <Written from the approved anchor image ...> (HTML comments aside) is an
  untouched template placeholder: list marks it PLACEHOLDER; build and check
  refuse it (exit 1) until someone writes the real text.

Sources (where blocks are looked up)
  Default, relative to --root: design/art-bible.md, design/characters/*.md,
  design/items/*.md, design/locations/*.md. --source FILE (repeatable) replaces
  the default list.

Template placeholders (build)
  {{slot:NAME}}         value of --set NAME=VALUE; filled first, so
                        {{canon:{{slot:id}}}} works
  {{canon:ID}}          the canon block with that id, from the sources
  {{block:PATH#KEY}}    exactly one block from PATH (relative to --root):
                        KEY = a canon id in that file -> that block;
                        KEY = a heading -> the text under it up to the next
                        heading of any level; if that text holds one fenced
                        block, the block's body; two or more fenced blocks is
                        an error (name the one you want). Never a whole section.
  [slot]                inside inserted text: filled by --set slot=VALUE

  A template that contains a "## Prompt" heading is a prompt-file skeleton: it
  is filled as is (put the prompt text in a ```prompt fence under the heading).
  Any other template (e.g. a .txt) is the prompt text alone: build wraps it in
  the standard prompt file (Goal, Prompt, References, Consistency, Rules check,
  Taste check, Parameters, Expected cost, Notes, Result).

Usage
  canon.py list    [--root DIR] [--source FILE ...]
  canon.py get     ID [--root DIR] [--source FILE ...]
  canon.py build   --template FILE --out FILE [--root DIR] [--source FILE ...]
                   [--set NAME=VALUE ...] [--ref "PATH|ROLE" ...]
                   [--asset ID] [--purpose TEXT] [--family NAME] [--kind KIND]
                   [--allow-open-slots] [--force]
  canon.py check   PROMPT_FILE [--root DIR] [--source FILE ...]
                   [--canon ID ...] [--block PATH#KEY ...] [--min 1.0] [--json]
  canon.py extract PROMPT_FILE [--root DIR]

  build    writes OUT (relative to --root) and records what it inserted in a
           "canon-sources" comment, plus --family/--kind in a "lint" comment
           that prompt_lint.py reads. It never overwrites a prompt file
           (prompt files are part of the generation log) unless --force is
           given before the file ever ran. --allow-open-slots is for drafts
           only (e.g. a style-frame probe before the bible is locked).
  check    verifies every recorded source (and --canon / --block) sentence by
           sentence; [slot] parts match any text. Blocks that appear only in
           part without being recorded are reported (a sign of paraphrase).
  extract  prints only the prompt text (the ```prompt fence, else the
           "## Prompt" section, else the whole file) - pipe it to a provider.

Inputs   Markdown or text files (UTF-8).
Outputs  stdout report; build writes the prompt file.
Deps     Python 3.9+, standard library only.
Exit     0 ok; 1 check failed, unknown id, open slot, placeholder block,
         refused overwrite; 2 usage or file error.
"""
import argparse
import glob
import json
import os
import re
import sys

ID_CHARS = r"[A-Za-z0-9_.-]+"
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})\s*(.*?)\s*$")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
CANON_INFO_RE = re.compile(r"^canon\s+(?:id=)?(" + ID_CHARS + r")\s*$", re.I)
PLACEHOLDER_RE = re.compile(r"\{\{\s*(canon|block)\s*:\s*([^{}]+?)\s*\}\}")
SLOT_PH_RE = re.compile(r"\{\{\s*slot\s*:\s*([^{}]+?)\s*\}\}")
SLOT_RE = re.compile(r"\[([a-z][a-z0-9 _-]{0,30})\]")
SOURCES_COMMENT_RE = re.compile(r"<!--\s*canon-sources:\s*(.*?)\s*-->")
SENT_SPLIT_RE = re.compile(r"(?<=[.!?])\s+|\n+")
DEFAULT_SOURCES = ["design/art-bible.md", "design/characters/*.md",
                   "design/items/*.md", "design/locations/*.md"]
ANGLE_NOTE_RE = re.compile(r"<[^<>\n]{2,}>")  # template note such as <Written from the anchor image ...>
MIN_AUTO_WORDS = 6  # sentences shorter than this are too generic to flag paraphrase


class Fail(Exception):
    def __init__(self, msg, code=1):
        Exception.__init__(self, msg)
        self.code = code


def read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError as exc:
        raise Fail("cannot read %s: %s" % (path, exc.strerror), 2)


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def sentences(text):
    return [norm(s) for s in SENT_SPLIT_RE.split(text) if norm(s)]


def is_placeholder(body):
    """True for an untouched template block: starts with '<' or holds a <...> note (comments aside)."""
    text = re.sub(r"<!--.*?-->", "", body, flags=re.S).strip()
    return text.startswith("<") or ANGLE_NOTE_RE.search(text) is not None


def placeholder_fail(bid):
    return Fail("block '%s' is still the template placeholder - write it first "
                "(design/art-bible.md or the asset's design file), then build again" % bid)


def under_root(root, path):
    return path if os.path.isabs(path) else os.path.join(root, path)


# ---------- parsing ----------

def fenced_blocks(text):
    """Yield (info, body, start_line, end_line) for every fenced block."""
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        m = FENCE_RE.match(lines[i])
        if not m:
            i += 1
            continue
        fence, info = m.group(1), m.group(2)
        body, j = [], i + 1
        while j < len(lines):
            c = FENCE_RE.match(lines[j])
            if c and c.group(1)[0] == fence[0] and len(c.group(1)) >= len(fence) and not c.group(2):
                break
            body.append(lines[j])
            j += 1
        yield info, "\n".join(body).strip("\n"), i, j
        i = j + 1


def canon_blocks(text):
    out = {}
    for info, body, _, _ in fenced_blocks(text):
        m = CANON_INFO_RE.match(info)
        if m:
            bid = m.group(1)
            if bid in out:
                raise Fail("duplicate canon id '%s'" % bid)
            out[bid] = body.strip()
    return out


def source_files(root, sources):
    if sources:
        files = []
        for s in sources:
            p = under_root(root, s)
            if not os.path.isfile(p):
                raise Fail("source not found: %s" % s, 2)
            files.append(p)
        return files
    files = []
    for pattern in DEFAULT_SOURCES:
        files.extend(sorted(glob.glob(os.path.join(root, pattern))))
    return files


def collect(root, sources):
    found = {}
    for path in source_files(root, sources):
        try:
            blocks = canon_blocks(read(path))
        except Fail as exc:
            raise Fail("%s in %s" % (exc, path), exc.code)
        for bid, body in blocks.items():
            if bid in found:
                raise Fail("canon id '%s' defined twice: %s and %s" % (bid, found[bid][1], path))
            found[bid] = (body, path)
    return found


def resolve_block(root, spec):
    """{{block:PATH#KEY}} -> exactly one block of text."""
    if "#" not in spec:
        raise Fail("block placeholder needs PATH#KEY, got '%s'" % spec, 2)
    rel, key = spec.split("#", 1)
    key = key.strip()
    path = under_root(root, rel.strip())
    if not os.path.isfile(path):
        raise Fail("block file not found: %s" % rel)
    text = read(path)
    blocks = canon_blocks(text)
    if key in blocks:
        return blocks[key]
    lines = text.splitlines()
    fence_lines = set()
    for _, _, a, b in fenced_blocks(text):
        fence_lines.update(range(a, b + 1))
    start = level = end_any = end_section = None
    for idx, line in enumerate(lines):
        if idx in fence_lines:
            continue
        m = HEADING_RE.match(line)
        if not m:
            continue
        if start is None:
            if m.group(2).strip() == key:
                start, level = idx + 1, len(m.group(1))
            continue
        if end_any is None:
            end_any = idx
        if len(m.group(1)) <= level:
            end_section = idx
            break
    if start is None:
        raise Fail("'%s' is neither a canon id nor a heading in %s" % (key, rel))

    def clean(chunk):
        return re.sub(r"<!--.*?-->", "", "\n".join(chunk), flags=re.S).strip()

    whole = clean(lines[start:end_section])
    inner = list(fenced_blocks(whole))
    if len(inner) == 1:
        return inner[0][1].strip()
    if len(inner) > 1:
        ids = [CANON_INFO_RE.match(i).group(1) for i, _, _, _ in inner if CANON_INFO_RE.match(i)]
        raise Fail("heading '%s' in %s holds %d fenced blocks (%s); include one by id: "
                   "{{block:%s#<id>}} or {{canon:<id>}}" % (key, rel, len(inner), ", ".join(ids) or "unnamed", rel))
    part = clean(lines[start:end_any])  # prose only: up to the next heading of any level
    if not part:
        raise Fail("heading '%s' in %s is empty" % (key, rel))
    return part


def prompt_text(text):
    m = re.search(r"^\s*```prompt[^\n]*\n(.*?)\n\s*```\s*$", text, re.S | re.M)
    if m:
        return m.group(1)
    m = re.search(r"^##\s+Prompt\s*$", text, re.M)
    if not m:
        return text
    rest = text[m.end():]
    nxt = re.search(r"^##\s+", rest, re.M)
    return rest[: nxt.start()] if nxt else rest


def sentence_pattern(sent):
    parts = SLOT_RE.split(sent)
    return re.compile("".join(re.escape(p) if i % 2 == 0 else r".+?" for i, p in enumerate(parts)))


# ---------- commands ----------

def cmd_list(a):
    found = collect(a.root, a.source)
    if not found:
        print("no canon blocks found (fence them as ```canon id=<id> or ```canon <id>)")
        return 1
    held = sorted(bid for bid in found if is_placeholder(found[bid][0]))
    for bid in sorted(found):
        body, path = found[bid]
        if is_placeholder(body):
            print("%-26s PLACEHOLDER (untouched template text; write it before any build)  %s" % (
                bid, os.path.relpath(path, a.root)))
            continue
        slots = sorted(set(SLOT_RE.findall(body)))
        print("%-26s %4d words %3d sentences  slots: %-18s %s" % (
            bid, len(body.split()), len(sentences(body)), ", ".join(slots) or "-",
            os.path.relpath(path, a.root)))
    if held:
        print("%d placeholder block(s): %s - build and check refuse them; write them or delete optional ones"
              % (len(held), ", ".join(held)))
    return 0


def cmd_get(a):
    found = collect(a.root, a.source)
    if a.id not in found:
        raise Fail("no canon block '%s'. Known: %s" % (a.id, ", ".join(sorted(found)) or "none"))
    print(found[a.id][0])
    return 0


def parse_sets(items):
    out = {}
    for item in items or []:
        if "=" not in item:
            raise Fail("--set needs NAME=VALUE, got '%s'" % item, 2)
        k, v = item.split("=", 1)
        out[k.strip()] = v.strip()
    return out


def fill(template, root, canon, slots):
    used, errors = [], []

    def slot_repl(m):
        k = m.group(1).strip()
        if k not in slots:
            errors.append("slot '%s' has no value (use --set %s=...)" % (k, k))
            return m.group(0)
        return slots[k]

    out = SLOT_PH_RE.sub(slot_repl, template)
    if errors:
        raise Fail("; ".join(dict.fromkeys(errors)))

    def repl(m):
        kind, key = m.group(1), m.group(2).strip()
        try:
            if kind == "canon":
                if key not in canon:
                    raise Fail("canon block '%s' not found in the sources" % key)
                text = canon[key][0]
            else:
                text = resolve_block(root, key)
            if is_placeholder(text):
                raise placeholder_fail(key.split("#")[-1])
        except Fail as exc:
            errors.append(str(exc))
            return m.group(0)
        tag = "%s:%s" % (kind, key)
        if tag not in used:
            used.append(tag)
        return text

    out = PLACEHOLDER_RE.sub(repl, out)
    if errors:
        raise Fail("; ".join(dict.fromkeys(errors)))
    for k, v in slots.items():
        out = out.replace("[%s]" % k, v)
    return out, used


def wrap(prompt, a, used, refs):
    asset = a.asset or os.path.splitext(os.path.basename(a.out))[0]
    lines = ["# Prompt - %s%s" % (asset, (" - " + a.purpose) if a.purpose else ""), "",
             "<!-- Built by canon.py from %s. Never edit after it ran: it is part of the generation log. -->"
             % os.path.basename(a.template),
             "<!-- canon-sources: %s -->" % (" | ".join(used) or "none")]
    if a.family or a.kind:
        lines.append("<!-- lint: family=%s kind=%s -->" % (a.family or "generic", a.kind or "generate"))
    lines += ["", "## Goal", "", "<one line, not sent: what this run must show and why>", "",
              "## Prompt", "", "```prompt", prompt.strip("\n"), "```", "", "## References", ""]
    if refs:
        lines += ["- Image %d: `%s` - role: %s" % (n, p, r) for n, (p, r) in enumerate(refs, 1)]
    else:
        lines.append("- none (a reference-free run needs the user's explicit yes)")
    lines += ["", "## Consistency", "", "<which approved images go in and why; parent job id>", "",
              "## Rules check", "", "<paste canon.py check and prompt_lint.py output; justify every warning>", "",
              "## Taste check", "", "<rules from docs/TASTE.md that apply; trigger-word result>", "",
              "## Parameters", "", "- provider / model: <from the live schema>",
              "- aspect ratio: <also named in the prompt where the model guide says so>",
              "- resolution / quality: <...>", "",
              "## Expected cost", "", "<runs x measured unit price - GATE-SPEND through game-asset-generation>", "",
              "## Notes (not sent)", "", "<rationale, lore, plans: never inside the prompt>", "",
              "## Result", "", "- job id: <...>", "- file: <...>", "- verdict: pending",
              "- the user's words: <...>", ""]
    return "\n".join(lines)


def cmd_build(a):
    out_path = under_root(a.root, a.out)
    if os.path.exists(out_path) and not a.force:
        raise Fail("%s exists; prompt files are part of the generation log - write a new version (-v2)" % a.out)
    slots = parse_sets(a.set)
    refs = []
    for r in a.ref or []:
        if "|" not in r:
            raise Fail("--ref needs 'PATH|ROLE', got '%s'" % r, 2)
        p, role = r.split("|", 1)
        refs.append((p.strip(), role.strip()))
    canon = collect(a.root, a.source)
    template = read(under_root(a.root, a.template) if not os.path.isfile(a.template) else a.template)
    filled, used = fill(template, a.root, canon, slots)
    skeleton = re.search(r"^##\s+Prompt\s*$", template, re.M) is not None
    if skeleton:
        header = "<!-- canon-sources: %s -->" % (" | ".join(used) or "none")
        if a.family or a.kind:
            header += "\n<!-- lint: family=%s kind=%s -->" % (a.family or "generic", a.kind or "generate")
        first, _, rest = filled.partition("\n")
        doc = first + "\n" + header + "\n" + rest
        if refs:
            block = "\n".join("- Image %d: `%s` - role: %s" % (n, p, r) for n, (p, r) in enumerate(refs, 1))
            doc = re.sub(r"(^##\s+References\s*\n)(.*?)(?=^##\s|\Z)", lambda m: m.group(1) + block + "\n\n",
                         doc, count=1, flags=re.S | re.M)
    else:
        doc = wrap(filled, a, used, refs)
    prompt = prompt_text(doc)
    open_slots = sorted(set(SLOT_RE.findall(prompt)))
    if open_slots and not a.allow_open_slots:
        raise Fail("unfilled slots in the prompt: %s (pass --set NAME=VALUE)" % ", ".join(open_slots))
    if "{{" in prompt:
        raise Fail("unresolved {{...}} placeholder left in the prompt")
    d = os.path.dirname(out_path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(doc if doc.endswith("\n") else doc + "\n")
    print("wrote %s (prompt: %d words; inserted: %s%s)" % (
        a.out, len(norm(prompt).split()), ", ".join(used) or "nothing",
        "; DRAFT with open slots: " + ", ".join(open_slots) if open_slots else ""))
    print("next: canon.py check --root %s %s, then prompt_lint.py --root %s %s" % (a.root, a.out, a.root, a.out))
    return 0


def cmd_check(a):
    path = under_root(a.root, a.prompt) if not os.path.isfile(a.prompt) else a.prompt
    text = read(path)
    prompt = norm(prompt_text(text))
    tags = []
    m = SOURCES_COMMENT_RE.search(text)
    if m and m.group(1).strip() != "none":
        tags = [t.strip() for t in m.group(1).split("|") if t.strip()]
    tags += ["canon:%s" % c for c in (a.canon or [])]
    tags += ["block:%s" % b for b in (a.block or [])]
    tags = list(dict.fromkeys(tags))
    recorded = bool(tags)
    canon = collect(a.root, a.source)
    results, problems = [], []
    if "{{" in prompt:
        problems.append("unresolved {{...}} placeholder in the prompt")
    checked_bodies = set()
    for tag in tags:
        kind, _, key = tag.partition(":")
        try:
            if kind == "canon":
                if key not in canon:
                    raise Fail("not found in the sources")
                body = canon[key][0]
            elif kind == "block":
                body = resolve_block(a.root, key)
            else:
                raise Fail("unknown source kind")
            if is_placeholder(body):
                raise placeholder_fail(key.split("#")[-1])
        except Fail as exc:
            results.append({"source": tag, "error": str(exc), "ok": False})
            continue
        checked_bodies.add(body)
        sents = sentences(body)
        missing = [s for s in sents if not sentence_pattern(s).search(prompt)]
        share = (len(sents) - len(missing)) / len(sents) if sents else 1.0
        results.append({"source": tag, "sentences": len(sents), "verbatim": len(sents) - len(missing),
                        "share": round(share, 3), "missing": missing, "ok": share >= a.min})
    for bid, (body, _) in sorted(canon.items()):
        if body in checked_bodies or is_placeholder(body):
            continue
        sents = [s for s in sentences(body) if len(s.split()) >= MIN_AUTO_WORDS]
        hit = [s for s in sents if sentence_pattern(s).search(prompt)]
        if hit and len(hit) < len(sents):
            results.append({"source": "canon:%s" % bid, "sentences": len(sents), "verbatim": len(hit),
                            "share": round(len(hit) / len(sents), 3), "unrecorded": True,
                            "missing": [s for s in sents if s not in hit],
                            "ok": recorded})  # paraphrase: warning if sources were recorded, failure if not
    failed = bool(problems) or any(not r["ok"] for r in results)
    if a.json:
        print(json.dumps({"prompt": a.prompt, "sources": results, "problems": problems, "ok": not failed},
                         indent=2, ensure_ascii=False))
        return 1 if failed else 0
    if not results and not problems:
        print("note: %s uses no canon block (fine for an edit; a new design must insert the bible's blocks)" % a.prompt)
    for p in problems:
        print("FAIL %s" % p)
    for r in results:
        if "error" in r:
            print("FAIL %-34s %s" % (r["source"], r["error"]))
            continue
        flag = "OK  " if r["ok"] and not r.get("unrecorded") else ("WARN" if r["ok"] else "FAIL")
        extra = "  (partly present but not inserted by build: paraphrased?)" if r.get("unrecorded") else ""
        print("%s %-34s %d/%d sentences verbatim%s" % (flag, r["source"], r["verbatim"], r["sentences"], extra))
        for s in r["missing"]:
            print("       missing: %s" % (s if len(s) < 110 else s[:107] + "..."))
    print("result: %s" % ("PASS" if not failed else "FAIL - rebuild the prompt with canon.py build; never retype canon"))
    return 1 if failed else 0


def cmd_extract(a):
    path = a.prompt if os.path.isfile(a.prompt) else under_root(a.root, a.prompt)
    sys.stdout.write(prompt_text(read(path)).strip("\n") + "\n")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="The one canon tool: list, get, build, check and extract canon blocks.",
                                 epilog="Placeholders: {{canon:ID}} {{block:PATH#KEY}} {{slot:NAME}} [slot]. "
                                        "Full reference in the header of this file.")
    sub = ap.add_subparsers(dest="cmd")

    def common(p):
        p.add_argument("--root", default=".", help="game project root (default: current directory)")
        p.add_argument("--source", action="append", help="file with canon blocks; repeatable; replaces the defaults")

    p = sub.add_parser("list", help="list canon blocks in the sources")
    common(p)
    p = sub.add_parser("get", help="print one canon block")
    common(p)
    p.add_argument("id")
    p = sub.add_parser("build", help="fill a template and write a prompt file")
    common(p)
    p.add_argument("--template", required=True, help="skeleton .md with '## Prompt', or a plain prompt template")
    p.add_argument("--out", "-o", required=True, help="prompt file to write (relative to --root)")
    p.add_argument("--set", "--slot", action="append", metavar="NAME=VALUE", help="value for {{slot:NAME}} and [NAME]")
    p.add_argument("--ref", action="append", metavar="PATH|ROLE", help="reference image in prompt order; repeatable")
    p.add_argument("--asset")
    p.add_argument("--purpose")
    p.add_argument("--family", help="model family for prompt_lint.py (e.g. nano-banana, gpt-image, flux)")
    p.add_argument("--kind", help="prompt kind for prompt_lint.py (e.g. sheet, stand, edit, item)")
    p.add_argument("--allow-open-slots", action="store_true", help="drafts only: leave [slots] open")
    p.add_argument("--force", action="store_true", help="overwrite an existing prompt file that never ran")
    p = sub.add_parser("check", help="verify that canon blocks are verbatim in a prompt file")
    common(p)
    p.add_argument("prompt")
    p.add_argument("--canon", action="append", metavar="ID", help="also require this block")
    p.add_argument("--block", action="append", metavar="PATH#KEY", help="also require this block include")
    p.add_argument("--min", type=float, default=1.0, help="required verbatim share per block (default 1.0)")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("extract", help="print only the prompt text")
    p.add_argument("--root", default=".", help="game project root (default: current directory)")
    p.add_argument("prompt")
    a = ap.parse_args(argv)
    if not a.cmd:
        ap.print_help()
        return 2
    try:
        return {"list": cmd_list, "get": cmd_get, "build": cmd_build,
                "check": cmd_check, "extract": cmd_extract}[a.cmd](a)
    except Fail as exc:
        sys.stderr.write("canon.py: %s\n" % exc)
        return exc.code


if __name__ == "__main__":
    sys.exit(main())
