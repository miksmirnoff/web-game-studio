# Build brief, pre-build questions and the vertical slice

Open in steps 1–3 of the skill. Paths are relative to the skill's base directory; project paths are relative to the game project root.

## 1. Why a separate brief

The concept is long and mixes history, rationale and decisions; a building agent needs a short document that says what to read, which source wins on conflict and how to tell it is done. In the source project a brief separate from the concept let the build start without a round of questions, and the agent's own 2D chapter was playable in under 24 hours (first level after about 14 hours) — after about two days had been lost handing a full concept package to an AI game builder that kept producing 3D.

Keep it under ~300 lines. Link to sections (`design/concept.md#economy`) instead of copying them: a copy drifts the moment the concept changes.

## 2. What goes into the brief (template `templates/build-brief.md`)

| Section | Content | Common mistake |
|---|---|---|
| Reading order | STATUS Now → active decisions → this brief → engine.md → asset-plan.md → ui-spec.md → concept sections by link | "Read everything" — agents then read the whole concept and run out of context |
| Precedence | The rule below, verbatim | No rule: two documents disagree and the agent picks the older one |
| Core loop and slice scope | 5 lines on the loop; the exact slice content; what is placeholder | Slice that grows into "chapter 1" |
| Story beats in the build | Intro, win, loss, ending for the milestone, with script ids | Win screen without the beat the story needs |
| Asset index | Table id → approved file → class → method → size class → registry id; the "reference only" list | Concept images embedded where the asset plan says "reference" |
| Naming | Files `kebab-case`, ids `class.owner.variant` (`avatar.maren`, `figure.wisp-elite`, `backdrop.harbor-night1`, `sfx.lantern.place`, `music.night`), art states `<id>-stand`, `-action`, `-item`, `-avatar` | Renaming ids later: storage keys and analytics break |
| Quality bar | Named comparison + juice per screen + limits (§4) | "Make it polished" |
| Milestones | Each with a Definition of Done that a script or a person can check (§3) | "Level 2 done" |
| Do not touch | Files and folders owned by others, frozen core files, the user's own text, save and storage keys, deploy settings | An agent "tidies" the user's lines or renames save keys |
| Where to tune | File → what it holds → first knobs | The user cannot change a number without asking |
| Build order | Slice → GATE-SLICE → levels in order → content waves → polish | Art waves before the slice |

### Precedence rule (copy verbatim)

> When sources disagree: the newest active decision in `docs/DECISIONS.md` wins; then this brief; then the locked design documents in this order — `design/engine.md`, `design/asset-plan.md`, `design/ui-spec.md`, `design/concept.md`, `design/story.md`; then notes and older versions. An approved image beats art-bible text; `design/script/` beats strings in code; the live build beats a note about it. Say which source you followed whenever two disagreed.

## 3. Milestones with a testable Definition of Done

Each milestone lists checks a script or the user can run. Example (fictional), Fog Watch:

| Milestone | Definition of done |
|---|---|
| M1 Slice | Title → intro cutscene → night 1 (8 waves, a new wave every 30 s, about 4–5 minutes) → dawn card → title; headless sim of night 1 ends for 3 seeds × 2 bots; 0 console errors in Chromium and WebKit; `__game.goto` reaches all 5 slice screens; avatars of Maren and Pip from `asset_crop.py avatar` with 0 clipped; `asset_manifest.py check` 0 errors; user played it (GATE-SLICE) |
| M2 Nights 2–3 | Both nights playable; unlocks as in the counter table; save after each night survives a reload and private browsing (session-only notice); balance report exists (from `game-testing`), placeholders listed |
| M3 Nights 4–6 + ending | All 6 nights; ending cutscene; weight report before → after; every shipped raster has a fallback |
| M4 Polish | Juice list implemented; reduced motion, the shake toggle (if shake is used) and low-effects mode work; 60 fps desktop and smooth mid-range phone under worst load (measured by `game-performance`) |

Write criteria with numbers and tools: "0 console errors", "all 6 nights end in the headless sim", "no `Math.random` in `game/src/sim`". Never "works well".

## 4. Quality bar and juice

Ask for a named comparison ("which game should this feel like?") and turn it into a few feedback effects per screen (3–6 is a good range for an action screen, fewer for calm genres), each paired with a limit. Effects answer the player's main actions in this genre: a placed piece, a jump and landing, a card played, a choice made, a match cleared.

- Menus: buttons with a small press response; designed transitions (not hard cuts); counting numbers.
- Play: the main action lands with a visible and audible response; hits and pickups flash or pop; important arrivals get an entrance. Example (fictional, tower defense): towers land with a little impact and dust, shot trails, hit flash, squash on spawns, a boss entrance with a title card and a music change. A narrative game may need only a text reveal and a choice confirmation.
- Results: reward reveal; stars or ranks counting up.
- Limits: frame-rate targets on the named devices; a low-effects mode; reduced motion (one attribute on `<html>` read by CSS and the renderer: transitions become fades; shake, parallax and most particles off); camera shake, if the genre uses it, moderate and toggleable.

"Make it polished" is not actionable; a list is, and the limits stop juice from killing the frame rate on phones. The source project's bar ("a polished commercial mobile game, not a prototype") drove many later audits; pair any bar with device and fps limits.

