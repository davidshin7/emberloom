#!/usr/bin/env python3
"""Emberloom — package verifier.

Reads only files inside this package and exits 0 when every check passes.

Checks
  1. required files exist; tool scripts compile
  2. data files parse; five stages with valid structure; personas and events sane
  3. every night is solvable inside the ember budget (tools/ember_solver.py)
  4. game/index.html embeds exactly the JSON of data/*.json (sync_embed.py output)
  5. the game file carries the EmberAI provider interface and the copyright/contact
  6. cover image is a 1280x720 RGB PNG; cover script and game/data/docs carry no Hangul
  7. bot report: PASS, 5/5 nights solved, ending reached, screenshots exist
  8. copyright line and official contact in README, docs and demo script
  9. placeholder-term, personal-data pattern, credential and e-mail allow-list scan: zero hits
 10. docs/BUILD_SUMMARY.md inventory digests match the files on disk

An optional private blocklist (one term per line) can be supplied from outside
the package through PRIVATE_BLOCKLIST_PATH or a git-ignored
``private_blocklist.txt`` in the package root; it is never committed.

Optional: `--manifest` prints a JSON manifest (path, bytes, sha256).
"""
from __future__ import annotations

import hashlib
import json
import os
import py_compile
import re
import sys
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent
DATA = PKG / "data"
DOCS = PKG / "docs"
TOOLS = PKG / "tools"
GAME = PKG / "game" / "index.html"
COVER = DOCS / "emberloom_cover_1280x720.png"
BOT_REPORT = DOCS / "bot_test_report.json"
SUMMARY = DOCS / "BUILD_SUMMARY.md"

COPYRIGHT = "© 2026–2027 Neoeurekalab. All Rights Reserved."
CONTACT = "neoeurekalab@gmail.com"

sys.path.insert(0, str(TOOLS))
from ember_solver import analyze_stage, validate_stage  # noqa: E402

REQUIRED = [
    "README.md",
    "LICENSE",
    ".gitignore",
    "game/index.html",
    "data/game_world_config.json",
    "data/npc_personas.json",
    "docs/emberloom_cover_1280x720.png",
    "docs/SUBMISSION_BRIEF.md",
    "docs/SUBMISSION_CHECKLIST.md",
    "docs/AI_USE_LEDGER.md",
    "docs/BUILD_SUMMARY.md",
    "docs/bot_test_report.json",
    "demo/DEMO_SCRIPT_5M.md",
    "tools/ember_solver.py",
    "tools/sync_embed.py",
    "tools/make_cover.py",
    "tools/run_bot_test.py",
    "tools/verify_package.py",
    "tools/build_summary.py",
]

EXPECTED_BRAZIERS = {"night-1": 1, "night-2": 2, "night-3": 3, "night-4": 3, "night-5": 4}
EXPECTED_DEW = {"night-1": 1, "night-2": 1, "night-3": 2, "night-4": 3, "night-5": 3}
EXPECTED_MIN_STEPS = {"night-1": 10, "night-2": 12, "night-3": 14, "night-4": 16, "night-5": 25}
EFFECT_TYPES = {"tailwind", "guide", "warmth", "fog"}
REQUIRED_NPCS = {"lumi", "moss_keeper", "reed_listener", "bell_ranger", "glass_gardener"}

