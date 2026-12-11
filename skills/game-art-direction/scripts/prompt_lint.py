#!/usr/bin/env python3
"""
prompt_lint.py - the one prompt linter: check an image, video, 3D or audio
prompt against its model family's guide and the art-direction rules before any
spend.

Purpose
  Catches the prompt mistakes that cost paid runs in the source project:
  prompts far too long (1,000+ words buried the style) or too short, "NOT:"
  lists that pulled the unwanted thing in, no aspect ratio where the model
  needs it in the text, references without a stated role, bare hex codes,
  misfiring trigger words, firearm words that trip content filters, requests
  for things code must draw (text, logos, UI, effects), sentences with nothing
  drawable in them, characters without empty hands (a warning: animals,
  vehicles and robots have none), edits without a keep clause, untouched template notes (<...>), prompts not written in English,
  and prompt files without Rules / Taste / Consistency sections.
  The length and aspect rules per family are the ones written in
  game-asset-generation/references/prompting/<family>.md; keep both in step.

Usage
  prompt_lint.py PROMPT_FILE [PROMPT_FILE ...] [--family F] [--kind K]
                 [--root DIR] [--bible FILE] [--taste FILE] [--no-auto]
                 [--ban WORD ...] [--ban-file FILE] [--allow-text TEXT ...]
                 [--strict] [--json]
  prompt_lint.py --examples GUIDE.md [GUIDE.md ...] [--strict] [--json]
  prompt_lint.py --list-families

  --family   model family (default: the file's "<!-- lint: family=... -->"
             comment written by canon.py build, else generic). Run
             --list-families for names, aliases and length bands.
  --kind     generate (default) | edit | sheet | variant | stand | expressions
             | portrait | with-item | action | item. Image families only.
             sheet/variant = reference-free character sheets, item = an object,
             tower or icon sheet (both allow long prompts if every sentence is
             visual); edit/action = one change to an approved image.
             pixel family: subject only - consistency comes from
             reference_images / input_image in ## Parameters, so keep-clause,
             redesign and era-line do not apply.
  --root     project root; relative paths resolve from it (default ".").
             Without --no-auto, <root>/design/art-bible.md and
             <root>/docs/TASTE.md are read when present.
  --bible / --taste   read ```lint blocks ("word | reason -> replacement")
             and the era canon block (warns when the era line is missing;
             edits and action frames of an approved image are exempt).
  --ban / --ban-file  extra banned words (one per line in the file).
  --allow-text  exact in-image text in another language or script (a sign,
             a title) that the prompt quotes on purpose; repeatable. Without
             it, non-Latin letters anywhere outside {{...}} raise the
             'language' warning. Prompts go to the model in English (the
             English-word check skips quoted strings).
  --examples lint every fenced block whose info string starts with
             "example" in the given guides, e.g.
             ```example family=flux kind=generate
  --strict   warnings count as errors.

  The prompt text is the ```prompt fence if present, else the "## Prompt"
  section, else the whole file.

  Checks that block a run (errors) include: length outside the family's hard
  band, a negative list where the family has no negative field, a missing
  aspect ratio where the family needs it in the text, firearm words, an edit
  without a keep clause (image families, not pixel), a banned taste word, an unresolved {{...}} and an
  untouched template note such as <Written from the approved image> (code
  'placeholder'). Warnings include 'language' (prompts are written in English)
  and 'empty-hands' (a character sheet without 'both hands empty').

Outputs  report on stdout (or JSON with --json).
Deps     Python 3.9+, standard library only.
Exit     0 no errors; 1 errors (or warnings with --strict); 2 usage/file error.
"""
import argparse
import json
import os
import re
import sys
import unicodedata

# Length bands in words: (error_below, ok_low, ok_high, error_above).
# Outside ok but inside the error limits -> warning.
IMG_KINDS = ["generate", "edit", "sheet", "variant", "stand", "expressions",
             "portrait", "with-item", "action", "item"]
