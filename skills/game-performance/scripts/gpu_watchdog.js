/**
 * gpu_watchdog.js — detect silent loss of 2D canvas graphics (WebKit/Safari GPU process) and
 * recover with a help message and a Reload that returns the player to the same place.
 *
 * Purpose:  In WebKit every canvas lives in a separate GPU process. When the system kills it,
 *           every canvas goes blank for good: no `contextlost` event, no console error, game logic
 *           keeps running, `getImageData` may throw ("Unable to get image data from canvas",
 *           "The object is in an invalid state"). This module watches a 64 px sentinel canvas
 *           painted opaque white once and reads one pixel about once a second (and on the first
 *           frame after the tab becomes visible). Loss = alpha != 255, or two refused reads in a
 *           row (one refusal alone is not a loss). In Chromium and Firefox, which fire
 *           `contextlost` on 2D canvases, the sentinel stays off (frequent readbacks there move
 *           canvases off the GPU); call watchCanvas() instead.
 *           On loss the game stops its loop and audio and calls showLossMessage(): a title, a
 *           hedged cause, 2–3 tips, what will happen, and one Reload button. Reload stores a small
 *           resume note in sessionStorage and reloads; after boot, takeResumePoint() returns it
 *           once (fresh notes only) so the game can return to the same level (from its start) or
 *           the hub. Show the message every time; never reload silently.
 *
 * Usage:    This file is runtime code for the game. Copy it into the game's source tree
 *           (e.g. game/src/vendor/gpu_watchdog.js), note the plugin version in a comment, and
 *           import it as an ES module:
 *             import { createGpuWatchdog, showLossMessage, reloadAndResume, takeResumePoint }
 *               from "./vendor/gpu_watchdog.js";
 *             const resume = takeResumePoint();                 // at boot, before the title
 *             const wd = createGpuWatchdog({ onLoss: (info) => gpuLost(info.reason) });
 *             // gpuLost is the game's own loss handler (exposed as __game.gpuLost only under ?test=1;
 *             // never route through window.__game, absent in normal play); it sets state().gpu, stops the loop,
 *             // suspends audio, blocks input, then:
 *             //   showLossMessage({ ...copy.gfxLost, repeat,
 *             //     onReload: () => reloadAndResume({ screen: game.screen, level: game.level }) });
 *             // at the start of every frame:  wd.tick(now)
 *             // in the fatal-error path:      if (wd.sure(err)) return;  // the message is shown
 *             // Chromium/Firefox:             wd.watchCanvas(mainCanvas)
 *           Without a bundler, `<script type="module" src="gpu_watchdog.js">` also sets
 *           globalThis.GpuWatchdog with the same functions.
 * Inputs:   options objects (below). Copy for the message comes from the game's strings
 *           (design/ui-spec.md §15 → design/script/); the user owns the wording.
 * Outputs:  calls onLoss once per page life; DOM overlay; sessionStorage keys
 *           "<key>" (resume note) and "<key>.last" (time and count of the last loss).
 * Deps:     none. Browsers with ES modules. Works without sessionStorage (no resume).
 * Exit:     n/a (library). Never throws from tick(); errors are swallowed and counted.
 * Tests:    kill only the test browser's GPU process in Playwright WebKit mid-level and on the
 *           loading screen; assert the message appears within ~2 s (≈ 1 s when the canvas turns
 *           transparent), audio stays suspended, taps do not reach the game, and Reload returns
 *           to the same level
 *           (references/webkit-gpu-loss.md).
 */

const LOSS_ERROR = /unable to get image data from canvas|object is in an invalid state|invalidstateerror/i;

function hasContextLostEvent(win) {
  try {
    return Boolean(win && win.HTMLCanvasElement && "oncontextlost" in win.HTMLCanvasElement.prototype);
  } catch (e) {
    return false;
  }
}

function safeStorage(storage) {
  try {
    const s = storage !== undefined ? storage : globalThis.sessionStorage;
    if (!s) return null;
    const k = "__gw_probe__";
    s.setItem(k, "1");
    s.removeItem(k);
    return s;
  } catch (e) {
    return null;
  }
}

