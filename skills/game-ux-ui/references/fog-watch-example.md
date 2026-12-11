# Worked example — Fog Watch, excerpts of design/ui-spec.md

Example (fictional). Fog Watch is the plugin's shared example: a 2D tower defense for mobile and desktop browsers, the lighthouse keeper Maren and her robot gull Pip defending a harbor town from fog creatures over 6 nights, 3 tower types, 8 waves per night with a new wave every 30 s, nights of about 4–5 minutes, sessions of 5–10 minutes, released on itch.io. Use it to see what a filled spec looks like. Never copy its content into a user's project — every row there comes from that game's concept, art and the user's answers.

---

## 1. Targets — viewport matrix and input

The concept locked five windows. The user's own laptop window was measured from a screenshot (2600×1500 px on a DPR-2 screen → 1300×750) and added; 1440×900 was added as the reference desktop.

| Id | Window (CSS px) | DPR | Device | Orientation | Input | Why in the matrix |
|---|---|---|---|---|---|---|
| phone-s | 667×375 | 2 | small phone | landscape | touch | smallest supported |
| phone-l | 844×390 | 3 | modern phone | landscape | touch | main phone |
| tablet | 1024×768 | 2 | tablet | landscape | touch | 4:3, narrow for its height |
| laptop | 1300×750 | 2 | the user's laptop | landscape | mouse | where the user plays and judges |
| desktop | 1440×900 | 2 | laptop | landscape | mouse | reference desktop |
| full-hd | 1920×1080 | 1 | desktop | landscape | mouse | large |

Input model: touch and mouse, tap/click only; no keyboard required (Esc pauses when present); no gamepad (D-006).

## 4. Screen inventory and flows

| Screen id | Purpose | Kind | Entry from | Exit to | Primary action | Other actions |
|---|---|---|---|---|---|---|
| title | start or continue | menu | page load | harbor, settings, credits | Continue (Play on first visit) | Settings (secondary), Credits (service) |
| harbor | pick the next night | menu | title, result | scene, title | Next night | Night list (secondary), Back (service) |
| scene | story before and after a night | cutscene | harbor, night | night, harbor | Next (advance line) | Skip (service) |
| goal | the night's goal card | card | scene | night | Start | — |
| night | defend the harbor | play | goal | result, pause | — | Build on pad, Upgrade, Beam, Call wave, Speed, Pause |
| pause | pause menu | card | night | night, harbor | Resume | Restart (destructive), Leave night (destructive), Settings (secondary) |
| result | dawn or loss | card | night | harbor, night | Continue (dawn) / Retry (loss) | Harbor (service) |

Result shows one primary in each state: "Continue" after a dawn, "Retry" after a loss — two variants of one screen, never both buttons as primary.

Flow: title → harbor → scene → goal → night → result → harbor. Taps from page load to the first night on a first visit: Play → Next × 3 (scene) → Start = 5 (cap 5).

## 5. Elements by screen (excerpt)

### Screen: night

| Element id | Role | Rank | Text or content | Shape (variant) | Notes |
|---|---|---|---|---|---|
| night.dawn | status | — | Dawn: wave 3/8 | pill + moon icon | labeled counter; goal repeated in the wave-1 banner |
| night.lamps | status | — | 3 lamps | pill + lamp icons | lives; icon shape changes lit / dim / out, not only color |
| night.oil | status | — | 120 | pill + oil-drop icon | currency |
| night.beam | button | secondary | Beam | round slab, label under icon | cooldown shown as a ring + seconds |
| night.call | button | secondary | Call wave | slab | +oil bonus shown with a coin icon and "+" |
| night.speed | button | service | 2× | ghost | toggles; selected = edge stripe |
| night.pause | button | service | (pause icon) | ghost | top-right corner |
| night.pad-* | button | secondary | (build pad) | ring on the map | ≥ 44 px hit area at 667×375 |

### Screen: pause

| Element id | Role | Rank | Text or content | Shape (variant) | Notes |
|---|---|---|---|---|---|
| pause.title | heading | — | Paused | text, no plate | |
| pause.resume | button | primary | Resume | slab-primary | first Tab stop |
| pause.settings | button | secondary | Settings | slab-secondary | |
| pause.restart | button | destructive | Restart night | slab-danger | second tap within 2 s confirms |
| pause.leave | button | destructive | Leave night | slab-danger | second tap within 2 s confirms |

## 8. Letter case

Switch: `--label-case: none`, register sentence case. The user's words (D-019): «No capitals anywhere, it should feel calm.» Exceptions: the logo wordmark.

## 9. Text budgets (measured on the slice)

| Surface | Cap | Measured now | Longest variant | Pass |
|---|---|---|---|---|
| Dialogue lines before the first play | ≤ 10 | 7 | — | yes |
| Taps before the first play | ≤ 5 | 5 | — | yes |
| Words per in-play card | ≤ 40 | 34 | "New: crawler" card | yes |
| Goal card | 2 sentences | 2 | night 1 | yes |
| Words per menu screen | ≤ 90 | 58 (harbor) | harbor with all 6 nights listed | yes |
| Pausing cards per minute | ≤ 2 | 1.5 (night 1) | — | yes |
| Smallest font | ≥ 13 px mouse / 11 px touch | 13 / 11 | — | yes |

## 10. Onboarding and goals

| Rule or mechanic | Explained where (before it matters) | Reminder when it first fires |
|---|---|---|
| Lamps are lives | Scene 1, Maren's second line | Toast "A lamp went out — 2 left" |
| Oil buys and upgrades towers | Hint on the first pad | Hint when the first upgrade becomes affordable |
| Beam | Pip's line before night 2 | Cooldown ring appears with a one-line hint |
| Call wave early pays oil | Hint after wave 2 of night 1 | "+12 oil" toast with coin icon |

Goal card every night: "Keep one harbor lamp burning until dawn. Eight waves, a new one every 30 s: at least 4 minutes."

## 13. Touch and outbound links

Brand layer is off (portfolio goal), so the only outbound link is the itch.io profile on the credits screen — 32 px from the nearest button, a link only under a fine pointer; under touch it sits on its own card row with a 44 px target.

## 17. To decide with the user

1. **Labels under the night's action buttons** — keep after night 2, or hide? Recommendation: hide after night 2 on phones only, because the bottom strip is tight at 667×375. Blocks: nothing.
