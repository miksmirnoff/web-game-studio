#!/usr/bin/env node
/**
 * balance_sim.mjs — headless difficulty measurement: seeds × personas × levels against written bands.
 *
 * Purpose:  Run the game's real simulation without rendering, many seeded times per
 *           level × persona (× difficulty × variant), and judge every cell against the
 *           win-rate bands written before tuning. Also compares two runs (before → after)
 *           and sweeps one parameter to find the cliff. Costs CPU only, no model usage.
 *
 * Usage:
 *   nice -n 15 node balance_sim.mjs run --root . --sim game/tools/sim-adapter.mjs \
 *       [--levels 1-6] [--personas novice,average,expert] [--difficulties normal,hard] \
 *       [--runs 200 | --quick] [--seed-start 1] [--targets design/balance-targets.json] \
 *       [--patch path/to/patch.json] [--sweep enemyHp=1.0:1.4:0.05 [--harder higher|lower]] \
 *       [--group-by pick] [--workers 4] [--label pass-3] [--out reviews/YYYY-MM-DD_balance-pass-3] \
 *       [--no-determinism-check]
 *   node balance_sim.mjs compare --root . <before.json> <after.json> [--out reviews/…/compare.md]
 *   node balance_sim.mjs check-adapter --root . --sim game/tools/sim-adapter.mjs [--level 1] [--persona P]
 *     (--persona only with a name the adapter exports in `personas`; default: the first one;
 *     it also lists the result's string, boolean and array fields as "categorical", for --group-by)
 *
 * Adapter (an ES module, path given by --sim; game-engine's fixture/sim.js implements it):
 *   export function createSim({ level, seed, bot, difficulty, patch }) -> { run() }
 *     run() returns (or resolves to) { won: boolean, livesLeft: number, timeMs: number, ...extras }
 *     extras: any numeric field (peakEnemies, decisiveWave, leaks, score, livesMax) is reported as
 *             mean, p10, p50 and p90; an object of numbers (e.g. damageShare: {towers: 0.7, hero: 0.3})
 *             is reported per key.
 *     bot is the persona name string; difficulty and patch are passed only when given.
 *     A game without real time (turn-based, cards) reports timeMs = turns × an estimated
 *     seconds per turn × 1000. A sim that ignores patch makes every --sweep value identical:
 *     the report then says "sweep had no effect" and picks nothing.
 *   Optional exports: levels (array), personas (array of names: game-testing's novice /
 *     average / expert mapped to the game's bots, see references/sim-adapter.md), difficulties.
 *   --group-by <field>: run() may also return a categorical field (a string, number, boolean or
 *     an array of strings, e.g. the card picked, the relics taken); runs are grouped by it per
 *     cell and the report gives win rate and lives per value (arrays: with vs without each
 *     value). Groups under 30 runs are marked "too few".
 *   The sim must be pure and deterministic: same {level, seed, bot, difficulty, patch} -> same result.
 *
 * Targets file (JSON, see templates/balance-targets.example.json):
 *   { "source": "agent-proposed" | "user", "decision": "D-012",
 *     "bands": [ { "persona": "novice", "level": 1, "difficulty": "normal", "metric": "winRate",
 *                  "min": 0.85, "max": 1.0, "source": "agent-proposed" } ] }
 *   level may be a number, "2-6" or "*"; metric: winRate | win3 | timeMin | extras.<name>[.mean|.p10|.p50|.p90]
 *   (default mean). With --targets, an unknown .<stat> is refused (exit 2) before the workers start.
 *
 * Inputs:   the adapter module, optional targets JSON, optional patch JSON.
 * Outputs:  <out>/balance.json (deterministic: no timestamps), <out>/balance.md (verdict first);
 *           compare: a Markdown before → after table (stdout or --out).
 * Deps:     Node 18+, standard library only (worker_threads for --workers > 1).
 * Exit:     0 every band passes (or no targets file); 1 a band fails; 2 bad arguments or files,
 *           or a targets file none of whose bands matches the personas/levels run;
 *           3 the adapter throws, is missing exports or is not deterministic.
 * Notes:    Pure CPU. Run under `nice -n 15`. One run should take well under a second; a sim
 *           that loops forever hangs its worker — test the adapter with check-adapter first.
 */
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { Worker, isMainThread, parentPort, workerData } from "node:worker_threads";

const HELP = `balance_sim.mjs — headless difficulty measurement (see the header of this file).
Commands:
  run            --sim <adapter.mjs> [--levels 1-6] [--personas a,b] [--difficulties x,y] [--runs 200|--quick]
                 [--seed-start 1] [--targets file.json] [--patch file.json] [--sweep key=start:end:step]
                 [--harder higher|lower] [--group-by field] [--workers N] [--label name] [--out dir] [--root .]
                 [--no-determinism-check]
  compare        <before.json> <after.json> [--out file.md] [--root .]
  check-adapter  --sim <adapter.mjs> [--level L] [--persona P (one the adapter exports)] [--root .]
Exit: 0 bands pass · 1 a band fails · 2 bad arguments · 3 adapter error or non-determinism.`;

// ---------- worker side ----------
async function workerMain() {
  const mod = await import(pathToFileURL(workerData.sim).href);
  parentPort.on("message", async (msg) => {
    if (msg.type === "stop") { process.exit(0); }
    const out = [];
    for (const t of msg.tasks) out.push(await runOne(mod, t));
    parentPort.postMessage({ type: "done", results: out });
  });
  parentPort.postMessage({ type: "ready" });
}

async function runOne(mod, t) {
  const opts = { level: t.level, seed: t.seed, bot: t.persona };
  if (t.difficulty !== null && t.difficulty !== undefined) opts.difficulty = t.difficulty;
  if (t.patch) opts.patch = t.patch;
  try {
    const sim = await mod.createSim(opts);
    const r = await sim.run();
    if (!r || typeof r.won !== "boolean") throw new Error("run() must return {won: boolean, livesLeft, timeMs}");
    return { key: t.key, seed: t.seed, result: sanitize(r, t.groupBy), ...(t.raw ? { raw: r } : {}) };
  } catch (e) {
    return { key: t.key, seed: t.seed, error: String((e && e.message) || e).slice(0, 200) };
  }
}

