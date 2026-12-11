#!/usr/bin/env python3
"""fingerprint.py - prove which sources were checked and which bytes were shipped.

Purpose
    A release check is valid only for the exact sources it ran on, and a deploy is
    safe only if it uploads the exact bytes that passed the check. This script gives
    both a name:
      source  - one hash over the game's source files (sorted path + sha256 list).
                Taken before and after the pre-deploy gate and again right before the
                upload; any difference means the check no longer applies.
      build   - a manifest of a built folder (every file's sha256 and size, count,
                total bytes, largest files) and one hash over it.
      diff    - compare two folders or manifests: identical? which files were added,
                removed or changed? Use it to prove the release folder is the tested
                build, and to predict how many files the host should accept.

Usage
    fingerprint.py [--root DIR] source [--include PATH]... [--exclude GLOB]...
                   [--no-default-excludes] [--save FILE] [--expect FP] [--list] [--json]
    fingerprint.py [--root DIR] build DIR [--out FILE] [--top N] [--json]
    fingerprint.py [--root DIR] diff A B [--ignore GLOB]... [--json] [--max-list N]

    --root DIR     project root (default: current directory). Relative paths in the
                   other arguments are resolved from it.
    --include PATH folder or file to fingerprint, relative to the root; repeatable.
                   Default: game/ if it exists, otherwise the root itself (then the
                   journal and art folders docs/ design/ art/ audio/ reviews/ are left
                   out so writing the journal never voids a check).
    --exclude PAT  extra pattern, repeatable: a glob matched against the relative path
                   or any path segment ("*.psd", "screenshots"), or a plain sub-path
                   matched anywhere ("tests/fixtures/big"). Defaults always exclude
                   dependency, build, cache and OS junk folders, releases/, and test
                   evidence (tests/baselines, tests/output) — see DEFAULT_EXCLUDES —
                   unless --no-default-excludes.
    --save FILE    write the source manifest as JSON (to diff later: what changed?).
    --expect FP    compare with an expected fingerprint (full or a prefix of >= 8
                   hex chars); exit 1 on mismatch.
    A, B (diff)    a folder or a manifest JSON written by `source --save` or `build --out`.
    --ignore GLOB  (diff) paths to leave out of the comparison, e.g. hosting files that
                   are added to the release folder on purpose: --ignore _headers

Inputs   files on disk; nothing else. No network.
Outputs  text (default) or JSON on stdout; optional manifest files (--save, --out).
         The output is deterministic: the same files give the same text.
Dependencies  Python 3.9+, standard library only.
Exit codes
    0  ok (source/build) or identical (diff)
    1  fingerprint differs from --expect, or diff found differences
    2  usage error, missing path, unreadable manifest
"""
import argparse
import fnmatch
import hashlib
import json
import os
import sys
from pathlib import Path

DEFAULT_EXCLUDES = [
    "node_modules", ".git", ".hg", ".svn", "dist", "build", "releases", ".cache",
    ".vite", ".parcel-cache", ".turbo", ".next", ".svelte-kit", "coverage",
    "test-results", "playwright-report", "__pycache__", ".pytest_cache",
    ".DS_Store", "Thumbs.db", "desktop.ini", "*.log", "*.tmp", "*.swp", "*~",
    ".predeploy*", ".idea", ".vscode",
    # Test evidence: accepting a baseline or writing test output must not change the
    # fingerprint, so the gate and a bare `fingerprint.py --root . source` agree.
    "tests/baselines", "tests/output",
]
# Left out only when the whole root is fingerprinted (no game/ folder).
ROOT_ONLY_EXCLUDES = ["docs", "design", "art", "audio", "reviews"]
CHUNK = 1 << 20


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            block = fh.read(CHUNK)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def excluded(rel: str, patterns) -> bool:
    parts = rel.split("/")
    for pat in patterns:
        if "/" in pat and not any(c in pat for c in "*?["):
            # a plain sub-path such as "tests/baselines": matches that folder anywhere
            p = pat.strip("/")
            if ("/" + p + "/") in ("/" + rel + "/"):
                return True
            continue
        if fnmatch.fnmatchcase(rel, pat):
            return True
        for part in parts:
            if fnmatch.fnmatchcase(part, pat):
                return True
    return False


