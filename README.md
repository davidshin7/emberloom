# Emberloom

**Five nights. One ember.** A cozy browser puzzle-adventure in which one small ember relights a sleeping garden across five short nights — played with the keyboard, free in one click, with no login, no backend and no AI calls at play time.

- **Event:** Ultimate AI Game Hackathon — Starfield Labs (formerly lablab.ai)
- **Event page:** https://starfieldlabs.ai/ai-hackathons/ultimate-ai-game-hackathon
- **Deadline:** 2027-01-31 22:59 UTC = **2027-02-01 07:59 KST**
- **Status:** local starter package (prototype `v0.1.0-prototype`, prepared 2026-12-30). Nothing in this folder has been registered, uploaded, published or submitted. Every external step is listed as an account-owner action in `docs/SUBMISSION_CHECKLIST.md`.
- **Copyright:** © 2026–2027 Neoeurekalab. All Rights Reserved. · **Contact:** neoeurekalab@gmail.com

---

## 1. What this is

AI game demos often stop at a tech showcase: a few seconds of generated scenery with no loop, no ending, and a paid API call required to play. Emberloom is built as a small, complete answer:

- **A loop you can finish.** Carry one ember across a grid garden, light braziers before the ember dims, and watch each lit brazier shift the paths for the next stretch.
- **Five nights with an ending.** Five stages of roughly 60–90 seconds each, a closing scene, and a title screen — about 6–8 minutes in total.
- **Free and offline for the judges.** A single static HTML file (`game/index.html`) that opens from disk or any static host. No account, no backend cost, no live AI calls.
- **Transparent AI use.** All dialogue, hints and ambient events come from an `EmberAI` provider interface whose shipped implementation is a deterministic, seeded rule engine (`rule-mock`) embedded in the page. A tool-by-tool record lives in `docs/AI_USE_LEDGER.md`.
- **A testable build.** A keyboard-only Playwright bot replays each night's optimal route key by key and proves the game can be completed; an offline solver proves every night is finishable within the ember budget.

---

## 2. Play it right now

No install, no build step, no network:

```bash
# Option A — open the file directly in any modern browser
open game/index.html            # macOS
xdg-open game/index.html        # Linux
# (or double-click game/index.html)

# Option B — serve the folder locally and open http://localhost:8000/game/
python3 -m http.server 8000
```

The prototype is a single file (`game/index.html`, about 70 KB) with the world data embedded as JSON. It runs from `file://` because browsers block `fetch()` of local JSON files; `tools/sync_embed.py` is the only writer of the embedded block and regenerates it from `data/game_world_config.json` and `data/npc_personas.json`.

To confirm the build on your machine:

```bash
python3 tools/verify_package.py     # data, levels, solvability, digests, placeholder/privacy scan → RESULT: PASS
python3 tools/run_bot_test.py       # Playwright keyboard bot plays all five nights → docs/bot_test_report.json
```

`run_bot_test.py` needs `playwright` and a Chromium build (`pip install playwright && playwright install chromium`). On a minimal Linux image, also point `LD_LIBRARY_PATH` at the directory holding Chromium's shared libraries (libnspr4, libnss3, libatk, …) if the browser cannot start.

---

## 3. The five nights

| Night | Title | Grid | Braziers | Dewdrops | Mechanic taught | Solver min steps | Ending warmth (solver / bot) |
|---|---|---|---:|---:|---|---:|---:|
| 1 | First Spark — The Terrace Gate | 9×7 | 1 | 1 | Move, light a brazier, the gate needs every brazier | 10 | 92 / 92 |
| 2 | Bridge of Reeds — The First Pond | 13×7 | 2 | 1 | A lit brazier raises a bridge of reeds over water | 12 | 88 / 88 |
| 3 | The Reed Listener — The Middle Beds | 11×9 | 3 | 2 | Each brazier opens a door of hedge to the next room; talk to an NPC | 14 | 97 / 97 |
| 4 | The Bell Ranger's Gate — The Orchard Wall | 13×9 | 3 | 3 | One hedge opens while another closes behind you; an early open corridor tempts a detour | 16 | 72 / 82 |
| 5 | The Glass Gardener — The Heart of the Loom | 11×11 | 4 | 3 | Four wings open in sequence around a hub; the ending waits in the south wing | 25 | 68 / 68 |