function sanitize(r, groupBy) {
  const o = { won: r.won, livesLeft: Number(r.livesLeft ?? 0), timeMs: Number(r.timeMs ?? 0) };
  if (groupBy) {
    const g = r[groupBy];
    o.__group = Array.isArray(g) ? [...new Set(g.map(String))].sort() : g === undefined || g === null ? "(none)" : String(g);
  }
  for (const [k, v] of Object.entries(r)) {
    if (k in o || k === groupBy) continue;
    if (typeof v === "number" && Number.isFinite(v)) o[k] = v;
    else if (v && typeof v === "object" && !Array.isArray(v)) {
      const inner = {};
      for (const [ik, iv] of Object.entries(v)) if (typeof iv === "number" && Number.isFinite(iv)) inner[ik] = iv;
      if (Object.keys(inner).length) o[k] = inner;
    }
  }
  return o;
}

// ---------- argument parsing ----------
function parseArgs(argv) {
  const a = { _: [], runs: 200, seedStart: 1, harder: "higher", determinismCheck: true, root: "." };
  for (let i = 0; i < argv.length; i++) {
    const k = argv[i];
    const v = argv[i + 1];
    const need = () => { if (v === undefined) throw new Error(`${k} needs a value`); i++; return v; };
    switch (k) {
      case "-h": case "--help": a.help = true; break;
      case "--root": a.root = need(); break;
      case "--sim": a.sim = need(); break;
      case "--levels": a.levels = need(); break;
      case "--level": a.level = need(); break;
      case "--personas": a.personas = need(); break;
      case "--persona": a.persona = need(); break;
      case "--difficulties": a.difficulties = need(); break;
      case "--runs": a.runs = Number(need()); break;
      case "--quick": a.runs = 30; a.quick = true; break;
      case "--seed-start": a.seedStart = Number(need()); break;
      case "--targets": a.targets = need(); break;
      case "--patch": a.patch = need(); break;
      case "--sweep": a.sweep = need(); break;
      case "--harder": a.harder = need(); break;
      case "--workers": a.workers = Number(need()); break;
      case "--label": a.label = need(); break;
      case "--out": a.out = need(); break;
      case "--no-determinism-check": a.determinismCheck = false; break;
      case "--group-by": a.groupBy = need(); break;
      default:
        if (k.startsWith("--")) throw new Error(`unknown option ${k}`);
        a._.push(k);
    }
  }
  return a;
}

function parseList(s) {
  if (s === undefined || s === null || s === "") return null;
  const out = [];
  for (const part of String(s).split(",").map((x) => x.trim()).filter(Boolean)) {
    const m = part.match(/^(-?\d+)-(-?\d+)$/);
    if (m) { for (let n = Number(m[1]); n <= Number(m[2]); n++) out.push(n); }
    else out.push(/^-?\d+$/.test(part) ? Number(part) : part);
  }
  return out;
}

function parseSweep(s, harder) {
  const m = String(s).match(/^([A-Za-z_][\w.]*)=(-?[\d.]+):(-?[\d.]+):([\d.]+)$/);
  if (!m) throw new Error("--sweep must look like key=start:end:step, e.g. enemyHp=1.0:1.4:0.05");
  const [, key, a, b, st] = m;
  const start = Number(a), end = Number(b), step = Number(st);
  if (!(step > 0) || end < start) throw new Error("--sweep needs start <= end and step > 0");
  const values = [];
  for (let i = 0; ; i++) {
    const v = Math.round((start + i * step) * 1e6) / 1e6;
    if (v > end + 1e-9) break;
    values.push(v);
    if (values.length > 200) throw new Error("--sweep would produce more than 200 values");
  }
  if (!["higher", "lower"].includes(harder)) throw new Error("--harder must be higher or lower");
  return { key, values, harder };
}

function setDeep(obj, dotted, value) {
  const parts = dotted.split(".");
  let o = obj;
  for (let i = 0; i < parts.length - 1; i++) { o[parts[i]] = o[parts[i]] && typeof o[parts[i]] === "object" ? o[parts[i]] : {}; o = o[parts[i]]; }
  o[parts[parts.length - 1]] = value;
  return obj;
}

// ---------- statistics ----------
const r3 = (x) => Math.round(x * 1000) / 1000;
const r1 = (x) => Math.round(x * 10) / 10;
function pct(sorted, p) {
  if (!sorted.length) return null;
  const idx = Math.min(sorted.length - 1, Math.max(0, Math.ceil(p * sorted.length) - 1));
  return sorted[idx];
}

