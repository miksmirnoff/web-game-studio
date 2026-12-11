#!/usr/bin/env python3
"""ui_report.py - turn UI probe results and first-session logs into audit findings.

Purpose
    A UI audit that measures only size, overlap and contrast misses the problem players
    feel first: every button looks the same rank, labels look pressable, a screen has no
    clear main action. This script reads the JSON written by ui_probe.js (one file per
    screen and viewport) and checks roles and ranks, one-shape-one-meaning, text volume,
    letter case, tap targets, gaps, font floors, contrast, truncation, off-window and
    covered elements, outbound links near primary buttons and the first keyboard focus,
    against the caps and thresholds in design/ui-spec.md. A second command counts the
    first session (taps, lines and words before the first play, pausing cards per minute).

Usage
    python3 ui_report.py findings --root . PROBE_DIR [PROBE_DIR...] [--spec design/ui-spec.md]
        [--budgets FILE.json] [--out reviews/YYYY-MM-DD_ui-audit-pass1/findings]
        [--fail-on blocker|major|minor|never] [--json]
    python3 ui_report.py session --root . LOG.json [--spec design/ui-spec.md] [--window 100]
        [--out FILE_BASE] [--fail-on major] [--json]
    python3 ui_report.py budgets --root . [--spec design/ui-spec.md]   # print effective caps

Inputs
    PROBE_DIR   folders (searched recursively) or files of ui_probe.js JSON
                ({"probe": "ui_probe/1", ...}); other JSON files are ignored.
    --spec      the UI spec; its fenced block ```json ui-budgets``` holds caps, thresholds,
                the case switch and screen kinds. Missing block -> built-in defaults
                (reported). --budgets reads the same JSON from a separate file.
    LOG.json    first-session events: {"events": [{"t": 0, "type": "screen", "id": "title"},
                {"type": "tap"}, {"type": "line", "words": 12}, {"type": "card", "id": "goal",
                "words": 31, "pauses": true}, {"type": "hint", "words": 9},
                {"type": "decision"}, {"type": "play_start"}, ...]}; "t" in seconds.

Outputs
    findings: <out>.md (verdict first, findings table, text-volume table, Checked /
              Not checked) and <out>.json; without --out, the Markdown goes to stdout.
    session:  the same pair for first-session counts.
Dependencies  Python 3.9+, standard library only.
Exit codes    0 no finding at or above --fail-on; 1 findings at or above it, or (findings)
              NOTHING MEASURED: 0 elements in every probe (all-canvas UI without
              __game.state().ui) — a check that could not reach its target fails;
              2 bad arguments or unreadable input.
Session rate  pausing cards per minute = cards in the first --window s of play divided by
              min(window, log duration), the log running from play_start to its last event.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SEV_ORDER = {"blocker": 0, "major": 1, "minor": 2, "polish": 3, "info": 4}

DEFAULT_BUDGETS = {
    "case": "none",
    "register": "sentence",
    "caps": {
        "lines_before_first_play": 10,
        "words_before_first_play": None,
        "taps_before_first_play": 5,
        "words_per_card": 40,
        "words_per_menu_screen": 90,
        "pauses_per_minute": 2,
    },
    "thresholds": {
        "min_font_px": {"touch": 11, "mouse": 13},
        "tap_target_px": {"touch": 44, "mouse": 24},
        "gap_px": {"touch": 8, "mouse": 4},
        "link_clearance_px": 20,
        "contrast": {"normal": 4.5, "large": 3.0},
    },
    "screens": {},
}

KIND_CAP = {"menu": "words_per_menu_screen", "card": "words_per_card"}


def merge(base: dict, over: dict) -> dict:
    out = dict(base)
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = merge(out[k], v)
        else:
            out[k] = v
    return out


def load_budgets(root: Path, spec: str | None, budgets: str | None) -> tuple[dict, str]:
    if budgets:
        p = root / budgets
        return merge(DEFAULT_BUDGETS, json.loads(p.read_text(encoding="utf-8"))), str(budgets)
    spec_path = root / (spec or "design/ui-spec.md")
    if spec_path.is_file():
        text = spec_path.read_text(encoding="utf-8")
        m = re.search(r"```json\s+ui-budgets\s*\n(.*?)```", text, re.S)
        if m:
            return merge(DEFAULT_BUDGETS, json.loads(m.group(1))), f"{spec_path.relative_to(root)} (ui-budgets block)"
        return DEFAULT_BUDGETS, f"built-in defaults ({spec_path.relative_to(root)} has no ui-budgets block)"
    return DEFAULT_BUDGETS, "built-in defaults (no UI spec found)"


def load_probes(root: Path, paths: list[str]) -> list[dict]:
    files: list[Path] = []
    for p in paths:
        q = Path(p) if Path(p).is_absolute() else root / p
        if q.is_dir():
            files += sorted(q.rglob("*.json"))
        elif q.is_file():
            files.append(q)
        else:
            raise OSError(f"no such file or folder: {q}")
    probes = []
    for f in files:
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue
        if isinstance(d, dict) and str(d.get("probe", "")).startswith("ui_probe/"):
            d["_file"] = str(f.relative_to(root)) if str(f).startswith(str(root)) else str(f)
            probes.append(d)
    probes.sort(key=lambda d: (str(d.get("screen")), d.get("viewport", {}).get("w", 0), d.get("viewport", {}).get("h", 0)))
    return probes


def vp_label(p: dict) -> str:
    v = p.get("viewport", {})
    return p.get("viewportId") or f"{v.get('w')}x{v.get('h')}"


def input_of(p: dict) -> str:
    if p.get("input") in ("touch", "mouse"):
        return p["input"]
    return "touch" if p.get("pointer") == "coarse" else "mouse"


def is_large(e: dict) -> bool:
    fs = e.get("fontPx") or 0
    return fs >= 24 or (fs >= 18.5 and (e.get("fontWeight") or 400) >= 700)


class Collector:
    """Groups the same finding across viewports."""

    def __init__(self) -> None:
        self.items: dict[tuple, dict] = {}

    def add(self, sev, check, screen, vp, elements, what, fix, cls="defect", evidence=None, value=None, group=None):
        # group: e.g. the input type, so a touch floor never speaks for mouse viewports
        key = (check, screen, tuple(sorted(elements)), group)
        it = self.items.get(key)
        if not it:
            it = self.items[key] = {"severity": sev, "check": check, "screen": screen, "viewports": [],
                                    "elements": sorted(elements), "what": what, "fix": fix, "class": cls,
                                    "evidence": [], "values": []}
        if SEV_ORDER[sev] < SEV_ORDER[it["severity"]]:
            it["severity"] = sev
        if vp not in it["viewports"]:
            it["viewports"].append(vp)
        if evidence and evidence not in it["evidence"]:
            it["evidence"].append(evidence)
        if value is not None:
            it["values"].append(value)

    def sorted(self) -> list[dict]:
        return sorted(self.items.values(), key=lambda x: (SEV_ORDER[x["severity"]], x["screen"] or "", x["check"]))


def analyze(probes: list[dict], b: dict) -> tuple[list[dict], list[dict], dict]:
    c = Collector()
    th, caps = b["thresholds"], b["caps"]
    volume = []
    stats = {"probes": len(probes), "elements": 0, "guessed_roles": 0, "contrast_unknown": 0, "canvas_screens": []}
    for p in probes:
        screen = p.get("screen") or "url"
        vp = vp_label(p)
        inp = input_of(p)
        shot = p.get("_file", "").replace(".json", ".png")
        els = p.get("elements", [])
        stats["elements"] += len(els)
        kind = b.get("screens", {}).get(screen, "unknown")
        if (p.get("canvasArea") or 0) > 0.5 and screen not in stats["canvas_screens"]:
            stats["canvas_screens"].append(screen)
        buttons = [e for e in els if e.get("role") == "button"]
        guessed = [e for e in els if e.get("roleSource") == "guess"]
        stats["guessed_roles"] += len(guessed)
        if guessed:
            c.add("polish", "role-unlabeled", screen, vp, [], f"{len(guessed)} elements carry no data-ui-role; roles were guessed",
                  "add data-ui-role / data-ui-rank per the roles table so audits measure roles, not guesses", "expected", shot)
        # one primary action
        prim = [e for e in buttons if e.get("rank") == "primary"]
        if buttons and len(prim) != 1 and kind != "play":
            what = "no primary action stands out" if not prim else f"{len(prim)} buttons claim the primary rank"
            c.add("major", "primary-count", screen, vp, [e["id"] for e in prim], what,
                  "exactly one primary button per screen; demote the rest to secondary or service", "defect", shot)
        # one shape = one meaning
        btn_shapes = {e.get("shape") for e in buttons if e.get("slab")}
        for e in els:
            if e.get("role") in ("heading", "label", "status", "decor") and e.get("slab") and e.get("shape") in btn_shapes and not e.get("isLink"):
                c.add("major", "looks-pressable", screen, vp, [e["id"]],
                      f'{e["role"]} "{e.get("text", "")[:40]}" has the same shape as a button',
                      "give this role its own form (titles without a plate, status as a flat pill)", "defect", shot)
            elif e.get("role") != "button" and e.get("cursorPointer") and not e.get("isLink"):
                c.add("minor", "pointer-cursor", screen, vp, [e["id"]], f'{e["role"]} shows a hand cursor but does nothing',
                      "remove cursor: pointer from non-buttons", "defect", shot)
        for e in buttons:
            if not e.get("slab") and not e.get("isLink") and e.get("roleSource") == "attr":
                c.add("minor", "button-flat", screen, vp, [e["id"]], f'button "{e.get("text", "")[:40]}" does not look pressable',
                      "use the button shape of its rank", "defect", shot)
            if e.get("roleSource") == "attr" and not e.get("rank"):
                c.add("minor", "rank-missing", screen, vp, [e["id"]], "button without a rank", "set data-ui-rank", "defect", shot)
            if str(e.get("rank") or "").startswith("invalid:"):
                c.add("minor", "rank-invalid", screen, vp, [e["id"]], f'unknown rank {e["rank"][8:]}',
                      "use primary / secondary / service / destructive", "defect", shot)
        # ranks visibly different
        ranked = [e for e in buttons if e.get("rank") in ("primary", "secondary", "service", "destructive")]
        for i, a in enumerate(ranked):
            for bb in ranked[i + 1:]:
                if a["rank"] != bb["rank"] and a.get("shape") == bb.get("shape"):
                    ha, hb = a["box"]["h"] or 1, bb["box"]["h"] or 1
                    if abs(ha - hb) / max(ha, hb) < 0.15:
                        c.add("major", "ranks-look-same", screen, vp, [a["id"], bb["id"]],
                              f"{a['rank']} and {bb['rank']} buttons look identical",
                              "ranks differ in color and size: primary largest and brightest, service dark", "defect", shot)
        # geometry and text
        for e in els:
            eid, txt = e["id"], e.get("text", "")
            if e.get("offWindow"):
                c.add("blocker" if e.get("role") == "button" else "major", "off-window", screen, vp, [eid],
                      f'"{txt[:40] or eid}" is partly outside the window', "fit the row (container query tight form) before any polish", "defect", shot)
            if e.get("coveredBy") and e.get("role") == "button":
                c.add("major", "covered", screen, vp, [eid, e["coveredBy"]], f'button "{txt[:40] or eid}" is covered by {e["coveredBy"]}',
                      "move or hide the covering element", "defect", shot)
            if e.get("truncated"):
                c.add("major", "truncated", screen, vp, [eid], f'"{txt[:40]}" is cut with an ellipsis or clamp',
                      "page long text by sentence or widen the box; never truncate story or hint text", "defect", shot)
            if e.get("role") == "button":
                need = th["tap_target_px"][inp]
                side = min(e["box"]["w"], e["box"]["h"])
                if side + 0.25 < need:
                    c.add("major" if inp == "touch" else "minor", "tap-target", screen, vp, [eid],
                          f'button "{txt[:30] or eid}" is {side:.0f} px, needs {need} px under {inp}',
                          "enlarge the hit area (padding or a pseudo-element) without moving the layout", "defect", shot, round(side, 1), group=inp)
                nb = e.get("nearest")
                if nb and nb.get("gap") is not None and nb["gap"] + 0.25 < th["gap_px"][inp]:
                    c.add("minor", "tight-gap", screen, vp, [eid, nb["id"]], f'{nb["gap"]:.1f} px between {eid} and {nb["id"]}',
                          f'keep at least {th["gap_px"][inp]} px between controls under {inp}', "defect", shot, nb["gap"], group=inp)
                if e.get("isLink") and inp == "touch" and e.get("clearanceToPrimary") is not None \
                        and e["clearanceToPrimary"] < th["link_clearance_px"]:
                    c.add("major", "link-near-primary", screen, vp, [eid],
                          f'link "{txt[:30] or eid}" sits {e["clearanceToPrimary"]:.0f} px from a primary button under a finger',
                          "make it inert under coarse pointers or move it away; mis-taps leave the game", "defect", shot, group=inp)
            fpx = e.get("fontPx")
            if txt and fpx:
                floor = th["min_font_px"][inp]
                if fpx + 0.05 < floor:
                    c.add("major" if fpx < floor - 2 else "minor", "small-text", screen, vp, [eid],
                          f'"{txt[:30]}" is {fpx:g} px; floor {floor} px under {inp}', "raise the font token floor", "defect", shot, fpx, group=inp)
            if txt and e.get("contrast") is None:
                stats["contrast_unknown"] += 1
            elif txt and e.get("contrast") is not None:
                need = th["contrast"]["large"] if is_large(e) else th["contrast"]["normal"]
                if e["contrast"] + 0.005 < need:
                    c.add("major", "contrast", screen, vp, [eid], f'"{txt[:30]}" contrast {e["contrast"]}:1, needs {need}:1',
                          "darken or lighten text or plate (WCAG 2.2 SC 1.4.3)", "defect", shot, e["contrast"])
            # letter case
            if txt and not e.get("caseExempt") and e.get("role") in ("button", "heading", "label", "status", "selected") \
                    and (e.get("words") or 0) <= 8:
                rc = e.get("renderedCase")
                if b["case"] == "uppercase" and rc not in ("upper", "none"):
                    c.add("minor", "case", screen, vp, [eid], f'"{txt[:30]}" is not in capitals while the switch says uppercase',
                          "apply text-transform: var(--label-case) to this rule (or canvas equivalent)", "defect", shot)
                elif b["case"] == "none" and rc == "upper":
                    c.add("minor", "case", screen, vp, [eid], f'"{txt[:30]}" is in capitals while the switch says none',
                          "store the string in sentence case and drop hard-coded uppercase", "defect", shot)
                elif b["case"] == "none" and b.get("register") == "sentence" and rc == "title":
                    c.add("polish", "register", screen, vp, [eid], f'"{txt[:30]}" is in Title Case; the register is sentence case',
                          "rewrite in sentence case (the user's own strings follow the rule too)", "taste", shot)
        # first focus
        if inp == "mouse" and prim and p.get("firstFocus") and p["firstFocus"] not in [e["id"] for e in prim] and kind == "menu":
            c.add("minor", "first-focus", screen, vp, [p["firstFocus"]], f'first Tab lands on {p["firstFocus"]}, not the primary action',
                  "put menus before decorative and outbound links in the DOM; order visually with CSS grid", "defect", shot)
        if p.get("consoleErrors"):
            c.add("major", "console-errors", screen, vp, [], f'{len(p["consoleErrors"])} console error(s): {p["consoleErrors"][0][:80]}',
                  "fix or explain each error", "defect", p.get("_file"))
        words = p.get("words", 0)
        cap_key = KIND_CAP.get(kind)
        cap = caps.get(cap_key) if cap_key else None
        if cap is not None and words > cap:
            c.add("major", "words-over-cap", screen, vp, [], f"{words} words on screen, cap {cap} for a {kind} screen",
                  "remove whole elements (taglines, cause plates, tips); ask the user to strike lines", "defect", shot, words)
        if kind == "unknown":
            c.add("info", "kind-unknown", screen, vp, [], "screen kind not set in ui-budgets.screens; word cap not applied",
                  "add the screen to the screens map (menu, card, play, cutscene)", "expected")
        volume.append({"screen": screen, "viewport": vp, "input": inp, "kind": kind, "words": words, "cap": cap,
                       "smallestFontPx": p.get("smallestFontPx"), "buttons": len(buttons), "primary": len(prim)})
    return c.sorted(), volume, stats


def fmt_findings(findings, volume, stats, source, probes, fail_on) -> str:
    counts = {s: sum(1 for f in findings if f["severity"] == s) for s in SEV_ORDER}
    bad = counts["blocker"] + counts["major"]
    verdict = "NEEDS FIXES" if bad else "NO BLOCKER OR MAJOR FINDINGS"
    if not stats["elements"]:
        verdict = "NOTHING MEASURED — no DOM elements and no state().ui"
    lines = [f"Verdict: {verdict} — "
             f"{counts['blocker']} blocker · {counts['major']} major · {counts['minor']} minor · {counts['polish']} polish",
             "", f"Budgets from: {source}. Probes: {stats['probes']} ({stats['elements']} elements).", "",
             "| # | Severity | Check | What the player sees | Where (screen, viewports) | Elements | Evidence | Class | Fix proposal |",
             "|---|---|---|---|---|---|---|---|---|"]
    n = 0
    for f in findings:
        if f["severity"] == "info":
            continue
        n += 1
        ev = "; ".join(f["evidence"][:2]) + (" …" if len(f["evidence"]) > 2 else "")
        lines.append(f"| {n} | {f['severity']} | {f['check']} | {f['what'].replace('|', '/')} | {f['screen']}, "
                     f"{', '.join(f['viewports'])} | {', '.join(f['elements']) or '—'} | {ev or '—'} | {f['class']} | {f['fix']} |")
    if n == 0:
        lines.append("| — | — | — | no findings | — | — | — | — | — |")
    lines += ["", "Text volume (words on screen, smallest font):", "",
              "| Screen | Kind | Viewport | Input | Words | Cap | Smallest font px | Buttons | Primary |",
              "|---|---|---|---|---|---|---|---|---|"]
    for v in volume:
        lines.append(f"| {v['screen']} | {v['kind']} | {v['viewport']} | {v['input']} | {v['words']} | "
                     f"{v['cap'] if v['cap'] is not None else '—'} | {v['smallestFontPx'] if v['smallestFontPx'] is not None else '—'} | "
                     f"{v['buttons']} | {v['primary']} |")
    info = [f for f in findings if f["severity"] == "info"]
    if info:
        lines += ["", "Notes:"] + [f"- {f['screen']}: {f['what']}" for f in info]
    vps = sorted({vp_label(p) for p in probes})
    lines += ["", "Checked / Not checked",
              f"- Checked [measured]: {len(probes)} screen × viewport probes ({', '.join(vps)}); DOM roles, shapes, ranks, "
              "geometry, text volume, case, contrast where the background is a plain color.",
              f"- Not checked: contrast over images or canvas ({stats['contrast_unknown']} text elements); "
              f"canvas-drawn UI without __game.state().ui (screens mostly canvas: {', '.join(stats['canvas_screens']) or 'none'}) — "
              "judge those from the screenshots by eye; real phones; screen readers; motion and timing."]
    return "\n".join(lines) + "\n"


def cmd_findings(a) -> int:
    root = Path(a.root).resolve()
    try:
        b, source = load_budgets(root, a.spec, a.budgets)
        probes = load_probes(root, a.paths)
    except (OSError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if not probes:
        print("error: no ui_probe JSON found in the given paths", file=sys.stderr)
        return 2
    findings, volume, stats = analyze(probes, b)
    md = fmt_findings(findings, volume, stats, source, probes, a.fail_on)
    data = {"budgets_source": source, "findings": findings, "volume": volume, "stats": stats}
    if a.out:
        out = root / a.out
        out.parent.mkdir(parents=True, exist_ok=True)
        Path(str(out) + ".md").write_text(md, encoding="utf-8")
        Path(str(out) + ".json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        print(md.splitlines()[0])
        print(f"wrote {a.out}.md and {a.out}.json")
    if a.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    elif not a.out:
        print(md, end="")
    if not stats["elements"]:
        return 1  # a check that could not reach its target is a failure, not a pass
    if a.fail_on == "never":
        return 0
    return 1 if any(SEV_ORDER[f["severity"]] <= SEV_ORDER[a.fail_on] for f in findings) else 0


def cmd_session(a) -> int:
    root = Path(a.root).resolve()
    try:
        b, source = load_budgets(root, a.spec, a.budgets)
        raw = json.loads((root / a.log).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    events = raw.get("events", raw) if isinstance(raw, dict) else raw
    if not isinstance(events, list):
        print("error: log must be a list of events or {\"events\": [...]}", file=sys.stderr)
        return 2
    caps = b["caps"]
    pre = {"taps": 0, "lines": 0, "words": 0, "screens": 0, "decisions": 0, "cards": 0}
    play_t, after, started = None, [], False
    for ev in events:
        t = ev.get("type")
        if t == "play_start" and not started:
            started, play_t = True, ev.get("t")
            continue
        if not started:
            if t == "tap":
                pre["taps"] += 1
            elif t in ("line", "card", "hint"):
                pre["lines"] += 1 if t == "line" else 0
                pre["cards"] += 1 if t == "card" else 0
                pre["words"] += int(ev.get("words") or 0)
            elif t == "screen":
                pre["screens"] += 1
            elif t == "decision":
                pre["decisions"] += 1
        else:
            after.append(ev)
    window = a.window
    in_win = [e for e in after if play_t is None or e.get("t") is None or (e["t"] - play_t) <= window]
    pausing = sum(1 for e in in_win if e.get("type") == "card" and e.get("pauses"))
    hints = sum(1 for e in in_win if e.get("type") == "hint")
    lines_play = sum(1 for e in in_win if e.get("type") == "line")
    # Denominator: min(window, log duration); the log runs to its last event, not to the last card.
    timed = [e for e in after if e.get("t") is not None]
    span = (max(e["t"] for e in timed) - play_t) if (timed and play_t is not None) else None
    minutes = max(min(window, span), 1) / 60 if span is not None else window / 60
    ppm = pausing / minutes if minutes else 0
    rows = []

    def row(name, value, cap, sev="major"):
        ok = cap is None or value <= cap
        rows.append({"measure": name, "value": round(value, 2) if isinstance(value, float) else value,
                     "cap": cap, "pass": ok, "severity": None if ok else sev})

    row("Taps before first play", pre["taps"], caps.get("taps_before_first_play"))
    row("Dialogue lines before first play", pre["lines"], caps.get("lines_before_first_play"))
    row("Words before first play (lines, cards, hints)", pre["words"], caps.get("words_before_first_play"))
    row("Screens before first play", pre["screens"], None)
    row("Decisions before first play", pre["decisions"], None)
    row(f"Pausing cards per minute (first {window} s of play)", ppm, caps.get("pauses_per_minute"))
    row(f"Hints in the first {window} s of play", hints, None)
    row(f"Dialogue lines in the first {window} s of play", lines_play, None)
    over_cards = [e for e in events if e.get("type") == "card" and caps.get("words_per_card") is not None
                  and int(e.get("words") or 0) > caps["words_per_card"]]
    for e in over_cards:
        rows.append({"measure": f"Card {e.get('id', '?')} words", "value": int(e.get("words") or 0),
                     "cap": caps["words_per_card"], "pass": False, "severity": "major"})
    if not started:
        rows.append({"measure": "play_start event", "value": "missing", "cap": None, "pass": False, "severity": "major"})
    fails = [r for r in rows if not r["pass"]]
    md = [f"Verdict: {'OVER BUDGET' if fails else 'WITHIN BUDGET'} — {len(fails)} measure(s) over cap",
          "", f"Budgets from: {source}. Events: {len(events)}.", "",
          "| Measure | Now | Cap | Pass |", "|---|---|---|---|"]
    for r in rows:
        md.append(f"| {r['measure']} | {r['value']} | {r['cap'] if r['cap'] is not None else '—'} | "
                  f"{'yes' if r['pass'] else 'NO'} |")
    md += ["", "Checked / Not checked",
           "- Checked [measured from the log]: counts above.",
           "- Not checked: whether the log covers every card, line and tap the game showed (compare it with a recorded walkthrough); reading time; real players."]
    text = "\n".join(md) + "\n"
    data = {"budgets_source": source, "rows": rows, "pre_play": pre}
    if a.out:
        out = root / a.out
        out.parent.mkdir(parents=True, exist_ok=True)
        Path(str(out) + ".md").write_text(text, encoding="utf-8")
        Path(str(out) + ".json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        print(text.splitlines()[0])
        print(f"wrote {a.out}.md and {a.out}.json")
    if a.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    elif not a.out:
        print(text, end="")
    if a.fail_on == "never":
        return 0
    return 1 if any(r["severity"] and SEV_ORDER[r["severity"]] <= SEV_ORDER[a.fail_on] for r in rows) else 0


def cmd_budgets(a) -> int:
    root = Path(a.root).resolve()
    try:
        b, source = load_budgets(root, a.spec, a.budgets)
    except (OSError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    print(f"# source: {source}")
    print(json.dumps(b, indent=2, ensure_ascii=False))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[1] if __doc__ else "",
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("findings", "session", "budgets"):
        sp = sub.add_parser(name)
        sp.add_argument("--root", default=".", help="game project root (default: current directory)")
        sp.add_argument("--spec", default=None, help="UI spec path relative to root (default design/ui-spec.md)")
        sp.add_argument("--budgets", default=None, help="JSON file with the ui-budgets object (overrides --spec)")
        if name == "findings":
            sp.add_argument("paths", nargs="+", help="probe folders or files")
        if name == "session":
            sp.add_argument("log", help="first-session events JSON (relative to root)")
            sp.add_argument("--window", type=float, default=100, help="seconds of play counted for pauses (default 100)")
        if name != "budgets":
            sp.add_argument("--out", default=None, help="output base path relative to root (writes .md and .json)")
            sp.add_argument("--fail-on", default="major", choices=["blocker", "major", "minor", "never"])
            sp.add_argument("--json", action="store_true", help="print JSON to stdout")
    a = ap.parse_args(argv)
    return {"findings": cmd_findings, "session": cmd_session, "budgets": cmd_budgets}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
