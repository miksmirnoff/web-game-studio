#!/usr/bin/env python3
"""
scene_audit.py - audit the spec of a living (animated) background before and after building it.

Purpose
  Part of the game-locations skill (web-game-studio plugin). Living backgrounds fail in
  a few repeatable ways: objects pop in or fade out in mid-air, layers cut by the
  source image's edge scroll with a straight cut edge, every screen restarts the scene
  at t = 0 so the same moment repeats, lights pulse in lockstep, vehicles race at
  implausible speeds or meet on one track. This script checks a JSON spec of the scene
  for all of them, across every viewport the game supports.

Usage
  python3 scene_audit.py SCENE.json
  python3 scene_audit.py SCENE.json --json reviews/scene-audit-harbor-night.json --strict
  python3 scene_audit.py SCENE.json --horizon 1800 --step 0.05
  --root DIR (game project root, default: current directory): relative SCENE and --json
  paths resolve from it.

Inputs
  SCENE.json   spec, format in templates/living-scene.example.json. Units: source-image
               pixels and seconds. Mover "start"/"end" are sprite CENTER positions.
               fit: cover | contain; anchor [ax, ay] (0.5 = centered crop);
               clip_to_image: whether the renderer clips drawing to the image rectangle.
               layers [{id, bbox [x,y,w,h], moves, motion: scroll|drift|breathe|code|none}]
               occluders [{id, bbox, shape: contour|rect}]
               movers [{id, kind, track, sprite_size [w,h], start, end, duration_s,
                        period_s, phase_s, speed_kmh [min,max]?}]
               periods {name: seconds}; clock {model: shared|per-scene-offset|restart,
               exact_loop_s}; readers [screen ids]; px_per_meter (for km/h).
               viewports: omit to use every row of <root>/design/viewports.json (the
               project's one viewport matrix, ids such as phone-s, laptop; without that
               file, the six reference rows phone-s ... full-hd); or a list of
               {"id", "w", "h"} rows or [w, h] pairs to audit other windows.

Checks
  edge-cut     a scrolling/drifting layer whose bbox touches the image edge     -> error
  spawn        visible share of a mover at spawn and despawn, against the image
               edge and inside every viewport crop; anything above 0 %            -> error
  occluder     spawning behind a rectangular (not contour) occluder              -> warning
  speed        km/h outside the mover's band (default 60-110 for vehicle/train)  -> warning
  overlap      two movers on one track overlapping in time and space, or one
               mover whose duration exceeds its period                           -> error
  lockstep     two periods in a small-integer ratio (1:1, 1:2, 2:3 ...), or the
               whole scene repeating in under 10 minutes                          -> warning
  exact-loop   with clock.exact_loop_s > 0: every period must divide the loop    -> error
  clock        model "restart" with more than one reader                          -> error

Outputs
  Markdown report on stdout; --json PATH writes the same findings as JSON.

Dependencies
  Python 3.9+ standard library only.

Exit codes
  0 no errors (and no warnings with --strict)   1 findings   2 bad input or usage
"""

import argparse
import json
import math
import os
import sys
from fractions import Fraction

# The reference rows of ../game-ux-ui/templates/viewports.json (owned by game-ux-ui; same as viewport_walk.mjs DEFAULT_MATRIX).
REFERENCE_VIEWPORTS = (("phone-s", 667, 375), ("phone-l", 844, 390), ("tablet", 1024, 768),
                       ("laptop", 1300, 750), ("desktop", 1440, 900), ("full-hd", 1920, 1080))
DEFAULT_SPEED = {"vehicle": [60, 110], "train": [60, 110], "tram": [20, 70], "car": [30, 90]}
EDGE_TOL = 1.0


def fail_input(msg):
    sys.stderr.write("scene_audit: input error: %s\n" % msg)
    sys.exit(2)


def rect_area(r):
    return max(0.0, r[2]) * max(0.0, r[3])


def intersect(a, b):
    x0, y0 = max(a[0], b[0]), max(a[1], b[1])
    x1, y1 = min(a[0] + a[2], b[0] + b[2]), min(a[1] + a[3], b[1] + b[3])
    if x1 <= x0 or y1 <= y0:
        return None
    return (x0, y0, x1 - x0, y1 - y0)


def sprite_rect(center, size):
    return (center[0] - size[0] / 2.0, center[1] - size[1] / 2.0, float(size[0]), float(size[1]))


