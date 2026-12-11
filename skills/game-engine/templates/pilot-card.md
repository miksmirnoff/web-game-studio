# Engine pilot — {{stack}} — {{YYYY-MM-DD}}

> Save as `reviews/YYYY-MM-DD_engine-pilot.md`. A pilot is a gray-box of the core loop in the top candidate, inside a fixed time box, that answers one question. It is not the vertical slice: no final art, no story, no polish. Throw the code away or keep it as the slice's skeleton — decide at the end, not before.

## 1. Before starting (show this card to the user)

| Item | Value |
|---|---|
| Question (one) | {{e.g. "Can the core loop run at 60 fps on the weakest phone, with the simulation headless in Node?"}} |
| Candidate | {{engine + version}} — runner-up: {{…}} |
| Time box | {{e.g. 1 working day of agent time; stop at the box even if unfinished}} |
| Scope | {{one screen; shapes only; the core loop end to end: e.g. place 2 tower types on pads, 1 wave of 8 enemies, win/lose}} |
| Installs needed | {{package, version, license, size, dev-only or shipped — ✅ CHECKPOINT before installing}} |
| Agents | {{1 builder agent (+1 reviewer); >3 parallel agents needs ⛔ GATE-WAVE}} |
| Pass criteria | {{see §2, fixed now}} |

## 2. Pass criteria (measured, not felt)

| Criterion | Target | Measured | Pass? |
|---|---|---|---|
| Core loop playable end to end | win and lose reachable | {{…}} | |
| Simulation runs headless | `sim_determinism.mjs` PASS, 3 seeds × 2 bots | {{…}} | |
| Banned calls in sim/data | `sim_guard.py` 0 hits | {{…}} | |
| Debug contract | `__game.ready`, `goto`, `state`, `data-game-ready="1"` work | {{…}} | |
| Bundle weight (gray-box) | ≤ {{MB}} compressed | {{…}} | |
| Frame time p90, desktop | ≤ {{18}} ms (about 18 ms; see `../game-performance/references/budgets.md`) | {{…}} | |
| Frame time p90, weakest phone | ≤ {{33}} ms | {{… or "not measured"}} | |
| Runs on WebKit/Safari | no console errors | {{…}} | |
| Time used | ≤ time box | {{…}} | |

## 3. Result

- **Played by the user:** {{yes/no}} — the user's words: «{{verbatim}}»
- **Verdict:** {{choose this stack | try the runner-up | change requirements (⛔ GATE-LOCK re-lock)}}
- **Keep the code?** {{keep as slice skeleton / throw away}}
- **Not checked:** {{e.g. real iPhone, audio}}