Numbers in the table are measured, not estimated: the solver figures come from `tools/ember_solver.py` (breadth-first search that keeps the highest warmth per state, so it is a conservative lower bound — the in-game ambient events only help), and the bot figures from `docs/bot_test_report.json`. Night 4 ends higher in the bot run because the bot's route earns the `tailwind` ambient event, which halves warmth loss for a few steps.

### Controls

| Key | Action |
|---|---|
| `W A S D` / `Arrow keys` | Move one tile |
| `Space` / `E` | Light a brazier on or next to you · talk to an NPC · hear a hint from Lumi · close a dialogue |
| `Enter` | Confirm (title, night intro, night complete, ending) |
| `P` / `Esc` | Pause (then `N` restart night · `T` title · `Enter` resume) |
| `M` | Sound on / off |
| `R` | Reduced motion on / off |
| `H` (title screen) | How to play |

Progress is stored in the browser's `localStorage` under `emberloom.save.v1` (best steps per night, nights cleared) and settings under `emberloom.settings.v1`. Clearing site data resets everything.

### Rules of play

1. Every step costs warmth (`decayPerStep` is 2 on Night 1 and rises to 4 on Nights 4–5).
2. Lighting a brazier is free and refills warmth (`brazierGain`, 45 down to 40), capped at 100. Stand on it or beside it and press `Space`.
3. Lighting the k-th brazier applies every path shift with `after = k`: hedges open, bridges of reeds rise, or a hedge knits shut.
4. Dewdrops refill a little warmth (`dewGain`, 25) once each.
5. The gate `E` is locked until every brazier of the night is lit. Walking into it early — or pressing `Space` beside it — makes Lumi explain why.
6. If warmth reaches 0, the ember dims and the night simply restarts. No progress outside the night is lost.
7. Lumi, the lantern-moth companion, speaks when warmth runs low, when a gate is locked, and when you have gone a while without lighting anything; pressing `Space` with nothing beside you gives one short hint for the current night.
8. Ambient events (`tailwind`, `fireflies`, `moonbeam`, `fog`) are generated by the rule engine from the event table in `data/game_world_config.json`, seeded per night and step, so a run is reproducible.

---

## 4. Architecture

### 4.1 Shipped prototype (single file, zero dependencies)

```
game/index.html
├── <style>            all UI: HUD, dialogue box, toast, overlay cards, scaled 960×640 stage
├── #world-data        JSON block: { world: game_world_config, personas: npc_personas }
│                      (generated by tools/sync_embed.py — never edited by hand)
├── EmberAI            provider registry: registerProvider(name, {dialogue, hint, event}),
│                      setProvider(name), dialogue(), hint(), event(), info()
│   └── rule-mock      deterministic rule engine: condition matcher for persona lines,
│                      rotation counters (no immediate repeats), specificity preference,
│                      seeded ambient-event table with per-night "once" and cooldown rules
├── Game state (G)     screen, settings, save, current night state (grid, braziers, dew,
│                      warmth, shifts applied, events fired, dialogue, counters)
├── Rules              step() · interact() · lightBrazier() · talkTo() · tickEvents()
│                      checkHints() · completeNight() · showDimmed()
├── Renderer           Canvas 2D, 960×640 logical, devicePixelRatio aware: 2.5D slabs,
│                      animated braziers, ember orb, companion, dewdrops, gate, fog,
│                      guide ring, particles, vignette (all suppressed by reduced motion)
├── AudioSys           WebAudio oscillators only: step, bump, water, dew, brazier chord,
│                      event, night-clear arpeggio, dim slide (muted with M)
├── Input              keyboard handler per screen (title, help, intro, playing, pause,
│                      night clear, dimmed, ending)
└── window.Emberloom   test hooks: snapshot(), resetProgress(), ai, world, personas, version
```

