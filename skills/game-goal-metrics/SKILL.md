---
name: game-goal-metrics
description: >-
  Use when the creator's reason for the game must shape it or be measured: "why am I making this game", "game for marketing", "brand in the game", "lead generation game", "analytics for my game", "UTM", "track players", "call to action in my game", "which link tags", «цель игры», «бренд в игре», «метрики игры», «лиды из игры». Opens in the first Q&A of game-idea (purpose: fun, portfolio, brand, leads, sales, learning, community; one success metric with numerator, denominator and period; target players and channels; whether a brand layer exists at all) and closes before release (calls to action after a win and on the final card, one tagged URL per placement via scripts/utm_links.py, touch mis-tap protection, privacy-friendly analytics events with consent where required, lead capture only by explicit decision, stubbed external sites in tests). Produces design/goal.md, locked at a decision checkpoint; public text goes through GATE-OUTWARD.
metadata:
  version: "0.1.0"
---

# Game goal and metrics

Record why the game exists for its creator, how success will be counted, and where (if anywhere) the creator's brand, links and calls to action may live — without breaking the fun. Then, before release, make the links, events and consent real and testable. Fun comes first; the goal lives where it does not break the game.

Talk to the user in the user's language. Write `design/goal.md` in the user's language unless the user prefers another (keep the template's English headings and row labels). In-game strings follow the game's target language(s). Resolve this skill's paths from its base directory (`<skill-base>`); run commands from the project root and pass `--root .`.

## Contract

**Requires:**
- Opening pass: the scaffold from `game-studio` (`docs/STATUS.md`, `docs/DECISIONS.md`, `docs/TASTE.md`). No lock needed — it runs inside `game-idea`'s first Q&A, before `GATE-LOCK`. If the scaffold is missing, offer to run the `game-studio` skill; if declined, write `design/goal.md` only.
- Brand pass (only if the brand layer is on): a draft `design/concept.md`.
- Closing pass: `GATE-SLICE` recorded in STATUS → Locks (a playable build exists); `design/ui-spec.md` (screens), `design/viewports.json` (the windows) and `design/engine.md` (debug contract `window.__game`) if present. If the slice is missing, do the paperwork (links config, event plan) and leave wiring for later; say so in STATUS.

**Produces:**
- `design/goal.md` (from `templates/goal.md`): 0.x while open, 1.0 when locked.
- `design/links.json` (from `templates/links.example.json`) and the generated link module (e.g. `game/src/links.ts`) via `scripts/utm_links.py`.
- `reviews/YYYY-MM-DD_brand-lines.md` (from `templates/brand-lines.md`) when the brand layer is on.
- DECISIONS entries with the user's words (goal, metric, brand on/off, campaign name, analytics tool, lead capture); TASTE entries for rejected lines; the Locks row `| design/goal.md | 1.0 | checkpoint: goal | D-### | locked |` in STATUS → Now.
- Asks for: the `✅ CHECKPOINT` goal lock (CTA texts, link targets, campaign name, analytics and consent approach — internal decisions, not a gate); ⛔ `GATE-OUTWARD` only for public text (brand lines that name a company or make a claim, the privacy text, any post, email or store text); ⛔ `GATE-SCOPE` (an in-game lead form or a consent prompt — new screens).

## When to use

- First Q&A of a new game (invoked from `game-idea`), or any time the user states or changes why the game exists.
- The user wants branding, a sponsor, links to a site, leads, sales, or numbers about players.
- Before release: links, calls to action, analytics and consent must be real.
- Not for: the concept and Core Lock → `game-idea`; the helper character's story role → `game-story`; its look → `game-characters`; button ranks, case and layout of cards → `game-ux-ui`; final wording of strings → `game-writing`; building the code → `game-build`; running link and event tests → `game-testing`; store page text and deploys → `game-release`.

## Inputs

Read first, in this order:
1. `docs/STATUS.md` (stage, Locks, Waiting) and `docs/DECISIONS.md` — anything already decided about purpose, brand or links.
2. `design/concept.md` §2 "Why this game exists" if it exists (`game-idea` records purpose there); keep both files consistent.
3. `docs/TASTE.md` (Text and UI sections) — rejected wording and brand density.
4. Closing pass: `design/ui-spec.md` (screens), `design/viewports.json` (windows), `design/engine.md` (debug contract), `design/script/` (strings, fiction vs brand sections), the game's source folder.
5. An existing `design/goal.md`: continue it and bump the version; if locked, treat the request as a re-open (Procedure step 15).

Missing answers: ask 1–3 questions with a recommended default; never invent a goal, a metric target, a brand line or a campaign name.

## Outputs

| File | Template | Written at |
|---|---|---|
| `design/goal.md` §1–4 | `templates/goal.md` | Opening pass, step 4 |
| `reviews/YYYY-MM-DD_brand-lines.md`, goal §4 | `templates/brand-lines.md` | Brand pass, step 6 |
| `design/links.json` | `templates/links.example.json` | Closing pass, step 8 |
| `game/src/links.ts` (path per project) | generated by `scripts/utm_links.py build --format ts` | Step 8 |
| Analytics adapter, link guard, test stubs (handed to `game-build` / `game-testing`) | `templates/instrumentation-snippets.md` | Steps 9–12 |
| `design/goal.md` §5–14, 1.0 | `templates/goal.md` | Steps 7–14 |

Worked example: `references/fog-watch-goal.md` (fictional; brand off, a brand-on variant at the end). Copy its format, never its goal, numbers or wording into the user's documents.

## Procedure

### Opening pass — inside the first Q&A (before GATE-LOCK)

1. **Read** the inputs. If `game-idea` already asked "Why does this game exist for you?", reuse the answer verbatim; do not ask twice.
2. **Ask the purpose batch** — at most 4 questions, each with options and one marked Recommended; use the AskUserQuestion tool when available (`references/purpose-and-metric.md` → Questions):
   - Why does this game exist for you? (fun and learning / portfolio — Recommended when unsure / brand / leads / sales / community / gift)
   - How will you know it worked? (offer the default metric for that goal, filled with a target and period)
   - What should a player do after playing?
   - Only for brand, leads or sales: should the brand appear in the game at all? (no / credit line / light / promotional)
3. **Shape one success metric**: name, numerator, denominator (or "none — count"), period, target, where it is read, baseline; up to 3 diagnostic metrics. Check it is measurable with the host and tools likely to be used; if not, say what is missing. Example (fictional), Fog Watch: browser plays on the itch.io page, count, first 30 days, target 300 plus 5 comments; diagnostic: night-1 completion rate.
4. **Write `design/goal.md` 0.1** §1–4. Check it with `python3 <skill-base>/../game-studio/scripts/stage_status.py --root . --file design/goal.md`: `untouched-template` (the scaffold's copy of `templates/goal.md`) — fill it in place; `absent` — copy the template; `has-content` — continue it and bump the version. Fill purpose with the user's words, metric, players and channels (note whether children under 13 may play), brand layer on/off and density. Copy goal, metric and brand on/off into concept §2. Add DECISIONS (the user's words verbatim), a Locks row `| design/goal.md | — | checkpoint: goal | D-### | open |`, and TASTE entries for any stated dislikes. If the user skipped the goal, write `unknown`, add it to STATUS → Waiting, and ask again at `GATE-LOCK`.

### Brand pass — only if the brand layer is on (before story and art lock)

5. **Place the brand** with `references/brand-layer.md`: choose density from the goal (start low); allowed places — colors, one helper character, the story frame (one intro line), the final card, plus title lockup and Authors screen; never product mechanics, prices or corporate copy in the fiction. Hand the helper's role to `game-story`, its design to `game-characters`, and the logo rule (official file composited in code, never generated) to `game-art-direction`. Record placements in goal §4.
6. **Brand lines.** Ask for the brand's one-sentence offer in its approved wording, banned words and the sign-off owner. Collect every line that names the brand or makes a promise into `reviews/YYYY-MM-DD_brand-lines.md`; write 3 variants each in the offer's own words, no wordplay, one Recommended.
   ⛔ GATE-OUTWARD: the exact chosen line per placement, where it appears, and the claim it makes — the owner's yes goes into DECISIONS verbatim.

### Closing pass — after GATE-SLICE, before release

7. **Calls to action** (`references/links-and-cta.md`): place them after a win, on the final card and in the Authors dialog — never during play, in the pause menu or on a loading screen; one primary action per screen and the CTA never outranks it; a CTA renders only when its URL exists. Write goal §5 with the exact text and screen.
8. **Tracked links.** Copy `templates/links.example.json` to `design/links.json` (if it exists, edit it); fill `base_url` (the one site the user names, `""` if none yet), `source` (game slug), placements with their touch behavior; leave `campaign` empty unless the user named one. Run:
   - `python3 <skill-base>/scripts/utm_links.py --root . build --config design/links.json` → paste the table into goal §6 and show it;
   - `python3 <skill-base>/scripts/utm_links.py --root . build --config design/links.json --format ts --out game/src/links.ts` → the one link module (`siteUrl(placement)`, `openSite(placement)`); adapt the path;
   - ask the user to name the campaign or confirm "leave it empty"; propose (do not set) a campaign shared across the user's games.
9. **Mis-tap protection** for every placement (goal §7): under a finger, links only on dedicated cards and the title logo; small marks near buttons are inert; cutscene plates pass the tap through; link targets ≥ 44 px and ≥ 20 px from any primary control (never below 12 px); new tab, event stopped, the game pauses when hidden; the first Tab lands on the primary button. Hand the specs to `game-ux-ui` and the code to `game-build` (`templates/instrumentation-snippets.md` §3).
10. **Analytics plan** (`references/analytics-and-consent.md`): events `game_open`, `level_start`, `level_complete`, `level_fail` (level id, bucketed time, attempt), `session_end` (drop-off screen), `cta_click` (placement); endless games use `run_start` / `run_end` (distance or score bucket, cause) instead of the level events; only numbers and fixed values — no names, emails, free text or ids. Recommend one tool with a reason (host dashboard only; Plausible; Umami; GA4 with consent mode; the portal's SDK) — vendor facts as of Dec 2026, verify live. Decide consent: GA4 for EU/UK players needs a prompt with default `denied`; children under 13 possible → no identifying tracking. Record the tool decision in DECISIONS with the user's words; the vendor plan is never a gate.
    ⛔ GATE-SCOPE: a consent prompt or settings toggle is a new screen — show its cost (UI, strings, tests) before adding it.
11. **Lead capture** (`references/lead-capture.md`): default none inside the game — the tagged link sends players to a page that captures. An in-game form only by the user's explicit decision.
    ⛔ GATE-SCOPE: the form screen, its fields, consent wording, where data goes, the tests it adds.
12. **Tests** (run by `game-testing`; snippets in `templates/instrumentation-snippets.md` §4): every external host answered by the test (`context.route`), `window.open` replaced, touch emulation for inert and pass-through plates, each event asserted from `__game.state().analytics`, nothing sent under automation, one guarded real-click run per release. Run `python3 <skill-base>/scripts/utm_links.py --root . check --config design/links.json game/src` — it must exit 0. Record results in goal §12.
13. **Credits and title**: Authors credits list only tools whose output is in the build, spelled officially. Confirm the title passed the namesake check of `game-idea` (`../game-idea/references/title-check.md`, owned by `game-idea`); suggest a trademark database search (general practice, `references/brand-layer.md`); note that the title slug is `utm_source`.
14. **Lock.** Re-run `utm_links.py check`; fill goal §8–14; bump to 1.0.
    ✅ CHECKPOINT: every CTA text, every link target with its tags, the campaign name (or "empty"), the analytics tool and consent approach, the host or portal rules that apply. On yes: DECISIONS entry with the user's words, Locks row `| design/goal.md | 1.0 | checkpoint: goal | D-### | locked |`.
    ⛔ GATE-OUTWARD: the privacy text and where it is shown (game page, Authors dialog, site), plus any brand line not yet approved at step 6 — exact text and destination; the owner's or the user's yes into DECISIONS verbatim.

### After launch and on change

15. **Re-open on change**: a new goal, a rename, a new host or portal → bump the version, set Status open, and list stale artifacts in STATUS (cards, brand lines, links config, events, privacy text). A rename goes into `old_sources` so `check` flags old tags.
16. **Review**: add day-7 and day-30 reviews to STATUS → Next when the game goes live. Day 7: confirm events arrive, read the funnel and the top drop-off screen, propose one change. Day 30: read the metric against its target; write the Review log row and a DECISIONS entry (keep, change the game, change the channel, stop).

## Rules that prevent expensive mistakes

1. **Ask the goal in the first round.** Why: the source project's goal stayed unwritten for about four weeks; when it became a lead funnel, cards, an Authors screen and plates were retrofitted onto finished screens and lead capture collided with earlier brand decisions. Apply: step 2; `unknown` is written and re-asked, never guessed.
2. **Fun first; business stays in `design/goal.md`.** Why: a first concept that drifted into KPIs, compliance and teaching cost a full rewrite. Apply: no corporate copy, product mechanics or lessons in the fiction; the creative sections of the concept stay creative.
3. **The brand layer is optional and starts small.** Why: the source game kept the brand to colors, one helper, the story frame and a final card; product mechanics and corporate copy inside the fiction were cut, and the creator capped in-story brand mentions at one intro line. Apply: density from the goal; re-open when the goal changes.
4. **Brand lines are marketing copy in the company's approved wording — 3 variants, the owner picks.** Why: a final-card line once described the wrong business; the creator picked the first of three rewrites. Apply: step 6, `GATE-OUTWARD`.
5. **One link builder, one tag set, one `utm_content` per placement.** Why: per-placement tags show which moment drives visits; scattered URLs broke when the game was renamed. Apply: `utm_links.py build --format ts`; `check` before lock and release.
6. **Never invent a campaign name.** Why: campaign names belong to the user's tagging scheme; a placeholder pollutes reports. Apply: empty campaign is omitted from URLs; `check` flags any campaign the config does not hold.
7. **CTAs at natural pauses, never dead.** Why: result screens get attention without interrupting play; a button to nowhere is a broken promise. Apply: after a win, final card, Authors; hidden while the URL is empty; no links on loading screens.
8. **Small brand plates near primary buttons are not links under a finger.** Why: a corner plate sat 6–7 px below Start and 16–18 px below Go on phones; a mis-tap leaves the game mid-battle. It moved to 28–37 px; the title logo's hit zone grew from 24 to 45 px. Apply: step 9; measure gaps per window.
9. **Outbound links open a new tab, stop the event, and the game pauses when hidden.** Why: the player must come back to the same screen with progress intact. Apply: `openSite()`, `visibilitychange` pause.
10. **Measure few events, coarsely, with no personal data.** Why: every event is code, a test and a privacy question; children may play. Apply: the six core events, buckets, fixed values; nothing under automation.
11. **Consent where required, decided by the user, written down.** Why: EU/UK rules require consent for non-essential device storage; GA4 sets cookies. Apply: step 10; privacy text through `GATE-OUTWARD`; recommend a lawyer for brand or lead games with UK/EU audiences; never write legal conclusions.
12. **Tests never touch real external sites.** Why: link tests that hit a live site record fake visits and fail on network noise. Apply: `context.route`, `window.open` stub, one guarded real-click run.
13. **Credit only what shipped.** Why: an audio credit once appeared before the audio was in the build. Apply: check credits against the build at step 13.
14. **Check host and portal rules before wiring links.** Why: some portals block external requests and outgoing links. Apply: `references/links-and-cta.md` → Hosts and portals; per-host settings picked at runtime by the page's host; a build-time flag only for a portal that needs a different build (`references/links-and-cta.md`).

Studio rules in full (including studio rule 14, fun first): `../game-studio/references/studio-rules.md`. Gates and how to record approvals: `../game-studio/references/gates.md`.

## Failure modes → do this instead

"Rule N" in this table means this skill's rule N above, not a studio rule.

| Symptom | Do this instead |
|---|---|
| Weeks in, nobody knows what the game is for; brand and lead features are bolted on late | Goal and metric in the first Q&A; `unknown` re-asked at the lock (rule 1) |
| Concept full of KPIs, compliance sections and "what it teaches" | Fun first; business only in `design/goal.md` (rule 2) |
| The helper pitches the product; payments or features appear in the plot | One helper, one intro line, brand in chrome and cards only (rule 3) |
| Final-card line promises a service the company does not sell | Approved offer wording, 3 variants, owner's yes (rule 4) |
| Links without tags, or tags that differ per screen | `design/links.json` + generated module + `check` (rule 5) |
| Campaign "launch-2026" appears though the user never named it | Empty and omitted until named (rule 6) |
| "Download" button leads nowhere; links on a loading screen | CTA hidden while URL is empty; CTAs only at pauses (rule 7) |
| Player taps Start and lands on the brand's site | Inert plates under touch; ≥ 20 px gaps; measured per window (rule 8) |
| Link opens in the same tab; progress lost | New tab, event stopped, pause on hide (rule 9) |
| Dashboard full of free-text properties and per-player ids | Six core events, buckets, fixed values (rule 10) |
| GA4 fires before any consent in the EU | Consent default `denied` before tags; prompt via `GATE-SCOPE` (rule 11) |
| Test runs inflate site visits | External hosts stubbed; one guarded real-click run (rule 12) |
| Authors screen credits a tool whose output is not in the build | Credits checked against the build (rule 13) |
| Portal rejects the build for outgoing links or external requests | Per-host flags; portal rules checked first (rule 14) |
| Game renamed; analytics split; link tests fail | Old slug in `old_sources`; `check`; re-lock goal (step 15) |

## Definition of done

Opening pass:
- [ ] Goal §1 filled with the user's words (or `unknown` written and listed in Waiting).
- [ ] One success metric with numerator, denominator (or "none — count"), period, target, source of truth; measurable with the plan.
- [ ] Target player (children under 13: yes/no), host and channels recorded.
- [ ] Brand layer on/off decided by the user; concept §2 matches goal §1–4.

Brand pass (if on):
- [ ] Density and placements recorded; nothing in the fiction beyond one helper and one intro line.
- [ ] Every brand line has 3 variants in approved wording and the owner's yes (`GATE-OUTWARD`).

Closing pass:
- [ ] Every CTA has exact text, a screen and moment at a pause, and renders only with a URL.
- [ ] `design/links.json` exists; the link module is generated; `utm_links.py check` exits 0; campaign named by the user or empty and omitted.
- [ ] Touch behavior and measured gaps recorded per placement at the smallest window.
- [ ] Analytics tool decided by the user; events, properties and "never collected" list written; nothing sent under automation.
- [ ] Consent and privacy text decided; portal or host rules checked (as of a date).
- [ ] Lead capture: none, or decided at `GATE-SCOPE`.
- [ ] Tests with stubbed external hosts specified or run; results in goal §12.
- [ ] Credits only for shipped tools; title namesake check confirmed.
- [ ] Goal lock `✅ CHECKPOINT` passed (Locks row `| design/goal.md | 1.0 | checkpoint: goal | D-### | locked |` in STATUS); privacy text and brand lines passed `GATE-OUTWARD`.

## Handoff

- **STATUS:** Locks row for `design/goal.md` (`checkpoint: goal`; Version `—` while open → 1.0 locked); Waiting items (goal unknown, campaign name, owner's sign-off, lawyer review); Next: day-7 and day-30 reviews after launch; stale artifacts after a re-open. Log entry with files, checks run (`utm_links.py check` result) and what was not checked (real phone tap, dashboard arrival).
- **DECISIONS:** goal and metric, brand on/off and density, each brand line, campaign name, analytics tool and consent approach, lead capture — each with the user's words verbatim.
- **TASTE:** rejected lines and density complaints as rules (e.g. "Rejected brand name on the button next to the logo → Rule: verb-only label beside a wordmark").
- **GLOSSARY:** brand spelling, the game slug, placement ids.
- **Next skills:** opening pass → back to `game-idea` (Core Lock). Brand pass → `game-story`, `game-characters`, `game-writing` (brand section of the strings). Closing pass → `game-ux-ui` (placements, gaps, focus order), `game-build` (link module, analytics adapter), `game-testing` (link and event tests), `game-release` (per-host flags, privacy text on the store page, dashboard check after deploy). Stage map: `../game-studio/references/stage-map.md`.

## References

- `references/purpose-and-metric.md` — goal questions, goal → metric table, players and channels, review loop; open in the opening pass and at reviews.
- `references/brand-layer.md` — density levels, where the brand may appear, brand lines, labels next to logos, Authors, title and trademark notes; open only when the brand layer is on.
- `references/links-and-cta.md` — CTA moments, the tag set and script procedure, mis-tap rules, host and portal rules; open in steps 7–9.
- `references/analytics-and-consent.md` — event schema, tool comparison (as of Dec 2026), consent and children, verification, genre notes; open in step 10.
- `references/lead-capture.md` — options ranked, CRM attribution, outreach links; open only for leads or sales goals.
- `references/fog-watch-goal.md` — a finished goal file for the fictional example (brand off) and a brand-on variant; format only, never content.
- `templates/goal.md`, `templates/links.example.json`, `templates/brand-lines.md`, `templates/instrumentation-snippets.md` — the files this skill creates or hands to the build.
- `scripts/utm_links.py` — `build` (table, CSV, JSON or the TypeScript link module), `check` (scan sources for untagged or wrong links; exit 1 on errors), `parse` (decode one URL). Python 3.9+, stdlib, no network. `--help` for usage.
- Shared core: `../game-studio/references/gates.md`, `../game-studio/references/studio-rules.md`, `../game-studio/references/evidence-and-reports.md`, `../game-studio/references/stage-map.md`.
