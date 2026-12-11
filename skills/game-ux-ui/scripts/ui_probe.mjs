#!/usr/bin/env node
/**
 * ui_probe.mjs — open each game screen at each window of the viewport matrix, screenshot it
 * and run ui_probe.js in the page (roles, shapes, ranks, text volume, case, contrast, tap
 * targets, links near primary buttons, first focus).
 *
 * Purpose:  Evidence for a role-based UI audit. game-testing's viewport_walk.mjs is the
 *           general walker (steps, console errors, layout flags, baselines) but does not
 *           measure roles; run this script next to it for roles, shapes, ranks, case,
 *           contrast, link clearance and first focus.
 *
 * Usage:    nice -n 15 node ui_probe.mjs --root . --url http://localhost:5173/ \
 *             --screens title,hub,night,result [--params design/ui-probe-params.json] \
 *             [--viewports design/viewports.json | --viewport phone-s=667x375@2:touch ...] \
 *             --out reviews/YYYY-MM-DD_ui-audit-pass1/probe [--browser chromium|webkit] \
 *             [--playwright game] [--test-param test=1 | --no-test-param] \
 *             [--settle 600] [--timeout 15000] [--no-shots]
 *
 *   --root DIR         game project root (default .); --viewports, --params and --out resolve from it.
 *   --viewports FILE   JSON {"viewports":[{"id":"phone-s","w":667,"h":375,"dpr":2,"input":"touch"}…]}
 *                      (game-ux-ui templates/viewports.json). Default: <root>/design/viewports.json.
 *   --viewport SPEC    repeatable; replaces the file. Same parser as viewport_walk.mjs:
 *                      [id=]WxH[@dpr][:touch|:mouse]; defaults dpr 2, input mouse, id WxH.
 *   --screens LIST     Screen ids passed to window.__game.goto(id, params). Without the debug
 *                      API the script probes only the page the URL opens (screen "url").
 *   --params FILE      JSON {"<screen id>": {...goto params...}} for seeded worst-case state
 *                      (longest names, max upgrades); passed as goto's second argument.
 *                      Template: game-ux-ui templates/ui-probe-params.example.json.
 *   --test-param K=V   query parameter that switches the game's debug API on (default test=1;
 *                      the game installs window.__game only with it). --no-test-param opens
 *                      the URL as given. The URL actually opened is printed and saved.
 *   --playwright DIR   a folder whose node_modules holds playwright. Playwright: see the
 *                      resolver note — --playwright, <root>/node_modules, <root>/game/node_modules.
 *
 * Game contract: ../game-engine/references/debug-contract.md (from this skill's folder; the registry of hooks). Used here:
 *   window.__game.ready or <html data-game-ready="1">; __game.goto(screenId, params?);
 *   __game.settings.set(key, v) to mute ("music", "sfx", "volume" set to 0 when present).
 *   WebKit has no mute flag: the game mutes itself when navigator.webdriver is true.
 *   Optional: __game.state().ui for canvas-drawn UI (see ui_probe.js); without it canvas UI is
 *   "not measured: state().ui missing" and is judged by eye from the screenshots.
 *
 * Outputs:  <out>/<vp id>/<screen>.png (unless --no-shots), <out>/<vp id>/<screen>.json
 *           (probe result plus consoleErrors), <out>/probe-index.json (all runs).
 * Deps:     Node 18+, Playwright as a dev dependency of the game (cd game && npm i -D playwright &&
 *           npx playwright install chromium webkit). No network except the game URL.
 * Exit:     0 every screen probed; 1 some screen failed (goto error, never ready);
 *           2 bad arguments or Playwright missing.
 * Notes:    One browser at a time; never run while another browser check runs
 *           (pgrep -fl 'playwright|predeploy'). Screenshots stall the page ~0.1 s: never
 *           use this run for frame timing. The browser is closed in `finally`.
 */
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const HELP = `ui_probe.mjs — screenshot and probe game screens across the viewport matrix.
Usage: node ui_probe.mjs [--root .] --url URL [--screens title,hub] [--params FILE] [--out DIR]
       [--viewports FILE (default <root>/design/viewports.json) | --viewport [id=]WxH[@dpr][:touch|:mouse] ...]
       [--browser chromium|webkit] [--playwright DIR] [--test-param test=1 | --no-test-param]
       [--settle MS] [--timeout MS] [--no-shots]
Viewport defaults: dpr 2, input mouse, id WxH. The URL gets ?test=1 unless --no-test-param.
Exit: 0 every screen probed · 1 some screen failed · 2 bad arguments or Playwright missing.
See the header of this file for the game contract and outputs.`;