### 4.2 Target production build (build-week plan)

The prototype keeps the exact loop and data contracts of the submission plan, in a lighter shell so judges can play today. The build-week target, per the original concept note, is:

```
Game client (TypeScript + Vite + three.js)
  ├─ scenes/   5 night stages + ending
  ├─ systems/  ember timer · brazier · path shift · hint trigger · save
  ├─ audio/    WebAudio music + sfx (baked files)
  └─ ui/       title, pause, reduced motion, credits + AI-use ledger
Hosting: static build on free static hosting (no login, no backend at play time)
Tests:   Playwright bot plays each stage with scripted input × 3 seeds → logs
Tools:   client/ (game) · tools/ (asset export scripts) · tests/ · README.md · LICENSE (MIT)
```

The data files (`data/game_world_config.json`, `data/npc_personas.json`) and the `EmberAI` provider interface are designed to carry over unchanged: the same stages, shifts, personas, conditions and event table drive either renderer.

### 4.3 How AI is designed into the game

- **At play time there is no AI service call.** The `EmberAI` provider interface (`window.EmberAI`) is the single door for anything that "speaks": NPC dialogue, companion hints and ambient events. The shipped provider, `rule-mock`, is a deterministic rule engine that reads the persona bank and the event table from the embedded data and returns `{ name, color, text }` lines and `{ id, effect, text }` events. That keeps the judges' play session free, stable and offline.
- **Data-driven personas.** Every line in `data/npc_personas.json` is either plain text or `{ "when": {...}, "text": "..." }` with conditions (`nightEquals`, `lit`, `litMin`, `allLit`, `warmthBelow`, `stepsSinceBrazierAtLeast`, `dewTaken`, `firstTalk`). The provider keeps only lines whose conditions hold, prefers the most specific match, and rotates through ties with a per-`(npc, trigger)` counter.
- **Seeded event generation.** `event(context)` walks the table in order, checks `when` conditions, rolls a deterministic hash of `seed ^ night ^ steps ^ event id` against `chance`, and returns the first match. `oncePerNight` and `cooldownSteps` keep events from stacking.
- **Swappable provider.** Any engine that implements `dialogue(npcId, trigger, ctx)`, `hint(ctx)` and `event(ctx)` can be registered at boot with `EmberAI.registerProvider(name, impl)` and selected with `EmberAI.setProvider(name)` — for example, an offline-baked dialogue file produced by a language model during build week, or a local model adapter. The bot test exercises this path with a stub provider (`rule_checks.ai_provider_interface`).
- **Offline-generated assets.** The cover (`docs/emberloom_cover_1280x720.png`) is rendered by Pillow (`tools/make_cover.py`), and the WebAudio sounds are synthesized at play time. No asset comes from another game.
- **AI Use Ledger.** `docs/AI_USE_LEDGER.md` is the public table of tool · plan · role · date · license, to be completed as assets are produced during build week. The rule engine and this starter package's code and data were drafted with an AI coding assistant in a local session; that entry is already recorded.

---

## 5. Data files

| File | Shape | Key fields |
|---|---|---|
| `data/game_world_config.json` | object | `meta` (title, version, seed, deadline, copyright, contact) · `rules` (maxWarmth, gains, tween, hint thresholds, storage keys, tailwind factor) · `ai` (provider, interface, note) · `palette` (colorblind-safe Okabe-Ito-inspired scheme on deep night blue) · `audio` · `stages[5]` (rows, decay, gains, shifts, npcs, intro/hint/clear text, music root) · `events[]` (when, chance, effect, text) · `ending[]` · `credits[]` |
| `data/npc_personas.json` | object | `documentation` (line format, condition list, trigger list) · `personas{ lumi, moss_keeper, reed_listener, bell_ranger, glass_gardener }` each with `name`, `title`, `role`, `color`, `bio`, `lines{ trigger: [ text or { when, text } ] }` |

