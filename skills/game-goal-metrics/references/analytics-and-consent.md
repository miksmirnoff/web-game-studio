# Analytics events, tools and consent

Open this in the closing pass (step 10 of the skill). Most of this file is general practice (not from the source project), researched as of Dec 2026; vendor facts drift — verify them live in the vendor's docs before the user decides. The source project tracked outbound clicks with tags but had no in-game event analytics; its lessons here are the link tags, the stubbed tests and "do not let the goal arrive late".

Fog Watch, used in examples here, is the plugin's fictional running example: copy the format, never its names, lines or numbers into the user's documents.

## Measure few things, coarsely

The game needs only the events that compute the success metric and explain it. Every extra event is code to test, a privacy question and dashboard noise.

| Event | Fires when | Properties (numbers, booleans or fixed values only) | Answers |
|---|---|---|---|
| `game_open` | the first screen is interactive (the debug contract's ready signal) | `build` (short fingerprint), `input` touch/mouse, `viewport` phone/tablet/desktop, `host` own/itch/portal | How many sessions, on which devices |
| `level_start` | a level begins | `level_id`, `attempt` 1/2/3/4+ | Funnel entry per level |
| `level_complete` | a level is won | `level_id`, `time_s` in 30 s buckets, `attempt` | Completion rate, time per level |
| `level_fail` | a level is lost or quit | `level_id`, `time_s`, `attempt`, `reason` from a fixed list (e.g. `lives`, `timer`, `quit`) | Where players fail and how fast |
| `session_end` | first time the tab is hidden (`visibilitychange` → hidden) | `last_screen`, `level_id` or `none`, `played_s` in 60 s buckets | Drop-off screen, session length |
| `cta_click` | an outbound link actually opens | `placement` | Which moment drives visits |

Optional, add only with a reason: `tutorial_complete`, `loading_done` with `load_ms` bucket (hand-off to `game-performance`: loading drop-off matters for big 3D games), `gfx_lost` (how often the WebKit graphics-loss watchdog fires — `game-performance`), `game_complete`.

Rules:

- Names `snake_case`, ≤ 40 characters; properties ≤ 25 per event, values ≤ 100 characters (GA4's limits as of Dec 2026; the strictest of the common tools).
- **Never** send names, emails, free text typed by the player, account or device ids, precise timestamps per player, or anything that identifies a person. Plausible's own guidance says custom properties are for broad, non-identifying labels.
- Bucket numbers (time, attempts) so reports stay readable and nothing is a fingerprint.
- `level_id` comes from level data (`night-1`, `w1-3`), never from display text that may be renamed.
- One adapter function `track(name, props)` for the whole game; it never throws, sends nothing under automation (`navigator.webdriver === true` or `?noanalytics`), and keeps the last 50 events in memory exposed as `window.__game.state().analytics` so tests can assert them. Code: `templates/instrumentation-snippets.md` §1.
- Drop-off = the share of `session_end` events per `last_screen`. Level completion rate = `level_complete` / `level_start` for the same `level_id` and period. `visibilitychange` → hidden is the last event mobile browsers reliably deliver; `unload` and often `pagehide` never arrive on phones.

## Tool options (as of Dec 2026 — verify live)

Recommend one, with the reason; the user decides and the decision goes to DECISIONS with the user's words. The vendor's plan or price is the user's business: state one relevant fact with its source, never make it a blocker.

| Option | What you get | Custom events | Cookies / identifiers (vendor docs) | Good for |
|---|---|---|---|---|
| Host dashboard only (itch.io) | Views, browser plays, referrers; no per-level data | none | none set by the game | Portfolio and fun goals where the metric is plays or comments |
| Plausible (cloud or self-hosted Community Edition) | Visits, sources, UTM tags, goals, funnels | `plausible(name, { props })`; up to 30 props per event, names ≤ 300 chars, values ≤ 2000 chars, scalar values; custom properties are a Business-plan feature per its docs | Its data policy says no cookies and no consent banner needed for its analytics | Brand and leads goals with a site; simple privacy posture |
| Umami (cloud or self-hosted) | Visits, sources, UTM tags, custom events | `umami.track(name, data)`; strings ≤ 500 chars, ≤ 50 properties | Its docs say sessions are grouped "without cookies" by hashing site id, IP, user agent and a salt that rotates monthly; IPs are not stored as a field | Same as Plausible; self-hosting is easy |
| GA4 with consent mode v2 | Full funnels, audiences, built-in games reports for recommended events | `gtag('event', …)`; recommended game events `level_start` (`level_name`), `level_end` (`level_name`, `success`), `post_score`, `tutorial_begin`, `tutorial_complete`, `select_content` | Sets cookies when consent is granted; default must be set before tags load: `ad_storage`, `ad_user_data`, `ad_personalization`, `analytics_storage` = `denied`, then `update` on the player's choice | Teams that already run GA4 on the brand's site; needs a consent banner for EU/UK players |
| Portal SDK analytics (Poki, CrazyGames) | Whatever the portal reports | via the SDK | portal's own | Games on portals: Poki blocks external requests by default and does not approve Google Analytics |

Map our names to GA4 recommended events so its games reports fill (`level_complete` → `level_end` with `success: true`; `level_fail` → `level_end` with `success: false`; `cta_click` → `select_content` with `content_type: "cta"`). Avoid naming a custom event `session_start`: GA4 collects it automatically.

How to verify a fact live: open the vendor's docs page for custom events and for privacy/data policy (Plausible: plausible.io/docs; Umami: docs.umami.is; GA4: developers.google.com/tag-platform/security/guides/consent and the GA4 events reference); install the tag on a test build and watch one event arrive in the real-time view.

## Consent — where it is required (general practice; not legal advice)

- **EU/EEA and UK:** storing or reading information on the player's device needs consent unless it is strictly necessary for the service the player asked for (ePrivacy rules, UK PECR). A save game in `localStorage` is needed for the game; analytics cookies are not. Cookieless tools reduce this, but personal-data rules (GDPR, UK GDPR) still cover IP processing — the vendors' "no banner needed" statements are their own position.
- **GA4 in the EU/UK:** show a consent prompt before analytics storage; default `denied`; `update` to `granted` only on the player's choice; offer the same choice again in settings. A consent prompt is a new screen → `GATE-SCOPE` with `game-ux-ui`.
- **Children:** if players under 13 are plausible (a casual 10+ audience, a school game), do not use tracking that identifies or profiles players; prefer the host dashboard or an aggregate cookieless tool, or no analytics. US COPPA and the UK Age Appropriate Design Code apply to services likely to be used by children.
- **Brand or leads games for UK/EU audiences:** write a short privacy text (what is collected, by which tool, why, how to opt out) and recommend that the user shows it to a lawyer. Do not write legal conclusions.
- **Portals:** Poki requires an in-game link to a hosted privacy policy when an approved external service is used; CrazyGames asks for a notice to new players when collecting personal data beyond its SDK.

Record the result in goal §9: what is stored on the device, which tool, consent approach, where the privacy text is shown, and whether a lawyer review is recommended or done. The privacy text and any consent prompt text go through `GATE-OUTWARD`.

## Verify the instrumentation

1. In a test run (automation on), play level 1 to a win and a loss; read `__game.state().analytics`: each planned event appears once with the planned properties; nothing went to the network (all external hosts answered by the test).
2. `python3 <skill-base>/scripts/utm_links.py --root . check --config design/links.json game/src` passes.
3. After the first deploy, the user plays once from a normal browser (no automation, consent granted if needed) and confirms the events in the tool's real-time view. Record "seen in dashboard" or "not checked" in goal §12.
4. Remove debug filters before release: `?noanalytics` stays (it is for tests), but no test property values ship.

## Genre notes

| Genre | `level_id` | Extra event worth having | Key diagnostic |
|---|---|---|---|
| Tower defense (Fog Watch) | `night-1` … `night-6` | none | night-1 completion rate |
| Platformer | `w1-3` (world-level) | `checkpoint` with id (sparingly) | deaths per level from `level_fail` count |
| Puzzle | `pack-a-07` | `hint_used` (count only) | completion rate per puzzle; hint share |
| Runner / arcade | none — use `run_start` / `run_end` with `score_bucket`, `distance_bucket` | none | share of players who start a third run |
| Idle / clicker | milestone ids | `milestone` | sessions per player needs a return signal; without cookies, use the host's or tool's returning-visitor estimate and say it is approximate |
| Narrative | `chapter-2` | `choice` with a fixed choice id (never the text) | chapter completion |
| 3D | as genre | `loading_done` with `load_ms` bucket | loading drop-off (`session_end` with `last_screen: loading`) |
