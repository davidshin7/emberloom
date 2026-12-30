#!/usr/bin/env python3
"""Render the Emberloom cover image with Pillow (offline, deterministic).

Output: docs/emberloom_cover_1280x720.png  (1280x720, RGB)
The scene is drawn at 2x and downscaled with LANCZOS for clean edges.
All text on the cover is English; no photos, no third-party art.
"""
from __future__ import annotations

import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

PKG = Path(__file__).resolve().parent.parent
OUT = PKG / "docs" / "emberloom_cover_1280x720.png"

S = 2                      # supersample factor
W, H = 1280, 720
CW, CH = W * S, H * S

SERIF_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

# palette (matches data/game_world_config.json)
NIGHT = (7, 11, 22)
NIGHT_MID = (16, 26, 54)
SOIL = (42, 47, 69)
SOIL_EDGE = (28, 33, 54)
HEDGE = (22, 48, 42)
HEDGE_TOP = (44, 90, 80)
WATER = (21, 54, 92)
EMBER = (230, 159, 0)
EMBER_CORE = (240, 228, 66)
MOON = (86, 180, 233)
TEXT = (243, 241, 231)
TEXT_DIM = (169, 176, 200)
WARM_WHITE = (246, 231, 198)


def sc(x, y):
    return (x * S, y * S)


def font(path, size):
    return ImageFont.truetype(path, int(size * S))


