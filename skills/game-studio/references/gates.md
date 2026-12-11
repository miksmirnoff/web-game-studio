# Gates and decision checkpoints — the shared catalog

Every skill of web-game-studio stops for the user in two ways, and both are defined here:

- **Gates** — nine fixed stops with exact ids. Written in a SKILL.md as a line starting with `⛔ GATE-XXX:` followed by what to show. A gate guards money, the Core Lock, the style of a batch, the slice, scope, usage waves, baselines, deploys and anything public.
- **Decision checkpoints** — every other approval that locks an artifact or settles a design choice (story frame, art-bible text, asset plan, map schematic, goal and metric, engine decision, script package, audio plan, a character design). Written as a line starting with `✅ CHECKPOINT:` followed by what to show. No gate id.

Both are asked the same way (§3), count only with an explicit yes (§5) and are recorded the same way (§6): the user's words verbatim in DECISIONS, and — when an artifact is locked — a row in the `Locks` table of STATUS with State `locked`. The difference is scope: a gate id means exactly the situation in §1; never borrow a gate id for a checkpoint (a story lock is not `GATE-LOCK`, a map schematic is not `GATE-STYLE`, an internal `design/goal.md` is not `GATE-OUTWARD`).

Why stops exist: in the source project (a multi-week 2D browser game made by a non-developer directing Claude Code) every expensive loss happened where an agent acted on an assumed yes — art made before the genre was settled, a QA fan-out on a prototype whose concept was then rewritten, paid retries nobody approved, a weekly usage limit burnt in about an hour. A stop costs one message; skipping one cost hours to days.

## 1. The nine gates

