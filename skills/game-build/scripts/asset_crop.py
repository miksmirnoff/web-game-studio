#!/usr/bin/env python3
"""asset_crop.py - turn approved concept images into game-ready cut-outs, sprites and avatars.

Part of the web-game-studio plugin, skill game-build.

Purpose
  Deterministic, free post-processing of approved concept art. Image models cannot
  deliver consistent transparency, scale or framing; this script does it the same way
  every time, so a regenerated or replaced image is processed identically.

Subcommands
  cutout   Remove a flat light backdrop: flood from the image border through light,
           colorless pixels (never a plain color key, which eats white clothes),
           remove enclosed backdrop-colored holes above a minimum area, soften the
           light fringe. Optional trim and resize to a display height.
  trim     Frames of ONE view (idle, walk-1, ...): one shared crop rectangle and one
           shared feet anchor taken from the first frame, scaled to a target height.
           Per-frame crops make a character jitter when frames switch.
           Writes a manifest [{file, w, h, ax, ay}].
  avatar   Per-image crop for round or square avatar frames, computed from that
           image's own opaque head bounds with a margin (default 0.03 of the frame
           diameter), so hair, hats and antennas stay inside the frame.
  check    Report which images a single fixed crop template would clip (the failure
           that per-image crops fix).
  portrait Normalize portraits onto one face template from measured landmarks
           (eye line, chin, face width) and apply the same transform to their
           blink and talk frames.
  sheet    Contact sheet: every avatar in its frame at several sizes on a light and a
           dark ground, for review before anything ships.

Pixel art (--pixel, on every subcommand that resizes: cutout, trim, avatar, portrait, sheet)
  Nearest-neighbor resampling; integer scale factors only (a requested height or size is
  rounded down to the nearest whole multiple or whole divisor of the source, and the chosen
  factor is printed); hard edges (alpha thresholded at 128, cutout --soft 0); lossless output
  (PNG, or lossless WebP with --format webp); palette kept (no quantization; a P-mode PNG
  source stays P-mode in PNG output). --resample lanczos|nearest picks the filter without the
  other pixel rules (default lanczos; --pixel implies nearest).

Palette lock (--palette FILE, with --pixel on cutout, trim, avatar, portrait)
  FILE is design/palette.json from game-art-direction's `style_aids.py palette` (every
  "#RRGGBB" string in it is a palette color; the mixing hues shadow_hue/highlight_hue are not)
  or a PNG whose distinct opaque colors are the palette (at most 256). Every output is
  quantized to exactly those colors, dithering off; alpha stays hard. The line per file gains
  `colors N/M` (palette colors used / palette size) and a WARN when a source color is farther
  than RGB distance 40 from every palette color (regenerate or fix the palette, do not ship a
  smeared sprite). --palette without --pixel is a usage error (exit 2).

Usage (from the game project root; <skill-base> is this skill's folder)
  python3 asset_crop.py --root . cutout art/characters/maren/approved/stand-v1.png --out art/build/cut --height 720
  python3 asset_crop.py --root . trim art/build/cut/maren-idle.png art/build/cut/maren-walk1.png --out art/build/sprites --height 110 --manifest art/build/sprites/maren.json
  python3 asset_crop.py --root . avatar art/characters/*/approved/portrait-v*.png --out game/public/assets/avatars --size 256 --report art/build/avatars.json --sheet art/review/avatars-sheet.png
  python3 asset_crop.py --root . check art/characters/*/approved/portrait-v*.png --template 0.2,0.0,0.6,0.6
  python3 asset_crop.py --root . portrait --landmarks art/build/landmarks.json --out game/public/assets/portraits
  python3 asset_crop.py --root . sheet game/public/assets/avatars/*.webp --out art/review/avatars-sheet.png --sizes 48,96
  pixel art: --pixel (and --palette to lock the colors), e.g.
  python3 asset_crop.py --root . trim art/build/cut/pip-idle.png --out game/public/assets/sprites --height 64 --pixel --palette design/palette.json
  Every subcommand has --help.

Inputs   PNG/WebP/JPEG images (RGBA preferred; opaque images need `cutout` or --cutout).
Outputs  Images (.png or .webp by --format), JSON reports/manifests, PNG contact sheets.
Depends  Python 3.9+, Pillow (pip install Pillow). No network.
Exit     0 ok; 1 findings (clipping, source cut at the edge, nothing opaque);
         2 bad arguments or unreadable input; 3 missing dependency.
         A palette WARN does not change the exit code.
"""
import argparse
import glob
import hashlib
import json
import math
import os
import re
import sys
from collections import deque

try:
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
except ImportError:  # pragma: no cover
    sys.stderr.write("asset_crop.py needs Pillow: python3 -m pip install Pillow\n")
    sys.exit(3)

ALPHA_MIN = 16  # alpha above this counts as opaque
PIXEL = {"on": False, "filter": None}  # set from --pixel / --resample in main()
PALETTE = {"colors": None, "img": None}  # set from --palette in main()
PALETTE_WARN_RGB = 40  # a source color farther than this from every palette color gets a WARN


# ---------------------------------------------------------------- helpers

def die(msg, code=2):
    sys.stderr.write("error: " + msg + "\n")
    sys.exit(code)


def resolve(root, p):
    return p if os.path.isabs(p) else os.path.join(root, p)


