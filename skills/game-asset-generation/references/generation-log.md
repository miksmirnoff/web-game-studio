# The generation log: `docs/generation-log.jsonl`

Open this when you log a job, record a verdict, total the spend, or prepare a release. Paths are relative to the skill's base directory; paths inside log records are relative to the game project root.

One file per project, one JSON object per line, append-only, written only by `scripts/gen_log.py` (or by `scripts/elevenlabs_batch.py`, which calls it). It replaces the per-tool logs (CSV for images, TSV per audio batch, a sha list for icons) that the source project ended up with: one schema for image, video, audio and 3D.

## Why it exists

- **Never pay twice.** A job id written before polling can be fetched after a crash.
- **Trace taste.** When the user says "go back to that one", the record leads to the exact prompt file, parameters and parent image. In the source project the user returned to an image made by an earlier prompt version; later versions carried a reviewer's "improvements" the user never chose, and three prompt versions were thrown away.
- **Real spend.** Totals come from the log and the balance delta, not from memory or a helper's transcription.
- **Provenance at release.** Which provider and model made each shipped file, when, under which job id.

## Record

```json
{"ts":"2026-01-31T14:05:00Z","kind":"image","provider":"higgsfield","model":"nano_banana_2",
 "job_id":"…","asset":"characters/maren","purpose":"sheet v2",
 "prompt_file":"art/characters/maren/prompts/sheet-v2.md",
 "refs":["art/characters/maren/approved/sheet-v1.png"],
 "params":{"resolution":"2k","aspect_ratio":"4:3"},
 "cost":{"amount":2,"unit":"credits","source":"balance_delta"},
 "status":"ok","output":"art/characters/maren/raw/sheet-v2-a.png",
 "verdict":"pending","note":"","parent_job_id":"…","sha256":"…"}
```
(One line in the file; wrapped here for reading.)

| Field | Meaning |
|---|---|
| `ts` | UTC time of this state |
| `kind` | `image` \| `video` \| `audio` \| `3d` |
| `provider`, `model` | the model id **from the job record**, not a gallery label |
| `job_id` | the provider's id; for synchronous APIs without one, a local id like `sfx-pilot-01:ui.click:a` |
| `asset` | asset id from the asset plan or audio plan, e.g. `characters/maren`, `audio/ui.click` |
| `purpose` | short: "sheet v2", "stand frame", "pilot take b" |
| `prompt_file` | the prompt file that ran (never edited afterwards: it is part of the log) |
| `refs` | reference files or job ids in prompt order (Image 1 first) |
| `params` | model parameters as sent (aspect, resolution, duration, seed …) |
| `cost` | `amount`, `unit` (credits, usd, seconds of GPU), `source`: `balance_delta` \| `transactions` \| `response` \| `estimate` \| `none` |
| `status` | `started` (id saved, not finished) \| `ok` \| `failed` \| `refused` |
| `output` | the downloaded file in `art/…/raw/` or `audio/raw/…` |
| `verdict` | `pending` \| `approved` \| `rejected` |
| `note` | one line: refusal trigger, defect, what changed |

Optional: `parent_job_id` (the approved image this was edited from), `batch`, `take`, `sha256` (added automatically when the output exists), `user_words` (verbatim, original language), `balance_before`, `balance_after`, `requested_units` / `delivered_units` (seconds of audio or video), `error`, `refusal_trigger`.

**One job, several lines.** The file is append-only. A job typically has three lines: `started` → `ok` → a verdict. The **last** line for a (provider, job_id) pair is its current state; `list`, `summary` and `provenance` read only that.

## Commands

```bash
G="python3 <skill-base>/scripts/gen_log.py"   # run from the game project root; every call passes --root .

# 1. before polling: save the id
$G add --root . --kind image --provider higgsfield --model nano_banana_2 --job-id "$ID" \
  --asset characters/maren --purpose "sheet v2" \
  --prompt-file art/characters/maren/prompts/sheet-v2.md \
  --ref art/characters/maren/approved/sheet-v1.png \
  --param resolution=2k --param aspect_ratio=4:3 --status started

# 2. after download and the balance check
$G update --root . --job-id "$ID" --status ok --output art/characters/maren/raw/sheet-v2-a.png \
  --cost 2 --cost-source balance_delta

# refusal (not charged): record the suspected trigger
$G add --root . ... --status refused --cost 0 --cost-source balance_delta --refusal-trigger "stripe down"

# 3. the user's verdict, verbatim
$G update --root . --job-id "$ID" --verdict approved --user-words "yes, this is her"

$G validate --root . --check-files         # broken lines, missing files, jobs stuck in 'started'
$G list --root . --status started       # what to fetch by id after a crash
$G list --root . --asset-prefix characters/maren
$G summary --root . --by provider,model   # or: day | provider | model | kind | batch | asset
$G summary --root . --by day --since <YYYY-MM-DD> --json
```
`<skill-base>` is this skill's base directory. `--root` and `--log` work before or after the subcommand; `--log` overrides the default `<root>/docs/generation-log.jsonl`.

## Rules

- Write `started` **before** waiting for a result, for every provider. The Higgsfield recipe and `elevenlabs_batch.py` do this.
- Log refusals and failures too: refusals teach the trigger list; failures explain spend gaps.
- Record rejected job ids with a one-line reason so a rejected image is never used as a reference.
- Record the parent job id for every edit; edits must come from the latest approved image.
- Verdicts come from the user (pasted review-page choices or chat words). The agent may mark its own logic-level defects in `note`, never `rejected` on the user's behalf for a taste call. Keep every take: in the source project an "obviously defective" video loop the agent redid (8.75 credits) became the one the user picked.
- `validate` before reporting a batch done; `validate` warns about jobs still `started`.

## Running totals in `docs/BUDGET.md`

Paste the output of `summary` with the time you ran it under "Running totals". Never type totals by hand. If `summary` shows costs with source `estimate`, reconcile them against the provider balance or transaction log and say what is still estimated.

## Provenance register at release

`game-release` asks for it before a public launch; any skill may run it.

```bash
python3 <skill-base>/scripts/gen_log.py provenance --root . --shipped game/dist/assets \
  --map docs/asset-map.json --format md --out reviews/YYYY-MM-DD_asset-provenance.md
```
- For each shipped file it finds the generation record by: an explicit map (`{"game/dist/assets/maren.webp": "art/characters/maren/raw/stand-v1-b.png"}`, for files converted, cropped or renamed by the build), then the exact path, then the sha256, then the file name (marked "name (verify)").
- Columns: shipped file, sha256 prefix, match method, provider, model, job id, date, source output, prompt file, verdict.
- Files without a record are listed as `none` (code-drawn, hand-made, third-party, or unlogged). Ask the user which; do not guess.
- `--strict` exits 1 when any shipped file lacks an approved record — use it in a release checklist.
- The register is facts only. Do not add license analysis; if the user asks, quote the provider's terms page with its URL and date.

`game-build`'s asset manifest (`<skill-base>/../game-build/scripts/asset_manifest.py`, owned by `game-build`) knows which source each shipped file came from; when it exists, generate `docs/asset-map.json` from it instead of by hand.
