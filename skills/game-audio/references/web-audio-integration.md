# Integration: the game's audio module

Open this before the one integration change (step 10). The build skill (`game-build`) owns the code change, the asset registry and the manifest; this file is the contract the audio module must meet and a reference implementation for engines without their own audio layer. Engines with an audio system (Phaser, Howler.js, Godot web export, Unity web) still need every behavior in §1–§6 — check each one against the engine's documentation rather than assuming it.

## 1. Unlock on the first gesture — including finger-up

Browsers start an `AudioContext` suspended until a user gesture. Safari and iOS grant audio only inside specific gesture events, and on touch screens with the finger going **up**: unlocking only on `pointerdown` lost the first sound in WebKit and could leave an iPhone silent in the source project.

- Register passive listeners for `pointerdown`, `pointerup`, `touchend`, `keydown` (and `click`) on `window`; call `ctx.resume()` from any state other than `running` — including iOS's `interrupted` (after a call or Siri).
- Let the game request music before any gesture; queue up to 3 sounds while resuming and play them in `resume().then()`.
- Re-check on `visibilitychange`: suspend the context when the page is hidden (saves battery, stops music in background tabs), resume on visible after a gesture.

## 2. The iPhone silent switch (as of Dec 2026 — verify live)

General practice, researched for this plugin (not from the source project). By default iOS treats a page's Web Audio as ambient, so it is muted while the ring/silent switch is on — many players think the game is broken. Safari exposes the Audio Session API: `navigator.audioSession.type = "playback"` makes the page's audio play with the switch on. It is Safari-only (a W3C working draft), applies to the whole page, and reports differ on the first version that honors it (iOS 16.4–17); background behavior has had regressions. Decide with the user (decision checkpoint): respect the switch (quiet by default) or play through it (recommended for games whose sound matters, with a visible mute button). Test on a real iPhone — the simulator and desktop Safari do not model the switch.

```js
if (navigator.audioSession) navigator.audioSession.type = 'playback'; // only if the user chose it
```

## 3. Mute under automation

Headless and automated browsers still route sound to the machine's speakers: in the source project test browsers played the game during the user's video call, and killing them by hand later looked like engine crashes. In the audio module, when `navigator.webdriver` is true, set the master gain to 0 before the destination and keep the context, mute and volume paths active so tests still cover them. Also launch Chromium with `--mute-audio` (`game-testing` scripts do). Tests read audio state (`state`, `played`, `dropped`) instead of listening; `--autoplay-policy=no-user-gesture-required` lets Chromium tests start audio without a gesture.

## 4. Volumes, mute, ducking

- Buses: master → music, SFX (and optionally UI, ambience). Separate music and SFX volume controls plus a mute toggle, persisted in `localStorage`; start music at a moderate level (General practice — accessibility guidelines ask for separate volume controls).
- **Ducking:** while a key-moment sound plays (rewards, victory, level-up, boss entrance), lower the music bus by 6–10 dB with a 50–100 ms attack and a 300–600 ms release. The duck lasts the key sound's full length: when key sounds were lengthened (win 4 s instead of 2) the ducking had to follow.
- Per sound: max voices, minimum gap between repeats, small random pitch spread (±3–5 %), random take without immediate repeat — frequent sounds stop sounding mechanical.

## 5. Fallback and stats

- If the SFX sprite fails to load or decode, fall back (synthesized placeholders or silence by design); if a theme fails, keep the current theme or a synthesized bed. Never let audio errors stop the game.
- Expose stats for debugging and tests: `window.__game.state().audio = { state, muted, theme, source: 'file'|'synth'|'none', played, dropped }`. The debug contract is defined by `game-engine`.

## 6. Reference implementation (plain Web Audio, no library)