function aggregate(cellMeta, entries) {
  entries.sort((x, y) => x.seed - y.seed);
  const ok = entries.filter((e) => e.result);
  const errs = entries.filter((e) => e.error);
  const n = ok.length;
  const wins = ok.filter((e) => e.result.won).length;
  const p = n ? wins / n : 0;
  const times = ok.map((e) => e.result.timeMs / 60000).sort((x, y) => x - y);
  const lives = ok.map((e) => e.result.livesLeft).sort((x, y) => x - y);
  const extras = {};
  const sums = {};
  for (const e of ok) {
    for (const [k, v] of Object.entries(e.result)) {
      if (["won", "livesLeft", "timeMs", "__group"].includes(k)) continue;
      if (typeof v === "number") { (sums[k] ||= []).push(v); }
      else for (const [ik, iv] of Object.entries(v)) { (sums[`${k}.${ik}`] ||= []).push(iv); }
    }
  }
  for (const [k, arr] of Object.entries(sums).sort()) {
    const s = [...arr].sort((x, y) => x - y);
    extras[k] = { mean: r3(arr.reduce((a, b) => a + b, 0) / arr.length), p10: r3(pct(s, 0.1)), p50: r3(pct(s, 0.5)), p90: r3(pct(s, 0.9)) };
  }
  return {
    ...cellMeta,
    runs: entries.length,
    ok: n,
    wins,
    winRate: r3(p),
    ci95: r3(n ? 1.96 * Math.sqrt((p * (1 - p)) / n) : 0),
    win3: r3(1 - Math.pow(1 - p, 3)),
    timeMin: { mean: r3(n ? times.reduce((a, b) => a + b, 0) / n : 0), p50: r3(pct(times, 0.5) ?? 0), p90: r3(pct(times, 0.9) ?? 0) },
    livesLeft: { mean: r3(n ? lives.reduce((a, b) => a + b, 0) / n : 0), p10: pct(lives, 0.1) ?? 0, max: lives.length ? lives[lives.length - 1] : 0 },
    livesMaxReported: sums.livesMax ? Math.max(...sums.livesMax) : null,
    extras,
    errors: errs.length,
    errorSamples: [...new Set(errs.map((e) => e.error))].slice(0, 3),
    ...(ok.some((e) => "__group" in e.result) ? { groups: groupStats(ok) } : {}),
    _pairs: ok.map((e) => [e.result.won, e.result.livesLeft]),
  };
}

// --group-by: win rate and lives per value; for array fields, runs with vs without each value.
function groupStats(ok) {
  const st = (list) => ({ runs: list.length, winRate: r3(list.length ? list.filter((e) => e.result.won).length / list.length : 0), livesMean: r3(list.length ? list.reduce((s, e) => s + e.result.livesLeft, 0) / list.length : 0) });
  const isArray = ok.some((e) => Array.isArray(e.result.__group));
  const values = [...new Set(ok.flatMap((e) => (Array.isArray(e.result.__group) ? e.result.__group : [e.result.__group])))].sort();
  return values.map((v) => {
    const has = (e) => (Array.isArray(e.result.__group) ? e.result.__group.includes(v) : e.result.__group === v);
    const g = { value: v, ...st(ok.filter(has)) };
    if (isArray) g.without = st(ok.filter((e) => !has(e)));
    return g;
  });
}

function outcomeSplit(cells) {
  // Per level (and variant/difficulty), the "full" lives value is the max reported or observed.
  const fullBy = new Map();
  for (const c of cells) {
    const k = `${c.variant}|${c.difficulty}|${c.level}`;
    const full = c.livesMaxReported ?? c.livesLeft.max;
    fullBy.set(k, Math.max(fullBy.get(k) ?? 0, full));
  }
  for (const c of cells) {
    const full = fullBy.get(`${c.variant}|${c.difficulty}|${c.level}`);
    let loss = 0, perfect = 0, middle = 0;
    c._pairs.forEach(([won, l]) => {
      if (!won) loss++;
      else if (full > 0 && l >= full) perfect++;
      else middle++;
    });
    const n = c.ok || 1;
    c.outcomes = { loss: r3(loss / n), damaged: r3(middle / n), perfect: r3(perfect / n), fullLives: full };
    c.binary = c.ok >= 10 && loss / n >= 0.1 && perfect / n >= 0.1 && middle / n < 0.1;
    delete c._pairs; delete c.livesMaxReported;
  }
}

function findCliffs(cells) {
  const out = [];
  const groups = new Map();
  for (const c of cells) {
    const k = `${c.variant}|${c.difficulty}|${c.persona}`;
    if (!groups.has(k)) groups.set(k, []);
    groups.get(k).push(c);
  }
  for (const list of groups.values()) {
    const sorted = [...list].filter((c) => c.ok > 0).sort((a, b) => cmpLevel(a.level, b.level));   // cells where every run failed are not 0%
    for (let i = 1; i < sorted.length; i++) {
      const drop = sorted[i - 1].winRate - sorted[i].winRate;
      if (drop > 0.25) out.push({ variant: sorted[i].variant, difficulty: sorted[i].difficulty, persona: sorted[i].persona, from: sorted[i - 1].level, to: sorted[i].level, drop: r3(drop) });
    }
  }
  return out;
}

function cmpLevel(a, b) {
  if (typeof a === "number" && typeof b === "number") return a - b;
  return String(a).localeCompare(String(b), "en", { numeric: true });
}

function levelMatches(spec, level) {
  if (spec === undefined || spec === null || spec === "*") return true;
  if (typeof spec === "number") return level === spec;
  const m = String(spec).match(/^(-?\d+)-(-?\d+)$/);
  if (m && typeof level === "number") return level >= Number(m[1]) && level <= Number(m[2]);
  return String(spec) === String(level);
}

function metricOf(cell, metric) {
  if (!metric || metric === "winRate") return cell.winRate;
  if (metric === "win3") return cell.win3;
  if (metric === "timeMin") return cell.timeMin.mean;
  if (metric.startsWith("extras.")) {
    const name = metric.slice(7);
    if (cell.extras[name]) return cell.extras[name].mean;
    const i = name.lastIndexOf(".");
    const e = i > 0 ? cell.extras[name.slice(0, i)] : null;
    return e && EXTRA_STATS.includes(name.slice(i + 1)) ? e[name.slice(i + 1)] : null;
  }
  return null;
}
const EXTRA_STATS = ["mean", "p10", "p50", "p90"];
// A band on extras.<name>.<stat> with a stat other than mean|p10|p50|p90 is a usage error (exit 2).
function checkExtraMetrics(cells, targets) {
  const keys = new Set(cells.flatMap((c) => Object.keys(c.extras)));
  for (const b of (targets && targets.bands) || []) {
    const m = b.metric || "";
    if (!m.startsWith("extras.") || keys.has(m.slice(7))) continue;
    const name = m.slice(7), i = name.lastIndexOf(".");
    if (i > 0 && keys.has(name.slice(0, i)) && !EXTRA_STATS.includes(name.slice(i + 1)))
      throw Object.assign(new Error(`band metric ${m}: unknown statistic "${name.slice(i + 1)}" (use extras.${name.slice(0, i)}[.mean|.p10|.p50|.p90])`), { code: 2 });
  }
}