def visible_rect(src_w, src_h, vw, vh, fit, anchor, clip):
    """The part of source space that a viewport shows."""
    if fit == "contain":
        s = min(vw / float(src_w), vh / float(src_h))
    else:
        s = max(vw / float(src_w), vh / float(src_h))
    w, h = vw / s, vh / s
    x = (src_w - w) * anchor[0]
    y = (src_h - h) * anchor[1]
    r = (x, y, w, h)
    if clip:
        r = intersect(r, (0.0, 0.0, float(src_w), float(src_h)))
    return r


def visible_share(sprite, view, occluders):
    if view is None:
        return 0.0
    vis = intersect(sprite, view)
    if vis is None:
        return 0.0
    area = rect_area(vis)
    for occ in occluders:
        hidden = intersect(vis, occ)
        if hidden:
            area -= rect_area(hidden)
    return max(0.0, area) / rect_area(sprite)


def load(path):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError) as exc:
        fail_input("cannot read %s: %s" % (path, exc))
    if not isinstance(data, dict):
        fail_input("top level must be an object")
    size = data.get("source_size")
    if not (isinstance(size, list) and len(size) == 2 and all(isinstance(v, (int, float)) and v > 0 for v in size)):
        fail_input("source_size must be [width, height]")
    return data


def load_viewports(data, root):
    """[(label, w, h)] from the spec, else from design/viewports.json, else the reference rows."""
    rows = data.get("viewports")
    source = "spec"
    if rows is None:
        path = os.path.join(root, "design", "viewports.json")
        if not os.path.isfile(path):
            return list(REFERENCE_VIEWPORTS), "the built-in reference rows (no design/viewports.json)"
        try:
            with open(path, "r", encoding="utf-8") as fh:
                rows = json.load(fh).get("viewports")
        except (OSError, ValueError, AttributeError) as exc:
            fail_input("cannot read %s: %s" % (path, exc))
        source = "design/viewports.json"
    if not isinstance(rows, list) or not rows:
        fail_input("viewports must be a non-empty list of {id, w, h} or [w, h]")
    out = []
    for r in rows:
        if isinstance(r, dict) and isinstance(r.get("w"), (int, float)) and isinstance(r.get("h"), (int, float)):
            out.append((str(r.get("id") or "%dx%d" % (r["w"], r["h"])), r["w"], r["h"]))
        elif isinstance(r, list) and len(r) == 2 and all(isinstance(v, (int, float)) and v > 0 for v in r):
            out.append(("%dx%d" % (r[0], r[1]), r[0], r[1]))
        else:
            fail_input("bad viewport row %r: use {id, w, h} or [w, h]" % (r,))
    return out, source


