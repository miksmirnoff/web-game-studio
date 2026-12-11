#!/usr/bin/env node
/**
 * viewport_walk.mjs — play a list of steps in a headless browser at every window of the
 * viewport matrix; screenshot, measure the DOM text and controls, collect errors.
 *
 * Purpose:  The smoke test, the layout walk and the frame capture of the testing skill.
 *           Per viewport: load the game, wait for the ready signal, mute it, run the steps
 *           (URL or window.__game driven), screenshot named moments, and measure on each shot:
 *           smallest font, words on screen, text off-screen or clipped, tap targets below the
 *           minimum, tight gaps and overlaps between controls, controls covered at their center
 *           (elementFromPoint), mixed letter case on controls, canvas text overflow reported by
 *           the game. Collects console errors, page errors, failed requests, crashes and every
 *           outbound URL (stubbed, never visited). A gate compares the flags with an accepted
 *           baseline, per viewport; new flags are re-run once to separate capture artifacts.
 *           Graphics loss: with the debug API, state().gpu is read after every shot and at the end
 *           of each window; a lost context re-runs that window once, and a second loss records the
 *           flag "gpu-lost" and fails the walk (exit 1), so broken frames never pass as OK.
 *
 * Usage:
 *   nice -n 15 node viewport_walk.mjs walk --root . --url http://localhost:5173/ \
 *       [--steps game/tests/walk.json] [--viewport phone-s=667x375@2:touch ...] [--matrix auto|default] \
 *       [--only phone-s,laptop] [--browser chromium|webkit|firefox] [--out reviews/YYYY-MM-DD_viewport-walk] \
 *       [--baseline game/tests/baselines/walk-flags.json] [--no-rerun] [--network slow-3g|fast-3g] \
 *       [--thresholds file.json] [--allow-host fonts.example.com] [--timeout 15000] \
 *       [--allow-console-errors] [--no-wait-idle] [--idle-timeout 600] \
 *       [--test-param test=1 | --no-test-param] [--playwright game]
 *   node viewport_walk.mjs plan   --root . [--url …] [--steps …] [--viewport …] [--matrix …]   (no browser)
 *   node viewport_walk.mjs flags  --root . --report <out>/walk.json --baseline <flags.json>     (no browser)
 *   node viewport_walk.mjs accept --root . --report <out>/walk.json --baseline <flags.json> \
 *       --viewports phone-s,laptop|all --decision D-031 [--note "why"] [--archive dir]       (after GATE-BASELINE)
 *
 * Viewport matrix (first match wins): --viewport (repeatable) > the steps file's "viewports" >
 *   <root>/design/viewports.json (written by game-ux-ui) > the built-in default (the six reference
 *   rows of design/viewports.json). --matrix default skips the file. --only takes ids or WxH.
 *   --viewport form: [id=]WxH[@dpr][:touch|:mouse]; dpr 2 and mouse unless given; id defaults to WxH.
 *   design/viewports.json rows: {"id","w","h","dpr","input":"touch"|"mouse"}; steps-file rows may
 *   use the same keys or {"name","width","height","dpr","touch"}.
 *
 * Debug API switch: the game installs window.__game only when the URL has ?test=1. The walk adds
 *   --test-param (default test=1) to every URL it opens unless --no-test-param is given; the report
 *   header prints the URL actually opened.
 *
 * Steps file (JSON; see templates/walk-steps.example.json):
 *   { "url": "http://localhost:5173/", "viewports": [{ "id": "phone-s", "w": 667, "h": 375,
 *     "dpr": 2, "input": "touch" }], "thresholds": { "touch": { "minTarget": 44, "minGap": 8, "minFont": 10 } },
 *     "allowHosts": ["fonts.example.com"],
 *     "steps": [ { "action": "shot", "name": "title" },
 *                { "action": "click", "text": "Play", "expect": { "path": "screen", "equals": "map" } },
 *                { "action": "goto", "screen": "dialogue", "params": { "line": "n1.intro.03" } },
 *                { "action": "frames", "name": "harbor", "times": [0, 1, 2.5], "via": "step" },
 *                { "action": "call", "method": "resume" } ] }
 *   Actions: load {url} · goto {screen, params} · click {selector|text|role+name|x,y} · key {key, expectFocus}
 *            drag {from, to, steps, duration} · wait {ms} · waitState {path, equals|eq|gte|lte|truthy|in, timeout}
 *            waitSelector {selector} · call {method, args} · setting {key, value} · shot {name, measure}
 *            measure {name} · frames {name, times[s], via: step|clock} · assertText {text}
 *   drag: from/to are targets — {x, y} (fractions 0–1 of the window), {text} or {selector}; "steps"
 *     intermediate moves (default 12) over "duration" ms (default 300). Mouse windows use page.mouse;
 *     touch windows send touch events in Chromium; WebKit and Firefox fall back to the mouse and the
 *     step records a note. The same drag spec is used by game-release's smoke.mjs.
 *     Touch drags reach a canvas game only when it sets `touch-action: none` on the canvas; otherwise
 *     the browser takes the gesture (`pointercancel`) — for a drag-to-play game that is a real defect;
 *     for a tap game do not use drag steps on touch windows (mark them "mouseOnly").
 *   Click and drag x,y fractions are of the window, not of the canvas: in a letterboxed game, aim
 *     inside the drawn area.
 *   "frames via step" and "call step" pause the game's clock until resume(): add
 *     {"action":"call","method":"resume"} before any real-time step (waitState, wait, frames via clock).
 *   Any step may carry "expect" (same fields as waitState), "settle" (ms) and "continueOnFail".
 *   "touchOnly"/"mouseOnly": true — the step runs only in touch / mouse windows (smoke.mjs semantics);
 *     elsewhere it is skipped and listed under the report's step notes.
 *   Without a steps file the walk is a smoke test: load, ready, one shot named "start".
 *
 * Game contract (window.__game, defined by game-engine's references/debug-contract.md; everything
 *   optional, degrades to URL steps): ready (or <html data-game-ready="1">) · goto(screenId, params?)
 *   · state() → { screen, …, textFit?, line? } · settings.set(key, value) · step?(ms) · resume?().
 *   state().screen, when present, is waited for after every goto. Sound: Chromium runs with
 *   --mute-audio; WebKit and Firefox have no flag, so the game must set its master gain to 0 when
 *   navigator.webdriver is true; the walk also calls settings.set("music", 0) and ("sfx", 0).
 *
 * Inputs:   the URL of a running build (local dev server or a local static server), optional steps,
 *           thresholds and baseline; <root>/design/viewports.json for the matrix.
 * Outputs:  <out>/shots/<viewport id>/<name>.png, <out>/walk.json, <out>/walk.md (verdict first).
 * Deps:     Node 18+. Playwright: see the resolver note — --playwright, <root>/node_modules,
 *           <root>/game/node_modules. Network: only the game URL; every other host is stubbed.
 * Exit:     0 all steps passed, no errors, no reproduced new flags (or no baseline given);
 *           1 a failed step, a page or console error, a failed same-origin request, the game never
 *             ready, a reproduced new flag, or a graphics loss (state().gpu.lost) seen twice;
 *           2 bad arguments, Playwright missing, or another automation browser still running
 *             after --idle-timeout.
 * Notes:    One browser at a time (the walk waits while another Playwright browser runs). Run under
 *           `nice -n 15`. Headless has no GPU: never judge frame rate or GPU effects from this walk.
 */
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { createRequire } from "node:module";
import { spawnSync } from "node:child_process";
import { pathToFileURL } from "node:url";

