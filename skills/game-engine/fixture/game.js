/* game.js - fixture view and shell: screens, loading with real progress, asset registry with code
 * fallback, fixed-step loop, input, synth audio muted under automation, graphics-loss recovery (own
 * handler; game-performance's gpu_watchdog.js when ?watchdog=<path> is given) and the debug contract
 * window.__game, installed only when the URL has ?test=1 (one build for test and release). ?bot=<id|auto>
 * and ?watchdog= work with or without it. It only reads FixtureSim state; it never changes an outcome.
 */
(function () {
  "use strict";
  var W = 320, H = 180, VERSION = "fixture-0.1.0";
  var KEYS = { settings: "fixture.settings.v1", save: "fixture.save.v1", resume: "fixture.resume" };  // never rename
  var STRINGS = {                                                              // a real game reads design/script/
    "d.01": "The fog is back, {keeper}. Light a lamp on a pad before the first wave reaches the pier.",
    "d.02": "Every creature your lamps dispel leaves a little oil behind. Spend it on more lamps."
  };
  var cv = document.getElementById("game"), ctx = cv.getContext("2d"), html = document.documentElement;
  var S = window.FixtureSim, sim = null, prev = null, cur = null, seed = 1, level = 1, screen = "loading";
  var line = null, textFit = [], gfx = { lost: false, count: 0 }, wd = null, acc = 0, last = 0, paused = false;
  var params = new URLSearchParams(location.search), TEST = params.get("test") === "1";
  function botId(b) { return b === "auto" ? S.personas[0] : (b || null); }   // "auto" = the first persona
  var bot = botId(params.get("bot")), autoBot = !!bot, uiLog = [], spans = [];

  function load(key, def) { try { return JSON.parse(localStorage.getItem(key)) || def; } catch (e) { return def; } }
  function save(key, v) { try { localStorage.setItem(key, JSON.stringify(v)); return true; } catch (e) { return false; } }
  var settings = load(KEYS.settings, { music: 1, sfx: 1, reducedMotion: 0 });
  var progress = load(KEYS.save, { wins: 0 });
  var persistent = save(KEYS.settings, settings);            // false in private modes: play session-only

  // Asset registry: stable ids; a file when `src` is set and loads in time, otherwise code-drawn art.
  var REG = [
    { id: "tower.lamp", size: 16, src: null, draw: function (g) { g.fillStyle = "#3b3226"; g.fillRect(6, 6, 4, 10); g.fillStyle = "#ffc857"; g.beginPath(); g.arc(8, 5, 4, 0, 7); g.fill(); } },
    { id: "enemy.wisp", size: 12, src: null, draw: function (g) { g.fillStyle = "#c9d6df"; g.beginPath(); g.arc(6, 6, 5, 0, 7); g.fill(); g.fillStyle = "#24313d"; g.fillRect(4, 4, 1, 2); g.fillRect(7, 4, 1, 2); } },
    { id: "pad.stone", size: 16, src: null, draw: function (g) { g.strokeStyle = "#8a8f98"; g.lineWidth = 2; g.strokeRect(2, 2, 12, 12); } }
  ];
  var baked = {}, bakedMB = 0, loadStep = "";
  function bake(entry) {                                     // returns a Promise; never rejects
    return new Promise(function (done) {
      function fallback() {
        var c = document.createElement("canvas"); c.width = c.height = entry.size;
        entry.draw(c.getContext("2d")); baked[entry.id] = c; bakedMB += c.width * c.height * 4 / 1e6; done();
      }
      if (!entry.src) return fallback();
      var img = new Image(), timer = setTimeout(fallback, 4000);
      img.onload = function () { clearTimeout(timer); baked[entry.id] = img; done(); };
      img.onerror = function () { clearTimeout(timer); fallback(); };
      img.src = entry.src;
    });
  }
  function bakeAll(onProgress) {                            // one asset per frame: real work, real percent
    var i = 0;
    return new Promise(function (done) {
      (function next() {
        if (i >= REG.length) return done();
        loadStep = "bake:" + REG[i].id; bake(REG[i]).then(function () { i++; onProgress(i / REG.length); requestAnimationFrame(next); });
      })();
    });
  }

  // Audio: synth beeps; master gain 0 under automation (navigator.webdriver) or when muted.
  var audio = { ctx: null, gain: null, played: 0, dropped: 0 };
  function audioMuted() { return navigator.webdriver === true || !settings.sfx; }
  function unlock() {
    if (!audio.ctx && (window.AudioContext || window.webkitAudioContext)) {
      audio.ctx = new (window.AudioContext || window.webkitAudioContext)();
      audio.gain = audio.ctx.createGain(); audio.gain.connect(audio.ctx.destination);
    }
    if (audio.ctx) { audio.gain.gain.value = audioMuted() ? 0 : 0.2; if (audio.ctx.state !== "running") audio.ctx.resume(); }
  }
  function beep(freq) {
    if (!audio.ctx || audio.ctx.state !== "running") { audio.dropped++; return; }
    var o = audio.ctx.createOscillator(), t = audio.ctx.currentTime;
    o.frequency.value = freq; o.connect(audio.gain); o.start(t); o.stop(t + 0.08); audio.played++;
  }
  ["pointerdown", "pointerup", "keydown"].forEach(function (ev) { window.addEventListener(ev, unlock, { passive: true }); });

  // Layout: logical 320x180, letterboxed, sharp on high-DPR screens.
  var view = { scale: 1, ox: 0, oy: 0 };
  function resize() {
    var dpr = window.devicePixelRatio || 1, cw = innerWidth, ch = innerHeight;
    view.scale = Math.min(cw / W, ch / H); view.ox = (cw - W * view.scale) / 2; view.oy = (ch - H * view.scale) / 2;
    cv.width = Math.round(cw * dpr); cv.height = Math.round(ch * dpr); cv.style.width = cw + "px"; cv.style.height = ch + "px";
    ctx.setTransform(dpr * view.scale, 0, 0, dpr * view.scale, dpr * view.ox, dpr * view.oy);
  }
  addEventListener("resize", resize);

  function startLevel() {
    sim = S.createSim({ level: level, seed: seed, bot: bot });
    prev = cur = sim.state(); acc = 0; setScreen("level");
  }
  function setScreen(id) { screen = id; html.dataset.screen = id; line = null; textFit = []; }

  function wrap(text, maxW) {
    var words = text.split(" "), out = [], ln = "";
    words.forEach(function (w) { var t = ln ? ln + " " + w : w; if (ctx.measureText(t).width > maxW && ln) { out.push(ln); ln = w; } else ln = t; });
    if (ln) out.push(ln); return out;
  }
  function showLine(screenId, id, placeholders) {           // state().screen stays the id goto() was given
    var raw = STRINGS[id]; if (raw === undefined) throw new Error("unknown line " + id);
    var text = raw.replace(/\{(\w+)\}/g, function (m, k) { return placeholders && placeholders[k] !== undefined ? placeholders[k] : m; });
    setScreen(screenId); line = { id: id, text: text };
  }

  function ui(id, role, rank, text, x, y, w, h, slab) { uiLog.push({ id: id, role: role, rank: rank, text: text, x: x, y: y, w: w, h: h, slab: !!slab }); }
  function draw(alpha) {
    uiLog = []; ctx.fillStyle = "#101820"; ctx.fillRect(0, 0, W, H);
    ctx.font = "10px sans-serif"; ctx.textAlign = "center"; ctx.fillStyle = "#e8e1d0";
    if (screen === "loading") { ctx.fillText("Loading " + Math.round(loadPct * 100) + "%", W / 2, H / 2); ctx.fillRect(110, 100, 100 * loadPct, 3); return; }
    if (screen === "title") {
      ctx.font = "16px sans-serif"; ctx.fillText("Fixture Watch", W / 2, 80); ui("title.name", "heading", null, "Fixture Watch", 100, 66, 120, 18);
      ctx.fillStyle = "#ffc857"; ctx.fillRect(110, 98, 100, 22); ctx.fillStyle = "#101820"; ctx.font = "9px sans-serif"; ctx.fillText("Tap to start", W / 2, 112);
      ui("title.play", "button", "primary", "Tap to start", 110, 98, 100, 22, true); return;
    }
    if (screen === "gfx-lost") { ctx.fillText("Graphics were reset by the browser.", W / 2, 80); ctx.fillText("Tap to restart this level", W / 2, 100); return; }
    if (line) {
      ctx.fillStyle = "#1d2a36"; ctx.fillRect(10, 120, 300, 50); ctx.fillStyle = "#e8e1d0"; ctx.textAlign = "left"; ctx.font = "9px sans-serif";
      var lines = wrap(line.text, 284); lines.slice(0, 2).forEach(function (l, i) { ctx.fillText(l, 18, 140 + i * 13); });
      textFit = [{ container: "cutscene", lines: lines.length, overflow: lines.length > 2 }]; return;
    }
    if (!cur) return;
    var lv = S.LEVELS[level];
    ctx.strokeStyle = "#2f4558"; ctx.lineWidth = 10; ctx.beginPath();
    lv.path.forEach(function (p, i) { i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]); }); ctx.stroke();
    cur.pads.forEach(function (p) { ctx.drawImage(baked[p.tower ? "tower.lamp" : "pad.stone"], p.x - 8, p.y - 8); });
    var wob = settings.reducedMotion ? 0 : Math.sin(cur.tick / 6) * 0.6;
    cur.enemies.forEach(function (e) {                        // fractional positions, interpolated between steps
      var p = prev.enemies.find(function (q) { return q.id === e.id; }) || e;
      ctx.drawImage(baked["enemy.wisp"], p.x + (e.x - p.x) * alpha - 6, p.y + (e.y - p.y) * alpha - 6 + wob);
    });
    ctx.textAlign = "left"; var hx = 6;                       // HUD in the bottom strip: clear of every pad and the path
    [["hud.lives", "Lives " + cur.lives], ["hud.oil", "Oil " + cur.oil], ["hud.wave", "Wave " + cur.wave + "/3"]].forEach(function (h) {
      var w = ctx.measureText(h[1]).width; ctx.fillText(h[1], hx, 175); ui(h[0], "status", null, h[1], hx, 166, w, 11); hx += w + 14;
    });
    if (screen === "result") { ctx.textAlign = "center"; ctx.font = "14px sans-serif"; ctx.fillText(cur.won ? "Dawn! The harbor is safe." : "The fog took the harbor.", W / 2, H / 2); }
  }

  function advance(steps) {                                  // fixed steps only; the view never edits sim state
    for (var i = 0; i < steps && screen === "level"; i++) {
      sim.step(); sim.drainEvents().forEach(function (e) { if (e.type === "kill") beep(660); if (e.type === "build") beep(440); });
      prev = cur; cur = sim.state();
      if (cur.over) { setScreen("result"); if (cur.won) { progress.wins++; save(KEYS.save, progress); } }
    }
  }
  function frame(now) {
    var dt = Math.min(250, now - (last || now)); last = now;  // clamp: a hidden tab never fast-forwards
    if (wd) wd.dog.tick(now);
    if (!paused && screen === "level") { acc += dt; var n = Math.floor(acc / (S.STEP * 1000)); acc -= n * S.STEP * 1000; advance(n); }
    var t0 = performance.now(); draw(screen === "level" ? acc / (S.STEP * 1000) : 1);
    spans.push([t0, performance.now() - t0, "draw"]); if (spans.length > 600) spans.shift();   // __game.trace
    requestAnimationFrame(frame);
  }

  cv.addEventListener("pointerup", function (ev) {
    var x = (ev.clientX - view.ox) / view.scale, y = (ev.clientY - view.oy) / view.scale;
    if (screen === "title" || screen === "result") return startLevel();
    if (screen === "gfx-lost" && !wd) { gfx.lost = false; delete html.dataset.gfxLost; bakedMB = 0; Promise.all(REG.map(bake)).then(startLevel); return; }
    if (screen === "level") cur.pads.forEach(function (p, i) { if (Math.abs(p.x - x) < 10 && Math.abs(p.y - y) < 10) sim.command({ type: "build", pad: i }); });
  });

  function loseGraphics(reason, repeat) {                    // one handler for the watchdog, contextlost and tests
    if (gfx.lost) return; gfx.lost = true; gfx.count++; gfx.reason = String(reason); html.dataset.gfxLost = "1"; setScreen("gfx-lost");
    if (audio.ctx) audio.ctx.suspend();                      // nothing runs or sounds under the message
    if (wd) wd.W.showLossMessage({ repeat: repeat || 0, repeatNote: "This happened again: a laptop or computer may work better.",
      onReload: function () { wd.W.reloadAndResume({ screen: "level", level: level }, { key: KEYS.resume }); } });
  }
  cv.addEventListener("contextlost", function (e) { e.preventDefault(); loseGraphics("contextlost"); });
  var wdSrc = params.get("watchdog") || "";                  // e.g. ?watchdog=src/vendor/gpu_watchdog.js (relative to the page)
  if (/^[\w./-]*gpu_watchdog\.js$/.test(wdSrc)) import(new URL(wdSrc, location.href).href).then(function (W) {
    wd = { W: W, dog: W.createGpuWatchdog({ key: KEYS.resume, onLoss: function (i) { loseGraphics(i.reason, i.repeat); } }) };
    wd.dog.watchCanvas(cv);
    var r = W.takeResumePoint({ key: KEYS.resume }); if (r && r.level) { level = r.level; ready.then(startLevel); }
  });

  var SCREENS = ["title", "level", "result", "dialogue"];
  function toCss(u) {                                       // state().ui boxes in CSS px, like DOM boxes
    var s = view.scale, r = function (v) { return Math.round(v * 10) / 10; };
    return { id: u.id, role: u.role, rank: u.rank, text: u.text, x: r(view.ox + u.x * s), y: r(view.oy + u.y * s), w: r(u.w * s), h: r(u.h * s), slab: u.slab, fontPx: r((u.role === "button" ? 9 : u.role === "heading" ? 16 : 10) * s) };
  }
  var api = {
    ready: false, version: VERSION,
    seed: function (n) { seed = n >>> 0 || 1; if (screen === "level" || screen === "result") startLevel(); return seed; },
    goto: function (id, p) {
      p = p || {};
      if (p.line || id === "dialogue") showLine(id, p.line || "d.01", p.placeholders);   // text hook: any id + {line}
      else if (SCREENS.indexOf(id) < 0) throw new Error("unknown screen " + id);
      else if (id === "level") { if (p.level) level = p.level; if (p.seed) seed = p.seed; bot = botId(p.bot); startLevel();
        while (p.wave && cur.wave < p.wave && !cur.over) advance(1); }      // start at wave N (sim steps, no waiting)
      else setScreen(id);
      return new Promise(function (r) { requestAnimationFrame(function () { draw(1); requestAnimationFrame(function () { r(api.state()); }); }); });
    },
    state: function () {                                   // a JSON copy: changing it changes nothing (contract)
      return JSON.parse(JSON.stringify({ screen: screen, seed: seed, level: level, version: VERSION, sim: cur, bot: bot, line: line, textFit: textFit, ui: uiLog.map(toCss),
               gpu: gfx, settings: settings, persistent: persistent,
               perf: { enemies: cur ? cur.enemies.length : 0, tier: settings.quality || "high", bakedMB: Math.round(bakedMB * 1000) / 1000,
                       loading: screen === "loading" ? { pct: Math.round(loadPct * 100), step: loadStep } : null },
               audio: { state: audio.ctx ? audio.ctx.state : "none", muted: audioMuted(), source: "synth", played: audio.played, dropped: audio.dropped } }));
    },
    settings: {
      set: function (k, v) {                               // music, sfx, reducedMotion, quality
        settings[k] = v; save(KEYS.settings, settings); html.dataset.reducedMotion = settings.reducedMotion ? "1" : "0";
        if (audio.ctx) audio.gain.gain.value = audioMuted() ? 0 : 0.2; return settings;
      },
      get: function (k) { return settings[k]; }
    },
    step: function (ms) { paused = true; if (screen === "level") advance(Math.round(ms / (S.STEP * 1000))); draw(1); return api.state(); },
    resume: function () { paused = false; last = 0; },
    gpuLost: function (reason) { loseGraphics(reason || "test"); },      // optional GPU hook (game-performance)
    trace: { spans: function () { return spans.slice(); }, clear: function () { spans = []; } }
  };
  if (TEST) window.__game = api;                             // debug API only with ?test=1 (debug contract §3)

  var loadPct = 0;
  resize(); requestAnimationFrame(frame);
  var ready = bakeAll(function (p) { loadPct = p; }).then(function () {
    setScreen("title"); api.ready = true; html.dataset.gameVersion = VERSION; html.dataset.gameReady = "1";   // in every build
    if (autoBot) startLevel();
  });
})();
