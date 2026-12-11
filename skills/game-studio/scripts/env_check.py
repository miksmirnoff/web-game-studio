#!/usr/bin/env python3
"""
env_check.py - report which tools the web-game-studio scripts need are present.

Purpose
    Before the scaffold, tell a non-developer in plain words what this computer
    has and lacks: Python, Pillow, Node, npm, Playwright, Playwright's browsers,
    ffmpeg and git. For each tool: present or not, what it is needed for, and
    the install command. Read-only: installs nothing, changes nothing, uses no
    network. Every install is the user's call (a checkpoint in the kickoff).

Usage
    python3 env_check.py --root . [--json] [--playwright DIR]
                         [--only python,pillow,node,npm,playwright,browsers,ffmpeg,git]

Inputs
    --root   the game project (default: current directory). Playwright is looked
             up the way the plugin's browser scripts resolve it: --playwright DIR,
             <root>/node_modules, <root>/game/node_modules, then Node's own lookup
             from <root> (parent folders, NODE_PATH). A folder that does not exist
             yet (kickoff, before the scaffold) is fine.
    --playwright DIR  a folder whose node_modules holds playwright (checked first)
    --json   print JSON instead of text
    --only   comma-separated subset of tool ids (default: all eight)
    Environment: PLAYWRIGHT_BROWSERS_PATH (where Playwright keeps browsers; "0"
    means inside node_modules). Otherwise the OS default cache folder:
    ~/Library/Caches/ms-playwright (macOS), ~/.cache/ms-playwright (Linux),
    %USERPROFILE%\\AppData\\Local\\ms-playwright (Windows).

Outputs
    Text, one line per tool:
      <OK|MISSING|OLD>  <tool> <version or —>  needed for: <plain words>  install: <command>
    then "RESULT: all present" or
      "RESULT: N missing (<ids>) — nothing installed; ask the user before
       installing (✅ CHECKPOINT)".
    --json: {"tools": [{"id", "status", "version", "needed_for", "install"}],
             "missing": [ids]}   (OLD counts as missing)

Notes
    On macOS, /usr/bin/git is a stub that opens an installer dialog when the
    command-line tools are absent; the script asks `xcode-select -p` first and
    never triggers that dialog.

Dependencies
    Python 3.9+, standard library only. Runs `node`, `npm`, `ffmpeg`, `git`
    with a version flag when they are on PATH, and `node -e` once for the
    Playwright lookup (10-second timeout each).

Exit codes
    0 everything requested is present
    1 something is missing or too old (a report, not a failure)
    2 usage error (unknown tool id, --root is a file)
"""

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path

IDS = ["python", "pillow", "node", "npm", "playwright", "browsers", "ffmpeg", "git"]
SYSTEM = platform.system()   # Darwin, Linux, Windows

NEEDED_FOR = {
    "python": "running the plugin's scripts (Python 3.9 or newer) — every stage",
    "pillow": "image scripts: contact sheets, crops, size boards, visual diffs — from art direction on",
    "node": "browser checks, balance simulation and the release gate (Node 18 or newer) — from the first build",
    "npm": "installing Playwright into the game folder — from the first build",
    "playwright": "browser checks: walkthrough screenshots, smoke test, UI and performance probes — from the vertical slice",
    "browsers": "Playwright's Chromium and WebKit (the Safari engine) for those checks — from the vertical slice",
    "ffmpeg": "audio export to web formats and loop checks — when sound is made",
    "git": "undo history and release tags (without it: reverse patches) — from the scaffold",
}


def run(cmd):
    """First line of a command's output, or None when it cannot run."""
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    if res.returncode != 0:
        return None
    out = (res.stdout or res.stderr).strip().splitlines()
    return out[0].strip() if out else ""


def version_tuple(text):
    m = re.search(r"(\d+)(?:\.(\d+))?(?:\.(\d+))?", text or "")
    return tuple(int(g or 0) for g in m.groups()) if m else ()


def game_dir_hint(root: Path) -> str:
    """'cd game && ' when the game's package.json lives in game/ (or nowhere yet)."""
    if (root / "package.json").is_file() and not (root / "game" / "package.json").is_file():
        return ""
    return "cd game && "


