#!/usr/bin/env python3
"""asset_count.py — rough image counts for a roster under different camera options.

Purpose:  Put a number on the camera choice before GATE-LOCK. Images per group =
          types x tiers x poses x drawn views x skin factor (redrawn skins
          multiply; recolored skins do not).
Usage:    python3 asset_count.py [--root .] roster.json [--cameras side,three-quarter,eight]
                                 [--format text|markdown|json]
          python3 asset_count.py --list-cameras
Input:    roster.json, e.g.
          {"groups": [
             {"name": "heroes",  "types": 2, "tiers": 1, "poses": 6, "skins": 3, "skin_method": "recolor"},
             {"name": "enemies", "types": 3, "tiers": 3, "poses": 3},
             {"name": "towers",  "types": 3, "tiers": 3, "poses": 1, "directional": false}
          ]}
          Fields: name, types, tiers (default 1), poses (default 1),
          skins (default 1), skin_method "recolor"|"redraw" (default recolor),
          directional (default true; false = drawn once whatever the camera,
          e.g. buildings, pickups, UI art).
Output:   a table per camera option (images per group and total) on stdout.
Deps:     Python 3.9+, standard library only.
Exit:     0 ok, 2 bad input.
Notes:    The camera view counts are planning defaults, not laws: asymmetric
          characters (a sword in one hand, a logo on one side) cannot be
          mirrored and need the "no-mirror" variants.
"""
import argparse
import os
import json
import sys

# name: (drawn views per pose, description)
CAMERAS = {
    "side": (1, "side view; facing flipped by mirroring"),
    "top-down": (1, "straight top-down; rotation by code (works for objects and vehicles, looks odd on faces)"),
    "three-quarter": (2, "3/4 top-down: front-3/4 and back-3/4 drawn, left/right by mirroring"),
    "three-quarter-no-mirror": (4, "3/4 top-down, four drawn views (asymmetric characters)"),
    "eight": (5, "8 directions, 3 of them mirrored (5 drawn)"),
    "eight-no-mirror": (8, "8 directions, all drawn"),
    "isometric": (2, "isometric 2D: two drawn diagonals, two mirrored"),
    "3d": (0, "3D model: one model + rig per type/tier; poses become animations, not images (one pose = a static model, no animations)"),
}


def fail(msg):
    print(msg, file=sys.stderr)
    raise SystemExit(2)


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"error: cannot read {path}: {exc}")
    groups = data.get("groups") if isinstance(data, dict) else None
    if not isinstance(groups, list) or not groups:
        fail("error: roster needs a non-empty 'groups' list")
    out = []
    for i, g in enumerate(groups):
        if not isinstance(g, dict) or "name" not in g or "types" not in g:
            fail(f"error: group {i} needs 'name' and 'types'")
        rec = {
            "name": str(g["name"]),
            "types": g["types"],
            "tiers": g.get("tiers", 1),
            "poses": g.get("poses", 1),
            "skins": g.get("skins", 1),
            "skin_method": g.get("skin_method", "recolor"),
            "directional": g.get("directional", True),
        }
        for k in ("types", "tiers", "poses", "skins"):
            if not isinstance(rec[k], int) or rec[k] < 1:
                fail(f"error: group '{rec['name']}': {k} must be an integer >= 1")
        if rec["skin_method"] not in ("recolor", "redraw"):
            fail(f"error: group '{rec['name']}': skin_method must be recolor|redraw")
        out.append(rec)
    return out


def count(group, camera):
    views, _ = CAMERAS[camera]
    base = group["types"] * group["tiers"]
    skin = group["skins"] if group["skin_method"] == "redraw" else 1
    if camera == "3d":
        return {"images": 0, "models": base * skin, "animations": base * group["poses"] if group["poses"] > 1 else 0}
    v = views if group["directional"] else 1
    return {"images": base * group["poses"] * v * skin, "models": 0, "animations": 0}


def main():
    ap = argparse.ArgumentParser(description="Rough image counts per camera option (game-idea).")
    ap.add_argument("roster", nargs="?", help="roster JSON file")
    ap.add_argument("--cameras", default="side,three-quarter,eight",
                    help="comma list; see --list-cameras (default: side,three-quarter,eight)")
    ap.add_argument("--format", choices=["text", "markdown", "json"], default="markdown")
    ap.add_argument("--list-cameras", action="store_true")
    ap.add_argument("--root", default=".",
        help="project root; relative paths resolve from it (default: current directory)")
    args = ap.parse_args()
    try:
        os.chdir(args.root)
    except OSError as exc:
        print(f"error: --root {args.root}: {exc}", file=sys.stderr)
        return 2


    if args.list_cameras:
        for k, (v, d) in CAMERAS.items():
            print(f"{k:26s} {v} drawn view(s)  {d}")
        return 0
    if not args.roster:
        ap.error("roster file required (or --list-cameras)")
    cams = [c.strip() for c in args.cameras.split(",") if c.strip()]
    bad = [c for c in cams if c not in CAMERAS]
    if bad:
        print(f"error: unknown camera(s): {', '.join(bad)}; see --list-cameras", file=sys.stderr)
        return 2
    groups = load(args.roster)

    result = {}
    for cam in cams:
        rows = [(g["name"], count(g, cam)) for g in groups]
        total = {k: sum(r[1][k] for r in rows) for k in ("images", "models", "animations")}
        result[cam] = {"groups": {n: c for n, c in rows}, "total": total}

    # Recolor vs redraw comparison for groups that have skins > 1
    skin_cmp = []
    for g in groups:
        if g["skins"] > 1 and cams[0] != "3d":
            g_re = dict(g, skin_method="recolor")
            g_rd = dict(g, skin_method="redraw")
            skin_cmp.append((g["name"], count(g_re, cams[0])["images"], count(g_rd, cams[0])["images"]))

    if args.format == "json":
        print(json.dumps({"cameras": result,
                          "skins": [{"group": n, "camera": cams[0], "recolor": a, "redraw": b}
                                    for n, a, b in skin_cmp]}, indent=2, sort_keys=True))
        return 0

    md = args.format == "markdown"
    names = [g["name"] for g in groups]
    if md:
        print("| Group | " + " | ".join(cams) + " |")
        print("|---|" + "---|" * len(cams))
    else:
        print("group".ljust(16) + "".join(c.ljust(26) for c in cams))

    def cell(c):
        if c["models"]:
            return f"{c['models']} models, {c['animations']} anims"
        return str(c["images"])

    for n in names:
        cells = [cell(result[c]["groups"][n]) for c in cams]
        print(("| " + n + " | " + " | ".join(cells) + " |") if md else n.ljust(16) + "".join(x.ljust(26) for x in cells))
    tots = [cell(result[c]["total"]) for c in cams]
    print(("| **total** | " + " | ".join(tots) + " |") if md else "TOTAL".ljust(16) + "".join(x.ljust(26) for x in tots))
    if skin_cmp:
        print()
        print(f"Skins under '{cams[0]}': " + "; ".join(f"{n}: recolor {a} vs redraw {b} images" for n, a, b in skin_cmp))
    return 0


if __name__ == "__main__":
    sys.exit(main())
