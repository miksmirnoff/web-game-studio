#!/usr/bin/env python3
"""text_tells.py — structural AI-tell counter for game dialogue (not a word list).

Purpose:  Count the structural patterns that make short game dialogue read as
          machine-written even when a word-list scan finds nothing: lines made of
          two short sentences, colon reveals, "Do X, and Y" lines, quip tails,
          flat sentence rhythm, repeated 3-4 word phrases, shared openers,
          catchphrases shared by several speakers, voices that measure alike,
          and the dash rate. Ranks the patterns against targets, names the top
          three with example lines, and prints a before/after table in compare
          mode. A small lexical-marker count is reported separately as a floor.

Usage:    python3 text_tells.py [--root .] scan design/script/strings.csv \
              --rules design/script/text-rules.json --kinds dialogue,narration \
              --glossary docs/GLOSSARY.md [--whitelist design/script/whitelist.txt]
              [--group-by container|screen|speaker|block|none] [--json out.json]
          python3 text_tells.py compare OLD NEW [same options]
          --root DIR (before the command): project root; relative paths resolve from it
          python3 text_tells.py scan export.txt          (plain text, one line per line)

Inputs:   - CSV with a header that has a `text` column (design/script/strings.csv;
            optional columns id, order, screen, speaker, container, state). Rows
            with state `hidden` are skipped unless --include-hidden.
          - or plain text: one game line per text line; `## <name>` starts a
            block; `Speaker: line` prefixes are split off with --speaker-prefix.
          - --rules text-rules.json + --kinds: keep only containers of those kinds.
          - --glossary docs/GLOSSARY.md and --whitelist: phrases repeated on
            purpose (terms, callbacks); n-grams that contain them are not flagged.
Outputs:  Markdown report on stdout (verdict first); JSON with --json PATH.
Deps:     Python 3.9+, standard library only.
Exit:     0 report written; 1 with --fail-on-flags when any metric misses its
          target; 2 bad arguments or unreadable input.
Notes:    Heuristics for English text. Targets come from measured before/after
          rewrites of game dialogue plus a commonly cited dash-rate figure; treat them
          as pointers for a human read in play order, never as a score to chase.
"""
import argparse
import os
import csv
import io
import json
import math
import re
import sys
from collections import Counter, defaultdict

# ---------------------------------------------------------------- targets
TARGETS = {
    "two_short_lines": ("max", 0.10, "lines that are exactly two short sentences"),
    "colon_reveals": ("max", 0.10, "lines with a colon reveal or colon pointer"),
    "do_x_and_y": ("max", 0.10, "\"Do X, and Y\" lines (imperative + comma + and)"),
    "quip_tails": ("max", 0.05, "lines ending in a 1-4 word tag after a 5+ word statement"),
    "sentence_cv": ("min", 0.45, "spread of sentence length (std / mean)"),
    "flat_windows": ("max", 0.40, "6-sentence windows without both a <=4 and a >=15 word sentence"),
    "dashes_per_1k": ("max", 5.0, "dashes per 1,000 words"),
    "repeated_ngrams": ("max", 0, "3-4 word phrases used 3+ times outside the whitelist"),
    "flagged_openers": ("max", 0, "opener words that start too many lines"),
    "shared_catchphrases": ("max", 0, "3-4 word phrases spoken by 2+ speakers, 2+ times"),
    "alike_voice_pairs": ("max", 0, "speaker pairs whose measured profiles are near-identical"),
    "lexical_markers": ("max", 2, "word-list AI markers in the block (floor only)"),
}

IMPERATIVES = set("""
keep hold build tap click take get go find light stop wait put place save protect
defend guard bring run move look watch check use open close ring fire drop push
pull follow help call try make give let leave come start finish fix clear grab
collect spend upgrade send tell show ask remember listen hurry trust stay turn set
break beat win catch hit shoot block jump climb cross reach lead meet fight aim
dodge hide search read write buy sell pick choose press drag swipe rest think
focus cut burn pour mind head play unlock restore charge load launch relight
sound shine guide warn walk return carry lift fill hand split hold note count
""".split())

