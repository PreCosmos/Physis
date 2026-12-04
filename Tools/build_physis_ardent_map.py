"""Render Ardent's map for the pause menu: Art/UI/T_UI_MapArdent.png.

The basin from straight above at noon: ochre sand lit from high in the south-south-east, the red mesas round it, the
White Pan as pale salt, the Rent as a black fissure, the quarry's benches, the roads and tracks, the rails, every house
and heliostat (from scatter.json), and the set pieces as plain shapes: the Pump House, the station, the Wise's camp,
the pier and the sinkhole's caisson, the Draws (magenta), the shed, the well and the yard's tower, the Works' ring,
the Forge and the tower, the control room, the Boathouse. No text: the HUD writes the names.

Same frame as every level's map (physis_ardent_plan.MAP_HALF, north up, east right).
Run after Tools/build_physis_ardent.py:  python3 Tools/build_physis_ardent_map.py [--size 1024]   then ardent:map_art.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'Art/Meshes/Ardent'
sys.path.insert(0, str(ROOT / 'Content/Python'))
import physis_ardent_plan as plan  # noqa: E402

E = plan.MAP_HALF
SAND, MESA, SALT, DEEP, SURROUND = np.array((176, 140, 98), float), np.array((128, 66, 38), float), np.array((236, 232, 222), float), \
    np.array((22, 16, 12), float), (40, 26, 18)
ROAD, TRACK, RAIL, ROOF, CONCRETE, AMBER, FORCED, GOLD, MIRROR = (70, 66, 62), (150, 120, 86), (60, 48, 40), (120, 70, 46), (214, 206, 190), \
    (240, 160, 60), (240, 50, 120), (250, 210, 130), (150, 170, 190)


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
    pan = (np.hypot((x - plan.PAN[0]) / plan.PAN_R[0], (y - plan.PAN[1]) / plan.PAN_R[1]) < 1.0)[..., None]
    rgb = np.where(pan, SALT, rgb)
    rgb = rgb * (.35 + .75 * shade)[..., None]
    floor = np.array([plan.rise_z(v) for v in x[:, 0]])[:, None] + np.array([plan.hills(v) for v in y[0, :]])[None, :]
    floor = np.where(pan[..., 0], plan.PAN_Z, floor)
    low = np.clip(-(h - floor + 5.0) / 6.0, 0, 1)[..., None]       # the Rent, the sinkhole
    low = low * (1 - (np.hypot(x - plan.QUARRY[0], y - plan.QUARRY[1]) < plan.QUARRY_R + 2)[..., None])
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

    for points in plan.RAILS:
        draw.line([px(a, b) for a, b in points], fill=RAIL, width=max(2, int(m(2.6))))
    for name, kind, half, points in plan.PATHS:
        draw.line([px(a, b) for a, b in points], fill=ROAD if kind == 'road' else TRACK, width=max(2, int(m(half * 2))))
    scatter = json.loads((DATA / 'scatter.json').read_text())
    for key, rows in scatter.items():
        if key.startswith('SM_DN_House'):
            for r in rows:
                rect((r[0] / 100, r[1] / 100), 4.0, 4.4, r[4], fill=ROOF)
        elif key == 'SM_DN_HelioPost':
            for r in rows:
                cx, cy = px(r[0] / 100, r[1] / 100)
                s = m(1.8)
                draw.rectangle([cx - s, cy - s, cx + s, cy + s], fill=MIRROR)
    # the quarry's benches
    for k in range(plan.BENCHES + 1):
        r_ = plan.QUARRY_R - k * (plan.QUARRY_R - plan.QUARRY_FLOOR_R) / plan.BENCHES
        disc(plan.QUARRY, r_, outline=(96, 60, 40), width=max(1, int(m(1.2))))
    # set pieces
    rect(plan.PUMP_HOUSE, 7.0, 5.0, fill=(150, 76, 50))
    rect(plan.STATION, 20.0, 3.0, fill=CONCRETE)
    disc(plan.CAMP, 5.0, fill=(220, 210, 180))
    rect((plan.TOWN[0] + 10.0, plan.TOWN[1] + 22.0), 6.0, 7.0, fill=ROOF)
    draw.line([px(*plan.PIER_SHORE), px(*plan.SINK)], fill=(120, 96, 70), width=max(2, int(m(4.0))))
    disc(plan.SINK, plan.DRAW_HEAD_R, fill=CONCRETE)
    for c in (plan.SINK, plan.QUARRY, plan.SHED):
        disc(c, 3.5, fill=FORCED)
    rect(plan.SHED, 20.0, 7.0, plan.SHED_YAW, outline=(150, 90, 60), width=max(2, int(m(1.6))))
    disc(plan.WELL, 2.0, fill=CONCRETE)
    disc(plan.YARD_TOWER, 3.5, fill=CONCRETE)
    disc(plan.KILN, plan.WORKS_R, outline=CONCRETE, width=max(2, int(m(2.0))))
    disc(plan.KILN, plan.FORGE_R, fill=(84, 78, 72))
    rect(plan.KILN, plan.LEG, plan.LEG, outline=(220, 220, 220), width=max(2, int(m(1.4))))
    disc(plan.KILN, plan.PIT_R, fill=(255, 250, 230))
    rect(plan.CONTROL, 5.0, 8.0, fill=CONCRETE)
    rect(plan.GATE, 2.0, 6.0, fill=AMBER)
    rect(plan.BOATHOUSE, 8.0, 5.0, fill=(90, 110, 124))
    rx = plan.rent_x(plan.ROAD_CROSS_Y)
    draw.line([px(rx - plan.RENT_RIM, plan.ROAD_CROSS_Y), px(rx + plan.RENT_RIM, plan.ROAD_CROSS_Y)], fill=(110, 100, 90), width=max(2, int(m(3.0))))
    disc(plan.PUMP_HOUSE, 4.0, fill=GOLD)
    img = img.filter(ImageFilter.SMOOTH)
    out = ROOT / 'Art/UI/T_UI_MapArdent.png'
    img.save(out)
    print('wrote', out, img.size)


if __name__ == '__main__':
    main()
