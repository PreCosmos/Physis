"""The land of Asteria (level 9, Arche): the height grid, the terrain tiles, the Moon Pools' sheet, the night sky's dome
and the scatter.

The basin floor rises gently north (plan.rise_z): about 30 m at the Moon Gate, 62 m at the Orrery's court. All round it
the crater's rim climbs in ridged cliffs beyond the walkable oval. The Rift crosses the basin at x -150 from wall to
wall, 26 m across and 22 m deep, with a ramp up its south wall for whoever falls in. The Moon Pools step down toward
the west rim in four pools; the far one is deep, with the island where Ithe stands. The Watch Rock rises 12 m in the
north-east with sheer sides (the Sky Stair, sundered, is the way up). Roads and pads are levelled.

Terrain vertices carry the ground's albedo (linear RGB): grey dust on the flats, pale flagstone on the roads, dark
basalt where it is steep, a deep violet stain where the Shroud lies heaviest. The material lays a scanned rock over it
(physis_asteria_tools: MI_AS_Ground), so the colour is the tint and the scan the detail.

Scatter rows are [x, y, z (cm), pitch, yaw, roll, sx, sy, sz], keyed by mesh name, ready for the level build's
instanced actors.
"""
import functools
import json
import math
from pathlib import Path

from kit import *  # noqa: F401,F403
import physis_asteria_plan as plan

HALF_X, HALF_Y, CELL = plan.HALF_X, plan.HALF_Y, plan.CELL
NX, NY = int(round(2 * HALF_X / CELL)) + 1, int(round(2 * HALF_Y / CELL)) + 1
TILE_X, TILE_Y = (NX - 1) // plan.TILES_X, (NY - 1) // plan.TILES_Y
SEED = 9109
DEEP_POOL = 3            # the far pool: deep, with the island


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def sample(grid, x, y):
    """Bilinear sample of a (NX, NY) field at metres (arrays allowed)."""
    fx, fy = (np.asarray(x, np.float64) + HALF_X) / CELL, (np.asarray(y, np.float64) + HALF_Y) / CELL
    i, j = np.clip(np.floor(fx).astype(int), 0, NX - 2), np.clip(np.floor(fy).astype(int), 0, NY - 2)
    u, v = np.clip(fx - i, 0, 1), np.clip(fy - j, 0, 1)
    return grid[i, j] * (1 - u) * (1 - v) + grid[i + 1, j] * u * (1 - v) + grid[i, j + 1] * (1 - u) * v + grid[i + 1, j + 1] * u * v


def nz(x, y, seed, octaves, scale):
    f = fbm(x, y, seed, octaves, scale)
    return np.clip((f - f.mean()) / (2.5 * f.std() + 1e-9), -1.0, 1.0)


