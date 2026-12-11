#!/usr/bin/env python3
"""
render_schematic.py - check a grid map's level data and render its gameplay schematic.

Purpose
  Part of the game-locations skill (web-game-studio plugin). Reads one level data
  file (paths, entrances, goal, build pads, props, separators on a grid), checks the
  rules that decide whether a map is playable and generatable, and renders the
  schematic the user approves BEFORE any paid map art. With --overlay it draws the
  same data on top of a generated or approved map image, so you can prove that the
  data and the picture coincide (or list what code must overlay).

Usage
  python3 render_schematic.py LEVEL.json --out DIR
  python3 render_schematic.py LEVEL.json --out DIR --overlay art/locations/<id>/approved/map-v1.png
  python3 render_schematic.py LEVEL.json --out DIR --overlay MAP.png --crop 0,120,3072,1344
  python3 render_schematic.py LEVEL.json --ascii-only
  Every form takes --root DIR (game project root, default: current directory);
  relative LEVEL, --out and --overlay paths resolve from it.

Inputs
  LEVEL.json   level data, format in templates/level.example.json:
               grid {cols, rows, cell_px}; paths [{id, cells [[col,row],...], joins?}];
               entrances [{id, cell}]; goal {id, cell}; pads [{id, cell}];
               props [{id, kind: lever|trap|stash|hero_start|objective|other, cell, source}];
               separators [{kind: water|wall|void|cliff|..., cells}];
               targets {path_cells [min,max] or {route_id: [min,max]}, pads, pad_reach,
               min_touch_px};
               playfield_viewport {width, height} (smallest viewport, CSS px).
  --overlay    a map image; the grid is fitted to the whole image or to --crop x,y,w,h.

Outputs (in --out DIR)
  schematic.txt          ASCII schematic with legend
  schematic-report.json  counts and checks (pass / warn / error)
  schematic.png          rendered schematic        (needs Pillow)
  overlay.png            data drawn over the image (needs Pillow, only with --overlay)
  The ASCII schematic and a short report also go to stdout.

Checks (errors fail the run; warnings fail only with --strict)
  - every cell inside the grid; paths contiguous (4-neighbor steps), no repeated cells
  - each path starts at an entrance; ends at the goal (or at a cell of the path it joins)
  - lanes separated: two road cells that touch but are not consecutive on one path = merged lanes
  - pads not on road, separators or props; ids unique
  - counts vs targets: road cells per route, pad count
  - every pad within pad_reach cells (Chebyshev) of some road cell
  - touch size: one cell at the smallest viewport >= min_touch_px CSS px (default 44)
  - props have a "source" line (why this object exists in this place)

Dependencies
  Python 3.9+. Pillow is optional (PNG output); without it the script writes ASCII and
  JSON only and says so. Install: python3 -m pip install Pillow

Exit codes
  0 all checks pass   1 check errors (or warnings with --strict)   2 bad input or usage
"""

import argparse
import json
import os
import sys

LEGEND = [
    (".", "empty ground"),
    ("#", "road (enemy path)"),
    ("E", "entrance"),
    ("G", "goal"),
    ("P", "build pad"),
    ("L", "lever"),
    ("T", "trap (may sit on road)"),
    ("S", "stash"),
    ("H", "hero start"),
    ("O", "objective"),
    ("*", "other prop"),
    ("~", "water separator"),
    ("W", "wall / void / other separator"),
    ("!", "conflict: two things in one cell"),
]

PROP_CHAR = {"lever": "L", "trap": "T", "stash": "S", "hero_start": "H", "objective": "O"}


def fail_input(msg):
    sys.stderr.write("render_schematic: input error: %s\n" % msg)
    sys.exit(2)


def as_cell(value, where):
    if not (isinstance(value, (list, tuple)) and len(value) == 2
            and all(isinstance(v, int) for v in value)):
        fail_input("%s: expected [col, row] integers, got %r" % (where, value))
    return (value[0], value[1])


def load_level(path):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError) as exc:
        fail_input("cannot read %s: %s" % (path, exc))
    if not isinstance(data, dict):
        fail_input("top level must be an object")
    grid = data.get("grid") or {}
    for key in ("cols", "rows"):
        if not isinstance(grid.get(key), int) or grid[key] <= 0:
            fail_input("grid.%s must be a positive integer" % key)
    if not data.get("paths"):
        fail_input("at least one path is required")
    return data


class Checks:
    def __init__(self):
        self.items = []

    def add(self, level, code, message):
        self.items.append({"level": level, "code": code, "message": message})

    def error(self, code, message):
        self.add("error", code, message)

    def warn(self, code, message):
        self.add("warn", code, message)

    def ok(self, code, message):
        self.add("pass", code, message)

    def count(self, level):
        return sum(1 for i in self.items if i["level"] == level)