KIND_ALIASES = {"generation": "generate", "gen": "generate"}
LONG_KINDS = {"sheet", "variant", "item"}
SHORT_KINDS = {"edit", "action"}

FAMILIES = {
    # bands: kind group -> (err_lo, ok_lo, ok_hi, err_hi)
    "generic": dict(group="image", aspect="text", negatives="error", lead=True,
                    bands={"normal": (150, 150, 450, 450), "long": (150, 150, 1000, 1000), "short": (30, 30, 150, 150),
                           "chain": (80, 150, 450, 450)},
                    doc="Nano Banana rules; use when the model has no guide yet"),
    "nano-banana": dict(group="image", aspect="text", negatives="error", lead=True,
                        bands={"normal": (150, 150, 450, 450), "long": (150, 150, 1000, 1000), "short": (30, 30, 150, 150),
                               "chain": (80, 150, 450, 450)},
                        doc="Gemini image models (Nano Banana Pro, 2.x, 3)"),
    "gpt-image": dict(group="image", aspect="text", negatives="constraints", lead=True,
                      bands={"normal": (100, 150, 450, 600), "long": (150, 150, 1000, 1000), "short": (20, 30, 150, 200),
                             "chain": (80, 150, 450, 600)},
                      doc="GPT Image 2.x; prohibitions go into one short Constraints: line"),
    "seedream": dict(group="image", aspect="text", negatives="error", lead=False,
                     bands={"normal": (30, 40, 300, 600), "long": (30, 40, 600, 600), "short": (8, 10, 150, 150)},
                     doc="Seedream 4.x/5.x; format first, concise sentences"),
    "flux": dict(group="image", aspect="param", negatives="error", lead=False,
                 bands={"normal": (10, 30, 80, 200), "long": (10, 30, 120, 200), "short": (5, 10, 80, 120)},
                 doc="FLUX.2 / Kontext; subject first, 30-80 words"),
    "pixel": dict(group="pixel", aspect="param", negatives="error", lead=False,
                  bands={"normal": (2, 3, 40, 80), "long": (2, 3, 60, 80), "short": (2, 3, 40, 80)},
                  doc="Retro Diffusion and other pixel-native models; subject only"),
    "sdxl": dict(group="image", aspect="param", negatives="field", lead=False,
                 bands={"normal": (5, 10, 60, 120), "long": (5, 10, 75, 120), "short": (3, 5, 60, 120)},
                 doc="local SD / SDXL checkpoints (ComfyUI); negatives go in the negative node"),
    "video": dict(group="video", aspect="none", negatives="warn", lead=False,
                  bands={"normal": (20, 40, 120, 200)},
                  doc="image-to-video (Kling, Seedance and similar); camera first"),
    "3d": dict(group="3d", aspect="none", negatives="warn", lead=False, max_chars=800,
               bands={"normal": (3, 5, 80, 150)},
               doc="text-to-3D or texture prompts (Meshy, Tripo, Rodin); <= 800 characters"),
    "elevenlabs-sfx": dict(group="audio", aspect="none", negatives="warn", lead=False, max_chars=450,
                           bands={"normal": (3, 5, 50, 80)},
                           doc="ElevenLabs sound effects; <= 450 characters"),
    "elevenlabs-music": dict(group="music", aspect="none", negatives="warn", lead=False,
                             bands={"normal": (10, 20, 120, 250)},
                             doc="ElevenLabs music; genre, instruments, BPM, key, structure, instrumental"),
    "stable-audio": dict(group="music", aspect="none", negatives="warn", lead=False,
                         bands={"normal": (3, 8, 80, 150)},
                         doc="Stable Audio; genre, instruments, mood, details, BPM"),
}
FAMILY_ALIASES = {"gemini": "nano-banana", "nano_banana": "nano-banana", "nano-banana-pro": "nano-banana",
                  "nano_banana_pro": "nano-banana", "nano_banana_2": "nano-banana", "nano_banana_flash": "nano-banana",
                  "gpt": "gpt-image", "openai": "gpt-image", "gpt_image_2": "gpt-image", "gpt_image_2_5": "gpt-image",
                  "kling": "video", "seedance": "video", "retro-diffusion": "pixel", "rd": "pixel",
                  "comfyui": "sdxl", "sd": "sdxl", "meshy": "3d", "tripo": "3d", "rodin": "3d",
                  "sfx": "elevenlabs-sfx", "music": "elevenlabs-music", "elevenlabs": "elevenlabs-sfx"}

