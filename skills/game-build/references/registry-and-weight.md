# Asset registry, manifests and download weight

Open in steps 6–7. Ids and paths in the examples come from the fictional Fog Watch game — never copy them into the user's project. Script: `scripts/asset_manifest.py` (`check`, `weight`, `hash`, `audio`, `provenance-map`; `--help`). Run from the game project root with `--root .`.

## 1. Why a registry

Art is replaced several times (concept → HD → re-cuts). With stable ids an HD swap in the source project was a file drop plus a converter rerun and no code edits. Every shipped image, sound, video, font and model therefore has:
- a **stable id** (`class.owner.variant`: `avatar.maren`, `figure.wisp-elite`, `backdrop.harbor-night1`, `icon.oil`, `sfx.lantern.place`, `music.night`) — never renamed once code or saves use it;
- a **file** under the registry's `base` (what the game requests);
- the **source** it was made from (the approved original), for re-conversion and provenance;
- a **fallback**: `code:<function>` (draw it), `still:<id>` (for video), `silence` (audio), or `none: <reason>`.

Format: `templates/assets.example.json`. Put the registry where `design/engine.md` says (default `game/data/assets.json`) and name the path in the build brief. Engines with their own asset system (Phaser loader keys, Godot resources, Unity Addressables) still keep this file as the list of ids, sources and fallbacks; point `check --ref-pattern` at the engine's load calls.

## 2. Runtime loader (sketch for a plain web build)

```js
// assets.js - registry loader with timeout and fallback (adapt to the engine).
// API from the engine contract: load(id) / get(id) / preload(ids, timeoutMs) / fallback(id).
export function createAssets(manifest, fallbacks = {}) {
  const cache = new Map(), failed = new Set();
  function load(id, timeoutMs = 2500) {
    const e = manifest.assets[id];
    if (!e) { failed.add(id); return Promise.resolve(null); }
    if (cache.has(id)) return Promise.resolve(cache.get(id));
    return new Promise((resolve) => {
      const img = new Image();
      const timer = setTimeout(() => { failed.add(id); resolve(null); }, timeoutMs);
      img.onload = () => { clearTimeout(timer); cache.set(id, img); resolve(img); };
      img.onerror = () => { clearTimeout(timer); failed.add(id); resolve(null); };
      img.src = e.url;
    });
  }
  return {
    load,
    preload: (ids, timeoutMs = 2500) => Promise.all(ids.map((id) => load(id, timeoutMs))),  // per screen
    get: (id) => cache.get(id) || null,                    // null -> draw fallback(id)
    fallback: (id) => fallbacks[id] || null,               // e.g. { 'avatar.maren': drawAvatar }
    has: (id) => cache.has(id),
    stats: () => ({ loaded: cache.size, failed: [...failed] }),  // expose in __game.state().assets
  };
}
```

Screens preload their ids with a timeout and draw the fallback when `get` returns null. Test the missing-file path once per class (rename a file, play the screen, restore). Expose `stats()` in `window.__game.state()` so `game-testing` can assert "no failed assets".

## 3. `check` — keep the registry honest

```sh
python3 <skill-base>/scripts/asset_manifest.py --root . check --registry game/data/assets.json --code game/src \
  --md reviews/YYYY-MM-DD_assets.md --json reviews/YYYY-MM-DD_assets.json
```

Errors (exit 1): duplicate ids; registered file missing; an id used in code but not registered; a forbidden type still present (`--forbid-type video`); over a budget (`budgets_mb` in the registry or `--budget image=6`); a missing fallback with `--require-fallback`.
Generated manifests (`audio`, `hash`) list their files; pass them with `--manifest game/data/audio-manifest.json` so the sprite and themes count as registered.

Warnings: ids never referenced in code (dead weight), ids only referenced through a dynamic prefix (`` `avatar.${id}` `` — verify by playing), media files under `base` that bypass the registry, sources that no longer exist.

References are found by `--ref-pattern` regexes with one capture group; the default matches `assets.get('id')`, `assets.load('id')`, `assets.fallback('id')`, `sfx.play('id')`, `music.playTheme('id')`. Ids inside arrays (`preload(['a', 'b'])`) count as used but are not checked for registration — keep them in a constant next to the screen and grep it, or add a pattern. For Phaser add e.g. `--ref-pattern "load\.(?:image|audio|spritesheet)\(\s*['\"]([^'\"]+)"`.

## 4. `weight` — before → after

```sh
python3 <skill-base>/scripts/asset_manifest.py --root . weight game/dist --save reviews/YYYY-MM-DD_weight.json \
  --compare reviews/<previous>_weight.json --md reviews/YYYY-MM-DD_weight.md
```

Prints MB per type (image, audio, video, font, model, code, data), the largest files and the change per type. Run it at every milestone and before every deploy question. The source build went 2.4 MB (all code art) → 9.3 MB (concept rasters and video) → 25.2 MB (HD set; concept folder 6.9 → 21.7 MB) — roughly tripling first load for phone players while Safari, Firefox and real phones were unchecked. Any increase is a ✅ checkpoint with the table; `game-performance` owns the loading budget and measures decode time and memory on devices.

