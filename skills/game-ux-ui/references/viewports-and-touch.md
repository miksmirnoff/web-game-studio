# Viewport matrix, layout units, phone HUD, touch and input

Open this at step 2 (targets), step 3 (units and layers), step 8 (HUD, controls, touch) and in audit pass 1.

## 1. The viewport matrix

The Core Lock (`game-idea`, `design/concept.md` §3.3 Devices and input) names device classes (phone, tablet, laptop/desktop), orientation, input, the smallest supported class and the orientation rule — no CSS sizes. This skill turns that into the project's one testable matrix: `design/ui-spec.md` §1 and `design/viewports.json` (scaffolded from `templates/viewports.json`; filled in place). The walk (`game-testing`) and the probe read that file directly.

Reference set — the ids match the default matrix of `game-testing`'s walk, so reports from both tools name windows the same way (drop rows the concept does not target; never drop the smallest supported window):

| Id | Window (CSS px) | DPR | Input | Why it is in the matrix |
|---|---|---|---|---|
| phone-s | 667×375 | 2 | touch | Smallest common landscape phone; layouts that fit 844×390 broke here |
| phone-l | 844×390 | 3 | touch | Modern phone |
| tablet | 1024×768 | 2 | touch | 4:3 — narrow for its height; also broke layouts that fit larger windows |
| laptop | about 1300×750 | 2 | mouse | Short laptop window; replace with the user's own window |
| desktop | 1440×900 | 2 | mouse | Reference desktop |
| full-hd | 1920×1080 | 1 | mouse | Large |
| phone-p | 390×844 | 3 | touch | Portrait phone — add it when the concept's orientation rule is portrait or both; landscape-only games leave it out |

Add 640×360 (common Android) and 568×320 only if analytics or the user say such phones matter; list anything below the matrix under "Not checked".

**Measure the user's own window.** Ask for a screenshot of the browser with the game open; CSS size = screenshot pixels ÷ DPR (a 2630×1526 screenshot on a DPR-2 screen is about 1315×763). The user plays and judges there; that window sat below the reference size in layout units and showed problems no reference window showed.

Why a matrix and not "phone and desktop": rows that fitted at 844×390 and 1440×900 overflowed at 667×375 and 1024×768 — a difficulty button started 46 px left of the screen, a Map button showed 29 of its 44 px with its label cut to two letters, the battle top strip was 47–211 px wider than the space. Scale units follow height while space follows width, so a window that is narrow for its height has fewer width units.

## 2. One layout unit with floors