LEAD_VERBS = {"create", "generate", "draw", "paint", "render", "illustrate", "design", "make",
              "edit", "change", "remove", "replace", "add", "keep", "turn", "use", "using", "show",
              "compose", "depict", "produce", "redraw", "recolor", "place"}
FIREARM = ["gun", "guns", "rifle", "pistol", "pistol grip", "trigger", "muzzle", "foregrip",
           "ammo", "ammunition", "blaster", "bullet", "bullets", "sniper", "shotgun", "firearm"]
HELD_WEAPON = ["sword", "blade", "knife", "dagger", "weapon", "weapons", "barrel", "stock"]
FILTER_TRIGGERS = ["strip", "stripe down", "see-through", "naked", "nude", "blood", "bloody", "gore"]
BODY_ADJ = ["slimmer", "taller", "shorter", "long legs", "chibi", "skinny"]
STYLE_NAMES = ["anime", "manga", "pixar", "disney", "ghibli"]
CODE_DRAWN = ["logo", "logos", "text", "lettering", "words", "title text", "caption",
              "watermark", "signature", "label", "labels", "health bar", "ui", "ui button",
              "number", "numbers", "score", "muzzle flash", "explosion",
              "range circle", "arrow", "arrows", "cast shadow", "drop shadow"]
POSITIVE_EXCLUSION = ["stays blank", "stay blank", "added later", "the game adds", "game engine",
                      "free of letters", "text-free", "no floor", "nothing else in the frame"]
NON_VISUAL = ["in order to", "so that the player", "the player will", "will be added",
              "later in the game", "lore", "backstory", "because", "this is for",
              "the purpose", "gameplay", "mechanic", "we want", "should feel like a game"]
PIXEL_STYLE_WORDS = ["pixel art", "pixelated", "8-bit", "16-bit", "sprite", "retro style"]
CHARACTER_KINDS = {"sheet", "variant", "stand", "expressions"}
CHAIN_KINDS = {"stand", "expressions", "portrait", "with-item", "action"}

NEG_LINE_RE = re.compile(r"^\s*(NOT|NO|Negative( prompt)?|Avoid|Exclude|Do not include|Don't)\s*[:\-]", re.I | re.M)
NO_X_RE = re.compile(r"\bno\s+[a-z]+", re.I)
ASPECT_RE = re.compile(r"\b\d{1,2}\s*:\s*\d{1,2}\b")
IMAGE_REF_RE = re.compile(r"\bImage\s+(\d+)\b", re.I)
IMAGE_ROLE_RE = re.compile(r"\b(?:Edit\s+|Using\s+|From\s+)?Image\s+(\d+)(\s*[:=,(]|\s+(is|shows|provides|gives|sets|was)\b)", re.I)
HEX_RE = re.compile(r"#[0-9A-Fa-f]{6}\b")
HEX_OK_RE = re.compile(r"(?:[A-Za-z][A-Za-z\- ]{2,40}\(\s*#[0-9A-Fa-f]{6}\s*\)|\bcolou?r\s+#[0-9A-Fa-f]{6})", re.I)
KEEP_RE = re.compile(r"(keep|keeping)\b[^.]{0,220}?\b(exactly the same|unchanged|exactly as)|everything else (stays|remains|unchanged|exactly)", re.I)
LINT_BLOCK_RE = re.compile(r"^```lint\s*\n(.*?)\n```\s*$", re.M | re.S)
ERA_RE = re.compile(r"^```canon\s+(?:id=)?era\s*\n(.*?)\n```\s*$", re.M | re.S)
LINT_COMMENT_RE = re.compile(r"<!--\s*lint:\s*family=([\w.-]+)\s+kind=([\w.-]+)\s*-->")
EXAMPLE_RE = re.compile(r"^```example([^\n]*)\n(.*?)\n```\s*$", re.M | re.S)
SENT_SPLIT_RE = re.compile(r"(?<=[.!?])\s+|\n+")
BRACKET_RE = re.compile(r"\[[^\]\n]{2,}\]")
ANGLE_NOTE_RE = re.compile(r"<[^<>\n]{2,}>")  # template note left in, e.g. <Written from the anchor image>
COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
QUOTED_RE = re.compile(r"\"[^\"\n]*\"|\u201c[^\u201d\n]*\u201d|\u00ab[^\u00bb\n]*\u00bb")
COMMON_EN = set("""a an the and or of in on at to for with from by as into onto over under above below
behind between beside near each every both all one two three four only same its his her their this that
these those is are be it no not but than then while like who which where very about along across around
through against without small large soft warm cool dark light flat plain""".split())


