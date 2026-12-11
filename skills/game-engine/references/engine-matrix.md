# Engine comparison matrix (dated)

Open this at step 3 (shortlist). Every fact drifts: versions, sizes and support change monthly. The table was checked in Dec 2026 against npm (via the jsDelivr package listing), the engines' own download pages and documentation. **Before you write a version, a size or a support claim into `design/engine.md`, re-check it live** with the commands in §3 and write the date next to it.

General practice (not from the source project): this matrix and its verdicts are researched engine knowledge. The source project compared no engines: it tried one hosted AI game builder, then wrote its own Canvas 2D + TypeScript engine, which held 60 fps for a 2D tower defense with baked textures.

## 1. The matrix — as of Dec 2026, verify live

"Min. JS" is the size of the library's own minified browser bundle as published on npm, before gzip and before tree-shaking; gzip or brotli usually cuts text bundles to roughly a quarter to a third, and ES-module libraries ship less when tree-shaken. Measure your own bundle; never quote these as your game's size.

| Candidate | Version checked | Kind / language | Renderer | License | Min. JS or export size | Physics | Sim headless in Node? | Fits | Watch out |
|---|---|---|---|---|---|---|---|---|---|
| **Phaser** | 4.3.0 (released 10 Dec 2026); 3.x still downloadable | 2D framework; JS/TS | WebGL (new renderer in v4) | MIT | `phaser.min.js` ≈ 1.56 MB (full build); arcade-physics build ≈ 1.45 MB | Arcade and Matter built in | Yes, if gameplay rules live in a plain TS module and scenes only read state | Most 2D genres; scenes, loader, input, audio, tweens included; large body of examples agents know | v4 is new: examples and plugins written for v3 may need changes — check the migration notes; physics engines are not built for cross-machine determinism |
| **PixiJS** | 8.23.0 | 2D renderer; JS/TS | WebGL; WebGPU opt-in (`preference: 'webgpu'`) | MIT | `pixi.min.js` ≈ 0.91 MB; tree-shakes | None (bring your own) | Yes — Pixi only draws; the game layer is yours | Sprite-heavy 2D, effects, custom engines; good mobile performance | You build scenes, input, audio, save yourself; WebGPU behavior differs per browser, keep WebGL as the default |
| **Kaplay** | 3001.0.19 stable; v4000 in alpha | 2D library; JS/TS | WebGL | MIT | `kaplay.mjs` ≈ 0.19 MB | Simple bodies and collisions | Partly — its component style mixes logic and rendering; keep rules outside | Jams, arcade, first games, very small downloads | Less structure for large projects; the next major version is still alpha |
| **Excalibur** | 1.0.1 | 2D engine; TypeScript-first | WebGL | BSD-2-Clause (verify) | `excalibur.min.js` ≈ 0.79 MB | Built-in collision/physics | Partly, same rule as Phaser | Typed 2D games, teams who want TS everywhere | Smaller community: fewer examples for agents to draw on |
| **Three.js** | r187 (npm 0.187.0) | 3D library; JS/TS | WebGL2; WebGPU renderer | MIT | `three.module.js` + `three.core.js` ≈ 2.1 MB unminified; tree-shakes | None built in (add Rapier, cannon-es…) | Yes for rules; rendering stays in the browser | 3D on the web when the team writes code; huge ecosystem | Not an engine: no editor, scenes, UI, audio manager; 3D assets dominate download size |
| **Babylon.js** | 9.39.0 (`@babylonjs/core`) | 3D engine; TS | WebGL2 / WebGPU | Apache-2.0 | Large; import per module (`@babylonjs/core/...`) to tree-shake | Havok plugin, others | Yes for rules (NullEngine exists for headless scene tests) | Full-featured 3D with inspector and tools | Bundle discipline needed on phones |
| **PlayCanvas** | engine 2.24.4 | 3D engine + hosted editor; JS | WebGL2 / WebGPU | MIT (engine); editor is a hosted service | Moderate; measure | Ammo.js integration | Rules only, if written outside entity scripts | Lightweight 3D, visual editor in the browser | Editor projects live on the vendor's service; agents edit code more easily than editor state |
| **Godot web export** | 4.8 (current stable per godotengine.org, Dec 2026) | Engine + editor; GDScript (C# cannot export to web in Godot 4) | WebGL 2 only (Compatibility renderer); no WebGPU yet | MIT | WebAssembly template: tens of MB uncompressed, about a quarter of that gzipped; custom templates with unused modules off are smaller | Built in (Jolt default for 3D since 4.6) | No (needs the Godot binary: `godot --headless`); Node scripts reach it only through the browser debug API | 2D and light 3D, editor users, desktop-first web | Single-threaded export is the default and needs no special headers; the threaded export needs COOP/COEP headers (§2); Safari has WebGL 2 issues; audio latency is higher without threads; slower start on phones (WASM download + compile) |
| **Unity Web** | Unity 6.x (6.3 LTS) | Engine + editor; C# | WebGL2; WebGPU experimental | Proprietary (plans by revenue; facts only, see the vendor) | Several MB at minimum; measure an empty build | Built in | No (batch-mode / edit-mode tests only) | Teams who already know Unity, or plan native ports | Mobile browsers "some supported"; WebGPU experimental with device issues; heavy first load for phone players |
| **Defold** | 1.12.x (1.12.4 seen May 2026; check for newer) | Engine + editor; Lua | WebGL | Defold License (Apache-2.0-derived; ship third-party notices) | Empty HTML5 build ≈ 1 MB (vendor newsletter) | Box2D / Bullet | No (engine binary) | Small, fast web and mobile builds; portal games | Lua; smaller pool of examples |
| **Construct 3** | subscription service (browser editor) | No-code event sheets; optional JS | WebGL | Proprietary subscription; a lapsed license cannot edit or export | Small runtime; measure | Built in | No | Non-coders who want to maintain the game themselves | Agents can only partly edit the project; testing only through the browser |
| **GDevelop** | current release (check) | Open-source no-code engine; events + JS | WebGL (PixiJS based) | Open source (engine MIT); account plans for online services | Measure | Built in | No | Non-coders, free manual exports | Same agent-editing and testing limits as Construct |
| **Own Canvas 2D + TypeScript + esbuild/Vite** | Browser Canvas API; Node 22.18+/23.6+ runs erasable TS directly (verify) | Your code | Canvas 2D (WebGL only if needed) | Yours | Your code only — zero runtime dependencies | Write what you need | Yes, natively: same files run in Node | 2D games of moderate sprite counts; teams of agents; headless bots; Node-rendered review sheets | You write the loader, input, audio, UI, save; WebKit text and font quirks (see `web-platform-facts.md`) |
| **Hosted AI game builders** (category) | changes monthly | Prompt → game in the vendor's pipeline | Varies; default often 3D | Vendor terms | n/a | Varies | Usually no | Throwaway one-screen tests, mood prototypes | May default to 3D and redraw your art; export, ownership and data terms vary — smoke test first (`ai-game-builders.md`) |

### 1.1 Dialogue and narrative runtimes (not engines; they sit inside one or in plain DOM)

| Runtime | Version checked | License | What it is | Fits | Watch out | Check live |
|---|---|---|---|---|---|---|
| **inkjs** (ink by inkle) | 2.4.0 (npm registry, Dec 2026) | MIT | JavaScript port of the ink runtime; plays compiled `.ink.json` stories, can compile ink in the browser | Branching dialogue and visual novels in DOM or any engine | Write ink with the editor or compiler version that matches the runtime | `npm view inkjs version license` |
| **Yarn Spinner for JavaScript** (community ports: `bondage`, wrapper `yarn-bound`) | bondage 2.2.0 (MIT), yarn-bound 0.5.5 (ISC) — npm registry, Dec 2026 | MIT / ISC | Parsers and runners for Yarn dialogue in JS; the official Yarn Spinner runtime targets Unity and Godot | Yarn scripts in a web game without Unity | Community ports trail the newest Yarn language version; check which version a port supports | `npm view bondage version license`; `npm view yarn-bound version license` |
| **Twine** (export to HTML) | check twinery.org | Editor GPL-3.0; story formats have their own licenses (SugarCube BSD-2-Clause, Harlowe zlib — verify live) | A whole story exported as one HTML file | Pure interactive fiction; prototypes of a branch structure | Hard to wire into a canvas game or the debug API; agents edit the story file, not the editor | twinery.org download page and the story format's own page |

Facts here were checked in Dec 2026 — verify live before writing them into `design/engine.md`.

## 2. Hosting facts that change the choice

- **Godot threaded web export** needs `Cross-Origin-Opener-Policy: same-origin` and `Cross-Origin-Embedder-Policy: require-corp` on every response (SharedArrayBuffer). Hosts that cannot set headers need the single-threaded export (default since 4.3-era docs) or Godot's PWA option, which adds a service-worker workaround. Cross-origin isolation also blocks third-party embeds that do not send CORP headers (some analytics, ads, fonts). Source: Godot docs "Exporting for the Web", checked Dec 2026.
- **Portals and embeds** (itch.io, game portals) run the game in an iframe on their domain; header control and SDK rules differ per portal — `game-release` holds the host adapters.
- **file://**: modules, `fetch`, fonts and canvas read-back break when opened from a local file; phones cannot open local files at all. Decide local vs hosted in the contract (`web-platform-facts.md`).
- **Unity and Godot builds** ship WebAssembly that must be served with correct MIME types and pre-compressed files configured on the host (`.wasm`, `.br`/`.gz`); check the host's support before choosing.

## 3. Verify live (commands)

```bash
npm view phaser version time.modified        # also: pixi.js, kaplay, excalibur, three, @babylonjs/core, playcanvas
npm view pixi.js dist.unpackedSize
npm pack phaser --dry-run 2>/dev/null | tail -5   # file list and sizes without installing
```
- Godot: the version on godotengine.org/download and the "Exporting for the Web" docs page for that version.
- Unity: the Unity Manual pages "Web browser compatibility" and "WebGPU limitations" for the version you would use.
- Defold: GitHub releases of `defold/defold` and defold.com/build-size for current HTML5 sizes.
- Construct 3 / GDevelop: their pricing and export pages (facts only — the plan the user buys is never a gate).
- AI game builders: the builder's own docs for 2D/3D selector, export, remix and data settings.

Write each checked fact with its date into `design/engine.md` §2. If a fact cannot be verified, write "unverified" rather than a number.
