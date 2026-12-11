#!/usr/bin/env python3
"""
size_board.py - judge images at their real in-game size: the readability board.

Purpose
  Concept images that look great at 2k turn to mush at sprite size: thin and
  dark details vanish, similar enemies merge, a dark coat disappears on a dark
  map. This script builds one PNG board per call so the user and the
  game-art-reviewer agent judge every candidate the way the player will see it:
    row per candidate: the image (capped preview), then the trimmed figure
    scaled to each target height on a light and on a dark ground, then its
    black silhouette at the smallest target height;
    last row: a lineup - all candidates plus the approved images (--lineup),
    scaled to one target height, standing on one ground line.
  It also prints, per candidate and target height, the figure-vs-ground
  luminance contrast and warns when a figure nearly vanishes on a ground.

  Figures are found from the alpha channel; for opaque images the flat
  backdrop is keyed out by flooding from the border through pixels close to
  the corner color (works for concepts generated on a plain light backdrop).

Usage
  size_board.py IMG[@H] [IMG[@H] ...] --heights 100,36 --out art/review/board.png
                [--lineup approved.png[@H] ...] [--lineup-height 100]
                [--light #EDE8DF] [--dark #1E2430] [--key auto|alpha|none|#RRGGBB]
                [--tolerance 28] [--preview 360] [--json report.json] [--force] [--root DIR]
                [--pixel] [--resample lanczos|nearest]

  --heights  on-screen heights in px to test: e.g. 100 (hero at 1080p desktop)
             and 36 (hero on an 844x390 phone). Use the sizes from the art bible.
  @H         optional per-image lineup height in px, so a small robot gull stands at
             40 px next to a 100 px keeper (default: --lineup-height, else the largest --heights).
  --key      auto (default): alpha if the image has transparency, else corner flood.
  --force    allow overwriting the board (boards are review evidence; prefer new names).
  --root     game project root (default: current directory); image and output paths resolve from it.
  --pixel    pixel art: nearest-neighbor resampling, integer scale factors only (each
             requested height is rounded down to the nearest whole multiple or whole
             divisor of the figure's height; the factor is printed and written to
             --json), alpha thresholded to hard edges, no smoothing anywhere on the
             board. Use it whenever the art bible says pixel art.
  --resample lanczos (default) or nearest; --pixel implies nearest.
  The board itself is always a lossless PNG.

Deps     Python 3.9+, Pillow (pip install Pillow).
Exit     0 board written (warnings may be printed); 1 refused overwrite or no figure found;
         2 usage, file or dependency error.
"""
import argparse
import json
import os
import re
import sys
from collections import deque

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.stderr.write("size_board.py: Pillow is required: pip install Pillow\n")
    sys.exit(2)

WORK_MAX = 1024


def hex_rgb(h):
    m = re.fullmatch(r"#?([0-9A-Fa-f]{6})", h.strip())
    if not m:
        raise ValueError("bad color %r" % h)
    v = m.group(1)
    return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))