def analyze(data):
    checks = Checks()
    cols, rows = data["grid"]["cols"], data["grid"]["rows"]
    cell_px = data["grid"].get("cell_px")

    def inside(c):
        return 0 <= c[0] < cols and 0 <= c[1] < rows

    # --- paths -------------------------------------------------------------
    paths = []
    ids = set()
    for i, p in enumerate(data["paths"]):
        pid = p.get("id") or "path%d" % (i + 1)
        if pid in ids:
            checks.error("path-id", "duplicate path id %s" % pid)
        ids.add(pid)
        cells = [as_cell(c, "paths[%s]" % pid) for c in p.get("cells") or []]
        if not cells:
            fail_input("path %s has no cells" % pid)
        paths.append({"id": pid, "cells": cells, "joins": p.get("joins")})

    by_id = {p["id"]: p for p in paths}
    entrances = [(e.get("id", "entrance"), as_cell(e.get("cell"), "entrances"))
                 for e in data.get("entrances") or []]
    goal = data.get("goal")
    goal_cell = as_cell(goal.get("cell"), "goal") if goal else None
    entrance_cells = {c for _, c in entrances}

    road = {}  # cell -> list of (path id, index)
    for p in paths:
        seen = set()
        for idx, c in enumerate(p["cells"]):
            if not inside(c):
                checks.error("bounds", "path %s cell %s is outside the %dx%d grid" % (p["id"], list(c), cols, rows))
            if c in seen:
                checks.error("path-repeat", "path %s visits %s twice" % (p["id"], list(c)))
            seen.add(c)
            road.setdefault(c, []).append((p["id"], idx))
            if idx > 0:
                a = p["cells"][idx - 1]
                if abs(a[0] - c[0]) + abs(a[1] - c[1]) != 1:
                    checks.error("path-gap", "path %s jumps from %s to %s (steps must be to a side neighbor)"
                                 % (p["id"], list(a), list(c)))
        if p["cells"][0] not in entrance_cells:
            checks.error("path-start", "path %s starts at %s, which is not an entrance" % (p["id"], list(p["cells"][0])))
        last = p["cells"][-1]
        if p["joins"]:
            target = by_id.get(p["joins"])
            if not target:
                checks.error("path-join", "path %s joins unknown path %s" % (p["id"], p["joins"]))
            elif last not in target["cells"]:
                checks.error("path-join", "path %s must end on a cell of %s; %s is not on it"
                             % (p["id"], p["joins"], list(last)))
        elif goal_cell is None or last != goal_cell:
            checks.error("path-end", "path %s ends at %s, not at the goal %s"
                         % (p["id"], list(last), list(goal_cell) if goal_cell else None))

    # route lengths (own cells + remainder of the joined path)
    route_lengths = {}
    for p in paths:
        length = len(p["cells"])
        if p["joins"] and p["joins"] in by_id and p["cells"][-1] in by_id[p["joins"]]["cells"]:
            t = by_id[p["joins"]]["cells"]
            length += len(t) - t.index(p["cells"][-1]) - 1
        route_lengths[p["id"]] = length

    # merged lanes: touching road cells that are not consecutive on a shared path
    merged = []
    for c, owners in sorted(road.items()):
        for d in ((1, 0), (0, 1)):
            n = (c[0] + d[0], c[1] + d[1])
            if n not in road:
                continue
            consecutive = False
            for pid_a, ia in owners:
                for pid_b, ib in road[n]:
                    if pid_a == pid_b and abs(ia - ib) == 1:
                        consecutive = True
            if not consecutive:
                merged.append((c, n))
    if merged:
        sample = ", ".join("%s-%s" % (list(a), list(b)) for a, b in merged[:6])
        checks.error("merged-lanes", "%d place(s) where two road stretches touch without an empty cell between: %s"
                     % (len(merged), sample))
    else:
        checks.ok("merged-lanes", "every pair of parallel road stretches has at least one cell between them")

    # --- occupancy: pads, props, separators -------------------------------
    occupied = {}

    def claim(cell, what):
        occupied.setdefault(cell, []).append(what)

    for cid, c in entrances:
        if not inside(c):
            checks.error("bounds", "entrance %s outside the grid" % cid)
    if goal_cell and not inside(goal_cell):
        checks.error("bounds", "goal outside the grid")

    sep_cells = {}
    for s in data.get("separators") or []:
        kind = s.get("kind", "wall")
        for raw in s.get("cells") or []:
            c = as_cell(raw, "separators")
            if not inside(c):
                checks.error("bounds", "separator cell %s outside the grid" % list(c))
            if c in road:
                checks.error("separator-on-road", "separator (%s) cell %s is on the road" % (kind, list(c)))
            sep_cells[c] = kind
            claim(c, "separator:" + kind)

    pad_ids = set()
    pads = []
    for p in data.get("pads") or []:
        pid = p.get("id") or "pad"
        c = as_cell(p.get("cell"), "pads[%s]" % pid)
        if pid in pad_ids:
            checks.error("pad-id", "duplicate pad id %s" % pid)
        pad_ids.add(pid)
        if not inside(c):
            checks.error("bounds", "pad %s outside the grid" % pid)
        if c in road:
            checks.error("pad-on-road", "pad %s sits on the road at %s" % (pid, list(c)))
        claim(c, "pad:" + pid)
        pads.append((pid, c))

    props = []
    for p in data.get("props") or []:
        pid = p.get("id") or "prop"
        kind = p.get("kind", "other")
        c = as_cell(p.get("cell"), "props[%s]" % pid)
        if not inside(c):
            checks.error("bounds", "prop %s outside the grid" % pid)
        if c in road and kind != "trap":
            checks.error("prop-on-road", "%s %s sits on the road; only traps may" % (kind, pid))
        if not (p.get("source") or "").strip():
            checks.warn("prop-source", "%s %s has no source line (why does it exist in this place?)" % (kind, pid))
        claim(c, "%s:%s" % (kind, pid))
        props.append((pid, kind, c))

    for c, what in sorted(occupied.items()):
        if len(what) > 1:
            checks.error("cell-conflict", "cell %s holds %s" % (list(c), " + ".join(what)))

    # --- counts vs targets -------------------------------------------------
    targets = data.get("targets") or {}
    rng_all = targets.get("path_cells")
    for pid, length in sorted(route_lengths.items()):
        rng = rng_all.get(pid) if isinstance(rng_all, dict) else rng_all
        if isinstance(rng, list) and len(rng) == 2:
            if rng[0] <= length <= rng[1]:
                checks.ok("route-length", "route %s: %d road cells (target %d-%d)" % (pid, length, rng[0], rng[1]))
            else:
                checks.warn("route-length", "route %s: %d road cells, target %d-%d" % (pid, length, rng[0], rng[1]))
    want_pads = targets.get("pads")
    if isinstance(want_pads, int):
        if len(pads) == want_pads:
            checks.ok("pad-count", "%d pads (target %d)" % (len(pads), want_pads))
        else:
            checks.error("pad-count", "%d pads, target %d" % (len(pads), want_pads))

    reach = targets.get("pad_reach")
    if isinstance(reach, int) and road:
        far = []
        for pid, c in pads:
            dist = min(max(abs(c[0] - r[0]), abs(c[1] - r[1])) for r in road)
            if dist > reach:
                far.append("%s (%d)" % (pid, dist))
        if far:
            checks.warn("pad-reach", "pads farther than %d cells from any road: %s" % (reach, ", ".join(far)))
        else:
            checks.ok("pad-reach", "every pad is within %d cells of the road" % reach)

    # --- touch size --------------------------------------------------------
    vp = data.get("playfield_viewport") or {}
    min_touch = targets.get("min_touch_px", 44)
    touch_px = None
    if cell_px and vp.get("width") and vp.get("height"):
        scale = min(vp["width"] / float(cols * cell_px), vp["height"] / float(rows * cell_px))
        touch_px = round(cell_px * scale, 1)
        if touch_px >= min_touch:
            checks.ok("touch-size", "one cell is %.1f CSS px at %dx%d (min %d)"
                      % (touch_px, vp["width"], vp["height"], min_touch))
        else:
            checks.warn("touch-size", "one cell is %.1f CSS px at %dx%d, below %d: fewer columns or a bigger playfield"
                        % (touch_px, vp["width"], vp["height"], min_touch))
    else:
        checks.warn("touch-size", "no grid.cell_px or playfield_viewport: touch size not checked")

    if not entrances:
        checks.error("entrances", "no entrances")
    if goal_cell is None:
        checks.error("goal", "no goal")

    summary = {
        "id": data.get("id"),
        "version": data.get("version"),
        "grid": {"cols": cols, "rows": rows, "cell_px": cell_px},
        "route_lengths": route_lengths,
        "road_cells_total": len(road),
        "pads": len(pads),
        "entrances": len(entrances),
        "props": {k: sum(1 for _, kk, _ in props if kk == k) for k in sorted({kk for _, kk, _ in props})},
        "separators": {k: sum(1 for v in sep_cells.values() if v == k) for k in sorted(set(sep_cells.values()))},
        "cell_css_px_at_smallest_viewport": touch_px,
    }
    model = {
        "cols": cols, "rows": rows, "road": road, "paths": paths, "entrances": entrances,
        "goal": goal_cell, "pads": pads, "props": props, "separators": sep_cells, "occupied": occupied,
    }
    return checks, summary, model


