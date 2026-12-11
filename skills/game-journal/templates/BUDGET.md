# BUDGET — <Game title>

> Agreed limits for money and for the agent usage limit, the accounts the project may use, the approvals given, and running totals. Accounts, keys and caps are asked once, at kickoff (skill game-studio); stage skills read this file and never ask the budget question again — they ask GATE-SPEND per run, or ask for a cap only when a provider has none here. Money totals come from the generation log (`docs/generation-log.jsonl`) via `gen_log.py summary` (skill game-asset-generation), never from memory or estimates. Which paid plan or tier the user is on is the user's business: record a blocking fact in one line with its source, never analyze it here. No secret values in this file: write where a key lives (an environment variable name), never the key.

## Accounts and keys
| Asset class | Provider | Account or key | Where the key lives | Default for |
|---|---|---|---|---|
| <images / video> | <e.g. Higgsfield> | <has account / account + API key / none> | <e.g. CLI login (`higgsfield auth login`, run by the user); env OPENAI_API_KEY> | <concept art, style frames, sheets> |
| <music / SFX> | <e.g. ElevenLabs> | <…> | <e.g. env ELEVENLABS_API_KEY> | <SFX, music> |
<!-- Asked at kickoff for images/video (Higgsfield, OpenAI, Google, fal.ai, Replicate, local) and audio (ElevenLabs, other, none). Defaults follow what the user already has; with nothing and a budget for it, the recommendation is Higgsfield for images and video and ElevenLabs for audio (alternatives in game-asset-generation/references/providers/); with a budget of about zero, the free route (<game-studio base>/references/kickoff.md §2). -->

## Caps
<!-- Caps come from the user's stated budget, never above it. Money next to every unit: "≈ $X as of <month year> — verify on the pricing page" (read the price per credit at kickoff; if unknown, "≈ $ unknown — read it from the first probe"). Budget about zero: no paid row; the free route per asset type (code-drawn art, CC0 packs with license per file, procedural SFX, CC0 / CC-BY music with attribution) is recorded under Accounts and keys as provider "free route". -->
| Provider | Unit | Cap for this project | ≈ money (as of month year — verify) | Per-batch cap | Retries of failed / rejected items | Agreed |
|---|---|---|---|---|---|---|
| <e.g. Higgsfield> | <credits> | <e.g. 250 credits> | <≈ $… as of <month year>, or "unknown — read from the first probe"> | <e.g. 40 credits> | <uncharged failures retried within the batch; rejected takes need a new yes> | <D-NNN> |
| <e.g. ElevenLabs> | <credits> | <…> | <…> | <…> | <…> | <D-NNN> |

## Agent usage limits
<!-- Asked at kickoff in plain words ("I recommend up to about half of your weekly usage and at most 3 helpers — ok?"); the details below are the agent's to fill. -->
- **Share of the weekly usage limit this project may use:** <e.g. ≤ 50% overall; scarcest model ≤ 50%> (D-NNN)
- **Billed per API call instead (no weekly limit):** <money cap for Claude usage, e.g. ≤ $20 for the project | n/a> (D-NNN)
- **Reserve that must stay free for the user's other work:** <e.g. 50%>
- **Max parallel agents:** <up to 3 helpers>, of which at most **1** drives a browser
- **Stop and ask when:** one wave may exceed ~10% of the weekly limit, or any cap is near
- **Report line:** every report ends with "usage: X% of cap A, Y% of cap B"

## Model routing
<!-- The agent's proposal from <game-studio base>/references/agents-and-budget.md §3, shown to the user once as one recommendation ("ok?"), not asked as a question. -->
| Work | Model | Effort | Why |
|---|---|---|---|
| <showcase visuals, code-drawn hero art> | <strongest model> | <high> | <players see the difference> |
| <engineering, balance, integration> | <cheaper capable model> | <medium/high> | <no visible difference> |
| <read-only verification> | <small model> | <low> | <cheap, fresh eyes> |

## Machine
- Calls on this machine: <yes/no> · Laptop on battery: <yes/no> · Browser checks while the user works: <yes, one browser, nice, muted / no>

## Approvals (the user's words, verbatim)
| Date | What | Amount | The user's words | Spent | Note |
|---|---|---|---|---|---|
| <YYYY-MM-DD HH:MM> | <probe: model, 1 item> | <price unknown until charged> | «<yes>» | <actual charge> | <…> |

## Running totals
<!-- Paste the output of `gen_log.py --root . summary` (see its --help) with the time you ran it. Do not type totals by hand. -->
- <YYYY-MM-DD HH:MM> — <provider>: <amount> <unit> of <cap> (<n> jobs, <n> failed, <n> rejected)

## Wave ledger (agent usage)
| Date | Wave | Agents × model × effort | Estimate | Actual | Why different |
|---|---|---|---|---|---|
| <YYYY-MM-DD> | <e.g. UI audit> | <3 × mid model × high> | <≈ 3%> | <4.5%> | <lead's own checks not in the estimate> |
