# Studio rules — the cross-cutting core

Seventeen rules every skill follows. Each has the rule, the reason, the story behind it from the source project (a 2D browser game with a story, heroes, cutscenes, music and SFX, made over several weeks by a non-developer directing Claude Code — all details anonymized), how to apply it, and which skills lean on it most. Other skills repeat the 3–5 rules that matter at their step and link here for the rest. Cite them as "studio rule N" so they are not confused with a skill's own numbered rules.

Numbers are from that one project; treat them as orders of magnitude, not targets.

---

## 1. The user decides; the agent proposes with one recommendation

**Rule.** Every open choice goes to the user as a closed question with lettered options, one marked "(Recommended)" with its reason: "I'd do X because Y; Z if you prioritize W." Ask few questions, batched (at most 5–8, only what blocks the next artifact), each with a default. Use the AskUserQuestion tool when available.

**Why.** Non-developer creators decide fast on concrete options and stall on open ones. Agents that fill gaps silently make design decisions the user never made.

**Story.** The first concept ended with ten open questions and none were answered. Later, a batch of multiple-choice questions came back in one message ("4a 5a 6a 7a"), and a whole list of interpretive decisions was accepted with a single "yes, accept". Answers like "norm" or "take it" are normal — record them verbatim.

**Apply.** State what you will do by default if unanswered (default for anything costly = wait). Surface every gap you filled as a "decided by me" item the user can veto. Raise a concern about the user's own choice once, with the reason; after the decision, implement it and do not bring it back.

**Leans on it:** all skills; `game-idea`, `game-writing`, `game-testing` most.

## 2. Validate the game before polishing it

**Rule.** Lock genre, camera, 2D/3D, core loop and pacing before paid art (`GATE-LOCK`). Get a playable vertical slice in front of the user early. The user plays before QA, balance or polish fan-outs (`GATE-SLICE`).

**Why.** Everything downstream — art angles, asset counts, UI, tests — depends on these decisions. Polishing an unvalidated concept is the most expensive waste in a game project.

**Story.** The concept changed genre or camera four to five times in six days (3D platformer → 2D side view → tower defense → flat top-down → 3/4 top-down → strict 2D), after style, palette and a hero test already existed; a set of weapon angles was thrown away. Later, two QA rounds polished a prototype whose concept was then rewritten — about two days of agent time lost. When the user once chose "build everything at once", the first playtest came only after a whole day of build agents and immediately produced a package of large changes.

**Apply.** Slice = title, one cutscene or intro, one full level or battle, one result screen. Smoke it (loads, no console errors, playable to the end), send the play link with three questions (what hooks, what bores, what confuses), freeze everything except blockers until the verdict. If the user insists on all-at-once, record it and still get a playable milestone in front of them early. Produce art only for the slice until it is played.

**Leans on it:** `game-idea`, `game-build`, `game-testing`.

## 3. Minimal game first

**Rule.** Every mechanic must earn its art, its place on the map, its UI control and a purpose. Keep a mechanics ledger and a cut list. When the user cuts something, cut it everywhere it appears.

**Why.** Each mechanic multiplies art, UI, tests and balance work; concepts silently imply far more content than anyone planned.

**Story.** Scope shrank to about a third of the planned levels and half the play time, the enemy roster to half, and three tiers of every enemy to a small grid; several mechanics were cut in four days. A second game mode had its own tests, bot runs and a major QA bug before it was removed. The concept implied hundreds of images; the slice alone more than a hundred.

**Apply.** Count the assets a concept implies (characters × poses × views + enemies × tiers + maps + portraits + UI), multiply by price and a retry factor (×1.3 routine, ×2 new styles), and show the top three cuts with their savings. New mechanics after the lock pass `GATE-SCOPE`. A cut is applied to code, data, art lists, UI and text in the same change.

**Leans on it:** `game-idea`, `game-story`, `game-items`, `game-build`.

## 4. Decide the asset strategy per asset class early

**Rule.** For each asset class (characters, enemies, maps, backgrounds, items, icons, portraits, UI, effects) decide early whether it ships as code-drawn art, raster concept art, video or 3D, and whether generated images are final assets or only references. Anything the player customizes is rendered by code, rigs or masks — never one painted image.