## 5. Pre-build questions (template `templates/pre-build-questions.md`)

Before coding, list:
- **Contradictions** — the concept says X in one place and Y in another; old versions still referenced.
- **Orphan mechanics** — a mechanic with no art, no map space, no UI control or nothing to act on.
- **Silent spots** — a rule the slice needs that no document states (what happens to a leaked enemy, can towers be sold, what does pause do).

Each item: where (section link), the conflict, options A/B/C, one recommendation with its reason. Ask in one batch (AskUserQuestion when available). Answers become D-entries with the user's words. In the source project four such questions (decorative-only map features, enemy turrets without art or map space, a character ability with nothing to act on, build order) were settled in one round.

## 6. Numbers: placeholders, resolvers, edge cases

- Data files hold every tunable number (units, towers, waves, levels, economy, timings). Concept values are fixed. Invented values carry `// PLACEHOLDER: <why>` (or a `"placeholder": "<why>"` field in JSON). When the user approves one, replace the tag with `approved D-0xx`.
- Give the user a "where to tune" table in the brief and debug console commands with the game opened at `?test=1` (`__game.goto('night', {level: 3})`, `__game.step(30000)`).
- One resolver per tuning concept (`difficultyFor(mode, level)`, `priceOf(tower, tier)`), used by the simulation, the bots and the UI; a test asserts the UI value equals the engine value for every level. Show ranges in the UI when values vary ("Creature health ×1.2–2.1").
- Edge cases of a one-sentence rule: list every situation it touches (leaked or summoned units, bosses, the last wave, early-call bonuses, unlock timing), decide each, record as "decided by me — can be revisited", raise economy-changing forks as open questions. A wave that never ended because a leaked enemy was never counted as gone is the classic result of skipping this.

## 7. The vertical slice

Contents: the smallest playable loop with every kind of screen once — title, intro or one cutscene, one full level, win and loss results, back to title; settings with sound toggles; the debug contract. Use only the asset plan's slice set; everything else is a listed placeholder.

Placeholders that are fine in a slice: code-drawn shapes in the palette, synthesized sounds, strings marked `PLACEHOLDER`, one background reused. Not fine: placeholder rules (the slice must play by the real rules), missing loss path, no way back to the title.

How the user plays it: a local server URL on the same Wi-Fi for a phone (serve on all interfaces, e.g. `npx --no-install vite --host` or `python3 -m http.server 8000 --bind 0.0.0.0`; the address is the computer's local IP — macOS `ipconfig getifaddr en0`, Windows `ipconfig`; allow the firewall prompt; phone and computer on the same network), or a preview deploy through `game-release` (preview only; the public deploy waits for its own gate). Give the link, the controls in one line, what is placeholder, and the three questions:
1. What hooked you?
2. What bored you?
3. What confused you?

Record the answers verbatim (`templates/slice-playtest.md`), turn rejections into TASTE rules, and route concept-level changes to the owning skill for a re-lock (the stale list in STATUS grows accordingly).

Watch for: the user saying "fine" without having played (ask once whether they played it on their device); feedback about missing content that is out of scope (record in the cut list, do not build it now).

## 8. Platform rules the slice must get right from day one

- **Fonts.** Ship licensed font files (OFL or similar) as static files declared in `index.html` (bundlers rewrite `url()` inside CSS — `@font-face` in the stylesheet broke one build); hold the loading screen until `document.fonts.load` resolves for each face, capped at about 4 s hosted (about 2 s from file://); never show text in a stand-in face. In WebKit, `fillText` with a `maxWidth` that must squeeze drew nothing — scale the context (`ctx.scale(maxW / width, 1)`) around a plain `fillText`. Verify with `document.fonts.check` in Chromium and WebKit on a machine without the fonts installed. Keep a license NOTICE. Game language not covered by the font's Latin range (Cyrillic, Greek, CJK): pick a font that covers it and run game-writing's glyph check before the slice. Pixel art: a bitmap or pixel font drawn at whole multiples of its size.
- **file:// or hosted.** Decide at the start. From file://, `fetch` of local files fails, font URLs are blocked, `getImageData` / `toDataURL` throw on a canvas with drawn images, WebGL will not take local images, and phones cannot open local files. Default: a static build served by a tiny local server, because phone tests need hosting anyway.
- **Storage.** Wrap storage in try/catch with versioned keys (`<game>.save.v1`, `<game>.settings.v1`); on parse failure back up the raw text to a `.bak` key and start fresh; without storage play session-only and say so on the title screen. Never rename these keys later (a renamed key wipes progress).
- **Frame loop.** For games with a simulation (`design/engine.md` §6.5): fixed-step simulation with an accumulator; clamp large deltas (e.g. 250 ms) so a hidden tab does not fast-forward a battle (general practice). Default step 1/30 s with interpolated rendering for a tower defense; 60 Hz for fast action.
- **Projects stay self-contained.** Dependencies inside the project; no `node_modules` symlinked into temporary folders (one died with a session cleanup); check exit codes explicitly (in zsh `${PIPESTATUS[0]}` is empty — use `pipestatus` or `set -o pipefail`).
