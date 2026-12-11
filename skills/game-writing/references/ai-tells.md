# AI tells — structure, not word lists

Open at procedure step 7 (the AI-tell pass), whenever the user says the text "sounds like AI", and before every package delivery.

Fog Watch, used in examples here, is the plugin's fictional running example: copy the format, never its names, lines or numbers into the user's documents.

## 1. Why word lists fail

In the source project the full text — about a thousand strings — passed an English AI-tropes check, a plain-style check and an editorial-policy check with 0 markers and a very low reading grade. Hours later the user called the script openly AI-sounding. After a rewrite the scanner again showed 0 markers, and an AI-detection service still flagged "AI in every paragraph".

The real tells in short game dialogue are skeletal:

| Pattern | Measured in the flagged script |
|---|---|
| Lines that are exactly two short sentences ("The lamps are out. The fog is here.") | 27% of cutscene lines, 37% of battle lines |
| Colon reveals ("Here is the truth: …") | a dozen or more across cutscenes and battle lines |
| "Do X, and Y" ("Keep it burning, and the fleet comes home.") | several lines per scene type |
| One phrase repeated | several times across scenes |
| Same opener word ("Then …") | many lines |
| One catchphrase shared by different characters | several characters |
| Staccato rhythm | everywhere; under early per-line caps almost no sentence exceeded 20 words |

A clean lexical scan is a floor, never proof the text sounds human. Never write "clean" in a delivery on the strength of a word-list scan.

## 2. Run the counter

```bash
python3 <skill-base>/scripts/text_tells.py --root . scan design/script/strings.csv \
  --rules design/script/text-rules.json --kinds dialogue,narration \
  --glossary docs/GLOSSARY.md --whitelist design/script/whitelist.txt \
  --group-by container --json reviews/YYYY-MM-DD_copy-tells/scan.json
```

Run it per block (cutscenes, battle lines) — the patterns differ between them. Run it on dialogue and narration, not on UI labels (labels are read one at a time; their rhythm is not a tell).

| Metric | Target | What it means |
|---|---|---|
| `two_short_lines` | ≤ 10% of lines | a line made of exactly two sentences of ≤ 8 words each |
| `colon_reveals` | ≤ 10% | a colon inside a line, a reveal or a pointer |
| `do_x_and_y` | ≤ 10% | imperative + ", and" + consequence |
| `quip_tails` | ≤ 5% | a statement of 5+ words followed by a 1–4 word tag |
| `sentence_cv` | ≥ 0.45 | spread of sentence length (std / mean); below about 0.45 reads flat |
| `flat_windows` | ≤ 40% (heuristic) | 6-sentence windows lacking both a ≤ 4-word and a ≥ 15-word sentence |
| `dashes_per_1k` | ≤ 5 | dashes per 1,000 words; a commonly cited comparison puts model text near 10.6 and human text near 3.2 |
| `repeated_ngrams` | 0 | 3–4 word phrases used 3+ times outside the whitelist |
| `flagged_openers` | 0 | an opener word (other than I/you/we/the/a/it…) starting ≥ 8% of lines, 3+ times |
| `shared_catchphrases` | 0 | a 3–4 word phrase spoken by two or more speakers |
| `alike_voice_pairs` | 0 | two speakers whose measured profiles are near-identical |
| `lexical_markers` | ≤ 2 per block | a small word list; floor only |

The targets come from one shipped project and a published dash-rate figure. They are pointers for a human read, not a score. `sentence_cv` in particular barely moves when the real problem is fixed (0.58 → 0.59 in the source project) — it measures something else.

## 3. Fix the top three patterns, then read

The report names the three metrics furthest from target with example lines. Fix those first, by hand, scene by scene. Then re-run the same counter with the same options and read the whole script in play order.

How to rewrite each pattern (Fog Watch):

| Pattern | Before | After |
|---|---|---|
| Two short sentences | "The lamps are out. The fog is here." | "Pip, the harbor lamps just went out, all ten of them, and I can't see the end of the pier." |
| Colon reveal | "Here is the truth: the fog wants the light." | "It isn't weather, Maren. It's crawling toward the brightest light in town, and that's us." |
| Do X, and Y | "Keep the lighthouse burning, and the fleet comes home." | "If the lighthouse goes dark, the boats hit the rocks when they come home in six nights." |
| Quip tail | "The fog is coming fast. Not in a good way." | "The fog is coming in faster than last night — it's already past the pier." |
| Same opener | four lines starting "Then…" | vary by content: a question, a name, a reason first |
| Shared catchphrase | Maren and Pip both say "the fog is" ×3 | give the phrase to one speaker, or drop it |
| Flat rhythm | every sentence 5–9 words | each scene mixes a few-word line with a 15–20-word sentence |

