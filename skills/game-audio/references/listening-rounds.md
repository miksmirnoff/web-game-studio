# Listening rounds: pilot, family batches, redo, seams

Open this before the pilot (step 4) and before every round. The page builder is `../game-asset-generation/scripts/review_page.py` (owned by `game-asset-generation`); loudness matching and measured labels come from this skill's `scripts/audio_check.py`. Run commands from the game project root; `S` is this skill's `scripts/` folder, `G` is `../game-asset-generation/scripts/`.

## 1. Why a page and not chat

Sound cannot be judged in chat, and listeners pick the louder take unless levels are matched. Generated music arrived 3–6 LU louder than the existing themes in the source project. A structured "Copy choices" export removes transcription errors and the comments turn straight into prompt rules: a handful of pasted choice blocks covered the whole sound set without one misread choice.

## 2. The pilot

- 8–12 sounds spanning every family in the plan and both frequent and key-moment sounds, 4 takes each, plus the anchor theme in 4 variants (its own page or the last items of the same page).
- Example (fictional), Fog Watch pick: `ui.tap`, `ui.buy`, `lantern.place`, `lantern.upgrade`, `beam.shot`, `fog.hit`, `fog.dissolve`, `wave.start`, `gull.ability`, `night.won` + `music.title` (`templates/pilot-jobs.example.json`).
- Cost in the source project: 11 sounds × 4 takes = 164 credits (a few cents). It revealed the user's taste before 100+ sounds were generated blind.

## 3. Building a round page

```bash
S=<this skill>/scripts; G=<this skill>/../game-asset-generation/scripts
# 1. manifest: copy templates/listening-round.example.json to audio/review/<round>.json, one item per sound,
#    current in-game sound as "current" when one exists, takes A-D as variants, repeat for frequent sounds
# 2. loudness-match to the current sound (or to take A, or to a target) and add measured labels
python3 $S/audio_check.py --root . match audio/review/<round>.json -o audio/review/<round>.matched.json --labels
#    music pages: match to the current theme, or --target -17.5 when there is none
# 3. build and open the page (self-contained HTML, works offline)
python3 $G/review_page.py audio/review/<round>.matched.json -o audio/review/<round>.html --open
```

Page rules:
- 15–25 sounds per page, grouped by family; one page per family for the main batch.
- Per item: label and in-game moment, the current sound (if any), takes A–D, `repeat` (×N) for frequent sounds at the real rate (e.g. 6 × 140 ms for taps), a note field for redo.
- Measured labels ("ends: cut", "lead-in 0.6 s", "TP over 0 when matched") are information on the page, never filters: a take labeled "cuts off at the end" and drums the agent had flagged were still the user's picks.
- Never hide a take, never pre-select, never pick for the user. Offer "keep current" whenever a current sound exists (it anchors the comparison even if it is never chosen).
- Rebuilding from the same inputs gives a byte-identical page; never edit the HTML by hand.
- Tell the user, in their language: open the page, listen with headphones or decent speakers at a normal volume, press ×N for frequent sounds, pick or write what to change, press "Copy choices", paste the text into the chat.

## 4. Reading the choices

The pasted block looks like:
```
round: sfx-pilot-r1
ui.tap (Button tap): B
lantern.place (Place a lantern tower): redo — too dull, want it brighter, like glass on stone
night.won (Night won): D — but longer
music.title (Title theme (anchor)): C
```
1. Save it unchanged to `audio/review/<round>-choices.txt` (never re-typed).
2. For each line: picked take → copy the file to `audio/approved/<id>.<ext>` (keep the raw file), set Status `picked <take>` in the plan; redo → Status `redo (note)`; record the user's words verbatim in `gen_log.py update --verdict … --user-words "…"` (owned by `game-asset-generation`).
3. Every redo or reject becomes a TASTE rule (`references/taste-and-prompts.md` §3). Comments attached to a pick ("D — but longer") are rules too.
4. Record acceptance for the round in plan §8 (picked / total).

## 5. Family batches and redo rounds

- After the pilot rules are written: generate the rest by family, 15–25 sounds per page, ≤ 28 takes per launch (queue limit seen on one account; `game-asset-generation` enforces it).
- Paired sounds: second halves only after the first halves are picked, with mirrored prompts; add the reversed picked half as free take E.
- Redo rounds: regenerate only items marked redo, with prompts rewritten from the comment and the ledger; 4 new takes each; repeat until every sound has a pick or a cut.
- Each batch is a new ⛔ GATE-SPEND with its own numbers; relaunching rejected or failed takes beyond the approved batch needs a new yes (21 takes once relaunched without asking were recorded as a mistake).

## 6. Seam pages for music

After loop points are computed and rendered (`references/music-and-loops.md`):
```bash
python3 $S/loop_seam.py --root . seams-manifest audio/loops.json -o audio/review/seams-r1.json
python3 $G/review_page.py audio/review/seams-r1.json --open
```
Each item has a "Loop seam" button: the last 4 s before the loop end, then the jump to the loop start. Ask the user to press it several times per theme and to pick A (inaudible) or redo with a note (click, bump, skipped beat, change of feel). Numbers prove level continuity, not musical sense; in the source project perfect numbers shipped while the seams were still "waiting for the user's ears" — list every unheard seam in plan §9.

## 7. Showing results immediately

The moment a batch is downloaded, build its page and send it (studio rule 6). Do not wait for the next batch, do not describe sounds in words, do not summarize which takes "sound best". If the page cannot open (remote session), send the files with a one-line list and ask the user to open the HTML locally.