def audit(data, horizon, step, root="."):
    findings = []

    def add(level, code, msg):
        findings.append({"level": level, "code": code, "message": msg})

    W, H = data["source_size"]
    image = (0.0, 0.0, float(W), float(H))
    fit = data.get("fit", "cover")
    if fit not in ("cover", "contain"):
        fail_input("fit must be cover or contain")
    anchor = data.get("anchor", [0.5, 0.5])
    clip = bool(data.get("clip_to_image", True))
    viewports, vp_source = load_viewports(data, root)
    add("pass", "viewports", "audited %d viewport(s) from %s: %s"
        % (len(viewports), vp_source, ", ".join(v[0] for v in viewports)))

    if fit == "contain" and not clip:
        add("warn", "letterbox", "fit=contain without clip_to_image: objects outside the image show in the "
            "letterbox bars; clip drawing to the image rectangle")

    # --- edge-cut layers ---------------------------------------------------
    for layer in data.get("layers") or []:
        bx, by, bw, bh = layer.get("bbox", [0, 0, 0, 0])
        touches = []
        if bx <= EDGE_TOL:
            touches.append("left")
        if by <= EDGE_TOL:
            touches.append("top")
        if bx + bw >= W - EDGE_TOL:
            touches.append("right")
        if by + bh >= H - EDGE_TOL:
            touches.append("bottom")
        motion = layer.get("motion", "none")
        if touches and layer.get("moves") and motion in ("scroll", "drift"):
            add("error", "edge-cut", "layer %s touches the %s edge of the source image and %ss: its cut edge "
                "will travel across the screen. Keep it in place (breathe) or extend the art"
                % (layer.get("id"), "/".join(touches), motion))
        elif touches and layer.get("moves") and motion == "breathe":
            add("pass", "edge-cut", "layer %s is edge-cut and only breathes in place" % layer.get("id"))

    # --- spawn / despawn visibility -----------------------------------------
    occs = []
    for o in data.get("occluders") or []:
        occs.append((o.get("id"), tuple(float(v) for v in o.get("bbox", [0, 0, 0, 0])), o.get("shape", "rect")))
    occ_rects = [r for _, r, _ in occs]
    views = []
    for label, vw, vh in viewports:
        views.append((label, visible_rect(W, H, vw, vh, fit, anchor, clip)))

    movers = data.get("movers") or []
    for m in movers:
        mid = m.get("id")
        size = m.get("sprite_size")
        if not size or "start" not in m or "end" not in m:
            fail_input("mover %s needs sprite_size, start and end" % mid)
        for label in ("start", "end"):
            rect = sprite_rect(m[label], size)
            on_image = visible_share(rect, image, occ_rects)
            worst = (on_image, "image")
            for name, view in views:
                share = visible_share(rect, view, occ_rects)
                if share > worst[0]:
                    worst = (share, name)
            when = "spawn" if label == "start" else "despawn"
            if worst[0] > 1e-9:
                add("error", "spawn", "mover %s is %.0f %% visible at %s (%s): it will pop %s. Start and end it "
                    "fully outside the image edge or fully behind a contour-masked object"
                    % (mid, worst[0] * 100, when, worst[1], "in" if label == "start" else "out"))
            else:
                add("pass", "spawn", "mover %s is 0 %% visible at %s in every viewport" % (mid, when))
            for oid, orect, shape in occs:
                if intersect(rect, orect) and intersect(rect, image) and shape != "contour":
                    add("warn", "occluder", "mover %s hides behind %s, a rectangle: a straight cut edge may show "
                        "in the air. Trace a contour mask" % (mid, oid))

    # --- speeds ---------------------------------------------------------------
    ppm = data.get("px_per_meter")
    for m in movers:
        band = m.get("speed_kmh") or DEFAULT_SPEED.get(m.get("kind", ""))
        dist = math.hypot(m["end"][0] - m["start"][0], m["end"][1] - m["start"][1])
        dur = float(m.get("duration_s") or 0)
        if not ppm or dur <= 0:
            add("warn", "speed", "mover %s: need px_per_meter and duration_s to check speed" % m.get("id"))
            continue
        kmh = dist / float(ppm) / dur * 3.6
        if band:
            if band[0] <= kmh <= band[1]:
                add("pass", "speed", "mover %s: %.0f km/h (band %s-%s)" % (m.get("id"), kmh, band[0], band[1]))
            else:
                add("warn", "speed", "mover %s: %.0f km/h, outside %s-%s km/h; change duration_s to %.1f-%.1f s"
                    % (m.get("id"), kmh, band[0], band[1],
                       dist / float(ppm) / (band[1] / 3.6), dist / float(ppm) / (band[0] / 3.6)))
        else:
            add("pass", "speed", "mover %s: %.0f km/h (no band set)" % (m.get("id"), kmh))

    # --- same-track overlap ----------------------------------------------------
    def position(m, t):
        period = float(m.get("period_s") or 0)
        dur = float(m.get("duration_s") or 0)
        if period <= 0 or dur <= 0:
            return None
        local = (t - float(m.get("phase_s", 0))) % period
        if local >= dur:
            return None
        u = local / dur
        return (m["start"][0] + (m["end"][0] - m["start"][0]) * u,
                m["start"][1] + (m["end"][1] - m["start"][1]) * u)

    for m in movers:
        if float(m.get("duration_s") or 0) > float(m.get("period_s") or 0) > 0:
            add("error", "overlap", "mover %s lasts %.1f s but repeats every %.1f s: two copies on one track"
                % (m.get("id"), m["duration_s"], m["period_s"]))
    tracks = {}
    for m in movers:
        tracks.setdefault(m.get("track") or m.get("id"), []).append(m)
    for track, group in sorted(tracks.items()):
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                a, b = group[i], group[j]
                hit = None
                n = int(horizon / step)
                for k in range(n):
                    t = k * step
                    pa, pb = position(a, t), position(b, t)
                    if pa and pb and intersect(sprite_rect(pa, a["sprite_size"]), sprite_rect(pb, b["sprite_size"])):
                        if intersect(sprite_rect(pa, a["sprite_size"]), image):
                            hit = t
                            break
                if hit is not None:
                    add("error", "overlap", "movers %s and %s meet on track %s at t = %.1f s; shift phase_s or period_s"
                        % (a.get("id"), b.get("id"), track, hit))
                else:
                    add("pass", "overlap", "movers %s and %s never meet on track %s within %d s"
                        % (a.get("id"), b.get("id"), track, horizon))

    # --- periods ------------------------------------------------------------------
    periods = {}
    for m in movers:
        if m.get("period_s"):
            periods["mover:" + str(m.get("id"))] = float(m["period_s"])
    for k, v in (data.get("periods") or {}).items():
        periods[k] = float(v)
    clock = data.get("clock") or {}
    loop = float(clock.get("exact_loop_s") or 0)
    names = sorted(periods)
    if loop > 0:
        for k in names:
            ratio = loop / periods[k]
            if abs(ratio - round(ratio)) > 1e-6 or round(ratio) < 1:
                add("error", "exact-loop", "%s period %.3f s does not divide the exact loop %.3f s" % (k, periods[k], loop))
        add("warn", "exact-loop", "exact loop mode is for capturing a seamless video; in-game scenes should use "
            "incommensurable periods on one continuous clock")
    else:
        lockstep = []
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                a, b = periods[names[i]], periods[names[j]]
                r = max(a, b) / min(a, b)
                f = Fraction(r).limit_denominator(3)
                if f.numerator <= 3 and abs(r - float(f)) / r < 0.01:
                    lockstep.append("%s/%s = %s:%s" % (names[i], names[j], f.numerator, f.denominator))
        if lockstep:
            add("warn", "lockstep", "periods in small-integer ratios will pulse or meet in step: %s. Use periods like "
                "23, 31, 37 s" % "; ".join(lockstep))
        else:
            add("pass", "lockstep", "no two periods are in a 1:1, 1:2, 1:3, 2:3 ratio")
        tenths = [int(round(p * 10)) for p in periods.values() if p > 0]
        if tenths:
            lcm = tenths[0]
            for t in tenths[1:]:
                lcm = lcm * t // math.gcd(lcm, t)
                if lcm > 6000 * 10:
                    break
            if lcm / 10.0 < 600:
                add("warn", "lockstep", "the whole scene repeats every %.1f s (under 10 minutes)" % (lcm / 10.0))

    # --- clock and readers ----------------------------------------------------------
    readers = data.get("readers") or []
    model = clock.get("model", "")
    if model == "restart":
        if len(readers) > 1:
            add("error", "clock", "clock restarts at t = 0 on each of %d screens (%s): every screen shows the same "
                "moment. Use one shared clock with a random safe start phase" % (len(readers), ", ".join(readers)))
        else:
            add("warn", "clock", "clock restarts at t = 0; fine for one reader only")
    elif model in ("shared", "per-scene-offset"):
        add("pass", "clock", "clock model %s" % model)
    else:
        add("error", "clock", "clock.model must be shared, per-scene-offset or restart")
    if not readers:
        add("warn", "readers", "no readers listed: grep the code for every screen that renders this scene")
    else:
        add("pass", "readers", "check each reader in the build: %s" % ", ".join(readers))
    return findings


