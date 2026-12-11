# Functionality — smoke, scenarios, engines, phones, network

Script: `../scripts/viewport_walk.mjs` (steps format in `layout-and-visual.md` §1 and the file header). Machine rules: `../../game-studio/references/agents-and-budget.md` §5.

## 1. Smoke

What it proves: the build loads, signals ready, renders, and throws nothing — in each engine and window that matters. What it does not prove: that any later screen works.

```sh
nice -n 15 node <skill-base>/scripts/viewport_walk.mjs walk --root . --url http://localhost:5173/ --only phone-s,laptop
nice -n 15 node <skill-base>/scripts/viewport_walk.mjs walk --root . --url http://localhost:5173/ --only phone-s,laptop --browser webkit
```
- Pass: `ready` in every viewport, 0 page errors, 0 console errors, 0 failed same-origin requests.
- Then look at every screenshot. Logic passes while the screen shows overlaps, missing fonts or blank text; the source project's click-through found a placeholder portrait, a background cache bug and text invisible only in WebKit this way.
- `--only` takes viewport ids (`phone-s`, `laptop` — the ids of `design/viewports.json`, or of the walk's built-in default when that file is missing) or `WxH`.
- The walk adds `?test=1` to the URL (the game installs `window.__game` only with it; `--no-test-param` opens the URL as given). No ready signal and no `window.__game`: the walker waits the full timeout after `load` and continues with URL-only steps; ask `game-build` for the contract (`../../game-engine/references/debug-contract.md`).
- Existing repository with no tests: run the smoke first, before any new feature, and record the result as the baseline state in STATUS.

## 2. Focused scenarios, one per change

Smoke reaches the first screen and stops; most regressions live in later levels, upgrades, end screens and interrupts. For each change, add a steps file under `game/tests/` that exercises exactly that feature through the real player path (menu → click → transitions → play), asserts its effect, and stays in the project. Examples: towers (build, two upgrades, a branch, part of a wave), waves (never two waves on the field; the breather starts when the field is clear), goal popups, the loss screen, every level from the menu, loading (percent only rises; quit mid-load; resize mid-load).

Before playing a seeded game (roguelite runs, random waves), fix the seed first so a re-run plays the same game: `{"action": "call", "method": "seed", "args": [1]}`. Drag-to-play games: use the `drag` step (`{"action": "drag", "from": {"text": "Lantern"}, "to": {"x": 0.42, "y": 0.55}, "steps": 12}`; touch windows send real touch moves in Chromium, WebKit falls back to the mouse and the step says so); if the game also supports tap-select then tap-target, test that path too.

Every step asserts what it did:
- **Precondition**: the target is visible and topmost at its center (`elementFromPoint`); the walker refuses to click a covered target. A touch test once "passed" while a start card covered its target; with a mouse the same step failed.
- **Effect**: `"expect": {"path": "screen", "equals": "night"}` (or any `state()` path) with a timeout; a missing effect fails the step and skips the rest of that viewport, because every later step would run one screen behind.
- **Count what ran**: a planned check that did not execute is a failure — the gate must fail when a step is missing (a keyboard-focus check was once silently skipped).
- Wait on state, never on fixed delays: the first card of a level arrived 3.2 s after the field appeared while the walk waited 2.7 s; its tap closed the card and the run went one screen behind.
- Pulsing or animated buttons: the walker clicks with mouse events at the box center (Playwright's `locator.click` waits for "stable" and times out on infinite pulses); hidden screens keep their buttons in the DOM, so target lookup is restricted to visible elements; segmented switches are radio roles.

Keep `game/tests/COVERAGE.md` (`../templates/coverage.md`): flow × scenario, gaps, the date of the last full new-game-to-final-screen run. In the source project that full run never happened in one session — schedule one bot-driven full run before each public release.

## 3. Two engines

Chromium and WebKit for every scenario: WebKit-only bugs never show in Chromium runs. Playwright's WebKit is the Safari engine, not the Safari app and not an iPhone: it misses mobile memory limits, GPU-process loss and audio unlock behavior. Desktop Safari accepts automation only after "Allow Remote Automation" is enabled in its Develop settings.

Firefox: add it only if the target players use it, and ask before downloading the browser build (about 90 MB; name, size and purpose in the question). Never let "Chromium + WebKit" read as full browser coverage.

## 4. Phones in emulation

`--viewport 667x375@2:touch` (or `touch: true` in the steps file) creates a touch context with `isMobile` in Chromium and WebKit, so `pointer: coarse` and `hover: none` queries answer like a phone. Check: orientation rules and the rotate overlay, tap targets and gaps (`layout-and-visual.md` §2), safe areas, text at the smallest window, that hints say "tap" on touch and "click" with a mouse (`game-writing` owns the helper).

## 5. Real devices (mandatory before a public launch)

Emulation and desktop WebKit miss GPU and audio behavior. In the source project no real iPhone was tested during the whole project — the biggest unverified risk at launch. Schedule (✅ CHECKPOINT for the user's time):
- one real iPhone with Safari (older is better: memory limits), one real Android phone with Chrome;
- a 5-minute checklist: open the link, play level 1 with sound on, tap every button on the title and result screens, rotate, switch apps and come back, lock and unlock the screen;
- the user reports what they saw; record it in the playtest report; list real-device coverage in every release note.

General practice: cloud device services (BrowserStack, LambdaTest, Sauce Labs) run real phones remotely if the user has no device; they cost money and accounts — ask, never sign up for the user.

## 6. Slow network

`--network slow-3g` or `fast-3g` (Chromium only; approximations of the browser devtools presets — adjust to the target players' networks). Assert: the loading screen appears quickly and shows real progress; the game becomes ready within the concept's patience budget; no request fails; the walk records `readyMs`. Loading budgets, compression and per-browser media formats → `game-performance`.

## 7. Outbound links and analytics

The walker answers every host other than the game with a stub and records the URL; `window.open` is replaced and recorded. Assert that each placement opens the right URL with the right campaign tags and that the game stays on its screen. Test visits with campaign tags pollute the analytics they were built to measure. Fonts or CDNs the game needs: `--allow-host`. Event assertions and the guarded real-click run: `../../game-goal-metrics/templates/instrumentation-snippets.md` §4. Delayed tutorial overlays: dismiss them in a loop until none appears for a few seconds, or clicks land on the dimmer.

## 8. Sound under automation

Automated browsers play sound through the user's speakers (in the source project, during the user's calls). Contract: Chromium runs with `--mute-audio`; WebKit has no such flag, so the game sets its master output gain to 0 when `navigator.webdriver` is true and keeps the audio graph, mute and volume logic alive so tests can read them. The walker also calls `settings.set("music", 0)` and `("sfx", 0)`. Never change the system volume. Tests assert audio state from `state()` (context state, track playing, suspended under error screens through taps and tab switches); the user judges sound by ear. Checklist: `../../game-audio/templates/integration-checklist.md`.

## 9. Production build

- One build for test and release: every build contains the debug API, and `window.__game` is installed only when the URL has `?test=1` (`../../game-engine/references/debug-contract.md`). The walk and `game-release`'s smoke add the parameter themselves, so late screens are reached through `goto` on the very build that ships.
- Play the release path by visible text and roles too (no `goto`), and check that the same URL without `?test=1` exposes no `window.__game` — `game-release`'s `smoke.mjs run --prod` does exactly that.
- Strings in a bundle: search raw and `\uXXXX`-escaped forms (bundlers escape typographic quotes and ellipses); verify runtime-assembled templates by rendering them, not by grep.
- The release-day gate (fingerprint, bundle hash, READY / NOT READY) is `game-release`'s; it calls this skill's walk.

## 10. Rare failures as deterministic tests

- **Graphics-process loss** (WebKit/Safari): on macOS, killing only the automation browser's GPU helper process (the one under Playwright's browser cache path — never the user's browsers) reproduces it; assert the message appears, fits, the game does not auto-reload, Reload returns to the same screen with all icons painted, and the console is clean. In the source project the message appeared in 0.2–1.3 s and reload took 0.1–0.5 s; with `game-performance`'s watchdog at its default interval expect up to about 2 s. The watchdog itself belongs to `game-performance`.
- **Audio**: drive the real path to gameplay and request every theme (served from file, HTTP 200, empty console).
- **Cutscene transitions**: capture frame by frame with a log of sound triggers, including skip clicks at several moments and reduced motion; this caught an element sliding in half a second early and a sound playing twice.

## 11. Crashes and the ops log

Log every process you kill or restart (time, PID, why). The walker records page crashes and browser disconnects with timestamps. Before filing a crash, correlate it with the ops log: two "WebKit crashes" in a playtest happened one second after the agent killed noisy test browsers.

## 12. Accessibility smoke

General practice (not from the source project): the walker checks that the first Tab lands on a menu button when you add `{"action": "key", "key": "Tab", "expectFocus": "button"}`. Ask the user whether color-blind-safe signals and a reduced-motion path matter for the target players; if yes, add a reduced-motion run (`page.emulateMedia({ reducedMotion: "reduce" })` in a custom scenario) and a grayscale screenshot review. For DOM-heavy menus, axe-core in a custom scenario finds missing labels and contrast problems; canvas-drawn UI needs the manual checks in `game-ux-ui`.