const DEFAULT_MATRIX = [
  { name: "phone-s", width: 667, height: 375, dpr: 2, touch: true },
  { name: "phone-l", width: 844, height: 390, dpr: 3, touch: true },
  { name: "tablet", width: 1024, height: 768, dpr: 2, touch: true },
  { name: "laptop", width: 1300, height: 750, dpr: 2, touch: false },
  { name: "desktop", width: 1440, height: 900, dpr: 2, touch: false },
  { name: "full-hd", width: 1920, height: 1080, dpr: 1, touch: false },
];
const DEFAULT_THRESHOLDS = {
  touch: { minTarget: 44, minGap: 8, minFont: 10 },
  mouse: { minTarget: 24, minGap: 4, minFont: 11.5 },
};
// Approximations of the browser devtools presets; verify against your target players' networks.
const NETWORKS = {
  "slow-3g": { offline: false, latency: 2000, downloadThroughput: 50000, uploadThroughput: 50000 },
  "fast-3g": { offline: false, latency: 560, downloadThroughput: 180000, uploadThroughput: 84000 },
};

const HELP = `viewport_walk.mjs — steps × viewport matrix: screenshots, DOM text metrics, errors (see file header).
Commands:
  walk    --url URL [--steps file.json] [--viewport [id=]WxH[@dpr][:touch|:mouse] ...] [--matrix auto|default]
          [--only id|WxH,...] [--browser chromium|webkit|firefox] [--out dir] [--baseline flags.json] [--no-rerun]
          [--network slow-3g|fast-3g] [--thresholds file.json] [--allow-host host] [--timeout ms]
          [--allow-console-errors] [--no-wait-idle] [--idle-timeout s] [--root .]
          [--test-param k=v (default test=1) | --no-test-param] [--playwright dir]
          Matrix: --viewport > steps file "viewports" > <root>/design/viewports.json > built-in default.
          Step actions include drag {from, to, steps, duration}; see the file header.
          Without --steps: smoke mode, one shot of the first screen in every window. The URL gets ?test=1.
  plan    same selection options; prints the resolved viewports, thresholds and steps; no browser
  flags   --report walk.json --baseline flags.json [--root .]
  accept  --report walk.json --baseline flags.json --viewports a,b|all --decision D-NNN [--note text] [--archive dir]
Exit: 0 ok · 1 failures or new flags · 2 bad arguments / Playwright missing / machine busy.`;

// ---------------- arguments ----------------
function parseArgs(argv) {
  const a = { _: [], viewport: [], allowHost: [], matrix: "auto", browser: "chromium", timeout: 15000, root: ".", rerun: true, waitIdle: true, idleTimeout: 600, testParam: "test=1" };
  for (let i = 0; i < argv.length; i++) {
    const k = argv[i];
    const v = argv[i + 1];
    const need = () => { if (v === undefined) throw new Error(`${k} needs a value`); i++; return v; };
    switch (k) {
      case "-h": case "--help": a.help = true; break;
      case "--root": a.root = need(); break;
      case "--url": a.url = need(); break;
      case "--steps": a.steps = need(); break;
      case "--viewport": a.viewport.push(need()); break;
      case "--matrix": a.matrix = need(); break;
      case "--only": a.only = need(); break;
      case "--browser": a.browser = need(); break;
      case "--out": a.out = need(); break;
      case "--baseline": a.baseline = need(); break;
      case "--no-rerun": a.rerun = false; break;
      case "--network": a.network = need(); break;
      case "--thresholds": a.thresholds = need(); break;
      case "--allow-host": a.allowHost.push(need()); break;
      case "--timeout": a.timeout = Number(need()); break;
      case "--allow-console-errors": a.allowConsoleErrors = true; break;
      case "--no-wait-idle": a.waitIdle = false; break;
      case "--idle-timeout": a.idleTimeout = Number(need()); break;
      case "--report": a.report = need(); break;
      case "--viewports": a.viewports = need(); break;
      case "--decision": a.decision = need(); break;
      case "--note": a.note = need(); break;
      case "--archive": a.archive = need(); break;
      case "--test-param": a.testParam = need(); break;
      case "--no-test-param": a.testParam = null; break;
      case "--playwright": a.playwright = need(); break;
      default:
        if (k.startsWith("--")) throw new Error(`unknown option ${k}`);
        a._.push(k);
    }
  }
  return a;
}

const rp = (root, p) => (path.isAbsolute(p) ? p : path.join(root, p));

function parseViewportSpec(s) {
  const m = String(s).match(/^(?:([a-z0-9][a-z0-9-]*)=)?(\d+)[x×](\d+)(?:@(\d+(?:\.\d+)?))?(?::(touch|mouse))?$/);
  if (!m) throw new Error(`bad --viewport ${s} (use 667x375@2:touch or phone-s=667x375@2:touch)`);
  const [, name, w, h, dpr, input] = m;
  return { name: name || `${w}x${h}`, width: Number(w), height: Number(h), dpr: dpr ? Number(dpr) : 2, touch: input === "touch" };
}

// One row of design/viewports.json ({id, w, h, dpr, input}) or of a steps file ({name, width, height, dpr, touch}).
function normViewport(v, where) {
  const width = Number(v.w ?? v.width), height = Number(v.h ?? v.height);
  if (!(width > 0 && height > 0)) throw new Error(`${where}: a viewport row needs w and h (or width and height): ${JSON.stringify(v)}`);
  const touch = v.input !== undefined ? v.input === "touch" : !!v.touch;
  return { name: String(v.id ?? v.name ?? `${width}x${height}`), width, height, dpr: Number(v.dpr ?? 2), touch };
}

function loadJson(file, what) {
  try { return JSON.parse(fs.readFileSync(file, "utf8")); }
  catch (e) { throw new Error(`cannot read ${what} ${file}: ${e.message}`); }
}

function resolvePlan(a) {
  const root = path.resolve(a.root);
  const stepsDoc = a.steps ? loadJson(rp(root, a.steps), "steps file") : {};
  let url = a.url || stepsDoc.url;
  // A local file path becomes a proper file:// URL (non-ASCII folder names break hand-made ones).
  if (url && !/^[a-z][a-z0-9+.-]*:/i.test(url) && fs.existsSync(rp(root, url))) url = pathToFileURL(rp(root, url)).href;
  if (a.matrix === "concept") throw new Error("--matrix concept: design/concept.md no longer lists window sizes; use design/viewports.json");
  if (!["auto", "default"].includes(a.matrix)) throw new Error("--matrix must be auto or default");
  const vpFile = path.join(root, "design", "viewports.json");
  let viewports, source;
  if (a.viewport.length) { viewports = a.viewport.map(parseViewportSpec); source = "--viewport"; }
  else if (Array.isArray(stepsDoc.viewports) && stepsDoc.viewports.length) { viewports = stepsDoc.viewports.map((v) => normViewport(v, "steps file")); source = "steps file"; }
  else if (a.matrix === "auto" && fs.existsSync(vpFile)) {
    const doc = loadJson(vpFile, "viewport matrix");
    const rows = Array.isArray(doc) ? doc : doc.viewports;
    if (!Array.isArray(rows) || !rows.length) throw new Error("design/viewports.json has no \"viewports\" rows");
    viewports = rows.map((v) => normViewport(v, "design/viewports.json")); source = "design/viewports.json";
  } else { viewports = DEFAULT_MATRIX; source = "built-in default matrix"; }
  if (a.only) {
    const keep = a.only.split(",").map((x) => x.trim()).filter(Boolean);
    const picked = viewports.filter((v) => keep.includes(v.name) || keep.includes(`${v.width}x${v.height}`));
    const avail = viewports.map((v) => `${v.name} ${v.width}x${v.height}`).join(", ");
    if (!picked.length) throw new Error(`--only ${a.only}: no viewport matches (available: ${avail}; matrix from ${source})`);
    const unknown = keep.filter((k) => !viewports.some((v) => v.name === k || `${v.width}x${v.height}` === k));
    if (unknown.length) throw new Error(`--only: unknown viewport id(s) ${unknown.join(", ")} (available: ${avail}; matrix from ${source})`);
    viewports = picked;
  }
  if (!viewports.length) throw new Error("no viewports selected");
  const th = JSON.parse(JSON.stringify(DEFAULT_THRESHOLDS));
  const extra = a.thresholds ? loadJson(rp(root, a.thresholds), "thresholds") : stepsDoc.thresholds;
  for (const k of ["touch", "mouse"]) if (extra && extra[k]) Object.assign(th[k], extra[k]);
  const steps = Array.isArray(stepsDoc.steps) && stepsDoc.steps.length ? stepsDoc.steps : [{ action: "shot", name: "start" }];
  const known = new Set(["load", "goto", "click", "drag", "key", "wait", "waitState", "waitSelector", "call", "setting", "shot", "measure", "frames", "assertText"]);
  steps.forEach((s, i) => { if (!known.has(s.action)) throw new Error(`step ${i + 1}: unknown action ${s.action}`); });
  if (!["chromium", "webkit", "firefox"].includes(a.browser)) throw new Error("--browser must be chromium, webkit or firefox");
  if (a.network && !NETWORKS[a.network]) throw new Error(`--network must be one of ${Object.keys(NETWORKS).join(", ")}`);
  if (url && a.testParam) {
    if (!/^[^=\s]+(=[^\s]*)?$/.test(a.testParam)) throw new Error("--test-param must look like test=1");
    url = withTestParam(url, a.testParam);
  }
  return { root, url, viewports, viewportSource: source, thresholds: th, steps, allowHosts: [...(stepsDoc.allowHosts || []), ...a.allowHost] };
}