**Why.** The method decides how many images you need, which engine features you need and how text, animation and upgrades work. Changing it after production throws work away.

**Story.** A full asset list was written before the engine and art-to-game method were fixed; the first images were made before the method changed and the list became obsolete. Art usage pivoted three times (skeleton parts → key poses → all code; portraits and cutscenes back to rasters; customizable heroes back to code). Customizable heroes painted as single images broke outfit changes.

**Apply.** Tentative per-class method at the Core Lock; `game-art-direction` writes `design/asset-plan.md`; `game-engine` confirms what the engine can do; the asset plan is locked before mass production. Rule of thumb: large static views as images, anything that animates, upgrades or is tiny as code; cards and menus of about 64 px and up can use concept art, HUD glyphs of about 24 px and below are code — ask in between.

**Leans on it:** `game-art-direction`, `game-engine`, `game-build`, `game-characters`.

## 5. Consistency comes from approved images, not words

**Rule.** Lock the style on approved images. Copy canon text into prompts verbatim, by script. Pass the approved image as reference 1. Make one change per edit ("keep everything else"). Build chains of approved images (sheet → stand → with item → action). Never pass superseded images as references.

**Why.** Image models drift with every paraphrase and every chained edit; a text description cannot hold a face or a palette.

**Story.** A canon block retyped by hand kept barely half of its sentences and the character's face drifted. A neutral gray background turned lilac over five chained edits. Once the agent attributed the approved style anchor to the wrong prompt version and model, and that wrong template propagated through the pipeline.

**Apply.** Keep one versioned art bible; record the job id, model, prompt file and references of every image at generation time; when provenance is unclear, query the provider's job record instead of guessing. Record accepted deviations as exceptions so later prompts do not "fix" them.

**Leans on it:** `game-art-direction`, `game-asset-generation`, `game-characters`, `game-locations`, `game-items`.

## 6. Show every result the moment it exists

**Rule.** Show each generated image, sound or clip as soon as it exists — inline, as a contact sheet or on a review page — with a one-line caption (what, job id, cost, your verdict), rejects and defects included. Never describe an image or a sound instead of showing it. Attach a screenshot whenever you ask about a UI element.

**Why.** The creator judges by eye and ear, not by the agent's description. Seeing results early lets the user redirect before more money is spent.

**Story.** A frame the agent's checklist rejected was taken by the user as final; many "deviations" from the prompt were accepted as they were. Questions about UI elements by component name needed an extra round trip each time; with a crop of the element they were answered at once.

**Apply.** Let the user choose among all results, including ones you would reject. For audio, use a listening page with the current sound next to takes A–D, loudness-matched, with a "Copy choices" button. Caption format: `asset — view — verdict/defect — credits`.

**Leans on it:** `game-asset-generation`, `game-audio`, `game-ux-ui`, every art skill.

## 7. Turn every rejection into a written rule

