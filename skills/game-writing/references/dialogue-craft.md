# Dialogue craft — frame, scenes, voices, hints, errors

Open at procedure steps 3, 5 and 6: writing the intro frame, voice sheets, cutscenes, battle lines and hints. Examples use Fog Watch (`../game-story/references/fog-watch-story.md` has its full story frame).

Fog Watch, used in examples here, is the plugin's fictional running example: copy the format, never its names, lines or numbers into the user's documents.

## 1. The intro frame

The first scene states the frame in plain words. Checklist (also in `templates/intro-frame.md`):

1. who the player is (role, not only a name);
2. where we are;
3. what was good before — shown on screen if possible;
4. what broke, who broke it, and what that character is;
5. what the opposition wants (if there is a villain);
6. what the player must do, and how to win in one sentence;
7. the deadline, as a number;
8. what happens if the player fails;
9. the enemy factions by name;
10. the one world rule tied to lives;
11. each ally's job (or the guide's).

Why: after the source project's first playtest the user said the texts were "very AI" and that it was unclear what the villain wanted. Compressed AI-written plots skip the "why"; players fight enemies they cannot name for reasons they cannot state. The user then rewrote the intro to add what the place is, who the player is, a motive with stakes, and a line establishing what the villain is.

Rules: a narrator only at the start and the end; in the middle a guide character gives context. Address the player as "you" in narration. Repeat key nouns instead of synonyms.

