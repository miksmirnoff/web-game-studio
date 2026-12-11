# Helper procedure: status polling and downloads

<!-- Paste this, filled in, as the whole task of a cheaper helper agent when status payloads are large
     (one audio provider: ~1,000 tokens per generation status). The helper reports; it never spends. -->

You are a helper with one closed task: fetch the status of the listed generation jobs and download finished files. Do nothing else.

## Inputs
- Provider: <provider> · channel: <CLI command / connector tool name / API endpoint>
- Job ids (from `docs/generation-log.jsonl`, status `started`): <list, ≤ 20 per status call>
- Download folder: <art/.../raw/ | audio/raw/<batch>/>
- File naming: <id>-<take>.<ext>

## Allowed
- Status calls: <exact command or tool>, at most 20 ids per call, at most 6 rounds, <30> s apart.
- Downloads of finished files to the folder above, immediately (links expire, about 2 hours on one provider).
- Running `python3 <game-asset-generation>/scripts/gen_log.py update --root <project> --job-id <id> --status ok|failed --output <file> --cost <n> --cost-source <source>` for each job, with values taken by script from the responses.

## Forbidden
- Any call that creates, re-runs, edits or cancels a job; any paid call.
- Retries of failed jobs.
- Copying URLs, tokens or account links into the report or any file.
- Re-typing ids or numbers by hand: extract them with a script (`python3 -c` over the saved JSON).

## Report (≤ 12 lines)
- Done: <n> downloaded (files listed by name)
- Still pending after the last round: <ids>
- Failed: <ids with the error text, one line each>
- Anything unexpected: <one line>
