# Lead capture — only by an explicit decision

Open this only when the goal is leads or sales and the user asks how people will leave contact details. Default: **no lead capture inside the game.**

## Why the default is "none in the game"

A form inside a game is a new screen with personal data, consent wording, spam handling, a server endpoint and tests — and it interrupts the fun the game exists for. In the source project the lead goal arrived about four weeks in and collided with earlier approved decisions about where the brand may appear. Medium-confidence lesson from one project; the privacy points below are general practice, not legal advice.

## Options, ranked

| Option | How | Recommend when |
|---|---|---|
| A. Tagged link to a landing page (Recommended) | The final card or a result card opens the site in a new tab; the site's own form captures the lead and stores the UTM tags | Almost always: the site already has privacy text, a CRM and owners |
| B. Hosted form in a new tab | "Tell me when the next game is out" opens a newsletter or form page (tagged link) | A community or follow-up goal without a landing page |
| C. In-game form | A screen inside the game posts to an endpoint | Only by the user's explicit decision: ⛔ `GATE-SCOPE` (new screen, data, tests, privacy text) |

For option C, require: an unticked consent checkbox with the purpose in plain words; a link to the privacy text; double opt-in for email; nothing stored in `localStorage`; the endpoint answered by the test stub in every automated run; a rate limit or spam check on the server; the form never shown during play or on a loss screen.

## Attribution into the CRM

- The landing form stores `utm_source`, `utm_medium`, `utm_campaign`, `utm_content` in hidden fields (or the site tool's attribution feature), so a lead record says which game and which placement brought it.
- Metric: leads with `utm_source` = game slug / tagged visits with the same source, per period.
- Name an owner for the landing page, the analytics account, DNS and the CRM automation (goal §13). The agent does not change a CRM; it writes the mapping for the owner.

## Outreach links (when the game is sent to people)

- Personal tracking links (one per recipient) identify individuals: add a line to the privacy text and recommend a lawyer's review for UK/EU audiences.
- Use the user's own domain or subdomain for links in emails rather than the hosting provider's default subdomain, which hurts deliverability (medium confidence).
- A preview protected by a password or team login must be opened to the public before outside players get the link; the agent never stores or types the password — the user changes the setting (`game-release`).
- Every email, post or message is `GATE-OUTWARD`: exact text and recipients first.
