# Text budgets, overload, onboarding and goals

Open this at step 6 (text budgets), step 7 (onboarding and goals) and whenever the user says a screen is "cluttered" or "overloaded" (in any language).

## 1. Turn "overloaded" into numbers

A complaint about clutter is a taste signal; numbers make it a target the UI work and the writers share. Measure, then cap:

| Measure | How | Default cap (agree with the user) |
|---|---|---|
| Dialogue lines before the first play | first-session log, `ui_report.py session` | ≤ 10 |
| Taps before the first play | first-session log | ≤ 5 (general practice — the Game Accessibility Guidelines ask that the game can start without several levels of menus) |
| Words on a menu screen | `ui_probe` → `ui_report.py findings` | ≤ 90 |
| Words on an in-play card (a pop-up panel: tip, enemy card, upgrade card) | probe or `design/script/strings.csv` | ≤ 40 |
| Goal card | by reading | 2 sentences |
| Pausing cards per minute of play | first-session log | ≤ 2; pause only for the first card of each type |
| Smallest font | probe | Design floors (ui-spec, `ui_report.py`): 13 px mouse, 11 px touch. Hard floors (the walk's flags): 11.5 px mouse, 10 px touch. A font between the two is a finding, not a gate failure. |

What the source project measured before the caps existed: 22 taps and 249 words of cutscenes before the first battle; the first battle then showed 8 game-pausing cards, 9 hints and 22 lines (10 of them listing the wave's contents) — 663 words; hub screens carried 61–154 words in 16–32 blocks at 10–12 px. An earlier audit counted 17 lines before the first input and 6 pausing cards in the first 100 seconds. Players skip such text and then miss the one rule that matters.

Fonts: game language not covered by the font's Latin range (Cyrillic, Greek, CJK): pick a font that covers it and run game-writing's glyph check before the slice.

These are per-surface budgets. Per-line dialogue length is not capped here: `game-writing` lets length follow clarity and splits long lines (early per-line caps produced telegraphic, machine-sounding dialogue). `game-story` sets the story's own budgets (lines per cutscene); this skill checks them per screen.

## 2. The first-session log

`ui_report.py session` reads a list of events in play order. Get it one of three ways, best first:
1. The game records it in development builds (one event per shown screen, line, card, hint, tap) and exposes it — ask `game-build` for a dev-only log.
2. A walkthrough by the `game-playtester` agent (owned by `game-testing`) that writes the events as it goes.
3. By hand from your own walkthrough of the slice: one JSON object per thing you saw or did.

Example (fictional) — the first minute of Fog Watch:

```json
{"events": [
  {"t": 0, "type": "screen", "id": "title"}, {"type": "tap"},
  {"type": "screen", "id": "intro"}, {"type": "line", "words": 14}, {"type": "line", "words": 11},
  {"type": "tap"}, {"t": 41, "type": "play_start"},
  {"t": 42, "type": "card", "id": "goal-night1", "words": 22, "pauses": true},
  {"t": 75, "type": "hint", "words": 9}
]}
```

Recount after every text rewrite and every new screen.

## 3. Minimal text by default; remove exactly what the user strikes

- Title, result and menu screens carry the next action — not slogans, cause plates, tips, or a name that repeats the logo beside it. A link next to the brand logo says a verb ("Visit website"), not the brand name again.
- Never add an explanatory line, tagline or tip without proposing it first (exact string + the screen it goes on).
- When the user says "overloaded", remove whole elements; do not shrink them.
- Strike-out sheet: screenshot every screen at the main window, build a contact sheet (`python3 <skill-base>/../game-asset-generation/scripts/contact_sheet.py grid reviews/YYYY-MM-DD_ui-strike/sheet.png reviews/YYYY-MM-DD_ui-strike/*.png --cols 3 --title "Strike what you do not need"`, owned by `game-asset-generation`), open it so it renders inline, and let the user mark lines (numbers in chat are enough).
- Remove what was struck **and the variants of the same slot** (the same plate on other result screens), and report that you did. List similar unstruck lines elsewhere and ask about them. Removing something the user did not strike is `⛔ GATE-SCOPE`.
- Say what the player loses. In the source project the loss screen stopped saying which wave or enemy won, and a "retry on easier difficulty" button lost its explanation — acceptable, but the user had to see that trade-off. Record lost information as an open question in `design/ui-spec.md` §17.
- Keep removed strings in `design/script/strings.csv` with `state=hidden` (`game-writing`) so they can return; keep their tests dormant, not deleted.
- For each remaining line ask: does the player need this to act now?

## 4. Explain every rule before it matters

Unexplained rules read as unfair; unexplained states read as bugs.

| Situation | Do |
|---|---|
| A new mechanic, counter or resource | An explaining line (story or hint) before its first use and a short reminder when it first fires — wording by `game-writing` |
| A new enemy type | One first-encounter notice: "New: <name> — what it does" |
| A disabled control | It explains why on tap (short toast + deny sound); never silently ignores the tap |
| An interactive map object | A hint, a hand cursor under a mouse, long-press info under touch |
| A unit that stops working | A visible status tag ("jammed 3 s") |
| HUD actions | Short visible labels under icon buttons at least in the first levels; nothing hover-only (hover does not exist on touch) |
| Numbers | Every number has a unit or icon so time, charges, cost and bonus look different |
| Narration | Speaks only when something new appears; never repeats what an icon already shows |
| Level intros | Talk about the situation, not about game jargon like "waves" |

## 5. Goal popups for non-default win conditions

Players assume their genre's default goal (tower defense: survive all waves; platformer: reach the exit). When a level is won or lost by a counter, a timer or a bar instead, they feel cheated if they miss it. An unlabeled "1/30" in the source project did not say what to survive, and the user asked for the goal to be "obvious for the player".

- A goal card opens **before the first wave on every start of that level** (not once per profile): the target and the expected duration, two sentences, numbers read from level data. Write "at least 7:30", not "7:30 in all" — delays can extend the time.
- The HUD counter carries a word ("Boats 1/30", not "1/30"), larger than other counters.
- The first wave banner repeats the goal in a few words.
- A goal card is a per-level objective; tutorial cards are per-mechanic and pause only the first time. Both rules hold.
- Confirm what the user means by ambiguous words such as "popup" (a card at the start, or a permanent plate) before building.
- Check in a browser (with `game-testing`): the card opens first, its numbers match the data, the counter fits the top strip without touching lives or pause, the banner repeats the goal, the card returns on a restart.

Example (fictional): Fog Watch is won by a timer, not by clearing the map, so every night opens with a goal card — "Keep one harbor lamp burning until dawn. Eight waves, a new one every 30 s: at least 4 minutes." HUD: "Dawn: wave 1/8". First banner: "Wave 1 of 8 — hold until dawn".

## 6. Input-aware wording

Every string that names an input — hints, dialogue, item and perk descriptions, tooltips — goes through one pointer-aware function: "Tap" under a finger, "Click" with a mouse. Detect with `(pointer: coarse)` plus the last input event. Tutorial hints alone are not enough: in the source project dialogue lines, perk descriptions and a loadout hint still told mouse players to "tap". `game-writing`'s `strings_check.py` flags "tap"/"click" in source strings; this skill checks rendered screens under both inputs.

## 7. Player-facing failure messages

When the game cannot continue on the player's device (graphics lost, out of memory, a failed load), stop the loop and audio, block input beneath, and show a short message every time it happens:

```
<Title — the user's choice; a casual one is fine>
<Likely cause, hedged: "The game may be using too much memory.">
- Close other tabs.
- Close memory-heavy apps.
- On a phone, try a laptop.
<What happens: "The night will start over.">
[Reload]
```

The user owns the wording and decides when it shows; ask both. In the source project the agent first built a silent auto-reload; the user replaced it with a message like this, shown every time — tips reduce repeats and keep trust. Detection and recovery are `game-performance`'s; this skill holds the copy and the behavior in `design/ui-spec.md` §15.

## 8. Minimal text vs clarity — which wins

Never add text unasked. Screens the user called overloaded stay minimal. Clarity elements the user asked for (goal cards) or that live strictly in context (one-line first-encounter notices, deny toasts) are fine, but propose them first. Always list the information that a removal costs the player.