function checkBands(cells, targets) {
  const rows = [];
  if (!targets) return rows;
  for (const b of targets.bands || []) {
    const matching = cells.filter((c) =>
      (b.persona === undefined || b.persona === "*" || b.persona === c.persona) &&
      (b.difficulty === undefined || b.difficulty === "*" || b.difficulty === c.difficulty) &&
      (b.variant === undefined || b.variant === "*" || b.variant === c.variant) &&
      levelMatches(b.level, c.level));
    for (const c of matching) {
      const v = c.ok > 0 ? metricOf(c, b.metric || "winRate") : null;   // no successful run: not measured, not 0%
      const min = b.min ?? -Infinity, max = b.max ?? Infinity;
      const pass = v !== null && v >= min - 1e-9 && v <= max + 1e-9;
      const isRate = !b.metric || b.metric === "winRate" || b.metric === "win3";
      const near = (edge) => Number.isFinite(edge) && edge > 0 && edge < 1 && Math.abs(v - edge) < c.ci95;
      const borderline = isRate && v !== null && c.ci95 > 0 && (near(min) || near(max));
      rows.push({ variant: c.variant, difficulty: c.difficulty, level: c.level, persona: c.persona, metric: b.metric || "winRate", min: b.min ?? null, max: b.max ?? null, measured: v, ci95: isRate ? c.ci95 : null, pass, borderline, source: b.source || targets.source || "unknown" });
    }
  }
  return rows;
}

function sweepPicks(cells, sweep, targets) {
  if (!sweep) return [];
  const picks = [];
  const byKey = new Map();
  for (const c of cells) {
    if (c.sweepValue === undefined) continue;
    const k = `${c.difficulty}|${c.persona}|${c.level}`;
    if (!byKey.has(k)) byKey.set(k, []);
    byKey.get(k).push(c);
  }
  for (const [k, list] of byKey) {
    const ordered = [...list].sort((a, b) => (sweep.harder === "higher" ? a.sweepValue - b.sweepValue : b.sweepValue - a.sweepValue));
    // ordered: softest first, hardest last
    const sig = (c) => JSON.stringify([c.winRate, c.timeMin, c.livesLeft, c.extras]);
    const [difficulty0, persona0, levelStr0] = k.split("|");
    if (ordered.length > 1 && ordered.every((c) => sig(c) === sig(ordered[0]))) {
      picks.push({ difficulty: difficulty0, persona: persona0, level: /^-?\d+$/.test(levelStr0) ? Number(levelStr0) : levelStr0, steepest: null, pick: null, noEffect: true, why: "sweep had no effect — does the adapter apply `patch`?" });
      continue;
    }
    let steepest = null;
    for (let i = 1; i < ordered.length; i++) {
      const d = ordered[i - 1].winRate - ordered[i].winRate;
      if (!steepest || d > steepest.drop) steepest = { from: ordered[i - 1].sweepValue, to: ordered[i].sweepValue, drop: r3(d) };
    }
    const [difficulty, persona, levelStr] = k.split("|");
    const level = /^-?\d+$/.test(levelStr) ? Number(levelStr) : levelStr;
    let pick = null, why = "no targets file: pick by the table";
    if (targets) {
      const inBand = ordered.map((c) => {
        const rows = checkBands([{ ...c, variant: "base" }], targets).filter((r) => r.metric === "winRate");
        return rows.length ? rows.every((r) => r.pass) : null;
      });
      if (inBand.every((x) => x === null)) why = "no winRate band for this cell";
      else {
        let hardestIn = -1;
        inBand.forEach((ok, i) => { if (ok) hardestIn = i; });
        if (hardestIn < 0) why = "no swept value lands in band";
        else if (hardestIn >= 1 && inBand[hardestIn - 1]) { pick = ordered[hardestIn - 1].sweepValue; why = "soft side: the next harder step is still in band"; }
        else { pick = ordered[hardestIn].sweepValue; why = "only one in-band value next to the cliff; consider a finer step"; }
      }
    }
    picks.push({ difficulty, persona, level, steepest, pick, why });
  }
  return picks.sort((a, b) => cmpLevel(a.level, b.level) || a.persona.localeCompare(b.persona));
}

// ---------- reporting ----------
const pc = (x) => (x === null || x === undefined ? "—" : `${Math.round(x * 100)}%`);