**Rule.** When the user rejects something, write a rule in `docs/TASTE.md` (preferred and banned words, with the user's own words) and apply the ledger before the next generation or rewrite. Approvals are recorded the same way.

**Why.** The same rejection repeats across sessions and agents unless it becomes a rule the next prompt is checked against.

**Story.** "It still sounds machine-written" came back three times over about two weeks, each time after a scanner had reported zero markers; the version accepted was rewritten from the user's own sample. Dozens of known-failure entries accumulated in four days of art work. The user had to ask repeatedly for prompts to follow the model's rules file.

**Apply.** Entry: `- Rejected <what> — «user's words» → Rule: prefer … / never … (applies to: prompts | copy | UI)`. Before each generation or rewrite, read the relevant TASTE section and say which rules you applied. Promote fixes that worked twice into the skill's template.

**Leans on it:** all content skills; `game-writing`, `game-audio`, `game-art-direction` most.

## 8. Make the game testable from day one

**Rule.** A seeded, fixed-step simulation separate from rendering; a debug API (`window.__game`: `ready`, `version`, `seed(n)`, `goto(screen)`, `state()`, `settings.set()`); a ready signal (`document.documentElement.dataset.gameReady = "1"`); sound muted under automation (`navigator.webdriver`).

**Why.** Balance, regressions and release checks become scripts instead of hours of manual play, and scripts that run on the CPU cost no model usage.

**Story.** A headless battle ran in about 0.1 s; 200 runs took 20–30 s on one thread and cost nothing in usage limits. Bots by player profile drove a whole-game rebalance. Without the mute contract, game music played through the user's speakers during a call.

**Apply.** `game-engine` writes the contract into `design/engine.md`; `game-build` implements it in the slice; `game-testing` uses it. Tests wait on game state, never fixed delays.

**Leans on it:** `game-engine`, `game-build`, `game-testing`, `game-release`.

## 9. Measure in the right conditions

**Rule.** Frame times only in a visible GPU browser on AC power, without screenshots during measurement. Visual effects at DPR 2, zoomed in, in motion. Text at the smallest viewport. Record load average with every performance number.

**Why.** Headless and hidden browsers render in software and lie about speed; screenshots stall frames; a busy machine distorts everything.

**Story.** A first headless report said 17–32 fps where a real GPU browser ran 60 (119 in a desktop GPU Chrome). A performance test failed almost every run under load and passed every run on a quiet machine. A blur "fix" took three verification attempts and two deploy rounds because it was checked without GPU and zoom. On the smallest phone, half of the dialogue lines needed three lines in a two-line box.

**Apply.** Ask the user for a few minutes of a visible browser on mains power when a GPU measurement matters; never present headless numbers as the answer. Discard runs taken at high load or overlapping a sleep event.

**Leans on it:** `game-performance`, `game-testing`, `game-ux-ui`.

## 10. Ship through one gate

**Rule.** One command that ends READY or NOT READY, a fingerprint of the sources, the byte-identical tested build deployed, a fresh yes per deploy (`GATE-DEPLOY`), a rollback recipe written before deploying.

**Why.** Manual checks get skipped under time pressure; rebuilding between test and upload ships something untested; a reused yes ships unreviewed builds.

**Story.** Dozens of deploys, each on its own yes. The full check took about two hours (automated checks, a screen walk and a production click-through). One session's single-file edit in the middle of another session's run voided a ~2.5-hour check. A rollback by whole-file copy would have erased a whole audit pass made by another session after the backup.

**Apply.** Freeze sources while the check runs; batch all pending edits into one release candidate; deploy the checked folder itself; record deploy id and previous deploy id; site rollback = republish the previous deploy. `game-release` owns the procedure.

**Leans on it:** `game-release`, `game-testing`, `game-journal`.

## 11. Keep the journal

**Rule.** `docs/STATUS.md` newest first, with a short `## Now`; `docs/DECISIONS.md` with the user's words verbatim; `docs/CHANGELOG.md`; rollback recipes with every change. A new session reads STATUS first.

**Why.** Sessions, agents and context windows turn over constantly; the journal is the only memory they share.

**Story.** Dozens of numbered decisions in a few weeks; without the log, later sessions re-asked settled decisions and re-proposed rejected ideas. The status file grew to hundreds of kilobytes, so agents skimmed it and missed pending decisions; cross-references broke because they said "the section below" and new sections were prepended. With the format kept, several parallel sessions continued each other's work.

**Apply.** Keep `## Now` under 40 lines and STATUS under ~30 KB (archive accepted sections), refer to entries by title, take timestamps from `date`, put git commits or the no-git rollback kit behind every change. `game-journal` owns the formats.

**Leans on it:** every skill; `game-journal` owns it.

## 12. Spend deliberately

**Rule.** Agree a budget (money per provider, share of the usage limit) at kickoff. At most 4–5 parallel agents, at most one of them driving a browser. Set model and effort per agent. Check usage after each wave (`GATE-WAVE`). Prefer a fresh session over a 500k-token one.

**Why.** Usage limits and credits run out silently, and a project stalls for days when they do.

**Story.** Two back-to-back workflows of top-model agents at maximum effort exhausted the weekly limit in about an hour and left the project idle for most of a day; after the reset, about two hours burnt nearly all of the top model's weekly limit. Pilot-based estimates ran about 1.5× low. A couple of dozen paid audio takes were re-run without asking.

**Apply.** Accounts, keys and caps per provider are asked once at kickoff and live in `docs/BUDGET.md`; later skills read them and ask only `GATE-SPEND`. See `agents-and-budget.md` for heuristics, routing and the wave procedure; `game-asset-generation` owns the paid-run protocol (probe → estimate → batch under a cap).

**Leans on it:** `game-asset-generation`, `game-build`, `game-testing`, `game-studio`.

## 13. Respect the machine

**Rule.** On the user's computer: at most one agent driving browsers at a time; heavy jobs under `nice`; mute every browser you open; clean up your own orphaned browser processes; keep the computer awake and on power for long runs.

**Why.** The user works, takes calls and listens to music on the same machine; a hot laptop also produces bad measurements.

**Story.** Five browser agents overloaded the laptop during the user's video call; the run was stopped with nothing finished, and orphaned browsers kept burning CPU. Rounds of two to three agents under `nice -n 15` ran at load ~5 with no complaints. A release check stalled for hours because the laptop slept on battery.

**Apply.** Pre-flight and clean-up commands are in `agents-and-budget.md`.

**Leans on it:** `game-testing`, `game-release`, `game-performance`, `game-build`.

## 14. Fun first

**Rule.** The game is entertainment first. The creator's goal (portfolio, brand, leads, sales, learning) lives where it does not break the game: pause points, an authors screen, a helper character — never inside the core mechanics or on top of primary controls.

**Why.** A game that preaches or sells in every screen is not played, so it achieves no goal.

**Story.** The creator's business goal was written down weeks after the first concept, so brand plates, cards and links were retrofitted onto every screen and density grew until it had to be cut back. One brand line described the wrong offer and had to be rewritten. Outbound links sat 5–7 px from primary buttons and stole taps on phones until they moved 28–37 px away.

**Apply.** Ask the purpose and one success metric in the first Q&A (`game-goal-metrics` opens there); the brand layer is an optional module switched on only by that answer; every outward-facing line passes `GATE-OUTWARD`.

**Leans on it:** `game-idea`, `game-goal-metrics`, `game-story`, `game-ux-ui`.

## 15. Text is part of the design

**Rule.** One causal story a player can retell in two sentences; every rule explained before it matters; human language checked by structure, not by word lists; one letter-case register for all labels; every string fits its smallest container.

**Why.** Players read the game's text to understand what to do and why; confusing or machine-sounding text breaks both.

**Story.** A first session had 22 taps and 249 cutscene words before the first battle. An audit scan of the whole string table reported zero machine markers and a low reading grade — and the user still heard machine prose. One letter-case switch turned well over a hundred inconsistent labels per window into zero.

**Apply.** `game-writing` owns the living script in `design/script/` and its checks; `game-ux-ui` owns text budgets per screen and the case switch.

**Leans on it:** `game-story`, `game-writing`, `game-ux-ui`.

## 16. Verify before reporting

**Rule.** Re-read the output, run the check, compare with the request; list what was not checked. Verdict first, evidence attached.

**Why.** A wrong claim invites decisions on false premises, and the user cannot see what the agent did not do.

**Story.** Claims about where a string appeared and about edits "already done" were wrong; a one-word paraphrase inverted a license category. An independent checker found a dozen untraced claims in one balance report; a fresh-context reviewer found an extra enemy type, a location count mismatch and broken story links in a concept the author had called finished.

**Apply.** Before sending, list your factual claims and grep or read for each. Run the `game-fresh-eyes` agent on stage deliverables. Report format and vocabulary: `evidence-and-reports.md`.

**Leans on it:** every skill.

## 17. Canon precedence

**Rule.** An approved image beats the art-bible text; the art-bible text beats a prompt. The newest active decision in DECISIONS beats older documents. The approved script beats strings in code. The live build beats a note about it. When two sources disagree, follow this order and say which one you followed.

**Why.** Projects accumulate versions; without an order, agents pick whichever file they read first.

**Story.** A prototype was built from concept v2 while the canon was already v4–v5. Parallel sessions and tools created competing "canons" that later agents picked up by mistake. Accepted deviations that were not recorded were "fixed" back by later agents.

**Apply.** One canonical file per document and one canonical folder per asset; superseded versions get a "Superseded by …" line at the top and move to an archive; every change note lists "documents now stale". Re-locks list stale artifacts in STATUS (`stage-map.md`).

**Leans on it:** every skill.
