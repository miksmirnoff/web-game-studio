#!/usr/bin/env node
/**
 * smoke.mjs — play a built game by real input, check its links, or serve it locally.
 *
 * Purpose:  The release gate's eyes. Three subcommands:
 *   run    Open a built copy (--dir, served on 127.0.0.1) or a deployed URL (--url) in
 *          a headless browser per engine and viewport, wait for the ready signal, mute,
 *          play a steps file by clicks/taps/keys, and fail on: console errors, page
 *          errors, failed or >= 400 requests from the game's own origin, a step whose
 *          target was covered or hidden (a click that could not have reached its target
 *          is a FAILURE, never a pass), an expected effect that did not happen, a debug
 *          API exposed without ?test=1 (--prod), served bytes that differ
 *          from the tested build (--manifest), and a lost graphics context
 *          (state().gpu.lost after a screenshot step or at the end of the run). Every request to another host is stubbed
 *          and recorded, so tests never visit real outbound links (campaign tags stay
 *          clean) and the report lists which URLs the game tried to open.
 *   links  Static check of a built folder, no browser: every relative src/href/url() in
 *          HTML, CSS and web manifests resolves to a file with the exact case; root-
 *          absolute paths ("/x.js", which break on hosts that serve the game from a
 *          subfolder, e.g. itch.io), directory links, plain-http resources; host limits
 *          (file count, file size, total size, path length, index.html at the root).
 *   serve  Static server for a built folder (no-store, byte ranges for Safari video,
 *          game MIME types, optional cross-origin isolation headers). Used by
 *          predeploy.sh so the viewport walk and the smoke run see the same bytes.
 *
 * Usage:
 *   All subcommands take --root <project> (default: current folder); relative paths in
 *   other arguments are resolved from it.
 *   nice -n 15 node smoke.mjs run (--dir BUILD | --url URL) [--steps steps.json]
 *        [--browser chromium] [--browser webkit] [--viewport 1300x750]
 *        [--viewport 844x390@3:touch] [--out DIR] [--prod] [--manifest build.json]
 *        [--allow-host cdn.example.com] [--ignore-console REGEX] [--timeout 20000]
 *        [--test-param test=1 | --no-test-param] [--playwright DIR] [--coi]
 *   (--pw-from: old name of --playwright)
 *   node smoke.mjs links --dir BUILD [--host generic|itch|netlify|cloudflare|github|crazygames]
 *        [--json] [--out report.md]
 *   node smoke.mjs serve --dir BUILD [--port 0] [--port-file FILE] [--coi]
 *
 *   Viewport syntax: WIDTHxHEIGHT[@DPR][:touch]  (touch = hasTouch + isMobile; taps
 *   instead of mouse clicks). Default viewports: 1300x750@2 and 844x390@3:touch.
 *   Default browser: chromium. --coi adds COOP/COEP headers (SharedArrayBuffer games).
 *
 *   Debug API switch: the game installs window.__game only when the URL has ?test=1. The
 *   steps run on the URL with --test-param (default test=1) added; --no-test-param opens it
 *   as given. --prod additionally opens the URL without the parameter in each browser,
 *   waits for ready and FAILS if window.__game is defined ("Debug API hidden without
 *   ?test=1: yes/no" in the report). The live smoke after a deploy is the same command
 *   with --url (the build is byte-identical).
 *
 * Steps file (JSON): {"steps": [ step, ... ]}. Each step has a "name" and one action:
 *   {"waitFor": {"text": "Play"}}                     visible text, or {"selector": "#hud"}
 *   {"click": {"text": "Play"}, "expect": {...}}      also {"role":"button","name":"Play"},
 *                                                     {"selector":"#go"}, {"at":[0.5,0.62]}
 *                                                     (fraction of the viewport, for canvas UI)
 *   {"key": "Space"}                                  keyboard press
 *   {"drag": {"from": T, "to": T, "steps": 12, "duration": 300}}
 *                                                     T = {"x":0.2,"y":0.7} (fractions of the
 *                                                     window), {"text": ".."} or {"selector": ".."};
 *                                                     touch viewports send touch events in
 *                                                     Chromium; WebKit/Firefox fall back to the
 *                                                     mouse with a note (same spec as the walk).
 *                                                     Touch drags reach a canvas game only when it
 *                                                     sets `touch-action: none` on the canvas;
 *                                                     otherwise the browser takes the gesture
 *                                                     (`pointercancel`) — for a drag-to-play game
 *                                                     that is a real defect; for a tap game do not
 *                                                     use drag steps on touch windows.
 *   {"goto": {"screen": "night", "params": {...}}}    window.__game.goto (needs ?test=1)
 *   {"sleep": 1500}                                   fixed wait, ms (prefer waitFor)
 *   {"screenshot": true}
 *   Optional on any step: "expect": {"text": ".."} | {"selector": ".."} |
 *     {"screen": "night"} (reads __game.state().screen) |
 *     {"state": {"path": "sim.towers.length", "gte": 1}} (reads __game.state(); one of
 *     eq|equals|gte|lte|in, or none = truthy; the walk's waitState semantics) |
 *     {"opened": "itch.io"} (a new tab or navigation to a URL containing this, stubbed) |
 *     {"urlIncludes": ".."}. On a canvas game, prove a tap by its effect on state, not by
 *     a screen that was already showing.
 *   "devOnly": true (skipped and listed as not checked when window.__game is absent);
 *   "touchOnly"/"mouseOnly": true.
 *   "stopOnFail": false (continue after a failed step; the walk calls it "continueOnFail").
 *   Without --steps: load, ready, mute, screenshot, 3 s idle, no errors.
 *
 * Game contract (from game-engine): ready = <html data-game-ready="1"> or
 *   window.__game.ready === true; the version is read from __game.version or
 *   <html data-game-version="…"> and printed in the report; window.__game.settings.set("music"|"sfx", 0) is called
 *   when present; WebKit has no mute flag, so the game must mute itself when
 *   navigator.webdriver is true. Without ?test=1 the build must not expose window.__game.
 *
 * Inputs:   a built folder or URL; optional steps JSON; optional build manifest from
 *           fingerprint.py build --out.
 * Outputs:  run:   <out>/report.json, <out>/report.md (verdict first), screenshots in
 *                  <out>/<browser>-<viewport>/NN-<name>.png
 *           links: text or JSON on stdout, optional markdown file
 *           serve: prints "SERVING http://127.0.0.1:<port>/" and runs until stopped
 * Deps:     Node 18+. run needs Playwright: see the resolver note — --playwright,
 *           <root>/node_modules, <root>/game/node_modules. links and serve use Node only.
 * Network:  run talks only to --url's origin (and --allow-host); everything else is
 *           stubbed. links and serve: none (serve binds 127.0.0.1).
 * Exit:     0 pass; 1 fail (any check above, or link errors); 2 bad arguments, missing
 *           Playwright, or the game never became ready / is behind a password (401).
 * Notes:    One browser at a time; run under `nice -n 15`; browsers closed in finally.
 *           Never take screenshots while measuring frame times (this script measures none).
 */