function renderMarkdown(rep) {
  const L = [];
  const bandsTotal = rep.bands.length;
  const bandsPass = rep.bands.filter((b) => b.pass).length;
  const sources = [...new Set(rep.bands.map((b) => b.source))];
  const noEffect = rep.sweep && rep.sweepPicks.length && rep.sweepPicks.every((p) => p.noEffect);
  const verdict = rep.sweep
    ? noEffect
      ? `SWEEP HAD NO EFFECT — every value of ${rep.sweep.key} gave identical results; does the adapter apply \`patch\`? Nothing picked`
      : `SWEEP — ${rep.sweep.values.length} values of ${rep.sweep.key}; see the picks table (bands below are per swept value)`
    : bandsTotal
      ? `${bandsPass === bandsTotal ? "PASS" : "FAIL"} — bands ${bandsPass}/${bandsTotal} pass`
      : rep.bandsLoaded
        ? `NO MATCHING BANDS — ${rep.bandsLoaded} band(s) loaded, 0 matched the personas/levels run (bands use: ${rep.bandsUse})`
        : "NO BANDS — measured only (write targets before tuning)";
  L.push(`# Balance run${rep.label ? ` — ${rep.label}` : ""}`, "");
  L.push(`**Verdict:** ${verdict} · cliffs: ${rep.summary.cliffs.length} · binary-outcome cells: ${rep.summary.binaryCells.length} · errors: ${rep.summary.errors}`);
  if (bandsTotal) L.push(`**Targets source:** ${sources.join(", ")}${sources.some((s) => s !== "user") ? " — bands not confirmed by the user are the agent's proposal" : ""}`);
  L.push(`**Setup:** ${rep.runs} seeded runs per cell (seeds ${rep.seedStart}..${rep.seedStart + rep.runs - 1}); personas: ${rep.personas.join(", ")}; levels: ${rep.levels.join(", ")}; difficulties: ${rep.difficulties.map((d) => d ?? "default").join(", ")}; variants: ${rep.variants.map((v) => v.name).join(", ")}; adapter: \`${rep.sim}\``);
  L.push(`**Noise:** ±${Math.round(1.96 * Math.sqrt(0.25 / rep.runs) * 100)} points near 50% at this run count — do not act on smaller differences.`, "");

  for (const v of rep.variants) {
    for (const d of rep.difficulties) {
      const cells = rep.cells.filter((c) => c.variant === v.name && c.difficulty === d);
      if (!cells.length) continue;
      L.push(`## ${v.name}${d !== null ? ` · ${d}` : ""}`, "");
      L.push(`| Level | ${rep.personas.map((p) => `${p} win (±CI) / within 3 / min`).join(" | ")} |`);
      L.push(`|---|${rep.personas.map(() => "---").join("|")}|`);
      for (const lv of rep.levels) {
        const row = rep.personas.map((p) => {
          const c = cells.find((x) => x.level === lv && x.persona === p);
          if (!c) return "—";
          if (!c.ok) return `not measured (${c.errors} errors)`;
          const flag = c.binary ? " ⚑binary" : "";
          return `${pc(c.winRate)} (±${Math.round(c.ci95 * 100)}) / ${pc(c.win3)} / ${c.timeMin.mean}${flag}`;
        });
        L.push(`| ${lv} | ${row.join(" | ")} |`);
      }
      L.push("");
    }
  }

  if (bandsTotal) {
    L.push("## Bands", "", "| Variant | Difficulty | Level | Persona | Metric | Band | Measured | Result |", "|---|---|---|---|---|---|---|---|");
    for (const b of rep.bands) {
      const isRate = b.metric === "winRate" || b.metric === "win3";
      const fmt = (x) => (x === null ? "—" : isRate ? pc(x) : x);
      const band = b.min !== null && b.max !== null ? `${fmt(b.min)}–${fmt(b.max)}` : b.min !== null ? `≥ ${fmt(b.min)}` : `≤ ${fmt(b.max)}`;
      L.push(`| ${b.variant} | ${b.difficulty ?? "default"} | ${b.level} | ${b.persona} | ${b.metric} | ${band} | ${fmt(b.measured)}${b.ci95 !== null ? ` ±${Math.round(b.ci95 * 100)}` : ""} | ${b.pass ? "PASS" : "FAIL"}${b.borderline ? " (borderline)" : ""} |`);
    }
    L.push("");
  }

  if (rep.summary.cliffs.length) {
    L.push("## Cliffs (win rate drops more than 25 points between adjacent levels)", "");
    for (const c of rep.summary.cliffs) L.push(`- ${c.persona} · ${c.variant}${c.difficulty !== null ? ` · ${c.difficulty}` : ""}: level ${c.from} → ${c.to}, −${Math.round(c.drop * 100)} points`);
    L.push("");
  }
  if (rep.summary.binaryCells.length) {
    L.push("## Binary outcomes (losses and full-lives wins, almost nothing between)", "", "A rule problem, not a numbers problem: change the scoring or leak rule before tuning numbers.", "");
    for (const c of rep.summary.binaryCells) L.push(`- level ${c.level} · ${c.persona} · ${c.variant}: loss ${pc(c.outcomes.loss)}, damaged ${pc(c.outcomes.damaged)}, perfect ${pc(c.outcomes.perfect)}`);
    L.push("");
  }
  if (rep.sweep) {
    L.push(`## Sweep of \`${rep.sweep.key}\` (${rep.sweep.harder} = harder)`, "");
    const values = rep.sweep.values;
    for (const d of rep.difficulties) for (const p of rep.personas) {
      L.push(`### ${p}${d !== null ? ` · ${d}` : ""}`, "", `| Level | ${values.join(" | ")} |`, `|---|${values.map(() => "---").join("|")}|`);
      for (const lv of rep.levels) {
        const row = values.map((val) => { const c = rep.cells.find((x) => x.sweepValue === val && x.level === lv && x.persona === p && x.difficulty === d); return c ? pc(c.winRate) : "—"; });
        L.push(`| ${lv} | ${row.join(" | ")} |`);
      }
      L.push("");
    }
    L.push("| Level | Persona | Steepest step | Pick | Why |", "|---|---|---|---|---|");
    for (const s of rep.sweepPicks) L.push(`| ${s.level} | ${s.persona} | ${s.steepest && s.steepest.drop > 0 ? `${s.steepest.from} → ${s.steepest.to}: −${Math.round(s.steepest.drop * 100)} pts` : "—"} | ${s.pick ?? "—"} | ${s.why} |`);
    L.push("");
  }

  if (rep.groupBy) {
    L.push(`## Groups by \`${rep.groupBy}\``, "", "Correlation, not cause: a strong card may be picked more often by players who are already winning. Groups under 30 runs are too few to act on.", "");
    L.push("| Variant | Level | Persona | Value | Runs | Win | Lives mean | Without: runs / win / lives | Note |", "|---|---|---|---|---|---|---|---|---|");
    for (const c of rep.cells) for (const g of c.groups || []) {
      const every = g.without && g.without.runs === 0;
      const w = !g.without ? "—" : every ? "— (present in every run)" : `${g.without.runs} / ${pc(g.without.winRate)} / ${g.without.livesMean}`;
      const few = [g.runs < 30 ? "with" : "", g.without && !every && g.without.runs < 30 ? "without" : ""].filter(Boolean);
      L.push(`| ${c.variant} | ${c.level} | ${c.persona} | ${String(g.value).replace(/\|/g, "/")} | ${g.runs} | ${pc(g.winRate)} | ${g.livesMean} | ${w} | ${few.length ? `too few (${few.join(", ")})` : ""} |`);
    }
    L.push("");
  }

  const extraKeys = [...new Set(rep.cells.flatMap((c) => Object.keys(c.extras)))];
  if (extraKeys.length) {
    L.push("## Diagnostics reported by the adapter: mean (p10 / p50 / p90)", "", `| Variant | Level | Persona | ${extraKeys.join(" | ")} |`, `|---|---|---|${extraKeys.map(() => "---").join("|")}|`);
    const ex = (e) => (e ? `${e.mean} (${e.p10} / ${e.p50} / ${e.p90})` : "—");
    for (const c of rep.cells) L.push(`| ${c.variant} | ${c.level} | ${c.persona} | ${extraKeys.map((k) => ex(c.extras[k])).join(" | ")} |`);
    L.push("");
  }
  if (rep.summary.errors) {
    L.push("## Errors", "");
    for (const c of rep.cells.filter((x) => x.errors)) L.push(`- level ${c.level} · ${c.persona} · ${c.variant}: ${c.errors} runs failed — ${c.errorSamples.join(" / ")}`);
    L.push("");
  }
  L.push("## How to read it", "",
    "- **win**: share of seeded runs won on the first try, with the 95% interval (±).",
    "- **within 3**: 1 − (1 − p)³, a lower bound for winning within three tries.",
    "- **min**: mean simulated minutes per run (sim time, not wall time).",
    "- **binary**: losses and full-lives wins with under 10% in between — fix the rule, not the numbers.",
    "- **cliff**: a drop of more than 25 points between adjacent levels for one persona.", "",
    "## Not checked", "",
    "- Real players: bots are hypotheses until a human has played this build (novice bot calibrated to observed play?).",
    "- Anything outside the simulation: rendering, input, UI clarity, loading, real-time bot timing in the browser.",
    "- The personas' own correctness: audit their decisions from logs before changing numbers.");
  return L.join("\n") + "\n";
}