/**
 * createGpuWatchdog(options)
 *   intervalMs  read period, default 1000
 *   size        sentinel size in px, default 64
 *   force       run the sentinel even where `contextlost` exists (tests), default false
 *   onLoss(info)  called once: { reason: "alpha"|"refused"|"error"|"contextlost", alpha, error, repeat }
 *   doc         document (default globalThis.document), win (default globalThis)
 *   key         sessionStorage key base, default "game.resume"
 * Returns { active, tick(now), check(), sure(err), lost(), watchCanvas(canvas), stats(), dispose() }
 */
export function createGpuWatchdog(options = {}) {
  const win = options.win || globalThis;
  const doc = options.doc || globalThis.document;
  const intervalMs = options.intervalMs || 1000;
  const size = options.size || 64;
  const key = options.key || "game.resume";
  const onLoss = typeof options.onLoss === "function" ? options.onLoss : () => {};
  const active = Boolean(options.force) || !hasContextLostEvent(win);
  const st = { reads: 0, refused: 0, consecutiveRefused: 0, lastRead: -Infinity, maxReadMs: 0 };
  let ctx = null;
  let isLost = false;
  let checkNextFrame = false;
  const now = () => (win.performance && win.performance.now ? win.performance.now() : Date.now());

  if (active && doc && doc.createElement) {
    try {
      const c = doc.createElement("canvas");
      c.width = size;
      c.height = size;
      ctx = c.getContext("2d");
      if (ctx) {
        ctx.fillStyle = "#ffffff";
        ctx.fillRect(0, 0, size, size);
      }
    } catch (e) {
      ctx = null;
    }
  }

  const onVisibility = () => {
    if (doc && doc.visibilityState === "visible") checkNextFrame = true;
  };
  if (active && doc && doc.addEventListener) doc.addEventListener("visibilitychange", onVisibility);

  function noteLoss() {
    const s = safeStorage(options.storage);
    let repeat = 0;
    if (s) {
      try {
        const prev = JSON.parse(s.getItem(key + ".last") || "null");
        const t = Date.now();
        repeat = prev && t - prev.t < (options.repeatWindowMs || 30000) ? (prev.count || 0) + 1 : 0;
        s.setItem(key + ".last", JSON.stringify({ t, count: repeat }));
      } catch (e) {
        repeat = 0;
      }
    }
    return repeat;
  }

  function declareLost(reason, extra) {
    if (isLost) return;
    isLost = true;
    const info = Object.assign({ reason, repeat: noteLoss() }, extra || {});
    try {
      onLoss(info);
    } catch (e) {
      /* the game's handler failed; nothing else we can do here */
    }
  }

  /** Read one pixel now. Returns "ok" | "lost" | "refused" | "off". */
  function check() {
    if (isLost) return "lost";
    if (!ctx) return "off";
    const t0 = now();
    st.reads++;
    try {
      const a = ctx.getImageData(0, 0, 1, 1).data[3];
      st.consecutiveRefused = 0;
      st.maxReadMs = Math.max(st.maxReadMs, now() - t0);
      if (a !== 255) {
        declareLost("alpha", { alpha: a });
        return "lost";
      }
      return "ok";
    } catch (err) {
      st.refused++;
      st.consecutiveRefused++;
      if (st.consecutiveRefused >= 2) {
        declareLost("refused", { error: String((err && err.message) || err) });
        return "lost";
      }
      return "refused";
    }
  }

  /** Call at the start of every frame. Reads at most once per interval, and on the first frame after the tab becomes visible. */
  function tick(t) {
    if (!active || isLost || !ctx) return;
    const tt = typeof t === "number" ? t : now();
    if (checkNextFrame || tt - st.lastRead >= intervalMs) {
      checkNextFrame = false;
      st.lastRead = tt;
      check();
    }
  }

  /**
   * For the fatal-error path: decide whether an error is really a graphics loss, so the player gets
   * the graphics-loss message instead of the generic error screen. Returns true when it is (and the
   * loss has been declared).
   */
  function sure(err) {
    if (isLost) return true;
    const msg = String((err && err.message) || err || "");
    if (!ctx) {
      if (active && LOSS_ERROR.test(msg)) {
        declareLost("error", { error: msg });
        return true;
      }
      return false;
    }
    const r = check();
    if (r === "lost") return true;
    if (r === "refused") {
      // A refused read right after a fatal error: treat as loss.
      declareLost("refused", { error: msg });
      return true;
    }
    if (LOSS_ERROR.test(msg)) {
      // Sentinel still reads fine: the error is local to one canvas. Not a whole-context loss.
      return false;
    }
    return false;
  }

  const watched = [];
  /** Chromium/Firefox: listen for contextlost on the game's own canvases. */
  function watchCanvas(canvas) {
    if (!canvas || !canvas.addEventListener) return;
    const h = (ev) => {
      if (ev && ev.preventDefault) ev.preventDefault();
      declareLost("contextlost");
    };
    canvas.addEventListener("contextlost", h);
    watched.push([canvas, h]);
  }

  function dispose() {
    if (doc && doc.removeEventListener) doc.removeEventListener("visibilitychange", onVisibility);
    for (const [c, h] of watched) c.removeEventListener("contextlost", h);
    watched.length = 0;
    ctx = null;
  }

  return {
    active: Boolean(active && ctx),
    tick,
    check,
    sure,
    lost: () => isLost,
    watchCanvas,
    stats: () => Object.assign({}, st),
    dispose,
  };
}