Stage grid legend: `#` hedge · `.` path · `w` water · `S` start · `E` exit gate · `B` brazier · `D` dewdrop. Path shifts change `#` → `.` (hedge opens), `w` → `.` (reed bridge) or `.` → `#` (hedge closes). A shift may never overwrite `S`, `B`, `D` or `E`; the verifier enforces this.

All names, places and lines are original and fictional. No real people, companies or personal data appear anywhere in the data files.

---

## 6. Testing and measured results

### 6.1 What the verifier checks (`tools/verify_package.py`)

- Every required file exists; both JSON files parse.
- Five stages `night-1 … night-5`, each structurally valid (width, start, one gate, braziers, shifts within bounds, NPCs on walkable tiles).
- Each night is finishable: the solver reports `solvable: true` and an ending warmth above zero; summary matches the table in section 3.
- Personas referenced by stages exist; event effects are from the known set; `chance` in (0, 1].
- The embedded data block inside `game/index.html` is byte-for-byte the same JSON as the two data files.
- Cover image exists, is 1280×720 PNG; `tools/make_cover.py` contains no Hangul and no forbidden term.
- Scripts compile (`py_compile`); the bot report says `PASS`, all five nights solved, ending reached.
- Copyright line and the official contact appear in README, the game file, the docs and the demo script.
- Forbidden-term and personal-identifier scan over every text file: zero hits.
- Placeholder-term, personal-data pattern (phone, address, e-mail allow-list), credential and local-path scan over every text file: zero hits.
- `docs/BUILD_SUMMARY.md` inventory digests match the files on disk.

### 6.2 What the bot does (`tools/run_bot_test.py`)

Headless Chromium opens `game/index.html` from disk (`file://`, no server, no network) and plays with keyboard events only:

| Check | Result |
|---|---|
| Settings toggles `M` (sound) and `R` (reduced motion) | pass — off → on → off |
| Locked gate refuses entry on Night 1; Lumi explains on both walk-in and `Space` | pass — player stays at (5,6), message mentions the gate |
| Letting the ember dim and retrying | pass — dimmed after 54 extra moves, `Enter` restarts Night 1 at warmth 100, steps 0 |
| Full playthrough Nights 1–5 with the solver's route replayed key by key | pass — 5/5 nights, 101 key presses, ending screen reached |
| Save record | `cleared: 5`, best entries for all five nights |
| `EmberAI` provider interface accepts a registered stub provider and returns to `rule-mock` | pass |
| Console errors | none |

Per-night bot results (from `docs/bot_test_report.json`, 2026-12-30): steps 10 / 12 / 14 / 16 / 25 — identical to the solver minima — with ending warmth 92 / 88 / 97 / 82 / 68, all at or above the solver's expected value. Ambient events fired in the run: `fog` on every night, `tailwind` on Nights 3–5; `fireflies` and `moonbeam` are available but were not triggered by the optimal routes.

Screenshots from the run are in `docs/screenshots/` (title, locked gate, Night 1 complete, Night 4 complete, ending, title after ending).

*Sample note:* these numbers are from one deterministic bot run on 2026-12-30 (Python 3.12, Playwright Chromium headless, 1280×800 viewport). They measure the prototype, not a finished commercial build.

---

## 7. Repository layout

```
05-ultimate-ai-game-emberloom/
├── README.md                       this file
├── LICENSE                         MIT (owner to confirm before the repo is made public)
├── .gitignore
├── game/
│   └── index.html                  playable single-file HTML5 prototype (Canvas 2D, WebAudio, embedded data)
├── data/
│   ├── game_world_config.json      stages, rules, palette, event table, ending, credits
│   └── npc_personas.json           Lumi + four NPC personas, conditioned line banks
├── docs/
│   ├── emberloom_cover_1280x720.png   cover image (Pillow-rendered, English only)
│   ├── SUBMISSION_BRIEF.md         verified event facts, submission copy, judging map, build plan
│   ├── SUBMISSION_CHECKLIST.md     official requirements → artifacts, owner actions, 24-hour checks
│   ├── AI_USE_LEDGER.md            tool · plan · role · date · license ledger
│   ├── BUILD_SUMMARY.md            file inventory (bytes · SHA-256) and verification results
│   ├── bot_test_report.json        measured bot run
│   └── screenshots/                six screenshots captured by the bot run
├── demo/
│   └── DEMO_SCRIPT_5M.md           five-minute demo video script with timecodes and on-screen actions
└── tools/
    ├── ember_solver.py             offline BFS solver shared by verifier and bot
    ├── sync_embed.py               writes the embedded data block in game/index.html from data/*.json
    ├── make_cover.py               renders docs/emberloom_cover_1280x720.png
    ├── run_bot_test.py             Playwright keyboard bot → docs/bot_test_report.json + screenshots
    ├── verify_package.py           full package verification
    └── build_summary.py            regenerates the inventory table in docs/BUILD_SUMMARY.md
```