def _segment_distance(X, Y, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = np.clip(((X - ax) * dx + (Y - ay) * dy) / max(dx * dx + dy * dy, 1e-9), 0.0, 1.0)
    return np.hypot(X - (ax + t * dx), Y - (ay + t * dy))


def _pool_local(X, Y, pool):
    px, py, hx, hy, _, yaw = pool
    a = math.radians(yaw)
    lx = (X - px) * math.cos(a) + (Y - py) * math.sin(a)
    ly = -(X - px) * math.sin(a) + (Y - py) * math.cos(a)
    return np.maximum(np.abs(lx) / hx, np.abs(ly) / hy)      # 1 on the pool's rim


def _shape():
    xs, ys = np.linspace(-HALF_X, HALF_X, NX), np.linspace(-HALF_Y, HALF_Y, NY)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    t = np.clip((X - plan.SOUTH_X) / (plan.NORTH_X - plan.SOUTH_X), 0.0, 1.0)
    base = plan.SOUTH_Z + (plan.NORTH_Z - plan.SOUTH_Z) * (t * t * (3 - 2 * t) * .55 + t * .45)
    # Streets and pads: how far each point is from the nearest, and how wide that one is.
    path_d, path_half, road = np.full(X.shape, np.inf), np.zeros(X.shape), np.zeros(X.shape, bool)
    for ax, ay, bx, by, half, kind in plan.path_segments():
        d = _segment_distance(X, Y, ax, ay, bx, by)
        nearer = d - half < path_d - path_half
        path_d, path_half = np.where(nearer, d, path_d), np.where(nearer, half, path_half)
        road = np.where(nearer, kind != 'trail', road)
    pad = np.zeros(X.shape)
    for px, py, radius, _ in plan.PADS:
        pad = np.maximum(pad, 1 - sstep(radius, radius + 8.0, np.hypot(X - px, Y - py)))
    level = np.maximum(1 - sstep(path_half, path_half + 6.0, path_d), pad)
    swell = 1.4 * nz(X, Y, SEED, 4, 1 / 160.0) + .35 * nz(X, Y, SEED + 7, 4, 1 / 26.0)
    H = base + swell * (1 - level)
    # The Moon Pools: each a sunk basin with a flat floor under its own water; the far one deep, with the island.
    pool_m = np.full(X.shape, 9.0)
    for k, pool in enumerate(plan.POOLS):
        m = _pool_local(X, Y, pool)
        surface = plan.pool_surface(k)
        floor = surface - (6.0 if k == DEEP_POOL else 1.4)
        dish = 1 - sstep(.92, 1.18, m)
        H = np.minimum(H, H * (1 - dish) + floor * dish)
        apron = (1 - sstep(1.0, 2.2, m)) * (1 - dish)
        H = H * (1 - apron) + np.minimum(H, surface + .5) * apron
        pool_m = np.minimum(pool_m, m)
    # The island in the far pool: a steep-sided pillar of rock 1 m above the water, so nobody climbs it from the bed.
    ix, iy = plan.ISLAND
    d = np.hypot(X - ix, Y - iy)
    isle = 1 - sstep(plan.ISLAND_RADIUS, plan.ISLAND_RADIUS + 1.2, d)
    H = np.maximum(H, H * (1 - isle) + (plan.pool_surface(DEEP_POOL) + 1.0 + .2 * nz(X, Y, SEED + 19, 3, 1 / 6.0)) * isle)
    # The Watch Rock: a flat top with sheer sides; the Sky Stair's band down its south-west face is cut to the stair's
    # slope (the stair, once rewoven, rests on it), with a level pad at its foot.
    rx, ry, rr, rh = plan.ROCK
    d = np.hypot(X - rx, Y - ry)
    rock = 1 - sstep(rr, rr + 4.5, d)
    H = np.maximum(H, H * (1 - rock) + plan.ROCK_TOP * rock + .6 * nz(X, Y, SEED + 13, 3, 1 / 12.0) * rock * sstep(rr - 3, rr + 4, d))
    b = math.radians(plan.STAIR_BEARING)
    ux, uy = math.cos(b), math.sin(b)
    out = (X - rx) * ux + (Y - ry) * uy                        # metres out from the rock's centre along the stair
    side = np.abs(-(X - rx) * uy + (Y - ry) * ux)
    stair_band = (1 - sstep(4.6, 6.0, side)) * (out > rr - 2.0) * (out < rr + 26.0)
    slope_z = plan.ROCK_TOP - (out - (rr - 1.0)) * plan.RISER / 18.0 - .35
    cut = np.clip(slope_z, plan.STAIR_Z - .05, plan.ROCK_TOP)
    H = np.where(stair_band > 0, np.minimum(H, H * (1 - stair_band) + cut * stair_band), H)
    foot = 1 - sstep(5.0, 9.0, np.hypot(X - plan.STAIR_FOOT[0], Y - plan.STAIR_FOOT[1]))
    H = H * (1 - foot) + (plan.STAIR_Z - .05) * foot
    # The Rift: a crack 26 m across from wall to wall, its floor RIFT_DEPTH under the rims.
    rift_x = plan.RIFT_X + plan.RIFT_WAVE * np.sin(Y / plan.RIFT_PERIOD + .6)
    rift_d = np.abs(X - rift_x)
    bed = base - plan.RIFT_DEPTH + .5 * nz(X, Y, SEED + 3, 3, 1 / 18.0)
    cut = 1 - sstep(plan.RIFT_FLOOR, plan.RIFT_RIM, rift_d)
    H = H * (1 - cut) + bed * cut
    # The ramp: whoever falls into the Rift walks out up a cut in its south wall (it leads only south).
    along = (rift_x - plan.RIFT_FLOOR) - X
    band = 1 - sstep(3.5, 5.5, np.abs(Y - plan.RIFT_RAMP_Y))
    ramp = (base - plan.RIFT_DEPTH) + .4 + np.clip(along, 0, None) * math.tan(math.radians(20.0))
    slip = band * (along > -1.0) * (along < 80.0)
    H = np.where(slip > 0, np.minimum(H, H * (1 - band) + ramp * band), H)
    # The crater's rim: beyond the walkable oval the land climbs on every side in ridged cliffs.
    rim = np.hypot(X / plan.RIM[0], Y / plan.RIM[1])
    climb = sstep(plan.RIM_START, plan.RIM_END, rim)
    ridges = 1 - np.abs(nz(X, Y, SEED + 11, 5, 1 / 80.0))
    H = H + plan.RIM_RISE * climb ** 1.4 * (.7 + .5 * ridges) + 30.0 * sstep(1.05, 1.6, rim)
    gx, gy = np.gradient(H, CELL)
    scar = np.zeros(X.shape)
    for qx, qy, radius in plan.SCAR:
        scar = np.maximum(scar, np.clip(1 - np.hypot(X - qx, Y - qy) / radius, 0, 1))
    return {'X': X, 'Y': Y, 'H': H.astype(np.float32), 'slope': np.hypot(gx, gy), 'path_d': path_d, 'path_half': path_half, 'road': road,
            'pad': pad, 'rim': rim, 'scar': scar, 'pool': pool_m, 'rock': rock, 'rift_d': rift_d, 'isle': isle, 'stair': stair_band}


@functools.lru_cache(maxsize=1)
def grid():
    return _shape()


def height_at(x, y):
    return sample(grid()['H'].astype(np.float64), x, y)


def albedo():
    """(NX, NY, 3) linear colours of the ground."""
    G = grid()
    X, Y = G['X'], G['Y']
    tone_ = 1.0 + .12 * nz(X, Y, SEED + 21, 4, 1 / 40.0)
    c = np.array(DUST_NIGHT[:3]) * tone_[..., None]
    turf = sstep(.3, .7, .5 + .5 * nz(X, Y, SEED + 25, 3, 1 / 70.0))[..., None] * .4
    c = c * (1 - turf) + np.array(MOSS_NIGHT[:3]) * turf
    paved = (1 - sstep(G['path_half'] - .5, G['path_half'] + 1.5, G['path_d'])) * np.where(G['road'], 1.0, .45)
    c = c * (1 - paved[..., None]) + np.array(STONE_MOON[:3]) * .8 * paved[..., None]
    scar = (G['scar'] * (.78 + .22 * nz(X, Y, SEED + 31, 3, 1 / 18.0)))[..., None] * .55
    c = c * (1 - scar) + np.array((.10, .05, .16)) * scar
    rock = sstep(.7, 1.2, G['slope'])[..., None]
    c = c * (1 - rock) + np.array(ROCK_NIGHT[:3]) * 1.6 * rock
    wet = (1 - sstep(.98, 1.25, G['pool']))[..., None] * .55
    c = c * (1 - wet) + np.array((.06, .065, .08)) * wet
    deep = (1 - sstep(plan.RIFT_FLOOR, plan.RIFT_RIM + 2.0, G['rift_d']))[..., None] * .6
    c = c * (1 - deep) + np.array(ROCK_BLUE[:3]) * deep
    return np.clip(c, 0.0, .9)


@functools.lru_cache(maxsize=1)
def vertex_normals():
    gx, gy = np.gradient(grid()['H'].astype(np.float64), CELL)
    n = np.stack([-gx, -gy, np.ones_like(gx)], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def _grid_faces(mx, my):
    idx = np.arange(mx * my).reshape(mx, my)
    a, b, c, d = idx[:-1, :-1].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel(), idx[:-1, 1:].ravel()
    return np.stack([a, b, c, d], 1).tolist()      # counter-clockwise seen from above


@functools.lru_cache(maxsize=1)
def _albedo():
    return albedo()


def terrain_tile(k):
    """SM_YT_Terrain_<i>_<j> (k = i * TILES_Y + j): one 320 m tile in world metres; neighbours share their edge rows."""
    i, j = divmod(k, plan.TILES_Y)
    G = grid()
    xs, ys = slice(i * TILE_X, (i + 1) * TILE_X + 1), slice(j * TILE_Y, (j + 1) * TILE_Y + 1)
    px, py, ph = G['X'][xs, ys], G['Y'][xs, ys], G['H'][xs, ys].astype(np.float64)
    colour = np.concatenate([_albedo()[xs, ys].reshape(-1, 3), np.ones((px.size, 1))], 1)
    p = Part('SM_YT_Terrain_%d_%d' % (i, j), (GROUND,))
    p.add(np.stack([px.ravel(), py.ravel(), ph.ravel()], 1), _grid_faces(*px.shape), colour, 0, True)
    p.normals = vertex_normals()[xs, ys].reshape(-1, 3)
    return p


def pool():
    """SM_YT_Pool: a unit sheet of water 2 m by 2 m, gridded, at z 0; the level stretches one over each pool."""
    p = Part('SM_YT_Pool', (WATER,))
    xs = np.linspace(-1.0, 1.0, 9)
    gx, gy = np.meshgrid(xs, xs, indexing='ij')
    p.add(np.stack([gx.ravel(), gy.ravel(), np.zeros(gx.size)], 1), _grid_faces(*gx.shape), col(.10, .11, .14), 0, True)
    return p


def sky():
    """SM_YT_Sky: the night sky's dome, a sphere 1 m in radius seen from inside (faces wound inward), gridded finely
    enough that the stars' material can work per pixel. The level scales it to 30 km round the basin; its material
    (M_AS_Sky) draws the moon, the stars and the Shroud's veil from the view direction alone."""
    p = Part('SM_YT_Sky', (GLOW,))
    rings, sides = 48, 96
    v, faces = [(0.0, 0.0, 1.0)], []
    for i in range(1, rings):
        th = math.pi * i / rings
        for j in range(sides):
            ph = math.tau * j / sides
            v.append((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
    v.append((0.0, 0.0, -1.0))
    ring = lambda i, j: 1 + (i - 1) * sides + j % sides
    for j in range(sides):
        faces.append([0, ring(1, j), ring(1, j + 1)][::-1])      # the zenith's fan, wound inward
    for i in range(1, rings - 1):
        for j in range(sides):
            faces.append([ring(i, j), ring(i, j + 1), ring(i + 1, j + 1), ring(i + 1, j)])       # wound inward (seen from the middle)
    for j in range(sides):
        faces.append([len(v) - 1, ring(rings - 1, j + 1), ring(rings - 1, j)][::-1])
    p.add(np.array(v, np.float64), faces, GLOW_STAR, 0, True)
    p.normals = (-np.array(v, np.float64)).tolist()
    return p


# ---------------------------------------------------------------- scatter

def _row(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, scale=1.0):
    s = scale if isinstance(scale, (tuple, list)) else (scale, scale, scale)
    return [round(float(x) * 100, 1), round(float(y) * 100, 1), round(float(z) * 100, 1), round(float(pitch), 2), round(float(yaw), 2),
            round(float(roll), 2), round(float(s[0]), 3), round(float(s[1]), 3), round(float(s[2]), 3)]


def _clear(G):
    X, Y = G['X'], G['Y']
    keep = np.zeros(X.shape, bool)
    for x, y, radius in plan.KEEP_CLEAR:
        keep |= np.hypot(X - x, Y - y) < radius
    return keep


# The city's houses (mesh, half depth along x, half width along y): Kathodos's, standing with their fronts (+x) to the
# street.
HOUSES = (('SM_AN_House0', 4.0, 3.5), ('SM_AN_House1', 3.0, 3.0))


def layout():
    G = grid()
    H = G['H'].astype(np.float64)
    rng = np.random.default_rng(SEED)
    keep = _clear(G)
    walk = (G['rim'] < .9) & (G['rift_d'] > plan.RIFT_RIM + 4.0)
    busy = keep | (G['path_d'] < G['path_half'] + 2.5) | (G['pool'] < 1.3) | (G['rock'] > .02) | (G['stair'] > 0)
    rows = {}
    taken = []

    def pick(mask, x, y):
        return sample(mask.astype(np.float64), x, y) > .5

    def free(x, y, r):
        return all(math.hypot(x - tx, y - ty) > r + tr for tx, ty, tr in taken)

    def blocked(x, y, pad):
        return bool(keep[int(round((x + HALF_X) / CELL)) % NX, int(round((y + HALF_Y) / CELL)) % NY]) or plan.in_rift(x, y, pad + 3.0) or \
            plan.in_pool(x, y, pad) or plan.on_rock(x, y, pad) or plan.rim(x, y) > .9

    def candidates(cell, x0=-HALF_X + 8, x1=HALF_X - 8, y0=-HALF_Y + 8, y1=HALF_Y - 8):
        xs, ys = np.arange(x0, x1, cell), np.arange(y0, y1, cell)
        gx, gy = np.meshgrid(xs, ys, indexing='ij')
        return (gx + rng.uniform(.1, .9, gx.shape) * cell).ravel(), (gy + rng.uniform(.1, .9, gy.shape) * cell).ravel()

    def put(name, x, y, scale, sink=0.0, yaw=None, tilt=0.0):
        z = sample(H, x, y) - sink
        out = rows.setdefault(name, [])
        for k in range(len(x)):
            out.append(_row(x[k], y[k], z[k] if np.ndim(z) else z, rng.uniform(0, 360) if yaw is None else yaw[k], rng.uniform(-tilt, tilt),
                            rng.uniform(-tilt, tilt), scale[k] if np.ndim(scale) else scale))

    # The city: houses along both sides of every road, fronts to the street, gaps between them.
    for name, kind, half, points in plan.PATHS:
        if kind != 'road' or name == 'Night Road':
            continue
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            length = math.hypot(bx - ax, by - ay)
            ux, uy = (bx - ax) / length, (by - ay) / length
            for side in (-1, 1):
                d = 6.0
                while d < length - 6.0:
                    mesh, hx, hy = HOUSES[rng.integers(0, len(HOUSES))]
                    d += hy
                    off = half + 4.0 + hx
                    x_, y_ = ax + ux * d - uy * side * off, ay + uy * d + ux * side * off
                    face = math.degrees(math.atan2(-ux * side, uy * side))
                    if not blocked(x_, y_, hx + 2.0) and free(x_, y_, max(hx, hy)) and rng.uniform() < .62:
                        ground = min(float(sample(H, x_ - hx * .7, y_)), float(sample(H, x_ + hx * .7, y_)), float(sample(H, x_, y_ - hy * .7)),
                                     float(sample(H, x_, y_ + hy * .7)))
                        rows.setdefault(mesh, []).append(_row(x_, y_, ground - .4, face))
                        taken.append((x_, y_, max(hx, hy) * .95))
                    d += hy + (rng.uniform(5.0, 12.0) if rng.uniform() < .35 else 1.0)
    # Columns and lanterns along the roads: the Night Road keeps its whole avenue, the rest is broken here and there.
    for name, kind, half, points in plan.PATHS:
        if kind != 'road':
            continue
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            length = math.hypot(bx - ax, by - ay)
            ux, uy = (bx - ax) / length, (by - ay) / length
            for k in range(int(length // 20.0)):
                d = 10.0 + k * 20.0
                for side in (-1, 1):
                    x_, y_ = ax + ux * d - uy * side * (half + 2.6), ay + uy * d + ux * side * (half + 2.6)
                    if blocked(x_, y_, 1.0) or not free(x_, y_, .8):
                        continue
                    whole = name == 'Night Road' or rng.uniform() < .45
                    put('SM_AN_Column' if whole else 'SM_AN_ColumnBroken', np.array([x_]), np.array([y_]), 1.0, sink=.2,
                        yaw=np.array([math.degrees(math.atan2(uy, ux))]))
                    taken.append((x_, y_, 1.0))
                if k % 2 == 0:
                    side = 1 if (k // 2) % 2 else -1
                    x_, y_ = ax + ux * (d + 10) - uy * side * (half + 1.2), ay + uy * (d + 10) + ux * side * (half + 1.2)
                    if d + 10 < length and not blocked(x_, y_, 1.0) and free(x_, y_, .5):
                        put('SM_AN_Lantern', np.array([x_]), np.array([y_]), 1.0, sink=.05, yaw=np.array([0.0]))
    # Crystals in clumps over the open ground, thickest round the Galleries and the Watch Rock; great crystals here
    # and there as landmarks (they catch the moon).
    x, y = candidates(6.0)
    clumps = rng.uniform((-HALF_X + 40, -HALF_Y + 60), (HALF_X - 40, HALF_Y - 30), (70, 2))
    near = np.min(np.hypot(x[:, None] - clumps[None, :, 0], y[:, None] - clumps[None, :, 1]), 1)
    rockside = np.clip(1 - np.abs(np.hypot(x - plan.ROCK[0], y - plan.ROCK[1]) - plan.ROCK[2] - 12.0) / 12.0, 0, 1)
    chance = .05 + .7 * np.exp(-(near / 10.0) ** 2) + .5 * rockside
    ok = pick(walk & ~busy, x, y) & (rng.uniform(0, 1, len(x)) < chance) & (sample(G['slope'], x, y) < .5)
    ok &= np.array([free(a, b, 1.2) for a, b in zip(x, y)], bool)
    x, y = x[ok], y[ok]
    kind = rng.choice(3, len(x), p=(.5, .33, .17))
    for k in range(3):
        sel = kind == k
        put('SM_AV_Crystal%d' % k, x[sel], y[sel], rng.uniform(.9, 1.6, sel.sum()), sink=.15, tilt=7.0)
    great = [(gx, gy) for gx, gy in clumps[::4] if pick(walk & ~busy, np.array([gx]), np.array([gy]))[0]]
    if great:
        put('SM_AV_CrystalGreat', np.array([g[0] for g in great]), np.array([g[1] for g in great]), rng.uniform(.8, 1.2, len(great)), sink=.6, tilt=5.0)
    # Boulders and stones (scanned), most toward the rim.
    x, y = candidates(11.0)
    ok = pick(walk & ~busy, x, y) & (rng.uniform(0, 1, len(x)) < .12 + .3 * np.clip((sample(G['rim'], x, y) - .7) / .2, 0, 1))
    ok &= np.array([free(a, b, 1.0) for a, b in zip(x, y)], bool)
    x, y = x[ok], y[ok]
    big = rng.uniform(0, 1, len(x)) < .3
    put('SM_GS_Boulder', x[big], y[big], rng.uniform(.8, 2.0, big.sum()), sink=.35, tilt=10.0)
    put('SM_GS_Stone', x[~big], y[~big], rng.uniform(1.0, 2.8, (~big).sum()), sink=.1, tilt=14.0)
    # Night grass on the open ground, thick round the pools.
    x, y = candidates(3.0)
    reeds = np.clip(1 - (sample(G['pool'], x, y) - 1.3) / 1.2, 0, 1)
    ok = pick(walk & ~busy | (G['pool'] < 2.4) & (G['pool'] > 1.25), x, y) & \
        (rng.uniform(0, 1, len(x)) < .22 * (.8 + .8 * nz(x, y, SEED + 41, 3, 1 / 45.0)) + .7 * reeds) & (sample(G['slope'], x, y) < .45)
    put('SM_GV_Grass', x[ok], y[ok], rng.uniform(.7, 1.3, ok.sum()) * (1 + reeds[ok] * .6), sink=.02)
    return dict(sorted(rows.items()))


def write_height(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    meta = {'half_x': HALF_X, 'half_y': HALF_Y, 'cell': CELL, 'nx': NX, 'ny': NY, 'water': plan.WATER,
            'regions': {k: list(v) for k, v in plan.REGIONS.items()}}
    (out / 'height.json').write_text(json.dumps(meta, indent=1))
    (out / 'height.bin').write_bytes(np.ascontiguousarray(grid()['H'], dtype='<f4').tobytes())
    return meta


def write_scatter(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rows = layout()
    (out / 'scatter.json').write_text(json.dumps(rows, separators=(',', ':')))
    return rows


def report(rows=None, out=print):
    G = grid()
    H = G['H'].astype(np.float64)
    out('land %d x %d, heights %.1f to %.1f m' % (NX, NY, H.min(), H.max()))
    for name in ('GATE', 'HOUSE', 'MARKET', 'POOLS_STILL', 'ISLAND', 'GALLERY_STILL', 'COURT', 'ROCK_STILL', 'STAIR_FOOT', 'STAIR_AT', 'HOLLIN',
                 'ROAD_STILL', 'COURT_GATE', 'ORRERY', 'CAEDRA', 'TOWER', 'HALL', 'SEALED_SIT', 'SEALED_LINK', 'BRIDGE_SOUTH', 'BRIDGE_NORTH'):
        x, y = getattr(plan, name)[:2]
        out('  %-14s (%7.1f, %7.1f) z %6.1f' % (name, x, y, float(height_at(x, y))))
    for k, (x, y, *_r) in enumerate(plan.POOLS):
        out('  pool %d        (%7.1f, %7.1f) z %6.1f, water %6.1f' % (k, x, y, float(height_at(x, y)), plan.pool_surface(k)))
    out('  rift floor at the bridge z %.1f, ramp foot z %.1f' % (float(height_at(plan.rift_x(plan.RIFT_CROSS_Y), plan.RIFT_CROSS_Y)),
                                                                 float(height_at(plan.rift_x(plan.RIFT_RAMP_Y) - 10.0, plan.RIFT_RAMP_Y))))
    if rows is not None:
        out('scatter: ' + ', '.join('%s %d' % (k, len(v)) for k, v in rows.items()))


MESHES = [terrain_tile, pool, sky]
VARIANTS = {terrain_tile: plan.TILES_X * plan.TILES_Y}
_TILE = {'size': (2 * HALF_X / plan.TILES_X, 2 * HALF_Y / plan.TILES_Y, 0), 'tol': .01, 'pivot': 'any'}
CONTRACT = {'SM_YT_Terrain_%d_%d' % (i, j): _TILE for i in range(plan.TILES_X) for j in range(plan.TILES_Y)}
CONTRACT['SM_YT_Pool'] = {'pivot': 'any'}
CONTRACT['SM_YT_Sky'] = {'pivot': 'any'}
