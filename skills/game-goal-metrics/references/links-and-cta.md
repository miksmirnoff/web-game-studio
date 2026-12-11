# Calls to action, tracked links and mis-tap protection

Open this in the closing pass (steps 7–9 of the skill), and whenever a screen with a link changes.

Fog Watch, used in examples here, is the plugin's fictional running example: copy the format, never its names, lines or numbers into the user's documents.

## Where calls to action go

Result screens are the highest-attention moments that do not interrupt play. Put calls to action at natural pauses:

| Moment | Use | Fog Watch |
|---|---|---|
| After a win (result card) | Compact link card under the primary "Continue" button; never the primary button itself | Not used (portfolio goal keeps result screens clean) |
| After a loss | Only at density 3; the retry button stays primary and first | Not used |
| Final card (after the last level) | The main call to action | "More games by the creator" |
| Authors dialog | Creator link, optional "make your own" CTA | Creator's portfolio link |
| Title screen | Small creator or brand mark; menu buttons first in tab order | Creator mark, a link only under a mouse |
| During play, pause menu, loading screens | **Never** | — |

- A CTA is rendered **only when its URL exists**. An empty URL hides the element; a dead button is a broken promise to exactly the players the game wants to convert. The generated `siteUrl()` returns `null` while `base_url` is empty.
- One primary action per screen. The CTA never outranks "Continue" or "Retry" (button ranks are owned by `game-ux-ui`).
- Text: a verb plus a destination, in the game's letter-case register; see `brand-layer.md` for labels next to logos.

## One link builder, one tag set

Every outbound link is built by one function from one config, so tags change in one place and tests can check them.

```
https://<site>/<path>?utm_source=<game-slug>&utm_medium=game[&utm_campaign=<named by the user>]&utm_content=<placement>
```

| Tag | Value | Rule |
|---|---|---|
| `utm_source` | the game's slug, e.g. `fog-watch` | Lowercase; changes only on a rename (then the old slug goes to `old_sources`) |
| `utm_medium` | `game` | Fixed for every link from inside a game |
| `utm_campaign` | empty until the user names it | Never invented. While empty it is **omitted** from the URL, not sent as a placeholder. Propose (do not set) a campaign shared across the creator's games so a second game adds up under it; the source project's creator chose a campaign named for the line of work |
| `utm_content` | the placement id | One per placement: `title-logo`, `win-card`, `loss-card`, `final-card`, `authors-link`, `hud-mark`, `corner-mark` |

Why: untracked early traffic is lost for attribution, and per-placement tags show which moment actually drives visits — the business reason a promotional game exists. Scattered hard-coded URLs drift: when the source game was renamed, the source tag changed and the link tests had to change with it. The source project ended with 8 tagged placements.

### Procedure with the script

1. Copy `templates/links.example.json` to `design/links.json`; fill `base_url` (the one site the user names; `""` if none yet), `source`, the placements from goal §5–7. Leave `campaign` empty unless the user named one.
2. `python3 <skill-base>/scripts/utm_links.py --root . build --config design/links.json` — paste the table into goal §6 and show it to the user.
3. `python3 <skill-base>/scripts/utm_links.py --root . build --config design/links.json --format ts --out game/src/links.ts` — the building agent wires `siteUrl(placement)` / `openSite(placement)` into the screens (`game-build`; adapt the path to the project). The script refuses to overwrite a file it did not generate.
4. `python3 <skill-base>/scripts/utm_links.py --root . check --config design/links.json game/src` — exit 1 on any untagged site link, wrong source/medium, invented campaign, unknown placement, or an old slug after a rename. Warnings list hard-coded tagged URLs that should go through `siteUrl()`. Run it again before the lock and before each release.
5. `python3 <skill-base>/scripts/utm_links.py parse "<url>"` — decode a link copied from the live game or a report.

Links to the host's own pages (the itch.io page, a portal profile) usually need no tags: the host's dashboard already shows referrers. Tag every link that leads to a site where the user reads analytics.

## Touch: small plates near buttons are not links

On a phone the source game's corner brand plate sat 6–7 px under "Start" and 16–18 px under "Go"; a later audit found it 5 px from "Go" under a mouse too. A mis-tap would leave the game — mid-battle at worst — which loses the player and records a visit that never happened. The plate was moved to 28–37 px away, and the title logo's hit zone was raised from 24 to 45 px.

| Rule | How |
|---|---|
| Under a finger, links live only on dedicated cards and the title logo | `touch: link` in `design/links.json` |
| Small marks near game controls are inert under a finger | `touch: inert`; CSS `pointer-events` only under `(hover: hover) and (pointer: fine)` |
| In cutscenes a tap on a plate advances the scene | `touch: pass-through`; do not stop propagation under a coarse pointer |
| Real link targets ≥ 44 px; ≥ 20 px from any primary control (never below 12 px) — under a mouse too | extend hit areas with a pseudo-element; measure per window and per pointer type |
| Links open a new tab and stop the event | `window.open(href, "_blank", "noopener")`, `stopPropagation()` |
| The game pauses when the tab is hidden | `visibilitychange` → pause; audio does not resume by itself on return |
| The first Tab lands on the primary button, not a link | menus before decorative or outbound links in the DOM; visual order from CSS |

Measure the gap from every link to every primary control at each window in `design/viewports.json` (smallest first, e.g. 667×375 and 844×390 landscape phones) after every layout change. Playwright's phone emulation (`hasTouch`, `isMobile`) answers `pointer` and `hover` media queries as a touch device would. Code for all of this: `templates/instrumentation-snippets.md` §3–4. The viewport walk and link tests run in `game-testing`; the UI rules live in `game-ux-ui`.

## Hosts and portals (as of Dec 2026 — verify live before release)

| Host | Links | Analytics inside the game | Check |
|---|---|---|---|
| Own site | Anything; the site's privacy text covers the game | Any tool | — |
| itch.io | Outbound links allowed; the HTML game runs inside an iframe served from an itch-owned domain, so in-game analytics see that host | Built-in dashboard: page views, browser plays (clicks on "Run game"), referrers. Community reports say plays inside embeds on other sites are not counted | Upload a test build and click each link once in a normal browser: new tab opens? |
| Poki | External requests blocked by default; each external URL needs review and approval; outgoing links are expected to be removed | Google Analytics cannot be approved; other providers case by case; an external service needs an in-game link to a hosted privacy policy | developers.poki.com → external resources policy |
| CrazyGames | No cross-promotion links; allowed: privacy/terms, community links or a developer site on the menu if not the main CTA and not leading to a playable web version, desktop store links on the menu or at the end of a demo; app-store links never | Personal data beyond the portal SDK needs a notice to new players | docs.crazygames.com → requirements |

When one build serves several hosts, the link module picks each host's settings at runtime from the page's host (a small table: host → links on/off, analytics provider), so every host gets the same tested build and the same fingerprint (one `game/predeploy.<host>.conf` and one gate run per host, one Live build line per host — `game-release`). A build-time flag is only for a portal whose rules need a different build; that build is its own tested build (same source fingerprint, its own build hash and gate run). Record the settings each release used in `docs/RELEASES.md`.

## Genre notes

- **Platformer / puzzle:** CTA on the world-complete or chapter-complete card, not after every level.
- **Runner / arcade:** CTA on the game-over card from the second run on; the first game-over shows only "Retry".
- **Idle / clicker:** CTA in settings or a milestone card; the main screen stays clean.
- **Narrative:** final card and Authors only; no link inside dialogue.
- **3D:** HTML overlays for links (not in-world objects), so the pointer rules apply.
