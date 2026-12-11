#!/usr/bin/env python3
"""trace_part.py - read coordinates and trace parts of an approved concept into point lists for code art.

Part of the web-game-studio plugin, skill game-build.

Purpose
  When code-drawn art must match an approved concept, trace the shapes instead of
  redrawing them by eye: eyeballed shapes drift and need many correction rounds,
  traced outlines matched on the first try in the source project. Trace ONE part per
  mask (one hand, one eye, the hat) - a mask that covers several parts (all exposed
  skin) yields one merged, useless outline.

Subcommands
  grid   Crop a box, enlarge it and draw a labeled coordinate grid, so you can read
         exact source coordinates (landmarks, anchor points, part boxes) by eye.
  zones  Quantize a box into K flat color zones and write a legend (zone index, hex,
         share of pixels). Use the zone numbers in `trace --mask zone:N`.
  trace  Mask one part (zone, color, HSV range, alpha, dark ink), keep the largest
         piece, trace its outline, simplify it, and map it into rig units with two
         anchor points. Writes JSON point lists; optional debug overlay; optional SVG
         through the Potrace binary when it is installed (dev-only tool, GPL - only the
         resulting curves ship, never the tool).

Usage (from the game project root, or pass --root)
  python3 trace_part.py grid art/characters/maren/approved/sheet-v3.png --box 820,410,160,160 --step 10 --scale 5 --out art/build/trace/maren-hand-grid.png
  python3 trace_part.py zones art/characters/maren/approved/sheet-v3.png --box 820,410,160,160 --k 6 --out art/build/trace/maren-hand-zones.png
  python3 trace_part.py trace art/characters/maren/approved/sheet-v3.png --box 820,410,160,160 --mask zone:2 --k 6 \
      --anchors "842,430:0,0;930,520:1,1" --epsilon 1.2 --out art/build/trace/maren-hand.json --debug art/build/trace/maren-hand-debug.png
  Mask forms: zone:N (with --k) | color:#rrggbb[:tol] | hsv:h0-h1,s0-s1,v0-v1 (0-360, 0-100, 0-100) |
              alpha[:min] | dark[:max_luma]
  Every subcommand has --help.

Outputs  PNG sheets; JSON {part, source, sha256, box, mask, units, contours:[{points, closed}]}.
Depends  Python 3.9+, Pillow. Optional: `potrace` binary for --svg. No network.
Exit     0 ok; 1 nothing matched the mask; 2 bad arguments or unreadable input; 3 missing dependency.
"""
import argparse
import colorsys
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

try:
    from PIL import Image, ImageDraw, ImageFilter
except ImportError:  # pragma: no cover
    sys.stderr.write("trace_part.py needs Pillow: python3 -m pip install Pillow\n")
    sys.exit(3)


def die(msg, code=2):
    sys.stderr.write("error: " + msg + "\n")
    sys.exit(code)


def resolve(root, p):
    return p if os.path.isabs(p) else os.path.join(root, p)


def rel(root, p):
    return os.path.relpath(p, root).replace(os.sep, "/")


def load(root, path):
    full = resolve(root, path)
    try:
        im = Image.open(full)
        im.load()
    except Exception as exc:  # noqa: BLE001
        die("cannot read %s: %s" % (path, exc))
    return full, im.convert("RGBA")


def crop_box(im, spec):
    if not spec:
        return im, (0, 0, im.width, im.height)
    try:
        x, y, w, h = [int(float(v)) for v in spec.split(",")]
    except ValueError:
        die("--box must be x,y,w,h")
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(im.width, x + w), min(im.height, y + h)
    if x1 <= x0 or y1 <= y0:
        die("--box is outside the image")
    return im.crop((x0, y0, x1, y1)), (x0, y0, x1 - x0, y1 - y0)


def save(img, root, path):
    full = resolve(root, path)
    os.makedirs(os.path.dirname(full) or ".", exist_ok=True)
    img.save(full)
    return full


# ---------------------------------------------------------------- grid

