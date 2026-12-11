#!/usr/bin/env python3
"""visual_diff.py — pixel compare of screenshots or sprites against a baseline, with tolerance.

Purpose:  Prove that a change touched only what it should, and sort every difference into
          expected / artifact / defect before anyone accepts a new baseline (GATE-BASELINE).
          Compares all four channels of every pixel. It never uses an alpha-only bounding
          box: Pillow's getbbox() on an RGBA difference reads only the alpha band, so two
          different opaque images look identical (a real false "no change" in practice).
          `self-test` proves the comparison works on a control pair that must differ.

Usage:
  python3 visual_diff.py compare --root . --baseline game/tests/baselines/screens \
      --current reviews/YYYY-MM-DD_walk/shots [--out reviews/YYYY-MM-DD_visual-diff] \
      [--tolerance 8] [--max-changed 0.001] [--max-blob 0] [--ignore x,y,w,h ...] \
      [--triage reviews/YYYY-MM-DD_visual-diff/triage.json] [--strict-alpha] [--json report.json]
  python3 visual_diff.py accept --root . --baseline <dir> --current <dir> (--names a.png,b.png | --all) \
      --archive game/tests/baselines/_archive --decision D-031 [--triage triage.json] [--retire-missing]
  python3 visual_diff.py accept --root . --baseline <dir> --current <dir> --archive <dir> --decision D-031 \
      --retire-missing                                   (only retire the missing images, accept nothing)
  python3 visual_diff.py self-test

  --baseline/--current   two image files, or two folders (matched by relative path; png, jpg, webp)
  --tolerance            per-channel difference (0-255) a pixel may have and still count as equal
  --max-changed          share of changed pixels allowed (0.001 = 0.1 %) before the pair is "changed"
  --max-blob             if > 0, the pair is "changed" when one connected changed region exceeds
                         this many pixels, even under --max-changed (catches a small moved object)
  --ignore               x,y,w,h rectangle (baseline pixels) to skip, e.g. a clock or a live counter
  --triage               JSON {"<name>": {"class": "expected|artifact|defect", "note": "...", "sha256": "..."}}
                         sha256 = the current image the entry judged (compare writes it into
                         <out>/triage.todo.json for every changed image: fill in class and note).
                         A triage file belongs to one comparison: an entry whose sha256 differs
                         from the current image, or that has none, is stale and the change stays
                         untriaged. Entries with an empty class are ignored.
  --strict-alpha         also count RGB changes under pixels that are fully transparent in both
  --retire-missing       (accept) move baseline images with no counterpart in --current (a renamed or
                         removed screen) to <archive>/<decision>/retired/, same relative paths;
                         without --names and --all it only retires them

Inputs:   images; optional triage JSON. Paths are relative to --root (default: current folder).
Outputs:  <out>/report.md (verdict first), <out>/report.json, <out>/triage.todo.json (one stub
          per changed image, with its sha256), <out>/diff/<name>.diff.png (changed
          pixels in red over a dimmed copy, bounding box in yellow), <out>/diff/<name>.strip.png
          (baseline | current | diff). accept: copies files into the baseline after archiving the
          old ones under <archive>/<UTC time>/ and appends to <baseline>/ACCEPTED.md.
Deps:     Python 3.9+, Pillow (pip install Pillow).
Exit:     0 nothing changed beyond tolerance, or every change triaged expected/artifact;
          1 a change is a defect or untriaged, a size changed, a baseline image is missing,
            or NO BASELINE (an empty baseline: every current image is new);
          2 bad arguments, unreadable images, Pillow missing; 3 self-test failed.
"""
import argparse
import datetime as _dt
import hashlib
import json
import os
import shutil
import sys
from collections import deque

try:
    from PIL import Image, ImageChops, ImageDraw, ImageOps
except ImportError:  # pragma: no cover
    Image = None

EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def need_pillow():
    if Image is None:
        print("visual_diff: Pillow is required: python3 -m pip install Pillow", file=sys.stderr)
        sys.exit(2)


