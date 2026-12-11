# A pure, seeded, fixed-step simulation

Open this at step 6 (§6.5 of the contract) and before writing the first line of game rules. `fixture/sim.js` is a 120-line working example.

## 1. Why

Reproducible runs make bot balancing possible, make bugs repeatable and make tests run in seconds. In the source project one battle simulated in about 0.1 s headless; 200 runs per battle took 20–30 s on one thread, so five bot personalities (reference, no-upgrades, maximum, lazy, novice) × 200 runs per battle could rebalance the whole game in minutes — something no amount of hand play delivers. It only works if the rules never read the clock, never use unseeded randomness and never touch rendering.

## 2. The rules

1. **Pure.** Simulation and data files import nothing from view, UI, audio, DOM or the engine's scene graph. Checked by `scripts/sim_guard.py`.
2. **Seeded.** One PRNG created from the seed and passed in; never `Math.random`, `crypto.getRandomValues`, `randf()` without a seeded generator, `UnityEngine.Random`.
3. **Fixed step.** Time advances in whole steps of a constant length. 1/30 s is enough for a tower defense; use 1/60 s for fast action or tight platforming. The view interpolates between the previous and current state for smooth motion.
4. **No wall clock.** No `Date.now`, `performance.now`, `setTimeout` in the rules. Time is `tick × step`. Offline progress (idle games) passes elapsed seconds in as an argument: `sim.advance(seconds)`.
5. **Commands in, events out.** Player and bot actions are commands (`{type: "build", pad: 2}`) applied at the start of a step; the sim emits events (`spawn`, `kill`, `leak`, `win`) that the view and audio drain each frame.
6. **State for the view.** Everything the view needs for smooth motion (previous positions, timers, animation clocks) is in the state; `state()` returns a copy so the view can never change an outcome.
7. **One resolver per tuning value** (`difficultyFor(mode, level)`) used by the sim, the bots and the UI, with a test that the UI shows what the sim uses.
8. **Edge cases of every one-line rule are listed before coding.** "A new wave starts when the previous one is cleared" must say what happens to leaked enemies, summoned units, bosses and the last wave; one unhandled leak produced a wave that never ended. The agent decides reasonable cases, labels them "agent's decision — can be revisited", and raises economy-changing ones as open questions.

## 3. The API (code-first stacks)

```ts
createSim({ level, seed, bot }) => {
  step(): void                    // one fixed step; applies the bot's command first if a bot is set
  command(cmd): boolean           // player or test command; false if invalid
  drainEvents(): Event[]          // events since the last drain
  state(): State                  // a copy
  run(maxMs?): { won, livesLeft, timeMs }   // headless to the end (or maxMs)
}
```
Bots are functions of the state returning one command or nothing. Names describe player profiles (greedy, lazy, novice, reference, maximum) so `game-testing` can set target win-rate bands per profile.

## 4. The seeded PRNG

```js
function rng(seed) {             // mulberry32: 32-bit state, fast, good enough for games
  let a = seed >>> 0;
  return function () {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = Math.imul(a ^ (a >>> 15), a | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
```
Use separate streams for separate systems (spawn jitter, loot, AI choices) derived from the seed, so adding a random call in one system does not shift every other system's results.

## 5. The frame loop (view side)

```js
let acc = 0, last = 0;
function frame(now) {
  const dt = Math.min(250, now - (last || now)); last = now;   // clamp: a hidden tab must not fast-forward a battle
  acc += dt;
  let steps = 0;
  while (acc >= STEP_MS && steps < 5) { sim.step(); acc -= STEP_MS; steps++; }
  render(prevState, sim.state(), acc / STEP_MS);               // interpolate
  requestAnimationFrame(frame);
}
```
`requestAnimationFrame` stops in background tabs; the clamp and the step cap keep a returning tab from simulating minutes in one frame (general practice).

## 6. Numbers and determinism across browsers

General practice (not from the source project): `+ − × ÷` and `Math.sqrt` on doubles give identical results in every JavaScript engine; `Math.sin`, `Math.cos`, `Math.exp`, `Math.pow` with non-integer exponents and `Math.hypot` are not required to be exactly rounded and can differ between engines. Headless bots run in one engine (Node), so balance results are reproducible there; if replays or lockstep multiplayer must match across browsers, keep transcendental functions out of outcome-deciding code (lookup tables, integer or fixed-point math). The fixture computes distances with `Math.sqrt` for this reason.

Physics engines (Matter, Box2D ports, Havok, Rapier) are generally not deterministic across machines unless they say so explicitly; keep win/lose and economy rules outside the physics step when bots must reproduce them.

## 7. Checking it

```bash
python3 <game-engine>/scripts/sim_guard.py --root . --path game/src/sim --path game/src/data
node <game-engine>/scripts/sim_determinism.mjs --root . --sim game/src/sim/index.js --seeds 1,2,3 --bots greedy,lazy
```
The first finds banned calls by line; the second runs each seed × bot twice, traps `Math.random`, `Date.now` and `performance.now` during the run and compares results and final-state hashes. Balance bands, many-seed reports and per-profile win rates are `game-testing`'s (`../game-testing/scripts/balance_sim.mjs`).

## 8. Genre notes

- **Platformer:** the controller is the sim; record input replays (frame, buttons) with the seed so a "jump that failed" replays exactly. Bots are rarer; replays carry testing.
- **Puzzle:** the sim is the rule set; a headless solver proves every level solvable and records the minimum moves.
- **Idle / clicker:** big-number economy in the sim; `advance(seconds)` for offline time, capped; save after every purchase.
- **Narrative:** the "sim" is the story state (flags, variables); a headless walker visits every branch and reports unreachable lines.
- **3D action:** keep rules (health, damage, cooldowns, spawns) in the pure module; let the 3D scene and physics be the view.
