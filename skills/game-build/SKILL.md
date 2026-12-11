---
name: game-build
description: >-
  Use when approved concepts, an engine decision and an asset plan must become a playable game: "build the game", "turn the concepts into the game", "implement level 1", "make sprites from the concept art", "vertical slice", "parallel agents to build", "crop the avatars", "remove the AI video everywhere", «собери игру», «сделай уровень», «из концептов в игру». Writes a build brief with precedence and a testable Definition of Done per milestone; builds one level end to end and stops for the user to play it (GATE-SLICE); converts approved art per asset class (cut-outs, shared-anchor sprites, atlases, traced and code-drawn art, computed avatar crops, portrait normalization); keeps every shipped file in an asset registry with ids, fallbacks and a weight report; runs parallel agents only under the architecture contract and GATE-WAVE; closes each milestone with build, smoke, viewport walk and a STATUS entry with rollback. Produces design/build-brief.md, the game code and the asset registry.
metadata:
  version: "0.1.0"
---

# Game build

Turn locked design documents and approved art into a game the user can play — first one level end to end, then the rest. The agent builds; the user plays and decides. Approved images stay the canon: code and scripts convert them, never reinterpret them.

Resolve every relative path below from this skill's base directory (`<skill-base>`, shown as "Base directory for this skill" when the skill loads). Run scripts from the game project root with `--root .`. Talk to the user in the user's language; write project documents in that language unless the user prefers otherwise; in-game text comes from `design/script/` in the game's target language. Fog Watch examples are fictional: never copy example content into the user's documents.

## Contract

**Requires**
- `design/concept.md` with the Core Lock (`GATE-LOCK` row in the `Locks` table of `docs/STATUS.md`).
- `design/engine.md` locked: stack, architecture contract (module ownership, dependency direction, pure seeded fixed-step simulation, data files, asset registry with code fallback, the debug API `window.__game` and ready signal, mute under automation, save keys), performance budget. Owner: `game-engine`.
- `design/asset-plan.md` locked after the engine: method per asset class, surfaces, size classes, the vertical-slice set. Owner: `game-art-direction`.
- Slice content approved: images in `art/*/<id>/approved/` for every slice asset that ships as a raster (code-drawn and placeholder classes need only the reference sheet); `design/ui-spec.md` for the slice screens (`game-ux-ui`); `design/story.md` or an `n/a` row; slice strings in `design/script/` or marked placeholders.
- `docs/BUDGET.md` (usage caps, agent comfort), `docs/TASTE.md`, `docs/GLOSSARY.md`, `docs/DECISIONS.md`.

