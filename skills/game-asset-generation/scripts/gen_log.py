#!/usr/bin/env python3
"""gen_log.py - the generation ledger for every generated asset (image, video, audio, 3D).

Purpose
    One append-only JSON Lines file, docs/generation-log.jsonl, records every paid or
    generated job: started, ok, failed or refused. This script appends records, updates
    verdicts, validates the file, lists jobs, sums spend and exports a provenance register
    of shipped assets at release.

Usage
    gen_log.py add --kind image --provider higgsfield --model nano_banana_2 \
        --job-id J123 --asset characters/maren --purpose "sheet v2" \
        --prompt-file art/characters/maren/prompts/sheet-v2.md \
        --ref art/characters/maren/approved/sheet-v1.png --param resolution=2k \
        --cost 2 --unit credits --cost-source balance_delta --status ok \
        --output art/characters/maren/raw/sheet-v2-a.png
    gen_log.py add --status started --job-id J124 ...     # write the id BEFORE polling
    gen_log.py update --job-id J123 --verdict approved --user-words "yes, this one"
    gen_log.py validate [--check-files]
    gen_log.py list [--status started] [--provider P] [--asset-prefix characters/]
    gen_log.py summary --by provider|model|day|provider,model|asset [--json]
    gen_log.py provenance --shipped game/public/assets [--map map.json] [--format md|csv|json]

    Options --root DIR (project root, default ".") and --log PATH (default
    <root>/docs/generation-log.jsonl) work before or after the subcommand.
    Paths in records are relative to the root.

Record format (one JSON object per line; core keys from the plugin spec)
    ts, kind, provider, model, job_id, asset, purpose, prompt_file, refs, params,
    cost {amount, unit, source}, status, output, verdict, note
    Optional keys: parent_job_id, batch, take, sha256, user_words, balance_before,
    balance_after, requested_units, delivered_units, error, refusal_trigger.
    status: started | ok | failed | refused.  verdict: pending | approved | rejected.
    The ledger is append-only. Several records may share one job id (started -> ok ->
    approved); the LAST record for (provider, job_id) is the current state.

Outputs
    add/update append one line. validate/list/summary/provenance print to stdout
    (provenance can also write --out).

Dependencies
    Python 3.9+, standard library only. No network.

Exit codes
    0 success; 1 validation problems (validate, or provenance --strict with gaps);
    2 usage or input error.
"""

import argparse
import csv
import datetime as _dt
import hashlib
import io
import json
import os
import sys

KINDS = ("image", "video", "audio", "3d")
STATUSES = ("started", "ok", "failed", "refused")
VERDICTS = ("pending", "approved", "rejected")
CORE_KEYS = ("ts", "kind", "provider", "model", "job_id", "asset", "status")
COST_SOURCES = ("balance_delta", "transactions", "response", "estimate", "none")


def die(msg, code=2):
    sys.stderr.write("gen_log: %s\n" % msg)
    sys.exit(code)


def now_iso():
    return _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_ts(value):
    try:
        return _dt.datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    except (TypeError, ValueError):
        try:
            return _dt.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        except ValueError:
            return None


def read_log(path, strict=False):
    """Return list of (line_no, record_or_None, error_or_None)."""
    rows = []
    if not os.path.exists(path):
        return rows
    with open(path, "r", encoding="utf-8") as fh:
        for i, line in enumerate(fh, 1):
            text = line.strip()
            if not text:
                continue
            try:
                rec = json.loads(text)
                if not isinstance(rec, dict):
                    raise ValueError("line is not a JSON object")
                rows.append((i, rec, None))
            except ValueError as exc:
                rows.append((i, None, str(exc)))
    return rows


def append_record(path, rec):
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    line = json.dumps(rec, ensure_ascii=False, sort_keys=False)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def latest_by_job(rows):
    """Map (provider, job_id) -> last record. Keeps first-seen order of jobs."""
    latest = {}
    order = []
    for _, rec, err in rows:
        if err or rec is None:
            continue
        key = (str(rec.get("provider", "")), str(rec.get("job_id", "")))
        if key not in latest:
            order.append(key)
        latest[key] = rec
    return [latest[k] for k in order]