// ---------------- flags and baseline ----------------
const norm = (s) => String(s ?? "").replace(/\s+/g, " ").replace(/\d+([.,]\d+)?/g, "#").trim().slice(0, 50);
const flagKey = (vp, shot, f) => `${vp}|${shot}|${f.kind}|${norm(f.target)}`;

function diffFlags(report, baseline) {
  const acc = (baseline && baseline.accepted) || {};
  const out = {};
  for (const vp of report.viewports) {
    const cur = new Set(vp.flags.map((f) => f.key));
    const base = acc[vp.name] ? new Set(acc[vp.name].flags) : null;
    out[vp.name] = base
      ? { hasBaseline: true, new: [...cur].filter((k) => !base.has(k)).sort(), gone: [...base].filter((k) => !cur.has(k)).sort() }
      : { hasBaseline: false, new: [...cur].sort(), gone: [] };
  }
  return out;
}

// ---------------- browser helpers ----------------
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

// The process itself and its ancestors (a shell or gate whose command line names ms-playwright).
function selfAndAncestors() {
  const ids = new Set([String(process.pid), String(process.ppid)]);
  let pid = String(process.ppid);
  for (let i = 0; i < 12 && pid && pid !== "0" && pid !== "1"; i++) {
    const r = spawnSync("ps", ["-o", "ppid=", "-p", pid], { encoding: "utf8" });
    pid = r.error ? "" : String(r.stdout || "").trim();
    if (pid) ids.add(pid);
  }
  return ids;
}

function otherAutomationBrowsers() {
  const r = spawnSync("pgrep", ["-f", "ms-playwright"], { encoding: "utf8" });
  if (r.error) return null; // pgrep unavailable: cannot check
  const mine = selfAndAncestors();
  return (r.stdout || "").split("\n").map((l) => l.trim()).filter((pid) => pid && !mine.has(pid));
}

async function waitIdle(a, ops) {
  if (!a.waitIdle) return true;
  const t0 = Date.now();
  for (;;) {
    const others = otherAutomationBrowsers();
    if (others === null || others.length === 0) {
      if (Date.now() - t0 > 1000) ops.push({ t: new Date().toISOString(), event: "waited for other automation browsers", seconds: Math.round((Date.now() - t0) / 1000) });
      return true;
    }
    if ((Date.now() - t0) / 1000 > a.idleTimeout) return false;
    process.stderr.write(`viewport_walk: another automation browser is running (${others.length} process(es)); waiting…\n`);
    await new Promise((r) => setTimeout(r, 5000));
  }
}

const frames2 = (page) => page.evaluate(() => Promise.race([
  new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => r(true)))),
  new Promise((r) => setTimeout(() => r(false), 1000)),
]));

function getPath(obj, p) {
  return String(p).split(".").reduce((o, k) => (o === null || o === undefined ? undefined : o[k]), obj);
}

function matches(v, e) {
  if ("eq" in e && !("equals" in e)) e = { ...e, equals: e.eq };  // "eq" is an alias (smoke.mjs uses it)
  if ("equals" in e) return JSON.stringify(v) === JSON.stringify(e.equals);
  if ("in" in e) return Array.isArray(e.in) && e.in.some((x) => JSON.stringify(x) === JSON.stringify(v));
  if ("gte" in e) return typeof v === "number" && v >= e.gte;
  if ("lte" in e) return typeof v === "number" && v <= e.lte;
  return Boolean(v);
}

// Same precedence as matches(): says which comparison failed ("gte 9", not "9").
function expectText(e) {
  if ("eq" in e && !("equals" in e)) e = { ...e, equals: e.eq };
  if ("equals" in e) return JSON.stringify(e.equals);
  if ("in" in e) return `in ${JSON.stringify(e.in)}`;
  if ("gte" in e) return `>= ${JSON.stringify(e.gte)}`;
  if ("lte" in e) return `<= ${JSON.stringify(e.lte)}`;
  return "truthy";
}

async function readState(page) {
  return page.evaluate(() => {
    try { const g = window.__game; return g && typeof g.state === "function" ? JSON.parse(JSON.stringify(g.state())) : null; }
    catch (e) { return { __error: String(e) }; }
  });
}

// state().gpu = { lost, reason, … } from the debug contract; null without the debug API.
async function readGpu(page) {
  const st = await readState(page).catch(() => null);
  return st && st.gpu && typeof st.gpu === "object" ? st.gpu : null;
}

async function waitState(page, e, timeout) {
  const t0 = Date.now();
  let last;
  for (;;) {
    const st = await readState(page);
    last = st === null ? undefined : getPath(st, e.path);
    if (st !== null && matches(last, e)) return { ok: true };
    if (Date.now() - t0 >= (e.timeout ?? timeout)) return { ok: false, error: `state.${e.path} = ${JSON.stringify(last)} (expected ${expectText(e)})${st === null ? " — no window.__game.state()" : ""}` };
    await new Promise((r) => setTimeout(r, 100));
  }
}

async function waitReady(page, timeout) {
  const t0 = Date.now();
  for (;;) {
    const s = await page.evaluate(() => ({
      api: typeof window.__game === "object" && window.__game !== null,
      ready: (window.__game && window.__game.ready === true) || document.documentElement.dataset.gameReady === "1",
      webdriver: navigator.webdriver === true,
    }));
    if (s.ready) return { ok: true, ms: Date.now() - t0, api: s.api, webdriver: s.webdriver };
    if (Date.now() - t0 >= timeout) return { ok: false, ms: Date.now() - t0, api: s.api, webdriver: s.webdriver };
    await new Promise((r) => setTimeout(r, 100));
  }
}