import fs from "node:fs";
import path from "node:path";
import http from "node:http";
import crypto from "node:crypto";
import { createRequire } from "node:module";

const MIME = {
  ".html": "text/html; charset=utf-8", ".htm": "text/html; charset=utf-8",
  ".js": "text/javascript; charset=utf-8", ".mjs": "text/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8", ".json": "application/json", ".map": "application/json",
  ".webmanifest": "application/manifest+json", ".wasm": "application/wasm",
  ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif",
  ".webp": "image/webp", ".avif": "image/avif", ".svg": "image/svg+xml", ".ico": "image/x-icon",
  ".mp3": "audio/mpeg", ".ogg": "audio/ogg", ".oga": "audio/ogg", ".m4a": "audio/mp4",
  ".aac": "audio/aac", ".wav": "audio/wav", ".opus": "audio/ogg",
  ".mp4": "video/mp4", ".webm": "video/webm", ".mov": "video/quicktime",
  ".woff": "font/woff", ".woff2": "font/woff2", ".ttf": "font/ttf", ".otf": "font/otf",
  ".glb": "model/gltf-binary", ".gltf": "model/gltf+json", ".ktx2": "image/ktx2",
  ".txt": "text/plain; charset=utf-8", ".xml": "application/xml", ".pck": "application/octet-stream",
};

const HOSTS = {
  generic: {},
  netlify: {},
  itch: { maxFiles: 1000, maxFileBytes: 200 * 1024 * 1024, maxTotalBytes: 500 * 1024 * 1024,
          maxPath: 240, rootAbsoluteIsError: true, dirLinkIsError: true },
  cloudflare: { maxFiles: 20000, maxFileBytes: 25 * 1024 * 1024 },
  github: { maxTotalBytes: 1024 * 1024 * 1024 },
  crazygames: { maxFiles: 1500, maxTotalBytes: 250 * 1024 * 1024 },
};

const HELP = `smoke.mjs — run | links | serve (see the header of this file for details); every subcommand takes [--root DIR]
  node smoke.mjs run (--dir BUILD | --url URL) [--steps steps.json] [--browser chromium|webkit]...
       [--viewport 1300x750@2] [--viewport 844x390@3:touch] [--out DIR] [--prod]
       [--manifest build.json] [--allow-host HOST]... [--ignore-console REGEX] [--timeout MS]
       [--test-param k=v (default test=1) | --no-test-param] [--playwright DIR] [--coi]
       --pw-from: old name of --playwright
       --prod: also open the URL without the test parameter and fail if window.__game exists
  node smoke.mjs links --dir BUILD [--host generic|itch|netlify|cloudflare|github|crazygames] [--json] [--out FILE]
  node smoke.mjs serve --dir BUILD [--port 0] [--port-file FILE] [--coi]
Exit: 0 pass, 1 fail, 2 setup error.`;

const REPEATABLE = new Set(["browser", "viewport", "allow-host"]);
const FLAGS = new Set(["prod", "json", "coi", "help", "no-test-param"]);

function parseArgs(argv) {
  const a = { _: [] };
  for (let i = 0; i < argv.length; i++) {
    const t = argv[i];
    if (t === "-h" || t === "--help") { a.help = true; continue; }
    if (!t.startsWith("--")) { a._.push(t); continue; }
    const k = t.slice(2);
    if (FLAGS.has(k)) { a[k] = true; continue; }
    const v = argv[i + 1];
    if (v === undefined) throw new Error(`missing value for --${k}`);
    i++;
    if (REPEATABLE.has(k)) (a[k] = a[k] || []).push(v); else a[k] = v;
  }
  return a;
}

function now() { return new Date().toISOString(); }
function sha256(buf) { return crypto.createHash("sha256").update(buf).digest("hex"); }
function slug(s) { return String(s).toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 40) || "step"; }

/* ------------------------------------------------------------------ serve */

function safeJoin(root, urlPath) {
  let p;
  try { p = decodeURIComponent(urlPath.split("?")[0].split("#")[0]); } catch { return null; }
  const full = path.resolve(root, "." + p);
  if (full !== root && !full.startsWith(root + path.sep)) return null;
  return full;
}

