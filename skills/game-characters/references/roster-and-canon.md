# Roster and canon: designing characters in words before any spend

Open in steps 1–2. Paths are relative to the skill base. Examples marked "Example (fictional)" come from the plugin's made-up game Fog Watch: copy the format, never the content. Everything here is free: it happens before the first paid image and catches most design rejections cheaply.

## 1. Build the roster from the concept and the story

Read `design/concept.md` and `design/story.md`, then list every character the game shows anywhere: battlefield, portraits, cards, cutscenes, menus, store page. For each, fill one row of `design/characters/roster.md`:

| Column | How to fill it |
|---|---|
| Id | lowercase, hyphens (`maren`, `wisp-dense`). Used in file names, canon fences and the generation log. Never rename after the first run; add a new id instead |
| Role | hero / villain / enemy (family, tier) / boss / guide / NPC |
| Story function | one sentence: what the character does in the story |
| Gameplay function | one sentence: what the player does with or against it. A character without a gameplay or story function is a cut candidate |
| Silhouette idea | the one shape that makes it readable at sprite size (a flared coat, a single lens eye, a low wide dome) |
| Speaks | yes means an expression sheet and a portrait later |
| Variants | gender, age, good/evil, elite; each visible variant costs a sheet and frames |
| Render method | per surface, from `design/asset-plan.md`: code / sprite sheet / rig / raster / mask recolor |

Then fill the tables of the roster template:
- **Sizes.** Unit height on desktop and on the smallest viewport of the matrix. Derive it from the game's own map and crowd size. Copying a reference game's hero scale ("a third of the screen") broke tower-defense readability in the source project. Example (fictional): hero ≈ 136 px at 1920×1080 (≈ 13 % of the height), ≈ 48 px on the smallest window, 667×375; outline ≈ 1.5 % of the height.
- **Distinctness.** Main color, head / hair / headgear, footwear, build, heads tall, signature wearable. No two cast members share more than one column.
- **Proportions.** Heads tall per group. The source project used 2.5 heads for the lead and 3 for the other heroes, each with its own build.
- **Enemy families and bosses.** See `enemies-and-variants.md`.
- **Speaker list.** Every speaking character × every variant and state that speaks. An incomplete list caused a second portrait batch in the source project.
- **Customizable attributes.** Anything the player changes forces code, rig or masks on every surface showing it (see `code-handoff.md`).
- **Count and cut list.** Sheets + expression sheets + frames + portraits per character; runs ≈ 2 per accepted pose or new design, 20–30 % reserve for routine sets. One hero through the full chain (sheet, variant, item, three frames) cost about 20–30 credits; one enemy took 4–9 runs. Measured with one provider as of Dec 2026 — verify live with a probe; prices drift.

The roster is approved as a whole at a `✅ CHECKPOINT`: the decision with the user's words in DECISIONS and a Locks row with gate `checkpoint: roster`, State `locked`. A character added later goes through `GATE-SCOPE`.

## 2. Taste questions for characters

Ask only what `docs/TASTE.md` and the concept do not already answer, in one batch, each with a recommended default. Translate vague answers into 2–3 concrete readings and let the user pick.

1. "Which 2–5 games or images are closest to the characters you want? For each: rendering, proportions, palette, scale — take or don't take?" (Answers go to the art bible through `game-art-direction` if it is not locked yet.)
2. "Should the characters feel contemporary (hoodies, rain gear, smart glasses), historical, or fantasy (robes, staffs)? Any role names that sound magical or old but should not look it?"
3. "Tone: closer to (a) cozy and rounded, (b) sleek sci-fi, (c) gritty? Anime or not?"
4. "Will the player change outfits, colors or parts of any character?"
5. "Weapons and violence: realistic, gadget-like with light, or none? Any blood?"
6. "Guide or mascot: human, robot or creature?"
7. "Bosses: just bigger and tougher, or unique mechanics (each costs art, effects, UI warnings, balance and tests)?"
8. "Do you want to see every image the moment it exists, or contact sheets per batch?" (Default: every look image inline; poses and frames as contact sheets.)

After a rejection ask: "What feels wrong — the face, the clothes, the era, the rendering, the mood?" and offer 2–3 concrete readings. Write the answer to `docs/TASTE.md` as a rule with the user's words, and pre-check every next prompt against it (`../game-art-direction/scripts/prompt_lint.py --root .` reads the taste ledger and the bible's lint block; add `--ban-file` for extra words).

## 3. Distinctness before description

Before writing a new character, put the approved members' heads, main colors and footwear side by side. Give the new one values none of them has. Generic descriptors fall back to the model's default and to the hero in the reference: in the source project "tousled and swept up at the front" reproduced the first hero's quiff and "chunky tech boots" reproduced his boots. State the shared team traits explicitly (example, fictional: warm lamplight accents, brass fittings) so the cast still reads as one side.

## 4. Bodies in head units

Write builds as ratios the model can see: "about three heads tall; shoulders about two head-widths wide; legs about one head long". Adjectives are applied weakly: "noticeably slimmer" changed a figure by 2–8 %, while a head-unit measurement narrowed the waist by about 20 % and the legs by 10 %. "Tall" and "long legs" produce realistic seven-head figures in a stylized cast, and a requested 3.5-head figure came out about 4.7 heads, so measure the result. Under a long coat, body measurements change almost nothing (0–4 %): change the cut of the garment (fitted, flared) instead. For bulky figures choose a wider aspect ratio.

## 5. The era line

When a role name or setting sounds fantasy or old (keeper, wizard, master, shepherd, old town), make sure the art bible's `era` block dates the world (every template inserts it), end the character's canon with one sentence that dates the character's clothes, and give the character one signature wearable or gadget of that era. Image models take role names literally. Example (fictional): "She dresses in practical 1950s work clothes, with no Victorian, medieval or fantasy costume." Avoid extra limbs and headgear that can read as religious or cultural symbols.