def parse_params(items):
    params = {}
    for item in items or []:
        if "=" not in item:
            die("--param expects key=value, got %r" % item)
        k, v = item.split("=", 1)
        try:
            params[k] = json.loads(v)
        except ValueError:
            params[k] = v
    return params


def build_record(args, root):
    rec = {
        "ts": args.ts or now_iso(),
        "kind": args.kind,
        "provider": args.provider,
        "model": args.model,
        "job_id": str(args.job_id),
        "asset": args.asset,
        "purpose": args.purpose or "",
        "prompt_file": args.prompt_file or "",
        "refs": list(args.ref or []),
        "params": parse_params(args.param),
        "cost": {"amount": args.cost if args.cost is not None else 0,
                 "unit": args.unit or "credits",
                 "source": args.cost_source or ("none" if args.cost is None else "estimate")},
        "status": args.status,
        "output": args.output or "",
        "verdict": args.verdict or "pending",
        "note": args.note or "",
    }
    optional = {
        "parent_job_id": args.parent_job_id,
        "batch": args.batch,
        "take": args.take,
        "user_words": args.user_words,
        "balance_before": args.balance_before,
        "balance_after": args.balance_after,
        "requested_units": args.requested_units,
        "delivered_units": args.delivered_units,
        "error": args.error,
        "refusal_trigger": args.refusal_trigger,
    }
    for k, v in optional.items():
        if v is not None:
            rec[k] = v
    if rec["output"] and not args.no_hash:
        full = os.path.join(root, rec["output"])
        if os.path.isfile(full):
            rec["sha256"] = sha256_file(full)
    return rec


def validate_record(rec):
    problems = []
    for k in CORE_KEYS:
        if k not in rec or rec[k] in (None, ""):
            problems.append("missing %s" % k)
    if rec.get("kind") and rec["kind"] not in KINDS:
        problems.append("kind %r not in %s" % (rec["kind"], "|".join(KINDS)))
    if rec.get("status") and rec["status"] not in STATUSES:
        problems.append("status %r not in %s" % (rec["status"], "|".join(STATUSES)))
    if rec.get("verdict", "pending") not in VERDICTS:
        problems.append("verdict %r not in %s" % (rec.get("verdict"), "|".join(VERDICTS)))
    if rec.get("ts") and parse_ts(rec["ts"]) is None:
        problems.append("ts %r is not ISO 8601" % rec["ts"])
    cost = rec.get("cost", {"amount": 0})
    if not isinstance(cost, dict) or not isinstance(cost.get("amount", 0), (int, float)):
        problems.append("cost must be {amount: number, unit: text}")
    elif cost.get("source") and cost["source"] not in COST_SOURCES:
        problems.append("cost.source %r not in %s" % (cost["source"], "|".join(COST_SOURCES)))
    if not isinstance(rec.get("refs", []), list):
        problems.append("refs must be a list")
    if not isinstance(rec.get("params", {}), dict):
        problems.append("params must be an object")
    if rec.get("status") == "ok" and not rec.get("output"):
        problems.append("status ok but no output file")
    if rec.get("verdict") == "approved" and rec.get("status") != "ok":
        problems.append("approved verdict on a job that is not ok")
    return problems


# ---------------------------------------------------------------- commands

def cmd_add(args):
    if args.json_record:
        try:
            rec = json.loads(args.json_record)
        except ValueError as exc:
            die("--json is not valid JSON: %s" % exc)
        rec.setdefault("ts", now_iso())
        rec.setdefault("verdict", "pending")
    else:
        for k in ("kind", "provider", "model", "job_id", "asset", "status"):
            if getattr(args, k) in (None, ""):
                die("add needs --%s (or --json)" % k.replace("_", "-"))
        rec = build_record(args, args.root)
    problems = validate_record(rec)
    if problems:
        die("record rejected: " + "; ".join(problems))
    append_record(args.log, rec)
    print("logged %s %s %s -> %s" % (rec["provider"], rec["job_id"], rec["status"], args.log))


