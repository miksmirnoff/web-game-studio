# Agents, budget and the machine

How to spend the four scarce things of an agent-made game: the user's money (provider credits), the user's usage limits (model tokens), the user's machine, and the user's review time. Read before any paid run, any parallel-agent wave, any long automated run, and at kickoff when the budget is agreed.

## 1. Agree the budget at kickoff

Ask once, in the kickoff batch (`kickoff.md` §2), and write the answers into `docs/BUDGET.md` with a decision id. Stage skills never ask again: they read BUDGET, ask `GATE-SPEND` per run, and ask for a cap only when BUDGET has none for the provider they need.

1. **Accounts and keys** — which providers the user already has (images/video: Higgsfield, OpenAI, Google, fal.ai, Replicate, local; audio: ElevenLabs, other, none). Defaults follow what the user has; with nothing, recommend Higgsfield for images and video and ElevenLabs for audio and name the alternatives. Record where each key lives, never its value.
2. **Money caps per provider** — from the user's stated budget, never above it; in the provider's unit plus money "as of <month year> — verify", e.g. "Higgsfield up to 250 credits ≈ $X", "ElevenLabs up to $15". A named ceiling is a hard cap. A budget of about zero means the free route per asset type (`kickoff.md` §2), not a paid default.
3. **Retry policy** — failures the provider does not charge may be retried inside an approved batch; rejected or charged failures are re-run only with a new yes (or if the user said so in the cap).
4. **Usage-limit share** — how much of the weekly usage limit this project may use, and how much must stay free for the user's other work; the same for the scarcest model if the plan has a separate limit. Default (kickoff question 5a, asked as "I recommend … — ok?"; users billed per API call get a money cap instead): up to ~50% of the weekly limit and up to 3 helpers; a user may choose more (e.g. 70% and 5 helpers).
5. **Parallel agents** — comfort with helper agents (none / up to 3 / up to 5) and with long automated runs (overnight checks, multi-hour release gates).
6. **Machine** — calls on this machine? laptop on battery? may browser checks run while the user works?

Plans and tiers are not part of the question: which plan the user pays for is the user's business (see `gates.md` §4).

`docs/BUDGET.md` keeps: accounts and keys (locations only), caps per provider, usage caps and reserve, the model and effort routing table, machine notes, approvals, and a ledger of waves (estimate → actual → why different). Running money totals come from `python3 <base>/../game-asset-generation/scripts/gen_log.py --root . summary` (owned by `game-asset-generation`), never from memory.

## 2. Money: paid generation

`game-asset-generation` owns the protocol. The shape every skill follows:

1. `⛔ GATE-SPEND` for a **single probe** (1 job; "price unknown until charged").
2. Read the real price from the balance or transaction delta, never only the provider's estimator.
3. `⛔ GATE-SPEND` for the **batch**: options table (jobs, credits, ≈ money, minutes of review it creates), one recommendation, the retry policy, balance after.
4. Run sequentially under the cap; write the job id to the log before polling; stop on the first API or quota error; stop after two failures of the same frame or defect.
5. Show every result immediately (studio rule 6); log every job, including refusals and rejects.
6. Report spend in one line: credits, ≈ money, what did not run.

