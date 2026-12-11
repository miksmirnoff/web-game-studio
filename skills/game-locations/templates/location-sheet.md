# Location: {{Location name}} (`{{id}}`)

<!-- Template from the game-locations skill. Create design/locations/<id>.md from it (if the file
     exists, update it in place; never overwrite the user's content). Write it in the user's language;
     keep the canon block and model prompts (in art/locations/<id>/prompts/) in English.
     Values in double braces are placeholders; "Example (fictional)" values come from the plugin's
     made-up game Fog Watch: replace them, never copy their content. Delete the sections that do
     not apply to this kind. -->

- **Kind:** {{map | cutscene background | screen background | living background | level (platformer / puzzle / runner / 3D)}}
- **Status:** {{schematic → style frame → schematic locked (checkpoint) → generated → approved art → overlaid in code → in build}}
- **Version:** {{v1}} — the level data and schematic version this sheet describes
- **Used by (readers):** {{battle 3; title screen; cutscenes 3, 5; ending}} — every screen that shows this place
- **Decisions:** {{D-014 schematic approved; D-016 style frame approved}}

## 1. Setting sentence

One or two sentences in English: era and technology level, place type, time of day, mood. The map and scene prompts insert this block verbatim through `../game-art-direction/scripts/canon.py`, so keep the fence name `canon <id>-setting` (with this location's id).

```canon {{id}}-setting
{{Setting sentence.}}
```

Example (fictional): "The Saltmere fish market at night in the 1950s: old stone stalls under canvas awnings, gas lamps on iron posts, oil barrels and crates on wet cobbles, sea fog rolling in from the harbor."

## 2. Story role

- **Story beat it serves:** {{from design/story.md, e.g. "Night 3: the fog comes in from two alleys"}}
- **What changed here since the player last saw it:** {{e.g. "market abandoned, nets hung to dry"}}
- **Local character tied to this place (if any):** {{e.g. "the fishmonger whose oil barrels are at stake"}}

## 3. Elements and why each exists here

Every element needs a source line from the concept or story. No source → drop it. After a setting change, re-mark every row.

| Element | Kind | Source line (concept / story / mechanic) | Fits here? (fits / replace / remove) | Era version (how it looks in this world) |
|---|---|---|---|---|
| {{oil-barrels}} | objective | {{story: the fishmonger asks to save his stalls and oil barrels}} | fits | {{riveted iron barrels with painted bands, left blank}} |
| {{lost-lantern}} | stash | {{concept: one lost lantern hidden on every map}} | fits | {{a dented brass hurricane lamp}} |
| {{harbor-lamps}} | goal | {{concept: the lives}} | fits | {{cast-iron harbor lamps with amber glass}} |

## 4. Gameplay layout (maps and levels only)

- Level data: `{{design/locations/<id>.level.json}}` (later the game's own data file: `{{game/src/data/levels/<id>.json}}`)
- Schematic: `art/locations/{{id}}/schematic/schematic.png` + `schematic-report.json` (from `scripts/render_schematic.py`)
- Routes and road cells: {{north-alley 34, east-alley 24}} · Pads: {{10}} · Entrances: {{2}} · Goal: {{harbor lamps}}
- Separators between road stretches: {{market canal (water), low sea wall}}
- Smallest viewport and cell size there: {{667×375 → 44.5 CSS px per cell}}

## 5. Camera and framing

- **Camera phrase:** {{e.g. "top-down at about 60°, orthographic, no rotation, roads run along the frame's horizontals and verticals"}}
- **Aspect and size:** {{21:9, about 3100 px wide at 2k}}
- **Matches the sprites placed on it:** {{map sprites are drawn top-down at 60° → yes}}
- **Text / portrait zone (scenes):** {{bottom third kept calm}}

## 6. Drawn by code, not by the image model

{{lighthouse beam; fog overlay; pad rings; UI windows; logos}} — keep these out of every prompt and leave empty zones for them: {{sky above the lighthouse; bottom third}}.

## 7. Style frame (maps: approved together with the schematic at its checkpoint; images of a new class also pass GATE-STYLE)

- Contrast vs characters: {{board softer, darker and lower contrast than units; no outlines on the board}}
- Road: {{darkest, calmest surface; no pattern, no glints; same tone on bridges}}
- Pads: {{light stone circles with a clear teal ring}}
- Palette: {{see design/art-bible.md, map layer}}
- Include: {{stalls, crates, nets, canal}} · Avoid: {{people, text, signs with letters, period-only objects}}
- Time of day and light: {{night, warm lamps, cold fog}}

## 8. Derived states (scenes) and transitions

| State | Derived from | Edit (one change per edit) | Status |
|---|---|---|---|
| {{night}} | master | — | {{approved}} |
| {{dawn, fog lifted}} | night master | {{change light to dawn; remove fog}} | {{pending}} |
| {{defeat}} | night master | {{remove the robot gull and the victory props}} | {{pending}} |

Transitions between different framings of this place: {{hard cut or flash, never a crossfade}}.

## 9. Must-keep story elements (for every upscale or redo)

- {{the dark fog bank over the pier}}
- {{the lighthouse on the right edge}}

## 10. Living background (if animated)

Spec: `design/locations/{{id}}.living.json` (format: `templates/living-scene.example.json`), audited with `scripts/scene_audit.py`. Method: {{code scene | video loop}} — why: {{...}}.

## 11. Files and takes

| File | What | Job id | Cost | Verdict | The user's pick and words |
|---|---|---|---|---|---|
| `art/locations/{{id}}/raw/{{map-v1-a.png}}` | {{first map run}} | {{job}} | {{2 credits}} | {{rejected: pads 8/10}} | {{«...»}} |

The generation log (`docs/generation-log.jsonl`) is the full record; this table lists the takes that matter for this place.

## 12. Accepted exceptions

- {{e.g. "pad P7 drawn by code, not in the art — accepted D-017"}}

## 13. Open questions for the user

1. {{question}} — recommendation: {{...}}