def install_cmd(tool: str, root: Path) -> str:
    cd = game_dir_hint(root)
    brew = SYSTEM == "Darwin" and shutil.which("brew") is not None
    if tool == "python":
        return "https://www.python.org/downloads/" + (" or brew install python" if brew else "")
    if tool == "pillow":
        return "python3 -m pip install --user Pillow"
    if tool in ("node", "npm"):
        return "https://nodejs.org (LTS)" + (" or brew install node" if brew else "")
    if tool == "playwright":
        return f"{cd}npm i -D playwright && npx playwright install chromium webkit"
    if tool == "browsers":
        return f"{cd}npx playwright install chromium webkit"
    if tool == "ffmpeg":
        if SYSTEM == "Darwin" and not brew:
            return ("https://ffmpeg.org/download.html (or install Homebrew first: "
                    "https://brew.sh, then brew install ffmpeg)")
        return {"Darwin": "brew install ffmpeg", "Windows": "winget install ffmpeg"}.get(
            SYSTEM, "sudo apt install ffmpeg")
    if tool == "git":
        return {"Darwin": "xcode-select --install", "Windows": "winget install Git.Git"}.get(
            SYSTEM, "sudo apt install git")
    return "—"


def playwright_dirs(root: Path, flag_dir=None):
    bases = ([Path(flag_dir).expanduser()] if flag_dir else []) + [root, root / "game"]
    out = []
    for b in bases:
        d = (b / "node_modules").resolve()
        if d not in out:
            out.append(d)
    return out


def check_python():
    v = sys.version_info
    ver = f"{v.major}.{v.minor}.{v.micro}"
    return ("OK" if (v.major, v.minor) >= (3, 9) else "OLD"), ver


def check_pillow():
    try:
        import PIL  # noqa: F401
        return "OK", getattr(PIL, "__version__", "")
    except ImportError:
        return "MISSING", None


def check_node():
    if not shutil.which("node"):
        return "MISSING", None
    out = run(["node", "--version"])
    if out is None:
        return "MISSING", None
    ver = out.lstrip("v")
    return ("OK" if version_tuple(ver)[:1] >= (18,) else "OLD"), ver


def check_npm():
    if not shutil.which("npm"):
        return "MISSING", None
    out = run(["npm", "--version"])
    return ("OK", out) if out is not None else ("MISSING", None)


# Last step of the resolver order: Node's own lookup from --root (parent folders,
# NODE_PATH), like the browser scripts' createRequire. Falls back to the package
# folder when "playwright/package.json" is not exported.
NODE_RESOLVE = (
    "const p=require('path'),fs=require('fs');let f;"
    "try{f=require.resolve('playwright/package.json')}catch(e){"
    "let d=p.dirname(require.resolve('playwright'));"
    "while(d!==p.dirname(d)&&!fs.existsSync(p.join(d,'package.json')))d=p.dirname(d);"
    "f=p.join(d,'package.json')}console.log(f)")


def read_version(pkg: Path) -> str:
    try:
        return json.loads(pkg.read_text(encoding="utf-8")).get("version", "")
    except (OSError, ValueError):
        return ""


def find_playwright(root: Path, flag_dir=None):
    """(node_modules folder, version) or (None, None)."""
    for nm in playwright_dirs(root, flag_dir):
        pkg = nm / "playwright" / "package.json"
        if pkg.is_file():
            return nm, read_version(pkg)
    if shutil.which("node"):
        try:
            res = subprocess.run(["node", "-e", NODE_RESOLVE], capture_output=True, text=True,
                                 timeout=10, cwd=str(root) if root.is_dir() else None)
            out = res.stdout.strip().splitlines() if res.returncode == 0 else []
        except (OSError, subprocess.SubprocessError):
            out = []
        if out and Path(out[-1]).is_file():
            pkg = Path(out[-1])
            return pkg.parent.parent, read_version(pkg)
    return None, None


def check_playwright(root: Path, flag_dir=None):
    nm, ver = find_playwright(root, flag_dir)
    return ("OK", ver) if nm else ("MISSING", None)


