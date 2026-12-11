#!/usr/bin/env node
/**
 * perf_probe.mjs — measure frame times, loading and memory of a running web game, without
 * screenshots, and say whether the run counts as a measurement or only as orientation.
 *
 * Purpose:  One timing run per level or screen. Opens the game (headed by default: a visible
 *           window), waits for the ready signal, mutes it, optionally enters a level through the
 *           debug API, records every requestAnimationFrame timestamp inside the page (no round
 *           trips while measuring), samples the game's optional perf hook, and reports per
 *           window: fps, median, p90, p95, p99, longest frame, frames over the long-frame threshold,
 *           enemies alive, quality tier. Long frames are attributed to the game's trace spans
 *           (if the game exposes them) and to Long Animation Frame entries (Chromium).
 *           Records the conditions next to the numbers: browser, headed/headless, GPU renderer
 *           (software raster = orientation), power (battery = orientation), load average,
 *           visibility changes, system sleep inside the run (macOS), device emulation.
 *           Never takes a screenshot: a screenshot stalls a page ~0.1 s and poisons the numbers.
 *
 * Usage:    nice -n 15 node perf_probe.mjs --root . --url http://localhost:5173/ \
 *             [--goto level --params '{"level":3,"bot":"auto"}'] [--label night-3] \
 *             [--seconds 60] [--warmup 2] [--window 10] [--long 50] \
 *             [--browser chromium|webkit|firefox] [--channel chrome] [--headless] \
 *             [--viewport 1300x750] [--dpr 2] [--mobile] [--quality medium] \
 *             [--budget design/perf-budget.json] [--profile desktop|phone] \
 *             [--out reviews/YYYY-MM-DD_perf-night-3] [--timeout 30000] [--load-timeout 60000] [--strict] \
 *             [--test-param test=1 | --no-test-param] [--playwright game]
 *           node perf_probe.mjs --root . --summarize reviews/.../perf-night-3.json [--budget …] [--profile …]
 *             (recompute the report from a saved raw file; no browser)
 *
 * Game contract (debug API owned by game-engine; everything optional degrades gracefully):
 *   ready:    window.__game.ready === true or <html data-game-ready="1">
 *   mute:     window.__game.settings.set("music", 0) and ("sfx", 0) are called if present
 *   pin tier: window.__game.settings.set("quality", "<tier>") when --quality is given
 *   switch:   the game installs window.__game only with ?test=1; the probe adds --test-param
 *             (default test=1) to the URL unless --no-test-param is given (then only the
 *             ready signal and frame times are available)
 *   enter:    window.__game.goto(screenId, params) when --goto is given; an unknown screen or a
 *             missing goto is exit 2 with nothing measured. params.bot = a persona id the game
 *             exports, or "auto" (first persona); see game-engine's references/debug-contract.md
 *   perf:     window.__game.state().perf = { enemies, tier, bakedMB, audioMB,
 *                                            loading: { pct, step } | null }
 *             loading.pct must only grow and end at 100; loading is null/absent when done.
 *   gpu:      window.__game.state().gpu = { lost, count, reason } (game-engine's optional GPU hook);
 *             a loss during the run is reported as an error.
 *   trace:    window.__game.trace.spans() -> [[startMs, durMs, name], …] in performance.now() time
 *             (dev builds only; see references/tracing.md). An array is accepted too.
 *
 * Inputs:   the game URL; optional budget JSON (profiles.<profile>.frame|loading|memory|enemies,
 *           or the same keys at top level). Paths are relative to --root (default: cwd).
 * Outputs:  <out>/perf-<label>.json (environment, raw frames, samples, spans, summary) and
 *           <out>/perf-<label>.md (verdict first; paste into the reviews/ perf report).
 *           Summaries are deterministic for the same raw file.
 * Deps:     Node 18+. Playwright: see the resolver note — --playwright, <root>/node_modules,
 *           <root>/game/node_modules. --channel chrome uses the installed Google Chrome
 *           (real GPU). No network except the game URL.
 * Exit:     0 budgets met (or no budget); 1 a budget exceeded; 2 bad arguments, Playwright
 *           missing, the game never became ready, --goto failed (unknown screen, no goto);
 *           3 --strict and the run is only orientation.
 * Notes:    One browser at a time on the machine. Run on AC power, lid open, machine idle,
 *           window visible and in front. WebKit has no --mute-audio flag: the game must mute
 *           itself when navigator.webdriver is true. Use game-testing's viewport_walk.mjs for
 *           layout and screenshots, never for timing.
 */
import fs from "node:fs";
import path from "node:path";
import os from "node:os";
import { execFile } from "node:child_process";
import { createRequire } from "node:module";
import { pathToFileURL } from "node:url";

const SOFTWARE_GPU = /swiftshader|llvmpipe|softpipe|software|basic render|microsoft basic/i;

