# Provider adapter: local generation with ComfyUI

General practice (not from the source project).

**Official docs** (verified Dec 2026): https://docs.comfy.org/ and the server routes https://docs.comfy.org/development/comfyui-server/comms_routes. Prompt syntax for local FLUX and SD/SDXL checkpoints: `references/prompting/comfyui-local.md`.

For users with a capable GPU (or Apple Silicon with enough memory) who prefer no per-image cost, offline work or open-weight models with LoRAs trained on their own approved art. It is also one of the zero-budget routes for style frames (`../game-art-direction/references/model-probe.md` §Zero-budget). Paths are relative to the skill's base directory.

## Hardware check (before anything is installed or downloaded)

Run these read-only commands and tell the user the result in plain words:

| What | macOS | Linux / Windows with NVIDIA |
|---|---|---|
| GPU and its memory | `system_profiler SPDisplaysDataType` (Apple Silicon shares memory: `sysctl -n hw.memsize`) | `nvidia-smi --query-gpu=name,memory.total --format=csv` |
| Free disk | `df -h .` | `df -h .` / `Get-PSDrive C` |

Rough needs (approximate, as of Dec 2026 — verify live on each model's page before downloading):

| Model type | GPU memory to run | Download |
|---|---|---|
| SD 1.5 checkpoint | about 4 GB | about 2–4 GB |
| SDXL checkpoint | about 8 GB | about 6–7 GB |
| FLUX.1 class (with its text encoders) | 12 GB or more; quantized builds need less | about 12–35 GB, by precision |
| ComfyUI itself (desktop app or repository with Python packages) | — | a few GB |

Below these numbers the route is too slow or will not run: say so and offer the other zero-budget routes (code-drawn, CC0 packs, the user's drawings).
✅ CHECKPOINT: before every model download, show its name, source URL, license and size, and the free disk after it; download only after the user's yes, and record the decision in DECISIONS.

## Setup

- Install ComfyUI from its official repository or desktop app (comfy.org). The user installs it; the agent may guide. Models (checkpoints, LoRAs, VAEs) go into `ComfyUI/models/...`; note each model's name, source URL and license in `design/art-bible.md` → models.
- Start the server (default `http://127.0.0.1:8188`). Under the studio's machine rules: one heavy job at a time, run under `nice` where possible, the laptop on power (`../game-studio/references/agents-and-budget.md`).
- Build the workflow in the UI, then export it in **API format** (the "Save (API)" / "Export (API)" option) to `art/workflows/<name>.api.json`. Prompts and seeds are fields inside that JSON.

## Live catalog and parameter schema

- `GET /object_info` lists every node type and its inputs; `GET /models` lists model folders and `GET /models/checkpoints` (and other folders) the installed models on recent versions.
- The parameter schema is the workflow itself: document which node ids hold the prompt, seed, size and reference image.

## The run

```bash
# queue: returns {"prompt_id": "..."} - log it as job_id (status started) before waiting
curl -s -X POST http://127.0.0.1:8188/prompt -H "Content-Type: application/json" \
  -d "{\"prompt\": $(cat art/workflows/maren-stand.api.json)}"
curl -s http://127.0.0.1:8188/history/<prompt_id>      # outputs with filename, subfolder, type
curl -s -o art/characters/maren/raw/stand-v1-a.png \
  "http://127.0.0.1:8188/view?filename=<file>&subfolder=<sub>&type=output"
```
Upload reference images with `POST /upload/image` (multipart) and reference them by name in the workflow.

## Real price

No credits; the cost is GPU time and the machine being busy. Log `cost: {"amount": <seconds>, "unit": "gpu_seconds", "source": "response"}` from the history timestamps, so the summary still shows effort per asset.

## Limits

- Quality and style consistency depend on the model and LoRAs chosen; run the same model-comparison probe as for paid models (`game-art-direction`).
- SD/SDXL checkpoints take a separate negative prompt node (unlike aggregator models); FLUX has none. Syntax, lengths and the lint family per model type: `references/prompting/comfyui-local.md`; read each checkpoint's model card too.
- Licenses differ per model (some are non-commercial or need attribution). One line with the license name and URL per model; the user decides.

## Errors

| Symptom | Do |
|---|---|
| Connection refused on 8188 | The server is not running; ask the user to start it |
| `/prompt` returns `node_errors` | The workflow references a missing model or node; fix in the UI, re-export |
| Out of memory | Lower resolution or batch size; close other GPU apps |
| Black or blank image | Safety or VAE issue in the workflow; check the decoder node |

## Day-one live probe checklist

- [ ] Hardware check done and shown; every download approved at a ✅ CHECKPOINT with its size
- [ ] Server reachable; models and licenses listed
- [ ] Workflow exported in API format; prompt and seed node ids documented
- [ ] One job queued, id logged, output downloaded and shown
- [ ] Time per image measured; machine load acceptable during the user's other work
