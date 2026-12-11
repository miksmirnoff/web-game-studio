# Genre notes — where writing differs

The procedure is the same for every game; the volume and the hard parts move. Fog Watch (2D tower-defense with cutscenes) is the default throughout the skill.

Fog Watch, used in examples here, is the plugin's fictional running example: copy the format, never its names, lines or numbers into the user's documents.

| Genre | Text volume | What matters most | What changes in the procedure |
|---|---|---|---|
| Tower-defense, strategy (Fog Watch) | cutscenes between levels, battle message strip, many UI labels | rules explained before they matter; the battle strip on a phone (about 80 characters); per-mode loss and result texts | voice sheets for 4–8 speakers; capture at the smallest viewport is mandatory |
| Platformer, runner, arcade | little dialogue; signs, level names, tutorial prompts, results | hints that name the button and the moment; input verbs per device (tap / click / key / gamepad button) | skip voice sheets beyond 1–2 speakers; spend the time on hints and results; prompts must not cover the play area |
| Puzzle | rule explanations, hints, level names | one rule per hint, shown at the level that needs it; no spoilers in hints | story `n/a` is fine; this skill still owns tutorials and UI; check hint escalation (nudge → clearer → answer) |
| Idle / clicker | many numbers, upgrade names, flavor texts | glossary and number style (1.2K, 3.4M); upgrade names that say what they boost | `strings_check.py` fit with the longest number format as a placeholder sample; flavor texts get the quip-tail check |
| Roguelite | item and relic descriptions, run summaries | descriptions say the effect first, in consistent terms; no evaluative tails | glossary of effect words (stack, trigger, on hit) is the core artifact |
| Narrative / visual novel | text is the main asset; choices | voice, choice labels that say the intent, branch flags in the glossary | run this skill (style note, frame scene, first chapter) before character production; branching columns in `strings.csv` (`strings-pipeline.md` §2) and the graph check; reading time per chapter (words ÷ 200 per minute); text_tells per chapter; capture every choice screen |
| 3D games | UI and subtitles more than boxes | subtitle line length and reading time; speaker labels | containers are subtitle lines: measure at the smallest window; minimum display time per part |

Voice-over (any genre): if lines will be voiced, keep the written line and the voiced line identical, mark emphasis and pronunciation of invented names in `voices.md`, and lock lines before recording — every later edit costs a re-record. Voice production itself belongs to `game-audio` (optional route "Voice lines"; one audio file per `strings.csv` id).

Accessibility (general practice, not from the source project): offer a text-speed or skip option for typewriter dialogue; keep subtitles on for voiced lines by default; screen-reader labels use the same display names as the visible UI and change with every rename.
