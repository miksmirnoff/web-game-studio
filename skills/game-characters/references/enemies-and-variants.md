# Enemies, bosses, variants, guides

Open in steps 7–8. Paths are relative to the skill base. "Example (fictional)" rows show format only; never copy them into the user's files.

## 1. Enemy families: a readable horde

Each regular enemy type gets one silhouette, one recognizable detail, one attack and one trait. The elite is the same family, visibly bigger and armored. Abilities multiply animation, effects, UI warnings, balance cases and tests, and players cannot read them on a phone anyway. In the source project buffs, traps, pass-through, laser sights and rotary guns were cut from regular enemies, then boss throws, rockets, beams, summons and second phases too; the creator valued shipping over spectacle. The final set was a few families with two tiers each.

Fill the enemy table in `design/characters/roster.md`:

| Family | Regular | Elite | Health / speed / armor / damage | One trait | Countered by | Silhouette |
|---|---|---|---|---|---|---|
| Example (fictional): crawler | crawler | crawler-shell | medium / slow / low / low | climbs rocks and walls | lantern, beacon | low wide dome |
| Example (fictional): wisp | wisp | wisp-dense | low / fast / none / low | slips past slow towers | lantern, foghorn | small teardrop |

Rules:
- Reject any regular-enemy ability that needs its own UI warning. Offer it to a boss, or cut it.
- Silhouettes of different families differ at the smallest size (check with `scripts/lineup_board.py --iou`).
- Enemies that are controlled by the villain can share one marker the player learns once (glowing eyes, a fog collar) that flips off on victory. Never use the reserved warning color of the art bible on characters.
- Numbers in the table are placeholders until `game-testing` balances them; mark them `PLACEHOLDER: <why>`.

## 2. Elites: a new sheet when the body changes

Editing the base sheet preserves the body, so the elite stays indistinguishable. Default: a new sheet with the base's head text copied verbatim and a bigger body in head units, at a wider aspect ratio. Try an edit only when the change is armor or accessories, and accept it only if the lineup shows the elite clearly bigger. Example (fictional): `crawler-shell` keeps the crawler's eye cluster text verbatim and gets "about 1.4 times the crawler's width and height, three overlapping barnacle plates on the back".

## 3. Bosses: big and tough by default

A boss is "bigger, tougher, same attack as its family" unless the user asks for a mechanic and it is budgeted (`GATE-SCOPE`: art, effects, UI warning, balance, tests). Spectacle comes from the entrance: a camera move, a title card, a music change. A boss must still differ from its family's rank and file by body type or scale; a boss that read as a regular enemy was rejected in the source project. Bosses usually start from a reference-free design sheet (explicit yes) with the villain side's style paragraph. Example (fictional): `murk-heart`, a fog whale three lanes wide, enters in the last wave of night 6 with ×12 health.

## 4. Variants with their own faces

Variants (gender, age) must match the base so code can swap them, but the model copies the base face or invents a different pose. In the source project one female variant got the male face and coat, and a code-drawn variant shared the base face until it got a narrower chin, smaller nose and fuller lips. Players notice identical faces at once.

Order: base sheet approved → variant sheet (`templates/prompts/variant-sheet.txt`) → variant stand frame → variant item frame with the base item frame as Image 3, "only for how the hands hold it".

- The base sheet's role is limited to outfit, gear, colors, rendering, camera and layout.
- The variant's canon block describes the face, body and hair in words, with 3–4 distinguishing face features (jaw, nose, lips, eyes). Give each variant its own `canon <id>-<variant>` fence.
- For poses, the base variant's approved frame of the same pose is the pose, camera and grip reference, and the direction is restated in words.
- Check each variant against its own concept, and every expression per variant.
- During cut-list planning, ask whether the variants are even visible at sprite size. If they only show in portraits, generate portraits, not full chains.

## 5. Good and evil states, before and after

Make alternate states as single-change edits of one accepted image: the same face with changed light and expression. Generate the good version first and the evil one as an edit. Check the style against the anchor before working on mood details.

## 6. Guides and mascots

A guide character explains rules and reacts to play. Offer 2–3 directions early (human, robot, creature) and do not impose one. A human guide invites choices about ethnicity, age and gender that can stall approvals; a robot or creature avoids that, which is why the source project's guide became a robot. If the guide carries a brand (only when `design/goal.md` switches the brand layer on), build it from the brand mark's shapes, feed the real logo file only as a shape reference, leave a blank glowing panel where the mark goes, and overlay the real logo in code. Draw all facing views instead of mirroring when the mark is asymmetric. The source project's guide took several versions; show 3 body variants on one sheet and crop the chosen one instead of regenerating. Example (fictional): `pip` is a robot gull with a single lens eye and no branding.

## 7. Non-humanoid characters, vehicles, creatures

- Use a people-free style reference (an approved prop or creature sheet), never a character sheet.
- Specify the silhouette type and the associations to avoid, phrased as surface properties: "long and boxy with a wedge bow, smooth flanks with no fins, tail or round windows". Streamlined "futuristic" vehicles drift to fish, shark or submarine shapes.
- Check the first result as a black silhouette before detailing.
- Head units do not apply; give proportions relative to the hero ("about as tall as the keeper's knee").
