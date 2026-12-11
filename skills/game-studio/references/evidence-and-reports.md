# Evidence and reports

How every skill reports to the user and to the journal: verdict first, evidence attached, honest scope at the end. One vocabulary for the whole plugin so reports from different skills and agents read the same.

## 1. Report shape (chat and `reviews/` files)

Example values below are fictional (Fog Watch); never copy them into the user's reports.

```
<VERDICT in one line: READY / NOT READY · done / not done · deployed / not deployed · approved / waiting>

What changed (3–6 bullets, in what the player sees)
- …

Checks (each with a count and evidence)
- [measured] smoke run, 16/16 steps, 0 console errors — reviews/2027-03-02_slice-smoke/summary.txt
- [by code] Pip's dive damage reads from data/units.json — game/src/sim/units.ts:41
- …

Checked / Not checked
- Checked: Chromium desktop 1300×750 and phone 844×390, sound muted
- Not checked: real iPhone, Safari, Firefox, sound by ear, the build behind the password, smoothness by eye

Decided by me (veto-able)
1. Kept the old title screen music while the new theme waits for your pick.

Waiting for you (numbered; each with a recommendation and what it blocks)
1. **Waves per night** — 8 or 10? I'd take 8, because a night then lasts about 4–5 minutes and sessions are 5–10 minutes. Blocks: balance pass.

Rollback: git revert 3e1a9c0 · site: republish deploy 64f2… (or "none needed — docs only")
Usage: 4% of this week's project cap (overall 31% of 70%); credits: 12 of 150
One question: Run the balance pass with 8 waves per night?
```

Rules:
- **Verdict first.** The first line answers the request. Never bury NOT READY under good news.
- **Player terms.** Describe changes and trade-offs as what the player sees and feels, with one concrete number: "a new wave every 30 seconds, so a night lasts about four minutes and a 5-minute session fits one night and its result screen" — not internal counters. A report written in internal terms stalled a decision ("didn't understand anything"); the rewrite in player terms got an immediate pick.
- **Numbered visible problems, not process.** A fix proposal lists "1. the pause button overlaps the gold counter on phones → move it 12 px left", not "pass 1: layout audit".
- **Keep the "Waiting for you" list stable** and repeat it compactly in every report until each item is answered; record answers verbatim. A stable numbered list let the user close seven scattered decisions in one message.
- **Short in chat, long in files.** Long reports go to `reviews/YYYY-MM-DD_<topic>.md`; chat gets the verdict, the top findings and the question. A non-developer creator also gets a 3–5 line status, or a one-screen checklist instead of a long document.
- **Final artifacts without meta-commentary.** When the user asks for a document, deliver the document; open questions go in one short list in chat, not inside the document. Mention off-task housekeeping at most once per session.

## 2. Evidence

Every claim carries its evidence or its tag:

| Tag | Meaning | Evidence to attach |
|---|---|---|
| `[measured]` | Ran it and observed the result | Command, environment (browser, viewport, DPR, GPU or headless, power, load average), numbers, output path or screenshot path |
| `[by code]` | Read the code or data, did not run it | File and line |
| `[inferred]` | Reasoned from other facts | The facts it rests on |
| `[not checked]` | Not verified | Why, and who can check it (often: the user on a real device) |

Evidence forms: screenshot paths (in `reviews/<date>_<topic>/` — never in a session scratch folder), command output (exit code, summary lines), counts ("135 cases × 5 windows"), hashes and fingerprints for builds, job ids for generations. Every number in a report links to a saved raw file or a command that reproduces it.

A test that could not have exercised its target is a failure, not a pass (a click test on a hidden button "passed" without clicking anything).

## 3. Finding vocabulary

Classify every flag, finding or complaint into exactly one:

| Word | Meaning | Action |
|---|---|---|
| **defect** | Wrong behavior or look the player will meet | Fix (or ask if the fix is in the user's design domain) |
| **artifact** | Produced by the measurement or capture, not by the game (screenshot mid-transition, headless rendering, busy machine) | Prove it by a repeat; do not fix the game |
| **expected** | A change caused by an edit we made on purpose (new words widen a label) | Name the edit; accept with `GATE-BASELINE` |
| **taste** | Not wrong, a matter of preference | The user decides; record the answer in `docs/TASTE.md` |

For audits add severity (blocker / major / minor / polish) and the basis (measurement or taste, with frame or code line).

## 4. Findings table (for `reviews/` files)

```
| # | Severity | What the player sees | Where (screen, viewport) | Evidence | Class | Fix proposal | Effort | Needs new art? |
|---|---|---|---|---|---|---|---|---|
| 1 | major | Pause button covers the gold counter | battle, 844×390 | reviews/2027-03-02_ui-audit/battle-844.png | defect | move the counter into the top strip | 0.5 h | no |
```

File name: `reviews/YYYY-MM-DD_<topic>.md` (date from `date '+%Y-%m-%d'`), with a `reviews/YYYY-MM-DD_<topic>/` folder for screenshots and raw output.

## 5. Verify before sending

1. List your factual claims ("X is in Y", "I changed Z", "N tests pass", "the batch cost W").
2. Check each against a file read, a grep or tool output; regenerate numbers from data.
3. Compare the result with the user's request: every named element present? anything added that was not asked for (list it under "beyond your request")?
4. Quote third-party terms verbatim with section and document; never paraphrase a license category.
5. For stage deliverables and long reports, run the `game-fresh-eyes` agent (independent, no project context) with the original request and the deliverable paths; fix or explicitly reject each finding with evidence. Its findings on facts, counts and contradictions are blocking; its style opinions are suggestions raised once and never override the user's taste.
6. If something you already sent was wrong, correct it explicitly in the next message.

## 6. Progress during long work

At launch of any background or queued work: what runs, the ETA, when you will report. Then every 30–60 minutes (or on any wait over 15 minutes): elapsed time, current step, files changed, what is not done, whether the live site changed, the next ETA, and anything the user can decide meanwhile. Re-estimate from measured step times; never guess outcomes or quote a helper's unverified numbers.

## 7. Questions inside reports

End with at most one question, closed, naming the exact object, with a recommendation. When asking about a UI element, attach a screenshot or crop of it in context and say when the player sees it; never use internal component names.
