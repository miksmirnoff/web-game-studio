# Style discovery: references, mood vocabulary, era, "not this"

Open this before the first conversation about the look, and again whenever the user rejects a direction. Everything here is free: no paid run happens until the art bible has a draft direction and the user has seen the free aids.

## Why this comes first

- In the source project the user rejected four style directions in one evening (rustic, ordinary, "a millennial in skinny jeans", too dark) before anyone wrote down what the words meant. It converged in one round once the direction was written as materials plus an avoid list.
- A "technical" test image made without a style target produced nothing reusable and anchored the talk on a look the user never chose. The user stopped that run and asked for references first.
- Several days of style documents written for a flat-fill style became obsolete the moment the user approved a volumetric image. Write the direction in words now, but lock it only on an approved image (see `art-bible-guide.md`).

## 1. One batched question round

Ask in the user's language, all at once, each with a recommended default (use AskUserQuestion when available). Skip what `design/concept.md` already answers.

1. "Which 2–5 games, films, books or images are closest to the look you want? For each one: rendering, palette, proportions, UI, scale, camera — which should we take, and which not?"
2. "When you say *<mood word>*, which is closer: (a) <reading A>, (b) <reading B>, (c) <reading C>?" (write the readings yourself; see section 3)
3. "Which era should people and objects belong to: present day, a past decade, near future or fantasy? Any role names that sound magical or old but should not look it?"
4. "How violent can hits look: none, sparks and confetti, or blood?"
5. "Will the player change the outfit or colors of their character?" (a yes forces code, rigs or masks for that character — see `asset-strategy.md`)
6. "Cute, cozy, serious or creepy — and how far: are scary faces fine for your youngest player?"
7. "Do you want to see every image the moment it exists, or contact sheets per batch?" (default: every look image inline, poses and frames as sheets)

Record every answer that is a preference as a rule in `docs/TASTE.md` (Art section) with the user's words.

## 2. References: what to take from each

A reference mixes many properties; the model and the agent copy all of them unless told otherwise. In the source project, copying a reference game's hero scale ("a third of the screen") broke tower-defense readability; the user had to say "graphics and style only, not scale".

- Fill the References table in `design/art-bible.md`: reference (described in words), governs, take, do not take.
- Derive on-screen sizes from this game's camera and crowd size, never from the reference.
- Never upload or name another game, studio, franchise or character to an image model. Translate the reference into a written breakdown (medium, line, shading and light, palette, texture, proportions, background treatment) and design original details. Rights risk aside, models copy recognizable compositions when given them.
- "Make it like <famous thing>": answer with 2–3 original variants that keep the quality the user wants (scale, menace, mood) in 3–5 neutral features. Keep the pointer only in notes ("reference: X, described in words only").
- After two misses from words, ask: "Can you send any image close to what you have in mind?" Read it, describe its type in words, never pass it to the model. In the source project a villain vehicle went shark, submarine and cocoon from words, then converged in one step once the user sent a picture of the type they meant.

## 3. Mood words → concrete visual vocabulary + "not this"

Mood and genre labels map to clichés the user did not mean. "Solarpunk" became rustic brass, canvas and ferns, which the user called rubbish; "futuristic" alone did not move a hero who looked ordinary. Both converged once written as materials.

Method:
1. For each mood word, write 2–3 concrete readings: materials, shapes, light, color, era.
2. Show them as words first (free), then as small probes only if the user cannot choose.
3. Write the winner as one direction line: **"Direction: X meets Y. Take from X: … Take from Y: … Avoid: …"** and reuse it verbatim.
4. Write the losing readings into the "Not this" list in the user's words.
5. After any rejection ask "What feels wrong — the face, the clothes, the era, the rendering, the mood?" and offer 2–3 concrete readings to pick from.

