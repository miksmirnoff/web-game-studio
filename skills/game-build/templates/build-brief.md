# Build brief — <Game title>

> Version: v<N> · Status: draft | locked (D-<nnn>) · Updated: <YYYY-MM-DD>
> For every agent that builds this game. Under ~300 lines; link to design documents instead of copying them.
> Written in the user's language; ids, file names and code terms in English.
> Example lines marked "e.g." are fictional (Fog Watch) — replace them; never keep example content.

## 1. Reading order

1. `docs/STATUS.md` — `## Now`, Locks, Stale, Sources frozen
2. The active decisions named there (`docs/DECISIONS.md`)
3. This brief
4. `design/engine.md` — stack, architecture contract, debug API, performance budget
5. `design/asset-plan.md` — method per asset class, surfaces, slice set
6. `design/ui-spec.md` — screens, viewport matrix, text budgets
7. Concept and story sections by link only: <design/concept.md#core-loop>, <design/story.md#chapter-1>
8. `docs/TASTE.md`, `docs/GLOSSARY.md` before any art, text or UI change

## 2. Precedence

When sources disagree: the newest active decision in `docs/DECISIONS.md` wins; then this brief; then the locked design documents in this order — `design/engine.md`, `design/asset-plan.md`, `design/ui-spec.md`, `design/concept.md`, `design/story.md`; then notes and older versions. An approved image beats art-bible text; `design/script/` beats strings in code; the live build beats a note about it. Say which source you followed whenever two disagreed.

## 3. Core loop (5 lines)

<e.g. Place lanterns and foghorns on lamp-post pads; fog creatures walk the harbor paths toward the harbor lamps; a new wave every 30 s, 8 waves per night; spend oil on towers and upgrades; keep one harbor lamp burning until dawn.>

## 4. Milestones and Definition of Done

| # | Milestone | Content | Definition of done (checkable) | State |
|---|---|---|---|---|
| M1 | Vertical slice | <title → intro → level 1 → result → title> | <0 console errors in Chromium and WebKit; headless sim of level 1 ends for 3 seeds × 2 bots (games without a simulation: the scripted smoke passes); `__game.goto` reaches every slice screen with `?test=1`; UI elements carry `data-ui-*`; `asset_manifest.py check` 0 errors; avatars 0 clipped; the user played it (GATE-SLICE)> | open |
| M2 | <levels 2–3> | <…> | <…> | open |
| M3 | <all levels + ending> | <…> | <weight before → after reported; every raster has a fallback> | open |
| M4 | <polish> | <juice list, settings> | <reduced motion, low-effects mode (and the shake toggle, if shake is used) work; fps targets met on the named devices (game-performance)> | open |

States: open / in progress / done (with STATUS entry date).

## 5. Slice scope

- In: <screens, level, enemies, towers, cutscene, result>
- Placeholders (listed, replaced later): <code shapes for X, synthesized sounds, PLACEHOLDER strings>
- Out (not before GATE-SLICE): balance passes, QA fan-outs, polish, extra levels

## 6. Story beats in this build

| Beat | Screen | Script ids | Art |
|---|---|---|---|
| <Intro> | <cutscene.intro> | <intro.001–intro.012> | <portraits maren, pip; bg.lighthouse> |
| <Win> | <result.win> | <…> | <…> |
| <Loss> | <result.loss> | <…> | <…> |

## 7. Asset index

Registry: `<game/data/assets.json>` (base `<game/public>`). Converters: `asset_crop.py`, `trace_part.py`; checks: `asset_manifest.py check`.

| Registry id | Approved source | Class | Method (asset plan) | Size class | Fallback |
|---|---|---|---|---|---|
| <avatar.maren> | <art/characters/maren/approved/portrait-v2.png> | <avatar> | <raster, per-image crop> | <256 px> | <code:drawAvatar> |
| <tower.lantern> | <art/items/lantern/approved/sheet-v3.png> (reference only) | <tower> | <code-drawn, traced parts> | <field 36–110 px> | <it is code> |

**Reference only (never embedded):** <turnaround sheets, map concepts used for tracing, …>

Naming: files `kebab-case`; ids `class.owner.variant` (e.g. `avatar.maren`, `backdrop.harbor-night1`, `sfx.lantern.place`); art states `<id>-stand`, `-action`, `-item`, `-avatar`. Ids, save keys and storage keys are never renamed once used.

### UI elements

**UI build contract.** Every DOM control and text element in the spec carries `data-ui-id="<spec id>"`, `data-ui-role="<role>"` (button, heading, label, status, selected, decor), `data-ui-rank="primary|secondary|service|destructive"` on buttons, and `data-ui-case="exempt"` where the letter-case switch must not apply. Canvas-drawn UI reports the same fields through `window.__game.state().ui` (debug contract: the `game-engine` skill's `references/debug-contract.md`). `game-ux-ui`'s `ui_probe.mjs` reads both.

Each screen's elements, roles and ranks: `design/ui-spec.md` §5.

## 8. Quality bar

Comparison: <"feels like …, not a prototype">

| Screen | Juice (3–6 effects) |
|---|---|
| Menus | <button press bounce; designed transitions; counting numbers> |
| Play | <the genre's main actions, e.g. towers land with a small dust puff; shot trails; hit flash> |
| Results | <reward reveal; counters count up> |

Limits: <60 fps desktop; smooth on a mid-range phone>; low-effects mode; reduced motion; camera shake (if used) moderate and toggleable. Decision: <D-…>

## 9. Numbers

- Data files: <game/src/data/*.ts or *.json>; resolvers: <difficultyFor(mode, level), priceOf(tower, tier)>
- Invented values carry `PLACEHOLDER: <why>`; balancing touches only placeholders unless the user approves.

| File | Holds | First knobs to try |
|---|---|---|
| <game/src/data/waves.ts> | <wave composition per level> | <count per wave, spawn gap> |

## 10. Do not touch

- <Frozen core files during waves: game/src/core/*>
- <The user's own lines in design/script/ — change only through game-writing>
- <Save and storage keys: <game>.save.v1, <game>.settings.v1>
- <Deploy settings and the live site — game-release only>
- <Files owned by another session or agent (STATUS › Sessions and file ownership)>

## 11. Build order

1. <M1 slice → GATE-SLICE>
2. <M2 …>
3. <content waves per asset class (GATE-WAVE if > 3 agents)>
4. <polish after the user's slice verdict>

## 12. Checks after every milestone

Build · type check · headless sim ends · smoke (0 console errors, 0 failed requests, ready signal) · viewport walk across the matrix · `asset_manifest.py check` and `weight` · STATUS entry with Checked / Not checked / Rollback · "ready to deploy?" with the fingerprint (deploy only through `game-release`).

## 13. Change log of this brief

- v1 <YYYY-MM-DD> — <first version, D-…>
