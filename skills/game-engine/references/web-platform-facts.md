# Web platform facts that shape the stack (dated, verify live)

Open this at step 6 when filling §5 (local file vs hosted), §6.12 (storage) and §6.14 (fonts), and whenever something works on one browser and not another. "High" confidence = reproduced in the source project; "general" = researched or conventional knowledge.

## 1. Local file (file://) or hosted

| Fact | Confidence | Consequence |
|---|---|---|
| `fetch` of local files fails from a `file://` page | high | Ship data and sprite manifests as JS, not JSON files, if the game must open from a file |
| ES modules (`<script type="module">`) do not load from `file://` in Chromium | general | Classic scripts, or host |
| Font URLs are blocked from `file://` | high | Embed fonts as base64 with `FontFace`, wait ≤ 2 s |
| `getImageData` / `toDataURL` on a canvas with drawn images throws from `file://` (tainted canvas) | high | Never read pixels back in local-file mode |
| WebGL will not take local images as textures from `file://` | high | Canvas 2D, or host |
| Phones cannot open a local HTML file in a normal way | high | Phone testing needs static hosting anyway |

**Default: hosted static build from the start** (a local dev server, then a static host). Choose the file:// stack only when the user must open builds offline without any tooling, and record the limits above in the contract. The source project's throwaway prototype ran from double-click; the real build moved to TypeScript + esbuild + static hosting, because phones need hosting anyway and the same files run in Node.

## 2. Fonts and text (as of Nov–Dec 2026)

| Fact | Confidence |
|---|---|
| Canvas text silently falls back to a system font when the face is not loaded; another machine showed a generic sans | high |
| WebKit reported fonts not embedded with the build as not loaded (`document.fonts.check` false) while Chromium partly loaded them | high |
| `fillText` with a `maxWidth` that needs squeezing drew nothing in WebKit — scale the context instead | high |
| esbuild bundles every `url()` inside CSS; fonts in `@font-face` in the stylesheet failed to resolve — declare `@font-face` in `index.html` or mark `*.woff2` external | high |

Rules: ship OFL (or similarly licensed) font files, subset to needed ranges, declare them in `index.html`, `await document.fonts.load(...)` per face with a cap (about 4 s hosted), check `document.fonts.check` in Chromium and WebKit, keep a license NOTICE.

## 3. Canvas 2D portability

| Fact | Confidence |
|---|---|
| Canvas 2D held 60 fps for a full 2D tower defense with baked textures; a WebGL renderer was not needed | high (one game) |
| `drawImage` downscaling differs per engine (Chromium may not average pixels at all) | high |
| `ctx.filter` was excluded for older Safari; check current Safari support before relying on it | medium |
| `shadowBlur` and filters every frame are expensive; bake them | high |

Portable subset to stay inside: paths, `Path2D`, gradients, `clip`, `globalAlpha`, common composite modes, `roundRect`, `drawImage`, transforms. Blur by downscaling in steps of 2 with an overlapping kernel, never by one big `drawImage` shrink; check soft effects zoomed at DPR 2 in a GPU browser before showing them (a blur checked without GPU and zoom shipped "still crooked" and cost an extra deploy).

## 4. Hosting headers and WebAssembly

- Threaded WebAssembly (Godot "Use Threads", some Unity and Emscripten builds) needs `SharedArrayBuffer`, which needs cross-origin isolation: `Cross-Origin-Opener-Policy: same-origin` and `Cross-Origin-Embedder-Policy: require-corp`. Godot's single-threaded export (the default in current docs) needs neither. Source: Godot docs, checked Dec 2026.
- Pre-compressed `.wasm.br` / `.gz` files need the host to send `Content-Encoding` and the right MIME type; check the host (`game-release` adapters) before choosing an engine whose export depends on it.

## 5. Storage

| Fact | Confidence |
|---|---|
| Private browsing, storage quotas and old save formats crash naive games on boot | high |
| Safari may evict script-writable storage of sites not visited for a while (general; check the current WebKit storage policy) | general |

Rules: try/catch around every access, versioned keys, `.bak` on parse failure, session-only mode announced once, never rename keys.

## 6. Tooling (as of Dec 2026)

| Fact | Confidence |
|---|---|
| Node runs erasable TypeScript directly via type stripping (no `enum`, `namespace`, parameter properties, decorators; imports need `.ts`). Unflagged in current Node lines (22.18+/23.6+ — verify with `node --version` and a one-line test) | high (feature) / verify (versions) |
| `@napi-rs/canvas` gives a Skia canvas in Node; share browser drawing code by setting `Path2D` as a global | high |
| In zsh `${PIPESTATUS[0]}` is empty — use `pipestatus` or `set -o pipefail` | high |
| A `node_modules` symlinked into a temporary folder dies after cleanup — install inside the project | high |
| Reading one very long design section (about 25k tokens) at once failed — read long documents by heading ranges | high |

## 7. Phones (general — measure, do not assume)

- iOS Safari kills tabs that use too much memory (large textures, many decoded images); budget texture memory explicitly.
- WebAssembly engines pay download and compile time before the first frame; show real loading progress.
- Audio unlock, the silent switch and autoplay rules: `../game-audio/references/web-audio-integration.md`.
- A real iPhone and a real Android phone are checked before launch (`game-release`); simulators and desktop WebKit miss GPU and audio behavior.
