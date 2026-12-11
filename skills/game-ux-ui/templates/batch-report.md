# UI pass {{N}} — {{layout / roles and ranks / register and details}}: report

<!-- File: reviews/YYYY-MM-DD_ui-pass{{N}}.md, screenshots in reviews/YYYY-MM-DD_ui-pass{{N}}/.
     Write it in the user's language. Replace every {{…}}. -->

**Verdict:** {{done / partly done}} — {{n}} of {{n}} planned items changed; {{n}} left as is (reasons below). Approved by {{D-NNN}}.

**Live vs local:** live: {{deploy id / "unchanged since <deploy id>"}}; local only: {{this pass}}.

## What changed (as the player sees it)

| # (audit finding) | Change | Windows checked | Before | After |
|---|---|---|---|---|
| {{1}} | {{Retry fits on small phones}} | {{all 6}} | {{reviews/…/before/phone-s/result.png}} | {{reviews/…/after/phone-s/result.png}} |

## Left as is

| # | Why | Open question? |
|---|---|---|
| {{5}} | {{shop prices as primary: taste, asked in "To decide"}} | {{yes — Waiting on the user #2}} |

## Checks

- `ui_report.py findings` before → after: {{n major → n major}} ({{paths}})
- `case_scan.py`: {{CLEAN / n flags}}
- Visual diff of screens outside this pass: {{no change / n expected}} (`../game-testing/scripts/visual_diff.py`)
- New baseline: {{not requested / requested via GATE-BASELINE}}

## Checked / Not checked

- Checked: {{…}}
- Not checked: {{real phones, Safari, canvas UI by eye only, …}}

Rollback: {{git revert <sha> / bash <skill-base>/../game-journal/scripts/snapshot_patch.sh --root . rollback <id> --apply}}

**Next:** pass {{N+1}} — {{scope}}, about {{h}} h. Proceed?
