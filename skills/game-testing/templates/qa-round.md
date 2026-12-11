# QA round <n> — <Game title> — <YYYY-MM-DD>

<!-- Only after GATE-SLICE and a GATE-WAVE yes. game-testing references/qa-rounds.md. -->

**Verdict:** <findings by severity · fixed · deferred · waiting on the user>
**Gate:** GATE-WAVE — <D-0NN>: <agents, models and effort, usage estimate> · usage after: <…>
**Build:** fingerprint `<fp>` · sources frozen during the round: <yes/no>

## Finders
| Lens | Agent / model / effort | Browser? | Output |
|---|---|---|---|
| click playtest | <…> | yes (one at a time) | <reviews/…/finder-click.md> |
| platform | <…> | yes (after the first) | <…> |
| simulation | <…> | no | <…> |
| UI | <…> | no (screenshots) | <…> |
| concept check | <…> | no | <…> |

## Findings
| ID | Severity | Area | Files | Evidence | Repro | Suggested fix | Confidence | Class |
|---|---|---|---|---|---|---|---|---|

## Triage
| ID | Decision (fix / ask the user / defer / reject) | Lane | Reason |
|---|---|---|---|

## Lanes (each owns its files)
| Lane | Files owned | Agent |
|---|---|---|
| gameplay | <game/src/sim/**> | <…> |
| UI and platform | <game/src/ui/**, game/index.html> | <…> |
| visuals | <game/src/render/**> | <…> |

## Verifier
- [ ] All suites rerun: <counts>
- [ ] Full flow in Chromium and WebKit: <steps passed>
- [ ] Stale screenshots listed: <…>
- [ ] `game/tests/COVERAGE.md` updated

## Ops log
| Time | Action | PIDs | Why |
|---|---|---|---|

## Not checked
- <…>