```js
// audio.js - minimal game audio module meeting the contract above.
export function createAudio({ manifest, storage = window.localStorage }) {
  const AC = window.AudioContext || window.webkitAudioContext;
  const ctx = new AC();
  const master = ctx.createGain(), music = ctx.createGain(), sfx = ctx.createGain();
  music.connect(master); sfx.connect(master); master.connect(ctx.destination);
  const automated = navigator.webdriver === true;
  const saved = JSON.parse(storage.getItem('audio.settings') || '{"master":0.8,"music":0.6,"sfx":0.9,"muted":false}');
  const stats = { state: ctx.state, muted: saved.muted, theme: null, source: 'none', played: 0, dropped: 0 };
  const buffers = new Map(), lastPlay = new Map(), queue = [];
  let current = null, duckUntil = 0;

  function applyVolumes() {
    master.gain.value = automated || saved.muted ? 0 : saved.master;
    music.gain.value = saved.music;
    sfx.gain.value = saved.sfx;
    stats.muted = automated || saved.muted;
  }
  applyVolumes();

  function unlock() {
    if (ctx.state !== 'running') {
      ctx.resume().then(() => {
        stats.state = ctx.state;
        while (queue.length) play(queue.shift());
      }).catch(() => {});
    }
  }
  ['pointerdown', 'pointerup', 'touchend', 'keydown', 'click'].forEach((ev) =>
    window.addEventListener(ev, unlock, { passive: true }));
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) ctx.suspend().catch(() => {}); else unlock();
  });

  async function load(id, url) {
    try {
      const data = await (await fetch(url)).arrayBuffer();
      buffers.set(id, await ctx.decodeAudioData(data));
      stats.source = 'file';
    } catch (e) {
      stats.dropped++;                     // caller decides the fallback (synth or silence)
    }
  }

  function duck(seconds) {
    const now = ctx.currentTime, g = music.gain;
    duckUntil = Math.max(duckUntil, now + seconds);
    g.cancelScheduledValues(now);
    g.setTargetAtTime(saved.music * 0.4, now, 0.03);          // about -8 dB
    g.setTargetAtTime(saved.music, duckUntil, 0.15);          // release after the key sound
  }

  function play(id) {
    const def = manifest.sfx[id];
    if (!def) return;
    if (ctx.state !== 'running') { if (queue.length < 3) queue.push(id); else stats.dropped++; return; }
    const buf = buffers.get(def.buffer);
    const now = ctx.currentTime;
    if (!buf || now - (lastPlay.get(id) || -1) < (def.minGap || 0)) { stats.dropped++; return; }
    lastPlay.set(id, now);
    const src = ctx.createBufferSource();
    src.buffer = buf;
    src.playbackRate.value = 1 + (Math.random() * 2 - 1) * (def.pitchSpread || 0);
    const g = ctx.createGain();
    g.gain.value = def.gain ?? 1;
    src.connect(g).connect(sfx);
    src.start(now, def.offset || 0, def.duration);
    if (def.key) duck(def.duration || buf.duration);
    stats.played++;
  }

  function playTheme(id) {
    const t = manifest.music[id], buf = buffers.get(t && t.buffer);
    if (!buf || stats.theme === id) return;
    const now = ctx.currentTime, g = ctx.createGain(), src = ctx.createBufferSource();
    src.buffer = buf; src.loop = true;
    src.loopStart = t.fileLoopStart; src.loopEnd = t.fileLoopEnd;
    g.gain.setValueAtTime(0, now); g.gain.linearRampToValueAtTime(t.gain ?? 1, now + 1.0);
    src.connect(g).connect(music); src.start(now);
    if (current) {
      const old = current;
      old.g.gain.cancelScheduledValues(now);
      old.g.gain.setValueAtTime(old.g.gain.value, now);
      old.g.gain.linearRampToValueAtTime(0, now + 1.0);
      old.src.stop(now + 1.1);
    }
    current = { src, g }; stats.theme = id;
  }

  function set(key, value) {
    saved[key] = value;
    storage.setItem('audio.settings', JSON.stringify(saved));
    applyVolumes();
  }

  return { ctx, load, play, playTheme, set, stats: () => ({ ...stats, state: ctx.state }) };
}
```

Wire `set` into `window.__game.settings.set('music', 0)` and the stats into `window.__game.state().audio`. The manifest is generated by the build (never hand-edited): per SFX `buffer`, `offset`, `duration`, `gain`, `minGap`, `pitchSpread`, `key`; per theme `buffer`, `fileLoopStart`, `fileLoopEnd`, `gain` (from `audio/loops.json` and the loudness target). For a sprite with a marker click, the build shifts every `offset` by the marker's measured position (`references/loudness-and-formats.md` §5).

## 7. Stereo sources through a panner

When stereo files replace mono sounds behind a `StereoPannerNode`, levels change across the field: in the source project stereo takes came out ~3 dB louder in the center and up to 2.6 dB louder at pan ±0.6 than the mono sounds they replaced. Either export positional SFX in mono (`audio_export.sh --mono`), or compensate per play:

```js
const pan = ctx.createStereoPanner(); pan.pan.value = p;
if (buf.numberOfChannels === 2) g.gain.value *= 1 / Math.sqrt(2 * (1 + Math.sin(Math.abs(p) * Math.PI / 2)));
```
Verify one take at several pan values with an automated loudness check.

## 8. Libraries

General practice (not from the source project): Howler.js wraps Web Audio with HTML5-audio fallback, sprites and unlock handling — check its unlock events include touchend and that it exposes a master mute you can tie to `navigator.webdriver`. Tone.js suits procedural and rhythmic music (scheduling, synths) and is heavier. Engines (Phaser, Godot, Unity) have their own unlock and mute settings; the contract above still applies.

## 9. One integration change

Integrate SFX and music together, once every sound and theme has a decision, as one patch with one rollback recipe, one self-check and one release check (`templates/integration-checklist.md`). On a project where the release check took hours, two integrations meant two checks and two deploys; when the agent proposed wiring in the first 11 effects "to hear them in battle", the user asked to generate the music first and insert everything together. An early local preview without touching the release path is fine if the user asks for it.

## 10. Credits

Change credit lines ("music and sound by …") only in the build that actually ships those files. Before each deploy, grep the credit strings for tool names and compare with the shipped manifest; flag credits that contradict each other or the build. In the source project the user asked to credit the audio tool while the game still synthesized its sound and another line said so — shipping the line early would have been false.