STOPWORDS = set("""
a an the of to in on at by for from with as and or but so if then than that this
these those it its it's is are was were be been being am i you we they he she me
us them my your our their his her not no do does did done just will can could
would should may might must have has had get got there here what who when where
how why all any some one up out into over about off yes oh well very too also
i'm you're we're they're he's she's that's there's let's don't can't won't it'll
you'll we'll i'll i've you've we've i'd you'd
""".split())

PLAIN_OPENERS = {"i", "you", "we", "the", "a", "an", "it", "they", "he", "she"}

LEXICAL_MARKERS = [
    "delve", "delves", "tapestry", "testament", "intricate", "multifaceted",
    "unleash", "embark", "beacon of", "in the realm of", "a symphony of",
    "navigate the", "ever-evolving", "seamless", "seamlessly", "elevate",
    "boundless", "uncharted", "resonate", "resonates", "pivotal", "meticulous",
    "meticulously", "it's not just", "not just a", "little did", "in a world where",
]

ABBREV = re.compile(r"\b(Mr|Mrs|Ms|Dr|St|Mt|vs|etc|e\.g|i\.e)\.$", re.I)
WORD_RE = re.compile(r"\{[A-Za-z_]\w*\}|[A-Za-z0-9À-ɏ]+(?:['’][A-Za-z]+)*")
SPEAKER_RE = re.compile(r"^([A-Z][\w .'\-]{0,30}):\s+(.*)$")
CONTRACTION_RE = re.compile(r"\b\w+['’](s|t|re|ll|ve|d|m)\b", re.I)


def words(text):
    return WORD_RE.findall(text)


def split_sentences(text):
    """Split a line into sentences on . ! ? … followed by space; keep abbreviations."""
    text = text.strip()
    if not text:
        return []
    parts = re.split(r"(?<=[.!?…])[\"'”’)]*\s+(?=[\"'“‘(]*[A-Z0-9{])", text)
    out = []
    buf = ""
    for p in parts:
        cand = (buf + " " + p).strip() if buf else p.strip()
        if ABBREV.search(cand):
            buf = cand
            continue
        out.append(cand)
        buf = ""
    if buf:
        out.append(buf)
    return [s for s in out if words(s)]


def norm_tokens(text, wl_phrases):
    """Lowercase tokens; multi-word whitelist phrases become one protected token."""
    low = " " + " ".join(w.lower().replace("’", "'") for w in words(text)) + " "
    for i, ph in enumerate(wl_phrases):
        low = low.replace(" " + ph + " ", " __wl%d__ " % i)
    return low.split()


# ---------------------------------------------------------------- input
def load_rules(path):
    if not path:
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_glossary_terms(path):
    """Terms from markdown tables: the 'Exact form' column if present, else 'Term'."""
    terms = []
    if not path:
        return terms
    with open(path, encoding="utf-8") as f:
        lines = re.sub(r"<!--.*?-->", "", f.read(), flags=re.S).splitlines()
    header = None
    for ln in lines:
        s = ln.strip()
        if not s.startswith("|"):
            header = None
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if header is None:
            low = [c.lower() for c in cells]
            if "term" in low or "exact form" in low:
                header = low
            continue
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue
        col = header.index("exact form") if "exact form" in header else header.index("term")
        if col < len(cells):
            val = re.sub(r"[`*\"“”<>]", "", cells[col]).strip()
            if val and not val.startswith("<"):
                terms.append(val)
    return terms


def load_whitelist(paths, glossary):
    phrases = set()
    for p in paths or []:
        with open(p, encoding="utf-8") as f:
            for ln in f:
                ln = ln.strip()
                if ln and not ln.startswith("#"):
                    phrases.add(ln)
    phrases.update(load_glossary_terms(glossary))
    out = []
    for ph in phrases:
        toks = [w.lower().replace("’", "'") for w in words(ph)]
        if len(toks) >= 2:
            out.append(" ".join(toks))
    return sorted(set(out), key=lambda s: -len(s))