def walk(base: Path, rel_to: Path, patterns, root_only=()):
    """Yield (relpath, abspath) for files under base, sorted, with exclusions."""
    out = []
    if base.is_file() or base.is_symlink() and not base.is_dir():
        rel = base.relative_to(rel_to).as_posix()
        if not excluded(rel, patterns):
            out.append((rel, base))
        return out
    for dirpath, dirnames, filenames in os.walk(base, followlinks=False):
        d = Path(dirpath)
        keep = []
        for name in dirnames:
            rel = (d / name).relative_to(rel_to).as_posix()
            top = rel.split("/")[0]
            if excluded(rel, patterns) or (top in root_only and "/" not in rel):
                continue
            if (d / name).is_symlink():
                out.append((rel, d / name))  # hash the link, do not follow it
                continue
            keep.append(name)
        dirnames[:] = sorted(keep)
        for name in filenames:
            rel = (d / name).relative_to(rel_to).as_posix()
            if excluded(rel, patterns):
                continue
            out.append((rel, d / name))
    out.sort(key=lambda t: t[0])
    return out


def entry(path: Path):
    if path.is_symlink():
        target = os.readlink(path)
        return {"sha256": hashlib.sha256(("symlink:" + target).encode()).hexdigest(),
                "size": 0, "symlink": target}
    return {"sha256": sha256_file(path), "size": path.stat().st_size}


def combine(files: dict) -> str:
    h = hashlib.sha256()
    for rel in sorted(files):
        h.update(f"{files[rel]['sha256']}  {rel}\n".encode("utf-8"))
    return h.hexdigest()


def manifest(kind, files, extra=None):
    m = {"kind": kind, "fingerprint": combine(files), "count": len(files),
         "bytes": sum(f["size"] for f in files.values()), "files": files}
    if extra:
        m.update(extra)
    return m


def load_side(arg: str, root: Path):
    p = Path(arg)
    if not p.is_absolute():
        p = root / p
    if p.is_dir():
        files = {rel: entry(ap) for rel, ap in walk(p, p, [".DS_Store", "Thumbs.db"])}
        return manifest("build", files, {"path": str(p)})
    if p.is_file():
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            assert isinstance(data.get("files"), dict)
            return data
        except (ValueError, AssertionError, AttributeError):
            raise SystemExit(f"fingerprint: {arg} is not a manifest JSON (needs a 'files' object)")
    raise SystemExit(f"fingerprint: {arg} not found")


