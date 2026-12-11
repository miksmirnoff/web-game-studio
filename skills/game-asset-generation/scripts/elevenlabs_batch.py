#!/usr/bin/env python3
"""elevenlabs_batch.py - capped, sequential ElevenLabs SFX / music runner with a ledger.

Purpose
    Turn a JSON job list (sound id, prompt, length, takes) into audio files plus one
    generation-log record per take, under the spend protocol of the game-asset-generation
    skill: estimate first (--dry-run), then run only inside an explicit credit cap the user
    approved (GATE-SPEND), one request at a time, with the real price read from the
    account usage counter before and after each take, and hard stop rules.

    Endpoints (verify live - names and fields drift; checked against the public API docs
    as of Dec 2026):
        POST {api}/v1/sound-generation   body: text, duration_seconds (0.5-30; v3 0.1-30),
                                         prompt_influence (0-1), loop, model_id
                                         (eleven_text_to_sound_v3, set explicitly;
                                         v2 is retired on 2027-03-01)
        POST {api}/v1/music              body: prompt, music_length_ms (3000-600000),
                                         force_instrumental, model_id (music_v2_5;
                                         music_v1 is deprecated, removed 2027-01-31)
        GET  {api}/v1/user/subscription  character_count (credits used), character_limit,
                                         can_extend_character_limit (overage allowed?)
        Query param output_format (e.g. mp3_44100_128). Auth header: xi-api-key.

Usage
    elevenlabs_batch.py jobs.json --dry-run [--sfx-rate 40] [--music-rate 15] [--cap 2000]
    elevenlabs_batch.py jobs.json --cap 2000 [--root .] [--log docs/generation-log.jsonl]
                        [--only ui.click,ui.hover] [--retry-failed] [--max-per-call 28]

Job list
    {
      "batch": "sfx-pilot-01",
      "out_dir": "audio/raw/sfx-pilot-01",            # relative to --root
      "defaults": {"takes": 4, "sfx_model": "eleven_text_to_sound_v3",
                   "music_model": "music_v2_5", "output_format": "mp3_44100_128",
                   "prompt_influence": 0.3},
      "jobs": [
        {"id": "ui.click", "kind": "sfx", "text": "crisp bright soft click ...",
         "duration_seconds": 0.5, "takes": 4, "prompt_file": "audio/prompts/ui-click.md"},
        {"id": "music.title", "kind": "music", "prompt": "warm synth harbor theme ...",
         "music_length_ms": 88000, "force_instrumental": true, "takes": 4}
      ]
    }
    Files are written as <out_dir>/<id>-<take>.<ext> with takes a, b, c, d ...
    Re-running the same list resumes: takes that already have a file and an ok record
    are skipped. Takes whose last record is failed or refused are skipped unless
    --retry-failed is given (a re-run may cost money: it needs the user's yes).

Cost model (as of Dec 2026 - re-measure with a one-take probe)
    SFX: official rate 40 credits per second when duration is specified (ElevenLabs
         docs, Dec 2026) - the default of --sfx-rate, so a pilot estimate is never low.
         Measured in the source project: about 3.33 credits per REQUESTED second on its
         plan, each take billed in whole credits (measured: 0.5 s = 2, 4 s = 13; the
         runner rounds each take up, so its estimate runs slightly high).
         After the probe, pass the rate measured on the user's plan and record it in
         docs/BUDGET.md.
    Music: billed per DELIVERED second; 15 credits/s pay-as-you-go, 7.5 on a monthly
         creator plan in that project. Delivered length can differ from the request, so
         the music estimate is approximate. Pass the rate measured on the user's plan.

Stop rules (live run)
    - estimate > --cap, or estimate > remaining credits when overage is not allowed: no call.
    - HTTP 4xx (auth, validation, quota, rate limit) or a network error: stop at once.
      After a network error the charge is unknown: the counter is read and reported.
    - Two consecutive failures (5xx / server-side errors): stop.
    - Spent so far + next take's estimate > --cap: stop.
    - More takes than --max-per-call (default 28, below the ~50-item queue seen): refuse; split the list.

Outputs
    Audio files; one 'started' record before each request and one final record per take
    in docs/generation-log.jsonl (via gen_log.py in this folder); <out_dir>/_batch-<batch>.json
    with counter before/after and spend; a summary on stdout. The API key is read from
    ELEVENLABS_API_KEY and is never printed, logged or stored.

Dependencies
    Python 3.9+, standard library only. Network: api.elevenlabs.io (or --api-base).

Exit codes
    0 done (or dry run within cap); 2 usage or job-list error; 3 missing API key;
    4 over the cap or over the remaining balance (nothing launched); 5 stopped by a stop rule.
"""

