# Tool facts (dated — verify live)

Facts measured in the source project or checked as of Dec 2026. Tools change; before relying on one, verify it with the command or page given.

| Tool | Fact | Verify |
|---|---|---|
| Playwright install | Browsers are separate downloads (`npx playwright install chromium webkit`); they live in the user cache (`~/Library/Caches/ms-playwright` on macOS, `~/.cache/ms-playwright` on Linux). A Firefox build is about 90 MB — ask before downloading. Scripts resolve Playwright from the game project (`npm i -D playwright`). | `npx playwright --version`; https://playwright.dev/docs/browsers |
| Playwright WebKit | The Safari engine, not the Safari app and not an iPhone: no iPhone memory caps, GPU-process behavior or audio unlock quirks. Desktop Safari accepts automation only after "Allow Remote Automation" is enabled. | https://playwright.dev/docs/browsers |
| Headless WebKit | Smooths canvas scaling itself; hid a pixelated blur that Chromium on a Retina screen showed. | Compare a 4× crop in a headed GPU browser |
| Headless Chromium | Renders in software without a GPU; the game's quality governor may drop to low. Never judge frame rate or GPU effects from it. | `chrome://gpu` in the same mode |
| `locator.click` | Waits for the element to be "stable"; an infinitely pulsing button times out (30 s default). Click at the bounding-box center with mouse events. | https://playwright.dev/docs/actionability |
| Role queries | Hidden screens keep their nodes in the DOM, so a first match may be invisible; segmented switches expose radio roles. | — |
| Touch emulation | `hasTouch` + `isMobile` (Chromium and WebKit; Firefox has no `isMobile`) make `pointer: coarse` and `hover: none` match. | https://playwright.dev/docs/emulation |
| Network throttling | Chromium only, through the DevTools protocol (`Network.emulateNetworkConditions`); the walker's `slow-3g` / `fast-3g` approximate the devtools presets. | https://chromedevtools.github.io/devtools-protocol/tot/Network/ |
| `navigator.webdriver` | `true` under Playwright in Chromium and WebKit; the game uses it as the "under automation, mute" switch. | `page.evaluate(() => navigator.webdriver)` |
| `context.route` | Answers outbound hosts with stubs so tests assert URLs and campaign tags without visiting them. | https://playwright.dev/docs/network |
| Hit testing | The pointer gets the control's box plus about 1 px, so controls 8 px apart measure about 7; integer probing from a fractional center inflates zones by 1–1.5 px. Find edges to 1/64 px when the number matters. | — |
| Text measurement | With line-height 1 the line box is shorter than the font box; comparing against the font box gave 51 false "clipped" lines of 70 in one window. Measure line rectangles (`Range.getClientRects`). | — |
| WebKit GPU helper (macOS) | Killing only the automation browser's `com.apple.WebKit.GPU` process (under Playwright's cache path) reproduces graphics-process loss deterministically. Never touch the user's browsers. | `pgrep -fl 'ms-playwright.*GPU'` |
| Desktop app preview pane | Child processes may not read the Documents folder (OS privacy); it may refuse `file://` pages and symlinks and block the clipboard; a hidden pane throttles animation frames to about 1 fps. Serve a synced copy over local HTTP and test timing headless. | — |
| Node canvas (Skia, no GPU) | Renders a scene at 3840×2160 headless; first frame 0.55–0.9 s, later frames hundredths of a second. | — |
| Pillow | `ImageChops.difference(a, b).getbbox()` on RGBA images reads only alpha, so opaque images always look identical. Use `tobytes()` or a max-channel mask; `visual_diff.py self-test` shows it. | `python3 visual_diff.py self-test` |
| Bundlers (esbuild and others) | Store typographic quotes and ellipses as `\uXXXX` escapes; a naive grep reports strings missing. | grep both forms |
| Headless simulation speed | About 0.1 s per battle; 200 runs in 20–30 s on one thread; up to 4 workers used. | `balance_sim.mjs` stderr timing |
| Binomial noise | About ±10 points near 50% at 100 runs, ±7 at 200. | The report's "Noise" line |
| macOS background jobs | A job started with shell `&` from the agent's shell ran at nice 5 and starved on a shared lock; use the harness's background mode. Battery power and sleep cause timeouts; a load average of 4–6 broke a real-time timing check even without the change. | `ps -axo pid,ni,stat,command`; `pmset -g log` |
