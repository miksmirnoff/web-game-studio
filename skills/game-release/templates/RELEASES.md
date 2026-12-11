# RELEASES — <Game title>

> The technical record of every deploy and every site rollback, newest first. Owned by the game-release skill; written in the same turn as the deploy. Player-facing notes live in docs/CHANGELOG.md; the live build is mirrored in docs/STATUS.md › Now › Live build. Never put passwords, tokens or keys here — write where they live, never their values. Never rewrite an old entry: correct it with a new line "Correction (YYYY-MM-DD): …".

## Hosts
<!-- One row per host the game is deployed to. Hosts share one tested build (same sources, same fingerprint); each has its own game/predeploy.<host>.conf (HOST_PROFILE, smoke settings), gate run, Live now row and Log entries. -->
| Host | Kind | Site / page | Id needed for commands | Preview protection | Header file | Notes |
|---|---|---|---|---|---|---|
| <netlify / itch.io / cloudflare / github / portal> | <preview / public> | <URL> | <site id / user/game:channel / project name> | <password · Draft · Restricted · none> | <_headers / none> | <per-host flags, e.g. LINKS_ENABLED=0> |

## Live now
<!-- One line per host. -->
| Host | Build (source fp) | Host build id | Since | Previous host build id (site rollback target) |
|---|---|---|---|---|
| <host> | <fp12> | <deploy id> | <YYYY-MM-DD HH:MM> | <id> |

## Log
<!-- Entry format (newest entry directly under this comment):
### YYYY-MM-DD HH:MM — <host> <preview | public> — build `<fp12>` — <deployed | site rollback | deployed before gate verdict>
- **What changed (player terms):** <1–3 lines>
- **Question asked:** «Deploy build `<fp12>` (<what changed>) to <host, preview/public>?»
- **The user's answer:** «<verbatim, original language>» (<YYYY-MM-DD HH:MM>)
- **Source fingerprint:** `<64 hex>` (<n> files, the gate's `fp_cmd`, e.g. `fingerprint.py --root . source`) · git: <commit sha | no git>
- **Gate:** <READY | NOT READY — deployed by the user's decision | deployed before the verdict by the user's decision> — reviews/<YYYY-MM-DD>_predeploy-<fp8>.md
- **Tested build:** `<build fp12>` · <n> files · <MB> · largest: <file, MB> · sha256: index.html `<16>`, <main bundle> `<16>`
- **Release folder:** tested build + <_headers | none>; fingerprint.py diff: identical (ignoring <files>)
- **Upload:** expected <n> new/changed files; host reported <n>
- **Host build id:** `<id>` · URL: <url> · permanent deploy URL: <url | n/a> · previous: `<id>`
- **Live checks:** <served bytes match: n matched, 0 differ | 401 without password on page, bundle, permalink | noindex header present | headers checked by the user>
- **Not verified live:** <sound by ear, real iPhone, real Android, game behind the password, …>
- **Site rollback:** `<exact command for this host>` (on the user's word, ⛔ GATE-DEPLOY)
- **Source rollback:** <`git revert <sha>` | `snapshot_patch.sh --root . rollback <id>` | none> — needs a new gate run and deploy
- **Archive:** game/releases/<YYYY-MM-DD>_<fp12>.zip (sha256 `<16>`) + .manifest.json
- **Per-host flags:** <e.g. LINKS_ENABLED=1, ANALYTICS_PROVIDER=none | none>
- **Provenance register:** <reviews/YYYY-MM-DD_asset-provenance.md | not needed (preview)>
-->

<!-- Example (fictional — never copy it into a real project):
### 2027-03-14 19:20 — itch.io preview — build `9f2c41e07b3a` — deployed
- **What changed (player terms):** night 3 has two fog lanes and the robot gull warns which comes first; nights 1–2 are about 20% shorter.
- **Question asked:** «Deploy build `9f2c41e07b3a` (night 3 lanes, shorter nights 1–2) to the restricted itch.io page?»
- **The user's answer:** «yes, ship it» (2027-03-14 19:05)
- **Source fingerprint:** `9f2c41e07b3a…` (212 files) · git: 4be1c09
- **Gate:** READY — reviews/2027-03-14_predeploy-9f2c41e0.md (1 h 52 min; 0 sleep events)
- **Tested build:** `c41a77d0e2b9` · 87 files · 14.2 MB · largest: audio/night-theme.3fa1.m4a 1.5 MB
- **Release folder:** tested build, no hosting files; identical
- **Upload:** butler patch; build 1480217
- **Host build id:** `1480217` (fogwatch:html5) · previous: `1479950`
- **Live checks:** the user played the restricted page on a laptop; the iframe content could not be checked from outside
- **Not verified live:** sound by ear on phones, real iPhone, real Android
- **Site rollback:** unzip game/releases/2027-03-10_51d0aa3e9c4f.zip to a scratch folder, then `butler push <folder> <user>/fogwatch:html5 --userversion 0.2.1-51d0aa3e9c4f`
- **Source rollback:** `git revert 4be1c09` — needs a new gate run and deploy
- **Archive:** game/releases/2027-03-14_9f2c41e07b3a.zip
- **Per-host flags:** LINKS_ENABLED=1, ANALYTICS_PROVIDER=none
- **Provenance register:** not needed (preview)
-->
