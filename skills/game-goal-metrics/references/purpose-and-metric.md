# Purpose, success metric, players and channels

Open this in the opening pass (steps 1–4 of the skill), when the user changes the goal, and at the day-7 and day-30 reviews.

## Why it comes first

In the source project the creator's goal stayed unwritten for about four weeks: the first concept listed ten open questions (domain, main purpose, who builds, budget, timeline) and none was answered. When the goal finally became "a lead funnel from the games industry plus brand building", link cards after every battle, an Authors screen and a persistent brand plate were retrofitted onto screens already designed, and lead capture collided with earlier approved decisions about where the brand may appear. Brand density, CTAs, links and analytics all depend on the goal; asking costs one question in the first Q&A.

## Questions (ask in the user's language; at most 4 at once; one option marked Recommended)

Ask only what `design/concept.md` §2 and `docs/DECISIONS.md` do not already answer. `game-idea` asks Q4 of its question bank ("Why does this game exist for you?"); this skill adds the follow-ups.

1. **Why does this game exist for you?** fun and learning / portfolio piece (Recommended when unsure) / brand awareness / leads for a business / sales of a product / community / a gift or event.
2. **How will you know it worked?** Offer the metric from the table below for the chosen goal, already filled with a target and a period; the user edits the numbers.
3. **What should a player do after playing?** rate or comment / follow the creator / visit a site / sign up / buy / nothing (just enjoy it).
4. **Should the brand appear in the game at all?** Ask only for brand, leads or sales. No (Recommended for portfolio, fun, learning) / only a credit line / light: colors, one helper character, one intro line, a final card / promotional: plus link cards on result screens.

If the user skips the goal, write `unknown` in §1 and §2 and put "goal and metric" in STATUS → Waiting on the user; ask again at `GATE-LOCK` and again before the closing pass. Never invent a goal.

## Goal → what changes → default metric

| Goal | What it changes in the game | Default success metric (numerator / denominator / period) | Read it in | Brand layer default | CTA default |
|---|---|---|---|---|---|
| Fun and learning | Nothing outward; maybe a credits line | Finished the game: sessions with the last level complete / sessions with level 1 start; first 30 days | in-game events | off | none |
| Portfolio | Authors screen, a link to the creator's page; polish matters more than reach | Browser plays (count, no denominator) in the first 30 days; or comments/ratings count | host dashboard (itch.io) | off (credit line only) | "More by the creator" on the final card |
| Brand awareness | Brand layer on (density 1–2); title lockup; final card | Players who reach the final card / players who start level 1; 30 days. Optional: tagged visits to the site | events + site analytics | on | final card link |
| Leads | Brand layer on (density 2–3); landing page with a form outside the game | Leads with utm_source = game slug / site visits with utm_source = game slug; 30 days | site analytics + CRM | on | result-screen cards + final card |
| Sales | Store link; demo end card | Purchases attributed to the game's tags / tagged visits to the store page; 30 days | store or shop analytics | on or off | end-of-demo card |
| Community | Discord/newsletter link on the menu (not the main CTA) | Joins from the game's tag / players who finish level 1; 30 days | community tool | off | menu link |
| Gift or event | Personal end card | Did the person play it to the end? (yes/no) | ask them | off | none |

Rules for the metric:

- **One** success metric. Up to three diagnostic metrics may explain it (completion of level 1, share reaching level 3, final-card click rate); they are not goals.
- Write **numerator, denominator and period**. A rate survives traffic swings; a count is fine for a portfolio goal: write "none — count" as the denominator and add one diagnostic rate.
- Write the **target**, the **source of truth** (which dashboard or report) and the **baseline** (an earlier game, or "none — first release").
- The metric must be **measurable with the plan**. Browser plays exist only on the host's dashboard; "visits from the game" need tagged links and analytics on the target site; "leads from the game" need the landing form to store UTM tags into the CRM. If a piece is missing, say so and either add it to the closing pass or change the metric.
- Do not import benchmark numbers from the internet as targets. Set the first target from the user's expectation, then reset it from the first 7 days of real data (general practice).
- Business sections stay in `design/goal.md`. The concept's creative sections stay about fun, loop and fantasy: a first concept that drifted into KPIs, compliance and "what the game teaches" cost the source project a full rewrite.

## Players and channels

Record the target player (age, experience, devices) and whether children under 13 may play — that answer changes the analytics plan (see `analytics-and-consent.md`).

Channels are how players reach the game; they are separate from the links inside the game:

| Tagging | Example | Who sets it |
|---|---|---|
| Links FROM the game (this skill's script) | `utm_source=fog-watch&utm_medium=game&utm_content=final-card` | `design/links.json` |
| Links TO the game from a channel | `https://<game page>?utm_source=devlog&utm_medium=social&utm_campaign=<launch name>` | the person posting; campaign named by the user |

Common channels for a small web game (general practice, not from the source project): the host's own browse pages (itch.io new and popular lists), a devlog on the host, short gameplay clips or GIFs on social networks, genre communities and forums, game jams, the creator's newsletter, web portals (CrazyGames, Poki, Newgrounds, Game Jolt) with their own submission rules. Every post, email or store text is `GATE-OUTWARD`: show the exact text and destination first.

## Post-launch review loop (general practice)

Add the review dates to STATUS → Next when the game goes live.

- **Day 7:** check that every event arrives (compare `level_start` counts with host plays), read the funnel (level 1 start → complete → level 2 start …), find the screen with the most `session_end` events. Propose **one** change with its expected effect; the user decides.
- **Day 30:** read the success metric against its target. Write a row in the goal file's Review log and a DECISIONS entry: keep, change the game, change the channel, or stop.
- A change to the game after launch goes through the normal stages (`GATE-SCOPE` for new features, `GATE-DEPLOY` per build).

## When the goal changes later

Re-open `design/goal.md` (bump the version, Status: open), re-run the brand questions, and list what becomes stale: placements, cards, brand lines, link config, analytics events, privacy text. In the source project brand density grew from "colors plus one helper" to "plates on every screen, cards after every battle, an Authors screen" as the goal sharpened; plan the density from the goal rather than letting it grow screen by screen.
