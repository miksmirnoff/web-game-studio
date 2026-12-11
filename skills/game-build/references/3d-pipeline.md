# 3D pipeline notes for web games

General practice (not from the source project; the source game was 2D). Tool versions and options drift — as of Dec 2026, verify live with each tool's `--help` and docs before relying on a flag.

Open when the asset plan has 3D classes (characters, props, environments as models). Generation of meshes (image-to-3D, text-to-3D) runs through `game-asset-generation`: provider adapter `../game-asset-generation/references/providers/image-to-3d.md`, with `GATE-SPEND` per task. Before writing any prompt for a 3D or image model, open the matching guide in `../game-asset-generation/references/prompting/` for the chosen model. This file covers what happens after an approved mesh exists.

## 1. Inputs that convert well

- An approved orthographic concept (front, plus side and back when the service accepts several views), neutral A- or T-pose for characters, empty hands, plain flat light background, even light, no cast shadow, no text. Make these views with the image pipeline first (one turnaround sheet → crop the views with `asset_crop.py cutout --trim`).
- One object per job. Props and characters separately; held items as separate models attached to a hand bone.
- The 2D concept stays the canon: compare every model's turntable with it side by side before calling it done.

## 2. Format: glTF 2.0 / GLB

- Ship `.glb` (binary glTF): one file with geometry, materials and textures; every web engine loads it (Three.js `GLTFLoader`, Babylon.js, PlayCanvas, engine exports). FBX, OBJ and USDZ are sources, not shipping formats.
- Normalize on import: meters, Y-up (glTF convention), pivot at the base center, facing +Z or the engine's convention — write it in `design/engine.md` and check every model against it.
- PBR metallic-roughness materials; remove baked lighting from albedo textures (image-to-3D outputs often bake shadows into color).

## 3. Optimizing with glTF Transform (dev-only, MIT)

```sh
npx @gltf-transform/cli inspect model.glb                 # meshes, triangles, textures, sizes
npx @gltf-transform/cli optimize in.glb out.glb --compress draco --texture-compress webp
npx @gltf-transform/cli optimize -h                       # the current option list; verify before use
```

The CLI also has separate `draco`, `meshopt`, `etc1s`, `uastc`, `webp`, `avif`, `resize`, `simplify`, `dedup`, `prune` commands (verify with `gltf-transform --help`). Ask the user before installing (name, license, size, dev-only).

| Choice | Use when |
|---|---|
| Draco geometry | Smallest static meshes; needs a decoder (WASM) shipped with the game |
| meshopt geometry (+ animation) | Faster decode, compresses animation too; needs the meshopt decoder |
| WebP / AVIF textures | Smaller downloads; decoded to full RGBA in GPU memory |
| KTX2 / Basis (ETC1S for color, UASTC for normals) | Textures stay compressed in GPU memory — the main lever on phones |

Three.js wiring (verify against the current docs):
```js
const draco = new DRACOLoader(); draco.setDecoderPath('decoders/draco/');   // self-host decoders
const ktx2 = new KTX2Loader(); ktx2.setTranscoderPath('decoders/basis/'); ktx2.detectSupport(renderer);
const loader = new GLTFLoader(); loader.setDRACOLoader(draco); loader.setKTX2Loader(ktx2); loader.setMeshoptDecoder(MeshoptDecoder);
```
Self-host decoder files in the build (no third-party CDN at runtime; offline and portal hosting need it) and register them in the asset registry as `data` entries.

## 4. Budgets (starting points for a mobile web game — set the real ones in `design/engine.md`)

| Item | Starting budget |
|---|---|
| Hero character | 5k–15k triangles; one 1K–2K texture set |
| Common enemy or prop | 500–5k triangles; 512–1K textures, shared atlases |
| Whole scene on screen | < 100k–300k triangles; < 100 draw calls on phones |
| GPU texture memory | plan per level; RGBA 2048² ≈ 16 MB uncompressed (+ mipmaps ≈ 21 MB) vs ≈ 4 MB as ETC1S-class compressed |
| Download per level | a few MB after compression |

Measure on the weakest target phone (`game-performance`); headless numbers are not evidence.

## 5. Rigging and animation sources

- Auto-rigging: some image-to-3D services rig humanoids; Mixamo (free with an Adobe account, terms per its site) rigs humanoids and offers a motion library; AccuRIG and Blender's Rigify are alternatives. Check joint placement and deformation at shoulders, hips and knees on every rig. Auto-riggers target humanoids; for an animal, vehicle or robot hero the default is rigid parts animated in code (last bullet), or a CC0 pack with an animated model; check live whether a service rigs quadrupeds before paying for it.
- Animation sources: the rig service's motion library, motion capture packs (check each license), hand-keyed clips in Blender, or procedural animation in code (look-at, bobbing, IK feet) for small sets.
- Retarget clips to one skeleton per character family; bake to the glTF; keep clip names stable (they are ids, like registry ids).
- Stylized low-poly games can skip skinning: rigid parts animated in code, the 3D equivalent of cut-out 2D rigs.

## 6. Review before showing

Turntable (front, 3/4, side, back) next to the 2D concept; triangle and texture counts against the budget; scale and pivot checked in the engine; holes, floating fragments, melted fingers or thin parts, texture seams; deformation in two extreme poses. Use the engine's viewer or `<model-viewer>` locally for a quick turntable page. Show it the moment it exists; defects included.

## 7. Registry entries for 3D

```json
{"id": "model.maren", "type": "model", "file": "assets/models/maren.glb",
 "source": "art/characters/maren/approved/turnaround-v2.png", "fallback": "code:drawMarenBillboard",
 "note": "8.2k tris, ETC1S 1K, meshopt"}
```

`asset_manifest.py check` and `weight` treat `.glb`, `.gltf`, `.bin`, `.ktx2` and `.drc` as 3D model or image data; budget them with `--budget model=…`.
