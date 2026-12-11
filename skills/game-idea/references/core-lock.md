# The Core Lock

Open this at step 8, and whenever a locked item is about to change. It defines each lock item, the usual options, how the lock is recorded, and how a re-lock works.

## Why lock at all

Genre dictates camera; camera dictates every sprite angle, map layout, item design and UI. In the source project the concept changed genre and camera several times in one week (from a 3D action-platformer through side view to a 3/4 top-down tower defense), all after art direction, a palette and a hero test already existed; whole weapon-angle and pose sets were thrown away. The premise and villain were rewritten three times; each rewrite changed every enemy type, the defenses and the finale. A written lock with an explicit yes stops this.

## Lock items

| Item | What to write | Usual options |
|---|---|---|
| Genre and core loop | Genre + the loop as one cycle sentence | See `genre-notes.md` |
| Camera | Exact camera, fixed or moving | Side, straight top-down, 3/4 top-down, isometric, behind-the-hero, first-person |
| 2D / 3D | 2D, 3D, or 2.5D (3D look, 2D play) | Default 2D for a first web game |
| Rendering approach | What is drawn by code, what is sprites, what is 3D | Code-drawn (shapes, effects, HUD), sprites from concept art, 3D models, mix |
| Engine family (tentative) | One family, refined in `game-engine` | Own Canvas 2D + TypeScript, 2D framework (Phaser, PixiJS, Kaplay, Excalibur), Godot web export, Three.js/Babylon.js for 3D, a hosted AI game builder for a throwaway test |
| Asset method per asset class (tentative) | Table per class; refined in `game-art-direction`'s asset plan | Code-drawn / raster concept → sprite / video loop / 3D model / library asset; anything the player customizes → code, rigs or color masks, never one painted image |
| Device classes | Classes in §3.3 (phone, tablet, laptop/desktop) with orientation, input and role; the smallest supported class; the orientation rule. No window sizes: `game-ux-ui` turns the classes into `design/viewports.json` (CSS px, DPR), which every browser check reads | Phone + laptop/desktop, landscape (most action, strategy, tower defense); phone portrait (one-thumb puzzle, runner, idle); add tablet when touch on large screens matters |
| Game text language(s) | BCP 47 tags, first = primary (e.g. `ru`; `en` later) | Default: the language you talk in with the user. `game-writing` copies the primary tag into `text-rules.json`; fonts, line lengths and letter case depend on it |
| Input model | Required vs optional inputs | Touch, mouse, keyboard, gamepad |
| Session length | Minutes per level/run/sitting | From Q6 |
| Pacing rules | See `minimal-game.md` §6 | Per genre |
| Progress persistence | None / local save / account | Local save for multi-level games; accounts need a backend — avoid in v1 |
| Premise | The two sentences | — |
| Violence and tone policy | Weapons, injury, how defeated enemies leave, age range | For broad or brand audiences: no blood; light, energy or metaphor tools; defeated enemies fade, flee or power down |
| Purpose and success metric | From Q4 | — |
| Scope and cut list | S/M/L, levels, rough image count, cut list | — |

Notes:
- **Violence policy and prompts.** Image models often have no negative-prompt field and react to negated words. Hand the policy to art direction as positive phrasing ("defeated creatures dissolve into mist"); keep the "never" list in briefs for humans and build agents.
- **Engine family and asset method are tentative** at this lock. Concept art may start after the Core Lock; mass production of final assets waits until `game-engine` and the asset plan are locked — the source project threw away a long asset list and several pose sets because art came before the engine and method.
- **Smallest device class now, not later.** Cards, plates and HUD designed only for desktop were reworked for phones in the source project; naming the smallest supported class here prevents that.

## How the lock is recorded

1. Concept: every Core Lock row Status → `locked`; header → `Version: 1.0 | Status: locked | Core Lock: D-###`; a change-note row for 1.0.
2. `docs/DECISIONS.md`: one entry (format in `../game-journal/templates/`):
   ```
   ### D-006 — Core Lock of the concept v1.0
   - Why: lock genre, camera, 2D/3D, rendering, devices and input, text language, pacing, premise, purpose and scope before any paid art
   - The user's words: «…verbatim, original language…»
   - Alternatives considered: directions B and C (design/concept-directions.md)
   - Replaces: —
   - Status: active
   ```
3. `docs/STATUS.md`, `## Now` → `Locks` table: `| design/concept.md | 1.0 | GATE-LOCK | D-006 | locked |`. Add a `## Log` entry (newest first) with what changed, files, the `concept_check.py --stage lock` result, what was not checked, and the rollback note.
4. Run `python3 <skill-base>/scripts/concept_check.py --root . design/concept.md --stage lock` — it must print PASS before you report the lock as done.

A yes counts only from the user's own message in chat ("yes", "lock it", "go"). A yes to the directions is not a yes to the lock; another agent's message is never a yes. Full gate behavior: `../game-studio/references/gates.md`.

## Re-lock

When the user changes any locked row:
1. Stop the work that depends on it.
2. Fill `templates/change-impact.md`: every artifact made under the old lock (style frames, sheets, prompts, level data, code, story lines, the lives or resource metaphor), whether it is still valid, and the redo cost.
3. ⛔ `GATE-LOCK` again with the impact table.
4. On yes: bump the major version (1.x → 2.0), add the change note, write a DECISIONS entry with `Replaces: D-###` and mark the old one `replaced by D-###`, update the STATUS Locks row (State `re-locked`), and list every invalid artifact as **stale** in STATUS.
5. Before editing concept.md, keep the old version recoverable: commit if the project uses git; otherwise follow the rollback-without-git procedure of `game-journal`.

Small clarifications that do not change a locked value (a better wording, a typo, an added open question) are a minor version bump (1.0 → 1.1) with a change note, no gate.

## Other genres — what changes

- Narrative: "camera" is the presentation (portraits over backgrounds, first-person scenes); pacing is words per interaction.
- Idle/clicker: progress persistence and offline progress are mandatory lock items; camera is usually flat UI.
- 3D: add "camera control" (fixed / follow / player-orbit) and "target devices for 3D" (phones yes/no) to the lock.