def draw_tracked(draw, xy, text, fnt, fill, tracking=0, anchor_center=False):
    """Draw text with letter tracking (in 1280-space units)."""
    tr = tracking * S
    widths = [draw.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + tr * (len(text) - 1)
    x, y = xy[0] * S, xy[1] * S
    if anchor_center:
        x -= total / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += w + tr
    return total


def radial_glow(size, color, power=2.0, peak=255):
    """Return an RGBA radial glow image of the given square size (numpy-backed)."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    c = (size - 1) / 2.0
    d = np.sqrt((xx - c) ** 2 + (yy - c) ** 2) / c
    a = np.clip(1.0 - d, 0.0, 1.0) ** power * peak
    arr = np.zeros((size, size, 4), dtype=np.uint8)
    arr[..., 0] = color[0]
    arr[..., 1] = color[1]
    arr[..., 2] = color[2]
    arr[..., 3] = a.astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def paste_glow(base, cx, cy, radius, color, peak=150, power=2.2):
    g = radial_glow(int(radius * 2), color, power, peak)
    g = g.resize((int(radius * 2 * S), int(radius * 2 * S)), Image.LANCZOS)
    base.alpha_composite(g, (int((cx - radius) * S), int((cy - radius) * S)))


def main() -> int:
    rng = random.Random(20270131)
    base = Image.new("RGBA", (CW, CH), NIGHT + (255,))
    d = ImageDraw.Draw(base)

    # --- sky gradient ---
    for y in range(CH):
        t = y / CH
        if t < 0.55:
            k = t / 0.55
            c = tuple(int(NIGHT[i] + (NIGHT_MID[i] - NIGHT[i]) * k) for i in range(3))
        else:
            k = (t - 0.55) / 0.45
            c = tuple(int(NIGHT_MID[i] + (10 - NIGHT_MID[i] * 0) * 0) for i in range(3))
            c = (int(16 - 6 * k), int(26 - 10 * k), int(54 - 18 * k))
        d.line([(0, y), (CW, y)], fill=c + (255,))

    # --- stars ---
    for _ in range(170):
        x = rng.uniform(0, CW)
        y = rng.uniform(0, CH * 0.62)
        r = rng.uniform(0.8, 2.2) * S
        a = rng.randint(70, 200)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(220, 230, 255, a))

    # --- moon (top right) ---
    paste_glow(base, 1128, 128, 170, MOON, peak=60, power=2.4)
    d.ellipse([(1128 - 40) * S, (128 - 40) * S, (1128 + 40) * S, (128 + 40) * S], fill=(191, 224, 245, 255))
    d.ellipse([(1110 - 36) * S, (115 - 36) * S, (1110 + 36) * S, (115 + 36) * S], fill=(14, 24, 50, 255))

    # --- distant hedge line ---
    for i in range(26):
        x = i * 52 - 20 + rng.uniform(-10, 10)
        w = rng.uniform(70, 110)
        h = rng.uniform(46, 86)
        top = 470 - h
        d.rounded_rectangle([x * S, top * S, (x + w) * S, 560 * S], radius=18 * S, fill=(18, 40, 36, 255))
    # nearer hedge blocks left and right
    for x0, x1, top in [(0, 250, 520), (1030, 1280, 520), (150, 330, 560), (950, 1130, 560)]:
        d.rounded_rectangle([x0 * S, top * S, x1 * S, 700 * S], radius=22 * S, fill=(20, 46, 40, 255))
        d.rounded_rectangle([(x0 + 10) * S, (top + 6) * S, (x1 - 10) * S, (top + 44) * S], radius=18 * S, fill=HEDGE_TOP + (255,))

    # --- garden floor ---
    floor = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    fd = ImageDraw.Draw(floor)
    fd.polygon([(300 * S, 520 * S), (980 * S, 520 * S), (1280 * S, 720 * S), (0, 720 * S)], fill=(13, 20, 40, 255))
    base.alpha_composite(floor)
    d = ImageDraw.Draw(base)

    # --- soil path (perspective tiles) ---
    rows = 7
    for r in range(rows):
        t0 = r / rows
        t1 = (r + 1) / rows
        y0 = 520 + (720 - 520) * (t0 ** 1.5)
        y1 = 520 + (720 - 520) * (t1 ** 1.5)
        half0 = 70 + 230 * (t0 ** 1.5)
        half1 = 70 + 230 * (t1 ** 1.5)
        cx = 640
        cols = 5
        for c in range(cols):
            u0 = -1 + 2 * c / cols
            u1 = -1 + 2 * (c + 1) / cols
            quad = [
                ((cx + u0 * half0) * S, y0 * S), ((cx + u1 * half0) * S, y0 * S),
                ((cx + u1 * half1) * S, y1 * S), ((cx + u0 * half1) * S, y1 * S),
            ]
            col = SOIL if (r + c) % 2 == 0 else (38, 43, 64)
            fd2 = ImageDraw.Draw(base)
            fd2.polygon(quad, fill=col + (255,), outline=SOIL_EDGE + (255,))

    # --- gate arch at the far end of the path ---
    paste_glow(base, 640, 520, 150, MOON, peak=110, power=2.2)
    d = ImageDraw.Draw(base)
    d.pieslice([(588) * S, 462 * S, (692) * S, 566 * S], 180, 360, fill=(86, 180, 233, 70), outline=MOON + (255,), width=4 * S)
    d.rectangle([588 * S, 514 * S, 692 * S, 548 * S], fill=(86, 180, 233, 40))
    d.line([(588 * S, 548 * S), (588 * S, 514 * S)], fill=MOON + (255,), width=4 * S)
    d.line([(692 * S, 548 * S), (692 * S, 514 * S)], fill=MOON + (255,), width=4 * S)
    d.line([(588 * S, 548 * S), (692 * S, 548 * S)], fill=MOON + (255,), width=4 * S)

    # --- braziers ---
    def brazier(cx, cy, scale, lit=True):
        w = 34 * scale
        h = 16 * scale
        if lit:
            paste_glow(base, cx, cy - 16 * scale, 95 * scale, EMBER, peak=120, power=2.0)
        dd = ImageDraw.Draw(base)
        dd.rounded_rectangle([(cx - w * 0.62) * S, (cy - 2 * scale) * S, (cx + w * 0.62) * S, (cy + h * 1.3) * S], radius=4 * S, fill=(57, 64, 94, 255))
        dd.rounded_rectangle([(cx - w * 0.9) * S, (cy - 8 * scale) * S, (cx + w * 0.9) * S, (cy + 2 * scale) * S], radius=4 * S, fill=(78, 87, 124, 255))
        if lit:
            fh = 26 * scale
            dd.polygon([(cx * S, (cy - 12 * scale - fh) * S), ((cx + w * 0.55) * S, (cy - 10 * scale) * S), ((cx - w * 0.55) * S, (cy - 10 * scale) * S)], fill=EMBER + (255,))
            dd.polygon([(cx * S, (cy - 12 * scale - fh * 0.62) * S), ((cx + w * 0.28) * S, (cy - 10 * scale) * S), ((cx - w * 0.28) * S, (cy - 10 * scale) * S)], fill=EMBER_CORE + (255,))

    for cx, cy, sc_ in [(560, 556, 0.55), (720, 556, 0.55), (470, 650, 1.05), (810, 650, 1.05)]:
        brazier(cx, cy, sc_)

    # --- the hero ember ---
    paste_glow(base, 640, 470, 210, EMBER, peak=120, power=2.3)
    paste_glow(base, 640, 470, 80, EMBER_CORE, peak=200, power=2.0)
    d = ImageDraw.Draw(base)
    for r, col in [(26, EMBER_CORE + (255,)), (15, (255, 247, 194, 255)), (7, (255, 252, 230, 255))]:
        d.ellipse([(640 - r) * S, (470 - r) * S, (640 + r) * S, (470 + r) * S], fill=col)
    # spark dots
    for sx, sy, sr in [(600, 420, 3.2), (676, 432, 2.4), (656, 408, 1.8), (614, 448, 1.6), (688, 470, 1.4)]:
        d.ellipse([(sx - sr) * S, (sy - sr) * S, (sx + sr) * S, (sy + sr) * S], fill=EMBER_CORE + (200,))

    # --- vignette ---
    vig = radial_glow(640, (0, 0, 0), power=1.2, peak=170).resize((CW, CH), Image.LANCZOS)
    alpha = vig.split()[3].point(lambda a: int(a * 0.85))
    vig.putalpha(alpha)
    base.alpha_composite(vig)

    # --- bottom footer band ---
    band = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    for y in range(640 * S, CH):
        k = (y - 640 * S) / (CH - 640 * S)
        bd.line([(0, y), (CW, y)], fill=(5, 8, 16, int(210 * k)))
    base.alpha_composite(band)

    # --- title text block ---
    kicker_f = font(SANS_BOLD, 17)
    title_f = font(SERIF_BOLD, 104)
    sub_f = font(SANS_BOLD, 31)
    tag_f = font(SANS, 19)
    foot_f = font(SANS, 15)
    foot_b = font(SANS_BOLD, 15)

    # warm glow behind the title
    glow_layer = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow_layer)
    draw_tracked(gd, (640, 92), "EMBERLOOM", title_f, (230, 159, 0, 210), tracking=11, anchor_center=True)
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(18 * S))
    base.alpha_composite(glow_layer)

    d = ImageDraw.Draw(base)
    draw_tracked(d, (640, 44), "ULTIMATE AI GAME HACKATHON  ·  2027", kicker_f, EMBER, tracking=5, anchor_center=True)
    draw_tracked(d, (640, 90), "EMBERLOOM", title_f, WARM_WHITE, tracking=11, anchor_center=True)
    draw_tracked(d, (640, 218), "Five nights. One ember.", sub_f, EMBER_CORE, tracking=1, anchor_center=True)
    draw_tracked(d, (640, 262), "A cozy browser puzzle-adventure built with AI coding agents", tag_f, (220, 217, 204), tracking=0.5, anchor_center=True)
    draw_tracked(d, (640, 288), "Playable free in one click  ·  no login  ·  no live AI at play time", tag_f, TEXT_DIM, tracking=0.5, anchor_center=True)

    d.line([(60 * S, 678 * S), (1220 * S, 678 * S)], fill=(43, 53, 87, 255), width=S)
    draw_tracked(d, (60, 688), "Emberloom  ·  HTML5 prototype v0.1.0", foot_b, TEXT_DIM, tracking=0.4)
    draw_tracked(d, (640, 688), "© 2026–2027 Neoeurekalab. All Rights Reserved.  ·  neoeurekalab@gmail.com", foot_f, TEXT_DIM, tracking=0.2, anchor_center=True)
    right_label = "AI: rule-mock · offline"
    tw = (sum(d.textlength(ch, font=foot_f) for ch in right_label) + 0.2 * S * (len(right_label) - 1)) / S
    draw_tracked(d, (1220 - tw, 688), right_label, foot_f, TEXT_DIM, tracking=0.2)

    out = base.convert("RGB").resize((W, H), Image.LANCZOS)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT.relative_to(PKG)} · {OUT.stat().st_size} bytes · {out.size[0]}x{out.size[1]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