function renderCompare(before, after) {
  // With one variant on each side (base vs patched), match cells without the variant name.
  const single = before.variants.length === 1 && after.variants.length === 1;
  const key = (c) => `${single ? "" : c.variant}|${c.difficulty}|${c.level}|${c.persona}`;
  const bMap = new Map(before.cells.map((c) => [key(c), c]));
  const L = [`# Before → after`, "", `Before: ${before.label || "(no label)"} · after: ${after.label || "(no label)"} · runs ${before.runs} → ${after.runs}`, ""];
  L.push("| Variant | Difficulty | Level | Persona | Win before → after | Δ points | Minutes before → after | Note |", "|---|---|---|---|---|---|---|---|");
  let moved = 0;
  for (const a of after.cells) {
    const b = bMap.get(key(a));
    if (!b) { L.push(`| ${a.variant} | ${a.difficulty ?? "default"} | ${a.level} | ${a.persona} | — → ${pc(a.winRate)} | — | — → ${a.timeMin.mean} | new cell |`); continue; }
    const d = a.winRate - b.winRate;
    const noise = Math.sqrt(a.ci95 ** 2 + b.ci95 ** 2);
    const ratio = b.timeMin.mean > 0 ? r1(a.timeMin.mean / b.timeMin.mean) : null;
    const notes = [];
    if (Math.abs(d) <= noise) notes.push("within noise"); else moved++;
    if (ratio !== null && (ratio >= 1.25 || ratio <= 0.8)) notes.push(`length ×${ratio}`);
    L.push(`| ${a.variant} | ${a.difficulty ?? "default"} | ${a.level} | ${a.persona} | ${pc(b.winRate)} → ${pc(a.winRate)} | ${d >= 0 ? "+" : ""}${Math.round(d * 100)} | ${b.timeMin.mean} → ${a.timeMin.mean} | ${notes.join("; ")} |`);
  }
  L.splice(4, 0, `**Cells moved beyond noise (95% intervals):** ${moved} of ${after.cells.length}`, "");
  return L.join("\n") + "\n";
}

// ---------- main side ----------
async function loadAdapter(simPath) {
  if (!fs.existsSync(simPath)) throw Object.assign(new Error(`adapter not found: ${simPath}`), { code: 2 });
  const mod = await import(pathToFileURL(simPath).href);
  if (typeof mod.createSim !== "function") throw Object.assign(new Error("adapter must export createSim({level, seed, bot})"), { code: 3 });
  return mod;
}

