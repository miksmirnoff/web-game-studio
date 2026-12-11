# Rename — <old term> → <new term>

> Use for any change of a player-facing term: a resource, a stat, a unit, a hero, a place, the game title. Display strings change; code identifiers, save keys, URLs and analytics names stay. The user decides; the agent proposes. Written in the user's language.

Decision: D-___ (status: proposal — waits for approval) · Date: <YYYY-MM-DD>

## 1. Why rename

<what the player misreads today; the label ↔ tooltip ↔ mechanic mismatch; the collision found>

## 2. Candidates (2–3) and collisions

| Candidate | Explains the mechanic? | Fits the theme? | Collides with (abilities, perks, items, units, ranks, UI or browser words, other resources on the same screen) | Verdict |
|---|---|---|---|---|
| <Oil> | spent on lanterns; dropped by fog | yes | none | recommended |
| <Fuel> | yes | weak | "fuel" is a banned synonym | no |

Recommendation: <one>, because <reason>.

## 3. Where the old word lives (grep, classified)

Command: `grep -rniE "<old>|<common synonyms>" game/src game/public game/index.html design docs`

| Hit (file:line) | Class | Action |
|---|---|---|
| game/src/data/text.ts:41 | display | change |
| game/src/save.ts:12 `"fogwatch.coins"` | storage key | keep (renaming wipes every player's progress) |
| game/src/data/units.ts:8 `coins:` | code identifier | keep; note in the strings module header |
| netlify.toml / page URL | infrastructure | keep |
| c6.04 (the Murk mocks the old word) | in-story usage | keep only if the user says so; add to `exceptions` in text-rules.json |

## 4. Change list (display only)

- strings.csv rows: <ids>
- Screen-reader labels, link preview, tab title, credits: <list>
- `text-rules.json` → `old_terms` += {"term": "<old>", "now": "<new>", "since": "D-___"} so the check fails on leftovers.
- docs/GLOSSARY.md: new row; old word into "Never write".
- Display term → code identifier map in the strings module header: `<new> → <identifier>`.

## 5. After the rename

- [ ] `strings_check.py check` passes (old term found 0 times outside exceptions).
- [ ] Per-screen counter inventory: no two near-synonyms on one screen (e.g. a spent currency and an earned currency).
- [ ] Neighbouring categories asked one yes/no each (e.g. "Drop 'The' from item names too?").
- [ ] Icons and art updated later, only after the word is settled.
- [ ] If a storage key truly must change: a one-time migration written and tested.
