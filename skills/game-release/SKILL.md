---
name: game-release
description: >-
  Use when a web game build should go online or come back down: choosing a host, running the pre-deploy check, deploying a preview or a public launch, rolling the site back, or checking the live build. Triggers: "deploy", "publish my game", "release", "put it on itch.io", "Netlify", "roll back the site", "pre-deploy check", "is it ready to ship", "launch the game", «выложи игру», «деплой», «откати выкладку», «проверка перед выкладкой». Runs one command that ends READY or NOT READY on a source fingerprint, deploys the byte-identical tested build only on a fresh yes for that build, records deploy ids and rollback commands, and checks the live site and real phones. Produces docs/RELEASES.md, reviews/YYYY-MM-DD_predeploy-*.md, device-check and launch-checklist reports, and the asset provenance register.
metadata:
  version: "0.1.0"
---

# Game release

Ships a web game the way the source project learned to: one gate that ends READY or NOT READY on a fingerprint of the sources, the exact tested bytes uploaded, a fresh yes for every build, a recorded way back, and honest "not checked" lists. Host-agnostic: Netlify, itch.io, Cloudflare Pages, GitHub Pages, Vercel and web portals are adapters of one kit.

Resolve every relative path from this skill's base directory ("Base directory for this skill" when it loads): `<skill-base>` in commands; other skills' scripts are `<skill-base>/../<skill>/scripts/…` (never `../<skill>/…` from the current folder). Other skills' docs write this skill's base as `<game-release>`. Project paths (`docs/`, `game/`, `reviews/`) are relative to the project root. Talk to the user in the user's language; write project documents in it unless the user prefers otherwise; keep the user's quoted words in their original language. Fog Watch examples are fictional: never copy their content into the user's documents.

## Contract