async function checkAdapter(a) {
  const simPath = path.resolve(a.root, a.sim);
  const mod = await loadAdapter(simPath);
  const level = a.level !== undefined ? parseList(a.level)[0] : (mod.levels || [1])[0];
  if (a.persona && Array.isArray(mod.personas) && !mod.personas.includes(a.persona)) {
    console.error(`persona ${a.persona} is not exported by the adapter (exports: ${mod.personas.join(", ")}); pass one of them, or map game-testing's names to the game's bots in the adapter's personas`);
    return 2;
  }
  const persona = a.persona || (mod.personas || ["novice"])[0];
  const lines = [];
  let raw = null;
  for (const seed of [1, 2, 3]) {
    const t = { key: "x", seed, level, persona, difficulty: null, patch: null, raw: seed === 1 };
    const r1x = await runOne(mod, t);
    if (r1x.raw) raw = r1x.raw;
    const r2x = await runOne(mod, t);
    if (r1x.error) { console.error(`seed ${seed}: run() threw: ${r1x.error}`); return 3; }
    const same = JSON.stringify(r1x.result) === JSON.stringify(r2x.result);
    lines.push(`seed ${seed}: ${JSON.stringify(r1x.result)} ${same ? "deterministic" : "NOT DETERMINISTIC"}`);
    if (!same) { console.log(lines.join("\n")); console.error("adapter is not deterministic for the same seed"); return 3; }
  }
  console.log(lines.join("\n"));
  // Fields the numeric line above drops: strings, booleans and arrays can be grouped with --group-by.
  const cat = Object.entries(raw || {}).filter(([k, v]) => !["won", "livesLeft", "timeMs"].includes(k) &&
    (typeof v === "string" || typeof v === "boolean" || (Array.isArray(v) && v.every((x) => ["string", "number"].includes(typeof x)))));
  console.log(`categorical fields (usable with --group-by): ${cat.length ? cat.map(([k, v]) => `${k} (${Array.isArray(v) ? "array" : typeof v})`).join(", ") : "none"}`);
  console.log(`OK: createSim works for level ${level}, persona ${persona}; exports levels=${JSON.stringify(mod.levels ?? null)} personas=${JSON.stringify(mod.personas ?? null)} difficulties=${JSON.stringify(mod.difficulties ?? null)}`);
  return 0;
}

async function runPool(simPath, tasks, workers) {
  const results = [];
  if (workers <= 1) {
    const mod = await import(pathToFileURL(simPath).href);
    for (const t of tasks) results.push(await runOne(mod, t));
    return results;
  }
  const chunkSize = Math.max(1, Math.min(50, Math.ceil(tasks.length / (workers * 8))));
  let next = 0;
  await new Promise((resolve, reject) => {
    let alive = 0;
    const pool = [];
    const feed = (w) => {
      if (next >= tasks.length) { w.postMessage({ type: "stop" }); return; }
      const slice = tasks.slice(next, next + chunkSize);
      next += slice.length;
      w.postMessage({ type: "tasks", tasks: slice });
    };
    for (let i = 0; i < workers; i++) {
      const w = new Worker(new URL(import.meta.url), { workerData: { sim: simPath } });
      alive++;
      pool.push(w);
      w.on("message", (m) => {
        if (m.type === "ready") feed(w);
        else if (m.type === "done") { results.push(...m.results); feed(w); }
      });
      w.on("error", (e) => { pool.forEach((x) => x.terminate()); reject(Object.assign(new Error(`worker failed: ${e.message}`), { code: 3 })); });
      w.on("exit", () => { alive--; if (alive === 0) resolve(); });
    }
  });
  return results;
}

