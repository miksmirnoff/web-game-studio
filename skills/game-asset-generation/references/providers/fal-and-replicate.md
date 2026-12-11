# Provider adapter: fal and Replicate (model hosts)

General practice (not from the source project).

Both host hundreds of models (FLUX, Seedream, Kling, image-to-3D, background removal, upscalers, open audio models) behind one API with per-model pricing. Use them when Higgsfield lacks a model the asset plan needs, or the user already has an account there. Syntax per model family: open `references/prompting/<family>.md` for the model before writing the prompt. Paths are relative to the skill's base directory. All endpoints and prices drift — verify live on the model's page.

**Official docs** (verified Dec 2026): fal queue API — https://fal.ai/docs/model-apis/model-endpoints/queue (`docs.fal.ai` redirects there); Replicate HTTP API — https://replicate.com/docs/reference/http.

## Setup and auth

| | fal | Replicate |
|---|---|---|
| Key | `FAL_KEY` (dashboard → keys) | `REPLICATE_API_TOKEN` (account → API tokens) |
| Header | `Authorization: Key $FAL_KEY` | `Authorization: Bearer $REPLICATE_API_TOKEN` |
| Clients | `@fal-ai/client` (JS), `fal-client` (Python), or plain HTTP | `replicate` (Python/JS) or plain HTTP |

The user creates and sets the key; scripts read it from the environment and never print it.

## Live catalog and parameter schema

- **fal:** each model has an id like `fal-ai/flux-2-pro` and a page with its input schema and price (fal.ai/models). The OpenAPI schema of a model is linked from its page; read it before the first call.
- **Replicate:** `GET https://api.replicate.com/v1/models/{owner}/{name}` returns the latest version and its `openapi_schema` (input fields, types, defaults). Collections and search on replicate.com.
- Model names and versions change often; pin the version you probed in the prompt file's Parameters.

## The run (id before polling)

**fal queue API:**
```bash
curl -s -X POST "https://queue.fal.run/<model-id>" -H "Authorization: Key $FAL_KEY" \
  -H "Content-Type: application/json" -d @art/.../jobs/<name>.input.json > art/.../jobs/<name>.create.json
# -> {"request_id": "...", "status_url": "...", "response_url": "..."}  : log request_id as job_id (status started)
curl -s "<status_url>" -H "Authorization: Key $FAL_KEY"       # IN_QUEUE | IN_PROGRESS | COMPLETED
curl -s "<response_url>" -H "Authorization: Key $FAL_KEY"     # result with file URLs
```
**Replicate predictions API:**
```bash
curl -s -X POST "https://api.replicate.com/v1/models/<owner>/<name>/predictions" \
  -H "Authorization: Bearer $REPLICATE_API_TOKEN" -H "Content-Type: application/json" \
  -d '{"input": {...}}' > art/.../jobs/<name>.create.json      # log .id as job_id (status started)
curl -s "https://api.replicate.com/v1/predictions/<id>" -H "Authorization: Bearer $REPLICATE_API_TOKEN"
# status: starting | processing | succeeded | failed | canceled ; output: URL(s)
```
Avoid synchronous "wait" modes for anything slow: write the id first. Use the `status_url` and `response_url` from the fal submit response rather than building them (a URL with the full endpoint path returns 405).

## Real price

- Prices are per output (per image, per megapixel, per second of video) or per second of GPU time, listed on each model page.
- fal: read usage and billing in the dashboard after the probe; the per-request price on the model page is the estimate.
- Replicate: a prediction's `metrics.predict_time` × the hardware price for time-billed models; per-output price for official models; confirm on the billing page after the probe.
- Record cost with source `estimate` until the dashboard confirms it, then `update` it.

## Limits

- Output URLs are temporary (Replicate removes inputs, outputs and logs of API predictions after an hour by default; fal file URLs also expire): download at once.
- Cold starts on less popular models add minutes to the first call.
- Each model has its own reference limits and parameter names; nothing carries over between models.
- Open-weight models have their own licenses (some are non-commercial). State the license name and URL of the model in one line when you propose it; the user decides.

## Refusals and errors

| Response | Do |
|---|---|
| Safety checker blocked the output (black image, `nsfw` flag, or an error) | Refusal; `references/prompt-craft.md` §7 |
| 401 / 403 | Key problem — stop |
| 402 / billing error | Out of credit — stop; one line to the user |
| 422 | Input does not match the model's schema — fix |
| 429 | Rate limit — stop |
| `failed` with a model error | Failure; two in a row → stop |

## Download

`curl -fsSL -o art/<class>/<id>/raw/<name>.<ext> "<url>"`, then check size, ratio, alpha, duration.

## Day-one live probe checklist

- [ ] Key set by the user; the model page read (schema, price, license)
- [ ] ⛔ GATE-SPEND for one job; id logged before polling
- [ ] File downloaded before its URL expired; checked
- [ ] Billing dashboard shows the charge; price recorded with the date
