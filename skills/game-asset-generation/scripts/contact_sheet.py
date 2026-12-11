#!/usr/bin/env python3
"""contact_sheet.py - labeled contact sheets, real-size strips and silhouette lineups.

Purpose
    Show many generated images at once, the moment they exist, so the user (and the agent)
    can judge them together: a labeled grid of takes; a real-size strip that scales every
    image to its in-game height on light and dark ground (judge at game size, not at 2k);
    a silhouette lineup that turns every figure into a black shape at one height (judge
    readability and distinctness of a cast). The agent then opens the PNG with its Read
    tool so it renders inline in the chat.

Usage
    contact_sheet.py grid  OUT.png INPUT... [--cols 4] [--cell 256] [--title T] [--log docs/generation-log.jsonl]
    contact_sheet.py strip OUT.png INPUT... [--heights 100,36] [--grounds "#efeae0,#252a33"]
    contact_sheet.py silhouette OUT.png INPUT... [--height 120] [--tolerance 24]
    INPUT is an image file or a folder (its images are taken in name order).
    Every mode takes --root DIR (game project root, default "."); all paths resolve from it.
    Every mode takes --pixel (pixel art) and --resample lanczos|nearest.

Details
    grid        Each image fit into a square cell over a checkerboard (shows alpha), label
                under it: file name, plus job id and verdict when --log is given.
    strip       Every image scaled (aspect kept) to each height in --heights on each ground
                color, at 1:1 pixels: view the PNG at 100 % to see true game size.
                --dpr 2 renders at double density for a Retina screen.
    silhouette  Every image becomes a black shape at --height px on white, side by side.
                Uses the alpha channel; images without alpha are keyed by flooding from the
                border through pixels close to the corner color (--tolerance, 0-255).
    --pixel     Pixel art: nearest-neighbor resampling, integer scale factors only (a cell
                or height is rounded down to the nearest whole multiple or whole divisor of
                the image; strip labels print the factor, e.g. "100 px (x4 = 96)"), alpha
                thresholded to hard edges, lossless output (.png, or .webp written
                lossless; other formats are refused). Use it whenever the art bible says
                pixel art.
    --resample  lanczos (default) or nearest; --pixel implies nearest.

Outputs
    One PNG (deterministic for the same inputs and options). Prints the path and size.

Dependencies
    Python 3.9+ and Pillow (pip install Pillow). No network.

Exit codes
    0 written; 2 usage error or unreadable input; 3 Pillow missing.
"""

import argparse
import json
import os
import sys
from collections import deque

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # pragma: no cover
    sys.stderr.write("contact_sheet: Pillow is required: python3 -m pip install Pillow\n")
    sys.exit(3)

IMG_EXT = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".tif", ".tiff", ".avif")


def die(msg):
    sys.stderr.write("contact_sheet: %s\n" % msg)
    sys.exit(2)


def collect(inputs):
    files = []
    for p in inputs:
        if os.path.isdir(p):
            for fn in sorted(os.listdir(p)):
                if fn.lower().endswith(IMG_EXT) and not fn.startswith("."):
                    files.append(os.path.join(p, fn))
        elif os.path.isfile(p):
            files.append(p)
        else:
            die("not found: %s" % p)
    if not files:
        die("no images among the inputs")
    return files


def load(path):
    try:
        im = Image.open(path)
        im.load()
    except Exception as exc:  # noqa: BLE001 - report any decoder error the same way
        die("cannot read %s (%s)" % (path, exc))
    if getattr(im, "is_animated", False):
        im.seek(0)
    return im.convert("RGBA")


def font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # Pillow < 10.1
        return ImageFont.load_default()


def parse_color(text):
    t = text.strip().lstrip("#")
    if len(t) == 3:
        t = "".join(c * 2 for c in t)
    if len(t) != 6:
        die("color must be #rrggbb: %s" % text)
    return tuple(int(t[i:i + 2], 16) for i in (0, 2, 4))


