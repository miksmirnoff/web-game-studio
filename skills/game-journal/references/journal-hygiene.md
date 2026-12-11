# Journal hygiene — size, archive, clock, references, secrets

A journal that only grows stops being read. In the source project the status log grew to hundreds of kilobytes in a few weeks, with a summary paragraph of thousands of words; agents skimmed it and missed pending decisions.

## Size and rotation (convention)

- `## Now` ≤ 40 lines. It is a dashboard: replace lines, never append history. `journal_check.py` warns above 40 non-blank lines.
- `docs/STATUS.md` ≤ ~30 KB. Above that, move Log entries that are deployed **and** accepted (no open items) to `docs/STATUS-archive.md`, newest first, unchanged. Do it at least monthly and before a handoff.
- The archive starts with `# STATUS archive — <Game title>` and a line "Moved from STATUS.md; entries unchanged." Leave a one-line pointer in STATUS: `Older entries: docs/STATUS-archive.md (through YYYY-MM-DD)`.
- Keep hashes and long command output in `docs/RELEASES.md` or `reviews/`, not in Now.
- DECISIONS is never rotated: numbers must stay resolvable. If it grows past ~100 entries, add a short index of active decisions at the top.

## Time from the clock

Run `date '+%Y-%m-%d %H:%M'` (or `python3 <base>/scripts/journal_check.py stamp`) before writing any heading. Never estimate times; compute durations from recorded stamps. Hand-estimated times ahead of the clock broke the event order other sessions relied on in the source project. `journal_check.py` flags log headings in the future and out of order.

## Refer by title, never by position

Write "see the entry `2026-02-06 17:20 — Six nights, not eight`", not "see the section above" or "the first entry below". Positional references break every time an entry is prepended — in the source project a batch of such links had to be repaired. `journal_check.py` warns on common positional phrases.

## Secrets

Never write API keys, tokens, preview passwords or hosting credentials into STATUS, DECISIONS, BUDGET, briefs, patches or commit messages. Write where the secret lives ("ElevenLabs key: environment variable ELEVENLABS_API_KEY, set by the user"). The preview password stays with the user. `journal_check.py` errors on strings that look like secrets in STATUS. Check `docs/patches/*.patch` too before sharing a project folder: a patch of a config file can contain a key.

## Scratch folders

Session scratch folders are wiped by reboots and cleanups. Before a task ends, move reusable scripts you wrote for this project into `game/tools/` with a one-line README note (plugin scripts stay in the plugin), reports and evidence into `reviews/`, and rollback material into `docs/patches/`. Record in the Log entry what was not archived.

## Honest scope in every entry

Every Log entry ends with **Checked** (what ran, with counts and evidence paths) and **Not checked** (real phone, Safari, sound by ear, the build behind a password, smoothness by eye). "Not checked: nothing" is allowed only when true. The shared vocabulary for evidence (`[measured]`, `[by code]`, `[inferred]`, `[not checked]`) and the report footer are in `../game-studio/references/evidence-and-reports.md`.

## The "notes in sync?" check at the end of every task

1. `python3 <base>/scripts/journal_check.py --root . check` — fix every ERROR.
2. `python3 <base>/scripts/journal_check.py --root . pending` — every item appears in the report's "waiting for you" list with a recommendation.
3. Every decision of this task is in DECISIONS with the user's words; every reaction is in TASTE as a rule; every new term is in GLOSSARY.
4. Now › Live build matches `docs/RELEASES.md`; Now › Locks matches the decisions.