def list_images(folder):
    out = {}
    for base, _dirs, files in os.walk(folder):
        if "_archive" in os.path.relpath(base, folder).split(os.sep):
            continue
        for f in files:
            if os.path.splitext(f)[1].lower() in EXTS and not f.endswith((".diff.png", ".strip.png")):
                full = os.path.join(base, f)
                out[os.path.relpath(full, folder).replace(os.sep, "/")] = full
    return dict(sorted(out.items()))


def parse_rect(s):
    try:
        x, y, w, h = [int(v) for v in s.split(",")]
    except ValueError:
        raise argparse.ArgumentTypeError("--ignore must be x,y,w,h in pixels")
    if w <= 0 or h <= 0:
        raise argparse.ArgumentTypeError("--ignore needs positive width and height")
    return (x, y, w, h)


def change_mask(a, b, tolerance, ignore, strict_alpha):
    """Return an 'L' mask (255 = changed) comparing R, G, B and A separately."""
    diff = ImageChops.difference(a, b)  # both RGBA, same size
    r, g, bl, al = diff.split()
    mx = ImageChops.lighter(ImageChops.lighter(r, g), ImageChops.lighter(bl, al))
    mask = mx.point(lambda v: 255 if v > tolerance else 0)
    if not strict_alpha:
        a0 = a.getchannel("A").point(lambda v: 255 if v == 0 else 0)
        b0 = b.getchannel("A").point(lambda v: 255 if v == 0 else 0)
        both_clear = ImageChops.multiply(a0, b0)  # 255 only where both are fully transparent
        mask = ImageChops.subtract(mask, both_clear)
    if ignore:
        draw = ImageDraw.Draw(mask)
        for (x, y, w, h) in ignore:
            draw.rectangle([x, y, x + w - 1, y + h - 1], fill=0)
    return mask


def largest_blob(mask, cap=4_000_000):
    """Size of the largest 4-connected changed region; None if too many changed pixels."""
    w, h = mask.size
    data = mask.tobytes()
    changed = [i for i, v in enumerate(data) if v]
    if not changed:
        return 0
    if len(changed) > cap:
        return None
    seen = bytearray(w * h)
    best = 0
    for start in changed:
        if seen[start]:
            continue
        seen[start] = 1
        q = deque([start])
        size = 0
        while q:
            i = q.popleft()
            size += 1
            x = i % w
            for j in (i - 1 if x > 0 else -1, i + 1 if x < w - 1 else -1, i - w, i + w):
                if 0 <= j < w * h and not seen[j] and data[j]:
                    seen[j] = 1
                    q.append(j)
        best = max(best, size)
    return best


def diff_images(cur, mask, bbox):
    dim = ImageOps.grayscale(cur.convert("RGB")).point(lambda v: int(v * 0.35)).convert("RGB")
    red = Image.new("RGB", cur.size, (255, 0, 64))
    out = Image.composite(red, dim, mask)
    if bbox:
        ImageDraw.Draw(out).rectangle([bbox[0], bbox[1], bbox[2] - 1, bbox[3] - 1], outline=(255, 214, 0), width=2)
    return out


def strip(base, cur, diff, max_w=1800):
    w, h = cur.size
    s = Image.new("RGB", (w * 3 + 20, h), (32, 32, 32))
    s.paste(base.convert("RGB"), (0, 0))
    s.paste(cur.convert("RGB"), (w + 10, 0))
    s.paste(diff, (2 * w + 20, 0))
    if s.width > max_w:
        s = s.resize((max_w, max(1, round(s.height * max_w / s.width))))
    return s


