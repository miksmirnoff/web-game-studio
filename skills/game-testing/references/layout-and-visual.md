# Layout walk, visual baselines and GPU checks

Scripts: `../scripts/viewport_walk.mjs` (walk, flags, accept) and `../scripts/visual_diff.py` (compare, accept, self-test). Gate: `GATE-BASELINE` in `../../game-studio/references/gates.md`.

## 1. The steps file

`game/tests/walk.json` (start from `../templates/walk-steps.example.json`). Top-level keys: `url`, `viewports` (optional; overrides the matrix; rows like `design/viewports.json`), `thresholds` (optional), `allowHosts`, `steps`. The walk opens every URL with `?test=1` (the debug API switch; `--no-test-param` turns it off).

| Action | Fields | Notes |
|---|---|---|
| `load` | `url` (relative to the base URL) | Navigates, waits for ready, mutes |
| `goto` | `screen`, `params` | Calls `__game.goto(screen, params)`; waits until `state().screen` equals `screen` when the game reports it. `params` may carry the text hook `{line, placeholders}` (`game-writing`) |
| `click` | `selector` or `text` (or `role` + `name`) or `x`,`y` (0–1 = share of the window, else px) | Precondition: target visible and topmost at its center; mouse click or touch tap at the center. Fractions are of the window, not the canvas: in a letterboxed game aim inside the drawn area |
| `drag` | `from`, `to` (each `{x, y}` fractions, `{text}` or `{selector}`), `steps` (12), `duration` ms (300) | Mouse drag; touch windows send touch moves in Chromium; WebKit and Firefox fall back to the mouse with a note. Same spec as `game-release`'s smoke |
| `key` | `key`, optional `expectFocus` (CSS selector) | `Tab` + `expectFocus: "button"` checks the first focus |
| `wait` | `ms` | Only for pure timing (animations); prefer `waitState` |
| `waitState` | `path`, one of `equals` (alias `eq`), `in`, `gte`, `lte` (or truthy), `timeout` | Polls `__game.state()` |
| `waitSelector` | `selector` | Visible |
| `call` | `method`, `args` | Any `__game` method (`seed`, `step`, `resume`, a test hook). `step` pauses the game clock until `resume()` |
| `setting` | `key`, `value` | `__game.settings.set` |
| `shot` / `measure` | `name`, `measure: false` to skip metrics, `settle` ms | Screenshot to `shots/<viewport>/<name>.png` and measure |
| `frames` | `name`, `times` (seconds), `via: "step"` (deterministic, needs `__game.step`) or `"clock"` | Frames at exact seconds for animation checks. After `via: "step"`, add `{"action": "call", "method": "resume"}` before any real-time step, or the next `waitState` never completes |
| `assertText` | `text` | Visible text contains it |

Every step may add `expect` (a `waitState` object checked after the action), `settle` (ms) and `continueOnFail`. A failed step skips the rest of that viewport.

Keep one steps file per flow (title-to-first-level, every level from the menu, result screens per mode, settings), so a failure names the flow.

## 2. The viewport matrix and thresholds

The walker takes the matrix from `--viewport` flags (`[id=]WxH[@dpr][:touch|:mouse]`), else the steps file's `viewports`, else `design/viewports.json` (written by `game-ux-ui` from the concept's device classes; rows `{"id", "w", "h", "dpr", "input"}`), else its built-in default — the same six reference rows: `phone-s` 667×375@2 touch, `phone-l` 844×390@3 touch, `tablet` 1024×768@2 touch, `laptop` 1300×750@2 mouse, `desktop` 1440×900@2 mouse, `full-hd` 1920×1080@1 mouse. The report header names the source. `--only` and `accept --viewports` take these ids (or `WxH`); screenshots land in `shots/<id>/`. Include the user's own screen (in the source project a laptop window of about 1300×750 at DPR 2).

