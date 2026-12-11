# Map schematic: {{Location name}} (`{{id}}`) — v{{N}}

<!-- Template from the game-locations skill. Save it in the project as
     art/locations/<id>/schematic/README.md. The schematic is shown to the user together with
     the style-frame paragraph at the schematic checkpoint (Locks gate `checkpoint: <id> schematic`),
     before any paid map image. It is generated from the level data, never drawn by hand,
     so it stays in sync with the simulation. Write it in the user's language. Values in double
     braces are fictional examples (Fog Watch): replace them, never copy their content. -->

## 1. What the user approves here

![schematic](schematic.png)

```
{{paste schematic.txt here so it is readable without images}}
```

| Item | Value | Target / why |
|---|---|---|
| Grid | {{15 × 7 cells, 192 px per cell in the art}} | {{21:9 map}} |
| Routes (road cells) | {{north-alley 34; east-alley 24}} | {{30–40 main route: long enough to build a defense}} |
| Entrances | {{2: north alley, east alley}} | {{the market has two ways in on night 3}} |
| Goal | {{harbor lamps}} | — |
| Build pads | {{10}} | {{10: enough choices, not so many that placement stops mattering}} |
| Levers / traps / objectives | {{oil barrels (objective)}} | {{each has a source line}} |
| Stashes, hero start | {{lost lantern; —}} | — |
| Separators | {{canal (water) between lanes 1–2; sea wall between lanes 2–3}} | {{keeps the model from merging lanes}} |
| Cell size at smallest viewport | {{44.5 CSS px at 667×375}} | {{≥ 44 px for touch}} |

Checks (from `scripts/render_schematic.py`): {{PASS, 0 errors, 0 warnings}} — report: `schematic-report.json`.

## 2. Balance notes

- {{Why this length and pad count; which pads cover two lanes; where the trap pays off.}}
- {{What the bots in game-testing should verify later.}}

## 3. Route in words (goes into the map prompt)

{{Describe the road using features the model draws reliably: "The road enters from the north alley at the left edge, runs straight along the top third to the right, turns down, runs back left along the middle, turns down again and runs right along the bottom third to the harbor lamps. A canal separates the top and middle stretches; a low sea wall separates the middle and bottom stretches."}}

## 4. Changes from the previous version

| Version | Change | Why | Decision |
|---|---|---|---|
| v1 | {{first draft}} | — | — |
| v2 | {{east alley 20 → 24 cells}} | {{«user's words»}} | {{D-0xx}} |

Older schematic files move to `art/locations/{{id}}/schematic/old/` with their version number.

## 5. After the art exists

- Overlay: `overlay.png` from `render_schematic.py --overlay <approved map>` — {{data and picture coincide? list cells that differ}}
- Elements the code draws because the art missed them: {{P7 pad ring; lost-lantern marker}}