def ascii_map(model):
    cols, rows = model["cols"], model["rows"]
    grid = [["." for _ in range(cols)] for _ in range(rows)]

    def put(c, ch):
        if 0 <= c[0] < cols and 0 <= c[1] < rows:
            cur = grid[c[1]][c[0]]
            grid[c[1]][c[0]] = ch if cur in (".", "#") or cur == ch else "!"

    for c in model["road"]:
        put(c, "#")
    for c, kind in model["separators"].items():
        put(c, "~" if kind == "water" else "W")
    for _, c in model["pads"]:
        put(c, "P")
    for _, kind, c in model["props"]:
        if kind == "trap" and c in model["road"]:
            grid[c[1]][c[0]] = "T"
        else:
            put(c, PROP_CHAR.get(kind, "*"))
    for _, c in model["entrances"]:
        if 0 <= c[0] < cols and 0 <= c[1] < rows:
            grid[c[1]][c[0]] = "E"
    if model["goal"] and 0 <= model["goal"][0] < cols and 0 <= model["goal"][1] < rows:
        grid[model["goal"][1]][model["goal"][0]] = "G"

    header = " " * 4 + " ".join(str(c % 10) for c in range(cols))
    lines = [header]
    for r in range(rows):
        lines.append("%3d " % r + " ".join(grid[r]))
    lines.append("")
    lines.append("Legend: " + "  ".join("%s %s" % (ch, name) for ch, name in LEGEND))
    return "\n".join(lines)


