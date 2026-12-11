# Spend protocol: probe → price → estimate → batch → reconcile

Open this before the first paid run of a session and before every batch. Paths are relative to the skill's base directory. It is the one protocol for image, video, audio and 3D jobs on every provider. Gate wording and how to record a yes live in `../game-studio/references/gates.md`; caps per provider live in `docs/BUDGET.md` (format: `../game-journal/templates/BUDGET.md`).

## 1. Why a protocol

In the source project (a small 2D browser game, every asset generated) money was lost in the same few ways:
- a paid job was created, the runner crashed before it saved the id, and the result was paid for twice (twice);
- a price taken from a provider estimator was wrong in both directions: 1.6× too high for sound effects, ~8% too low for music;
- 21 rejected takes were relaunched without asking;
- a batch of 80 audio takes hit the account queue: only 59 started;
- a pay-as-you-go plan stopped hard at its monthly cap ("insufficient funds") halfway through a batch: 4 of 28 started;
- a first full asset list (several hundred images, an estimate about 1.7× the balance) did not fit, and then the build method changed and most of it became obsolete.

Each step below exists because of one of these.

## 2. Before any money moves

1. **Core Lock recorded?** Read `docs/STATUS.md` → `Locks`. Concept art may start after `GATE-LOCK`. Mass production of final assets waits until `game-engine` and the asset plan (`design/asset-plan.md`) are locked. If the lock is missing, say so and offer the earlier skill.
2. **Style lock recorded?** A batch in a new style or asset class needs `GATE-STYLE` (owned by `game-art-direction`). A probe or a style frame does not.
3. **Budget known?** Read `docs/BUDGET.md`: the user's accounts, cap per provider and per batch, retry policy (agreed once at kickoff). If the provider you need has no cap, ask for that cap only (one recommended amount, two alternatives) and record it there; never re-ask the whole budget.
4. **Provider set up?** Run the adapter's setup check (`references/providers/<provider>.md`). Read the account balance now and keep the number.

## 3. The probe (one job)

⛔ GATE-SPEND (probe): provider, model, one job, what it tests (style, price, references, model id), "unit price unknown until the first charge" (or the price from a probe less than ~4 weeks old on this account), balance now.