def non_latin_letters(text):
    out = []
    for ch in text:
        if ch.isalpha() and ch not in out and not unicodedata.name(ch, "").startswith("LATIN"):
            out.append(ch)
    return out


def language_findings(prompt, allow_text):
    """WARN when the prompt has non-Latin letters or reads as not English."""
    text = COMMENT_RE.sub(" ", prompt)
    text = re.sub(r"\{\{[^{}]*\}\}", " ", text)
    for t in allow_text or []:
        if t:
            text = text.replace(t, " ")
    found = []
    letters = non_latin_letters(text)
    if letters:
        found.append("non-Latin letters (%s); write the prompt in English - quote in-image text exactly and pass "
                     "--allow-text \"<that text>\"" % " ".join(letters[:8]))
    words = re.findall(r"[^\W\d_]+", QUOTED_RE.sub(" ", text).lower())
    if not letters and len(words) >= 12:
        share = sum(1 for w in words if w in COMMON_EN) / len(words)
        if share < 0.08:
            found.append("only %d%% common English words; the prompt may not be in English - models follow English "
                         "prompts best (quoted in-image text is exempt)" % round(share * 100))
    return found


class UsageError(Exception):
    pass


def read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError as exc:
        raise UsageError("cannot read %s: %s" % (path, exc.strerror))


def section(text, name):
    m = re.search(r"^##\s+%s\s*$" % re.escape(name), text, re.M | re.I)
    if not m:
        return None
    rest = text[m.end():]
    nxt = re.search(r"^##\s+", rest, re.M)
    return rest[: nxt.start()] if nxt else rest


def prompt_of(text):
    m = re.search(r"^\s*```prompt[^\n]*\n(.*?)\n\s*```\s*$", text, re.S | re.M)
    if m:
        return m.group(1), True
    s = section(text, "Prompt")
    return (s, True) if s is not None else (text, False)


def has_heading(text, name):
    return re.search(r"^#{2,3}\s+%s\b" % re.escape(name), text, re.M | re.I) is not None


def hits(text, words):
    low = text.lower()
    return [w for w in words if re.search(r"(?<![a-z])%s(?![a-z])" % re.escape(w.lower()), low)]


def lint_words(sources):
    entries = []
    for src in sources:
        for m in LINT_BLOCK_RE.finditer(src):
            for line in m.group(1).splitlines():
                line = line.strip()
                if line and not line.startswith("#"):
                    word, _, rest = line.partition("|")
                    if word.strip():
                        entries.append((word.strip(), rest.strip()))
    return entries


def resolve_family(name):
    name = (name or "generic").lower()
    name = FAMILY_ALIASES.get(name, name)
    if name not in FAMILIES:
        raise UsageError("unknown family '%s'; run --list-families" % name)
    return name


def resolve_kind(name):
    name = KIND_ALIASES.get((name or "generate").lower(), (name or "generate").lower())
    if name not in IMG_KINDS:
        raise UsageError("unknown kind '%s'; one of: %s" % (name, ", ".join(IMG_KINDS)))
    return name