General shape (adapt numbers to the art):
- One unit `--u` derived from the canvas height: 1 px at 900 px height, about 1.2 at 1080, about 0.72 at a 390 px phone. Below the reference height it shrinks more slowly than the screen. Landscape: treat the width as at least 1000 units. Portrait-first games derive the unit from the canvas width the same way (the short side), so a narrow phone never runs out of width.
- Every size is `calc(var(--u) * N)`; only hairlines use raw px.
- Absolute floors: `--tap: max(44px, calc(var(--u) * 56))` for anything pressable under touch; font tokens with px floors. Design floors (ui-spec, `ui_report.py`): 13 px mouse, 11 px touch. Hard floors (the walk's flags): 11.5 px mouse, 10 px touch. A font between the two is a finding, not a gate failure.
- Because the unit is non-linear, any shared change can break a window you did not touch (§5).
- Pixel art: one logical resolution (e.g. 320×180 or 640×360), integer scaling only (letterbox the remainder), `image-rendering: pixelated` on the canvas, `ctx.imageSmoothingEnabled = false`, bitmap or pixel fonts at whole multiples, UI sizes in whole logical pixels; fractional device pixel ratios (1.25, 1.5) round the scale down. Then the floors above are measured in logical px × the integer scale at each window.

## 3. Rows that can run out of width

Window media queries cannot tell 1024×768 from 1300×750 in the ways that matter. Make each row that can overflow (HUD strips, docks, button bars) a container:

```css
.hud-top { container-type: inline-size; font-size: calc(var(--u) * 10); }
@container (max-width: 62em) { .hud-top .label { display: none; } }     /* compact */
@container (max-width: 48em) { .hud-top .brand { display: none; } }     /* tight */
```

Put gaps on child margins. Use height media queries for short windows. Container queries: Safari 16, Chrome 105, Firefox 110 and later (as of Dec 2026 — verify on caniuse.com if you target older browsers).

For a HUD strip, add progressive fit steps measured at runtime: full → compact → tight → mini → hide branding. Compress secondary items (labels under icons, brand plate) before main ones, and write the hide order in the spec §11.

**Worst-case content.** The widest HUD appears late: maximum hearts after all upgrades, the longest names, every boss. Seed it through `__game.goto(screen, params)` (`--params` of `scripts/ui_probe.mjs`) or the walk's steps. Never put variable-length text in the same flex row as action buttons — a cause line shared a row with result buttons and a retry button landed on top of it; put such text on its own line above the buttons with `text-wrap: balance`.

**Acceptance:** in every matrix window, nothing starts left of 8 px, leaves the window, or lies under another element. Fix overflow before any polish.

## 4. Mobile browser specifics (general practice, not from the source project)

- Height: use `100dvh` (fallback `100vh`); mobile browser bars change the visible height.
- Notches: keep HUD strips inside `env(safe-area-inset-left/right/top/bottom)` with `viewport-fit=cover` in the viewport meta tag.
- Fullscreen: the Fullscreen API is not available for arbitrary elements on iPhone Safari (as of Dec 2026 — verify on MDN); never make fullscreen a requirement. Screen orientation lock works only in fullscreen on some Android browsers; plan the portrait card (§6) instead.
- Text inputs at 16 px or larger so iOS does not zoom on focus.
- Localization-ready layout: leave 30–40 % width slack in buttons for translations; never bake text into images.

## 5. Re-capture everything after a shared change

Adding or lengthening a HUD element or editing a shared container can break windows you did not touch. In the source project a column offset added for a corner plate pushed a wardrobe row below the fold on the laptop; a labeled counter widened the top strip by 53 px and slid 20 px under the hero's hearts at 844×390; a countdown hid under a hint plate. After any shared layout change: re-run the probe or walk in all matrix windows with worst-case content, check overlaps with hints and modal cards, and compare element boxes with the previous run.

## 6. Phone HUD — thumbs, strips, a free playfield

For a landscape phone game:
- Reserve edge strips for the HUD; fit the playfield into the rest with a fixed camera and the whole map on screen. Nothing permanent sits on the field.
- Read-only information in the top and bottom strips; actions in side columns near the thumbs: the main ability bottom-left, next wave bottom-right, rare actions in the top corners.
- Fixed build pads instead of free placement; cells sized for fingers. Reference from a tower-defense map: a 13×6 grid gave cells of about 52 CSS px at 844×390 and 39 px at 667×375; every unit had to read at about 36 px.
- Tooltips on long press; disabled buttons explain why on tap; no animated blurs over the map; boss bars slim and translucent under the top strip.
- Single-orientation games: in the other orientation, pause the game and show "turn your device", blocking taps. (A portrait card that neither paused nor blocked taps let 64 s of simulation run behind it.)
- Update the DOM HUD on simulation events, not every frame.
- Keep popups and particles clear of the HUD; merge floating combat text in dense waves (performance and readability: `game-performance`).
- Portrait phone games (runner, puzzle, idle): read-only HUD in the top strip, actions and swipe zones in the bottom third under the thumbs, nothing permanent in the middle of the field.

Genre differences: `references/genre-notes.md`.

## 7. Touch targets and outbound links

- Targets ≥ 44×44 CSS px under touch, ≥ 24×24 under a mouse; gaps ≥ 8 px under touch, ≥ 4 px under a mouse. Extend hit areas with padding or a pseudo-element instead of growing the visual. (44 px matches WCAG 2.2 SC 2.5.5, AAA, and Apple's HIG; 24 px is SC 2.5.8, AA; Material uses 48 dp — see `accessibility.md`.) The source project first accepted about 31 px HUD targets on a phone; the later spec and gate required 44 px, and 44 px is the default here.
- Browsers give a pointer each control's box plus about 1 px, so an 8 px layout gap reads as 7 px by hit-testing — measure boxes, not hits, or add the bias back.
- **Small brand plates near primary buttons are not links.** A corner plate sat 6–7 px under Start and 16–18 px under Go on a phone; a mis-tap would leave the game mid-battle, and a fake visit also pollutes the creator's link metrics. Under coarse pointers make links inert within 20 px of any primary control (never closer than 12 px if a link must work under a finger); use `@media (hover: hover) and (pointer: fine)` for link behavior; on cutscreens let a tap on the plate pass through to the scene. Links open in a new tab (`target="_blank" rel="noopener"`), the game stays on its screen and pauses when the tab is hidden. Placements and tracked URLs: `game-goal-metrics`.
- Test taps on a real phone before release; Playwright's phone emulation (`hasTouch`, `isMobile`) answers `pointer` and `hover` media queries like a touch device, which is enough for layout but not for finger accuracy.

## 8. The controls table

Before building, list every player action in `design/ui-spec.md` §12: action → mouse + keyboard → touch → gamepad (if decided) → cancel gesture → context overrides. Derive the actions from the HUD inventory (build, upgrade, sell, abilities, next wave, speed, pause…). Write down where one tap could mean two things (while a ransom padlock is shown, a tap on a tower pays instead of opening its menu). Record the gamepad decision explicitly; with a gamepad (general practice): read `navigator.getGamepads()` once per fixed simulation step into the same action map as keys and touch; the standard mapping (A = confirm/jump, B = back, Start = pause, d-pad and left stick move, stick dead zone about 0.2); a pad appears only after its first button press; menus need a visible focus that the d-pad moves; button prompts follow the device used last; test with a real pad (Safari's support differs). if keys are used beyond a handful, make them remappable.

## 9. Input checklist (every browser game)

Each item below was a real finding in one QA pass of a prototype (dozens of findings in total); each is invisible in happy-path tests and can lose progress.

- [ ] Overlays never cover interactive cells (a pause strip over top-row pads made a paused tap restart the level).
- [ ] Destructive buttons (restart, quit, sell, reset) need a second tap within 2 s.
- [ ] Keys with Cmd, Ctrl or Alt belong to the browser (Cmd+R and Cmd+C were swallowed).
- [ ] Movement and action keys (WASD, arrows, jump) read `ev.code` — positions, so WASD stays WASD on AZERTY; mnemonic letters (P for pause, M for mute) read `ev.key`, with `ev.code` as the fallback for non-Latin layouts (QWERTY positions failed on AZERTY and Cyrillic layouts).
- [ ] Keyboard games call `preventDefault` on arrows and Space during play (inside an embedded iframe, such as an itch.io page, they scroll the host page), and the canvas takes focus on the first click.
- [ ] The wrong orientation (for a single-orientation game), window blur and a hidden tab pause the game and block taps.
- [ ] Taps on letterbox bars are ignored and extra pointers are ignored — except games with on-screen controls (move + jump, two thumbs): track every `pointerId`, and the controls may sit in the bars. On the game canvas and the controls: `touch-action: none`, no text selection, no context menu, handle `pointercancel` like `pointerup`.
- [ ] Canvas games set `touch-action: none` on the canvas (a tap-only game may keep `manipulation`); with `manipulation` or `auto` the browser takes drags and swipes (`pointercancel`) — a drag-to-play or swipe game then fails on phones and in automated touch drags (`game-testing`).
- [ ] A 0.3 s tap guard after every screen change (double clicks skipped story cards).
- [ ] No pause, Esc or quit while a level result is resolving (Esc 2.6 s after a win discarded it); Esc never leaves to the title without confirmation.
- [ ] An invisible selection never survives to act on the next tap.
- [ ] Audio stays paused under any blocking overlay; it resumes only from a user gesture (iOS starts audio contexts suspended).
