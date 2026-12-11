# Choosing where the game lives

Paths in this file are relative to the game-release base directory. Open this before the first release, when the user names a new host, or when a portal asks for the game. Most of this file is general practice (not from the source project), researched as of Dec 2026 — limits and plan details drift, so verify live with the docs page named in each host file before quoting a number to the user. The source project shipped on Netlify only; its lessons (deploy ids, byte-identical uploads, password-protected previews, rollback by republishing) are host-agnostic and apply everywhere.

## 1. The kit is the same on every host

Whatever the host, a release is: the gate on a fingerprint → a release folder that is byte-identical to the tested build plus hosting files → ⛔ GATE-DEPLOY → upload → an id the host gives that build → a recorded way back. The host only changes four things: how you upload, what the id is called, how you roll back, and what you can control (headers, password, limits). Each host file answers those four.

| Need | Netlify | itch.io | Cloudflare Pages | GitHub Pages |
|---|---|---|---|---|
| Upload a prebuilt folder | `netlify deploy --dir … --no-build --prod --json` | `butler push <dir> user/game:html5` | `npx wrangler pages deploy <dir>` | push the folder to a `gh-pages` branch (or an Actions artifact) |
| Build id | deploy id (24 hex) | butler build id per channel | deployment id | commit sha |
| Roll back | republish the previous deploy (instant) | push the archived previous folder again | "Rollback" to an earlier deployment | revert the branch to the previous commit |
| Custom headers | `_headers` file in the folder | none (itch sets its own) | `_headers` file (max 100 rules) | none |
| Private preview | Password Protection (plan-dependent) | Draft, or Restricted page with a password the user sets | Cloudflare Access | not available (public) |
| Hard limits to check | — (see host file) | 1,000 files, 500 MB extracted, 200 MB per file, 240-char paths | 20,000 files (free), 25 MiB per file | 1 GB site, 100 GB/month soft bandwidth |
| Players arrive from | your own link | itch.io search, jams, collections | your own link | your own link |

Web portals (CrazyGames, Poki and similar) are a different kind of host: they review the game, require their SDK for full launch or monetization, restrict outbound links and ads, and some require exclusivity on the open web. See `references/hosts/other-hosts.md` §4.

## 2. Recommendation logic

Ask once, as a ✅ CHECKPOINT, with one recommendation (record the answer in DECISIONS):

1. **Where do players come from?** A portfolio piece or a game jam → itch.io (discovery, comments, devlogs, free). A brand or lead-generation game → a host you control (Netlify or Cloudflare Pages) on your own domain, so links, analytics and the privacy text are yours. Revenue from ads → a portal with an SDK, as a separate build.
2. **Do you need headers?** Cross-origin isolation for threads (`SharedArrayBuffer`, common in Godot 4 and Unity web exports with threads), long caching for hashed files, `noindex` on previews → Netlify or Cloudflare Pages; itch.io has a checkbox for SharedArrayBuffer and controls the rest itself; GitHub Pages has no header control.
3. **Do you need a private preview?** The user plays and shares a build before launch → itch.io Draft/Restricted page, or Netlify/Cloudflare with password or access protection. GitHub Pages cannot hide a site.
4. **How big is the build?** Over 1,000 files or 500 MB extracted rules out itch.io without packing assets; over 25 MiB per file rules out Cloudflare Pages for that file.

Example (fictional): Fog Watch is a portfolio piece for casual players on mobile and desktop browsers. Recommendation: itch.io, "Restricted" page with a password the user sets for the preview, public at launch; Netlify only if the user later wants an own-domain copy. A second host uses the same sources and the same tested build (same fingerprint): one `game/predeploy.<host>.conf` per host, each run with `--config`, differing only in `HOST_PROFILE` and smoke settings; links and analytics switch at runtime by host (`game-goal-metrics`); STATUS and RELEASES keep one Live build line per host.

Genre notes:
- **3D, Godot or Unity web exports:** large `.wasm`/`.pck` files — check per-file limits and compression (itch.io gzips `wasm` and `pck` automatically); threads need cross-origin isolation (itch.io checkbox or `_headers` on your own host).
- **Idle, roguelite, narrative games with saves:** saves live in browser storage per origin. Moving to another host or domain loses every player's save; renaming a storage key does too. On hosts that serve many games from one shared domain, prefix every storage key with the game's id (verify on the host: open two games and inspect storage).
- **Multiplayer or leaderboards:** this kit covers static hosting only. A backend is a separate project with its own release process; keep the game playable when the backend is down.

## 3. Things that are never a gate

The host's plan, tier or terms are the user's business (`../game-studio/references/gates.md` §4). If a plan limit blocks something (e.g. password protection is not on the user's plan), say it in one line with the docs link and offer the alternative (itch.io Restricted page, a `_headers` basic-auth rule, or a public preview without a link); do not analyze plans.

## 4. Host files

- `references/hosts/netlify.md` — the first adapter, in depth (the source project's host).
- `references/hosts/itch-io.md` — the default for most portfolio games (and for the fictional Fog Watch example).
- `references/hosts/other-hosts.md` — Cloudflare Pages, GitHub Pages, Vercel, web portals with SDKs.
