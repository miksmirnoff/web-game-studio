#!/usr/bin/env python3
"""pacing_estimate.py — back-of-envelope level length under two wave-pacing rules.

Purpose:  Let the user choose a pacing rule with numbers before any level is
          built. Compares:
            overlap  — a new wave starts every --interval seconds, cleared or not
            on-clear — the next wave starts --breather seconds after the
                       previous wave is fully cleared
          This is an estimate, not a simulation: once a headless simulation
          exists (game-testing), re-run the comparison there.
Usage:    python3 pacing_estimate.py --waves 8 --spawn 30 --clear 15
              --interval 35 --breather 15 [--prebuild 20] [--growth 0.05]
              [--target 5-10] [--format text|markdown|json]
            --spawn     seconds to spawn wave 1
            --growth    each later wave spawns this fraction longer (0.05 = +5 %/wave)
            --clear     seconds from the last spawn of a wave until it is cleared
            --interval  overlap rule: seconds between wave starts
            --breather  on-clear rule: quiet seconds after each cleared wave
            --prebuild  quiet seconds before wave 1 (both rules)
            --target    target minutes per level, "min-max", for a verdict line
Inputs:   numbers on the command line only.
Outputs:  a two-row table (rule, minutes, ratio, inside target?) on stdout.
Deps:     Python 3.9+, standard library only.
Exit:     0 ok, 2 bad arguments.
"""
import argparse
import json
import sys


def wave_spawn(spawn, growth, i):
    return spawn * (1 + growth) ** i


def overlap_seconds(a):
    # Waves start at prebuild + i*interval; the level ends when the last wave
    # is cleared, or when an earlier long wave is cleared, whichever is later.
    ends = [a.prebuild + i * a.interval + wave_spawn(a.spawn, a.growth, i) + a.clear
            for i in range(a.waves)]
    return max(ends)


def on_clear_seconds(a):
    t = a.prebuild
    for i in range(a.waves):
        t += wave_spawn(a.spawn, a.growth, i) + a.clear
        if i < a.waves - 1:
            t += a.breather
    return t


def main():
    ap = argparse.ArgumentParser(description="Compare wave-pacing rules (game-idea).")
    ap.add_argument("--waves", type=int, required=True)
    ap.add_argument("--spawn", type=float, required=True)
    ap.add_argument("--clear", type=float, required=True)
    ap.add_argument("--interval", type=float, required=True)
    ap.add_argument("--breather", type=float, required=True)
    ap.add_argument("--prebuild", type=float, default=0.0)
    ap.add_argument("--growth", type=float, default=0.0)
    ap.add_argument("--target", default="")
    ap.add_argument("--format", choices=["text", "markdown", "json"], default="markdown")
    a = ap.parse_args()

    if a.waves < 1 or min(a.spawn, a.clear, a.interval, a.breather, a.prebuild) < 0 or a.growth < 0:
        print("error: waves >= 1 and all times/growth >= 0", file=sys.stderr)
        return 2
    lo = hi = None
    if a.target:
        try:
            lo, hi = (float(x) for x in a.target.split("-", 1))
        except ValueError:
            print("error: --target must look like 5-10", file=sys.stderr)
            return 2

    ov = overlap_seconds(a) / 60
    oc = on_clear_seconds(a) / 60
    ratio = oc / ov if ov else float("inf")

    def inside(m):
        if lo is None:
            return "-"
        return "yes" if lo <= m <= hi else "no"

    rows = [
        {"rule": f"overlap (new wave every {a.interval:g} s)", "minutes": round(ov, 1), "ratio": 1.0, "inside_target": inside(ov)},
        {"rule": f"on-clear + {a.breather:g} s breather", "minutes": round(oc, 1), "ratio": round(ratio, 2), "inside_target": inside(oc)},
    ]
    if a.format == "json":
        print(json.dumps({"inputs": vars(a), "rows": rows}, indent=2, sort_keys=True))
        return 0
    if a.format == "markdown":
        print(f"| Rule ({a.waves} waves) | Minutes per level | × overlap | Inside {a.target or 'target'}? |")
        print("|---|---|---|---|")
        for r in rows:
            print(f"| {r['rule']} | {r['minutes']} | {r['ratio']} | {r['inside_target']} |")
    else:
        for r in rows:
            print(f"{r['rule']:40s} {r['minutes']:6.1f} min  x{r['ratio']:<5} target: {r['inside_target']}")
    print()
    print("Estimate only: clear times change with balance. Re-check with a headless simulation once one exists.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
