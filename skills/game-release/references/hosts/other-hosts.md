# Other hosts: Cloudflare Pages, GitHub Pages, Vercel, web portals

General practice (not from the source project), as of Dec 2026. Paths are relative to the game-release base directory — verify each fact live on the docs page named before you rely on it. The release kit is the same everywhere (`references/deploy-and-rollback.md`); only the upload, the id and the rollback differ.

## 1. Cloudflare Pages

- Docs: https://developers.cloudflare.com/pages/ (limits: https://developers.cloudflare.com/pages/platform/limits/).
- Limits (as of Dec 2026): 20,000 files per site on the free plan (100,000 on paid plans with Wrangler v4 set in project settings), 25 MiB per file, `_headers` up to 100 rules, `_redirects` up to 2,000 static + 100 dynamic. Run `smoke.mjs links --host cloudflare`.
- Login is the user's action (`npx wrangler login`, or the user sets `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` in the environment).
- Deploy the release folder (direct upload, no build):
  ```sh
  npx wrangler pages deploy "$REL" --project-name <project> --branch main --commit-message "fp <fp12>"
  npx wrangler pages deployment list --project-name <project>     # deployment id and URL; record both
  ```
  A non-production `--branch` gives a preview URL without touching production.
- Headers: the same `_headers` file as Netlify (`templates/hosting/`), at the root of the release folder.
- Private preview: Cloudflare Access on the preview hostname (the user sets it up in the dashboard).
- Rollback: dashboard › the project › Deployments › an earlier production deployment › **Rollback to this deployment**, or the API `POST /accounts/{account_id}/pages/projects/{project_name}/deployments/{deployment_id}/rollback`. On the user's word (⛔ GATE-DEPLOY).

## 2. GitHub Pages

- Docs: https://docs.github.com/en/pages (limits page: "GitHub Pages limits").
- Limits (as of Dec 2026): published site ≤ 1 GB; soft bandwidth limit 100 GB per month; deployments time out after 10 minutes. No custom headers and no password protection: every Pages site is public (availability for private repositories depends on the user's plan — one line, no analysis).
- Deploy the tested bytes, not a CI rebuild: publish from a `gh-pages` branch that contains exactly the release folder, plus an empty `.nojekyll` file so folders starting with `_` are served.
  First time (each step is the user's action or a ✅ CHECKPOINT): the user creates the GitHub account and an empty public repository; the agent adds it as the remote (`git remote add origin <url>`) after the user's yes; the user signs in in their own terminal (`gh auth login`, or Git's credential prompt on the first push); after the first push of `gh-pages`, the user sets Settings › Pages › Build and deployment › Source: Deploy from a branch, `gh-pages`, `/ (root)`. The push itself stays behind ⛔ GATE-DEPLOY.
  ```sh
  git worktree add "$OUT/pages" gh-pages            # first time: git worktree add --orphan -b gh-pages "$OUT/pages" (git ≥ 2.42 — check git --version; older git: git switch --orphan gh-pages in a separate clone)
  rsync -a --delete --exclude .git "$REL"/ "$OUT/pages"/ && touch "$OUT/pages/.nojekyll"
  (cd "$OUT/pages" && git add -A && git commit -m "release fp <fp12>" && git push origin gh-pages)
  ```
  The build id is the `gh-pages` commit sha. In the release-folder diff, ignore `.nojekyll`.
- Rollback: `git revert` the release commit on `gh-pages` (or reset to the previous release commit, with the user's yes for the force push) and push. The site updates within minutes.
- Use it when the game is public anyway and the user wants a free host tied to the code repository. Not for private previews.

## 3. Vercel

- Docs: https://vercel.com/docs/cli. Static folders deploy with `vercel deploy "$REL" --prod` (the user logs in; `VERCEL_TOKEN` from the environment for automation); the output URL identifies the deployment. Rollback: `vercel rollback <deployment-url>` (production) or promote an earlier deployment in the dashboard. Verify the exact flags with `vercel deploy --help` on the first use; make sure no build command runs on upload.

## 4. Web portals (CrazyGames, Poki, and similar)

Portals are publishers more than hosts: they review the game, take a share of ad revenue, and set rules your build must follow. Treat each portal build as its own build: per-host flags (`game-goal-metrics`: outbound links, analytics, brand placements off or changed), the same source fingerprint, its own build hash, gate run and RELEASES entry.

| Portal | Facts as of Dec 2026 (verify on the developer portal) |
|---|---|
| CrazyGames (https://docs.crazygames.com/) | Basic launch: SDK optional, no external ads, visual QA, PEGI 12 content. Full launch: SDK with the gameplay-start event, a mute setting, ads only through the SDK, lands directly in gameplay. Size: initial download ≤ 50 MB, total ≤ 250 MB (50 MB without the SDK), ≤ 1,500 files. A QA tool in the developer portal previews the requirements. |
| Poki (https://developers.poki.com/) | Hand-picked games; exclusivity on the open web (other web portals and aggregators), not on Steam or app stores; the Poki Inspector checks a build against its requirements; integration through the Poki SDK (gameplay start/stop, ad breaks). |
| Others (GameDistribution, Newgrounds, Kongregate-style sites) | Each has its own SDK, ad and link rules; read the developer docs before building the portal variant. |

Rules for every portal build:
- Read the portal's requirements page first and list each requirement as a checklist item in the predeploy report; "SDK integrated" is a code change that goes through `game-build` and a full gate.
- Outbound links, brand cards and lead forms usually break portal rules: switch them off with the per-host flag, never by hand-editing the build.
- Exclusivity is a business decision for the user (⛔ GATE-OUTWARD covers the submission itself: the exact listing text and destination).
- Submitting to a portal is publishing: ⛔ GATE-OUTWARD with the exact text, images and destination.
