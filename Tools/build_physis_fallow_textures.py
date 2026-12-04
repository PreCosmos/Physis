"""Fallow's own texture: civic paving (the scanned library has none), Art/Textures/Fallow/T_FA_Flag_D.png (colour, its
height in alpha, as the ground shader's layers want: kind 'DH') and T_FA_Flag_N.png (tangent-space normal).

Many-sided limestone flags a metre or so across, laid tight eleven springs ago and not swept since: each flag flat with
a worn, rounded edge and its own warm tone, the joints dark and gone green with moss, lichen blotches and fine pits
across the faces. Tileable: the flags are laid on a torus, so the texture repeats without a seam (the shader tiles it
every 6 m: MI_FA_Ground's paving layer, on the Lido, the Bowl, the Close and the squares).

Run with the Kokoro venv's numpy:  PYTHONPATH=Saved/AudioTools/kokoro_venv/lib/python3.14/site-packages python3 Tools/build_physis_fallow_textures.py
then `fallow:textures` in the editor.
"""
import pathlib

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / 'Art/Textures/Fallow'
SIZE = 1024
CELLS = 6                         # about this many slabs across the tile (6 m: a metre each)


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
    f1, f2, own = voronoi(SIZE, CELLS, 7)
    edge = f2 - f1                                   # 0 on a slab's border
    joint = np.exp(-(edge / .022) ** 2)              # the joint's dark line
    worn = 1 - np.exp(-(edge / .09) ** 2)            # the slab's face, rounding off toward its edge
    grit = fbm(SIZE, 64, 3, 41)
    scratch = fbm(SIZE, 24, 4, 47)
    blotch = fbm(SIZE, 4, 4, 43)
    pits = np.clip(fbm(SIZE, 96, 2, 53) - .35, 0, 1) * 3.0
    height = .8 * worn - .9 * joint + .05 * grit - .08 * pits
    height = (height - height.min()) / (height.max() - height.min())
    per_slab = np.random.default_rng(5).uniform(-.05, .05, CELLS * CELLS)[own]
    tone = .50 + .05 * blotch + .025 * grit + .03 * scratch - .26 * joint - .04 * pits + per_slab
    warm = np.random.default_rng(6).uniform(-.012, .012, CELLS * CELLS)[own]
    colour = np.stack([tone * (1.03 + warm), tone * 1.0, tone * (.92 - warm)], -1)
    # moss in the joints and creeping a little way onto the flags; lichen in blotches
    mossy = np.clip(np.exp(-(edge / .05) ** 2) * (.6 + .8 * fbm(SIZE, 8, 3, 61)), 0, 1)
    lichen = np.clip(fbm(SIZE, 12, 4, 67) - .28, 0, 1) * 1.6 * (1 - joint)
    green = np.stack([np.full_like(tone, .10), np.full_like(tone, .17), np.full_like(tone, .05)], -1) * (.8 + .4 * grit)[..., None]
    pale = np.stack([tone * 1.02, tone * 1.06, tone * .9], -1)
    colour = colour * (1 - mossy[..., None]) + green * mossy[..., None]
    colour = colour * (1 - .35 * lichen[..., None]) + pale * .35 * lichen[..., None]
    colour = np.clip(colour, 0, 1)
    srgb = np.where(colour <= .0031308, colour * 12.92, 1.055 * colour ** (1 / 2.4) - .055)
    rgba = np.concatenate([srgb, height[..., None]], -1)
    Image.fromarray((np.clip(rgba, 0, 1) * 255).astype(np.uint8), 'RGBA').save(OUT / 'T_FA_Flag_D.png')
    # the normal map: the height's slopes (2.5 cm of relief across the tile's 6 m at 1024 px)
    relief = .025 / (6.0 / SIZE)
    gx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * .5 * relief
    gy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * .5 * relief
    n = np.stack([-gx, gy, np.ones_like(gx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    Image.fromarray(((n * .5 + .5) * 255).astype(np.uint8), 'RGB').save(OUT / 'T_FA_Flag_N.png')
    print('wrote', OUT / 'T_FA_Flag_D.png', OUT / 'T_FA_Flag_N.png', 'mean colour', [round(float(c), 3) for c in colour.reshape(-1, 3).mean(0)])


if __name__ == '__main__':
    main()
