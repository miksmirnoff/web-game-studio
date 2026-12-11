# Choosing the stack — requirements, shortlist, scoring, genre notes

Open this at steps 1–3. It turns the Core Lock into requirements, the requirements into a shortlist of two or three candidates, and the shortlist into one recommendation with a reason. Facts for each candidate are in `engine-matrix.md`.

General practice (not from the source project), except where a lesson is cited: the project itself chose its own Canvas 2D + TypeScript engine after an AI game builder failed; the rules below generalize that choice to other games.

## 1. Requirements — read them, do not ask them again

Take each value from `design/concept.md` (Core Lock table) and `docs/DECISIONS.md`; ask only for the missing ones, batched, each with a recommended default.

| Requirement | Where it usually is | If missing, ask (with default) |
|---|---|---|
| 2D / 3D, camera, rendering approach | Core Lock | Re-open `game-idea` — never decide these here |
| Asset method per class | Core Lock (tentative), `design/asset-plan.md` | Default: large static views as images; anything that animates, rotates, upgrades or is tiny as code |
| Input model, device classes; smallest window | Core Lock (concept §3.3); `design/viewports.json` | Default phones + desktop, touch and mouse, 667×375 smallest |
| Weakest target device | concept, kickoff | "A mid-range Android phone a few years old" |
| Size budget | goal, hosting | 8 MB compressed first load for a 2D mobile web game (general practice; portals can be stricter) |
| The user's coding skill and who maintains the game | kickoff | "Will you edit the game yourself after release, or only through Claude?" |
| Headless testing need | testing plan, genre | A seeded fixed-step simulation with bots only when the genre pack says balance matters (real-time, tower defense, roguelite, arcade, puzzle with fail states); otherwise deterministic state plus a scripted smoke |
| Physics | concept | none / overlap only / rigid bodies |
| Text weight and languages | story, writing | DOM text over the canvas when dialogue is heavy |
| Hosting target and portal SDK | goal | itch.io static upload (the choice in the fictional Fog Watch example) |
| Offline / open from a file | goal | Hosted; file:// only on explicit need |

## 2. Hard filters (drop a candidate when any is true)

1. It cannot do the locked dimension and camera (a 2D-only library for a 3D game, a builder that drifts to 3D for a 2D concept).
2. It cannot meet the weakest device within the size budget (measure in the pilot if unsure).
3. The rules cannot run headless when the game needs bots for balance — unless you accept writing the rules as a plain module outside the engine (usually possible in code-first frameworks, hard in editors and no-code tools).
4. The host cannot serve what it needs (headers for threaded WebAssembly, pre-compressed files, file size limits).
5. The user must maintain the game without code and the tool needs code (or the reverse: the user writes code and refuses an editor).

## 3. Scoring the survivors

Score 0–3 per row, multiply by the weight, add up. Show the table to the user; the recommendation is the top score unless a tie-breaker in §4 applies.

| Criterion | Weight | What 3 means |
|---|---|---|
| Fit to genre, camera and rendering approach | 3 | Built-in support for the core loop's needs (sprites, tilemaps, paths, particles, 3D camera…) |
| Headless testability | 3 (games with balance) / 1 (others) | Rules run in Node or a headless runner with a seed; bots possible |
| Mobile web weight and start-up | 2 | Small runtime, fast first frame on the weakest phone |
| Agent familiarity | 2 | Abundant current docs and examples; text-based project files agents can edit and diff |
| Maintenance by the user | 2 | Matches the user's skill (editor for non-coders who want to edit; code for developers) |
| Install and tooling burden | 1 | Works with npm/one binary; no account-bound editor; builds to a static folder |
| Export and hosting freedom | 1 | Static files you own, any host |

Tie-breakers: prefer the candidate the user already knows; prefer the smaller runtime for phone-first games; prefer text-based projects when agents will do most of the work.

## 4. Rules of thumb