def render_png(model, summary, out_path, base_image=None, crop=None):
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return "Pillow not installed: PNG skipped (python3 -m pip install Pillow)"

    cols, rows = model["cols"], model["rows"]
    if base_image:
        img = Image.open(base_image).convert("RGBA")
        if crop:
            x0, y0, w, h = crop
        else:
            x0, y0, w, h = 0, 0, img.size[0], img.size[1]
        cw, ch = w / float(cols), h / float(rows)
        overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        alpha = 110
    else:
        cell = 48
        x0, y0, cw, ch = 0, 40, float(cell), float(cell)
        img = Image.new("RGBA", (cols * cell, rows * cell + 40), (246, 244, 238, 255))
        overlay = img
        draw = ImageDraw.Draw(img)
        alpha = 255

    try:  # Pillow >= 10.1 scales the default font; older versions ignore size
        font = ImageFont.load_default(size=max(11, int(min(cw, ch) / 5)))
    except TypeError:
        font = ImageFont.load_default()

    def box(c, inset=0.0):
        return (x0 + c[0] * cw + inset * cw, y0 + c[1] * ch + inset * ch,
                x0 + (c[0] + 1) * cw - inset * cw, y0 + (c[1] + 1) * ch - inset * ch)

    sep_fill = {"water": (90, 150, 210, alpha)}
    for c, kind in sorted(model["separators"].items()):
        draw.rectangle(box(c), fill=sep_fill.get(kind, (120, 110, 100, alpha)))
    for c in sorted(model["road"]):
        draw.rectangle(box(c), fill=(60, 60, 68, alpha))
    # path order: thin line through cell centers
    for p in model["paths"]:
        pts = [((x0 + (c[0] + 0.5) * cw), (y0 + (c[1] + 0.5) * ch)) for c in p["cells"]]
        if len(pts) > 1:
            draw.line(pts, fill=(255, 205, 80, 255), width=max(2, int(min(cw, ch) / 12)))
    for pid, c in model["pads"]:
        draw.ellipse(box(c, 0.15), outline=(40, 170, 110, 255), width=max(2, int(min(cw, ch) / 10)))
        draw.text((x0 + c[0] * cw + 3, y0 + c[1] * ch + 2), pid, fill=(20, 90, 60, 255), font=font)
    colors = {"lever": (230, 120, 30, 255), "trap": (200, 40, 60, 255), "stash": (150, 90, 200, 255),
              "hero_start": (40, 110, 220, 255), "objective": (240, 200, 0, 255)}
    for pid, kind, c in model["props"]:
        draw.rectangle(box(c, 0.3), fill=colors.get(kind, (120, 120, 120, 255)))
        draw.text((x0 + c[0] * cw + 3, y0 + (c[1] + 1) * ch - 13), PROP_CHAR.get(kind, "*"),
                  fill=(0, 0, 0, 255), font=font)
    for eid, c in model["entrances"]:
        draw.rectangle(box(c, 0.05), outline=(255, 80, 80, 255), width=3)
        draw.text((x0 + c[0] * cw + 3, y0 + c[1] * ch + 2), "E", fill=(255, 80, 80, 255), font=font)
    if model["goal"]:
        draw.rectangle(box(model["goal"], 0.05), outline=(255, 215, 0, 255), width=4)
        draw.text((x0 + model["goal"][0] * cw + 3, y0 + model["goal"][1] * ch + 2), "G",
                  fill=(255, 215, 0, 255), font=font)
    # grid lines
    grid_col = (0, 0, 0, 90) if base_image else (200, 196, 186, 255)
    for c in range(cols + 1):
        x = x0 + c * cw
        draw.line([(x, y0), (x, y0 + rows * ch)], fill=grid_col, width=1)
    for r in range(rows + 1):
        y = y0 + r * ch
        draw.line([(x0, y), (x0 + cols * cw, y)], fill=grid_col, width=1)

    title = "%s v%s | routes %s | pads %d" % (
        summary.get("id"), summary.get("version"),
        ", ".join("%s=%d" % kv for kv in sorted(summary["route_lengths"].items())), summary["pads"])
    if base_image:
        img = Image.alpha_composite(img, overlay)
        ImageDraw.Draw(img).text((x0 + 4, y0 + 4), title, fill=(255, 255, 255, 255), font=font)
    else:
        draw.text((6, 12), title, fill=(30, 30, 30, 255), font=font)
    img.convert("RGB").save(out_path, "PNG")
    return None


