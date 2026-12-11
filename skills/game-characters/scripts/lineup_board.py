#!/usr/bin/env python3
"""lineup_board.py - judge characters at real game size: lineup on light and dark ground plus silhouettes.

Purpose
    A 2k concept that looks great full size can turn to mush at sprite size, and cast members
    that differ only by outfit merge into one person. This script cuts each figure out of its
    approved image (alpha channel, or a flat light backdrop keyed from the corners), scales it
    to the real on-screen heights of the game, and draws one PNG board: for each height a strip
    on light ground, a strip on dark ground (use the map's darkest tone) and a strip of black
    silhouettes, all standing on one baseline. View the board at 100 % zoom.

Usage
    lineup_board.py --out BOARD.png [--root DIR] [--height 96 --height 36] [--view LABEL=N] [--crop LABEL=x,y,w,h]
                    [--rel LABEL=F] [--light "#EDEDED"] [--dark "#26303A"] [--tol 28] [--zoom 3] [--iou]
                    [--pixel] [--resample lanczos|nearest] [--json SUMMARY.json] LABEL=IMAGE [LABEL=IMAGE ...]

    LABEL=IMAGE       a figure to place, left to right in the given order
    --root DIR        game project root (default: current directory); relative image,
                      --out and --json paths resolve from it
    --height PX       target figure height in screen pixels (repeatable; default 96 and 36:
                      a hero on a 1920x1080 desktop and on an 844x390 phone)
    --view LABEL=N    take the N-th figure from the left of a multi-view sheet (1 = front view)
    --crop LABEL=...  crop the source first (x,y,w,h in source pixels)
    --rel LABEL=F     draw this figure F times the row height (e.g. 0.6 for a small enemy,
                      2.5 for a boss) so relative scale reads as in the game
    --tol N           backdrop key tolerance per channel, 0-255 (default 28)
    --zoom N          also draw the smallest height enlarged N times with nearest-neighbor
                      (labeled as enlarged; it is not real size)
    --pixel           pixel-art mode: nearest-neighbor only, integer scale factors (each
                      requested height is rounded down to a whole multiple or whole divisor
                      of the figure's source height; the factor is printed), alpha
                      thresholded at 128 (no soft edges); the board is a lossless PNG
    --resample M      lanczos (default) or nearest for the figure scaling; --pixel implies nearest
    --iou             print pairwise silhouette overlap (IoU) at the smallest height. A heuristic
                      only: a high value means two figures share a silhouette; it is not a pass/fail rule
    --json FILE       write a summary (sizes per figure and height, IoU matrix)

Inputs   PNG/WebP/JPEG images: cut-outs with alpha, or concepts on a flat light backdrop
Outputs  one PNG board; a summary on stdout; optional JSON
Depends  Python 3.9+, Pillow (pip install Pillow)
Exit     0 ok, 1 a figure could not be found (empty cut-out, view out of range), 2 usage error or Pillow missing
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import deque

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # pragma: no cover
    print("error: Pillow is required: python3 -m pip install Pillow", file=sys.stderr)
    sys.exit(2)

WORK_MAX = 800  # longest side of the working copy used for keying
LABEL_H = 14
MARGIN = 16
GAP = 14


class FigureError(Exception):
    pass


def parse_hex(value: str) -> tuple:
    v = value.lstrip("#")
    if len(v) != 6:
        raise argparse.ArgumentTypeError(f"color must be #RRGGBB, got {value}")
    return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))


def parse_pairs(items, what):
    out = {}
    for it in items or []:
        if "=" not in it:
            raise SystemExit(f"error: {what} needs LABEL=VALUE, got '{it}'")
        k, v = it.split("=", 1)
        out[k] = v
    return out


def dist(a, b) -> int:
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]), abs(a[2] - b[2]))


def corner_color(img: Image.Image) -> tuple:
    w, h = img.size
    s = max(2, min(8, w // 20, h // 20))
    samples = []
    for x0, y0 in ((0, 0), (w - s, 0), (0, h - s), (w - s, h - s)):
        for y in range(y0, y0 + s):
            for x in range(x0, x0 + s):
                samples.append(img.getpixel((x, y))[:3])
    samples.sort(key=lambda c: c[0] + c[1] + c[2])
    return samples[len(samples) // 2]


def key_mask(img: Image.Image, tol: int) -> list:
    """Return a flat list of booleans (True = figure) for an RGB(A) image."""
    w, h = img.size
    px = img.load()
    alpha_present = img.mode == "RGBA"
    if alpha_present:
        transparent = sum(1 for y in range(0, h, 4) for x in range(0, w, 4) if px[x, y][3] < 128)
        if transparent > (w // 4 + 1) * (h // 4 + 1) * 0.01:
            return [px[x, y][3] >= 128 for y in range(h) for x in range(w)]
    bg = corner_color(img)
    bgmask = [False] * (w * h)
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
        if bgmask[i] or dist(px[x, y], bg) > tol:
            continue
        bgmask[i] = True
        if x > 0:
            q.append((x - 1, y))
        if x < w - 1:
            q.append((x + 1, y))
        if y > 0:
            q.append((x, y - 1))
        if y < h - 1:
            q.append((x, y + 1))
    # enclosed patches (between arm and body) that match the backdrop closely
    tight = max(4, tol // 3)
    seen = [False] * (w * h)
    for start in range(w * h):
        if bgmask[start] or seen[start]:
            continue
        sx, sy = start % w, start // w
        if dist(px[sx, sy], bg) > tight:
            continue
        comp, q2 = [], deque([start])
        seen[start] = True
        while q2:
            i = q2.popleft()
            comp.append(i)
            x, y = i % w, i // w
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= nx < w and 0 <= ny < h:
                    j = ny * w + nx
                    if not seen[j] and not bgmask[j] and dist(px[nx, ny], bg) <= tight:
                        seen[j] = True
                        q2.append(j)
        if len(comp) >= 16:
            for i in comp:
                bgmask[i] = True
    return [not b for b in bgmask]


def column_runs(mask: list, w: int, h: int) -> list:
    cols = [any(mask[y * w + x] for y in range(h)) for x in range(w)]
    runs, start = [], None
    for x, on in enumerate(cols + [False]):
        if on and start is None:
            start = x
        elif not on and start is not None:
            runs.append([start, x])
            start = None
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] < 3:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    return [r for r in merged if r[1] - r[0] >= max(2, int(w * 0.02))]


def cut_figure(path: str, tol: int, view, crop) -> tuple:
    try:
        src = Image.open(path)
        src.load()
    except (OSError, ValueError) as exc:
        raise FigureError(f"cannot open {path}: {exc}")
    src = src.convert("RGBA") if src.mode in ("RGBA", "LA", "P") else src.convert("RGB")
    if crop:
        try:
            x, y, cw, ch = (int(v) for v in crop.split(","))
        except ValueError:
            raise FigureError(f"crop must be x,y,w,h, got '{crop}'")
        src = src.crop((x, y, x + cw, y + ch))
    W, H = src.size
    f = min(1.0, WORK_MAX / max(W, H))
    work = src.resize((max(1, round(W * f)), max(1, round(H * f))), Image.NEAREST) if f < 1 else src
    w, h = work.size
    mask = key_mask(work, tol)
    x0, x1 = 0, w
    runs = column_runs(mask, w, h)
    if not runs:
        raise FigureError(f"{path}: no figure found (check --tol or the backdrop)")
    if view:
        n = int(view)
        if n < 1 or n > len(runs):
            raise FigureError(f"{path}: view {n} requested, {len(runs)} figure(s) found")
        x0, x1 = runs[n - 1]
    rows = [y for y in range(h) if any(mask[y * w + x] for x in range(x0, x1))]
    y0, y1 = rows[0], rows[-1] + 1
    cols = [x for x in range(x0, x1) if any(mask[y * w + x] for y in range(y0, y1))]
    x0, x1 = cols[0], cols[-1] + 1
    m = Image.new("L", (x1 - x0, y1 - y0), 0)
    mp = m.load()
    for yy in range(y0, y1):
        for xx in range(x0, x1):
            if mask[yy * w + xx]:
                mp[xx - x0, yy - y0] = 255
    box = (round(x0 / f), round(y0 / f), min(W, round(x1 / f)), min(H, round(y1 / f)))
    region = src.crop(box).convert("RGBA")
    alpha = m.resize(region.size, Image.NEAREST)
    if src.mode == "RGBA":
        alpha = Image.composite(region.getchannel("A"), Image.new("L", region.size, 0), alpha)
    region.putalpha(alpha)
    return region, (box[2] - box[0], box[3] - box[1]), len(runs)


def scale_to(fig: Image.Image, height: int, resample: str = "lanczos") -> Image.Image:
    w, h = fig.size
    nw = max(1, round(w * height / h))
    if resample == "nearest":
        return fig.resize((nw, height), Image.NEAREST)
    return fig.convert("RGBa").resize((nw, height), Image.LANCZOS).convert("RGBA")


def pixel_scale(fig: Image.Image, height: int) -> tuple:
    """Integer nearest-neighbor scaling: (image, factor text). Up: whole multiple; down: whole divisor."""
    w, h = fig.size
    if height >= h:
        m = height // h
        return fig.resize((w * m, h * m), Image.NEAREST), f"x{m}"
    k = -(-h // height)  # ceil: the largest result that is not taller than requested
    return fig.resize((max(1, w // k), max(1, h // k)), Image.NEAREST), f"1/{k}"


def hard_alpha(fig: Image.Image) -> Image.Image:
    fig = fig.copy()
    fig.putalpha(fig.getchannel("A").point(lambda v: 255 if v >= 128 else 0))
    return fig


def silhouette(fig: Image.Image) -> Image.Image:
    a = fig.getchannel("A").point(lambda v: 255 if v >= 128 else 0)
    out = Image.new("RGBA", fig.size, (0, 0, 0, 0))
    out.paste((0, 0, 0, 255), (0, 0), a)
    return out


def iou(a: Image.Image, b: Image.Image) -> float:
    w = max(a.width, b.width)
    h = max(a.height, b.height)

    def place(img):
        canvas = Image.new("L", (w, h), 0)
        canvas.paste(img.getchannel("A").point(lambda v: 255 if v >= 128 else 0), ((w - img.width) // 2, h - img.height))
        return canvas.load()

    pa, pb = place(a), place(b)
    inter = union = 0
    for y in range(h):
        for x in range(w):
            ia, ib = pa[x, y] > 0, pb[x, y] > 0
            inter += ia and ib
            union += ia or ib
    return inter / union if union else 0.0


def draw_strip(board, draw, font, figs, labels, top, ground, height, label_color):
    x = MARGIN
    base = top + height
    draw.rectangle((0, top - 6, board.width, base + LABEL_H + 6), fill=ground)
    for fig, label in zip(figs, labels):
        board.alpha_composite(fig, (x, base - fig.height))
        draw.text((x, base + 2), label, fill=label_color, font=font)
        x += max(fig.width, len(label) * 6) + GAP


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Lineup board at real game size: light ground, dark ground, silhouettes.")
    ap.add_argument("figures", nargs="+", metavar="LABEL=IMAGE")
    ap.add_argument("--root", default=".", help="game project root (default: current directory)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--height", type=int, action="append", help="target height in px (repeatable; default 96 and 36)")
    ap.add_argument("--view", action="append", metavar="LABEL=N")
    ap.add_argument("--crop", action="append", metavar="LABEL=x,y,w,h")
    ap.add_argument("--rel", action="append", metavar="LABEL=F", help="relative height multiplier for one figure")
    ap.add_argument("--light", type=parse_hex, default=parse_hex("#EDEDED"))
    ap.add_argument("--dark", type=parse_hex, default=parse_hex("#26303A"))
    ap.add_argument("--tol", type=int, default=28)
    ap.add_argument("--zoom", type=int, default=0)
    ap.add_argument("--iou", action="store_true")
    ap.add_argument("--pixel", action="store_true", help="pixel art: nearest, integer factors, hard alpha")
    ap.add_argument("--resample", choices=("lanczos", "nearest"), default="lanczos",
                    help="figure scaling filter (default lanczos; --pixel implies nearest)")
    ap.add_argument("--json")
    args = ap.parse_args(argv)
    if args.pixel:
        args.resample = "nearest"

    def rooted(path):
        return path if not path or os.path.isabs(path) else os.path.join(args.root, path)

    args.out = rooted(args.out)
    args.json = rooted(args.json)
    if args.pixel and os.path.splitext(args.out)[1].lower() not in (".png", ".webp"):
        print("error: --pixel writes a lossless board: use a .png or .webp --out", file=sys.stderr)
        return 2
    heights = sorted(set(args.height or [96, 36]), reverse=True)
    if any(hh < 4 for hh in heights):
        print("error: heights must be at least 4 px", file=sys.stderr)
        return 2
    views = parse_pairs(args.view, "--view")
    crops = parse_pairs(args.crop, "--crop")
    try:
        rels = {k: float(v) for k, v in parse_pairs(args.rel, "--rel").items()}
    except ValueError:
        print("error: --rel needs LABEL=number", file=sys.stderr)
        return 2
    entries = []
    for item in args.figures:
        if "=" not in item:
            print(f"error: figure needs LABEL=IMAGE, got '{item}'", file=sys.stderr)
            return 2
        label, path = item.split("=", 1)
        entries.append((label, rooted(path)))
    labels = [e[0] for e in entries]
    for k in list(views) + list(crops) + list(rels):
        if k not in labels:
            print(f"error: --view/--crop/--rel names unknown label '{k}'", file=sys.stderr)
            return 2

    figures, summary = [], {"heights": heights, "figures": []}
    failed = False
    for label, path in entries:
        try:
            fig, src_size, nviews = cut_figure(path, args.tol, views.get(label), crops.get(label))
        except FigureError as exc:
            print(f"ERROR {label}: {exc}")
            failed = True
            continue
        if args.pixel:
            fig = hard_alpha(fig)
        figures.append((label, fig))
        row = {"label": label, "source": path, "view": int(views.get(label, 0)) or None,
               "figures_in_source": nviews, "source_px": list(src_size),
               "aspect_w_over_h": round(src_size[0] / src_size[1], 3), "at_height": {},
               "relative_height": rels.get(label, 1.0)}
        summary["figures"].append(row)
    if failed or not figures:
        return 1

    font = ImageFont.load_default()
    scaled = {}
    for hh in heights:
        scaled[hh] = []
        for (lbl, f), row in zip(figures, summary["figures"]):
            th = max(4, round(hh * rels.get(lbl, 1.0)))
            if args.pixel:
                img, factor = pixel_scale(f, th)
                row.setdefault("pixel_factor", {})[str(hh)] = factor
            else:
                img = scale_to(f, th, args.resample)
            row["at_height"][str(hh)] = [img.width, img.height]
            scaled[hh].append(img)
    summary["pixel"] = bool(args.pixel)
    row_h = {hh: max(f.height for f in scaled[hh]) for hh in heights}
    names = [lbl for lbl, _ in figures]
    widths = [sum(max(f.width, len(n) * 6) + GAP for f, n in zip(scaled[hh], names)) for hh in heights]
    zoom_h = heights[-1] * args.zoom if args.zoom > 1 else 0
    if zoom_h:
        zoomed = [f.resize((f.width * args.zoom, f.height * args.zoom), Image.NEAREST) for f in scaled[heights[-1]]]
        widths.append(sum(max(f.width, len(n) * 6) + GAP for f, n in zip(zoomed, names)))
    board_w = max(widths + [360]) + 2 * MARGIN
    strip_h = lambda hh: hh + LABEL_H + 12 + 8  # noqa: E731
    if zoom_h:
        zoom_h = max(f.height for f in zoomed)
    board_h = MARGIN + 18 + sum(18 + 3 * strip_h(row_h[hh]) for hh in heights) + (18 + strip_h(zoom_h) if zoom_h else 0) + MARGIN
    board = Image.new("RGBA", (board_w, board_h), (255, 255, 255, 255))
    draw = ImageDraw.Draw(board)
    draw.text((MARGIN, MARGIN), "Lineup at real size - view this image at 100 % zoom", fill=(0, 0, 0), font=font)
    y = MARGIN + 18
    for hh in heights:
        draw.text((MARGIN, y), f"row height {hh} px: light ground / dark ground / silhouettes", fill=(0, 0, 0), font=font)
        y += 18 + 6
        rh = row_h[hh]
        draw_strip(board, draw, font, scaled[hh], names, y, args.light + (255,), rh, (40, 40, 40))
        y += strip_h(rh)
        draw_strip(board, draw, font, scaled[hh], names, y, args.dark + (255,), rh, (230, 230, 230))
        y += strip_h(rh)
        draw_strip(board, draw, font, [silhouette(f) for f in scaled[hh]], names, y, (255, 255, 255, 255), rh, (40, 40, 40))
        y += strip_h(rh) - 6
    if zoom_h:
        draw.text((MARGIN, y), f"{heights[-1]} px enlarged x{args.zoom} (NOT real size)", fill=(160, 0, 0), font=font)
        y += 18 + 6
        draw_strip(board, draw, font, zoomed, names, y, args.light + (255,), zoom_h, (40, 40, 40))

    out_dir = os.path.dirname(os.path.abspath(args.out))
    os.makedirs(out_dir, exist_ok=True)
    ext = os.path.splitext(args.out)[1].lower()
    if ext == ".webp":
        board.convert("RGB").save(args.out, lossless=True)
    else:
        board.convert("RGB").save(args.out)
    print(f"wrote {args.out} ({board_w}x{board_h}); view at 100 %")
    for row in summary["figures"]:
        sizes = ", ".join(f"{v[0]}x{v[1]}" for v in row["at_height"].values())
        view = f" view {row['view']} of {row['figures_in_source']}" if row["view"] else f" ({row['figures_in_source']} figure(s) in source)"
        factors = f"; pixel factors {', '.join(row['pixel_factor'].values())}" if "pixel_factor" in row else ""
        print(f"  {row['label']}: source {row['source_px'][0]}x{row['source_px'][1]}{view}; on screen {sizes}{factors}")

    if args.iou and len(figures) > 1:
        small = scaled[heights[-1]]
        matrix = {}
        print(f"silhouette IoU at {heights[-1]} px (heuristic, not a pass/fail rule; high = similar shapes):")
        for i in range(len(small)):
            for j in range(i + 1, len(small)):
                v = round(iou(small[i], small[j]), 3)
                matrix[f"{names[i]}~{names[j]}"] = v
                print(f"  {names[i]} ~ {names[j]}: {v}")
        summary["silhouette_iou"] = matrix
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(summary, fh, indent=2, sort_keys=True)
            fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
