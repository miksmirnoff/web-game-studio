# Netlify adapter

`<skill-base>` below is the game-release base directory. The source project shipped every build to Netlify from a prebuilt folder; the procedure below is what worked there, with CLI details checked as of Dec 2026 (Netlify CLI v24). Verify live: `netlify deploy --help`, https://cli.netlify.com/commands/deploy, https://docs.netlify.com/deploy/manage-deploys/manage-deploys-overview/.

## 1. Setup (once)

- CLI: `npm i -g netlify-cli` or run with `npx netlify-cli@latest` (no global install). Check: `netlify --version`.
- Login is the user's action: `netlify login` opens a browser, or the user sets `NETLIFY_AUTH_TOKEN` in their environment. The agent never types, prints or stores the token.
- The site: the user creates it in the Netlify UI (or `netlify sites:create --name <name>`, with the user's yes — it creates an account resource). Record the **site id** (Project configuration › General) in `docs/RELEASES.md` › Hosts. Pass `--site <site id>` on every command so a deploy can never land on another site.
- Disable Git-triggered auto publishing if the site is also linked to a repository: a later Git build would overwrite a rolled-back deploy.

## 2. Preview protection

- Prefer Netlify **Password Protection** with a basic password (Project configuration › Access & security › Visitor access) over team-login protection: in the source project, team-login protection showed a floating hosting toolbar on the preview that covered a corner control on phones and looked like a game bug. Availability depends on the plan (user's business; one line, no analysis). Fallback: a `Basic-Auth` rule in `_headers` (Netlify docs: "basic authentication with custom HTTP headers") — the user writes the password into it, never the agent.
- The user holds the password. The agent never types it into a page, a command or a file.
- Add `X-Robots-Tag: noindex, nofollow` on previews (`templates/hosting/_headers.preview`); remove it at public launch (`templates/hosting/_headers.launch`).

## 3. Headers: put `_headers` inside the release folder

Netlify processes a file named `_headers` at the root of the published folder. The source project lost header rules twice because the rules lived in a config file that was not the one uploaded (a root config and a preview config disagreed). Rules:
- Keep exactly one header source: `_headers` inside the release folder, copied from `templates/hosting/`.
- After the deploy, the deploy log reports how many header rules were processed (e.g. "5 header rules processed"); compare with the number of rules in your file.
- Check one hashed asset and `index.html` live: `curl -sI <url>/index.html | grep -i cache-control` (on a password-protected preview the user checks from an authenticated browser: DevTools › Network › Headers).

## 4. Deploy the tested bytes

From the release folder prepared in `references/deploy-and-rollback.md` §2 (`$REL`):

```sh
# previous deploy id, for the rollback line (field published_deploy.id)
netlify api getSite --data '{"site_id":"<SITE_ID>"}' | python3 -c 'import json,sys; print(json.load(sys.stdin)["published_deploy"]["id"])'

# the deploy: prebuilt folder, no build step, straight to production, JSON out
netlify deploy --dir "$REL" --no-build --prod --site <SITE_ID> \
  --message "fp <fp12> — <what changed>" --json > "$OUT/deploy.json"
python3 -c 'import json; d=json.load(open("'"$OUT"'/deploy.json")); print(d["deploy_id"], d.get("url"), d["deploy_url"])'
```

- `--no-build` is mandatory: without it the CLI runs the project's build command and uploads bytes nobody tested.
- `--json` returns `site_id`, `site_name`, `deploy_id`, `deploy_url` (the permanent per-deploy URL), `logs`, and `url` for production deploys (field names read from the CLI source, v24; verify on the first run).
- For a draft first (no `--prod`), the deploy gets a permanent unique URL and does not change the live site — useful for a final look by the user; publishing it later is the same GATE-DEPLOY.
- Upload count: the CLI reports how many files it uploaded (Netlify uploads only new or changed files). Compare with `upload_estimate` from `fingerprint.py diff <previous release manifest> "$REL"`. In the source project a code-only change typically uploaded 2–3 files; a much larger number means the bundle names or assets changed when you did not expect it.
- A prebuilt-folder deploy took about 35 seconds end to end in the source project.

## 5. Verify from outside

- Deploy state: `netlify api getDeploy --data '{"deploy_id":"<id>"}'` → `state` should be `ready`.
- Public site: `node <skill-base>/scripts/smoke.mjs run --root . --url <url> --prod --manifest "$OUT/build-manifest.json" …` (see `references/post-deploy-and-devices.md`). Netlify can inject snippets into HTML (analytics, post-processing); the smoke report lists HTML that differs separately from other files.
- Password-protected preview: content cannot be verified from outside. Prove the wall instead — each of these must print 401:
  ```sh
  for u in "<url>/" "<url>/<main bundle path>" "<deploy_url>/"; do curl -s -o /dev/null -w "%{http_code} $u\n" "$u"; done
  ```
  Then list "game behind the password, headers, sound" under Not verified live and ask the user to open the build once on a phone.
- Tell the user to reload any open tab: an open tab keeps the previous build.

## 6. Roll back the site

Only on the user's word (⛔ GATE-DEPLOY names the deploy id you republish and what the user loses):

```sh
netlify api restoreSiteDeploy --data '{"site_id":"<SITE_ID>","deploy_id":"<PREVIOUS_ID>"}'
```
or the UI: Deploys › the deploy › **Publish deploy**. It republishes an existing atomic deploy, instantly; no build runs. (Operation name from Netlify's OpenAPI; verify with `netlify api --list` on the first use.)

- Retention: Netlify deletes deploys after 30 days (90 on paid plans), except the published deploy and the most recent successful production deploy (as of Dec 2026). Older rollbacks therefore come from the archived release folder (`game/releases/`): deploy it again as a new deploy — same bytes, new id.
- A rollback changes the site, not the sources. Record it in RELEASES as its own entry; the source rollback, if wanted, is separate (`references/deploy-and-rollback.md` §6).

## 7. Netlify facts table (as of Dec 2026 — verify live)

| Fact | Source |
|---|---|
| `netlify deploy` builds locally unless `--no-build`; `--prod` deploys to the live site; default is a draft | CLI docs |
| Deploy id = first part of the deploy permalink `<id>--<site>.netlify.app` | Netlify docs, "Manage deploys" |
| Rollback = publish a previous successful deploy; instantaneous; no new build | Netlify docs |
| Locking a deploy (stop auto publishing) pins the live site while new deploys still build | Netlify docs |
| Password protection returned 401 for the page, the bundle and the permanent deploy URL | source project |
| Team-login protection showed a toolbar over phone corners | source project |
