#!/usr/bin/env python3
"""
style_aids.py - free local style aids made before any paid image: palette and mannequin.

Purpose
  palette    Reads the palette table of the art bible (a markdown table under a
             heading that contains "Palette", with at least the columns Role,
             Name and Hex), derives a shadow and a highlight for every anchor,
             checks that each shadow is darker and each highlight lighter than
             its base (the source project's first formula made shadows LIGHTER
             than the base), checks that the reserved warning color stands apart
             from every other color in lightness and hue, and writes:
               palette.json          machine-readable palette for UI, code and tests
               swatch-plain.png      unlabeled chips (safe to show to an image model)
               swatch-labeled.png   chips with role, name and hex (for the user)
             Shadow = mix(darken(base), shadow hue); highlight = lighten(mix(base, highlight hue)).
  mannequin  Draws gray proportion mannequins in head units, side by side with
             a head-unit ruler, so heads-tall and build are agreed before any
             generation (e.g. "lead 2.5 heads, others 3 heads").

Usage (global option before the command: --root DIR, the game project root, default ".")
  style_aids.py palette --bible design/art-bible.md --out art/style-frames/aids
                [--json design/palette.json] [--shadow-hue #2B3550] [--highlight-hue #FFF3D6]
                [--darken 0.28] [--mix 0.25] [--force] [--json-only]
  style_aids.py mannequin --figure NAME:HEADS[:SHOULDERS] [--figure ...]
                --out art/style-frames/aids/mannequins.png [--height 600] [--force]

  SHOULDERS is the shoulder width in head widths (default 1.6; chibi ~1.3, heroic ~2.4).
  Files are never overwritten unless --force is given (use it only after the
  art bible version changed, and log it in docs/STATUS.md).

Deps     Python 3.9+. Pillow for PNG output (pip install Pillow); --json-only works without it.
Exit     0 ok; 1 a check failed (shadow not darker, reserved color too close) or refused
         overwrite; 2 usage, parse or dependency error.
"""
import argparse
import colorsys
import json
import os
import re
import sys

HEX_RE = re.compile(r"#?([0-9A-Fa-f]{6})")


def need_pillow():
    try:
        from PIL import Image, ImageDraw, ImageFont  # noqa: F401
        return True
    except ImportError:
        sys.stderr.write("style_aids.py: Pillow is required for PNG output: pip install Pillow "
                         "(or use --json-only)\n")
        sys.exit(2)


def hex_to_rgb(h):
    m = HEX_RE.search(h or "")
    if not m:
        raise ValueError("not a hex color: %r" % h)
    v = m.group(1)
    return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))


def rgb_to_hex(c):
    return "#%02X%02X%02X" % tuple(max(0, min(255, int(round(x)))) for x in c)