function createStaticServer(dir, { coi = false, log = null } = {}) {
  const root = path.resolve(dir);
  const realRoot = fs.realpathSync.native(root);
  return http.createServer((req, res) => {
    const headers = { "Cache-Control": "no-store", "Accept-Ranges": "bytes" };
    if (coi) {
      headers["Cross-Origin-Opener-Policy"] = "same-origin";
      headers["Cross-Origin-Embedder-Policy"] = "require-corp";
    }
    let file = safeJoin(root, req.url || "/");
    if (file && fs.existsSync(file) && fs.statSync(file).isDirectory()) file = path.join(file, "index.html");
    let caseBad = false;
    if (file && fs.existsSync(file)) {
      // Hosts are case-sensitive; macOS and Windows disks are not. Serve like a host.
      try { caseBad = path.relative(realRoot, fs.realpathSync.native(file)) !== path.relative(root, file); } catch { caseBad = true; }
    }
    if (!file || caseBad || !fs.existsSync(file) || !fs.statSync(file).isFile()) {
      if (log) log(`404 ${req.url}${caseBad ? " (case mismatch)" : ""}`);
      res.writeHead(404, { ...headers, "Content-Type": "text/plain" });
      res.end("not found");
      return;
    }
    const size = fs.statSync(file).size;
    headers["Content-Type"] = MIME[path.extname(file).toLowerCase()] || "application/octet-stream";
    const range = /bytes=(\d*)-(\d*)/.exec(req.headers.range || "");
    if (range) {
      let start = range[1] === "" ? Math.max(0, size - Number(range[2] || 0)) : Number(range[1]);
      let end = range[1] !== "" && range[2] !== "" ? Number(range[2]) : size - 1;
      if (start >= size || end < start) {
        res.writeHead(416, { ...headers, "Content-Range": `bytes */${size}` });
        res.end();
        return;
      }
      end = Math.min(end, size - 1);
      res.writeHead(206, { ...headers, "Content-Range": `bytes ${start}-${end}/${size}`, "Content-Length": end - start + 1 });
      if (req.method === "HEAD") return res.end();
      fs.createReadStream(file, { start, end }).pipe(res);
      return;
    }
    res.writeHead(200, { ...headers, "Content-Length": size });
    if (req.method === "HEAD") return res.end();
    fs.createReadStream(file).pipe(res);
  });
}

function listen(server, port) {
  return new Promise((resolve, reject) => {
    server.once("error", reject);
    server.listen(Number(port) || 0, "127.0.0.1", () => resolve(server.address().port));
  });
}

async function cmdServe(a) {
  if (!a.dir || !fs.existsSync(a.dir)) { console.error("serve: --dir BUILD is required and must exist"); return 2; }
  const server = createStaticServer(a.dir, { coi: !!a.coi, log: (m) => console.error(m) });
  const port = await listen(server, a.port || 0);
  if (a["port-file"]) fs.writeFileSync(a["port-file"], String(port));
  console.log(`SERVING http://127.0.0.1:${port}/`);
  const stop = () => server.close(() => process.exit(0));
  process.on("SIGTERM", stop);
  process.on("SIGINT", stop);
  return new Promise(() => {});
}

/* ------------------------------------------------------------------ links */

function walkFiles(root) {
  const out = [];
  const stack = [""];
  while (stack.length) {
    const rel = stack.pop();
    const abs = path.join(root, rel);
    for (const name of fs.readdirSync(abs).sort()) {
      if (name === ".DS_Store" || name === "Thumbs.db") continue;
      const r = rel ? `${rel}/${name}` : name;
      const st = fs.lstatSync(path.join(root, r));
      if (st.isDirectory()) stack.push(r);
      else out.push({ rel: r, size: st.size });
    }
  }
  return out.sort((x, y) => (x.rel < y.rel ? -1 : x.rel > y.rel ? 1 : 0));
}

const ASSET_EXT = "png|webp|jpe?g|avif|gif|svg|mp3|ogg|m4a|aac|wav|opus|webm|mp4|json|woff2?|ttf|otf|glb|gltf|ktx2|wasm|atlas|bin";