| Check | Touch | Mouse | Flag kind |
|---|---|---|---|
| Control size (smaller side) | ≥ 44 px | ≥ 24 px | `small-target` |
| Gap between controls | ≥ 8 px | ≥ 4 px | `controls-tight-gap`, `controls-overlap` |
| Text size (hard floor) | ≥ 10 px | ≥ 11.5 px | `small-text` |
| Text inside the window and its clipping box | — | — | `text-offscreen`, `text-clipped` |
| Control reachable at its center | — | — | `control-covered`, `control-offscreen`, `control-partly-offscreen` |
| One letter-case register on controls | — | — | `mixed-case` |
| Canvas text fits (game reports `state().textFit`) | — | — | `canvas-text-overflow` |

Design floors (ui-spec, `ui_report.py`): 13 px mouse, 11 px touch. Hard floors (the walk's flags): 11.5 px mouse, 10 px touch. A font between the two is a finding, not a gate failure.

These numbers came from the source project's audit, not from a standard; they sit close to WCAG 2.2 (2.5.8 Target Size (Minimum): 24 × 24 CSS px; 2.5.5 Target Size (Enhanced): 44 × 44) and platform guidance (Apple: 44 pt; Material: 48 dp). Confirm them with `design/ui-spec.md` (`game-ux-ui` owns the rules) and override with `--thresholds file.json` (`{"touch": {"minTarget": 48}}`).

Measurement traps the walker already avoids: hit areas come from `elementFromPoint`, not CSS boxes; text boxes come from the text's line rectangles, not the font box (with line-height 1 the font box overflows its line and produced 51 false "clipped" lines out of 70 in one window); numbers inside labels are normalized to `#` so "Wave 3 of 8" and "Wave 4 of 8" are one flag; only the outermost named covering box is reported. Contrast over moving pictures is not measured — ask for a human look when contrast changes.

## 3. Flags, re-runs and triage

- With `--baseline`, flags already accepted for that viewport are ignored; new flags trigger one automatic re-run of that viewport; flags that do not reproduce are listed as likely capture artifacts (animations, text being typed, cards sliding in, a busy machine).
- Never accept a noisy run: a close button measured mid-opening at 44.5 × 39.6 px is 49.4 × 44 at rest; a credits line was 1.3 px off-screen at the moment of the shot; on a busy machine one window took 21 minutes instead of 6–7 and produced nine false credits flags.
- Triage every remaining flag in `../templates/baseline-triage.md`: **expected** — name the exact edit; **artifact** — prove it with a repeat or an adjacent frame; **defect** — goes to the fix list. A text pass legitimately shifts many flags (one pass produced dozens, all expected).
- Re-check without a browser: `node <skill-base>/scripts/viewport_walk.mjs flags --root . --report <out>/walk.json --baseline game/tests/baselines/walk-flags.json`.

## 4. GATE-BASELINE

⛔ GATE-BASELINE: per viewport, the flag table sorted into expected / artifact / defect with screenshots, and a proposed accept plan (for example "five viewports from the main walk, the 844×390 one from the re-run"). Only the user accepts; one viewport at a time is allowed; defects are never accepted.

```sh
node <skill-base>/scripts/viewport_walk.mjs accept --root . --report reviews/YYYY-MM-DD_viewport-walk-chromium/walk.json \
  --baseline game/tests/baselines/walk-flags.json --viewports phone-s,laptop --decision D-0NN --note "new wave banner widened labels"
```
The old baseline file is archived next to it (`_archive/`). Record the decision with the user's words and the viewports in DECISIONS, and a STATUS log line `Gate: GATE-BASELINE passed — D-0NN`.

## 5. Pixel baselines with visual_diff.py

Use for art redraws, scene changes and anything the DOM metrics cannot see (canvas content).

```sh
python3 <skill-base>/scripts/visual_diff.py self-test        # once per machine: proves the comparison
python3 <skill-base>/scripts/visual_diff.py compare --root . --baseline game/tests/baselines/screens \
  --current reviews/YYYY-MM-DD_viewport-walk-chromium/shots --out reviews/YYYY-MM-DD_visual-diff \
  [--tolerance 8] [--max-changed 0.001] [--max-blob 400] [--ignore x,y,w,h]
# read report.md, fill class and note in triage.todo.json (it carries each image's sha256), save as triage.json, then:
python3 <skill-base>/scripts/visual_diff.py compare … --out reviews/YYYY-MM-DD_visual-diff --triage reviews/YYYY-MM-DD_visual-diff/triage.json
python3 <skill-base>/scripts/visual_diff.py accept --root . --baseline game/tests/baselines/screens \
  --current reviews/YYYY-MM-DD_viewport-walk-chromium/shots --names laptop/title.png --archive game/tests/baselines/_archive --decision D-0NN
```
- When a walk step was renamed or removed, add `--retire-missing` (the compare reports those baseline images as missing until then); it moves them to `<archive>/<decision>/retired/`. Without `--names` and `--all` it only retires them and accepts nothing. An empty baseline compares as `NO BASELINE` (exit 1): the first baseline is accepted with `--all` through GATE-BASELINE.
- A triage file belongs to one comparison: each entry carries the sha256 of the image it judged, and an entry for another image (or without a sha256) is reported as stale and the change stays untriaged.
- It compares R, G, B and A of every pixel. Never judge "no change" from Pillow's `getbbox()` of an RGBA difference: it reads only alpha, so two different opaque images compare equal. Byte compare or an RGB/max-channel mask is correct; the self-test shows both on a control pair that must differ.
- `--max-blob` catches a small moved object that stays under the changed-pixel share; `--ignore` skips clocks and live counters.
- Sprite and anchor guards for code-drawn art: before a redraw, freeze hashes of every sprite clip that must stay untouched and the gameplay anchors (muzzle points, heights), and cap the bake-time increase (e.g. +30%). In the source project a redraw kept every battle sprite identical to the pixel and no anchor point moved.
- Scoped scene changes: render a full cycle at fixed steps before and after (`frames` with `via: step`) and check that differences appear only in the expected time windows and regions; a removal was proved over a full cycle at quarter-second steps, with every frame outside the expected window byte-identical.

## 6. GPU-only effects and motion

Headless browsers cannot judge blur, glow, canvas scaling or smoothness. Headless Chromium renders in software (the game's quality governor drops to low); headless WebKit smooths canvas scaling itself, which once hid a pixelated blur that Chromium on a Retina screen showed. A blur was declared fixed twice that way and was still pixelated for the user; each false "fixed" cost a deploy round.

1. Ask which browser and screen the user plays on.
2. Reproduce in a GPU-backed, visible browser of that engine family at DPR 2 (a Retina-class screen or `deviceScaleFactor: 2` in a headed run), on mains power.
3. Inspect a 4× crop of edges and gradients before and after.
4. For motion: log per-frame positions or layer offsets and check for monotonic, non-quantized steps — or watch it live. Still frames cannot prove smoothness.
5. Report the engine, DPR and GPU. If you could not watch the motion, put "motion not watched" at the top and send the user the local URL.

Frame-time measurement itself belongs to `game-performance` (visible GPU browser, mains power, no screenshots while measuring).

## 7. Text matrices

Screens with variable text break only in some combinations. Generate cases from data (every enemy, mode, optional button, the longest allowed player name) × the viewport list, inject the state through a test hook (`goto` with params), and assert no overlap, nothing off-screen, no single word alone on the last line, and key art (faces, hands) clear of text boxes. Re-derive the matrix when variable content is removed: a loss screen needed 243 cases; after one variable element was removed, 27 cases (9 windows × 3 levels) covered all 18 remaining variants. Dialogue lines are measured by `game-writing`'s `capture_lines.mjs` (≤ 2 lines per box at the smallest phone, the longest name).
