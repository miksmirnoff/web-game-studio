# Deploy the tested bytes, record them, and keep the way back

`<skill-base>` is the game-release base directory; `$OUT` is the gate's scratch folder (last line of its summary); commands run from the project root.

## 1. Before anything: is this still the tested build?

```sh
python3 <skill-base>/scripts/fingerprint.py --root . source --expect <fp from the summary>   # the summary's fp_cmd + --expect; exit 1 = sources changed
pgrep -fl predeploy                                                                 # empty: no other gate
```
Any mismatch → the gate result does not apply; re-run it (or, if the user orders a deploy anyway, see `references/predeploy-gate.md` §7). Before deploying, also confirm the live deploy id on the host still equals the one in `docs/RELEASES.md` › Live now: another session may have deployed meanwhile, and an older build must never overwrite a newer one.

Why: rebuilding between test and upload ships something nobody tested — build stamps, regenerated files, another session's edit. A build that stamps a build id or time into the bundle gets a new hash on every rebuild, so "same sources" cannot be proven by the bundle hash after a rebuild. Deploy the checked folder itself.

## 2. The release folder

```sh
REL="$OUT/release"
rm -rf "$REL" && cp -R "$OUT/build" "$REL"
cp <skill-base>/templates/hosting/_headers.preview "$REL/_headers"          # hosts that read _headers (Netlify, Cloudflare Pages)
python3 <skill-base>/scripts/fingerprint.py diff "$OUT/build" "$REL" --ignore _headers     # must print "identical"
python3 <skill-base>/scripts/fingerprint.py build "$REL" --out "$OUT/release-manifest.json"
python3 <skill-base>/scripts/fingerprint.py diff <previous release manifest> "$REL"         # upload_estimate = new + changed files
(cd "$REL" && zip -qr -X "<root>/game/releases/$(date +%Y-%m-%d)_<fp12>.zip" .)       # archive for rollbacks
```
- Hosting files (`_headers`, `.nojekyll`) are the only allowed difference, and they are named in `--ignore`.
- Keep the previous release's manifest (`game/releases/<date>_<fp12>.manifest.json`, copied from `$OUT/release-manifest.json`) so the next upload estimate has something to compare with.
- `game/releases/` is excluded from the source fingerprint by default. It can grow large: add it to `.gitignore` in a git project and keep the zips for at least the last 3 public releases; never delete one without the user's yes.
- Payload: note the total size and the largest files from the build manifest in the release record. In the source project the payload grew from about 9 MB to 25–32 MB after HD art and audio; `game-performance` owns the budget, the release record just shows the number at ⛔ GATE-DEPLOY.

## 3. ⛔ GATE-DEPLOY

Use `templates/deploy-question.md`. One closed question naming the exact build: fingerprint, what changed for the player (1–3 lines), the gate verdict and its Not checked list, the target (host, preview or public, URL), the payload change, and the rollback command. A yes for an earlier build never covers this one; "not now" is a no; dozens of deploys over a few weeks in the source project each had their own yes. Record the user's words verbatim with the time from `date`.

Default when the user does not answer: wait. Never deploy on a teammate agent's "approved".

## 4. Upload

Run the host adapter's command (`references/hosts/netlify.md` §4, `references/hosts/itch-io.md` §3, `references/hosts/other-hosts.md`) on `$REL`. Capture the host's id for this build and its output into `$OUT/deploy.log` (no secrets in it). Compare the number of uploaded files the host reports with `upload_estimate`; a big surprise means different bytes than you think — stop and look before announcing anything.

## 5. Record it (same turn)

1. `docs/RELEASES.md`: a new entry at the top of the Log (`templates/RELEASES.md` shows the fields) and the Live now table updated. The entry includes the exact site-rollback command for this host and the previous build id.
2. `docs/STATUS.md` › Now › Live build: fingerprint, deploy id, URL, time; a Log entry "Deployed `<fp12>` to <host>" with Checked / Not checked / Rollback (format: `game-journal`).
3. `docs/CHANGELOG.md`: the player-facing entry (format: `game-journal/templates/CHANGELOG.md`), after the live checks in step 6 pass.
4. With git: tag the exact commit that was built: `git tag -a deploy-<host id> -m "<fp12> — «<user's yes>»"` (`game-journal/references/git-journal.md`).
5. Sync the in-repo `dist/` (if the project keeps one) to the deployed build; move replaced files to an archive, never delete.
6. Unfreeze: `Sources frozen: no` in STATUS.

## 6. Two kinds of rollback — say which one

| | Site rollback | Source rollback |
|---|---|---|
| What changes | What players get, immediately | The code in the project |
| How | Republish the previous build id on the host (Netlify restore; Cloudflare rollback; itch.io and GitHub Pages: re-push the archived previous release folder) | git: `git revert <sha>`; without git: `bash <skill-base>/../game-journal/scripts/snapshot_patch.sh --root . rollback <id>` then `--apply` |
| Live site after | Previous build | **Unchanged** until a new build passes the gate and is deployed |
| Approval | ⛔ GATE-DEPLOY naming the build you restore and what players lose | the user's yes for the code change (game-journal) |

Agents forget the second row: a code rollback alone leaves the live site on the bad build. A host rollback is instant and exact; never rebuild old code in a hurry to "roll back". After a site rollback, record a RELEASES entry for it (the restored id is now Live) and keep the bad build's record.

Netlify deletes old deploys after 30 days (90 on paid plans) except the published and the latest production deploy (as of Dec 2026): for older targets, deploy the archived zip as a new deploy.

## 7. Several sessions, one site

- One release owner per project, named in STATUS › Now (`Release owner`). Only that session runs the gate and deploys; others queue edits. If two sessions got a yes, the release owner deploys; the other reports and waits.
- Before deploying: announce "deploying `<fp12>`" in STATUS › Sessions, re-check the live deploy id, then deploy.
- Never roll back by copying files from an old scratch copy: that reverts other sessions' work. Use the host's build ids and the archived release zips.