def human(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024.0
    return str(n)


def cmd_source(a, root: Path) -> int:
    includes = a.include or (["game"] if (root / "game").is_dir() else ["."])
    patterns = ([] if a.no_default_excludes else list(DEFAULT_EXCLUDES)) + (a.exclude or [])
    files = {}
    for inc in includes:
        base = (root / inc).resolve() if inc != "." else root.resolve()
        if not base.exists():
            print(f"fingerprint: include path not found: {inc}", file=sys.stderr)
            return 2
        root_only = ROOT_ONLY_EXCLUDES if inc in (".", "") else ()
        for rel, ap in walk(base, root.resolve(), patterns, root_only):
            files[rel] = entry(ap)
    m = manifest("source", files, {"include": includes, "excludes": patterns})
    if a.save:
        out = Path(a.save) if Path(a.save).is_absolute() else root / a.save
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(m, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    status = 0
    verdict = None
    if a.expect:
        exp = a.expect.strip().lower()
        if len(exp) < 8:
            print("fingerprint: --expect needs at least 8 hex characters", file=sys.stderr)
            return 2
        verdict = "match" if m["fingerprint"].startswith(exp) else "MISMATCH"
        status = 0 if verdict == "match" else 1
    if a.json:
        view = {k: v for k, v in m.items() if k != "files"}
        view["short"] = m["fingerprint"][:12]
        if verdict:
            view["expect"] = verdict
        if a.list:
            view["files"] = files
        print(json.dumps(view, indent=1, sort_keys=True))
    else:
        print(f"fingerprint {m['fingerprint']}")
        print(f"short {m['fingerprint'][:12]}")
        print(f"files {m['count']}")
        print(f"bytes {m['bytes']}")
        print(f"include {' '.join(includes)}")
        if verdict:
            print(f"expect {a.expect} {verdict}")
        if a.list:
            for rel in sorted(files):
                print(f"{files[rel]['sha256'][:16]}  {files[rel]['size']:>10}  {rel}")
    return status


def cmd_build(a, root: Path) -> int:
    d = Path(a.dir) if Path(a.dir).is_absolute() else root / a.dir
    if not d.is_dir():
        print(f"fingerprint: build folder not found: {a.dir}", file=sys.stderr)
        return 2
    m = load_side(str(d), root)
    m.pop("path", None)
    top = sorted(m["files"].items(), key=lambda kv: (-kv[1]["size"], kv[0]))[: a.top]
    m["largest"] = [{"path": k, "size": v["size"]} for k, v in top]
    m["has_index_html"] = "index.html" in m["files"]
    if a.out:
        out = Path(a.out) if Path(a.out).is_absolute() else root / a.out
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(m, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    if a.json:
        print(json.dumps({k: v for k, v in m.items() if k != "files"}, indent=1, sort_keys=True))
        return 0
    print(f"build {m['fingerprint']}")
    print(f"short {m['fingerprint'][:12]}")
    print(f"files {m['count']}")
    print(f"bytes {m['bytes']} ({human(m['bytes'])})")
    print(f"index.html at root: {'yes' if m['has_index_html'] else 'NO'}")
    for item in m["largest"]:
        print(f"largest {item['size']:>12}  {item['path']}")
    return 0


def cmd_diff(a, root: Path) -> int:
    A = load_side(a.a, root)
    B = load_side(a.b, root)
    ign = a.ignore or []
    fa = {k: v for k, v in A["files"].items() if not excluded(k, ign)}
    fb = {k: v for k, v in B["files"].items() if not excluded(k, ign)}
    added = sorted(set(fb) - set(fa))
    removed = sorted(set(fa) - set(fb))
    changed = sorted(k for k in set(fa) & set(fb) if fa[k]["sha256"] != fb[k]["sha256"])
    identical = not (added or removed or changed)
    res = {"identical": identical, "added": added, "removed": removed, "changed": changed,
           "upload_estimate": len(added) + len(changed),
           "a_count": len(fa), "b_count": len(fb), "ignored": ign}
    if a.json:
        print(json.dumps(res, indent=1, sort_keys=True))
    else:
        print("identical" if identical else "DIFFERENT")
        print(f"a {len(fa)} files, b {len(fb)} files")
        print(f"added {len(added)} removed {len(removed)} changed {len(changed)}")
        print(f"upload_estimate {res['upload_estimate']} (new + changed files in b)")
        for label, items in (("+", added), ("-", removed), ("~", changed)):
            for k in items[: a.max_list]:
                print(f"{label} {k}")
            if len(items) > a.max_list:
                print(f"{label} ... {len(items) - a.max_list} more")
    return 0 if identical else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        prog="fingerprint.py",
        description=__doc__.split("Usage")[0].strip(),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Exit codes: 0 ok/identical, 1 mismatch/different, 2 usage error.")
    ap.add_argument("--root", default=".", help="project root (default: .)")
    sub = ap.add_subparsers(dest="cmd")
    s = sub.add_parser("source", help="fingerprint the game sources")
    s.add_argument("--include", action="append")
    s.add_argument("--exclude", action="append")
    s.add_argument("--no-default-excludes", action="store_true")
    s.add_argument("--save")
    s.add_argument("--expect")
    s.add_argument("--list", action="store_true")
    s.add_argument("--json", action="store_true")
    b = sub.add_parser("build", help="manifest of a built folder")
    b.add_argument("dir")
    b.add_argument("--out")
    b.add_argument("--top", type=int, default=5)
    b.add_argument("--json", action="store_true")
    d = sub.add_parser("diff", help="compare two folders or manifests")
    d.add_argument("a")
    d.add_argument("b")
    d.add_argument("--ignore", action="append")
    d.add_argument("--json", action="store_true")
    d.add_argument("--max-list", type=int, default=50)
    a = ap.parse_args(argv)
    if not a.cmd:
        ap.print_help()
        return 2
    root = Path(a.root)
    if not root.is_dir():
        print(f"fingerprint: root not found: {a.root}", file=sys.stderr)
        return 2
    try:
        return {"source": cmd_source, "build": cmd_build, "diff": cmd_diff}[a.cmd](a, root)
    except SystemExit as e:
        if isinstance(e.code, str):
            print(e.code, file=sys.stderr)
            return 2
        raise


if __name__ == "__main__":
    sys.exit(main())
