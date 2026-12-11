# Cutscene and screen backgrounds

Open this for cutscene backgrounds (and open `../game-asset-generation/references/prompting/<family>.md` before writing any scene prompt), title and menu backgrounds, a between-battles base, victory and defeat screens. The cutscene list comes from `design/story.md` (`game-story`); dialogue comes from `game-writing`.

## 1. Few backgrounds, reused under speaker portraits

Plan cutscenes as speaker portraits (from `game-characters`) over a small set of backgrounds. Each extra background is a generation, a style check, a text-zone check and possibly a living-scene audit. Example (fictional): Fog Watch's 8 scenes over 6 nights use five backgrounds — `harbor-dusk`, `lighthouse-room`, `pier-night`, `town-night`, `harbor-dawn` — and `harbor-dawn` is an edit of `harbor-dusk`. Copy the method, never the content.

Ask per scene card: does this beat need a new place, or a new state of a known place? Prefer the state.

## 2. Scene card (in the location sheet, `templates/location-sheet.md` §2, §5, §8)

- Mood.
- Who is in frame and why — the emotional logic (see §4).
- Where exactly it happens and what changed there since the player last saw it.
- Elements drawn or animated by code; empty zones for them.
- Text and portrait zone (for example the bottom third kept calm).
- Camera matched to the sprites placed on it (§5).
- The master it derives from and its derived states.
- Transitions in and out.
- Must-keep story elements for every redo.

## 3. Master and derived states

1. Generate the master once and approve it.
2. Derive each state by an edit of the master with one change per edit: night → dawn light; fog bank removed; a broken window repaired; victory props added.
3. Make win and loss endings mirror each other so the outcome reads at a glance. For the loss version remove the helper and the props tied to victory.
4. Reserve the text zone in the master so every derived state keeps it.
5. Keep selectable heroes out of shared scenes, so one image serves every hero choice; per-hero scenes multiply art by the roster size.

## 4. Compose around emotional logic, in a specific place

- Decide who should be present emotionally. A defeat screen proposed as a mirror of the victory screen with the helper peeking in was rejected: the villain won, so the helper and the crate had to go.
- Put the scene in a specific, story-relevant place. An empty generic hall read as a placeholder.
- Avoid nonsense geometry: windows hanging in a dawn sky were replaced by a plain golden dawn.

## 5. Match the camera to the sprite on the background

Before prompting a screen background, write down which character asset and view sits on it. A between-battles base drawn in isometric, and a version with a screen on the back wall, were rejected; an eye-level front view with a panoramic window was accepted because the hero sprite placed there is a three-quarter view. Eye level for portrait-style sprites; elevated for map sprites. (Based on one screen in the source project: a strong default, not a law.)

## 6. Scale, foreground junk and where text lands

- Compare figure height with doors and furniture. A villain standing too far back looked disproportionately tall.
- Look for flat gray bands or stray objects along the bottom edge.
- After any composition change, overlay the dialogue box layout on the new image at desktop and phone crops: after moving the villain forward, his feet landed where his dialogue line sits. Check it in the build, not only in the image.

## 7. Transitions

- Between a live scene and a still of a different framing of the same place: hard cut or a short flash, never a crossfade. A 0.6 s crossfade from a live dawn scene into a still of another framing showed a double image with a painted, frozen train that contradicted the moving one.
- Scan stills for objects that are animated elsewhere (vehicles, boats, beams) and remove them by edit (a paid retouch only after approval).
- Do not restart a live scene at t = 0 after a transition; read the shared clock (`references/living-backgrounds.md`).

## 8. One style across arenas, cutscenes and UI

Cutscene concepts with near-black outlines and hatching next to code-painted arenas without outlines made the game feel stitched together. The agent first compared only with the arenas and missed "and the UI"; its report quoted the art canon against the UI canon.

- Specify line color and weight and shading per layer (arena, cutscene, UI) in the art bible before producing backgrounds.
- When the user names several surfaces, check each one against its own rules and answer each separately.
- Fix a mismatch by probing two options on two representative frames, shown side by side at the same scale with the arena and a UI screen:
  - Option A, cheap code-side fix: outline in a dark tone of the local color instead of black, soft glow, vignette. Before/after crops on two frames.
  - Option B, paid regeneration: cost estimate and the hand markup it would invalidate (traced animation paths, masks).
- Decide any regeneration before hand markup ("otherwise the markup is done twice"). The user in the source project chose "soften by code".
- Name every deviation from the option chosen in the report.

## 9. Concept art in UI slots

Where a menu, card or dialog shows a place (level select, chapter cards), use the approved location art, cropped per image, instead of a code-drawn stand-in. Inventory the slots with `game-ux-ui`; crops are computed per image by `../game-build/scripts/asset_crop.py` (owned by `game-build`).

## 10. Genre notes

- **Narrative / visual novel**: backgrounds are the main asset. Same rules, more weight on §1 (reuse) and §5 (eye-level camera matched to standing sprites); plan time-of-day states as edits from day one.
- **Platformer / runner**: "cutscene backgrounds" are often the level's parallax layers reused behind dialogue; keep the dialogue zone out of the gameplay band.
- **3D**: cutscenes are camera shots in the scene; backgrounds become skyboxes or matte paintings behind the playable area; the same era and code-drawn rules apply to their prompts.
