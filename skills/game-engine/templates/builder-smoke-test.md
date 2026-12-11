# AI game builder smoke test — {{builder name or "hosted AI game builder"}} — {{YYYY-MM-DD}}

> Save as `reviews/YYYY-MM-DD_builder-smoke-<builder>.md`. One screen, one mechanic, at most two attempts. Prepare nothing bigger (full concept package, dozens of references) until this test passes.
> Stop rule, fixed before attempt 1: **two wrong outputs (wrong dimension, camera or genre) → stop and build in code with the fallback stack below.** Corrections inside one attempt count toward the two.

## 1. Card (fill before the first attempt)

| Item | Value |
|---|---|
| Goal | One screen of {{genre}} showing {{the core mechanic in one line}} |
| Fallback stack if it fails | {{e.g. Phaser 4 + TypeScript, or own Canvas 2D + TypeScript}} — chosen before attempt 1 |
| Spend | {{free tier / credits per attempt × 2 = … (⛔ GATE-SPEND if paid)}} |
| Time box | {{e.g. 90 minutes of the user's time including review}} |
| Model / mode selector | {{exact setting, e.g. "2D" chosen explicitly, not "Default"}} |
| Public remix / sharing | {{off}} |
| Data and training terms | {{one-line fact with the source page; no analysis}} |
| Level or length presets vs concept | {{e.g. preset max N levels; the concept has 6 nights}} |
| Uploaded references (2–3) | {{art/style-frames/…png — labeled "flat 2D illustration"}} |

## 2. Prompt (English; the lock list written as explicit negatives)

```
Make ONE playable screen of a {{genre}} for a web browser.
View: flat 2D sprites drawn in a {{three-quarter top-down / side}} view. The whole {{map / level}} fits one screen.
Core mechanic: {{one sentence, e.g. tap a stone pad to place a lamp tower; fog creatures walk a fixed path; lamps dispel them}}.
Style: match the attached reference images exactly; they are flat 2D illustrations.
Do NOT use: 3D models, a 3D camera, perspective, camera rotation, depth of field, physics-based 3D lighting.
Do NOT add: {{mechanics from the cut list, menus, extra levels}}.
```
Words to avoid in the prompt and references: camera angles in degrees, "dimensional", "sculpted", "volumetric", "isometric 3D", "depth".

## 3. Attempts

| # | Settings changed | Output (screenshot path) | Right dimension? | Right camera? | Right genre / mechanic? | Art follows references? | Verdict |
|---|---|---|---|---|---|---|---|
| 1 | {{none}} | {{art/review/builder-1.png}} | {{yes/no}} | {{yes/no}} | {{yes/no}} | {{yes/no}} | {{pass / wrong}} |
| 2 | {{one correction}} | {{…}} | | | | | |

Show each output to the user next to the concept reference, at the size the game will run.

## 4. Questions the builder must answer before any paid art for it

| Question | Answer (source) |
|---|---|
| Are our images used as final sprites, or only as references the builder redraws? | {{…}} |
| Does it support key poses / sprite sheets / our animation method? | {{…}} |
| Attachment formats and size limits? | {{…}} |
| Can a project switch 2D ↔ 3D, and is the default 3D? | {{…}} |
| Can we export the code and host it ourselves? Who owns the output? | {{facts only}} |
| Does the output expose a debug API or headless simulation, or can we add one? | {{…}} |

## 5. Result

- **Verdict:** {{pass — continue with the builder for the pilot | stop rule triggered — switch to the fallback stack}}
- **Evidence:** {{screenshots above; time spent; credits spent}}
- ✅ CHECKPOINT shown to the user: {{date}} — the user's words: «{{verbatim}}» → {{D-nnn}}
