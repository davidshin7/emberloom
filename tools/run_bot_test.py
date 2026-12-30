#!/usr/bin/env python3
"""Emberloom — Playwright keyboard bot test.

Opens `game/index.html` from disk in headless Chromium (file:// — no server, no
network) and drives the real game with keyboard events only:

  1. settings toggles (M sound, R reduced motion)
  2. rule check — a locked gate refuses entry and Lumi explains why
  3. rule check — the ember can dim, and the night restarts cleanly
  4. full playthrough — nights 1..5 solved by replaying the route computed by
     tools/ember_solver.py key by key, until the ending screen appears
  5. the EmberAI provider interface accepts a registered provider

Screenshots go to docs/screenshots/ and the measured results to
docs/bot_test_report.json.

If Chromium cannot start because system libraries are missing, point
LD_LIBRARY_PATH at a directory that holds them (libnspr4, libnss3, libatk, ...)
before running this script.
"""
from __future__ import annotations

import datetime as dt
import json
import sys
import time
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ember_solver import analyze_stage, validate_stage  # noqa: E402

WORLD_PATH = PKG / "data" / "game_world_config.json"
GAME_PATH = PKG / "game" / "index.html"
SHOTS = PKG / "docs" / "screenshots"
REPORT = PKG / "docs" / "bot_test_report.json"

ARROWS = {"ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight"}


class Bot:
    def __init__(self, page):
        self.page = page
        self.key_presses = 0

    def snap(self):
        return self.page.evaluate("window.Emberloom.snapshot()")

    def press(self, key, wait_ms=25):
        self.page.keyboard.press(key)
        self.key_presses += 1
        self.page.wait_for_timeout(wait_ms)

    def wait_screen(self, name, timeout_ms=4000):
        t0 = time.time()
        while (time.time() - t0) * 1000 < timeout_ms:
            s = self.snap()
            if s["screen"] == name:
                return s
            self.page.wait_for_timeout(20)
        raise AssertionError(f"timed out waiting for screen '{name}', last={self.snap()['screen']}")