export function parseArgs(argv) {
  const a = {
    root: ".", seconds: 60, warmup: 2, window: 10, long: 50, browser: "chromium", headless: false,
    viewport: "1300x750", dpr: 1, mobile: false, profile: "desktop", timeout: 30000,
    loadTimeout: 60000, strict: false, sampleMs: 250, testParam: "test=1",
  };
  const num = (k, v) => { const n = Number(v); if (!Number.isFinite(n)) throw new Error(`${k} needs a number`); return n; };
  for (let i = 0; i < argv.length; i++) {
    const k = argv[i];
    const v = argv[i + 1];
    const take = () => { if (v === undefined) throw new Error(`${k} needs a value`); i++; return v; };
    switch (k) {
      case "--help": case "-h": a.help = true; break;
      case "--root": a.root = take(); break;
      case "--url": a.url = take(); break;
      case "--goto": a.goto = take(); break;
      case "--params": a.params = take(); break;
      case "--label": a.label = take(); break;
      case "--seconds": a.seconds = num(k, take()); break;
      case "--warmup": a.warmup = num(k, take()); break;
      case "--window": a.window = num(k, take()); break;
      case "--long": a.long = num(k, take()); break;
      case "--browser": a.browser = take(); break;
      case "--channel": a.channel = take(); break;
      case "--headless": a.headless = true; break;
      case "--viewport": a.viewport = take(); break;
      case "--dpr": a.dpr = num(k, take()); break;
      case "--mobile": a.mobile = true; break;
      case "--quality": a.quality = take(); break;
      case "--budget": a.budget = take(); break;
      case "--profile": a.profile = take(); break;
      case "--out": a.out = take(); break;
      case "--timeout": a.timeout = num(k, take()); break;
      case "--load-timeout": a.loadTimeout = num(k, take()); break;
      case "--strict": a.strict = true; break;
      case "--summarize": a.summarize = take(); break;
      case "--test-param": a.testParam = take(); break;
      case "--no-test-param": a.testParam = null; break;
      case "--playwright": a.playwright = take(); break;
      default: throw new Error(`unknown argument ${k}`);
    }
  }
  if (!/^\d+x\d+$/.test(a.viewport)) throw new Error("--viewport must look like 1300x750");
  if (a.window <= 0 || a.seconds <= 0) throw new Error("--window and --seconds must be > 0");
  return a;
}

// ---------- pure statistics (exported for tests) ----------

export function percentile(sorted, p) {
  if (!sorted.length) return null;
  const idx = Math.min(sorted.length - 1, Math.max(0, Math.ceil((p / 100) * sorted.length) - 1));
  return sorted[idx];
}

const r1 = (x) => (x === null || x === undefined || !Number.isFinite(x) ? null : Math.round(x * 10) / 10);

/** Frames as [{ts, dt}] where dt is the gap to the previous rAF timestamp. */
export function toFrames(timestamps) {
  const out = [];
  for (let i = 1; i < timestamps.length; i++) out.push({ ts: timestamps[i], dt: timestamps[i] - timestamps[i - 1] });
  return out;
}

export function stats(dts, longMs) {
  const s = [...dts].sort((x, y) => x - y);
  return {
    frames: s.length,
    median_ms: r1(percentile(s, 50)),
    p90_ms: r1(percentile(s, 90)),
    p95_ms: r1(percentile(s, 95)),
    p99_ms: r1(percentile(s, 99)),
    longest_ms: r1(s.length ? s[s.length - 1] : null),
    long_frames: s.filter((d) => d > longMs).length,
  };
}

function sampleAt(samples, t0, t1) {
  return samples.filter((s) => s[0] >= t0 && s[0] < t1);
}

export function windows(frames, samples, startMs, endMs, windowS, longMs) {
  const out = [];
  for (let ws = startMs; ws < endMs - 1e-6; ws += windowS * 1000) {
    const we = Math.min(endMs, ws + windowS * 1000);
    const fr = frames.filter((f) => f.ts >= ws && f.ts < we);
    // The run ends on the first frame past the target, so a sliver of a few ms may remain:
    // an empty sliver is not a window (it would print "0 fps").
    if (!fr.length && we - ws < 100) continue;
    const sm = sampleAt(samples, ws, we);
    const enemies = sm.map((s) => s[1]).filter((x) => typeof x === "number");
    const tiers = sm.map((s) => s[2]).filter((x) => x !== null && x !== undefined);
    const st = stats(fr.map((f) => f.dt), longMs);
    out.push({
      from_s: r1((ws - startMs) / 1000), to_s: r1((we - startMs) / 1000),
      fps: r1(fr.length / ((we - ws) / 1000)), ...st,
      enemies_max: enemies.length ? Math.max(...enemies) : null,
      tier: tiers.length ? String(tiers[tiers.length - 1]) : null,
    });
  }
  return out;
}

export function tierChanges(samples) {
  const out = [];
  let prev;
  for (const s of samples) {
    const t = s[2];
    if (t === null || t === undefined) continue;
    if (prev !== undefined && String(t) !== String(prev)) out.push({ at_ms: r1(s[0]), from: String(prev), to: String(t) });
    prev = t;
  }
  return out;
}

/** Attribute a frame interval [t0, t1] to game spans and LoAF scripts. */
export function attribute(t0, t1, spans, loaf) {
  const by = new Map();
  for (const [s, d, name] of spans || []) {
    const ov = Math.min(t1, s + d) - Math.max(t0, s);
    if (ov > 0) by.set(name, (by.get(name) || 0) + ov);
  }
  const top = [...by.entries()].sort((a, b) => b[1] - a[1] || String(a[0]).localeCompare(String(b[0]))).slice(0, 3)
    .map(([name, ms]) => `${name} ${Math.round(ms)}ms`);
  const scripts = [];
  for (const e of loaf || []) {
    if (e.start < t1 && e.start + e.dur > t0) {
      for (const sc of e.scripts || []) scripts.push(`${sc.fn || sc.invoker || "?"}@${sc.src || "?"} ${Math.round(sc.dur)}ms`);
    }
  }
  if (!top.length && !scripts.length) return { spans: [], loaf: [], cause: "browser (no game spans: style, layout, paint, decode, GC or raster)" };
  return { spans: top, loaf: scripts.slice(0, 3), cause: top.length ? top[0].replace(/ \d+ms$/, "") : "script (see loaf)" };
}

