"""Mneme's own textures (the scanned library has no ice, no rime and no ship's plate), each a colour map with its height in
alpha (kind 'DH', as the ground shader's layers want) and a tangent-space normal map, all tileable, 1024 px:

  T_MN_Ice_D / _N     old blue glacier ice: clear to milky, healed cracks as pale veins, trapped bubbles, a few deep
                      fractures; the plain's base and the sheer faces. Tiles every 8 m.
  T_MN_Frost_D / _N   rime and wind-packed snow: fine sastrugi ridges all one way, sparkle grain, blue in the hollows;
                      the ground between frost flowers, the road's packing. Tiles every 4 m.
  T_MN_Hull_D / _N    scorched off-white hull ceramic: panels with tight seams and fastener rows, soot streaks, heat
                      crazing, chips to dark substrate; the wrecks' plate (CN_White at Mneme). Tiles every 4 m.
  T_MN_Deck_D / _N    steel deck plate: a raised lozenge tread worn bright along the walked lines, seams, grime in the
                      low places; the Keel's floor, the Engine Deck, the Heart. Tiles every 3 m.

Run:  python3 Tools/build_physis_mneme_textures.py     then `mneme:textures` in the editor.
"""
import pathlib

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / 'Art/Textures/Mneme'
SIZE = 1024


def tiled_noise(size, freq, seed):
    """Smooth value noise that tiles: random values on a freq x freq torus, cubic-interpolated."""
    rng = np.random.default_rng(seed)
    grid = rng.uniform(-1, 1, (freq, freq))
    t = np.arange(size) / size * freq
    i = np.floor(t).astype(int)
    f = t - i
    f = f * f * (3 - 2 * f)
    a, b = i % freq, (i + 1) % freq
    rows = grid[a] * (1 - f)[:, None] + grid[b] * f[:, None]
    return rows[:, a] * (1 - f)[None, :] + rows[:, b] * f[None, :]


def fbm(size, base, octaves, seed, gain=.5):
    total, amp, norm = np.zeros((size, size)), 1.0, 0.0
    for k in range(octaves):
        total += amp * tiled_noise(size, base * 2 ** k, seed + k)
        norm += amp
        amp *= gain
    return total / norm