**Requires:**
- `docs/STATUS.md` with the Locks table; the vertical slice locked (row `game/ | build <fp8> | GATE-SLICE`, state `locked`). Without it, offer `game-build` first (it asks GATE-SLICE); a private preview for the user to play the slice may come earlier — same gate run, same ⛔ GATE-DEPLOY.
- A playable build in `game/` with the debug contract (`../game-engine/references/debug-contract.md`): one build for test and release; `window.__game` is installed only when the URL has `?test=1`. Without it the gate still runs URL-only smoke and says what it could not reach.
- Testing reports in `reviews/` and an accepted walk baseline (`game-testing`); the viewport matrix `design/viewports.json` (`game-ux-ui`; the walk's default when missing).
- For a **public launch** also: `design/goal.md` locked (links, analytics, consent closed by `game-goal-metrics`) or an `n/a` row; outward copy from `game-writing`.

**Produces:** `docs/RELEASES.md` (from `templates/RELEASES.md`; if `init_project.py` left it as an untouched template, fill it in place — check with `python3 <skill-base>/../game-studio/scripts/stage_status.py --root . --file docs/RELEASES.md`), `game/predeploy.conf`, `game/tests/smoke-steps.json`, `reviews/YYYY-MM-DD_predeploy-<fp8>.md`, `reviews/YYYY-MM-DD_live-smoke-<fp8>/`, `reviews/YYYY-MM-DD_device-check.md`, `reviews/YYYY-MM-DD_launch-checklist.md`, `reviews/YYYY-MM-DD_asset-provenance.md`, `game/releases/<date>_<fp12>.zip`, STATUS and CHANGELOG entries (formats owned by `game-journal`).
Stops: ✅ CHECKPOINT for the host and the preview/public choice; ⛔ GATE-WAVE before a full gate run; ⛔ GATE-BASELINE per viewport; ⛔ GATE-DEPLOY for every deploy and every site rollback; ⛔ GATE-OUTWARD for the public launch and store text. Gate and checkpoint mechanics: `../game-studio/references/gates.md`.

## When to use

- "Deploy", "publish", "put it on itch.io", "is it ready to ship?", "run the pre-deploy check", "roll the site back", "launch".
- After a slice or a fix the user wants to play outside the dev server (a private preview is a release too).
- When a portal (CrazyGames, Poki) asks for a build.

Use another skill instead for: making the build pass (layout → `game-ux-ui`, bugs and balance → `game-testing`, speed and weight → `game-performance`, strings → `game-writing`); undoing a code change (`game-journal`, `snapshot_patch.sh` or git — not a site rollback); store page wording (`game-writing`, then back here for ⛔ GATE-OUTWARD); links and analytics (`game-goal-metrics`).

## Inputs

Read first: `docs/STATUS.md` › Now (Live build, Release owner, Sources frozen, Waiting on the user), the top of `docs/RELEASES.md`, the last `reviews/*predeploy*` and walk reports, `docs/DECISIONS.md` entries on hosting, `design/goal.md` (per-host flags), `docs/BUDGET.md` only if a host costs money (never ask the budget question again; plans are the user's business).

Run `pgrep -fl 'predeploy|playwright'`. Output means a gate or a browser job is running: do not edit sources, do not start another browser job.

Missing pieces: no host decided → step 1; no `game/predeploy.conf` → step 2; no debug contract → note "URL-only smoke" in Not checked and continue; no baseline yet → drop `--baseline` from `WALK_CMD` and leave `DIFF_CMD` empty for the first run; the report says nothing was compared, and accepting the first baseline is ⛔ GATE-BASELINE.

## Outputs

| File | Template |
|---|---|
| `docs/RELEASES.md` | `templates/RELEASES.md` |
| `game/predeploy.conf` | `templates/predeploy.conf` |
| `game/tests/smoke-steps.json` | `templates/smoke-steps.example.json` |
| `reviews/YYYY-MM-DD_predeploy-<fp8>.md` | `templates/predeploy-report.md` (first half written by `predeploy.sh --report`) |
| GATE-DEPLOY / rollback questions | `templates/deploy-question.md` |
| `reviews/YYYY-MM-DD_device-check.md` | `templates/device-check.md` |
| `reviews/YYYY-MM-DD_launch-checklist.md` | `templates/launch-checklist.md` |
| Brief for the checker agent | `templates/checker-brief.md` |
| `_headers` in the release folder | `templates/hosting/_headers.preview`, `_headers.launch` |

## Procedure

### 1. Choose the host (first release, or a new host)
1. Read `references/hosting.md` (comparison, recommendation logic) and the host file in `references/hosts/`.
2. ✅ CHECKPOINT: host, preview protection (password / Draft / Restricted page), who holds the account and the password (the user), one recommendation with its reason. Example (fictional): Fog Watch → itch.io, Restricted page for previews, public at launch, because the creator wants a portfolio piece and itch.io brings players.
3. Record the decision in DECISIONS; fill `docs/RELEASES.md` › Hosts. Account creation, login and passwords are the user's actions; tokens come from the environment and are never printed or written down.

### 2. Set up the gate (once per project)
1. `cp <skill-base>/templates/predeploy.conf game/predeploy.conf`; fill it (`references/predeploy-gate.md` §2): check commands, `BUILD_CMD` writing to `"$BUILD_OUT"` (or `STATIC_DIR`; the static copy never ships `tests/`, `tools/` or notes), `HOST_PROFILE`, smoke browsers and viewports, `WALK_CMD` / `DIFF_CMD` from `game-testing` (confirm flags with `--help`). The gate walks and smokes the tested build with `?test=1`; the production smoke checks that `window.__game` is absent without it. Two hosts: one `game/predeploy.<host>.conf` each, run with `--config`.
2. Write `game/tests/smoke-steps.json` from the example: the real path title → first level → one outbound link; every click with an `expect` (on a canvas, `expect.state`).
3. Playwright: install it once as `game-testing`'s setup says (`../game-testing/SKILL.md`, Inputs; ✅ CHECKPOINT for the download). If a browser script says Playwright not found, run `python3 <skill-base>/../game-studio/scripts/env_check.py --root .`.
4. Quick run without browsers to prove the config: `bash <skill-base>/scripts/predeploy.sh --root . --stages checks,build,links` — it runs every command in the conf, so fill it first; `npx` without `--no-install` downloads packages.

### 3. Collect one release candidate
1. List what goes into this build: STATUS Log entries since the live build, patches waiting to land, other sessions' pending edits (STATUS › Sessions). One queue, one gate, one deploy.
2. While the user is still sending small edits, apply each with quick checks only and ask "anything else for this build?" before the full gate.
3. Land everything; record the candidate's fingerprint with the command in the last gate summary (`fp_cmd`); with an untouched predeploy.conf: `python3 <skill-base>/scripts/fingerprint.py --root . source`.

### 4. Run the gate
⛔ GATE-WAVE: the full gate on `<fp12>` — about two hours for a full game in the source project; one browser at a time, low priority, mains power, lid open; no source edits until it ends. (Skip the question if the user's request already named the check.)
1. STATUS › Now: `Sources frozen: yes — release check on <fp12> until ~HH:MM; queue edits`.
2. Start in the harness's background mode (not `cmd &`): `bash <skill-base>/scripts/predeploy.sh --root . --report reviews/$(date +%Y-%m-%d)_predeploy-<fp8>.md` (add `--config game/predeploy.<host>.conf` for a second host). Stopping it (INT/TERM) kills the running stage and still writes `summary.txt` with "NOT READY — interrupted". For a long run you may delegate to the `game-release-checker` agent with `templates/checker-brief.md` (it never deploys).
3. Post factual progress every 30–60 minutes from `<out>/stages.tsv`. Do not edit sources; queue edits as patches.
4. Read `<out>/summary.txt`: the last line is the verdict. Copy the cited evidence into `reviews/YYYY-MM-DD_predeploy-<fp8>/`. Set `Sources frozen: no`.

### 5. Triage and baseline
1. Sort every flag into expected / artifact / defect, per viewport (`references/flag-triage.md`). Re-run a suspected artifact's viewport alone before calling it one.
2. Any defect → NOT READY: fix after the gate, then a new full run on the new fingerprint.
3. Only expected and artifact flags → ⛔ GATE-BASELINE: the flags with evidence and a per-viewport accept plan. One agent accepts once, on the user's yes; the old baseline is archived. Baselines are outside the fingerprint, so the run stays valid.

### 6. Prepare the release folder (`references/deploy-and-rollback.md` §1–2)
1. The gate's `fp_cmd` with `--expect <fp>` still matches (untouched config: `python3 <skill-base>/scripts/fingerprint.py --root . source --expect <fp>`); no other gate runs; the host's live id equals RELEASES › Live now.
2. Copy the tested build to `$OUT/release`, add hosting files (`_headers`), prove `fingerprint.py diff "$OUT/build" "$OUT/release" --ignore _headers` says identical, compute the expected upload count against the previous release manifest, archive the zip and manifest in `game/releases/`.
3. Public launch only: provenance register and launch checklist (step 10) before the deploy question.

### 7. Ask
⛔ GATE-DEPLOY: build `<fp12>`, what changes for players (1–3 lines), the gate verdict and its Not checked list, target host and URL (preview or public), payload change, the rollback command. Use `templates/deploy-question.md`. A yes for an earlier build never covers this one; record the words verbatim with the time.

### 8. Deploy and record
1. Run the host adapter's upload on the release folder (`references/hosts/<host>.md`): never a command that rebuilds (`netlify deploy` needs `--no-build`).
2. Capture the host's build id and the previous one; compare uploaded files with the expected count; stop and look if they differ a lot.
3. Same turn: RELEASES entry (all fields of the template), STATUS › Now › Live build + Log entry, git tag `deploy-<host id>` if git, CHANGELOG entry after step 9 passes.

### 9. Check the live site
1. `nice -n 15 node <skill-base>/scripts/smoke.mjs run --root . --url <live URL> --prod --manifest "$OUT/release-manifest.json" --steps game/tests/smoke-steps.json --out reviews/$(date +%Y-%m-%d)_live-smoke-<fp8>` — served bytes must match the tested build; outbound links stay stubbed (`references/post-deploy-and-devices.md` §1).
2. Protected preview: prove the wall (401 on the page, the bundle, the permanent deploy URL) and list the game behind it as not verified live.
3. Tell the user to reload open tabs. Report: verdict first, ids, live checks, Not verified live, rollback command.

### 10. Real phones and public launch
0. **Store images** (cover, 3–5 screenshots, OG image 1200×630, GIF, trailer). Screenshots, GIFs and trailer footage are captured from the game — `viewport_walk.mjs` frames at real size or a screen recording — never generated. Generated art for a cover goes through `game-asset-generation` with ⛔ GATE-SPEND, and before writing the prompt open `../game-asset-generation/references/prompting/<family>.md` for the chosen model (`pixel-art.md` for pixel art; `video-kling-seedance.md` plus `../game-asset-generation/references/video-loops.md` only for animated cover art). The title and any text are composed by code over the art, never generated. All of it goes to ⛔ GATE-OUTWARD with the page.
1. Before any public launch: a real iPhone (Safari) and a real Android phone (Chrome) check by the user with `templates/device-check.md` — mandatory; desktop WebKit and simulators miss GPU-process loss, audio unlock and safe areas.
2. Provenance register from the tested build. Map converted and hashed files back to their sources first, then the register (check both `--help`s):
   `python3 <skill-base>/../game-build/scripts/asset_manifest.py --root . provenance-map --registry <the asset registry named in design/build-brief.md> --shipped "$OUT/build" --out docs/asset-map.json`
   `python3 <skill-base>/../game-asset-generation/scripts/gen_log.py --root . provenance --shipped "$OUT/build" --map docs/asset-map.json --format md --out reviews/$(date +%Y-%m-%d)_asset-provenance.md --strict`
   The user explains every `none` row and signs off (facts only, no license analysis).
3. `templates/launch-checklist.md` filled with evidence; switch `_headers.preview` → `_headers.launch` (a new release folder → new manifest, same tested build).
4. ⛔ GATE-OUTWARD: the exact page text, images, destination and the visibility switch. Then deploy (⛔ GATE-DEPLOY if a new upload is needed), make it public (the user flips it or names the action), run step 9 on the public URL without a password.

### 11. Roll back (only on the user's word)
⛔ GATE-DEPLOY: which build id you restore, what players lose, and that the code stays unchanged. Use the host's restore (Netlify restore / Cloudflare rollback) or re-push the archived release folder (itch.io, GitHub Pages, deploys older than the host keeps). Record it as a RELEASES entry. A code rollback is separate (`<skill-base>/../game-journal/scripts/snapshot_patch.sh` or git) and needs a new gate and deploy.

## Rules that prevent expensive mistakes

1. **A fresh yes for every build.** Ask a closed question naming the fingerprint; never reuse an earlier yes. Why: dozens of deploys over a few weeks in the source project each needed their own yes — a standing yes quietly becomes unreviewed releases. Apply: `templates/deploy-question.md`; record words and time in RELEASES.
2. **Deploy the bytes that passed.** Build outside the project, test that folder, upload a byte-identical copy (`fingerprint.py diff` = identical, ignoring only named hosting files). Why: rebuilding between test and upload ships untested bytes; build stamps change the bundle hash on every rebuild, so a rebuild cannot be proven equal. Apply: steps 6 and 8; never `netlify deploy` without `--no-build`.
3. **Never edit sources while a gate runs.** Why: one session's single-file edit voided another session's ~2.5-hour check; the end fingerprint catches it, but the hours are gone. Apply: `pgrep -fl predeploy` before any edit; `Sources frozen` in STATUS; queue patches (`snapshot_patch.sh` refuses during a gate).
4. **READY means "the configured checks passed on these sources" — nothing more.** Why: a green verdict is read as "works on my phone" unless its limits are listed; sound and real phones stayed unverified for weeks in the source project. Apply: every report and deploy question carries the Not checked list.
5. **A click test that could not reach its target is a failure.** Why: a touch step "passed" while a card covered the button; with a mouse it failed. Apply: `smoke.mjs` checks the target is topmost before every click and asserts the effect after; write an `expect` for every click.
6. **Triage every flag; the user accepts baselines per viewport.** Why: one copy package produced dozens of flags, all explained by new words — the situation in which a real regression hides; a blind accept would have baked it in. Apply: `references/flag-triage.md`.
7. **Record the way back before you need it.** Why: a host rollback is instant and exact; agents forget that a code rollback leaves the live site unchanged. Apply: every RELEASES entry has the exact site-rollback command and the previous id; archive every release folder (Netlify drops deploys older than 30–90 days).
8. **Keep the machine awake, on power, and quiet.** Why: a run stalled about 7 hours while a laptop slept on battery; five browser agents made a laptop unusable during a call. Apply: `predeploy.sh` runs `caffeinate` and waits for other browsers; ask for power and an open lid; harness background mode, `nice -n 15`; one browser at a time.
9. **Real iPhone and Android before public launch.** Why: the source project never tested a real iPhone during the whole multi-week project — GPU-process loss, audio unlock and safe areas were the biggest unverified risk at every release. Apply: step 10 with `templates/device-check.md`.
10. **Stub every outbound link in tests.** Why: test visits with campaign tags pollute the analytics the links exist to measure. Apply: `smoke.mjs` stubs other hosts and lists the URLs the game opened; assert them with `expect.opened` / `urlIncludes`.
11. **Previews are protected and noindexed; the user holds the password.** Why: a public preview gets indexed and shared before it is ready; a team-login overlay covered a corner control on phones. Apply: password protection or an itch.io Restricted page, `_headers.preview`; never type a password; remove noindex only at launch.
12. **The user may override the gate; the gate keeps running.** Why: the creator owns release timing; it happened twice in one day in the source project. Apply: state the risk in one line, deploy the exact fingerprint under test, log "deployed before the gate verdict by the user's decision", finish the gate on the same sources, report with a fix-or-rollback proposal. A conditional yes ("after READY") is literal (`references/predeploy-gate.md` §7).
13. **One release owner.** Why: parallel sessions deploying to one site overwrite newer builds with older ones. Apply: STATUS › Release owner; announce "deploying `<fp12>`", re-check the live id, then deploy.
14. **Hosting plans are the user's business.** If a plan blocks password protection or a limit, say it in one line with the docs link and offer the alternative; never analyze plans or make them a blocker.

## Failure modes → do this instead

| Symptom | Cause | Instead |
|---|---|---|
| A build nobody approved is live | A standing yes reused | GATE-DEPLOY per build with the fingerprint |
| "Tested" build differs from the live one | Rebuilt after the gate, or deployed the in-repo `dist/` | Upload the gate's folder; `fingerprint.py diff`; live `--manifest` check |
| Two-hour gate ends "sources changed" | An edit during the run | Freeze, queue patches, one release candidate |
| Gate stalls for hours | Laptop slept on battery or lid closed | Power, lid open, `caffeinate`; read `pmset -g log` for the window |
| Gate hangs at the start | Another headless browser or gate alive | It waits by design; find the other job (`pgrep -fl ms-playwright`) |
| Live site unchanged after "rollback" | Only the code was rolled back | Site rollback by build id, or a new build through the gate |
| Rollback target missing | The host deleted old deploys | Re-deploy the archived zip from `game/releases/` |
| Header rules missing live | Rules in a config file that was not uploaded | One `_headers` inside the release folder; check the deploy log's rule count and one header live |
| Players see the old title screen | Open tab or long cache on same-name files | Tell users to reload; hashed names; `no-cache` on `index.html` |
| Game 404s on itch.io only | Root-absolute `/` paths, case mismatch, folder links | `smoke.mjs links --host itch`; the local `serve` is case-strict |
| Dozens of walk flags after a text change | New words change widths | Diff flags against changed keys; GATE-BASELINE per viewport |
| Analytics show test visits | Tests opened real links | Stubbed routes; assert URLs |
| Saves gone after moving host | Storage is per origin | Warn before a host or domain move; namespace keys; never rename them |

## Definition of done

- [ ] Host decided and recorded; RELEASES › Hosts filled; no secret written anywhere.
- [ ] Gate READY on the deployed fingerprint (or the user's override logged), start = end fingerprint, report in `reviews/` with evidence copied out of scratch.
- [ ] Every flag triaged; any baseline change accepted by the user per viewport.
- [ ] Release folder identical to the tested build except named hosting files; archive zip and manifest kept.
- [ ] The user's verbatim yes for this exact build, with time.
- [ ] Host build id and previous id recorded; uploaded file count matches the expectation.
- [ ] Live check: served bytes match (or the 401 wall proven) and Not verified live listed.
- [ ] RELEASES, STATUS › Live build + Log, CHANGELOG, git tag (if git) written; Sources frozen back to no.
- [ ] Public launch only: real iPhone and Android check passed, provenance register signed off, launch checklist closed, GATE-OUTWARD passed.
- [ ] Report: verdict first, ids, Checked / Not checked, rollback command, waiting items.

## Handoff

- **STATUS:** Now › Live build (fp, id, URL, time), Sources frozen, Release owner; a Log entry per gate run and per deploy with Checked / Not checked / Rollback (site and code).
- **DECISIONS:** host choice, preview protection, embed options, baseline accepts, overrides of the gate, launch — each with the user's words.
- **CHANGELOG:** one player-facing entry per deployed build (`game-journal`).
- **TASTE:** anything the user rejects about the page, embed or launch flow.
- **Next:** fixes go back to the owning skill (`game-ux-ui`, `game-testing`, `game-performance`, `game-writing`) and return here for a new gate; after a public launch, `game-goal-metrics` reads the first numbers against the success metric.

## References

Every path inside these files is written from this skill's base directory, like the paths here.

- `references/hosting.md` — host comparison, recommendation logic, genre notes; open before the first release.
- `references/hosts/netlify.md` — the first adapter: setup, `_headers`, `deploy --no-build --json`, 401 checks, restore by deploy id.
- `references/hosts/itch-io.md` — page and embed options, limits, butler, rollback by re-push, storage on a shared domain.
- `references/hosts/other-hosts.md` — Cloudflare Pages, GitHub Pages, Vercel, web portals with SDK rules.
- `references/predeploy-gate.md` — config, smoke steps, running, reading the verdict, blind spots, conditional and early deploys.
- `references/flag-triage.md` — expected / artifact / defect and ⛔ GATE-BASELINE.
- `references/deploy-and-rollback.md` — release folder, upload estimate, records, site vs code rollback, several sessions.
- `references/post-deploy-and-devices.md` — live smoke, protected previews, real-phone check.
- `references/launch-and-provenance.md` — preview vs public, launch topics, release notes, provenance register.
- Scripts: `scripts/predeploy.sh` (the gate), `scripts/fingerprint.py` (source / build / diff), `scripts/smoke.mjs` (run / links / serve); each has `--help`.
- Shared core: `../game-studio/references/gates.md`, `studio-rules.md`, `evidence-and-reports.md`, `agents-and-budget.md` (machine etiquette); journal formats in `../game-journal/templates/`.
