"""Render Aithra's map for the pause menu: Art/UI/T_UI_MapAithra.png.

The valley from straight above under the overcast: dark heath lit softly from the south-south-west, the black crags
round it, the Mirror Court as pale wet paving, the Spate as a dark gorge with its torrent, the theatre's tiers, the
roads and paths, every house, column and rod (from scatter.json), and the set pieces as plain shapes: the Lee, the
Hearth Hall, the sky-readers' porch, the Cistern Walk and the island, the Anchors (violet), the Chime Hall, the
Earthing Basin and the Listening Column, the ward ring, the Eye and the Spire, the Keeper's Room, the Gnomon House. No
text: the HUD writes the names.

Same frame as every level's map (physis_aithra_plan.MAP_HALF, north up, east right).
Run after Tools/build_physis_aithra.py:  python3 Tools/build_physis_aithra_map.py [--size 1024]   then aithra:map_art.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'Art/Meshes/Aithra'
sys.path.insert(0, str(ROOT / 'Content/Python'))
import physis_aithra_plan as plan  # noqa: E402

E = plan.MAP_HALF
SAND, MESA, SALT, DEEP, SURROUND = np.array((74, 86, 70), float), np.array((40, 42, 50), float), np.array((150, 160, 172), float), \
    np.array((30, 44, 58), float), (20, 22, 28)
ROAD, TRACK, ROOF, CONCRETE, AMBER, FORCED, GOLD, ROD = (150, 152, 158), (110, 104, 92), (96, 110, 128), (196, 200, 208), \
    (170, 120, 255), (170, 120, 255), (250, 210, 130), (120, 128, 150)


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
    sun = np.array(plan.sun_dir())
    shade = np.clip((n * sun).sum(-1), 0, 1)
    slope = np.clip(np.hypot(sx, sy) / .7, 0, 1)[..., None]
    rim = np.clip((np.hypot(x / plan.RIM[0], y / plan.RIM[1]) - .9) / .2, 0, 1)[..., None]
    rgb = SAND * (1 - np.maximum(slope, rim)) + MESA * np.maximum(slope, rim)
    pan = (np.hypot((x - plan.COURT[0]) / plan.COURT_R[0], (y - plan.COURT[1]) / plan.COURT_R[1]) < 1.0)[..., None]
    rgb = np.where(pan, SALT, rgb)
    rgb = rgb * (.55 + .5 * shade)[..., None]
    floor = np.array([plan.rise_z(v) for v in x[:, 0]])[:, None] + np.array([plan.hills(v) for v in y[0, :]])[None, :]
    floor = np.where(pan[..., 0], plan.COURT_Z, floor)
    low = np.clip(-(h - floor + 5.0) / 6.0, 0, 1)[..., None]       # the Spate, the Cistern
    low = low * (1 - (np.hypot(x - plan.THEATRE[0], y - plan.THEATRE[1]) < plan.THEATRE_R + 2)[..., None])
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

    def rect(c, hx_, hy_, yaw=0.0, **kw):
        a = math.radians(yaw)
        ux, uy = math.cos(a), math.sin(a)
        corners = [(c[0] + ux * sx_ * hx_ - uy * sy_ * hy_, c[1] + uy * sx_ * hx_ + ux * sy_ * hy_) for sx_, sy_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        draw.polygon([px(*q) for q in corners], **kw)

    for name, kind, half, points in plan.PATHS:
        draw.line([px(a, b) for a, b in points], fill=ROAD if kind == 'road' else TRACK, width=max(2, int(m(half * 2))))
    scatter = json.loads((DATA / 'scatter.json').read_text())
    for key, rows in scatter.items():
        if key.startswith('SM_AN_House'):
            for r in rows:
                rect((r[0] / 100, r[1] / 100), 4.0, 4.4, r[4], fill=ROOF)
        elif key in ('SM_KN_Rod', 'SM_AN_Column', 'SM_AN_ColumnBroken'):
            for r in rows:
                cx, cy = px(r[0] / 100, r[1] / 100)
                s = max(1.0, m(1.2))
                draw.ellipse([cx - s, cy - s, cx + s, cy + s], fill=ROD if key == 'SM_KN_Rod' else CONCRETE)
    # the theatre's tiers
    for k in range(plan.BENCHES + 1):
        r_ = plan.THEATRE_R - k * (plan.THEATRE_R - plan.THEATRE_FLOOR_R) / plan.BENCHES
        disc(plan.THEATRE, r_, outline=(120, 124, 134), width=max(1, int(m(1.2))))
    # set pieces
    rect((plan.LEE[0] + 18.0, plan.LEE[1] - 14.0), 11.0, 7.0, 200.0, fill=ROOF)
    rect(plan.HALL, 11.0, 7.0, 38.0, fill=ROOF)
    rect(plan.PORCH, 4.0, 3.5, 70.0, fill=ROOF)
    disc(plan.BELL_HOUSE, 3.0, fill=CONCRETE)
    draw.line([px(*plan.WALK_SHORE), px(*plan.CISTERN)], fill=CONCRETE, width=max(2, int(m(4.0))))
    disc(plan.CISTERN, plan.ANCHOR_R, fill=CONCRETE)
    for c in (plan.CISTERN, plan.THEATRE, plan.CHIME_HALL):
        disc(c, 3.5, fill=FORCED)
    rect(plan.CHIME_HALL, 11.0, 7.0, plan.CHIME_HALL_YAW, outline=CONCRETE, width=max(2, int(m(1.6))))
    disc(plan.EARTH, 2.0, fill=CONCRETE)
    disc(plan.RELAY, 3.5, fill=CONCRETE)
    disc(plan.SPIRE, plan.RING_R, outline=CONCRETE, width=max(2, int(m(2.0))))
    disc(plan.SPIRE, plan.EYE_R, fill=(120, 124, 134))
    rect(plan.SPIRE, plan.LEG, plan.LEG, outline=(220, 220, 220), width=max(2, int(m(1.4))))
    disc(plan.SPIRE, plan.PIT_R, fill=(210, 220, 255))
    rect(plan.KEEP, 5.0, 8.0, fill=CONCRETE)
    rect(plan.GATE, 2.0, 6.0, fill=AMBER)
    rect(plan.LOGGIA, 4.5, 4.5, fill=ROOF)
    rx = plan.spate_x(plan.BRIDGE_Y)
    draw.line([px(rx - plan.SPATE_RIM, plan.BRIDGE_Y), px(rx + plan.SPATE_RIM, plan.BRIDGE_Y)], fill=(200, 210, 230), width=max(1, int(m(1.5))))
    disc(plan.LEE, 4.0, fill=GOLD)
    img = img.filter(ImageFilter.SMOOTH)
    out = ROOT / 'Art/UI/T_UI_MapAithra.png'
    img.save(out)
    print('wrote', out, img.size)


if __name__ == '__main__':
    main()