def band_for(fam, kind):
    bands = FAMILIES[fam]["bands"]
    if "long" in bands and kind in LONG_KINDS:
        return bands["long"]
    if "short" in bands and kind in SHORT_KINDS:
        return bands["short"]
    if "chain" in bands and kind in CHAIN_KINDS:
        return bands["chain"]  # frames from an approved sheet lean on Image 1: shorter is fine
    return bands["normal"]


def lint_text(prompt, fam, kind, full=None, ctx=None, example=False):
    """Return a list of findings for one prompt text."""
    ctx = ctx or {}
    spec = FAMILIES[fam]
    group = spec["group"]
    is_image = group in ("image", "pixel")
    prompt = prompt.strip()
    flat = re.sub(r"\s+", " ", prompt)
    findings = []

    def add(level, code, msg):
        findings.append({"level": level, "code": code, "message": msg})

    words = len(flat.split())
    e_lo, lo, hi, e_hi = band_for(fam, kind)
    where = "%s %s" % (fam, kind) if group in ("image", "pixel") else fam
    if words < e_lo or words > e_hi:
        add("error", "length", "%d words; %s prompts must stay within %d-%d words (aim for %d-%d)%s" % (
            words, where, e_lo, e_hi, lo, hi,
            " - cut every sentence with nothing drawable or audible" if words > e_hi else " - too short to carry the look"))
    elif words < lo or words > hi:
        add("warn", "length", "%d words; the %s guide aims for %d-%d" % (words, where, lo, hi))
    if spec.get("max_chars") and len(flat) > spec["max_chars"]:
        add("error", "chars", "%d characters; %s accepts at most %d" % (len(flat), fam, spec["max_chars"]))

    if spec["lead"]:
        first = re.sub(r"^[^A-Za-z]+", "", flat).split(" ")[0].lower().rstrip(":,") if flat else ""
        if first not in LEAD_VERBS:
            add("warn", "lead-verb", "starts with '%s'; start with a strong verb, the object and the purpose "
                "('Create a 4:3 character turnaround sheet of ...')" % first)

    neg = NEG_LINE_RE.search(prompt)
    if neg:
        mode = spec["negatives"]
        if mode in ("error", "field"):
            add("error", "negative-list", "a '%s' line; %s - write the wanted state instead ('both hands empty', "
                "'a plain flat light-gray background, nothing else in the frame')" % (
                    neg.group(1), "put negatives in the negative-prompt node" if mode == "field"
                    else "this family has no negative field and reads the list as content"))
        elif mode == "constraints":
            add("warn", "negative-list", "prohibitions belong in one short 'Constraints:' line")
        else:
            add("warn", "negative-list", "'%s' line; prefer positive wording" % neg.group(1))
    if spec["negatives"] == "error" and len(NO_X_RE.findall(prompt)) >= 3:
        add("warn", "no-x", "%d 'no X' phrases; rewrite most as positive properties" % len(NO_X_RE.findall(prompt)))

    if spec["aspect"] == "text" and kind not in SHORT_KINDS and not ASPECT_RE.search(prompt):
        add("error", "aspect", "no aspect ratio in the prompt text; name it ('a 4:3 sheet') and set it as a "
            "parameter - the default is often 1:1")
    if spec["aspect"] == "param" and full is not None:
        params = section(full, "Parameters") or ""
        if not re.search(r"(\d{2,4}\s*[x×]\s*\d{2,4}|\b\d{1,2}\s*:\s*\d{1,2}\b|width|height)", params, re.I):
            add("warn", "aspect-param", "%s takes width/height as parameters: write them under ## Parameters" % fam)

    if group == "image" and kind in SHORT_KINDS and not KEEP_RE.search(prompt):
        add("error", "keep-clause", "edit without a keep clause ('keep everything else exactly the same'); one change per edit")

    if is_image or group == "video":
        refs = set(IMAGE_REF_RE.findall(prompt))
        roles = set(m[0] for m in IMAGE_ROLE_RE.findall(prompt))
        for n in sorted(refs - roles, key=int):
            add("warn", "ref-role", "Image %s is mentioned but never given a role ('Image %s is ..., use it only for ...')" % (n, n))
        if full is not None:
            ref_sec = section(full, "References") or ""
            listed = len(re.findall(r"^\s*[-*|]?\s*Image\s+\d+", ref_sec, re.M | re.I))
            if listed and refs and listed != len(refs):
                add("warn", "ref-count", "%d references listed under ## References, %d mentioned in the prompt" % (listed, len(refs)))

    if is_image:
        ok_hex = set(re.findall(r"#[0-9A-Fa-f]{6}", " ".join(HEX_OK_RE.findall(prompt))))
        loose = sorted(set(h for h in HEX_RE.findall(prompt) if h not in ok_hex))
        if loose:
            add("warn", "bare-hex", "hex without a color name: %s; write 'a harbor-teal (#2F7F86) rain coat'" % ", ".join(loose))
        fire = hits(prompt, FIREARM)
        if fire:
            add("error", "firearm-words", "real-weapon words %s trip content filters and pull real-gun looks; "
                "describe parts by shape ('a handle angled down like a power drill's')" % fire)
        held = hits(prompt, HELD_WEAPON)
        if held:
            lvl = "error" if kind in CHARACTER_KINDS else "warn"
            add(lvl, "weapon-words", "%s: %s" % (held, "never name a held item in a character prompt; items get their own sheet"
                                                 if lvl == "error" else "describe the part by shape and function"))
        trig = hits(prompt, FILTER_TRIGGERS)
        if trig:
            add("warn", "filter-words", "possible content-filter triggers: %s ('piping', 'translucent', 'band')" % trig)
        body = hits(prompt, BODY_ADJ)
        if body:
            add("warn", "body-adjective", "%s: adjectives change bodies by a few percent; give heads-tall numbers" % body)
        styles = hits(prompt, STYLE_NAMES)
        if styles:
            add("warn", "style-name", "%s: naming a style or studio pulls it in, even in an exclusion; describe the qualities" % styles)
        if kind in CHARACTER_KINDS and not re.search(r"(both hands (are )?empty|empty hands|hands (are )?empty)", flat, re.I):
            add("warn", "empty-hands", "no 'both hands empty' clause; characters with hands are designed empty-handed "
                "(for an animal, vehicle or robot without hands, justify the warning in Rules check)")
        if kind in CHAIN_KINDS and group != "pixel" and not re.search(r"do not redesign", flat, re.I):
            add("warn", "redesign", "chain prompt without 'Do not redesign the character.'")
        if kind == "item" and not re.search(r"no (person|people|hand)|people-free", flat, re.I):
            add("warn", "people-free", "item sheet without 'No person, hand or character appears in the image.'")
        for s in SENT_SPLIT_RE.split(prompt):
            s2 = s.strip()
            if not s2:
                continue
            low = s2.lower()
            if any(p in low for p in POSITIVE_EXCLUSION) or (spec["negatives"] == "constraints" and low.startswith("constraints:")):
                continue
            code = hits(s2, CODE_DRAWN)
            if code:
                add("warn", "code-drawn", "mentions %s - never ask the model to draw text, logos, UI or effects; "
                    "phrase it as a positive exclusion ('every surface where a letter could appear stays blank')" % code)
            nv = hits(s2, NON_VISUAL)
            if nv:
                add("warn", "non-visual", "sentence may name nothing drawable (%s): '%s'" % (
                    ", ".join(nv), s2 if len(s2) < 90 else s2[:87] + "..."))
    if group == "pixel":
        pw = hits(prompt, PIXEL_STYLE_WORDS)
        if pw:
            add("warn", "pixel-style-words", "%s: the style id carries the pixel look; describe the subject only" % pw)
    if group == "video" and not re.search(r"\bcamera\b|\bfixed shot\b|\blocked off\b", flat, re.I):
        add("warn", "camera", "no camera statement; start with it ('Static camera, locked off, no zoom, no pan.')")
    if fam == "elevenlabs-music":
        if not re.search(r"\b\d{2,3}\s*BPM\b", flat, re.I):
            add("warn", "bpm", "no tempo; give BPM (the model holds a stated BPM)")
        if not re.search(r"instrumental", flat, re.I):
            add("warn", "instrumental", "no 'instrumental'; music has lyrics by default unless the plan wants vocals")
    if fam == "stable-audio" and not re.search(r"TrackType:\s*SFX", flat, re.I) and not re.search(r"\bBPM\b", flat, re.I):
        add("warn", "bpm", "music prompt without BPM")

    if "{{" in prompt:
        add("error", "placeholder", "unresolved {{placeholder}}; build the file with canon.py")
    note = ANGLE_NOTE_RE.search(COMMENT_RE.sub(" ", prompt))
    if note:
        add("error", "placeholder", "template note %s left in the prompt; write the real canon text in the art bible "
            "or the design file first, then rebuild" % (note.group(0) if len(note.group(0)) < 60 else note.group(0)[:57] + "...>"))
    for msg in language_findings(prompt, ctx.get("allow_text")):
        add("warn", "language", msg)
    if not example and group != "video" and BRACKET_RE.search(prompt):
        add("warn", "bracket", "bracketed text %s: an unfilled [slot] or a note inside the prompt" % BRACKET_RE.search(prompt).group(0))

    for word, why in ctx.get("bans", []):
        if hits(prompt, [word]):
            add("error", "taste-word", "'%s' is banned by the art bible or the taste ledger: %s" % (word, why or "see docs/TASTE.md"))
    era = ctx.get("era")
    if era and group == "image" and kind not in SHORT_KINDS and era not in flat:
        add("warn", "era-line", "the canon era line is not verbatim in the prompt (insert it with canon.py build)")
    if ctx.get("era_placeholder") and is_image:
        add("warn", "era-placeholder", "the art bible's era block is still the template placeholder; write it before "
            "any paid run")
    if full is not None and not example:
        for name in ("Rules check", "Taste check", "Consistency"):
            if not has_heading(full, name):
                add("warn", "missing-section", "prompt file has no '## %s' section" % name)
    return findings, words


