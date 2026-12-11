# UI copy proofread, tooltips, store text and brand lines

Open at procedure steps 13–14: the interface pass after dialogue, and any text that leaves the game (store page, posts, press text, brand lines, end cards).

Fog Watch, used in examples here, is the plugin's fictional running example: copy the format, never its names, lines or numbers into the user's documents.

## 1. The interface pass is its own pass

After dialogue, proofread every UI string: buttons, HUD, tooltips, cards, results, end cards, credits, settings, error messages. In the source project the UI pass over every shown string produced dozens of edits, among them a stat label that contradicted its tooltip, a loss title that was literal only in modes that had the mechanic (→ "Battle lost"), a screen title and a map place spelled with different case, one British spelling in a US-English game, and an old currency word the first pass missed.

Procedure:
1. Scope: `strings_check.py usage` → shown / hidden; count strings, shown, hidden, assembled at runtime.
2. Term map old → new from DECISIONS and the glossary; grep every old term (`old_terms` in `text-rules.json` makes `strings_check.py` do it).
3. For each label: read its tooltip, the mechanic it names, and the code that uses it. Label, tooltip and effect must agree.
4. Pick one spelling variant (`"spelling": "us"` or `"uk"`) and fix the other.
5. Per screen: list the counters and resource names; no near-synonyms side by side.
6. Per mode: results, goals, loss reasons and tips true for that mode (`dialogue-craft.md` §9).
7. One letter case (`strings-pipeline.md` §9); "tap" in source.
8. Deliver a numbered list of edits (key, was, now, why, group) with recommendations in `reviews/YYYY-MM-DD_copy-ui-proofread.md` (`templates/copy-review.md`). Decisions for the user go in a separate numbered list.
9. Export the shown UI strings as plain text if the user wants to run their own checker, with the note that detectors over-flag lists of short labels (`ai-tells.md` §6).

Plain style for UI: verb first on buttons ("Start night", not "Night start"), one action per sentence in tooltips, cause before effect, no interjections in labels or buttons, no evaluative tails ("Great against crowds!" next to a "Best against" field).

## 2. Tooltips

A tooltip answers: what is this, what does it do in numbers the player sees, when to use it. Fog Watch: "Foghorn — slows every creature within 2 lamp posts by 40%. Place it where two paths meet." Check the numbers against data files (ask `game-build` where they live); a tooltip number that drifts from the data is a defect.

## 3. Result screens and ranks

Tell the player how to do better: "Two lamps went out. Place a foghorn where the pier path meets the rocks." Not a verdict tag. Rank texts state the condition for the next rank.

## 4. Credits and authors

True to what ships, changed in the same release as the asset pipeline (`strings-pipeline.md` §10). Author facts only from the user.

## 5. Brand and company lines (only if `design/goal.md` has a brand layer)

Any in-game line about a sponsoring business comes from its real offer and approved wording, never from the game's metaphors. In the source project a charming end-card line built from the game's own metaphor made the sponsor sound like a different kind of business; the user called it the wrong offer entirely.

1. Ask the user for the one-sentence offer, the approved safe wording, words never used, and who approves public copy.
2. Read the positioning source the user names.
3. Write **three variants in the company's approved wording**: one plain benefit, one tied to a story character's role, one question or stance. Recommend one with a reason. No colon reveals, no punchline tags, no claim the game does not show. Template: `templates/outward-copy.md`.
4. ⛔ GATE-OUTWARD before the line is shown anywhere outside the build or the line ships: the exact text and the exact place.
5. Once chosen, mark it `locked` in `strings.csv` and in DECISIONS; never reopen it. If the user insists on their own line against a policy you know of, flag once with the rule and one alternative, then implement verbatim.

Fun first: brand lines live only where `game-goal-metrics` placed them (end cards, UI chrome, one helper role), never inside the plot.

## 6. Store description, posts and captions

Store pages, social posts, trailers' captions and press blurbs are outward copy: ⛔ GATE-OUTWARD with exact text and destination; `game-release` owns publishing.

Rules for promo text:
- Lead with why it is worth the reader's time, not with a hook formula. Reject setup-twist mirrors ("X got the headlines. My Y did Z."), paradox pairs, lists of three and colon pointers ("… in N seconds:"). In the source project the user rejected formula hooks as too AI-sounding although marker scripts found nothing, and also rejected a second attempt that merely restated a fact from the video.
- Offer three variants: the benefit to the reader, a question to them, the creator's stance. A joke or opinion is a separate variant, never the default.
- Read each aloud; check glossary terms; no claims the build does not show.

Store page outline (Fog Watch): 1) premise in two sentences; 2) what you do in one night; 3) what changes over six nights; 4) session length, devices, controls; 5) credits true to what ships. The short description fits the store's field (`text-rules.json` → `store_short`, `max_chars` from the store's form, as of Dec 2026 — verify live on the store's edit page).
