#!/usr/bin/env python3
"""utm_links.py - one tracked URL per placement, generated and checked from one config.

Purpose:  Every outbound link from the game (final card, logo, authors screen,
          store page link) is the same site URL plus a fixed tag set:
          utm_source=<game slug>, utm_medium=game, utm_campaign=<named by the
          user, omitted while empty>, utm_content=<placement id>.
          This script builds those URLs from one JSON config, writes the link
          module for the game, and checks the game's files for outbound links
          that bypass the module or carry the wrong tags.

Usage:
  python3 utm_links.py [--root .] build  --config design/links.json [--format md|csv|json|ts] [--out FILE]
  python3 utm_links.py [--root .] check  --config design/links.json game/src [more paths...]
  (--root: project root, default the current directory; relative paths resolve from it)
  python3 utm_links.py parse  "https://example.com/?utm_source=fog-watch&utm_content=final-card"
  python3 utm_links.py --help

Inputs:   design/links.json (see templates/links.example.json):
            {"base_url": "https://example.com/",   # "" = no URL yet: links hidden
             "source": "fog-watch",                # game slug, lowercase
             "medium": "game",
             "campaign": "",                       # empty until the user names it
             "placements": [{"id": "final-card", "screen": "ending",
                             "touch": "link", "path": ""}]}
          placement.touch: link | inert | pass-through (behavior under a finger)
          placement.path:  optional path appended to base_url (e.g. "games/")
Outputs:  build: a Markdown table (default), CSV, JSON or a TypeScript module
          (links.ts with siteUrl(placement) returning null while base_url is "").
          check: one line per finding; summary on stderr.
          parse: the URL's tag set as JSON.
Deps:     Python 3.9+, standard library only. No network.
Exit:     0 ok; 1 check found errors; 2 bad config or arguments.
Notes:    Campaign names are never invented: an empty campaign is omitted from
          every URL, and check flags any utm_campaign value that differs from
          the config. Renaming the game changes utm_source and splits analytics;
          check flags old source tags still in the code.
"""
import argparse
import csv
import html
import io
import json
import os
import re
import sys
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

SLUG_RE = re.compile(r"^[a-z0-9]+(?:[-_][a-z0-9]+)*$")
TOUCH_VALUES = ("link", "inert", "pass-through")
UTM_KEYS = ("utm_source", "utm_medium", "utm_campaign", "utm_content")
URL_RE = re.compile(r"https?://[^\s\"'`<>()\[\]{}\\]+")
TEXT_EXT = {".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".html", ".htm", ".json",
            ".css", ".md", ".txt", ".vue", ".svelte", ".yml", ".yaml", ".csv"}
GENERATED_MARKERS = ("// links.ts - generated", "Tags: utm_source=", "placement,screen,touch,url", '{\n  "source": ')
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".cache", "coverage", "__pycache__"}


class ConfigError(Exception):
    pass


def load_config(path):
    if not os.path.isfile(path):
        raise ConfigError(f"config not found: {path}")
    try:
        with open(path, encoding="utf-8") as fh:
            cfg = json.load(fh)
    except OSError as exc:
        raise ConfigError(f"cannot read config {path}: {exc}")
    except json.JSONDecodeError as exc:
        raise ConfigError(f"config is not valid JSON: {exc}")
    return validate_config(cfg)