/** Store where the player was: { screen, level } plus time. Returns false if storage is unavailable. */
export function saveResumePoint(point, options = {}) {
  const s = safeStorage(options.storage);
  if (!s) return false;
  try {
    s.setItem(options.key || "game.resume", JSON.stringify(Object.assign({}, point, { t: Date.now() })));
    return true;
  } catch (e) {
    return false;
  }
}

/**
 * At boot: return the resume note once (and delete it) if it is younger than maxAgeMs
 * (default 20 s), else null. The game then routes to point.screen / point.level, but only while
 * it is still on the title (the player may have moved on).
 */
export function takeResumePoint(options = {}) {
  const s = safeStorage(options.storage);
  if (!s) return null;
  const k = options.key || "game.resume";
  try {
    const raw = s.getItem(k);
    s.removeItem(k);
    if (!raw) return null;
    const p = JSON.parse(raw);
    const nowMs = options.now ? options.now() : Date.now();
    if (!p || typeof p.t !== "number" || nowMs - p.t > (options.maxAgeMs || 20000) || nowMs < p.t) return null;
    delete p.t;
    return p;
  } catch (e) {
    return null;
  }
}

/** Save the resume note and reload the page. */
export function reloadAndResume(point, options = {}) {
  saveResumePoint(point, options);
  const loc = (options.win || globalThis).location;
  if (loc && loc.reload) loc.reload();
}

/**
 * Show the blocking help message. copy = { title, cause, tips: [..], consequence, button,
 * repeatNote, repeat, onReload, doc, parent, keyGuardMs }. Returns { el, remove }.
 * The overlay swallows pointer, touch and key events so nothing reaches the game beneath.
 * The Reload button takes focus (keyboard users can act at once), but Space and Enter are
 * ignored for keyGuardMs (default 1000) after the message appears: a player pressing them
 * out of game habit must not reload before reading the message.
 */