async function findTarget(page, step) {
  return page.evaluate((s) => {
    const visible = (el) => {
      const r = el.getBoundingClientRect();
      if (r.width <= 0 || r.height <= 0) return false;
      for (let e = el; e && e.nodeType === 1; e = e.parentElement) {
        const cs = getComputedStyle(e);
        if (cs.display === "none" || cs.visibility === "hidden" || Number(cs.opacity) <= 0.01) return false;
      }
      return true;
    };
    const desc = (el) => el.tagName.toLowerCase() + (el.id ? `#${el.id}` : "") + (el.classList.length ? `.${[...el.classList].slice(0, 2).join(".")}` : "");
    const clean = (t) => String(t || "").replace(/\s+/g, " ").trim().toLowerCase();
    let el = null;
    if (s.selector) el = [...document.querySelectorAll(s.selector)].find(visible) || null;
    else if (s.text || s.name) {
      const want = clean(s.text || s.name);
      const roleSel = s.role ? `[role="${s.role}"]${s.role === "button" ? ", button" : ""}${s.role === "link" ? ", a[href]" : ""}${s.role === "radio" ? ', input[type="radio"]' : ""}` : 'button, a[href], [role="button"], [role="link"], [role="tab"], [role="radio"], [role="menuitem"], input[type="button"], input[type="submit"], summary, [data-tap]';
      const cands = [...document.querySelectorAll(roleSel)].filter(visible);
      const label = (e) => clean(e.getAttribute("aria-label") || e.innerText || e.value || e.title);
      el = cands.find((e) => label(e) === want) || cands.find((e) => label(e).includes(want)) || null;
      if (!el && !s.role) {
        const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_ELEMENT);
        while (walker.nextNode()) { const e = walker.currentNode; if (clean(e.innerText) === want && visible(e)) { el = e; break; } }
      }
    }
    if (!el) return { found: false };
    const r = el.getBoundingClientRect();
    const cx = Math.min(innerWidth - 1, Math.max(0, r.left + r.width / 2));
    const cy = Math.min(innerHeight - 1, Math.max(0, r.top + r.height / 2));
    const hit = document.elementFromPoint(cx, cy);
    const topmost = !!hit && (hit === el || el.contains(hit));
    let cover = null;
    if (!topmost && hit) { let c = hit; let named = hit; while (c && c !== document.body) { if (c.id || c.getAttribute("role") || c.getAttribute("aria-label")) named = c; c = c.parentElement; } cover = desc(named); }
    return { found: true, cx, cy, desc: desc(el), topmost, cover };
  }, step);
}

// A drag end point: {x, y} as fractions (0–1) of the window or CSS px (> 1), or a {text}/{selector} target.
async function dragPoint(page, vp, t, which) {
  if (!t || typeof t !== "object") throw new Error(`drag needs "${which}": {x, y} fractions, {text} or {selector}`);
  if (typeof t.x === "number" && typeof t.y === "number") {
    const x = t.x <= 1 ? t.x * vp.width : t.x, y = t.y <= 1 ? t.y * vp.height : t.y;
    return { x, y, desc: `point ${Math.round(x)},${Math.round(y)}` };
  }
  const f = await findTarget(page, t);
  if (!f.found) throw new Error(`drag ${which} target not found or not visible: ${t.selector || t.text || t.name}`);
  if (which === "from" && !f.topmost) throw new Error(`drag start ${f.desc} is covered at its center by ${f.cover} (precondition failed)`);
  return { x: f.cx, y: f.cy, desc: f.desc };
}

// One drag gesture; the same spec as smoke.mjs: {from, to, steps = 12, duration = 300 ms}.
async function doDrag(page, browserName, vp, s) {
  const from = await dragPoint(page, vp, s.from, "from");
  const to = await dragPoint(page, vp, s.to, "to");
  const n = Math.max(1, Math.round(Number(s.steps ?? 12)));
  const pause = Math.max(0, Number(s.duration ?? 300)) / n;
  const at = (i) => [from.x + ((to.x - from.x) * i) / n, from.y + ((to.y - from.y) * i) / n];
  const out = { target: `${from.desc} → ${to.desc}` };
  if (vp.touch && browserName === "chromium") {
    const cdp = await page.context().newCDPSession(page);
    const touch = (type, x, y) => cdp.send("Input.dispatchTouchEvent", { type, touchPoints: type === "touchEnd" ? [] : [{ x: Math.round(x), y: Math.round(y), id: 1 }] });
    await touch("touchStart", from.x, from.y);
    for (let i = 1; i <= n; i++) { await page.waitForTimeout(pause); await touch("touchMove", ...at(i)); }
    await touch("touchEnd");
    await cdp.detach().catch(() => {});
    out.input = "touch";
    return out;
  }
  await page.mouse.move(from.x, from.y);
  await page.mouse.down();
  for (let i = 1; i <= n; i++) { await page.waitForTimeout(pause); await page.mouse.move(...at(i)); }
  await page.mouse.up();
  out.input = "mouse";
  if (vp.touch) out.note = `touch drag is not available in ${browserName}: sent as a mouse drag`;
  return out;
}

