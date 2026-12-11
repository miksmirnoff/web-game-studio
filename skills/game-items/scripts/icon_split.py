#!/usr/bin/env python3
"""icon_split.py - cut an approved item or icon sheet into one transparent PNG per object.

Purpose
    Icon families and item tiers are generated as one sheet (consistent line weight and
    palette), then cut apart by a deterministic script so the cut can be repeated exactly
    when the sheet is regenerated. The cut-outs feed the readability strip at 24-48 px
    (contact_sheet.py strip, owned by game-asset-generation) and the UI slot review.
    Shipping assets are made later by game-build; it can reuse the parameters written here.

Usage
    icon_split.py split SHEET --out DIR [--root DIR] [--names a,b,c] [--expect N]
                        [--expect-sha256 HEX] [--tolerance 24] [--min-area 400]
                        [--hole-area 2500] [--join 12] [--margin 8] [--soft 1.0]
                        [--max-side 0] [--resample lanczos|nearest] [--pixel] [--force]
    icon_split.py hash SHEET [--root DIR]

    --root DIR   game project root (default: current directory); a relative SHEET and
                 --out resolve from it, and split.json records the sheet path as given.

How the cut works
    1. Background: if the sheet has real transparency, alpha > 16 is the object. Otherwise
       the background is flooded from the border through pixels within --tolerance
       (0-255, max channel difference) of the median border color.
    2. Holes: background-colored regions enclosed by an object stay opaque (light bevels,
       highlights) unless their area is >= --hole-area px; then they are punched out (the
       inside of a ring). Raise --hole-area (e.g. 10000) when light parts of an icon get
       punched out; lower it when the inside of a ring stays filled.
    3. Objects: 8-connected components; components whose boxes come within --join px of
       each other are merged (a lamp and its separate glow dot stay one icon); groups
       smaller than --min-area px are dropped as specks.
    4. Order: reading order (rows top to bottom, then left to right). Names come from
       --names in that order, else icon-01, icon-02, ...
    5. Each object is cropped with --margin px of transparent border, its edge softened by
       a --soft px blur of the mask, optionally scaled down so its longer side is
       --max-side px, and written as DIR/<name>.png.

Pixel-art mode (--pixel)
    Keeps hard pixels: no edge blur (--soft is forced to 0), alpha thresholded at 128,
    --max-side scales down only by a whole divisor with nearest-neighbor (the longer side
    becomes at most --max-side; the factor is printed), output is lossless PNG, and a
    palette (P-mode) sheet gives palette PNGs with one transparent index and only the
    sheet's own colors (no quantization). --resample nearest alone keeps soft edges but
    resizes without smoothing.

Outputs
    DIR/<name>.png per object and DIR/split.json: sheet path, sha256, parameters, object
    boxes and areas, dropped specks. Record the sha256 in the item file: the accepted sheet
    is the canon, and --expect-sha256 refuses to cut a sheet that changed since approval.

Dependencies
    Python 3.9+ and Pillow (python3 -m pip install Pillow). No network. A 2k sheet takes a
    few seconds; a 4k sheet up to about a minute (pure Python labelling).

Exit codes
    0 written; 1 check failed (object count differs from --expect, sha256 differs from
    --expect-sha256, or DIR already holds cut-outs and --force is missing);
    2 usage error or unreadable input; 3 Pillow missing.
"""

import argparse
import hashlib
import json
import os
import sys
from collections import deque

try:
    from PIL import Image, ImageChops, ImageFilter
except ImportError:  # pragma: no cover
    sys.stderr.write("icon_split: Pillow is required: python3 -m pip install Pillow\n")
    sys.exit(3)


def die(msg, code=2):
    sys.stderr.write("icon_split: %s\n" % msg)
    sys.exit(code)


def sha256_of(path):
    h = hashlib.sha256()
    try:
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
    except OSError as exc:
        die("cannot read %s: %s" % (path, exc))
    return h.hexdigest()