export function showLossMessage(copy = {}) {
  const doc = copy.doc || globalThis.document;
  const parent = copy.parent || (doc && doc.body);
  if (!doc || !parent) return { el: null, remove() {} };
  const el = doc.createElement("div");
  el.setAttribute("role", "alertdialog");
  el.setAttribute("aria-modal", "true");
  el.setAttribute("data-gfx-lost", "1");
  Object.assign(el.style, {
    position: "fixed", left: "0", top: "0", right: "0", bottom: "0", zIndex: "2147483647",
    display: "flex", alignItems: "center", justifyContent: "center", padding: "16px",
    background: "rgba(0,0,0,0.85)", color: "#fff", font: "16px/1.4 system-ui, sans-serif",
    touchAction: "none",
  });
  const box = doc.createElement("div");
  Object.assign(box.style, { maxWidth: "28em", width: "100%", background: "#1d1f24", padding: "20px", borderRadius: "12px" });
  const add = (tag, text, style) => {
    if (!text) return null;
    const n = doc.createElement(tag);
    n.textContent = text;
    if (style) Object.assign(n.style, style);
    box.appendChild(n);
    return n;
  };
  const titleEl = add("h2", copy.title || "Graphics stopped working", { margin: "0 0 8px", fontSize: "1.3em" });
  if (titleEl && titleEl.setAttribute) {
    titleEl.setAttribute("id", "gfx-lost-title");
    el.setAttribute("aria-labelledby", "gfx-lost-title");
  }
  add("p", copy.cause || "The game may be using too much memory on this device.", { margin: "0 0 8px" });
  const tips = copy.tips && copy.tips.length ? copy.tips : ["Close other browser tabs.", "Close memory-heavy apps.", "On a phone, try a laptop or computer."];
  const ul = doc.createElement("ul");
  Object.assign(ul.style, { margin: "0 0 8px", paddingLeft: "1.2em" });
  for (const t of tips) {
    const li = doc.createElement("li");
    li.textContent = t;
    ul.appendChild(li);
  }
  box.appendChild(ul);
  if (copy.repeat > 0 && copy.repeatNote) add("p", copy.repeatNote, { margin: "0 0 8px", opacity: "0.85" });
  add("p", copy.consequence || "The level will start again from the beginning.", { margin: "0 0 16px", opacity: "0.85" });
  const btn = doc.createElement("button");
  btn.textContent = copy.button || "Reload";
  btn.setAttribute("type", "button");
  Object.assign(btn.style, { minWidth: "44px", minHeight: "44px", padding: "10px 24px", fontSize: "1em", borderRadius: "8px", border: "0", cursor: "pointer" });
  let clicked = false;
  const guardMs = typeof copy.keyGuardMs === "number" ? copy.keyGuardMs : 1000;
  const shownAt = Date.now();
  const guarded = () => Date.now() - shownAt < guardMs;
  btn.addEventListener("click", (ev) => {
    if (ev && ev.stopPropagation) ev.stopPropagation();
    if (ev && ev.detail === 0 && guarded()) return;   // a keyboard "click" (Space/Enter) inside the guard
    if (clicked) return;
    clicked = true;
    if (typeof copy.onReload === "function") copy.onReload();
    else {
      const loc = globalThis.location;
      if (loc && loc.reload) loc.reload();
    }
  });
  box.appendChild(btn);
  el.appendChild(box);
  const swallow = (ev) => {
    if ((ev.type === "keydown" || ev.type === "keyup") && (ev.key === " " || ev.key === "Enter" || ev.key === "Spacebar") && guarded()) {
      if (ev.preventDefault) ev.preventDefault();
      if (ev.stopPropagation) ev.stopPropagation();
      return;
    }
    if (ev.target === btn) return;
    if (ev.stopPropagation) ev.stopPropagation();
    if (ev.type !== "keydown" && ev.preventDefault && ev.cancelable !== false) ev.preventDefault();
  };
  for (const type of ["pointerdown", "pointerup", "touchstart", "touchend", "mousedown", "click", "wheel", "keydown", "keyup"]) {
    el.addEventListener(type, swallow, { capture: true });
  }
  parent.appendChild(el);
  if (btn.focus) {
    try { btn.focus(); } catch (e) { /* ignore */ }
  }
  return {
    el,
    remove() {
      if (el.parentNode) el.parentNode.removeChild(el);
    },
  };
}

if (typeof globalThis !== "undefined") {
  globalThis.GpuWatchdog = { createGpuWatchdog, saveResumePoint, takeResumePoint, reloadAndResume, showLossMessage };
}