## 6. Face recipes

Describe mood through concrete features: iris size and color, lid position, brow angle, mouth shape. Abstract words ("kind", "wise") default to anime, childlike or stern faces; a kind guide went through four iterations (anime → child → villain look) before concrete features fixed it.

| Mood | Recipe |
|---|---|
| friendly | large warm irises with a highlight filling most of the eye, relaxed slightly lowered lids, soft closed smile |
| determined | level brows slightly drawn together, steady gaze, mouth closed in a straight line |
| worried | inner brow ends raised, eyes slightly wider, lips pressed |
| angry (villain) | narrowed eyes, brows drawn down and together, a tight cruel grin; ask for "angry", not "haughty" (it reads as smug) |
| visored characters | mood through brows and mouth; state that the visor stays over the eyes |

Check every new face for unintended reads: bulging eyes, childishness, smugness instead of anger, shading under the lips that reads as stubble. "Huge white cartoon eyes with small dark pupils" looked frightening on a darker-skinned hero; describe irises, not pupils.

## 7. Details need reasons

Every visible detail gets one sentence: role, mechanic or story beat. The creator in the source project asked about each unexplained detail (a kettle on a belt, drones without a mechanic). Prepare the answers before showing a sheet, and delete details without one.

## 8. Writing the canon block

The canon block is the single text source of a character's look. Scripts copy it into every prompt; nobody retypes it.

- English, present tense, drawable sentences only: face, hair, build, outfit, materials, colors, footwear, signature item. No purpose, lore, future plans or rationale (they dilute attention: 1,000+ word prompts full of purpose statements produced bulging lidless eyes, long legs and the wrong camera).
- Colors as "name (#hex)" on an object: "a harbor-teal (#2F7F86) waxed-canvas rain coat". A bare hex is ignored. Hex only for palette anchors and brand-critical colors; skip it for incidental ones.
- Materials named precisely, because one word changes the garment ("puffer vest" instead of "smooth softshell" produced a quilted jacket).
- Nothing in the hands, no weapon words, no effects, no text.
- Keep skin, hair and fabric words out of the shared style paragraph in the art bible; there they pull every next character toward the first one.
- After edits that changed the approved look, append the edit phrase to the end of the block, in order, so the next prompt carries it.
- Fence it so `../game-art-direction/scripts/canon.py` finds it: a fenced block whose info string is `canon <id>` (or `canon id=<id>`). Ids are unique across the bible, characters, items and locations; `canon.py list --root .` shows them all.

Length guide: 6–12 sentences, 90–180 words. A full sheet prompt built from it should land at 150–450 words; reference-free design sheets up to about 1,000 words were accepted in the source project only when every sentence was visual.

## 9. Example (fictional): Fog Watch

Never copy this into the user's files. Roster excerpt (sizes: hero ≈ 136 px desktop, ≈ 48 px on 667×375):

| Id | Role | Story function | Gameplay function | Silhouette idea | Speaks |
|---|---|---|---|---|---|
| maren | hero | keeps the Saltmere lighthouse burning for six nights | the player builds and upgrades as Maren | flared knee-length coat, tall collar | yes |
| pip | guide | Maren's robot gull, explains each new rule | drops the flare when the player taps | round riveted-tin body, oversized wings, one amber lens eye | yes |
| crawler (3 tiers) | enemy family | the Murk's first creatures | slow, climb the rocks | low wide dome; tiers taller, with plates | no |
| wisp (3 tiers) | enemy family | the Murk's scouts | fast | small teardrop; tiers bigger and denser | no |
| drifter (3 tiers) | enemy family | the Murk's heavy fog | slow, tough | tall rolling bank; tiers wider | no |
| murk-heart | boss | the heart of the Murk | last wave of night 6, ×12 health | a fog whale three lanes wide | no |
| ines | NPC | the harbormaster who asks for help | none (portrait only) | — | yes |

Canon block for `maren`:

```canon maren
Maren is a lighthouse keeper in her late thirties, about three heads tall, with a sturdy build: shoulders about two head-widths wide and short strong legs.
She has a round face with warm brown skin, thick straight eyebrows, large dark-amber irises with a bright highlight, relaxed slightly lowered lids and a small confident half-smile.
Her hair is black, cut in a short blunt bob that curls outward at the ends under a knitted navy (#22304A) watch cap.
She wears a harbor-teal (#2F7F86) waxed-canvas rain coat that reaches the knee, with lamp-amber (#F2B35E) piping along the seams, a tall stand-up collar, two large square patch pockets and a flared hem.
A cream (#EFE6D2) cable-knit sweater shows at the collar.
She wears dark navy work trousers tucked into tall glossy navy rubber boots with thick ridged soles.
A round brass-rimmed pocket barometer hangs on a short chain at the left side of her chest, and a small brass hand lamp is clipped to her belt.
She dresses in practical 1950s work clothes, with no Victorian, medieval or fantasy costume.
```

Details with reasons: barometer — story: she reads the fog before it comes; UI: its needle is the wave timer. Tall collar — silhouette: makes her readable at 36 px. Flared hem — silhouette and motion: code can swing it when she walks. Hand lamp — the `signal-lamp` item of `game-items`: clipped to the belt in the base look, raised in scenes.

Customization: coat color is a player choice (3 presets), so the battlefield unit and the selection card are code-drawn with a mask recolor; the dialogue portrait shows the default coat and is the only painted surface, or it also gets a coat mask.

## 10. Other genres

The roster method is the same everywhere; what changes is the size and the surfaces. Short notes per genre are in `genre-notes.md`.
