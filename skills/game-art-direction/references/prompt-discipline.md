# Prompt discipline: length, positive phrasing, vocabulary, the prompt file

Open this before writing any image prompt in this skill, and hand it to `game-characters`, `game-locations` and `game-items`. Before writing the prompt, open `../game-asset-generation/references/prompting/<family>.md` for the chosen model (syntax, limits, what it ignores, a checked example) and the provider adapter in `../game-asset-generation/references/providers/` (parameter names), including for a quick probe. Remembered rules decay between sessions and after context compaction; in the source project the user had to ask repeatedly over a few weeks to follow the model's rules, and one check found 4 errors in a prompt the agent considered ready.

Prompts are written in English, whatever language the user speaks. `prompt_lint.py` warns (`language`) when a prompt holds non-Latin letters or few common English words. Text that must appear in the image in another language is quoted exactly and passed with `--allow-text "<that text>"`; never translate the canon blocks. When the user does not read English, show a short summary of the prompt in their language at the checkpoint (`../game-studio/references/gates.md` §2).

## Pipeline for every prompt

Run from the game project root; `<skill-base>` is this skill's base directory.

```bash
python3 <skill-base>/scripts/canon.py build --root . --template <skeleton or template> \
  --out art/<class>/<id>/prompts/<purpose>-v<N>.md --set pose="..." --family <family> --kind <kind>
python3 <skill-base>/scripts/canon.py check --root . art/<class>/<id>/prompts/<purpose>-v<N>.md
python3 <skill-base>/scripts/prompt_lint.py --root . art/<class>/<id>/prompts/<purpose>-v<N>.md
```

`build` records the family and kind in the file, so `prompt_lint.py` lints against the right guide and reads `design/art-bible.md` (lint block, era line) and `docs/TASTE.md` by itself. `build` refuses a canon block that is still template text (`<…>`), and the linter fails a prompt that contains one. Edits and action frames of an approved image (`--kind edit`, `action`) skip the era-line check: they change one thing and keep the rest. `prompt_lint.py --list-families` shows the families and their length bands. Then fill the Rules check and Taste check sections and hand the file to `game-asset-generation` (which asks GATE-SPEND, runs, logs and shows the result). Lint errors block the run; warnings need a one-line justification in the Rules check.

## Length: drawable detail only

- Nano Banana and GPT Image: about **150–450 words** (frames from an approved sheet may be shorter, from 80). Edits: **30–150 words**. Reference-free design sheets may reach ~1,000 words only if every sentence names a visible attribute (accepted sheets in the source project were all visual at about that length). Other families have their own bands (FLUX 30–80, Seedream 40–300, pixel models a short subject line): the family file and `prompt_lint.py` agree.
- Why: image models treat all text as instruction and long prompts dilute attention. A 1,043–1,270-word sheet prompt full of purpose statements, "weapons added later", per-view inventories and closed lists produced bulging lidless eyes, long legs and the wrong camera, and buried the style paragraph at the end. Too short fails as well: a "style block + NOT line" prompt lacked the details needed to resemble the reference.
- Read the prompt sentence by sentence; delete any sentence that names nothing drawable: purpose, lore, future plans, rationale, per-view inventories, closed lists, hex for incidental colors. Keep subject look, materials, pose, framing, light, style. Put the rest in the prompt file's Notes.

## Positive phrasing

Models of the Gemini, FLUX and Seedream families follow positive descriptions; "NOT:" lists get ignored or pull the unwanted item in, and the aggregator used had no negative-prompt field for any model (as of Dec 2026 — verify in the adapter). Two exceptions, both in their family files: GPT Image takes one short `Constraints:` line ("No text, letters, numbers, logos or watermarks anywhere"), and local SD/SDXL checkpoints take negatives in their own negative-prompt node. `prompt_lint.py` applies the rule per family.

| Instead of | Write |
|---|---|
| NOT: background, props | "a plain flat light-gray (#F4F4F4) background, nothing else in the frame" |
| no weapon | "both hands empty, relaxed" |
| no cars | "an empty, quiet street" |
| no text, no logo | "every surface where a letter, number or mark could appear stays blank" |
| no 3D | "a flat 2D illustration at one fixed angle" |
| no fins, no portholes (vehicle) | "smooth flat flanks with one continuous panel" |

Explicit negatives belong only in briefs for humans and builders (concept, build brief).