def cmd_update(args):
    rows = read_log(args.log)
    current = None
    for rec in latest_by_job(rows):
        if str(rec.get("job_id")) == str(args.job_id) and (not args.provider or rec.get("provider") == args.provider):
            current = rec
    if current is None:
        die("job id %s not found in %s" % (args.job_id, args.log))
    rec = json.loads(json.dumps(current))
    rec["ts"] = args.ts or now_iso()
    changed = []
    for field in ("status", "verdict", "output", "note", "user_words", "error", "refusal_trigger"):
        v = getattr(args, field, None)
        if v is not None:
            rec[field] = v
            changed.append(field)
    if args.cost is not None:
        rec["cost"] = {"amount": args.cost, "unit": args.unit or rec.get("cost", {}).get("unit", "credits"),
                       "source": args.cost_source or "estimate"}
        changed.append("cost")
    if args.output and not args.no_hash:
        full = os.path.join(args.root, args.output)
        if os.path.isfile(full):
            rec["sha256"] = sha256_file(full)
    if not changed:
        die("update needs at least one field to change")
    problems = validate_record(rec)
    if problems:
        die("update rejected: " + "; ".join(problems))
    append_record(args.log, rec)
    print("updated %s (%s)" % (args.job_id, ", ".join(changed)))


def cmd_validate(args):
    rows = read_log(args.log)
    if not rows:
        print("no records in %s" % args.log)
        return 0
    bad = 0
    for line_no, rec, err in rows:
        if err:
            print("line %d: invalid JSON (%s)" % (line_no, err))
            bad += 1
            continue
        for p in validate_record(rec):
            print("line %d: %s" % (line_no, p))
            bad += 1
        if args.check_files:
            for f in ([rec.get("output")] if rec.get("output") else []) + ([rec.get("prompt_file")] if rec.get("prompt_file") else []):
                if not os.path.exists(os.path.join(args.root, f)):
                    print("line %d: file not found: %s" % (line_no, f))
                    bad += 1
    latest = latest_by_job(rows)
    unfinished = [r for r in latest if r.get("status") == "started"]
    for r in unfinished:
        print("warning: job %s (%s/%s) is still 'started' - fetch it by id before re-running anything"
              % (r.get("job_id"), r.get("provider"), r.get("model")))
    outputs = {}
    for r in latest:
        o = r.get("output")
        if o:
            outputs.setdefault(o, []).append(r.get("job_id"))
    for o, ids in sorted(outputs.items()):
        if len(ids) > 1:
            print("warning: output %s is claimed by several jobs: %s" % (o, ", ".join(map(str, ids))))
    print("%d record lines, %d jobs, %d problems" % (len(rows), len(latest), bad))
    return 1 if bad else 0


def filtered(args):
    recs = latest_by_job(read_log(args.log))
    out = []
    for r in recs:
        if args.status and r.get("status") != args.status:
            continue
        if args.verdict and r.get("verdict") != args.verdict:
            continue
        if args.provider and r.get("provider") != args.provider:
            continue
        if args.model and r.get("model") != args.model:
            continue
        if args.kind and r.get("kind") != args.kind:
            continue
        if args.asset_prefix and not str(r.get("asset", "")).startswith(args.asset_prefix):
            continue
        if args.since and str(r.get("ts", ""))[:10] < args.since:
            continue
        out.append(r)
    return out


def fmt_table(headers, rows):
    widths = [len(h) for h in headers]
    for row in rows:
        for i, c in enumerate(row):
            widths[i] = max(widths[i], len(str(c)))
    lines = ["  ".join(str(h).ljust(widths[i]) for i, h in enumerate(headers))]
    lines.append("  ".join("-" * w for w in widths))
    for row in rows:
        lines.append("  ".join(str(c).ljust(widths[i]) for i, c in enumerate(row)))
    return "\n".join(lines)


