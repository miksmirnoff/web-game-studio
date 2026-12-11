# Instrumentation snippets — links, analytics, mis-tap guard, test stubs

<!-- Hand these to the building agent (game-build) with design/goal.md. Adapt names to the engine; keep the behavior.
TypeScript shown; plain JavaScript works the same without the types. The link module itself is generated:
  python3 <game-goal-metrics>/scripts/utm_links.py --root . build --config design/links.json --format ts --out game/src/links.ts -->

## 1. Analytics adapter — `game/src/analytics.ts`

One function `track()` for the whole game. It never throws, never sends under automation, and keeps the last 50 events in memory for tests.

```ts
export type EventName =
  | "game_open" | "level_start" | "level_complete" | "level_fail"
  | "session_end" | "cta_click";            // add optional events here, nowhere else
type Props = Record<string, string | number | boolean>;

// one build for every host: pick per-host settings at runtime, e.g. from location.hostname (links-and-cta.md)
// "none" | "plausible" | "umami" | "ga4"
export const ANALYTICS_PROVIDER: string = "none";
// true only for tools that set cookies or identifiers (e.g. GA4 in the EU/UK)
export const NEEDS_CONSENT = false;

const log: { name: string; props: Props; t: number }[] = [];
const automated =
  (typeof navigator !== "undefined" && navigator.webdriver === true) ||
  new URLSearchParams(location.search).has("noanalytics");
let consent: "granted" | "denied" = NEEDS_CONSENT ? "denied" : "granted";

export function setConsent(granted: boolean): void {
  consent = granted ? "granted" : "denied";
  const w = window as any;
  if (ANALYTICS_PROVIDER === "ga4" && typeof w.gtag === "function") {
    w.gtag("consent", "update", { analytics_storage: consent });
  }
}

export function track(name: EventName, props: Props = {}): void {
  log.push({ name, props, t: Math.round(performance.now()) });
  if (log.length > 50) log.shift();
  if (automated || consent !== "granted" || ANALYTICS_PROVIDER === "none") return;
  try {
    const w = window as any;
    if (ANALYTICS_PROVIDER === "plausible") w.plausible?.(name, { props });
    else if (ANALYTICS_PROVIDER === "umami") w.umami?.track(name, props);
    else if (ANALYTICS_PROVIDER === "ga4") w.gtag?.("event", ga4Name(name, props), ga4Props(name, props));
  } catch {
    /* analytics must never break the game */
  }
}

export function analyticsLog() { return log.slice(); }   // expose as __game.state().analytics

function ga4Name(name: EventName, _p: Props): string {
  if (name === "level_complete" || name === "level_fail") return "level_end";
  if (name === "cta_click") return "select_content";
  if (name === "session_end") return "session_end_game";   // session_start/session_end-like names are reserved or automatic in GA4
  return name;
}
function ga4Props(name: EventName, p: Props): Props {
  if (name === "level_start") return { level_name: String(p.level_id), ...p };
  if (name === "level_complete") return { level_name: String(p.level_id), success: true, ...p };
  if (name === "level_fail") return { level_name: String(p.level_id), success: false, ...p };
  if (name === "cta_click") return { content_type: "cta", content_id: String(p.placement) };
  return p;
}

// Buckets keep numbers coarse (privacy and readable reports).
export const bucket = (seconds: number, step = 30) => Math.floor(seconds / step) * step;
export const attemptBucket = (n: number) => (n >= 4 ? "4+" : String(n));
```

Session end, sent once:

```ts
let ended = false;
document.addEventListener("visibilitychange", () => {
  if (document.visibilityState === "hidden" && !ended) {
    ended = true;
    track("session_end", { last_screen: currentScreenId(), level_id: currentLevelId() ?? "none",
                           played_s: bucket(playedSeconds(), 60) });
  }
});
```

`visibilitychange` to hidden is the last event a mobile browser reliably fires; `pagehide` and `unload` often never arrive on phones (general practice).

