# Public launch checklist — build `<fp12>` — <host> — <YYYY-MM-DD>

> Preview → public is publishing: ⛔ GATE-OUTWARD (exact page text, images, destination, visibility) on top of this build's ⛔ GATE-DEPLOY. Fill this copy, save it as reviews/YYYY-MM-DD_launch-checklist.md, and show the open items to the user. An item is closed only with evidence (path, URL, command output) or the user's words.

## Build and gate
- [ ] Gate READY on `<fp12>` — reviews/<…>_predeploy-<fp8>.md
- [ ] Deployed build = tested build (served bytes matched: <n> files) — reviews/<…>_live-smoke-<fp8>/report.md
- [ ] Real iPhone and real Android check passed on this build — reviews/<…>_device-check.md
- [ ] Previous public build archived and its rollback command in RELEASES (first launch: "none — preview only")

## Visibility and indexing
- [ ] `noindex` removed: `_headers.launch` in the release folder (own host) — checked live with `curl -sI <url> | grep -i x-robots` (empty)
- [ ] Password removed or page set to Public — done by the user, or on the user's named instruction
- [ ] The permanent URL works without login on a phone that never logged in to the host (no hosting toolbar over the game's corners)

## Page and sharing
- [ ] `<title>` and meta description final (game-writing)
- [ ] Favicon and app icons present
- [ ] Social preview image: absolute https URL, about 1200×630, shows the game (checked with a link preview)
- [ ] Store images (SKILL step 10.0): screenshots, GIFs and trailer captured from the game (walk frames or a recording), never generated; cover art, if generated, through `game-asset-generation` (GATE-SPEND, prompting guide opened first); title and text composed by code over the art
- [ ] Store page: cover, 3–5 screenshots at real size, short description, tags, genre, controls, supported devices (itch.io: Kind HTML, embed options, Mobile friendly as decided)
- [ ] Page text approved word for word — ⛔ GATE-OUTWARD, D-<NNN>

## Links, analytics, privacy
- [ ] Outbound links tagged per placement and tested by stub (game-goal-metrics) — list in smoke report
- [ ] Analytics: <none | provider> with the consent model in design/goal.md; test traffic excluded
- [ ] Privacy note present if anything beyond the game's own save is collected
- [ ] Storage keys namespaced with the game id; no key renamed since the last public build

## Credits and provenance
- [ ] Credits screen matches what ships (fonts, music and SFX sources, libraries, people)
- [ ] License files for third-party fonts and code shipped with the build
- [ ] Provenance register generated from the tested build and signed off by the user — reviews/<…>_asset-provenance.md (`none` rows explained by the user)

## Security basics
- [ ] No keys, tokens or private URLs in the bundle (`grep -rIE "sk-|api[_-]?key|token=|secret" <build>` reviewed)
- [ ] HTTPS active on the final domain (custom domain: DNS done by the user, certificate shows active)
- [ ] If a Content-Security-Policy is added: production smoke passed with it

## After the switch
- [ ] Live smoke on the public URL (no password): PASS
- [ ] RELEASES entry "public launch", STATUS Live build, CHANGELOG entry
- [ ] The user told where the game is live and how to roll back

Example (fictional): Fog Watch launches on itch.io — noindex does not apply (itch.io controls indexing; the page visibility switch is the launch), so that item is marked "n/a — itch.io page".
