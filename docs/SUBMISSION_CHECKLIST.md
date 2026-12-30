# Emberloom — Submission checklist

**Event:** Ultimate AI Game Hackathon — Starfield Labs · https://starfieldlabs.ai/ai-hackathons/ultimate-ai-game-hackathon
**Deadline:** 2027-01-31 22:59 UTC = **2027-02-01 07:59 KST** (edits allowed until then)
**Internal target:** submit by 2027-01-30 21:00 KST (more than 24 hours of buffer)

Sources: the event facts verified during preparation. Anything marked **unconfirmed** must be re-checked on the official page before relying on it. Nothing in this package registers, logs in, uploads or pays for anything.

---

## 1. Official requirements → artifacts

| # | Official requirement | Where it lives / how it is satisfied | Pre-build state |
|---|---|---|---|
| 1 | A **new game** built for this hackathon | Emberloom prototype `v0.1.0-prototype`, first created for this event; README §10 reuse declaration | Prototype ready |
| 2 | **Title ≤ 80 characters** | `docs/SUBMISSION_BRIEF.md` §2.1 — "Emberloom" (9 characters) | Ready |
| 3 | **Summary ≤ 280 characters** | `docs/SUBMISSION_BRIEF.md` §2.2 — 249 characters (counted) | Ready |
| 4 | **Cover image** (rights cleared) | `docs/emberloom_cover_1280x720.png` — Pillow-rendered, English only, original | Ready |
| 5 | **Technologies used** list | `docs/SUBMISSION_BRIEF.md` §2.3 | Ready |
| 6 | **PDF presentation**, one file ≤ 50 MB | Outline in `docs/SUBMISSION_BRIEF.md` §2.5 | Outline ready; PDF to assemble in build week |
| 7 | **YouTube video ≤ 5 minutes** | `demo/DEMO_SCRIPT_5M.md` — timed to 4:55 with routes verified by the bot | Script ready; record and upload in build week |
| 8 | **Free playable demo link** for judges | `game/index.html` — single static file; publish `game/` on free static hosting | Local build ready; hosting link is an owner action |
| 9 | **Public GitHub repo + README** (how to run + how AI was used) | README §2 (run), §4.3 (AI), §6 (tests); MIT `LICENSE` | Local repo ready; publication is an owner action |
| 10 | **Use of AI** documented | README §4.3, `docs/AI_USE_LEDGER.md` | Ledger template ready; fill as assets are made |
| 11 | Reused tools declared | README §10 | Ready |
| 12 | No assets from other games | All art, text, data and sound original; cover rendered by our script | Ready |
| 13 | Optional ElevenLabs award (form question + README + video) | `docs/SUBMISSION_BRIEF.md` §2.9 — only if a real ElevenLabs-made voice is in the build | Not entered |
| 14 | Register on the event page (free; Google/GitHub/email sign-in; team 1–6) | Event page — account owner only | Not started |
| 15 | Submit / edit before the deadline | Event page — account owner only | Not started |

---

## 2. Package deliverables produced locally

- [x] Folder structure: `README.md`, `LICENSE`, `.gitignore`, `game/`, `data/`, `demo/`, `docs/`, `tools/`
- [x] `game/index.html` — playable single-file HTML5 prototype (Canvas 2D, WebAudio, embedded data, `window.EmberAI` provider interface, rule-mock engine, `window.Emberloom` test hooks)
- [x] `data/game_world_config.json` — 5 stages, rules, palette, event table, ending, credits
- [x] `data/npc_personas.json` — Lumi companion + 4 NPC personas with conditioned line banks
- [x] `docs/emberloom_cover_1280x720.png` — 1280×720 cover rendered by `tools/make_cover.py`; checked by eye
- [x] `demo/DEMO_SCRIPT_5M.md` — five-minute script, timecodes, key routes, production notes
- [x] `docs/SUBMISSION_BRIEF.md`, `docs/AI_USE_LEDGER.md`, `docs/BUILD_SUMMARY.md`
- [x] `docs/bot_test_report.json` + `docs/screenshots/` (6 screenshots)
- [x] Tooling: `tools/ember_solver.py`, `tools/sync_embed.py`, `tools/make_cover.py`, `tools/run_bot_test.py`, `tools/verify_package.py`, `tools/build_summary.py`
- [x] Verification: `python3 tools/verify_package.py` → `RESULT: PASS`; `python3 tools/run_bot_test.py` → `RESULT: PASS` (5/5 nights, ending reached)
- [x] Zero external sign-ups, logins, submissions, payments or paid API calls in preparing this package
- [x] No personal data, real names, phone numbers, addresses or account handles in any file or image