// Runs in the page: measures text and controls; returns flags without keys.
const MEASURE = (th) => {
  const vw = innerWidth, vh = innerHeight;
  const flags = [];
  const visCache = new Map();
  const visible = (el) => {
    if (visCache.has(el)) return visCache.get(el);
    let ok = true;
    for (let e = el; e && e.nodeType === 1; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (cs.display === "none" || cs.visibility === "hidden" || Number(cs.opacity) <= 0.01) { ok = false; break; }
    }
    visCache.set(el, ok);
    return ok;
  };
  const desc = (el) => el.tagName.toLowerCase() + (el.id ? `#${el.id}` : "") + (el.classList.length ? `.${[...el.classList].slice(0, 2).join(".")}` : "");
  const union = (rs) => rs.reduce((u, r) => ({ left: Math.min(u.left, r.left), top: Math.min(u.top, r.top), right: Math.max(u.right, r.right), bottom: Math.max(u.bottom, r.bottom) }), { left: Infinity, top: Infinity, right: -Infinity, bottom: -Infinity });
  const round = (x) => Math.round(x * 10) / 10;
  let words = 0, minFont = null, textCount = 0;
  const walker = document.createTreeWalker(document.body || document.documentElement, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const node = walker.currentNode;
    const t = node.textContent.replace(/\s+/g, " ").trim();
    if (!t) continue;
    const el = node.parentElement;
    if (!el || ["SCRIPT", "STYLE", "NOSCRIPT", "TEMPLATE"].includes(el.tagName) || !visible(el)) continue;
    const range = document.createRange();
    range.selectNodeContents(node);
    const rects = [...range.getClientRects()].filter((r) => r.width > 0 && r.height > 0);
    if (!rects.length) continue;
    const box = union(rects);
    const fs = parseFloat(getComputedStyle(el).fontSize);
    textCount++;
    words += t.split(" ").filter((w) => /[\p{L}\p{N}]/u.test(w)).length;
    if (minFont === null || fs < minFont) minFont = fs;
    if (fs < th.minFont) flags.push({ kind: "small-text", target: t, value: round(fs) });
    if (box.left < -1 || box.top < -1 || box.right > vw + 1 || box.bottom > vh + 1) flags.push({ kind: "text-offscreen", target: t, value: [round(box.left), round(box.top), round(box.right), round(box.bottom)] });
    for (let a = el, d = 0; a && a !== document.body && d < 12; a = a.parentElement, d++) {
      const cs = getComputedStyle(a);
      if (/(hidden|clip)/.test(cs.overflowX + " " + cs.overflowY)) {
        const r = a.getBoundingClientRect();
        if (box.left < r.left - 1 || box.right > r.right + 1 || box.top < r.top - 1 || box.bottom > r.bottom + 1) { flags.push({ kind: "text-clipped", target: t, value: desc(a) }); break; }
      }
    }
  }
  const SEL = 'button, a[href], [role="button"], [role="link"], [role="tab"], [role="radio"], [role="checkbox"], [role="menuitem"], input:not([type="hidden"]), select, textarea, summary, [data-tap]';
  const ctrls = [...document.querySelectorAll(SEL)].filter((el) => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 && visible(el); }).slice(0, 300);
  const label = (el) => String(el.getAttribute("aria-label") || el.innerText || el.value || el.title || desc(el)).replace(/\s+/g, " ").trim().slice(0, 60);
  let upper = 0, other = 0;
  const boxes = ctrls.map((el) => ({ el, r: el.getBoundingClientRect(), label: label(el) }));
  for (const { el, r, label: lb } of boxes) {
    if (Math.min(r.width, r.height) < th.minTarget) flags.push({ kind: "small-target", target: lb, value: [round(r.width), round(r.height)] });
    if (r.right <= 0 || r.bottom <= 0 || r.left >= vw || r.top >= vh) { flags.push({ kind: "control-offscreen", target: lb, value: null }); continue; }
    if (r.left < -1 || r.top < -1 || r.right > vw + 1 || r.bottom > vh + 1) flags.push({ kind: "control-partly-offscreen", target: lb, value: [round(r.left), round(r.top), round(r.right), round(r.bottom)] });
    const cx = Math.min(vw - 1, Math.max(0, r.left + r.width / 2)), cy = Math.min(vh - 1, Math.max(0, r.top + r.height / 2));
    const hit = document.elementFromPoint(cx, cy);
    if (hit && hit !== el && !el.contains(hit)) {
      let c = hit, named = hit;
      while (c && c !== document.body) { if (c.id || c.getAttribute("role") || c.getAttribute("aria-label")) named = c; c = c.parentElement; }
      flags.push({ kind: "control-covered", target: lb, value: desc(named) });
    }
    const txt = (el.innerText || "").trim();
    if (/[A-Za-z].*[A-Za-z]/.test(txt)) {
      if (getComputedStyle(el).textTransform === "uppercase" || txt === txt.toUpperCase()) upper++; else other++;
    }
  }
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
    const A = boxes[i], B = boxes[j];
    if (A.el.contains(B.el) || B.el.contains(A.el)) continue;
    const dx = Math.max(0, B.r.left - A.r.right, A.r.left - B.r.right);
    const dy = Math.max(0, B.r.top - A.r.bottom, A.r.top - B.r.bottom);
    const gap = dx > 0 && dy > 0 ? Math.hypot(dx, dy) : Math.max(dx, dy);
    if (dx === 0 && dy === 0) flags.push({ kind: "controls-overlap", target: `${A.label} / ${B.label}`, value: null });
    else if (gap < th.minGap) flags.push({ kind: "controls-tight-gap", target: `${A.label} / ${B.label}`, value: round(gap) });
  }
  if (upper > 0 && other > 0) flags.push({ kind: "mixed-case", target: "control labels", value: { upper, other } });
  let state = null;
  try {
    const g = window.__game;
    if (g && typeof g.state === "function") {
      state = JSON.parse(JSON.stringify(g.state()));
      if (state && Array.isArray(state.textFit)) for (const f of state.textFit) if (f && f.overflow) flags.push({ kind: "canvas-text-overflow", target: f.container, value: f.lines ?? null });
    }
  } catch (e) { state = { __error: String(e) }; }
  const stateText = state === null ? null : JSON.stringify(state).slice(0, 2000);
  return { viewport: [vw, vh], minFontPx: minFont, words, textCount, controlCount: ctrls.length, caseCounts: { upper, other }, flags, state: stateText };
};

