# Brief for game-release-checker — build `<fp12>`

> Fill every field; give the agent paths, not pasted context. The agent runs the gate, triages and reports. It never fixes, never accepts a baseline, never deploys, never touches hosting, never spends money.

## What changed since the last gate
- <1–5 bullets with links to STATUS Log entries, patches or commits>
- Changed string keys (for flag triage): <list or file path | none>

## Expected sources
- Expected source fingerprint: `<64 hex or ≥ 12 chars>` (<n> files) — compute with the command in the last gate summary (`fp_cmd`); with an untouched predeploy.conf, from the project root: `python3 <skill-base>/scripts/fingerprint.py --root . source`
- If the fingerprint differs: **do not start**; report "sources differ" with both values and stop.

## Preconditions (check, do not fix)
- `pgrep -fl predeploy` empty; no other headless browser alive (`pgrep -fl ms-playwright`)
- STATUS › Now › Sources frozen set by the release owner: <yes, until ~HH:MM>
- Power: <on AC — confirmed by the user | unknown: report it>

## Command
```sh
bash <skill-base>/scripts/predeploy.sh --root <project> --expect <fp> --report reviews/<YYYY-MM-DD>_predeploy-<fp8>.md
```
Run it in background mode; do not poll more than every 10 minutes; expected duration <about two hours for a full game>.

## Triage rules
- Every flag: expected (name the edit or string key) / artifact (prove by re-running that viewport alone; keep both results) / defect.
- A flaky stage may be repeated once; report both results.
- "Expected from new words" only if the changed key is visible on that screen.

## Forbidden
Editing any project file except the report; accepting a baseline; deploying or rolling back; changing hosting settings; installing or downloading anything; spending money or credits; starting more than one browser at a time.

## Deliverable
The report file above (template: game-release/templates/predeploy-report.md), and a final message of at most 10 lines starting with `READY <fp12>` or `NOT READY <fp12> — <reasons>`, then: stages table path, flag counts by class, Checked / Not checked.
