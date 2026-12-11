<!-- Performance budget — extended rows for §6.13 "Performance budget" of design/engine.md (owned by game-engine).
     game-engine's table there holds first-load and total MB, frame time p90 per device, the quality step-down,
     texture memory and bake time. Add below it the subsections of this file that are missing; keep the engine's
     numbers and do not restate them. If §6.13 is an untouched template, fill it in place; if it has user content,
     add a dated change note instead of rewriting.
     Mirror the numbers in design/perf-budget.json (templates/perf-budget.example.json) so the scripts check them.
     Lock it with a decision checkpoint: DECISIONS entry with the user's words + Locks row
     | design/perf-budget.json | vN | checkpoint: performance budget | D-### | locked |.
     Numbers the user did not name are labeled "agent's proposal" until answered.
     Example values are fictional (Fog Watch); never copy them into a real project without the user's yes. -->

## Performance budget

Version: <v1> · Decision: <D-0xx> · Updated: <YYYY-MM-DD>

### 1. Targets per device class

| Device class | Reference device or window | Frame target | p90 (engine table) | p95 | p99 | Longest frame in play | Frames > 50 ms per level |
|---|---|---|---|---|---|---|---|
| Desktop | <e.g. laptop 1300×750 @2, GPU Chrome> | <60 fps> | <≤ 18 ms> | <≤ 20 ms> | <≤ 33 ms> | <≤ 100 ms> | <≤ 3> |
| Phone | <e.g. oldest target iPhone / mid-range Android> | <30–60 fps> | <≤ 33 ms> | <≤ 36 ms> | <≤ 50 ms> | <≤ 100 ms> | <≤ 3> |

### 2. Loading

- Loader per level: <≤ 3.5 s laptop, ≤ 2.5 s bake per level on a phone>; previous screen never freezes over <~50 ms>.
- Percent counts work units, only grows, ends at 100; bar animated by CSS transform; shown after 0.1 s.
- Slices: <~25 ms> per frame behind the loader, <~10 ms> in live story scenes, <3–5 ms> background during play.
- Prebaked at load: <list of asset groups>. Lazy (background slices): <list, with reason>.

### 3. Memory per level

| Item | Phone | Desktop |
|---|---|---|
| Baked art (Σ w × h × 4) | <≤ 96 MB> | <≤ 200 MB> |
| Decoded images | <…> | <…> |
| Decoded audio (only the playing theme + crossfade partner) | <…> | <…> |

### 4. Entities and effects

- Entities alive at once: cap <60>, typical peak <25–45>.
- Popups merged by <~90 px / ~0.4 s>, at most <6> live; particle cap <600>.

### 5. Weight

| Item | Cap |
|---|---|
| First load (title interactive), compressed | <≤ 8 MB> (engine table) |
| Per level, loaded when it starts | <≤ 2.5 MB> |
| Total | <≤ 25 MB> (engine table) |
| By type | image <…> · audio <…> · video <…> · js <…> |
| Largest image side | <2560 px> |

### 6. Quality tiers

| Tier | DPR cap | Particles | Light map | Glows | Chosen when |
|---|---|---|---|---|---|
| high | 2 | <600> | full | all | <fast desktop> |
| medium | 1.5 | <350> | half | key only | <laptops, recent phones> |
| low | 1 | <150> | quarter | none | <≤ 4 cores, old phones> |

Governor: window <2 s>, threshold <22 ms>, excludes frames > <90 ms>, holds during bakes and its own rebakes, needs <3–4 s> sustained, at most one change per scene, recovers after <~10 s> stable; story screens keep full density.

### 7. Forbidden in the frame loop

`ctx.filter`, `shadowBlur`, per-particle gradients, `getImageData`/`toDataURL` (except the WebKit sentinel), canvas creation, DOM writes every frame, layout reads after writes, allocations in hot loops. <3D: shader compiles, readPixels.>

### 8. Measurement protocol

- Measurement = visible GPU browser, AC power, idle machine, no screenshots, window in front, no sleep (`perf_probe.mjs` label MEASUREMENT). Everything else is orientation.
- Phones: real devices only for absolute claims; the oldest available.
- Every number carries browser, GPU renderer, window, DPR, power, load average and build fingerprint.

### Change notes
<!-- - YYYY-MM-DD — <what changed and why> — D-0xx -->
