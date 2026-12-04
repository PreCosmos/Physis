"""Render Mneme's map for the pause menu: Art/UI/T_UI_MapMneme.png.

The plain from straight above, lit low from the south-south-east: blue-white ice climbing a little to the north, the
ice ridges round it, the Rift as a dark gash right across with its pier, its two half bridges and its ramp out, the
survey road and the tracks, the eleven wrecks as hull shapes (from plan.WRECKS; the Petrel as the Hold's deck with its
bank and ramp, the Tern as the Breach, the Keel with its three Clefts, and the Headland), the Mirror with its islet,
walk, hung stone and Ringstone, the Engine Deck's floor, the Heart and the Stay, the Lee, the locker, the strongroom,
the field where the memorial will stand (a faint ring: nothing is there yet), the Landing. No text: the HUD writes the
names.

Same frame as every level's map (physis_mneme_plan.MAP_HALF, north up, east right). The height comes from
Art/Meshes/Mneme/height.bin when Tools/build_physis_mneme.py has written it, and from plan.floor_z otherwise; large
scatter (wrecks, seracs) is drawn from scatter.json when it is there.
Run:  python3 Tools/build_physis_mneme_map.py [--size 1024]   then mneme:map_art.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'Art/Meshes/Mneme'
sys.path.insert(0, str(ROOT / 'Content/Python'))
import physis_mneme_plan as plan  # noqa: E402

E = plan.MAP_HALF
LOW, HIGH = np.array((120, 146, 176), float), np.array((206, 222, 238), float)
RIDGE, DEEP, MIRROR, SURROUND = np.array((70, 96, 132), float), np.array((14, 26, 52), float), np.array((90, 150, 196), float), (8, 10, 20)
ROAD, TRACK, HULL, HULL_EDGE, STONE, ROSE, GOLD, STEEL, ICE = (232, 236, 242), (170, 184, 204), (150, 146, 140), (60, 58, 62), (226, 226, 236), \
    (255, 150, 170), (250, 214, 140), (120, 124, 134), (190, 222, 255)
WRECK_SIZE = ((15.0, 5.0), (27.0, 8.0), (45.0, 12.0))        # half length, half beam by size class


def heights(size):
    """The ground's height over the map's frame, and whether each pixel is inside the height grid."""
    row, col = np.mgrid[0:size, 0:size]
    x, y = E - (row + .5) / size * 2 * E, (col + .5) / size * 2 * E - E
    inside = (np.abs(x) <= plan.HALF_X) & (np.abs(y) <= plan.HALF_Y)
    meta = DATA / 'height.json'
    if meta.exists() and (DATA / 'height.bin').exists():
        info = json.loads(meta.read_text())
        nx, ny, cell, hx, hy = int(info['nx']), int(info['ny']), info['cell'], info['half_x'], info['half_y']
        grid = np.frombuffer((DATA / 'height.bin').read_bytes(), '<f4', nx * ny).reshape(nx, ny).astype(float)
        i = np.clip(((x + hx) / cell).astype(int), 0, nx - 1)
        j = np.clip(((y + hy) / cell).astype(int), 0, ny - 1)
        return x, y, grid[i, j], inside
    h = np.zeros((size, size))
    for r in range(size):
        for c in range(size):
            if inside[r, c]:
                px_, py_ = float(x[r, c]), float(y[r, c])
                out = plan.rim(px_, py_)
                h[r, c] = plan.floor_z(px_, py_) + plan.RIM_RISE * min(max((out - plan.RIM_START) / (plan.RIM_END - plan.RIM_START), 0.0), 1.0) ** 2
    return x, y, h, inside


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--size', type=int, default=1024)
    size = parser.parse_args().size
    x, y, h, inside = heights(size)
    step = 2 * E / size
    gx, gy = np.gradient(h, step)
    sx, sy = np.clip(-gx, -2.5, 2.5), np.clip(gy, -2.5, 2.5)     # rows run south: d/dx is minus d/drow
    n = np.stack([-sx, -sy, np.ones_like(sx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    sun = np.array(plan.sky_dir(40.0, plan.SUN_BEARING))          # raised so flat ice is lit
    shade = np.clip((n * sun).sum(-1), 0, 1)
    t = np.clip((h - plan.PLAIN_LOW) / (plan.HEAD_Z - plan.PLAIN_LOW), 0, 1)[..., None]
    rgb = LOW * (1 - t) + HIGH * t
    rim = np.clip((np.hypot(x / plan.RIM[0], y / plan.RIM[1]) - .92) / .12, 0, 1)[..., None]
    rgb = rgb * (1 - rim) + RIDGE * rim
    steep = np.clip((np.hypot(sx, sy) - .6) / 1.2, 0, 1)[..., None]
    rgb = rgb * (1 - .5 * steep) + RIDGE * .5 * steep
    rgb = rgb * (.5 + .7 * shade)[..., None]
    below = np.clip((plan.PLAIN_LOW - 1.0 - h) / plan.RIFT_DEPTH, 0, 1)[..., None]
    rgb = rgb * (1 - below) + DEEP * below
    mirror = (np.hypot(x - plan.MIRROR[0], y - plan.MIRROR[1]) < plan.MIRROR_R - 3.0)[..., None]
    rgb = np.where(mirror, MIRROR, rgb)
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
        corners = [(c[0] + ux * a_ * hx_ - uy * b_ * hy_, c[1] + uy * a_ * hx_ + ux * b_ * hy_) for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        draw.polygon([px(*q) for q in corners], **kw)

    def hull(c, half, beam, yaw):
        """A ship from above: a pointed bow, a square stern, broken across the middle."""
        a = math.radians(yaw)
        ux, uy = math.cos(a), math.sin(a)
        shape = ((-1, -1), (.45, -1), (1, 0), (.45, 1), (-1, 1))
        draw.polygon([px(c[0] + ux * p * half - uy * q * beam, c[1] + uy * p * half + ux * q * beam) for p, q in shape], fill=HULL, outline=HULL_EDGE)
        draw.line([px(c[0] - uy * -beam + ux * .05 * half, c[1] + ux * -beam + uy * .05 * half), px(c[0] - uy * beam - ux * .1 * half, c[1] + ux * beam - uy * .1 * half)],
                  fill=HULL_EDGE, width=max(1, int(m(1.5))))

    # seracs along the ridges and the Rift, from the scatter when it has been built
    scatter = {}
    if (DATA / 'scatter.json').exists():
        scatter = json.loads((DATA / 'scatter.json').read_text())
    for key, rows in scatter.items():
        if key.split('@')[0].startswith('SM_XV_IceSpire'):
            for r in rows:
                if plan.rim(r[0] / 100, r[1] / 100) > 1.12:
                    continue
                qx, qy = px(r[0] / 100, r[1] / 100)
                s = max(1.2, m(1.6 * r[6]))
                draw.polygon([(qx, qy - s), (qx + s, qy), (qx, qy + s), (qx - s, qy)], fill=ICE)
    # the field where the memorial will stand: a faint ring, nothing yet
    disc(plan.MEMORIAL, plan.MEMORIAL_R, outline=TRACK, width=1)
    for name, kind, half, points in plan.PATHS:
        draw.line([px(a, b) for a, b in points], fill=ROAD if kind == 'road' else TRACK, width=max(2, int(m(half * 2))))
    # the Rift's pier, its two half bridges (the gantry steel, the span stone), its ramp out
    rect(((plan.PIER[0] + plan.PIER[1]) / 2, plan.RIFT_Y), (plan.PIER[1] - plan.PIER[0]) / 2, plan.PIER_HALF, fill=ICE)
    rect((plan.GANTRY_X, plan.RIFT_Y), plan.BRIDGE_LEN / 2, 1.6, fill=STEEL)
    rect((plan.SPAN_X, plan.RIFT_Y), plan.BRIDGE_LEN / 2, 1.6, fill=STONE)
    rect((plan.RIFT_S + plan.RIFT_OUT_WIDE / 2, (plan.RIFT_OUT[0] + plan.RIFT_OUT[2]) / 2), plan.RIFT_OUT_WIDE / 2, (plan.RIFT_OUT[2] - plan.RIFT_OUT[0]) / 2, fill=TRACK)
    # the eleven
    for name, wx, wy, yaw, klass in plan.WRECKS:
        if name == 'Petrel':
            continue
        half, beam = WRECK_SIZE[klass]
        if name == 'Tern':
            rect((plan.BREACH[0] + 6.0, 0.0), 8.0, 35.0, fill=HULL, outline=HULL_EDGE)       # her stern across the Keel's foot
            continue
        hull((wx, wy), half, beam, yaw)
    # the Hold: the bank, its ramp, the gangway, the Petrel's deck, the drum
    rect(((plan.BANK[0] + plan.BANK[1]) / 2, (plan.BANK[2] + plan.BANK[3]) / 2), (plan.BANK[1] - plan.BANK[0]) / 2, (plan.BANK[3] - plan.BANK[2]) / 2, fill=ICE)
    rect(((plan.BANK_RAMP[0] + plan.BANK_RAMP[1]) / 2, (plan.BANK_RAMP[2] + plan.BANK_RAMP[3]) / 2), 4.0, (plan.BANK_RAMP[3] - plan.BANK_RAMP[2]) / 2, fill=TRACK)
    rect(plan.PETREL, (plan.DECK[1] - plan.DECK[0]) / 2, (plan.DECK[3] - plan.DECK[2]) / 2, fill=HULL, outline=HULL_EDGE)
    rect(plan.HOLD_GANTRY, 1.6, plan.BRIDGE_LEN / 2, fill=STEEL)
    disc(plan.HOLD_BREAKER, 2.6, fill=ROSE)
    # the Ward: the Mirror, its islet and walk, the hung stone, the Ringstone
    disc(plan.MIRROR, plan.MIRROR_R, outline=STONE, width=max(1, int(m(1.5))))
    disc(plan.MIRROR, plan.ISLET_R, fill=STONE)
    bx, by = plan.polar(plan.MIRROR, plan.MIRROR_BRIDGE_BEARING, (plan.ISLET_R + plan.MIRROR_R) / 2)
    rect((bx, by), 1.6, (plan.MIRROR_R - plan.ISLET_R) / 2, fill=(120, 118, 140))
    disc(plan.MIRROR, 2.6, fill=ROSE)
    disc(plan.MIRROR_RELAY, 3.0, fill=STONE)
    disc(plan.MIRROR_SOCKET, 2.4, outline=ROSE, width=max(1, int(m(1.2))))
    # the Keel: stage by stage, its Clefts dark, a rib across it every 12 m
    for (x0, _z0), (x1, _z1) in zip(plan.KEEL, plan.KEEL[1:]):
        rect(((x0 + x1) / 2, plan.KEEL_Y), (x1 - x0) / 2, plan.KEEL_HALF, fill=HULL, outline=None)
    for a, b in plan.KEEL_CLEFTS:
        rect(((a + b) / 2, plan.KEEL_Y), (b - a) / 2, plan.KEEL_HALF + 1.0, fill=tuple(int(v) for v in DEEP))
    rib = plan.KEEL[0][0] + 6.0
    while rib < plan.KEEL[-1][0]:
        draw.line([px(rib, plan.KEEL_Y - 9.0), px(rib, plan.KEEL_Y + 9.0)], fill=HULL_EDGE, width=1)
        rib += 12.0
    # the Headland: the Engine Deck's floor, the Heart's veil, the Stay
    disc(plan.COURT, plan.COURT_R, fill=(160, 160, 170), outline=HULL_EDGE)
    rect(plan.HEART_GATE, 1.5, 5.0, fill=ROSE)
    disc(plan.HEART, 4.0, fill=ROSE)
    # the Lee's shelters, the locker, the strongroom, the Landing
    for dx, dy, yaw in ((-6.0, -18.0, 20.0), (12.0, -14.0, 100.0), (18.0, 8.0, 60.0)):
        rect((plan.LEE[0] + dx, plan.LEE[1] + dy), 4.0, 2.5, yaw, fill=(196, 150, 96), outline=HULL_EDGE)
    rect(plan.LOCKER, 3.0, 3.0, outline=STONE, width=max(1, int(m(1.2))))
    rect(plan.ROLLROOM, 5.0, 5.0, fill=STEEL, outline=HULL_EDGE)
    disc(plan.LANDING, 4.0, fill=GOLD)
    img = img.filter(ImageFilter.SMOOTH)
    out = ROOT / 'Art/UI/T_UI_MapMneme.png'
    img.save(out)
    print('wrote', out, img.size, 'height from', 'height.bin' if (DATA / 'height.json').exists() else 'plan.floor_z')


if __name__ == '__main__':
    main()
