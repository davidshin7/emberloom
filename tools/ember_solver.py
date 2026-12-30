#!/usr/bin/env python3
"""Emberloom — offline stage solver.

Shared by `tools/verify_package.py` (proof that every night is finishable
within the ember budget) and `tools/run_bot_test.py` (the Playwright keyboard
bot replays the computed action list key by key).

The model mirrors the rules in `game/index.html`:
  * walking on a tile costs `decayPerStep` warmth;
  * lighting a brazier (standing on it or next to it) costs no step and adds
    `brazierGain` warmth, capped at `maxWarmth`;
  * stepping on a dewdrop adds `dewGain` warmth once, capped at `maxWarmth`;
  * the exit gate 'E' can only be entered once every brazier is lit;
  * lighting the k-th brazier applies every shift whose "after" equals k.

Ambient events in the game (tailwind, moonbeam) only help the player, so a
route that survives here survives the game; the solver is a conservative
lower bound on warmth.
"""
from __future__ import annotations

from collections import deque
from typing import Any

DIRS = [(-1, 0, "ArrowUp"), (1, 0, "ArrowDown"), (0, -1, "ArrowLeft"), (0, 1, "ArrowRight")]
WALKABLE = {".", "S", "B", "D"}


class StageError(ValueError):
    pass


def parse_stage(stage: dict[str, Any]) -> dict[str, Any]:
    rows = stage["rows"]
    h = len(rows)
    w = len(rows[0])
    for r, row in enumerate(rows):
        if len(row) != w:
            raise StageError(f"{stage['id']}: row {r} has width {len(row)}, expected {w}")
    base = [list(row) for row in rows]
    braziers: list[tuple[int, int]] = []
    dew: list[tuple[int, int]] = []
    start = None
    exits: list[tuple[int, int]] = []
    for r in range(h):
        for c in range(w):
            ch = base[r][c]
            if ch == "B":
                braziers.append((r, c))
            elif ch == "D":
                dew.append((r, c))
            elif ch == "S":
                start = (r, c)
            elif ch == "E":
                exits.append((r, c))
    if start is None:
        raise StageError(f"{stage['id']}: no start tile S")
    if not braziers:
        raise StageError(f"{stage['id']}: no brazier B")
    if len(exits) != 1:
        raise StageError(f"{stage['id']}: expected exactly one exit gate E, found {len(exits)}")
    return {
        "w": w, "h": h, "base": base, "braziers": braziers, "dew": dew,
        "start": start, "exit": exits[0],
    }


def grid_for_litmask(parsed: dict[str, Any], stage: dict[str, Any], litmask: int) -> list[list[str]]:
    grid = [row[:] for row in parsed["base"]]
    lit = bin(litmask).count("1")
    for shift in stage.get("shifts", []):
        if shift["after"] <= lit:
            for r, c, ch in shift["changes"]:
                grid[r][c] = ch
    return grid


def validate_stage(stage: dict[str, Any], rules: dict[str, Any]) -> list[str]:
    """Static checks on one stage definition; returns a list of problems."""
    problems: list[str] = []
    try:
        parsed = parse_stage(stage)
    except StageError as exc:
        return [str(exc)]
    h, w = parsed["h"], parsed["w"]
    n_braziers = len(parsed["braziers"])
    seen_after = set()
    for i, shift in enumerate(stage.get("shifts", [])):
        if not isinstance(shift.get("after"), int) or not (1 <= shift["after"] <= n_braziers):
            problems.append(f"shift {i}: 'after' must be 1..{n_braziers}")
        seen_after.add(shift.get("after"))
        for change in shift.get("changes", []):
            if len(change) != 3:
                problems.append(f"shift {i}: change must be [r, c, char]")
                continue
            r, c, ch = change
            if not (0 <= r < h and 0 <= c < w):
                problems.append(f"shift {i}: cell ({r},{c}) out of bounds")
                continue
            base_ch = parsed["base"][r][c]
            if base_ch in {"S", "B", "D", "E"}:
                problems.append(f"shift {i}: cell ({r},{c}) is a special tile '{base_ch}' and cannot be shifted")
            if ch not in {".", "#", "w"}:
                problems.append(f"shift {i}: target char '{ch}' must be one of . # w")
    for npc in stage.get("npcs", []):
        r, c = npc["r"], npc["c"]
        if not (0 <= r < h and 0 <= c < w) or parsed["base"][r][c] not in {".", "D"}:
            problems.append(f"npc {npc.get('id')} must stand on a '.' tile")
    if stage.get("decayPerStep", rules["defaultDecayPerStep"]) <= 0:
        problems.append("decayPerStep must be positive")
    return problems


