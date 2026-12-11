# Accessibility basics for a web game

Open this at step 8 (spec §14) and in audit pass 3. Every audit finding that has a guideline behind it names the guideline item.

General practice (not from the source project): the project used a handful of thresholds (contrast 4.5:1, 44 px touch targets, 8 px gaps, nothing hover-only) and had a reduced-motion setting. The rest of this file is the conventional baseline from the two sources below, checked as of Dec 2026 — verify live before citing in a store page or a public statement.

## 1. Sources to cite

| Source | What it is | Where |
|---|---|---|
| WCAG 2.2 (W3C Recommendation, current version dated 12 Dec 2024) | Web content rules; applies to the DOM layer of a web game (menus, HUD in HTML, settings, store page) | https://www.w3.org/TR/WCAG22/ — "Understanding" pages under https://www.w3.org/WAI/WCAG22/Understanding/ |
| Game Accessibility Guidelines (basic / intermediate / advanced) | Game-specific practice by category: motor, cognitive, vision, hearing, speech, general | https://gameaccessibilityguidelines.com/basic/ |
| Xbox Accessibility Guidelines (version 3.2) | A further checklist for game UI (optional second opinion) | https://docs.xbox.com/build/game-principles/accessibility/xbox-accessibility-guidelines (the older Microsoft Learn copy is archived) |
| Platform HIGs | Touch target norms: Apple 44×44 pt; Material Design 48×48 dp | Apple Human Interface Guidelines; m3.material.io |

No off-the-shelf tool audits a running browser game's UX: game-design skills review design documents, and web tools such as axe-core measure the DOM but know nothing about HUDs, waves or tutorials, and cannot see a canvas. Use this skill's probe and your eyes, mapped to these guidelines; run axe-core on DOM menus as a second opinion if the project already has it.

## 2. WCAG 2.2 items that matter for game UI

| SC | Level | Rule | How this skill checks it |
|---|---|---|---|
| 1.4.3 Contrast (Minimum) | AA | Text ≥ 4.5:1; large text (≥ 24 px, or ≥ 18.5 px bold) ≥ 3:1. Logos and inactive controls are exempt | `ui_report.py` `contrast` on plain backgrounds; text over art or canvas → by eye or a sampled color pair, marked "Not checked" otherwise |
| 1.4.11 Non-text Contrast | AA | UI component boundaries and meaningful graphics ≥ 3:1 against neighbors | By eye on screenshots: button edges, HUD icons, selected markers |
| 1.4.1 Use of Color | A | Color is not the only way to convey information | Roles table and HUD review: ranks, enemy types, health and selection carry a shape, icon or label too |
| 2.5.8 Target Size (Minimum) | AA | Pointer targets ≥ 24×24 CSS px, or spaced so a 24 px circle around each does not overlap another; exceptions: inline, equivalent control, user-agent default, essential | `tap-target` under a mouse (24 px) |
| 2.5.5 Target Size (Enhanced) | AAA | Targets ≥ 44×44 CSS px | `tap-target` under touch (44 px) — this plugin's default for touch play |
| 2.4.7 Focus Visible / 2.4.11 Focus Not Obscured (Minimum) | AA / AA | The keyboard focus is visible and not fully hidden by other content (e.g. a sticky HUD strip) | By eye: Tab through each menu; `first-focus` for the first stop |
| 2.1.1 Keyboard | A | Menus work with a keyboard (gameplay may require a pointer if the concept says so) | Tab, Enter, Esc on every menu screen |
| 2.2.2 Pause, Stop, Hide | A | Moving or auto-updating content that starts automatically and lasts more than 5 s can be paused | Pause works everywhere; ambient motion respects the reduced-motion setting |
| 2.3.1 Three Flashes or Below Threshold | A | Nothing flashes more than three times per second | By eye on hit effects, warnings, lightning, screen flashes |
| 2.3.3 Animation from Interactions | AAA | Motion triggered by interaction can be turned off unless essential | Reduced-motion setting (§3) |

## 3. Game Accessibility Guidelines — the basic set, mapped to web games

| Guideline (basic) | Apply as |
|---|---|
| Interactive elements and virtual controls large and well spaced, especially on touch screens | 44 px targets, 8 px gaps under touch (`viewports-and-touch.md` §7) |
| No essential information by a fixed color alone | Shape or icon + color for ranks, enemy types, tower ranges, health; check with a color-blindness simulator (Chrome DevTools → Rendering → Emulate vision deficiencies) |
| High contrast between text/UI and background | §2, plus a plate or shadow behind text over art |
| Easily readable default font size; simple clear text formatting | Font floors 13 px mouse / 11 px touch; no long all-caps paragraphs; left-aligned body text |
| Allow progressing through text at the player's own pace | Dialogue advances on tap/click; auto-advance only as an option; typewriter text can be skipped to full |
| Include interactive tutorials; use simple clear language | Explain each rule before it matters (`text-and-onboarding.md` §4) |
| Start the game without several levels of menus | Taps-before-first-play cap; "Continue" as the primary on return |
| Avoid flickering images and repetitive patterns | §2 SC 2.3.1 |
| Subtitles for all important speech; present them clearly | Captions for voiced story audio, on by default; speaker named; plate behind the text |
| No essential information by sound alone | Every warning sound has a visual twin (wave incoming banner, low-lives pulse) |
| Separate volume controls for effects, speech and music | Settings sliders (`game-audio` owns the mix) |
| UI reachable with the same input as gameplay | A touch game has no keyboard-only menus; a keyboard game has no mouse-only menus |
| Controls as simple as possible; allow remapping | Remap if more than a handful of keys; never require simultaneous presses for core actions |
| Adjustable game speed (where timing matters) | A slower mode or a pause-to-plan option in timing-heavy genres |
| Settings saved; accessibility features described in-game and on the store page | Store page text through `game-release` / `game-writing` (`GATE-OUTWARD`) |
| Offer a choice of difficulty | Coordinate with `game-testing` (win-rate bands per difficulty) |

## 4. Reduced motion

Respect `prefers-reduced-motion: reduce` and offer the same switch in settings: stop screen shake, parallax, ambient particles and large camera moves; keep essential motion (enemies walking). Test both states: emulate the media query in Playwright (`page.emulateMedia({ reducedMotion: "reduce" })`) and take screenshots of the busiest screen in each. The probe records `reducedMotion` so the report says which state was measured.

## 5. What to put in the spec (§14) and the audit

- The spec lists one decision per row: contrast targets, color rule, reduced motion, captions, volume sliders, remapping, text pace.
- Each audit finding with a guideline names it: "SC 1.4.3", "GAG basic: no essential information by color alone".
- "Not checked" always lists: screen readers (canvas games are mostly opaque to them — say so honestly instead of claiming support), real color-blind players, switch access, and anything judged only in headless browsers.
