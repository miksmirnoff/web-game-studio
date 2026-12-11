# Prompt — {{slot:asset}} {{slot:purpose}}

<!-- Skeleton for canon.py build (game-art-direction). Copy it next to the asset's prompts and edit the Prompt
     block for the asset class, keeping the double-brace placeholders; then build the real prompt file with:
     python3 <game-art-direction>/scripts/canon.py build --root . --template <this skeleton> \
       --out art/<class>/<id>/prompts/<purpose>-v<N>.md --family <family> --kind <kind> \
       --set asset=<id> --set purpose="<purpose> v<N>" --set goal="<one line, not sent>" --set format="4:5 full-body frame" \
       --set genre="2D tower-defense" \
       --set subject="..." --set refs="Image 1 is ..., use it only for ..." --set details="..." \
       --set pose="..." --set background="..." --ref "<approved file>|<role>"
     genre — with its dimension, e.g. "2D tower-defense", "3D low-poly runner" (the prompt never hard-codes 2D).
     build fills every slot placeholder from --set, pastes the canon blocks verbatim, fills [slot] words inside
     them from --set, and refuses to leave anything open. A prompt file is never edited after it ran: it is part
     of the generation log. A change means a new version. -->

## Goal

{{slot:goal}}

## Prompt

```prompt
Create a {{slot:format}} of {{slot:subject}} for a {{slot:genre}} browser game. {{slot:refs}} {{canon:era}} {{slot:details}} {{slot:pose}} {{slot:background}} {{canon:camera-characters}} {{canon:style-characters}}
```

## References

- Image 1: `<approved file>` (job <id>) — role: <only the rendering and outlines>  (replaced by build when --ref is given)

## Consistency

<Which approved images go in and why; parent job id; confirm each is on the current canon list.>

## Rules check

- [ ] Opened `game-asset-generation/references/prompting/<family>.md` for this model before writing
- [ ] Starts the way the family file says (Nano Banana, GPT Image: verb, object, purpose, format)
- [ ] Aspect ratio in the text where the family needs it, and set as a parameter
- [ ] Every reference has a role sentence; no superseded image is referenced
- [ ] Exclusions phrased the family's way; nothing from the "never generate" list is requested
- [ ] `canon.py check` passes (canon verbatim)
- [ ] `prompt_lint.py` passes for the family and kind; each warning justified here
- Deviations and their justification (bible rule or decision id): <…>

## Taste check

<Taste rules from docs/TASTE.md that apply to this asset, and the trigger-word result.>

## Parameters

Model: <id> · aspect: <…> · resolution: <…> · count: 1

## Expected cost

<N runs × measured unit price> — spend approval goes through game-asset-generation (GATE-SPEND).

## Notes (not sent)

<Rationale, lore, future plans — kept out of the prompt block.>

## Result

Job id: <…> · file: <…> · verdict: pending | approved | rejected · the user's words: «…»