def main() -> int:
    try:
        from playwright.sync_api import sync_playwright
    except Exception as exc:  # pragma: no cover
        print("playwright is required:", exc)
        return 2

    world = json.loads(WORLD_PATH.read_text(encoding="utf-8"))
    rules = world["rules"]
    stages = world["stages"]
    SHOTS.mkdir(parents=True, exist_ok=True)
    report: dict = {
        "tool": "tools/run_bot_test.py",
        "browser": "Chromium headless (Playwright), viewport 1280x800",
        "url": "file:// game/index.html (opened from disk, no server, no network)",
        "run_at_utc": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "python": sys.version.split()[0],
        "nights": [],
        "rule_checks": {},
        "screenshots": [],
        "result": "FAIL",
    }

    # solver proof first (same computation the bot replays)
    plans = {}
    for st in stages:
        probs = validate_stage(st, rules)
        if probs:
            raise AssertionError(f"{st['id']} invalid: {probs}")
        plans[st["id"]] = analyze_stage(st, rules)
        if not plans[st["id"]]["solvable"]:
            raise AssertionError(f"{st['id']} is not solvable")

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        console_errors: list[str] = []
        page.on("pageerror", lambda e: console_errors.append(str(e)))
        page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)

        page.goto(GAME_PATH.as_uri())
        page.wait_for_function("() => window.Emberloom && window.Emberloom.snapshot().screen === 'title'")
        page.wait_for_timeout(200)
        bot = Bot(page)

        title_text = page.inner_text("#panel")
        assert "EMBERLOOM" in title_text and "Neoeurekalab" in title_text
        page.screenshot(path=str(SHOTS / "01_title.png"))
        report["screenshots"].append("docs/screenshots/01_title.png")

        # ---------------- 1. settings toggles ----------------
        s0 = bot.snap()
        bot.press("m")
        s1 = bot.snap()
        bot.press("m")
        s2 = bot.snap()
        bot.press("r")
        s3 = bot.snap()
        bot.press("r")
        s4 = bot.snap()
        toggles = {
            "mute_on_off": [s0["settings"]["muted"], s1["settings"]["muted"], s2["settings"]["muted"]],
            "reduced_motion_on_off": [s2["settings"]["reducedMotion"], s3["settings"]["reducedMotion"], s4["settings"]["reducedMotion"]],
        }
        assert toggles["mute_on_off"] == [False, True, False], toggles
        assert toggles["reduced_motion_on_off"] == [False, True, False], toggles
        report["rule_checks"]["settings_toggles"] = {"pass": True, **toggles}

        # ---------------- 2. locked gate ----------------
        bot.press("Enter")           # title -> intro
        assert bot.wait_screen("intro")["night"] == 1
        bot.press("Enter")           # intro -> playing
        s = bot.wait_screen("playing")
        assert s["player"] == [1, 1] and s["lit"] == 0
        for _ in range(4):
            bot.press("ArrowDown")
        for _ in range(6):
            bot.press("ArrowRight")
        s = bot.snap()
        assert s["player"] == [5, 6], f"expected (5,6) before the gate, got {s['player']}"
        bot.press("ArrowRight")     # the gate tile is locked
        s = bot.snap()
        gate_say = s["say"] or ""
        bot.press("Space")          # action key beside a locked gate
        s2 = bot.snap()
        gate_say2 = s2["say"] or ""
        assert s["player"] == [5, 6] and s["lit"] == 0, "locked gate must refuse entry"
        assert "gate" in gate_say.lower(), gate_say
        assert "gate" in gate_say2.lower(), gate_say2
        report["rule_checks"]["locked_gate"] = {
            "pass": True,
            "player_after_attempt": s["player"],
            "message_on_walk_in": gate_say,
            "message_on_action_key": gate_say2,
        }
        page.screenshot(path=str(SHOTS / "02_night1_locked_gate.png"))
        report["screenshots"].append("docs/screenshots/02_night1_locked_gate.png")

        # ---------------- 3. dim and retry ----------------
        presses = 0
        while bot.snap()["screen"] == "playing" and presses < 200:
            bot.press("ArrowLeft" if presses % 2 == 0 else "ArrowRight", wait_ms=12)
            presses += 1
        dim_snap = bot.snap()
        assert dim_snap["screen"] == "dimmed", f"ember never dimmed after {presses} moves"
        dim_text = page.inner_text("#panel")
        assert "ember dimmed" in dim_text.lower()
        bot.press("Enter")           # dimmed -> intro (same night)
        ri = bot.wait_screen("intro")
        bot.press("Enter")
        rs = bot.wait_screen("playing")
        assert rs["night"] == dim_snap["night"] and rs["warmth"] == 100 and rs["steps"] == 0 and rs["lit"] == 0
        report["rule_checks"]["dim_and_retry"] = {
            "pass": True,
            "extra_moves_until_dimmed": presses,
            "warmth_at_dim": dim_snap["warmth"],
            "night_restarted": rs["night"],
            "warmth_after_retry": rs["warmth"],
            "steps_after_retry": rs["steps"],
        }

        # ---------------- 4. full playthrough (fresh profile state) ----------------
        page.evaluate("() => localStorage.clear()")
        page.reload()
        page.wait_for_function("() => window.Emberloom && window.Emberloom.snapshot().screen === 'title'")
        bot = Bot(page)
        page.wait_for_timeout(150)

        for idx, stage in enumerate(stages):
            plan = plans[stage["id"]]
            if idx == 0:
                assert bot.snap()["screen"] == "title"
                bot.press("Enter")
            intro = bot.wait_screen("intro")
            assert intro["night"] == stage["index"], (intro["night"], stage["index"])
            bot.press("Enter")
            s = bot.wait_screen("playing")
            start_pos = list(s["player"])
            actions = plan["actions"]
            move_count = 0
            act_count = 0
            for a_i, (kind, val) in enumerate(actions):
                if kind == "move":
                    before = bot.snap()
                    bot.press(val, wait_ms=20)
                    after = bot.snap()
                    move_count += 1
                    last = (a_i == len(actions) - 1)
                    if not last:
                        assert after["steps"] == before["steps"] + 1, f"{stage['id']} step {a_i}: {before['steps']} -> {after['steps']}"
                        assert after["screen"] == "playing", after["screen"]
                else:
                    before = bot.snap()
                    bot.press("Space", wait_ms=20)
                    after = bot.snap()
                    act_count += 1
                    assert after["lit"] == before["lit"] + 1, f"{stage['id']} light failed at {a_i}"
            end_screen = "ending" if stage["index"] == len(stages) else "nightclear"
            fin = bot.wait_screen(end_screen, 5000)
            page.wait_for_timeout(120)
            if stage["id"] == "night-5":
                page.screenshot(path=str(SHOTS / "04_ending.png"))
                report["screenshots"].append("docs/screenshots/04_ending.png")
            night_row = {
                "id": stage["id"],
                "title": stage["title"],
                "solved": fin["screen"] == end_screen,
                "start_player": start_pos,
                "end_player": fin["player"],
                "moves": move_count,
                "light_actions": act_count,
                "steps": fin["steps"],
                "solver_min_steps": plan["min_steps"],
                "warmth_at_clear": fin["warmth"],
                "solver_expected_end_warmth": plan["shortest_end_warmth"],
                "warmth_at_least_solver": fin["warmth"] >= plan["shortest_end_warmth"],
                "braziers": f"{fin['lit']}/{fin['totalBraziers']}",
                "dew_taken": f"{fin['dewTaken']}/{fin['totalDew']}",
                "shifts_applied": fin["shiftsApplied"],
                "ambient_events": fin["events"],
                "clear_message": fin["say"] or fin["toast"],
                "screen_after": fin["screen"],
            }
            report["nights"].append(night_row)
            assert night_row["solved"]
            assert night_row["steps"] == night_row["solver_min_steps"], night_row
            assert night_row["warmth_at_least_solver"], night_row
            assert fin["lit"] == fin["totalBraziers"]

            if stage["id"] == "night-1":
                page.screenshot(path=str(SHOTS / "03_night1_clear.png"))
                report["screenshots"].append("docs/screenshots/03_night1_clear.png")
            if stage["id"] == "night-4":
                page.screenshot(path=str(SHOTS / "05_night4_clear.png"))
                report["screenshots"].append("docs/screenshots/05_night4_clear.png")
            if idx < len(stages) - 1:
                bot.press("Enter")  # nightclear -> intro of next night

        ending_text = page.inner_text("#panel")
        assert "Five nights. One ember." in ending_text, ending_text
        assert "neoeurekalab@gmail.com" in ending_text
        assert "© 2026–2027 Neoeurekalab. All Rights Reserved." in ending_text
        bot.press("Enter")  # ending -> title
        back = bot.wait_screen("title")
        assert back["cleared"] == 5 and back["nextNight"] == 5
        saved = page.evaluate("() => localStorage.getItem('emberloom.settings.v1') !== undefined && JSON.parse(localStorage.getItem('emberloom.save.v1') || '{}')")
        assert saved.get("cleared") == 5 and len(saved.get("best", {})) == 5, saved
        report["save_record"] = saved
        report["ending"] = {
            "reached": True,
            "title_screen_after_ending": back["screen"],
            "credits_visible": "neoeurekalab@gmail.com" in ending_text,
        }
        page.screenshot(path=str(SHOTS / "06_title_after_ending.png"))
        report["screenshots"].append("docs/screenshots/06_title_after_ending.png")

        # ---------------- 5. provider interface ----------------
        prov = page.evaluate("""() => {
            const ai = window.Emberloom.ai;
            const before = ai.list().slice();
            const ctx = {night:1, lit:0, allLit:false, warmth:100, steps:0, stepsSinceBrazier:0, dewTaken:false, firstTalk:false};
            const ruleLine = ai.dialogue('lumi','stage_start', ctx);
            ai.registerProvider('stub-test', {
                dialogue: (npcId, trigger, c) => ({npc: npcId, name: 'Stub', color: '#ffffff', trigger, text: 'STUB-PROVIDER:' + trigger}),
                hint: () => ({npc: 'lumi', name: 'Stub', color: '#ffffff', trigger: 'idle_hint', text: 'STUB-HINT'}),
                event: () => null
            });
            ai.setProvider('stub-test');
            const stubLine = ai.dialogue('lumi','stage_start', ctx);
            const stubHint = ai.hint(ctx);
            ai.setProvider('rule-mock');
            const after = ai.list().slice();
            return {before, after, ruleLine: ruleLine && ruleLine.text, stubLine: stubLine && stubLine.text, stubHint: stubHint && stubHint.text, active: ai.name()};
        }""")
        assert "stub-test" in prov["after"] and prov["ruleLine"].startswith("The garden is asleep")
        assert prov["stubLine"] == "STUB-PROVIDER:stage_start" and prov["stubHint"] == "STUB-HINT"
        assert prov["active"] == "rule-mock"
        report["rule_checks"]["ai_provider_interface"] = {"pass": True, **prov}

        report["total_key_presses_full_run"] = bot.key_presses
        report["console_errors"] = console_errors
        assert not console_errors, console_errors
        browser.close()

    report["result"] = "PASS"
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("RESULT: PASS")
    for n in report["nights"]:
        print(f"  {n['id']}: solved={n['solved']} steps={n['steps']} (solver {n['solver_min_steps']}) "
              f"warmth={n['warmth_at_clear']} (>= {n['solver_expected_end_warmth']}) events={n['ambient_events']}")
    print(f"  key presses (full 5-night run): {report['total_key_presses_full_run']}")
    print(f"  report: {REPORT.relative_to(PKG)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