def voronoi(size, cells, seed):
    """(F1, F2, owner) on a torus: distances (in cell units) to the nearest and second-nearest point."""
    rng = np.random.default_rng(seed)
    n = cells * cells
    pts = (np.stack(np.meshgrid(np.arange(cells), np.arange(cells), indexing='ij'), -1).reshape(-1, 2) + rng.uniform(.1, .9, (n, 2))) / cells
    copies = np.concatenate([pts + np.array((dx, dy)) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]).astype(np.float32)
    owner_of = np.tile(np.arange(n), 9)
    coords = (np.arange(size) + .5) / size
    f1, f2, own = np.empty((size, size)), np.empty((size, size)), np.empty((size, size), np.int64)
    step = max(1, min(64, 4096 // max(cells * cells // 4, 1)))        # keep each block's distance table small
    for row in range(0, size, step):
        px = np.stack(np.meshgrid(coords[row:row + step], coords, indexing='ij'), -1).astype(np.float32)
        d = np.sqrt(((px[:, :, None, :] - copies[None, None]) ** 2).sum(-1)) * cells
        order = np.argpartition(d, 1, axis=2)[:, :, :2]
        da = np.take_along_axis(d, order[:, :, :1], 2)[..., 0]
        db = np.take_along_axis(d, order[:, :, 1:2], 2)[..., 0]
        swap = db < da
        f1[row:row + step], f2[row:row + step] = np.where(swap, db, da), np.where(swap, da, db)
        own[row:row + step] = owner_of[np.where(swap, order[:, :, 1], order[:, :, 0])]
    return f1, f2, own


def norm01(h):
    return (h - h.min()) / max(h.max() - h.min(), 1e-9)


def save(name, colour, height, relief_m, tile_m):
    """colour: linear RGB (h, w, 3); height 0..1; relief_m: the height's range in metres; tile_m: the tile's size."""
    colour = np.clip(colour, 0, 1)
    srgb = np.where(colour <= .0031308, colour * 12.92, 1.055 * colour ** (1 / 2.4) - .055)
    rgba = np.concatenate([srgb, height[..., None]], -1)
    Image.fromarray((np.clip(rgba, 0, 1) * 255).astype(np.uint8), 'RGBA').save(OUT / ('T_MN_%s_D.png' % name))
    relief = relief_m / (tile_m / SIZE)
    gx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * .5 * relief
    gy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * .5 * relief
    n = np.stack([-gx, gy, np.ones_like(gx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    Image.fromarray(((n * .5 + .5) * 255).astype(np.uint8), 'RGB').save(OUT / ('T_MN_%s_N.png' % name))
    print('wrote T_MN_%s_D/_N  mean colour %s' % (name, [round(float(c), 3) for c in colour.reshape(-1, 3).mean(0)]))


def rgb(r, g, b, like):
    return np.stack([np.full_like(like, r), np.full_like(like, g), np.full_like(like, b)], -1)


def ice():
    cloud = fbm(SIZE, 3, 5, 11)
    milk = np.clip(.5 + .9 * fbm(SIZE, 6, 4, 13), 0, 1)
    f1, f2, _own = voronoi(SIZE, 5, 17)
    warp = f2 - f1 + .12 * fbm(SIZE, 12, 3, 19)
    vein = np.exp(-(warp / .035) ** 2)                               # healed cracks: pale, a little raised
    g1, g2, _o = voronoi(SIZE, 2, 23)
    deep = np.exp(-((g2 - g1 + .08 * fbm(SIZE, 8, 3, 29)) / .02) ** 2)   # a few open fractures: dark, cut in
    bub = np.clip(fbm(SIZE, 128, 2, 31) - .42, 0, 1) * 5.0 * np.clip(.4 + fbm(SIZE, 5, 3, 37), 0, 1)
    grain = fbm(SIZE, 48, 3, 41)
    clear = rgb(.26, .36, .45, cloud)        # look pass 2026-11-26: grey-white ice, blue only faintly and in the fractures
    milky = rgb(.66, .72, .77, cloud)
    colour = clear * (1 - milk[..., None]) + milky * milk[..., None]
    colour = colour * (1 + .12 * cloud[..., None] + .04 * grain[..., None])
    colour = colour * (1 - vein[..., None] * .35) + rgb(.80, .84, .87, cloud) * vein[..., None] * .35
    colour = colour * (1 - deep[..., None] * .7) + rgb(.06, .13, .22, cloud) * deep[..., None] * .7
    colour = colour + bub[..., None] * .18
    height = norm01(.5 + .25 * cloud + .22 * vein - .9 * deep + .05 * grain + .05 * bub)
    save('Ice', colour, height, .04, 8.0)


def frost():
    """Wind-scoured packed frost (look pass 2026-11-26: the first version's regular sastrugi read as rippled sand):
    an uneven crust, low drifts with no direction a tile could repeat, a fine net of polygonal contraction cracks in
    patches, hoar grain."""
    drift = fbm(SIZE, 3, 5, 57)
    scour = fbm(SIZE, 7, 4, 51)
    grain = fbm(SIZE, 160, 2, 59)
    sparkle = np.clip(fbm(SIZE, 256, 1, 61) - .64, 0, 1) * 5.0
    crust = np.clip(fbm(SIZE, 10, 4, 63) - .1, 0, 1)
    f1, f2, _o = voronoi(SIZE, 7, 65)
    crack = np.exp(-((f2 - f1 + .05 * fbm(SIZE, 14, 3, 67)) / .018) ** 2) * np.clip(fbm(SIZE, 3, 3, 69) * 1.6 + .25, 0, 1)
    g1, g2, _o = voronoi(SIZE, 19, 71)
    fine = np.exp(-((g2 - g1) / .03) ** 2) * np.clip(fbm(SIZE, 5, 3, 73) * 1.5, 0, 1) * .5
    height = norm01(.45 * drift + .25 * scour + .05 * grain + .12 * crust - .35 * crack - .12 * fine)
    tone = .66 + .10 * height + .03 * grain - .10 * crack - .04 * fine
    blue = np.clip(1 - height * 1.3, 0, 1) * .35 + crack * .5
    colour = np.stack([tone * (1 - .16 * blue), tone * (1 - .06 * blue), tone * (1 + .03 * blue)], -1)
    colour = colour + sparkle[..., None] * .08
    save('Frost', colour, height, .035, 4.0)


def hull():
    n_u, n_v = 4, 3                                                   # four panels across (1 m), three down (1.33 m)
    yy, xx = np.meshgrid(np.arange(SIZE) / SIZE, np.arange(SIZE) / SIZE, indexing='ij')
    row = np.floor(yy * n_v).astype(int)
    xs = (xx + .5 * (row % 2) / n_u) % 1.0                            # a half-panel bond
    u, v = (xs * n_u) % 1.0, (yy * n_v) % 1.0
    du, dv = np.minimum(u, 1 - u) / n_u, np.minimum(v, 1 - v) / n_v
    edge = np.minimum(du, dv)
    seam = np.exp(-(edge / .0035) ** 2)
    lip = np.exp(-(edge / .012) ** 2) - seam
    owner = (np.floor(xs * n_u).astype(int) + 7 * row) % 23
    per = np.random.default_rng(71).uniform(-.045, .045, 23)[owner]
    # fasteners: a row inside every edge
    fu, fv = (u * 8) % 1.0, (v * 8) % 1.0
    near_edge = (np.minimum(u, 1 - u) < .09) | (np.minimum(v, 1 - v) < .07)
    dot = np.exp(-(((fu - .5) ** 2 + (fv - .5) ** 2) / .012)) * near_edge
    soot = np.clip(fbm(SIZE, 3, 5, 73) * 1.4 + .15, 0, 1) ** 1.6
    streak = np.clip(tiled_noise(SIZE, 48, 75)[:, :1].repeat(SIZE, 1).T * .0 + fbm(SIZE, 2, 3, 77), -1, 1)
    streaks = np.clip(tiled_noise(SIZE, 64, 79).mean(0, keepdims=True).repeat(SIZE, 0) * 3 + .3 * streak, 0, 1) * np.clip(1 - v * .6, 0, 1)
    f1, f2, _o = voronoi(SIZE, 14, 81)
    craze = np.exp(-((f2 - f1) / .03) ** 2) * np.clip(fbm(SIZE, 4, 3, 83) - .05, 0, 1) * 1.5           # heat crazing, in patches
    chip = np.clip(fbm(SIZE, 40, 3, 85) - .5, 0, 1) * 6.0 * np.clip(fbm(SIZE, 6, 2, 87) + .1, 0, 1)
    chip = np.clip(chip, 0, 1)
    grain = fbm(SIZE, 96, 2, 89)
    tone = .58 + per + .03 * grain - .1 * lip
    colour = np.stack([tone * 1.0, tone * .995, tone * .96], -1)
    burn = np.clip(soot * .75 + streaks * .25, 0, 1)
    colour = colour * (1 - burn[..., None] * .82) + rgb(.035, .030, .028, tone) * burn[..., None] * .82
    colour = colour * (1 - craze[..., None] * .35)
    colour = colour * (1 - chip[..., None]) + rgb(.09, .085, .08, tone) * chip[..., None]
    colour = colour * (1 - seam[..., None] * .9)
    colour = colour * (1 - dot[..., None] * .4) + rgb(.30, .30, .31, tone) * dot[..., None] * .4
    height = norm01(.6 - .9 * seam + .12 * lip + .1 * dot - .25 * chip - .06 * craze + .03 * grain)
    save('Hull', colour, height, .012, 4.0)


def deck():
    yy, xx = np.meshgrid(np.arange(SIZE) / SIZE, np.arange(SIZE) / SIZE, indexing='ij')
    n = 24                                                             # lozenges across
    a, b = (xx + yy) * n, (xx - yy) * n
    cell = (np.floor(a) + np.floor(b)) % 2
    fa, fb = a % 1.0 - .5, b % 1.0 - .5
    long_, short_ = np.where(cell > 0, fa, fb), np.where(cell > 0, fb, fa)
    loz = np.clip(1 - (np.abs(long_) / .42) ** 2 - (np.abs(short_) / .13) ** 2, 0, 1) ** .5              # raised bars, alternating
    px, py = (xx * 2) % 1.0, (yy * 2) % 1.0                           # four plates a tile (1.5 m each)
    seam = np.exp(-(np.minimum(np.minimum(px, 1 - px), np.minimum(py, 1 - py)) / .004) ** 2)
    wear = np.clip(.5 + 1.2 * fbm(SIZE, 3, 4, 91), 0, 1)
    grime = np.clip(fbm(SIZE, 8, 4, 93) + .2, 0, 1)
    grain = fbm(SIZE, 128, 2, 95)
    height = norm01(.3 + .6 * loz - .8 * seam + .02 * grain)
    base = .20 + .03 * grain
    bright = .46 * loz * wear
    low = (1 - loz) * grime * .1
    tone = base + bright - low
    colour = np.stack([tone * .98, tone * 1.0, tone * 1.04], -1)
    rust = np.clip(fbm(SIZE, 14, 3, 97) - .35, 0, 1) * 2.0 * (1 - loz)
    colour = colour * (1 - rust[..., None] * .5) + rgb(.16, .08, .04, tone) * rust[..., None] * .5
    colour = colour * (1 - seam[..., None] * .85)
    save('Deck', colour, height, .008, 3.0)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ice()
    frost()
    hull()
    deck()


if __name__ == '__main__':
    main()