def read_items(path, args, rules):
    """Return list of dicts: text, speaker, block, id."""
    items = []
    kinds = set(k.strip() for k in (args.kinds or "").split(",") if k.strip())
    containers = set(c.strip() for c in (args.containers or "").split(",") if c.strip())
    if kinds and rules.get("containers"):
        containers |= {cid for cid, c in rules["containers"].items() if c.get("kind") in kinds}
    elif kinds and not rules:
        sys.stderr.write("warning: --kinds needs --rules; ignoring --kinds\n")
    if path.lower().endswith(".csv"):
        with open(path, encoding="utf-8", newline="") as f:
            body = f.read()
        while body.lstrip().startswith("#"):  # leading comment lines (examples); quoted multi-line cells stay intact
            nl = body.find("\n")
            body = "" if nl < 0 else body[nl + 1:]
        reader = csv.DictReader(io.StringIO(body))
        rows = list(reader)
        if "text" not in (reader.fieldnames or []):
            raise ValueError("%s: CSV needs a 'text' column" % path)
        if not rows:
            raise ValueError("%s: no lines yet (header only)" % path)

        def okey(r):
            try:
                return (float(r.get("order") or 0), r.get("id") or "")
            except ValueError:
                return (0.0, r.get("id") or "")

        for r in sorted(rows, key=okey):
            if (r.get("state") or "").strip() == "hidden" and not args.include_hidden:
                continue
            if containers and (r.get("container") or "").strip() not in containers:
                continue
            text = (r.get("text") or "").strip()
            if not text:
                continue
            items.append({
                "id": r.get("id", ""), "text": text,
                "speaker": (r.get("speaker") or "").strip() or "-",
                "container": (r.get("container") or "").strip() or "-",
                "screen": (r.get("screen") or "").strip() or "-",
                "block": (r.get("container") or "").strip() or "-",
            })
    else:
        block = "text"
        with open(path, encoding="utf-8") as f:
            for n, ln in enumerate(f, 1):
                s = ln.strip()
                if not s or s.startswith("#") and not s.startswith("## "):
                    continue
                if s.startswith("## "):
                    block = s[3:].strip() or "text"
                    continue
                speaker = "-"
                if args.speaker_prefix:
                    m = SPEAKER_RE.match(s)
                    if m:
                        speaker, s = m.group(1).strip(), m.group(2).strip()
                items.append({"id": "L%d" % n, "text": s, "speaker": speaker,
                              "container": block, "screen": block, "block": block})
    return items


# ---------------------------------------------------------------- metrics
def is_colon_reveal(text):
    t = re.sub(r"https?://\S+", "", text)
    t = re.sub(r"\d\s*:\s*\d", "", t)
    t = re.sub(r"\{[^}]*\}", "x", t)
    return ":" in t


def is_do_x_and_y(sentence):
    ws = words(sentence)
    if not ws:
        return False
    first = ws[0].lower()
    if first in ("please", "just", "now", "quick", "quickly"):
        first = ws[1].lower() if len(ws) > 1 else ""
    return first in IMPERATIVES and re.search(r",\s+and\b", sentence) is not None


def ngram_counts(items, wl, n_values=(3, 4)):
    counts = Counter()
    where = defaultdict(list)
    by_speaker = defaultdict(Counter)
    for it in items:
        toks = norm_tokens(it["text"], wl)
        seen_here = set()
        for n in n_values:
            for i in range(len(toks) - n + 1):
                g = toks[i:i + n]
                if any(t.startswith("__wl") for t in g):
                    continue
                if all(t in STOPWORDS for t in g):
                    continue
                key = " ".join(g)
                counts[key] += 1
                by_speaker[key][it["speaker"]] += 1
                if key not in seen_here:
                    where[key].append(it["id"])
                    seen_here.add(key)
    return counts, where, by_speaker


def dedupe_ngrams(rep):
    """Drop a 3-gram when a reported 4-gram containing it has the same count."""
    keep = {}
    four = {k: v for k, v in rep.items() if len(k.split()) == 4}
    for k, v in rep.items():
        if len(k.split()) == 3 and any(k in f and four[f] == v for f in four):
            continue
        keep[k] = v
    return keep