export function loaderCheck(loading) {
  if (!loading || !loading.length) return { seen: false, monotonic: null, ends_at_100: null, steps: 0 };
  let mono = true;
  for (let i = 1; i < loading.length; i++) if (loading[i][1] < loading[i - 1][1]) mono = false;
  return { seen: true, monotonic: mono, ends_at_100: loading[loading.length - 1][1] >= 100, steps: loading.length };
}

export function classify(env) {
  const reasons = [];
  if (env.headless) reasons.push("headless browser (software raster, own stalls)");
  if (env.gpu_renderer && SOFTWARE_GPU.test(env.gpu_renderer)) reasons.push(`software GPU renderer: ${env.gpu_renderer}`);
  if (!env.gpu_renderer) reasons.push("GPU renderer unknown");
  if (env.power === "battery") reasons.push("on battery power");
  if (env.browser === "webkit") reasons.push("Playwright WebKit is not Safari or an iPhone");
  if (env.mobile_emulation) reasons.push("device emulation is not a device");
  if (env.hidden_during_run) reasons.push("page was hidden during the measured window");
  if (env.sleep_during_run === true) reasons.push("the computer slept during the run");
  if (env.max_gap_ms !== undefined && env.max_gap_ms > 5000) reasons.push(`a ${Math.round(env.max_gap_ms / 1000)} s gap between frames (sleep, hidden pane or debugger)`);
  if (env.load_per_core !== undefined && env.load_per_core > 0.75) reasons.push(`busy machine (load ${env.load_avg} on ${env.cpus} cores)`);
  if (env.other_automation) reasons.push("another browser automation was running");
  if (env.median_fps !== undefined && env.median_fps !== null && env.median_fps < 5) reasons.push("rAF below 5 fps: hidden or embedded pane");
  return { kind: reasons.length ? "orientation" : "measurement", reasons };
}

function pickProfile(budget, profile) {
  if (!budget) return null;
  if (budget.profiles && budget.profiles[profile]) return budget.profiles[profile];
  if (budget.profiles) return null;
  return budget;
}

export function checkBudget(summary, prof) {
  const rows = [];
  if (!prof) return rows;
  const add = (check, actual, limit, ok) => { if (limit !== undefined && limit !== null) rows.push({ check, actual, limit, ok }); };
  const f = prof.frame || {};
  const m = summary.measure;
  add("p90 frame ms", m.p90_ms, f.p90_ms, m.p90_ms !== null && m.p90_ms <= f.p90_ms);
  add("p95 frame ms", m.p95_ms, f.p95_ms, m.p95_ms !== null && m.p95_ms <= f.p95_ms);
  add("p99 frame ms", m.p99_ms, f.p99_ms, m.p99_ms !== null && m.p99_ms <= f.p99_ms);
  add("longest frame ms", m.longest_ms, f.longest_ms, m.longest_ms !== null && m.longest_ms <= f.longest_ms);
  add(`frames > ${summary.long_ms} ms`, m.long_frames, f.long_frames_max, m.long_frames <= f.long_frames_max);
  add("worst window fps", summary.worst_window_fps, f.min_fps, summary.worst_window_fps !== null && summary.worst_window_fps >= f.min_fps);
  const l = prof.loading || {};
  if (summary.loading.seen) {
    add("loader seconds", summary.loading.duration_s, l.max_s, summary.loading.duration_s !== null && summary.loading.duration_s <= l.max_s);
    add("longest frame while loading ms", summary.loading.longest_frame_ms, l.max_frame_ms, summary.loading.longest_frame_ms !== null && summary.loading.longest_frame_ms <= l.max_frame_ms);
    if (l.monotonic) add("percent only grows and ends at 100", summary.loading.monotonic && summary.loading.ends_at_100, true, Boolean(summary.loading.monotonic && summary.loading.ends_at_100));
  }
  const mem = prof.memory || {};
  add("peak baked MB", summary.memory.baked_mb_peak, mem.baked_mb_max, summary.memory.baked_mb_peak === null || summary.memory.baked_mb_peak <= mem.baked_mb_max);
  add("JS heap MB at end", summary.memory.js_heap_mb_end, mem.js_heap_mb_max, summary.memory.js_heap_mb_end === null || summary.memory.js_heap_mb_end <= mem.js_heap_mb_max);
  const en = prof.enemies || {};
  add("peak enemies", summary.peak_enemies, en.cap, summary.peak_enemies === null || summary.peak_enemies <= en.cap);
  return rows;
}

