# Assets and network — weight, formats, lazy loading, fallbacks

Open when the build is heavy, the first screen waits for a file, or before shipping new HD art, video or audio. Weight is checked by `scripts/bundle_report.py`; formats per class are decided with `game-art-direction` (asset plan), `game-build` (manifest, atlases) and `game-audio` (audio). This file says what to measure and which levers exist.

## 1. Watch weight per asset type after every art change

The source project's build went from 2.4 MB (all code-drawn) to 9.3 MB (concept art and video) to 25.2 MB with HD art (concept images 21.7 MB, video 10.3 MB), and ended at 30–32 MB after video was replaced by vector scenes (17.9 MB on disk, 4.65 MB gzip, replacing ten 1.0–1.4 MB loops). Nobody planned those jumps; a per-type report after each change would have shown them.

```bash
python3 <skill-base>/scripts/bundle_report.py --root . --dist game/dist --groups design/bundle-groups.json \
  --budget design/perf-budget.json --compare reviews/<previous>/bundle.json
```
Groups (`design/bundle-groups.json`): `initial` = everything the title needs; one group per level or chapter; `shared` for what several levels use. Unmatched files appear as `ungrouped` — assign them.

What the flags mean: an image larger than `image_max_px` is wasted pixels; WAV/FLAC/AIFF in the build should be AAC/MP3 (`../../game-audio/scripts/audio_export.sh`, owned by `game-audio`); duplicates are the same bytes twice; `.map` files are source maps (ship them only on purpose).

## 2. Image formats (as of Dec 2026 — verify live on caniuse.com/webp and caniuse.com/avif)

| Format | Support | Use |
|---|---|---|
| WebP | Chrome 32+, Firefox 65+, Edge 18+, Safari 16+ on macOS (partial 14–15.6), iOS Safari 14+; ~97 % of users | Default for painted art, backdrops, portraits; lossless WebP for sprites with alpha |
| AVIF | Chrome 85+, Firefox 93+, Edge 121+, Safari 16.4+ on macOS (partial 16.1–16.3), iOS Safari 16+; ~97 % of users | Smallest for large painted backdrops; slower to encode and decode; keep a WebP or PNG fallback for older Apple devices (`<picture>` or a capability check) |
| PNG | Everywhere | Pixel art, sharp-edged UI, masks; run a lossless optimizer |
| JPEG | Everywhere | Photos without alpha, if WebP is not an option |
| SVG / vector JSON | Everywhere | Code-drawn or vector scenes; check parse and draw time, not only bytes |

Starting caps that kept quality acceptable in the source project: backdrops at most 2560 px wide, WebP quality ~82; avatars ~768 px. Keep lossless masters in `art/<class>/<id>/approved/` and export compressed copies by script; never re-encode a compressed copy.

Decoded size, not file size, is what costs memory: a 2560 × 1440 image is ~14.7 MB decoded (w × h × 4 bytes) whatever its file size. Count decoded MB in the memory budget.

## 3. Atlases, audio and video

- **Atlases / sprite sheets** (general practice): pack many small images into a few sheets to cut requests and draw-state changes; keep sheets ≤ 4096 px per side (iOS canvas area limit, `mobile.md` §3); group by level so lazy loading still works. `game-build` owns the atlas pipeline.
- **Audio**: formats, bitrates, the SFX sprite with its decoder-offset marker, and decoded memory are owned by `game-audio` — `../../game-audio/references/loudness-and-formats.md`, `../../game-audio/templates/integration-checklist.md` and `audio/loops.json`. Here: count audio MB per group and decoded MB per level, prefetch the next theme's bytes without decoding it.
- **Video**: the heaviest class per second on screen. Ship MP4 (H.264) plus WebM only if both are needed — the browser fetches one. Prefer code-drawn or vector scenes for loops; the source project replaced ten video loops with vector scenes and gained both weight and sharpness. Every video gets a still poster with identical framing.

## 4. Lazy loading per level (general practice, with source-project numbers)

- The title should become interactive from the `initial` group only. Load each level's group when it starts, behind its loader (`loading-and-baking.md` §9), and preload the next level's bytes during the result screen.
- Keep a map: screen → assets → which earlier screen preloads them.
- **Heavy asset on the first screen**: wait about 2.5 s, then show a still rendered from the same framing and object positions, and crossfade (~0.6 s) to the live version when it arrives. Start scene clocks at the first live frame. In the source project a title waited 2.5 s for a 2.81 MB city file (0.75 MB gzip, about 2.4 Mbit/s needed); when it arrived late, the swap happened in one 117 ms frame and a landmark jumped.
- Test the first screen with the heavy asset artificially delayed (e.g. 7 s through a test server or Playwright `page.route` with a delay).
- Measure first load on a throttled connection (DevTools network throttling "Fast 4G"/"Slow 4G", or Playwright CDP `Network.emulateNetworkConditions` in Chromium) — orientation only, but it shows the order of requests.

## 5. HTTP compression and caching (general practice — verify with your host)

- Text assets (JS, CSS, JSON, SVG, HTML) compress 3–10×; images, audio and video do not. Check what the host actually serves: `curl -sI -H 'Accept-Encoding: br, gzip' <url>/assets/game.js | grep -i content-encoding`. Netlify, Cloudflare Pages and GitHub Pages compress text automatically; on itch.io, upload the game as a ZIP of the built folder and check the served headers the same way (host limits and behavior: `game-release`).
- Content-hashed file names (`game.3f9c1a.js`) allow long cache lifetimes; the HTML must not be cached long. `game-build` produces the hashes.
- A service worker precache (general practice) makes repeat visits instant and allows offline play, but adds an update path to test; add it only when the user asks for offline or repeat-visit speed.

## 6. 3D assets (general practice, not from the source project — verify current tool docs)

- glTF/GLB with geometry compression (Draco or meshopt) and KTX2 textures (Basis Universal) that stay compressed on the GPU — PNG/JPEG textures expand to w × h × 4 bytes of GPU memory each.
- Budget texture MB per scene and draw calls per frame; reuse materials; use instancing for repeated props.
- Generated 3D models (`../../game-asset-generation/references/providers/image-to-3d.md`) often arrive with very high polygon counts and 4K textures: decimate and downscale before they enter the build.

## 7. What to report

Per change: MB by type before → after, first-load MB (gzip) and seconds on a 4G-class connection (estimate: bytes × 8 / 10 Mbit/s, labeled as an estimate), per-level MB, decoded MB per level, the flags, and what the player gains or loses (sharper art vs longer first load).
