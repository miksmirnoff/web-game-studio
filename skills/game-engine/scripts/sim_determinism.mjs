#!/usr/bin/env node
/**
 * sim_determinism.mjs - prove that a game's simulation honors the architecture contract:
 * it runs headless in Node, gives the same result for the same seed every time, and never
 * touches Math.random or the wall clock while it runs.
 *
 * Purpose:  The contract in design/engine.md says the simulation is pure, seeded and fixed-step,
 *           so bots can balance it without a browser. This script checks that claim on a few
 *           seeds x bots before anyone builds balance tooling on top of it (balance runs with
 *           target bands are game-testing's ../game-testing/scripts/balance_sim.mjs).
 *
 * Usage:    node sim_determinism.mjs --root . --sim game/src/sim/index.js \
 *             [--level 1] [--seeds 1,2,3] [--bots greedy,lazy] [--repeat 2] [--max-ms 600000] [--cap-ok] \
 *             [--expect greedy=win,lazy=lose] [--json] [--out reviews/YYYY-MM-DD_sim-determinism.json]
 *           --cap-ok: reaching --max-ms is a normal end (endless runners, idle sims); the row notes
 *             "ended at --max-ms (cap-ok)" instead of failing. Same result and state hash across
 *             repeats is still required. Pick a --max-ms that covers the longest run you care about.
 *           Example against the plugin's fixture (from this skill's base directory):
 *             node scripts/sim_determinism.mjs --root fixture --sim sim.js --seeds 1,2,3 --bots greedy,lazy
 *
 * Inputs:   A JS module (ESM, CommonJS or a UMD classic script; .ts works where Node strips types)
 *           exporting createSim({level, seed, bot}) whose object has run(maxMs) -> {won, livesLeft,
 *           timeMs} and ideally state(); or a run({level, seed, bot}) function. A module that only
 *           sets a global is read from globalThis.<--global> (default FixtureSim).
 * Outputs:  A table (or JSON with --json / --out): seed, bot, won, livesLeft, timeMs, wall ms,
 *           repeat-equal, final-state hash, clock/random calls trapped during the run.
 * Deps:     Node 18+. No network, no browser.
 * Exit:     0 every run deterministic, no trapped calls, expectations met;
 *           1 a run differed between repeats, called Math.random/Date.now/performance.now,
 *             threw, hit --max-ms without ending (unless --cap-ok), or missed an --expect;
 *           2 bad arguments or the module could not be loaded / has no createSim or run.
 */
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { pathToFileURL } from "node:url";

const HELP = fs.readFileSync(new URL(import.meta.url)).toString().split("*/")[0];

function parseArgs(argv) {
  const a = { root: ".", level: "1", seeds: "1,2,3", bots: "greedy,lazy", repeat: 2, maxMs: 600000,
              json: false, global: "FixtureSim", expect: "", capOk: false };
  for (let i = 0; i < argv.length; i++) {
    const k = argv[i], v = argv[i + 1];
    const need = () => { if (v === undefined) throw new Error(`${k} needs a value`); i++; return v; };
    switch (k) {
      case "-h": case "--help": a.help = true; break;
      case "--root": a.root = need(); break;
      case "--sim": a.sim = need(); break;
      case "--level": a.level = need(); break;
      case "--seeds": a.seeds = need(); break;
      case "--bots": a.bots = need(); break;
      case "--repeat": a.repeat = Number(need()); break;
      case "--max-ms": a.maxMs = Number(need()); break;
      case "--cap-ok": a.capOk = true; break;
      case "--expect": a.expect = need(); break;
      case "--global": a.global = need(); break;
      case "--json": a.json = true; break;
      case "--out": a.out = need(); break;
      default: throw new Error(`unknown argument ${k}`);
    }
  }
  return a;
}

async function loadSim(file, globalName) {
  const mod = await import(pathToFileURL(file).href);
  const cands = [mod, mod.default, globalThis[globalName]].filter(Boolean);
  const api = cands.find((m) => typeof m.createSim === "function" || typeof m.run === "function");
  if (!api) throw new Error(`no createSim() or run() export in ${file} (nor globalThis.${globalName})`);
  return api;
}

function trapClocks() {
  const calls = { "Math.random": 0, "Date.now": 0, "performance.now": 0 };
  const orig = { r: Math.random, d: Date.now, p: globalThis.performance && performance.now.bind(performance) };
  Math.random = () => { calls["Math.random"]++; return orig.r(); };
  Date.now = () => { calls["Date.now"]++; return orig.d(); };
  if (orig.p) performance.now = () => { calls["performance.now"]++; return orig.p(); };
  return { calls, restore() { Math.random = orig.r; Date.now = orig.d; if (orig.p) performance.now = orig.p; } };
}

