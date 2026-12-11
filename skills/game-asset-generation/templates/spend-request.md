# GATE-SPEND message templates

<!-- Chat messages, not files. Write them in the user's language; keep model ids and numbers as they are.
     Use the AskUserQuestion tool when available: one question, options, one marked (Recommended).
     Record the answer verbatim in docs/BUDGET.md → Approvals and, for a new cap, in docs/DECISIONS.md. -->

## 1. Probe (one job)

⛔ GATE-SPEND — probe
- Provider and model: <provider> · <model id> (<resolution / duration / quality>)
- Job: 1 × <what: e.g. stand frame of Maren from the approved sheet>
- What it tests: <style match / real price / reference upload / model id / duration>
- Price: <unknown until the first charge | ≈ N credits from a probe on <date>> · balance now: <B | n/a — billed per token: cost = usage × the dated price>
- After it: I show the result here at once and write the real price into BUDGET.

(a) Run the probe (Recommended) (b) Change the prompt first (c) Not now

## 2. Batch

⛔ GATE-SPEND — batch "<batch id>"
Unit price from the probe on <date>: <N> credits per <image / take / clip> (<model>, <settings>). Balance now: <B> (per-token providers: "n/a", cost from the response's usage). Project cap: <C> (spent so far <S>).

| Option | Jobs | Credits | ≈ money | Review time | Fits |
|---|---|---|---|---|---|
| A — <e.g. 6 fog creatures × 2 takes> (Recommended) | 12 | ≈ 24 (up to 48 with retries) | ≈ $<x> | ~10 min | yes |
| B — <e.g. 6 × 1 take> | 6 | ≈ 12 | ≈ $<x> | ~5 min | yes |
| C — <e.g. slice set only> | <n> | <n> | <n> | <n> | yes |

- Retry policy: jobs the provider does not charge (server errors, filter refusals, queue rejections) are re-run inside this cap; rejected takes are not re-run without asking.
- Concept-only vs final: <which>.
- Stop rules: any API or upload error, two failures in a row, or the cap → I stop and report.
- I will show: <each image inline as it arrives | a contact sheet after the batch | a review page>.

Reply with the option (and a cap if different), e.g. "A, up to 30 credits".

## 3. Re-run beyond the batch

⛔ GATE-SPEND — re-run
Batch "<id>" finished: launched <L>, ok <O>, failed <F> (charged: <yes/no>), rejected by you <R>.
Re-running <what> costs ≈ <N> credits (balance <B>). (a) Re-run <list> (Recommended: <why>) (b) Keep what we have (c) Change the prompt first

## 4. Report line after any run

Spent <N> credits (≈ $<x>) of cap <C>; balance <B>; ran <J>, failed <F> (not charged), refused <R>; not run: <…>. Results: <inline / contact sheet path / review page path>.

## Example (fictional — never copy into the user's documents)

⛔ GATE-SPEND — batch "fog-creatures-r1"
Unit price from today's probe: 2 credits per image (Nano Banana Pro, job type nano_banana_2, 2k, 4:5). Balance now: 122. Project cap: 300 (spent 28).

| Option | Jobs | Credits | ≈ money | Review time | Fits |
|---|---|---|---|---|---|
| A — 6 fog creatures × 2 takes (Recommended: two takes usually give one keeper) | 12 | ≈ 24 (≤ 48) | ≈ $1–2 | ~10 min | yes |
| B — 6 × 1 take | 6 | ≈ 12 (≤ 24) | < $1 | ~5 min | yes |

Retries of uncharged failures inside the cap; rejected takes need a new yes. Concept art only; the battle sprites are drawn in code. I will show a contact sheet and each creature at 36 px and 100 px.