def speaker_profile(lines):
    sents = [s for t in lines for s in split_sentences(t)]
    lens = [len(words(s)) for s in sents] or [0]
    n = len(lines) or 1
    wc = sum(len(words(t)) for t in lines) or 1
    return {
        "lines": len(lines),
        "mean_words": round(sum(lens) / len(lens), 2),
        "question_share": round(sum(1 for t in lines if "?" in t) / n, 2),
        "exclaim_share": round(sum(1 for t in lines if "!" in t) / n, 2),
        "contractions_per_100w": round(100.0 * sum(len(CONTRACTION_RE.findall(t)) for t in lines) / wc, 2),
        "short_share": round(sum(1 for l in lens if l <= 4) / len(lens), 2),
    }


def alike(a, b):
    return (abs(a["mean_words"] - b["mean_words"]) <= 1.5
            and abs(a["question_share"] - b["question_share"]) <= 0.10
            and abs(a["exclaim_share"] - b["exclaim_share"]) <= 0.10
            and abs(a["contractions_per_100w"] - b["contractions_per_100w"]) <= 1.5
            and abs(a["short_share"] - b["short_share"]) <= 0.10)


def analyze(items, wl, short_words):
    lines = [it["text"] for it in items]
    n_lines = len(lines)
    sents_per_line = [split_sentences(t) for t in lines]
    all_sents = [s for ss in sents_per_line for s in ss]
    lens = [len(words(s)) for s in all_sents]
    total_words = sum(len(words(t)) for t in lines)
    ex = defaultdict(list)

    def add(key, it):
        if len(ex[key]) < 3:
            ex[key].append("%s: %s" % (it["id"], it["text"]))

    two_short = colon = doxy = quip = 0
    for it, ss in zip(items, sents_per_line):
        wl_ = [len(words(s)) for s in ss]
        if len(ss) == 2 and all(l <= short_words for l in wl_):
            two_short += 1
            add("two_short_lines", it)
        if is_colon_reveal(it["text"]):
            colon += 1
            add("colon_reveals", it)
        if any(is_do_x_and_y(s) for s in ss):
            doxy += 1
            add("do_x_and_y", it)
        if len(ss) >= 2 and wl_[-1] <= 4 and wl_[-2] >= 5:
            quip += 1
            add("quip_tails", it)

    mean = sum(lens) / len(lens) if lens else 0.0
    sd = math.sqrt(sum((l - mean) ** 2 for l in lens) / len(lens)) if lens else 0.0
    cv = sd / mean if mean else 0.0

    flat = windows = 0
    for i in range(0, max(0, len(lens) - 5)):
        w = lens[i:i + 6]
        windows += 1
        if not (min(w) <= 4 and max(w) >= 15):
            flat += 1

    dash_count = sum(t.count("—") + len(re.findall(r"\s–\s", t)) + len(re.findall(r"\s-\s", t))
                     + t.count("--") for t in lines)

    counts, where, by_speaker = ngram_counts(items, wl)
    rep = dedupe_ngrams({k: v for k, v in counts.items() if v >= 3})
    repeated = sorted(rep.items(), key=lambda kv: (-kv[1], kv[0]))

    speakers = sorted(set(it["speaker"] for it in items) - {"-"})
    shared = []
    if len(speakers) >= 2:
        for k, v in counts.items():
            spk = {s: c for s, c in by_speaker[k].items() if s != "-"}
            if len(spk) >= 2 and v >= 2:
                shared.append((k, v, sorted(spk)))
        shared_d = dedupe_ngrams({k: v for k, v, _ in shared})
        shared = sorted([s for s in shared if s[0] in shared_d], key=lambda s: (-s[1], s[0]))

    openers = Counter()
    for t in lines:
        ws = words(t)
        if ws:
            openers[ws[0].lower()] += 1
    flagged_openers = [(w, c) for w, c in openers.most_common()
                       if c >= 3 and n_lines and c / n_lines >= 0.08 and w not in PLAIN_OPENERS]

    profiles = {}
    by_spk_lines = defaultdict(list)
    for it in items:
        by_spk_lines[it["speaker"]].append(it["text"])
    for s in speakers:
        if len(by_spk_lines[s]) >= 3:
            profiles[s] = speaker_profile(by_spk_lines[s])
    alike_pairs = []
    names = sorted(profiles)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            if alike(profiles[names[i]], profiles[names[j]]):
                alike_pairs.append([names[i], names[j]])

    low_text = " " + " ".join(lines).lower() + " "
    lex = Counter()
    for m in LEXICAL_MARKERS:
        c = len(re.findall(r"(?<![a-z])" + re.escape(m) + r"(?![a-z])", low_text))
        if c:
            lex[m] = c

    def share(x):
        return round(x / n_lines, 3) if n_lines else 0.0

    metrics = {
        "two_short_lines": share(two_short),
        "colon_reveals": share(colon),
        "do_x_and_y": share(doxy),
        "quip_tails": share(quip),
        "sentence_cv": round(cv, 3),
        "flat_windows": round(flat / windows, 3) if windows else 0.0,
        "dashes_per_1k": round(1000.0 * dash_count / total_words, 2) if total_words else 0.0,
        "repeated_ngrams": len(repeated),
        "flagged_openers": len(flagged_openers),
        "shared_catchphrases": len(shared),
        "alike_voice_pairs": len(alike_pairs),
        "lexical_markers": sum(lex.values()),
    }
    info = {
        "lines": n_lines, "sentences": len(all_sents), "words": total_words,
        "mean_sentence_words": round(mean, 2),
        "sentences_le4": sum(1 for l in lens if l <= 4),
        "sentences_ge15": sum(1 for l in lens if l >= 15),
        "sentences_ge20": sum(1 for l in lens if l >= 20),
        "counts": {"two_short_lines": two_short, "colon_reveals": colon,
                   "do_x_and_y": doxy, "quip_tails": quip, "dashes": dash_count},
    }
    for k, v in repeated[:3]:
        ex["repeated_ngrams"].append("\"%s\" x%d in %s" % (k, v, ", ".join(where[k][:5])))
    for w, c in flagged_openers[:3]:
        ex["flagged_openers"].append("\"%s\" opens %d of %d lines" % (w, c, n_lines))
    for k, v, spk in shared[:3]:
        ex["shared_catchphrases"].append("\"%s\" x%d by %s" % (k, v, ", ".join(spk)))
    for a, b in alike_pairs[:3]:
        ex["alike_voice_pairs"].append("%s ~ %s" % (a, b))
    for k, v in lex.most_common(3):
        ex["lexical_markers"].append("\"%s\" x%d" % (k, v))
    if windows and flat:
        ex["flat_windows"].append("%d of %d windows of 6 sentences lack a short (<=4) or a long (>=15) sentence; "
                                  "sentences <=4: %d, >=15: %d" % (flat, windows, sum(1 for l in lens if l <= 4),
                                                                   sum(1 for l in lens if l >= 15)))
    if metrics["sentence_cv"] < TARGETS["sentence_cv"][1] and lens:
        ex["sentence_cv"].append("mean %.1f words, %d of %d sentences are 5-14 words"
                                 % (mean, sum(1 for l in lens if 5 <= l <= 14), len(lens)))
    return {
        "metrics": metrics, "info": info, "examples": dict(ex),
        "repeated_ngrams": [[k, v, where[k][:8]] for k, v in repeated[:25]],
        "openers": openers.most_common(8),
        "flagged_openers": flagged_openers,
        "shared_catchphrases": [[k, v, s] for k, v, s in shared[:15]],
        "speaker_profiles": profiles,
        "alike_voice_pairs": alike_pairs,
        "lexical_markers": dict(lex),
    }


