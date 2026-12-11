# CHANGELOG — <Game title>

> One entry per released build, newest first, written for players and for the user (not for agents): what someone playing will notice. The technical record of the same deploy (fingerprint, hashes, previous deploy id, rollback command) lives in docs/RELEASES.md (game-release). Write the entry right after the deploy is verified; a build that was never deployed gets no entry.

<!-- Entry format:
## <version or YYYY-MM-DD> — build `<fingerprint>` — deploy `<deploy id>` — <YYYY-MM-DD HH:MM>
### New
- <what a player can now do or see>
### Changed
- <what plays, looks or sounds different>
### Fixed
- <what no longer goes wrong, in player terms>
### Known issues
- <what is still wrong and was shipped knowingly | none>
Approved by the user: «<verbatim yes for this build>» (<YYYY-MM-DD HH:MM>) · release record: docs/RELEASES.md
-->

<!-- Filled example (fictional — Fog Watch; never copy it into the project):
## 0.3.0 — build `9f2c41e` — deploy `d-0007` — 2026-02-14 19:20
### New
- Night 3: the fog splits into two lanes; Pip warns which lane comes first.
### Changed
- Lantern towers reach one tile further; nights 1–2 are about 20% shorter.
### Fixed
- The pause button no longer hides under the phone's notch in landscape.
### Known issues
- Music does not start on iPhone until the first tap (browser rule; a hint is shown).
Approved by the user: «yes, ship 9f2c41e» (2026-02-14 19:05) · release record: docs/RELEASES.md
-->