**Produces**
- `design/build-brief.md` (template `templates/build-brief.md`) — locked at a decision checkpoint: Locks row `| design/build-brief.md | vN | checkpoint: build brief | D-### | locked |`.
- The game in `game/` (or the repo's existing layout, mapped in STATUS `### Project map`), the asset registry (path named in the brief, e.g. `game/data/assets.json`), converted assets, generated manifests.
- `reviews/YYYY-MM-DD_slice-playtest.md`, `reviews/YYYY-MM-DD_weight.md`, a STATUS log entry per milestone.
- Gates and checkpoints: ⛔ `GATE-SLICE` — asked only here, once, at the end of the slice (Locks row `| game/ | build <fp8> | GATE-SLICE | D-### | locked |`; `game-testing` reads it and never asks again), ⛔ `GATE-WAVE` (parallel agents), ⛔ `GATE-SCOPE` (anything beyond the concept), ✅ checkpoints for pre-build questions, quality bar, invented numbers, tool installs and weight increases. Deploys belong to `game-release`.

If a required file or lock is missing, say which and offer the owning skill. For a small gap (one undecided rule, one missing screen) ask 1–3 questions with a recommended default and record the answers in `docs/DECISIONS.md`. If `design/build-brief.md` is still the untouched scaffold template (check: `python3 <skill-base>/../game-studio/scripts/stage_status.py --root . --file design/build-brief.md`), fill it in place; if it has user content, add a new version section. Shared core — link, do not restate: `../game-studio/references/gates.md`, `studio-rules.md`, `agents-and-budget.md`, `stage-map.md`, `evidence-and-reports.md` (all in `../game-studio/references/`).

## When to use

- Starting the build after the stack and the asset plan are locked; building the vertical slice; adding levels after `GATE-SLICE`.
- Converting approved concept art into game files: cut-outs, sprites, atlases, avatar and portrait crops, traced shapes for code-drawn art.
- Wiring the asset registry, manifests, the audio sprite; checking download weight.
- Replacing a kind of asset everywhere ("no AI video", "no placeholders in menus").
- Planning or running several building agents at once.

Use another skill instead for: choosing the engine or writing the architecture contract (`game-engine`); deciding which asset class ships as code, raster or video (`game-art-direction`, asset plan); making or paying for new images, video, 3D or sound (`game-asset-generation` via `game-characters`, `game-locations`, `game-items`, `game-audio`); screen layout and text budgets (`game-ux-ui`); wording (`game-writing`); balance, playtests, viewport baselines (`game-testing`); frame time and loading (`game-performance`); deploys (`game-release`).

## Inputs

Read in this order (long documents by heading ranges — reading a whole 25k-token concept section in one go failed in the source project): `docs/STATUS.md` (`## Now`, Locks, Stale, Sources frozen), the active decisions it names, `design/engine.md`, `design/asset-plan.md` (§1 classes, §3 surfaces, §5 slice set), `design/concept.md` (rules, pacing, cut list), `design/ui-spec.md`, `design/story.md` (slice beats), `design/audio-plan.md` and `audio/loops.json` if audio ships in this milestone, `design/characters/*.md` / `locations/*.md` / `items/*.md` for the slice assets (approved image tables, crop rules in `design/items/ui-slots.md`), `docs/TASTE.md`, `docs/GLOSSARY.md`, `docs/BUDGET.md`.

- Engine or asset plan not locked → stop; offer `game-engine` or `game-art-direction`. A throwaway gray-box of the core loop is allowed before that, labeled "not the build" (concept §12, `game-idea`).
- An asset class with no approved art → build it with a code-drawn placeholder and list it; never generate art from this skill.
- Existing code → treat it as a draft slice: run the smoke check first, map the layout, then continue.

## Outputs

| File | Template / tool | Step |
|---|---|---|
| `design/build-brief.md` | `templates/build-brief.md` | 1 |
| `design/pre-build-questions.md` (merged into DECISIONS when answered) | `templates/pre-build-questions.md` | 1 |
| Asset registry (e.g. `game/data/assets.json`) | `templates/assets.example.json`, `scripts/asset_manifest.py` | 3, 5 |
| Converted art (`art/build/…` intermediates, shipped files under the registry's `base`) | `scripts/asset_crop.py`, `scripts/trace_part.py` | 5 |
| Audio sprite and audio manifest | `scripts/asset_manifest.py audio` | 5 |
| Agent briefs | `templates/module-agent-brief.md`, `templates/asset-agent-brief.md` | 7 |
| `reviews/YYYY-MM-DD_slice-playtest.md` | `templates/slice-playtest.md` | 4 |
| STATUS log entry per milestone | `templates/milestone-check.md` | 8 |

## Procedure

### 0. Orient (every session)
1. Read STATUS `## Now`. If `Sources frozen: yes` or `pgrep -fl predeploy` prints anything, a release check is running: queue edits as patches, do not touch sources.
2. Before editing sources: with git, commit or confirm a clean tree; without git, `bash <skill-base>/../game-journal/scripts/snapshot_patch.sh --root . begin <YYYYMMDD-HHMM-slug> <files you will edit, create or delete>` and `... save <id>` after (owned by `game-journal`). Write the rollback recipe before the change.

### 1. Build brief and pre-build questions (free)
1. Fill `design/build-brief.md` from `templates/build-brief.md` (≤ ~300 lines; link to concept sections instead of copying): reading order, the **precedence rule**, core loop in five lines, slice scope, story beats of the slice (intro, win, loss), asset index with file-naming convention and the "reference only" list, registry path, quality bar, milestones each with a testable Definition of Done, the do-not-touch list, build order. Details: `references/build-brief-and-slice.md` §1–3; questions §5; numbers §6.
2. Precedence: keep the paragraph "When sources disagree" from `templates/build-brief.md` unchanged in the brief.
3. List every contradiction, orphan mechanic (no art, no map space, no UI control) and leftover from earlier concept versions in `design/pre-build-questions.md` (template) — each with 2–3 options and a recommendation.

✅ CHECKPOINT: pre-build questions, answered in one batch; each answer becomes a D-entry with the user's words.
✅ CHECKPOINT: quality bar — a named comparison plus a few feedback effects per screen for the genre's main actions, paired with frame-rate targets, a low-effects mode, reduced motion and, if the genre shakes the camera, a shake toggle (`references/build-brief-and-slice.md` §4).

✅ CHECKPOINT: the build brief → Locks row `| design/build-brief.md | v1 | checkpoint: build brief | D-### | locked |`.

### 2. Rules and numbers
1. Every tunable number lives in data files. Values from the concept are fixed; every value you invent is tagged `PLACEHOLDER: <why>` in one place. Tuning touches only placeholders unless the user approves otherwise.
2. Read tuning values (difficulty, costs, multipliers) through one resolver used by the simulation, the bots and the UI, plus a test that the UI shows what the engine uses.
3. Before coding a one-sentence rule from the user, list its edge cases (leaked enemies, last wave, bosses, unlock timing) and decide each; label them "decided by me — can be revisited".

✅ CHECKPOINT: economy-changing placeholders and edge-case decisions — listed in the report as "Decided by me" with the open forks; do not block the build on them.

### 3. Vertical slice (one level end to end)
Build the slice set from asset plan §5 and nothing else: title → intro or one cutscene → one full level → result screen → back. Placeholders are fine (code shapes, synthesized beeps, `PLACEHOLDER` strings) as long as they are listed. Genre slices: `references/genre-notes.md`.

Example (fictional), Fog Watch slice (a tower defense): night 1 on the harbor map, wisps and one elite, the lantern and the foghorn, Maren's flare, 8 waves with a new wave every 30 s (a night of about 4–5 minutes), the intro cutscene with Maren and Pip portraits, the dawn result card; mobile and desktop browsers.

Implement the architecture contract from `design/engine.md` from the first file. A seeded fixed-step simulation with bots is required only when the genre pack says balance matters (real-time, tower defense, roguelite, arcade, puzzle with fail states). Otherwise the contract is deterministic state plus a scripted smoke. With a simulation: rules separate from rendering and runnable headless; seeded RNG and fixed step (grep sim, data and art folders for `Math.random` / `Date.now` — zero hits). Always: `window.__game` with `ready`, `version`, `seed`, `goto(screenId, params)`, `state()`, `settings.set`, optional `step`, installed only when the URL has `?test=1` (one build for test and release); `data-game-ready="1"` and `data-game-version` on `<html>` in every build; sound muted when `navigator.webdriver` is true. Add the optional hooks the project's skills will read — the text hook for `game-writing`, `state().ui` for canvas UI, `state().audio`, the GPU and performance hooks — from the registry in `../game-engine/references/debug-contract.md` §1.1. Mark UI elements per the UI build contract in the brief (`data-ui-*`, from `design/ui-spec.md` §5). Pixel art: the runtime rule in `../game-engine/references/architecture-contract.md` §2.4. Reference implementation: `../game-engine/fixture/` (owned by `game-engine`). Fonts, file:// limits, storage and frame-loop rules: `references/build-brief-and-slice.md` §8 — if the game language is not covered by the font's Latin range (Cyrillic, Greek, CJK), pick a font that covers it and run game-writing's glyph check before the slice; slice contents and how the user plays it: §7.

Close the slice as a milestone (step 8), then:

⛔ GATE-SLICE: the playable slice (a local or preview link the user can open on their own device, build fingerprint) and three questions — what hooks, what bores, what confuses. Wait until the user has actually played it. This skill is the only one that asks this gate; `game-testing` reads the Locks row. Record the verdict verbatim in DECISIONS and `reviews/YYYY-MM-DD_slice-playtest.md` (`templates/slice-playtest.md`); Locks row `| game/ | build <fp8> | GATE-SLICE | D-### | locked |`. If the verdict changes the concept, hand it to the owning skill for a re-lock and list stale artifacts.

No balance passes, QA fan-outs or polish before this gate: two full QA rounds in the source project polished a prototype whose concept was then rewritten.

### 4. Production order after the slice
Extend level by level in the order of the brief's milestones. New mechanic, mode, screen or feature not in the concept:

⛔ GATE-SCOPE: the change, its cost (art, map, UI, code, tests, usage), what it replaces.

### 5. Convert approved art per asset class
Work class by class from asset plan §1. Always start from the original file in `approved/`, never from a derived cut-out (one hair bun was already cut in a derived file). Keep lossless masters; scripts write compressed copies. Full recipes: `references/asset-conversion.md`; tracing and code art: `references/tracing-and-code-art.md`.

| Class (asset plan) | Pipeline | Tool |
|---|---|---|
| Figures, cards, props on a flat light backdrop | cut-out (flood from the border through light, colorless pixels; enclosed holes by area), trim, size class | `asset_crop.py cutout` |
| Frames of one view (idle, walk, attack) | one shared crop and one feet anchor from the idle frame; manifest `{file, w, h, ax, ay}` | `asset_crop.py trim` |
| Round or square avatars in UI slots | per-image crop from the image's own opaque head bounds, margin ≥ 0.03 of the frame diameter; contact sheet | `asset_crop.py avatar`, `check`, `sheet` |
| Dialogue portraits | one face template (eye line, eye-to-chin, face width) from landmarks read on a grid; same transform for blink and talk frames | `trace_part.py grid` → `asset_crop.py portrait` |
| Icon families | cut-outs from `game-items` (`split.json`) → export at 2× the largest CSS size | `../game-items/scripts/icon_split.py` (owned by `game-items`) |
| Anything that animates, rotates, upgrades or is tiny (< ~32 px) | code-drawn from traced shapes: one part per mask, simplified point lists in rig units; drawing kit, worked example, review sheets, hash guard on field sizes | `trace_part.py zones`, `trace` |
| Living backgrounds | traced layered scene or code scene per `../game-locations/references/living-backgrounds.md`; one continuous scene clock | `game-locations` rules |
| Video | only where the asset plan says it earns its weight; MP4 + WebM with a still poster and fallback | `asset_manifest.py check --forbid-type video` when cut |
| Sprite-sheet animation, atlases | pack after trimming; padding and extrusion against bleeding | engine packer or TexturePacker / free-tex-packer |
| Audio | follow `../game-audio/templates/integration-checklist.md`; loop points from `audio/loops.json` | `asset_manifest.py audio` |
| 3D models | glTF/GLB, Draco or meshopt, KTX2 textures, budgets from `engine.md` | `references/3d-pipeline.md` |

Commands (Fog Watch paths, fictional):
```sh
S=<skill-base>/scripts
python3 $S/asset_crop.py --root . avatar 'art/characters/*/approved/portrait-v*.png' --cutout \
  --out game/public/assets/avatars --format webp --size 256 --report art/build/avatars.json --sheet art/review/avatars-sheet.png
python3 $S/asset_crop.py --root . check 'art/characters/*/approved/portrait-v*.png' --cutout --template 0.25,0.05,0.5,0.4
python3 $S/trace_part.py --root . grid art/characters/maren/approved/sheet-v3.png --box 820,410,160,160 --out art/build/trace/maren-hand-grid.png
```
Show every contact sheet and comparison the moment it exists (open the PNG with the Read tool so it renders inline). Approval of converted art is a checkpoint, not a gate; record the user's words.

Pixel art (the art bible says so): add `--pixel` to every `asset_crop.py` call — nearest-neighbor, whole-number scales, lossless PNG or WebP, palette kept; generated sprites also get `--palette design/palette.json`, which snaps them to the project palette with dithering off (`references/asset-conversion.md` §8).

✅ CHECKPOINT: before installing any package or tool (npm, pip, brew), first run `python3 <skill-base>/../game-studio/scripts/env_check.py --root .` (what is already there, read-only), then ask in plain words: "I'd install <name> (about <size>, used only while building / ships in the game) — ok?"; keep version and license in the DECISIONS entry. Tracing tools are dev-only: Potrace is GPL-2.0, fine because only the resulting curves ship; fit-curve (MIT) and simplify-js (BSD-2-Clause) are tiny; vtracer is MIT or Apache-2.0 (as of Dec 2026 — verify live).

If converted art cannot match the approved image (style, outline, glow), show a side-by-side probe of 2–3 post-processing variants on real frames and list each remaining difference before shipping.

### 6. Asset registry and weight
1. Every shipped image, sound, video, font and model gets a registry entry: stable id (`avatar.maren`, `backdrop.harbor-night1`, `sfx.lantern.place`), file, approved source, fallback (`code:<fn>`, `still:<id>`, `silence`, `none: <reason>`). Screens preload what they need with a timeout and fall back when a file is missing. Format and loader sketch: `references/registry-and-weight.md`.
2. Check: `python3 $S/asset_manifest.py --root . check --registry game/data/assets.json --code game/src --md reviews/YYYY-MM-DD_assets.md` (add `--manifest game/data/audio-manifest.json` once audio ships) — missing files, ids used but not registered, unused ids, media outside the registry, missing fallbacks, budgets. Zero errors before a milestone closes.
3. Weight: `python3 $S/asset_manifest.py --root . weight game/dist --save reviews/YYYY-MM-DD_weight.json --compare <previous weight json>`.

✅ CHECKPOINT: any weight increase from HD art, video or audio — before → after per type, which formats ship; shown again at `GATE-DEPLOY` by `game-release`. In the source project the build went 2.4 → 9.3 → 25.2 MB as concept art and video came back, roughly tripling first load on phones, and nobody compared until later.

4. Content-hashed names and the runtime manifest: `asset_manifest.py hash`; the SFX sprite with its marker click and the audio manifest: `asset_manifest.py audio`; the provenance map for releases: `asset_manifest.py provenance-map` (consumed by `../game-asset-generation/scripts/gen_log.py provenance --map`).

### 7. Replacing a kind of asset everywhere
When the user says "no AI video", "no placeholders", "no painted icons in the HUD": inventory every use first — registry entries, files, code references, and every screen that renders a shared scene — with `python3 <skill-base>/../game-locations/scripts/asset_usage.py game --pattern "<regex>" --files "<globs>" --md reviews/YYYY-MM-DD_replace-<kind>.md` (owned by `game-locations`). Show the list as in scope / out of scope; screens the user did not name need `GATE-SCOPE`. After the change: `asset_usage.py … --expect-zero`, `asset_manifest.py check --forbid-type <type>`, and one muted playthrough with zero network requests for that type (`game-testing`). In the source project cutscenes kept the replaced video backgrounds; the user found them after release, and a second pass removed the rest.

### 8. After every milestone (slice, each level, each asset wave)
1. Build into the static output folder; type-check with zero errors (if typed).
2. Headless simulation of the milestone's levels — only to prove every level runs and ends; balance work starts after `GATE-SLICE`. In the milestone where `createSim` first exists, create the adapter: copy `../game-testing/templates/sim-adapter.example.mjs` to `game/tools/sim-adapter.mjs`, wire it to the real simulation (map `game-testing`'s personas to the game's bots in `PERSONAS`; apply `difficulty` and `patch` to a copy of the data), and run `node <skill-base>/../game-testing/scripts/balance_sim.mjs check-adapter --root . --sim game/tools/sim-adapter.mjs` (owned by `game-testing`). From then on: `nice -n 15 node <skill-base>/../game-testing/scripts/balance_sim.mjs run --root . --sim game/tools/sim-adapter.mjs --levels 1 --quick`. Before the simulation exists, or for a game without one (step 3), the scripted smoke below is the milestone check.
3. Smoke in Chromium and in WebKit (a walk without a steps file is a smoke test: load, ready signal, one shot, console errors, failed requests; the walk appends `?test=1` itself and reads `design/viewports.json`): `nice -n 15 node <skill-base>/../game-testing/scripts/viewport_walk.mjs walk --root . --url http://localhost:<port>/ --browser webkit --out reviews/YYYY-MM-DD_smoke-webkit` (owned by `game-testing`).
4. Viewport walk across the matrix with the milestone's screens as steps (`goto` per screen, the text hook for a dialogue line): `… viewport_walk.mjs walk --root . --url … --steps game/tests/walk.json --matrix auto --out reviews/YYYY-MM-DD_viewport-walk`. One browser agent at a time, muted; flags sorted into expected / artifact / defect.
5. `asset_manifest.py check` and `weight`.
6. STATUS log entry from `templates/milestone-check.md`: trigger, changed, files, decisions, Checked (counts and evidence paths), Not checked, Rollback (git sha or `snapshot_patch.sh rollback <id>`), Waiting on the user. Then report (`../game-studio/references/evidence-and-reports.md`) and end with a clear "ready to deploy?" question that names the fingerprint — the deploy itself is `game-release`'s `GATE-DEPLOY`.

Call a bug fixed only after reproducing it, applying the fix and reproducing the absence with the same steps. A check that could not reach its target is a failure, not a pass.

### 9. Parallel build agents (only when it pays)
Prerequisites: the architecture contract with an ownership table, typed or documented interfaces, frozen core files, and for art agents a drawing kit, one worked example per asset type and a headless preview tool. Each agent owns its files exclusively; cross-module needs go into `notes/<module>.md`; one integrator closes every wave by running all tests and an automated playthrough. Briefs: `templates/module-agent-brief.md`, `templates/asset-agent-brief.md`; method: `references/parallel-build.md`.

⛔ GATE-WAVE: agent count (at most 4–5 concurrent, one with a browser), model and effort per agent, estimated share of the weekly usage limit (overall and scarcest model, padded ×1.5), machine-load plan, what the wave produces. Read usage before and after; write both into the BUDGET ledger.

Why: with a contract, a few module agents built a playable prologue and first chapter in two days, and a large art wave (one file per agent, at most 3 review rounds) ran without merge chaos; without a budget, a dozen top-model agents at maximum effort exhausted the usage limit in about an hour.

## Rules that prevent expensive mistakes

1. **Slice before everything.** One level end to end, played by the user, before balance, QA fan-outs or polish. A coded 2D slice took under a day in the source project; two QA rounds on an unplayed prototype were wasted.
2. **The brief carries a precedence rule and a testable Definition of Done.** A long concept mixes history and decisions; without "which document wins" and checkable criteria, agents ask or guess.
3. **Surface contradictions before coding.** Orphan mechanics get built or silently dropped otherwise; a few such questions were settled in one round in the source project.
4. **Separate approved numbers from invented ones.** `PLACEHOLDER: <why>` on every invented value (the source prototype had hundreds); tuning never overwrites agreed values.
5. **One resolver per tuning value.** A difficulty card showed ×1.1, a number no battle used, and bots tuned against the wrong multiplier because lookups were duplicated.
6. **Never round slow motion to whole pixels (pixel art: snap to whole logical pixels instead — ../game-engine/references/architecture-contract.md §2.4); idle motion never stops.** At 1 px per 0.5–1.5 s rounding made layers stand-jump-stand ("jerky"); input adds to idle motion, it does not replace it. Check a 10–20 s clip, not a still.
7. **Per-image crops, from the original approved file.** One crop template for all characters clipped 8 of 14 round avatars (hair, buns, antennas); `asset_crop.py avatar` computes each crop from the image's own head bounds with a 0.03-diameter margin.
8. **One shared crop and feet anchor per view.** Per-frame crops made a character jitter on every frame switch.
9. **Cut-outs by flood from the border, not by color key.** A color key removes white shoes and eyes; deterministic local cut-outs cost nothing (every enemy figure with zero paid calls).
10. **Code for what animates, rotates, upgrades or is tiny; painted art for large static views.** An "everything in code" rule gave portraits weaker than the concepts and was reversed two days later; tiny paintings in HUD plates do not read. Prototype one disputed asset both ways and let the user choose.
11. **Trace, don't eyeball; one part per mask.** Traced outlines matched the concept on the first try; a mask over all exposed skin yields one merged useless outline.
12. **Every raster through the registry, with a fallback and a weight line.** With stable ids an HD swap was a file drop plus a converter rerun; without size classes first load tripled.
13. **Replace a kind of asset everywhere, or ask.** Inventory every use and assert zero remaining after the change.
14. **Logos and text are composited, never generated.** Image models distort marks and letters; overlay the real file in code.
15. **Parallel agents only under a contract and a budget.** Exclusive files, an integrator, verify every agent's claims yourself (one lead review of a helper found several issues).

Gates, the spend protocol, showing results, the taste ledger and machine etiquette: `../game-studio/references/studio-rules.md`.

## Failure modes → do this instead

| Symptom | Do this instead |
|---|---|
| Hundreds of planned images become obsolete | Engine and asset method locked first, slice set only, then the full list |
| Avatars clip hair, buns or antennas | `asset_crop.py avatar` per image from the approved original; `check` to prove the old template's failures |
| Character jitters when frames switch | `asset_crop.py trim` with one shared crop and feet anchor per view |
| White shoes or eyes vanish on cut-out | Border flood (`cutout`), tune `--light-min` / `--hole-area`, never a color key |
| Light bevels of icons punched out | `--hole-area 10000` (icons with big inner gaps) |
| Dialogue portraits jump in size between speakers | One face template (`portrait`) from landmarks read on `trace_part.py grid` |
| Code art drifts from the concept after rounds of fixes | Trace parts (`trace_part.py`), map with two anchors, review sheets side by side |
| Mirrored character shows a reversed emblem | Draw asymmetric marks in code after mirroring; never mirror asymmetric designs |
| Title screen "jerky"; idle sway stops after a mouse move | Fractional coordinates (not in pixel art); input adds to idle; merge strips that move together |
| Overlays slide off the art at screen edges | Draw overlays through the scene camera, anchored in image coordinates |
| Fallback font on another machine; squeezed text invisible in Safari | Ship font files, wait for them with a cap, scale the context instead of `fillText` `maxWidth` |
| Works by double-click, breaks on phones | Decide file:// vs hosted early; host statically for phone tests |
| Crash on boot in private browsing | Guarded storage with a versioned key, `.bak` on parse failure, session-only mode |
| First load triples after HD art | Size classes, WebP/WebM, `weight --compare`, checkpoint before shipping |
| Replaced video still plays in cutscenes | Inventory every reader, `--expect-zero`, zero requests in a playthrough |
| Parallel agents overwrite each other | Contract, exclusive ownership, integrator, frozen core |
| A fan-out burns the usage limit | `GATE-WAVE` with a padded estimate; high (not max) effort; usage read after each wave |
| "Fixed" bug comes back | Reproduce before and after with the same steps; attach evidence |

## Definition of done

Per milestone (the brief lists one per milestone; this is the floor):
- [ ] The milestone's levels are playable start to finish; once the simulation exists, `check-adapter` passed and the headless simulation ends for every level and seed tried (before that, or without a simulation, the scripted smoke passed).
- [ ] Zero console errors and zero failed requests in Chromium and WebKit; ready signal set; `__game.goto` reaches every screen of the milestone; sound muted under automation.
- [ ] Viewport walk run across the matrix; flags sorted into expected / artifact / defect.
- [ ] `asset_manifest.py check` has zero errors; weight before → after recorded; any increase passed its checkpoint.
- [ ] Every invented number is tagged `PLACEHOLDER`; the "where to tune" table in the brief is current.
- [ ] STATUS entry with Checked / Not checked / Rollback; source fingerprint or commit recorded.

For the slice, also:
- [ ] Build brief locked; pre-build questions and quality bar answered with the user's words.
- [ ] The user played the slice; verdict recorded verbatim; Locks row `| game/ | build <fp8> | GATE-SLICE | D-### | locked |`.

For converted art:
- [ ] Every shipped raster came from an `approved/` original, went through a script (no hand edits), has a registry id and a fallback.
- [ ] Avatar and slot contact sheets shown at phone and laptop size; zero clipped crops; portraits share one template.
- [ ] Code-drawn assets reviewed on sheets next to the concept at field size on light and dark ground; field-size hashes accepted.
- [ ] No asset type the user removed is left anywhere (`--expect-zero`, `--forbid-type`).

## Handoff

- `docs/STATUS.md`: a log entry per milestone; Locks rows `| design/build-brief.md | vN | checkpoint: build brief | D-### | locked |` and `| game/ | build <fp8> | GATE-SLICE | D-### | locked |`; Stale entries when a re-lock hits build artifacts; waiting-on-the-user items (placeholders, edge-case forks, weight checkpoints).
- `docs/DECISIONS.md`: pre-build answers, quality bar, slice verdict, scope changes, weight approvals, tool installs — with the user's words.
- `docs/TASTE.md`: every rejection of converted or code-drawn art as a rule ("Rejected crooked HUD art — «…» → Rule: concept art in card slots, per-image crops").
- `docs/GLOSSARY.md`: registry id prefixes and any player-facing term the build introduced (owner of wording: `game-writing`).
- Next: `game-testing` (smoke, first human play, then balance and walks after `GATE-SLICE`), `game-writing` (text hook live; line capture), `game-performance` (measure against the budget), `game-audio` (integration through `asset_manifest.py audio`), `game-release` (provenance map, `GATE-DEPLOY`).

## References

- `references/build-brief-and-slice.md` — writing the brief, precedence, milestones and Definitions of Done, pre-build questions, placeholders and edge cases, quality bar and juice, the slice and `GATE-SLICE`, fonts, file://, storage, frame loop. Open in steps 1–3.
- `references/asset-conversion.md` — cut-outs, shared-anchor sprites, atlases, mirroring and recolor, avatar crops, portrait template and blink/talk frames, icons, size classes and formats, video, logos. Open in step 5.
- `references/tracing-and-code-art.md` — part tracing, scene tracing, tool licenses, drawing kit and worked examples, review sheets and hash guards, readability tiers, motion and overlay rules, canvas blur. Open in step 5 for code-drawn classes.
- `references/registry-and-weight.md` — registry format, loader with timeout and fallback, `asset_manifest.py` subcommands, budgets, hashing, the audio sprite marker, replacing a kind of asset. Open in steps 6–7.
- `references/parallel-build.md` — contract prerequisites, ownership, briefs and report schema, integrator, bounded bake-offs, usage numbers. Open in step 9.
- `references/3d-pipeline.md` — general practice for 3D web games: image-to-3D inputs, glTF/GLB, compression, texture budgets, rigging and animation sources. Open when the asset plan has 3D classes.
- `references/genre-notes.md` — slice scope and conversion differences for platformer, puzzle, runner, idle, narrative, arcade, pixel art and 3D.
- `templates/` — `build-brief.md`, `pre-build-questions.md`, `slice-playtest.md`, `milestone-check.md`, `module-agent-brief.md`, `asset-agent-brief.md`, `assets.example.json`, `landmarks.example.json`, `sfx-pack.example.json`.
- `scripts/asset_crop.py` — `cutout`, `trim`, `avatar`, `check`, `portrait`, `sheet`; `--help`.
- `scripts/trace_part.py` — `grid`, `zones`, `trace`; `--help`.
- `scripts/asset_manifest.py` — `check`, `weight`, `hash`, `audio`, `provenance-map`; `--help`.
