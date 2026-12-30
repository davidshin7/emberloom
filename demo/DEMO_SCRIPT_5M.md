# Emberloom — five-minute demo video script (≤ 5:00)

**Format:** screen recording + English voice-over (or on-screen captions if recorded silent).
**Target length:** 4:55 hard stop — leave 5 seconds of black/silence so the upload never tips past 5:00.
**Recording source:** open `game/index.html` directly from disk (file://), browser window 1280×720, no other tabs, no bookmarks bar, OS notifications off, clean profile (no saved logins visible).
**What must NOT appear on screen:** any personal name, phone number, address, e-mail inbox, account page, or the event submission form.

Pre-roll checklist:

- [ ] Fresh browser profile; open `game/index.html`; title screen shows "Press Enter or Space to begin — Night 1".
- [ ] Sound on for the recording (or keep silent and rely on captions); note that all sound is synthesized in WebAudio.
- [ ] Practice the five routes once (keys are in the table below). Total: 77 moves + 13 `Space` light actions.
- [ ] Numbers quoted on camera are copied from `docs/bot_test_report.json` and `docs/BUILD_SUMMARY.md` only.

---

## Timeline

### 0:00 – 0:20 · Hook (20 s)

| | |
|---|---|
| **Screen** | Title screen of `game/index.html`, mouse still. Soft ember particles drift. |
| **Narration** | "Five nights. One ember. This is Emberloom — a cozy browser puzzle-adventure that you can open right now, from a single HTML file, with no login, no install and no internet." |
| **Caption** | EMBERLOOM — five nights, one ember · one HTML file · free, no login |

### 0:20 – 0:50 · Problem and concept (30 s)

| | |
|---|---|
| **Screen** | Cut to `docs/emberloom_cover_1280x720.png` full screen for 8 s, then back to the title screen. |
| **Narration** | "AI game demos often stop at a tech showcase: a few seconds of pretty scenery with no loop, no ending, and a paid API call standing between the judge and the game. Emberloom is the opposite bet. You carry one ember across a sleeping garden. Every step costs warmth. Light a brazier before it dims, and the garden shifts its paths for the next stretch. Five short nights, a real ending, about six to eight minutes in total." |
| **Caption** | One ember · one warmth bar · five nights · a real ending |

### 0:50 – 2:20 · Gameplay, Nights 1–3 (90 s)

| Time | Screen action | Narration |
|---|---|---|
| 0:50 | Press `Enter` (title → Night 1 intro). Hold 2 s on the intro card. Press `Enter`. | "Night 1 teaches the loop: move, read the warmth bar, and light the brazier." |
| 1:02 | `→ → Space` — first brazier lights, warmth refills, hedge opens. Hold 1.5 s. | "Stand beside a brazier and press Space. Warmth refills — and the hedge below pulls back, revealing a shortcut." |
| 1:18 | `→ ↓ ↓ → → → ↓ ↓` — dewdrop pickup, through the gate: "Night 1 complete" card. Pause 2 s. | "Dewdrops top up the ember. The gate only opens when every brazier of the night is lit. Ten steps, ninety-two warmth left." |
| 1:30 | `Enter` → Night 2 intro → `Enter`. | "Night 2 adds water. A lit brazier raises a bridge of reeds." |
| 1:42 | `↓ Space ↓ → → → → → → Space → → → →` — two bridges rise, gate open. Hold on the clear card 1.5 s. | "Two braziers, two bridges, twelve steps. Notice the NPC on the terrace — Old Moss will talk if you press Space beside him." |
| 1:58 | `Enter` → Night 3 intro → `Enter`. | "Night 3: the Reed Listener. Each brazier opens the next door of hedge." |
| 2:05 | Play Night 3: `↑ Space ↑ → → → → Space ↑ → ↑ ↑ ↑ → → Space →` — end on the close-up of the gate opening, then the clear card. | "Three braziers, two doors, and a clue that the next brazier is always one room away." |

### 2:20 – 3:10 · Nights 4–5 and the ending (50 s)

| Time | Screen action | Narration |
|---|---|---|
| 2:20 | `Enter` → Night 4 intro → `Enter`. Play `↑ ↑ Space → → → → Space → ↑ ↑ Space → → → ↑ ↑ → →`. Slow the cursor over the toast "the eastern corridor knits shut". | "Night 4 is the Bell Ranger's gate. Here a hedge opens and another closes behind you — the eastern corridor is a trap for the hasty." |
| 2:42 | Night 4 clear card, 1.5 s; `Enter` → Night 5 intro → `Enter`. Play Night 5 (`Space ← ← ↑ Space ↓ → → ↑ → ↑ ↑ Space ↓ ↓ ↓ → → → ↑ Space ↓ ← ← ↓ ← ↓ ↓ ↓`). Hold on the final gate glow. | "Night 5 is the heart of the loom: four wings, four braziers, one sleeping gardener. Every brazier opens the next wing." |
| 3:02 | Ending screen appears; scroll slowly over the lines and credits; hold 5 s. | "Every brazier lit. The garden remembers morning. The ending, the credits and the AI-use note are all in the same file." |

### 3:10 – 3:50 · Architecture and the AI Use Ledger (40 s)

| | |
|---|---|
| **Screen** | Switch to a text editor showing `data/npc_personas.json` (a `when` condition block) for 10 s; then `game/index.html` around the `EmberAI` registry (`registerProvider`, `rule-mock`, `dialogue`, `hint`, `event`) for 15 s; then `docs/AI_USE_LEDGER.md` for 15 s. |
| **Narration** | "Under the hood it is one HTML file: a Canvas 2D renderer, WebAudio sounds, and the world data embedded as JSON generated from these two data files. Everything that speaks goes through one interface, EmberAI. The shipped provider is rule-mock — a deterministic, seeded rule engine that reads conditioned lines from the persona bank and an ambient-event table from the world config. Honest and simple: no language model is called while you play. The AI Use Ledger in the repo records which tool made which piece — code, cover art, dialogue, tests — with its plan, date and license." |
| **Caption** | AI at build time · rule engine at play time · ledger in the repo |

### 3:50 – 4:30 · Bot results, measured (40 s)

| | |
|---|---|
| **Screen** | Terminal: `python3 tools/verify_package.py` (slow scroll over PASS lines, hold on `RESULT: PASS`), then `python3 tools/run_bot_test.py` result lines, then the table in `docs/BUILD_SUMMARY.md`. |
| **Narration** | "This is not just a pretty page. An offline solver proves every night can be finished inside the warmth budget: ten, twelve, fourteen, sixteen and twenty-five steps, with ending warmth of ninety-two, eighty-eight, ninety-seven, seventy-two and sixty-eight. A Playwright bot then opens the file from disk in headless Chromium and replays each route with keyboard events only — a hundred and one key presses for the whole game, all five nights cleared, ending reached, no console errors. These are our own measured numbers from a single deterministic run, and the report ships in the repo." |
| **Caption** | Solver: 5/5 nights finishable · Bot: 5/5 nights cleared, 101 key presses, 0 console errors |

### 4:30 – 4:50 · Limitations and next steps (20 s)

| | |
|---|---|
| **Screen** | Title screen again; toggle `R` reduced motion on and off once to show it; toggle `M` sound. |
| **Narration** | "What is not here yet: this starter is Canvas 2D, not the three.js scene from the build plan; there is no music track yet; and the bot plays one optimal route per night. The build weeks add the 3D pass, baked audio, multi-seed bot runs with frame-time logs, the PDF and the public repo. Accessibility is already in: keyboard only, reduced motion, a colorblind-safe palette and mute." |
| **Caption** | Honest limits · keyboard only · reduced motion · colorblind-safe palette |

### 4:50 – 5:00 · Play link and repo link (10 s)

| | |
|---|---|
| **Screen** | End card: "EMBERLOOM — play: [demo link] · code: [repo link] · © 2026–2027 Neoeurekalab. All Rights Reserved. · neoeurekalab@gmail.com". Links are pasted from the published build-week URLs, not typed from memory. |
| **Narration** | "Emberloom. Five nights, one ember. Play link and repository are below — both open without an account. Thank you." |
| **Caption** | Play: <demo link> · Code: <repo link> |

---

## Key script for the recorded routes (verified by the bot)

```
Night 1  → → Space → ↓ ↓ → → → ↓ ↓
Night 2  ↓ Space ↓ → → → → → → Space → → → →
Night 3  ↑ Space ↑ → → → → Space ↑ → ↑ ↑ ↑ → → Space →
Night 4  ↑ ↑ Space → → → → Space → ↑ ↑ Space → → → ↑ ↑ → →
Night 5  Space ← ← ↑ Space ↓ → → ↑ → ↑ ↑ Space ↓ ↓ ↓ → → → ↑ Space ↓ ← ← ↓ ← ↓ ↓ ↓
```

(`Space` lights the brazier next to the ember; all other keys are arrow moves. These are the solver's shortest routes and match `docs/bot_test_report.json`.)

---

## Production notes

- **Voice:** calm, unhurried; one take per beat, then cut. Keep total narration under ≈ 640 words (this script's narration is ~610 words) so it fits 4:55 at a natural pace.
- **Captions:** burn in a lower-third for the hook and the results beat; full captions optional.
- **Music:** only original or licensed audio; if used, keep it under the narration (−18 dB). The game's own sounds are synthesized live.
- **Honesty:** quote only the numbers in the script table; if a retake changes a route, refresh the numbers from `docs/bot_test_report.json` before uploading.
- **Upload:** title "Emberloom — five nights, one ember (Ultimate AI Game Hackathon 2027)", description with play link + repo link + AI Use Ledger pointer, visibility check in a logged-out window.

---

© 2026–2027 Neoeurekalab. All Rights Reserved. · neoeurekalab@gmail.com
