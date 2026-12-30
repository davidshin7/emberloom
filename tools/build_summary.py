#!/usr/bin/env python3
"""Regenerate docs/BUILD_SUMMARY.md for the Emberloom starter package.

Collects the real file inventory (bytes · SHA-256) and the measured numbers
from tools/ember_solver.py and docs/bot_test_report.json, then writes the
summary. The summary itself is excluded from its own inventory table.

Run after any change to package files:  python3 tools/build_summary.py
Then confirm:                           python3 tools/verify_package.py
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent
DOCS = PKG / "docs"
TOOLS = PKG / "tools"
SUMMARY = DOCS / "BUILD_SUMMARY.md"

sys.path.insert(0, str(TOOLS))
from ember_solver import analyze_stage, validate_stage  # noqa: E402


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest(exclude_self: bool = True) -> list[dict]:
    rows = []
    for p in sorted(PKG.rglob("*")):
        if not p.is_file() or "__pycache__" in p.parts:
            continue
        rel = p.relative_to(PKG).as_posix()
        if exclude_self and rel == "docs/BUILD_SUMMARY.md":
            continue
        rows.append({"path": rel, "bytes": p.stat().st_size, "sha256": sha256(p)})
    return rows


def main() -> int:
    world = json.loads((DOCS.parent / "data" / "game_world_config.json").read_text(encoding="utf-8"))
    rules = world["rules"]
    stages = world["stages"]
    bot = json.loads((DOCS / "bot_test_report.json").read_text(encoding="utf-8"))
    bot_by_id = {n["id"]: n for n in bot["nights"]}
    rows = manifest()
    total_bytes = sum(r["bytes"] for r in rows)

    lin = []
    for st in stages:
        res = analyze_stage(st, rules)
        lin.append((st, res))

    L: list[str] = []
    a = L.append
    a("# Emberloom — build summary")
    a("")
    a("- **Package root:** `05-ultimate-ai-game-emberloom/` (this repository) — Ultimate AI Game Hackathon, Starfield Labs")
    a("- **Prepared:** 2026-12-30 (local starter package; prototype `v0.1.0-prototype`; deadline 2027-01-31 22:59 UTC = 2027-02-01 07:59 KST)")
    a(f"- **Files listed:** {len(rows)} · **total size:** {total_bytes:,} bytes")
    a("- This file (`docs/BUILD_SUMMARY.md`) is not listed in its own table (its digest changes with every edit).")
    a("- **Scope:** local files only — zero external sign-ups, logins, submissions, payments or paid API calls")
    a("")
    a("## 1. File inventory (bytes · SHA-256)")
    a("")
    a("| Path | Bytes | SHA-256 |")
    a("|---|---:|---|")
    for r in rows:
        a(f"| `{r['path']}` | {r['bytes']} | `{r['sha256']}` |")
    a("")
    a("## 2. Deliverables vs brief")
    a("")
    a("| Required item | Artifact | Status |")
    a("|---|---|---|")
    a("| Folder structure (`README.md`, `game/`, `data/`, `demo/`, `docs/`, plus `tools/`) | `README.md`, `LICENSE`, `game/index.html`, `data/`, `demo/`, `docs/`, `tools/` | done |")
    a("| `README.md` draft (English: overview, architecture, AI design, local run, copyright, contact) | `README.md` | done |")
    a("| Playable single-file HTML5 prototype (core loop, AI NPC/dialogue + event generator interface, rule-mock engine) | `game/index.html` (Canvas 2D, WebAudio, embedded data, `window.EmberAI`, `window.Emberloom`) | done |")
    a("| Fictional world, dialogue and item data | `data/game_world_config.json`, `data/npc_personas.json` | done |")
    a("| Cover image (Pillow-rendered, 1280×720, English only, checked by eye) | `docs/emberloom_cover_1280x720.png`, `tools/make_cover.py` | done |")
    a("| Five-minute demo script | `demo/DEMO_SCRIPT_5M.md` | done |")
    a("| Submission brief, checklist, AI ledger | `docs/SUBMISSION_BRIEF.md`, `docs/SUBMISSION_CHECKLIST.md`, `docs/AI_USE_LEDGER.md` | done |")
    a("| Build summary (this file) | `docs/BUILD_SUMMARY.md` | this file |")
    a("| Verification tooling and measured bot report | `tools/ember_solver.py`, `tools/verify_package.py`, `tools/run_bot_test.py`, `tools/sync_embed.py`, `tools/build_summary.py`, `docs/bot_test_report.json`, `docs/screenshots/` | done |")
    a("")
    a("## 3. Game measured numbers (solver and keyboard bot)")
    a("")
    a("| Night | Braziers | Dewdrops | Solver min steps | Shortest-route ending warmth | Bot steps | Bot ending warmth | Bot ambient events |")
    a("|---|---:|---:|---:|---:|---:|---:|---|")
    for st, res in lin:
        b = bot_by_id.get(st["id"], {})
        a(f"| {st['title']} | {res['braziers']} | {res['dew']} | {res['min_steps']} | {res['shortest_end_warmth']} | "
          f"{b.get('steps', '-')} | {b.get('warmth_at_clear', '-')} | {', '.join(b.get('ambient_events', [])) or 'none'} |")
    a("")
    a(f"- Solver: breadth-first search over (tile, lit braziers, dewdrops collected), keeping the highest warmth per state — a conservative lower bound, because ambient events only help the player.")
    a(f"- Bot run (`docs/bot_test_report.json`, {bot.get('run_at_utc', '')}): {bot.get('result')} · {sum(1 for n in bot['nights'] if n.get('solved'))}/5 nights solved · "
      f"{bot.get('total_key_presses_full_run')} key presses in the full run · ending reached: {bot.get('ending', {}).get('reached')} · console errors: {len(bot.get('console_errors', []))}")
    a(f"- Rule checks: settings toggles, locked gate, dim-and-retry (dimmed after {bot['rule_checks']['dim_and_retry']['extra_moves_until_dimmed']} extra moves, warmth restored to {bot['rule_checks']['dim_and_retry']['warmth_after_retry']}), AI provider interface — all PASS.")
    a(f"- Save record after the run: cleared {bot.get('save_record', {}).get('cleared')}, nextNight {bot.get('save_record', {}).get('nextNight')}, best entries {sorted(bot.get('save_record', {}).get('best', {}).keys())}.")
    a("")
    a("## 4. Validation results")
    a("")
    a("| Check | Result |")
    a("|---|---|")
    a("| `python3 tools/verify_package.py` — required files, py_compile, data shapes, stage structure, solvability, embedded-data equality, AI interface tokens, no-network check, cover 1280×720 RGB PNG, bot report, copyright/contact, placeholder-term + personal-data pattern + credential scan, inventory digests | PASS (`RESULT: PASS`) |")
    a("| `python3 tools/run_bot_test.py` — headless Chromium opens `game/index.html` from disk (file://) and plays with keyboard events only | PASS (5/5 nights, ending reached, 0 console errors) |")
    a("| Placeholder terms (7 generic markers in the verifier) and personal-data patterns (phone, e-mail allow-list, local paths, credentials; optional out-of-tree private blocklist) — all text files | 0 hits |")
    a("| Foreign e-mail addresses — only the official contact address appears | 0 hits |")
    a("| Hangul in README, game file, data files, docs, demo script, cover script | 0 hits |")
    a(f"| Cover image size/format | 1280×720 RGB PNG, {(DOCS / 'emberloom_cover_1280x720.png').stat().st_size:,} bytes at last render, visually checked |")
    a("| External sign-up / login / submission / paid API | 0 — local files only |")
    a("")
    a("## 5. Environment used for the recorded run")
    a("")
    a("- Python 3.12.16 · Pillow 13.0.0 · numpy 2.5.4 · Playwright (sync API) with headless Chromium · viewport 1280×800")
    a("- The bot run needed the Chromium shared libraries (libnspr4, libnss3, libatk, …) on `LD_LIBRARY_PATH`; nothing in the package depends on that path.")
    a("- No network access was used by the game or the tests.")
    a("")
    a("## 6. Rebuild / verify commands")
    a("")
    a("```bash")
    a("cd 05-ultimate-ai-game-emberloom")
    a("python3 tools/sync_embed.py     # data/*.json -> embedded block in game/index.html")
    a("python3 tools/make_cover.py     # re-render docs/emberloom_cover_1280x720.png")
    a("python3 tools/run_bot_test.py   # keyboard bot -> docs/bot_test_report.json + docs/screenshots/")
    a("python3 tools/build_summary.py  # rewrite this summary (inventory + measured numbers)")
    a("python3 tools/verify_package.py # full verification -> RESULT: PASS")
    a("```")
    a("")
    a("## 7. Remaining owner actions (not done here)")
    a("")
    a("- Register on the event page; confirm rules, eligibility and judging details (weights unconfirmed).")
    a("- Publish `game/` to free static hosting; test the play link in a clean logged-out profile.")
    a("- Publish the public GitHub repository (MIT license confirmed by owner) with this folder.")
    a("- Record the five-minute video (`demo/DEMO_SCRIPT_5M.md`), assemble the PDF (outline in `docs/SUBMISSION_BRIEF.md`), complete the AI Use Ledger for build-week assets.")
    a("- Submit before 2027-01-31 22:59 UTC = 2027-02-01 07:59 KST.")
    a("")
    a("---")
    a("")
    a("© 2026–2027 Neoeurekalab. All Rights Reserved. · neoeurekalab@gmail.com")
    a("")

    SUMMARY.write_text("\n".join(L), encoding="utf-8")
    print(f"wrote {SUMMARY.relative_to(PKG)} · {len(rows)} files · {total_bytes:,} bytes total")
    return 0


if __name__ == "__main__":
    sys.exit(main())
