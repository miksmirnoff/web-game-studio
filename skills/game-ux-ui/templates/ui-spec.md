# {{Game title}} — UI spec

Version: {{0.1}} | Status: {{draft / locked}} | Lock: {{D-NNN or —}}
Sources read: `design/concept.md` v{{N}} (§3.3 Devices and input, §9 screen count), `design/story.md` v{{N}} (text budgets), `design/art-bible.md` v{{N}} (palette, design language), `design/goal.md` v{{N}} (brand layer, links), `design/script/text-rules.json` (containers)

<!-- How to fill: game-ux-ui SKILL.md, steps 2-9. Keep the section numbers and table headers:
     scripts/ui_spec_check.py parses them. Replace every {{…}}. Example rows are fictional (Fog Watch):
     never copy their content into a real project. Write prose in the user's language; keep ids,
     roles and ranks in English (scripts read them). -->

## Change notes

| Version | What changed | Why | Decision |
|---|---|---|---|
| {{0.1}} | {{First draft from the concept's screen list}} | {{—}} | {{—}} |

## 1. Targets — viewport matrix and input

| Id | Window (CSS px) | DPR | Device | Orientation | Input | Why in the matrix |
|---|---|---|---|---|---|---|
| {{phone-s}} | {{667×375}} | {{2}} | {{small phone}} | {{landscape}} | {{touch}} | {{smallest supported; layouts that fit larger phones break here}} |
<!-- Example (fictional): | laptop | 1300×750 | 2 | the user's own laptop window | landscape | mouse | measured from the user's screenshot | -->

Smallest supported window: {{667×375}}. Orientation rule: {{landscape only; portrait pauses and shows "turn your device sideways", blocking taps}}.
Input model: {{touch + mouse; keyboard optional; gamepad: no (decided D-NNN)}}.
Data copy for scripts: `design/viewports.json` (same ids and rows; ids match the walk's default names: phone-s, phone-l, tablet, laptop, desktop, full-hd; add phone-p 390×844 when the orientation rule is portrait or both). The walk and the probe read that file.

## 2. Units and tokens

| Token | Value | Rule |
|---|---|---|
| `--u` (layout unit) | {{1 px at 900 px canvas height; shrinks more slowly below it}} | every size is `calc(var(--u) * N)`; only hairlines use raw px |
| `--tap` | {{max(44px, 56u)}} | minimum hit area of anything pressable under touch |
| Font scale | {{12 / 14 / 18 / 24 / 32 u}} | floors: {{13}} px under a mouse, {{11}} px under touch |
| `--label-case` | {{none}} | see §8 |
| Safe areas | `env(safe-area-inset-*)` | HUD strips sit inside them on notched phones |
| Viewport height | `100dvh` (fallback `100vh`) | mobile browser bars change the height |

## 3. Layers

{{Bottom to top: playfield canvas → HUD strips → toasts and banners → modal cards → system overlays (pause, rotate, failure message). What blocks input to the layers below: modals and overlays.}}

## 4. Screen inventory and flows

| Screen id | Purpose | Kind | Entry from | Exit to | Primary action | Other actions |
|---|---|---|---|---|---|---|
| {{title}} | {{start or continue}} | {{menu}} | {{page load}} | {{hub, settings}} | {{Play}} | {{Settings (secondary), Credits (service)}} |
<!-- Kind: menu (≤ 90 words) · card = a pop-up panel over play, not a playing card (≤ 40 words) · play (HUD; no word cap, HUD rules in §11) · cutscene (budgets from design/story.md). -->

Flow: {{title → hub → level intro (goal card) → play → result → hub}}. Taps from page load to the first play: {{N}} (cap in §9).

## 5. Elements by screen (roles and ranks)

Roles: `button` (rank: primary / secondary / service / destructive) · `heading` · `label` · `status` (counters, timers, states) · `selected` (the chosen option) · `decor` (logo, art, brand plate). Every element gets one role. Each screen has exactly one primary button (play screens may have none).

### Screen: {{title}}

| Element id | Role | Rank | Text or content | Shape (variant) | Notes |
|---|---|---|---|---|---|
| {{title.play}} | {{button}} | {{primary}} | {{Play}} | {{slab-primary}} | {{first Tab stop}} |
| {{title.logo}} | {{decor}} | — | {{game logo}} | {{none}} | {{case exempt}} |

<!-- Copy one "### Screen: <id>" block per screen of §4. -->

**UI build contract.** Every DOM control and text element in the spec carries `data-ui-id="<spec id>"`, `data-ui-role="<role>"` (button, heading, label, status, selected, decor), `data-ui-rank="primary|secondary|service|destructive"` on buttons, and `data-ui-case="exempt"` where the letter-case switch must not apply. Canvas-drawn UI reports the same fields through `window.__game.state().ui` (debug contract: the `game-engine` skill's `references/debug-contract.md`). `game-ux-ui`'s `ui_probe.mjs` reads both.

## 6. Roles table — one shape means one thing

| Role | Form (the only element that uses it) | Never |
|---|---|---|
| button | {{raised slab with fill and edge; hover = fill change}} | {{used for titles, names or counters}} |
| heading | {{text without a plate}} | {{a plate or outline}} |
| label | {{plain text, body color}} | {{hand cursor}} |
| status | {{flat pill with icon or unit}} | {{raised slab}} |
| selected | {{accent edge stripe}} | {{the primary-action color}} |
| decor | {{art, no interaction}} | {{a link next to primary controls under touch}} |

## 7. Button ranks

| Rank | Variant and size | Examples | Count per screen |
|---|---|---|---|
| primary | {{largest, brightest fill}} | {{Play, Continue, Retry}} | exactly 1 |
| secondary | {{distinct second color, smaller}} | {{Settings, Map}} | any |
| service | {{dark or ghost, small}} | {{Back, Close, Credits}} | any |
| destructive | {{danger color; second tap to confirm within 2 s}} | {{Quit level, Reset progress}} | any |

A close cross only closes a dialog; leaving a screen uses an exit icon. One icon = one action.

## 8. Letter case

Switch: `--label-case: {{none}}` (+ `--label-track: {{0}}`). Strings are stored in sentence case; every heading, label and button rule uses `text-transform: var(--label-case)`; canvas text reads the same setting. Exceptions (`data-ui-case="exempt"`): {{logo wordmark; brand spelling; whole sentences}}. Decided: {{D-NNN — the user's words}}.

## 9. Text budgets

| Surface | Cap | Measured now | Longest variant | Pass |
|---|---|---|---|---|
| Dialogue lines before the first play | ≤ {{10}} | {{—}} | — | {{—}} |
| Taps before the first play | ≤ {{5}} | {{—}} | — | {{—}} |
| Words per in-play card (pop-up panel) | ≤ {{40}} | {{—}} | {{—}} | {{—}} |
| Goal card | {{2 sentences}} | {{—}} | {{—}} | {{—}} |
| Words per menu screen | ≤ {{90}} | {{—}} | {{—}} | {{—}} |
| Pausing cards per minute of play | ≤ {{2}} | {{—}} | — | {{—}} |
| Smallest font (design floor; the walk's hard floors are 11.5 / 10 px) | ≥ {{13}} px mouse / {{11}} px touch | {{—}} | — | {{—}} |

Per-surface budgets only; per-line dialogue length is `game-writing`'s (length follows clarity, split, never truncate).

## 10. Onboarding and goals

| Rule or mechanic | Explained where (before it matters) | Reminder when it first fires |
|---|---|---|
| {{lives}} | {{intro line}} | {{toast at first loss of a life}} |

Goal card: {{every level whose win condition is a counter, timer or bar: card on every start, labeled HUD counter, first wave banner repeats it; numbers from level data}}.
Disabled controls explain why on tap; new enemy types get one first-encounter line.

## 11. HUD and phone layout

{{Strips: top = read-only status; sides = actions near the thumbs; bottom = next-wave / speed. Nothing permanent on the playfield. Hide order when tight: labels under icons → brand plate → secondary counters. Every number has a unit or icon; nothing is hover-only.}}

## 12. Controls

| Action | Mouse + keyboard | Touch | Gamepad | Cancel | Context overrides / conflicts |
|---|---|---|---|---|---|
| {{Build on a pad}} | {{click pad → click tower}} | {{tap pad → tap tower}} | {{— (no gamepad) / A}} | {{click/tap elsewhere, Esc}} | {{—}} |

Gamepad: {{no / yes — decided D-NNN}}. Remapping: {{keys remappable if the game uses more than click/tap}}.

## 13. Touch and outbound links

Targets ≥ {{44}} px under touch, ≥ {{24}} px under a mouse, gaps ≥ {{8}} / {{4}} px. Outbound links: {{inert under coarse pointers within 20 px of any primary control; new tab; the game pauses when hidden}}. Placements come from `design/goal.md`.

## 14. Accessibility

| Item | Decision |
|---|---|
| Contrast | text ≥ 4.5:1 (large ≥ 3:1), UI parts ≥ 3:1 (WCAG 2.2 SC 1.4.3, 1.4.11) |
| Color | {{no state by color alone: ranks, enemy types and health carry a shape, icon or label}} |
| Motion | {{reduced-motion setting + prefers-reduced-motion: no shake, parallax, ambient particles}} |
| Story audio | {{captions for all speech; separate music / effects / voice volumes}} |
| Keys | {{remappable if more than a handful are used}} |
| Text pace | {{lines advance at the player's pace}} |

## 15. Error and failure messages

| Message | When shown | What it says (the user owns the wording) | Button | Where it returns |
|---|---|---|---|---|
| {{Graphics lost (WebKit)}} | {{every time}} | {{title / likely cause / 2-3 tips / what is lost}} | {{Reload}} | {{same level from its start}} |

Detection belongs to `game-performance`; this table holds the player-facing copy and behavior.

## 16. Checking

Scripts (plugin paths): `game-ux-ui/scripts/ui_spec_check.py`, `case_scan.py`, `ui_probe.mjs`, `ui_report.py`; walk and baselines: `game-testing/scripts/viewport_walk.mjs`, `visual_diff.py`. Baseline policy: new flags accepted only with `GATE-BASELINE` and a note per flag.

```json ui-budgets
{
  "case": "none",
  "register": "sentence",
  "caps": {
    "lines_before_first_play": 10,
    "words_before_first_play": null,
    "taps_before_first_play": 5,
    "words_per_card": 40,
    "words_per_menu_screen": 90,
    "pauses_per_minute": 2
  },
  "thresholds": {
    "min_font_px": {"touch": 11, "mouse": 13},
    "tap_target_px": {"touch": 44, "mouse": 24},
    "gap_px": {"touch": 8, "mouse": 4},
    "link_clearance_px": 20,
    "contrast": {"normal": 4.5, "large": 3.0}
  },
  "screens": {
    "title": "menu"
  }
}
```

## 17. To decide with the user

1. {{Ambiguous element — what it is, options, recommendation}}