def parse_crop(text):
    try:
        parts = [int(v) for v in text.split(",")]
    except ValueError:
        fail_input("--crop must be x,y,w,h integers")
    if len(parts) != 4 or parts[2] <= 0 or parts[3] <= 0:
        fail_input("--crop must be x,y,w,h with positive w and h")
    return parts


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Check a grid map's level data and render its gameplay schematic (and an overlay on map art).")
    ap.add_argument("level", help="level data JSON (see templates/level.example.json)")
    ap.add_argument("--root", default=".", help="game project root (default: current directory); relative paths resolve from it")
    ap.add_argument("--out", help="output folder, e.g. art/locations/<id>/schematic")
    ap.add_argument("--overlay", help="map image to draw the grid and data over")
    ap.add_argument("--crop", help="x,y,w,h of the playfield inside the overlay image (default: whole image)")
    ap.add_argument("--ascii-only", action="store_true", help="print ASCII and checks, write nothing")
    ap.add_argument("--strict", action="store_true", help="treat warnings as failures")
    args = ap.parse_args(argv)
    rooted = lambda q: q if not q or os.path.isabs(q) else os.path.join(args.root, q)
    args.level, args.out, args.overlay = rooted(args.level), rooted(args.out), rooted(args.overlay)

    if not args.ascii_only and not args.out:
        ap.error("--out is required unless --ascii-only")
    if args.overlay and not os.path.isfile(args.overlay):
        fail_input("overlay image not found: %s" % args.overlay)
    crop = parse_crop(args.crop) if args.crop else None

    data = load_level(args.level)
    checks, summary, model = analyze(data)
    text = ascii_map(model)
    report = {"summary": summary, "checks": checks.items,
              "errors": checks.count("error"), "warnings": checks.count("warn")}

    print(text)
    print("")
    for item in checks.items:
        print("[%s] %s: %s" % (item["level"].upper(), item["code"], item["message"]))

    notes = []
    if not args.ascii_only:
        os.makedirs(args.out, exist_ok=True)
        with open(os.path.join(args.out, "schematic.txt"), "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
        with open(os.path.join(args.out, "schematic-report.json"), "w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=2, sort_keys=True)
            fh.write("\n")
        note = render_png(model, summary, os.path.join(args.out, "schematic.png"))
        if note:
            notes.append(note)
        if args.overlay:
            note = render_png(model, summary, os.path.join(args.out, "overlay.png"),
                              base_image=args.overlay, crop=crop)
            if note:
                notes.append(note)
    for n in notes:
        print("NOTE: " + n)

    failed = report["errors"] > 0 or (args.strict and report["warnings"] > 0)
    print("")
    print("RESULT: %s (%d error(s), %d warning(s))" % ("FAIL" if failed else "PASS",
                                                       report["errors"], report["warnings"]))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