def median(values):
    s = sorted(values)
    return s[len(s) // 2]


def background_mask(img, tolerance):
    """Return (is_bg bytearray, mode) where 1 = background pixel connected to the border."""
    w, h = img.size
    px = img.load()
    alpha = img.getchannel("A")
    lo, _hi = alpha.getextrema()
    bg = bytearray(w * h)
    if lo < 250:
        # real transparency: anything nearly transparent is background
        a = alpha.tobytes()
        for i in range(w * h):
            if a[i] <= 16:
                bg[i] = 1
        return bg, "alpha"
    border = []
    for x in range(w):
        border.append(px[x, 0])
        border.append(px[x, h - 1])
    for y in range(h):
        border.append(px[0, y])
        border.append(px[w - 1, y])
    ref = tuple(median([c[k] for c in border]) for k in range(3))
    rgb = img.convert("RGB").tobytes()

    def near(i):
        j = i * 3
        return (abs(rgb[j] - ref[0]) <= tolerance and abs(rgb[j + 1] - ref[1]) <= tolerance
                and abs(rgb[j + 2] - ref[2]) <= tolerance)

    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            i = y * w + x
            if not bg[i] and near(i):
                bg[i] = 1
                q.append(i)
    for y in range(h):
        for x in (0, w - 1):
            i = y * w + x
            if not bg[i] and near(i):
                bg[i] = 1
                q.append(i)
    while q:
        i = q.popleft()
        x, y = i % w, i // w
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                j = ny * w + nx
                if not bg[j] and near(j):
                    bg[j] = 1
                    q.append(j)
    # enclosed background-colored regions: punch out the big ones (holes), keep the small
    near_mask = bytearray(w * h)
    for i in range(w * h):
        if not bg[i] and near(i):
            near_mask[i] = 1
    seen = bytearray(w * h)
    holes = []
    for start in range(w * h):
        if near_mask[start] and not seen[start]:
            region = [start]
            seen[start] = 1
            q = deque([start])
            while q:
                i = q.popleft()
                x, y = i % w, i // w
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= nx < w and 0 <= ny < h:
                        j = ny * w + nx
                        if near_mask[j] and not seen[j]:
                            seen[j] = 1
                            region.append(j)
                            q.append(j)
            holes.append(region)
    return bg, ("key", ref, holes)


def components(fg, w, h):
    seen = bytearray(w * h)
    comps = []
    for start in range(w * h):
        if fg[start] and not seen[start]:
            seen[start] = 1
            q = deque([start])
            x0 = x1 = start % w
            y0 = y1 = start // w
            area = 0
            while q:
                i = q.popleft()
                area += 1
                x, y = i % w, i // w
                if x < x0:
                    x0 = x
                if x > x1:
                    x1 = x
                if y < y0:
                    y0 = y
                if y > y1:
                    y1 = y
                for dy in (-1, 0, 1):
                    ny = y + dy
                    if ny < 0 or ny >= h:
                        continue
                    for dx in (-1, 0, 1):
                        nx = x + dx
                        if 0 <= nx < w:
                            j = ny * w + nx
                            if fg[j] and not seen[j]:
                                seen[j] = 1
                                q.append(j)
            comps.append({"box": [x0, y0, x1 + 1, y1 + 1], "area": area})
    return comps


def merge_close(comps, join):
    def close(a, b):
        return not (a[2] + join < b[0] or b[2] + join < a[0] or a[3] + join < b[1] or b[3] + join < a[1])

    changed = True
    while changed:
        changed = False
        out = []
        for c in comps:
            for o in out:
                if close(c["box"], o["box"]):
                    o["box"] = [min(o["box"][0], c["box"][0]), min(o["box"][1], c["box"][1]),
                                max(o["box"][2], c["box"][2]), max(o["box"][3], c["box"][3])]
                    o["area"] += c["area"]
                    changed = True
                    break
            else:
                out.append(dict(c))
        comps = out
    return comps


def reading_order(comps):
    comps = sorted(comps, key=lambda c: (c["box"][1], c["box"][0]))
    rows = []
    for c in comps:
        cy0, cy1 = c["box"][1], c["box"][3]
        for row in rows:
            ry0, ry1 = row["y0"], row["y1"]
            overlap = min(cy1, ry1) - max(cy0, ry0)
            if overlap > 0.5 * min(cy1 - cy0, ry1 - ry0):
                row["items"].append(c)
                row["y0"], row["y1"] = min(ry0, cy0), max(ry1, cy1)
                break
        else:
            rows.append({"y0": cy0, "y1": cy1, "items": [c]})
    rows.sort(key=lambda r: r["y0"])
    ordered = []
    for r in rows:
        ordered.extend(sorted(r["items"], key=lambda c: c["box"][0]))
    return ordered


def palette_order(img):
    """Source palette color -> index, so P-mode output keeps the sheet's color order."""
    pal = img.getpalette() or []
    order = {}
    for i in range(len(pal) // 3):
        order.setdefault(tuple(pal[3 * i:3 * i + 3]), i)
    return order


def to_palette(tile, order):
    """RGBA tile with hard alpha -> P image (index 0 transparent), or None if > 255 colors."""
    data = list(tile.getdata())
    colors = sorted({p[:3] for p in data if p[3]}, key=lambda c: (order.get(c, 1 << 20), c))
    if len(colors) > 255:
        return None
    idx = {c: i + 1 for i, c in enumerate(colors)}
    out = Image.new("P", tile.size, 0)
    out.putdata([idx[p[:3]] if p[3] else 0 for p in data])
    flat = [0, 0, 0] + [v for c in colors for v in c]
    out.putpalette(flat + [0] * (768 - len(flat)))
    return out


def cmd_split(args):
    if not os.path.isfile(args.sheet):
        die("sheet not found: %s" % args.sheet)
    digest = sha256_of(args.sheet)
    if args.expect_sha256 and args.expect_sha256.lower() != digest:
        die("sheet sha256 %s differs from --expect-sha256 %s: the sheet changed since it was "
            "approved; re-approve it before cutting" % (digest, args.expect_sha256.lower()), 1)
    try:
        img = Image.open(args.sheet)
        img.load()
    except Exception as exc:  # noqa: BLE001 - Pillow raises many types
        die("cannot open image %s: %s" % (args.sheet, exc))
    order = palette_order(img) if args.pixel and img.mode == "P" else None
    img = img.convert("RGBA")
    w, h = img.size

    if os.path.isdir(args.out):
        existing = [f for f in os.listdir(args.out) if f.endswith(".png") or f == "split.json"]
        if existing and not args.force:
            die("%s already holds %d cut-out files; pass --force to replace them" % (args.out, len(existing)), 1)
    else:
        os.makedirs(args.out)

    bg, mode = background_mask(img, args.tolerance)
    punched = 0
    if mode != "alpha":
        for region in mode[2]:
            if len(region) >= args.hole_area:
                punched += 1
                for i in region:
                    bg[i] = 1
    fg = bytearray(1 - b for b in bg)

    comps = merge_close(components(fg, w, h), args.join)
    specks = [c for c in comps if c["area"] < args.min_area]
    comps = reading_order([c for c in comps if c["area"] >= args.min_area])

    names = [n.strip() for n in args.names.split(",")] if args.names else []
    if names and len(names) != len(comps):
        sys.stderr.write("icon_split: %d names given for %d objects; extra objects get numbered names\n"
                         % (len(names), len(comps)))
    mask = Image.frombytes("L", (w, h), bytes(255 if v else 0 for v in fg))
    if args.soft > 0:
        mask = mask.filter(ImageFilter.GaussianBlur(args.soft))
    src_alpha = img.getchannel("A")
    alpha = ImageChops.multiply(mask, src_alpha)
    if args.pixel:
        alpha = alpha.point(lambda v: 255 if v >= 128 else 0)
    cut = img.copy()
    cut.putalpha(alpha)

    items = []
    for n, c in enumerate(comps):
        name = names[n] if n < len(names) and names[n] else "icon-%02d" % (n + 1)
        x0, y0, x1, y1 = c["box"]
        m = args.margin
        tile = Image.new("RGBA", (x1 - x0 + 2 * m, y1 - y0 + 2 * m), (0, 0, 0, 0))
        tile.paste(cut.crop((x0, y0, x1, y1)), (m, m))
        factor = None
        if args.max_side and max(tile.size) > args.max_side:
            if args.pixel:
                k = -(-max(tile.size) // args.max_side)  # whole divisor: longer side <= --max-side
                tile = tile.resize((max(1, tile.width // k), max(1, tile.height // k)), Image.NEAREST)
                factor = "1/%d" % k
            else:
                scale = args.max_side / float(max(tile.size))
                tile = tile.resize((max(1, round(tile.width * scale)), max(1, round(tile.height * scale))),
                                   Image.NEAREST if args.resample == "nearest" else Image.LANCZOS)
        path = os.path.join(args.out, name + ".png")
        ptile = to_palette(tile, order) if order is not None else None
        if ptile is not None:
            ptile.save(path, optimize=True, transparency=0)
        else:
            tile.save(path, optimize=True)
        item = {"name": name, "file": os.path.basename(path), "box": c["box"], "area": c["area"],
                "size": list(tile.size)}
        if factor:
            item["pixel_factor"] = factor
        if order is not None:
            item["palette"] = ptile is not None
        items.append(item)

    report = {
        "sheet": args.sheet_arg,
        "sha256": digest,
        "sheet_size": [w, h],
        "background": "alpha" if mode == "alpha" else "keyed from border color #%02x%02x%02x" % mode[1],
        "params": {"tolerance": args.tolerance, "min_area": args.min_area, "hole_area": args.hole_area,
                   "join": args.join, "margin": args.margin, "soft": args.soft, "max_side": args.max_side,
                   "resample": args.resample, "pixel": bool(args.pixel)},
        "holes_punched": punched,
        "specks_dropped": len(specks),
        "count": len(items),
        "items": items,
    }
    with open(os.path.join(args.out, "split.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2, sort_keys=True)
        fh.write("\n")

    print("sheet   %s (%dx%d) sha256 %s" % (args.sheet, w, h, digest))
    print("objects %d, specks dropped %d, holes punched %d" % (len(items), len(specks), punched))
    for it in items:
        extra = (" (pixel factor %s)" % it["pixel_factor"]) if "pixel_factor" in it else ""
        if it.get("palette") is False:
            extra += " (more than 255 colors: written as RGBA, colors unchanged)"
        print("  %-24s box=%s area=%d -> %s%s" % (it["name"], it["box"], it["area"], it["file"], extra))
    print("wrote   %s" % os.path.join(args.out, "split.json"))
    if args.expect is not None and args.expect != len(items):
        sys.stderr.write("icon_split: expected %d objects, found %d - check touching icons (lower --join), "
                         "specks (raise --min-area) or a busy background (raise --tolerance)\n"
                         % (args.expect, len(items)))
        return 1
    return 0


def cmd_hash(args):
    if not os.path.isfile(args.sheet):
        die("file not found: %s" % args.sheet)
    print("%s  %s" % (sha256_of(args.sheet), args.sheet_arg))
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description="Cut an approved item/icon sheet into transparent PNGs.",
                                epilog="Then: contact_sheet.py strip (game-asset-generation) at 24,32,48 px.")
    sub = p.add_subparsers(dest="cmd")
    s = sub.add_parser("split", help="cut a sheet into one PNG per object")
    s.add_argument("sheet")
    s.add_argument("--root", default=".", help="game project root (default: current directory)")
    s.add_argument("--out", required=True, help="output folder")
    s.add_argument("--names", help="comma-separated names in reading order")
    s.add_argument("--expect", type=int, help="exit 1 unless exactly N objects are found")
    s.add_argument("--expect-sha256", help="refuse to cut unless the sheet has this sha256")
    s.add_argument("--tolerance", type=int, default=24, help="background key tolerance 0-255 (24)")
    s.add_argument("--min-area", type=int, default=400, help="drop specks smaller than this, px (400)")
    s.add_argument("--hole-area", type=int, default=2500, help="punch enclosed background regions >= this, px (2500)")
    s.add_argument("--join", type=int, default=12, help="merge objects whose boxes are within this, px (12)")
    s.add_argument("--margin", type=int, default=8, help="transparent margin around each cut-out, px (8)")
    s.add_argument("--soft", type=float, default=1.0, help="edge blur radius, px (1.0; 0 = hard)")
    s.add_argument("--max-side", type=int, default=0, help="scale down so the longer side is at most this (0 = keep)")
    s.add_argument("--resample", choices=("lanczos", "nearest"), default="lanczos",
                   help="filter for --max-side scaling (lanczos; --pixel implies nearest)")
    s.add_argument("--pixel", action="store_true",
                   help="pixel art: --soft 0, hard alpha, whole-divisor nearest scaling, palette kept")
    s.add_argument("--force", action="store_true", help="replace cut-outs already in --out")
    hsub = sub.add_parser("hash", help="print the sha256 of a sheet")
    hsub.add_argument("sheet")
    hsub.add_argument("--root", default=".", help="game project root (default: current directory)")
    args = p.parse_args(argv)
    if args.cmd in ("split", "hash"):
        rooted = lambda q: q if os.path.isabs(q) else os.path.join(args.root, q)
        args.sheet_arg = args.sheet
        args.sheet = rooted(args.sheet)
        if args.cmd == "split":
            args.out = rooted(args.out)
    if args.cmd == "split":
        if args.pixel:
            args.soft = 0.0
            args.resample = "nearest"
        if not 0 <= args.tolerance <= 255:
            die("--tolerance must be 0-255")
        return cmd_split(args)
    if args.cmd == "hash":
        return cmd_hash(args)
    p.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