// ---------------- walking one viewport ----------------
async function walkViewport(browser, browserName, plan, vp, a, outDir, tag) {
  const th = vp.touch ? plan.thresholds.touch : plan.thresholds.mouse;
  const ctxOpts = { viewport: { width: vp.width, height: vp.height }, deviceScaleFactor: vp.dpr, hasTouch: !!vp.touch };
  if (vp.touch && browserName !== "firefox") ctxOpts.isMobile = true;
  const ctx = await browser.newContext(ctxOpts);
  const rec = { name: vp.name, width: vp.width, height: vp.height, dpr: vp.dpr, touch: !!vp.touch, steps: [], flags: [], console: [], pageErrors: [], failedRequests: [], outbound: [], opened: [], crashes: [], gpuLost: [] };
  const gameOrigin = plan.url.startsWith("file:") ? "file://" : new URL(plan.url).origin;
  const allowed = new Set(plan.allowHosts);
  await ctx.route("**/*", (route) => {
    const u = route.request().url();
    let host = "", origin = "";
    try { const x = new URL(u); host = x.host; origin = x.origin; } catch { /* data: etc. */ }
    if (!/^https?:/.test(u) || origin === gameOrigin || allowed.has(host)) return route.continue();
    rec.outbound.push(u);
    return route.fulfill({ status: 200, contentType: "text/plain", body: "stubbed by viewport_walk" });
  });
  await ctx.addInitScript(() => { window.__opened = []; window.open = (u) => { window.__opened.push(String(u)); return null; }; });
  const page = await ctx.newPage();
  page.on("console", (m) => { if (m.type() === "error") rec.console.push(m.text().slice(0, 300)); });
  page.on("pageerror", (e) => rec.pageErrors.push(String(e && e.message ? e.message : e).slice(0, 300)));
  page.on("requestfailed", (r) => rec.failedRequests.push({ url: r.url(), error: (r.failure() && r.failure().errorText) || "failed", sameOrigin: r.url().startsWith(gameOrigin) }));
  page.on("response", (r) => { if (r.status() >= 400) rec.failedRequests.push({ url: r.url(), error: `HTTP ${r.status()}`, sameOrigin: r.url().startsWith(gameOrigin) }); });
  page.on("crash", () => rec.crashes.push({ t: new Date().toISOString(), event: "page crash" }));
  if (a.network) {
    if (browserName !== "chromium") rec.networkNote = "network throttling needs Chromium; not applied";
    else { const cdp = await ctx.newCDPSession(page); await cdp.send("Network.enable"); await cdp.send("Network.emulateNetworkConditions", NETWORKS[a.network]); rec.network = a.network; }
  }
  const shotDir = path.join(outDir, tag, vp.name);
  fs.mkdirSync(shotDir, { recursive: true });
  const safe = (n) => String(n).replace(/[^\w.@-]+/g, "_");

  const checkGpu = async (where) => {
    const g = await readGpu(page);
    if (g && g.lost === true) rec.gpuLost.push({ where, reason: String(g.reason ?? "unknown") });
  };

  const doShot = async (name, measure) => {
    await frames2(page);
    const file = path.join(shotDir, `${safe(name)}.png`);
    await page.screenshot({ path: file });
    await checkGpu(`shot ${name}`);
    const entry = { shot: path.relative(plan.root, file).split(path.sep).join("/") };
    if (measure !== false) {
      const m = await page.evaluate(MEASURE, th);
      for (const f of m.flags) rec.flags.push({ ...f, shot: name, key: flagKey(vp.name, name, f) });
      Object.assign(entry, { minFontPx: m.minFontPx, words: m.words, textCount: m.textCount, controlCount: m.controlCount, caseCounts: m.caseCounts, flags: m.flags.length, state: m.state });
    }
    return entry;
  };

  const loadAndReady = async (url) => {
    const t0 = Date.now();
    await page.goto(url, { waitUntil: "load", timeout: a.timeout });
    const r = await waitReady(page, a.timeout);
    r.loadMs = Date.now() - t0;
    if (r.ok || r.api) {
      await page.evaluate(() => { try { const s = window.__game && window.__game.settings; if (s && typeof s.set === "function") { s.set("music", 0); s.set("sfx", 0); } } catch (e) { /* ignore */ } });
    }
    return r;
  };

  let ready;
  try { ready = await loadAndReady(plan.url); }
  catch (e) { ready = { ok: false, error: String(e.message || e).slice(0, 300) }; }
  rec.ready = ready;
  if (!ready.ok && ready.api) {
    rec.steps.push({ i: 0, action: "ready", ok: false, error: "window.__game exists but never became ready" });
    await ctx.close();
    return rec;
  }
  if (!ready.ok && ready.error) {
    rec.steps.push({ i: 0, action: "ready", ok: false, error: ready.error });
    await ctx.close();
    return rec;
  }
  if (!ready.ok) rec.readyNote = "no ready signal and no window.__game: URL-only steps; waited the full timeout after load";

  let skipRest = false;
  for (let i = 0; i < plan.steps.length; i++) {
    const s = plan.steps[i];
    const res = { i: i + 1, action: s.action, name: s.name || s.screen || s.text || s.selector || s.key || s.method || "" };
    if (skipRest) { res.ok = false; res.skipped = true; rec.steps.push(res); continue; }
    if ((s.touchOnly && !vp.touch) || (s.mouseOnly && vp.touch)) {
      const only = s.touchOnly ? "touchOnly" : "mouseOnly";
      res.ok = false; res.skipped = only; res.note = `skipped: ${only} step in a ${vp.touch ? "touch" : "mouse"} window`;
      rec.steps.push(res); continue;
    }
    const t0 = Date.now();
    try {
      switch (s.action) {
        case "load": { const r = await loadAndReady(withTestParam(new URL(s.url || "", plan.url).href, a.testParam)); if (!r.ok && r.api) throw new Error("never became ready after load"); break; }
        case "goto": {
          const r = await page.evaluate(async ([scr, params]) => {
            const g = window.__game;
            if (!g || typeof g.goto !== "function") return "no-goto";
            await g.goto(scr, params);
            return "ok";
          }, [s.screen, s.params ?? null]);
          if (r === "no-goto") throw new Error("unreachable: window.__game.goto is missing");
          if (!s.expect) {
            const st = await readState(page);
            if (st && typeof st.screen === "string") { const w = await waitState(page, { path: "screen", equals: s.screen }, a.timeout); if (!w.ok) throw new Error(w.error); }
          }
          break;
        }
        case "click": {
          let x, y, desc = "";
          if (typeof s.x === "number" && typeof s.y === "number") {
            x = s.x <= 1 ? s.x * vp.width : s.x; y = s.y <= 1 ? s.y * vp.height : s.y; desc = `point ${Math.round(x)},${Math.round(y)}`;
          } else {
            const t = await findTarget(page, s);
            if (!t.found) throw new Error(`target not found or not visible: ${s.selector || s.text || s.name}`);
            if (!t.topmost) throw new Error(`target ${t.desc} is covered at its center by ${t.cover} (precondition failed)`);
            x = t.cx; y = t.cy; desc = t.desc;
          }
          if (vp.touch) await page.touchscreen.tap(x, y); else await page.mouse.click(x, y);
          res.target = desc;
          break;
        }
        case "drag": Object.assign(res, await doDrag(page, browserName, vp, s)); break;
        case "key": {
          await page.keyboard.press(s.key);
          if (s.expectFocus) {
            const ok = await page.evaluate((sel) => !!document.activeElement && document.activeElement.matches(sel), s.expectFocus);
            if (!ok) { const f = await page.evaluate(() => (document.activeElement ? document.activeElement.outerHTML.slice(0, 120) : "none")); throw new Error(`focus is on ${f}, expected ${s.expectFocus}`); }
          }
          break;
        }
        case "wait": await page.waitForTimeout(Number(s.ms ?? 500)); break;
        case "waitState": { const w = await waitState(page, s, a.timeout); if (!w.ok) throw new Error(w.error); break; }
        case "waitSelector": await page.waitForSelector(s.selector, { state: "visible", timeout: s.timeout ?? a.timeout }); break;
        case "call": {
          const r = await page.evaluate(async ([m, args]) => {
            const g = window.__game;
            if (!g || typeof g[m] !== "function") return { missing: true };
            const v = await g[m](...(args || []));
            try { return { value: JSON.parse(JSON.stringify(v ?? null)) }; } catch { return { value: null }; }
          }, [s.method, s.args || []]);
          if (r.missing) throw new Error(`window.__game.${s.method} is missing`);
          res.value = r.value;
          break;
        }
        case "setting": {
          const ok = await page.evaluate(([k, v]) => { const st = window.__game && window.__game.settings; if (!st || typeof st.set !== "function") return false; st.set(k, v); return true; }, [s.key, s.value]);
          if (!ok) throw new Error("window.__game.settings.set is missing");
          break;
        }
        case "shot": if (s.settle) await page.waitForTimeout(s.settle); Object.assign(res, await doShot(s.name || `step${i + 1}`, s.measure)); break;
        case "measure": Object.assign(res, await doShot(s.name || `step${i + 1}`, true)); break;
        case "frames": {
          const times = [...(s.times || [])].map(Number).sort((p, q) => p - q);
          if (!times.length) throw new Error("frames needs times: [seconds…]");
          const via = s.via || "step";
          if (via === "step") {
            const has = await page.evaluate(() => !!(window.__game && typeof window.__game.step === "function"));
            if (!has) throw new Error("frames via step needs window.__game.step(ms); use via: clock for real time");
          }
          let prev = 0;
          res.frames = [];
          for (const t of times) {
            const dt = Math.max(0, t - prev);
            if (via === "step") await page.evaluate((ms) => window.__game.step(ms), dt * 1000);
            else await page.waitForTimeout(dt * 1000);
            prev = t;
            res.frames.push(await doShot(`${s.name || "frames"}@${t}s`, s.measure ?? false));
          }
          break;
        }
        case "assertText": {
          const ok = await page.evaluate((t) => document.body && document.body.innerText.includes(t), s.text);
          if (!ok) throw new Error(`text not visible: ${s.text}`);
          break;
        }
        default: throw new Error(`unknown action ${s.action}`);
      }
      if (s.expect) { const w = await waitState(page, s.expect, a.timeout); if (!w.ok) throw new Error(`effect not reached: ${w.error}`); }
      if (s.settle && s.action !== "shot") await page.waitForTimeout(s.settle);
      res.ok = true;
    } catch (e) {
      res.ok = false;
      res.error = String(e && e.message ? e.message : e).split("\n")[0].slice(0, 300);
      if (!s.continueOnFail) skipRest = true;
    }
    res.ms = Date.now() - t0;
    rec.steps.push(res);
  }
  try { rec.opened = await page.evaluate(() => window.__opened || []); } catch { /* page gone */ }
  try { await checkGpu("end of window"); } catch { /* page gone */ }
  await ctx.close();
  return rec;
}

// ---------------- report ----------------
function verdictOf(report, opts) {
  const reasons = [];
  for (const vp of report.viewports) {
    const failed = vp.steps.filter((s) => !s.ok && !s.skipped);
    if (failed.length) reasons.push(`${vp.name}: ${failed.length} failed step(s)`);
    if (vp.pageErrors.length) reasons.push(`${vp.name}: ${vp.pageErrors.length} page error(s)`);
    if (vp.console.length && !opts.allowConsoleErrors) reasons.push(`${vp.name}: ${vp.console.length} console error(s)`);
    const so = vp.failedRequests.filter((r) => r.sameOrigin);
    if (so.length) reasons.push(`${vp.name}: ${so.length} failed request(s)`);
    if (vp.crashes.length) reasons.push(`${vp.name}: crash`);
    if (vp.gpuFail) reasons.push(`${vp.name}: graphics context lost twice (gpu-lost, ${vp.gpuFail}); its frames are not valid`);
    const d = report.flagDiff ? report.flagDiff[vp.name] : null;
    if (d && d.hasBaseline && d.new.length) reasons.push(`${vp.name}: ${d.new.length} new flag(s)`);
  }
  return reasons;
}