def mix(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def darken(c, t):
    return tuple(x * (1 - t) for x in c)


def lighten(c, t):
    return tuple(x + (255 - x) * t for x in c)


def rel_lum(c):
    def ch(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(x) for x in c)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((rel_lum(a), rel_lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def to_lab(c):
    def lin(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(x) for x in c)
    x = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    y = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 1.0
    z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883

    def f(t):
        return t ** (1 / 3.0) if t > 0.008856 else 7.787 * t + 16 / 116.0
    fx, fy, fz = f(x), f(y), f(z)
    return (116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz))


def delta_e(a, b):
    la, lb = to_lab(a), to_lab(b)
    return sum((la[i] - lb[i]) ** 2 for i in range(3)) ** 0.5


def parse_palette(text):
    lines = text.splitlines()
    start = None
    for i, line in enumerate(lines):
        if re.match(r"^#{1,4}\s+.*palette", line, re.I):
            start = i
            break
    if start is None:
        raise ValueError("no heading containing 'Palette' found")
    header = None
    rows = []
    for line in lines[start + 1:]:
        if re.match(r"^#{1,4}\s+", line):
            break
        if not line.strip().startswith("|"):
            if header and rows:
                break
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if header is None:
            header = [c.lower() for c in cells]
            continue
        if all(re.match(r"^:?-{2,}:?$", c) for c in cells if c):
            continue
        rows.append(dict(zip(header, cells)))
    if not header or "hex" not in header:
        raise ValueError("palette table needs a 'Hex' column (columns found: %s)" % header)
    out = []
    for r in rows:
        hx = r.get("hex", "")
        if not HEX_RE.search(hx):
            continue
        out.append({"role": r.get("role", ""), "name": r.get("name", ""),
                    "hex": rgb_to_hex(hex_to_rgb(hx)), "side": r.get("side", ""),
                    "where": r.get("where used", r.get("where", ""))})
    if not out:
        raise ValueError("palette table has no rows with a hex value")
    return out


def guard(path, force):
    if os.path.exists(path) and not force:
        sys.stderr.write("style_aids.py: %s exists; not overwriting (use --force only after a bible "
                         "version bump)\n" % path)
        sys.exit(1)


def cmd_palette(args):
    try:
        with open(args.bible, encoding="utf-8") as fh:
            pal = parse_palette(fh.read())
        sh_hue, hi_hue = hex_to_rgb(args.shadow_hue), hex_to_rgb(args.highlight_hue)
    except (OSError, ValueError) as exc:
        sys.stderr.write("style_aids.py: %s\n" % exc)
        return 2
    problems, warnings = [], []
    for p in pal:
        base = hex_to_rgb(p["hex"])
        shadow = mix(darken(base, args.darken), sh_hue, args.mix)
        light = lighten(mix(base, hi_hue, args.mix), args.darken * 0.6)
        p["shadow"], p["highlight"] = rgb_to_hex(shadow), rgb_to_hex(light)
        p["luminance"] = round(rel_lum(base), 4)
        if rel_lum(shadow) >= rel_lum(base) and rel_lum(base) > 0.002:
            problems.append("%s %s: shadow %s is not darker than base" % (p["role"], p["hex"], p["shadow"]))
        if rel_lum(light) <= rel_lum(base) and rel_lum(base) < 0.98:
            problems.append("%s %s: highlight %s is not lighter than base" % (p["role"], p["hex"], p["highlight"]))
    reserved = [p for p in pal if re.search(r"reserved|warning|danger|signal", p["role"] + " " + p["where"], re.I)]
    if not reserved:
        warnings.append("no reserved warning color (add a row whose Role says 'reserved warning')")
    for r in reserved:
        rc = hex_to_rgb(r["hex"])
        for p in pal:
            if p is r:
                continue
            pc = hex_to_rgb(p["hex"])
            de, cr = delta_e(rc, pc), contrast(rc, pc)
            if de < 20:
                problems.append("reserved %s %s is too close in color to %s %s (deltaE %.1f < 20)"
                                % (r["role"], r["hex"], p["role"], p["hex"], de))
            elif cr < 1.25:
                warnings.append("reserved %s %s differs from %s %s in hue but hardly in lightness "
                                "(contrast %.2f); color-blind players need a value or shape cue too"
                                % (r["role"], r["hex"], p["role"], p["hex"], cr))
    os.makedirs(args.out, exist_ok=True)
    json_path = args.json or os.path.join(args.out, "palette.json")
    guard(json_path, args.force)
    if not args.json_only:
        need_pillow()
        guard(os.path.join(args.out, "swatch-plain.png"), args.force)
        guard(os.path.join(args.out, "swatch-labeled.png"), args.force)
    jd = os.path.dirname(json_path)
    if jd:
        os.makedirs(jd, exist_ok=True)
    data = {"source": args.bible, "shadow_hue": args.shadow_hue, "highlight_hue": args.highlight_hue,
            "darken": args.darken, "mix": args.mix, "colors": pal}
    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    print("wrote %s (%d colors)" % (json_path, len(pal)))
    if not args.json_only:
        draw_swatches(pal, args.out, args.force)
    for w in warnings:
        print("WARN  %s" % w)
    for p in problems:
        print("FAIL  %s" % p)
    print("result: %s" % ("FAIL" if problems else "PASS"))
    return 1 if problems else 0


def draw_swatches(pal, out, force):
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.load_default()
    chip, gap = 96, 12
    w = gap + len(pal) * (chip + gap)
    # plain: base row + shadow + highlight, no text at all
    plain_path = os.path.join(out, "swatch-plain.png")
    lab_path = os.path.join(out, "swatch-labeled.png")
    guard(plain_path, force)
    guard(lab_path, force)
    img = Image.new("RGB", (w, gap + 3 * (chip // 2) + gap + chip), (244, 244, 244))
    d = ImageDraw.Draw(img)
    for i, p in enumerate(pal):
        x = gap + i * (chip + gap)
        d.rectangle([x, gap, x + chip, gap + chip], fill=p["hex"])
        y = gap + chip
        for key in ("highlight", "shadow"):
            d.rectangle([x, y, x + chip, y + chip // 2], fill=p[key])
            y += chip // 2
    img.save(plain_path)
    lab = Image.new("RGB", (w, img.height + 64), (255, 255, 255))
    lab.paste(img, (0, 0))
    d = ImageDraw.Draw(lab)
    for i, p in enumerate(pal):
        x = gap + i * (chip + gap)
        ty = img.height + 4
        for line in (p["role"][:16], p["name"][:16], p["hex"], "sh " + p["shadow"]):
            d.text((x, ty), line, fill=(20, 20, 20), font=font)
            ty += 14
    lab.save(lab_path)
    print("wrote %s and %s" % (plain_path, lab_path))


def parse_figure(spec):
    parts = spec.split(":")
    if len(parts) not in (2, 3):
        raise ValueError("--figure needs NAME:HEADS[:SHOULDERS], got %r" % spec)
    heads = float(parts[1])
    sh = float(parts[2]) if len(parts) == 3 else 1.6
    if not (1.0 <= heads <= 9.0) or not (0.8 <= sh <= 4.0):
        raise ValueError("heads must be 1-9 and shoulders 0.8-4 head widths: %r" % spec)
    return parts[0], heads, sh


def cmd_mannequin(args):
    try:
        figs = [parse_figure(f) for f in args.figure]
    except ValueError as exc:
        sys.stderr.write("style_aids.py: %s\n" % exc)
        return 2
    need_pillow()
    from PIL import Image, ImageDraw, ImageFont
    guard(args.out, args.force)
    font = ImageFont.load_default()
    tallest = max(h for _, h, _ in figs)
    unit = (args.height - 60) / tallest          # px per head (same scale for all figures)
    col = int(max(unit * sh for _, _, sh in figs) * 1.6 + 40)
    W, H = 60 + col * len(figs), args.height
    img = Image.new("RGB", (W, H), (244, 244, 244))
    d = ImageDraw.Draw(img)
    ground = H - 30
    for k in range(int(tallest) + 1):            # head-unit ruler
        y = ground - k * unit
        d.line([0, y, W, y], fill=(222, 222, 222))
        d.text((4, y - 12), "%d" % k, fill=(120, 120, 120), font=font)
    gray, dark = (150, 150, 150), (110, 110, 110)
    for i, (name, heads, sh) in enumerate(figs):
        cx = 60 + col * i + col // 2
        top = ground - heads * unit
        hw = unit * 0.85                         # head width
        d.ellipse([cx - hw / 2, top, cx + hw / 2, top + unit], fill=gray)
        body_h = heads - 1.0
        neck = top + unit
        legs = body_h * 0.47 * unit
        torso_bottom = ground - legs
        sw = hw * sh
        d.polygon([(cx - sw / 2, neck + unit * 0.12), (cx + sw / 2, neck + unit * 0.12),
                   (cx + sw * 0.32, torso_bottom), (cx - sw * 0.32, torso_bottom)], fill=gray)
        lw = max(4, sw * 0.22)
        d.rectangle([cx - sw * 0.30, torso_bottom, cx - sw * 0.30 + lw, ground], fill=dark)
        d.rectangle([cx + sw * 0.30 - lw, torso_bottom, cx + sw * 0.30, ground], fill=dark)
        aw = max(3, lw * 0.8)
        arm_len = (torso_bottom - neck) * 1.05
        for sgn in (-1, 1):
            x0 = cx + sgn * sw / 2
            d.polygon([(x0, neck + unit * 0.15), (x0 + sgn * aw, neck + unit * 0.15),
                       (x0 + sgn * (aw + unit * 0.12), neck + arm_len),
                       (x0 + sgn * unit * 0.12, neck + arm_len)], fill=dark)
        d.text((cx - 40, ground + 6), "%s %.1fh %.1fsw" % (name[:12], heads, sh), fill=(30, 30, 30), font=font)
    od = os.path.dirname(args.out)
    if od:
        os.makedirs(od, exist_ok=True)
    img.save(args.out)
    print("wrote %s (%d figures, %.1f px per head)" % (args.out, len(figs), unit))
    return 0


def main():
    ap = argparse.ArgumentParser(description="Free style aids: palette shades and swatches, proportion mannequins.")
    ap.add_argument("--root", default=".", help="game project root; relative paths resolve from it (default: .)")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("palette", help="derive shades, check them, write palette.json and swatches")
    p.add_argument("--bible", required=True)
    p.add_argument("--out", required=True, help="folder for swatch PNGs (and palette.json unless --json)")
    p.add_argument("--json", help="path for palette.json (e.g. design/palette.json)")
    p.add_argument("--shadow-hue", default="#2B3550", help="hue mixed into shadows (default cool blue-gray)")
    p.add_argument("--highlight-hue", default="#FFF3D6", help="hue mixed into highlights (default warm cream)")
    p.add_argument("--darken", type=float, default=0.28)
    p.add_argument("--mix", type=float, default=0.25)
    p.add_argument("--force", action="store_true")
    p.add_argument("--json-only", action="store_true")
    p = sub.add_parser("mannequin", help="draw proportion mannequins in head units")
    p.add_argument("--figure", action="append", required=True, help="NAME:HEADS[:SHOULDERS]; repeatable")
    p.add_argument("--out", required=True)
    p.add_argument("--height", type=int, default=600)
    p.add_argument("--force", action="store_true")
    args = ap.parse_args()
    if not args.cmd:
        ap.print_help()
        return 2
    try:
        os.chdir(args.root)
    except OSError as exc:
        sys.stderr.write("style_aids.py: cannot use --root %s: %s\n" % (args.root, exc.strerror))
        return 2
    return cmd_palette(args) if args.cmd == "palette" else cmd_mannequin(args)


if __name__ == "__main__":
    sys.exit(main())