Fog Watch intro (draft quality, before the user's rewrite):
- Narrator: "Saltmere was a small harbor town where every window had a lamp, and the lighthouse kept the fishing fleet off the rocks."
- Narrator: "Then a fog rolled in from the sea that did not drift with the wind. It crept toward the lights and put them out, one by one."
- Maren: "I keep the Saltmere light, and tonight it's the only light left. If it goes dark, the fleet hits the rocks when it comes home in six nights."
- Murk: "I am the Murk, and I am tired of your little fires."

## 2. Explain every rule before it matters

List every HUD element, counter, currency, goal and mechanic the player meets in the first battle. For each, find the first line that explains it and the first scene where it is visible. A term with no explaining line before first appearance is a gap.

- Add an introduction line before first use and a just-in-time reminder when the rule first fires in play (a one-time line on the first creature that reaches the lighthouse: "That one put out a harbor lamp. Ten lamps, and the night is lost.").
- Stage visuals so any object a line refers to is on screen before a character mentions it.
- Check that explaining lines defined in data are actually triggered (`strings_check.py usage` and a play-through). In the source project a mechanic and its world rule were mentioned but never explained; the explaining lines existed in data but the game never fired them, so the enemy effect, the loss title, the lives and the currency all made no sense.

## 3. Cutscenes are exchanges

- Lines answer each other. Each character's entrance has a reason. Each scene answers: where are we, what is wrong here, what do we do next.
- Each post-battle scene names who or what is needed next and why — that is the motivation for the next level.
- Ban identical line templates across chapters. In the source project the same "X is safe. I'm in!" template appeared three times in a row, recruited allies were collected like tokens with no stated purpose, and the villain never introduced himself; the fix rewrote more than half of the cutscenes.
- Present a before/after table per cutscene for approval before editing any canon document.
- Time reaction lines to what is on screen: place a reaction during or just before the event, splitting the event into beats (warning → line → event → line). A panicked reaction that played over an empty sky, after the event had finished, broke the scene.

## 4. Voices — one sheet per recurring speaker

Template: `templates/voices.md`. Fill from `design/story.md` §9 and the character files.

- **Role-first introduction.** Each character's first appearance contains one line that states their role ("I keep the Saltmere light"; the villain may say it: "I am the Murk…"). Reuse the role words on cards, boss subtitles and finale lines.
- **A want and a job in the plan.** "The player does X; this character enables Y." Helpers enable; the player decides.
- **Speech habits.** How they address people, sentence length, questions or orders, contractions, what they notice first. Fog Watch: Maren — plain, practical, names people; Pip — quick, curious, points at things on screen; the Murk — slow, soft, long sentences, calls lights "little fires"; Ines — brisk orders, nautical words; Arlo — very few words.
- **Banned words per character**, including catchphrases that belong to someone else. In the source project three characters shared one catchphrase; one shared neutral voice is a machine tell (`text_tells.py` reports phrases shared by several speakers and speaker profiles that measure alike).
- **Concrete details instead of abstractions.** When a line states a general benefit or emotion, swap it for an object, place or action already in the art or mechanics. "The town is safe again." → "The market lamps are back on, and Tobi is already arguing about the price of cod." List any new detail as an invented fact.
- **Voice check.** Cover the speaker names in a scene; if you cannot tell who speaks, rewrite.

## 5. Lines true for every hero and every name

- Shared narration must fit every selectable hero and gender. Personalize with player-entered values through placeholders resolved by the scene player (`{keeper}`), resolved before measuring or animating (a typewriter effect uses the string length).
- Cap player-entered names (the source project used 20 characters) and use the maximum length in every length check (`text-rules.json` → `placeholders`).
- Never leave an unresolved `{` on screen; `strings_check.py` flags unknown placeholders, and capture shows what renders.

## 6. Hints and tutorial lines

Hints say what to press, when, and what happens. The trigger is explicit, word order follows the order of actions, and each tool mention says what it does.

| Before | After |
|---|---|
| Build first. The first wave starts when you're ready. | Take your time building. The first wave won't start until you tap the wave button. |
| Tap it when lots of fog is under it. | Wait until a crowd of fog is right under Pip, then tap. |
| Foghorns are useful. | A foghorn slows every creature near it, which gives your lanterns time to burn it away. |
| Lantern, foghorn, bell. | A heavy drifter shrugs off lanterns; a foghorn holds it in place. |

Use the plain-style editing method (verb first, one action per sentence, cause before effect, reading grade about 3–5) for hints and UI only — never for character dialogue, where it flattens the voice.

Write the input verb once ("tap") and let one pointer-aware helper convert it to "click" for mouse users on every render path. In the source project the helper worked in hints and menus but the battle message strip bypassed it, so desktop players were told to "tap". `strings_check.py` fails on "click" in source; `game-testing` renders hints under a mouse profile.

## 7. Descriptions, cards and result texts

- Card subtitles state who or what something is (from the voice sheet's role line). Result and rank texts tell the player how to reach the next level.
- Drop evaluative tails that repeat another field. "Harbormaster. Never late, never wrong." → "The harbormaster. She gave Maren the foghorn." · "A solid night. The Murk noticed." → "A solid night. Let fewer than three lamps go out for three stars." · A tower blurb "Great against crowds." next to a "Best against: crowds" field → cut.
- For each description ask: does it add a fact not shown elsewhere on the card, or an action for next time? If not, cut or rewrite.

## 8. Error messages

For errors the player did not cause:

1. a soft title naming the symptom (a soft opener such as an interjection is allowed here, unlike in labels and buttons);
2. the likely cause, hedged if the game cannot know it ("This can happen when your device runs low on memory");
3. 2–3 steps the player can actually take ("Close apps you aren't using", not "close heavy apps");
4. what happens next, stated plainly ("The night will start over.");
5. one button.

For each sentence ask: does the game actually know this? Can the player act on it? Show the before/after to the user; the user's own wording wins.

## 9. Per-mode templates

Goals, loss reasons, tips and result titles are selected per mode, and every template is rendered for every mode it can appear in. A shared loss screen in the source project told players in the final mode about a mechanic that mode did not have. Keep a list of text keys used by results and HUD per mode; ask `game-testing` for a test that renders win and loss text in every mode.

## 10. One text module, whole sentences

- Every player-visible string lives in one text module in code, including text drawn on a canvas. A banner drawn with `fillText` from a literal in render code was invisible to exports, proofreading, the case switch and translation.
- Sentences assembled at runtime from fragments cannot be proofread as phrases (one guide line was built from dozens of fragments). Prefer whole-sentence templates with named placeholders; for assembled lines export rendered examples for review.
- Grep render code for literals (quotes and backticks after `fillText(`, `textContent =`, `innerText =`):
  ```bash
  grep -rnE "fillText\(['\"\`]|textContent\s*=\s*['\"\`]|innerText\s*=\s*['\"\`]" game/src
  ```

## 11. Reading in play order

Before calling dialogue done, export the whole script in play order (`strings_check.py export --format play-order`) and read it as a newcomer, in one sitting, aloud if possible. Look for gaps between scenes (why are we here, what is this counter, what happens if), lines that do not answer the previous line, and claims that disagree across scenes (who controls what, how many, by when). Resolve number disagreements against the approved script and `design/story.md` fact sheet; change the game only where it deviates.