Run it, then:
- Read the **real price** = balance before − balance after, or the provider's transaction log. Never only the estimator: one CLI's cost command hung and never answered; one audio estimator was off by 1.6×.
- Read the **true model id** from the job record (one gallery labeled a premium model with a cheaper model's name).
- Check the output: pixel size and aspect ratio, alpha channel when you asked for transparency (a drawn checkerboard is not transparency), duration for audio and video.
- Log it (`scripts/gen_log.py add`, see `references/generation-log.md`) and **show it** (see `references/showing-and-review.md`).
- Write the measured price with the date into `docs/BUDGET.md` and, when it differs from the adapter's table, say so in one line.

Re-probe when the model, resolution, duration or plan changes, or when the price is older than a few weeks.

## 4. The estimate

```
total = jobs × measured unit price × retry factor
```
- Retry factor: ×1.2–1.3 for routine sets (icons, portraits from an approved sheet, SFX after the taste rules exist); ×2 for new designs, poses and anything the model has not drawn yet (observed: about 2 runs per accepted pose or new design).
- Audio: SFX are billed per **requested** second, each take billed in whole credits (the runner rounds each take up, so its estimate runs slightly high); music per **delivered** second (it can come out shorter or longer than asked). `scripts/elevenlabs_batch.py --dry-run` does this arithmetic.
- Video: price per clip by duration and mode (`references/providers/higgsfield.md`). One video job can cost what 40 images cost.
- Compare the total with the balance left and the project cap. If it does not fit: show the cut options (fewer takes, fewer items, lower resolution, slice set only) instead of asking for more money.

## 5. The batch

⛔ GATE-SPEND (batch): an options table and one recommendation. Template: `templates/spend-request.md`.

| Option | Jobs | Credits | ≈ money | Review time it creates | Fits balance |
|---|---|---|---|---|---|

Say in the same message: unit price (from the probe, with its date), retry policy, balance after, what is concept-only and what is final, and how results will be shown.

**Retry policy (state it in the question; one rule for all providers):**
- A job the provider did **not** charge (server-side failure, content-filter refusal, queue rejection) may be re-run inside the approved cap without a new question.
- Anything that adds spend beyond the approved batch — re-running rejected takes, a redo the user did not ask for, more takes — needs a new yes with its cost.
- A request that names the action and amount ("make 4 portraits", "spend up to 12 dollars on music") is the yes for that action only.

## 6. Running

- **Sequential**, one job at a time, or in small groups below the provider's queue (audio: ≤ 28 takes per call against a queue of ~50). No parallel variants before a single probe of that prompt passed: in the source project that doubled cost for nothing.
- **Job id first.** Create the job without waiting, write the id to the log (`gen_log.py add --status started`), then poll or wait in a separate step. Parse the create response defensively: one CLI returned the id as a bare string instead of an object, and the runner crashed after the provider had already charged. If a session dies, fetch the job by id; never re-create it.
- **Download at once.** Signed result links expire (about two hours on one audio provider). Save to `art/<class>/<id>/raw/` or `audio/raw/<batch>/`, never over an existing file.
- **Re-read the balance** after each job when it is cheap to do (the audio runner does it per take), otherwise about every 10 jobs. Record unexplained differences; spending on the same account from another tool makes the local log disagree.
- **Delegate noisy polling** to a cheaper helper with a closed procedure (`templates/helper-procedure.md`) when status payloads are large (one provider: ~1,000 tokens per status). Ids and spend still come from scripts, never from the helper's prose: helpers retyping logs got three ids wrong and summed 88 credits as 70.

## 7. Stop rules

Stop the batch and report (verdict first, what ran, what did not, what was charged) when:
- **any API or upload error** that is not a known free server-side failure: HTTP 4xx (auth, validation, quota, rate limit), an upload error (one provider answered HTTP 520 "failed to PUT media bytes" on a reference upload: no job, no charge — do not loop), a network error (the charge is unknown: read the balance and the provider's history before anything else);
- **two consecutive failures** of any kind;
- **quota or "insufficient funds"**: give the exact shortfall in one line; only the user changes the plan (the plan itself is not a gate, see `../game-studio/references/gates.md` §4);
- the next job would pass the **cap**;
- the balance moved more than the jobs explain.

Never retry in a loop. After a network error on an update call, read the state first: one provider applied a change and still returned an error.

## 8. Retry caps per situation (one table for all asset skills)

| Situation | Cap | Then |
|---|---|---|
| Edit to fix a count or layout (pads, doors, fingers) | 1 failed edit | Draw the countable elements in code over the image |
| The same defect in the same frame (a pose, a grip, a facing) | 2 attempts | Mark "solve in code", list the frame as concept-only, move on |
| A design from words that misses (a ship reads as a shark, then a submarine) | 2 rejected designs | Ask the user for a visual target (screenshot, sketch, photo); describe it in words; never upload a third-party image |
| Whole-image regenerations converging on a target (a map) | 2–3 close results | Overlay the rest in code or ask for a visual target |
| Content-filter refusal | 1 rephrased retry of the same operation | Try another approved reference; then ask (see `references/prompt-craft.md` §7) |
| Server-side failure, not charged | Re-run inside the cap, one or two at a time | Two in a row → stop rule |

Changes driven by new feedback from the user do not count toward these caps: a fog creature that took 4–9 runs while the user refined it is normal.

## 9. Reconcile and report

After every batch:
1. `python3 <skill-base>/scripts/gen_log.py summary --root . --by provider,model --since <today>` and the balance delta. If they differ, say by how much and why (estimate vs charge, another tool on the same account).
2. One report line: "Spent N credits (≈ $X) of cap C; balance B; ran J, failed F (not charged), refused R; not run: …".
3. Append the batch row to `docs/BUDGET.md` → Approvals / Running totals (paste the summary output with the time; never type totals).
4. Show the results (contact sheet or review page) and ask for verdicts.

## 10. Plans and licenses are not gates

Which plan or tier the user pays for is the user's business. When a plan blocks a task (a trial plan refused CLI generation; a connector could make sound effects but not music; a plan stops at its quota), state the fact in one line with its source and the options, and let the user decide. Do not analyze tiers or terms. At release, `gen_log.py provenance` exports the facts per shipped asset (provider, model, date, job id) so the user can answer license questions later.
