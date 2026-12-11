# Kickoff — starting a new game project

The first conversation decides how the user and the agents will work for weeks. Keep it short: one stage-map message, two question batches, one environment check, one scaffold confirmation. Talk to the user in the user's language; translate the texts below, keep gate ids and file names as they are.

## 1. The stage map (at most 12 lines in chat)

Send this (translated, adapted to the user's idea) before any question:

```
How we'll make your game — you decide, I propose and build:
1. Idea → a one-page concept; we lock genre, camera, core loop and scope before any paid art.
2. Story frame and the look → style frames you approve at real game size.
3. Engine and asset plan → what is drawn by code, what is generated, what it costs.
4. Content for a first playable slice → characters, places, items, sounds, screens.
5. Vertical slice → you play one full level before we polish or balance anything.
6. Production → the rest of the content, the script, testing, speed.
7. Release → one check that ends READY / NOT READY, then a deploy only on your yes.
Along the way: a journal (docs/STATUS.md) any session can resume from, a budget you set,
and I stop for your yes before spending money, adding features or publishing.
```

Genre notes: for a puzzle, arcade or idle game say "story frame (if any)" in line 2 (puzzle: line 4 "only what the puzzles need", line 5 "you play 5–10 puzzles"); for a 3D game add "and the camera and controls test" to line 3; for a narrative game move "the script" into line 2.

## 2. The working-mode questions (two batches)

The question tool takes at most 4 questions per call (each with 2–4 options; the user can always type another answer), so ask in two batches, in this order: Batch A, then Batch B after the answers. Without the tool, send each batch as a numbered list the user can answer with "1a 2b …". Every question has a recommended default; say that silence means the defaults, except for money (no paid run until a cap exists). For technical points, give one recommendation with a plain reason and ask "ok?"; keep the technical detail in DECISIONS and BUDGET, not in the question.

Answers the user already gave (in the first message or earlier) are not asked again: fill them in with the user's words in brackets and ask only to confirm. Example: "no money for AI" → 2 (d) none yet, 3 (c) the free route.

**Batch A — how we work and what it may cost** (asked once for the whole project; no stage skill asks the budget again)

1. **How hands-on do you want to be?**
   (a) Decide at key points — I propose with one recommendation, you pick (Recommended for most creators)
   (b) Review every artifact before the next step
   (c) Co-create — you write or draw parts yourself and I fill the rest
2. **Which accounts or API keys do you already have?** (multi-select) (a) Higgsfield — images and video (b) ElevenLabs — sound effects and music (c) another service or a local setup — name it (images, 3D models, audio) (d) none yet.
3. **Spending caps** — (a) caps from a total you name — type it, e.g. "$20" (b) ask me before every batch, no overall cap (c) no money at all — the free route below. Recommend (c) when the user has no money for generation or the idea suits art drawn by code (abstract shapes, glow, particles, a small puzzle); otherwise recommend (a). If (a) comes back without an amount, ask for the total in one line before writing caps.
4. **Undo history:** (a) I keep a full history with git, so any change can be undone and every release is marked — you never need to touch git (Recommended) (b) no git — I keep undo files in `docs/patches/` instead.

How to turn the answers into a budget (no step assumes a paid account):
- **Budget about zero, or the user asks for free → the free route is the default for every asset type.** Images: art drawn by code (the default for small 2D games), CC0 asset packs (license and source URL recorded per file), the user's own drawings; 3D models: CC0 model packs (license and source URL recorded per file; verify each pack's license live) or simple shapes built in code; a local model (ComfyUI) only after checking the machine — GPU memory, free disk and the model's download size, each download a ✅ CHECKPOINT (`../game-asset-generation/references/providers/local-comfyui.md`). Audio: procedural SFX with jsfxr or ZzFX (`../game-asset-generation/references/prompting/procedural-sfx.md`), CC0 or CC-BY music with the attribution recorded (`../game-audio/references/alternatives.md`). Hosting: itch.io or GitHub Pages. A provider's free tier is "verify live" — check its pricing page before relying on it.
- **Paid defaults only when the user has or wants an account.** Defaults follow what the user has. With nothing and a budget for it, recommend Higgsfield for images and video (one CLI and one credit balance for several image and video models; trial accounts may not allow CLI generation — check before relying on it) and ElevenLabs for audio (sound effects and music from one account with an API), and name the alternatives: OpenAI or Google image APIs, fal.ai or Replicate, a local ComfyUI; for audio, licensed libraries or procedural SFX. Accounts, logins and keys are set up by the user; the agent never types a password or pastes a key into a file. A 3D game may also need an image-to-3D service (`../game-asset-generation/references/providers/image-to-3d.md`): ask for its cap here when the idea is 3D; otherwise the stage skill asks when BUDGET has none.
- **Caps come from the user's stated budget, never above it.** Split the stated total across the providers the user chose, in each provider's unit plus money: "Higgsfield ≤ N credits ≈ $X as of <month year> — verify on the pricing page". Read the price per credit from the provider's pricing page at kickoff; if it cannot be read, write "≈ $ unknown — read it from the first probe" instead of inventing a rate.
- Context to give, from a small 2D game (as of Dec 2026, prices drift — verify on the provider's pricing page): concept art for a whole cast, maps and cutscenes ≈ 800 image credits over four days; a full SFX and music set ≈ $10 of audio generation, music about ten times the cost of SFX. On a budget below that, say which assets the free route covers.
- Record the answers in `docs/BUDGET.md` → Accounts and keys (where each key lives, never its value) and → Caps.

**Batch B — usage, machine, language, updates**

Send Batch B as one message of recommendations the user accepts with one word: "I'll use up to about half of your weekly Claude usage with at most 3 helper agents; browser checks run at low priority, muted, and pause while you are on a call; project documents in <the language we are talking in>; short updates every 30–60 minutes on long runs. OK, or change any?" Ask 7 only when the documents' language is unclear. Ask 5–8 as separate questions only if the user wants to choose. API-billed users: replace the usage share with a money cap (question 5).

5. **Usage limits and helper agents**, asked in plain words: "I recommend this project uses up to about half of your weekly Claude usage, with at most 3 helper agents at once, so half stays free for your other work — ok?" (a) ok (Recommended) (b) more — up to 70% and 5 helpers (c) one agent only, no helpers. Users billed per API call have no weekly limit: ask for a money cap for Claude usage instead and record it in BUDGET → Agent usage limits. Model routing is the agent's proposal, written into BUDGET (`agents-and-budget.md` §3), not a question.
6. **Your machine:** do you take calls on it? Is it a laptop often on battery? May I run browser checks while you work (one browser at a time, low priority, muted)? (Recommended: yes, with checks paused during calls.)
7. **Language of project documents** (concept, journal, reports). (Recommended: the language we are talking in. Image and audio prompts are always written in English. The game's own text language is asked in the concept (`game-idea`).)
8. **Updates during long runs:** (a) short factual updates every 30–60 minutes (Recommended) (b) only at the end.

State without asking (these are not options): every deploy gets its own yes for that exact build; every generated image or sound is shown the moment it exists, rejects included; failed jobs the provider did not charge are retried inside an approved batch, rejected or charged re-runs need a new yes; plans and licenses you pay for are your business — I mention a blocking fact once with its source.

If the user only wants to talk about the idea first, ask questions 1, 4 and 7 now and the rest before the first paid run or the first wave — still once.

### Example (fictional — Fog Watch; never copy example content into the user's documents)

The creator wants a portfolio piece on itch.io: a 2D tower-defense where a lighthouse keeper and her robot gull defend a harbor town from fog creatures over six nights. Batch A answers: «1a 2d 3a: about 30 dollars, images 250 credits, music 15 dollars 4a». Batch B: «5a 6: calls on Tuesdays, laptop on power 7 en 8a». Recorded as:
- D-001 Working mode: decide at key points. The user's words: «1a».
- D-002 Accounts and budget: Higgsfield (images, video) and ElevenLabs (audio), both to be created by the user; Higgsfield ≤ 250 credits (≈ money read from the pricing page at kickoff, with the month), ElevenLabs ≤ $15; both caps checked against the user's total of about $30 once the credit price is read (lower the credit cap if it does not fit). → `docs/BUDGET.md` Accounts and keys, Caps.
- D-003 Usage ≤ 50% weekly, up to 3 helpers; browser checks paused on Tuesdays. → `docs/BUDGET.md`.
- D-004 Documents in English; git on.

## 3. Scaffold

0. **Environment check.** Run `python3 <base>/scripts/env_check.py --root <project>` (read-only, installs nothing; exit 1 only means something is missing: a report, not a failure). Tell the user in plain words what is missing and which stage needs it, e.g. "Playwright is missing — needed from the vertical slice on for browser checks". Install nothing now that only a later stage needs: list it in STATUS › Waiting on the user with that stage. Each install, when it is due, is a ✅ CHECKPOINT that names the tool, the download size shown by the installer and whether it is dev-only. For Playwright use this sentence: "Install Playwright as a dev dependency of the game: `cd game && npm i -D playwright && npx playwright install chromium webkit` (✅ CHECKPOINT before the download: name, about 300–500 MB of browsers, dev-only)." Missing git with answer 4a: offer its install (the printed command) before the scaffold, or fall back to `--no-git` by the user's choice.
1. Run `python3 <base>/scripts/init_project.py --root <project> --dry-run --lang <code> --name "<title or working name>"` and show the tree in a compact form.
2. Ask one closed question: "Create this structure in `<project>`? Nothing existing is overwritten." (The user's original request "start a game project here" already counts as the yes when it names the folder.) Git comes from question 4; if it was not answered, ask it now.
3. Run it without `--dry-run`, plus `--git` or `--no-git` per the answer — the script refuses a real run without one of them, so git is never created unasked. In an existing repository with code at the root the script does not create `game/`; record "game/ = repository root" in STATUS `### Project map`.
4. If the user agrees to git, make the first commit yourself: `git add -A && git commit -m "Scaffold game project (web-game-studio)"` — skip if the user prefers to commit.

## 4. First STATUS entry and the pointer block

Use `templates/first-status-entry.md`:
- Fill `## Now`: Updated (from `date`), Stage `game-studio — kickoff done; next lock: GATE-LOCK`, Live build "nothing deployed yet", Release owner "this session", Waiting on the user (anything left open), Next "`game-idea`", the Working agreement lines with decision ids.
- Add the log entry "Project started" with the user's first request verbatim.
- Write D-001… into `docs/DECISIONS.md` (the user's words verbatim, original language).
- Fill accounts and keys (where each key lives, never its value), caps, usage share, routing and machine notes in `docs/BUDGET.md`. The scaffolded BUDGET is an untouched template: fill it in place.
- Check that `CLAUDE.md` and `AGENTS.md` contain the pointer block (the script inserts it; if the project uses another agent file, add the same block there).
- Run `python3 <base>/scripts/stage_status.py --root .`; the next skill must be `game-idea`. Run `python3 <base>/../game-journal/scripts/journal_check.py --root . check`: no ERROR (placeholder WARNs are fine on a fresh scaffold).

## 5. Hand over to game-idea

Tell the user in two lines what comes next: "Next I'll ask about the game itself — what it's for, who plays it, the feel — and propose three directions. Nothing is generated or paid until you lock the concept." Then invoke the `game-idea` skill. It also opens `game-goal-metrics` (purpose and success metric).

If the user arrives with a finished concept document, a game design doc or an existing prototype, still run `game-idea`: it imports the material into `design/concept.md`, asks only the missing lock-list items and runs `GATE-LOCK`.