# Public scan rules.  Generic patterns only; no private terms live in this repository.
FORBIDDEN = [
    "slot",
    "tbd",
    "coming soon",
    "crc32",
    "testzip",
    "%%",
    "~~",
]
HANGUL = re.compile(r"[가-힣]")
PHONE_PATTERN = re.compile(r"0\d{1,2}-\d{3,4}-\d{4}")
EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
# Credential shapes are assembled from pieces so this scanner never flags itself.
SECRET_PATTERNS = [
    re.compile("sk" + r"-[A-Za-z0-9_\-]{20,}"),
    re.compile("AI" + r"za[0-9A-Za-z_\-]{35}"),
    re.compile("gh" + r"[po]_[A-Za-z0-9]{20,}"),
    re.compile("git" + r"hub_pat_[A-Za-z0-9_]{20,}"),
    re.compile("xo" + r"x[baprs]-[A-Za-z0-9\-]{10,}"),
    re.compile("AK" + r"IA[0-9A-Z]{16}"),
    re.compile("-----BE" + r"GIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"(?i)bearer\s+" + r"[A-Za-z0-9\-._~+/]{20,}"),
]
LOCAL_PATH_PATTERNS = [
    re.compile("/" + r"Users/[^/\s]+/"),
    re.compile("/" + r"home/[^/\s]+/"),
    re.compile(r"[A-Z]:\\\\" + r"Users\\\\[^\\\s]+"),
]


def load_private_blocklist() -> list[str]:
    """Optional, out-of-tree list of private terms (one per line)."""
    candidates: list[Path] = []
    env_path = os.environ.get("PRIVATE_BLOCKLIST_PATH", "").strip()
    if env_path:
        candidates.append(Path(env_path))
    candidates.append(PKG / "private_blocklist.txt")
    for path in candidates:
        if path.is_file():
            terms = []
            for line in path.read_text(encoding="utf-8").splitlines():
                term = line.strip()
                if term and not term.startswith("#"):
                    terms.append(term)
            return terms
    return []

failures: list[str] = []


def ok(cond: bool, label: str, detail: str = "") -> None:
    if cond:
        print(f"PASS  {label}")
    else:
        print(f"FAIL  {label}  {detail}")
        failures.append(label)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest() -> list[dict]:
    rows = []
    for p in sorted(PKG.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts:
            rows.append({"path": p.relative_to(PKG).as_posix(), "bytes": p.stat().st_size, "sha256": sha256(p)})
    return rows


def extract_embedded(html: str) -> str | None:
    m = re.search(r"<!-- EMBEDDED_DATA_BEGIN -->\s*<script id=\"world-data\" type=\"application/json\">(.*?)</script>\s*<!-- EMBEDDED_DATA_END -->",
                  html, re.S)
    return m.group(1) if m else None


def main() -> int:
    # 1. required files + compile
    missing = [r for r in REQUIRED if not (PKG / r).is_file()]
    ok(not missing, "required files exist", f"missing={missing}")
    py_errs = []
    for py in sorted(TOOLS.glob("*.py")):
        try:
            py_compile.compile(str(py), doraise=True, cfile=f"/tmp/_ember_verify_{py.stem}.pyc")
        except py_compile.PyCompileError as exc:
            py_errs.append(f"{py.name}: {exc}")
    ok(not py_errs, "tool scripts compile (py_compile)", f"{py_errs}")

    # 2. data files
    world = json.loads((DATA / "game_world_config.json").read_text(encoding="utf-8"))
    personas = json.loads((DATA / "npc_personas.json").read_text(encoding="utf-8"))
    rules = world["rules"]
    stages = world["stages"]
    ok(len(stages) == 5 and [s["id"] for s in stages] == [f"night-{i}" for i in range(1, 6)],
       "five stages night-1..night-5 in order", f"{[s['id'] for s in stages]}")
    ok([s["index"] for s in stages] == [1, 2, 3, 4, 5], "stage indexes 1..5")

    persona_ids = set(personas["personas"].keys())
    ok(REQUIRED_NPCS <= persona_ids, "persona bank has Lumi and four NPCs", f"{sorted(persona_ids)}")
    for pid in persona_ids:
        p = personas["personas"][pid]
        ok(bool(p.get("name") and p.get("color") and p.get("lines")), f"persona {pid} has name/color/lines")
    lumi_triggers = set(personas["personas"]["lumi"]["lines"].keys())
    ok({"stage_start", "brazier_lit", "gate_locked", "warmth_low", "idle_hint", "night_clear", "dimmed", "ending"} <= lumi_triggers,
       "Lumi covers every engine trigger", f"{sorted(lumi_triggers)}")

    bad = []
    for st in stages:
        probs = validate_stage(st, rules)
        bad += [f"{st['id']}: {p}" for p in probs]
        for npc in st.get("npcs", []):
            if npc["id"] not in persona_ids:
                bad.append(f"{st['id']}: npc {npc['id']} not in persona bank")
        for sh in st.get("shifts", []):
            if "text" not in sh:
                bad.append(f"{st['id']}: shift after {sh.get('after')} has no text")
    ok(not bad, "stage structure valid (bounds, shifts, NPC tiles)", f"{bad}")

    events = world.get("events", [])
    ok(len(events) >= 3, "event table has at least 3 events", f"{len(events)}")
    ev_bad = []
    for ev in events:
        if (ev.get("effect") or {}).get("type") not in EFFECT_TYPES:
            ev_bad.append(f"{ev.get('id')}: effect type")
        if not (0 < float(ev.get("chance", 1)) <= 1):
            ev_bad.append(f"{ev.get('id')}: chance out of range")
        if not ev.get("text") or not ev.get("name"):
            ev_bad.append(f"{ev.get('id')}: missing text")
    ok(not ev_bad, "event definitions use known effects and valid chance", f"{ev_bad}")
    ok(bool(world.get("ending")) and bool(world.get("credits")), "ending and credits present")
    ok(COPYRIGHT in json.dumps(world, ensure_ascii=False) and CONTACT in json.dumps(world, ensure_ascii=False),
       "world config carries copyright and contact")
    ok(not HANGUL.search(json.dumps(world, ensure_ascii=False)) and not HANGUL.search(json.dumps(personas, ensure_ascii=False)),
       "world config and persona bank are Hangul-free")

    # 3. solvability
    for st in stages:
        res = analyze_stage(st, rules)
        ok(res["solvable"], f"{st['id']} solvable", f"explored={res['explored']}")
        ok(res["braziers"] == EXPECTED_BRAZIERS[st["id"]], f"{st['id']} brazier count {EXPECTED_BRAZIERS[st['id']]}",
           f"got {res['braziers']}")
        ok(res["dew"] == EXPECTED_DEW[st["id"]], f"{st['id']} dewdrop count {EXPECTED_DEW[st['id']]}", f"got {res['dew']}")
        ok(res["min_steps"] == EXPECTED_MIN_STEPS[st["id"]], f"{st['id']} solver min steps {EXPECTED_MIN_STEPS[st['id']]}",
           f"got {res['min_steps']}")
        ok(res["solvable"] and res["shortest_end_warmth"] > 0, f"{st['id']} ends with warmth above zero",
           f"{res.get('shortest_end_warmth')}")

    # 4. embedded data equals data files
    html = GAME.read_text(encoding="utf-8")
    emb = extract_embedded(html)
    ok(emb is not None, "game/index.html has the embedded data block")
    if emb is not None:
        try:
            emb_obj = json.loads(emb)
            ok(emb_obj == {"world": world, "personas": personas},
               "embedded data equals data/*.json (run tools/sync_embed.py if this fails)")
        except Exception as exc:
            ok(False, "embedded data parses as JSON", str(exc))
    ok("<!-- EMBEDDED_DATA_BEGIN -->" in html and "<!-- EMBEDDED_DATA_END -->" in html, "embed markers present")

    # 5. AI interface and credits in the game file
    for needle in ["window.EmberAI", "registerProvider", "setProvider", "rule-mock", "dialogue", "event", "window.Emberloom",
                   COPYRIGHT, CONTACT]:
        ok(needle in html, f"game/index.html contains '{needle[:48]}'")
    ok(not re.search(r"fetch\(|XMLHttpRequest|WebSocket|https?://", html), "game/index.html makes no network calls or URL references")
    ok(not HANGUL.search(html), "game/index.html is Hangul-free")
    ok(f'AI: ' in html and "localStorage" in html, "game/index.html shows AI badge and uses localStorage")

    # 6. cover image + cover script
    try:
        from PIL import Image
        im = Image.open(COVER)
        ok(im.size == (1280, 720) and im.format == "PNG" and im.mode == "RGB",
           "cover is a 1280x720 RGB PNG", f"{im.size} {im.format} {im.mode}")
        px = list(im.resize((64, 36)).convert("L").tobytes())
        ok(max(px) - min(px) > 80, "cover has visible contrast (not blank)", f"range={max(px) - min(px)}")
    except Exception as exc:
        ok(False, "cover image opens with Pillow", str(exc))
    cover_script = (TOOLS / "make_cover.py").read_text(encoding="utf-8")
    ok(not HANGUL.search(cover_script), "cover script contains no Hangul")
    ok(COPYRIGHT in cover_script or "Neoeurekalab. All Rights Reserved." in cover_script, "cover script prints the copyright line")

    # 7. bot report
    if BOT_REPORT.is_file():
        rep = json.loads(BOT_REPORT.read_text(encoding="utf-8"))
        ok(rep.get("result") == "PASS", "bot report result PASS", f"{rep.get('result')}")
        ok(len(rep.get("nights", [])) == 5 and all(n.get("solved") for n in rep["nights"]), "bot solved all five nights")
        ok(all(n.get("steps") == n.get("solver_min_steps") for n in rep["nights"]), "bot steps equal solver minima")
        ok(all(n.get("warmth_at_least_solver") for n in rep["nights"]), "bot ending warmth >= solver expectation")
        ok(bool(rep.get("ending", {}).get("reached")), "bot reached the ending screen")
        ok(not rep.get("console_errors"), "bot recorded no console errors", f"{rep.get('console_errors')}")
        shots = rep.get("screenshots", [])
        ok(len(shots) >= 5 and all((PKG / s).is_file() and s.startswith("docs/screenshots/") for s in shots),
           "bot screenshots exist", f"{shots}")
        for key in ("settings_toggles", "locked_gate", "dim_and_retry", "ai_provider_interface"):
            ok(bool(rep.get("rule_checks", {}).get(key, {}).get("pass")), f"bot rule check {key} passed")
        ok(rep.get("total_key_presses_full_run", 0) > 50, "bot reports key presses for the full run",
           f"{rep.get('total_key_presses_full_run')}")
    else:
        ok(False, "bot report exists")

    # 8. copyright and contact in the docs
    for rel in ["README.md", "docs/SUBMISSION_BRIEF.md", "docs/SUBMISSION_CHECKLIST.md", "docs/AI_USE_LEDGER.md",
                "demo/DEMO_SCRIPT_5M.md", "docs/BUILD_SUMMARY.md"]:
        t = (PKG / rel).read_text(encoding="utf-8")
        ok(COPYRIGHT in t and CONTACT in t, f"{rel} has copyright and contact")
    readme = (PKG / "README.md").read_text(encoding="utf-8")
    ok("neoeurekalab@gmail.com" in readme and "game/index.html" in readme, "README explains how to run the game")
    ok(not HANGUL.search(readme), "README is Hangul-free")
    demo = (PKG / "demo/DEMO_SCRIPT_5M.md").read_text(encoding="utf-8")
    ok(not HANGUL.search(demo), "demo script is Hangul-free")
    for rel in ["docs/SUBMISSION_BRIEF.md", "docs/SUBMISSION_CHECKLIST.md", "docs/AI_USE_LEDGER.md"]:
        ok(not HANGUL.search((PKG / rel).read_text(encoding="utf-8")), f"{rel} is Hangul-free")

    # 9. placeholder terms, personal-data patterns, credentials and foreign e-mails
    hits = []
    private_terms = load_private_blocklist()
    self_path = Path(__file__).resolve()
    for p in sorted(PKG.rglob("*")):
        if not p.is_file() or "__pycache__" in p.parts or p.suffix.lower() == ".png":
            continue
        if p.resolve() == self_path:
            continue
        try:
            txt = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        low = txt.lower()
        rel = p.relative_to(PKG).as_posix()
        for term in FORBIDDEN + private_terms:
            if term.lower() in low:
                hits.append((rel, "placeholder" if term in FORBIDDEN else "private blocklist"))
        stripped = re.sub(r"[0-9a-f]{32,}", "", low)
        if PHONE_PATTERN.search(stripped):
            hits.append((rel, "phone-like pattern"))
        for email in EMAIL_PATTERN.findall(stripped):
            if email != CONTACT:
                hits.append((rel, "unexpected email"))
        for pattern in SECRET_PATTERNS:
            if pattern.search(txt):
                hits.append((rel, "credential pattern"))
        for pattern in LOCAL_PATH_PATTERNS:
            if pattern.search(txt):
                hits.append((rel, "local absolute path"))
    ok(not hits, f"placeholder terms / personal-data patterns / credentials / foreign emails: 0 hits (private blocklist terms loaded: {len(private_terms)})", f"hits={hits}")

    # 10. BUILD_SUMMARY inventory digests
    if SUMMARY.is_file():
        text = SUMMARY.read_text(encoding="utf-8")
        rows = re.findall(r"^\|\s*`([^`]+)`\s*\|\s*([0-9,]+)\s*\|\s*`([0-9a-f]{64})`\s*\|\s*$", text, re.M)
        listed = {r[0]: (int(r[1].replace(",", "")), r[2]) for r in rows}
        actual = {m["path"]: (m["bytes"], m["sha256"]) for m in manifest() if m["path"] != "docs/BUILD_SUMMARY.md"}
        ok(bool(listed), "BUILD_SUMMARY inventory table parsed", f"rows={len(rows)}")
        ok(set(listed) == set(actual), "BUILD_SUMMARY lists every package file except itself",
           f"missing={sorted(set(actual) - set(listed))[:5]} extra={sorted(set(listed) - set(actual))[:5]}")
        mism = [p for p in listed if p in actual and listed[p] != actual[p]]
        ok(not mism, "BUILD_SUMMARY bytes and SHA-256 match the files on disk", f"mismatch={mism[:5]}")
        ok(str(len(actual)) in text, "BUILD_SUMMARY states the file count", f"count={len(actual)}")
        ok(str(sum(v[0] for v in actual.values())) in text or f"{sum(v[0] for v in actual.values()):,}" in text,
           "BUILD_SUMMARY states the total size")
        ok("RESULT: PASS" in text, "BUILD_SUMMARY records the PASS result")
    else:
        ok(False, "BUILD_SUMMARY exists")

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} check(s))")
        for f in failures:
            print("  -", f)
        return 1
    print("RESULT: PASS — all checks passed")
    return 0


if __name__ == "__main__":
    code = main()
    if "--manifest" in sys.argv:
        print("---MANIFEST---")
        print(json.dumps(manifest(), ensure_ascii=False, indent=2))
    sys.exit(code)
