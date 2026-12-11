// scene_clock.mjs - one continuous ambient clock for living backgrounds.
//
// Purpose
//   Part of the game-locations skill (web-game-studio plugin). Drop-in ES module for the
//   game: every living background reads time from ONE clock that starts at a random SAFE
//   phase once per session and never restarts when the player moves between screens.
//   This prevents "the same train in the same place in every cutscene" and lockstep
//   pulsing. An exact-loop mode exists only for capturing a seamless video.
//
// Usage in the game (browser or Node, no dependencies)
//   import { getSharedClock, SUGGESTED_PERIODS } from "./scene_clock.mjs";
//   const clock = getSharedClock({ safeStarts: [[0, 40], [55, 300]] }); // first call configures
//   const u = clock.phase(31);                        // 0..1 position in a 31 s cycle
//   const flare = clock.event("flare", 47, 0.25);     // irregular rare event, by hash of cycle index
//   if (flare.active) drawFlare(flare.u);
//   // capture mode for a seamless video only:
//   const cap = createSceneClock({ exactLoop: 60 }); cap.phase(20); // throws if 60/period is not whole
//
// Usage from the command line
//   node scene_clock.mjs --help
//   node scene_clock.mjs --self-test        # runs the built-in checks, exit 0 or 1
//
// Inputs   options object (see createSceneClock). No files, no network.
// Outputs  a clock object; the CLI prints test results.
// Dependencies  none (Node 18+ for the CLI).
// Exit codes (CLI)  0 ok, 1 a self-test failed, 2 bad usage.

export const SUGGESTED_PERIODS = [23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71];

// FNV-1a 32-bit hash of a string, mapped to [0, 1).
export function hash01(...parts) {
  const text = parts.join("|");
  let h = 0x811c9dc5;
  for (let i = 0; i < text.length; i++) {
    h ^= text.charCodeAt(i);
    h = Math.imul(h, 0x01000193) >>> 0;
  }
  return h / 4294967296;
}

function defaultNow() {
  if (typeof performance !== "undefined" && performance.now) return performance.now();
  return Date.now();
}

function pickSafeStart(random, windows) {
  const list = windows && windows.length ? windows : [[0, 3600]];
  const total = list.reduce((s, [a, b]) => s + Math.max(0, b - a), 0);
  if (total <= 0) throw new Error("scene_clock: safeStarts windows are empty");
  let x = random() * total;
  for (const [a, b] of list) {
    const len = Math.max(0, b - a);
    if (x < len) return a + x;
    x -= len;
  }
  return list[list.length - 1][1];
}

/**
 * Create a clock.
 * @param {object} [o]
 * @param {number} [o.seed=1]          seed for hashed events (keep per game, not per screen)
 * @param {() => number} [o.now]       milliseconds source (default performance.now)
 * @param {() => number} [o.random]    random source for the start phase (default Math.random)
 * @param {Array<[number, number]>} [o.safeStarts]  windows in seconds where starting looks right
 *                                     (no half-finished one-shot event, no two vehicles meeting)
 * @param {number} [o.startPhase]      fixed start in seconds (tests, screenshots); overrides safeStarts
 * @param {number} [o.exactLoop=0]     > 0 only for video capture: starts at 0 and requires every
 *                                     period to divide the loop exactly
 */
export function createSceneClock(o = {}) {
  const now = o.now || defaultNow;
  const random = o.random || Math.random;
  const seed = o.seed ?? 1;
  const exactLoop = o.exactLoop || 0;
  const offset = exactLoop ? 0 : (o.startPhase ?? pickSafeStart(random, o.safeStarts));
  let t0 = now();
  let pausedAt = null;

  function t() {
    const ref = pausedAt ?? now();
    return offset + (ref - t0) / 1000;
  }
  function check(period) {
    if (!(period > 0)) throw new Error("scene_clock: period must be > 0");
    if (exactLoop) {
      const k = exactLoop / period;
      if (Math.abs(k - Math.round(k)) > 1e-9) {
        throw new Error(`scene_clock: period ${period} s does not divide the exact loop ${exactLoop} s`);
      }
    }
  }
  return {
    seed,
    offset,
    exactLoop,
    t,
    /** 0..1 position inside a cycle of `period` seconds; `shift` desynchronises copies. */
    phase(period, shift = 0) {
      check(period);
      const x = (t() + shift) % period;
      return (x < 0 ? x + period : x) / period;
    },
    /** Index of the current cycle. */
    cycle(period, shift = 0) {
      check(period);
      return Math.floor((t() + shift) / period);
    },
    /** Irregular event: in each cycle it happens with `probability`, decided by hash. */
    event(name, period, probability, shift = 0) {
      const n = this.cycle(period, shift);
      const active = hash01(seed, name, n) < probability;
      return { active, cycle: n, u: this.phase(period, shift) };
    },
    /** Pause only when the whole game pauses (tab hidden); never per screen. */
    pause() { if (pausedAt === null) pausedAt = now(); },
    resume() {
      if (pausedAt !== null) { t0 += now() - pausedAt; pausedAt = null; }
    },
  };
}