---

## 3. Owner actions before submission (not done here)

- [ ] Register on the event page (free; Google/GitHub/email) — account owner only; team 1–6 if a team entry is chosen
- [ ] Re-read the event rules on the page and confirm: deadline, eligibility (18+), team size, asset rules, prize terms, judging areas (weights are unconfirmed)
- [ ] Confirm the repository license (MIT in `LICENSE`) and that the repository is public with no secrets committed
- [ ] Publish the playable demo: push `game/` to free static hosting and open the link in a clean, logged-out browser profile; prepare a second mirror link
- [ ] Run `python3 tools/verify_package.py` and `python3 tools/run_bot_test.py` on the final tree and keep the reports
- [ ] Record the video from `demo/DEMO_SCRIPT_5M.md` (≤ 5:00), upload to YouTube (public or unlisted-but-link-accessible), check playback in a logged-out window
- [ ] Assemble the PDF presentation (≤ 50 MB) from the outline in `docs/SUBMISSION_BRIEF.md` §2.5
- [ ] Complete `docs/AI_USE_LEDGER.md` for every asset produced in build week (tool · plan · role · date · license)
- [ ] (Only if a real ElevenLabs voice ships in the build) answer the ElevenLabs form question and mention it in README and video
- [ ] Paste the final summary (249 characters) and title, submit, save the confirmation
- [ ] Re-check the submission form before the hard close: **2027-01-31 22:59 UTC = 2027-02-01 07:59 KST**

---

## 4. Pre-submit checks (final 24 hours)

- [ ] `python3 tools/sync_embed.py` leaves `game/index.html` unchanged (embedded data in sync)
- [ ] `python3 tools/verify_package.py` → `RESULT: PASS`
- [ ] `python3 tools/make_cover.py` reproduces `docs/emberloom_cover_1280x720.png` byte-for-byte (or the cover is re-checked by eye if Pillow version differs)
- [ ] `python3 tools/run_bot_test.py` → `RESULT: PASS`; report refreshed
- [ ] `python3 tools/build_summary.py` re-run if any file changed after the last summary
- [ ] Video length ≤ 5:00; every number quoted matches `docs/bot_test_report.json` / `docs/BUILD_SUMMARY.md`
- [ ] Play link, video and repository all open without login in a clean browser profile
- [ ] No personal data or account handles visible in video, screenshots, repo history or PDF
- [ ] Title ≤ 80 characters, summary ≤ 280 characters, PDF ≤ 50 MB, video ≤ 5 min — all re-measured on the final files
- [ ] Submission confirmation saved (screenshot + e-mail)

---

## 5. Open items and risks

| Item | Status | Action before submit |
|---|---|---|
| Judging weights | **Unconfirmed** | Check the event page; map evidence per `docs/SUBMISSION_BRIEF.md` §3 |
| ElevenLabs free Creator codes | **Unconfirmed** availability | Do not depend on them; WebAudio sound works without them |
| ElevenLabs optional award | Not entered — no ElevenLabs asset in the build | Enter only if a real baked voice is added |
| Prize terms | Non-cash; payout up to 90 days; organizer may change or cancel | Accept as stated; do not promise cash to anyone |
| Static hosting link | Not created | Owner publishes and tests in a clean profile |
| Video and PDF | Not created | Build week, per the demo script and the PDF outline |
| Build-week 3D pass | Prototype is Canvas 2D; plan targets three.js | Decide in build week whether the 2D build ships as final (it is playable today) while the 3D pass runs in parallel |
| Bot coverage | One deterministic run, optimal routes only | Add multi-seed noisy-input bot and frame-time log in build week |

---

© 2026–2027 Neoeurekalab. All Rights Reserved. · neoeurekalab@gmail.com