def validate_config(cfg):
    if not isinstance(cfg, dict):
        raise ConfigError("config must be a JSON object")
    errors = []
    base = (cfg.get("base_url") or "").strip()
    if base:
        parts = urlsplit(base)
        if parts.scheme != "https" or not parts.netloc:
            errors.append(f"base_url must be an absolute https URL, got {base!r}")
        existing = dict(parse_qsl(parts.query, keep_blank_values=True))
        clash = [k for k in existing if k.lower().startswith("utm_")]
        if clash:
            errors.append(f"base_url already carries {', '.join(clash)}; remove them, the script adds tags")
    source = (cfg.get("source") or "").strip()
    if not SLUG_RE.match(source):
        errors.append(f"source must be a lowercase slug like 'fog-watch', got {source!r}")
    medium = (cfg.get("medium") or "game").strip()
    if not SLUG_RE.match(medium):
        errors.append(f"medium must be a lowercase slug, got {medium!r}")
    campaign = (cfg.get("campaign") or "").strip()
    if campaign and not SLUG_RE.match(campaign):
        errors.append(f"campaign must be a lowercase slug (or empty), got {campaign!r}")
    placements = cfg.get("placements")
    if not isinstance(placements, list) or not placements:
        errors.append("placements must be a non-empty list")
        placements = []
    seen = set()
    clean = []
    for i, p in enumerate(placements):
        if not isinstance(p, dict):
            errors.append(f"placements[{i}] must be an object")
            continue
        pid = (p.get("id") or "").strip()
        if not SLUG_RE.match(pid):
            errors.append(f"placements[{i}].id must be a lowercase slug, got {pid!r}")
        elif pid in seen:
            errors.append(f"duplicate placement id {pid!r}")
        seen.add(pid)
        touch = (p.get("touch") or "link").strip()
        if touch not in TOUCH_VALUES:
            errors.append(f"placements[{i}].touch must be one of {TOUCH_VALUES}, got {touch!r}")
        path = (p.get("path") or "").strip()
        if path.startswith(("http://", "https://")):
            errors.append(f"placements[{i}].path must be a relative path, got {path!r}")
        clean.append({"id": pid, "screen": (p.get("screen") or "").strip(),
                      "touch": touch, "path": path, "note": (p.get("note") or "").strip()})
    old_sources = [s for s in cfg.get("old_sources", []) if isinstance(s, str) and s]
    if errors:
        raise ConfigError("; ".join(errors))
    return {"base_url": base, "source": source, "medium": medium, "campaign": campaign,
            "placements": clean, "old_sources": old_sources}


def tag_set(cfg, placement_id):
    tags = [("utm_source", cfg["source"]), ("utm_medium", cfg["medium"])]
    if cfg["campaign"]:
        tags.append(("utm_campaign", cfg["campaign"]))
    tags.append(("utm_content", placement_id))
    return tags


def build_url(cfg, placement):
    """Return the tagged URL, or None when no base URL exists yet."""
    if not cfg["base_url"]:
        return None
    parts = urlsplit(cfg["base_url"])
    path = parts.path or "/"
    if placement.get("path"):
        path = path.rstrip("/") + "/" + placement["path"].lstrip("/")
    query = parse_qsl(parts.query, keep_blank_values=True) + tag_set(cfg, placement["id"])
    return urlunsplit((parts.scheme, parts.netloc, path, urlencode(query), parts.fragment))


def rows(cfg):
    out = []
    for p in cfg["placements"]:
        url = build_url(cfg, p)
        out.append({"placement": p["id"], "screen": p["screen"], "touch": p["touch"],
                    "url": url if url else "", "note": p["note"]})
    return out


def render_md(cfg):
    lines = []
    camp = cfg["campaign"] or "(empty - omitted until the user names it)"
    lines.append(f"Tags: utm_source={cfg['source']} · utm_medium={cfg['medium']} · utm_campaign={camp}")
    if not cfg["base_url"]:
        lines.append("No base URL yet: every link and call to action stays hidden.")
    lines.append("")
    lines.append("| Placement | Screen | Under touch | URL |")
    lines.append("|---|---|---|---|")
    for r in rows(cfg):
        url = r["url"] or "(hidden - no URL yet)"
        lines.append(f"| {r['placement']} | {r['screen'] or '-'} | {r['touch']} | {url} |")
    return "\n".join(lines) + "\n"


def render_csv(cfg):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=["placement", "screen", "touch", "url", "note"],
                       lineterminator="\n")
    w.writeheader()
    for r in rows(cfg):
        w.writerow(r)
    return buf.getvalue()


