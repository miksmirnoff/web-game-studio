# The simulation adapter

`../scripts/balance_sim.mjs` runs any game whose rules can execute without rendering. It knows nothing about towers, platforms or cards; it loads one ES module — the adapter — and calls it thousands of times. The adapter lives in the user's project (`game/tools/sim-adapter.mjs`, written from `../templates/sim-adapter.example.mjs`). `game-build` creates it in the milestone where the game first has a simulation; `game-testing` checks it with `check-adapter` and creates it only if it is missing. `game-engine` defines the contract and its `fixture/sim.js` implements it directly.

A seeded fixed-step simulation with bots is required only when the genre pack says balance matters (real-time, tower defense, roguelite, arcade, puzzle with fail states). Otherwise the contract is deterministic state plus a scripted smoke, and there is no adapter (§5).

## 1. Contract

```js
// game/tools/sim-adapter.mjs
export const levels = [1, 2, 3, 4, 5, 6];                 // optional: default for --levels
// game-testing's persona names → the game's own bots (the fixture's are "lazy" and "greedy")
const PERSONAS = { novice: "lazy", average: "greedy", expert: "greedy" };
export const personas = Object.keys(PERSONAS);               // the names --personas may use
export const difficulties = ["easy", "normal", "hard"];    // optional: default for --difficulties

export function createSim({ level, seed, bot, difficulty, patch }) {
  // build a fresh, isolated game state; no DOM, no timers, no network, no shared mutable globals
  return {
    run() {                       // may be async
      // step the fixed-step simulation until win or loss; the persona `bot` makes the decisions
      return { won, livesLeft, timeMs /* simulated time */, ...extras };
    },
  };
}
```

- `bot` is the persona name from `personas`; the adapter translates it (`PERSONAS[bot]`) into the game's bot. Pass only personas the adapter exports: `--personas` and `check-adapter --persona` refuse others with exit 2. `difficulty` and `patch` are passed only when the run uses them.
- `patch` is a plain object of data overrides for lab experiments (`--patch file.json`, `--sweep key=…`). Apply it to a deep copy of the game data inside `createSim`; never mutate the shared data module.
- Extras: any finite number (`peakEnemies`, `decisiveWave`, `leaks`, `score`, `livesMax`) is reported per cell as mean, p10, p50 and p90 (a band reads one with `extras.<name>.p50`; plain `extras.<name>` is the mean); an object of numbers (`damageShare: {towers, hero}`) is reported per key. Strings and arrays are ignored, except the field named by `--group-by` (a string, number, boolean or array of strings, e.g. `pick: "card-17"` or `relics: ["a", "b"]`): runs are grouped by it and the report gives win rate and lives per value (roguelite pick-vs-skip, `genre-packs/roguelite.md`). Report `livesMax` so the binary-outcome check knows what "perfect" means.
- Time: `timeMs` is simulated time. A turn-based or card game reports turns × an estimated seconds per turn × 1000, and says the estimate in the report.
- Determinism: the same `{level, seed, bot, difficulty, patch}` must give byte-identical results. Use a seeded generator (e.g. mulberry32 from the seed) for every random choice, including the bot's; never `Math.random()` or wall-clock time. `check-adapter` and the start of every run verify this and stop with exit 3 otherwise.
- Speed: well under a second per run. A run that never ends hangs its worker; add a hard cap (e.g. 30 simulated minutes → loss with `timeout: 1`).

## 2. Check it

```sh
node <skill-base>/scripts/balance_sim.mjs check-adapter --root . --sim game/tools/sim-adapter.mjs
node <skill-base>/scripts/balance_sim.mjs run --root . --sim game/tools/sim-adapter.mjs --quick --levels 1
```
`check-adapter` uses the first exported persona unless `--persona` names another exported one. Prove that `patch` reaches the rules before any lab work: one `--sweep` over a value that must matter; "sweep had no effect" means the adapter ignores `patch`. The engine fixture ignores `patch` and `difficulty` (it is a contract demo, not a tunable game).
Then read a few per-run logs of each persona (have the adapter write them when an env var such as `SIM_LOG=1` is set) before trusting any number.

## 3. Personas live in the game, not in the script

The bots use the game's own rules API (place, upgrade, call wave, use ability) and decide every simulated tick or every N ms of simulated time. Keep them in `game/src/sim/bots/` (or the engine's equivalent) with their own tests, because a bot bug looks exactly like a balance problem. Parameters for the novice come from watched play (`difficulty.md` §4).

## 4. Stacks other than plain JavaScript

General practice (not from the source project):
- **TypeScript**: bundle the sim entry for Node (`npx esbuild game/src/sim/headless.ts --bundle --platform=node --format=esm --outfile=game/tools/sim-bundle.mjs`) and re-export `createSim` from the adapter.
- **Engines with a separable logic layer** (Phaser, PixiJS, Kaplay, Excalibur with rules in plain modules): import the rules modules only; never boot the renderer. If rules live in scene classes, extract them first — that is a `game-build` task and worth it.
- **Godot, Unity, Defold or editor-based engines**: run the engine headless from the adapter (`child_process.spawnSync` of the engine's command-line or server build with `--level --seed --bot` arguments that prints one JSON line), or port the rules to a small JS model used only for balance. The second option drifts; re-validate it against real play after each rule change.
- **Physics-driven games** (platformers, arcade): determinism needs a fixed timestep and no frame-time-dependent code paths; replay recorded inputs instead of writing smart bots (`genre-packs/platformer.md`).

## 5. No headless entry yet

Say so in STATUS, ask `game-build` to separate the simulation (a pure data + rules core shared by browser and Node, drawing as a pure function of state and time), and meanwhile measure difficulty by human play only, labeled `[not checked]` for bots.