/** Recompute the whole summary from a raw record (deterministic). */
export function summarize(raw, opts) {
  const longMs = opts.long ?? raw.opts?.long ?? 50;
  const windowS = opts.window ?? raw.opts?.window ?? 10;
  const frames = toFrames(raw.frames || []);
  const samples = raw.samples || [];
  const t0 = raw.gotoAt ?? raw.t0 ?? (raw.frames?.[0] ?? 0);
  const ms = raw.measureStart ?? t0;
  const me = raw.measureEnd ?? (raw.frames?.length ? raw.frames[raw.frames.length - 1] : ms);
  const inMeasure = frames.filter((f) => f.ts >= ms && f.ts < me);
  const measure = stats(inMeasure.map((f) => f.dt), longMs);
  const wins = windows(frames, samples, ms, me, windowS, longMs);
  const fpsList = wins.filter((w) => w.frames > 0).map((w) => w.fps);
  const enemiesAll = samples.filter((s) => s[0] >= ms && s[0] < me).map((s) => s[1]).filter((x) => typeof x === "number");
  const peak = enemiesAll.length ? Math.max(...enemiesAll) : null;
  let fpsAtPeak = null;
  if (peak !== null && peak > 0) {
    const hot = wins.filter((w) => w.enemies_max !== null && w.enemies_max >= 0.66 * peak && w.frames > 0);
    if (hot.length) fpsAtPeak = Math.min(...hot.map((w) => w.fps));
  }
  const ld = loaderCheck(raw.loading);
  const loadFrames = raw.gotoAt !== undefined && raw.loadDoneAt !== undefined && raw.loadDoneAt !== null
    ? frames.filter((f) => f.ts > raw.gotoAt && f.ts <= raw.loadDoneAt) : [];
  const firstLive = raw.loadDoneAt != null ? frames.find((f) => f.ts > raw.loadDoneAt) : undefined;
  const loading = {
    ...ld,
    duration_s: raw.gotoAt != null && raw.loadDoneAt != null ? r1((raw.loadDoneAt - raw.gotoAt) / 100) / 10 : null,
    go_to_first_live_frame_s: raw.gotoAt != null && firstLive ? r1((firstLive.ts - raw.gotoAt) / 100) / 10 : null,
    longest_frame_ms: loadFrames.length ? r1(Math.max(...loadFrames.map((f) => f.dt))) : null,
    timed_out: Boolean(raw.loadTimeout),
  };
  const baked = samples.map((s) => s[3]).filter((x) => typeof x === "number");
  const memory = {
    baked_mb_start: baked.length ? r1(baked[0]) : null,
    baked_mb_end: baked.length ? r1(baked[baked.length - 1]) : null,
    baked_mb_peak: baked.length ? r1(Math.max(...baked)) : null,
    js_heap_mb_start: raw.jsHeap?.start != null ? r1(raw.jsHeap.start / 1e6) : null,
    js_heap_mb_end: raw.jsHeap?.end != null ? r1(raw.jsHeap.end / 1e6) : null,
  };
  const from = raw.gotoAt ?? ms;
  const longList = frames.filter((f) => f.ts >= from && f.dt > longMs)
    .map((f) => {
      const phase = raw.loadDoneAt != null && f.ts <= raw.loadDoneAt ? "loading" : f.ts < ms ? "warmup" : f.ts < me ? "measure" : "after";
      return { at_s: r1((f.ts - from) / 1000), dt_ms: r1(f.dt), phase, ...attribute(f.ts - f.dt, f.ts, raw.spans, raw.loaf) };
    })
    .sort((a, b) => b.dt_ms - a.dt_ms || a.at_s - b.at_s);
  const causes = new Map();
  for (const l of longList) {
    const c = causes.get(l.cause) || { cause: l.cause, frames: 0, longest_ms: 0, phases: new Set() };
    c.frames++; c.longest_ms = Math.max(c.longest_ms, l.dt_ms); c.phases.add(l.phase);
    causes.set(l.cause, c);
  }
  const causeTable = [...causes.values()].map((c) => ({ ...c, phases: [...c.phases].sort().join(", ") }))
    .sort((a, b) => b.longest_ms - a.longest_ms || a.cause.localeCompare(b.cause));
  const maxGap = frames.length ? Math.max(...frames.map((f) => f.dt)) : 0;
  const hidden = (raw.visibility || []).some((v) => v[1] === "hidden" && v[0] < me && v[0] >= from);
  const medFps = fpsList.length ? [...fpsList].sort((a, b) => a - b)[Math.floor(fpsList.length / 2)] : null;
  const env = { ...(raw.env || {}), hidden_during_run: hidden, max_gap_ms: maxGap, median_fps: medFps };
  const verdict = classify(env);
  const summary = {
    label: raw.label || "run",
    kind: verdict.kind,
    reasons: verdict.reasons,
    long_ms: longMs,
    window_s: windowS,
    measured_s: r1((me - ms) / 1000),
    measure: { ...measure, fps: r1(inMeasure.length / Math.max(0.001, (me - ms) / 1000)) },
    worst_window_fps: fpsList.length ? Math.min(...fpsList) : null,
    peak_enemies: peak,
    fps_at_peak: fpsAtPeak,
    windows: wins,
    tier_changes: tierChanges(samples),
    loading,
    memory,
    long_frames: longList.slice(0, 50),
    causes: causeTable,
    errors: raw.errors || [],
    trace_available: Array.isArray(raw.spans) && raw.spans.length > 0,
    loaf_available: Boolean(raw.loafSupported),
  };
  return summary;
}

const fmt = (x) => (x === null || x === undefined ? "–" : String(x));

