#!/usr/bin/env node
/**
 * capture_lines.mjs — show every dialogue line in a headless browser, screenshot it and
 * measure its box, at each viewport (smallest phone first).
 *
 * Purpose:  The word-wrap model in strings_check.py is an estimate. This script plays each
 *           line in the real game, with the longest placeholder values, and records per
 *           line: lines used, overflow, box outside the window, and whether the text on
 *           screen equals the approved text. Use it after every text injection and before
 *           a release. One headless browser, muted, closed in `finally`.
 *
 * Usage:    nice -n 15 node capture_lines.mjs [--root .] --url http://localhost:5173/ \
 *             --strings design/script/strings.csv --rules design/script/text-rules.json \
 *             --viewport 667x375 --viewport 1300x750 [--dpr N (default 1)] [--kinds dialogue,narration] \
 *             [--screens c0,c1] [--out reviews/YYYY-MM-DD_copy-capture] [--browser chromium|webkit] \
 *             [--timeout 8000] [--limit 0] [--playwright DIR] [--test-param k=v | --no-test-param]
 *           --root DIR: project root; relative paths resolve from it (default: current directory).
 *           --playwright DIR: a folder whose node_modules holds playwright (usually the game folder).
 *           --test-param k=v: query parameter appended to --url (default test=1: the game installs
 *           window.__game only with ?test=1); --no-test-param opens the URL as given.
 *           Playwright: see the resolver note — --playwright, <root>/node_modules, <root>/game/node_modules.
 *
 * Game contract: the debug API of game-engine (skills/game-engine/references/debug-contract.md;
 * installed only with ?test=1, which this script appends) plus the text hook owned by game-writing:
 *   window.__game.ready === true or <html data-game-ready="1">
 *   window.__game.settings.set("music", 0) / ("sfx", 0)   — called if present
 *   window.__game.goto(screenId, { line: "<string id>", placeholders: { name: "…" } })
 *       opens the screen with that line fully shown (typewriter finished).
 *   Optional: window.__game.state().line = { id, text } for the line on screen;
 *             window.__game.state().textFit = [{ container, lines, overflow }] for text drawn
 *             on a canvas (the DOM cannot measure it).
 *   Container selectors come from text-rules.json containers.<id>.selector (DOM text).
 *   Without the hook the script cannot reach a line: it reports "unreachable" for it.
 *
 * Inputs:   strings.csv (id, order, screen, container, state, text), text-rules.json.
 * Outputs:  <out>/<WxH>/<id>.png, <out>/report.json, <out>/report.md (verdict first).
 * Deps:     Node 18+, Playwright as a dev dependency of the game (cd game && npm i -D playwright
 *           && npx playwright install chromium webkit). No network except the game URL.
 * Exit:     0 all lines fit and match; 1 any overflow, mismatch or unreachable line;
 *           2 bad arguments, Playwright missing or the game never became ready.
 * Notes:    WebKit has no --mute-audio flag: the game must mute itself when
 *           navigator.webdriver is true. Never run two browser checks at once.
 */
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";

function parseArgs(argv) {
  const a = { viewport: [], dpr: 1, kinds: "dialogue,narration", timeout: 8000, browser: "chromium", limit: 0,
    testParam: "test=1" };
  for (let i = 0; i < argv.length; i++) {
    const k = argv[i];
    const v = argv[i + 1];
    switch (k) {
      case "--help": case "-h": a.help = true; break;
      case "--url": a.url = v; i++; break;
      case "--strings": a.strings = v; i++; break;
      case "--rules": a.rules = v; i++; break;
      case "--viewport": a.viewport.push(v); i++; break;
      case "--dpr": a.dpr = Number(v); i++; break;
      case "--kinds": a.kinds = v; i++; break;
      case "--screens": a.screens = v; i++; break;
      case "--out": a.out = v; i++; break;
      case "--root": a.root = v; i++; break;
      case "--browser": a.browser = v; i++; break;
      case "--timeout": a.timeout = Number(v); i++; break;
      case "--limit": a.limit = Number(v); i++; break;
      case "--playwright": a.playwright = v; i++; break;
      case "--test-param": a.testParam = v; i++; break;
      case "--no-test-param": a.testParam = ""; break;
      default: throw new Error(`unknown argument ${k}`);
    }
  }
  return a;
}

function parseCsv(text) {
  const rows = [];
  let row = [], field = "", q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) {
      if (c === '"' && text[i + 1] === '"') { field += '"'; i++; }
      else if (c === '"') q = false;
      else field += c;
    } else if (c === '"') q = true;
    else if (c === ",") { row.push(field); field = ""; }
    else if (c === "\n" || c === "\r") {
      if (c === "\r" && text[i + 1] === "\n") i++;
      row.push(field); field = "";
      if (row.length > 1 || row[0] !== "") rows.push(row);
      row = [];
    } else field += c;
  }
  if (field !== "" || row.length) { row.push(field); rows.push(row); }
  const head = rows.shift() || [];
  return rows.map((r) => Object.fromEntries(head.map((h, i) => [h.trim(), r[i] ?? ""])));
}