def browser_cache(root: Path, flag_dir=None):
    env = os.environ.get("PLAYWRIGHT_BROWSERS_PATH")
    if env == "0":
        nm, _ = find_playwright(root, flag_dir)
        return (nm / "playwright-core" / ".local-browsers") if nm else None
    if env:
        return Path(env).expanduser()
    home = Path.home()
    if SYSTEM == "Darwin":
        return home / "Library" / "Caches" / "ms-playwright"
    if SYSTEM == "Windows":
        base = os.environ.get("USERPROFILE", str(home))
        return Path(base) / "AppData" / "Local" / "ms-playwright"
    return home / ".cache" / "ms-playwright"


def check_browsers(root: Path, flag_dir=None):
    cache = browser_cache(root, flag_dir)
    names = sorted(p.name for p in cache.iterdir()) if cache and cache.is_dir() else []
    have = []
    for engine in ("chromium", "webkit"):
        if any(n == engine or n.startswith(engine + "-") for n in names):
            have.append(engine)
    if len(have) == 2:
        return "OK", "chromium, webkit"
    if have:
        return "MISSING", f"only {have[0]}"
    return "MISSING", None


def check_ffmpeg():
    if not shutil.which("ffmpeg"):
        return "MISSING", None
    out = run(["ffmpeg", "-version"])
    if out is None:
        return "MISSING", None
    m = re.search(r"version\s+(\S+)", out)
    return "OK", (m.group(1) if m else out[:40])


def check_git():
    path = shutil.which("git")
    if not path:
        return "MISSING", None
    if SYSTEM == "Darwin" and path == "/usr/bin/git" and run(["xcode-select", "-p"]) is None:
        return "MISSING", None          # stub: would open the installer dialog
    out = run(["git", "--version"])
    if out is None:
        return "MISSING", None
    m = re.search(r"(\d+\.\d+(?:\.\d+)?)", out)
    return "OK", (m.group(1) if m else out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=".", help="game project folder (default: .)")
    ap.add_argument("--playwright", metavar="DIR",
                    help="a folder whose node_modules holds playwright (checked first)")
    ap.add_argument("--json", action="store_true", help="print JSON")
    ap.add_argument("--only", default="", help="comma-separated tool ids: " + ",".join(IDS))
    args = ap.parse_args(argv)

    root = Path(args.root).expanduser().resolve()
    if root.exists() and not root.is_dir():
        print(f"error: --root {root} is not a folder", file=sys.stderr)
        return 2
    wanted = [t.strip() for t in args.only.split(",") if t.strip()] or IDS
    unknown = [t for t in wanted if t not in IDS]
    if unknown:
        print(f"error: unknown tool id(s): {', '.join(unknown)} (known: {', '.join(IDS)})",
              file=sys.stderr)
        return 2

    checks = {
        "python": check_python, "pillow": check_pillow, "node": check_node,
        "npm": check_npm, "playwright": lambda: check_playwright(root, args.playwright),
        "browsers": lambda: check_browsers(root, args.playwright), "ffmpeg": check_ffmpeg,
        "git": check_git,
    }
    tools = []
    for tid in [t for t in IDS if t in wanted]:
        status, ver = checks[tid]()
        tools.append({"id": tid, "status": status, "version": ver or "—",
                      "needed_for": NEEDED_FOR[tid],
                      "install": "—" if status == "OK" else install_cmd(tid, root)})
    missing = [t["id"] for t in tools if t["status"] != "OK"]
    by_id = {t["id"]: t for t in tools}
    if by_id.get("playwright", {}).get("status") == "MISSING" and \
            by_id.get("browsers", {}).get("status") == "OK":
        by_id["playwright"]["needed_for"] += (" (browsers are in the shared cache; only the "
                                               "game's package is missing)")

    if args.json:
        print(json.dumps({"tools": tools, "missing": missing}, indent=2, ensure_ascii=False))
    else:
        for t in tools:
            print(f"{t['status']}  {t['id']} {t['version']}  needed for: {t['needed_for']}"
                  f"  install: {t['install']}")
        if missing:
            print(f"RESULT: {len(missing)} missing ({', '.join(missing)}) — nothing installed; "
                  "ask the user before installing (✅ CHECKPOINT)")
        else:
            print("RESULT: all present")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