---

## 8. Accessibility

- **Keyboard only** — every screen is operable with arrows/WASD, `Space`, `Enter`, `Esc`, plus single-letter shortcuts.
- **Reduced motion** (`R`) — turns off movement tweening, flame flicker, particle drift, water ripple motion, gate pulse and the guide-ring animation.
- **Colorblind-safe palette** — Okabe-Ito-inspired orange/yellow ember, sky-blue water and gate, green hedges and magenta/teal NPC accents on deep night blue; state is also carried by shape (locked bars vs open arch, lit flame vs faint ember dot) and by the HUD text (`1/2 braziers`, numeric warmth).
- **Sound can be muted** (`M`) and the game is fully playable silent.
- **Persistent settings** in `localStorage`; no account.
- The 960×640 stage scales to fit the window, so it fits small laptop screens without scrolling.

---

## 9. Limitations and build-week next steps

Known limits of this starter prototype (honest list):

- The prototype is Canvas 2D with a 2.5D slab look, not the three.js 3D scene of the production plan; there is no background music track yet (sound is WebAudio effects only).
- Five nights, four NPCs and one companion; dialogue banks are short by design and rotate.
- The bot replays one optimal route per night; a multi-seed noisy-input bot and a frame-time log are build-week work.
- No hosted play link, public repository, video or PDF has been created yet — those are account-owner actions listed in `docs/SUBMISSION_CHECKLIST.md`.

Build-week plan (KST):

| Period | Work |
|---|---|
| 12/30–01/04 | Freeze the one-page design, confirm rules and licenses, fill the AI Use Ledger as assets are made |
| 01/05–01/14 | Production client skeleton (TypeScript + Vite + three.js), movement/ember/brazier/path-shift systems, offline asset export |
| 01/15–01/18 | Asset freeze while the two earlier deadlines (VisionPsy, ContextCon) are handled; bug fixes |
| 01/19–01/24 | Five stages, ending, save, accessibility; Playwright bot × 3 seeds; frame-time log |
| 01/25–01/27 | PDF presentation (≤ 50 MB), five-minute YouTube video, README + AI Use Ledger final pass |
| 01/28–01/30 | Public repo cleanup, clean-profile check of play link, video and repo |
| 01/31–02/01 07:59 | Final submission and edits (close 2027-01-31 22:59 UTC) |

---

## 10. Reuse declaration and licenses

- **Built for this hackathon:** all stage layouts, rules, text, data, code and the cover in this folder were created for Emberloom; no game was started before this hackathon.
- **Libraries reused at play time:** none. `game/index.html` uses only browser built-ins (Canvas 2D, WebAudio, `localStorage`).
- **Tools reused (build/verify only):** Python 3.12 standard library; Pillow (cover rendering); Playwright + Chromium (keyboard bot); `tools/ember_solver.py`, `tools/sync_embed.py`, `tools/make_cover.py`, `tools/verify_package.py`, `tools/build_summary.py` are original to this package.
- **Assets from other games:** none. The plan's GTA VI prize is unrelated to the game's content and nothing from it — characters, art, map, music or code — is used.
- **License:** MIT (see `LICENSE`); the owner confirms or replaces it before the repository becomes public.

---

© 2026–2027 Neoeurekalab. All Rights Reserved. · neoeurekalab@gmail.com