export function renderMd(summary, env, budgetRows) {
  const over = budgetRows.filter((r) => !r.ok);
  const verdict = `${summary.kind.toUpperCase()} · ${budgetRows.length ? (over.length ? `OVER BUDGET (${over.length})` : "within budget") : "no budget given"}`;
  const L = [];
  L.push(`# Perf probe — ${summary.label} — ${verdict}`, "");
  if (summary.kind === "orientation") {
    L.push(`Orientation only, not a measurement: ${summary.reasons.join("; ")}. Use these numbers for same-machine before/after comparisons; confirm absolute claims in a visible GPU browser on AC power.`, "");
  }
  L.push("## Conditions", "");
  L.push(`- Browser: ${fmt(env.browser)}${env.channel ? ` (${env.channel})` : ""}, ${env.headless ? "headless" : "headed"}, ${fmt(env.browser_version)}`);
  L.push(`- GPU renderer: ${fmt(env.gpu_renderer)}`);
  L.push(`- Window: ${fmt(env.viewport)} @ DPR ${fmt(env.dpr)}${env.mobile_emulation ? ", mobile emulation" : ""}; refresh ≈ ${fmt(env.refresh_hz)} Hz`);
  L.push(`- Power: ${fmt(env.power)}; load average ${fmt(env.load_avg)} on ${fmt(env.cpus)} cores; sleep during run: ${fmt(env.sleep_during_run)}`);
  L.push(`- URL: ${fmt(env.url)}; ready after ≈ ${fmt(env.ready_s)} s (navigation → ready signal); entered: ${fmt(env.goto)} ${env.params ? JSON.stringify(env.params) : ""}`);
  L.push(`- Trace spans: ${summary.trace_available ? "yes" : "no"}; Long Animation Frames: ${summary.loaf_available ? "yes" : "no"}`, "");
  if (budgetRows.length) {
    L.push("## Budget", "", "| Check | Actual | Limit | Result |", "|---|---|---|---|");
    for (const r of budgetRows) L.push(`| ${r.check} | ${fmt(r.actual)} | ${fmt(r.limit)} | ${r.ok ? "ok" : "OVER"} |`);
    L.push("");
  }
  const m = summary.measure;
  L.push("## Measured window", "");
  L.push(`${fmt(summary.measured_s)} s: ${fmt(m.fps)} fps average, median ${fmt(m.median_ms)} ms, p90 ${fmt(m.p90_ms)} ms, p95 ${fmt(m.p95_ms)} ms, p99 ${fmt(m.p99_ms)} ms, longest ${fmt(m.longest_ms)} ms, ${fmt(m.long_frames)} frames > ${summary.long_ms} ms. Worst ${summary.window_s} s window: ${fmt(summary.worst_window_fps)} fps. Peak enemies ${fmt(summary.peak_enemies)}, lowest fps near the peak ${fmt(summary.fps_at_peak)}.`, "");
  L.push(`| Window s | fps | median | p90 | p95 | p99 | longest | > ${summary.long_ms} ms | enemies | tier |`, "|---|---|---|---|---|---|---|---|---|---|");
  for (const w of summary.windows) L.push(`| ${w.from_s}–${w.to_s} | ${fmt(w.fps)} | ${fmt(w.median_ms)} | ${fmt(w.p90_ms)} | ${fmt(w.p95_ms)} | ${fmt(w.p99_ms)} | ${fmt(w.longest_ms)} | ${w.long_frames} | ${fmt(w.enemies_max)} | ${fmt(w.tier)} |`);
  L.push("");
  const ld = summary.loading;
  L.push("## Loading", "");
  if (ld.seen) {
    L.push(`Loader ${fmt(ld.duration_s)} s; Go → first live frame ${fmt(ld.go_to_first_live_frame_s)} s; longest frame while loading ${fmt(ld.longest_frame_ms)} ms; percent only grows: ${fmt(ld.monotonic)}; ends at 100: ${fmt(ld.ends_at_100)}${ld.timed_out ? "; TIMED OUT" : ""}.`, "");
  } else L.push("No loader observed (the game exposes no state().perf.loading, or loading ended before the probe attached).", "");
  L.push("## Memory", "");
  L.push(`Baked art MB (game's own count): start ${fmt(summary.memory.baked_mb_start)}, end ${fmt(summary.memory.baked_mb_end)}, peak ${fmt(summary.memory.baked_mb_peak)}. JS heap MB (Chromium only): start ${fmt(summary.memory.js_heap_mb_start)}, end ${fmt(summary.memory.js_heap_mb_end)}. GPU and decoded-image memory are not visible here.`, "");
  if (summary.tier_changes.length) {
    L.push("## Quality tier changes", "");
    for (const t of summary.tier_changes) L.push(`- at ${t.at_ms} ms: ${t.from} → ${t.to}`);
    L.push("");
  }
  L.push("## Long-frame causes", "");
  if (summary.causes.length) {
    L.push("| Cause | Frames | Longest ms | When |", "|---|---|---|---|");
    for (const c of summary.causes) L.push(`| ${c.cause} | ${c.frames} | ${c.longest_ms} | ${c.phases} |`);
    L.push("", "Longest frames:", "");
    for (const l of summary.long_frames.slice(0, 15)) L.push(`- ${l.dt_ms} ms at ${l.at_s} s (${l.phase}): ${l.spans.join(", ") || l.cause}${l.loaf.length ? ` · loaf: ${l.loaf.join(", ")}` : ""}`);
  } else L.push("No frames over the threshold.");
  L.push("");
  if (summary.errors.length) L.push("## Errors", "", ...summary.errors.map((e) => `- ${e}`), "");
  L.push("Not checked by this run: real phones, Safari, other browsers and windows than the one above, GPU memory, smoothness by eye.");
  return L.join("\n") + "\n";
}

// ---------- environment probes (Node side) ----------

function run(cmd, args, timeout = 20000) {
  return new Promise((resolve) => {
    execFile(cmd, args, { timeout, maxBuffer: 128 * 1024 * 1024 }, (err, stdout) => resolve(err ? null : String(stdout)));
  });
}

async function powerState() {
  if (process.platform === "darwin") {
    const out = await run("pmset", ["-g", "batt"]);
    if (!out) return "unknown";
    if (/'AC Power'/.test(out)) return "ac";
    if (/'Battery Power'/.test(out)) return "battery";
    return "unknown";
  }
  if (process.platform === "linux") {
    try {
      const dir = "/sys/class/power_supply";
      for (const n of fs.readdirSync(dir)) {
        const p = path.join(dir, n);
        const type = fs.existsSync(path.join(p, "type")) ? fs.readFileSync(path.join(p, "type"), "utf8").trim() : "";
        if (type === "Mains" && fs.existsSync(path.join(p, "online"))) return fs.readFileSync(path.join(p, "online"), "utf8").trim() === "1" ? "ac" : "battery";
      }
    } catch { /* fall through */ }
  }
  return "unknown";
}