def fmt_num(x):
    if isinstance(x, float):
        return ("%.4f" % x).rstrip("0").rstrip(".")
    return str(x)


def cost_str(rec):
    c = rec.get("cost") or {}
    return "%s %s" % (fmt_num(c.get("amount", 0)), c.get("unit", ""))


def cmd_list(args):
    recs = filtered(args)
    if args.json:
        print(json.dumps(recs, ensure_ascii=False, indent=1))
        return
    rows = [(str(r.get("ts", ""))[:16], r.get("provider", ""), r.get("model", ""), r.get("job_id", ""),
             r.get("asset", ""), r.get("status", ""), r.get("verdict", ""), cost_str(r), r.get("output", ""))
            for r in recs]
    print(fmt_table(("ts", "provider", "model", "job_id", "asset", "status", "verdict", "cost", "output"), rows))
    print("%d jobs" % len(recs))


def group_key(rec, by):
    parts = []
    for b in by.split(","):
        b = b.strip()
        if b == "day":
            parts.append(str(rec.get("ts", ""))[:10])
        elif b in ("provider", "model", "kind", "batch"):
            parts.append(str(rec.get(b, "")))
        elif b == "asset":
            parts.append(str(rec.get("asset", "")).split("/")[0])
        else:
            die("--by accepts provider, model, day, kind, batch, asset (comma-separated)")
    return " / ".join(parts)


def cmd_summary(args):
    recs = filtered(args)
    groups = {}
    for r in recs:
        g = groups.setdefault(group_key(r, args.by), {"jobs": 0, "ok": 0, "failed": 0, "refused": 0,
                                                     "started": 0, "approved": 0, "rejected": 0,
                                                     "cost": {}, "estimated": 0})
        g["jobs"] += 1
        g[r.get("status", "ok")] = g.get(r.get("status", "ok"), 0) + 1
        if r.get("verdict") in ("approved", "rejected"):
            g[r["verdict"]] += 1
        c = r.get("cost") or {}
        unit = c.get("unit", "credits")
        g["cost"][unit] = g["cost"].get(unit, 0) + (c.get("amount") or 0)
        if c.get("source") == "estimate":
            g["estimated"] += 1
    if args.json:
        print(json.dumps({k: groups[k] for k in sorted(groups)}, ensure_ascii=False, indent=1, sort_keys=True))
        return
    rows = []
    totals = {}
    for k in sorted(groups):
        g = groups[k]
        for u, a in g["cost"].items():
            totals[u] = totals.get(u, 0) + a
        cost = ", ".join("%s %s" % (fmt_num(a), u) for u, a in sorted(g["cost"].items()))
        rows.append((k or "-", g["jobs"], g["ok"], g["failed"], g["refused"], g["started"],
                     g["approved"], g["rejected"], cost, g["estimated"]))
    print(fmt_table((args.by, "jobs", "ok", "failed", "refused", "started", "approved", "rejected",
                     "spent", "cost from estimate"), rows))
    print("total: " + (", ".join("%s %s" % (fmt_num(a), u) for u, a in sorted(totals.items())) or "0"))
    if any(groups[k]["estimated"] for k in groups):
        print("note: some costs are estimates; reconcile with the provider balance or transaction log.")


def iter_shipped(paths, root):
    files = []
    for p in paths:
        full = p if os.path.isabs(p) else os.path.join(root, p)
        if os.path.isdir(full):
            for dirpath, dirnames, filenames in os.walk(full):
                dirnames.sort()
                for fn in sorted(filenames):
                    if fn.startswith("."):
                        continue
                    files.append(os.path.join(dirpath, fn))
        elif os.path.isfile(full):
            files.append(full)
        else:
            die("shipped path not found: %s" % p)
    return files


