"""Render Eschatia's map for the pause menu: Art/UI/T_UI_MapEschatia.png.

The mountain from straight above at twilight: five terraces, each paler than the one below, the cliffs between them as
dark bands lit from the south-west, the crystal crags round it, the living Sill at its foot in teal and everything
inside the Pale in frost-grey, the Long Stair and its four ramps, the walks, the Tarn, every house, hall and great
crystal (from scatter.json), and the set pieces as plain shapes: the Landing, the hanging stones, the Tarn's islet, the
Stack, the Tally House, the bower, the Watch, the Closing Stone, the Keystone Court's wall and gate, the Keystone, the
four lifts; the Pale's Edge as a faint arc. No text: the HUD writes the names.

Same frame as every level's map (physis_eschatia_plan.MAP_HALF, north up, east right).
Run after Tools/build_physis_eschatia.py:  python3 Tools/build_physis_eschatia_map.py [--size 1024]   then eschatia:map_art.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'Art/Meshes/Eschatia'
sys.path.insert(0, str(ROOT / 'Content/Python'))
import physis_eschatia_plan as plan  # noqa: E402

E = plan.MAP_HALF
LOW, HIGH = np.array((70, 76, 104), float), np.array((176, 176, 200), float)
LIVING, CRAG, DEEP, SURROUND = np.array((54, 118, 110), float), np.array((44, 40, 66), float), np.array((40, 70, 96), float), (16, 14, 26)
ROAD, TRACK, ROOF, STONE, PALE, VIOLET, GOLD, TREE, TREE_PALE, CRYSTAL = (214, 212, 224), (150, 146, 170), (150, 132, 150), (226, 226, 236), (255, 250, 232), \
    (176, 120, 255), (250, 214, 140), (30, 84, 78), (120, 126, 150), (190, 214, 255)
FOOT = {'SM_AN_House0': (4.0, 3.5), 'SM_AN_House1': (3.0, 3.0), 'SM_AN_Hall': (11.0, 7.0), 'SM_YN_Gallery0': (4.0, 2.7), 'SM_YN_Gallery1': (4.0, 2.7)}
TREES = ('SM_GV_Birch', 'SM_GV_Beech', 'SM_GV_Oak', 'SM_GV_Pine', 'SM_CV_FruitTree')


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
    sx, sy = np.clip(gx[i, j], -2.5, 2.5), np.clip(gy[i, j], -2.5, 2.5)
    n = np.stack([-sx, -sy, np.ones_like(sx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    glow = np.array(plan.sky_dir(38.0, plan.DUSK_BEARING))        # the after-glow, raised so flat ground is lit
    shade = np.clip((n * glow).sum(-1), 0, 1)
    t = np.clip((h - plan.TERRACE_Z[0]) / (plan.TERRACE_Z[4] - plan.TERRACE_Z[0]), 0, 1)[..., None]
    rgb = LOW * (1 - t) + HIGH * t
    pale = np.hypot(x - plan.PALE_CENTRE[0], y - plan.PALE_CENTRE[1]) < plan.PALE_R
    rgb = np.where(pale[..., None], rgb, LIVING * (.8 + .4 * t))
    rim = np.clip((np.hypot(x / plan.RIM[0], y / plan.RIM[1]) - .92) / .12, 0, 1)[..., None]
    rgb = rgb * (1 - rim) + CRAG * rim
    steep = np.clip((np.hypot(sx, sy) - .6) / 1.2, 0, 1)[..., None]
    rgb = rgb * (1 - .55 * steep) + CRAG * .55 * steep
    rgb = rgb * (.45 + .75 * shade)[..., None]
    tarn = np.clip(1 - np.hypot(x - plan.TARN[0], y - plan.TARN[1]) / (plan.TARN_R - 3.0), 0, 1)[..., None] > 0
    rgb = np.where(tarn, DEEP, rgb)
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
    for key, rows in scatter.items():
        if key.split('@')[0] in TREES:
            fill = TREE_PALE if key.endswith('@pale') else TREE
            for r in rows:
                if plan.rim(r[0] / 100, r[1] / 100) > .95:
                    continue
                cx, cy = px(r[0] / 100, r[1] / 100)
                s = max(1.0, m(2.4 * r[6]))
                draw.ellipse([cx - s, cy - s, cx + s, cy + s], fill=fill)
    # the Pale's Edge: a faint arc where it crosses the mountain
    cx, cy = px(*plan.PALE_CENTRE)
    r = m(plan.PALE_R)
    draw.arc([cx - r, cy - r, cx + r, cy + r], 62, 118, fill=PALE, width=max(1, int(m(2.0))))
    for name, kind, half, points in plan.PATHS:
        draw.line([px(a, b) for a, b in points], fill=ROAD if kind == 'road' else TRACK, width=max(2, int(m(half * 2))))
    for k in range(4):
        (ax, ay), (bx, by) = plan.ramp_points(k)
        draw.line([px(ax, ay), px(bx, by)], fill=ROAD, width=max(3, int(m(2 * plan.RAMP_HALF + 2))))
        for a in range(0, 80, 8):               # treads, so a ramp reads as a stair
            draw.line([px(ax + a, ay - plan.RAMP_HALF), px(ax + a, ay + plan.RAMP_HALF)], fill=(120, 118, 140), width=1)
        span = plan.CLEFT.get(k)
        if span:
            rect((plan.RISE_X[k] + (span[0] + span[1]) / 2, plan.RAMP_Y[k]), (span[1] - span[0]) / 2, plan.RAMP_HALF + 1.5, fill=(30, 28, 48))
        lx, ly = plan.lift_spot(k)
        rect((lx, ly), 2.5, 2.5, fill=GOLD)
    for key, rows in scatter.items():
        if key in FOOT:
            for r in rows:
                rect((r[0] / 100, r[1] / 100), FOOT[key][0], FOOT[key][1], r[4], fill=ROOF, outline=(60, 52, 70))
        elif key.startswith(('SM_AV_CrystalGreat', 'SM_ZV_Spire')):
            for r in rows:
                if plan.rim(r[0] / 100, r[1] / 100) > 1.12:
                    continue
                qx, qy = px(r[0] / 100, r[1] / 100)
                s = max(1.2, m(1.6 * r[6] * (2.0 if 'Great' in key else 1.0)))
                draw.polygon([(qx, qy - s), (qx + s, qy), (qx, qy + s), (qx - s, qy)], fill=CRYSTAL)
    # set pieces
    disc(plan.TARN, plan.TARN_R, outline=STONE, width=max(1, int(m(1.5))))
    disc(plan.TARN, plan.ISLET_R, fill=STONE)
    bx, by = plan.polar(plan.TARN, plan.TARN_BRIDGE_BEARING, (plan.ISLET_R + plan.TARN_R) / 2)
    rect((bx, by), 1.6, (plan.TARN_R - plan.ISLET_R) / 2, fill=(120, 118, 140))
    disc(plan.HANG, plan.HANG_R, fill=STONE)
    disc(plan.STEP_STONE, 3.0, fill=STONE)
    disc(plan.STACK, plan.STACK_R, fill=STONE)
    draw.line([px(plan.STACK[0] + plan.STACK_R, plan.STACK_Y), px(plan.stack_head(), plan.STACK_Y)], fill=(120, 118, 140), width=max(2, int(m(2.4))))
    disc(plan.STACK_RELAY, 3.0, fill=STONE)
    disc(plan.RINGSTONE, 2.4, outline=PALE, width=max(1, int(m(1.2))))
    for c in (plan.HANG, plan.TARN, plan.STACK):
        disc(c, 2.6, fill=PALE)
    rect(plan.TALLY, 5.0, 5.0, fill=ROOF, outline=(60, 52, 70))
    rect(plan.BOWER, 3.0, 3.0, outline=STONE, width=max(1, int(m(1.2))))
    disc(plan.WATCH, 30.0, outline=STONE, width=max(1, int(m(1.2))))
    disc(plan.CLOSESTONE, 3.0, outline=GOLD, width=max(2, int(m(1.6))))
    disc(plan.COURT, plan.RING_R, outline=STONE, width=max(2, int(m(2.2))))
    disc(plan.COURT, plan.COURT_R, fill=(150, 150, 172))
    rect(plan.GATE, 1.5, 5.0, fill=VIOLET)
    disc(plan.KEYSTONE, 3.5, fill=PALE)
    disc(plan.LANDING, 4.0, fill=GOLD)
    img = img.filter(ImageFilter.SMOOTH)
    out = ROOT / 'Art/UI/T_UI_MapEschatia.png'
    img.save(out)
    print('wrote', out, img.size)


if __name__ == '__main__':
    main()