function oneRun(api, opts, maxMs) {
  const t0 = process.hrtime.bigint();
  const trap = trapClocks();
  let res, hash = null;
  try {
    if (typeof api.createSim === "function") {
      const sim = api.createSim(opts);
      res = sim.run(maxMs);
      if (typeof sim.state === "function") hash = crypto.createHash("sha256").update(JSON.stringify(sim.state())).digest("hex").slice(0, 12);
    } else {
      res = api.run(opts);
    }
  } finally {
    trap.restore();
  }
  const wallMs = Number(process.hrtime.bigint() - t0) / 1e6;
  return { res, hash, wallMs, trapped: Object.entries(trap.calls).filter(([, n]) => n > 0).map(([k, n]) => `${k}x${n}`) };
}

async function main() {
  let args;
  try { args = parseArgs(process.argv.slice(2)); } catch (e) { console.error(e.message); return 2; }
  if (args.help) { console.log(HELP.replace(/^#!.*\n\/\*\*\n/, "").replace(/^ \* ?/gm, "")); return 0; }
  if (!args.sim) { console.error("--sim is required (see --help)"); return 2; }
  if (!(args.repeat >= 2)) { console.error("--repeat must be 2 or more"); return 2; }
  const file = path.resolve(args.root, args.sim);
  if (!fs.existsSync(file)) { console.error(`not found: ${file}`); return 2; }
  let api;
  try { api = await loadSim(file, args.global); } catch (e) { console.error(`cannot load simulation: ${e.message}`); return 2; }

  const seeds = args.seeds.split(",").map((s) => Number(s.trim())).filter((n) => Number.isFinite(n));
  const bots = args.bots.split(",").map((s) => s.trim()).filter(Boolean);
  const level = /^\d+$/.test(args.level) ? Number(args.level) : args.level;
  const expect = Object.fromEntries(args.expect.split(",").filter(Boolean).map((p) => p.split("=").map((s) => s.trim())));
  const rows = [];
  let failed = false;
  for (const bot of bots) {
    for (const seed of seeds) {
      const row = { level, seed, bot, problems: [], notes: [] };
      try {
        const runs = [];
        for (let r = 0; r < args.repeat; r++) runs.push(oneRun(api, { level, seed, bot }, args.maxMs));
        const first = runs[0];
        Object.assign(row, first.res, { wallMs: Math.round(first.wallMs * 10) / 10, stateHash: first.hash });
        const same = runs.every((x) => JSON.stringify(x.res) === JSON.stringify(first.res) && x.hash === first.hash);
        row.deterministic = same;
        if (!same) row.problems.push("result differs between repeats");
        const trapped = [...new Set(runs.flatMap((x) => x.trapped))];
        if (trapped.length) row.problems.push(`called ${trapped.join(", ")} during the run`);
        if (first.res && typeof first.res.timeMs === "number" && first.res.timeMs >= args.maxMs) {
          if (args.capOk) row.notes.push("ended at --max-ms (cap-ok)");
          else row.problems.push("hit --max-ms without ending (endless game? add --cap-ok)");
        }
        if (!first.res || typeof first.res.won !== "boolean") row.problems.push("run() did not return {won, livesLeft, timeMs}");
        if (expect[bot] && first.res && (first.res.won ? "win" : "lose") !== expect[bot]) row.problems.push(`expected ${expect[bot]}`);
      } catch (e) {
        row.problems.push(`threw: ${e.message}`);
      }
      if (row.problems.length) failed = true;
      rows.push(row);
    }
  }
  const report = { sim: args.sim, verdict: failed ? "FAIL" : "PASS", repeat: args.repeat, capOk: args.capOk, rows };
  if (args.out) {
    const out = path.resolve(args.root, args.out);
    fs.mkdirSync(path.dirname(out), { recursive: true });
    fs.writeFileSync(out, JSON.stringify(report, null, 2) + "\n");
  }
  if (args.json) {
    console.log(JSON.stringify(report, null, 2));
  } else {
    console.log(`${report.verdict} - ${args.sim}: ${rows.length} runs x ${args.repeat} repeats`);
    console.log("bot        seed  won    lives  timeMs    wallMs  hash          problems / notes");
    for (const r of rows) {
      console.log(`${String(r.bot).padEnd(10)} ${String(r.seed).padStart(4)}  ${String(r.won ?? "-").padEnd(6)} ${String(r.livesLeft ?? "-").padStart(5)}  ${String(r.timeMs ?? "-").padStart(7)}  ${String(r.wallMs ?? "-").padStart(7)}  ${String(r.stateHash ?? "-").padEnd(12)}  ${r.problems.join("; ") || r.notes.join("; ") || "-"}`);
    }
  }
  return failed ? 1 : 0;
}

main().then((code) => process.exit(code), (e) => { console.error(e.stack || String(e)); process.exit(2); });