def analyze_stage(stage: dict[str, Any], rules: dict[str, Any]) -> dict[str, Any]:
    """Breadth-first search over (r, c, litmask, dewmask) keeping the highest warmth.

    Returns a dict with solvability, the shortest finish route, the best ending
    warmth found, and the keypress list for the bot.
    """
    parsed = parse_stage(stage)
    h, w = parsed["h"], parsed["w"]
    braziers = parsed["braziers"]
    dew = parsed["dew"]
    n_b = len(braziers)
    n_d = len(dew)
    full = (1 << n_b) - 1
    max_w = int(rules["maxWarmth"])
    decay = int(stage.get("decayPerStep", rules["defaultDecayPerStep"]))
    gain_b = int(stage.get("brazierGain", rules["defaultBrazierGain"]))
    gain_d = int(stage.get("dewGain", rules["defaultDewGain"]))
    start_w = int(stage.get("startWarmth", rules["maxWarmth"]))
    exit_pos = parsed["exit"]
    dew_index = {pos: i for i, pos in enumerate(dew)}

    grids: dict[int, list[list[str]]] = {}

    def grid_for(mask: int) -> list[list[str]]:
        if mask not in grids:
            grids[mask] = grid_for_litmask(parsed, stage, mask)
        return grids[mask]

    def passable(mask: int, r: int, c: int) -> bool:
        if not (0 <= r < h and 0 <= c < w):
            return False
        ch = grid_for(mask)[r][c]
        if ch == "E":
            return mask == full
        return ch in WALKABLE

    start = parsed["start"]
    s0 = (start[0], start[1], 0, 0)
    best_warmth = {s0: start_w}
    nodes: list[dict[str, Any]] = [{
        "state": s0, "warmth": start_w, "steps": 0, "parent": -1, "action": None,
    }]
    q: deque[int] = deque([0])
    goal_count = 0
    explored = 0

    while q:
        idx = q.popleft()
        node = nodes[idx]
        r, c, lm, dm = node["state"]
        warmth = node["warmth"]
        steps = node["steps"]
        explored += 1

        # --- actions: light an adjacent or current brazier -----------------
        for bi, (br, bc) in enumerate(braziers):
            if lm & (1 << bi):
                continue
            if abs(br - r) + abs(bc - c) <= 1:
                nlm = lm | (1 << bi)
                nw = min(max_w, warmth + gain_b)
                ns = (r, c, nlm, dm)
                if nw > best_warmth.get(ns, -1):
                    best_warmth[ns] = nw
                    nodes.append({
                        "state": ns, "warmth": nw, "steps": steps, "parent": idx,
                        "action": ("act", bi),
                    })
                    q.append(len(nodes) - 1)

        # --- moves ----------------------------------------------------------
        for dr, dc, key in DIRS:
            nr, nc = r + dr, c + dc
            if not passable(lm, nr, nc):
                continue
            nw = warmth - decay
            if nw <= 0:
                continue
            ndm = dm
            di = dew_index.get((nr, nc))
            if di is not None and not (dm & (1 << di)):
                ndm = dm | (1 << di)
                nw = min(max_w, nw + gain_d)
            if grid_for(lm)[nr][nc] == "E":
                # Gate entry only allowed with every brazier lit (passable()).
                goal_count += 1
                nodes.append({
                    "state": (nr, nc, lm, ndm), "warmth": nw, "steps": steps + 1,
                    "parent": idx, "action": ("move", key), "goal": True,
                })
                continue
            ns = (nr, nc, lm, ndm)
            if nw > best_warmth.get(ns, -1):
                best_warmth[ns] = nw
                nodes.append({
                    "state": ns, "warmth": nw, "steps": steps + 1, "parent": idx,
                    "action": ("move", key),
                })
                q.append(len(nodes) - 1)

    if goal_count == 0:
        return {
            "id": stage["id"], "solvable": False, "braziers": n_b, "dew": n_d,
            "min_steps": None, "best_end_warmth": None, "explored": explored,
            "keys": [], "route_text": [],
        }

    def trace(idx: int) -> list[tuple[str, Any]]:
        out = []
        while idx > 0 and nodes[idx]["parent"] != -1:
            out.append(nodes[idx]["action"])
            idx = nodes[idx]["parent"]
        return list(reversed(out))

    # shortest finish route (first goal node recorded)
    # find the goal node with the smallest step count
    goal_indices = [i for i, n in enumerate(nodes) if n.get("goal")]
    shortest = min(goal_indices, key=lambda i: (nodes[i]["steps"], -nodes[i]["warmth"]))
    best = max(goal_indices, key=lambda i: (nodes[i]["warmth"], -nodes[i]["steps"]))
    shortest_actions = trace(shortest)
    best_actions = trace(best)

    def route_text(actions: list[tuple[str, Any]], end_warmth: int) -> list[str]:
        lines = []
        step_no = 0
        warmth = start_w
        for i, (kind, val) in enumerate(actions):
            if kind == "act":
                warmth = min(max_w, warmth + gain_b)
                lines.append(f"light brazier #{val + 1} (warmth {warmth})")
            else:
                step_no += 1
                warmth = warmth - decay
                # dew pickup is not replayed here; note it from the state chain
                lines.append(f"{val} (step {step_no}, warmth >= {warmth})")
        return lines

    return {
        "id": stage["id"],
        "solvable": True,
        "braziers": n_b,
        "dew": n_d,
        "min_steps": nodes[shortest]["steps"],
        "shortest_end_warmth": nodes[shortest]["warmth"],
        "best_end_warmth": nodes[best]["warmth"],
        "best_steps": nodes[best]["steps"],
        "explored": explored,
        "keys": [a[1] if a[0] == "move" else "Space" for a in shortest_actions],
        "actions": shortest_actions,
        "route_text": route_text(shortest_actions, nodes[shortest]["warmth"]),
        "best_actions": best_actions,
    }
