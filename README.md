# web-game-studio

Make a browser game with Claude, from the first idea to a released game.

You make the decisions; Claude proposes, builds, tests and keeps the project journal. The plugin turns that into stage-by-stage procedures with scripts, and it always stops for your yes before money is spent, a decision is locked, a feature is added, a build is deployed or anything is published. It works for developers and for people who have never written code.

## What is inside

- **18 skills** — a conductor, `game-studio`, and 17 stage skills.
- **7 review agents** — independent checks that report and never edit.
- **Scripts in Python and Node.** They scaffold the project, check the journal, build and lint prompts from the locked canon, make review pages and contact sheets, measure and export audio, check simulation determinism and balance, walk every screen at every viewport, diff screenshots, probe the UI, smoke-test builds, run one pre-deploy gate, fingerprint builds, probe performance and watch for GPU loss in Safari.
- **A fixture game** in `skills/game-engine/fixture/`, so every browser script can be tried before your own game exists.

| Stage | Skill | What it produces |
|---|---|---|
| Start, resume, route | `game-studio` | Kickoff, project scaffold, environment check, stage status, the shared rules and gates |
| Memory | `game-journal` | `docs/STATUS.md` that any new session resumes from, decisions with your words, taste, glossary, handoffs |
| Goal | `game-goal-metrics` | Why the game exists and how success is measured; tracked links; brand lines |
| Idea | `game-idea` | A one-page concept: genre and core loop, story seed, characters, setting, mood, target player, scope; the Core Lock |
| Story | `game-story` | The story frame: stakes, arc, chapters or levels, cutscene beats, branches if the game has choices |
| Look | `game-art-direction` | Style frames, the art bible with canon blocks, the asset plan (what is drawn by code, what is generated, what it costs) |
| Generation | `game-asset-generation` | Provider setup, prompting guides per model, spend protocol, generation log, review pages |
| Cast | `game-characters` | Character sheets and canon, kept consistent across every later image |
| Places | `game-locations` | Map schematics, backgrounds, living scenes |
| Things | `game-items` | Weapons, towers, rewards, icons, UI slots |
| Sound | `game-audio` | Audio plan, SFX and music runs, loops, listening rounds, web export |
| Screens | `game-ux-ui` | UI spec, viewport matrix, letter case, accessibility, UX audits |
| Technology | `game-engine` | Engine choice, architecture contract, debug contract, the fixture game |
| Building | `game-build` | The playable game from the approved concepts; asset pipeline; the vertical slice |
| Testing | `game-testing` | Difficulty (headless simulation with player personas), functionality (viewport walks, visual diffs), clarity (first-time-player walkthroughs and real playtests) |
| Words | `game-writing` | Dialogue and UI copy in natural human language, string tables, checks for machine-sounding text |
| Speed | `game-performance` | Budgets, real-GPU measurements, loading screens, Safari GPU-loss recovery |
| Release | `game-release` | Hosting, the READY / NOT READY gate, byte-identical deploys, rollbacks, store pages |

## How a project goes

1. Idea → a one-page concept; genre, camera, core loop and scope are locked before any paid art.
2. Story frame and the look → style frames you approve at real game size.
3. Engine and asset plan → what is drawn by code, what is generated, what it costs.
4. Content for a first playable slice → characters, places, items, sounds, screens.
5. Vertical slice → you play one full level before anything is polished or balanced.
6. Production → the rest of the content, the script, testing, speed.
7. Release → one check that ends READY or NOT READY, then a deploy only on your yes.

The order bends to the genre: a narrative game writes its script early, a puzzle or arcade game may skip the story frame.

## Where it always stops for your yes

| Gate | When |
|---|---|
| `GATE-LOCK` | The Core Lock at the end of the idea stage, and any later change to it |
| `GATE-SPEND` | Before every paid generation: the probe first, then each batch, within the caps you set |
| `GATE-STYLE` | Before generating a batch in a new style or asset class |
| `GATE-SLICE` | Before testing fan-outs, balance work or polish: you have played the slice yourself |
| `GATE-SCOPE` | Adding or cutting a mechanic, mode, screen or content you did not ask for |
| `GATE-WAVE` | Before more than three parallel agents or a multi-hour automated run |
| `GATE-BASELINE` | Accepting new screenshots as the visual baseline |
| `GATE-DEPLOY` | Every deploy and every rollback, for that exact build |
| `GATE-OUTWARD` | Anything published, posted or sent: store pages, posts, emails |

Smaller decisions — the story frame, the art bible text, the audio plan, the UI spec — are decision checkpoints: Claude shows them, waits for your answer and records your words.

## Install

This repository is a Claude Code plugin marketplace with one plugin. Add the marketplace, then install the plugin:

```bash
claude plugin marketplace add miksmirnoff/web-game-studio
```

```bash
claude plugin install web-game-studio@web-game-studio
```