## Vocabulary

- **Strong verb first**: "Create a 4:3 character turnaround sheet of … for a 2D browser game".
- **Aspect ratio in the text and as a parameter** every time; defaults are often 1:1 and silently restretch compositions.
- **Hex with name and object**: "a harbor-teal (#2F7F86) rain coat". Hex for palette anchors and brand-critical colors only.
- **Bodies in head units**, never "slim" or "tall".
- **Faces by features**: iris size and color, lid position, brow angle, mouth shape. Friendly: large warm irises with a highlight filling most of the eye, relaxed lids, soft smile. Villain: narrowed eyes, drawn brows, a cruel grin ("angry", not "haughty").
- **Era on props**: name the era's version of each prop ("early electric street lamps", "steam tugs" for a 1950s harbor), not a single world sentence.
- **Function words for items**: describe parts by shape and what they do; see filter-safe vocabulary below.
- **Wordless sheets**: start sheets with "a clean, wordless sheet"; "sheet" plus hex codes pulled labels and swatch panels.

## Filter-safe vocabulary

Filters trigger on keywords, not intent; refusals in the source project were not charged, so a rephrased retry of the same operation is cheap.

| Trigger | Replacement |
|---|---|
| gun, rifle, blaster, weapon | "a handheld lamp device", described by parts |
| pistol grip | "a handle that angles down and back under the body, like the handle of a power drill" |
| stock | "a short padded rest that sits against the shoulder" |
| barrel, muzzle | "a short neck ending in the emitter" |
| "a stripe down each leg" (read as "strip down") | "a narrow piping line along the outer seam" |
| see-through | "translucent frosted" |

On a refusal: stop, diff the refused prompt against similar prompts that passed, rephrase the suspicious phrase, retry the same operation once. Do not switch to a different approach that loses the approved base (after one refusal an agent made a new sheet instead of an edit and the face drifted). Log each refusal and its trigger in the lint block.

## The prompt file

Template: `templates/prompt-skeleton.md`. Sections: Goal (not sent), Prompt (sent, inside a ```` ```prompt ```` fence), References (Image 1…n, file, job id, role), Consistency, Rules check, Taste check, Parameters, Expected cost, Notes (not sent), Result. Plain-text templates of the asset skills (`game-characters`, `game-items`, `game-locations`) are wrapped by `canon.py build` into the same layout, so every prompt file in the project looks alike. `canon.py extract <file>` prints only the text that goes to the model.

Never edit a prompt file after it has run; it is part of the generation log. A change is a new version.

## Example (fictional — never copy into the user's documents)

A sheet of Maren, the lighthouse keeper of the plugin's fictional example game. The bracketed parts stand for the canon blocks that `canon.py build` inserts; `prompt_lint.py --examples` checks this block.

```example family=nano-banana kind=sheet
Create a 4:3 landscape character turnaround sheet of the lighthouse keeper for a 2D browser game, showing exactly four full-body views side by side: front, three-quarter front, profile and three-quarter back, all at the same scale with feet together and arms slightly away from the body. Image 1 is used only as a style reference: match its rendering, outlines and shading; the body, face, outfit and colors come only from the description below. [era block] Maren is a lighthouse keeper in her late thirties, about three heads tall, with a sturdy build: shoulders about two head-widths wide and short strong legs. She has a round face with warm brown skin, thick straight eyebrows, large dark-amber irises with a bright highlight, relaxed slightly lowered lids and a small confident half-smile. Her hair is black, cut in a short blunt bob that curls outward at the ends under a knitted navy (#22304A) watch cap. She wears a harbor-teal (#2F7F86) waxed-canvas rain coat that reaches the knee, with lamp-amber (#F2B35E) piping along the seams, a tall stand-up collar, two large square patch pockets and a flared hem. A cream (#EFE6D2) cable-knit sweater shows at the collar. She wears dark navy work trousers tucked into tall glossy navy rubber boots with thick ridged soles. A round brass-rimmed pocket barometer hangs on a short chain at the left side of her chest, and a small brass hand lamp is clipped to her belt. She dresses in practical 1950s work clothes, with no Victorian, medieval or fantasy costume. Both hands are empty and relaxed. Every surface where a letter or number could appear stays blank. The background is a plain flat light-gray (#F4F4F4) field, nothing else in the frame, with no floor. [camera-characters block] [style-characters block]
```
