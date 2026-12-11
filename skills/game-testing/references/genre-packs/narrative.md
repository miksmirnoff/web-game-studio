# Genre pack — narrative (visual novel, story-driven)

General practice (not from the source project), except the text-fit and clarity checks, which the source project used for its cutscenes. Use with `../clarity-and-playtest.md` — for narrative games clarity is the core test.

## Graph checks (headless)

The script's branches live in `design/script/strings.csv` (optional columns `choice_id, next, condition, sets_flag`, owned by `game-writing`). Check and export them with `game-writing`'s script (run its `--help` once):

```sh
python3 <skill-base>/../game-writing/scripts/strings_check.py --root . check --strings design/script/strings.csv --rules design/script/text-rules.json
python3 <skill-base>/../game-writing/scripts/strings_check.py --root . export --strings design/script/strings.csv --format graph --out design/script/exports/graph.json
```

`check` prints "Branching: N choice points, M endings, K dead ends" and fails on a `next` that does not exist, a choice point with fewer than 2 options, a flag read but never set, or a dead end. The graph JSON has `start`, `nodes` (`id, screen, speaker, text, choice_id, condition, sets_flag`), `edges` (`from, to` — `end` for endings — `kind` next|order|option, `condition`), `choice_points`, `endings`, `flags_set`, `flags_read`, `dead_ends`, `unreachable`. Then:
- Every ending reachable from `start`; `unreachable` and `dead_ends` empty.
- Flags: every entry of `flags_read` is in `flags_set`, set on a path before it is read; no condition that can never be true.
- Choice coverage: walk all paths over `edges` (or sampled paths for large graphs) and list scenes seen by less than 5% of paths.
- Save/load: saving and loading at every node restores the same state (flags, current line) — in the browser, through `state().choices` (`{node, options, flags}`) when the game exposes it.

Most narrative games need no balance simulation. If the genre needs one, the adapter's `run()` can walk one path per seed over the graph with a persona policy (`novice` picks the first option, `curious` picks unseen options) and return `won` = reached an ending, plus extras such as `scenesSeen`.

## Text and timing

- Every line fits its box at the smallest viewport with the longest name (`game-writing`'s `capture_lines.mjs`; ≤ 2 lines per box was the source project's rule).
- Reading time per scene (words ÷ ~200–250 words per minute) against the session target; skip and auto-advance work.
- The retell test after the opening and after each chapter (`../clarity-and-playtest.md` §2).

## Human checks

Where testers skip text, where they re-read, which choices they hesitate on, whether they can say what they want for their character after the first chapter.