export function sleptBetween(pmsetLog, startMs, endMs) {
  const re = /^(\d{4}-\d\d-\d\d) (\d\d:\d\d:\d\d) ([+-]\d\d)(\d\d)\s+(Sleep|DarkWake|Wake)\b/;
  for (const line of pmsetLog.split("\n")) {
    const m = re.exec(line);
    if (!m || m[5] !== "Sleep") continue;
    const t = Date.parse(`${m[1]}T${m[2]}${m[3]}:${m[4]}`);
    if (t >= startMs && t <= endMs) return true;
  }
  return false;
}

async function sleepDuring(startMs, endMs) {
  if (process.platform !== "darwin") return "unknown";
  const out = await run("pmset", ["-g", "log"], 30000);
  if (!out) return "unknown";
  return sleptBetween(out, startMs, endMs);
}

// The probe itself and its ancestors (e.g. a gate whose command line matches) never count.
async function selfAndAncestors() {
  const ids = new Set([String(process.pid), String(process.ppid)]);
  let pid = String(process.ppid);
  for (let i = 0; i < 12 && pid && pid !== "0" && pid !== "1"; i++) {
    const out = await run("ps", ["-o", "ppid=", "-p", pid], 5000);
    pid = out ? out.trim() : "";
    if (pid) ids.add(pid);
  }
  return ids;
}

async function otherAutomation() {
  const out = await run("pgrep", ["-f", "ms-playwright|predeploy"], 5000);
  if (!out) return false;
  const mine = await selfAndAncestors();
  return out.split("\n").map((l) => l.trim()).some((pid) => pid && !mine.has(pid));
}

// Playwright resolver — identical in every browser script of this plugin; change all copies together.
async function loadPlaywright(root, flagDir) {
  const bases = [flagDir, root, root && path.join(root, "game")].filter(Boolean).map((d) => path.resolve(d));
  const tried = [];
  for (const base of [...new Set(bases)]) {
    tried.push(path.join(base, "node_modules"));
    try { return createRequire(path.join(base, "package.json"))("playwright"); } catch { /* next */ }
  }
  try { return await import("playwright"); } catch { /* fall through to the message */ }
  throw new Error(
    "Playwright not found (looked in " + tried.join(", ") + " and the default module path).\n" +
    "Install it as a dev dependency of the game: cd game && npm i -D playwright && npx playwright install chromium webkit\n" +
    "or, if the game's package.json is at the project root: npm i -D playwright && npx playwright install chromium webkit\n" +
    "or pass --playwright <dir> (a folder whose node_modules has playwright)."
  );
}

// Debug API switch: the game installs window.__game only with ?test=1.
function withTestParam(url, param) {
  if (!param) return url;
  const u = new URL(url);
  const [k, v = "1"] = param.split("=");
  if (!u.searchParams.has(k)) u.searchParams.set(k, v);
  return u.toString();
}

// ---------- in-page recorder ----------

/* Runs inside the page. Records rAF timestamps for the whole run; samples state().perf;
   no CDP round trips during measurement. */
async function recorder(o) {
  const g = window.__game || null;
  const st = () => { try { return g && typeof g.state === "function" ? g.state() : null; } catch { return null; } };
  const out = { frames: [], samples: [], visibility: [], loading: [], loaf: [], errors: [], t0: performance.now() };
  out.visibility.push([performance.now(), document.visibilityState]);
  const onVis = () => out.visibility.push([performance.now(), document.visibilityState]);
  document.addEventListener("visibilitychange", onVis);
  let po = null;
  try {
    // observe() ignores unknown entry types without throwing (WebKit, Firefox): check support first.
    const types = (typeof PerformanceObserver !== "undefined" && PerformanceObserver.supportedEntryTypes) || [];
    if (!types.includes("long-animation-frame")) throw new Error("long-animation-frame not supported");
    po = new PerformanceObserver((list) => {
      for (const e of list.getEntries()) {
        if (out.loaf.length > 2000) break;
        out.loaf.push({ start: e.startTime, dur: e.duration, scripts: (e.scripts || []).slice(0, 5).map((s) => ({ src: String(s.sourceURL || "").split("/").pop(), fn: s.sourceFunctionName || "", invoker: s.invoker || "", dur: s.duration })) });
      }
    });
    po.observe({ type: "long-animation-frame", buffered: false });
    out.loafSupported = true;
  } catch { out.loafSupported = false; }
  const heap = () => (performance.memory ? performance.memory.usedJSHeapSize : null);
  out.jsHeap = { start: heap(), end: null };
  if (o.goto) {
    // A failed goto ends the run at once: measuring the wrong screen is worse than measuring nothing.
    if (!g || typeof g.goto !== "function") { out.gotoFailed = "window.__game.goto is missing (open the URL with ?test=1, or drop --goto)"; return out; }
    out.gotoAt = performance.now();
    try { const r = g.goto(o.goto, o.params || undefined); if (r && typeof r.then === "function") r.catch((e) => { out.gotoFailed = "goto: " + (e && e.message); }); }
    catch (e) { out.gotoFailed = "goto: " + (e && e.message); return out; }
  }
  const start = performance.now();
  let lastSample = -1e9, sawLoading = false;
  out.loadDoneAt = out.gotoAt === undefined ? start : null;
  out.measureStart = null;
  return await new Promise((resolve) => {
    const finish = (now) => {
      out.measureEnd = now;
      out.jsHeap.end = heap();
      document.removeEventListener("visibilitychange", onVis);
      if (po) try { po.disconnect(); } catch { /* ignore */ }
      try { const s = st(); if (s && s.gpu && s.gpu.lost) out.errors.push("graphics lost during the run (state().gpu.lost)"); } catch { /* ignore */ }
      try {
        const tr = g && g.trace;
        const spans = tr && typeof tr.spans === "function" ? tr.spans() : Array.isArray(tr) ? tr : null;
        if (spans) out.spans = spans.filter((s) => s[0] + s[1] >= out.t0).slice(-20000).map((s) => [s[0], s[1], String(s[2])]);
      } catch (e) { out.errors.push("trace: " + (e && e.message)); }
      resolve(out);
    };
    const frame = (ts) => {
      if (out.gotoFailed) { finish(ts); return; }
      out.frames.push(ts);
      const loadingPhase = out.loadDoneAt === null;
      if (ts - lastSample >= (loadingPhase ? 50 : o.sampleMs)) {
        lastSample = ts;
        const s = st();
        const p = (s && s.perf) || null;
        const L = p && p.loading;
        if (loadingPhase) {
          if (L && typeof L.pct === "number") {
            sawLoading = true;
            out.loading.push([ts, L.pct]);
            if (L.pct >= 100) out.loadDoneAt = ts;
          } else if (sawLoading) out.loadDoneAt = ts;
          else if (ts - out.gotoAt > 1000) out.loadDoneAt = out.gotoAt;
        }
        out.samples.push([ts, p && typeof p.enemies === "number" ? p.enemies : null, p && p.tier != null ? p.tier : null,
          p && typeof p.bakedMB === "number" ? p.bakedMB : null, s && s.screen != null ? String(s.screen) : null]);
      }
      if (out.loadDoneAt === null && ts - start > o.loadTimeout) { out.errors.push("loading did not finish within --load-timeout"); out.loadTimeout = true; out.loadDoneAt = ts; }
      if (out.loadDoneAt !== null && out.measureStart === null) out.measureStart = Math.max(ts, out.loadDoneAt + o.warmup * 1000);
      if (out.measureStart !== null && ts >= out.measureStart + o.seconds * 1000) { finish(ts); return; }
      requestAnimationFrame(frame);
    };
    requestAnimationFrame(frame);
  });
}

