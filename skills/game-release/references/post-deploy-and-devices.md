# After the upload: production smoke and real devices

`<skill-base>` is the game-release base directory.

## 1. Production smoke (minutes after every deploy)

A deployed site can differ from the tested folder: wrong folder uploaded, a host config that drops headers, a CDN serving an old file, an injected snippet that throws. Check from outside:

```sh
nice -n 15 node <skill-base>/scripts/smoke.mjs run --root . --url <live URL> --prod \
  --manifest "$OUT/release-manifest.json" --steps game/tests/smoke-steps.json \
  --browser chromium --browser webkit --viewport 1300x750@2 --viewport 844x390@3:touch \
  --out reviews/$(date +%Y-%m-%d)_live-smoke-<fp8>
```
- `--manifest` compares the sha256 of every file the game loads with the tested build: "N matched, 0 differ" is the proof that the site serves what passed the gate. HTML that differs is listed separately (hosts may inject snippets) — open it and say what was injected.
- Every request to another host is stubbed and recorded; the report lists the outbound URLs the game tried to open. Tests must never visit real outbound links: campaign tags would count test visits as players.
- A click whose target was covered, hidden or off-screen fails — on touch as well as with a mouse. In the source project a touch test "passed" while a start card covered its target; with a mouse the same step failed. A test that could not have exercised its target is a failure.
- The production build must not expose the debug API (`--prod` asserts `window.__game` is undefined).
- Password-protected previews: the run stops with "401 — protected". Prove the wall instead (each URL must answer 401: the page, the main bundle, the permanent deploy URL) and list "the game behind the password" under Not verified live.
- itch.io: the game runs in an iframe on a CDN domain; see `references/hosts/itch-io.md` §4.

Then tell the user to reload any open tab of the game: an open tab keeps the previous build (in the source project the user saw an old title screen after a deploy for this reason).

## 2. What the release record lists as "not verified live"

Always some of: sound by ear; real iPhone; real Android; the game behind the password; headers on a protected preview (the user can check them in an authenticated browser: DevTools › Network › the file › Headers); outbound link targets; smoothness. Never write "verified" for anything on this list.

## 3. Real iPhone and real Android — mandatory before a public launch

Simulators, device emulation and desktop WebKit miss exactly what breaks on phones: the GPU process being killed under memory pressure (a black or frozen canvas), audio that stays silent until a tap or after the app is backgrounded, notches and safe areas covering controls, the browser's own toolbars changing the viewport, touch timing, and heat. The source project never tested a real iPhone during the whole multi-week project; it was the biggest unverified risk at every release, and GPU-process loss could only be reproduced by killing a process on a desktop. Do not repeat that.

- Ask once (✅ CHECKPOINT): which phones the user (or a friend) can use — at least one iPhone with Safari and one Android phone with Chrome; an older model is more useful than the newest.
- Give the user `templates/device-check.md` (5–10 minutes per phone, sound on) and the preview link. The user plays; the agent never asks for the preview password in chat.
- Record the answers verbatim in `reviews/YYYY-MM-DD_device-check.md` (from the template) and summarize in the release record. A failure is a defect: fix → gate → deploy.
- Real-device testing services (cloud device farms) can stand in when the user has no device, but they still miss heat and real audio routes; say so. Using one is the user's account decision.
- After a risky release (renderer, audio, loading changes) ask for a phone check again, even for a preview.

## 4. Genre notes

- **Fast action, rhythm, platformers:** add "input latency feels right" and "no dropped jumps on touch" to the phone check; it is a feel judgment only a person makes.
- **Long sessions (idle, narrative):** ask the user to background the browser for a minute and return — audio, timers and saves must resume.
- **3D or large WebGL builds:** ask for a first-load time on a mobile connection and whether the phone got hot within 10 minutes.