function extractRefs(rel, text) {
  const refs = [];
  const ext = path.extname(rel).toLowerCase();
  const push = (ref, kind) => refs.push({ ref: ref.trim(), kind, from: rel });
  if (ext === ".html" || ext === ".htm") {
    for (const m of text.matchAll(/\s(src|href|poster|data-src)\s*=\s*["']([^"']+)["']/gi)) push(m[2], m[1].toLowerCase());
    for (const m of text.matchAll(/\ssrcset\s*=\s*["']([^"']+)["']/gi))
      for (const part of m[1].split(",")) push(part.trim().split(/\s+/)[0], "srcset");
    for (const m of text.matchAll(/<meta[^>]+property\s*=\s*["']og:image["'][^>]*>/gi)) {
      const c = /content\s*=\s*["']([^"']+)["']/i.exec(m[0]);
      if (c) push(c[1], "og:image");
    }
    for (const m of text.matchAll(/url\(\s*["']?([^"')]+)["']?\s*\)/gi)) push(m[1], "css-url");
  } else if (ext === ".css") {
    for (const m of text.matchAll(/url\(\s*["']?([^"')]+)["']?\s*\)/gi)) push(m[1], "css-url");
  } else if (ext === ".webmanifest" || rel.endsWith("manifest.json")) {
    try {
      const j = JSON.parse(text);
      for (const ic of j.icons || []) if (ic && ic.src) push(ic.src, "manifest-icon");
    } catch { /* not a manifest */ }
  } else if (ext === ".js" || ext === ".mjs") {
    const re = new RegExp("[\"'`]((?:\\./|[A-Za-z0-9_\\-])[^\"'`\\s${}]*\\.(?:" + ASSET_EXT + "))[\"'`]", "g");
    for (const m of text.matchAll(re)) push(m[1], "js-literal");
  }
  return refs;
}

function cmdLinks(a) {
  if (!a.dir || !fs.existsSync(a.dir) || !fs.statSync(a.dir).isDirectory()) {
    console.error("links: --dir BUILD is required and must be a folder");
    return 2;
  }
  const hostName = a.host || "generic";
  const host = HOSTS[hostName];
  if (!host) { console.error(`links: unknown --host ${hostName}`); return 2; }
  const root = path.resolve(a.dir);
  const files = walkFiles(root);
  const exact = new Set(files.map((f) => f.rel));
  const lower = new Map(files.map((f) => [f.rel.toLowerCase(), f.rel]));
  const errors = [], warnings = [], external = new Set();
  let checked = 0;
  for (const f of files) {
    if (!/\.(html?|css|webmanifest|json|m?js)$/i.test(f.rel)) continue;
    if (f.size > 20 * 1024 * 1024) continue;
    const text = fs.readFileSync(path.join(root, f.rel), "utf8");
    for (const r of extractRefs(f.rel, text)) {
      const ref = r.ref;
      if (!ref || ref.startsWith("#") || /^(data|blob|mailto|tel|javascript|about):/i.test(ref)) continue;
      if (ref.includes("${") || ref.includes("{{")) continue;
      if (/^http:\/\//i.test(ref)) {
        (r.kind === "href" ? warnings : errors).push(`${r.from}: plain http ${r.kind} "${ref}" (blocked as mixed content on https hosts)`);
        continue;
      }
      if (/^(https:)?\/\//i.test(ref)) {
        external.add(ref);
        continue;
      }
      if (r.kind === "og:image") warnings.push(`${r.from}: og:image "${ref}" is relative; social previews need an absolute https URL at launch`);
      checked++;
      const clean = ref.split("#")[0].split("?")[0];
      let target;
      if (clean.startsWith("/")) {
        const msg = `${r.from}: root-absolute path "${ref}" (breaks when the game is served from a subfolder, e.g. itch.io)`;
        (host.rootAbsoluteIsError ? errors : warnings).push(msg);
        target = clean.slice(1);
      } else {
        const baseDir = r.kind === "js-literal" ? "" : path.posix.dirname(r.from);
        target = path.posix.normalize(path.posix.join(baseDir === "." ? "" : baseDir, clean));
      }
      try { target = decodeURIComponent(target); } catch { /* keep raw */ }
      if (target.startsWith("..")) { errors.push(`${r.from}: "${ref}" points outside the build folder`); continue; }
      if (clean.endsWith("/") || target === "." || target === "") {
        if (r.kind === "href" && (target === "." || target === "")) continue;
        const msg = `${r.from}: link to a folder "${ref}" (some hosts answer 403 for paths ending in "/")`;
        (host.dirLinkIsError ? errors : warnings).push(msg);
        continue;
      }
      if (exact.has(target)) continue;
      const ci = lower.get(target.toLowerCase());
      const where = `${r.from}: ${r.kind} "${ref}"`;
      if (ci) errors.push(`${where} — case mismatch, the file is "${ci}" (case-sensitive servers return 404)`);
      else if (r.kind === "js-literal") warnings.push(`${where} — no such file (string in code; verify at runtime)`);
      else errors.push(`${where} — missing file`);
    }
  }
  const total = files.reduce((s, f) => s + f.size, 0);
  if (!exact.has("index.html")) errors.push("index.html is not at the root of the build folder");
  if (host.maxFiles && files.length > host.maxFiles) errors.push(`${files.length} files > ${hostName} limit ${host.maxFiles}`);
  if (host.maxTotalBytes && total > host.maxTotalBytes) errors.push(`total ${total} bytes > ${hostName} limit ${host.maxTotalBytes}`);
  for (const f of files) {
    if (host.maxFileBytes && f.size > host.maxFileBytes) errors.push(`${f.rel}: ${f.size} bytes > ${hostName} per-file limit ${host.maxFileBytes}`);
    if (host.maxPath && f.rel.length > host.maxPath) errors.push(`${f.rel}: path longer than ${host.maxPath} characters`);
  }
  const largest = [...files].sort((x, y) => y.size - x.size || (x.rel < y.rel ? -1 : 1)).slice(0, 5);
  const res = { verdict: errors.length ? "FAIL" : "PASS", host: hostName, files: files.length, bytes: total,
                refs_checked: checked, errors, warnings, external: [...external].sort(), largest };
  const md = [
    `${res.verdict} — links in ${a.dir} (host profile: ${hostName}; limits as of Dec 2026, verify live)`,
    "",
    `Files ${files.length} · ${total} bytes · relative references checked ${checked}`,
    "",
    "Errors", ...(errors.length ? errors.map((e) => `- ${e}`) : ["- none"]), "",
    "Warnings", ...(warnings.length ? warnings.map((e) => `- ${e}`) : ["- none"]), "",
    "Outbound and external URLs (not loaded; check each target by hand)",
    ...(external.size ? [...external].sort().map((e) => `- ${e}`) : ["- none"]), "",
    "Largest files", ...largest.map((f) => `- ${f.size} ${f.rel}`), "",
    "Not checked: paths built at runtime in code, files fetched by the engine from data files, live host headers.",
  ].join("\n");
  if (a.out) fs.writeFileSync(a.out, md + "\n");
  console.log(a.json ? JSON.stringify(res, null, 1) : md);
  return errors.length ? 1 : 0;
}

/* ------------------------------------------------------------------ run */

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

// expect.state / waitState semantics shared with viewport_walk.mjs: {path, eq|equals|gte|lte|in}.
function getPath(obj, p) {
  return String(p).split(".").reduce((o, k) => (o === null || o === undefined ? undefined : o[k]), obj);
}
function stateMatches(v, e) {
  const eq = "equals" in e ? e.equals : e.eq;
  if ("equals" in e || "eq" in e) return JSON.stringify(v) === JSON.stringify(eq);
  if ("in" in e) return Array.isArray(e.in) && e.in.some((x) => JSON.stringify(x) === JSON.stringify(v));
  if ("gte" in e) return typeof v === "number" && v >= e.gte;
  if ("lte" in e) return typeof v === "number" && v <= e.lte;
  return Boolean(v);
}

function parseViewport(v) {
  const m = /^(\d+)x(\d+)(?:@(\d+(?:\.\d+)?))?(:touch)?$/.exec(v);
  if (!m) throw new Error(`bad --viewport ${v} (use 1300x750@2 or 844x390@3:touch)`);
  return { label: v.replace(/[@:]/g, "_"), width: +m[1], height: +m[2], dpr: m[3] ? +m[3] : 1, touch: !!m[4] };
}

async function findTarget(page, t) {
  let loc;
  if (t.selector) loc = page.locator(t.selector);
  else if (t.role) loc = page.getByRole(t.role, t.name ? { name: t.name } : {});
  else if (t.text) loc = page.getByText(t.text, { exact: !!t.exact });
  else return null;
  for (const el of await loc.all()) if (await el.isVisible()) return el;
  return null;
}

async function checkExpect(page, exp, ctx, timeout) {
  if (!exp) return { ok: true, note: "no effect asserted" };
  const deadline = Date.now() + timeout;
  let last;
  while (Date.now() < deadline) {
    if (exp.text && (await findTarget(page, { text: exp.text }))) return { ok: true };
    if (exp.selector && (await findTarget(page, { selector: exp.selector }))) return { ok: true };
    if (exp.screen || exp.state) {
      const st = await page.evaluate(() => { try { return window.__game && window.__game.state ? JSON.parse(JSON.stringify(window.__game.state())) : null; } catch { return null; } });
      if (exp.screen && st && st.screen === exp.screen) return { ok: true };
      if (exp.state) {
        if (!exp.state.path) return { ok: false, note: "expect.state needs a path" };
        const v = st === null ? undefined : getPath(st, exp.state.path);
        last = st === null ? `state.${exp.state.path}: no window.__game.state() (is ?test=1 on the URL?)`
          : v === undefined ? `state.${exp.state.path} not found` : `state.${exp.state.path} = ${JSON.stringify(v)}`;
        if (st !== null && stateMatches(getPath(st, exp.state.path), exp.state)) return { ok: true };
      }
    }
    if (exp.opened && ctx.opened.some((u) => u.includes(exp.opened))) return { ok: true };
    if (exp.urlIncludes && ctx.opened.some((u) => u.includes(exp.urlIncludes))) return { ok: true };
    await page.waitForTimeout(150);
  }
  return { ok: false, note: `expected ${JSON.stringify(exp)} not seen within ${timeout} ms${last !== undefined ? ` (${last})` : ""}` };
}

// A drag end point (same spec as viewport_walk.mjs): {x, y} fractions of the window, {text} or {selector}.
async function dragPoint(page, vp, t, which) {
  if (!t || typeof t !== "object") throw new Error(`drag needs "${which}": {x, y}, {text} or {selector}`);
  if (typeof t.x === "number" && typeof t.y === "number") {
    const x = t.x <= 1 ? t.x * vp.width : t.x, y = t.y <= 1 ? t.y * vp.height : t.y;
    return { x, y };
  }
  const el = await findTarget(page, t);
  if (!el) throw new Error(`drag ${which} target ${JSON.stringify(t)} not found or not visible`);
  const box = await el.boundingBox();
  if (!box) throw new Error(`drag ${which} target has no box`);
  const x = box.x + box.width / 2, y = box.y + box.height / 2;
  if (which === "from") {
    const ok = await el.evaluate((n, [px, py]) => { const h = document.elementFromPoint(px, py); return !!h && (h === n || n.contains(h)); }, [x, y]);
    if (!ok) throw new Error("drag start is covered — the gesture could not reach it");
  }
  return { x, y };
}

async function doDrag(page, engineName, vp, d) {
  const from = await dragPoint(page, vp, d.from, "from");
  const to = await dragPoint(page, vp, d.to, "to");
  const n = Math.max(1, Math.round(Number(d.steps ?? 12)));
  const pause = Math.max(0, Number(d.duration ?? 300)) / n;
  const at = (i) => [from.x + ((to.x - from.x) * i) / n, from.y + ((to.y - from.y) * i) / n];
  if (vp.touch && engineName === "chromium") {
    const cdp = await page.context().newCDPSession(page);
    const touch = (type, x, y) => cdp.send("Input.dispatchTouchEvent", { type, touchPoints: type === "touchEnd" ? [] : [{ x: Math.round(x), y: Math.round(y), id: 1 }] });
    await touch("touchStart", from.x, from.y);
    for (let i = 1; i <= n; i++) { await page.waitForTimeout(pause); await touch("touchMove", ...at(i)); }
    await touch("touchEnd");
    await cdp.detach().catch(() => {});
    return null;
  }
  await page.mouse.move(from.x, from.y);
  await page.mouse.down();
  for (let i = 1; i <= n; i++) { await page.waitForTimeout(pause); await page.mouse.move(...at(i)); }
  await page.mouse.up();
  return vp.touch ? `touch drag is not available in ${engineName}: sent as a mouse drag` : null;
}

async function waitReady(page, timeout) {
  await page.waitForFunction(() => document.documentElement.dataset.gameReady === "1" ||
    (window.__game && window.__game.ready === true), null, { timeout });
}

// state().gpu = { lost, reason, … } from the debug contract; null without the debug API.
const readGpu = (page) => page.evaluate(() => {
  try { const g = window.__game; const s = g && typeof g.state === "function" ? g.state() : null;
    return s && s.gpu && typeof s.gpu === "object" ? JSON.parse(JSON.stringify(s.gpu)) : null; } catch { return null; }
}).catch(() => null);
const gpuNote = (g) => `graphics context lost (state().gpu.lost, reason ${g.reason ?? "unknown"}): the screenshots show broken frames`;

async function runOne(pw, engineName, vp, cfg) {
  const result = { browser: engineName, viewport: vp.label, steps: [], console: [], pageErrors: [],
                   badRequests: [], opened: [], stubbed: [], hash: { checked: !!cfg.manifest, matched: 0, mismatched: [], htmlDiffers: [] },
                   crashed: [], notChecked: [], started: now() };
  const engine = pw[engineName];
  if (!engine) throw new Error(`unknown browser ${engineName}`);
  const dir = path.join(cfg.out, `${engineName}-${vp.label}`);
  fs.mkdirSync(dir, { recursive: true });
  const base = new URL(cfg.url);
  const allowed = new Set([base.host, ...(cfg.allowHosts || [])]);
  const ignore = cfg.ignoreConsole ? new RegExp(cfg.ignoreConsole) : null;
  let browser;
  let closing = false;  // our own browser.close() also fires "disconnected": not a crash
  try {
    browser = await engine.launch({ headless: true, args: engineName === "chromium" ? ["--mute-audio"] : [] });
    browser.on("disconnected", () => { if (!closing) result.crashed.push(`${now()} browser disconnected`); });
    const context = await browser.newContext({ viewport: { width: vp.width, height: vp.height },
      deviceScaleFactor: vp.dpr, hasTouch: vp.touch, isMobile: vp.touch && engineName !== "firefox" });
    await context.route("**/*", (route) => {
      const u = route.request().url();
      let h = "";
      try { h = new URL(u).host; } catch { return route.continue(); }
      if (allowed.has(h) || u.startsWith("data:") || u.startsWith("blob:")) return route.continue();
      result.stubbed.push(u);
      if (route.request().resourceType() === "document") result.opened.push(u);
      return route.fulfill({ status: 200, contentType: "text/html", body: "<!doctype html><title>stub</title>stubbed by smoke.mjs" });
    });
    if (cfg.prod) {
      // The production check: the same build opened without the test parameter must hide the debug API.
      const p0 = await context.newPage();
      const name = "debug API hidden without ?test=1";
      try {
        await p0.goto(cfg.plainUrl, { waitUntil: "domcontentloaded", timeout: cfg.timeout });
        await waitReady(p0, cfg.timeout);
        const exposed = await p0.evaluate(() => typeof window.__game !== "undefined");
        result.debugHidden = !exposed;
        result.steps.push(exposed ? { name, ok: false, note: `window.__game is defined on ${cfg.plainUrl} (debug API exposed without ?test=1)` } : { name, ok: true });
      } catch (e) {
        result.debugHidden = null;
        result.steps.push({ name, ok: false, note: `could not check on ${cfg.plainUrl}: ${String(e && e.message || e).split("\n")[0]}` });
      } finally { await p0.close().catch(() => {}); }
    }
    const page = await context.newPage();
    // Pages opened after this point are popups (window.open, target=_blank): record them.
    context.on("page", (p) => {
      if (p.url() && p.url() !== "about:blank") result.opened.push(p.url());
      p.on("framenavigated", (f) => { if (f === p.mainFrame() && f.url() !== "about:blank") result.opened.push(f.url()); });
    });
    page.on("console", (m) => { if (m.type() === "error" && !(ignore && ignore.test(m.text()))) result.console.push(m.text()); });
    page.on("pageerror", (e) => result.pageErrors.push(String(e && e.message || e)));
    page.on("crash", () => result.crashed.push(`${now()} page crashed`));
    page.on("requestfailed", (r) => {
      try { if (new URL(r.url()).host === base.host) result.badRequests.push(`${r.failure() && r.failure().errorText} ${r.url()}`); } catch { /* ignore */ }
    });
    page.on("response", async (r) => {
      let u;
      try { u = new URL(r.url()); } catch { return; }
      if (u.host !== base.host) return;
      if (r.status() >= 400) { result.badRequests.push(`${r.status()} ${r.url()}`); return; }
      if (!cfg.manifest || r.status() !== 200) return;
      const basePath = base.pathname.endsWith("/") ? base.pathname : base.pathname.replace(/[^/]*$/, "");
      let rel = decodeURIComponent(u.pathname.startsWith(basePath) ? u.pathname.slice(basePath.length) : u.pathname.slice(1));
      if (rel === "" || rel.endsWith("/")) rel += "index.html";
      const want = cfg.manifest.files[rel];
      if (!want) return;
      try {
        const got = sha256(await r.body());
        if (got === want.sha256) result.hash.matched++;
        else if (/\.html?$/.test(rel)) result.hash.htmlDiffers.push(rel);
        else result.hash.mismatched.push(rel);
      } catch { /* body unavailable (e.g. range) */ }
    });

    let resp;
    try { resp = await page.goto(cfg.url, { waitUntil: "domcontentloaded", timeout: cfg.timeout }); }
    catch (e) { result.fatal = `could not open ${cfg.url}: ${String(e && e.message || e).split("\n")[0]}`; return result; }
    if (resp && resp.status() === 401) { result.fatal = "401 — the site is password-protected; content cannot be verified from outside"; return result; }
    try { await waitReady(page, cfg.timeout); }
    catch { result.fatal = `game never became ready within ${cfg.timeout} ms (no data-game-ready="1" and no __game.ready)`; await page.screenshot({ path: path.join(dir, "00-not-ready.png") }).catch(() => {}); return result; }
    await page.evaluate(() => { try { const s = window.__game && window.__game.settings; if (s && s.set) { s.set("music", 0); s.set("sfx", 0); } } catch { /* optional */ } });
    const hasDebug = await page.evaluate(() => typeof window.__game !== "undefined");
    result.version = await page.evaluate(() => { try { return (window.__game && window.__game.version) || document.documentElement.dataset.gameVersion || null; } catch { return null; } });
    await page.screenshot({ path: path.join(dir, "00-ready.png") });

    const steps = cfg.steps.length ? cfg.steps : [{ name: "idle", sleep: 3000 }, { name: "after-idle", screenshot: true }];
    let n = 0;
    for (const st of steps) {
      n++;
      const rec = { name: st.name || `step ${n}`, ok: true };
      if (st.devOnly && !hasDebug) { rec.skipped = "devOnly"; result.notChecked.push(`${rec.name} (dev-only step: window.__game absent)`); result.steps.push(rec); continue; }
      if (st.touchOnly && !vp.touch) { rec.skipped = "touchOnly"; result.steps.push(rec); continue; }
      if (st.mouseOnly && vp.touch) { rec.skipped = "mouseOnly"; result.steps.push(rec); continue; }
      try {
        if (st.waitFor) {
          const ok = await checkExpect(page, st.waitFor, result, cfg.timeout);
          if (!ok.ok) { rec.ok = false; rec.note = ok.note; }
        } else if (st.click) {
          let cx, cy;
          if (Array.isArray(st.click.at)) {
            cx = st.click.at[0] * vp.width; cy = st.click.at[1] * vp.height;
          } else {
            const el = await findTarget(page, st.click);
            if (!el) { rec.ok = false; rec.note = `target ${JSON.stringify(st.click)} not found or not visible`; }
            else {
              const box = await el.boundingBox();
              if (!box) { rec.ok = false; rec.note = "target has no box"; }
              else {
                cx = box.x + box.width / 2; cy = box.y + box.height / 2;
                if (cx < 0 || cy < 0 || cx > vp.width || cy > vp.height) { rec.ok = false; rec.note = `target center off-screen (${cx.toFixed(0)}, ${cy.toFixed(0)})`; }
                else {
                  const hit = await el.evaluate((t, [x, y]) => { const h = document.elementFromPoint(x, y);
                    return { ok: !!h && (h === t || t.contains(h)), hit: h ? `${h.tagName.toLowerCase()}${h.id ? "#" + h.id : ""}${typeof h.className === "string" && h.className ? "." + h.className.split(/\s+/).join(".") : ""}` : null }; }, [cx, cy]);
                  if (!hit.ok) { rec.ok = false; rec.note = `target covered by ${hit.hit} — the ${vp.touch ? "tap" : "click"} could not reach it`; }
                }
              }
            }
          }
          if (rec.ok) {
            if (vp.touch) await page.touchscreen.tap(cx, cy); else await page.mouse.click(cx, cy);
            const ok = await checkExpect(page, st.expect, result, st.timeout || cfg.timeout);
            if (!ok.ok) { rec.ok = false; rec.note = ok.note; } else if (ok.note) rec.note = ok.note;
          }
        } else if (st.drag) {
          const note = await doDrag(page, engineName, vp, st.drag);
          if (note) { rec.note = note; result.notChecked.push(`${rec.name}: ${note}`); }
          const ok = await checkExpect(page, st.expect, result, st.timeout || cfg.timeout);
          if (!ok.ok) { rec.ok = false; rec.note = ok.note; }
        } else if (st.key) {
          await page.keyboard.press(st.key);
          const ok = await checkExpect(page, st.expect, result, st.timeout || cfg.timeout);
          if (!ok.ok) { rec.ok = false; rec.note = ok.note; }
        } else if (st.goto) {
          const has = await page.evaluate(() => !!(window.__game && typeof window.__game.goto === "function"));
          if (!has) throw new Error("window.__game.goto is missing (the steps URL needs ?test=1; see --test-param)");
          await page.evaluate((g) => window.__game.goto(g.screen, g.params || {}), st.goto);
          const ok = await checkExpect(page, st.expect || { screen: st.goto.screen }, result, st.timeout || cfg.timeout);
          if (!ok.ok) { rec.ok = false; rec.note = ok.note; }
        } else if (typeof st.sleep === "number") {
          await page.waitForTimeout(st.sleep);
        } else if (!st.screenshot) {
          rec.ok = false; rec.note = "step has no known action";
        }
        if (rec.ok && st.expect && !(st.waitFor || st.click || st.drag || st.key || st.goto)) {   // "expect" is optional on any step (header), sleep and screenshot included
          const ok = await checkExpect(page, st.expect, result, st.timeout || cfg.timeout);
          if (!ok.ok) { rec.ok = false; rec.note = ok.note; }
        }
        if (st.screenshot || !rec.ok) {
          rec.screenshot = path.join(dir, `${String(n).padStart(2, "0")}-${slug(rec.name)}.png`);
          await page.screenshot({ path: rec.screenshot });
          const g = st.screenshot ? await readGpu(page) : null;
          if (g && g.lost === true) { rec.ok = false; rec.note = gpuNote(g); result.gpuLost = rec.note; }
        }
      } catch (e) {
        rec.ok = false; rec.note = String(e && e.message || e).split("\n")[0];
      }
      result.steps.push(rec);
      if (!rec.ok && st.stopOnFail !== false) break;
    }
    if (n < steps.length) result.notChecked.push(`${steps.length - n} later step(s) not run after a failure`);
    const gEnd = await readGpu(page);
    if (gEnd && gEnd.lost === true && !result.gpuLost) result.gpuLost = `at the end of the run: ${gpuNote(gEnd)}`;
  } finally {
    closing = true;
    if (browser) await browser.close().catch(() => {});
    result.finished = now();
  }
  return result;
}

function judge(r) {
  const reasons = [];
  if (r.fatal) reasons.push(r.fatal);
  for (const s of r.steps) if (!s.ok) reasons.push(`step "${s.name}": ${s.note}`);
  if (r.console.length) reasons.push(`${r.console.length} console error(s)`);
  if (r.pageErrors.length) reasons.push(`${r.pageErrors.length} uncaught page error(s)`);
  if (r.badRequests.length) reasons.push(`${r.badRequests.length} failed request(s) on the game's origin`);
  if (r.hash.mismatched.length) reasons.push(`${r.hash.mismatched.length} served file(s) differ from the tested build`);
  if (r.hash.checked && !r.fatal && r.hash.matched === 0 && !r.hash.mismatched.length && !r.hash.htmlDiffers.length)
    reasons.push("served bytes not compared: 0 files matched the manifest (wrong base URL, or the game runs in an iframe on another host)");
  if (r.crashed.length) reasons.push(`crash or disconnect: ${r.crashed.join("; ")}`);
  if (r.gpuLost && !r.steps.some((s) => s.note === r.gpuLost)) reasons.push(r.gpuLost);
  return reasons;
}

async function cmdRun(a) {
  if (!a.dir && !a.url) { console.error("run: --dir BUILD or --url URL is required\n" + HELP); return 2; }
  const out = a.out || path.join(path.resolve(a.root || "."), "reviews", `${new Date().toISOString().slice(0, 10)}_smoke`);
  fs.mkdirSync(out, { recursive: true });
  let steps = [];
  if (a.steps) {
    try { const j = JSON.parse(fs.readFileSync(a.steps, "utf8")); steps = Array.isArray(j) ? j : j.steps || []; }
    catch (e) { console.error(`run: cannot read steps ${a.steps}: ${e.message}`); return 2; }
  }
  let manifest = null;
  if (a.manifest) {
    try { manifest = JSON.parse(fs.readFileSync(a.manifest, "utf8")); } catch (e) { console.error(`run: bad --manifest: ${e.message}`); return 2; }
  }
  let viewports;
  try { viewports = (a.viewport || ["1300x750@2", "844x390@3:touch"]).map(parseViewport); } catch (e) { console.error(e.message); return 2; }
  const browsers = a.browser || ["chromium"];
  const testParam = a["no-test-param"] ? null : (a["test-param"] || "test=1");
  let pw;
  try { pw = await loadPlaywright(path.resolve(a.root || "."), a.playwright || a["pw-from"]); } catch (e) { console.error(e.message); return 2; }
  let server = null;
  let url = a.url;
  if (a.dir) {
    if (!fs.existsSync(path.join(a.dir, "index.html"))) { console.error(`run: ${a.dir}/index.html not found`); return 2; }
    server = createStaticServer(a.dir, { coi: !!a.coi });
    url = `http://127.0.0.1:${await listen(server, 0)}/`;
  }
  let openUrl;
  try { openUrl = withTestParam(url, testParam); } catch (e) { console.error(`run: bad URL ${url}: ${e.message}`); return 2; }
  const cfg = { url: openUrl, plainUrl: url, out, steps, manifest, prod: !!a.prod, allowHosts: a["allow-host"] || [],
                ignoreConsole: a["ignore-console"], timeout: Number(a.timeout || 20000) };
  const runs = [];
  let setupFail = false;
  try {
    for (const b of browsers) for (const vp of viewports) {
      const r = await runOne(pw, b, vp, cfg);
      r.reasons = judge(r);
      r.verdict = r.reasons.length ? "FAIL" : "PASS";
      if (r.fatal && /401|never became ready|could not open/.test(r.fatal)) setupFail = true;
      runs.push(r);
      console.log(`${r.verdict} ${b} ${vp.label}${r.reasons.length ? " — " + r.reasons[0] : ""}`);
    }
  } finally {
    if (server) server.close();
  }
  const pass = runs.every((r) => r.verdict === "PASS");
  const report = { verdict: pass ? "PASS" : "FAIL", url: a.url || `(local copy of ${a.dir})`, steps_url: cfg.url, prod: cfg.prod, runs };
  fs.writeFileSync(path.join(out, "report.json"), JSON.stringify(report, null, 1));
  const lines = [`${report.verdict} — smoke ${cfg.prod ? "(production check) " : ""}on ${report.url}`, "", `Steps opened: ${cfg.url}`, ""];
  if (cfg.prod) {
    const hid = runs.map((r) => r.debugHidden);
    lines.push(`Debug API hidden without ?test=1: ${hid.every((x) => x === true) ? "yes" : hid.some((x) => x === false) ? "no" : "not checked"}`, "");
  }
  lines.push("| Browser | Viewport | Verdict | Steps ok | Console errors | Page errors | Bad requests | Opened (stubbed) |", "|---|---|---|---|---|---|---|---|");
  const versions = [...new Set(runs.map((r) => r.version).filter(Boolean))];
  if (versions.length) lines.splice(4, 0, `Game version reported: ${versions.join(", ")}`, "");
  for (const r of runs) lines.push(`| ${r.browser} | ${r.viewport} | ${r.verdict} | ${r.steps.filter((s) => s.ok && !s.skipped).length}/${r.steps.length} | ${r.console.length} | ${r.pageErrors.length} | ${r.badRequests.length} | ${new Set(r.opened).size} |`);
  lines.push("");
  for (const r of runs) {
    if (r.reasons.length) { lines.push(`Failures — ${r.browser} ${r.viewport}`); for (const x of r.reasons) lines.push(`- ${x}`); lines.push(""); }
    if (manifest) lines.push(`Served bytes vs tested build — ${r.browser} ${r.viewport}: ${r.hash.matched} matched, ${r.hash.mismatched.length} differ${r.hash.mismatched.length ? ` (${r.hash.mismatched.join(", ")})` : ""}${r.hash.htmlDiffers.length ? `, HTML differs (host may inject snippets): ${r.hash.htmlDiffers.join(", ")}` : ""}`);
  }
  const opened = [...new Set(runs.flatMap((r) => r.opened))];
  lines.push("", "Outbound URLs the game opened (stubbed, never visited):", ...(opened.length ? opened.map((u) => `- ${u}`) : ["- none"]));
  const nc = [...new Set(runs.flatMap((r) => r.notChecked))];
  lines.push("", "Not checked:", "- sound (muted under automation), real devices, live headers, the targets of outbound links",
    ...nc.map((x) => `- ${x}`));
  fs.writeFileSync(path.join(out, "report.md"), lines.join("\n") + "\n");
  console.log(`${report.verdict} — report: ${path.join(out, "report.md")}`);
  if (setupFail) return 2;
  return pass ? 0 : 1;
}

function applyRoot(a) {
  // --root <project>: relative paths in arguments are resolved from it (default: cwd).
  const root = path.resolve(a.root || ".");
  for (const k of ["dir", "out", "steps", "manifest", "port-file", "pw-from", "playwright"]) {
    if (a[k] && !path.isAbsolute(a[k])) a[k] = path.join(root, a[k]);
  }
  return a;
}

async function main() {
  let a;
  try { a = applyRoot(parseArgs(process.argv.slice(2))); } catch (e) { console.error(e.message); return 2; }
  const cmd = a._[0] || (a.help ? "help" : "run");
  if (a.help || cmd === "help") { console.log(HELP); return 0; }
  if (cmd === "serve") return cmdServe(a);
  if (cmd === "links") return cmdLinks(a);
  if (cmd === "run") return cmdRun(a);
  console.error(`unknown subcommand ${cmd}\n${HELP}`);
  return 2;
}

main().then((code) => { if (typeof code === "number") process.exitCode = code; },
  (e) => { console.error(`smoke: ${String(e && e.message || e).split("\n")[0]}`); process.exitCode = 2; });