Then start a new Claude Code session, or run `/reload-plugins` in an open one. Inside a session the same commands work as `/plugin marketplace add miksmirnoff/web-game-studio` and `/plugin install web-game-studio@web-game-studio`.

To update later, run `claude plugin update web-game-studio@web-game-studio` and restart Claude Code. Automatic updates are off by default for marketplaces like this one; you can turn them on in `/plugin`, under Marketplaces.

To try it without installing, clone the repository and start Claude Code with `claude --plugin-dir <path-to-the-clone>`.

### Codex

Codex reads the same marketplace file. Add it:

```bash
codex plugin marketplace add miksmirnoff/web-game-studio
```

Then run `codex`, type `/plugins`, open the `web-game-studio` marketplace and install `web-game-studio`; start a new session to use the skills. To update later, run `codex plugin marketplace upgrade web-game-studio`. Codex uses the skills; the review agents in `agents/` are Claude Code subagents.

## First run

Open an empty folder and say what you want, for example "I want to make a small browser puzzle game about growing glowing mushrooms in a night forest". In any language: the agent talks to you in yours. `game-studio` starts the kickoff:
- a short stage map;
- two small batches of questions: how hands-on you want to be, which accounts and keys you have, spending caps, usage limits, the language of your documents;
- an environment check;
- the project scaffold.

After that, any new session starts by reading `docs/STATUS.md` and continues where the last one stopped.

## Requirements

- Python 3.9 or newer with Pillow, for most scripts.
- Node.js 18 or newer, for the browser and simulation scripts.
- Playwright, as a dev dependency of your game: `cd game && npm i -D playwright && npx playwright install chromium webkit`.
- ffmpeg, for audio.
- git, recommended. Without it, the journal keeps a reverse-patch rollback kit.

The kickoff runs `skills/game-studio/scripts/env_check.py` (read-only, no network). It says in plain words what is present, what is missing, what each tool is for and how to install it, and it installs nothing without your yes.

## Models and money

- **Images and video:** Higgsfield (one CLI for several models), Nano Banana / Gemini image, GPT Image, Seedream, FLUX, Kling and Seedance video, pixel-art models, image-to-3D services, and local ComfyUI.
- **Sound:** ElevenLabs sound effects and music, Stable Audio, and procedural SFX with jsfxr or ZzFX.
- **Guides:** each model has a prompting guide in `skills/game-asset-generation/references/prompting/`, with links to the official documentation. Prices and model names drift: the guides are dated and say how to check them live.
- **Spending:** every paid run starts with one probe and an estimate from the measured price. Batches run under the caps you set in `docs/BUDGET.md`.
- **API keys:** read from environment variables, never printed, logged or stored.

**No budget?** Every asset type has a free route next to the paid default:
- art drawn by code;
- CC0 asset packs, with their licenses recorded;
- for 3D games, CC0 model packs or simple shapes built in code;
- local models, if your machine can run them;
- procedural sound effects;
- CC0 or CC-BY music, with attribution recorded;
- free hosting on itch.io or GitHub Pages.

## Your project

The scaffold creates:

```
docs/      STATUS, DECISIONS, BUDGET, TASTE, GLOSSARY, CHANGELOG, RELEASES, generation-log.jsonl
design/    concept, story, art bible, asset plan, characters, locations, items, audio plan, UI spec, viewports, engine, build brief, script
art/       style frames, sheets, review pages, approved images
audio/     raw takes, listening pages, approved files
game/      the game itself, its tests and tools
reviews/   dated reports from checks, audits and playtests
```

## The example game

Examples across the skills use **Fog Watch**, a fictional cozy tower defense: Maren, the lighthouse keeper, and Pip, her robot gull, defend the harbor town of Saltmere from fog creatures over six nights. It is only an example. The skills tell the agent never to copy it into your documents.

## Where the rules come from

The plugin is built from the experience of making **[Startup Defense](https://games.4dev.com/startup_defense/)**, a 2D browser tower-defense game by **[4dev.com](https://4dev.com)**. Five weeks of making a real game with Claude Code produced its pivots, mistakes and fixes, and they became these procedures, gates and scripts. Where a section adds general game-development practice rather than that project's experience, it says so. Genres other than tower defense get general-practice testing packs: narrative, puzzle, roguelite, platformer, runner and idle.

## Authors

**Startup Defense** — play it at [games.4dev.com/startup_defense](https://games.4dev.com/startup_defense/). Made solo, with AI, by **Mike Smirnov**, Head of Marketing at 4dev.com:

- Claude Code — code and effects;
- Higgsfield AI — concept art;
- ElevenLabs — music and sound design.

**web-game-studio** — by Mike Smirnov (4dev.com), built with Claude Code from the history of making Startup Defense.

Mike on LinkedIn: [linkedin.com/in/miksmirnoff](https://www.linkedin.com/in/miksmirnoff/).

## License

MIT — see `LICENSE`.
