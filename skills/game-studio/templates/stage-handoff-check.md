<!-- Stage-end handoff check. Fill it when a stage skill finishes; paste the filled block into that stage's STATUS log entry under "Checked". Any "no" blocks the route to the next skill until fixed or the user accepts it (record that decision). -->

#### Handoff check — <skill> → <next skill> (<YYYY-MM-DD HH:MM>)

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | Every Produces file exists and is not an untouched template | <yes/no> | `stage_status.py` row: <status> |
| 2 | Deliverable matches the request: named elements present; extras listed as "beyond your request" | <yes/no> | <list> |
| 3 | Gate or decision checkpoint passed with the user's words verbatim | <yes/no/n.a.> | <GATE-… or checkpoint: …> → <D-…> |
| 4 | Locks row written or updated in the format of game-studio's `references/gates.md` §2 (artifact path, version, gate id or `checkpoint: <name>`, decision, State: open / pending / locked / re-locked / n/a / stale) | <yes/no/n.a.> | STATUS › Locks; `stage_status.py` prints no Locks or header error |
| 5 | STATUS Now updated (stage, next, waiting list) and log entry written | <yes/no> | <entry title> |
| 6 | Rejections of this stage written as TASTE rules; new terms in GLOSSARY | <yes/no/none> | <sections> |
| 7 | Re-lock: downstream stale artifacts listed with owner skills | <yes/no/n.a.> | STATUS › Stale |
| 8 | Independent check by `game-fresh-eyes`; factual findings fixed or rejected with evidence | <yes/no/n.a.> | <report path> |
| 9 | Scripts, logs and evidence out of scratch folders | <yes/no> | <paths> |
| 10 | Usage and spend within caps; report line written | <yes/no> | <usage %, credits> |

**Not checked:** <list or "nothing">
**Next:** <skill> — <reason in one line>
