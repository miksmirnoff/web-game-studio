<!-- STATUS log entry for a build milestone. Paste under `## Log` in docs/STATUS.md (newest on top).
     Times from `date '+%Y-%m-%d %H:%M'`. Counts and evidence paths, never "works". -->

### <YYYY-MM-DD HH:MM> — <Milestone, e.g. M1 vertical slice built> (not deployed)
- **Trigger:** «<the user's words, verbatim>» | agent step: <build brief M1>
- **Changed:** <what the player can now do, in player terms>
- **Files:** <game/src/…, game/data/assets.json, design/build-brief.md>
- **Decisions:** <D-… | none>
- **Checked:**
  - build: <command> — exit 0; type check 0 errors
  - headless sim: <levels × seeds × bots> — all ended; <won/lost counts>
  - smoke: <Chromium + WebKit, viewport> — 0 console errors, 0 failed requests, ready in <ms>
  - viewport walk: <N windows × M screens> — <flags: x expected / y artifact / z defect> — <reviews/YYYY-MM-DD_walk/>
  - assets: `asset_manifest.py check` — <0 errors, k warnings>; weight <before> → <after> MB (<reviews/…_weight.md>)
  - art: <avatars 0 clipped (art/review/avatars-sheet.png); sheets shown>
- **Not checked:** <real iPhone / Android, sound by ear, GPU smoothness, Firefox, …>
- **Rollback:** code: <`git revert <sha>` | `bash <skill-base>/../game-journal/scripts/snapshot_patch.sh --root . rollback <id>`, then `--apply`>; site: no deploy
- **Waiting on the user:** <play the slice (GATE-SLICE) | placeholders to confirm | weight checkpoint | none>
- **Fingerprint:** <git sha or source fingerprint>