def misses(metrics):
    out = []
    for k, (kind, tgt, label) in TARGETS.items():
        v = metrics.get(k, 0)
        if kind == "max" and v > tgt:
            ratio = (v / tgt) if tgt else (1.0 + v)
            out.append((ratio, k, v, tgt, label))
        elif kind == "min" and v < tgt:
            out.append((tgt / v if v else 99.0, k, v, tgt, label))
    out.sort(key=lambda x: -x[0])
    return out


# ---------------------------------------------------------------- report
def fmt_val(k, v):
    if k in ("two_short_lines", "colon_reveals", "do_x_and_y", "quip_tails", "flat_windows"):
        return "%.0f%%" % (100 * v)
    return str(v)


def fmt_tgt(k):
    kind, tgt, _ = TARGETS[k]
    sign = "<=" if kind == "max" else ">="
    return "%s %s" % (sign, fmt_val(k, tgt))


def group_items(items, how):
    if how == "none":
        return {"all": items}
    g = defaultdict(list)
    for it in items:
        g[it.get(how, "-")].append(it)
    return dict(g)


def scan_report(path, args, rules, wl):
    items = read_items(path, args, rules)
    if not items:
        raise ValueError("%s: no lines to analyze (check --kinds/--containers/state)" % path)
    groups = group_items(items, args.group_by)
    res = {"source": path, "all": analyze(items, wl, args.short_words), "groups": {}}
    if len(groups) > 1:
        for name in sorted(groups):
            if len(groups[name]) >= args.min_lines:
                res["groups"][name] = analyze(groups[name], wl, args.short_words)
    return res