Rhythm under a box limit: sentences of 20+ words are rare when a box holds about 110 characters, so rhythm comes from 15–19-word sentences next to short ones.

Also check what no counter measures:
- each line responds to the previous one;
- humor comes from character and situation, never from a tag after a statement;
- each scene has a reason for every entrance and ends on the next need;
- every speaker sounds like their voice sheet.

## 4. Re-check your own rewrite

Fixing one pattern by paraphrase pushes a model to its next favorite phrase. In the source project the agent's own rewrite introduced new repeats (a stock phrase, the town's name and one system name, each several times), several lines on the same idea, chains of ", and" / ", so", and a contradiction about who controls what. An independent checker still found about a dozen issues, including unflagged new facts and a cluster of lines opening with "Once…".

After every pass:
1. re-run `text_tells.py` (repeated n-grams, openers, shared phrases);
2. count ", and" / ", so" chains (`grep -cE ", (and|so) " <export>`);
3. list every claim about who controls what, how many, by when — check it across scenes;
4. have the `game-copy-editor` agent read the package before the user does;
5. report numbers, not "cleaned up": a before/after table (`text_tells.py compare old.txt new.txt`) with 6–10 rows, saying which metric the rewrite targeted and which did not move.

Source-project before/after (one rewrite round): two-short-sentence lines 27% → 21% (cutscenes) and 37% → 20% (battle); colon reveals 11 → 0; "do X, and Y" 4 → 1; sentences ≤ 4 words 65 → 53 and 82 → 48; ≥ 15 words 12 → 21 and 2 → 7; repeated phrases 14 → 1; dashes per 1,000 words 3.8 → 1.4; spread 0.58 → 0.59.

## 5. Length by clarity, not by cap

Do not impose short per-line character caps on dialogue. Early caps in the source project (most lines under 60 characters, one idea per line, later ≤ 80 characters) forced every line into "short statement + short consequence" — the flat rhythm readers and detectors identify as machine text. The user's own intro lines ran 104–132 characters; the decision was: length is whatever clarity needs; lines over about 110 characters split into two boxes at a sentence boundary; words unchanged.

Per-surface budgets (lines before first play, words per card, words per screen) are fine and come from `design/story.md` §14 and `design/ui-spec.md`. Per-line caps for dialogue are not. Container fit is a separate, mechanical check (`strings-pipeline.md` §4).

## 6. Detectors and humanizers

**Humanizer services — never use them for game text.** They optimize a detector score, not meaning. In the source project a paraphrasing service's default mode merged lines, moved the victory before the battle and inverted a mechanic ("take out as few enemies as possible"). Its conservative mode kept lines 1:1 but broke about a third of them (fixed terms, callbacks, the user's devices) and made another third worse; it added passive voice and curly apostrophes and pushed lines past the box. Structural metrics barely moved. Its score rated only its own output, so before/after could not be compared, and every probe spent a limited trial.

If the user insists anyway: one scene, the most conservative mode, plain "Name: line" paragraphs without stage directions; then check line count, glossary terms, apostrophes and length, and report per line ✗ broken / ~ worse / = equivalent. Recommend manual rewriting of only the lines the user's detector flags. Record the outcome in TASTE; if the user rejects the tool, it goes under "Rejected tools — do not offer again".

**AI detectors are a weak signal.** They are noisy on short, uniform text and over-flag short plain lines even when a human wrote them (hypothesis, medium confidence: a list of UI labels will be flagged regardless). Rules:
- the user runs their own detector; you hand over plain text (`strings_check.py export --format checker`) and rewrite by hand only the lines they mark;
- run detectors on dialogue blocks, never on concatenated UI labels;
- never add filler, errors or artificial variety to beat a score; never trade meaning or clarity for it;
- probe any detector or grammar connector with one call before planning around it; if it is down, say "I could not run the detector myself" — never report a score you did not measure;
- grammar tools convert straight apostrophes to curly ones on paste — normalize on import (`apply_text_edits.py --straight-apostrophes`).

## 7. Which method for which text

| Text | Method |
|---|---|
| Character dialogue, narration | structure counts, voice sheets, read in play order; no plain-style editing |
| Hints, tutorials, UI, errors | plain style: verb first, one action per sentence, cause before effect, reading grade about 3–5 |
| Labels and buttons | clarity, glossary, one case; detectors not meaningful |
| Store text, posts, captions | `ui-and-outward-copy.md` §6: no formula hooks |

Non-English games: the counter's sentence splitter, imperative list and lexical list are English. For other languages use the counts that are language-neutral (two short sentences, colons, repeated n-grams, openers, shared phrases, dash rate, spread) and pass `--short-words` suited to the language; treat the rest as not checked.
