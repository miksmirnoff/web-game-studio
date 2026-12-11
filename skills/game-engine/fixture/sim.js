/* sim.js - fixture micro-level: a pure, seeded, fixed-step tower-defense simulation.
 * No DOM, no wall clock, no Math.random: the same seed and the same commands give the same result
 * in any browser and in Node. Loaded as a classic script (sets globalThis.FixtureSim) or via
 * require()/import (module.exports). API:
 *   createSim({level, seed, bot}) -> { step(), command(cmd), drainEvents(), state(), run(maxMs) }
 *   run({level, seed, bot}) -> { won, livesLeft, timeMs }      bot: "greedy" | "lazy" | function | null
 */
(function (root) {
  "use strict";
  var STEP = 1 / 30;                                   // fixed step in seconds (1/30 s)
  var TOWER = { cost: 30, range: 48, damage: 9, cooldown: 0.6 };
  var REWARD = 5;
  var LEVELS = {                                       // data, not code: a real game keeps this in data files
    1: { path: [[0, 90], [100, 90], [100, 40], [220, 40], [220, 140], [320, 140]],
         pads: [[70, 62], [128, 64], [190, 64], [192, 112], [250, 112], [130, 16]],
         lives: 10, oil: 35, waveEvery: 30,           // a new wave every 30 s
         waves: [{ n: 6, hp: 22, speed: 26, gap: 1.2 }, { n: 8, hp: 36, speed: 28, gap: 1.0 },
                 { n: 10, hp: 54, speed: 30, gap: 0.8 }] }
  };

  function dist(ax, ay, bx, by) { var dx = bx - ax, dy = by - ay; return Math.sqrt(dx * dx + dy * dy); }  // sqrt is exact in every engine; hypot/sin are not
  function rng(seed) {                                 // mulberry32: tiny seeded PRNG
    var a = seed >>> 0;
    return function () {
      a = (a + 0x6d2b79f5) >>> 0;
      var t = Math.imul(a ^ (a >>> 15), a | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  var BOTS = {
    greedy: function (s) {                             // builds on the first free pad whenever it can pay
      if (s.oil < TOWER.cost) return null;
      for (var i = 0; i < s.pads.length; i++) if (!s.pads[i].tower) return { type: "build", pad: i };
      return null;
    },
    lazy: function (s) {                               // one tower at the start, nothing after
      return s.towers.length === 0 && s.oil >= TOWER.cost ? { type: "build", pad: 1 } : null;
    }
  };

  function createSim(opts) {
    var lv = LEVELS[(opts && opts.level) || 1];
    if (!lv) throw new Error("unknown level " + opts.level);
    var rand = rng((opts && opts.seed) || 1);
    var bot = typeof opts.bot === "function" ? opts.bot : (opts.bot ? BOTS[opts.bot] : null);
    if (opts.bot && !bot) throw new Error("unknown bot " + opts.bot);
    var seg = [], total = 0;
    for (var i = 1; i < lv.path.length; i++) {
      var a = lv.path[i - 1], b = lv.path[i], len = dist(a[0], a[1], b[0], b[1]);
      seg.push({ a: a, b: b, len: len, at: total }); total += len;
    }
    var s = { tick: 0, lives: lv.lives, oil: lv.oil, wave: 0, nextWaveIn: 3, toSpawn: 0, spawnIn: 0,
              enemies: [], towers: [], pads: lv.pads.map(function (p) { return { x: p[0], y: p[1], tower: null }; }),
              over: false, won: false, nextId: 1 };
    var events = [];
    function emit(type, data) { var e = data || {}; e.type = type; e.t = s.tick; events.push(e); }
    function posAt(d) {
      for (var k = 0; k < seg.length; k++) {
        var g = seg[k];
        if (d <= g.at + g.len) { var f = (d - g.at) / g.len; return [g.a[0] + (g.b[0] - g.a[0]) * f, g.a[1] + (g.b[1] - g.a[1]) * f]; }
      }
      return lv.path[lv.path.length - 1].slice();
    }
    function command(c) {
      if (s.over || !c || c.type !== "build") return false;
      var pad = s.pads[c.pad];
      if (!pad || pad.tower || s.oil < TOWER.cost) return false;
      s.oil -= TOWER.cost;
      pad.tower = { pad: c.pad, x: pad.x, y: pad.y, cd: 0 };
      s.towers.push(pad.tower); emit("build", { pad: c.pad });
      return true;
    }
    function step() {
      if (s.over) return;
      if (bot) command(bot(s));
      s.tick++;
      if (s.wave < lv.waves.length) {                  // wave clock
        s.nextWaveIn -= STEP;
        if (s.nextWaveIn <= 0) { s.toSpawn = lv.waves[s.wave].n; s.spawnIn = 0; s.wave++; s.nextWaveIn += lv.waveEvery; emit("wave", { wave: s.wave }); }
      }
      if (s.toSpawn > 0 && (s.spawnIn -= STEP) <= 0) {
        var w = lv.waves[s.wave - 1];
        var hp = Math.round(w.hp * (0.85 + rand() * 0.3));
        s.enemies.push({ id: s.nextId++, d: 0, hp: hp, max: hp, speed: w.speed * (0.9 + rand() * 0.2), x: lv.path[0][0], y: lv.path[0][1], px: lv.path[0][0], py: lv.path[0][1] });
        s.toSpawn--; s.spawnIn = w.gap;
      }
      for (var e = s.enemies.length - 1; e >= 0; e--) {
        var en = s.enemies[e];
        en.px = en.x; en.py = en.y; en.d += en.speed * STEP;   // previous position kept for interpolation
        if (en.d >= total) { s.enemies.splice(e, 1); s.lives--; emit("leak", { id: en.id }); continue; }
        var p = posAt(en.d); en.x = p[0]; en.y = p[1];
      }
      s.towers.forEach(function (t) {
        t.cd -= STEP; if (t.cd > 0) return;
        var best = null;
        s.enemies.forEach(function (en) {
          if (dist(en.x, en.y, t.x, t.y) <= TOWER.range && (!best || en.d > best.d)) best = en;
        });
        if (!best) return;
        t.cd = TOWER.cooldown; best.hp -= TOWER.damage; emit("shot", { pad: t.pad, id: best.id });
        if (best.hp <= 0) { s.enemies.splice(s.enemies.indexOf(best), 1); s.oil += REWARD; emit("kill", { id: best.id }); }
      });
      if (s.lives <= 0) { s.over = true; s.won = false; emit("lose"); }
      else if (s.wave === lv.waves.length && s.toSpawn === 0 && s.enemies.length === 0) { s.over = true; s.won = true; emit("win"); }
    }
    function state() { return JSON.parse(JSON.stringify(s)); }   // a copy: the view can never change the outcome
    function run(maxMs) {
      var limit = Math.round((maxMs || 600000) / 1000 / STEP);
      while (!s.over && s.tick < limit) step();
      return { won: s.won, livesLeft: Math.max(0, s.lives), livesMax: lv.lives, timeMs: Math.round(s.tick * STEP * 1000) };
    }
    return { step: step, command: command, state: state, run: run,
             drainEvents: function () { var out = events; events = []; return out; },
             timeMs: function () { return Math.round(s.tick * STEP * 1000); } };
  }

  var api = { createSim: createSim, run: function (o) { return createSim(o).run(); },
              STEP: STEP, TOWER: TOWER, LEVELS: LEVELS, levels: [1], personas: Object.keys(BOTS) };
  root.FixtureSim = api;
  if (typeof module === "object" && module.exports) {      // explicit names: ESM `import { createSim }` works too
    module.exports = api; module.exports.createSim = createSim; module.exports.run = api.run;
    module.exports.levels = api.levels; module.exports.personas = api.personas;
  }
})(typeof globalThis !== "undefined" ? globalThis : this);
