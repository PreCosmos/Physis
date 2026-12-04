"""Render Asteria's map for the pause menu: Art/UI/T_UI_MapAsteria.png.

The crater basin from straight above in its own night colours: grey dust, dark basalt where it is steep, the Rift as a
black crack, the Moon Pools, the roads, every house (from scatter.json), and the set pieces as plain shapes: the
Moonbridge, the Galleries' ring, the Watch Rock, the Night Road's walls, the Orrery's court and tower. No text: the HUD
writes the names.

Same frame as every level's map (physis_asteria_plan.MAP_HALF, north up, east right).
Run after Tools/build_physis_asteria.py:  python3 Tools/build_physis_asteria_map.py [--size 1024]   then asteria:map_art.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'Art/Meshes/Asteria'
sys.path.insert(0, str(ROOT / 'Content/Python'))
import physis_asteria_plan as plan  # noqa: E402

E = plan.MAP_HALF
MOON = (-.45, .35, .8)          # moonlight from the north-west, high
DUST, ROCK, DEEP, SURROUND = np.array((118, 122, 136), float), np.array((52, 54, 68), float), np.array((14, 14, 24), float), (10, 10, 18)
POOL = (38, 50, 74)
ROAD, TRAIL, STONE, ROOF, VIOLET, BLUE = (196, 200, 214), (150, 154, 170), (224, 228, 238), (70, 74, 92), (150, 90, 230), (170, 215, 255)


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
    shade = np.clip((n * np.array(MOON)).sum(-1) / np.linalg.norm(MOON), 0, 1)
    slope = np.clip(np.hypot(sx, sy) / .8, 0, 1)[..., None]
    rgb = (DUST * (1 - slope) + ROCK * slope) * (.5 + .6 * shade)[..., None]
    t = np.clip((x - plan.SOUTH_X) / (plan.NORTH_X - plan.SOUTH_X), 0, 1)
    floor = plan.SOUTH_Z + (plan.NORTH_Z - plan.SOUTH_Z) * (t * t * (3 - 2 * t) * .55 + t * .45)
    low = np.clip(-(h - floor + 4.0) / 14.0, 0, 1)[..., None]       # the Rift and the deep pool
    rgb = rgb * (1 - low) + DEEP * low
    rgb = np.where(inside[..., None], rgb, np.array(SURROUND, float))
    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    draw = ImageDraw.Draw(img)

    def px(mx, my):
        return ((my + E) / (2 * E) * size, (E - mx) / (2 * E) * size)

    def m(v):
        return v / (2 * E) * size

    for px_, py_, hx_, hy_, _, yaw in plan.POOLS:
        a = math.radians(yaw)
        corners = [px(px_ + dx * hx_ * math.cos(a) - dy * hy_ * math.sin(a), py_ + dx * hx_ * math.sin(a) + dy * hy_ * math.cos(a))
                   for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        draw.polygon(corners, fill=POOL)
    ix, iy = px(*plan.ISLAND)
    draw.ellipse([ix - m(plan.ISLAND_RADIUS), iy - m(plan.ISLAND_RADIUS), ix + m(plan.ISLAND_RADIUS), iy + m(plan.ISLAND_RADIUS)], fill=tuple(DUST.astype(int)))
    for name, kind, half, points in plan.PATHS:
        draw.line([px(a, b) for a, b in points], fill=ROAD if kind == 'road' else TRAIL, width=max(2, int(m(half * 2))))
    scatter = json.loads((DATA / 'scatter.json').read_text())
    for key, rows in scatter.items():
        if key.startswith('SM_AN_House'):
            for r in rows:
                cx, cy = px(r[0] / 100, r[1] / 100)
                s = m(3.6)
                draw.rectangle([cx - s, cy - s, cx + s, cy + s], fill=ROOF)
    # the Moonbridge, the House, the Galleries' ring, the Watch Rock and its stair, the Night Road, the court, the Orrery
    draw.line([px(*plan.BRIDGE_SOUTH), px(*plan.BRIDGE_NORTH)], fill=STONE, width=max(3, int(m(5.0))))
    hx_, hy_ = px(plan.HOUSE[0] - 16.0, plan.HOUSE[1])
    draw.rectangle([hx_ - m(7), hy_ - m(11), hx_ + m(7), hy_ + m(11)], fill=STONE)
    gx_, gy_ = px(*plan.COURT)
    draw.ellipse([gx_ - m(26), gy_ - m(26), gx_ + m(26), gy_ + m(26)], outline=STONE, width=max(2, int(m(2.5))))
    rx_, ry_ = px(*plan.ROCK[:2])
    rr = m(plan.ROCK[2])
    draw.ellipse([rx_ - rr, ry_ - rr, rx_ + rr, ry_ + rr], outline=(150, 150, 170), width=max(2, int(m(3))))
    draw.line([px(*plan.STAIR_FOOT), px(*plan.STAIR_AT)], fill=STONE, width=max(2, int(m(8.0))))
    for side in (-1, 1):
        draw.line([px(plan.ROAD_SOUTH, side * 11.5), px(plan.COURT_GATE[0], side * 11.5)], fill=STONE, width=max(2, int(m(1.6))))
    cx, cy = px(*plan.ORRERY)
    rc = m(plan.COURT_WALL)
    draw.ellipse([cx - rc, cy - rc, cx + rc, cy + rc], outline=STONE, width=max(2, int(m(2.5))))
    tx, ty = px(*plan.TOWER)
    draw.ellipse([tx - m(10.6), ty - m(10.6), tx + m(10.6), ty + m(10.6)], fill=VIOLET)
    qx, qy = px(*plan.GATE)
    draw.ellipse([qx - m(5), qy - m(5), qx + m(5), qy + m(5)], fill=BLUE)
    img = img.filter(ImageFilter.SMOOTH)
    out = ROOT / 'Art/UI/T_UI_MapAsteria.png'
    img.save(out)
    print('wrote', out, img.size)


if __name__ == '__main__':
    main()
