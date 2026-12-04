"""Render Fallow's map for the pause menu: Art/UI/T_UI_MapFallow.png.

The basin from straight above on a clear spring morning: meadow and wood lit from the south-south-east, the wooded
hills round it, the Cut as a dark channel with its stream, the station's cutting, the Lido and the Bowl's tiers, the
streets and paths, every block, house, tram and flowering cherry (from scatter.json), and the set pieces as plain
shapes: the Verge, Orchard Square and the depot, the tramway's pier, the Repeaters (signal red), the signal bridge and
cabin, the train shed, the Mast, the Close's wall and gate, the Assembly, the Clockhouse. No text: the HUD writes the
names.

Same frame as every level's map (physis_fallow_plan.MAP_HALF, north up, east right).
Run after Tools/build_physis_fallow.py:  python3 Tools/build_physis_fallow_map.py [--size 1024]   then fallow:map_art.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'Art/Meshes/Fallow'
sys.path.insert(0, str(ROOT / 'Content/Python'))
import physis_fallow_plan as plan  # noqa: E402

E = plan.MAP_HALF
MEADOW, HILL, PAVED, DEEP, SURROUND = np.array((96, 132, 70), float), np.array((44, 78, 46), float), np.array((176, 172, 158), float), \
    np.array((38, 62, 64), float), (20, 26, 22)
ROAD, TRACK, ROOF, HOUSE, CONCRETE, RED, GOLD, TREE, BLOSSOM, STEEL = (92, 92, 96), (150, 132, 100), (150, 112, 96), (186, 160, 124), (206, 204, 196), \
    (255, 70, 60), (250, 210, 130), (46, 92, 50), (250, 180, 205), (120, 132, 128)
FOOT = {'SM_FN_Block0': (8.0, 12.0), 'SM_FN_Block1': (6.0, 10.0), 'SM_FN_Block2': (9.0, 9.0), 'SM_FN_Block3': (5.0, 14.0),
        'SM_DN_House0': (4.6, 4.0), 'SM_DN_House1': (4.2, 5.4), 'SM_DN_House2': (3.6, 3.6), 'SM_FN_Tram': (7.0, 1.3)}
TREES = ('SM_GV_Birch', 'SM_GV_Beech', 'SM_GV_Oak', 'SM_GV_Pine')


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
    rim = np.clip((np.hypot(x / plan.RIM[0], y / plan.RIM[1]) - .9) / .2, 0, 1)[..., None]
    rgb = MEADOW * (1 - rim) + HILL * rim
    paved = (np.hypot(x - plan.LIDO[0], y - plan.LIDO[1]) < plan.LIDO_R + 8) | (np.hypot(x - plan.BOWL[0], y - plan.BOWL[1]) < plan.BOWL_R) | \
        (np.hypot(x - plan.CLOSE[0], y - plan.CLOSE[1]) < plan.RING_R) | (np.hypot(x - plan.MAST[0], y - plan.MAST[1]) < plan.MAST_PAD - 4) | \
        (np.hypot(x - plan.SQUARE[0], y - plan.SQUARE[1]) < 32)
    cutting = np.hypot((x - plan.CUTTING[0]) / plan.CUTTING_R[0], (y - plan.CUTTING[1]) / plan.CUTTING_R[1]) < 1.0
    rgb = np.where(paved[..., None], PAVED, rgb)
    rgb = np.where(cutting[..., None], np.array((128, 120, 108), float), rgb)
    rgb = rgb * (.5 + .6 * shade)[..., None]
    floor = np.array([plan.rise_z(v) for v in x[:, 0]])[:, None] + np.array([plan.hills(v) for v in y[0, :]])[None, :]
    low = np.clip(-(h - floor + 5.0) / 4.0, 0, 1)[..., None]       # the Cut, the Lido
    low = low * (1 - (np.hypot(x - plan.BOWL[0], y - plan.BOWL[1]) < plan.BOWL_R + 2)[..., None])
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

    scatter = json.loads((DATA / 'scatter.json').read_text())
    for key in TREES:
        for r in scatter.get(key, []):
            cx, cy = px(r[0] / 100, r[1] / 100)
            s = max(1.0, m(2.6 * r[6]))
            draw.ellipse([cx - s, cy - s, cx + s, cy + s], fill=TREE)
    for name, kind, half, points in plan.PATHS:
        draw.line([px(a, b) for a, b in points], fill=ROAD if kind == 'road' else TRACK, width=max(2, int(m(half * 2))))
    for key, rows in scatter.items():
        if key in FOOT:
            for r in rows:
                rect((r[0] / 100, r[1] / 100), FOOT[key][0], FOOT[key][1], r[4], fill=HOUSE if 'House' in key else (190, 60, 50) if 'Tram' in key else ROOF,
                     outline=(60, 46, 40))
        elif key.startswith('SM_FV_Blossom'):
            for r in rows:
                cx, cy = px(r[0] / 100, r[1] / 100)
                s = max(1.2, m(3.2))
                draw.ellipse([cx - s, cy - s, cx + s, cy + s], fill=BLOSSOM)
    # the Bowl's tiers
    for k in range(plan.TIERS + 1):
        r_ = plan.BOWL_R - k * (plan.BOWL_R - plan.BOWL_FLOOR_R) / plan.TIERS
        disc(plan.BOWL, r_, outline=(120, 118, 108), width=max(1, int(m(1.2))))
    # set pieces
    rect(plan.DEPOT, 11.0, 7.0, 38.0, fill=ROOF, outline=(60, 46, 40))
    rect(plan.KIOSK, 3.0, 3.0, 0.0, fill=CONCRETE)
    disc(plan.LIDO, plan.ROCK_R, fill=CONCRETE)
    rect(plan.SHED, 30.0, 18.0, 0.0, outline=STEEL, width=max(2, int(m(1.6))))
    wx, wy = plan.WALK_SHORE
    draw.line([px(wx, wy), px(plan.CABIN[0], plan.CABIN[1] - plan.CABIN_R)], fill=CONCRETE, width=max(2, int(m(3.0))))
    disc(plan.CABIN, plan.CABIN_R, fill=CONCRETE)
    rect((plan.cut_x(plan.TRAM_Y), plan.TRAM_Y), 1.5, 1.5, fill=CONCRETE)
    for c in (plan.LIDO, plan.BOWL, plan.CABIN):
        disc(c, 3.2, fill=RED)
    disc(plan.BOWL_RELAY, 2.0, fill=CONCRETE)
    disc(plan.BOWL_EARTH, 2.0, fill=CONCRETE)
    rect(plan.MAST, plan.LEG, plan.LEG, outline=(230, 230, 224), width=max(2, int(m(1.6))))
    disc(plan.MAST, 2.5, fill=RED)
    disc(plan.CLOSE, plan.RING_R, outline=CONCRETE, width=max(2, int(m(2.0))))
    rect(plan.ASSEMBLY, 5.0, 8.0, fill=CONCRETE)
    disc((plan.ASSEMBLY[0], 0.0), 4.4, fill=(120, 170, 150))
    rect(plan.GATE, 2.0, 5.0, fill=(240, 160, 50))
    rect(plan.CLOCKHOUSE, 4.5, 4.5, fill=ROOF, outline=(60, 46, 40))
    disc(plan.VERGE, 4.0, fill=GOLD)
    img = img.filter(ImageFilter.SMOOTH)
    out = ROOT / 'Art/UI/T_UI_MapFallow.png'
    img.save(out)
    print('wrote', out, img.size)


if __name__ == '__main__':
    main()