Example (fictional — never copy into the user's documents): a "cozy-spooky" harbor game for casual players 10+:

| Mood word | Reading A | Reading B | Reading C |
|---|---|---|---|
| cozy | warm window light (#F2B35E), knitted scarves, rounded roofs, steam from mugs | rustic farmhouse, wood grain, sepia | pastel candy colors, glossy toys |
| spooky | soft violet fog with two glowing eyes, wispy edges, no mouth | skulls, rot, teeth, gore | neon horror, glitch effects |

The user picks A + A. Direction: "Picture-book harbor at night meets gentle ghost story. Take from the picture book: gouache texture, warm lamplight against blue dusk, rounded shapes. Take from the ghost story: fog that hides and reveals, glowing eyes. Avoid: gore, teeth, sharp horror faces, glossy toy plastic."
Not this: «too scary for a ten-year-old» → no teeth, no open mouths on fog creatures; «looks like a toy» → matte gouache, no gloss.

## 4. Era line and fantasy-sounding names

Image models take role names literally. In the source project two characters with magical-sounding titles came out in medieval costume twice ("medieval again"), and an "old town" map came out historical because a list of period nouns overpowered one world sentence. Each wrong era cost a full regeneration round.

- Write one canon era line (```canon id=era```) and insert it into every prompt by script.
- List every role or place name that sounds fantasy or old, with a wearable or gadget that dates it to the game's era.
- State the era on each major prop in location prompts (for a 1950s harbor: "early electric street lamps on iron posts", "steam tugs with riveted hulls").
- Review the first sheet of each new character or place specifically for era drift.
- Avoid extra limbs and headgear that can read as religious or cultural symbols.

Example (fictional): "keeper" and "lighthouse" pull medieval towers and torches; "fog creatures" pull horror. Era line: "A small harbor town in the 1950s: oil and early electric lamps, valve radios, steam tugs, brass and canvas; nothing medieval or fantasy." Maren, the keeper, is anchored by a brass hand lamp clipped to her belt and a canvas satchel (hands stay empty on the sheet); Pip, the robot gull, by a riveted tin shell and one amber lens.

## 5. View and dimension

Models and AI game builders read "top-down tower defense" loosely and default to 3D or a moving camera; in the source project an AI game builder kept producing 3D. Write one paragraph for humans and builders with explicit negatives ("strictly 2D, no 3D models, no camera rotation or tilt, depth drawn into the pictures at one fixed angle"). In image prompts say the same positively through the camera canon blocks ("a flat 2D illustration at one fixed angle").

## 6. Free aids before any spend

```
python3 <skill-base>/scripts/style_aids.py --root . palette --bible design/art-bible.md --out art/style-frames/aids --json design/palette.json
python3 <skill-base>/scripts/style_aids.py --root . mannequin --figure maren:3:2 --figure pip:1.5:1.3 --figure fog:2.5:2.0 --out art/style-frames/aids/mannequins.png
```

Show `swatch-labeled.png` and `mannequins.png` inline. Give the model only `swatch-plain.png` (labels and hex text in a reference pull labels into the output). The palette script fails if a derived shadow is not darker than its base — the source project's first shade formula had exactly that bug.

## 7. Rejections the source project turned into rules (pattern library)

| Rejection (paraphrased) | Rule |
|---|---|
| "Too ordinary" for a futuristic hero | Futuristic written as materials: techwear, light lines, smart glasses |
| "Rustic, rubbish" for a solarpunk request | "X meets Y" direction with an avoid list (no brass, canvas, ferns) |
| "Medieval again" for magical-sounding roles | Era line in every prompt; one gadget per character that dates it to the game's era |
| "Too toy-like for the tone" (towers) | Approved same-side references always; heavier materials and scale |
| "Anime" / "a child" for a kind AI character | Hero sheet as style reference; mood through concrete facial features |
| "Four arms look creepy"; headgear read as a symbol | No extra limbs; check headgear for cultural reads |
| "Bulging, scary eyes" | Large warm irises filling the eye, relaxed lids |
| "Why does it carry that?" about an unexplained detail | Every visible detail has a one-line function |

## 8. Genre notes

- **Platformer / runner:** side camera; the hero is larger on screen (often 10–18 % of the height); the silhouette must read in motion, so test the run pose early; parallax background layers need tileable edges.
- **Puzzle / match:** pieces read at 48–64 px; shape and value carry meaning, color alone never does; ask about color-blind support in round one.
- **Idle / clicker:** icons and UI dominate; the art bible needs an icon style paragraph first, characters second.
- **Narrative / visual novel:** portraits and backgrounds dominate; add a face-framing template and one master background per place (see `game-characters` and `game-locations`).
- **Arcade / pixel art:** decide the pixel grid (e.g. 16 or 32 px units) and palette size in the direction line; use a pixel-art model or hand pixel work (see `game-asset-generation`'s pixel-art adapter); never downscale painterly concepts into "pixel art".
- **3D:** the direction line names material families, texel density and low-poly vs stylized PBR; style frames are renders of a 3D probe, not paintings (see `asset-strategy.md`).
