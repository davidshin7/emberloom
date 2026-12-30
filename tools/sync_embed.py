#!/usr/bin/env python3
"""Copy the two JSON data files into the single-file game.

The prototype `game/index.html` must run when opened straight from disk
(file://), where browsers block fetch() of local JSON. So the world config
and the persona bank are embedded as one JSON block inside a
<script type="application/json"> tag. This script is the only writer of that
block: edit `data/*.json`, then run

    python3 tools/sync_embed.py

`tools/verify_package.py` re-reads the embedded block and fails if it ever
drifts from the two data files.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent
WORLD_PATH = PKG / "data" / "game_world_config.json"
PERSONAS_PATH = PKG / "data" / "npc_personas.json"
GAME_PATH = PKG / "game" / "index.html"

BEGIN = "<!-- EMBEDDED_DATA_BEGIN -->"
END = "<!-- EMBEDDED_DATA_END -->"
PATTERN = re.compile(re.escape(BEGIN) + r".*?" + re.escape(END), re.S)
SCRIPT_OPEN = '<script id="world-data" type="application/json">'
SCRIPT_CLOSE = "</script>"


def embedded_payload() -> str:
    world = json.loads(WORLD_PATH.read_text(encoding="utf-8"))
    personas = json.loads(PERSONAS_PATH.read_text(encoding="utf-8"))
    payload = json.dumps({"world": world, "personas": personas},
                         ensure_ascii=False, separators=(",", ":"))
    if "</script" in payload.lower():
        raise SystemExit("JSON payload contains a closing script tag; refusing to embed")
    return payload


def main() -> int:
    html = GAME_PATH.read_text(encoding="utf-8")
    if not PATTERN.search(html):
        print("embed markers not found in game/index.html", file=sys.stderr)
        return 1
    payload = embedded_payload()
    block = BEGIN + "\n" + SCRIPT_OPEN + payload + SCRIPT_CLOSE + "\n" + END
    new_html = PATTERN.sub(lambda _m: block, html, count=1)
    changed = new_html != html
    if changed:
        GAME_PATH.write_text(new_html, encoding="utf-8")
    print(f"embedded data: {len(payload)} chars · {'updated' if changed else 'already in sync'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