def lum(c):
    def ch(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(c[0]) + 0.7152 * ch(c[1]) + 0.0722 * ch(c[2])


def contrast(a, b):
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def int_factor(src, target):
    """Pixel mode: whole multiple (>= 1) or whole divisor of src not above target. Returns (num, den)."""
    if target >= src:
        return target // src, 1
    return 1, -(-src // target)  # ceil: the result never exceeds the target


def factor_label(f):
    return "x%d" % f[0] if f[1] == 1 else "/%d" % f[1]


def resize_by(im, f):
    return im.resize((max(1, im.width * f[0] // f[1]), max(1, im.height * f[0] // f[1])), Image.NEAREST)


def hard_alpha(im):
    a = im.getchannel("A").point(lambda v: 255 if v >= 128 else 0)
    im = im.copy()
    im.putalpha(a)
    return im


def load_figure(path, key, tol, pixel=False):
    """Return an RGBA image trimmed to the figure, plus a note on how it was keyed."""
    im = Image.open(path)
    im.load()
    im = im.convert("RGBA")
    if max(im.size) > WORK_MAX:
        if pixel:
            im = resize_by(im, (1, -(-max(im.size) // WORK_MAX)))
        else:
            s = WORK_MAX / float(max(im.size))
            im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    alpha = im.getchannel("A")
    has_alpha = alpha.getextrema()[0] < 250
    note = "alpha"
    if key == "none":
        note = "none"
    elif key == "alpha" or (key == "auto" and has_alpha):
        note = "alpha"
    else:
        px = im.load()
        w, h = im.size
        if key.startswith("#"):
            bg = hex_rgb(key)
        else:
            corners = [px[0, 0][:3], px[w - 1, 0][:3], px[0, h - 1][:3], px[w - 1, h - 1][:3]]
            bg = tuple(sorted(c[i] for c in corners)[1] for i in range(3))
        def close(c):
            return abs(c[0] - bg[0]) <= tol and abs(c[1] - bg[1]) <= tol and abs(c[2] - bg[2]) <= tol
        seen = bytearray(w * h)
        q = deque()
        for x in range(w):
            for y in (0, h - 1):
                q.append((x, y))
        for y in range(h):
            for x in (0, w - 1):
                q.append((x, y))
        while q:
            x, y = q.popleft()
            i = y * w + x
            if seen[i]:
                continue
            seen[i] = 1
            c = px[x, y]
            if c[3] < 16 or close(c):
                px[x, y] = (c[0], c[1], c[2], 0)
                if x > 0:
                    q.append((x - 1, y))
                if x < w - 1:
                    q.append((x + 1, y))
                if y > 0:
                    q.append((x, y - 1))
                if y < h - 1:
                    q.append((x, y + 1))
        note = "keyed %s" % ("#%02X%02X%02X" % bg)
    bbox = im.getchannel("A").point(lambda a: 255 if a > 24 else 0).getbbox()
    if not bbox:
        return None, note
    return im.crop(bbox), note


MODE = {"pixel": False, "resample": Image.LANCZOS}


def scale_to_h(im, h):
    """Scale a figure to height h; in pixel mode by a whole factor (the result may be shorter than h)."""
    if MODE["pixel"]:
        return hard_alpha(resize_by(im, int_factor(im.height, h)))
    s = h / float(im.height)
    return im.resize((max(1, int(round(im.width * s))), h), MODE["resample"])


def preview_of(path, size):
    im = Image.open(path).convert("RGBA")
    if MODE["pixel"]:
        return resize_by(im, int_factor(max(im.size), size))
    im.thumbnail((size, size), MODE["resample"])
    return im


def silhouette(im):
    a = im.getchannel("A").point(lambda v: 255 if v > 96 else 0)
    black = Image.new("RGBA", im.size, (0, 0, 0, 255))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(black, (0, 0), a)
    return out


def mean_rgb(im):
    px = list(im.getdata())
    tot = [0, 0, 0]
    n = 0
    for r, g, b, a in px:
        if a > 128:
            tot[0] += r
            tot[1] += g
            tot[2] += b
            n += 1
    return tuple(t / n for t in tot) if n else (0, 0, 0)


def main():
    ap = argparse.ArgumentParser(description="Build an at-real-size readability board.")
    ap.add_argument("images", nargs="+")
    ap.add_argument("--heights", default="100,36")
    ap.add_argument("--out", required=True)
    ap.add_argument("--lineup", nargs="*", default=[])
    ap.add_argument("--lineup-height", type=int)
    ap.add_argument("--light", default="#EDE8DF")
    ap.add_argument("--dark", default="#1E2430")
    ap.add_argument("--key", default="auto")
    ap.add_argument("--tolerance", type=int, default=28)
    ap.add_argument("--preview", type=int, default=360)
    ap.add_argument("--json")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--root", default=".", help="game project root; relative paths resolve from it (default: .)")
    ap.add_argument("--pixel", action="store_true",
                    help="pixel art: nearest-neighbor, integer scale factors only, hard alpha edges")
    ap.add_argument("--resample", choices=["lanczos", "nearest"], default="lanczos",
                    help="resampling for non-pixel boards (default lanczos; --pixel implies nearest)")
    a = ap.parse_args()
    MODE["pixel"] = a.pixel
    MODE["resample"] = Image.NEAREST if (a.pixel or a.resample == "nearest") else Image.LANCZOS
    try:
        os.chdir(a.root)
    except OSError as exc:
        sys.stderr.write("size_board.py: cannot use --root %s: %s\n" % (a.root, exc.strerror))
        return 2
    try:
        heights = sorted({int(x) for x in a.heights.split(",") if x.strip()}, reverse=True)
        light, dark = hex_rgb(a.light), hex_rgb(a.dark)
        if a.key not in ("auto", "alpha", "none"):
            hex_rgb(a.key)
    except ValueError as exc:
        sys.stderr.write("size_board.py: %s\n" % exc)
        return 2
    if not heights or min(heights) < 4:
        sys.stderr.write("size_board.py: --heights must be positive pixel heights\n")
        return 2
    if os.path.exists(a.out) and not a.force:
        sys.stderr.write("size_board.py: %s exists; choose a new name or pass --force\n" % a.out)
        return 1
    def split_at(spec):
        m = re.fullmatch(r"(.+?)@(\d+)", spec)
        return (m.group(1), int(m.group(2))) if m else (spec, None)
    cand = [split_at(x) for x in a.images]
    lus = [split_at(x) for x in a.lineup]
    a.images = [p for p, _ in cand]
    a.lineup = [p for p, _ in lus]
    figs, report, warns = [], [], []
    for p in a.images + a.lineup:
        if not os.path.isfile(p):
            sys.stderr.write("size_board.py: no such file %s\n" % p)
            return 2
    for p in a.images:
        fig, note = load_figure(p, a.key, a.tolerance, a.pixel)
        if fig is None:
            sys.stderr.write("size_board.py: no figure found in %s (try --key none or a lower --tolerance)\n" % p)
            return 1
        figs.append((p, fig, note))
    lineup = []
    for (p, lh_own) in lus:
        fig, note = load_figure(p, a.key, a.tolerance, a.pixel)
        if fig is not None:
            lineup.append((p, fig, lh_own))
    font = ImageFont.load_default()
    pad, label_h = 16, 16
    cell_w = lambda f, h: int(round(f.width * h / float(f.height)))
    rows = []
    for p, fig, note in figs:
        prev = preview_of(p, a.preview)
        parts = [("preview %dx%d" % Image.open(p).size, prev, None)]
        entry = {"file": p, "key": note, "aspect": round(fig.width / float(fig.height), 3), "sizes": []}
        fill = mean_rgb(scale_to_h(fig, min(heights)))
        for h in heights:
            sf = scale_to_h(fig, h)
            tag = ("%dpx (%s=%dpx)" % (h, factor_label(int_factor(fig.height, h)), sf.height)) if a.pixel else "%dpx" % h
            for gname, g in (("light", light), ("dark", dark)):
                parts.append(("%s %s" % (tag, gname), sf, g))
            c_l, c_d = contrast(fill, light), contrast(fill, dark)
            size = {"height": h, "width": sf.width,
                    "contrast_light": round(c_l, 2), "contrast_dark": round(c_d, 2)}
            if a.pixel:
                size.update({"factor": factor_label(int_factor(fig.height, h)), "actual_height": sf.height})
            entry["sizes"].append(size)
        sil = silhouette(scale_to_h(fig, min(heights)))
        parts.append(("silhouette %dpx" % min(heights), sil, (255, 255, 255)))
        c_l, c_d = contrast(fill, light), contrast(fill, dark)
        for gname, cval in (("light", c_l), ("dark", c_d)):
            if cval < 1.5:
                warns.append("%s: mean figure color nearly matches the %s ground (contrast %.2f) - "
                             "check it on the real map colors" % (os.path.basename(p), gname, cval))
        report.append(entry)
        rows.append(parts)
    lh = a.lineup_height or heights[0]
    lineup_figs = [(os.path.basename(p), scale_to_h(f, own or lh)) for (p, f, _), (_, own) in zip(figs, cand)] + \
                  [("approved: " + os.path.basename(p), scale_to_h(f, own or lh)) for p, f, own in lineup]
    lh = max(im.height for _, im in lineup_figs)
    row_h = [max(im.height for _, im, _ in r) + label_h + pad for r in rows]
    cw = lambda im, label: max(im.width, 6 * len(label) + 4)
    row_w = [sum(cw(im, lab) + pad for lab, im, _ in r) + pad for r in rows]
    lu_w = sum(cw(im, n[:24]) + 2 * pad for n, im in lineup_figs) + pad
    W = max(row_w + [lu_w, 480])
    H = sum(row_h) + lh + 3 * label_h + 3 * pad + 24
    board = Image.new("RGB", (W, H), (250, 250, 250))
    d = ImageDraw.Draw(board)
    y = pad
    for parts, rh in zip(rows, row_h):
        x = pad
        base = y + rh - label_h - pad          # shared ground line of the row
        for label, im, ground in parts:
            top = base - im.height
            if ground is not None:
                d.rectangle([x - 4, top - 4, x + im.width + 4, base + 4], fill=ground)
            board.paste(im, (x, top), im)
            d.text((x, base + 6), label, fill=(40, 40, 40), font=font)
            x += cw(im, label) + pad
        y += rh
    d.text((pad, y), "lineup, tallest %dpx (candidates first, then approved cast)" % lh, fill=(40, 40, 40), font=font)
    y += label_h + 4
    gy = y + lh
    d.rectangle([0, y - 4, W, gy + 4], fill=light)
    d.line([0, gy, W, gy], fill=(120, 120, 120))
    x = pad
    for name, im in lineup_figs:
        board.paste(im, (x + pad // 2, gy - im.height), im)
        d.text((x, gy + 8), name[:24], fill=(40, 40, 40), font=font)
        x += cw(im, name[:24]) + 2 * pad
    od = os.path.dirname(a.out)
    if od:
        os.makedirs(od, exist_ok=True)
    board.save(a.out)
    print("wrote %s (%dx%d): %d candidates, %d approved in lineup, heights %s" % (
        a.out, W, H, len(figs), len(lineup), ",".join(map(str, heights))))
    for e in report:
        s = "; ".join("%dpx%s w%d contrast L%.2f D%.2f" % (
            z["height"], (" %s=%dpx" % (z["factor"], z["actual_height"])) if "factor" in z else "",
            z["width"], z["contrast_light"], z["contrast_dark"]) for z in e["sizes"])
        print("  %s [%s] %s" % (os.path.basename(e["file"]), e["key"], s))
    for w in warns:
        print("WARN  %s" % w)
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump({"board": a.out, "candidates": report, "warnings": warns}, fh, indent=2)
            fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