def report(label, fam, kind, words, findings, strict, out):
    errors = [f for f in findings if f["level"] == "error"]
    warns = [f for f in findings if f["level"] == "warn"]
    failed = bool(errors) or (strict and bool(warns))
    out.append({"file": label, "family": fam, "kind": kind, "words": words,
                "findings": findings, "ok": not failed})
    return failed


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Lint a prompt against its model family's guide before spending on it.",
        epilog="Errors block the run; warnings need a one-line justification in the prompt file's Rules check. "
               "'placeholder' (error): an unresolved {{...}} or a template note <...> left in the prompt. "
               "'language' (warning): non-Latin letters or few common English words - prompts are written in "
               "English; quote in-image text exactly and pass it with --allow-text. "
               "'era-line' (warning): the art bible's era line is missing; not checked for --kind edit/action. "
               "'empty-hands' (warning): a character sheet without 'both hands empty'; justify it for a character "
               "without hands. Pixel family: subject only - consistency comes from reference_images / input_image "
               "in ## Parameters, so keep-clause, redesign and era-line do not apply. "
               "Full reference: the header of this file.")
    ap.add_argument("files", nargs="*")
    ap.add_argument("--family")
    ap.add_argument("--kind")
    ap.add_argument("--root", default=".")
    ap.add_argument("--bible")
    ap.add_argument("--taste")
    ap.add_argument("--no-auto", action="store_true", help="do not read the project's art bible and TASTE by default")
    ap.add_argument("--ban", action="append", default=[])
    ap.add_argument("--ban-file")
    ap.add_argument("--allow-text", action="append", default=[], metavar="TEXT",
                    help="exact in-image text the prompt quotes on purpose (exempt from the language warning); repeatable")
    ap.add_argument("--examples", action="store_true", help="treat files as guides; lint their ```example blocks")
    ap.add_argument("--list-families", action="store_true")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)

    if a.list_families:
        for name, spec in FAMILIES.items():
            b = spec["bands"]
            print("%-17s %-55s normal %s%s" % (name, spec["doc"][:55], "-".join(map(str, b["normal"][1:3])),
                                               ("; long %s" % "-".join(map(str, b["long"][1:3]))) if "long" in b else ""))
        print("aliases: " + ", ".join("%s->%s" % kv for kv in sorted(FAMILY_ALIASES.items())))
        return 0
    if not a.files:
        ap.print_help()
        return 2

    def rp(p):
        return p if os.path.isabs(p) or os.path.exists(p) else os.path.join(a.root, p)

    results, failed = [], False
    try:
        if a.examples:
            for guide in a.files:
                text = read(rp(guide))
                found = 0
                for m in EXAMPLE_RE.finditer(text):
                    found += 1
                    attrs = dict(kv.split("=", 1) for kv in m.group(1).split() if "=" in kv)
                    fam = resolve_family(attrs.get("family"))
                    kind = resolve_kind(attrs.get("kind"))
                    line = text[: m.start()].count("\n") + 1
                    f, w = lint_text(m.group(2), fam, kind, ctx={"allow_text": a.allow_text}, example=True)
                    failed |= report("%s:%d" % (guide, line), fam, kind, w, f, a.strict, results)
                if not found:
                    raise UsageError("%s has no ```example blocks" % guide)
        else:
            bible = a.bible or (None if a.no_auto else "design/art-bible.md")
            taste = a.taste or (None if a.no_auto else "docs/TASTE.md")
            srcs, era, era_placeholder = [], None, False
            for p, explicit in ((bible, bool(a.bible)), (taste, bool(a.taste))):
                if not p:
                    continue
                full = rp(p)
                if os.path.isfile(full):
                    srcs.append(read(full))
                elif explicit:
                    raise UsageError("cannot read %s" % p)
            if srcs and bible and os.path.isfile(rp(bible)):
                m = ERA_RE.search(read(rp(bible)))
                era = re.sub(r"\s+", " ", m.group(1)).strip() if m else None
                if era and (era.startswith("<") or ANGLE_NOTE_RE.search(COMMENT_RE.sub(" ", era))):
                    era, era_placeholder = None, True  # untouched template: reported as era-placeholder
            bans = lint_words(srcs) + [(w, "") for w in a.ban]
            if a.ban_file:
                bans += [(l.strip(), "") for l in read(rp(a.ban_file)).splitlines()
                         if l.strip() and not l.strip().startswith("#")]
            for path in a.files:
                full = read(rp(path))
                prompt, is_file = prompt_of(full)
                m = LINT_COMMENT_RE.search(full)
                fam = resolve_family(a.family or (m.group(1) if m else None))
                kind = resolve_kind(a.kind or (m.group(2) if m else None))
                f, w = lint_text(prompt, fam, kind, full=full if is_file else None,
                                 ctx={"bans": bans, "era": era, "era_placeholder": era_placeholder,
                                      "allow_text": a.allow_text})
                failed |= report(path, fam, kind, w, f, a.strict, results)
    except UsageError as exc:
        sys.stderr.write("prompt_lint.py: %s\n" % exc)
        return 2

    if a.json:
        print(json.dumps({"results": results, "ok": not failed}, indent=2, ensure_ascii=False))
    else:
        for r in results:
            errs = sum(1 for f in r["findings"] if f["level"] == "error")
            warns = len(r["findings"]) - errs
            print("%s: %s/%s, %d words -> %s (%d errors, %d warnings)" % (
                r["file"], r["family"], r["kind"], r["words"], "PASS" if r["ok"] else "FAIL", errs, warns))
            for f in r["findings"]:
                print("  %-5s %-16s %s" % (f["level"].upper(), f["code"], f["message"]))
        print("result: %s" % ("PASS" if not failed else "FAIL"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