- **2D, code-first, agents build it, bots balance it** — a 2D framework (Phaser 4) with gameplay rules in a plain TypeScript module, or own Canvas 2D + TypeScript. Phaser saves writing a loader, input, audio and scenes; own Canvas removes every runtime dependency and lets the same drawing code render review sheets in Node.
- **Own Canvas 2D + TypeScript is reasonable when** sprite counts are moderate (Canvas 2D held 60 fps for a full 2D tower defense with baked textures in the source project), art is mostly drawn by code or baked, agents do the work, and the user does not plan to edit code. It is a poor choice when the user wants a visual editor, when the game needs a physics engine, tilemap editors or thousands of moving sprites, or when nobody will maintain hand-written engine code.
- **Sprite-heavy 2D, effects, particles** — PixiJS for rendering, your own thin game layer.
- **Jam, arcade, first game, tiny download** — Kaplay.
- **3D in the browser** — Three.js when agents write code and the scene is modest; Babylon.js for a full engine with physics and an inspector; PlayCanvas when an online editor matters; Godot (Compatibility renderer, WebGL 2) when the user wants an editor and accepts reduced visual features and a heavier download.
- **The user knows Unity or Godot already** — keep it, check the web export on the weakest phone in the pilot, and keep the rules in plain code (C# assembly without engine types; GDScript `RefCounted` classes) so they can be tested headless in that engine's runner.
- **The user wants to maintain the game alone without code** — Construct 3 or GDevelop; accept that agents edit less and that balance testing runs through the browser, not headless.
- **A hosted AI game builder** — only as a one-screen smoke test or a mood prototype, with a fallback stack picked before the first attempt (`ai-game-builders.md`).

## 5. Genre notes — where the advice differs

| Genre | What changes in the choice |
|---|---|
| Tower defense, strategy (Fog Watch, example, fictional) | Headless sim is mandatory (bots by player profile, win-rate bands). Fixed step 1/30 s is enough; paths and pads are data. Phaser 4 or own Canvas. |
| Platformer | Feel lives in the controller (coyote time, jump buffering, acceleration curves): a tuned character controller matters more than a physics engine. 60 Hz fixed step. Phaser (Arcade) or Godot. Headless bots are harder; record input replays with seeds instead. |
| Puzzle | Rules are discrete and tiny: any stack works, including DOM + CSS. A solver that runs headless verifies each level is solvable and counts moves. |
| Runner / arcade | Performance and input latency first; object pools; WebGL renderer (Pixi, Phaser, Kaplay). Seeded level generation so runs replay. |
| Idle / clicker | Mostly DOM UI; an engine may be unnecessary. Offline progress: elapsed time is an input to the sim (`advance(seconds)`), never read inside it. Save format and migrations are core. |
| Card / turn-based (deckbuilder, tactics) | The simulation is commands and events, no ticks; `step(ms)` is optional; time in the budget = turns × an estimated seconds per turn. Seeded shuffles so bots replay a run; DOM or any 2D stack renders cards well. |
| Narrative / visual novel | DOM text and layout over images; a dialogue runtime (inkjs, a Yarn Spinner JS port, or a Twine export — `engine-matrix.md` §1.1) instead of an engine. Deterministic story state (node, flags) plus a scripted smoke replaces the bots. Text fit at the smallest viewport dominates testing. |
| Roguelite | Seeded generation and replays; headless runs of many seeds; data-driven items. |
| 3D (any) | Polycount, texture memory and draw calls go into the performance budget now; image-to-3D or library assets must match the art bible; test the weakest phone in the pilot, not later. |

## 6. What to tell the user

One recommendation, the runner-up, and why — in the user's language, without jargon:

> Example (fictional, Fog Watch): "I recommend Phaser 4 with the game rules in a separate TypeScript file. Why: it already handles loading, touch input, sound and screens, which saves days; and with the rules separate, test bots can play thousands of nights without a browser to check the difficulty. Runner-up: our own small Canvas engine — lighter, but more to write. I'd confirm with a one-day gray-box of night 1 before we commit. OK?"
