# Prompt — {{slot:asset}} {{slot:purpose}}

<!-- Skeleton for canon.py build (owned by game-art-direction). Build the real prompt file with:
     python3 <skill-base>/../game-art-direction/scripts/canon.py build --root . \
       --template <skill-base>/templates/map-prompt.md --out art/locations/<id>/prompts/map-v<N>.md \
       --family <family> --kind generate --set asset=<id> --set purpose="map v<N>" --set goal="..." \
       --set world="..." --set route="..." --set separators="..." --set props="..." \
       --set empty_zones="..." --set exclusions="..." --set aspect="21:9" \
       --set code_drawn="..." --ref "<approved anchor>|style and palette"
     The canon blocks (era, map camera, background style, the location's setting block) are pasted
     verbatim from design/art-bible.md and design/locations/<id>.md. Every slot must be filled; build
     refuses to leave one open. `route` describes the play space in drawable words. Path maps (tower
     defense, lane games), example (fictional): "The road is visible along its whole length from each
     entrance to the goal; roofs, awnings and trees never cover it, and buildings on the near side of
     the road are low. The road is the darkest, calmest surface, plain and even in tone. Light round
     stone platforms with a clear ring stand beside the road at the build spots." Other genres: the
     platforms, lanes or board edges the level data needs, at the same contrast rules
     (references/genre-notes.md). For a cutscene or screen background, replace the camera-maps include
     with the camera phrase that matches the sprites placed on it (see references/scenes-and-cutscenes.md)
     and drop the route slot (it holds the visibility and board lines). Never edit a prompt file after it ran:
     write v<N+1>. -->

## Goal

{{slot:goal}}

## Prompt

```prompt
Create one wide painted game map of {{slot:world}} for a 2D browser game. {{canon:{{slot:asset}}-setting}} {{canon:era}} {{canon:camera-maps}} {{slot:route}} {{slot:separators}} Margins are darker, cooler and lower in contrast. {{slot:props}} {{slot:empty_zones}} {{slot:exclusions}} {{canon:style-backgrounds}} Aspect ratio {{slot:aspect}}.
```

## References

- Image 1: `<approved anchor: style frame or neighboring approved map>` — role: style and palette (replaced by build when --ref is given)

## Consistency

<Which approved images go in and why; parent job id; the schematic version this map follows (`<id> schematic vN`).>

## Drawn by code (not in the prompt)

{{slot:code_drawn}}

## Rules check

- [ ] Opened `../game-asset-generation/references/prompting/<family>.md` for the chosen model before writing
- [ ] `canon.py check` passes; `prompt_lint.py` passes for the family; each warning justified here
- [ ] Every prop has its era version; nothing from "Drawn by code" is requested
- Deviations and their justification: <…>

## Taste check

<Rules from docs/TASTE.md (Art) that apply to this place.>

## Parameters

Model: <id> · aspect: <…> · resolution: <…> · count: 1

## Expected cost

<1 run planned, cap 3 × measured unit price> — GATE-SPEND through game-asset-generation.

## Notes (not sent)

<Why this place looks this way; story notes.>

## After the run — verification (fill before showing the user)

- Path traced from every entrance to the goal: <clear / hidden at …>
- Counts vs schematic: pads <n/N>, entrances <n/N>, props <…>
- Era check ("would a stranger date this image to the game's era?"): <…>
- Logic pass (stairs to nowhere, carried-over props, impossible geometry): <…>
- Recurring artifacts from the art bible's list: <none / …>
- Result: <show as is | overlay missing pads in code | one edit (remove or light only) | regenerate>

## Result

Job id: <…> · file: <…> · verdict: pending | approved | rejected · the user's words: «…»
