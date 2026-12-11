# The brand layer (optional module)

Open this only when `design/goal.md` §4 says "Brand layer: on" — the goal is brand, leads or sales, or the user asked for a brand in the game. For fun, learning and portfolio goals the module stays off; at most a credit line and an Authors screen.

## Fun first, then the brand

Default priority: fun > story > the creator's goal > teaching. A game that reads as an ad is skipped; a likeable character who helps the player is remembered. In the source project the first concept wrote real payment flows and "a team spread around the world" into the plot; the creator removed them and kept the brand as the image of a helper. After a playtest the creator capped explicit brand mentions inside the story at one line in the intro. The finished game kept the brand to four places: **colors, one helper character, the story frame (one intro line), and a final card** — plus non-story chrome (title lockup, Authors screen, link cards on result screens) once the goal became leads.

## Density levels — choose from the goal, start low

| Level | What appears | Typical goal |
|---|---|---|
| 0 off | Nothing | fun, learning |
| 1 signature | "A game by …" on the title, Authors screen, final card with one link | portfolio, light awareness |
| 2 light | Level 1 + brand colors in UI chrome + one helper character in brand colors + one intro line naming the brand | brand awareness |
| 3 promotional | Level 2 + link card on every result screen (win, loss, final) + a small persistent plate | leads, sales |

Re-open this choice whenever the goal changes. Plan density once instead of letting it grow screen by screen.

## Where the brand may and may not appear

| Allowed | Never |
|---|---|
| Brand colors in UI chrome | Product features, prices, payments or contracts inside the plot |
| One helper character (ally who arrives at the right moment), in brand colors | The helper pitching, explaining the product or taking the decisive action from the player |
| A mechanic that expresses the brand promise as a metaphor (help arrives on time) | A mechanic that literally reproduces the product |
| One line in the intro naming the brand | Brand mentions spread through dialogue (cap: one) |
| Title lockup ("Game by …"), final card, Authors screen, result-screen cards | Corporate, compliance or editorial rules applied to the fiction |
| The official logo file, composited in code | A logo or lettering drawn by an image model |
| | Links on loading screens; CTAs during play |

Fiction (dialogue, world, villain) is free. Any line that names the company, describes what it does or makes a promise is marketing copy. Ask `game-writing` to keep two sections in the strings source: `fiction` and `brand`, so checks know which rules apply.

## Brand lines — the company's approved wording, three variants, owner's yes

A playful final-card line in the source project promised a different service from the one the company sells (it read as a recruiting agency); the creator called it the wrong offer and picked the first of three rewritten variants. A branded game is a public marketing asset: a wrong promise misleads exactly the people it exists to attract.

1. Ask for the brand's **one-sentence offer** in its approved wording, the words it never uses, and who signs off. Record them verbatim in goal §4.
2. Collect every brand line: final card, sponsor or credit line, Authors text, link labels, share text, store page. Use `templates/brand-lines.md`, saved as `reviews/YYYY-MM-DD_brand-lines.md`.
3. Write **three variants** per line using the offer's own words: no wordplay, no colon reveals ("X: Y"), no claim the offer does not make. Mark one Recommended with a reason.
4. Check each variant: every claim appears in the offer; no banned word; fits its container at the smallest window (with `game-writing` and `game-ux-ui`).
5. ⛔ `GATE-OUTWARD` — show the exact chosen text and where it appears; the owner's yes is recorded in DECISIONS verbatim.

## Link labels next to logos

- A wordmark is visible next to the button → the label is a verb: "Visit website". Repeating the brand name beside its own logo reads as clutter (the creator struck it out).
- Only an emblem or no logo → name the destination: "Visit <brand>". In the source project the post-win card shrank to an emblem on phones and at 1024 px wide, where "Visit website" no longer said where it led.
- Check every responsive variant of each card.
- Brand spelling is an exception to the game's letter-case switch (owned by `game-ux-ui`); a capitalized verb next to a lowercase brand inside one button looks like an error — decide the case rule once.

## The helper character and the logo

- Hand the helper's role to `game-story` (one ally, never decisive, one intro line) and its design to `game-characters`: offer 2–3 body directions; a robot or creature avoids approval stalls over a human's looks.
- Never generate the logo: prompt a blank plate where it goes and composite the official file in code, with the same transform on every animation frame (`game-art-direction` asset rules). Use only the official file and only in the planned placements.
- Recurring brand elements (title lockup, card, plate) are one shared component with a scale parameter; when reused, compare untouched screens before and after.

## Authors screen and credits

- Creator, role, one line (e.g. "Made solo with AI tools"), the tool stack, an optional CTA ("Want to make your own web game?") shown only when its URL exists.
- Credit a tool only for what is already in the build. In the source project an audio credit was added before the audio was integrated; the agent caught it as a false claim.
- Spell every tool and brand name the official way; list corrections to the user.

## Title, namesakes and trademarks

- The title check belongs to `game-idea`: `../game-idea/references/title-check.md` and `../game-idea/scripts/namesake_links.py` (owned by `game-idea`). Run it before the title enters art, UI or link tags.
- A brand-sponsored game needs a title whose tone fits the audience (a corporate game should not sound aggressive). A title with "AI" or "Defense" can read as a software product: add a genre tag ("— a cozy tower defense") to every preview and link card.
- Trademark search (general practice, not from the source project): search the exact title in the USPTO trademark search, EUIPO eSearch / TMview and the WIPO Global Brand Database, mainly in classes 9 (software, games) and 41 (entertainment). Report hits in one line each; do not interpret trademark law; suggest a professional if a live mark in the same classes matches. Not a gate.
- The title slug becomes `utm_source`. A rename later changes the tag, splits analytics and breaks link tests; add the old slug to `old_sources` in `design/links.json`.

## Genre notes

- **Narrative / visual novel:** the helper can be a recurring character, but the brand line stays in the intro and the final card; never in choices.
- **Arcade, runner, puzzle:** no story frame to hold a helper — use density 1–2 in chrome only (title lockup, game-over card after the second run, final card).
- **Idle / clicker:** the persistent plate competes with numbers; keep it off the main screen and put the link in settings or a milestone card.
- **3D:** the logo on an in-world object is a texture composited from the official file, never generated.