def compare_pair(name, base_path, cur_path, args, outdir):
    rec = {"name": name, "baseline": base_path, "current": cur_path}
    try:
        a = Image.open(base_path).convert("RGBA")
        b = Image.open(cur_path).convert("RGBA")
    except Exception as e:  # unreadable file
        rec.update(status="error", error=str(e))
        return rec
    rec["size"] = list(b.size)
    if a.size != b.size:
        rec.update(status="size-changed", baseline_size=list(a.size))
        return rec
    mask = change_mask(a, b, args.tolerance, args.ignore, args.strict_alpha)
    count = mask.histogram()[255]
    total = a.size[0] * a.size[1]
    ratio = count / total if total else 0.0
    bbox = mask.getbbox()  # bbox of an 'L' mask is correct (the RGBA trap does not apply)
    blob = largest_blob(mask) if count else 0
    rec.update(changed_pixels=count, changed_ratio=round(ratio, 6), bbox=list(bbox) if bbox else None, largest_blob=blob)
    over_ratio = ratio > args.max_changed
    over_blob = args.max_blob > 0 and (blob is None or blob > args.max_blob)
    if count == 0:
        rec["status"] = "same"
    elif over_ratio or over_blob:
        rec["status"] = "changed"
    else:
        rec["status"] = "within-tolerance"
    if rec["status"] == "changed" and outdir:
        d = os.path.join(outdir, "diff")
        os.makedirs(os.path.join(d, os.path.dirname(name)), exist_ok=True)
        dimg = diff_images(b, mask, bbox)
        dp = os.path.join(d, name.rsplit(".", 1)[0] + ".diff.png")
        sp = os.path.join(d, name.rsplit(".", 1)[0] + ".strip.png")
        dimg.save(dp)
        strip(a, b, dimg).save(sp)
        rec["diff_image"] = dp
        rec["strip_image"] = sp
    return rec


