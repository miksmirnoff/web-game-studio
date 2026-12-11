# Icon checklist — <icon family> v<N>

> Copy to `art/items/_icons/<family>/review/checklist-v<N>.md` for every icon sheet. Fill every line before showing the sheet as "ready"; attach the strip and the slot screenshots.
> Sizes: card ≥ 64 px (concept art), mid 25–63 px (the user decides), HUD ≤ 24 px (code glyphs by default).

## Before generation

- [ ] Every icon in the family has a row in `design/items/index.md` and a slot in `design/items/ui-slots.md` with its rendered size at the smallest viewport.
- [ ] Each slot's size class is decided: concept art, code glyph, or the user's decision recorded (D-<nnn>).
- [ ] Image 1 of the prompt is an approved sheet of the objects the icons show (item sheet, tower family sheet) with the role "use it only for shapes, materials and colors".
- [ ] The model's guide (`../game-asset-generation/references/prompting/<family>.md`) was open before writing; the prompt was built with `../game-art-direction/scripts/canon.py build --kind item` from `templates/prompts/icon-sheet.txt`; `canon.py check`, `prompt_lint.py` and `item_check.py words` show no errors.
- [ ] One compact object per icon, in one row (or a grid), with clear space between icons; frames, badges, rings, numbers, lock and selection states are left to code.
- [ ] GATE-SPEND passed (runs × unit price from the probe, retry policy stated). Expect 1–2 runs per family. First icon family: GATE-STYLE passed too.

## Sheet review (full size)

- [ ] Count matches the request; no extra or merged icons.
- [ ] No bits of neighboring objects leaking into an icon, no rings or halos around icons, no text, letters or numbers.
- [ ] Same line weight, light direction and palette across the family; matches the approved source sheet.
- [ ] Each icon shows the same object as its approved concept (shape, materials, colors).
- [ ] The background is flat and even (the cut needs it).

## Cut

- [ ] sha256 of the accepted sheet recorded in the item file (`icon_split.py hash`).
- [ ] `icon_split.py split --root . <sheet> --out art/items/_icons/<family>/cut-v<N> --names <ids> --expect <N> --expect-sha256 <hash>` exit 0; `split.json` kept next to the cut-outs.
- [ ] Holes: rings are open, light bevels are not punched out (tune `--hole-area`; icons with big inner gaps needed 10,000 px instead of 2,500).

## Readability at size

- [ ] Strip built: `python3 <game-items base>/../game-asset-generation/scripts/contact_sheet.py strip --root . art/items/_review/<family>-strip-v<N>.png art/items/_icons/<family>/cut-v<N> --heights 24,32,48,64 --grounds "<light UI ground>,<dark UI ground>"` and the same with `--dpr 2`; opened inline for the user.
- [ ] At 24 px each icon is recognizable by silhouette alone; at 32–48 px the main parts read; no detail thinner than about 2 px at the smallest size.
- [ ] Icons differ by shape, not only by color (color-vision check: compare in grayscale).
- [ ] Dark thin parts do not vanish on the dark ground; light parts do not vanish on the light ground.
- [ ] Icons placed into their real slots (screenshot at the smallest viewport and on desktop) and shown to the user with a recommendation.

## After approval

- [ ] Verdicts and the user's words in `docs/generation-log.jsonl` and the item files; rejected takes kept in `superseded/`, never deleted.
- [ ] `design/items/ui-slots.md` updated (current source → concept); slot contact sheet rebuilt.
- [ ] Hand-off note for `game-build`: cut-out folder, `split.json` parameters, export size and format (e.g. webp about 720 px, under 100 KB per icon in one project).