def print_scan(res):
    a = res["all"]
    m = misses(a["metrics"])
    verdict = "FLAGS: %d of %d structural targets missed" % (len(m), len(TARGETS)) if m else "NO FLAGS"
    print("# Structural AI-tell scan — %s" % res["source"])
    print()
    print("Verdict: %s (%d lines, %d sentences, %d words). Structure is a pointer for a read in play "
          "order, not a verdict on its own." % (verdict, a["info"]["lines"], a["info"]["sentences"], a["info"]["words"]))
    print()
    if m:
        print("## Top patterns to fix first")
        for i, (_, k, v, tgt, label) in enumerate(m[:3], 1):
            print("%d. **%s** — %s: %s (target %s)" % (i, k, label, fmt_val(k, v), fmt_tgt(k)))
            for e in a["examples"].get(k, [])[:3]:
                print("   - %s" % e)
        print()
    print("## Metrics (all lines)")
    print()
    print("| Metric | Value | Target | Status |")
    print("|---|---|---|---|")
    for k in TARGETS:
        v = a["metrics"][k]
        bad = any(x[1] == k for x in m)
        print("| %s | %s | %s | %s |" % (k, fmt_val(k, v), fmt_tgt(k), "MISS" if bad else "ok"))
    inf = a["info"]
    print()
    print("Sentences <=4 words: %d · >=15 words: %d · >=20 words: %d · mean %.1f words"
          % (inf["sentences_le4"], inf["sentences_ge15"], inf["sentences_ge20"], inf["mean_sentence_words"]))
    if a["repeated_ngrams"]:
        print()
        print("## Repeated phrases (3+ times, whitelist excluded)")
        for k, v, ids in a["repeated_ngrams"][:12]:
            print("- \"%s\" x%d — %s" % (k, v, ", ".join(ids)))
    if a["shared_catchphrases"]:
        print()
        print("## Phrases shared by several speakers")
        for k, v, s in a["shared_catchphrases"][:10]:
            print("- \"%s\" x%d — %s" % (k, v, ", ".join(s)))
    if a["speaker_profiles"]:
        print()
        print("## Speaker profiles (3+ lines)")
        print()
        print("| Speaker | Lines | Words/sentence | Questions | Exclamations | Contractions/100w | Short sentences |")
        print("|---|---|---|---|---|---|---|")
        for s, p in sorted(a["speaker_profiles"].items()):
            print("| %s | %d | %.1f | %.0f%% | %.0f%% | %.1f | %.0f%% |" % (
                s, p["lines"], p["mean_words"], 100 * p["question_share"], 100 * p["exclaim_share"],
                p["contractions_per_100w"], 100 * p["short_share"]))
        if a["alike_voice_pairs"]:
            print()
            print("Measured alike (read side by side): " + "; ".join("%s ~ %s" % tuple(p) for p in a["alike_voice_pairs"]))
    if res["groups"]:
        print()
        print("## Per group")
        print()
        keys = ["two_short_lines", "colon_reveals", "do_x_and_y", "quip_tails", "sentence_cv", "dashes_per_1k", "repeated_ngrams"]
        print("| Group | Lines | " + " | ".join(keys) + " |")
        print("|---|---|" + "---|" * len(keys))
        for g, r in res["groups"].items():
            print("| %s | %d | %s |" % (g, r["info"]["lines"], " | ".join(fmt_val(k, r["metrics"][k]) for k in keys)))
    print()
    print("Lexical markers (floor only): %d%s" % (
        a["metrics"]["lexical_markers"],
        (" — " + ", ".join("%s x%d" % kv for kv in a["lexical_markers"].items())) if a["lexical_markers"] else ""))
    print()
    print("Checked: structure counts on the lines above. Not checked: meaning, voice by ear, whether lines answer "
          "each other, play order logic, container fit (strings_check.py), the user's own detector.")


