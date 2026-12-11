# {{WORKING_TITLE}} — Concept

Version: 0.1 | Status: draft | Core Lock: not locked
<!-- Status values: draft | locked | re-locking. When GATE-LOCK passes: Version 1.0, Status locked, Core Lock: D-### -->
<!-- Write the values in the user's language unless the user prefers another. Keep the English section headings and row labels: scripts/concept_check.py finds them by these words. You may append a translation after " — ", e.g. "## 1. At a glance — <translation>" or "| Genre — <translation> |". -->

## Change notes

| Version | What changed | Why | Decision |
|---|---|---|---|
| 0.1 | First draft from direction {{A/B/C or merge}} | The user picked it | D-{{###}} |

## 1. At a glance

| Label | Value |
|---|---|
| Working title | {{title, or "working title" until §11 is decided}} |
| Genre | {{e.g. tower defense}} |
| Core loop | {{one sentence: what the player does again and again}} |
| Camera | {{side / top-down / 3/4 top-down / isometric / first-person / third-person}} |
| 2D / 3D | {{2D / 3D / 2.5D (3D look, 2D play)}} |
| Platform and input | {{e.g. mobile + desktop browsers; touch + mouse}} |
| Game text language(s) | {{e.g. ru (primary); en later}} |
| Setting and tech era | {{place + era with what exists and what does not}} |
| Mood | {{3–5 mood words}} |
| Not this | {{3–6 things the game must not feel or look like}} |
| Player goal | {{what the player tries to achieve, in one line}} |
| Opposition | {{villain, enemy force, the clock, the puzzle itself}} |
| Helper | {{guide or ally character, or "none"}} |
| Playable hero(es) | {{who the player controls or embodies}} |
| Story structure | {{e.g. 6 nights, linear, one cutscene before and after each — or "5 chapters, branching (two endings)"; say "branching" when choices change the route}} |
| Visual direction (tentative) | {{one line; the style is locked later in game-art-direction}} |
| Length | {{levels or chapters × minutes each = total minutes}} |
| Scope | {{S / M / L}} |

## 2. Why this game exists

| Item | Value |
|---|---|
| Creator's goal | {{fun / portfolio / brand / leads / sales / learning — or "unknown" (ask again at GATE-LOCK)}} |
| Success metric | {{one number with a period, e.g. "300 plays on the itch.io page in the first 30 days"}} |
| What a player should do after playing | {{nothing / share / follow / visit a site / buy}} |
| Target player | {{age, experience with the genre, where they play}} |
| Where it will be published | {{own site / itch.io / web portal / app wrapper}} |
| Time limit | {{e.g. "playable in 3 weeks of evenings"}} |
| Budget | {{"see docs/BUDGET.md" (caps set at the game-studio kickoff) or "budget not set"}} |
| User's own art skills | {{none / sketches / can draw final art / 3D}} |
| Brand layer | {{off / on — where it may appear: one helper character, the story frame, a final card}} |
| Goal file | {{"design/goal.md — not opened" or "opened by game-goal-metrics"}} |

## 3. Core Lock

| Item | Value | Status |
|---|---|---|
| Genre and core loop | {{…}} | proposed |
| Camera | {{…}} | proposed |
| 2D / 3D | {{…}} | proposed |
| Camera control (3D only) | {{fixed / follow / player-orbit; 2D: n/a}} | proposed |
| Target devices for 3D (3D only) | {{phones yes/no; weakest device; 2D: n/a}} | proposed |
| Rendering approach | {{code-drawn / sprites / 3D models / mix — say which for what}} | proposed |
| Engine family (tentative) | {{e.g. own Canvas 2D + TypeScript / Phaser / PixiJS / Godot web / Three.js — refined in game-engine}} | proposed |
| Asset method per asset class (tentative) | see §3.2 — refined in game-art-direction | proposed |
| Device classes | see §3.3 | proposed |
| Game text language(s) | {{same as §1; first = primary}} | proposed |
| Input model | {{touch / mouse / keyboard / gamepad — what is required, what is optional}} | proposed |
| Session length | {{e.g. one level = 5–10 minutes}} | proposed |
| Pacing rules | see §3.4 | proposed |
| Progress persistence | {{none / local save / account}} | proposed |
| Premise | {{two sentences, same as §4}} | proposed |
| Violence and tone policy | {{weapons, injury, how defeated enemies leave, age range}} | proposed |
| Purpose and success metric | {{from §2}} | proposed |
| Scope and cut list | {{S/M/L; see §7–§8}} | proposed |

<!-- At GATE-LOCK every Status becomes "locked". A later change to a locked row needs a re-lock: templates/change-impact.md. -->

### 3.1 Camera cost

| Option | Drawn views per pose | Images for the roster | Readable on the smallest window? | Pick |
|---|---|---|---|---|
| {{side view}} | {{1 (mirror for facing)}} | {{from scripts/asset_count.py}} | {{yes/no + why}} | |

### 3.2 Asset method per asset class

| Asset class | Method | Why |
|---|---|---|
| {{characters}} | {{raster sprites from approved concept art / code-drawn / 3D model}} | {{…}} |
| {{maps and backgrounds}} | {{…}} | {{…}} |
| {{items, towers, pickups}} | {{…}} | {{…}} |
| {{HUD icons ≤ 24 px}} | {{code-drawn glyphs}} | {{tiny, must stay sharp}} |
| {{anything the player customizes}} | {{code, rigs or color masks — never one painted image}} | {{variants multiply}} |
| {{music and SFX}} | {{generated / library / composed}} | {{…}} |

### 3.3 Devices and input

<!-- Device classes only (phone, tablet, laptop/desktop), never window sizes: game-ux-ui turns these rows into design/viewports.json (CSS px, DPR, input), which every browser check reads. -->

| Device class | Orientation | Input | Role |
|---|---|---|---|
| {{phone}} | {{landscape}} | {{touch}} | {{smallest supported}} |
| {{laptop/desktop}} | {{landscape}} | {{mouse}} | {{main}} |

Smallest supported class: {{phone / tablet / laptop/desktop}}
Orientation rule: {{landscape only / portrait only / both}}

### 3.4 Pacing rules

<!-- Rows depend on the genre (references/minimal-game.md §6). Wave games: when the next wave starts, waves per level, early call, fast-forward. Narrative: words per choice, minutes per chapter, puzzle length. Puzzle: moves or time limit, undo, hints. -->

| Rule | Value | Why |
|---|---|---|
| {{e.g. wave games: when the next wave starts; narrative: words per choice}} | {{e.g. 15 s after the previous wave is cleared; about 120 words}} | {{room to build; a choice every minute}} |
| {{Target length per level or chapter}} | {{e.g. 4–5 minutes}} | {{session length}} |
| {{e.g. fast-forward / early call; or skip and text speed}} | {{yes / no}} | {{…}} |

Estimate: {{wave games: the table from scripts/pacing_estimate.py; narrative: words ÷ 200 per minute of reading plus puzzle time; runner: reaction window = obstacle spacing ÷ speed at top speed, never below the novice reaction time in the game-testing skill's runner genre pack; or "simulated in …"}}

## 4. Pitch and premise

Pitch (five lines):
1. Who the player is: {{…}}
2. What they build, protect or reach: {{…}}
3. Who or what opposes them: {{…}}
4. What the opposition wants: {{…}}
5. What is at stake: {{…}}

Premise (two sentences): {{…}}

The full story frame is written by `game-story` in `design/story.md`.

## 5. Characters by role

| Role | Working name | Gameplay job | Story job |
|---|---|---|---|
| {{playable hero}} | {{…}} | {{…}} | {{…}} |

<!-- 3–6 rows. A character with no gameplay job and no story job is cut. -->

## 6. Player goals

| Item | Value |
|---|---|
| Win | {{…}} |
| Lose | {{…}} |
| Progression | {{what grows between levels}} |
| Session arc | {{minute 1 → middle → end of one session}} |
| First minute | {{what the player sees and does first}} |

## 7. Mechanics ledger

| Mechanic | Purpose for the player | Art needed | Place on the map/screen | UI control | Test impact | v1? |
|---|---|---|---|---|---|---|
| {{…}} | {{…}} | {{…}} | {{…}} | {{…}} | {{…}} | {{yes / later / cut}} |

## 8. Cut list and not in v1

### Cut
<!-- Removed on purpose. A later agent must not bring these back without GATE-SCOPE. -->
- {{mechanic or content}} — {{why}} — {{D-###}}

### Not in v1
<!-- Good ideas that wait until the core loop is validated. -->
- {{…}} — {{condition to reconsider}}

## 9. Content scale

| Group | Types | Tiers | Poses/frames | Skins | Method | Images |
|---|---|---|---|---|---|---|
| {{enemies}} | {{3}} | {{3}} | {{3}} | {{recolor}} | {{sprites}} | {{from asset_count.py}} |

Levels: {{n}}. Screens: {{n}}. Music cues: {{n}}. SFX families: {{n}}. Rough total of generated images: {{n}} (a rough count for the budget; the final list is made in the asset plan after `game-engine`).

## 10. References

| Game | Take | Not this |
|---|---|---|
| {{reference game}} | {{the exact quality to borrow}} | {{what not to copy}} |

Never copy characters, maps or UI art from a reference.

## 11. Title

Shortlist (2–3 styles, recommendation first):
- {{…}}

| Candidate | Where searched | Closest match (canonical link) | Genre / premise of the match | Verdict |
|---|---|---|---|---|
| {{…}} | {{Steam, itch.io, App Store, Google Play, web portals, web}} | {{URL or "no close match"}} | {{…}} | {{clear / risky / taken}} |

Decision: {{title — D-### — or "working title; decide before the name enters art, UI or links"}}

## 12. Prototype plan

Core loop proven? {{yes — it is a well-known genre loop / no — new mix or the user is unsure}}
Gray-box first? {{yes/no}} — {{what it must answer, e.g. "is placing and upgrading three tower types fun for 5 minutes?"}}

## 13. Risks

| Risk | Likelihood | Impact | What we do |
|---|---|---|---|
| {{…}} | {{low/med/high}} | {{…}} | {{…}} |

## 14. Decided by the agent — correct me if wrong

1. {{small decision}} — {{reason}}

## 15. Open questions

1. {{question}} — {{recommended answer}}