def main(argv=None):
    ap = argparse.ArgumentParser(description="Audit a living background spec: spawns, edge-cut layers, speeds, "
                                             "track overlaps, periods, clock.")
    ap.add_argument("scene", help="scene spec JSON (see templates/living-scene.example.json)")
    ap.add_argument("--root", default=".", help="game project root (default: current directory); relative paths resolve from it")
    ap.add_argument("--json", help="also write findings to this JSON file")
    ap.add_argument("--horizon", type=float, default=900.0, help="seconds simulated for track overlaps (default 900)")
    ap.add_argument("--step", type=float, default=0.1, help="simulation step in seconds (default 0.1)")
    ap.add_argument("--strict", action="store_true", help="warnings fail the run")
    args = ap.parse_args(argv)
    rooted = lambda q: q if not q or os.path.isabs(q) else os.path.join(args.root, q)
    args.scene, args.json = rooted(args.scene), rooted(args.json)
    if args.step <= 0 or args.horizon <= 0:
        ap.error("--step and --horizon must be positive")

    data = load(args.scene)
    findings = audit(data, args.horizon, args.step, args.root)
    errors = sum(1 for f in findings if f["level"] == "error")
    warns = sum(1 for f in findings if f["level"] == "warn")

    print("# Scene audit: %s" % data.get("scene", "?"))
    print("")
    failed = errors > 0 or (args.strict and warns > 0)
    print("Verdict: %s (%d error(s), %d warning(s))" % ("FAIL" if failed else "PASS", errors, warns))
    print("")
    print("| Level | Check | Finding |")
    print("|---|---|---|")
    order = {"error": 0, "warn": 1, "pass": 2}
    for f in sorted(findings, key=lambda x: (order[x["level"]], x["code"])):
        print("| %s | %s | %s |" % (f["level"], f["code"], f["message"].replace("|", "/")))
    print("")
    print("Not checked by this script: real contour masks, art seams, perspective scale along tracks, how it looks.")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump({"scene": data.get("scene"), "errors": errors, "warnings": warns, "findings": findings},
                      fh, indent=2, sort_keys=True)
            fh.write("\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
