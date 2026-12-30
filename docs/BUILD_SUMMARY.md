# Emberloom — build summary

- **Package root:** `05-ultimate-ai-game-emberloom/` (this repository) — Ultimate AI Game Hackathon, Starfield Labs
- **Prepared:** 2026-12-30 (local starter package; prototype `v0.1.0-prototype`; deadline 2027-01-31 22:59 UTC = 2027-02-01 07:59 KST)
- **Files listed:** 24 · **total size:** 1,551,174 bytes
- This file (`docs/BUILD_SUMMARY.md`) is not listed in its own table (its digest changes with every edit).
- **Scope:** local files only — zero external sign-ups, logins, submissions, payments or paid API calls

## 1. File inventory (bytes · SHA-256)

| Path | Bytes | SHA-256 |
|---|---:|---|
| `.gitignore` | 161 | `cd9d7ed928bc00fb88a372d39e0c1231fbf75770e9d5086a18956186d1374c96` |
| `LICENSE` | 1076 | `ee3881726368465f30434d17f4f786ab5dcc6432dada7e7a0cebfbf1a2858477` |
| `README.md` | 20882 | `8e7fbf7c4bbe2bc050f9f37e690c47f41ce5738ff1acea254c290d69578d5a7f` |
| `data/game_world_config.json` | 12357 | `4babfe0087a68650b08d893dfdcf14070fcf5575ae6de4ad76414c9da5e1bd09` |
| `data/npc_personas.json` | 9408 | `18fe94cda848a75ee97e0e116369d802d82faf77ce997dfc14db71c7d8c1975a` |
| `demo/DEMO_SCRIPT_5M.md` | 9522 | `75a042ac5062580dd96ef6492576ab7fbfea1887b00d827e05f871b6c5140eed` |
| `docs/AI_USE_LEDGER.md` | 4240 | `1aa8cb97ef51cc3eed442a2b93664f1f1f72f36a9fb2b3746545016cef959a81` |
| `docs/SUBMISSION_BRIEF.md` | 9511 | `29d18f287ca7356446f710664ad916def0c391f5e1231c38902093be0c90aca2` |
| `docs/SUBMISSION_CHECKLIST.md` | 7688 | `cefd3bacff40811416649458585231b463093d7987cb5aa11a9864b2bf7f099b` |
| `docs/bot_test_report.json` | 5979 | `f50f1b8990ba74190dbf8b33ef52eb78370221ba47345cb3450c49e01ed7f596` |
| `docs/emberloom_cover_1280x720.png` | 276056 | `26dca29ff01d69c8e18d375260a447e7cf8840057374fdee7819b017c0589f18` |
| `docs/screenshots/01_title.png` | 151488 | `9ab2cdafe0b750e35cbf0fea0350440d09c1972b2f3770a312d05d29361762a8` |
| `docs/screenshots/02_night1_locked_gate.png` | 285083 | `b3c4e48d247d46cf37cea8edd6005cc938b12c8335b5989c874564761769c83f` |
| `docs/screenshots/03_night1_clear.png` | 155926 | `111b7bd4e83b38307e654f12916662651510def023ec332168fd10e6a830d464` |
| `docs/screenshots/04_ending.png` | 149658 | `52442b1334e3b5bd6ea3f2be98bfe621b4f0b87d2df4a28e2131222da87ed744` |
| `docs/screenshots/05_night4_clear.png` | 166044 | `50961cafd315db63d00033eb8e31ba450b06bf1ccb4b0b123db08cd00d792e4d` |
| `docs/screenshots/06_title_after_ending.png` | 151940 | `6fb978d319eef3649ebaaf512877569adce16da9f538269430528716138cbef3` |
| `game/index.html` | 70753 | `3bb867897db14a240841fcc30bd0054f2dcb6ddd25f362ab7ce8b9612654eebe` |
| `tools/build_summary.py` | 9078 | `eafd58dfe11247c63e5ac08083f9d3ff05ceaf09388b07e601c641bd8c4cacea` |
| `tools/ember_solver.py` | 10266 | `ad421d3ca642379df1065488af35460b16c60327fa5309353651db7c98bbd796` |
| `tools/make_cover.py` | 10560 | `a37d7a79a62abcac1f75a78214f6815812c667cdcf4dac08721b1dcc441352d3` |
| `tools/run_bot_test.py` | 14568 | `5e8f1893d2f92b29017dec25be4eb55511540d18f97432ae869b72b35cabb039` |
| `tools/sync_embed.py` | 2149 | `b70cce270766e76a957dfb159579e2c8496168d07a9844dccc05cc19a2ae2afc` |
| `tools/verify_package.py` | 16781 | `51af23537fe003f40ebf56790e1da29fdd386a9ba810c5a2af02fc843898fa81` |

## 2. Deliverables vs brief

