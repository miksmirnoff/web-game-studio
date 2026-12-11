#!/usr/bin/env python3
"""
loop_diff.py - compare two frames byte by byte: loop seams and exact-loop identity.

Purpose
  Part of the game-locations skill (web-game-studio plugin). Two uses:
  1. Video loop seam: compare the LAST frame of a loop with the FIRST frame. A seam is
     invisible when the mean RGB difference is below about 3/255.
  2. Code-drawn exact loop (capture mode only): frames rendered at t and t + LOOP must
     be identical, zero differing pixels.
  It compares every channel of every pixel (R, G, B and alpha). Do not use
  PIL.ImageChops.difference(a, b).getbbox() on RGBA images for this: it looks at the
  alpha channel only, so any two opaque images look identical.

Usage
  python3 loop_diff.py A.png B.png --max-mean 3          # seam check, mean diff in /255 units
  python3 loop_diff.py A.png B.png --identical           # exact loop: any differing byte fails
  python3 loop_diff.py A.png B.png --max-mean 3 --heatmap diff.png --json result.json
  --root DIR (game project root, default: current directory): relative image, --heatmap
  and --json paths resolve from it.

  Extract the first and last frame of a video with ffmpeg (not bundled):
    ffmpeg -v error -i loop.mp4 -vf "select=eq(n\\,0)" -vframes 1 first.png
    ffmpeg -v error -sseof -0.1 -i loop.mp4 -update 1 last.png

Inputs   two images of the same size (any format Pillow reads)
Outputs  one summary line on stdout (mean, max, differing pixels, bbox of differences);
         optional --heatmap PNG (differences amplified x8) and --json file.

Dependencies
  Python 3.9+ and Pillow (python3 -m pip install Pillow).

Exit codes
  0 within threshold   1 over threshold / not identical   2 bad input, sizes differ or Pillow missing
"""

import argparse
import json
import os
import sys


def main(argv=None):
    ap = argparse.ArgumentParser(description="Byte-wise frame comparison for loop seams and exact loops.")
    ap.add_argument("a", help="first image (e.g. last frame of the loop, or frame at t)")
    ap.add_argument("--root", default=".", help="game project root (default: current directory); relative paths resolve from it")
    ap.add_argument("b", help="second image (e.g. first frame of the loop, or frame at t + LOOP)")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--max-mean", type=float, help="fail if mean difference exceeds this many /255 units")
    mode.add_argument("--identical", action="store_true", help="fail if any byte differs")
    ap.add_argument("--heatmap", help="write a PNG showing where frames differ")
    ap.add_argument("--json", help="write the numbers to this JSON file")
    args = ap.parse_args(argv)
    rooted = lambda q: q if not q or os.path.isabs(q) else os.path.join(args.root, q)
    args.a, args.b, args.heatmap, args.json = rooted(args.a), rooted(args.b), rooted(args.heatmap), rooted(args.json)

    try:
        from PIL import Image, ImageChops
    except ImportError:
        sys.stderr.write("loop_diff: Pillow is required (python3 -m pip install Pillow)\n")
        return 2
    try:
        a = Image.open(args.a).convert("RGBA")
        b = Image.open(args.b).convert("RGBA")
    except OSError as exc:
        sys.stderr.write("loop_diff: cannot open image: %s\n" % exc)
        return 2
    if a.size != b.size:
        sys.stderr.write("loop_diff: sizes differ: %s vs %s\n" % (a.size, b.size))
        return 2

    diff = ImageChops.difference(a, b)
    bands = diff.split()
    channels = ("R", "G", "B", "A")
    total = 0
    count = a.size[0] * a.size[1]
    max_diff = 0
    per_channel = {}
    for name, band in zip(channels, bands):
        hist = band.histogram()
        s = sum(i * n for i, n in enumerate(hist))
        per_channel[name] = round(s / float(count), 4)
        if name != "A":
            total += s
        top = max((i for i, n in enumerate(hist) if n), default=0)
        max_diff = max(max_diff, top)
    mean = total / float(count * 3)  # mean over R, G, B; alpha is reported per channel

    # a pixel differs if any channel differs
    any_band = bands[0]
    for band in bands[1:]:
        any_band = ImageChops.lighter(any_band, band)
    mask = any_band.point(lambda v: 255 if v else 0)
    differing = mask.histogram()[255]
    bbox = mask.getbbox()

    if args.heatmap:
        heat = any_band.point(lambda v: min(255, v * 8))
        Image.merge("RGB", (heat, heat.point(lambda v: v // 3), heat.point(lambda v: 0))).save(args.heatmap)

    if args.identical:
        failed = differing > 0
        rule = "identical"
    elif args.max_mean is not None:
        failed = mean > args.max_mean
        rule = "mean <= %.2f/255" % args.max_mean
    else:
        failed = False
        rule = "report only"

    result = {
        "a": args.a, "b": args.b, "size": list(a.size), "mean_diff_255": round(mean, 4),
        "per_channel_mean_255": per_channel, "max_diff_255": max_diff, "differing_pixels": differing,
        "differing_share": round(differing / float(count), 6), "diff_bbox": list(bbox) if bbox else None,
        "rule": rule, "pass": not failed,
    }
    print("%s: mean %.3f/255, max %d/255, %d differing pixel(s) (%.4f %%), bbox %s, rule %s"
          % ("FAIL" if failed else "PASS", mean, max_diff, differing, 100.0 * differing / count,
             list(bbox) if bbox else None, rule))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(result, fh, indent=2, sort_keys=True)
            fh.write("\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
