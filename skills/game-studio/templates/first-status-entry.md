<!-- First STATUS entry after kickoff. The scaffolded docs/STATUS.md is an untouched template: replace its Now section with this Now block and its "Project started" entry with this log entry (fill in place). Replace every <…>. Locks State is exactly one of open, pending, locked, re-locked, n/a, stale. Times from `date '+%Y-%m-%d %H:%M'`. Write in the documents language agreed at kickoff; keep gate ids and paths as they are.
Keep these headers and bold labels in English — scripts read them; write everything under them in the user's language (a translation may follow after " — "). Machine-read: ## Now, ## Log, ### Locks, ### Stale, ### Waiting on the user, ### Next, **Updated:**, **Stage:**, **Live build:**, **Release owner:**, **Sources frozen:**, and the Locks header row. Locks format: <game-studio base>/references/gates.md §2. -->

## Now

- **Updated:** <YYYY-MM-DD HH:MM>
- **Stage:** game-studio — kickoff done; next lock: GATE-LOCK
- **Live build:** nothing deployed yet
- **Release owner:** <this session>
- **Sources frozen:** no

### Locks
| Artifact | Version | Gate | Decision | State |
|---|---|---|---|---|
| design/concept.md | — | GATE-LOCK | — | open |

### Stale (made under an old lock — redo or re-approve before use)
- none

### Waiting on the user
1. <open kickoff item, e.g. **ElevenLabs account** — create it before the first sound batch? Recommendation: yes, after the Core Lock. Blocks: game-audio batches; or "none">

### Next
- Run `game-idea`: Q&A on purpose, player and feel, three directions, concept brief, Core Lock (GATE-LOCK).

### Working agreement
- Working mode: <decide at key points | review every artifact | co-create> — «<user's words>» (D-001)
- Accounts and budget: <Higgsfield ≤ 250 credits, ElevenLabs ≤ $15; free failures retried inside a batch; keys: see BUDGET> — «<…>» (D-002)
- Agents: <≤ 50% of the weekly limit, up to 3 helpers; ask before bigger waves> — «<…>» (D-003)
- Machine: <one browser at a time, nice, muted; no checks during calls on Tuesdays> — «<…>» (D-003)
- Documents in <language>; git <on | off — reverse patches in docs/patches/> (D-004)
- Deploys: a fresh yes per build; results shown the moment they exist (plugin defaults)

### Project map
- <standard layout | game/ = repository root>

## Log

### <YYYY-MM-DD HH:MM> — Project started (not deployed)
- **Trigger:** «<the user's first request, verbatim>»
- **Changed:** kickoff questions answered; project tree and journal created by init_project.py; budget and working agreement recorded
- **Files:** docs/STATUS.md, docs/DECISIONS.md, docs/BUDGET.md, docs/TASTE.md, docs/GLOSSARY.md, docs/CHANGELOG.md, CLAUDE.md, AGENTS.md<, .gitignore>
- **Decisions:** D-001 … D-00N
- **Checked:** `stage_status.py --root .` — scaffold present, next skill game-idea; `journal_check.py --root . check` — no ERROR
- **Not checked:** nothing else to check
- **Rollback:** none needed — new files only<; git: initial commit `<sha>`>; site: no deploy
- **Waiting on the user:** <none | the items in Now>