import argparse
import json
import math
import os
import socket
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_log  # noqa: E402  (sibling script in this folder)

DEFAULT_API = "https://api.elevenlabs.io"
TAKE_KEYS = "abcdefghijklmnop"
EXT = {"mp3": "mp3", "opus": "opus", "pcm": "pcm", "ulaw": "ulaw", "alaw": "alaw", "wav": "wav"}
STOP_HINTS = ("quota", "insufficient", "rate_limit", "limit_exceeded", "unauthorized", "invalid_api_key")


def die(msg, code=2):
    sys.stderr.write("elevenlabs_batch: %s\n" % msg)
    sys.exit(code)


def load_jobs(path):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            spec = json.load(fh)
    except (OSError, ValueError) as exc:
        die("cannot read job list: %s" % exc)
    if not isinstance(spec.get("jobs"), list) or not spec["jobs"]:
        die("job list needs a non-empty 'jobs' array")
    spec.setdefault("batch", os.path.splitext(os.path.basename(path))[0])
    spec.setdefault("out_dir", os.path.join("audio", "raw", spec["batch"]))
    d = spec.setdefault("defaults", {})
    d.setdefault("takes", 4)
    d.setdefault("sfx_model", "eleven_text_to_sound_v3")
    d.setdefault("music_model", "music_v2_5")
    d.setdefault("output_format", "mp3_44100_128")
    seen = set()
    for j in spec["jobs"]:
        jid = j.get("id")
        if not jid:
            die("every job needs an id")
        if jid in seen:
            die("duplicate job id %s" % jid)
        seen.add(jid)
        kind = j.get("kind", "sfx")
        if kind not in ("sfx", "music"):
            die("job %s: kind must be sfx or music" % jid)
        j["kind"] = kind
        if kind == "sfx":
            if not j.get("text"):
                die("job %s: sfx needs 'text'" % jid)
            dur = j.get("duration_seconds")
            if dur is None:
                die("job %s: set duration_seconds so the cost is predictable (0.5-30)" % jid)
            if not 0.5 <= float(dur) <= 30:
                die("job %s: duration_seconds must be 0.5-30 (verify live)" % jid)
        else:
            if not j.get("prompt"):
                die("job %s: music needs 'prompt'" % jid)
            ms = j.get("music_length_ms")
            if ms is None:
                die("job %s: set music_length_ms so the cost is predictable (3000-600000)" % jid)
            if not 3000 <= int(ms) <= 600000:
                die("job %s: music_length_ms must be 3000-600000 (verify live)" % jid)
        takes = int(j.get("takes", d["takes"]))
        if not 1 <= takes <= len(TAKE_KEYS):
            die("job %s: takes must be 1-%d" % (jid, len(TAKE_KEYS)))
        j["takes"] = takes
    return spec


def take_cost(job, sfx_rate, music_rate):
    if job["kind"] == "sfx":
        return float(math.ceil(sfx_rate * float(job["duration_seconds"]) - 1e-9))
    return music_rate * int(job["music_length_ms"]) / 1000.0


def ext_for(fmt):
    return EXT.get(fmt.split("_", 1)[0], "bin")


def plan_takes(spec, root, log_path, only, retry_failed):
    latest = {}
    for r in gen_log.latest_by_job(gen_log.read_log(log_path)):
        if r.get("provider") == "elevenlabs":
            latest[str(r.get("job_id"))] = r
    fmt = spec["defaults"]["output_format"]
    todo, skipped = [], []
    for j in spec["jobs"]:
        if only and j["id"] not in only:
            continue
        for t in range(j["takes"]):
            key = TAKE_KEYS[t]
            local_id = "%s:%s:%s" % (spec["batch"], j["id"], key)
            rel = os.path.join(spec["out_dir"], "%s-%s.%s" % (j["id"], key, ext_for(j.get("output_format", fmt))))
            last = latest.get(local_id)
            if last and last.get("status") == "ok" and os.path.isfile(os.path.join(root, rel)):
                skipped.append((local_id, "already done"))
                continue
            if last and last.get("status") in ("failed", "refused") and not retry_failed:
                skipped.append((local_id, "last attempt %s - pass --retry-failed after the user's yes" % last["status"]))
                continue
            if last and last.get("status") == "started":
                skipped.append((local_id, "a request was started earlier and never finished - check the account "
                                          "history before re-running; then pass --retry-failed"))
                if not retry_failed:
                    continue
                skipped.pop()
            todo.append({"job": j, "take": key, "local_id": local_id, "output": rel})
    return todo, skipped