def cmd_provenance(args):
    root = args.root
    recs = [r for r in latest_by_job(read_log(args.log)) if r.get("status") == "ok"]
    mapping = {}
    if args.map:
        with open(args.map, "r", encoding="utf-8") as fh:
            mapping = json.load(fh)
    by_output = {}
    by_sha = {}
    by_stem = {}
    for r in recs:
        o = r.get("output")
        if not o:
            continue
        by_output.setdefault(os.path.normpath(o), []).append(r)
        sha = r.get("sha256")
        if not sha and os.path.isfile(os.path.join(root, o)):
            sha = sha256_file(os.path.join(root, o))
        if sha:
            by_sha.setdefault(sha, []).append(r)
        by_stem.setdefault(os.path.splitext(os.path.basename(o))[0].lower(), []).append(r)

    out_rows = []
    gaps = 0
    for f in iter_shipped(args.shipped, root):
        rel = os.path.normpath(os.path.relpath(f, root))
        sha = sha256_file(f)
        match, method = None, ""
        src = mapping.get(rel) or mapping.get(rel.replace(os.sep, "/"))
        if src and os.path.normpath(src) in by_output:
            match, method = by_output[os.path.normpath(src)][-1], "map"
        elif rel in by_output:
            match, method = by_output[rel][-1], "path"
        elif sha in by_sha:
            match, method = by_sha[sha][-1], "sha256"
        else:
            stem = os.path.splitext(os.path.basename(rel))[0].lower()
            if stem in by_stem:
                match, method = by_stem[stem][-1], "name (verify)"
        if match is None:
            gaps += 1
            out_rows.append({"shipped_file": rel, "sha256": sha[:12], "match": "none", "provider": "",
                             "model": "", "job_id": "", "date": "", "source_output": "", "prompt_file": "",
                             "verdict": ""})
            continue
        if match.get("verdict") != "approved":
            gaps += 1
        out_rows.append({"shipped_file": rel, "sha256": sha[:12], "match": method,
                         "provider": match.get("provider", ""), "model": match.get("model", ""),
                         "job_id": match.get("job_id", ""), "date": str(match.get("ts", ""))[:10],
                         "source_output": match.get("output", ""), "prompt_file": match.get("prompt_file", ""),
                         "verdict": match.get("verdict", "")})

    cols = ["shipped_file", "sha256", "match", "provider", "model", "job_id", "date", "source_output",
            "prompt_file", "verdict"]
    if args.format == "json":
        text = json.dumps(out_rows, ensure_ascii=False, indent=1) + "\n"
    elif args.format == "csv":
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for r in out_rows:
            w.writerow(r)
        text = buf.getvalue()
    else:
        lines = ["# Generated-asset provenance register", "",
                 "Facts from docs/generation-log.jsonl: provider, model, date and job id per shipped file. "
                 "No legal analysis. Rows with match `none` were not found in the log "
                 "(code-drawn, hand-made, third-party or unlogged); rows matched by name need a human check.", "",
                 "| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
        for r in out_rows:
            lines.append("| " + " | ".join(str(r[c]).replace("|", "/") for c in cols) + " |")
        lines.append("")
        lines.append("Files: %d. Without an approved generation record: %d." % (len(out_rows), gaps))
        text = "\n".join(lines) + "\n"
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text)
        print("wrote %s (%d files, %d without an approved record)" % (args.out, len(out_rows), gaps))
    else:
        sys.stdout.write(text)
    return 1 if (args.strict and gaps) else 0


# ---------------------------------------------------------------- CLI