def render_json(cfg):
    data = {"source": cfg["source"], "medium": cfg["medium"], "campaign": cfg["campaign"],
            "base_url": cfg["base_url"], "links": rows(cfg)}
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def render_ts(cfg):
    ids = [p["id"] for p in cfg["placements"]]
    union = " | ".join(json.dumps(i) for i in ids)
    touch = {p["id"]: p["touch"] for p in cfg["placements"]}
    paths = {p["id"]: p["path"] for p in cfg["placements"] if p["path"]}
    out = []
    out.append("// links.ts - generated by game-goal-metrics/scripts/utm_links.py. Do not edit by hand;")
    out.append("// edit design/links.json and run: python3 <game-goal-metrics>/scripts/utm_links.py --root . build --config design/links.json --format ts --out <this file>")
    out.append("// Every outbound link in the game goes through siteUrl(). An empty SITE_URL hides all links and calls to action.")
    out.append("")
    out.append(f"export const SITE_URL = {json.dumps(cfg['base_url'])};")
    out.append(f"export const UTM_SOURCE = {json.dumps(cfg['source'])};")
    out.append(f"export const UTM_MEDIUM = {json.dumps(cfg['medium'])};")
    out.append(f"export const UTM_CAMPAIGN = {json.dumps(cfg['campaign'])}; // empty = omitted; only the user names it")
    out.append("")
    out.append(f"export type Placement = {union};")
    out.append("")
    out.append("/** Behavior under a coarse pointer (finger): link, inert, or pass-through to the scene. */")
    out.append("export const TOUCH_BEHAVIOUR: Record<Placement, \"link\" | \"inert\" | \"pass-through\"> = "
               + json.dumps(touch, indent=2) + ";")
    out.append("")
    out.append("const PATHS: Partial<Record<Placement, string>> = " + json.dumps(paths, indent=2) + ";")
    out.append("")
    out.append("export function siteUrl(placement: Placement): string | null {")
    out.append("  if (!SITE_URL) return null;")
    out.append("  const url = new URL(SITE_URL);")
    out.append("  const extra = PATHS[placement];")
    out.append("  if (extra) url.pathname = url.pathname.replace(/\\/$/, \"\") + \"/\" + extra.replace(/^\\//, \"\");")
    out.append("  url.searchParams.set(\"utm_source\", UTM_SOURCE);")
    out.append("  url.searchParams.set(\"utm_medium\", UTM_MEDIUM);")
    out.append("  if (UTM_CAMPAIGN) url.searchParams.set(\"utm_campaign\", UTM_CAMPAIGN);")
    out.append("  url.searchParams.set(\"utm_content\", placement);")
    out.append("  return url.toString();")
    out.append("}")
    out.append("")
    out.append("/** Open a placement's link in a new tab without leaving the game. Returns false when there is no URL. */")
    out.append("export function openSite(placement: Placement): boolean {")
    out.append("  const href = siteUrl(placement);")
    out.append("  if (!href) return false;")
    out.append("  window.open(href, \"_blank\", \"noopener\");")
    out.append("  return true;")
    out.append("}")
    return "\n".join(out) + "\n"


def iter_files(paths):
    for root in paths:
        if os.path.isfile(root):
            yield root
            continue
        if not os.path.isdir(root):
            raise ConfigError(f"path not found: {root}")
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
            for name in sorted(filenames):
                if os.path.splitext(name)[1].lower() in TEXT_EXT:
                    yield os.path.join(dirpath, name)


def check(cfg, paths):
    """Return (errors, warnings, infos) as lists of strings."""
    errors, warnings, infos = [], [], []
    if not cfg["base_url"]:
        infos.append("base_url is empty: nothing to match; every link must stay hidden")
        return errors, warnings, infos
    host = urlsplit(cfg["base_url"]).netloc.lower()
    host_bare = host[4:] if host.startswith("www.") else host
    ids = {p["id"] for p in cfg["placements"]}
    used = set()
    for path in iter_files(paths):
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except OSError as exc:
            warnings.append(f"{path}: cannot read ({exc})")
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            for m in URL_RE.finditer(line):
                url = html.unescape(m.group(0)).rstrip(".,;:")  # &amp; in HTML attributes
                parts = urlsplit(url)
                h = parts.netloc.lower()
                h_bare = h[4:] if h.startswith("www.") else h
                if h_bare != host_bare:
                    continue
                where = f"{path}:{lineno}"
                tags = dict(parse_qsl(parts.query, keep_blank_values=True))
                utm = {k: v for k, v in tags.items() if k.startswith("utm_")}
                if not utm:
                    if url.rstrip("/") == cfg["base_url"].rstrip("/"):
                        infos.append(f"{where}: bare site URL (fine inside the links module; elsewhere build it with siteUrl())")
                    else:
                        errors.append(f"{where}: untagged link to the site: {url}")
                    continue
                src = utm.get("utm_source")
                if src in cfg["old_sources"]:
                    errors.append(f"{where}: old source tag {src!r} (game was renamed): {url}")
                elif src != cfg["source"]:
                    errors.append(f"{where}: utm_source={src!r}, expected {cfg['source']!r}")
                if utm.get("utm_medium") != cfg["medium"]:
                    errors.append(f"{where}: utm_medium={utm.get('utm_medium')!r}, expected {cfg['medium']!r}")
                camp = utm.get("utm_campaign")
                if cfg["campaign"]:
                    if camp != cfg["campaign"]:
                        errors.append(f"{where}: utm_campaign={camp!r}, expected {cfg['campaign']!r}")
                elif camp is not None:
                    errors.append(f"{where}: utm_campaign={camp!r} but the user has not named a campaign (omit it)")
                content = utm.get("utm_content")
                if content is None:
                    errors.append(f"{where}: no utm_content (placement) tag")
                elif content not in ids:
                    errors.append(f"{where}: utm_content={content!r} is not a placement in the config")
                else:
                    used.add(content)
                    warnings.append(f"{where}: hard-coded tagged URL for {content!r}; prefer siteUrl({content!r}) so tags change in one place")
    for pid in sorted(ids - used):
        infos.append(f"placement {pid!r} not found as a literal URL (expected when links are built by siteUrl())")
    return errors, warnings, infos


