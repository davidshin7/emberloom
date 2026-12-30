# Emberloom — Submission brief

**Event:** Ultimate AI Game Hackathon — Starfield Labs (formerly lablab.ai)
**Event page:** https://starfieldlabs.ai/ai-hackathons/ultimate-ai-game-hackathon
**Entry:** Emberloom (working title) — a cozy browser puzzle-adventure, five nights, one ember.

Everything below was checked against the official event page during preparation. Unconfirmed items are marked **unconfirmed** and must be re-checked on the official page before submission. Nothing in this package has registered, logged in, uploaded or paid for anything.

---

## 1. Verified event facts

| Item | Detail |
|---|---|
| Host / platform | Starfield Labs (formerly lablab.ai) |
| Registration & build | Registration opened 2026-11-27; build window 2026-11-30 to 2027-01-31 (9 weeks) |
| **Deadline** | **2027-01-31 22:59 UTC** (23:59 UTC+1) = **2027-02-01 07:59 KST**; edits allowed until the deadline |
| Eligibility | 18+, worldwide, free; solo or team of 1–6; online |
| Prizes (non-cash) | Every winning-team member: PS5 Pro + GTA VI + ElevenLabs Pro for 3 months ($297 value, 600k credits/month, one each) · **Best Project Built with ElevenLabs**: ElevenLabs Scale for 3 months ($897 value, 1.8M credits/month) for the whole team · certificate for every submitter; finalist and winner achievement certificates |
| AI tools | Unrestricted — "AI tools: Any. Paid or open source, through an API or run locally", "Any engine". AI encouraged across planning, code, world, characters, voice and sound |
| Judging areas | Gameplay · Use of AI · Technical execution · Architecture and code — **weights unconfirmed** (judges revealed later) |
| Required submission | Title ≤ 80 characters · Summary ≤ 280 characters · cover image · list of technologies used · **one PDF presentation ≤ 50 MB** · **YouTube video ≤ 5 minutes** · **free playable demo link** · **public GitHub repository with README** (how to run + how AI was used) |
| Rules | A **new game built for this hackathon**; reused earlier tools must be declared; only assets you hold rights to; no characters, art, maps, music or code from other games (GTA explicitly included); prize payout within up to 90 days; organizer may change rules or prizes or cancel; 1,393 registered builders · 501 teams at access time |
| Optional award | Best Project Built with ElevenLabs: answer the form question + mention in README and video. 100 free ElevenLabs Creator codes offered — availability **unconfirmed**, do not depend on it |
| Community stats | Access-time snapshot only; re-check before quoting anything in the video |

---

## 2. Submission fields — ready copy

### 2.1 Project title (limit 80 characters)

```
Emberloom
```
(9 characters.)

### 2.2 Summary (limit 280 characters — this copy is 249)

```
A cozy browser puzzle-adventure in one HTML file. Carry one ember across a sleeping garden over five short nights: light braziers before it dims and the paths shift. Free, no login, no live AI at play time, offline rule engine, public AI-use ledger.
```

### 2.3 Technologies used

- HTML5 Canvas 2D (single-file, no framework, no runtime dependencies)
- Vanilla JavaScript (ES5-compatible), CSS, WebAudio API (oscillator-synthesized sound), `localStorage`
- JSON world data and persona bank (`data/game_world_config.json`, `data/npc_personas.json`)
- `EmberAI` dialogue/hint/event provider interface with a deterministic offline `rule-mock` engine
- Python 3.12 tooling: BFS stage solver, package verifier, data embedder, Pillow cover renderer, Playwright keyboard bot
- Playwright + headless Chromium for automated playthrough tests

### 2.4 Cover image

`docs/emberloom_cover_1280x720.png` — 1280×720 PNG, rendered offline by `tools/make_cover.py` (Pillow), English text only, original art.

### 2.5 PDF presentation (≤ 50 MB, one file — outline)

1. Title — Emberloom · five nights, one ember (use the cover image)
2. The problem — AI game demos with no loop, no ending, a paid API call at play time
3. The game — loop, five nights, controls, accessibility; one screenshot per night
4. How AI is used — provider interface, rule-mock engine, conditioned persona bank, seeded event table; AI Use Ledger table
5. Architecture — single-file map; production build plan (TypeScript + Vite + three.js)
6. Testing and measurements — solver table, bot run (5/5 nights, 101 key presses, 0 console errors), screenshots
7. Risks, limitations, next steps
8. Links — play link, repository, contact

Build-week command to export: assemble slides from this package, then print to PDF and confirm size under 50 MB.

### 2.6 YouTube video (≤ 5 minutes)