function resolvePlaceholders(text, placeholders) {
  const values = {};
  for (const [k, v] of Object.entries(placeholders || {})) values[k] = v.sample || "W".repeat(v.max_len || 12);
  return { text: text.replace(/\{([A-Za-z_]\w*)\}/g, (m, k) => values[k] ?? m), values };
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

const HELP = `capture_lines.mjs — screenshot and measure every dialogue line in the running game.
Usage: node capture_lines.mjs [--root DIR] --url URL --strings design/script/strings.csv --rules design/script/text-rules.json
       --viewport 667x375 [--viewport 1300x750] [--dpr N (default 1)] [--kinds dialogue,narration] [--screens c0,c1]
       [--out reviews/YYYY-MM-DD_copy-capture] [--browser chromium|webkit] [--timeout 8000] [--limit N]
       [--playwright DIR] [--test-param test=1 | --no-test-param]
--test-param (default test=1) is appended to --url so the game installs window.__game.
Playwright: --playwright DIR, then <root>/node_modules, then <root>/game/node_modules.
See the header of this file for the game contract.`;

async function main() {
  let args;
  try { args = parseArgs(process.argv.slice(2)); } catch (e) { console.error(String(e.message)); return 2; }
  if (args.help) { console.log(HELP); return 0; }
  if (args.root) {
    try { process.chdir(args.root); } catch (e) { console.error(`--root ${args.root}: ${e.message}`); return 2; }
  }
  if (!args.url || !args.strings || !args.rules) { console.error(HELP); return 2; }
  let url;
  try { url = withTestParam(args.url, args.testParam); } catch (e) { console.error(`--url ${args.url}: ${e.message}`); return 2; }
  if (!args.viewport.length) args.viewport = ["667x375"];
  const day = new Date().toISOString().slice(0, 10);
  const out = args.out || `reviews/${day}_copy-capture`;
  const rules = JSON.parse(fs.readFileSync(args.rules, "utf8"));
  const kinds = new Set(args.kinds.split(",").filter(Boolean));
  const screens = args.screens ? new Set(args.screens.split(",")) : null;
  const containers = rules.containers || {};
  let rows = parseCsv(fs.readFileSync(args.strings, "utf8"))
    .filter((r) => r.state !== "hidden")
    .filter((r) => kinds.has((containers[r.container] || {}).kind))
    .filter((r) => !screens || screens.has(r.screen))
    .sort((x, y) => (Number(x.order) || 0) - (Number(y.order) || 0) || x.id.localeCompare(y.id));
  if (args.limit > 0) rows = rows.slice(0, args.limit);
  if (!rows.length) { console.error("no lines selected (check --kinds/--screens and container kinds)"); return 2; }

  let pw;
  try { pw = await loadPlaywright(process.cwd(), args.playwright); } catch (e) { console.error(e.message); return 2; }
  const engine = pw[args.browser];
  if (!engine) { console.error(`unknown browser ${args.browser}`); return 2; }
  const launchArgs = args.browser === "chromium" ? ["--mute-audio"] : [];
  const results = [];
  let browser;
  try {
    browser = await engine.launch({ headless: true, args: launchArgs });
    for (const vp of args.viewport) {
      const [w, h] = vp.split("x").map(Number);
      const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: args.dpr });
      const page = await ctx.newPage();
      await page.goto(url, { waitUntil: "load" });
      try {
        await page.waitForFunction(() => (window.__game && window.__game.ready) || document.documentElement.dataset.gameReady === "1",
          null, { timeout: args.timeout * 4 });
      } catch {
        console.error(`game never became ready at ${vp} on ${url} (no __game.ready / data-game-ready)`);
        await ctx.close();
        return 2;
      }
      await page.evaluate(() => {
        try { window.__game.settings.set("music", 0); window.__game.settings.set("sfx", 0); } catch { /* optional */ }
      });
      fs.mkdirSync(path.join(out, vp), { recursive: true });
      for (const r of rows) {
        const box = containers[r.container] || {};
        const { text: expected, values } = resolvePlaceholders(r.text, rules.placeholders);
        const res = { id: r.id, viewport: vp, container: r.container, expected, status: "ok", notes: [] };
        const reached = await page.evaluate(async ({ screen, id, values }) => {
          if (!window.__game || typeof window.__game.goto !== "function") return "no __game.goto (was the URL opened with ?test=1? does the game implement the text hook?)";
          try { await window.__game.goto(screen, { line: id, placeholders: values }); return "ok"; }
          catch (e) { return "goto failed: " + e; }
        }, { screen: r.screen, id: r.id, values });
        if (reached !== "ok") { res.status = "unreachable"; res.notes.push(reached); results.push(res); continue; }
        // wait until the line is on screen (state().line.id, or the selector text settles)
        const t0 = Date.now();
        let shown = "";
        let prev = null;
        while (Date.now() - t0 < args.timeout) {
          shown = await page.evaluate(({ sel, id }) => {
            const st = window.__game && window.__game.state ? window.__game.state() : {};
            if (st && st.line && st.line.id === id && typeof st.line.text === "string") return "\u0000" + st.line.text;
            const el = sel ? document.querySelector(sel) : null;
            return el ? el.innerText.replace(/\s+/g, " ").trim() : "";
          }, { sel: box.selector, id: r.id });
          if (shown.startsWith("\u0000")) { shown = shown.slice(1); break; }
          if (shown && shown === prev) break;
          prev = shown;
          await page.waitForTimeout(250);
        }
        const fit = await page.evaluate(({ sel, cid }) => {
          const st = window.__game && window.__game.state ? window.__game.state() : {};
          const canvasFit = st && Array.isArray(st.textFit) ? st.textFit.find((t) => t.container === cid) : null;
          if (canvasFit) return { source: "state.textFit", lines: canvasFit.lines, overflow: !!canvasFit.overflow, outside: false };
          const el = sel ? document.querySelector(sel) : null;
          if (!el) return null;
          const cs = getComputedStyle(el);
          const lh = parseFloat(cs.lineHeight) || parseFloat(cs.fontSize) * 1.2;
          const rect = el.getBoundingClientRect();
          const range = document.createRange();
          range.selectNodeContents(el);
          const tops = new Set([...range.getClientRects()].map((q) => Math.round(q.top)));
          return {
            source: "dom", lines: tops.size || Math.round(el.scrollHeight / lh),
            overflow: el.scrollHeight > el.clientHeight + 1 || el.scrollWidth > el.clientWidth + 1,
            outside: rect.left < 0 || rect.top < 0 || rect.right > innerWidth + 1 || rect.bottom > innerHeight + 1,
          };
        }, { sel: box.selector, cid: r.container });
        const shot = path.join(out, vp, `${r.id.replace(/[^\w.-]/g, "_")}.png`);
        await page.screenshot({ path: shot });
        res.screenshot = shot;
        res.shown = shown;
        if (!fit) { res.notes.push("no selector and no state().textFit — fit not measured"); res.status = "unmeasured"; }
        else {
          Object.assign(res, fit);
          if (fit.overflow || fit.outside) res.status = "overflow";
          else if (box.max_lines && fit.lines > box.max_lines && !box.split) res.status = "overflow";
        }
        const norm = (s) => s.replace(/\s+/g, " ").replace(/[‘’]/g, "'").trim();
        if (shown && norm(shown) !== norm(expected) && !norm(expected).startsWith(norm(shown))) {
          res.notes.push("text on screen differs from the approved line");
          if (res.status === "ok") res.status = "mismatch";
        } else if (shown && norm(shown) !== norm(expected)) {
          res.notes.push("shown as a part of a split line — capture each part if the game exposes them");
        }
        results.push(res);
      }
      await ctx.close();
    }
  } finally {
    if (browser) await browser.close();
  }
  const bad = results.filter((r) => r.status !== "ok");
  const verdict = bad.length ? `NOT OK — ${bad.length} of ${results.length} line captures need attention` : `OK — ${results.length} line captures fit and match`;
  fs.writeFileSync(path.join(out, "report.json"), JSON.stringify({ verdict, url, results }, null, 2));
  const md = [
    `# Line capture — ${url}`, "", `URL opened: ${url}`, "", `Verdict: ${verdict}`, "",
    "| id | viewport | status | lines | notes | screenshot |", "|---|---|---|---|---|---|",
    ...results.map((r) => `| ${r.id} | ${r.viewport} | ${r.status} | ${r.lines ?? "-"} | ${r.notes.join("; ") || "-"} | ${r.screenshot || "-"} |`),
    "", `Checked: ${args.viewport.join(", ")} at DPR ${args.dpr}, ${args.browser} headless, placeholders at their longest values.`,
    "Not checked: real phones, Safari on iOS, font loading on slow networks, reading time per line.",
  ].join("\n");
  fs.writeFileSync(path.join(out, "report.md"), md + "\n");
  console.log(md);
  return bad.length ? 1 : 0;
}

main().then((code) => process.exit(code), (e) => { console.error(e && e.stack ? e.stack : String(e)); process.exit(2); });