async function cmdRun(a) {
  if (!a.sim) throw Object.assign(new Error("run needs --sim <adapter module>"), { code: 2 });
  const simPath = path.resolve(a.root, a.sim);
  const mod = await loadAdapter(simPath);
  if (!(a.runs > 0)) throw Object.assign(new Error("--runs must be > 0"), { code: 2 });
  const levels = parseList(a.levels) || mod.levels || null;
  const personas = parseList(a.personas) || mod.personas || null;
  if (parseList(a.personas) && Array.isArray(mod.personas)) {
    const unknown = parseList(a.personas).filter((p) => !mod.personas.includes(p));
    if (unknown.length) throw Object.assign(new Error(`persona(s) ${unknown.join(", ")} not exported by the adapter (exports: ${mod.personas.join(", ")}); map them in the adapter's personas`), { code: 2 });
  }
  if (!levels || !levels.length) throw Object.assign(new Error("no levels: pass --levels or export levels from the adapter"), { code: 2 });
  if (parseList(a.levels) && Array.isArray(mod.levels)) {
    const missing = levels.filter((lv) => !mod.levels.some((x) => String(x) === String(lv)));
    if (missing.length) process.stderr.write(`balance_sim: adapter exports levels [${mod.levels.join(", ")}]; --levels ${a.levels} includes ${missing.join(", ")} — those cells will be errors\n`);
  }
  if (!personas || !personas.length) throw Object.assign(new Error("no personas: pass --personas or export personas from the adapter"), { code: 2 });
  const difficulties = parseList(a.difficulties) || mod.difficulties || [null];
  const targets = a.targets ? JSON.parse(fs.readFileSync(path.resolve(a.root, a.targets), "utf8")) : null;
  const basePatch = a.patch ? JSON.parse(fs.readFileSync(path.resolve(a.root, a.patch), "utf8")) : null;
  const sweep = a.sweep ? parseSweep(a.sweep, a.harder) : null;
  const variants = sweep
    ? sweep.values.map((v) => ({ name: `${sweep.key}=${v}`, sweepValue: v, patch: setDeep(JSON.parse(JSON.stringify(basePatch || {})), sweep.key, v) }))
    : [{ name: basePatch ? (a.label || "patched") : "base", patch: basePatch }];

  if (a.determinismCheck) {
    const t = { key: "det", seed: a.seedStart, level: levels[0], persona: personas[0], difficulty: difficulties[0], patch: variants[0].patch };
    const x = await runOne(mod, t), y = await runOne(mod, t);
    if (x.error) throw Object.assign(new Error(`adapter run() threw on the first cell: ${x.error}`), { code: 3 });
    if (JSON.stringify(x.result) !== JSON.stringify(y.result)) throw Object.assign(new Error("adapter is not deterministic: the same seed gave two results (fix the sim's random source before measuring)"), { code: 3 });
  }

  // Validate extras.<name>.<stat> bands before the workers start: one probe run gives the extras' names.
  if (targets && (targets.bands || []).some((b) => String(b.metric || "").startsWith("extras."))) {
    const probe = await runOne(mod, { key: "probe", seed: a.seedStart, level: levels[0], persona: personas[0], difficulty: difficulties[0], patch: variants[0].patch, groupBy: a.groupBy || null });
    if (!probe.error) checkExtraMetrics([aggregate({}, [probe])], targets);
    else for (const b of targets.bands || []) {
      const m = String(b.metric || ""), last = m.split(".").pop();
      if (m.startsWith("extras.") && m.split(".").length > 2 && /^p\d+$/.test(last) && !EXTRA_STATS.includes(last))
        throw Object.assign(new Error(`band metric ${m}: unknown statistic "${last}" (use extras.<name>[.mean|.p10|.p50|.p90])`), { code: 2 });
    }
  }

  const tasks = [];
  const meta = new Map();
  for (const v of variants) for (const d of difficulties) for (const lv of levels) for (const p of personas) {
    const key = `${v.name}|${d}|${lv}|${p}`;
    meta.set(key, { variant: v.name, sweepValue: v.sweepValue, difficulty: d, level: lv, persona: p });
    for (let s = 0; s < a.runs; s++) tasks.push({ key, seed: a.seedStart + s, level: lv, persona: p, difficulty: d, patch: v.patch, groupBy: a.groupBy || null });
  }
  const workers = Math.max(1, Math.min(a.workers || Math.min(4, Math.max(1, os.cpus().length - 1)), 16));
  const t0 = Date.now();
  process.stderr.write(`balance_sim: ${tasks.length} runs (${meta.size} cells × ${a.runs}) on ${workers} worker(s)…\n`);
  const results = await runPool(simPath, tasks, workers);
  const byKey = new Map();
  for (const r of results) { if (!byKey.has(r.key)) byKey.set(r.key, []); byKey.get(r.key).push(r); }
  const cells = [];
  for (const [key, m] of meta) {
    const cm = { variant: m.variant, difficulty: m.difficulty, level: m.level, persona: m.persona };
    if (m.sweepValue !== undefined) cm.sweepValue = m.sweepValue;
    cells.push(aggregate(cm, byKey.get(key) || []));
  }
  outcomeSplit(cells);
  checkExtraMetrics(cells, targets);
  const bands = checkBands(cells, targets);
  const rep = {
    tool: "balance_sim", version: 1, label: a.label || null, sim: path.relative(path.resolve(a.root), simPath) || simPath,
    runs: a.runs, seedStart: a.seedStart, levels, personas, difficulties,
    variants: variants.map((v) => ({ name: v.name, patch: v.patch ?? null })),
    sweep: sweep ? { key: sweep.key, values: sweep.values, harder: sweep.harder } : null,
    targets: a.targets || null, targetsSource: targets ? targets.source || null : null,
    groupBy: a.groupBy || null,
    cells, bands,
  };
  if (targets && !bands.length && (targets.bands || []).length) {
    const tb = targets.bands;
    rep.bandsLoaded = tb.length;
    rep.bandsUse = `personas ${[...new Set(tb.map((b) => b.persona ?? "*"))].join(", ")}; levels ${[...new Set(tb.map((b) => b.level ?? "*"))].join(", ")}${tb.some((b) => b.difficulty !== undefined) ? `; difficulties ${[...new Set(tb.map((b) => b.difficulty ?? "*"))].join(", ")}` : ""}`;
  }
  rep.sweepPicks = sweepPicks(cells, sweep, targets);
  rep.summary = {
    bandsTotal: bands.length, bandsPass: bands.filter((b) => b.pass).length,
    cliffs: findCliffs(cells),
    binaryCells: cells.filter((c) => c.binary).map((c) => ({ variant: c.variant, difficulty: c.difficulty, level: c.level, persona: c.persona, outcomes: c.outcomes })),
    errors: cells.reduce((s, c) => s + c.errors, 0),
  };
  const day = new Date().toISOString().slice(0, 10);
  const out = path.resolve(a.root, a.out || `reviews/${day}_balance${a.label ? `-${a.label}` : ""}`);
  fs.mkdirSync(out, { recursive: true });
  fs.writeFileSync(path.join(out, "balance.json"), JSON.stringify(rep, null, 2) + "\n");
  fs.writeFileSync(path.join(out, "balance.md"), renderMarkdown(rep));
  process.stderr.write(`balance_sim: done in ${((Date.now() - t0) / 1000).toFixed(1)} s → ${path.join(out, "balance.md")}\n`);
  console.log(renderMarkdown(rep).split("\n").slice(0, 4).join("\n"));
  if (rep.summary.errors) return 3;
  if (sweep) return 0;
  if (rep.bandsLoaded) return 2;
  return bands.length && bands.some((b) => !b.pass) ? 1 : 0;
}

function cmdCompare(a) {
  if (a._.length < 3) throw Object.assign(new Error("compare needs <before.json> <after.json>"), { code: 2 });
  const before = JSON.parse(fs.readFileSync(path.resolve(a.root, a._[1]), "utf8"));
  const after = JSON.parse(fs.readFileSync(path.resolve(a.root, a._[2]), "utf8"));
  const md = renderCompare(before, after);
  if (a.out) { const p = path.resolve(a.root, a.out); fs.mkdirSync(path.dirname(p), { recursive: true }); fs.writeFileSync(p, md); console.log(`wrote ${p}`); }
  else process.stdout.write(md);
  return 0;
}

async function main() {
  let a;
  try { a = parseArgs(process.argv.slice(2)); } catch (e) { console.error(e.message); console.error(HELP); return 2; }
  if (a.help || !a._.length) { console.log(HELP); return a.help ? 0 : 2; }
  const cmd = a._[0];
  try {
    if (cmd === "run") return await cmdRun(a);
    if (cmd === "compare") return cmdCompare(a);
    if (cmd === "check-adapter") { if (!a.sim) throw Object.assign(new Error("check-adapter needs --sim"), { code: 2 }); return await checkAdapter(a); }
    console.error(`unknown command ${cmd}`); console.error(HELP); return 2;
  } catch (e) {
    console.error(`balance_sim: ${e.message}`);
    return e.code === 3 ? 3 : 2;
  }
}

if (isMainThread) {
  main().then((code) => process.exit(code));
} else {
  workerMain();
}
