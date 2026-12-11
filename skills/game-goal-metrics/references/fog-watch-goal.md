# Example (fictional) — Fog Watch, design/goal.md at the lock

Open this when you need to see a finished goal file. It is the plugin's shared fictional example (a 2D tower defense for phone and desktop browsers; a lighthouse keeper, Maren, and her robot gull, Pip, defend a harbor town from fog creatures over six nights; casual players 10+; portfolio piece on itch.io). Copy its format, never its goal, numbers or wording into the user's documents. The brand layer is off, so this shows the common case. A short variant with the brand layer on follows at the end. URLs use `example.com`; vendor facts are as of Dec 2026.

---

# Fog Watch — Goal and measurement plan

Version: 1.0 | Status: locked | Opened by: D-002 | Locked by: D-031

## Change notes

| Version | What changed | Why | Decision |
|---|---|---|---|
| 0.1 | Purpose, metric, players, brand layer off | First Q&A | D-002 |
| 0.2 | Calls to action, links config, analytics plan | Closing pass after the slice | D-027 |
| 1.0 | Locked: link targets, CTA text (✅ CHECKPOINT); privacy line (GATE-OUTWARD) | Closing pass | D-031 |

## 1. Purpose

| Item | Value |
|---|---|
| Creator's goal | Portfolio |
| In the user's words | «I want to show I can direct a complete, polished small game.» |
| Priority order | Fun > story > this goal > teaching |
| Must the game teach or sell anything? | No |
| What a player should do after playing | Leave a comment or rating on the itch.io page; look at the creator's other work |

## 2. Success metric

| Item | Value |
|---|---|
| Name | Browser plays on the itch.io page |
| Numerator | Browser plays (itch.io dashboard) |
| Denominator | none — count |
| Period | First 30 days after the public launch |
| Target | 300 plays, and 5 written comments |
| Where it is read | itch.io dashboard → Analytics |
| Baseline | none — first release |
| Measurable with the plan below? | Yes |

| Diagnostic | Numerator | Denominator | Period |
|---|---|---|---|
| Night-1 completion rate | sessions with `level_complete` night-1 | sessions with `level_start` night-1 | first 30 days |
| Reached night 3 | sessions with `level_start` night-3 | sessions with `game_open` | first 30 days |
| Final-card click rate | `cta_click` final-card | `level_complete` night-6 | first 30 days |

## 3. Players and channels

| Item | Value |
|---|---|
| Target player | Casual players 10+, little genre experience, phone or laptop |
| Children in the audience? | Yes, 10–12 possible → no identifying analytics (§8–9) |
| Where the game is published | itch.io (HTML5, playable in the browser) |
| Channels | itch.io browse and a devlog; two short gameplay clips on social networks; one genre forum post |
| Tags for links TO the game | `utm_source=devlog / clip / forum`, `utm_medium=social`, campaign named by the user at launch |

## 4. Brand layer

Off (D-002). Credit line "A game by the creator" on the title and the Authors dialog only.

## 5. Calls to action

| CTA id | Text | Screen and moment | Placement | Shown only if URL exists | Decision |
|---|---|---|---|---|---|
| more-games | "More games by the creator" | Ending card, after night 6 | final-card | yes | D-028 |
| comment-ask | "Tell me what you think in the comments below the game" (plain text, no link: the comments are on the same itch.io page) | Ending card | — | — | D-028 |
| portfolio | "Portfolio" | Authors dialog | authors-link | yes | D-028 |

## 6. Tracked links

| Item | Value |
|---|---|
| base_url | `https://example.com/` (the creator's portfolio) |
| utm_source / medium | `fog-watch` / `game` |
| utm_campaign | empty — the user has not named one; omitted |
| Config / module | `design/links.json` → `game/src/links.ts` (generated) |

| Placement | Screen | Under touch | URL |
|---|---|---|---|
| title-logo | title | link | https://example.com/?utm_source=fog-watch&utm_medium=game&utm_content=title-logo |
| final-card | ending | link | https://example.com/?utm_source=fog-watch&utm_medium=game&utm_content=final-card |
| authors-link | authors | link | https://example.com/?utm_source=fog-watch&utm_medium=game&utm_content=authors-link |
| hud-mark | battle HUD | inert | https://example.com/?utm_source=fog-watch&utm_medium=game&utm_content=hud-mark |

## 7. Touch and mis-tap protection

| Placement | Nearest primary control | Gap at 667×375 | Hit area | Under touch | Checked by |
|---|---|---|---|---|---|
| title-logo | "Continue" | 31 px | 46 px | link | reviews/YYYY-MM-DD_link-walk.md |
| hud-mark | Pause | 22 px | — | inert (a link under a mouse) | same |
| final-card | "Back to title" | 24 px | 48 px | link | same |

## 8. Analytics plan

| Item | Value |
|---|---|
| Tool | itch.io dashboard for the success metric + Umami (cookieless per its docs) for the night funnel |
| Why | The metric lives on itch.io; the funnel explains it; no identifiers for a 10+ audience |
| Consent | Not needed for this setup per the vendor's docs; privacy line on the itch.io page |
| Automation | Nothing sent under `navigator.webdriver` or `?noanalytics`; events in `__game.state().analytics` |

Events: `game_open`, `level_start`, `level_complete`, `level_fail` (reason: `lights-out` or `quit`), `session_end`, `cta_click`. `level_id` = `night-1` … `night-6`. Never collected: names, free text, ids.

## 9. Privacy and consent

Device storage: save game in `localStorage` only. Privacy line on the itch.io page (approved D-031): "The game counts anonymous play events (which night you reach) to improve it. No cookies, no personal data." Lawyer review: not needed (portfolio, no personal data) — the user's call, D-029.

## 10. Lead capture

None (D-027).

## 11. Credits

Creator — design and direction; tools listed only after their output shipped (art, music, SFX checked against the build on D-030).

## 12. Tests

All six boxes ticked in reviews/YYYY-MM-DD_link-walk.md; dashboard check after the first public build: seen.

## Review log

| Day | Metric | Diagnostics | Learned | One change | Decision |
|---|---|---|---|---|---|
| 7 | 96 plays, 2 comments | night-1 completion 58 %; most `session_end` on night-2 | Night 2 is a wall | Slow the first wave of night 2 by 20 % | D-034 |

(Day-7 numbers are illustrative.)

---

## Variant — brand layer on (a small studio's promotional game)

Same game, but the creator is a two-person studio that sells art outsourcing and wants enquiries.

- **Goal:** leads. **Metric:** enquiries with `utm_source=fog-watch` / site visits with `utm_source=fog-watch`, first 30 days, target 4 %. Read in the site's analytics and the enquiry inbox.
- **Density:** 2 light → 3 at launch: studio colors on UI chrome; Pip in studio colors (the helper, never pitching); one intro line "Pip was built at the harbor workshop of <studio>"; link card on win and final screens; "A game by <studio>" lockup on the title.
- **Brand lines:** the studio's offer sentence, verbatim; three variants for the final-card line; owner picks at `GATE-OUTWARD`. The first draft "Need a hand in the fog? We'll build your next game!" was rejected in this example because it promised contract development, which the studio does not sell.
- **Links:** `base_url` = the studio's enquiry page; placements `title-logo`, `win-card`, `final-card`, `authors-link`, `corner-mark` (inert under touch); campaign proposed as `web-games` so a second game adds up — set only after the user says yes.
- **Analytics:** Plausible on the game and the site so tagged visits and enquiries show in one place; privacy text reviewed by a lawyer because the audience is UK/EU businesses.
- **Lead capture:** option A (the site's form), no form in the game.
