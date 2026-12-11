# Provider adapter: Higgsfield (first choice for images and video)

One account, many models (Nano Banana, GPT Image, Seedream, FLUX, Kling, Seedance and more) behind one CLI that takes local reference files and answers in JSON. This was the image and video channel of the source project. Facts are dated; everything drifts — verify live with the commands below. Prompt syntax is per model: open `references/prompting/<family>.md` for the model you run. Paths are relative to the skill's base directory.

**Official docs** (verified Dec 2026): CLI — https://github.com/higgsfield-ai/cli (install, `auth login`, `model list`, `generate create|cost|wait|get|list`, `account credits|transactions`, `workspace list|select|unset`); model catalog with every job type and its flags — https://github.com/higgsfield-ai/cli/blob/main/MODELS.md. Check `higgsfield model --help`, `account --help` and `workspace --help` for the exact subcommands of your build.

## Setup and auth

1. Check the package before installing: `npm view @higgsfield/cli name version repository.url` — install only if the repository is `github.com/higgsfield-ai/cli`.
2. Install one way: `npm install -g @higgsfield/cli`, `brew install higgsfield-ai/tap/higgsfield`, or the official install script from that repository. Check: `higgsfield --version` (aliases: `higgs`; older builds also `hf`).
3. Sign in: `higgsfield auth login` opens a browser for OAuth. Ask the user to run it **in their own terminal** — it waits for the user to approve; the agent never types a password and never runs it in the background. Done when the terminal says it authenticated.
4. Workspace: `higgsfield workspace list --json`, then `higgsfield workspace select <id>` (some builds: `workspace set <id>`; check `higgsfield workspace --help`). Without it commands answer "No workspace selected". Generations charge the selected workspace.
5. Balance: `higgsfield account credits --json` (some builds also have `account status`); history: `higgsfield account transactions --size 5`. Add `--json` to any command.
6. Money per credit: read the provider's pricing page at kickoff and record "≈ $X per credit, <month year> — verify" in `docs/BUDGET.md`; never invent a rate.

The Higgsfield connector for chat apps (MCP) is an alternative channel. As of Dec 2026 it first exposed only read tools (balance, workspaces, models, history) and later could generate; it also dropped mid-session. Keep a fallback: the user generates on the website, the agent pulls results by id from history.

## Live catalog and parameter schema

- `higgsfield model list --json` — the catalog (over a hundred models as of Dec 2026; it changes; a search for "gpt image" through the connector returned nothing while `model list` had it). Re-check at the start of each session.
- `higgsfield model get <job_type> --json` — the parameter schema of one model: names (`aspect_ratio` or `aspect-ratio`, `resolution`, `quality`, `background`, `duration`, start/end image fields…), allowed values, reference limits. Write prompts and flags from this output, not from memory.
- No model on the platform had a negative-prompt field (as of Dec 2026). Exclusions go into the prompt text, positively.
- Job types are not the marketing names, and they drift (as of Dec 2026 — verify live): in the official catalog Nano Banana Pro is `nano_banana_2` and the model marketed as Nano Banana 2 is `nano_banana_flash`; the source project ran Nano Banana Pro as `nano_banana_pro`, so both ids have been seen. GPT Image is `gpt_image_2_5 --variant flare|sunburst` (2.6 only if `model list` shows it). Always run `model list` first and use the id it shows.

## The run recipe (job id before polling)