def expand(root, patterns):
    out = []
    for pat in patterns:
        full = resolve(root, pat)
        hits = sorted(glob.glob(full))
        if not hits and os.path.isfile(full):
            hits = [full]
        if not hits:
            die("no file matches " + pat)
        out.extend(hits)
    seen, uniq = set(), []
    for f in out:
        if f not in seen:
            seen.add(f)
            uniq.append(f)
    return uniq


def rel(root, p):
    try:
        return os.path.relpath(p, root).replace(os.sep, "/")
    except ValueError:
        return p


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


SOURCE_PALETTE = {}  # absolute path -> (palette, transparency index) of P-mode sources


def load_rgba(path):
    try:
        im = Image.open(path)
        im.load()
    except Exception as exc:  # noqa: BLE001
        die("cannot read %s: %s" % (path, exc))
    if im.mode == "P":
        SOURCE_PALETTE[os.path.abspath(path)] = (im.getpalette(), im.info.get("transparency"))
    return im.convert("RGBA")


def resample():
    return PIXEL["filter"] if PIXEL["filter"] is not None else Image.LANCZOS


def int_factor(src, target):
    """Pixel mode: the whole multiple or whole divisor of src closest to target, never above it."""
    if target >= src:
        return float(max(1, target // src))
    return 1.0 / (-(-src // target))


def scaled(im, w, h):
    return im if (w, h) == im.size else im.resize((max(1, w), max(1, h)), resample())


def say_factor(what, f, asked, got):
    if PIXEL["on"]:
        print("pixel: %s scale %s (asked %d px, got %d px)" % (
            what, ("x%d" % f) if f >= 1 else ("1/%d" % round(1 / f)), asked, got))


def colors(im):
    c = im.getcolors(1 << 16)
    return len(c) if c is not None else None


def has_alpha(im):
    lo, _ = im.getchannel("A").getextrema()
    return lo < 250


def opaque_mask(im):
    return im.getchannel("A").point(lambda v: 255 if v > ALPHA_MIN else 0)


HEX6 = re.compile(r"^#[0-9A-Fa-f]{6}$")


def load_palette(path):
    """Palette colors (list of RGB tuples, order kept) from palette.json or a PNG."""
    if path.lower().endswith(".json"):
        try:
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
        except (OSError, ValueError) as exc:
            die("cannot read palette %s: %s" % (path, exc))
        found = []

        def walk(v, key=None):
            if isinstance(v, dict):
                for k, x in v.items():
                    if k not in ("shadow_hue", "highlight_hue"):
                        walk(x, k)
            elif isinstance(v, list):
                for x in v:
                    walk(x, key)
            elif isinstance(v, str) and HEX6.match(v.strip()):
                h = v.strip()
                found.append((int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)))
        walk(data)
    else:
        im = load_rgba(path)
        found = [c[:3] for _, c in (im.getcolors(im.width * im.height) or []) if c[3] > ALPHA_MIN]
    cols = list(dict.fromkeys(found))
    if not cols:
        die("palette %s has no #RRGGBB colors" % path)
    if len(cols) > 256:
        die("palette %s has %d colors; at most 256" % (path, len(cols)))
    return cols


def palette_image(cols):
    flat = []
    for c in cols + [cols[0]] * (256 - len(cols)):   # pad with a real color, never black
        flat.extend(c)
    p_img = Image.new("P", (1, 1))
    p_img.putpalette(flat)
    return p_img


def lock_palette(im):
    """Quantize RGBA `im` (hard alpha) to the --palette colors. Returns (image, note)."""
    cols = PALETTE["colors"]
    alpha = im.getchannel("A")
    src = [c[:3] for _, c in (im.getcolors(im.width * im.height) or []) if c[3] >= 128]
    far, worst = 0, 0.0
    for c in set(src):
        d = min(math.sqrt((c[0] - p[0]) ** 2 + (c[1] - p[1]) ** 2 + (c[2] - p[2]) ** 2) for p in cols)
        worst = max(worst, d)
        if d > PALETTE_WARN_RGB:
            far += 1
    q = im.convert("RGB").quantize(palette=PALETTE["img"], dither=Image.NONE).convert("RGBA")
    q.putalpha(alpha)
    used = {c[:3] for _, c in (q.getcolors(q.width * q.height) or []) if c[3] >= 128}
    note = "colors %d/%d" % (len(used), len(cols))
    if far:
        note += "; WARN %d source colors farther than RGB %d from the palette (max %.0f)" % (
            far, PALETTE_WARN_RGB, worst)
    return q, note


def save(im, path, fmt, quality, src=None):
    """Write an output image; returns a palette note (\"colors N/M ...\") with --palette, else \"\"."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    if PIXEL["on"]:
        im = im.copy()
        im.putalpha(im.getchannel("A").point(lambda v: 255 if v >= 128 else 0))   # hard edges
        if PALETTE["colors"]:
            im, note = lock_palette(im)
            if fmt == "webp":
                im.save(path, "WEBP", lossless=True, quality=100, method=6)
            else:
                im.save(path, "PNG", optimize=True)
            return note
        if fmt == "webp":
            im.save(path, "WEBP", lossless=True, quality=100, method=6)
            return ""
        pal = SOURCE_PALETTE.get(os.path.abspath(src)) if src else None
        if pal and pal[0]:
            p_img = Image.new("P", (1, 1))
            p_img.putpalette(pal[0])
            out = im.convert("RGB").quantize(palette=p_img, dither=Image.NONE)   # exact source colors
            t = pal[1]
            if isinstance(t, int):
                out.paste(t, mask=im.getchannel("A").point(lambda v: 255 if v < 128 else 0))
                out.save(path, "PNG", optimize=True, transparency=t)
            else:
                out.save(path, "PNG", optimize=True)
            return ""
        im.save(path, "PNG", optimize=True)
        return ""
    if fmt == "webp":
        im.save(path, "WEBP", quality=quality, method=6)
    else:
        im.save(path, "PNG", optimize=True)
    return ""


def asset_key(src):
    """Owner id of an art file: art/characters/<id>/approved/x.png -> <id>."""
    parent = os.path.basename(os.path.dirname(src))
    if parent in ("approved", "raw", "review", "cut", "superseded"):
        return os.path.basename(os.path.dirname(os.path.dirname(src)))
    return parent


def stems_for(files):
    """Output stems; prefixed with the owner id when two inputs share a file name."""
    base = [os.path.splitext(os.path.basename(f))[0] for f in files]
    dup = {b for b in base if base.count(b) > 1}
    return {f: (asset_key(f) + "-" + b if b in dup else b) for f, b in zip(files, base)}


def out_name(stem, out_dir, fmt, suffix=""):
    return os.path.join(out_dir, stem + suffix + "." + fmt)


def warn_if_not_approved(root, path, notes):
    r = rel(root, path)
    if "/approved/" not in "/" + r:
        notes.append("source is not under an approved/ folder - crop from the original approved file, "
                      "not a derived cut-out")


def write_json(path, data):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1, ensure_ascii=False)
        fh.write("\n")


# ---------------------------------------------------------------- cutout

def backdrop_color(im):
    """Median of the border pixels (RGB)."""
    w, h = im.size
    px = im.load()
    samples = []
    step = max(1, (w + h) // 400)
    for x in range(0, w, step):
        samples.append(px[x, 0][:3])
        samples.append(px[x, h - 1][:3])
    for y in range(0, h, step):
        samples.append(px[0, y][:3])
        samples.append(px[w - 1, y][:3])
    return tuple(sorted(c[i] for c in samples)[len(samples) // 2] for i in range(3))


def cutout_image(im, light_min=None, chroma_max=30, hole_area=2500, hole_tol=12, soft=60):
    """Return (rgba, info). Background = light, colorless pixels connected to the border."""
    rgb = im.convert("RGB")
    bd = backdrop_color(rgb)
    if light_min is None:
        light_min = max(0, min(bd) - 45)
    r, g, b = rgb.split()
    mx = ImageChops.lighter(ImageChops.lighter(r, g), b)
    mn = ImageChops.darker(ImageChops.darker(r, g), b)
    chroma = ImageChops.difference(mx, mn)
    light = mn.point(lambda v: 255 if v >= light_min else 0)
    colorless = chroma.point(lambda v: 255 if v <= chroma_max else 0)
    bg = ImageChops.multiply(light, colorless)  # 255 where background-like

    w, h = bg.size
    pm = bg.load()
    for x in range(w):
        for y in (0, h - 1):
            if pm[x, y] == 255:
                ImageDraw.floodfill(bg, (x, y), 128, thresh=0)
    for y in range(h):
        for x in (0, w - 1):
            if pm[x, y] == 255:
                ImageDraw.floodfill(bg, (x, y), 128, thresh=0)

    # Enclosed holes: still 255, close to the backdrop color, area >= hole_area.
    holes_removed = 0
    if hole_area > 0:
        solid = Image.new("RGB", rgb.size, bd)
        d = ImageChops.difference(rgb, solid)
        dr, dg, dbb = d.split()
        dmax = ImageChops.lighter(ImageChops.lighter(dr, dg), dbb)
        strict = dmax.point(lambda v: 255 if v <= hole_tol else 0)
        cand = ImageChops.multiply(bg.point(lambda v: 255 if v == 255 else 0), strict)
        data = bytearray(cand.tobytes())
        bgdata = bytearray(bg.tobytes())
        start = data.find(255)
        while start != -1:
            comp = [start]
            data[start] = 0
            q = deque([start])
            while q:
                i = q.popleft()
                x, y = i % w, i // w
                for j in ((i - 1) if x > 0 else -1, (i + 1) if x < w - 1 else -1,
                          (i - w) if y > 0 else -1, (i + w) if y < h - 1 else -1):
                    if j >= 0 and data[j] == 255:
                        data[j] = 0
                        comp.append(j)
                        q.append(j)
            if len(comp) >= hole_area:
                holes_removed += 1
                for i in comp:
                    bgdata[i] = 128
            start = data.find(255, start + 1)
        bg = Image.frombytes("L", (w, h), bytes(bgdata))

    alpha = bg.point(lambda v: 0 if v == 128 else 255)
    # Soft edge: figure pixels next to the background fade by their distance to the backdrop.
    if soft > 0:
        near = alpha.point(lambda v: 255 - v).filter(ImageFilter.MaxFilter(3))
        edge = ImageChops.multiply(near, alpha)  # figure pixels touching background
        solid = Image.new("RGB", rgb.size, bd)
        d = ImageChops.difference(rgb, solid)
        dr, dg, dbb = d.split()
        dmax = ImageChops.lighter(ImageChops.lighter(dr, dg), dbb)
        soft_a = dmax.point(lambda v: min(255, int(255 * v / soft)))
        alpha = Image.composite(soft_a, alpha, edge)
    out = rgb.convert("RGBA")
    out.putalpha(alpha)
    info = {"backdrop": "#%02x%02x%02x" % bd, "light_min": light_min, "chroma_max": chroma_max,
            "holes_removed": holes_removed}
    return out, info


def trim_to(im, pad=0):
    box = opaque_mask(im).getbbox()
    if not box:
        return im, None
    l, t, r, b = box
    l, t = max(0, l - pad), max(0, t - pad)
    r, b = min(im.width, r + pad), min(im.height, b + pad)
    return im.crop((l, t, r, b)), (l, t, r, b)


def resize_h(im, height):
    if height <= 0 or im.height == height:
        return im
    if PIXEL["on"]:
        f = int_factor(im.height, height)
        out = scaled(im, round(im.width * f), round(im.height * f))
        say_factor("height", f, height, out.height)
        return out
    w = max(1, round(im.width * height / im.height))
    return im.resize((w, height), resample())


def cmd_cutout(a):
    files = expand(a.root, a.src)
    stems = stems_for(files)
    report, code = [], 0
    for f in files:
        im = load_rgba(f)
        notes = []
        if has_alpha(im) and not a.force:
            out, info = im, {"skipped": "already has transparency (use --force to cut anyway)"}
        else:
            out, info = cutout_image(im, a.light_min, a.chroma_max, a.hole_area, a.hole_tol,
                                     0 if PIXEL["on"] else a.soft)
        border_touch = edge_touch(opaque_mask(out))
        if border_touch:
            notes.append("figure touches the image edge (%s) - check it is not cut in the source" %
                         ",".join(border_touch))
        if a.trim or a.height:
            out, _ = trim_to(out, a.pad)
        if a.height:
            out = resize_h(out, a.height)
        if opaque_mask(out).getbbox() is None:
            notes.append("nothing opaque left - backdrop thresholds too loose")
            code = 1
        dst = out_name(stems[f], resolve(a.root, a.out), a.format)
        pnote = save(out, dst, a.format, a.quality, f)
        if pnote:
            notes.append(pnote)
        if PIXEL["on"]:
            info["colors"] = {"source": colors(im), "output": colors(load_rgba(dst))}
        report.append({"source": rel(a.root, f), "sha256": sha256(f), "output": rel(a.root, dst),
                       "size": list(out.size), **info, "notes": notes})
        print("%s -> %s %dx%d %s" % (rel(a.root, f), rel(a.root, dst), out.width, out.height,
                                     ("; ".join(notes)) if notes else "ok"))
    if a.report:
        write_json(resolve(a.root, a.report), {"command": "cutout", "items": report})
    return code


def edge_touch(mask):
    w, h = mask.size
    sides = []
    if mask.crop((0, 0, w, 1)).getbbox():
        sides.append("top")
    if mask.crop((0, h - 1, w, h)).getbbox():
        sides.append("bottom")
    if mask.crop((0, 0, 1, h)).getbbox():
        sides.append("left")
    if mask.crop((w - 1, 0, w, h)).getbbox():
        sides.append("right")
    return sides


# ---------------------------------------------------------------- trim (shared crop, feet anchor)

def cmd_trim(a):
    files = expand(a.root, a.src)
    ims = [load_rgba(f) for f in files]
    sizes = {im.size for im in ims}
    if len(sizes) != 1:
        die("frames of one view must share a canvas size; got %s" % sorted(sizes))
    union = None
    for im, f in zip(ims, files):
        box = opaque_mask(im).getbbox()
        if not box:
            die("nothing opaque in " + rel(a.root, f))
        union = box if union is None else (min(union[0], box[0]), min(union[1], box[1]),
                                           max(union[2], box[2]), max(union[3], box[3]))
    l, t, r, b = union
    l, t = max(0, l - a.pad), max(0, t - a.pad)
    r, b = min(ims[0].width, r + a.pad), min(ims[0].height, b + a.pad)
    # Feet anchor from the first (idle) frame: bottom opaque row, x = center of the bottom band.
    m0 = opaque_mask(ims[0])
    bb = m0.getbbox()
    band_h = max(1, int((bb[3] - bb[1]) * 0.03))
    band = m0.crop((0, bb[3] - band_h, m0.width, bb[3])).getbbox()
    ax_src = (band[0] + band[2]) / 2.0
    ay_src = float(bb[3])
    scale = a.height / float(b - t) if a.height else 1.0
    if PIXEL["on"] and a.height:
        scale = int_factor(b - t, a.height)
        say_factor("shared crop", scale, a.height, round((b - t) * scale))
    out_dir = resolve(a.root, a.out)
    stems = stems_for(files)
    manifest = []
    for im, f in zip(ims, files):
        c = im.crop((l, t, r, b))
        if scale != 1.0:
            c = scaled(c, round(c.width * scale), round(c.height * scale))
        dst = out_name(stems[f], out_dir, a.format)
        pnote = save(c, dst, a.format, a.quality, f)
        manifest.append({"file": rel(a.root, dst), "source": rel(a.root, f), "w": c.width, "h": c.height,
                         "ax": round((ax_src - l) * scale, 2), "ay": round((ay_src - t) * scale, 2)})
        print("%s -> %s %dx%d anchor (%.1f, %.1f)%s" % (rel(a.root, f), rel(a.root, dst), c.width, c.height,
                                                       manifest[-1]["ax"], manifest[-1]["ay"],
                                                       (" " + pnote) if pnote else ""))
    if a.manifest:
        write_json(resolve(a.root, a.manifest), {"command": "trim", "crop": [l, t, r, b],
                                                 "scale": round(scale, 6), "frames": manifest})
    return 0


# ---------------------------------------------------------------- head bounds

def row_spans(mask, top, bottom):
    """List of (y, left, right) for rows with opaque pixels, right exclusive."""
    w = mask.width
    spans = []
    for y in range(top, bottom):
        box = mask.crop((0, y, w, y + 1)).getbbox()
        if box:
            spans.append((y, box[0], box[2]))
    return spans


def head_rows(mask, spec, box_override=None):
    """Return (top, bottom, method) of the head region in source pixels."""
    bb = mask.getbbox()
    top, bottom = bb[1], bb[3]
    h = bottom - top
    if box_override:
        x, y, bw, bh = box_override
        return y, y + bh, "box"
    if spec.startswith("top:"):
        frac = float(spec[4:])
        return top, top + max(1, int(h * frac)), "top:%g" % frac
    if spec == "whole":
        return top, bottom, "whole"
    # auto: walk down from the top; the head widens, narrows into the neck, then the
    # shoulders widen again to at least ~the head's width. The narrowest row is the neck.
    spans = row_spans(mask, top, top + int(h * 0.6) + 1)
    if len(spans) < 8:
        return top, bottom, "whole (auto failed: too few rows)"
    w_max, narrowing, w_min, y_min = 0, False, None, None
    widths = [r - l for _, l, r in spans]
    for k, (y, l, r) in enumerate(spans):
        wd = r - l
        if not narrowing:
            if wd > w_max:
                w_max = wd
            elif wd < 0.85 * w_max and y > top + 0.03 * h:
                narrowing, w_min, y_min = True, wd, y
        else:
            if wd < w_min:
                w_min, y_min = wd, y
            elif wd > 1.15 * w_min and wd >= 0.95 * w_max:
                below = max(widths[k:])
                if w_max >= 0.25 * below:  # a real head, not an antenna tip or a hat pom-pom
                    return top, y_min, "auto (neck at %d)" % y_min
                narrowing, w_max = False, wd
    return top, bottom, "whole (auto found no neck - pass --head top:F or a box)"


def head_extents(mask, top, bottom, box=None):
    spans = row_spans(mask, top, bottom)
    if box:
        x0, x1 = box[0], box[0] + box[2]
        spans = [(y, max(l, x0), min(r, x1)) for y, l, r in spans if min(r, x1) > max(l, x0)]
    return spans


def fit_frame(spans, frame, margin, center_bias=0.0):
    """Smallest frame around the head pixels with margin*diameter clearance."""
    left = min(l for _, l, _ in spans)
    right = max(r for _, _, r in spans)
    top = spans[0][0]
    bottom = spans[-1][0] + 1
    cx = (left + right) / 2.0
    cy = (top + bottom) / 2.0 + center_bias * (bottom - top)
    need = 0.0
    for y, l, r in spans:
        for x in (l, r):
            for yy in (y, y + 1):
                dx, dy = x - cx, yy - cy
                need = max(need, math.hypot(dx, dy) if frame == "circle" else max(abs(dx), abs(dy)))
    radius = need / (1.0 - 2.0 * margin)
    return cx, cy, radius


def clip_report(spans, cx, cy, radius, frame, margin):
    """Sides where head pixels violate the frame minus margin."""
    limit = radius * (1.0 - 2.0 * margin)
    sides = set()
    count = 0
    for y, l, r in spans:
        for x in (l, r):
            for yy in (y, y + 1):
                dx, dy = x - cx, yy - cy
                d = math.hypot(dx, dy) if frame == "circle" else max(abs(dx), abs(dy))
                if d > limit + 0.5:
                    count += 1
                    if abs(dy) >= abs(dx):
                        sides.add("top" if dy < 0 else "bottom")
                    else:
                        sides.add("left" if dx < 0 else "right")
    return count, sorted(sides)


def parse_box(s):
    try:
        vals = [float(v) for v in s.split(",")]
    except ValueError:
        die("box must be x,y,w,h numbers: " + s)
    if len(vals) != 4:
        die("box must have 4 numbers: " + s)
    return vals


def prepare(a, f):
    im = load_rgba(f)
    if not has_alpha(im):
        if getattr(a, "cutout", False):
            im, _ = cutout_image(im)
        else:
            die("%s has no transparency - run `cutout` first or pass --cutout" % rel(a.root, f))
    return im


def cmd_avatar(a):
    files = expand(a.root, a.src)
    boxes = {}
    if a.boxes:
        with open(resolve(a.root, a.boxes), encoding="utf-8") as fh:
            boxes = json.load(fh)
    out_dir = resolve(a.root, a.out)
    stems = stems_for(files)
    items, code = [], 0
    for f in files:
        notes = []
        warn_if_not_approved(a.root, f, notes)
        im = prepare(a, f)
        mask = opaque_mask(im)
        if not mask.getbbox():
            print("%s: nothing opaque" % rel(a.root, f))
            code = 1
            continue
        key = rel(a.root, f)
        box = boxes.get(key) or boxes.get(os.path.basename(f))
        box = [int(v) for v in box] if box else None
        top, bottom, method = head_rows(mask, a.head, box)
        spans = head_extents(mask, top, bottom, box)
        cx, cy, radius = fit_frame(spans, a.frame, a.margin, a.center_bias)
        crop = (cx - radius, cy - radius, cx + radius, cy + radius)
        # Pixels of the head that touch the source edge were cut before we got the file.
        src_cut = []
        if top == 0:
            src_cut.append("top")
        if mask.crop((0, top, 1, bottom)).getbbox():
            src_cut.append("left")
        if mask.crop((mask.width - 1, top, mask.width, bottom)).getbbox():
            src_cut.append("right")
        if src_cut:
            notes.append("head touches the source edge (%s): the source file is already cut - "
                         "use the original approved file" % ",".join(src_cut))
            code = 1
        ic = (int(math.floor(crop[0])), int(math.floor(crop[1])),
              int(math.ceil(crop[2])), int(math.ceil(crop[3])))
        canvas = Image.new("RGBA", (ic[2] - ic[0], ic[3] - ic[1]), (0, 0, 0, 0))
        canvas.paste(im, (-ic[0], -ic[1]))
        side = canvas.width
        if PIXEL["on"]:
            fct = int_factor(side, a.size)
            out = scaled(canvas, round(side * fct), round(side * fct))
            say_factor(os.path.basename(f), fct, a.size, out.width)
        else:
            out = scaled(canvas, a.size, a.size)
        dst = out_name(stems[f], out_dir, a.format)
        pnote = save(out, dst, a.format, a.quality, f)
        if pnote:
            notes.append(pnote)
        if "whole" in method:
            notes.append("head not isolated (%s) - check the sheet; pass --head top:F or a box" % method)
        items.append({"source": key, "sha256": sha256(f), "output": rel(a.root, dst), "frame": a.frame,
                      "margin": a.margin, "head_method": method, "head_rows": [top, bottom],
                      "crop": [round(v, 1) for v in crop], "scale": round(a.size / (2 * radius), 4),
                      "notes": notes})
        print("%s -> %s crop %s %s" % (key, rel(a.root, dst), [round(v) for v in crop],
                                       "; ".join(notes) if notes else "ok"))
    if a.report:
        write_json(resolve(a.root, a.report), {"command": "avatar", "size": a.size, "frame": a.frame,
                                               "margin": a.margin, "items": items})
    if a.sheet:
        outs = [resolve(a.root, i["output"]) for i in items]
        make_sheet(outs, resolve(a.root, a.sheet), [int(s) for s in a.sheet_sizes.split(",")], a.frame,
                   a.root)
        print("sheet -> " + rel(a.root, resolve(a.root, a.sheet)))
    return code


def cmd_check(a):
    files = expand(a.root, a.src)
    tx, ty, tw, th = parse_box(a.template)
    clipped, rows = 0, []
    for f in files:
        im = prepare(a, f)
        mask = opaque_mask(im)
        if not mask.getbbox():
            continue
        top, bottom, method = head_rows(mask, a.head)
        spans = head_extents(mask, top, bottom)
        W, H = im.size
        bx, by, bw, bh = tx * W, ty * H, tw * W, th * H
        side = min(bw, bh)
        cx, cy, radius = bx + bw / 2.0, by + bh / 2.0, side / 2.0
        count, sides = clip_report(spans, cx, cy, radius, a.frame, a.margin)
        if count:
            clipped += 1
        rows.append({"source": rel(a.root, f), "clipped": bool(count), "sides": sides,
                     "head_method": method})
        print("%-60s %s" % (rel(a.root, f), ("CLIPPED " + ",".join(sides)) if count else "fits"))
    print("%d of %d images clip with the fixed template %s (margin %.2f)" % (clipped, len(rows),
                                                                             a.template, a.margin))
    if a.report:
        write_json(resolve(a.root, a.report), {"command": "check", "template": a.template, "items": rows})
    return 1 if clipped else 0


# ---------------------------------------------------------------- portrait (face template)

def cmd_portrait(a):
    with open(resolve(a.root, a.landmarks), encoding="utf-8") as fh:
        cfg = json.load(fh)
    tpl = cfg.get("template", {})
    size = int(tpl.get("size", a.size))
    eye_t = float(tpl.get("eye", a.eye))
    ec_t = float(tpl.get("eye_chin", a.eye_chin))
    fw_t = float(tpl.get("face_w", a.face_w))
    out_dir = resolve(a.root, a.out)
    items, code = [], 0
    for p in cfg.get("portraits", []):
        for k in ("id", "file", "eye_y", "chin_y", "face_l", "face_r"):
            if k not in p:
                die("portrait entry needs %s: %s" % (k, p))
        src = resolve(a.root, p["file"])
        notes = []
        warn_if_not_approved(a.root, src, notes)
        im = load_rgba(src)
        ec = float(p["chin_y"]) - float(p["eye_y"])
        fw = float(p["face_r"]) - float(p["face_l"])
        if ec <= 0 or fw <= 0:
            die("landmarks of %s are inverted" % p["id"])
        sy, sx = ec_t * size / ec, fw_t * size / fw
        s = math.sqrt(sx * sy)
        if PIXEL["on"]:
            s = int_factor(1000, max(1, round(1000 * s)))   # whole multiple or divisor
            print("pixel: %s scale %s" % (p["id"], ("x%d" % s) if s >= 1 else ("1/%d" % round(1 / s))))
        if s > 1.0 and not PIXEL["on"]:
            notes.append("upscaled x%.2f - the source is small for this template" % s)
        face_cx = (float(p["face_l"]) + float(p["face_r"])) / 2.0
        ox = size * 0.5 - face_cx * s
        oy = size * eye_t - float(p["eye_y"]) * s
        frames = [p["file"]] + list(p.get("frames", []))
        outs = []
        for fr in frames:
            fsrc = resolve(a.root, fr)
            fim = load_rgba(fsrc)
            if fim.size != im.size:
                notes.append("frame %s has a different canvas size - same transform may misalign" % fr)
            sc = scaled(fim, round(fim.width * s), round(fim.height * s))
            canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            canvas.paste(sc, (round(ox), round(oy)), sc)
            fstem = os.path.splitext(os.path.basename(fr))[0]
            if fstem.startswith(p["id"] + "-"):
                fstem = fstem[len(p["id"]) + 1:]
            suffix = "" if fr == p["file"] else "-" + fstem
            dst = os.path.join(out_dir, p["id"] + suffix + "." + a.format)
            pnote = save(canvas, dst, a.format, a.quality, fsrc)
            if pnote:
                notes.append("%s: %s" % (os.path.basename(dst), pnote))
            outs.append(rel(a.root, dst))
        # Is any opaque pixel pushed above the top edge (hair cut by the template)?
        m = opaque_mask(im)
        bb = m.getbbox()
        if bb and bb[1] * s + oy < 0:
            notes.append("top of the figure is %.0f px above the frame - hair or hat cut by the template; "
                         "lower `eye` or reduce scale" % -(bb[1] * s + oy))
            code = 1
        items.append({"id": p["id"], "source": rel(a.root, src), "sha256": sha256(src), "outputs": outs,
                      "scale": round(s, 4), "offset": [round(ox, 1), round(oy, 1)], "notes": notes})
        print("%s: scale %.3f -> %s %s" % (p["id"], s, ", ".join(outs), "; ".join(notes) if notes else "ok"))
    if a.report:
        write_json(resolve(a.root, a.report), {"command": "portrait", "template": {
            "size": size, "eye": eye_t, "eye_chin": ec_t, "face_w": fw_t}, "items": items})
    return code


# ---------------------------------------------------------------- sheet

def make_sheet(paths, dst, sizes, frame, root):
    grounds = [(236, 233, 226), (34, 38, 48)]
    pad, label_h = 10, 14
    cell_w = sum(sizes) + pad * (len(sizes) + 1)
    col_w = max(cell_w, 120)
    row_h = max(sizes) + pad * 2 + label_h
    W = col_w * 2
    H = max(1, len(paths)) * row_h
    sheet = Image.new("RGB", (W, H), (255, 255, 255))
    draw = ImageDraw.Draw(sheet)
    for i, p in enumerate(paths):
        im = load_rgba(p)
        for gi, ground in enumerate(grounds):
            x0, y0 = gi * col_w, i * row_h
            draw.rectangle((x0, y0, x0 + col_w - 1, y0 + row_h - 1), fill=ground)
            x = x0 + pad
            for s in sizes:
                t = scaled(im, s, s)
                mask = Image.new("L", (s, s), 0)
                md = ImageDraw.Draw(mask)
                if frame == "circle":
                    md.ellipse((0, 0, s - 1, s - 1), fill=255)
                else:
                    md.rectangle((0, 0, s - 1, s - 1), fill=255)
                ring = Image.new("RGBA", (s, s), (128, 128, 128, 255))
                ring.putalpha(mask)
                sheet.paste(ring, (x, y0 + pad), ring)
                comp = Image.new("RGBA", (s, s), (0, 0, 0, 0))
                comp.paste(t, (0, 0), t)
                a_ch = ImageChops.multiply(comp.getchannel("A"), mask)
                comp.putalpha(a_ch)
                sheet.paste(comp, (x, y0 + pad), comp)
                x += s + pad
            fg = (20, 20, 20) if gi == 0 else (230, 230, 230)
            draw.text((x0 + pad, y0 + row_h - label_h), os.path.basename(p)[:28], fill=fg)
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    sheet.save(dst)


def cmd_sheet(a):
    files = expand(a.root, a.src)
    make_sheet(files, resolve(a.root, a.out), [int(s) for s in a.sizes.split(",")], a.frame, a.root)
    print("sheet -> " + rel(a.root, resolve(a.root, a.out)))
    return 0


# ---------------------------------------------------------------- CLI

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=".", help="game project root (default: current directory)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common_out(p, need_out=True):
        if need_out:
            p.add_argument("--out", required=True, help="output folder")
        p.add_argument("--format", choices=["png", "webp"], default="png")
        p.add_argument("--quality", type=int, default=90, help="WebP quality (default 90)")

    p = sub.add_parser("cutout", help="remove a flat light backdrop")
    p.add_argument("src", nargs="+", help="images or globs")
    common_out(p)
    p.add_argument("--light-min", type=int, default=None,
                   help="min channel value counted as backdrop (default: backdrop's darkest channel - 45)")
    p.add_argument("--chroma-max", type=int, default=30, help="max channel spread counted as colorless")
    p.add_argument("--hole-area", type=int, default=2500,
                   help="remove enclosed backdrop-colored holes of at least this many px (0 = keep all; "
                        "raise to 10000 for icons with light bevels)")
    p.add_argument("--hole-tol", type=int, default=12, help="max channel distance of a hole to the backdrop")
    p.add_argument("--soft", type=int, default=60, help="edge fade range (0 = hard edge)")
    p.add_argument("--trim", action="store_true", help="trim to opaque bounds")
    p.add_argument("--pad", type=int, default=2, help="padding kept around the trim")
    p.add_argument("--height", type=int, default=0, help="resize to this height after trimming")
    p.add_argument("--force", action="store_true", help="cut even if the image already has transparency")
    p.add_argument("--report", help="JSON report path")

    p = sub.add_parser("trim", help="one view's frames: shared crop and feet anchor")
    p.add_argument("src", nargs="+", help="frames of ONE view; the first is the idle frame (anchor source)")
    common_out(p)
    p.add_argument("--height", type=int, default=0, help="target height of the shared crop in px")
    p.add_argument("--pad", type=int, default=2)
    p.add_argument("--manifest", help="JSON manifest path [{file, w, h, ax, ay}]")

    p = sub.add_parser("avatar", help="per-image crop for round/square avatar frames")
    p.add_argument("src", nargs="+")
    common_out(p)
    p.add_argument("--size", type=int, default=256, help="output side in px (2x the largest CSS size)")
    p.add_argument("--frame", choices=["circle", "square"], default="circle")
    p.add_argument("--margin", type=float, default=0.03, help="clearance as a share of the frame diameter")
    p.add_argument("--head", default="auto", help="auto | whole | top:F (top share of the figure)")
    p.add_argument("--boxes", help="JSON {file: [x, y, w, h]} head boxes in source px, overrides --head")
    p.add_argument("--center-bias", type=float, default=0.0,
                   help="shift the frame center down by this share of the head height (e.g. 0.1)")
    p.add_argument("--cutout", action="store_true", help="cut a flat backdrop first if the image is opaque")
    p.add_argument("--report", help="JSON report path")
    p.add_argument("--sheet", help="also write a contact sheet PNG here")
    p.add_argument("--sheet-sizes", default="48,96", help="sizes for --sheet")

    p = sub.add_parser("check", help="which images would a single fixed template clip?")
    p.add_argument("src", nargs="+")
    p.add_argument("--template", required=True,
                   help="fixed crop as fractions of the image: x,y,w,h (e.g. 0.2,0.0,0.6,0.6)")
    p.add_argument("--frame", choices=["circle", "square"], default="circle")
    p.add_argument("--margin", type=float, default=0.03)
    p.add_argument("--head", default="auto")
    p.add_argument("--cutout", action="store_true")
    p.add_argument("--report")

    p = sub.add_parser("portrait", help="normalize portraits onto one face template")
    p.add_argument("--landmarks", required=True,
                   help="JSON {template:{size,eye,eye_chin,face_w}, portraits:[{id,file,eye_y,chin_y,face_l,"
                        "face_r,frames:[...]}]}")
    common_out(p)
    p.add_argument("--size", type=int, default=768)
    p.add_argument("--eye", type=float, default=0.49, help="eye line as a share of the height")
    p.add_argument("--eye-chin", type=float, default=0.165, help="eye-to-chin as a share of the height")
    p.add_argument("--face-w", type=float, default=0.32, help="face width as a share of the width")
    p.add_argument("--report")

    p = sub.add_parser("sheet", help="contact sheet of avatars in their frames")
    p.add_argument("src", nargs="+")
    p.add_argument("--out", required=True, help="PNG path")
    p.add_argument("--sizes", default="48,96")
    p.add_argument("--frame", choices=["circle", "square"], default="circle")

    for sp in sub.choices.values():
        sp.add_argument("--pixel", action="store_true",
                        help="pixel art: nearest-neighbor, whole-number scales, hard alpha, lossless output, "
                             "palette kept")
        sp.add_argument("--resample", choices=["lanczos", "nearest"], default=None,
                        help="resize filter (default lanczos; --pixel implies nearest)")
        if sp.prog.split()[-1] in ("cutout", "trim", "avatar", "portrait"):
            sp.add_argument("--palette", metavar="FILE",
                            help="with --pixel: quantize every output to these colors, dithering off "
                                 "(design/palette.json or a PNG); reports colors N/M")

    a = ap.parse_args(argv)
    a.root = os.path.abspath(a.root)
    PIXEL["on"] = bool(getattr(a, "pixel", False))
    if PIXEL["on"] and a.resample == "lanczos":
        die("--pixel needs nearest-neighbor resampling; drop --resample lanczos")
    PIXEL["filter"] = Image.NEAREST if (PIXEL["on"] or a.resample == "nearest") else Image.LANCZOS
    if getattr(a, "palette", None):
        if not PIXEL["on"]:
            die("--palette needs --pixel (palette lock is for pixel art)")
        PALETTE["colors"] = load_palette(resolve(a.root, a.palette))
        PALETTE["img"] = palette_image(PALETTE["colors"])
    if getattr(a, "format", None) == "webp":
        from PIL import features
        if not features.check("webp"):
            die("this Pillow build has no WebP support; use --format png", 3)
    if getattr(a, "margin", 0) and not (0 <= a.margin < 0.5):
        die("--margin must be in [0, 0.5)")
    return {"cutout": cmd_cutout, "trim": cmd_trim, "avatar": cmd_avatar, "check": cmd_check,
            "portrait": cmd_portrait, "sheet": cmd_sheet}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