def table(rows, headers):
    return gen_log.fmt_table(headers, rows)


# ---------------------------------------------------------------- HTTP

class ApiError(Exception):
    def __init__(self, status, detail):
        Exception.__init__(self, "HTTP %s: %s" % (status, detail))
        self.status = status
        self.detail = detail


def http(method, url, key, body=None, timeout=120):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("xi-api-key", key)
    req.add_header("Accept", "*/*")
    req.add_header("User-Agent", "game-asset-generation/0.1")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, dict(resp.headers.items()), resp.read()
    except urllib.error.HTTPError as exc:
        raw = exc.read()[:2000]
        detail = raw.decode("utf-8", "replace")
        try:
            j = json.loads(detail)
            d = j.get("detail", j)
            if isinstance(d, dict):
                detail = ("%s %s" % (d.get("status", ""), d.get("message", ""))).strip() or json.dumps(d)[:300]
            elif isinstance(d, list):
                detail = "; ".join(str(x.get("msg", x)) for x in d)[:300]
        except ValueError:
            detail = detail[:300]
        raise ApiError(exc.code, detail)


def usage(api, key):
    _, _, raw = http("GET", api + "/v1/user/subscription", key, timeout=30)
    j = json.loads(raw.decode("utf-8"))
    return {"used": j.get("character_count"), "limit": j.get("character_limit"),
            "can_extend": j.get("can_extend_character_limit"), "tier": j.get("tier"), "status": j.get("status")}


def request_take(api, key, job, defaults):
    fmt = job.get("output_format", defaults["output_format"])
    if job["kind"] == "sfx":
        body = {"text": job["text"], "duration_seconds": float(job["duration_seconds"]),
                "model_id": job.get("model_id", defaults["sfx_model"])}
        for k in ("prompt_influence", "loop"):
            v = job.get(k, defaults.get(k))
            if v is not None:
                body[k] = v
        url, timeout = api + "/v1/sound-generation?output_format=" + fmt, 120
    else:
        body = {"prompt": job["prompt"], "music_length_ms": int(job["music_length_ms"]),
                "model_id": job.get("model_id", defaults["music_model"])}
        if job.get("force_instrumental") is not None:
            body["force_instrumental"] = bool(job["force_instrumental"])
        url, timeout = api + "/v1/music?output_format=" + fmt, 600
    status, headers, data = http("POST", url, key, body, timeout=timeout)
    req_id = headers.get("request-id") or headers.get("Request-Id") or headers.get("x-request-id") or ""
    return data, req_id, body


def log_rec(log_path, root, item, status, model, cost=0.0, source="none", output="", note="", error=None,
            balance_before=None, balance_after=None, batch=""):
    j = item["job"]
    rec = {"ts": gen_log.now_iso(), "kind": "audio", "provider": "elevenlabs", "model": model,
           "job_id": item["local_id"], "asset": "audio/" + j["id"], "purpose": "%s take %s" % (j["kind"], item["take"]),
           "prompt_file": j.get("prompt_file", ""), "refs": [],
           "params": {k: j[k] for k in ("duration_seconds", "music_length_ms", "force_instrumental", "prompt_influence", "loop")
                      if k in j},
           "cost": {"amount": cost, "unit": "credits", "source": source}, "status": status,
           "output": output, "verdict": "pending", "note": note, "batch": batch, "take": item["take"]}
    if j["kind"] == "sfx":
        rec["requested_units"] = float(j["duration_seconds"])
    else:
        rec["requested_units"] = int(j["music_length_ms"]) / 1000.0
    if error:
        rec["error"] = error
    if balance_before is not None:
        rec["balance_before"] = balance_before
    if balance_after is not None:
        rec["balance_after"] = balance_after
    if output and os.path.isfile(os.path.join(root, output)):
        rec["sha256"] = gen_log.sha256_file(os.path.join(root, output))
    gen_log.append_record(log_path, rec)