def cmd_grid(a):
    _, im = load(a.root, a.image)
    part, (bx, by, bw, bh) = crop_box(im, a.box)
    s = a.scale
    big = Image.new("RGBA", (bw * s, bh * s), (255, 255, 255, 255))
    checker = Image.new("RGBA", big.size, (255, 255, 255, 255))
    cd = ImageDraw.Draw(checker)
    for yy in range(0, big.height, 16):
        for xx in range(0, big.width, 16):
            if (xx // 16 + yy // 16) % 2:
                cd.rectangle((xx, yy, xx + 15, yy + 15), fill=(225, 225, 225, 255))
    big = checker
    up = part.resize((bw * s, bh * s), Image.NEAREST)
    big.paste(up, (0, 0), up)
    margin = 40
    sheet = Image.new("RGB", (big.width + margin, big.height + margin), (255, 255, 255))
    sheet.paste(big, (margin, margin), big)
    d = ImageDraw.Draw(sheet)
    first_x = ((bx + a.step - 1) // a.step) * a.step
    for gx in range(first_x, bx + bw + 1, a.step):
        X = margin + (gx - bx) * s
        major = (gx % (a.step * 5) == 0)
        d.line((X, margin, X, sheet.height), fill=(255, 0, 0) if major else (255, 150, 150), width=1)
        d.text((X + 2, 2 if major else 20), str(gx), fill=(160, 0, 0))
    first_y = ((by + a.step - 1) // a.step) * a.step
    for gy in range(first_y, by + bh + 1, a.step):
        Y = margin + (gy - by) * s
        major = (gy % (a.step * 5) == 0)
        d.line((margin, Y, sheet.width, Y), fill=(0, 0, 255) if major else (150, 150, 255), width=1)
        d.text((2, Y + 2), str(gy), fill=(0, 0, 160))
    out = save(sheet, a.root, a.out)
    print("grid -> %s (source box %d,%d,%d,%d; 1 source px = %d px)" % (rel(a.root, out), bx, by, bw, bh, s))
    return 0


# ---------------------------------------------------------------- zones

def quantize(part, k):
    rgb = Image.new("RGB", part.size, (255, 255, 255))
    rgb.paste(part, (0, 0), part)
    q = rgb.quantize(colors=k, method=Image.MEDIANCUT)
    pal = q.getpalette()[: 3 * k]
    return q, [tuple(pal[i * 3:i * 3 + 3]) for i in range(k)]


def cmd_zones(a):
    _, im = load(a.root, a.image)
    part, box = crop_box(im, a.box)
    q, pal = quantize(part, a.k)
    counts = q.histogram()[: a.k]
    total = float(sum(counts)) or 1.0
    s = a.scale
    zimg = q.convert("RGB").resize((part.width * s, part.height * s), Image.NEAREST)
    legend_w = 190
    sheet = Image.new("RGB", (zimg.width + legend_w, max(zimg.height, 24 * a.k + 10)), (255, 255, 255))
    sheet.paste(zimg, (0, 0))
    d = ImageDraw.Draw(sheet)
    legend = []
    for i, c in enumerate(pal):
        y = 8 + i * 24
        d.rectangle((zimg.width + 8, y, zimg.width + 28, y + 18), fill=c, outline=(0, 0, 0))
        hexc = "#%02x%02x%02x" % c
        share = counts[i] / total
        d.text((zimg.width + 34, y + 3), "zone %d %s %4.1f%%" % (i, hexc, 100 * share), fill=(0, 0, 0))
        legend.append({"zone": i, "hex": hexc, "share": round(share, 4)})
    out = save(sheet, a.root, a.out)
    print("zones -> %s" % rel(a.root, out))
    for z in legend:
        print("  zone %(zone)d %(hex)s %(share).3f" % z)
    if a.json:
        full = resolve(a.root, a.json)
        with open(full, "w", encoding="utf-8") as fh:
            json.dump({"box": list(box), "k": a.k, "zones": legend}, fh, indent=1)
    return 0


# ---------------------------------------------------------------- masks

def make_mask(part, spec, k):
    w, h = part.size
    px = part.load()
    m = Image.new("L", (w, h), 0)
    mp = m.load()
    kind, _, arg = spec.partition(":")
    if kind == "zone":
        q, _ = quantize(part, k)
        qp = q.load()
        z = int(arg)
        for y in range(h):
            for x in range(w):
                if px[x, y][3] > 16 and qp[x, y] == z:
                    mp[x, y] = 255
    elif kind == "color":
        hexc, _, tol = arg.partition(":")
        hexc = hexc.lstrip("#")
        tgt = tuple(int(hexc[i:i + 2], 16) for i in (0, 2, 4))
        tol = int(tol or 24)
        for y in range(h):
            for x in range(w):
                p = px[x, y]
                if p[3] > 16 and max(abs(p[i] - tgt[i]) for i in range(3)) <= tol:
                    mp[x, y] = 255
    elif kind == "hsv":
        try:
            (h0, h1), (s0, s1), (v0, v1) = [tuple(float(v) for v in r.split("-")) for r in arg.split(",")]
        except ValueError:
            die("hsv mask must be hsv:h0-h1,s0-s1,v0-v1")
        for y in range(h):
            for x in range(w):
                p = px[x, y]
                if p[3] <= 16:
                    continue
                hh, ss, vv = colorsys.rgb_to_hsv(p[0] / 255.0, p[1] / 255.0, p[2] / 255.0)
                hd = hh * 360
                in_h = (h0 <= hd <= h1) if h0 <= h1 else (hd >= h0 or hd <= h1)
                if in_h and s0 <= ss * 100 <= s1 and v0 <= vv * 100 <= v1:
                    mp[x, y] = 255
    elif kind == "alpha":
        thr = int(arg or 16)
        m = part.getchannel("A").point(lambda v: 255 if v > thr else 0)
    elif kind == "dark":
        thr = int(arg or 60)
        lum = part.convert("L")
        a_ch = part.getchannel("A")
        m = Image.eval(lum, lambda v: 255 if v <= thr else 0)
        m = Image.composite(m, Image.new("L", m.size, 0), a_ch.point(lambda v: 255 if v > 16 else 0))
    else:
        die("unknown mask kind: " + spec)
    return m


def components(mask):
    """Connected 4-neighbour components of a binary mask -> list of pixel index lists."""
    w, h = mask.size
    data = bytearray(mask.tobytes())
    comps = []
    start = data.find(255)
    while start != -1:
        stack, comp = [start], []
        data[start] = 0
        while stack:
            i = stack.pop()
            comp.append(i)
            x, y = i % w, i // w
            for j, ok in ((i - 1, x > 0), (i + 1, x < w - 1), (i - w, y > 0), (i + w, y < h - 1)):
                if ok and data[j] == 255:
                    data[j] = 0
                    stack.append(j)
        comps.append(comp)
        start = data.find(255, start + 1)
    return comps


def outline(pixels, w):
    """Closed outer contours on the pixel-corner lattice for one component."""
    inside = set(pixels)
    nxt = {}
    for i in pixels:
        x, y = i % w, i // w
        def out(xx, yy):
            return xx < 0 or yy < 0 or xx >= w or (yy * w + xx) not in inside
        if out(x, y - 1):
            nxt.setdefault((x, y), []).append((x + 1, y))
        if out(x + 1, y):
            nxt.setdefault((x + 1, y), []).append((x + 1, y + 1))
        if out(x, y + 1):
            nxt.setdefault((x + 1, y + 1), []).append((x, y + 1))
        if out(x - 1, y):
            nxt.setdefault((x, y + 1), []).append((x, y))
    loops = []
    while nxt:
        start = next(iter(nxt))
        loop, cur = [start], start
        while True:
            outs = nxt.get(cur)
            if not outs:
                break
            n = outs.pop()
            if not outs:
                del nxt[cur]
            if n == start:
                break
            loop.append(n)
            cur = n
        if len(loop) >= 4:
            loops.append(loop)
    return loops


def signed_area(pts):
    s = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        s += x0 * y1 - x1 * y0
    return s / 2.0


def drop_collinear(pts):
    out = []
    n = len(pts)
    for i in range(n):
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
        if (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) != 0:
            out.append(b)
    return out


def rdp(pts, eps):
    if len(pts) < 3:
        return pts
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    dx, dy = x1 - x0, y1 - y0
    norm = (dx * dx + dy * dy) ** 0.5
    best, idx = -1.0, 0
    for i in range(1, len(pts) - 1):
        px, py = pts[i]
        d = abs(dy * px - dx * py + x1 * y0 - y1 * x0) / norm if norm else ((px - x0) ** 2 + (py - y0) ** 2) ** 0.5
        if d > best:
            best, idx = d, i
    if best > eps:
        return rdp(pts[: idx + 1], eps)[:-1] + rdp(pts[idx:], eps)
    return [pts[0], pts[-1]]


def simplify_closed(pts, eps):
    pts = drop_collinear(pts)
    if len(pts) < 4:
        return pts
    # split at the point farthest from the first one, simplify both halves
    far = max(range(len(pts)), key=lambda i: (pts[i][0] - pts[0][0]) ** 2 + (pts[i][1] - pts[0][1]) ** 2)
    a = rdp(pts[: far + 1], eps)
    b = rdp(pts[far:] + [pts[0]], eps)
    return a[:-1] + b[:-1]


def anchor_transform(spec):
    """'x1,y1:u1,v1;x2,y2:u2,v2' -> function mapping source px to rig units (similarity)."""
    try:
        p1, p2 = spec.split(";")
        (s1, t1), (s2, t2) = [tuple(tuple(float(v) for v in side.split(",")) for side in p.split(":"))
                              for p in (p1, p2)]
    except ValueError:
        die('--anchors must be "x1,y1:u1,v1;x2,y2:u2,v2"')
    A1, A2, U1, U2 = complex(*s1), complex(*s2), complex(*t1), complex(*t2)
    if A1 == A2:
        die("the two source anchors must differ")
    a = (U2 - U1) / (A2 - A1)
    b = U1 - a * A1
    return lambda x, y: ((a * complex(x, y) + b).real, (a * complex(x, y) + b).imag)


def cmd_trace(a):
    full, im = load(a.root, a.image)
    part, (bx, by, bw, bh) = crop_box(im, a.box)
    mask = make_mask(part, a.mask, a.k)
    if a.grow:
        mask = mask.filter(ImageFilter.MaxFilter(2 * a.grow + 1))
    if a.shrink:
        mask = mask.filter(ImageFilter.MinFilter(2 * a.shrink + 1))
    comps = [c for c in components(mask) if len(c) >= a.min_area]
    if not comps:
        print("nothing matched the mask %s in box %d,%d,%d,%d" % (a.mask, bx, by, bw, bh))
        return 1
    comps.sort(key=len, reverse=True)
    if not a.all:
        comps = comps[:1]
    fx = anchor_transform(a.anchors) if a.anchors else (lambda x, y: (x, y))
    contours = []
    for comp in comps:
        loops = outline(comp, bw)
        outer = max(loops, key=lambda l: abs(signed_area(l)))
        simp = simplify_closed(outer, a.epsilon)
        pts = [fx(x + bx, y + by) for x, y in simp]
        contours.append({"area_px": len(comp), "points": [[round(x, a.digits), round(y, a.digits)] for x, y in pts],
                         "closed": True})
    h = hashlib.sha256(open(full, "rb").read()).hexdigest()
    result = {"part": a.name or os.path.splitext(os.path.basename(a.out))[0], "source": rel(a.root, full),
              "sha256": h, "box": [bx, by, bw, bh], "mask": a.mask, "units": "rig" if a.anchors else "source px",
              "anchors": a.anchors, "epsilon": a.epsilon, "contours": contours}
    out = resolve(a.root, a.out)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1)
    print("trace -> %s: %d contour(s), %s points" % (rel(a.root, out), len(contours),
                                                    "+".join(str(len(c["points"])) for c in contours)))
    if a.debug:
        s = a.scale
        dbg = part.resize((bw * s, bh * s), Image.NEAREST).convert("RGB")
        tint = Image.new("RGB", dbg.size, (255, 0, 160))
        dbg = Image.composite(Image.blend(dbg, tint, 0.35), dbg, mask.resize(dbg.size, Image.NEAREST))
        d = ImageDraw.Draw(dbg)
        for comp in comps:
            loops = outline(comp, bw)
            outer = max(loops, key=lambda l: abs(signed_area(l)))
            simp = simplify_closed(outer, a.epsilon)
            d.line([(x * s, y * s) for x, y in simp + simp[:1]], fill=(0, 200, 255), width=2)
            for x, y in simp:
                d.ellipse((x * s - 3, y * s - 3, x * s + 3, y * s + 3), fill=(255, 255, 0))
        save(dbg, a.root, a.debug)
        print("debug -> %s" % a.debug)
    if a.svg:
        if not shutil.which("potrace"):
            die("--svg needs the potrace binary (dev-only, GPL; e.g. `brew install potrace` or the OS "
                "package manager) - ask the user before installing", 3)
        keep = Image.new("L", mask.size, 0)
        kp = keep.load()
        for comp in comps:
            for i in comp:
                kp[i % bw, i // bw] = 255
        tmp = tempfile.mkdtemp(prefix="trace-")
        try:
            pbm = os.path.join(tmp, "mask.pbm")
            keep.point(lambda v: 0 if v else 255).convert("1").save(pbm)
            svg = resolve(a.root, a.svg)
            os.makedirs(os.path.dirname(svg) or ".", exist_ok=True)
            res = subprocess.run(["potrace", "-s", "-o", svg, pbm], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            if res.returncode != 0:
                die("potrace failed: " + res.stderr.decode(errors="replace"))
            print("svg -> %s (potrace curves, source box coordinates)" % a.svg)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Coordinate grids, color zones and per-part outline tracing "
                                             "from approved concept images.")
    ap.add_argument("--root", default=".", help="game project root (default: current directory)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("grid", help="enlarged crop with a labeled coordinate grid")
    p.add_argument("image")
    p.add_argument("--box", help="x,y,w,h in source px (default: whole image)")
    p.add_argument("--step", type=int, default=10, help="grid step in source px (every 5th line is bold)")
    p.add_argument("--scale", type=int, default=4, help="enlargement factor")
    p.add_argument("--out", required=True)

    p = sub.add_parser("zones", help="K flat color zones with a legend")
    p.add_argument("image")
    p.add_argument("--box")
    p.add_argument("--k", type=int, default=6)
    p.add_argument("--scale", type=int, default=3)
    p.add_argument("--out", required=True)
    p.add_argument("--json", help="also write the legend as JSON")

    p = sub.add_parser("trace", help="mask one part, trace, simplify, map to rig units")
    p.add_argument("image")
    p.add_argument("--box", help="x,y,w,h around the part in source px")
    p.add_argument("--mask", required=True,
                   help="zone:N | color:#rrggbb[:tol] | hsv:h0-h1,s0-s1,v0-v1 | alpha[:min] | dark[:max_luma]")
    p.add_argument("--k", type=int, default=6, help="zone count for zone masks (same as in `zones`)")
    p.add_argument("--grow", type=int, default=0, help="dilate the mask by N px")
    p.add_argument("--shrink", type=int, default=0, help="erode the mask by N px")
    p.add_argument("--min-area", type=int, default=12, help="ignore specks smaller than this")
    p.add_argument("--all", action="store_true", help="keep every piece, not only the largest")
    p.add_argument("--epsilon", type=float, default=1.0, help="simplification tolerance in source px")
    p.add_argument("--anchors", help='"x1,y1:u1,v1;x2,y2:u2,v2" source px -> rig units')
    p.add_argument("--digits", type=int, default=3)
    p.add_argument("--name", help="part name in the JSON")
    p.add_argument("--out", required=True, help="JSON output")
    p.add_argument("--debug", help="PNG overlay of mask and points")
    p.add_argument("--scale", type=int, default=4, help="enlargement of the debug overlay")
    p.add_argument("--svg", help="also write Potrace curves as SVG (needs the potrace binary)")

    a = ap.parse_args(argv)
    a.root = os.path.abspath(a.root)
    return {"grid": cmd_grid, "zones": cmd_zones, "trace": cmd_trace}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