def print_compare(old, new):
    a, b = old["all"], new["all"]
    print("# Before / after — structural counts")
    print()
    print("Before: %s (%d lines) · After: %s (%d lines)" % (old["source"], a["info"]["lines"], new["source"], b["info"]["lines"]))
    print()
    print("| Metric | Before | After | Target | Moved |")
    print("|---|---|---|---|---|")
    for k in TARGETS:
        va, vb = a["metrics"][k], b["metrics"][k]
        kind = TARGETS[k][0]
        if va == vb:
            mv = "="
        else:
            better = vb < va if kind == "max" else vb > va
            mv = "better" if better else "worse"
        print("| %s | %s | %s | %s | %s |" % (k, fmt_val(k, va), fmt_val(k, vb), fmt_tgt(k), mv))
    for lbl, key in (("Sentences <=4 words", "sentences_le4"), ("Sentences >=15 words", "sentences_ge15"),
                     ("Sentences >=20 words", "sentences_ge20")):
        print("| %s | %d | %d | - | %s |" % (lbl, a["info"][key], b["info"][key],
                                            "=" if a["info"][key] == b["info"][key] else "changed"))
    m = misses(b["metrics"])
    print()
    print("Still missing after the rewrite: " + (", ".join(x[1] for x in m) if m else "none"))
    print("Say which metric the rewrite targeted and which ones did not move; spread (sentence_cv) often barely moves.")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--rules", help="design/script/text-rules.json (for --kinds)")
    common.add_argument("--kinds", help="container kinds to keep, e.g. dialogue,narration")
    common.add_argument("--containers", help="container ids to keep, comma list")
    common.add_argument("--glossary", help="docs/GLOSSARY.md: multi-word terms are whitelisted")
    common.add_argument("--whitelist", action="append", help="file with intentional phrases, one per line")
    common.add_argument("--group-by", default=None, choices=["container", "screen", "speaker", "block", "none"])
    common.add_argument("--short-words", type=int, default=8, help="max words in a 'short' sentence (default 8)")
    common.add_argument("--min-lines", type=int, default=5, help="min lines for a per-group row (default 5)")
    common.add_argument("--speaker-prefix", action="store_true", help="txt input: split 'Speaker: line'")
    common.add_argument("--include-hidden", action="store_true", help="CSV: include state=hidden rows")
    common.add_argument("--json", help="also write the full result as JSON to this path")
    common.add_argument("--fail-on-flags", action="store_true", help="exit 1 if any target is missed")
    s1 = sub.add_parser("scan", parents=[common], help="scan one file")
    s1.add_argument("input")
    s2 = sub.add_parser("compare", parents=[common], help="before/after table for two files")
    s2.add_argument("old")
    s2.add_argument("new")
    p.add_argument("--root", default=".",
        help="project root; relative paths resolve from it (default: current directory)")
    args = p.parse_args(argv)
    try:
        os.chdir(args.root)
    except OSError as exc:
        print(f"error: --root {args.root}: {exc}", file=sys.stderr)
        return 2

    if not args.cmd:
        p.print_help()
        return 2
    if args.group_by is None:
        args.group_by = "block"
    try:
        rules = load_rules(args.rules)
        wl = load_whitelist(args.whitelist, args.glossary)
        if args.cmd == "scan":
            res = scan_report(args.input, args, rules, wl)
            print_scan(res)
            out = res
            missed = misses(res["all"]["metrics"])
        else:
            old = scan_report(args.old, args, rules, wl)
            new = scan_report(args.new, args, rules, wl)
            print_compare(old, new)
            out = {"before": old, "after": new}
            missed = misses(new["all"]["metrics"])
    except (OSError, ValueError, json.JSONDecodeError) as e:
        sys.stderr.write("error: %s\n" % e)
        return 2
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2, sort_keys=True)
    return 1 if (args.fail_on_flags and missed) else 0


if __name__ == "__main__":
    sys.exit(main())