function parseArgs(argv) {
  const a = { root: ".", viewport: [], browser: "chromium", settle: 600, timeout: 15000, shots: true, testParam: "test=1" };
  for (let i = 0; i < argv.length; i++) {
    const k = argv[i], v = argv[i + 1];
    if (["--root", "--url", "--viewports", "--viewport", "--screens", "--params", "--out", "--browser", "--settle",
         "--timeout", "--playwright", "--test-param"].includes(k) && (v === undefined || v.startsWith("--"))) {
      throw new Error(`${k} needs a value`);
    }
    switch (k) {
      case "-h": case "--help": a.help = true; break;
      case "--root": a.root = v; i++; break;
      case "--url": a.url = v; i++; break;
      case "--playwright": a.playwright = v; i++; break;
      case "--test-param": a.testParam = v; i++; break;
      case "--no-test-param": a.testParam = null; break;
      case "--viewports": a.viewports = v; i++; break;
      case "--viewport": a.viewport.push(v); i++; break;
      case "--screens": a.screens = v; i++; break;
      case "--params": a.params = v; i++; break;
      case "--out": a.out = v; i++; break;
      case "--browser": a.browser = v; i++; break;
      case "--settle": a.settle = Number(v); i++; break;
      case "--timeout": a.timeout = Number(v); i++; break;
      case "--no-shots": a.shots = false; break;
      default: throw new Error(`unknown argument ${k}`);
    }
  }
  return a;
}

// Viewport spec (web-game-studio I4): [id=]WxH[@dpr][:touch|:mouse]; defaults dpr 2, input mouse, id WxH.
export function parseViewport(spec) {
  const m = String(spec).match(/^(?:([a-z0-9-]+)=)?(\d+)[x\u00d7](\d+)(?:@([\d.]+))?(?::(touch|mouse))?$/);
  if (!m) throw new Error(`bad viewport "${spec}" (want [id=]WxH[@dpr][:touch|:mouse], id in [a-z0-9-])`);
  const w = Number(m[2]), h = Number(m[3]);
  return { id: m[1] || `${w}x${h}`, w, h, dpr: m[4] ? Number(m[4]) : 2, input: m[5] || "mouse" };
}