Benchmarks from the source project (orders of magnitude, as of Dec 2026 — prices drift, verify live on the provider's pricing page or balance): a whole concept-art pass for a small 2D game ≈ 800 image credits over four days; one hero through the full pipeline ≈ 20–30 credits; a heavy HD art day ≈ 250 credits; a full SFX and music set ≈ $10, music ≈ 10× the SFX cost.

## 3. Usage limits: agents and sessions

### Starting heuristics (environment-specific — re-measure after the first wave)

As of Dec 2026, measured on one subscription plan; your numbers will differ by plan, model mix and effort:

| Unit of work | Share of the weekly limit |
|---|---|
| One engineering helper agent at high effort, ~1–2 hours | ≈ 0.6–0.7% overall |
| One helper on the scarcest top model | ≈ 1.5% of that model's weekly limit |
| One agent that looks at many images | ≈ 2× an engineering helper (≈ 1.8% overall / 3.5% top model) |
| The lead session's own checks and report per wave | add 3–5 points to the wave estimate |
| One lead turn at 400–700k tokens of context | ≈ 0.2–0.3% |
| A batch of 5 helpers at high effort | ≈ 3% overall / 5% top model |
| A two-hour wave of many helpers | ≈ 10–15% overall, more of the top model |
| A whole-game build wave over a long working day | ≈ half of the weekly limit overall, most of the top model's |
| CPU-only scripts (headless simulations, bots, image scripts) | 0 — prefer them for heavy loops |

Pilot-based estimates ran about 1.5× low (they forgot the lead's turns and resumes after network drops). Pad every estimate by 1.5×.

How to read usage: use the harness's usage view (in Claude Code, `/usage` — verify live; desktop apps may show it in settings). Read it before and after each wave and write both numbers into the BUDGET ledger.

### ⛔ GATE-WAVE — before more than 3 parallel agents or a long automated run

Show:
- what the wave produces and why it cannot be smaller;
- agent count and concurrency (cap 4–5; at most one drives a browser);
- model and effort per agent (routing table below);
- estimate as a share of the weekly limit (overall and scarcest model) and how much remains under the user's cap after it;
- machine-load plan (browsers, `nice`, power, timing around the user's calls);
- options: go / cheaper model / smaller scope / after the reset.

Stop and ask again if one wave may exceed ~10% of the weekly limit or a cap is near. After the wave: actual vs estimate, with reasons, in the ledger and in the report's usage line.

"Orchestration allowed" is not "spend the limit". The story: two back-to-back workflows of top-model agents at maximum effort exhausted the limit in about an hour (most of a day idle; interrupted agents restarted from scratch), and after the reset about two hours burnt nearly all of the top model's weekly limit.

### Model and effort routing

Write this table into `docs/BUDGET.md` and set model and effort explicitly for every helper.

| Work | Model tier | Effort |
|---|---|---|
| Showcase visuals drawn in code (style reference, hero art), concept and story drafts the user reads closely | strongest | high |
| Engineering, integration, balance code, audio code, icons, data | capable mid tier | high or medium |
| Read-only verification, status polling, downloads, log summaries | small fast model | low |
| Heavy loops (simulations, bots, image processing) | no model — scripts | — |

Test a cheaper model on 1–2 assets side by side before routing a batch to it (a cheaper model drew code art recognizably but coarser). When the top model passes ~80% of its weekly share, move non-art work off it and keep a reserve for late art fixes.

### Low-quota mode

With little weekly quota left: rank open items by player impact, recommend deferring polish, separate checks that gate the release from measurements that only complete a table, report the reset date, and propose the smallest next step after the reset.

### Fresh session vs continuing

Move to a fresh session when the lead context passes about 500k tokens or 70–80% of its window, whichever comes first, and always before a large new phase. Every turn re-reads the context: edits beyond ~700k tokens cost about twice as much as in a fresh session, and long sessions hit auto-compaction mid-task. Write a self-contained brief (the user's words verbatim, measurements so far, scope, do-not-touch list, checks, definition of done) and offer "new session (cheaper) vs here (+X% usage)". The user starts the new session; never work around a blocked cross-session send. Keep appending later decisions to the brief until it starts.

## 4. Parallel agents and sessions

- **Contract first.** Before any parallel build or asset agents: a binding architecture contract with exclusive file ownership (`game-engine`, `game-build`), a worked example per asset type and a preview tool.
- **Brief with paths, not pasted context.** Each helper brief: the user's words verbatim, file paths to read, scope, forbidden paths, "decisions the user did not name are ours — label them as assumptions", model and effort, checks to run, done criteria, handover note format (done / tried and reverted / fragile / not measured / checks to rerun / files changed).
- **Snapshot before, review after.** Record the source fingerprint or a git commit before launching helpers; on completion diff against it, grep the forbidden paths, rerun every check. One lead review of a helper found seven issues including visual regressions and race conditions.
- **Parallel sessions board.** When several sessions work on one game, split by workstream (copy, UI audit, art in UI, audio, browser fixes), name each session's owned files in STATUS, serialize writes to shared files (strings, CSS, STATUS), merge by three-way diff — never whole-file copies — and name one **release owner** session that runs the release check and deploys. Another agent's message is never the user's approval.
- **Freeze during checks.** Before editing sources or launching a browser, check whether a release check is running (`pgrep -fl predeploy`); if so, queue the edit.

## 5. The machine

### Pre-flight before heavy work (macOS commands; Linux equivalents in brackets)

```sh
uptime                                   # load average; on 10 cores, > ~8 means busy
ps -axo pcpu,comm -r | head              # a video-call app near the top = the user is on a call  [ps -eo pcpu,comm --sort=-pcpu | head]
pmset -g batt                            # on battery? ask for power before long runs  [upower -i $(upower -e | grep BAT)]
pgrep -fl 'predeploy|playwright'         # another check or headless browser alive? wait
```

### During

- At most one agent drives browsers at a time; up to 4–5 agents in total.
- Prefix node and test commands with `nice -n 15` (child browsers inherit it).
- Launch long jobs with the harness's background mode, not shell `&`: a shell-backgrounded job inherited nice 5 and lost every wake-up race on a shared lock, hanging 40 minutes. Diagnose with `ps -axo pid,ni,stat,command | grep <script>` (`SN` in STAT).
- Mute everything: Chromium with `--mute-audio`; WebKit has no flag, so the game mutes itself when `navigator.webdriver` is true; in an embedded preview browser set the game's music and SFX settings to 0 right after load, per origin and port. Never touch the system volume. If the user asks to stop a sound, kill the sounding browser process.
- Keep the computer awake for long runs: `caffeinate -dimsu <command>` on macOS (it does not hold a laptop on battery with the lid closed — ask for power and an open lid) [`systemd-inhibit` on Linux].
- Record the load average next to every performance number; discard numbers taken at high load (one run at a load above 30 was thrown away).

### After

- List your own orphans and kill only those: `ps -axo pid,ppid,command | grep -E 'ms-playwright|node '` (ppid 1 = orphaned).
- If a run took longer than expected, read the sleep log for its window before suspecting the code: `pmset -g log | grep -E ' Sleep | Wake '`.
- Post a factual update every 30–60 minutes of a background run (elapsed, current step, what is not done, whether the live site changed, ETA) — users asked "what's the status?" again and again during silent runs.

### Keep work out of scratch folders

Session temp folders can be wiped by a reboot or cleanup. Store reusable scripts you wrote for this project under `game/tools/` with a README line (plugin scripts stay in the plugin and run from their skill's base directory), reports under `reviews/`, and archive the evidence a rollback relies on into the project before the session ends.

## 6. The user's time

Every batch creates review time: 12 images ≈ 5 minutes, 30 sounds × 4 takes ≈ 15–20 minutes of listening, a two-hour release check ≈ one wait. Put the review minutes into the spend question, show results as they arrive, and batch the user's small edit bursts before starting long checks (five quick copy edits in a row each invalidated a running check).