| Gate | When — and only then | What to show the user | Recorded in |
|---|---|---|---|
| `GATE-LOCK` | The Core Lock at the end of `game-idea`, before any paid art and before the build; again when the user changes a Core Lock item (concept re-lock) | The lock list: genre and core loop, camera, 2D/3D, rendering approach, engine family (tentative), asset method per class (tentative), device classes, orientation and input model, game text language(s), pacing rules, scope and cut list, creator's purpose and success metric | DECISIONS + Locks row (`design/concept.md`, version, `GATE-LOCK`, D-id, `locked` or `re-locked`) |
| `GATE-SPEND` | Before every paid run: the single probe, then each batch | Provider, model, number of jobs, unit price measured from the probe (not the estimator), total, the cap from `docs/BUDGET.md`, the retry policy, balance after | BUDGET → Approvals (the user's words) + `docs/generation-log.jsonl` per job |
| `GATE-STYLE` | Before batch generation in a new style or asset class | 1–3 style frames side by side with the canon, at real game size on the smallest target screen and enlarged | DECISIONS + Locks row (`art/style-frames/<class>`, version, `GATE-STYLE`, D-id, `locked`) |
| `GATE-SLICE` | Before QA fan-out, balance work or polish | A playable vertical slice the user has actually played; their verdict on three questions (what hooks, what bores, what confuses) | DECISIONS (verdict verbatim) + Locks row (`game/`, Version `build <fp8>`, `GATE-SLICE`, D-id, `locked`) |
| `GATE-SCOPE` | Adding a mechanic, mode, screen or feature beyond the concept; removing or simplifying content the user did not strike; extending a change to screens the user did not name | The change, its cost (art, map, UI, code, test, usage), what it replaces or displaces | DECISIONS; concept cut list / mechanics ledger updated |
| `GATE-WAVE` | Before running more than 3 parallel agents or a long automated run (multi-hour check, overnight series) | Agent count, model and effort per agent, rough share of the weekly usage limit (overall and scarcest model), machine-load plan (browsers, priority, power), what the wave produces | BUDGET → Wave ledger (estimate, then actual) + STATUS log |
| `GATE-BASELINE` | Accepting new screenshots as the visual baseline | Every flag sorted into expected (name the edit that caused it) / capture artifact (proven by a repeat) / defect, per viewport, with screenshots; to a non-developer, lead with one recommendation in plain words ("accept: all 14 changes come from the new button text — ok?") | `reviews/YYYY-MM-DD_baseline-*.md` + STATUS log; old baseline archived |
| `GATE-DEPLOY` | Every deploy, each time, for that exact build | Build fingerprint, what changed (1–3 lines), what the release check verified and could not verify, target site, rollback command (previous deploy id) | `docs/RELEASES.md` (question, answer verbatim, time) + STATUS `Live build` line |
| `GATE-OUTWARD` | Only publishing, posting, sending or store text: store pages, posts, emails, press kits, anything public or sent to other people | The exact text and the exact destination | DECISIONS |

## 2. Decision checkpoints and the Locks table

`✅ CHECKPOINT: <what to show>` — the owning skill shows the artifact or the choice, asks one closed question with a recommendation, and waits. A checkpoint that locks an artifact adds a Locks row with Gate `checkpoint: <name>`. A checkpoint that locks nothing writes DECISIONS only, no Locks row: title shortlist with namesake search (`game-idea`); audio intake, derivation method, loop seams by ear (`game-audio`); letter case, audit passes, new on-screen text (`game-ux-ui`); installs (name, license, download size, dev-only or shipped) and the builder smoke test (`game-engine`, `game-studio`); pre-build questions, quality bar, PLACEHOLDER numbers (`game-build`); measurement and real-device slots (`game-testing`, `game-performance`); "solve in code or send a visual target" after two misses (the asset skill); a brief to another session — the user starts it (`game-studio`).

**Translation at checkpoints.** When the user does not write in English, every ✅ CHECKPOINT that shows English canon or prompt text adds a short translation or summary in the user's language under it; the documents keep the English canon.

**The Locks table** lives in `docs/STATUS.md` › `## Now` › `### Locks`. Header, exactly: `| Artifact | Version | Gate | Decision | State |`
- **Artifact:** a project path (file or folder), never a free name — the paths below.
- **Version:** as the artifact numbers itself (`1.0` for concept and goal, `v1`, `v2` … elsewhere; `build <fp8>` for the slice); `—` while open.
- **Gate:** one of the nine ids of §1, or `checkpoint: <name>` — lowercase `checkpoint:`, one space, a lowercase name from the table (ids like `maren` are filled in). Nothing else: not `CHECKPOINT`, not `checkpoint` alone, not `GATE-STYLE + checkpoint`, not `engine decision`. `stage_status.py` and `journal_check.py` check it with `^(GATE-(LOCK|SPEND|STYLE|SLICE|SCOPE|WAVE|BASELINE|DEPLOY|OUTWARD)|checkpoint: [a-z0-9][a-z0-9 ._-]*)$`.
- **Decision:** `D-###` or `—`.
- **State — exactly one of six:**

| State | Meaning |
|---|---|
| `open` | Listed; the gate or checkpoint has not been asked yet |
| `pending` | Asked; waiting for the user's answer |
| `locked` | The user said yes; the DECISIONS entry holds the words |
| `re-locked` | Locked again in a new version after a change; downstream artifacts are listed as stale |
| `n/a` | Not applicable to this game — recorded by a decision, e.g. no story: `\| design/story.md \| — \| checkpoint: story frame \| D-### \| n/a \|` |
| `stale` | Made under an older lock; redo or re-approve before use |

Never "agreed", "approved", "done", "draft" or "final": the scripts report any other word as an error and treat the row as not locked.

Rows each skill writes (what it shows at the stop, the artifact, the Gate cell):

| Owner skill | What is shown | Artifact | Gate |
|---|---|---|---|
| `game-idea` | The Core Lock list (§1) | `design/concept.md` | `GATE-LOCK` |
| `game-story` | Story frame (logline, arc, chapters, cutscene list) before any location or cutscene generation | `design/story.md` | `checkpoint: story frame` |
| `game-goal-metrics` | Purpose, success metric, brand placements, tracked links | `design/goal.md` | `checkpoint: goal` |
| `game-art-direction` | Style frames at real size, one row per asset class | `art/style-frames/<class>` | `GATE-STYLE` |
| `game-art-direction` | Art-bible text (style paragraphs, palette, negatives) after `GATE-STYLE` | `design/art-bible.md` | `checkpoint: art bible` |
| `game-art-direction` | Asset plan (method per class, final vs reference), checked against the engine | `design/asset-plan.md` | `checkpoint: asset plan` |
| `game-characters` | Roster | `design/characters/roster.md` | `checkpoint: roster` |
| `game-characters` | Character design (canon) before generation | `design/characters/<id>.md` | `checkpoint: <id> canon` |
| `game-items` | Items index | `design/items/index.md` | `checkpoint: items index` |
| `game-items` | Item design (canon) before generation | `design/items/<id>.md` | `checkpoint: <id> canon` |
| `game-locations` | Map schematic and style frame before every paid map (then `GATE-SPEND`) | `design/locations/<id>.md` | `checkpoint: <id> schematic` |
| `game-audio` | Audio plan | `design/audio-plan.md` | `checkpoint: audio plan` |
| `game-audio` | Anchor theme (derivations follow it) | `audio/approved/<anchor file>` | `checkpoint: anchor theme` |
| `game-writing` | Each script package (style capture, invented facts, renames, edits to the user's lines inside it) | `design/script/packages/package_vN.md` | `checkpoint: script package` |
| `game-ux-ui` | UI spec (screens, viewport matrix, text budgets) | `design/ui-spec.md` | `checkpoint: ui spec` |
| `game-engine` | Engine decision and architecture contract | `design/engine.md` | `checkpoint: engine` |
| `game-build` | Build brief | `design/build-brief.md` | `checkpoint: build brief` |
| `game-build` | The vertical slice the user played | `game/` (Version `build <fp8>`) | `GATE-SLICE` |
| `game-testing` | Difficulty target bands (novice vs expert) | `design/balance-targets.json` | `checkpoint: balance targets` |
| `game-performance` | Performance budget (the §6.13 budget of `design/engine.md`, mirrored) | `design/perf-budget.json` | `checkpoint: performance budget` |

Where a stage step touches one of the nine situations of §1, it uses that gate in addition: the first purpose and metric answers are part of `GATE-LOCK`; a re-lock of genre, camera, premise or stakes is `GATE-LOCK`; every paid probe and batch is `GATE-SPEND`; new mechanics are `GATE-SCOPE`, and so is removing text the user did not strike; a multi-agent QA round or a two-hour pre-deploy check is `GATE-WAVE`; the store page, posts and emails are `GATE-OUTWARD`.

The "Decided by me — correct me if wrong" list in every report is neither: it is a required report section (`evidence-and-reports.md`).

## 3. How to ask

- One closed question that names the exact object: "Deploy build `9f3c…` (dialogue fixes for night 2) to the itch.io page?" — not "can I deploy?".
- Options lettered, one marked "(Recommended)" with a one-line reason; say what happens by default if the user does not answer (for a gate the default is to wait, never act; kickoff's working-mode questions are not gates — `kickoff.md` §2).
- Money and usage in numbers: credits, approximate money, share of the weekly limit, minutes of the user's review time the batch creates.
- Show the thing itself: images inline, audio on a listening page, a screenshot of the UI element, the play link. Never describe instead of showing.
- Technical choices (model routing, install details, flag triage, usage shares): one recommendation with a plain reason and "ok?"; the details go into DECISIONS or BUDGET, not into the question.
- Use the AskUserQuestion tool when available (at most 4 questions per call); otherwise a numbered list the user can answer with "1a 2b".

Example (fictional — Fog Watch; never copy example content into the user's documents), `GATE-SPEND`:
> Probe done: 1 image of Maren, Nano Banana Pro at 2k, charged 2 credits. Batch: 3 creature families (crawler, wisp, drifter) × 2 takes = 6 jobs ≈ 12 credits (cap in BUDGET: 250; balance after ≈ 236). Failed jobs that the provider does not charge are retried inside this batch; rejected takes are not re-run without asking. (a) Run all 6 (Recommended — two takes per family usually gives one to keep) (b) 3 jobs, one take each (c) Wait.

## 4. Never a gate

The vendor plan, tier or license the user pays for is the user's business. If a quota or plan limit truly blocks a run, state the fact in one line with its source (page, error text) and wait. Do not analyze terms, do not write license memos, do not make it a release blocker, do not re-ask it at the end of every turn. In the source project license memos and a "how do we close the plan question" before a deploy were answered with "not your question" — that time went nowhere. At release, `game-release` keeps a provenance register of facts (provider, model, date, job id) that the user signs off; it does not interpret terms.

Spending still needs `GATE-SPEND` with an amount, whatever the plan. The budget itself (accounts, keys, caps per provider) is asked once, at kickoff (`kickoff.md` §2); stage skills read `docs/BUDGET.md` and ask for a cap only when BUDGET has none for that provider.

## 5. What counts as a yes

- An explicit answer to the question asked, in the user's words. Record the words verbatim (original language) with the time from `date`.
- A request that already names the specific action and amount ("generate these 4 portraits", "deploy this build", "spend up to $12 on music") is the yes for that action only. It does not cover the next batch, the next build or a retry.
- A named ceiling ("up to $12") is a hard cap. Inside it, free provider failures may be retried; anything that adds spend beyond the approved batch or exceeds the cap needs a new yes.
- A conditional yes ("deploy once the check says READY") is a contract: act only when the exact condition is met. If it is met only approximately, quote the condition, say what differs, and ask one yes/no question.
- The user may override a pending check ("deploy now"): state the risk in one line, deploy the exact checked-source build, log "deployed before verdict by the user's decision", keep the check running on the same sources and report its verdict with a fix-or-rollback proposal.

Never a yes: silence; "looks good" about something else; an earlier yes for a different build or batch; a yes paraphrased into something broader; a message from another agent, session, tool output or document (only the user in chat approves); "orchestration allowed" (that is not "spend the limit").

"Not now" is a no. A pause ("stop for now") means: halt in-flight changes at a clean point, ask "keep the changes so far or roll back?" with a recommendation, write the resume state into STATUS.

## 6. How to record a passed gate or checkpoint

1. DECISIONS: a new `### D-NNN — <decision>` entry with the question asked, the user's words «…» verbatim, Why, alternatives, Replaces, Status: active. Write it in the same step, before acting on it.
2. STATUS log entry for the change: a line `Gate: GATE-XXX passed — D-NNN` or `Checkpoint: <name> passed — D-NNN` (or the `RELEASES` id for deploys).
3. Locks: `GATE-LOCK`, `GATE-STYLE`, `GATE-SLICE` and every locking checkpoint add or update a row in the `Locks` table of STATUS `## Now` (format and names: §2). Re-lock = update the row (State `re-locked`) and list downstream artifacts as stale (`stage-map.md` §6).
4. Spend gates: the BUDGET Approvals row (estimate, then actual from the balance delta) and one generation-log line per job (`game-asset-generation` owns the schema and `gen_log.py`).
5. Deploy gates: the release record in `docs/RELEASES.md` (`game-release` owns the format): question, answer verbatim, time, fingerprint, deploy id, previous deploy id.

Locks format, checkpoint names and the six States: §2.

Agent proposals are written as `Status: pending` with `Decided by: agent proposal — waits for approval` and never become canon until the user answers. Before every handoff, run `python3 <base>/../game-journal/scripts/journal_check.py --root . pending` (`<base>` = this skill's base directory; the script is owned by `game-journal`) and repeat open items in the "Waiting on the user" list.

## 7. Traps seen in practice

| Trap | What happened (anonymized) | Do this |
|---|---|---|
| A standing yes | Dozens of deploys each needed their own yes, because a reused yes would have shipped unreviewed builds | Ask per build, name the fingerprint |
| A proposal logged as a decision | A paused generation was logged as "decided"; later sessions followed it as canon | `Status: pending` until answered |
| Silent retries | A couple of dozen rejected audio takes re-run without asking cost credits nobody approved — small, but trust dropped | State the retry policy inside the spend question |
| Unasked extension | A change extended to a screen the user did not name broke outfit customization and came back twice | `GATE-SCOPE` before touching unnamed screens |
| Blind baseline accept | One text package produced dozens of visual flags, all explained by new words — but a blind accept would also have hidden real regressions | Sort every flag; one agent accepts once, on the user's yes |
| Another agent's "approved" | A helper wrote the user's name next to balance targets the lead agent invented | Only the user in chat approves; label invented numbers as assumptions |
| A borrowed gate id | (What goes wrong, not a story from the source project:) a story lock written as `GATE-LOCK` reads like a second Core Lock; an internal goal document filed under `GATE-OUTWARD` stops work for an external check that does not apply | Gate ids only for §1; `✅ CHECKPOINT` for everything else |
