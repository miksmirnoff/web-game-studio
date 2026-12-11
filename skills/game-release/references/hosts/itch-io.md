# itch.io adapter

General practice (not from the source project), checked as of Dec 2026 against https://itch.io/docs/creators/html5 and https://itch.io/docs/butler/pushing.html — verify live before quoting a limit. `<skill-base>` is the game-release base directory.

## 1. Page setup (the user's account, the user's clicks)

- The user creates the project page (Dashboard › Create new project), sets **Kind of project: HTML**, and keeps it **Draft** (only the user sees it) or **Restricted** with a password the user types, until launch. The agent never types the password.
- Upload via butler (below) or the page's upload field; after the first upload the user ticks **This file will be played in the browser** on it.
- Embed options to decide with the user (✅ CHECKPOINT, record in DECISIONS):
  - **Embed in page** with a viewport size (e.g. 1280×720 for a 16:9 desktop layout), or **Click to launch in fullscreen** (no size; the game must adapt to any window — the right choice when the game has phone layouts).
  - **Mobile friendly** (+ orientation): on phones itch.io always launches fullscreen on click; without this tick, players see a "may not work" warning.
  - **Automatically start on page load** vs click-to-play: auto-start may leave audio muted until the first tap in some browsers; click-to-play is the default and the safer choice.
  - **Fullscreen button**: itch.io adds one if the game has none.
  - **SharedArrayBuffer support**: only when the build needs threads (some Godot 4 and Unity exports). It sets cross-origin isolation headers on the game frame; third-party embeds of the game may then fail to load. Leave it off unless the build fails without it.
- Example (fictional): Fog Watch uses Click to launch in fullscreen, Mobile friendly (landscape), click-to-play, no SharedArrayBuffer; the page stays Restricted until the launch checklist passes.

## 2. Limits and serving rules (as of Dec 2026)

| Rule | Value | Checked by |
|---|---|---|
| `index.html` in the upload | required | `smoke.mjs links --host itch` |
| Files after extraction | ≤ 1,000 | `links --host itch` |
| Total extracted size | ≤ 500 MB | `links --host itch` |
| One extracted file | ≤ 200 MB | `links --host itch` |
| Path length | ≤ 240 characters | `links --host itch` |
| File names | case-sensitive; UTF-8 | `links` (case mismatch), local `serve` (case-strict) |
| Paths starting with `/` | fail: the game is served from a subfolder of the CDN | `links --host itch` (error) |
| Requests for paths ending in `/` | 403 | `links --host itch` (error) |
| Other domains | HTTPS only | `links` (plain http is an error) |
| Compression | `html js css svg wasm wav glb pck` gzipped automatically; `.br` treated as Brotli | — |
| Archive format | ZIP only (or one self-contained `.html`) | — |

- Keyboard games in the embedded player: the iframe gets keys only after a click, and arrows and Space scroll the itch page unless the game calls `preventDefault` on them during play (../../../game-ux-ui/references/viewports-and-touch.md §9). Give the canvas focus on the first click and test in the embed, not only in fullscreen.

## 3. Upload with butler (tested bytes, one channel)

- ✅ CHECKPOINT before the download: name (butler, itch.io's upload tool), size (one zipped command-line binary; read the size on the download page and say it), source (https://itchio.itch.io/butler, or the fixed URL https://broth.itch.zone/butler for automation; install steps: https://itch.io/docs/butler/installing.html, checked Dec 2026), and that it is a dev-only tool that never ships with the game. Alternative without a download: the itch app's built-in push interface, or the zip upload below. Login is the user's action (`butler login` opens a browser); for automation the user provides `BUTLER_API_KEY` in their environment. Never print it.
- Push the release folder, not a rebuild:
  ```sh
  butler push "$REL" <user>/<game>:html5 --userversion "<version>-<fp12>" --dry-run   # lists files; no upload
  butler push "$REL" <user>/<game>:html5 --userversion "<version>-<fp12>"
  butler status <user>/<game>:html5        # build id and state; record the build id in RELEASES
  ```
- butler diffs each push against the previous build of the channel and uploads only the patch; the patch goes live immediately (an optimized patch replaces it later). Use one channel name for the web build (`html5`) forever; a new channel is a new upload slot the user must mark as playable in the browser again.
- If butler is not wanted, the user uploads `game-<fp12>.zip` made from the release folder with `index.html` at the zip root: `(cd "$REL" && zip -r -X "$OUT/game-<fp12>.zip" .)`. Record the zip's sha256 in RELEASES.

## 4. Verify and roll back

- The game runs inside an iframe on an itch.io CDN domain. Post-deploy smoke against the page URL tests itch.io's page, not your game; run `smoke.mjs run --root . --url <the iframe's src URL>` only if the user shares it, otherwise ask the user to play the Draft/Restricted page once on a phone and a desktop. On a Restricted page the content is behind the user's password: list "game on the live page" under Not verified live.
- Outbound links: inside the iframe, links must open a new tab (`target="_blank"` / `window.open`); a link that navigates the frame replaces the game. The smoke steps assert `{"expect": {"opened": "<host>"}}`.
- Rollback: butler has no "restore an older build" command (as of Dec 2026 — verify in the butler docs). Push the archived release folder of the previous build again (`game/releases/<date>_<fp12>.zip`, unzip to a scratch folder first) with its own `--userversion`. It gets a new build id; the bytes are the old ones. Ask ⛔ GATE-DEPLOY first, naming the build you restore and what players lose.

## 5. Saves and storage on itch.io

- Player reports describe browser storage as shared between itch.io HTML games served from the same CDN domain (community threads, not official docs). Prefix every storage key with the game's id (`fogwatch.save.v1`), never clear all storage, and never rename a key after launch (renaming loses saves).
- Storage can be blocked inside the iframe when the browser blocks third-party storage (reported on iPad Safari and in Chrome with third-party cookies blocked). Wrap storage access in try/catch and let the game run without saving, with a one-line notice.

## 6. Public launch on itch.io

Visibility **Public** is a ⛔ GATE-OUTWARD action (the page text, cover image, screenshots, tags and price are public content): show the exact page text and the switch, and wait for the yes. The user flips the switch or tells the agent to; record the words. Then run the launch checklist (`references/launch-and-provenance.md`).