export function viewportsFromJson(j) {
  const list = Array.isArray(j) ? j : j.viewports;
  if (!Array.isArray(list) || !list.length) throw new Error("viewports file has no \"viewports\" array");
  return list.map((v) => {
    if (!Number.isInteger(v.w) || !Number.isInteger(v.h)) throw new Error(`viewport ${JSON.stringify(v)}: w and h must be integers`);
    if (v.input && v.input !== "touch" && v.input !== "mouse") throw new Error(`viewport ${v.id}: input must be "touch" or "mouse"`);
    return { id: v.id || `${v.w}x${v.h}`, w: v.w, h: v.h, dpr: v.dpr || 2, input: v.input || "mouse" };
  });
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

async function waitReady(page, timeout) {
  await page.waitForFunction(
    () => (window.__game && window.__game.ready === true) || document.documentElement.dataset.gameReady === "1",
    null, { timeout });
}

async function main() {
  let args;
  try { args = parseArgs(process.argv.slice(2)); } catch (e) { console.error(e.message); return 2; }
  if (args.help) { console.log(HELP); return 0; }
  if (!args.url) { console.error(HELP); return 2; }
  const root = path.resolve(args.root);
  const fromRoot = (p) => path.resolve(root, p);
  let url;
  try { url = withTestParam(args.url, args.testParam); } catch (e) { console.error(`bad --url or --test-param: ${e.message}`); return 2; }
  let vps = [];
  try {
    if (args.viewport.length) vps = args.viewport.map(parseViewport);
    else {
      const file = fromRoot(args.viewports || "design/viewports.json");
      if (!fs.existsSync(file)) throw new Error(`no viewports: ${path.relative(root, file) || file} not found — copy game-ux-ui templates/viewports.json there, or pass --viewport`);
      vps = viewportsFromJson(JSON.parse(fs.readFileSync(file, "utf8")));
    }
  } catch (e) { console.error(e.message); return 2; }
  const screens = args.screens ? args.screens.split(",").map((s) => s.trim()).filter(Boolean) : ["url"];
  let params = {};
  try { if (args.params) params = JSON.parse(fs.readFileSync(fromRoot(args.params), "utf8")); }
  catch (e) { console.error(`cannot read --params ${args.params}: ${e.message}`); return 2; }
  const day = new Date().toISOString().slice(0, 10);
  const out = fromRoot(args.out || `reviews/${day}_ui-audit-probe`);
  const probeSrc = fs.readFileSync(path.join(HERE, "ui_probe.js"), "utf8");

  let pw;
  try { pw = await loadPlaywright(root, args.playwright); } catch (e) { console.error(e.message); return 2; }
  const engine = pw[args.browser];
  if (!engine) { console.error(`unknown browser ${args.browser}`); return 2; }
  const index = [];
  let failed = 0;
  let browser;
  console.log(`url: ${url}`);
  try {
    browser = await engine.launch({ headless: true, args: args.browser === "chromium" ? ["--mute-audio"] : [] });
    for (const vp of vps) {
      const touch = vp.input === "touch";
      const ctx = await browser.newContext({ viewport: { width: vp.w, height: vp.h }, deviceScaleFactor: vp.dpr, hasTouch: touch, isMobile: touch && args.browser !== "firefox" });
      const page = await ctx.newPage();
      const consoleErrors = [];
      page.on("console", (m) => { if (m.type() === "error") consoleErrors.push(m.text()); });
      page.on("pageerror", (e) => consoleErrors.push(String(e)));
      fs.mkdirSync(path.join(out, vp.id), { recursive: true });
      try {
        await page.goto(url, { waitUntil: "load", timeout: args.timeout });
        let hasApi = true;
        try { await waitReady(page, args.timeout); } catch { hasApi = false; }
        if (hasApi) hasApi = await page.evaluate(() => !!(window.__game && typeof window.__game.goto === "function"));
        await page.evaluate(() => {
          const s = window.__game && window.__game.settings;
          if (s && typeof s.set === "function") for (const k of ["music", "sfx", "volume"]) { try { s.set(k, 0); } catch { /* key unknown */ } }
        });
        for (const screen of screens) {
          const rec = { viewport: vp, screen, ok: false };
          const before = consoleErrors.length;
          try {
            if (screen !== "url") {
              if (!hasApi) throw new Error(`debug API not ready: cannot goto screens (${args.testParam ? `is window.__game installed under ?${args.testParam}?` : "--no-test-param was given"}; or probe the URL page with no --screens)`);
              await page.evaluate(([id, p]) => window.__game.goto(id, p), [screen, params[screen] || undefined]);
            }
            await page.waitForTimeout(args.settle);
            await page.evaluate((s) => { window.__uiProbeOptions = { screen: s }; }, screen);
            const probe = await page.evaluate(probeSrc);
            probe.consoleErrors = consoleErrors.slice(before);
            probe.input = vp.input;
            probe.viewportId = vp.id;
            const base = path.join(out, vp.id, screen.replace(/[^\w.-]+/g, "_"));
            if (args.shots) { await page.screenshot({ path: `${base}.png` }); rec.screenshot = `${base}.png`; }
            fs.writeFileSync(`${base}.json`, JSON.stringify(probe, null, 2));
            rec.ok = true; rec.json = `${base}.json`; rec.elements = probe.elements.length; rec.words = probe.words;
          } catch (e) { rec.error = String(e.message || e).split("\n")[0]; failed++; }
          index.push(rec);
          console.log(`${vp.id} ${screen}: ${rec.ok ? `ok (${rec.elements} elements, ${rec.words} words)` : `FAILED ${rec.error}`}`);
        }
      } finally { await ctx.close(); }
    }
  } finally { if (browser) await browser.close(); }
  fs.mkdirSync(out, { recursive: true });
  fs.writeFileSync(path.join(out, "probe-index.json"), JSON.stringify({ url, browser: args.browser, runs: index }, null, 2));
  console.log(`${failed ? "NOT COMPLETE" : "COMPLETE"}: ${index.length - failed}/${index.length} probes -> ${out}`);
  return failed ? 1 : 0;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) {
  main().then((c) => process.exit(c), (e) => { console.error(e); process.exit(2); });
}