async function pageEnv() {
  let renderer = null;
  try {
    const c = document.createElement("canvas");
    const gl = c.getContext("webgl") || c.getContext("experimental-webgl");
    if (gl) {
      const ext = gl.getExtension("WEBGL_debug_renderer_info");
      renderer = String(gl.getParameter(ext ? ext.UNMASKED_RENDERER_WEBGL : gl.RENDERER));
      const lose = gl.getExtension("WEBGL_lose_context");
      if (lose) lose.loseContext();
    }
  } catch { /* none */ }
  let charging = null;
  try { if (navigator.getBattery) charging = (await navigator.getBattery()).charging; } catch { /* none */ }
  const ts = [];
  await new Promise((res) => { const f = (t) => { ts.push(t); if (ts.length < 31) requestAnimationFrame(f); else res(); }; requestAnimationFrame(f); });
  const dts = ts.slice(1).map((t, i) => t - ts[i]).sort((a, b) => a - b);
  const med = dts[Math.floor(dts.length / 2)] || 16.7;
  return { renderer, charging, refresh: Math.round(1000 / med), dpr: window.devicePixelRatio, ua: navigator.userAgent };
}

// ---------- main ----------

const HELP = `perf_probe.mjs — frame times, loading and memory of a running web game, no screenshots.
Usage: nice -n 15 node perf_probe.mjs --root . --url URL [--goto SCREEN --params JSON] [--label NAME]
       [--test-param k=v (default test=1) | --no-test-param] [--playwright DIR]
       [--seconds 60] [--warmup 2] [--window 10] [--long 50] [--browser chromium|webkit|firefox]
       [--channel chrome] [--headless] [--viewport 1300x750] [--dpr 2] [--mobile] [--quality TIER]
       [--budget design/perf-budget.json] [--profile desktop|phone] [--out DIR] [--strict]
       node perf_probe.mjs --root . --summarize RAW.json [--budget …] [--profile …] [--out DIR]
Exit: 0 ok · 1 over budget · 2 error · 3 --strict and only orientation. See the file header.`;

function readJson(p, what) {
  try { return JSON.parse(fs.readFileSync(p, "utf8")); } catch (e) { throw new Error(`cannot read ${what} ${p}: ${e.message}`); }
}

function writeOutputs(outDir, label, record, md) {
  fs.mkdirSync(outDir, { recursive: true });
  const base = path.join(outDir, `perf-${label}`);
  fs.writeFileSync(`${base}.json`, JSON.stringify(record, null, 1) + "\n");
  fs.writeFileSync(`${base}.md`, md);
  return base;
}