def add_record_args(p, required=False):
    p.add_argument("--kind", choices=KINDS)
    p.add_argument("--provider")
    p.add_argument("--model", help="model id from the job record, not from a gallery label")
    p.add_argument("--job-id", dest="job_id")
    p.add_argument("--asset", help="asset id, e.g. characters/maren")
    p.add_argument("--purpose")
    p.add_argument("--prompt-file", dest="prompt_file")
    p.add_argument("--ref", action="append", help="reference file or job id, in prompt order (repeat)")
    p.add_argument("--param", action="append", help="key=value (value parsed as JSON when possible)")
    p.add_argument("--status", choices=STATUSES)
    p.add_argument("--verdict", choices=VERDICTS)
    p.add_argument("--output")
    p.add_argument("--note")
    p.add_argument("--cost", type=float)
    p.add_argument("--unit", help="credits, usd, seconds ... (default credits)")
    p.add_argument("--cost-source", dest="cost_source", choices=COST_SOURCES)
    p.add_argument("--parent-job-id", dest="parent_job_id")
    p.add_argument("--batch")
    p.add_argument("--take")
    p.add_argument("--user-words", dest="user_words", help="the user's words, verbatim")
    p.add_argument("--balance-before", dest="balance_before", type=float)
    p.add_argument("--balance-after", dest="balance_after", type=float)
    p.add_argument("--requested-units", dest="requested_units", type=float)
    p.add_argument("--delivered-units", dest="delivered_units", type=float)
    p.add_argument("--error")
    p.add_argument("--refusal-trigger", dest="refusal_trigger")
    p.add_argument("--ts", help="override timestamp (ISO 8601, UTC)")
    p.add_argument("--no-hash", action="store_true", help="do not compute sha256 of the output")


def add_filter_args(p):
    p.add_argument("--status", choices=STATUSES)
    p.add_argument("--verdict", choices=VERDICTS)
    p.add_argument("--provider")
    p.add_argument("--model")
    p.add_argument("--kind", choices=KINDS)
    p.add_argument("--asset-prefix", dest="asset_prefix")
    p.add_argument("--since", help="YYYY-MM-DD")
    p.add_argument("--json", action="store_true")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[1].strip(),
                                 formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog="See the module header (or the skill's references/generation-log.md) for the format.")
    ap.add_argument("--log", default=None, help="ledger path (default <root>/docs/generation-log.jsonl)")
    ap.add_argument("--root", default=".", help="project root; record paths are relative to it")
    # --root/--log are accepted before or after the subcommand ("gen_log.py add --root . ...").
    loc = argparse.ArgumentParser(add_help=False)
    loc.add_argument("--log", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    loc.add_argument("--root", default=argparse.SUPPRESS, help="project root (also accepted before the subcommand)")
    sub = ap.add_subparsers(dest="cmd")

    p = sub.add_parser("add", help="append one record", parents=[loc])
    add_record_args(p)
    p.add_argument("--json", dest="json_record", help="a complete record as JSON instead of flags")

    p = sub.add_parser("update", parents=[loc], help="append a new state for an existing job (verdict, status, output)")
    add_record_args(p)

    p = sub.add_parser("validate", parents=[loc], help="check every line; warn about unfinished jobs")
    p.add_argument("--check-files", action="store_true", help="also check that output and prompt files exist")

    p = sub.add_parser("list", parents=[loc], help="list the current state of each job")
    add_filter_args(p)

    p = sub.add_parser("summary", parents=[loc], help="spend and outcome by provider / model / day")
    add_filter_args(p)
    p.add_argument("--by", default="provider,model")

    p = sub.add_parser("provenance", parents=[loc], help="register of shipped files -> provider, model, date, job id")
    p.add_argument("--shipped", action="append", required=True, help="shipped file or folder (repeat)")
    p.add_argument("--map", help="JSON {shipped_path: generated_output_path} for processed files")
    p.add_argument("--format", choices=("md", "csv", "json"), default="md")
    p.add_argument("--out")
    p.add_argument("--strict", action="store_true", help="exit 1 if any shipped file lacks an approved record")

    args = ap.parse_args(argv)
    if not args.cmd:
        ap.print_help()
        return 2
    if args.log is None:
        args.log = os.path.join(args.root, "docs", "generation-log.jsonl")
    if args.cmd == "add":
        cmd_add(args)
        return 0
    if args.cmd == "update":
        if not args.job_id:
            die("update needs --job-id")
        cmd_update(args)
        return 0
    if args.cmd == "validate":
        return cmd_validate(args)
    if args.cmd == "list":
        cmd_list(args)
        return 0
    if args.cmd == "summary":
        cmd_summary(args)
        return 0
    if args.cmd == "provenance":
        return cmd_provenance(args)
    return 2


if __name__ == "__main__":
    sys.exit(main())
