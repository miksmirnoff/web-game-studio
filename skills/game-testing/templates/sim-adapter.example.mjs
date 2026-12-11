// game/tools/sim-adapter.mjs — adapter between the game's headless simulation and
// game-testing's balance_sim.mjs. Copy it into the game, then replace the STUB section with
// imports of the real simulation (see game-testing/references/sim-adapter.md).
//
// Contract: createSim({ level, seed, bot, difficulty, patch }) -> { run() } and
//           run() -> { won, livesLeft, timeMs, ...numeric extras }.
// Rules: deterministic (seeded random only, no Math.random, no Date.now), no DOM, no timers,
//        never mutate shared data (apply `patch` to a copy), a hard cap on simulated time.
// Personas: game-testing speaks of novice / average / expert; PERSONAS maps each to one of the
//        game's own bots and `personas` exports the names balance_sim may pass. Pass only those.
// Who writes it: game-build, when the game first has a simulation; game-testing checks it.
// Check: node <game-testing>/scripts/balance_sim.mjs check-adapter --root . --sim game/tools/sim-adapter.mjs

// ---- REAL GAME (uncomment and adapt) -------------------------------------------------
// import { createBattle } from "../src/sim/battle.js";   // pure rules, no rendering
// import { BOTS } from "../src/sim/bots/index.js";        // game bot name -> decide(state, rng)
// import data from "../src/data/balance.json" with { type: "json" };

export const levels = [1, 2, 3, 4, 5, 6];
// game-testing persona -> the game's bot. With the engine fixture: { novice: "lazy", average: "greedy", expert: "greedy" }.
const PERSONAS = { novice: "cautious", average: "steady", expert: "optimal" };
export const personas = Object.keys(PERSONAS);
// export const difficulties = ["easy", "normal", "hard"];

// Seeded random number generator (mulberry32). Use one for the game and one for the bot.
export function rng(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// ---- STUB: a toy model so the adapter runs before the real one is wired. Replace it. ----
const SKILL = { cautious: 0.6, steady: 0.85, optimal: 1.0 };   // the stub's own "bots"
const BASE = { enemyHp: 1.0, waves: 8, waveSeconds: 30, lives: 20 };

export function createSim({ level, seed, bot, difficulty = "normal", patch = null }) {
  const gameBot = PERSONAS[bot];
  if (!gameBot) throw new Error(`unknown persona ${bot} (exported: ${personas.join(", ")})`);
  const data = { ...BASE, ...(patch || {}) };            // a copy: never mutate BASE
  const diff = { easy: 0.8, normal: 1.0, hard: 1.2 }[difficulty] ?? 1.0;
  return {
    run() {
      const r = rng(seed * 1009 + level * 9176 + bot.length);
      let lives = data.lives, peak = 0, timeMs = 0, decisiveWave = 1, worst = Infinity;
      for (let w = 1; w <= data.waves; w++) {
        const threat = (0.55 + 0.1 * level + 0.04 * w) * data.enemyHp * diff;
        const defense = SKILL[gameBot] * (0.85 + 0.35 * r()) + 0.25;
        const margin = defense / threat;
        if (margin < worst) { worst = margin; decisiveWave = w; }
        if (margin < 1) lives -= Math.ceil((1 - margin) * 10);
        peak = Math.max(peak, 6 + w + level * 2);
        timeMs += data.waveSeconds * 1000;
        if (lives <= 0) return { won: false, livesLeft: 0, timeMs, peakEnemies: peak, decisiveWave, livesMax: data.lives };
      }
      return { won: true, livesLeft: lives, timeMs, peakEnemies: peak, decisiveWave, livesMax: data.lives };
    },
  };
}
