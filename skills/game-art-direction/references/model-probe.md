# Model comparison probe: choosing an image model per asset class

Open this before the first paid image of the project, and again before any set is regenerated in a different model. No budget for generation: go straight to §Zero-budget path. Template: `templates/model-comparison.md`, saved as `art/style-frames/model-comparison.md`.

## Why a probe

Models differ in style fidelity, camera obedience, real transparency vs a painted checkerboard, text avoidance, reference handling and price. In the source project a 2 models × 2 assets test cost about 11 credits; a wrong model discovered mid-batch costs the whole batch. The test also measures the real unit price, which estimators do not give reliably.

## Design

1. **Pick 2–3 candidates** from the live catalog via `game-asset-generation` (its provider adapters in `../game-asset-generation/references/providers/` say how to list models and read the parameter schema). Choose by asset class: painterly characters, clean objects/icons, wide backgrounds, pixel art (a dedicated pixel-art model), 3D (an image-to-3D model). Do not pick from memory: catalogs change weekly.
2. **Same content for every model**: one character design sheet from the draft bible (the main hero, empty hands, plain light backdrop) and one second asset of a different class (an object or a slice of background). Use the draft direction, era line and palette.
3. **Each model in its own documented syntax** — before writing each prompt, open `../game-asset-generation/references/prompting/<family>.md` for that model; build the prompt with `canon.py build --family <family>` from the draft bible blocks (the bible is locked only after GATE-STYLE, so the probe uses draft canon and says so in the prompt file's Goal), lint it with `prompt_lint.py`. Comparing a model fed with another model's syntax measures the prompt, not the model.
4. **No references yet** unless the user has an in-house image: outside references are never uploaded.
5. **One spend approval for the whole probe**: ⛔ GATE-SPEND through `game-asset-generation` (provider, models, number of jobs, unit price — unknown until the first run, say so — total, cap). It runs the jobs, logs them in `docs/generation-log.jsonl` and shows each result the moment it exists.

## Judge at real size

Build one board per asset with every model side by side:

```
python3 <skill-base>/scripts/size_board.py --root . art/style-frames/probe/hero-modelA.png art/style-frames/probe/hero-modelB.png \
  --heights 100,36 --out art/style-frames/probe/hero-board.png
```

Also show 100 % crops of faces, hands and edges. Fill the scoring table (✓ / ~ / ✗):

| Criterion | Why it matters |
|---|---|
| Identity holds across views | sheets are the parent of every later frame |
| Style match to the direction | the main reason for the test |
| Camera and aspect obeyed | camera numbers are followed loosely; a missing aspect ratio silently gave a stretched 4:3 sheet |
| Detail quality at 100 % | mush or artifacts show here first |
| Empty hands, no extra props | props leak into every later pose |
| No text, letters or logos | they must be blank for code overlays |
| Clean backdrop or real alpha | decides whether cut-outs are free (flat backdrop) or paid |
| Readable at real size | the player never sees the 2k image |
| Measured unit price | from the balance delta, not the estimator |
| For objects: silhouette, "gadget not weapon", glow placement | item readability and filter safety |

Recommend one model per asset class with one reason, and record the user's pick in the art bible's "Models per asset class" table and in DECISIONS.

## Rules that follow from the probe

- One model per character chain: switching models mid-chain starts a new sheet.
- Before regenerating an existing set in a new model, run the same probe beside the current art (one character, one background) — never switch on a blog post.
- Read the model id from the job record (`gen_log.py` and the provider's job query); a provider gallery once showed a different model name than the one that ran.
- Re-measure the unit price when model, mode or resolution changes, or when the price note is older than a few weeks.

## Zero-budget path (no paid generation)

Use it when `docs/BUDGET.md` has no money for image generation, or the user prefers it. The decisions stay the same — style frames of one subject and moment, judged at real size, picked at ⛔ GATE-STYLE — only the source of the frames changes. Offer the routes with one recommendation:

| Route | Fits | How | Record |
|---|---|---|---|
| Drawn by code | flat, geometric or vector looks; pixel art; UI-heavy games | the agent draws 1–3 frames in canvas or SVG from the direction line; the same code later draws the game | the script path under `art/style-frames/` |
| CC0 asset packs | a look close to an existing free pack | pick 1–3 packs that match the direction; build the frames from their files | license, source URL and author per file in `art/style-frames/LICENSES.md` |
| The user's own drawings | the user draws, paints or has photos of sketches | scan or photograph; the agent cleans and composes | "own work" in the same file |
| Local model | a machine that passes the hardware check | `../game-asset-generation/references/providers/local-comfyui.md`: hardware check first; every model download is a ✅ CHECKPOINT with its name and size | model name, URL and license |

Rules:
- Free tiers of paid services change often: name one only as "free tier, as of <month year> — verify live", never as the plan.
- Mixed licenses in one frame are fine only if each file's license is recorded; never use a pack whose license is unclear.
- The art bible's "Models per asset class" table names the route instead of a model ("code-drawn", "CC0 pack <name>", "local SDXL <checkpoint>").
- GATE-STYLE, the Locks row `art/style-frames/<class>` and the art-bible checkpoint work exactly as on the paid path.

## Facts from the source project (as of Dec 2026 — verify live)

Verify through `game-asset-generation`'s adapter for the provider (it lists the live-probe checklist and how to read balance deltas).

- On the aggregator used (Higgsfield), no image model had a negative-prompt field; Gemini-family models (Nano Banana Pro, Nano Banana 2) followed positive descriptive prose best and defaulted to 1:1 when no aspect ratio was set.
- A GPT Image model on the same platform was cleaner at 100 % than its alternative mode, slightly cheaper, and left empty space for menu buttons in backgrounds by itself.
- A 2k image cost about 2 credits on the Gemini-family model (some runs showed 4); a 4k map about 4 credits. Prices drift: always measure with one probe.
- Content-filter refusals were not charged and triggered on words, not intent (see `prompt-discipline.md`).

## Genre and dimension notes

- **Pixel art:** compare a dedicated pixel-art model against hand pixel work on one sprite at its real grid size; judge at 1× and 4× nearest-neighbor, never smoothed (`size_board.py --pixel`).
- **3D:** the probe is concept image → image-to-3D model → a turntable render at game camera and size; judge topology and texture at game size, not the concept.
- **UI-heavy games (idle, card):** make the second probe asset an icon set of 4–6 objects on one sheet; icon consistency decides the model more than characters do.