function renderMd(report) {
  const L = [];
  const reasons = report.failReasons;
  const total = report.viewports.reduce((s, v) => s + v.flags.length, 0);
  const anyBaseline = report.flagDiff && Object.values(report.flagDiff).some((d) => d.hasBaseline);
  let verdict = reasons.length ? `NOT OK — ${reasons.join("; ")}` : "OK";
  if (!reasons.length && !anyBaseline) verdict += ` — no baseline: triage ${total} flag(s), then accept per viewport through GATE-BASELINE`;
  L.push(`# Viewport walk — ${report.browser}`, "", `**Verdict:** ${verdict}`, "");
  if (report.baselineMissing) L.push(`baseline file not found: ${report.baselineMissing} — treated as the first run`, "");
  L.push(`URL: ${report.url} · viewports from ${report.viewportSource} · ${report.steps} step(s) · headless ${report.browser} ${report.browserVersion || ""} (no GPU) · load average ${report.load.start.join(" / ")}${report.network ? ` · network ${report.network}${report.browser === "chromium" ? "" : " NOT applied (throttling needs Chromium)"}` : ""}`, "");
  L.push("| Viewport | DPR | Input | Ready | Steps ok | Min font px | Max words | Flags | New | Gone | Console err | Page err |", "|---|---|---|---|---|---|---|---|---|---|---|---|");
  for (const vp of report.viewports) {
    const shots = vp.steps.filter((s) => s.minFontPx !== undefined);
    const minF = shots.length ? Math.min(...shots.map((s) => (s.minFontPx === null ? Infinity : s.minFontPx))) : null;
    const maxW = shots.length ? Math.max(...shots.map((s) => s.words || 0)) : null;
    const d = report.flagDiff[vp.name];
    L.push(`| ${vp.name} (${vp.width}×${vp.height}) | ${vp.dpr} | ${vp.touch ? "touch" : "mouse"} | ${vp.ready && vp.ready.ok ? `${vp.ready.loadMs} ms` : vp.readyNote ? "no signal" : "NO"} | ${vp.steps.filter((s) => s.ok).length}/${vp.steps.filter((s) => typeof s.skipped !== "string").length} | ${minF === null || minF === Infinity ? "—" : minF} | ${maxW ?? "—"} | ${vp.flags.length} | ${d.hasBaseline ? d.new.length : "—"} | ${d.hasBaseline ? d.gone.length : "—"} | ${vp.console.length} | ${vp.pageErrors.length} |`);
  }
  L.push("");
  const failed = report.viewports.flatMap((vp) => vp.steps.filter((s) => !s.ok && !s.skipped).map((s) => ({ vp: vp.name, ...s })));
  if (failed.length) { L.push("## Failed steps", ""); for (const f of failed) L.push(`- ${f.vp} · step ${f.i} ${f.action}${f.name ? ` ${f.name}` : ""}: ${f.error}`); L.push(""); }
  const newRows = [];
  for (const vp of report.viewports) {
    const d = report.flagDiff[vp.name];
    for (const f of vp.flags) if (d.new.includes(f.key)) newRows.push({ vp: vp.name, f, shot: (vp.steps.find((s) => s.shot && s.shot.endsWith(`/${f.shot.replace(/[^\w.@-]+/g, "_")}.png`)) || {}).shot });
  }
  if (newRows.length) {
    L.push(anyBaseline ? "## New flags (not in the accepted baseline; re-run once to confirm)" : "## Flags (no baseline yet)", "", "| # | Viewport | Screen | Kind | Target | Value | Screenshot | Class (expected / artifact / defect) |", "|---|---|---|---|---|---|---|---|");
    newRows.slice(0, 300).forEach((r, i) => L.push(`| ${i + 1} | ${r.vp} | ${r.f.shot} | ${r.f.kind} | ${String(r.f.target).replace(/\|/g, "/").slice(0, 60)} | ${JSON.stringify(r.f.value)} | ${r.shot || ""} | |`));
    if (newRows.length > 300) L.push(`| … | ${newRows.length - 300} more in walk.json | | | | | | |`);
    L.push("");
  }
  const nr = report.viewports.flatMap((vp) => (vp.notReproduced || []).map((k) => `${k}`));
  if (nr.length) { L.push("## Not reproduced on the re-run (likely capture artifacts)", "", ...nr.map((k) => `- ${k}`), ""); }
  const errs = report.viewports.flatMap((vp) => [...vp.pageErrors.map((e) => `${vp.name} · page error: ${e}`), ...vp.console.map((e) => `${vp.name} · console: ${e}`), ...vp.failedRequests.map((r) => `${vp.name} · request ${r.error}: ${r.url}${r.sameOrigin ? "" : " (other host)"}`)]);
  if (errs.length) { L.push("## Errors", "", ...[...new Set(errs)].slice(0, 100).map((e) => `- ${e}`), ""); }
  const notes = report.viewports.flatMap((vp) => vp.steps.filter((s) => s.note).map((s) => `${vp.name} · step ${s.i} ${s.action}: ${s.note}`));
  if (notes.length) { L.push("## Step notes (not checked as written)", "", ...notes.map((n) => `- ${n}`), ""); }
  const outb = [...new Set(report.viewports.flatMap((vp) => [...vp.outbound, ...vp.opened.map((u) => `window.open → ${u}`)]))];
  if (outb.length) { L.push("## Outbound URLs (stubbed, not visited)", "", ...outb.slice(0, 50).map((u) => `- ${u}`), ""); }
  if (report.ops.length) { L.push("## Ops log", "", ...report.ops.map((o) => `- ${o.t} ${o.event}${o.seconds ? ` (${o.seconds} s)` : ""}`), ""); }
  L.push("## Checked / Not checked", "",
    `- Checked: ${report.browser} headless at ${report.viewports.map((v) => v.name).join(", ")}; sound muted (webdriver ${report.viewports.every((v) => v.ready && v.ready.webdriver) ? "true" : "unknown"}); outbound hosts stubbed.`,
    "- Not checked: real phones and the Safari app, sound by ear, frame rate and smoothness (headless has no GPU), GPU-only effects, canvas text unless the game reports textFit, whether the words make sense.");
  return L.join("\n") + "\n";
}

