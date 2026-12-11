# Title shortlist and namesake check

Open this at step 6, before a title enters the lock list, art, UI or links. A working title is fine until then — write "working title" in concept §1.

Fog Watch, used in examples here, is the plugin's fictional running example: copy the format, never its names, lines or numbers into the user's documents.

## Why

In the source project a store search late in production found a recently released game with the same title and a near-identical premise in the same genre; the user judged it too close and the game was renamed. The rename touched the title screen, link tags, tests and store text. A same-name earlier game makes a new one look like a copy and splits search traffic. Checking takes ten minutes before the lock.

## Shortlist

1. Offer 10–12 names in 2–3 styles (plain and descriptive / place-led / punchy or playful) with one recommendation.
2. Prefer names that say what the player does or protects over what the villain does; check the tone fits the target player (a corporate-sponsored or kids' game should not sound aggressive).
3. As soon as the user gives names they like, generate the next round in exactly that pattern. In the source project two rounds of open brainstorming missed; the round in the user's own pattern converged at once (three rounds, about 45 minutes in total).
4. If the title could read as a software or security product name (especially titles with "AI"), add a genre tag to every preview: "Fog Watch — a cozy tower defense". When the audience includes game developers, frame AI in the story as something people fix or protect, not as a feature.

## Namesake check procedure

Run it for the recommended name and any name the user likes.

1. Build the queries: `python3 <skill-base>/scripts/namesake_links.py "<name 1>" "<name 2>" --genre "<genre>"`. It prints search URLs per store, WebSearch queries, and an empty results table. No network.
2. Search with the web tools (load them with ToolSearch: `select:WebSearch`, `select:WebFetch`):
   - Steam store search (the URL form works with WebFetch as of Dec 2026 — verify live);
   - itch.io (its search page may not render for fetch tools; use the `site:itch.io` WebSearch query);
   - App Store (the public iTunes Search API URL returns JSON; `trackName` and `trackViewUrl`);
   - Google Play (search URL or `site:play.google.com` query);
   - web portals (CrazyGames, Poki, Newgrounds, Game Jolt) via WebSearch;
   - the open web: the exact name in quotes plus "game", then each significant word plus the genre.
3. Open every close hit and compare: genre, premise, hero, setting, release date, platform. Same name in an unrelated category (a weather app) is usually fine; same or near-same name in the same genre is "risky" or "taken".
4. Record canonical links: store pages can redirect (one store page id redirected to another in the source project, and the agent first cited the wrong one). Follow redirects — WebFetch reports cross-host redirects; with network consent, `curl -sIL <url> | grep -i '^location'` shows the chain — and cite the final URL.
5. Fill the table in concept §11: candidate, where searched, closest match with canonical link, its genre and premise, verdict `clear` / `risky` / `taken`.
6. Show the table. The user decides; a known namesake may be accepted knowingly — record that in DECISIONS with the user's words.

Do not interpret trademark law. If a match looks like a registered brand, say so in one line and suggest the user check with a professional; do not make it a blocker.

## After the decision

- Put the title in concept §1 and §11 and in `docs/GLOSSARY.md` with its exact spelling and casing.
- Note for `game-goal-metrics`: the title (or its slug) usually becomes the link source tag; renaming later splits analytics and breaks link tests.
- A later rename is a re-lock item: list title screen, logo art, store text, link tags, tests and save keys as affected.

## Other genres — what changes

Nothing in the procedure; for mobile-first idle or puzzle games weight the App Store and Google Play results higher, for PC-style genres Steam and itch.io.