## 2. Provider tags (load only the one chosen; as of Dec 2026 — verify the snippet in the vendor's docs)

- Plausible: the site-specific script from the Plausible dashboard; custom events via `plausible(name, { props })`.
- Umami: the script with `data-website-id` from the Umami dashboard; custom events via `umami.track(name, data)`.
- GA4 with consent mode: set the default **before** the Google tag loads.

```html
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('consent', 'default', {
    ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied',
    analytics_storage: 'denied', wait_for_update: 500
  });
</script>
<!-- then the gtag.js snippet from the GA4 property -->
```

## 3. Outbound link with mis-tap guard

```css
/* Small brand marks near game controls: links only under a fine pointer (mouse). */
.brand-mark a { pointer-events: none; }
@media (hover: hover) and (pointer: fine) {
  .brand-mark a { pointer-events: auto; }
}
/* Real link targets: at least 44 px tall and wide; extend the hit area without moving the art. */
.cta-link { position: relative; min-width: 44px; min-height: 44px; }
.cta-link::after { content: ""; position: absolute; inset: -6px; }
```

```ts
import { siteUrl, openSite, TOUCH_BEHAVIOUR, type Placement } from "./links";
import { track } from "./analytics";

export function wireLink(el: HTMLElement, placement: Placement): void {
  const href = siteUrl(placement);
  if (!href) { el.hidden = true; return; }               // no URL yet → no dead button
  if (el instanceof HTMLAnchorElement) { el.href = href; el.target = "_blank"; el.rel = "noopener"; }
  el.addEventListener("click", (e) => {
    e.preventDefault(); e.stopPropagation();              // the tap never reaches the game
    const coarse = matchMedia("(pointer: coarse)").matches;
    if (coarse && TOUCH_BEHAVIOUR[placement] !== "link") return;   // inert or pass-through under a finger
    if (openSite(placement)) track("cta_click", { placement });
  });
}

// Pause when the player leaves the tab (link opened, app switched).
document.addEventListener("visibilitychange", () => {
  if (document.visibilityState === "hidden") pauseGame();
});
```

For `pass-through` placements in cutscenes, do not stop propagation under a coarse pointer: let the tap advance the scene. Put menu buttons before the brand link in the DOM so the first Tab lands on the primary action.

## 4. Test stubs (Playwright; the test runner belongs to game-testing)

```js
// Answer every request that is not the game itself; nothing leaves the test.
const gameHost = new URL(BASE_URL).host;
await context.route((url) => url.host !== gameHost, (route) =>
  route.fulfill({ status: 200, contentType: "text/html", body: "<title>stub</title>" }));

// Record window.open instead of opening tabs.
await context.addInitScript(() => {
  window.__opened = [];
  window.open = (u) => { window.__opened.push(String(u)); return null; };
});

// After clicking a placement:
const opened = await page.evaluate(() => window.__opened);
const events = await page.evaluate(() => window.__game?.state().analytics ?? []);
```

Guarded real-click run (once per release, no `window.open` stub, the route stub stays):

```js
const [tab] = await Promise.all([context.waitForEvent("page"), page.click('[data-placement="final-card"]')]);
// assert tab.url() has utm_content=final-card; assert the game page is still on the ending screen and paused
```

Touch run: create the context with `hasTouch: true, isMobile: true` (Playwright then answers `pointer: coarse`), tap with `page.touchscreen.tap(x, y)`, and assert that inert plates open nothing.

Gap check, in the page:

```js
const gap = (a, b) => { const r = a.getBoundingClientRect(), s = b.getBoundingClientRect();
  const dx = Math.max(0, s.left - r.right, r.left - s.right);
  const dy = Math.max(0, s.top - r.bottom, r.top - s.bottom);
  return Math.hypot(dx, dy); };
// for every link: min gap to any primary button; flag < 20 px (error < 12 px) under coarse pointers
```