| Required item | Artifact | Status |
|---|---|---|
| Folder structure (`README.md`, `game/`, `data/`, `demo/`, `docs/`, plus `tools/`) | `README.md`, `LICENSE`, `game/index.html`, `data/`, `demo/`, `docs/`, `tools/` | done |
| `README.md` draft (English: overview, architecture, AI design, local run, copyright, contact) | `README.md` | done |
| Playable single-file HTML5 prototype (core loop, AI NPC/dialogue + event generator interface, rule-mock engine) | `game/index.html` (Canvas 2D, WebAudio, embedded data, `window.EmberAI`, `window.Emberloom`) | done |
| Fictional world, dialogue and item data | `data/game_world_config.json`, `data/npc_personas.json` | done |
| Cover image (Pillow-rendered, 1280×720, English only, checked by eye) | `docs/emberloom_cover_1280x720.png`, `tools/make_cover.py` | done |
| Five-minute demo script | `demo/DEMO_SCRIPT_5M.md` | done |
| Submission brief, checklist, AI ledger | `docs/SUBMISSION_BRIEF.md`, `docs/SUBMISSION_CHECKLIST.md`, `docs/AI_USE_LEDGER.md` | done |
| Build summary (this file) | `docs/BUILD_SUMMARY.md` | this file |
| Verification tooling and measured bot report | `tools/ember_solver.py`, `tools/verify_package.py`, `tools/run_bot_test.py`, `tools/sync_embed.py`, `tools/build_summary.py`, `docs/bot_test_report.json`, `docs/screenshots/` | done |

## 3. Game measured numbers (solver and keyboard bot)

| Night | Braziers | Dewdrops | Solver min steps | Shortest-route ending warmth | Bot steps | Bot ending warmth | Bot ambient events |
|---|---:|---:|---:|---:|---:|---:|---|
| Night 1 — First Spark | 1 | 1 | 10 | 92 | 10 | 92 | fog |
| Night 2 — Bridge of Reeds | 2 | 1 | 12 | 88 | 12 | 88 | fog |
| Night 3 — The Reed Listener | 3 | 2 | 14 | 97 | 14 | 97 | fog, tailwind |
| Night 4 — The Bell Ranger's Gate | 3 | 3 | 16 | 72 | 16 | 82 | tailwind, fog |
| Night 5 — The Glass Gardener | 4 | 3 | 25 | 68 | 25 | 68 | fog, tailwind |

- Solver: breadth-first search over (tile, lit braziers, dewdrops collected), keeping the highest warmth per state — a conservative lower bound, because ambient events only help the player.
- Bot run (`docs/bot_test_report.json`, 2026-12-30T02:26:32+00:00): PASS · 5/5 nights solved · 101 key presses in the full run · ending reached: True · console errors: 0
- Rule checks: settings toggles, locked gate, dim-and-retry (dimmed after 54 extra moves, warmth restored to 100), AI provider interface — all PASS.
- Save record after the run: cleared 5, nextNight 5, best entries ['night-1', 'night-2', 'night-3', 'night-4', 'night-5'].

## 4. Validation results

| Check | Result |
|---|---|
| `python3 tools/verify_package.py` — required files, py_compile, data shapes, stage structure, solvability, embedded-data equality, AI interface tokens, no-network check, cover 1280×720 RGB PNG, bot report, copyright/contact, placeholder-term + personal-data pattern + credential scan, inventory digests | PASS (`RESULT: PASS`) |
| `python3 tools/run_bot_test.py` — headless Chromium opens `game/index.html` from disk (file://) and plays with keyboard events only | PASS (5/5 nights, ending reached, 0 console errors) |
| Placeholder terms (7 generic markers in the verifier) and personal-data patterns (phone, e-mail allow-list, local paths, credentials; optional out-of-tree private blocklist) — all text files | 0 hits |
| Foreign e-mail addresses — only the official contact address appears | 0 hits |
| Hangul in README, game file, data files, docs, demo script, cover script | 0 hits |
| Cover image size/format | 1280×720 RGB PNG, 276,056 bytes at last render, visually checked |
| External sign-up / login / submission / paid API | 0 — local files only |

## 5. Environment used for the recorded run

- Python 3.12.16 · Pillow 13.0.0 · numpy 2.5.4 · Playwright (sync API) with headless Chromium · viewport 1280×800
- The bot run needed the Chromium shared libraries (libnspr4, libnss3, libatk, …) on `LD_LIBRARY_PATH`; nothing in the package depends on that path.
- No network access was used by the game or the tests.

## 6. Rebuild / verify commands

```bash
cd 05-ultimate-ai-game-emberloom
python3 tools/sync_embed.py     # data/*.json -> embedded block in game/index.html
python3 tools/make_cover.py     # re-render docs/emberloom_cover_1280x720.png
python3 tools/run_bot_test.py   # keyboard bot -> docs/bot_test_report.json + docs/screenshots/
python3 tools/build_summary.py  # rewrite this summary (inventory + measured numbers)
python3 tools/verify_package.py # full verification -> RESULT: PASS
```

## 7. Remaining owner actions (not done here)

- Register on the event page; confirm rules, eligibility and judging details (weights unconfirmed).
- Publish `game/` to free static hosting; test the play link in a clean logged-out profile.
- Publish the public GitHub repository (MIT license confirmed by owner) with this folder.
- Record the five-minute video (`demo/DEMO_SCRIPT_5M.md`), assemble the PDF (outline in `docs/SUBMISSION_BRIEF.md`), complete the AI Use Ledger for build-week assets.
- Submit before 2027-01-31 22:59 UTC = 2027-02-01 07:59 KST.

---

© 2026–2027 Neoeurekalab. All Rights Reserved. · neoeurekalab@gmail.com