let shared = null;
/** The one clock every living background uses. Options apply on the first call only. */
export function getSharedClock(o) {
  if (!shared) shared = createSceneClock(o);
  return shared;
}
/** For tests only. */
export function resetSharedClockForTests() { shared = null; }

// ---------------------------------------------------------------- CLI
function selfTest() {
  const results = [];
  const ok = (name, cond) => results.push([name, !!cond]);
  let ms = 0;
  const now = () => ms;

  const c = createSceneClock({ now, random: () => 0.5, safeStarts: [[0, 10], [100, 110]] });
  ok("safe start falls inside a window", (c.offset >= 0 && c.offset <= 10) || (c.offset >= 100 && c.offset <= 110));
  ok("random 0.5 over two 10 s windows lands at 100 s", Math.abs(c.offset - 100) < 1e-9);
  ms = 2500;
  ok("t advances in seconds", Math.abs(c.t() - 102.5) < 1e-9);
  ok("phase in [0,1)", c.phase(31) >= 0 && c.phase(31) < 1);
  c.pause(); ms = 9000; const frozen = c.t(); c.resume(); ms = 10000;
  ok("pause freezes time and resume continues", Math.abs(c.t() - (frozen + 1)) < 1e-9);

  const s1 = createSceneClock({ now, startPhase: 0, seed: 7 });
  const s2 = createSceneClock({ now, startPhase: 0, seed: 7 });
  const evs1 = [], evs2 = [];
  for (let n = 0; n < 50; n++) { evs1.push(hash01(7, "flare", n) < 0.3); evs2.push(hash01(7, "flare", n) < 0.3); }
  ok("hashed events are deterministic per seed", JSON.stringify(evs1) === JSON.stringify(evs2));
  const share = evs1.filter(Boolean).length / evs1.length;
  ok("hashed events are irregular, not all or none", share > 0.05 && share < 0.7);
  ok("event() returns active flag", typeof s1.event("flare", 47, 0.3).active === "boolean" && s2);

  const cap = createSceneClock({ now, exactLoop: 60 });
  ok("exact loop starts at 0", cap.offset === 0);
  let threw = false; try { cap.phase(7); } catch (e) { threw = true; }
  ok("exact loop rejects a period that does not divide it", threw);
  threw = false; try { cap.phase(20); } catch (e) { threw = true; }
  ok("exact loop accepts 20 s in a 60 s loop", !threw);

  resetSharedClockForTests();
  const a = getSharedClock({ now, startPhase: 5 });
  const b = getSharedClock({ now, startPhase: 999 });
  ok("shared clock is one object; later options are ignored", a === b && a.offset === 5);
  return results;
}

const isMain = typeof process !== "undefined" && Array.isArray(process.argv) && process.argv[1] &&
  import.meta.url.endsWith("/" + process.argv[1].split(/[\\/]/).pop());
if (isMain) {
  const arg = process.argv[2];
  if (arg === "--self-test") {
    const res = selfTest();
    let failed = 0;
    for (const [name, pass] of res) { console.log(`${pass ? "PASS" : "FAIL"} ${name}`); if (!pass) failed++; }
    console.log(failed ? `RESULT: FAIL (${failed})` : `RESULT: PASS (${res.length} checks)`);
    process.exit(failed ? 1 : 0);
  } else if (arg === "--help" || arg === "-h" || !arg) {
    console.log("scene_clock.mjs - one continuous ambient clock for living backgrounds.\n" +
      "Import it in the game: import { getSharedClock } from './scene_clock.mjs'.\n" +
      "CLI: node scene_clock.mjs --self-test   runs the built-in checks.");
    process.exit(0);
  } else {
    console.error(`scene_clock: unknown argument ${arg}; try --help`);
    process.exit(2);
  }
}
