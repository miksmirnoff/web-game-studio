# Consistency: approved-image chains, reference roles, edits, style changes, reverts

Open this before any run that uses references, before any edit, when the user asks to move the style, and when the user prefers an earlier image.

## 1. Chains of approved images

Text-only generation re-rolls face and costume every time. In the source project a tower line-up and a map made without references came out "too toy-like" and off-style; a new kind of character generated from text alone came out "anime", and with an approved hero sheet as style reference it was on-style at once.

- Every asset is a child of an approved parent: style anchor → turnaround sheet → stand frame (sheet as image 1) → frame with item (stand frame + item sheet) → action frame (edited from the item frame). `game-characters`, `game-items` and `game-locations` run these chains; this skill sets the rule.
- Each prompt file has a **Consistency** line: which approved images go in, with which role, and the parent job id.
- Always edit from the latest approved image, never from a rejected or superseded one.
- Alternate states (good/evil, day/night, before/after) are edits of one approved image.
- One model per chain; a model switch starts a new sheet.
- Reference-free runs only for a deliberate new design sheet or a redesign, with the user's yes and the side's style paragraph in the prompt.

## 2. Reference roles

Anything named in a reference role is copied wholesale. "Match its rendering, outlines, shading and proportions" gave a new hero the first hero's body. A four-figure character sheet used as the style reference for a vehicle leaked translucent heads, legs and sneakers into it, and edits could not remove the ghosts.

Role phrases that worked:
- Style only: "Image 1 is used only as a style reference: match its rendering, outlines and shading; the body, face, outfit and colors come only from the description below."
- Pose: two references — the character's own sheet for identity plus the pose source: "Take only the pose from image 2; face, body and outfit from image 1; facing the lower right corner of the image." Check for mirroring.
- Grip: "Image 3 is used only for how the hands hold the item."
- Objects, vehicles, non-humanoid enemies: a **people-free** style reference (an approved object or tower sheet), never a character sheet. If ghosts appear, regenerate with a people-free reference instead of editing.

Never give a style reference the role "proportions". Before each run, list the references and confirm each is approved and current; never pass a superseded image — an old-look sheet passed with new-look text produced a blend that kept the old trousers and frown. The model also copies props from references: inspect frame edges for leaked items.

## 3. Verbatim canon

Canon blocks go into prompts by `scripts/canon.py build` and are verified by `scripts/canon.py check` (see `art-bible-guide.md`); it is the plugin's only canon tool, used by every asset skill. Never retype or summarize them; change only `[slots]`. Diff each new character prompt against its canon; do not invent traits.

## 4. One change per edit

- Each edit makes a single change and ends with "keep everything else exactly the same". Name the signature traits that must survive ("the mouth opens inside the same crooked smile; creases and face shape stay").
- Fix one figure on a multi-view sheet with "change only figure 3; keep the other three figures exactly the same" — this worked first time for headgear that differed between views.
- Chained edits accumulate drift invisible one step at a time: a sheet's background went from neutral gray (237,237,238) to lilac (240,224,247) over five edits. Sample the four corners after each edit and compare with the parent; put the exact background hex in edit prompts; if drift appears, redo from the original, not from the previous edit, or correct white balance in code.
- Edits remove things and change light well; they do not add objects at coordinates (count-sensitive layouts belong in code).

## 5. Style changes: one probe beside the canon

When the user asks to move the style toward something new:
1. Copy the current canon prompt to a new version; change only the style paragraph (a new `style-*-v2` block in a draft section, not in the live block).
2. Run one probe of the same subject and moment (GATE-SPEND via `game-asset-generation`).
3. Show old vs new side by side at full size and at real size (`size_board.py`).
4. ⛔ GATE-STYLE: the user picks old or new.
5. Only if new wins: update the bible (new version, re-lock), mark downstream artifacts stale, then rewrite other prompts.

Freeze the accepted style paragraph until a new one wins; pause dependent batches while the trial runs. In the source project the agent rewrote sheets, style docs, the first batch's prompts and the checklist before testing; the first image (from a 1,270-word prompt) came out "clean vector, nothing like the references", the user reverted, and every change had to be rolled back. A probe would have cost one generation.

Cheaper first: when the user says parts of the game do not match, probe by post-processing (outline tint, glow, vignette as filters on real frames) before any paid regeneration.

## 6. The user's liked image is canon — revert to the prompt that made it

- Every image is stored with the prompt file and parameters that made it (`docs/generation-log.jsonl`, written by `game-asset-generation`'s `gen_log.py`; run `python3 <skill-base>/../game-asset-generation/scripts/gen_log.py --root . list --help` to see its query options).
- When the user points at an older image ("back to this"), look up its prompt version first and continue from that prompt, not from the latest one.
- Never edit a prompt file that has run; a change is a new version.
- Reviewer or agent "improvements" never replace what the user liked; offer them as an A/B option. In the source project a reviewer's readability tweaks (bolder stripes, glasses frames, "glossy" instead of "iridescent") went into later prompt versions; the user sent back an early image and said to return to the original prompts, and three prompt versions were thrown away.
- Keep every take, including ones you judge defective; show original vs redo with credits spent. A cloud the agent called a defect and paid to redo turned out to be the user's favorite take.

## 7. Retry caps (one table for the whole art layer)

| Situation | Cap | Then |
|---|---|---|
| Edit to fix a count or layout (pads, doors, arrows) | 1 failed edit | place the countable elements in code |
| Same defect in the same frame (a pose, a grip, a leg) | 2 attempts | mark "solve in code", accept the concept, move on |
| Design from words (a new shape, a character look) | 2 rejected variants | one sheet with three clearly different variants (A/B/C), or ask the user for a visual target |
| Whole-image convergence (maps, scenes) | 2–3 close results | adapt the code to the picture or overlay elements |
| Content-filter refusal | 1 rephrased retry of the same operation, then 1 with a different approved reference | report; never switch to an approach that loses the approved base |

Changes driven by new feedback from the user do not count toward a cap. Do not launch parallel variants before a single probe passes; in the source project that doubled the cost for no gain.
