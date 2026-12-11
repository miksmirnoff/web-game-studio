<!--
Example (fictional): a complete design/story.md for the plugin's running example, Fog Watch
(2D tower-defense for mobile and desktop browsers; a lighthouse keeper and her robot gull
defend a harbor town from fog creatures over six nights of 8 waves, a new wave every 30 s,
about 4–5 minutes per night; 3 tower types; cozy-spooky; casual players 10+; 5–10 minute
sessions; a portfolio piece for itch.io).
Use it to see the level of detail expected. It passes the lint (from this skill's folder):
  python3 scripts/story_lint.py references/fog-watch-story.md
Names, lines and numbers here are fictional; never copy them into the user's documents.
-->

# Story — Fog Watch
<!-- story:mode full -->

Version: v2 · Status: locked · Locked: D-009 · Based on: design/concept.md v1.0

## 1. Logline
<!-- story:logline -->

A lighthouse keeper and her robot gull hold back a fog that thinks for six nights, relighting their harbor town district by district so the fishing fleet can find its way home.

## 2. Retell test
<!-- story:retell -->

A fog called the Murk wants to put out every light in Saltmere, and if the lighthouse goes dark the fleet coming home in six nights will hit the rocks. Each night Maren and Pip defend one dark district, its people join them, and on the last night the whole town's light drives the Murk back out to sea.

## 3. World primer (three lines)
<!-- story:primer -->

- Enemies or obstacles: crawlers, wisps, drifters and the heart of the Murk are pieces of one fog that hates light and crawls toward the brightest flame in town, the lighthouse.
- World rule: light pushes fog back, so the town's own lanterns and foghorns go up on the old lamp posts; every creature that reaches the lighthouse puts out one harbor lamp.
- Who we are: Maren, the last keeper of the Saltmere light, and Pip, the robot gull her grandfather built.

## 4. The frame
<!-- story:frame -->

- Opposition: the Murk wants to put out every light in Saltmere so it can settle over the town for good.
- Stakes: the town's light — and with it the fishing fleet, which needs the lighthouse to come home.
- Deadline: 6 nights until the fleet returns (HUD: "Nights left: 6", counting down between nights).
- Player must: keep the lighthouse burning every night and relight one district per night.
- Lives =: harbor lamps on the sea wall; each fog creature that reaches the lighthouse puts one out; when all 10 are out, the night is lost and replays.

Opening checklist — the first scene answers, in this order:
1. Who am I? Maren, keeper of the Saltmere lighthouse, with Pip the robot gull.
2. Where am I? Saltmere, a small harbor town, at dusk.
3. What went wrong? A thinking fog rolled in and the town's lamps went out one by one.
4. What happens if I fail, and by when? The fleet comes home in six nights; with no light it hits the rocks.

Narrator: intro and ending only; in between, Pip gives context.

## 5. The arc
<!-- story:arc -->

- MacGuffin (plot object): the lighthouse lamp
- Shape: the Murk darkens Saltmere → each night a district is relit and its people join → on the sixth night the fleet's lights appear and the town's light drives the Murk's heart out to sea.
- Order: fixed

Turning points (shown on screen, not told):

| Turning point | Shown how (portrait, line, effect) | Where (level or cutscene id) |
|---|---|---|
| Saltmere lit and alive before the fog | Harbor at dusk, lamps glowing, Ines waves from the pier; then the lamps go out one by one on screen | C0 |
| The Murk speaks for the first time | Fog fills the lighthouse window, its voice line in a gray box | C1 |
| The fleet comes home | Boat lights appear on the horizon as the last wave breaks | C7 |

## 6. Chapter pattern
<!-- story:pattern -->

Someone from a dark district asks for help → one night of defense in that district → the district's lamps light up again and the person joins with one tool for the next night.
Progression: winning the night relights the district; there is no separate dialogue or trust system.

## 7. Beat table
<!-- story:beats -->

| Level | Location | Beat (who asks → what happens) | Mechanic introduced | Rule explained before it matters (where) | Cutscene before | Cutscene after | Ends on (next need) | Time left | Line budget |
|---|---|---|---|---|---|---|---|---|---|
| N1 | Lighthouse rocks | Pip asks Maren to keep the lighthouse burning through the first night → the first crawlers climb the rocks | lantern on a lamp post; oil; brighter lantern (the core loop) | C1: Pip shows a lantern on a lamp post, says each creature drops oil and that more oil makes a lantern brighter; hint before wave 1 | C0, C1 | C2 | The pier is dark and the late boats cannot dock; Ines calls for help | 6 | 4 |
| N2 | The pier | Ines asks Maren to keep the pier lit while the late boats dock → fast fog slips along the boards | wisp (fast enemy) | C2: Ines warns that the small ones are quick; wisp card before its first wave | C2 | C3 | The pier is lit and Ines joins with her foghorn, but Tobi is trapped in the dark fish market | 5 | 4 |
| N3 | Fish market | Tobi asks Maren to save his stalls and oil barrels → fog from two alleys | foghorn (slows fog) | C3: Ines hands over the foghorn and says it slows anything in the fog; hint when it is first affordable | C3 | C4 | The market is lit and Tobi joins with his oil, but children are stuck in the dark schoolhouse on the hill | 4 | 5 |
| N4 | Schoolhouse hill | Sela asks Maren to keep the schoolhouse lit until the parents arrive → heavy fog climbs the hill | beacon (long-range tower); drifter (heavy enemy) | C4: Tobi says a beacon burns his oil high and reaches farther than a lantern; drifter card before its first wave | C4 | C5 | The hill is lit and Sela fixes Pip's flare, but the fog pours from the chapel, where Arlo's bell has gone silent | 3 | 5 |
| N5 | Chapel square | Arlo asks Maren to clear the square so he can climb to the bell → fog circles the chapel | flare dive (Pip's tap ability) | C5: Sela shows that tapping Pip and then the fog drops a flare; hint at the first big crowd | C5 | C6 | The chapel is lit, but the Murk gathers itself for the last night; the fleet is due at dawn | 2 | 5 |
| N6 | Lighthouse rocks | Everyone stands on the rocks → the heart of the Murk climbs toward the lamp with the last wave | heart of the Murk (boss) | C6: Arlo warns that the heart of the Murk comes with the last wave; boss card before the last wave | C6 | C7 | — | 1 | 6 |

## 8. Cutscene list
<!-- story:cutscenes -->

- Backgrounds: harbor-dusk, lighthouse-room, pier-night, town-night, harbor-dawn
- Portraits: Maren (calm, worried, glad), Pip (normal, alarmed), Murk (fog face), Ines, Tobi, Sela, Arlo (one each)

Cutscenes are speaker portraits over a few still backgrounds.

| ID | When | Speakers (portraits) | Background | Purpose (what changes for the player) | Line budget |
|---|---|---|---|---|---|
| C0 | before N1 | narrator, Maren, Pip | harbor-dusk | Saltmere seen lit and alive; the fog rolls in and the harbor lamps go out; the Murk is named; the fleet is six nights away | 6 |
| C1 | before N1 | Murk, Pip, Maren | lighthouse-room | The Murk says what it wants; Pip explains harbor lamps, crawlers, oil, lanterns on lamp posts, brighter lanterns and nights left | 4 |
| C2 | after N1 | Ines, Maren, Pip | pier-night | Ines asks for help at the pier and warns about wisps | 8 |
| C3 | after N2 | Ines, Tobi, Maren | pier-night | Ines joins and gives the foghorn; Tobi calls from the market | 8 |
| C4 | after N3 | Tobi, Sela, Maren | town-night | Tobi joins and brings oil for beacons; Sela asks about the children on the hill | 8 |
| C5 | after N4 | Sela, Arlo, Pip | town-night | Sela fixes Pip's flare; Arlo asks for help to reach the silent bell | 8 |
| C6 | after N5 | Arlo, Murk, Maren | lighthouse-room | Arlo joins and promises to ring the bell at dawn; the heart of the Murk rises; found lost lanterns light the sea wall | 8 |
| C7 | after N6 | narrator, Maren, Pip, Ines | harbor-dawn | The fleet's lights on the horizon; Arlo's bell rings; the town lit; the narrator closes | 10 |

## 9. Characters by role
<!-- story:characters -->

| Id / name | Role (one phrase) | Want | Job in the plan (player does X; they enable Y) | Voice note | First appearance (+ the line that states the role) |
|---|---|---|---|---|---|
| Maren | the lighthouse keeper (player) | keep the light burning until the fleet is home | the player builds, upgrades and fires the flare — every decisive action | plain and warm; short practical sentences; names people, never speeches | C0 — "I keep the Saltmere light." |
| Pip | robot gull, the guide | be useful to Maren | gives context and hints between nights; drops a flare only when the player taps; never wins a fight alone | quick, curious, asks questions; no jokes at the player's expense | C0 — "Grandpa built me to watch the sea." |
| Murk | the fog that thinks (villain) | put out every light and settle over Saltmere for good | opposes; speaks only through the fog | slow, soft, patient; calls lights "little fires" | C1 — "I am the Murk, and I am tired of your little fires." |
| Ines | harbormaster | get the late boats docked | asks in N2; joins with the foghorn | brisk, nautical, gives orders | C2 — "Harbormaster. Those boats need a light, now." |
| Tobi | fishmonger | save his stalls and oil barrels | asks in N3; joins with oil for beacons | gruff and kind; talks about food and work | C3 — "Thirty years selling fish on this corner." |
| Sela | schoolteacher | get the children home safe | asks in N4; joins by fixing Pip's flare | precise and calm; explains how things work | C4 — "I teach up on the hill." |
| Arlo | bell-ringer | ring the chapel bell again | asks in N5; rings the bell at dawn in C7 (story only, no mechanic) | old, slow, very few words | C5 — "Rang that bell fifty years." |

## 10. Function ledger
<!-- story:ledger -->

| Element | Gameplay role | Story role |
|---|---|---|
| Lighthouse | the defended objective on every map edge | the lamp the Murk wants to put out; the fleet's guide home |
| Harbor lamps | lives | the town's light, visible on the sea wall |
| Lamp posts | build pads | the town's old street lamps |
| Lantern | main tower | light pushes fog back |
| Foghorn | slowing tower | Ines's harbor horn |
| Beacon | long-range tower | Tobi's oil, burned high on the old posts |
| Oil | currency and upgrades (brighter lanterns) | what keeps lamps burning; Tobi's barrels |
| Pip's flare | tap ability with cooldown | Pip helps only when Maren asks |
| Chapel bell | — | Arlo's bell; the town's voice; rings at dawn in C7 |
| Lost lanterns | hidden collectible, one per map | lights left out by townsfolk; pay off in the finale |
| Fishing fleet | — | the stakes and the ending; appears only in C0 and C7 backgrounds |

## 11. Reveals and secrets
<!-- story:secrets -->

| Secret | Teased where (how) | Revealed in | Spoiler words (must not appear before the reveal) |
|---|---|---|---|
| Lost lanterns make the last night easier | Six "?" slots on the map screen; Pip in N1: "Odd — someone left a lantern out here." | C6 | weaker, weaken |

## 12. Fact sheet
<!-- story:facts -->

| Fact | Value | Source |
|---|---|---|
| Nights until the fleet returns | 6, counting down to 1 | §4, beat table "Time left" |
| Harbor lamps per night | 10 | §4 (PLACEHOLDER until balance) |
| Tower types | 3 (lantern, foghorn, beacon), 3 tiers each | concept mechanics ledger |
| Waves per night | 8, a new wave every 30 s; a night lasts about 4–5 minutes | concept §3.4 |
| Lost lanterns | 6, one per night map | §11 |

## 13. Glossary seed (in order of introduction)
<!-- story:glossary -->

| # | Term | Kind | Meaning (one line) | Introduced in | Casing / notes |
|---|---|---|---|---|---|
| 1 | Saltmere | place | the harbor town | C0 | as written |
| 2 | Maren | name | the lighthouse keeper, the player | C0 | as written |
| 3 | Pip | name | the robot gull, the guide | C0 | as written |
| 4 | Murk | enemy | the fog that thinks; the villain | C0 | "the Murk" in sentences |
| 5 | harbor lamp | resource (lives) | lamps on the sea wall; one goes out per creature that reaches the lighthouse | C0 | lower case |
| 6 | fleet | story | the fishing boats coming home | C0 | lower case |
| 7 | oil | resource (currency) | dropped by fog creatures; spent on lanterns and upgrades | C1 | lower case |
| 8 | lamp post | build pad | where a lantern, foghorn or beacon can go | C1 | lower case |
| 9 | lantern | tower | pushes fog back | C1 | lower case |
| 10 | nights left | HUD | the deadline counter | C1 | sentence case in HUD |
| 11 | crawler | enemy | the common fog creature | C1 | lower case |
| 12 | brighter lantern | upgrade | a lantern with more oil reaches farther | C1 | lower case |
| 13 | lost lantern | collectible | hidden light on each map | N1 | teased only |
| 14 | Ines | name | the harbormaster | C2 | as written |
| 15 | wisp | enemy | small and fast | C2 | lower case |
| 16 | Tobi | name | the fishmonger | C3 | as written |
| 17 | foghorn | tower | slows fog creatures | C3 | lower case |
| 18 | Sela | name | the schoolteacher | C4 | as written |
| 19 | beacon | tower | burns oil high and reaches farther than a lantern | C4 | lower case |
| 20 | drifter | enemy | slow and heavy | C4 | lower case |
| 21 | Arlo | name | the bell-ringer | C5 | as written |
| 22 | flare dive | ability | Pip drops a flare where the player taps | C5 | lower case |
| 23 | bell | story | Arlo's chapel bell; rings at dawn | C5 | lower case |
| 24 | heart of the Murk | boss | the core of the fog | C6 | lower case "heart" |

## 14. Text budgets
<!-- story:budgets -->

- Lines before first play: 10
- Words before first play: 120

Budgets are per surface, never per dialogue line: dialogue length follows the thought and long lines split at sentence ends (game-writing).

| Surface | Budget | Unit | Notes |
|---|---|---|---|
| Cutscene, one scene | 8 | lines | the ending may take 10 |
| Battle hints and barks, one night | 6 | lines | one rule per hint, shown when it matters |
| Enemy first-encounter card | 40 | words | name, role, one counter tip |
| Map or hub screen | 90 | words | teasers without numbers |
| Result screen | 30 | words | how to do better next time |

## 15. Superseded ideas
<!-- story:superseded -->

| Idea | Dead terms | Replaced by | Decision |
|---|---|---|---|
| A stolen lighthouse lens hunted across town by smugglers, with a chase night | lens, smuggler | the lamp stays on the rocks; one district per night; no chase mode | D-007 |

## 16. What may still read confusing
<!-- story:confusing -->

- Why the fog goes for the lighthouse and not the houses: the primer says it crawls toward the brightest flame; check C1 says it out loud.
- Oil is both what creatures drop and what Tobi brings: keep "oil" for both and never call it "fuel" or "coins".

## 17. Open questions and decisions taken by the agent
<!-- story:open -->

- Decided by the agent (correct me if wrong): 1) 10 harbor lamps per night as a placeholder until balance; 2) the bell is story only and rings at dawn; it has no game effect.
- Open questions for the user: 1) Should the narrator be a fisherman's voice (recommended: an unnamed warm voice)?