def cmd_build(args):
    cfg = load_config(args.config)
    render = {"md": render_md, "csv": render_csv, "json": render_json, "ts": render_ts}[args.format]
    text = render(cfg)
    if args.out:
        if os.path.exists(args.out) and not args.force:
            existing = open(args.out, encoding="utf-8").read()
            if existing != text and not existing.startswith(GENERATED_MARKERS):
                print(f"refusing to overwrite {args.out} (not generated by this script); use --force", file=sys.stderr)
                return 2
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text)
        print(f"wrote {args.out}", file=sys.stderr)
    else:
        sys.stdout.write(text)
    if not cfg["campaign"]:
        print("note: utm_campaign is empty and omitted - ask the user to name it; never invent one", file=sys.stderr)
    return 0


def cmd_check(args):
    cfg = load_config(args.config)
    errors, warnings, infos = check(cfg, args.paths)
    for e in errors:
        print(f"ERROR {e}")
    for w in warnings:
        print(f"WARN  {w}")
    if args.verbose:
        for i in infos:
            print(f"INFO  {i}")
    print(f"check: {len(errors)} error(s), {len(warnings)} warning(s), {len(infos)} note(s)", file=sys.stderr)
    return 1 if errors else 0


def cmd_parse(args):
    parts = urlsplit(args.url)
    tags = dict(parse_qsl(parts.query, keep_blank_values=True))
    out = {"host": parts.netloc, "path": parts.path or "/"}
    for k in UTM_KEYS:
        out[k] = tags.get(k)
    out["other_params"] = {k: v for k, v in sorted(tags.items()) if k not in UTM_KEYS}
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Build and check tracked outbound links (one URL, fixed UTM tags, one utm_content per placement).")
    ap.add_argument("--root", default=".",
                    help="project root; relative paths resolve from it (default: current directory); "
                         "give it before the command")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="print or write the tagged URL per placement")
    b.add_argument("--config", required=True, help="path to design/links.json")
    b.add_argument("--format", choices=["md", "csv", "json", "ts"], default="md")
    b.add_argument("--out", help="write to this file instead of stdout")
    b.add_argument("--force", action="store_true", help="overwrite a file not generated by this script")
    b.set_defaults(func=cmd_build)
    c = sub.add_parser("check", help="scan game files for site links that bypass the tag set")
    c.add_argument("--config", required=True)
    c.add_argument("paths", nargs="+", help="files or folders to scan (node_modules, dist, build, .git skipped)")
    c.add_argument("-v", "--verbose", action="store_true", help="also print notes")
    c.set_defaults(func=cmd_check)
    p = sub.add_parser("parse", help="show the UTM tags of one URL")
    p.add_argument("url")
    p.set_defaults(func=cmd_parse)
    args = ap.parse_args(argv)
    try:
        os.chdir(args.root)
    except OSError as exc:
        print(f"error: --root {args.root}: {exc}", file=sys.stderr)
        return 2
    try:
        return args.func(args)
    except ConfigError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
