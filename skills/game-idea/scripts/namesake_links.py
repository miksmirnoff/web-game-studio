#!/usr/bin/env python3
"""namesake_links.py — search links and a results table for a title namesake check.

Purpose:  Before a title is locked, the agent searches stores and portals for
          the same or near-identical names. This script makes no network
          calls: it builds the exact and partial queries, the search URLs per
          store, the WebSearch queries for stores without a usable search URL,
          and an empty results table for design/concept.md §11.
Usage:    python3 namesake_links.py "Fog Watch" "Lamplight Harbor" [--genre "tower defense"]
                                   [--stores steam,itch,appstore,play,portals,web]
                                   [--format markdown|json]
Inputs:   candidate titles as arguments (or --file with one title per line).
Outputs:  Markdown (default) or JSON on stdout.
Deps:     Python 3.9+, standard library only.
Exit:     0 ok, 2 no titles given.
Notes:    URL formats as of Dec 2026 — verify live. Some store search pages
          render in the browser only; when a fetch returns a home page instead
          of results, use the listed WebSearch query instead.
"""
import argparse
import json
import re
import sys
from urllib.parse import quote_plus

STOP = {"the", "a", "an", "of", "and", "in", "on", "to", "for", "at", "my", "your"}

STORES = {
    "steam": ("Steam", "https://store.steampowered.com/search/?term={q}", 'site:store.steampowered.com "{n}"'),
    "itch": ("itch.io", "https://itch.io/search?q={q}", 'site:itch.io "{n}"'),
    "appstore": ("App Store", "https://itunes.apple.com/search?term={q}&entity=software&limit=25", 'site:apps.apple.com "{n}"'),
    "play": ("Google Play", "https://play.google.com/store/search?q={q}&c=apps", 'site:play.google.com "{n}"'),
    "portals": ("Web portals", None, '"{n}" game (site:crazygames.com OR site:poki.com OR site:newgrounds.com OR site:gamejolt.com)'),
    "web": ("Web", None, '"{n}" game'),
}


def partials(name):
    words = [w for w in re.findall(r"[\w']+", name) if w.lower() not in STOP]
    out = []
    if len(words) > 1:
        out.extend(words)
    return out


def main():
    ap = argparse.ArgumentParser(description="Build namesake search links (game-idea). No network.")
    ap.add_argument("titles", nargs="*")
    ap.add_argument("--file", help="text file, one candidate title per line")
    ap.add_argument("--genre", default="", help="genre words added to the web query, e.g. 'tower defense'")
    ap.add_argument("--stores", default="steam,itch,appstore,play,portals,web")
    ap.add_argument("--format", choices=["markdown", "json"], default="markdown")
    a = ap.parse_args()

    titles = list(a.titles)
    if a.file:
        try:
            with open(a.file, encoding="utf-8") as f:
                titles += [ln.strip() for ln in f if ln.strip() and not ln.startswith("#")]
        except OSError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
    if not titles:
        print("error: give at least one title", file=sys.stderr)
        return 2
    stores = [s.strip() for s in a.stores.split(",") if s.strip()]
    unknown = [s for s in stores if s not in STORES]
    if unknown:
        print(f"error: unknown store(s): {', '.join(unknown)}; known: {', '.join(STORES)}", file=sys.stderr)
        return 2

    data = []
    for t in titles:
        entry = {"title": t, "partials": partials(t), "searches": []}
        for s in stores:
            label, url, ws = STORES[s]
            q = ws.format(n=t) + (f" {a.genre}" if s in ("web", "portals") and a.genre else "")
            entry["searches"].append({
                "store": label,
                "url": url.format(q=quote_plus(t)) if url else None,
                "websearch": q,
            })
        for p in entry["partials"]:
            entry["searches"].append({"store": "Web (partial)", "url": None,
                                      "websearch": f'"{p}" {a.genre or "game"}'.strip()})
        data.append(entry)

    if a.format == "json":
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return 0

    for e in data:
        print(f"### {e['title']}")
        print()
        print("| Store | Search URL | WebSearch query |")
        print("|---|---|---|")
        for s in e["searches"]:
            print(f"| {s['store']} | {s['url'] or '—'} | `{s['websearch']}` |")
        print()
    print("Results table for design/concept.md §11 (fill after searching; follow redirects to canonical URLs):")
    print()
    print("| Candidate | Where searched | Closest match (canonical link) | Genre / premise of the match | Verdict |")
    print("|---|---|---|---|---|")
    for e in data:
        where = ", ".join(sorted({s["store"] for s in e["searches"]}))
        print(f"| {e['title']} | {where} |  |  |  |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