def checker(w, h, step=12):
    bg = Image.new("RGB", (w, h), (236, 236, 236))
    d = ImageDraw.Draw(bg)
    for y in range(0, h, step):
        for x in range(0, w, step):
            if (x // step + y // step) % 2:
                d.rectangle((x, y, x + step - 1, y + step - 1), fill=(214, 214, 214))
    return bg


MODE = {"pixel": False, "resample": Image.LANCZOS}


def int_factor(src, target):
    """Pixel mode: whole multiple (>= 1) or whole divisor of src not above target. Returns (num, den)."""
    if target >= src:
        return target // src, 1
    return 1, -(-src // target)


def factor_label(f):
    return "x%d" % f[0] if f[1] == 1 else "/%d" % f[1]


def pixel_resize(im, f):
    out = im.resize((max(1, im.width * f[0] // f[1]), max(1, im.height * f[0] // f[1])), Image.NEAREST)
    if out.mode == "RGBA":
        out.putalpha(out.getchannel("A").point(lambda a: 255 if a >= 128 else 0))
    return out


def fit(im, w, h):
    if MODE["pixel"]:
        fw, fh = int_factor(im.width, w), int_factor(im.height, h)
        return pixel_resize(im, min(fw, fh, key=lambda f: f[0] / f[1]))
    s = min(w / im.width, h / im.height)
    return im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), MODE["resample"])


def scale_to_height(im, h):
    if MODE["pixel"]:
        return pixel_resize(im, int_factor(im.height, h))
    return im.resize((max(1, round(im.width * h / im.height)), h), MODE["resample"])


def log_labels(log_path, root):
    labels = {}
    if not log_path or not os.path.exists(log_path):
        return labels
    with open(log_path, "r", encoding="utf-8") as fh:
        for line in fh:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            o = r.get("output")
            if o:
                labels[os.path.normpath(os.path.join(root, o))] = "%s %s" % (r.get("job_id", ""), r.get("verdict", ""))
    return labels


def text_w(draw, s, f):
    try:
        return draw.textlength(s, font=f)
    except AttributeError:  # very old Pillow
        return f.getsize(s)[0]


def clip_text(draw, s, f, maxw):
    if text_w(draw, s, f) <= maxw:
        return s
    while s and text_w(draw, s + "...", f) > maxw:
        s = s[:-1]
    return s + "..."


def title_bar(sheet_w, title, f):
    if not title:
        return None
    bar = Image.new("RGB", (sheet_w, 30), (250, 249, 246))
    ImageDraw.Draw(bar).text((10, 8), title, fill=(30, 30, 30), font=f)
    return bar


def stack(top, body):
    if top is None:
        return body
    out = Image.new("RGB", (body.width, top.height + body.height), (255, 255, 255))
    out.paste(top, (0, 0))
    out.paste(body, (0, top.height))
    return out


def cmd_grid(args, files):
    cols = max(1, min(args.cols, len(files)))
    rows = (len(files) + cols - 1) // cols
    cell, pad, lab = args.cell, 10, 32
    f = font(12)
    extra = log_labels(args.log, args.root)
    sheet = Image.new("RGB", (cols * (cell + pad) + pad, rows * (cell + lab + pad) + pad), parse_color(args.bg))
    d = ImageDraw.Draw(sheet)
    for i, path in enumerate(files):
        im = load(path)
        x = pad + (i % cols) * (cell + pad)
        y = pad + (i // cols) * (cell + lab + pad)
        tile = checker(cell, cell)
        th = fit(im, cell, cell)
        tile.paste(th, ((cell - th.width) // 2, (cell - th.height) // 2), th)
        sheet.paste(tile, (x, y))
        name = "%d. %s" % (i + 1, os.path.basename(path))
        d.text((x, y + cell + 3), clip_text(d, name, f, cell), fill=(25, 25, 25), font=f)
        sub = "%dx%d" % (im.width, im.height)
        tag = extra.get(os.path.normpath(os.path.abspath(path))) or extra.get(os.path.normpath(path))
        if tag:
            sub += "  " + tag
        d.text((x, y + cell + 17), clip_text(d, sub, f, cell), fill=(95, 95, 95), font=f)
    return stack(title_bar(sheet.width, args.title, font(15)), sheet)


def cmd_strip(args, files):
    heights = [int(h) for h in args.heights.split(",") if h.strip()]
    if not heights:
        die("--heights needs at least one number")
    dpr = max(1, args.dpr)
    grounds = [parse_color(c) for c in args.grounds.split(",")]
    f = font(11 * dpr)
    gap, lab = 12 * dpr, 16 * dpr
    images = [load(p) for p in files]
    # one band per ground; inside a band: for each height, all images side by side
    bands = []
    for g in grounds:
        pieces = []
        for h in heights:
            hh = h * dpr
            scaled = [scale_to_height(im, hh) for im in images]
            w = sum(s.width for s in scaled) + gap * (len(scaled) + 1)
            block = Image.new("RGB", (w, hh + lab + gap), g)
            x = gap
            for s in scaled:
                block.paste(s, (x, gap // 2), s)
                x += s.width + gap
            lum = sum(g) / 3
            label = "%d px" % h
            if MODE["pixel"]:
                label += " (%s)" % ", ".join(sorted({"%s = %d" % (factor_label(int_factor(im.height, hh)), sc.height)
                                                    for im, sc in zip(images, scaled)}))
            ImageDraw.Draw(block).text((gap, hh + gap // 2 + 2), label,
                                       fill=(20, 20, 20) if lum > 128 else (235, 235, 235), font=f)
            pieces.append(block)
        bw = sum(p.width for p in pieces)
        band = Image.new("RGB", (bw, max(p.height for p in pieces)), g)
        x = 0
        for p in pieces:
            band.paste(p, (x, band.height - p.height))
            x += p.width
        bands.append(band)
    w = max(b.width for b in bands)
    sheet = Image.new("RGB", (w, sum(b.height for b in bands)), grounds[-1])
    y = 0
    for b, g in zip(bands, grounds):
        row = Image.new("RGB", (w, b.height), g)
        row.paste(b, (0, 0))
        sheet.paste(row, (0, y))
        y += b.height
    names = "  |  ".join("%d. %s" % (i + 1, os.path.basename(p)) for i, p in enumerate(files))
    title = (args.title + " - " if args.title else "") + "order: " + names
    return stack(title_bar(sheet.width, title if dpr == 1 else None, font(12)), sheet)


def silhouette_mask(im, tolerance):
    """Return an 'L' mask (255 = figure)."""
    alpha = im.getchannel("A")
    lo, hi = alpha.getextrema()
    if lo < 250:  # real transparency present
        return alpha.point(lambda a: 255 if a >= 128 else 0)
    rgb = im.convert("RGB")
    w, h = rgb.size
    px = rgb.load()
    corners = [px[0, 0], px[w - 1, 0], px[0, h - 1], px[w - 1, h - 1]]
    key = tuple(sorted(c[i] for c in corners)[1] for i in range(3))

    def near(p):
        return max(abs(p[0] - key[0]), abs(p[1] - key[1]), abs(p[2] - key[2])) <= tolerance

    bg = bytearray(w * h)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if not bg[y * w + x] and near(px[x, y]):
                bg[y * w + x] = 1
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if not bg[y * w + x] and near(px[x, y]):
                bg[y * w + x] = 1
                q.append((x, y))
    while q:
        x, y = q.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h and not bg[ny * w + nx] and near(px[nx, ny]):
                bg[ny * w + nx] = 1
                q.append((nx, ny))
    mask = Image.frombytes("L", (w, h), bytes(0 if b else 255 for b in bg))
    return mask


def cmd_silhouette(args, files):
    h = args.height
    work_h = max(h * 2, 160)  # key at a modest size: fast and stable
    gap, lab = 14, 18
    f = font(11)
    shapes = []
    for p in files:
        im = load(p)
        im = scale_to_height(im, min(work_h, im.height)) if im.height > work_h else im
        mask = silhouette_mask(im, args.tolerance)
        box = mask.getbbox()
        if box:
            mask = mask.crop(box)
        mask = scale_to_height(mask.convert("L"), h).point(lambda a: 255 if a >= 128 else 0)
        shapes.append(mask)
    colw = [max(s.width, 90) for s in shapes]
    w = sum(colw) + gap * (len(shapes) + 1)
    sheet = Image.new("RGB", (w, h + lab + gap), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    x = gap
    black = Image.new("RGB", (1, 1), (0, 0, 0))
    for i, (s, p, cw) in enumerate(zip(shapes, files, colw)):
        sheet.paste(black.resize(s.size), (x + (cw - s.width) // 2, gap // 2), s)
        d.text((x, h + gap // 2 + 3), clip_text(d, "%d. %s" % (i + 1, os.path.basename(p)), f, cw),
               fill=(60, 60, 60), font=f)
        x += cw + gap
    return stack(title_bar(sheet.width, args.title, font(13)), sheet)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Labeled contact sheets, real-size strips and silhouette lineups (Pillow).",
                                 epilog="Open the PNG with the Read tool so it renders inline for the user.")
    sub = ap.add_subparsers(dest="mode")
    for name in ("grid", "strip", "silhouette"):
        p = sub.add_parser(name)
        p.add_argument("out")
        p.add_argument("inputs", nargs="+")
        p.add_argument("--title", default="")
        p.add_argument("--root", default=".", help="game project root; OUT, INPUT and log paths resolve from it")
        p.add_argument("--pixel", action="store_true",
                       help="pixel art: nearest-neighbor, integer scale factors, hard alpha, lossless output")
        p.add_argument("--resample", choices=["lanczos", "nearest"], default="lanczos",
                       help="resampling (default lanczos; --pixel implies nearest)")
        if name == "grid":
            p.add_argument("--cols", type=int, default=4)
            p.add_argument("--cell", type=int, default=256)
            p.add_argument("--bg", default="#f4f3ef")
            p.add_argument("--log", help="generation log: adds job id and verdict to labels")
        if name == "strip":
            p.add_argument("--heights", default="100,36", help="in-game heights in CSS px, comma-separated")
            p.add_argument("--grounds", default="#efeae0,#252a33", help="ground colors, comma-separated")
            p.add_argument("--dpr", type=int, default=1, help="device pixel ratio to render at (1 or 2)")
        if name == "silhouette":
            p.add_argument("--height", type=int, default=120)
            p.add_argument("--tolerance", type=int, default=24, help="color distance for background keying, 0-255")
    args = ap.parse_args(argv)
    if not args.mode:
        ap.print_help()
        return 2
    try:
        os.chdir(args.root)
    except OSError as exc:
        die("cannot use --root %s: %s" % (args.root, exc.strerror))
    args.root = "."
    MODE["pixel"] = args.pixel
    MODE["resample"] = Image.NEAREST if (args.pixel or args.resample == "nearest") else Image.LANCZOS
    ext = os.path.splitext(args.out)[1].lower()
    if args.pixel and ext not in (".png", ".webp"):
        die("--pixel writes lossless output only: name OUT .png or .webp")
    files = collect(args.inputs)
    sheet = {"grid": cmd_grid, "strip": cmd_strip, "silhouette": cmd_silhouette}[args.mode](args, files)
    out_dir = os.path.dirname(os.path.abspath(args.out))
    os.makedirs(out_dir, exist_ok=True)
    if ext == ".webp":
        sheet.save(args.out, lossless=True) if args.pixel else sheet.save(args.out)
    else:
        sheet.save(args.out, optimize=False)
    print("wrote %s (%dx%d, %d images, mode %s)" % (args.out, sheet.width, sheet.height, len(files), args.mode))
    return 0


if __name__ == "__main__":
    sys.exit(main())
