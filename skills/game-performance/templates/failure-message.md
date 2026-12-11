<!-- Player-facing message for an unrecoverable device-side failure (graphics loss).
     The user owns the wording: show this draft, ask "show it every time?", record the answer in DECISIONS.
     This is the draft sheet. The approved copy and behavior are recorded in design/ui-spec.md §15 (game-ux-ui);
     the final strings go to design/script/ through game-writing (in the game's target languages);
     the game's gpuLost(reason) handler passes them to showLossMessage() from gpu_watchdog.js.
     The example is fictional (Fog Watch) — never ship it as written. -->

# Failure message — graphics lost

| Field | Draft | Rules |
|---|---|---|
| Title | <e.g. "Oops — the picture is gone"> | Short; the user picks the tone (a casual title is fine) |
| Likely cause | <"The game may be using too much memory on this device."> | Hedged: we do not know for sure |
| Tip 1 | <"Close other browser tabs."> | Imperative, one line each, 2–3 tips |
| Tip 2 | <"Close apps that use a lot of memory."> | |
| Tip 3 | <"On a phone, try a laptop or computer."> | |
| Repeat line (optional) | <"It happened again — closing other tabs usually helps."> | Shown when it repeats within ~30 s |
| Consequence | <"The night will start again from the first wave."> | Say what the player loses, plainly |
| Button | <"Reload"> | One button; it returns the player to the same level or the hub |

## Behavior (fill in and confirm with the user)

- Shown: <every time | once per session> (the source project's user chose every time)
- Paused while shown: game loop, audio (also after a tab switch), all input to the game beneath
- Reload returns to: <the same level from its start | the hub> within ~20 s of the reload; otherwise the title
- Not used: silent automatic reload
- Decision: D-0xx — «<the user's words>»