```bash
A=<skill-base>/../game-art-direction/scripts          # canon.py, prompt_lint.py (owned by game-art-direction)
higgsfield model list --json > docs/providers/higgsfield-models.json  # step 0: find the job type named "Nano Banana Pro"
JT=nano_banana_2      # the id model list shows for Nano Banana Pro (as of Dec 2026; NOT nano_banana_flash = "Nano Banana 2")
higgsfield model get "$JT" --json                      # flags, aspect values, reference limit
P=art/characters/maren/prompts/stand-v1.md             # prompt file (canon.py build + check + prompt_lint passed)
mkdir -p art/characters/maren/jobs; T=art/characters/maren/jobs/stand-v1.prompt.txt
python3 "$A/canon.py" extract --root . "$P" > "$T"     # only the text that goes to the model
higgsfield account credits --json > art/characters/maren/jobs/balance-before.json
higgsfield generate create "$JT" --prompt "$(cat "$T")" \
  --image-references art/characters/maren/approved/sheet-v1.png \
  --aspect_ratio 4:5 --resolution 2k --json > art/characters/maren/jobs/stand-v1.create.json
# the id may come back as an object or as a bare string: parse defensively
ID=$(python3 -c 'import json,sys; t=open(sys.argv[1]).read().strip()
try: j=json.loads(t)
except ValueError: j=t
print(j if isinstance(j,str) else (j.get("id") or j.get("job_id") or (j.get("job") or {}).get("id")))' art/characters/maren/jobs/stand-v1.create.json)
python3 <skill-base>/scripts/gen_log.py add --root . --status started --job-id "$ID" --kind image --provider higgsfield \
  --model "$JT" --asset characters/maren --purpose "stand v1" --prompt-file "$P" \
  --ref art/characters/maren/approved/sheet-v1.png --param aspect_ratio=4:5 --param resolution=2k
higgsfield generate wait "$ID" --wait-timeout 10m --json > art/characters/maren/jobs/stand-v1.result.json
higgsfield generate get "$ID" --json      # true model in job_type; server-side prompt and references
# download the result URL from the JSON to art/characters/maren/raw/stand-v1-a.png (curl -o), check size and ratio
higgsfield account credits --json > art/characters/maren/jobs/balance-after.json
python3 <skill-base>/scripts/gen_log.py update --root . --job-id "$ID" --status ok --output art/characters/maren/raw/stand-v1-a.png \
  --cost <before-after> --cost-source balance_delta
```
Flag spellings differ between models and CLI versions (`--aspect_ratio` vs `--aspect-ratio`, `--image-references` vs `--image`): take them from `model get` and `generate create --help`. Keep `jobs/*.json` out of the shipped build.

## Real price

`generate cost` hung and never answered in the source project (Dec 2026; newer CLI docs describe it for workflows). Price = balance before − after, or the matching line of `account transactions`. One Nano Banana Pro 2k image showed 2 credits in most runs and 4 in some; on plans marketed as unlimited some runs were not charged at all. Measure, don't assume.

Prices measured in the source project (credits, as of Dec 2026 — verify with a probe; no public price list was found). Credits are not money: convert with the per-credit rate recorded in BUDGET.

| Model (job type may differ; check `model list`) | Setting | Credits |
|---|---|---|
| Nano Banana Pro | 2k image or edit | ≈ 2 (some runs 4) |
| Nano Banana Pro | 4k map 21:9 | ≈ 4 |
| Nano Banana 2.1 | 2k | ≈ 2 |
| GPT Image, Sunburst variant (the source project ran 2.6; the catalog lists `gpt_image_2_5`) | 2k avatar 1:1, quality high | ≈ 2 |
| GPT Image, Sunburst variant | 4K backdrop 16:9 | ≈ 3.25 |
| GPT Image, Flare variant | 2k / 4K | ≈ 2.25 / ≈ 3.5 |
| GIF generation | 512 px, 16 frames | ≈ 1.25 |
| Kling 3.0 pro (image-to-video) | 5 s 16:9 / 10 s; unknown if sound was on (`--sound` defaults to on) | ≈ 8.75 / ≈ 17.5 |
| Kling 3.0 std | 5 s 1:1; sound unknown | ≈ 7.5 |
| Seedance (job type from `model list`) | 1080p clip; unknown if audio was on (`--generate_audio` defaults to true) | ≈ 80 (rejected as too expensive for background loops) |

Re-measure video prices with sound off: the defaults add audio you pay for and a background loop does not use.

