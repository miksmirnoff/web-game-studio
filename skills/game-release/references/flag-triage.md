# Triage of gate flags and GATE-BASELINE

The walk stage compares every screen in every window of the viewport matrix with an accepted baseline (layout flags from `viewport_walk.mjs`, pixels from `visual_diff.py`; both owned by `game-testing`). A new flag is not yet a defect. Sort every one before anyone accepts a new baseline. Vocabulary from `../game-studio/references/evidence-and-reports.md` §3.

## 1. Classify each flag (one line per flag, per viewport)

| Class | Proof required | Example |
|---|---|---|
| **expected** | Name the exact edit that caused it (string key, commit, patch id) and show the screenshot | New dialogue line is wider; the label wraps to two lines and the gate flags "text height changed" |
| **artifact** | Re-run that viewport alone and show the flag is gone, or show the adjacent frame | A Close button measured mid-animation at 44.5×39.6 px (49.4×44 at rest); a credits line 1.3 px off-screen at the moment of the shot |
| **defect** | The screenshot shows something wrong a player would meet | The pause button covers the coin counter at 667×375 |

Rules:
- Never wave flags through in bulk. In the source project one copy package produced nearly 90 flags — every one explained by new words — and that is exactly the situation in which a real regression hides among them. Diff the flag list against the list of changed string keys; anything not explained by a changed string is examined on its own.
- An "expected" flag needs a visible edit. "Probably the new text" without naming the key is not a classification.
- Re-run a suspected artifact viewport alone (`viewport_walk.mjs walk --only <viewport>`) before calling it an artifact; keep both results.
- Busy machines create noise: a walk window that took 21 instead of 6–7 minutes produced nine false flags on scrolling credits in the source project. Note the load average with the run; re-run on a quiet machine before triaging timing-sensitive flags.
- Battle and gameplay screens get extra care: moving content makes flags noisy, and a real overlap there costs the most.
- Fill the flag table in the predeploy report (`templates/predeploy-report.md`) and, for `visual_diff.py`, fill `<out>/triage.todo.json` (each entry carries the `sha256` of the image it judges: `{"<name>": {"class": "expected|artifact|defect", "note": "...", "sha256": "..."}}`), save it as `triage.json` and re-run with `--triage`; a triage file belongs to one comparison.

## 2. What happens to each class

- **defect** → the build is NOT READY. Fix it after the gate (sources are frozen during it), then run the full gate again on the new fingerprint.
- **expected** and **artifact** only → ask ⛔ GATE-BASELINE.
- Mixed → fix the defects first; accept nothing until the run you accept from has no defects.

## 3. ⛔ GATE-BASELINE (per viewport)

Show, per viewport: the flags with class and evidence (screenshots side by side), and a proposed accept plan, e.g. "accept phone-s, phone-l, tablet, laptop, desktop from the main run and full-hd from the repeat run (the main run's full-hd shot caught a slide-in mid-animation)". Accepting a whole noisy run bakes false flags into the baseline.

- Only the user says "accept"; record the words in DECISIONS and a STATUS Log line `Gate: GATE-BASELINE passed — D-NNN`.
- One agent runs the accept command, once, and archives the old baseline:
  `node <skill-base>/../game-testing/scripts/viewport_walk.mjs accept --root . --report <out>/walk/walk.json --baseline game/tests/baselines/walk-flags.json --viewports <list> --decision D-NNN` and, for pixels, `python3 <skill-base>/../game-testing/scripts/visual_diff.py accept --root . --baseline <dir> --current <dir> --names <files> --archive game/tests/baselines/_archive --decision D-NNN` (confirm the flags with `--help`). When a walk step was renamed or removed, add `--retire-missing` (the compare reports those baseline images as missing until then); on its own, without `--names` or `--all`, it only retires them.
- Baselines are excluded from the source fingerprint by `fingerprint.py` itself (`tests/baselines`, `tests/output`), so accepting a baseline after triage does not void a gate run whose only problem was expected or artifact flags. Say this in the report: "READY after baseline accept D-NNN; sources unchanged".
- Parallel acceptances overwrite each other: if two sessions triaged, the release owner accepts.

Example (fictional): after the night-3 dialogue package, the Fog Watch walk reports 14 flags on 667×375 and 844×390, all on the dialogue box height; 13 match changed keys `n3.*`, one ("Close" 41 px tall) disappears on a repeat run → 13 expected + 1 artifact, 0 defects → GATE-BASELINE for two viewports.
