# Glossary, callbacks and renames

Open at procedure step 8, after every rewrite pass, and whenever a term, a name or the title changes. `docs/GLOSSARY.md` (format: `../game-journal/templates/GLOSSARY.md`) was seeded by `game-story`; from now on this skill owns it: banned synonyms, callbacks, casing.

Fog Watch, used in examples here, is the plugin's fictional running example: copy the format, never its names, lines or numbers into the user's documents.

## 1. What the glossary holds

- Every player-facing term: names, places, resources, counters, units, abilities, items, mechanic words, UI labels — one spelling, one case, one meaning, and a "Never write" column with the synonyms to avoid.
- The display term → code identifier map (also in the header of the code's text module). Code identifiers never change for wording reasons.
- Callbacks: motif phrases and the scenes that use them (`text-style.md` §4 and `design/script/whitelist.txt`). Callbacks carry the emotional payoff — the villain's phrase thrown back at the end, a greeting mirrored, a promise kept.
- For mechanic and lore terms: the first explaining line, the first scene where it is visible, the just-in-time reminder (`dialogue-craft.md` §2).

Why: terms are shared by HUD, cards and dialogue. In the source project a paraphrasing pass swapped fixed terms for synonyms ("safety protocols" → "security protocols", "fix" → "update", a place word → "part of the city") — each harmless line by line, together they broke a timer label, the finale bar and three callbacks.

## 2. The glossary check after every pass

1. `strings_check.py check --glossary docs/GLOSSARY.md` — fails on every "Never write" form, `banned_terms` entry and `old_terms` leftover.
2. `text_tells.py --glossary docs/GLOSSARY.md --whitelist design/script/whitelist.txt` — intentional repetitions are not reported as AI repeats.
3. By hand: grep every callback phrase; each must still appear in every scene listed for it.
4. Reject any edit — human, model or tool — that replaces a glossary term or breaks a callback.

## 3. Plain genre words, no collisions with interface vocabulary

- Keep insider design terms and brand metaphors in visuals; in text, use the word players already know.
- Name each in-world device with one consistent word that cannot be confused with UI or browser words (window, tab, screen, menu, page, link, refresh). In a browser game "Opening a window…" reads like an instruction about the browser. The source project moved a helper's signature device from such a word to plain genre words in seven lines; a genuine instruction about the browser window kept the word.
- Prefer self-explaining labels to insider ones: "Enemy got through −{n}%" over a coined term; "Budget per enemy ×{n}" over a jargon payout word.
- A stat name must match its effect. A stat named after endurance whose tooltip said "how hard your hero hits" became "Attack".

## 4. Renames — display strings only

When the user renames a term or the game itself (template: `templates/rename-checklist.md`):

1. **Propose** 2–3 candidates with a collision table: each candidate against every ability, perk, item, unit, rank, other resource on the same screen, and UI or browser word. One recommendation. Canon names change only by the user's decision. A rejected first proposal in the source project collided with a hero ability and a perk; another audit found an enemy and a tower sharing one word.
2. **Text first, art later.** Change icons only after the word is settled.
3. **Grep and classify** every hit of the old word and its synonyms across `game/src`, `game/public`, `game/index.html`, `design/`, `docs/`: display / storage key / code identifier / infrastructure (package name, URL, analytics name) / in-story usage.
4. **Change display hits only.** Storage keys, save keys, package names, deploy URLs and code identifiers stay — renaming persistence keys silently wipes every existing player's progress and settings, and renaming identifiers is a large refactor for zero player value. If a storage key truly must change, write and test a one-time migration. In-story uses (a character quoting the old name) stay if the user says so; add them to `text-rules.json` → `exceptions`.
5. **Guard the leftovers.** Add `{"term": old, "now": new, "since": "D-___"}` to `old_terms`; move the old word into the glossary's "Never write".
6. **Scan the UI for collisions after the rename.** For each screen, list its counters and resource names; no two near-synonyms on one screen. In the source project a rename of the reward currency left a battle counter with a near-synonymous name, and "+50 <new word>" appeared right next to it — two currencies on one screen that read as the same thing; the fix gave one word to what is spent and another to what accumulates. A hub line still used a third, older word.
7. **Ask about neighbouring categories** one yes/no each, never extend silently.

## 5. Names without a leading "The"

Name playable characters and collectible items without a leading "The"; keep the article where it belongs to a place or a unique boss ("the heart of the Murk") and inside sentences. Leading articles lengthen buttons, break alphabetical scanning and read stiff. When renaming, update data, screen-reader labels and the verifier's expected names; add a check that fails on the old names. Ask before extending to another category (in the source project the user asked for hero names; items were asked separately and changed on a yes; bosses and places kept their articles).

## 6. The title — re-check before release

The title and its namesake search belong to `game-idea` (`../game-idea/references/title-check.md`, `../game-idea/scripts/namesake_links.py`). Before release, this skill re-checks once:

```bash
python3 <skill-base>/../game-idea/scripts/namesake_links.py "Fog Watch" --genre "tower defense"
```

Search the listed stores and portals for the same and near-same titles, especially recent ones; record namesakes with release dates and the verified canonical store URL (store demo pages and main pages are separate URLs — check which one you found). In the source project a same-genre game with a near-identical name had been released three weeks before the working title was chosen, and the rename came late.

A title rename touches display strings only: title screen, tab title, link preview, credits, logo text, store page. A logo that splits the title at a space can take a new name without layout work; check it. The rename checklist applies.
