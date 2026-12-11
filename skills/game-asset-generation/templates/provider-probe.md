# Provider probe — <provider> — <YYYY-MM-DD>

<!-- Save as docs/providers/<provider>.md in the game project (create docs/providers/ if needed; add the row to the
     STATUS project map). One file per provider; append a new dated section when you re-probe.
     Copy the checklist from the adapter (references/providers/<provider>.md) and fill in what you measured.
     Never write keys, tokens, signed URLs or links with login codes here. -->

## Channel
- Access: <CLI version / API / connector in a chat app / website + agent pulls results>
- Account and workspace: <name or "default"> · plan as stated by the provider: <one line, no analysis>
- Auth done by the user on: <date> · key in env var: <NAME> (value never recorded)

## Catalog and schema (what this project will use)
| Model id (from the job record) | Asset class | Parameters that matter (names as in the schema) | Reference limit | Negative field | Transparency |
|---|---|---|---|---|---|
| <job type from model list, e.g. nano_banana_2> | <characters, items> | <aspect_ratio, resolution> | <14> | <no> | <no> |

## Probe results
| Model | Settings | Job id | Balance before → after | Real price | Estimator said | Output checked (size, ratio, alpha, duration) |
|---|---|---|---|---|---|---|
| <model> | <2k, 4:5> | <id> | <122 → 120> | <2 credits> | <n/a / hung> | <1856×2304, 4:5, no alpha — ok> |

## Limits and quirks found
- <e.g. job id returned as a bare string; reference upload works from this machine; queue ~50>

## Refusals and errors seen
| Date | Model | Error / refusal | Charged? | Trigger or cause | What worked |
|---|---|---|---|---|---|

## Checklist
- [ ] Setup verified (version, auth by the user, workspace)
- [ ] Catalog read; schema saved for each planned model
- [ ] One job under GATE-SPEND; id logged before polling
- [ ] Result downloaded, checked and shown
- [ ] Real price from balance or transactions; written to docs/BUDGET.md
- [ ] Model id confirmed from the job record
- [ ] Blocking plan facts, if any, told to the user in one line