def load_triage(path):
    if not path:
        return {}
    with open(path, encoding="utf-8") as f:
        t = json.load(f)
    out = {}
    for k, v in t.items():
        if not isinstance(v, dict) or not v.get("class"):
            continue  # an unfilled stub from triage.todo.json
        if v.get("class") not in ("expected", "artifact", "defect"):
            raise ValueError(f"triage entry {k!r}: class must be expected, artifact or defect")
        out[k] = v
    return out


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def cmd_compare(args):
    need_pillow()
    root = os.path.abspath(args.root)
    rp = lambda p: p if os.path.isabs(p) else os.path.join(root, p)
    base, cur = rp(args.baseline), rp(args.current)
    if not os.path.exists(base) or not os.path.exists(cur):
        print(f"visual_diff: missing {'baseline' if not os.path.exists(base) else 'current'} path", file=sys.stderr)
        return 2
    day = _dt.date.today().isoformat()
    outdir = rp(args.out or f"reviews/{day}_visual-diff")
    os.makedirs(outdir, exist_ok=True)
    try:
        triage = load_triage(rp(args.triage) if args.triage else None)
    except (OSError, ValueError) as e:
        print(f"visual_diff: {e}", file=sys.stderr)
        return 2
    pairs, missing, new = [], [], []
    if os.path.isdir(base) != os.path.isdir(cur):
        print("visual_diff: --baseline and --current must both be files or both be folders", file=sys.stderr)
        return 2
    if os.path.isdir(base):
        bi, ci = list_images(base), list_images(cur)
        for n in bi:
            (pairs.append((n, bi[n], ci[n])) if n in ci else missing.append(n))
        new = [n for n in ci if n not in bi]
    else:
        pairs.append((os.path.basename(cur), base, cur))
    results = [compare_pair(n, b, c, args, outdir) for n, b, c in pairs]
    for r in results:
        if r["status"] in ("changed", "size-changed"):
            r["current_sha256"] = sha256_file(r["current"])
            t = triage.get(r["name"])
            if t and t.get("sha256") != r["current_sha256"]:
                why = "was written for another image" if t.get("sha256") else "has no sha256"
                r["class"], r["note"] = "untriaged", f"stale triage: the entry for {r['name']} {why} (a triage file belongs to one comparison)"
                r["stale_triage"] = True
            else:
                r["class"] = t["class"] if t else "untriaged"
                r["note"] = t.get("note", "") if t else ""
    for r in results:  # report paths relative to the project root
        for k in ("baseline", "current", "diff_image", "strip_image"):
            if r.get(k):
                r[k] = os.path.relpath(r[k], root).replace(os.sep, "/")
    errors = [r for r in results if r["status"] == "error"]
    if errors:
        for r in errors:
            print(f"visual_diff: cannot read {r['name']}: {r['error']}", file=sys.stderr)
        return 2
    changed = [r for r in results if r["status"] in ("changed", "size-changed")]
    todo = {r["name"]: {"class": "" if r["class"] == "untriaged" else r["class"],
                        "note": "" if r.get("stale_triage") else r.get("note", ""),
                        "sha256": r["current_sha256"]} for r in changed}
    with open(os.path.join(outdir, "triage.todo.json"), "w", encoding="utf-8") as f:
        json.dump(todo, f, indent=2, ensure_ascii=False)
        f.write("\n")
    counts = {k: sum(1 for r in changed if r.get("class") == k) for k in ("expected", "artifact", "defect", "untriaged")}
    failing = counts["defect"] + counts["untriaged"] + len(missing)
    summary = {
        "pairs": len(results),
        "same": sum(1 for r in results if r["status"] == "same"),
        "within_tolerance": sum(1 for r in results if r["status"] == "within-tolerance"),
        "changed": len(changed),
        **counts,
        "missing_in_current": len(missing),
        "new_without_baseline": len(new),
    }
    no_baseline = len(results) == 0 and bool(new)
    if no_baseline:
        failing += 1
    verdict = "NO BASELINE" if no_baseline else ("PASS" if failing == 0 else "FAIL")
    report = {
        "tool": "visual_diff", "version": 1, "verdict": verdict,
        "settings": {"tolerance": args.tolerance, "max_changed": args.max_changed, "max_blob": args.max_blob,
                     "ignore": args.ignore, "strict_alpha": args.strict_alpha},
        "summary": summary, "results": results, "missing_in_current": missing, "new_without_baseline": new,
        "stale_triage": [r["name"] for r in changed if r.get("stale_triage")],
    }
    jpath = rp(args.json) if args.json else os.path.join(outdir, "report.json")
    with open(jpath, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
        f.write("\n")
    md = render_md(report)
    with open(os.path.join(outdir, "report.md"), "w", encoding="utf-8") as f:
        f.write(md)
    print(md.split("\n\n")[1] if "\n\n" in md else md)
    print(f"report: {os.path.join(outdir, 'report.md')}")
    return 0 if failing == 0 else 1


def render_md(rep):
    s = rep["summary"]
    st = rep["settings"]
    L = ["# Visual diff", ""]
    L.append(f"**Verdict:** {rep['verdict']} — {s['pairs']} pairs: {s['same']} same · {s['within_tolerance']} within tolerance · "
             f"{s['changed']} changed ({s['expected']} expected, {s['artifact']} artifact, {s['defect']} defect, {s['untriaged']} untriaged) · "
             f"{s['missing_in_current']} missing · {s['new_without_baseline']} new without baseline")
    if rep["verdict"] == "NO BASELINE":
        L.append("No accepted baseline yet — accept one with GATE-BASELINE (`accept --all` after the user's yes).")
    L.append("")
    L.append(f"Settings: tolerance {st['tolerance']}/255 per channel (R, G, B, A), max changed {st['max_changed']:.4%}, "
             f"max blob {st['max_blob'] or 'off'}, ignore {st['ignore'] or 'none'}, strict alpha {'on' if st['strict_alpha'] else 'off'}.")
    L.append("")
    changed = [r for r in rep["results"] if r["status"] in ("changed", "size-changed")]
    if changed:
        L += ["## Changed", "", "| # | Image | Status | Changed px (share) | Largest region px | Box | Class | Note | Strip |", "|---|---|---|---|---|---|---|---|---|"]
        for i, r in enumerate(changed, 1):
            if r["status"] == "size-changed":
                L.append(f"| {i} | {r['name']} | size {r['baseline_size'][0]}×{r['baseline_size'][1]} → {r['size'][0]}×{r['size'][1]} | — | — | — | {r['class']} | {r['note']} | — |")
            else:
                L.append(f"| {i} | {r['name']} | changed | {r['changed_pixels']} ({r['changed_ratio']:.3%}) | {r['largest_blob'] if r['largest_blob'] is not None else 'many'} | {r['bbox']} | {r['class']} | {r['note']} | {r.get('strip_image', '')} |")
        L.append("")
    if rep.get("stale_triage"):
        L += ["## Stale triage entries (judged another image; the change is untriaged)", ""] + [f"- {n}" for n in rep["stale_triage"]] + [""]
    if rep["missing_in_current"]:
        L += ["## Missing in current (a screen or sprite disappeared?)", ""] + [f"- {n}" for n in rep["missing_in_current"]] + [
            "", "A walk step renamed or removed on purpose: after GATE-BASELINE, run `accept … --decision D-NNN --retire-missing`.", ""]
    if rep["new_without_baseline"]:
        L += ["## New without baseline (accept only through GATE-BASELINE)", ""] + [f"- {n}" for n in rep["new_without_baseline"]] + [""]
    L += ["## How to triage", "",
          "- **expected**: name the exact edit that caused it.",
          "- **artifact**: capture noise (mid-animation, busy machine); prove it with a repeat or an adjacent frame.",
          "- **defect**: the player will see something wrong; fix it, do not accept it.",
          "- Fill class and note in triage.todo.json (it carries each image's sha256), save it as triage.json and re-run with --triage;",
          "  a triage file belongs to this comparison only. Only the user accepts a new baseline, per viewport.",
          "",
          "## Not checked", "",
          "- Motion and smoothness (still frames cannot prove them).",
          "- GPU-only effects unless these screenshots came from a GPU browser at DPR 2.",
          "- Whether a difference is pleasant: taste is the user's call.", ""]
    return "\n".join(L)


def cmd_accept(args):
    need_pillow()
    root = os.path.abspath(args.root)
    rp = lambda p: p if os.path.isabs(p) else os.path.join(root, p)
    base, cur, arch = rp(args.baseline), rp(args.current), rp(args.archive)
    if not os.path.isdir(cur):
        print("visual_diff accept: --current must be a folder", file=sys.stderr)
        return 2
    if not args.decision:
        print("visual_diff accept: --decision D-NNN is required (the user's yes recorded in DECISIONS)", file=sys.stderr)
        return 2
    ci = list_images(cur)
    names = sorted(ci) if args.all else [n.strip() for n in (args.names or "").split(",") if n.strip()]
    if not names and not args.retire_missing:
        print("visual_diff accept: pass --names a.png,b.png or --all (or --retire-missing alone)", file=sys.stderr)
        return 2
    unknown = [n for n in names if n not in ci]
    if unknown:
        print(f"visual_diff accept: not in current: {', '.join(unknown)}", file=sys.stderr)
        return 2
    try:
        triage = load_triage(rp(args.triage) if args.triage else None)
    except (OSError, ValueError) as e:
        print(f"visual_diff accept: {e}", file=sys.stderr)
        return 2
    defects = [n for n in names if triage.get(n, {}).get("class") == "defect"]
    if defects:
        print(f"visual_diff accept: refusing to bake defects into the baseline: {', '.join(defects)}", file=sys.stderr)
        return 1
    stamp = _dt.datetime.now(_dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    retired = []
    if args.retire_missing:
        if not os.path.isdir(base):
            print("visual_diff accept: --retire-missing needs an existing --baseline folder", file=sys.stderr)
            return 2
        bi = list_images(base)
        for n in [n for n in bi if n not in ci]:
            dst = os.path.join(arch, args.decision, "retired", n)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.move(bi[n], dst)
            retired.append(n)
    archived = 0
    for n in names:
        dst = os.path.join(base, n)
        if os.path.exists(dst):
            a = os.path.join(arch, stamp, n)
            os.makedirs(os.path.dirname(a), exist_ok=True)
            shutil.copy2(dst, a)
            archived += 1
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(ci[n], dst)
    if not names and not retired:
        print("visual_diff accept: nothing to retire (every baseline image is in --current); nothing accepted")
        return 0
    with open(os.path.join(base, "ACCEPTED.md"), "a", encoding="utf-8") as f:
        if names:
            f.write(f"- {stamp} — {len(names)} image(s) accepted by {args.decision}; old copies: "
                    f"{os.path.relpath(os.path.join(arch, stamp), root) if archived else 'none'}; from {os.path.relpath(cur, root)}: {', '.join(names)}\n")
        else:
            f.write(f"- {stamp} — no image accepted by {args.decision}; missing images retired only\n")
        if retired:
            f.write(f"  - retired by {args.decision} (moved to {os.path.relpath(os.path.join(arch, args.decision, 'retired'), root)}): {', '.join(retired)}\n")
    if names:
        print(f"accepted {len(names)} image(s) into {os.path.relpath(base, root)}; archived {archived} old file(s)")
    for n in retired:
        print(f"retired {n} -> {os.path.relpath(os.path.join(arch, args.decision, 'retired', n), root)}")
    return 0


def cmd_self_test(_args):
    need_pillow()
    ok = True
    a = Image.new("RGBA", (64, 64), (40, 80, 120, 255))
    b = a.copy()
    ImageDraw.Draw(b).rectangle([10, 10, 19, 19], fill=(200, 80, 120, 255))  # RGB change, alpha identical
    naive = ImageChops.difference(a, b).getbbox()
    mask = change_mask(a, b, 8, [], False)
    n = mask.histogram()[255]
    print(f"control pair (opaque, RGB differs): naive RGBA getbbox -> {naive}  |  this tool -> {n} changed px")
    if n != 100:
        ok = False
        print("FAIL: expected 100 changed pixels")
    same = change_mask(a, a.copy(), 8, [], False).histogram()[255]
    print(f"identical pair -> {same} changed px")
    ok &= same == 0
    ign = change_mask(a, b, 8, [(10, 10, 10, 10)], False).histogram()[255]
    print(f"ignore rectangle over the change -> {ign} changed px")
    ok &= ign == 0
    c = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = Image.new("RGBA", (64, 64), (255, 255, 255, 0))
    inv = change_mask(c, d, 8, [], False).histogram()[255]
    inv_strict = change_mask(c, d, 8, [], True).histogram()[255]
    print(f"invisible RGB change under alpha 0 -> {inv} (default), {inv_strict} (--strict-alpha)")
    ok &= inv == 0 and inv_strict == 64 * 64
    blob = largest_blob(mask)
    print(f"largest connected region of the control change -> {blob} px")
    ok &= blob == 100
    print("SELF-TEST", "PASS" if ok else "FAIL")
    return 0 if ok else 3


def main(argv=None):
    p = argparse.ArgumentParser(description="Pixel compare against a baseline with tolerance (see the file header).")
    sub = p.add_subparsers(dest="cmd")
    c = sub.add_parser("compare", help="compare current images with the baseline")
    c.add_argument("--root", default=".")
    c.add_argument("--baseline", required=True)
    c.add_argument("--current", required=True)
    c.add_argument("--out")
    c.add_argument("--tolerance", type=int, default=8)
    c.add_argument("--max-changed", type=float, default=0.001)
    c.add_argument("--max-blob", type=int, default=0)
    c.add_argument("--ignore", type=parse_rect, action="append", default=[])
    c.add_argument("--triage")
    c.add_argument("--strict-alpha", action="store_true")
    c.add_argument("--json")
    a = sub.add_parser("accept", help="copy accepted images into the baseline (after the user's yes)")
    a.add_argument("--root", default=".")
    a.add_argument("--baseline", required=True)
    a.add_argument("--current", required=True)
    a.add_argument("--names")
    a.add_argument("--all", action="store_true")
    a.add_argument("--archive", required=True)
    a.add_argument("--decision", required=True)
    a.add_argument("--triage")
    a.add_argument("--retire-missing", action="store_true",
                   help="move baseline images missing from --current to <archive>/<decision>/retired/")
    sub.add_parser("self-test", help="prove the comparison on a control pair")
    args = p.parse_args(argv)
    if args.cmd == "compare":
        if not 0 <= args.tolerance <= 255 or not 0 <= args.max_changed <= 1:
            print("visual_diff: --tolerance 0-255 and --max-changed 0-1", file=sys.stderr)
            return 2
        return cmd_compare(args)
    if args.cmd == "accept":
        return cmd_accept(args)
    if args.cmd == "self-test":
        return cmd_self_test(args)
    p.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