async function main(argv) {
  let a;
  try { a = parseArgs(argv); } catch (e) { console.error(e.message); console.error(HELP); return 2; }
  if (a.help) { console.log(HELP); return 0; }
  const root = path.resolve(a.root);
  const rp = (p) => (path.isAbsolute(p) ? p : path.join(root, p));
  let budget = null;
  try { if (a.budget) budget = readJson(rp(a.budget), "budget"); } catch (e) { console.error(e.message); return 2; }
  const prof = pickProfile(budget, a.profile);
  if (budget && !prof) { console.error(`budget has no profile "${a.profile}"`); return 2; }
  const day = new Date().toISOString().slice(0, 10);

  if (a.summarize) {
    let rec;
    try { rec = readJson(rp(a.summarize), "raw file"); } catch (e) { console.error(e.message); return 2; }
    const raw = rec.raw || rec;
    const summary = summarize(raw, { long: a.long, window: a.window });
    const rows = checkBudget(summary, prof);
    const md = renderMd(summary, raw.env || {}, rows);
    if (a.out) writeOutputs(rp(a.out), `${summary.label}-summary`, { raw, summary, budget: rows }, md);
    process.stdout.write(md);
    if (rows.some((r) => !r.ok)) return 1;
    return a.strict && summary.kind !== "measurement" ? 3 : 0;
  }

  if (!a.url) { console.error("--url is required (or --summarize)"); console.error(HELP); return 2; }
  let url;
  try { url = withTestParam(a.url, a.testParam); } catch (e) { console.error(`bad --url ${a.url}: ${e.message}`); return 2; }
  let params;
  try {
    if (a.params) params = a.params.startsWith("@") ? readJson(rp(a.params.slice(1)), "params") : JSON.parse(a.params);
  } catch (e) { console.error(`--params is not valid JSON: ${e.message}`); return 2; }
  const label = (a.label || a.goto || "run").replace(/[^A-Za-z0-9._-]+/g, "-");
  const outDir = rp(a.out || `reviews/${day}_perf-${label}`);
  let pw;
  try { pw = await loadPlaywright(root, a.playwright); } catch (e) { console.error(e.message); return 2; }
  const engine = pw[a.browser];
  if (!engine) { console.error(`unknown browser ${a.browser}`); return 2; }

  const other = await otherAutomation();
  if (other) console.error("warning: another Playwright browser or release check is running; numbers will be orientation only");
  const [w, h] = a.viewport.split("x").map(Number);
  const env = {
    url, goto: a.goto || null, params: params || null, browser: a.browser, channel: a.channel || null,
    headless: a.headless, viewport: a.viewport, dpr: a.dpr, mobile_emulation: a.mobile,
    platform: `${process.platform} ${os.release()}`, cpus: os.cpus().length,
    other_automation: other, power: await powerState(),
  };
  let browser;
  let raw;
  const runStart = Date.now();
  try {
    const launch = { headless: a.headless, args: a.browser === "chromium" ? ["--mute-audio"] : [] };
    if (a.channel) launch.channel = a.channel;
    browser = await engine.launch(launch);
    env.browser_version = browser.version();
    const ctxOpts = { viewport: { width: w, height: h }, deviceScaleFactor: a.dpr };
    if (a.mobile) Object.assign(ctxOpts, { isMobile: a.browser !== "firefox", hasTouch: true });
    const ctx = await browser.newContext(ctxOpts);
    const page = await ctx.newPage();
    const errors = [];
    page.on("pageerror", (e) => errors.push(`pageerror: ${e.message}`));
    page.on("console", (m) => { if (m.type() === "error") errors.push(`console: ${m.text()}`); });
    await page.bringToFront();
    await page.goto(url, { waitUntil: "load", timeout: a.timeout });
    try {
      await page.waitForFunction(() => (window.__game && window.__game.ready === true) || document.documentElement.dataset.gameReady === "1", null, { timeout: a.timeout });
    } catch {
      console.error("the game never signalled ready (window.__game.ready or data-game-ready=\"1\")");
      return 2;
    }
    env.ready_s = await page.evaluate(() => Math.round(performance.now() / 100) / 10);
    await page.evaluate((q) => {
      const s = window.__game && window.__game.settings;
      if (s && typeof s.set === "function") {
        try { s.set("music", 0); s.set("sfx", 0); } catch { /* ignore */ }
        if (q) try { s.set("quality", q); } catch { /* ignore */ }
      }
    }, a.quality || null);
    const pe = await page.evaluate(pageEnv);
    Object.assign(env, { gpu_renderer: pe.renderer, refresh_hz: pe.refresh, user_agent: pe.ua, page_dpr: pe.dpr });
    if (pe.charging === false && env.power === "unknown") env.power = "battery";
    if (pe.charging === true && env.power === "unknown") env.power = "ac";
    const la = os.loadavg()[0];
    env.load_avg = Math.round(la * 100) / 100;
    env.load_per_core = Math.round((la / env.cpus) * 100) / 100;
    const total = (a.seconds + a.warmup) * 1000 + a.loadTimeout + 30000;
    // page.evaluate takes one argument and has no timeout option: bound the run with a timer.
    let timer;
    const overrun = new Promise((_, reject) => { timer = setTimeout(() => reject(new Error(`the in-page recorder did not finish within ${Math.round(total / 1000)} s`)), total); });
    try {
      raw = await Promise.race([page.evaluate(recorder, { goto: a.goto || null, params: params || null, seconds: a.seconds, warmup: a.warmup, sampleMs: a.sampleMs, loadTimeout: a.loadTimeout }), overrun]);
    } finally { clearTimeout(timer); }
    raw.errors = [...(raw.errors || []), ...errors.slice(0, 50)];
    if (raw.gotoFailed) {
      console.error(`nothing measured: ${raw.gotoFailed}`);
      return 2;
    }
  } catch (e) {
    console.error(`run failed: ${String((e && e.message) || e).split("\n")[0]}`);
    return 2;
  } finally {
    if (browser) await browser.close().catch(() => {});
  }
  const runEnd = Date.now();
  env.sleep_during_run = await sleepDuring(runStart, runEnd);
  env.load_avg_end = Math.round(os.loadavg()[0] * 100) / 100;
  raw.env = env;
  raw.label = label;
  raw.opts = { long: a.long, window: a.window, seconds: a.seconds, warmup: a.warmup };
  const summary = summarize(raw, { long: a.long, window: a.window });
  const rows = checkBudget(summary, prof);
  const md = renderMd(summary, env, rows);
  const base = writeOutputs(outDir, label, { raw, summary, budget: rows }, md);
  process.stdout.write(md);
  console.error(`wrote ${base}.json and ${base}.md`);
  if (rows.some((r) => !r.ok)) return 1;
  return a.strict && summary.kind !== "measurement" ? 3 : 0;
}

const invoked = process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href;
if (invoked) main(process.argv.slice(2)).then((code) => process.exit(code), (e) => { console.error(e); process.exit(2); });