`demo/DEMO_SCRIPT_5M.md` — timecoded to 4:55 with narration, on-screen actions, captions and the verified key routes.

### 2.7 Playable demo link (free for judges)

Planned: the `game/` folder published as a static site (for example GitHub Pages or another free static host). A single `index.html` with no backend. The link must be opened in a clean, logged-out browser profile to confirm it plays without any account.

### 2.8 Public GitHub repository

Planned: this folder pushed to a public repository, MIT `LICENSE` confirmed by the account owner. README already covers how to run the game (`game/index.html`, `python3 -m http.server`) and how AI was used (section 4.3, plus `docs/AI_USE_LEDGER.md`).

### 2.9 Optional ElevenLabs award (only if the team chooses to enter it)

- Form question: describe how ElevenLabs is used in the project.
- Honest state today: **no ElevenLabs voice is in the build**. The prototype's sound is WebAudio synthesis and its dialogue is the rule-mock engine. If the build week adds a baked voice track (companion lines recorded with ElevenLabs and shipped as files, no runtime API), then answer the form question, mention it in the README and in the video; otherwise leave the optional award alone. Do not claim a voice that is not in the build.
- Free Creator codes (100) — availability unconfirmed; do not rely on them.

---

## 3. Judging areas → evidence in this package

| Judging area | What we can show | Where |
|---|---|---|
| **Gameplay** | A complete short game: five nights, one ember, braziers that refill warmth and shift paths, dewdrops, four NPCs plus companion Lumi, locked gate, dim-and-retry, clear cards, ending scene; keyboard only; reduced motion; colorblind-safe palette | `game/index.html` (playable now), `data/game_world_config.json`, `docs/screenshots/` |
| **Use of AI** | Explicit AI interface and offline rule engine; conditioned persona lines; seeded ambient event table (tailwind, fireflies, moonbeam, fog); swappable provider; public AI Use Ledger | README §4.3, `docs/AI_USE_LEDGER.md`, `data/npc_personas.json`, `data/game_world_config.json` (`events`, `ai`) |
| **Technical execution** | Deterministic, reproducible build; offline BFS solver proves solvability; Playwright keyboard bot plays all five nights; save/settings persistence; zero console errors; single file runs from `file://` | `tools/ember_solver.py`, `tools/run_bot_test.py`, `docs/bot_test_report.json`, `tools/verify_package.py` |
| **Architecture and code** | Clean separation of data, AI provider registry, rules, renderer, audio, input, public test API; data-driven stages; documented target architecture | README §4, `game/index.html` module map, `data/*.json` |

---

## 4. Risks and disclaimers

- **Prize is non-cash** (PS5 Pro + GTA VI + ElevenLabs Pro 3 months per winning-team member; ElevenLabs Scale 3 months for the ElevenLabs award; certificates for all submitters). No cash value stated.
- **Judging weights unconfirmed**; four areas only. Judges revealed later.
- **Competition:** 1,393 registered builders · 501 teams at access time; rules, prizes and terms may change or be canceled at the organizer's discretion; prize distribution may take up to 90 days; staff may join but cannot win.
- **Instant disqualification risks:** a game judges cannot play; any character, art, map, music or code from a game we do not hold rights to.
- **Tool license risk:** some free AI plans do not allow commercial use or keep rights; log tool, plan and date for every AI-made asset in `docs/AI_USE_LEDGER.md` and check licenses before shipping.
- **Free ElevenLabs Creator codes (100):** availability **unconfirmed** — do not depend on it; keep the WebAudio fallback.
- **Runtime stability:** no live paid API at play time; static files only; plan a second static mirror link.
- **Honesty:** quote only measured numbers (solver and single bot run, 2026-12-30) with sample stated; never describe planned features as shipped.

---

## 5. Build plan (KST)

| Period | Work |
|---|---|
| 12/30–01/04 | Freeze the one-page design; confirm rules, team size and licenses; ledger entries for assets as they are made |
| 01/05–01/14 | Production client skeleton (TypeScript + Vite + three.js): movement, ember, brazier, path shift, save; offline asset export |
| 01/15–01/18 | Asset freeze while the two earlier deadlines are handled; bug fixes |
| 01/19–01/24 | Five stages, ending, save, accessibility; Playwright bot across 3 seeds; frame-time log |
| 01/25–01/27 | PDF presentation, five-minute video, README + AI Use Ledger final pass |
| 01/28–01/30 | Public repo cleanup; clean-profile check of play link, video and repo |
| 01/31–02/01 07:59 | Final submission and edits (close 2027-01-31 22:59 UTC) |

---

© 2026–2027 Neoeurekalab. All Rights Reserved. · neoeurekalab@gmail.com
