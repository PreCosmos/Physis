"""Ardent's own texture: the White Pan's salt crust (the scanned library has no salt), Art/Textures/Ardent/T_AD_Salt_D.png
(colour, its height in alpha, as the ground shader's layers want: kind 'DH') and T_AD_Salt_N.png (tangent-space normal).

A dry salt pan's crust: polygons a metre or so across, each a low dome, their edges pushed up into ridges a few
centimetres high where the crystals grew along the cracks, finer cracks and a dusting of grit between. Tileable: the
cells are laid on a torus, so the texture repeats without a seam (the shader tiles it every 6 m, MI_AD_Ground).

Run with the Kokoro venv's numpy:  PYTHONPATH=Saved/AudioTools/kokoro_venv/lib/python3.14/site-packages python3 Tools/build_physis_ardent_textures.py
then `ardent:textures` in the editor.
"""
import pathlib

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / 'Art/Textures/Ardent'
SIZE = 1024
CELLS = 7                         # about this many polygons across the tile (6 m: under a metre each)


def tiled_noise(size, freq, seed):
    """Smooth value noise that tiles: random values on a freq x freq torus, cubic-interpolated."""
    rng = np.random.default_rng(seed)
    grid = rng.uniform(-1, 1, (freq, freq))
    t = np.arange(size) / size * freq
    i = np.floor(t).astype(int)
    f = t - i
    f = f * f * (3 - 2 * f)
    a, b = i % freq, (i + 1) % freq
    rows = grid[a][:, None] * (1 - f)[:, None, None] + grid[b][:, None] * f[:, None, None]
    rows = rows[:, 0, :] if rows.ndim == 3 else rows
    out = rows[:, a] * (1 - f)[None, :] + rows[:, b] * f[None, :]
    return out


def fbm(size, base, octaves, seed):
    total, amp, norm = np.zeros((size, size)), 1.0, 0.0
    for k in range(octaves):
        total += amp * tiled_noise(size, base * 2 ** k, seed + k)
        norm += amp
        amp *= .5
    return total / norm


def voronoi(size, cells, seed):
    """(F1, F2, owner) on a torus: distances (in cell units) to the nearest and second-nearest point."""
    rng = np.random.default_rng(seed)
    n = cells * cells
    pts = (np.stack(np.meshgrid(np.arange(cells), np.arange(cells), indexing='ij'), -1).reshape(-1, 2) + rng.uniform(.15, .85, (n, 2))) / cells
    copies = np.concatenate([pts + np.array((dx, dy)) for dx in (-1, 0, 1) for dy in (-1, 0, 1)])
    owner_of = np.tile(np.arange(n), 9)
    coords = (np.arange(size) + .5) / size
    f1 = np.empty((size, size))
    f2 = np.empty((size, size))
    own = np.empty((size, size), np.int64)
    for row in range(0, size, 64):
        px = np.stack(np.meshgrid(coords[row:row + 64], coords, indexing='ij'), -1)
        d = np.sqrt(((px[:, :, None, :] - copies[None, None]) ** 2).sum(-1)) * cells
        order = np.argpartition(d, 1, axis=2)[:, :, :2]
        da = np.take_along_axis(d, order[:, :, :1], 2)[..., 0]
        db = np.take_along_axis(d, order[:, :, 1:2], 2)[..., 0]
        swap = db < da
        f1[row:row + 64] = np.where(swap, db, da)
        f2[row:row + 64] = np.where(swap, da, db)
        first = np.where(swap, order[:, :, 1], order[:, :, 0])
        own[row:row + 64] = owner_of[first]
    return f1, f2, own


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    warp = fbm(SIZE, 6, 3, 31) * .0
    f1, f2, own = voronoi(SIZE, CELLS, 7)
    edge = f2 - f1                                   # 0 on a polygon's border
    ridge = np.exp(-(edge / .06) ** 2)               # the crystal ridge along each crack
    crack = np.exp(-(edge / .012) ** 2)              # the crack's own dark line in the ridge's crest
    dome = np.clip(1 - f1 * 1.4, 0, 1) ** 1.5         # each polygon a low dome
    fine_f1, fine_f2, _ = voronoi(SIZE, CELLS * 4, 11)
    fine = np.exp(-((fine_f2 - fine_f1) / .05) ** 2)  # small cracks inside the polygons
    grit = fbm(SIZE, 64, 3, 41)
    blotch = fbm(SIZE, 4, 4, 43)
    height = .55 * ridge + .25 * dome - .35 * crack - .08 * fine + .06 * grit
    height = (height - height.min()) / (height.max() - height.min())
    tone = .86 + .07 * blotch + .03 * grit - .18 * crack - .05 * fine + .04 * ridge
    per_cell = np.random.default_rng(5).uniform(-.025, .025, CELLS * CELLS)[own]
    tone = tone + per_cell
    colour = np.stack([tone * .985, tone * .965, tone * .925], -1)
    colour = np.clip(colour, 0, 1)
    srgb = np.where(colour <= .0031308, colour * 12.92, 1.055 * colour ** (1 / 2.4) - .055)
    rgba = np.concatenate([srgb, height[..., None]], -1)
    Image.fromarray((np.clip(rgba, 0, 1) * 255).astype(np.uint8), 'RGBA').save(OUT / 'T_AD_Salt_D.png')
    # the normal map: the height's slopes (4 cm of relief across the tile's 6 m at 1024 px)
    relief = .045 / (6.0 / SIZE)
    gx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * .5 * relief
    gy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * .5 * relief
    n = np.stack([-gx, gy, np.ones_like(gx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    Image.fromarray(((n * .5 + .5) * 255).astype(np.uint8), 'RGB').save(OUT / 'T_AD_Salt_N.png')
    print('wrote', OUT / 'T_AD_Salt_D.png', OUT / 'T_AD_Salt_N.png', 'mean colour', [round(float(c), 3) for c in colour.reshape(-1, 3).mean(0)])


if __name__ == '__main__':
    main()