## 5. `hash` — content-hashed names

```sh
python3 <skill-base>/scripts/asset_manifest.py --root . hash --registry game/data/assets.json \
  --out-dir game/dist --manifest game/dist/assets/manifest.json
```

Copies each registry file to `<stem>.<hash10>.<ext>` under `--out-dir` (same sub-folders as `file`), writes `{id: {url, type, bytes, sha256, fallback}}`. Idempotent; lists stale files in the folders it wrote and never deletes them — move them out after review. Hashed names allow long cache lifetimes on the host (`game-release` sets the headers). Bundlers that hash assets themselves make this subcommand unnecessary; keep `check` and `weight`.

## 6. `audio` — SFX sprite with a marker, themes, audio manifest

`game-audio` delivers exported files, per-sound options and `audio/loops.json`; the build packs and wires them (checklist: `../game-audio/templates/integration-checklist.md`, contract: `../game-audio/references/web-audio-integration.md`).

```sh
python3 <skill-base>/scripts/asset_manifest.py --root . audio --sfx audio/sfx-pack.json --loops audio/loops.json \
  --music music.night=audio/export/music/music.night.m4a --music music.title=audio/export/music/music.title.m4a \
  --out-dir game/public/audio --manifest game/data/audio-manifest.json --format mp3 --bitrate 128k --channels 1
```

- `sfx-pack.json`: `{"sounds": [{"id", "file", "gain", "minGap", "pitchSpread", "key", "maxVoices"}]}` in sprite order.
- The sprite starts with silence and a short click at `--marker` (0.05 s), then the sounds separated by `--gap`. MP3 decoders add a variable priming delay (about 21 ms was measured in one browser), which shifts every offset; at runtime, after `decodeAudioData`, find the click and shift all offsets:

```js
function markerShift(buffer, nominal = 0.05) {
  const d = buffer.getChannelData(0), end = Math.min(d.length, Math.floor(0.15 * buffer.sampleRate));
  let peak = 0; for (let i = 0; i < end; i++) peak = Math.max(peak, Math.abs(d[i]));
  for (let i = 0; i < end; i++) if (Math.abs(d[i]) > 0.5 * peak) return i / buffer.sampleRate - nominal;
  return 0;                                   // no marker found: use nominal offsets
}
```

- Themes are copied under hashed names; `fileLoopStart` / `fileLoopEnd` come from `audio/loops.json`. Needs ffmpeg on PATH (dev-only) unless every input is a PCM WAV at the target rate and channels and `--format wav`.
- Re-derive engine parameters from the new files (ducking at least as long as the key sound, voice caps, minimum gaps, pitch spread) — values tuned for short synthesized sounds clipped and piled up with recorded takes.

## 7. `provenance-map` — for the release register

```sh
python3 <skill-base>/scripts/asset_manifest.py --root . provenance-map --registry game/data/assets.json \
  --shipped game/dist/assets --out docs/asset-map.json
python3 <skill-base>/../game-asset-generation/scripts/gen_log.py --root . provenance --shipped game/dist/assets \
  --map docs/asset-map.json --format md --out reviews/YYYY-MM-DD_asset-provenance.md
```

Shipped files are matched to registry entries by content hash, then to the generation log's output via the source's hash. Files without a source (code-drawn, third-party, hand-made) are listed; ask the user which they are. `game-release` owns the register; this map only feeds it.

## 8. Replacing a kind of asset everywhere

1. Inventory before changing: registry entries of the type; files on disk; code references; every screen that renders a shared scene or background (cutscenes reuse title backgrounds).
   `python3 <skill-base>/../game-locations/scripts/asset_usage.py game --pattern "\.mp4|\.webm|<Video" --files "**/*.mp4,**/*.webm" --md reviews/YYYY-MM-DD_replace-video.md` (owned by `game-locations`).
2. Show the list as in scope / out of scope; screens the user did not name need `GATE-SCOPE`.
3. Replace; remove the registry entries; move the files out of the shipped folder (never delete — archive).
4. Prove zero: `asset_usage.py … --expect-zero`; `asset_manifest.py check --forbid-type video`; one muted playthrough of every screen with zero network requests of that type (`game-testing`).
5. Update credits and "how it was made" lines in the same build (`game-writing`).

In the source project video was replaced on the title and lobby but stayed in cutscenes that used the same backgrounds; the user found them after release, and the second pass removed 10 files (10.8 MB).

## 9. Budgets (starting points, general practice — set real ones in `design/engine.md`)

| Class | Starting budget for a 2D mobile web game |
|---|---|
| First load before the title is interactive | a few MB; everything else lazy per level |
| Images, all levels | 5–15 MB as WebP |
| Audio | music ~1.4–1.5 MB per theme at AAC 128 kbit/s; SFX sprite a few MB |
| Video | 0 unless the asset plan approves it |
| Fonts | < 300 KB subset (latin, latin-ext) |

Record budgets in the registry's `budgets_mb` so `check` enforces them.
