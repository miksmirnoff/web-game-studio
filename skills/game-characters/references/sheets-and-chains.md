# Sheets and chains: from the approved text to approved frames

Open in steps 3–5. Paths are relative to the skill base. Model-specific syntax, provider setup, prices and the run itself belong to `game-asset-generation`; this file covers what is specific to characters. The templates in `templates/prompts/` follow the order that worked for the Gemini-family image models (Nano Banana): strong verb + object + purpose → the role of each reference image → subject details → pose → background → composition → style paragraph last, with the aspect ratio named in the text. For other models, open `../game-asset-generation/references/prompting/<family>.md` before writing, keep the content and adapt the order to that guide.

## 1. The canonical sheet

One image with exactly four full-body views: front, three-quarter front, side profile, three-quarter back.

| Property | Value | Why |
|---|---|---|
| Camera | eye level for all views | models ignore elevated cameras on multi-view sheets; derive the game's camera angle later by one edit per view |
| Scale | the same for all views | lets code and tracing measure the figure |
| Feet | together | otherwise the model adds strides in 3/4 views |
| Arms | slightly away from the body | keeps the torso outline traceable |
| Hands | both empty and relaxed | items come from `game-items` |
| Background | plain flat light gray (#F4F4F4), nothing else, no floor, no cast shadow | deterministic cut-outs; the game adds the shadow |
| Text | none: "clean, wordless", blank surfaces | models garble lettering; logos are overlaid in code |
| Aspect ratio | 4:3, wider (16:9, 21:9) for bulky figures; named in the text and set as a parameter | the default is often 1:1; a sheet without an explicit ratio came out 4:3 with stretched figures |
| Layout fix | if an extra row of copies appears, ask for a 2×2 grid | single-row sheets sometimes sprout duplicates |

The first sheet of each side uses the style anchor as Image 1 with a style-only role. A reference-free sheet (a redesign, a boss, a deliberate fresh design) needs the user's explicit yes and the side's style paragraph from the art bible.

## 2. Reference role phrases

Anything named in a reference's role is copied wholesale. Give every image exactly one role, in a sentence of its own.

| Role | Phrase |
|---|---|
| Style only | "Image 1 is used only as a style reference: match its rendering, outlines and shading; the body, face, outfit and colors come only from the description below." Never add "proportions": that produced a clone of the first hero. |
| Identity (chain parent) | "Image 1 is the only source for the face, body, outfit and colors: keep them exactly the same. Do not redesign the character." |
| Item | "Image 2 is used only for the item's shape, materials and colors." |
| Pose source | two references: the character's own sheet for identity plus the pose source — "Take only the pose from Image 2; face, body and outfit from Image 1; facing the lower-right corner." Check for mirroring. |
| Variant base | "Use it only for the outfit, gear, colors, rendering, camera and layout. The face, body and hair come only from the description below." |
| Grip example | "Image 3 is used only for how the hands hold the item." |

For objects, vehicles and non-humanoid enemies use a people-free style reference: a four-figure character sheet used as the style reference for an airship and a drone leaked translucent heads, legs and sneakers into the same positions, and edits could not remove them.

Before each run, list the references and confirm each one is in the character's Approved images table. Never pass a superseded image.

## 3. The chain

```
style anchor ──style only──▶ sheet ──▶ stand frame ──+ item sheet (game-items)──▶ frame with item ──▶ action frame(s)
                               │                                                        ▲
                               ├──▶ expression sheet ──▶ portrait (speaking characters) │
                               └──▶ variant sheet ──▶ variant stand ──▶ variant item frame (base item frame as Image 3)
```

| Step | Template | Image 1 | Other images | Approval |
|---|---|---|---|---|
| Sheet | `sheet.txt` | style anchor (style only) | — | one image at a time, at-size board |
| Stand | `stand.txt` | approved sheet | — | contact sheet allowed |
| With item | `with-item.txt` | approved stand | Image 2: approved item sheet | contact sheet allowed |
| Action | `action.txt` | approved frame with item | — | contact sheet allowed |
| Expressions | `expressions.txt` | approved sheet | — | contact sheet allowed |
| Portrait | `portrait.txt` | approved sheet | — | contact sheet allowed |
| Variant sheet | `variant-sheet.txt` | approved base sheet (limited role) | — | one image at a time |
| Single fix | `edit.txt` | the image being fixed | — | compare with the parent |

Rules of the chain:
- Always edit from the latest approved image and log its job id as the parent.
- One model per character chain. Switching models starts a new sheet.
- State facing by pointing at the sheet ("exactly like the second figure on the sheet") and relative to the frame ("facing the lower-right corner of the image"). Numbers for camera angles are followed loosely: "35–40 degrees down" came out near eye level, "about 60 degrees" came out about 50.
- Put paired details symmetrically and single details on the center line; the side of a single detail is the model's choice.
- After any run with a character reference, inspect the frame edges for leaked props from the reference.
- Do not launch parallel variants before a single probe passes; in the source project that doubled the cost for nothing.

Item frames: the item's canon block comes from `design/items/<item-id>.md` (owned by `game-items`) as a fenced `canon <item-id>` block; `with-item.txt` inserts it through `{{canon:<item-id>}}` when built with `../game-art-direction/scripts/canon.py build`. If that file has no fenced block, ask for one rather than retyping the description.

## 4. Edits

- One change per edit, ending with "keep everything else exactly the same" and naming the traits that must survive ("the smirk, the scar and the coat creases stay").
- A single deviating figure: "change only figure N; keep the other three figures exactly the same". This fixed headgear that differed between views on the first try.
- Removing a detail: "remove …; keep everything else exactly the same".
- Include the exact background hex in edit prompts and sample the four corners after the edit. Drift accumulates invisibly: neutral gray (237,237,238) became lilac (240,224,247) over five chained edits, and a background sentence did not restore it. Redo from the original, or correct white balance of the final file in code.
- Edits are 30–150 words.

## 5. Poses the models cannot draw

Measured with one Gemini-family model in the source project; other models may differ, so probe one hard pose before any batch.

| Pose | What happened |
|---|---|
| Crossed-leg step in 3/4 view | failed 5 times (words, a second reference, "the opposite step"); only the open step came out |
| Left vs right leg | not distinguished |
| Two-handed grip seen from behind | failed 5 times |
| "The moment of firing" | painted muzzle flashes every time; recoil from behind changed the silhouette by only 2.4 % |
| Back views with the front image as reference | turned into front views; use a back-facing reference alone plus a close-up of the prop |
| Facing | frames without an explicit direction came out mirrored |

Ten key poses of one hero took 21 runs and 4 were accepted, as concept. Policy:
- Generate only stable key poses: idle, aim, clearly open stances.
- For attacks, describe a pose that changes the silhouette drastically (overhead swing, lunge), not a subtle recoil.
- Two misses of the same defect on the same frame → stop, mark "concept only — solve in code", move on. Changes driven by new feedback from the user do not count toward the cap.
- Code handles mirroring, bobbing, key-pose tweening, effects and fine fixes (`code-handoff.md`).

| Retry situation | Cap |
|---|---|
| Edit to fix a count or layout | 1, then rethink |
| Same defect in a frame | 2, then solve in code |
| Converging redesign from words | 2 misses, then ask the user for a visual target |

## 6. Content-filter refusals

Filters trigger on keywords, not intent; refusals were not charged in the source project. On a refusal: stop, diff the prompt against similar prompts that passed, rephrase the suspicious phrase, and retry the same operation once. "A thin violet stripe down the outer side of each leg" was refused three times ("stripe down" reads like "strip down"); "a narrow violet piping line along the outer seam" passed. Do not switch to a new approach after a refusal (a fresh sheet instead of an edit lost the approved face). Describe held objects by shape and function (grip, housing, emitter, light), never by weapon words. Log each refusal and its trigger in `docs/TASTE.md` and the generation log.

## 7. When words do not work

After two rejected designs from words, ask: "Can you send an image close to what you have in mind?" Read it, describe its type, proportions and key features in words, and keep the details original. Never pass third-party art or a named game, franchise or character to the model; answer "like X" with 2–3 original variants that keep the named quality (scale, menace, mood). A vehicle-like villain went shark, submarine and cocoon from words, and converged in one step once the user sent a picture that was then described as a type.

## 8. Expressions and portraits

- Expressions: one sheet of four busts from the approved sheet, moods from the face recipes. Verify every expression per variant.
- Portraits for dialogue: one neutral bust per speaker from the approved sheet; confirm the speaker list first (character × variant). About 2 credits each in the source project (as of Dec 2026 — verify live).
- One framing template for all portraits, kept in the roster's "Portrait framing" block and inserted by script: top of the head about 9 % from the top edge, chin about 58 % down, head about 45 % of the frame width, a 10–15° turn, gaze at the viewer, light from the upper left. Models follow it loosely (9 % headroom came out 2–8 %), so `game-build` normalizes every portrait to the same eye line and face width by measured landmarks.
- Talking and blinking: generate only single-change edits of the approved portrait (eyes closed, mouth open, naming the expression traits that must survive), and let code composite the eye or mouth band and drive timing. That compositing is `game-build` work; GIFs are for approval previews only.
