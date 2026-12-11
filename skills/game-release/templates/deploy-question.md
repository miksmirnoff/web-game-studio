# Deploy and rollback questions (⛔ GATE-DEPLOY)

> Chat snippets, in the user's language. One closed question, the exact build, a recommendation, and the default "wait". Record the answer verbatim with the time from `date` in docs/RELEASES.md and in the STATUS Log. A yes covers this build and this target only.

## Deploy

**Deploy build `<fp12>` to <host> (<preview | public>)?**
- What changes for players: <1–3 lines in player terms>
- Gate: <READY on `<fp12>`, <date time>, <duration> | NOT READY: <reason> | still running, ETA ~HH:MM> — <reviews/… path>
- Not checked by the gate: <sound by ear, real iPhone/Android, the live host, …>
- Payload: <MB total> (<+/− MB> vs live), <n> files changed (expected upload)
- Target: <URL> · current live build `<fp12 / id>`
- Rollback: <exact command or UI step> → restores `<previous id>` in seconds

(a) Deploy now (Recommended — <reason>) (b) Wait for <condition> (c) Not this build
Default if no answer: wait.

Example (fictional):
> **Deploy build `9f2c41e07b3a` to the restricted itch.io page?** Night 3 now has two fog lanes and the robot gull warns which comes first; nights 1–2 are about 20% shorter. Gate: READY on `9f2c41e07b3a` (1 h 52 min). Not checked: sound by ear, real iPhone and Android. Payload 14.2 MB (+0.1 MB), 3 files changed. Rollback: re-push the archived build `51d0aa3e9c4f` (about a minute). (a) Deploy now (Recommended — the gate passed and the change is small) (b) Wait until you have tried it on your phone (c) Not this build.

## Deploy before the gate finishes (only when the user asks for it)

> The gate on `<fp12>` is still running (ETA ~HH:MM). Deploying now ships a build whose <stages left> are not checked yet; I will keep the gate running on the same sources and report its verdict with a fix-or-rollback proposal. Rollback stays one command away. Deploy `<fp12>` now?

## Conditional yes met only approximately

> You said «<the user's condition, verbatim>». What happened: <e.g. READY, but the walk passed only on a repeat of one viewport, same fingerprint>. A literal re-run takes about <hours>. Deploy `<fp12>` on this evidence?

## Site rollback

**Roll the site back to `<previous id>` (build `<fp12>`, live since <date>)?**
- Players lose: <changes since that build, in player terms>
- Why: <the defect, with evidence>
- The code stays as it is; a code fix or code rollback needs a new gate run and deploy.
(a) Roll back now (Recommended — <reason>) (b) Fix forward: <fix, gate time> (c) Leave as is