// ---------------- commands ----------------
async function cmdWalk(a) {
  const plan = resolvePlan(a);
  if (!plan.url) throw Object.assign(new Error("walk needs --url (or \"url\" in the steps file)"), { code: 2 });
  const day = new Date().toISOString().slice(0, 10);
  const outDir = rp(plan.root, a.out || `reviews/${day}_viewport-walk-${a.browser}`);
  fs.mkdirSync(outDir, { recursive: true });
  const baseline = a.baseline && fs.existsSync(rp(plan.root, a.baseline)) ? loadJson(rp(plan.root, a.baseline), "baseline") : null;
  const baselineMissing = a.baseline && !baseline ? a.baseline : null;
  const ops = [];
  if (!(await waitIdle(a, ops))) throw Object.assign(new Error(`another automation browser is still running after ${a.idleTimeout} s; one browser at a time`), { code: 2 });
  let pw;
  try { pw = await loadPlaywright(plan.root, a.playwright); } catch (e) { throw Object.assign(e, { code: 2 }); }
  const engine = pw[a.browser];
  const report = { tool: "viewport_walk", version: 1, baselineMissing, url: plan.url, browser: a.browser, viewportSource: plan.viewportSource, steps: plan.steps.length, thresholds: plan.thresholds, network: a.network || null, load: { start: os.loadavg().map((x) => Math.round(x * 10) / 10) }, ops, viewports: [] };
  let browser, closing = false;
  try {
    browser = await engine.launch({ headless: true, args: a.browser === "chromium" ? ["--mute-audio"] : [] });
    report.browserVersion = browser.version();
    browser.on("disconnected", () => { if (!closing) ops.push({ t: new Date().toISOString(), event: "browser disconnected" }); });  // only unexpected ones
    for (const vp of plan.viewports) {
      process.stderr.write(`viewport_walk: ${vp.name} ${vp.width}x${vp.height}@${vp.dpr}${vp.touch ? " touch" : ""}\n`);
      let rec;
      try { rec = await walkViewport(browser, a.browser, plan, vp, a, outDir, "shots"); }
      catch (e) {
        ops.push({ t: new Date().toISOString(), event: `${vp.name}: walk aborted — ${String(e.message || e).split("\n")[0]}` });
        rec = { name: vp.name, width: vp.width, height: vp.height, dpr: vp.dpr, touch: !!vp.touch, steps: [{ i: 0, action: "walk", ok: false, error: String(e.message || e).split("\n")[0].slice(0, 300) }], flags: [], console: [], pageErrors: [], failedRequests: [], outbound: [], opened: [], crashes: [] };
        report.viewports.push(rec);
        continue;
      }
      if (rec.gpuLost.length) {
        // A lost graphics context makes broken frames: re-run the window once; a second loss fails it.
        const first = rec.gpuLost[0];
        ops.push({ t: new Date().toISOString(), event: `re-run ${vp.name}: graphics context lost at ${first.where} (reason ${first.reason})` });
        try { rec = await walkViewport(browser, a.browser, plan, vp, a, outDir, "shots"); }
        catch (e) { ops.push({ t: new Date().toISOString(), event: `${vp.name}: re-run aborted — ${String(e.message || e).split("\n")[0]}` }); }
        rec.gpuRerun = first;
        if (rec.gpuLost.length) {
          const g = rec.gpuLost[0];
          rec.gpuFail = `${g.where}, reason ${g.reason}`;
          const f = { kind: "gpu-lost", target: g.where, value: g.reason };
          rec.flags.push({ ...f, shot: g.where, key: flagKey(vp.name, g.where, f) });
        }
      }
      if (baseline && a.rerun && baseline.accepted && baseline.accepted[vp.name]) {
        const base = new Set(baseline.accepted[vp.name].flags);
        const fresh = rec.flags.filter((f) => f.kind !== "gpu-lost" && !base.has(f.key));
        if (fresh.length) {
          ops.push({ t: new Date().toISOString(), event: `re-run ${vp.name}: ${fresh.length} new flag(s) on the first pass` });
          const again = await walkViewport(browser, a.browser, plan, vp, a, outDir, "shots-rerun");
          const keys2 = new Set(again.flags.map((f) => f.key));
          rec.notReproduced = [...new Set(fresh.filter((f) => !keys2.has(f.key)).map((f) => f.key))];
          rec.flags = rec.flags.filter((f) => f.kind === "gpu-lost" || base.has(f.key) || keys2.has(f.key));
        }
      }
      report.viewports.push(rec);
    }
  } finally {
    closing = true;
    if (browser) await browser.close().catch(() => {});
  }
  report.load.end = os.loadavg().map((x) => Math.round(x * 10) / 10);
  report.flagDiff = diffFlags(report, baseline);
  report.failReasons = verdictOf(report, a);
  report.verdict = report.failReasons.length ? "NOT OK" : "OK";
  fs.writeFileSync(path.join(outDir, "walk.json"), JSON.stringify(report, null, 2) + "\n");
  const md = renderMd(report);
  fs.writeFileSync(path.join(outDir, "walk.md"), md);
  console.log(md.split("\n").slice(0, 3).join("\n"));
  console.log(`report: ${path.join(outDir, "walk.md")}`);
  return report.failReasons.length ? 1 : 0;
}

function cmdPlan(a) {
  const plan = resolvePlan(a);
  console.log(JSON.stringify({ url: plan.url || null, viewportSource: plan.viewportSource, viewports: plan.viewports, thresholds: plan.thresholds, allowHosts: plan.allowHosts, steps: plan.steps }, null, 2));
  return 0;
}

function cmdFlags(a) {
  const root = path.resolve(a.root);
  if (!a.report || !a.baseline) throw Object.assign(new Error("flags needs --report and --baseline"), { code: 2 });
  const report = loadJson(rp(root, a.report), "report");
  const baseline = fs.existsSync(rp(root, a.baseline)) ? loadJson(rp(root, a.baseline), "baseline") : null;
  const d = diffFlags(report, baseline);
  let fail = false;
  for (const [vp, x] of Object.entries(d)) {
    console.log(`${vp}: ${x.hasBaseline ? `${x.new.length} new, ${x.gone.length} gone` : `no baseline (${x.new.length} flags)`}`);
    for (const k of x.new) console.log(`  + ${k}`);
    for (const k of x.gone) console.log(`  - ${k}`);
    if (x.hasBaseline && x.new.length) fail = true;
  }
  return fail ? 1 : 0;
}

function cmdAccept(a) {
  const root = path.resolve(a.root);
  if (!a.report || !a.baseline || !a.viewports) throw Object.assign(new Error("accept needs --report, --baseline and --viewports"), { code: 2 });
  if (!a.decision) throw Object.assign(new Error("accept needs --decision D-NNN: the user's yes (GATE-BASELINE) recorded in docs/DECISIONS.md"), { code: 2 });
  const report = loadJson(rp(root, a.report), "report");
  const bPath = rp(root, a.baseline);
  const baseline = fs.existsSync(bPath) ? loadJson(bPath, "baseline") : { tool: "viewport_walk", version: 1, accepted: {} };
  const names = a.viewports === "all" ? report.viewports.map((v) => v.name) : a.viewports.split(",").map((s) => s.trim());
  const missing = names.filter((n) => !report.viewports.some((v) => v.name === n));
  if (missing.length) throw Object.assign(new Error(`not in the report: ${missing.join(", ")}`), { code: 2 });
  if (fs.existsSync(bPath)) {
    const arch = rp(root, a.archive || path.join(path.dirname(a.baseline), "_archive"));
    fs.mkdirSync(arch, { recursive: true });
    const stamp = new Date().toISOString().replace(/[:.]/g, "-");
    fs.copyFileSync(bPath, path.join(arch, `${path.basename(bPath, ".json")}.${stamp}.json`));
  }
  for (const n of names) {
    const vp = report.viewports.find((v) => v.name === n);
    baseline.accepted[n] = { flags: [...new Set(vp.flags.map((f) => f.key))].sort(), from: path.relative(root, rp(root, a.report)), decision: a.decision, note: a.note || "" };
  }
  fs.mkdirSync(path.dirname(bPath), { recursive: true });
  fs.writeFileSync(bPath, JSON.stringify(baseline, null, 2) + "\n");
  console.log(`accepted ${names.join(", ")} into ${path.relative(root, bPath)} (${a.decision})`);
  return 0;
}

async function main() {
  let a;
  try { a = parseArgs(process.argv.slice(2)); } catch (e) { console.error(e.message); console.error(HELP); return 2; }
  if (a.help) { console.log(HELP); return 0; }
  const cmd = a._[0] || "walk";
  try {
    if (cmd === "walk") return await cmdWalk(a);
    if (cmd === "plan") return cmdPlan(a);
    if (cmd === "flags") return cmdFlags(a);
    if (cmd === "accept") return cmdAccept(a);
    console.error(`unknown command ${cmd}`); console.error(HELP); return 2;
  } catch (e) {
    console.error(`viewport_walk: ${e.message}`);
    return e.code === 1 ? 1 : 2;
  }
}

main().then((c) => process.exit(c));
