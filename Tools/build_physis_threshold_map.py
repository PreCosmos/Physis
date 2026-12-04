"""Render the Threshold's map for the pause menu: Art/UI/T_UI_MapThreshold.png.

The crater from straight above in its own vacuum colours: grey regolith lit hard from the east-south-east, black
shadows in the craters, the Cut as a black trench, the roads, every module (from scatter.json), and the set pieces as
plain shapes: the cable car's line, the Lodge, the two docks' pads and gantries, the Mast's rock, the Long Gallery's
walls, the Observatory's court, the Ear and the table. No text: the HUD writes the names.

Same frame as every level's map (physis_threshold_plan.MAP_HALF, north up, east right).
Run after Tools/build_physis_threshold.py:  python3 Tools/build_physis_threshold_map.py [--size 1024]   then threshold:map_art.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'Art/Meshes/Threshold'
sys.path.insert(0, str(ROOT / 'Content/Python'))
import physis_threshold_plan as plan  # noqa: E402

E = plan.MAP_HALF
SUN = (-.25, .85, .45)          # the sun low in the east-south-east
DUST, ROCK, DEEP, SURROUND = np.array((128, 128, 126), float), np.array((60, 60, 60), float), np.array((8, 8, 10), float), (6, 6, 9)
ROAD, TRAIL, PANEL, ROOF, AMBER, RED, GOLD = (200, 200, 196), (156, 156, 152), (232, 232, 228), (92, 94, 100), (240, 160, 60), (230, 70, 60), (250, 210, 130)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--size', type=int, default=1024)
    size = parser.parse_args().size
    meta = json.loads((DATA / 'height.json').read_text())
    nx, ny, cell, hx, hy = int(meta['nx']), int(meta['ny']), meta['cell'], meta['half_x'], meta['half_y']
    height = np.frombuffer((DATA / 'height.bin').read_bytes(), '<f4', nx * ny).reshape(nx, ny).astype(float)
    row, col = np.mgrid[0:size, 0:size]
    x, y = E - (row + .5) / size * 2 * E, (col + .5) / size * 2 * E - E
    fx, fy = (x + hx) / cell, (y + hy) / cell
    inside = (fx >= 0) & (fx <= nx - 1) & (fy >= 0) & (fy <= ny - 1)
    i, j = np.clip(fx.astype(int), 0, nx - 2), np.clip(fy.astype(int), 0, ny - 2)
    h = height[i, j]
    gx, gy = np.gradient(height, cell)
    sx, sy = gx[i, j], gy[i, j]
    n = np.stack([-sx, -sy, np.ones_like(sx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    shade = np.clip((n * np.array(SUN)).sum(-1) / np.linalg.norm(SUN), 0, 1)
    slope = np.clip(np.hypot(sx, sy) / .8, 0, 1)[..., None]
    rgb = (DUST * (1 - slope) + ROCK * slope) * (.25 + .9 * shade)[..., None]
    t = np.clip((x - plan.SOUTH_X) / (plan.NORTH_X - plan.SOUTH_X), 0, 1)
    floor = plan.SOUTH_Z + (plan.NORTH_Z - plan.SOUTH_Z) * (t * t * (3 - 2 * t) * .55 + t * .45)
    low = np.clip(-(h - floor + 4.0) / 14.0, 0, 1)[..., None]       # the Cut
    rgb = rgb * (1 - low) + DEEP * low
    rgb = np.where(inside[..., None], rgb, np.array(SURROUND, float))
    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    draw = ImageDraw.Draw(img)

    def px(mx, my):
        return ((my + E) / (2 * E) * size, (E - mx) / (2 * E) * size)

    def m(v):
        return v / (2 * E) * size

    def disc(c, r, **kw):
        cx, cy = px(*c)
        draw.ellipse([cx - m(r), cy - m(r), cx + m(r), cy + m(r)], **kw)

    for name, kind, half, points in plan.PATHS:
        draw.line([px(a, b) for a, b in points], fill=ROAD if kind == 'road' else TRAIL, width=max(2, int(m(half * 2))))
    scatter = json.loads((DATA / 'scatter.json').read_text())
    for key, rows in scatter.items():
        if key.startswith('SM_TN_Module'):
            for r in rows:
                cx, cy = px(r[0] / 100, r[1] / 100)
                s = m(3.2)
                draw.rectangle([cx - s, cy - s, cx + s, cy + s], fill=ROOF)
    # The cable car's line over the Cut, the Lodge, the pads and gantries, the Mast's rock, the gallery, the court.
    draw.line([px(*plan.PYLON_SOUTH), px(*plan.PYLON_NORTH)], fill=PANEL, width=max(2, int(m(2.0))))
    for c in (plan.PYLON_SOUTH, plan.PYLON_NORTH):
        disc(c, 3.0, fill=PANEL)
    lx, ly = px(plan.LODGE[0] - 12.0, plan.LODGE[1])
    draw.rectangle([lx - m(7), ly - m(10), lx + m(7), ly + m(10)], fill=PANEL)
    for pad_, gantry, colour in ((plan.EARTH_PAD, plan.EARTH_GANTRY, AMBER), (plan.ARCHE_PAD, plan.ARCHE_GANTRY, RED)):
        disc(pad_, plan.PAD_RADIUS, fill=(170, 170, 166), outline=colour, width=max(2, int(m(2.0))))
        gx_, gy_ = px(*gantry)
        draw.rectangle([gx_ - m(4), gy_ - m(4), gx_ + m(4), gy_ + m(4)], fill=PANEL)
    disc(plan.ROCK[:2], plan.ROCK[2], outline=(170, 170, 170), width=max(2, int(m(3))))
    disc(plan.MAST, 3.0, fill=RED)
    draw.line([px(*plan.STAIR_FOOT), px(*plan.flight_centre(1))], fill=PANEL, width=max(2, int(m(3.0))))
    for side in (-1, 1):
        draw.line([px(plan.GALLERY_SOUTH, side * plan.GALLERY_HALF), px(plan.COURT_GATE[0], side * plan.GALLERY_HALF)], fill=PANEL,
                  width=max(2, int(m(1.6))))
    for k, gx_ in enumerate(plan.GALLERY_BARS):
        draw.line([px(gx_, -plan.GALLERY_HALF), px(gx_, plan.GALLERY_HALF)], fill=AMBER if k % 2 == 0 else RED, width=max(2, int(m(1.2))))
    disc(plan.OBSERVATORY, plan.COURT_WALL, outline=PANEL, width=max(2, int(m(2.5))))
    hx_, hy_ = px(*plan.HALL)
    draw.rectangle([hx_ - m(9.6), hy_ - m(15.6), hx_ + m(9.6), hy_ + m(15.6)], fill=PANEL)
    disc(plan.EAR, 8.0, fill=(210, 210, 206))
    disc(plan.TABLE, 4.0, fill=GOLD)
    rx_, ry_ = px(*plan.ROOMS)
    draw.rectangle([rx_ - m(6.5), ry_ - m(10), rx_ + m(6.5), ry_ + m(10)], fill=PANEL)
    disc(plan.LANDING, 5.0, fill=GOLD)
    img = img.filter(ImageFilter.SMOOTH)
    out = ROOT / 'Art/UI/T_UI_MapThreshold.png'
    img.save(out)
    print('wrote', out, img.size)


if __name__ == '__main__':
    main()