# ---------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser(description="Capped, sequential ElevenLabs SFX/music batch with ledger records.",
                                 epilog="Read the module header for the job-list format, cost model and stop rules.")
    ap.add_argument("jobs")
    ap.add_argument("--dry-run", action="store_true", help="estimate only; no network")
    ap.add_argument("--cap", type=float, help="credit cap the user approved for this batch (required for a live run)")
    ap.add_argument("--sfx-rate", type=float, default=40.0,
                    help="credits per requested SFX second (default 40 = the official rate, Dec 2026; "
                         "pass the rate a probe measured on the user's plan)")
    ap.add_argument("--music-rate", type=float, default=15.0, help="credits per delivered music second on the user's plan")
    ap.add_argument("--root", default=".", help="project root")
    ap.add_argument("--log", help="ledger path (default <root>/docs/generation-log.jsonl)")
    ap.add_argument("--only", help="comma-separated job ids to run")
    ap.add_argument("--retry-failed", action="store_true", help="also re-run takes whose last attempt failed (needs a yes)")
    ap.add_argument("--max-per-call", type=int, default=28)
    ap.add_argument("--api-base", default=DEFAULT_API, help=argparse.SUPPRESS)
    ap.add_argument("--pause", type=float, default=0.5, help="seconds between requests")
    args = ap.parse_args(argv)

    spec = load_jobs(args.jobs)
    root = args.root
    log_path = args.log or os.path.join(root, "docs", "generation-log.jsonl")
    only = set(x.strip() for x in args.only.split(",")) if args.only else None
    todo, skipped = plan_takes(spec, root, log_path, only, args.retry_failed)

    rows, est_total = [], 0.0
    per_job = {}
    for it in todo:
        c = take_cost(it["job"], args.sfx_rate, args.music_rate)
        it["estimate"] = c
        est_total += c
        pj = per_job.setdefault(it["job"]["id"], [it["job"]["kind"], 0, 0.0, 0.0])
        pj[1] += 1
        pj[2] += float(it["job"].get("duration_seconds") or int(it["job"].get("music_length_ms") or 0) / 1000.0)
        pj[3] += c
    for jid, (kind, n, secs, c) in per_job.items():
        rows.append((jid, kind, n, gen_log.fmt_num(round(secs, 2)), gen_log.fmt_num(round(c, 2))))
    print("batch %s -> %s" % (spec["batch"], spec["out_dir"]))
    if rows:
        print(table(rows, ("id", "kind", "takes", "requested s", "est. credits")))
    print("takes to run: %d   estimated credits: %s   (sfx %.2f/s requested, music %.2f/s delivered - "
          "rates as of Dec 2026, re-measure)" % (len(todo), gen_log.fmt_num(round(est_total, 2)), args.sfx_rate, args.music_rate))
    for lid, why in skipped:
        print("skip %s: %s" % (lid, why))
    if any(it["job"]["kind"] == "music" for it in todo):
        print("note: music is billed on delivered length, which can differ from the request; treat the music estimate as approximate.")
    if args.cap is not None:
        print("cap: %s credits -> %s" % (gen_log.fmt_num(args.cap), "within cap" if est_total <= args.cap else "OVER CAP"))
    if len(todo) > args.max_per_call:
        print("too many takes for one call (%d > %d): split the list or use --only" % (len(todo), args.max_per_call))
        if not args.dry_run:
            return 2
    if args.dry_run:
        return 4 if (args.cap is not None and est_total > args.cap) else 0

    if not todo:
        print("nothing to run")
        return 0
    if args.cap is None:
        die("a live run needs --cap <credits> (the amount the user approved at GATE-SPEND)")
    if est_total > args.cap:
        die("estimate %s is over the cap %s - nothing launched" % (gen_log.fmt_num(round(est_total, 2)), gen_log.fmt_num(args.cap)), 4)
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not key:
        die("set ELEVENLABS_API_KEY in the environment (the key is never printed or stored)", 3)
    api = args.api_base.rstrip("/")

    try:
        u0 = usage(api, key)
    except (ApiError, urllib.error.URLError, socket.timeout, ValueError) as exc:
        die("cannot read the usage counter (%s) - stop before spending" % exc, 5)
    remaining = None
    if isinstance(u0["used"], (int, float)) and isinstance(u0["limit"], (int, float)):
        remaining = u0["limit"] - u0["used"]
    print("counter before: used %s of %s (overage allowed: %s)" % (u0["used"], u0["limit"], u0["can_extend"]))
    if remaining is not None and remaining < est_total and not u0["can_extend"]:
        die("estimate %s exceeds the remaining %s credits and the plan stops at its limit; shortfall %s. "
            "Only the user can change the plan." % (gen_log.fmt_num(round(est_total, 2)), remaining,
                                                     gen_log.fmt_num(round(est_total - remaining, 2))), 4)

    os.makedirs(os.path.join(root, spec["out_dir"]), exist_ok=True)
    spent, fails, stop_reason, results = 0.0, 0, "", []
    used_prev = u0["used"]
    for it in todo:
        if spent + it["estimate"] > args.cap + 1e-9:
            stop_reason = "next take would pass the cap (spent %s of %s)" % (gen_log.fmt_num(round(spent, 2)), gen_log.fmt_num(args.cap))
            break
        j = it["job"]
        model = j.get("model_id") or spec["defaults"]["sfx_model" if j["kind"] == "sfx" else "music_model"]
        log_rec(log_path, root, it, "started", model, note="request sent", batch=spec["batch"], balance_before=used_prev)
        try:
            data, req_id, _ = request_take(api, key, j, spec["defaults"])
        except ApiError as exc:
            err = str(exc)
            try:
                u = usage(api, key)["used"]
            except Exception:  # noqa: BLE001
                u = None
            charged = (u - used_prev) if (isinstance(u, (int, float)) and isinstance(used_prev, (int, float))) else None
            log_rec(log_path, root, it, "failed", model, cost=charged or 0, source="balance_delta" if charged is not None else "none",
                    error=err, batch=spec["batch"], balance_before=used_prev, balance_after=u)
            results.append((it["local_id"], "failed", err[:60], charged))
            if charged:
                spent += charged
            used_prev = u if u is not None else used_prev
            low = err.lower()
            if 400 <= exc.status < 500 or any(h in low for h in STOP_HINTS):
                stop_reason = "API error %s - stop rule (no automatic retry)" % exc.status
                break
            fails += 1
            if fails >= 2:
                stop_reason = "two consecutive failures - stop rule"
                break
            time.sleep(args.pause)
            continue
        except (urllib.error.URLError, socket.timeout, ConnectionError) as exc:
            log_rec(log_path, root, it, "failed", model, error="network error: %s; charge unknown" % exc,
                    batch=spec["batch"], balance_before=used_prev)
            results.append((it["local_id"], "failed", "network error", None))
            stop_reason = "network error - stop; read the account history before re-running anything"
            break
        fails = 0
        out_full = os.path.join(root, it["output"])
        with open(out_full, "wb") as fh:
            fh.write(data)
        try:
            u = usage(api, key)["used"]
        except Exception:  # noqa: BLE001
            u = None
        if isinstance(u, (int, float)) and isinstance(used_prev, (int, float)) and u - used_prev > 0:
            cost, source = float(u - used_prev), "balance_delta"
        else:
            cost, source = it["estimate"], "estimate"
        spent += cost
        log_rec(log_path, root, it, "ok", model, cost=cost, source=source, output=it["output"],
                note=("provider request id %s" % req_id) if req_id else "", batch=spec["batch"],
                balance_before=used_prev, balance_after=u)
        results.append((it["local_id"], "ok", it["output"], cost))
        used_prev = u if u is not None else used_prev
        time.sleep(args.pause)

    try:
        u1 = usage(api, key)
    except Exception:  # noqa: BLE001
        u1 = {"used": None}
    delta = (u1["used"] - u0["used"]) if isinstance(u1.get("used"), (int, float)) and isinstance(u0["used"], (int, float)) else None
    summary = {"batch": spec["batch"], "cap": args.cap, "estimate": round(est_total, 2),
               "counter_before": u0["used"], "counter_after": u1.get("used"), "spent_counter_delta": delta,
               "spent_sum_of_takes": round(spent, 2), "launched": len(results),
               "ok": sum(1 for r in results if r[1] == "ok"), "failed": sum(1 for r in results if r[1] == "failed"),
               "not_launched": len(todo) - len(results), "stop_reason": stop_reason,
               "takes": [{"id": r[0], "status": r[1], "detail": r[2], "credits": r[3]} for r in results]}
    with open(os.path.join(root, spec["out_dir"], "_batch-%s.json" % spec["batch"]), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=1)
    print(table([(r[0], r[1], r[2], "" if r[3] is None else gen_log.fmt_num(round(r[3], 2))) for r in results],
                ("take", "status", "file / error", "credits")))
    print("launched %d, ok %d, failed %d, not launched %d" % (summary["launched"], summary["ok"], summary["failed"],
                                                             summary["not_launched"]))
    print("spent (counter delta): %s credits; sum of takes: %s; cap %s" % (delta, gen_log.fmt_num(round(spent, 2)),
                                                                          gen_log.fmt_num(args.cap)))
    if stop_reason:
        print("STOPPED: " + stop_reason)
        return 5
    return 0


if __name__ == "__main__":
    sys.exit(main())