Planning numbers: a concept-art pass for a small 2D game (heroes with variants, a few enemy families, a tower family, a handful of maps, cutscenes, two video loops) is about 800 credits over a few days; one HD art day (avatars, figures, animation frames, 4K backgrounds, loops) ≈ 255 credits. More in `references/benchmarks.md`.

## Limits

- Default aspect ratio of Nano Banana Pro is 1:1 with no "auto": a four-figure sheet without an explicit ratio came out stretched. Always pass the ratio and name it in the prompt.
- Nano Banana Pro: up to 14 references, high fidelity for about 5 (documented split ~6 objects / 5 characters / 3 style; check the current docs); `--resolution` 1k / 2k / 4k, default 2k.
- Video (MODELS.md, as of Dec 2026 — verify with `model get`): `kling3_0 --sound` defaults to `on` and `seedance_2_0 --generate_audio` to `true` — pass `--sound off` / `--generate_audio false` for silent loops; Kling's `--aspect_ratio` defaults to 16:9 and takes only 16:9, 9:16 or 1:1 (set it, then check the output size); Kling `--duration` is whole seconds (3–15 on Kling 3.0, default 5); the end frame flag is `--end-image`; Seedance takes at most 9 images and 12 files in all.
- GIF: size a multiple of 16, 2–64 frames.
- Face-identity training from photos of a real person is not suitable for cartoon characters (and do not generate real people).

## Refusals and errors

| Symptom | Meaning | Do |
|---|---|---|
| `{"error_type":"only_mcp_usage_on_trial_is_available"}`, exit code 3 | Trial plan: CLI generation not allowed; no job, no charge | One-line fact to the user; options: generate on the website and the agent pulls results, or a paid plan (the user's call, not a gate). Do not retry |
| "No workspace selected" | Workspace not set | `workspace list` → `select` |
| HTTP 520 "failed to PUT media bytes" on a reference upload | Upload failed; no job created, no charge | Stop the batch and report. No retry loop |
| Upload host blocked or results CDN 403 (seen from a sandboxed or cloud session) | Network policy | The user uploads through the website's media widget, or run from the user's machine |
| Content-filter refusal ("nsfw") | Keyword filter; refusals were not charged | `references/prompt-craft.md` §7: diff, rephrase, retry the same operation once |
| Gallery shows a different model name | Gallery label is wrong | Read `job_type` from `generate get <id> --json` |
| Create crashed after the job started | The id may still exist | `generate list --json` or `account transactions`, then `generate get <id>`; never re-create |

Known trigger words (as of Dec 2026): firearm words (gun, rifle, pistol grip, stock, barrel, muzzle, trigger, blaster, weapon), "strip", "stripe down", "see-through". Edits that remove recurring artifacts were sometimes refused too (2 of 3 attempts in one case).

## Download

The result JSON holds the file URL. Download at once with `curl -fsSL -o <raw path> "<url>"`; verify pixel size and aspect ratio (Pillow: `Image.open(p).size`) and alpha when you asked for transparency. Never overwrite an earlier take; never put result URLs into files the game ships.

## Day-one live probe checklist

- [ ] `higgsfield --version`; package verified before install
- [ ] The user ran `auth login` in their terminal; `workspace select` done
- [ ] `account credits` read and recorded (balance before); ≈ $ per credit from the pricing page recorded in BUDGET with the month
- [ ] `model list` contains the models the asset plan names, and you noted the job type of each (Nano Banana Pro ≠ `nano_banana_flash`); `model get` schema saved for each (aspect names, resolution values, reference limit, background/transparency, duration, sound/audio defaults)
- [ ] ⛔ GATE-SPEND for one job; job created without `--wait`; id written to the log first
- [ ] Result downloaded; size, ratio, alpha checked; shown inline
- [ ] `generate get --json` → true `job_type`
- [ ] Balance after → real price, written to `docs/BUDGET.md` with the date
- [ ] Reference upload works from this machine (else plan the website upload)
- [ ] Trial or plan limitation noted in one line if it blocks anything
