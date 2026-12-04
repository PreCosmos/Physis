"""The land of the Threshold (level 10): the height grid, the terrain tiles, the sky's dome and the scatter.

The crater floor rises gently north (plan.rise_z): about 30 m at the Landing, 52 m at the Observatory's court. All
round it the crater's rim climbs in ridged cliffs beyond the walkable oval. The floor is an airless moon's: grey
regolith pitted with small impact craters, each a bowl with a raised rim and a ring of paler ejecta, and six large
ones in the open ground. The Cut crosses the crater at x -150 from wall to wall, 26 m across and 22 m deep, its floor
fused to dark glass, with a ramp up its south wall for whoever falls in. The Mast's rock rises 12 m in the north-east
with sheer sides; a level band runs up to its south-west face for the past stair. Roads, pads and the two docks'
landing pads are levelled.

Terrain vertices carry the ground's albedo (linear RGB): grey regolith, pale plates on the station's roads, scorched
where the two lines have faced each other, dark rock where it is steep, fused glass in the Cut. The material lays a
scanned rock over it (physis_threshold_tools: MI_TH_Ground), so the colour is the tint and the scan the detail.

Scatter rows are [x, y, z (cm), pitch, yaw, roll, sx, sy, sz], keyed by mesh name, ready for the level build's
instanced actors.
"""
import functools
import json
import math
from pathlib import Path

from kit import *  # noqa: F401,F403
import physis_threshold_plan as plan

HALF_X, HALF_Y, CELL = plan.HALF_X, plan.HALF_Y, plan.CELL
NX, NY = int(round(2 * HALF_X / CELL)) + 1, int(round(2 * HALF_Y / CELL)) + 1
TILE_X, TILE_Y = (NX - 1) // plan.TILES_X, (NY - 1) // plan.TILES_Y
SEED = 1010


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


def _clear_of_set_pieces(x, y, r):
    """True when a crater of radius r at (x, y) keeps off the paths, pads, set pieces, the Cut, the rock and the rim."""
    if plan.rim(x, y) > .86 or plan.in_cut(x, y, r + 6.0) or plan.on_rock(x, y, r + 6.0) or plan.on_pad(x, y, r + 14.0):
        return False
    if any(math.hypot(x - kx, y - ky) < kr + r + 4.0 for kx, ky, kr in plan.KEEP_CLEAR):
        return False
    for ax, ay, bx, by, half, _kind in plan.path_segments():
        dx, dy = bx - ax, by - ay
        t = min(max(((x - ax) * dx + (y - ay) * dy) / max(dx * dx + dy * dy, 1e-9), 0.0), 1.0)
        if math.hypot(x - (ax + t * dx), y - (ay + t * dy)) < half + r + 4.0:
            return False
    return True


@functools.lru_cache(maxsize=1)
def craters():
    """(x, y, radius, depth) of every crater: the great ones of the plan, then small ones seeded in the open ground."""
    rng = np.random.default_rng(SEED + 5)
    out = [c for c in plan.GREAT_CRATERS if _clear_of_set_pieces(c[0], c[1], c[2] * .6)]
    tries = 0
    while len(out) < 150 and tries < 6000:
        tries += 1
        r = float(np.exp(rng.uniform(math.log(1.6), math.log(11.0))))
        x, y = float(rng.uniform(-HALF_X + 30, HALF_X - 30)), float(rng.uniform(-HALF_Y + 30, HALF_Y - 30))
        if not _clear_of_set_pieces(x, y, r):
            continue
        if any(math.hypot(x - cx, y - cy) < (r + cr) * .8 for cx, cy, cr, _ in out):
            continue
        out.append((x, y, r, r * rng.uniform(.14, .22)))
    return tuple(out)


def _shape():
    xs, ys = np.linspace(-HALF_X, HALF_X, NX), np.linspace(-HALF_Y, HALF_Y, NY)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    t = np.clip((X - plan.SOUTH_X) / (plan.NORTH_X - plan.SOUTH_X), 0.0, 1.0)
    base = plan.SOUTH_Z + (plan.NORTH_Z - plan.SOUTH_Z) * (t * t * (3 - 2 * t) * .55 + t * .45)
    # Roads and pads: how far each point is from the nearest, and how wide that one is.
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
    swell = 1.2 * nz(X, Y, SEED, 4, 1 / 160.0) + .3 * nz(X, Y, SEED + 7, 4, 1 / 26.0)
    H = base + swell * (1 - level)
    # Pads with a fixed height are true planes (the gantries and their stairs).
    for px, py, radius, height in plan.PADS:
        if height is not None:
            flat = 1 - sstep(radius, radius + 10.0, np.hypot(X - px, Y - py))
            H = H * (1 - flat) + height * flat
    # The craters: a bowl with a raised rim and a gentle skirt, kept off whatever is levelled.
    crater = np.zeros(X.shape)
    ejecta = np.zeros(X.shape)
    for cx, cy, r, depth in craters():
        reach = r * 2.2
        i0, i1 = max(0, int((cx - reach + HALF_X) / CELL)), min(NX, int((cx + reach + HALF_X) / CELL) + 2)
        j0, j1 = max(0, int((cy - reach + HALF_Y) / CELL)), min(NY, int((cy + reach + HALF_Y) / CELL) + 2)
        if i0 >= i1 or j0 >= j1:
            continue
        d = np.hypot(X[i0:i1, j0:j1] - cx, Y[i0:i1, j0:j1] - cy) / r
        bowl = np.where(d < 1.0, depth * (d * d - 1.0), 0.0)
        lip = .22 * depth * np.exp(-((d - 1.0) / .28) ** 2)
        crater[i0:i1, j0:j1] += bowl + lip
        ejecta[i0:i1, j0:j1] = np.maximum(ejecta[i0:i1, j0:j1], np.exp(-((d - 1.25) / .45) ** 2) * (d > .85))
    H = H + crater * (1 - level)
    # The Mast's rock: a flat top with sheer sides.
    rx, ry, rr, rh = plan.ROCK
    d = np.hypot(X - rx, Y - ry)
    rock = 1 - sstep(rr, rr + 4.0, d)
    H = np.maximum(H, H * (1 - rock) + plan.ROCK_TOP * rock + .5 * nz(X, Y, SEED + 13, 3, 1 / 12.0) * rock * sstep(rr - 3, rr + 4, d))
    # The past stair's band: two flights end to end up the rock's south-west face; the ground under them, from the
    # rock's foot out past the lower flight's foot, lies level at the foot's height so no tread is buried.
    b = math.radians(plan.STAIR_BEARING)
    ux, uy = math.cos(b), math.sin(b)
    out = (X - rx) * ux + (Y - ry) * uy
    side = np.abs(-(X - rx) * uy + (Y - ry) * ux)
    band = (1 - sstep(2.6, 4.2, side)) * (out > rr + 3.0) * (out < plan.STAIR_TOP_R + 2 * plan.FLIGHT + 5.0)
    foot_z = plan.ROCK_TOP - 2 * 6.0 - .05
    H = np.where(band > 0, H * (1 - band) + np.minimum(H, foot_z) * band, H)
    pad_foot = 1 - sstep(5.0, 9.0, np.hypot(X - plan.STAIR_FOOT[0], Y - plan.STAIR_FOOT[1]))
    H = H * (1 - pad_foot) + foot_z * pad_foot
    stair = np.maximum(band, pad_foot)
    # The Cut: a trench 26 m across from wall to wall, its floor CUT_DEPTH under the rims.
    cut_x = plan.CUT_X + plan.CUT_WAVE * np.sin(Y / plan.CUT_PERIOD + .6)
    cut_d = np.abs(X - cut_x)
    bed = base - plan.CUT_DEPTH + .35 * nz(X, Y, SEED + 3, 3, 1 / 18.0)
    cut = 1 - sstep(plan.CUT_FLOOR, plan.CUT_RIM, cut_d)
    H = H * (1 - cut) + bed * cut
    # The ramp: whoever falls into the Cut walks out up a cut in its south wall (it leads only south).
    along = (cut_x - plan.CUT_FLOOR) - X
    band_r = 1 - sstep(3.5, 5.5, np.abs(Y - plan.CUT_RAMP_Y))
    ramp = (base - plan.CUT_DEPTH) + .4 + np.clip(along, 0, None) * math.tan(math.radians(20.0))
    slip = band_r * (along > -1.0) * (along < 80.0)
    H = np.where(slip > 0, np.minimum(H, H * (1 - band_r) + ramp * band_r), H)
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
            'pad': pad, 'rim': rim, 'scar': scar, 'rock': rock, 'cut_d': cut_d, 'stair': stair, 'ejecta': ejecta * (1 - level), 'level': level}


@functools.lru_cache(maxsize=1)
def grid():
    return _shape()


def height_at(x, y):
    return sample(grid()['H'].astype(np.float64), x, y)


def albedo():
    """(NX, NY, 3) linear colours of the ground."""
    G = grid()
    X, Y = G['X'], G['Y']
    tone_ = 1.0 + .10 * nz(X, Y, SEED + 21, 4, 1 / 40.0) + .05 * nz(X, Y, SEED + 23, 3, 1 / 7.0)
    c = np.array(REGOLITH[:3]) * tone_[..., None]
    fresh = np.clip(G['ejecta'] * (.6 + .4 * nz(X, Y, SEED + 25, 3, 1 / 9.0)), 0, 1)[..., None] * .7
    c = c * (1 - fresh) + np.array(REGOLITH_PALE[:3]) * fresh
    paved = (1 - sstep(G['path_half'] - .5, G['path_half'] + 1.2, G['path_d'])) * np.where(G['road'], 1.0, .35)
    c = c * (1 - paved[..., None]) + np.array(CONCRETE[:3]) * .7 * paved[..., None]
    scar = (G['scar'] * (.7 + .3 * nz(X, Y, SEED + 31, 3, 1 / 14.0)))[..., None] * .55
    c = c * (1 - scar) + np.array((.07, .065, .06)) * scar
    rock = sstep(.7, 1.2, G['slope'])[..., None]
    c = c * (1 - rock) + np.array(ROCK_GREY[:3]) * rock
    glassed = (1 - sstep(plan.CUT_FLOOR, plan.CUT_RIM + 1.0, G['cut_d']))[..., None] * .8
    c = c * (1 - glassed) + np.array(GLASSED[:3]) * glassed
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
    """SM_TT_Terrain_<i>_<j> (k = i * TILES_Y + j): one 320 m tile in world metres; neighbours share their edge rows."""
    i, j = divmod(k, plan.TILES_Y)
    G = grid()
    xs, ys = slice(i * TILE_X, (i + 1) * TILE_X + 1), slice(j * TILE_Y, (j + 1) * TILE_Y + 1)
    px, py, ph = G['X'][xs, ys], G['Y'][xs, ys], G['H'][xs, ys].astype(np.float64)
    colour = np.concatenate([_albedo()[xs, ys].reshape(-1, 3), np.ones((px.size, 1))], 1)
    p = Part('SM_TT_Terrain_%d_%d' % (i, j), (GROUND,))
    p.add(np.stack([px.ravel(), py.ravel(), ph.ravel()], 1), _grid_faces(*px.shape), colour, 0, True)
    p.normals = vertex_normals()[xs, ys].reshape(-1, 3)
    return p


def sky():
    """SM_TT_Sky: the sky's dome, a sphere 1 m in radius seen from inside (faces wound inward), gridded finely enough
    that the stars' material can work per pixel. The level scales it to 30 km round the crater; its material (M_TH_Sky)
    draws the galaxy, the stars and the sun from the view direction alone."""
    p = Part('SM_TT_Sky', (GLOW,))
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
        faces.append([0, ring(1, j), ring(1, j + 1)][::-1])
    for i in range(1, rings - 1):
        for j in range(sides):
            faces.append([ring(i, j), ring(i, j + 1), ring(i + 1, j + 1), ring(i + 1, j)])
    for j in range(sides):
        faces.append([len(v) - 1, ring(rings - 1, j + 1), ring(rings - 1, j)][::-1])
    p.add(np.array(v, np.float64), faces, GLOW_SILVER, 0, True)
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


# The station's modules (mesh, half depth along x, half width along y), standing with their fronts (+x) to the road.
MODULES = (('SM_TN_Module0', 5.7, 2.7), ('SM_TN_Module1', 3.3, 3.3))


def _in_crater(x, y, pad=0.0):
    return any(math.hypot(x - cx, y - cy) < r * 1.15 + pad for cx, cy, r, _ in craters())


def layout():
    G = grid()
    H = G['H'].astype(np.float64)
    rng = np.random.default_rng(SEED)
    keep = _clear(G)
    walk = (G['rim'] < .9) & (G['cut_d'] > plan.CUT_RIM + 4.0)
    busy = keep | (G['path_d'] < G['path_half'] + 2.5) | (G['rock'] > .02) | (G['stair'] > 0)
    rows = {}
    taken = []

    def pick(mask, x, y):
        return sample(mask.astype(np.float64), x, y) > .5

    def free(x, y, r):
        return all(math.hypot(x - tx, y - ty) > r + tr for tx, ty, tr in taken)

    def blocked(x, y, pad):
        return bool(keep[int(round((x + HALF_X) / CELL)) % NX, int(round((y + HALF_Y) / CELL)) % NY]) or plan.in_cut(x, y, pad + 3.0) or \
            plan.on_rock(x, y, pad) or plan.on_pad(x, y, pad + 6.0) or plan.rim(x, y) > .9 or _in_crater(x, y, pad)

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

    def lowest(x_, y_, hx, hy):
        return min(float(sample(H, x_ - hx * .7, y_)), float(sample(H, x_ + hx * .7, y_)), float(sample(H, x_, y_ - hy * .7)),
                   float(sample(H, x_, y_ + hy * .7)))

    # The station: modules along both sides of the roads, fronts to the road, gaps between them. The Long Gallery
    # keeps its own walls.
    for name, kind, half, points in plan.PATHS:
        if kind != 'road' or name == 'Long Gallery':
            continue
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            length = math.hypot(bx - ax, by - ay)
            ux, uy = (bx - ax) / length, (by - ay) / length
            for side in (-1, 1):
                d = 6.0
                while d < length - 6.0:
                    mesh, hx, hy = MODULES[rng.integers(0, len(MODULES))]
                    d += hy
                    off = half + 4.0 + hx
                    x_, y_ = ax + ux * d - uy * side * off, ay + uy * d + ux * side * off
                    face = math.degrees(math.atan2(-ux * side, uy * side))
                    if not blocked(x_, y_, hx + 2.0) and free(x_, y_, max(hx, hy)) and rng.uniform() < .5:
                        rows.setdefault(mesh, []).append(_row(x_, y_, lowest(x_, y_, hx, hy) - .3, face))
                        taken.append((x_, y_, max(hx, hy) * .95))
                    d += hy + (rng.uniform(6.0, 14.0) if rng.uniform() < .4 else 1.5)
    # Lamps along every road (each gets a light when the Reckoning ends), and here and there a truss.
    for name, kind, half, points in plan.PATHS:
        if kind != 'road':
            continue
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            length = math.hypot(bx - ax, by - ay)
            ux, uy = (bx - ax) / length, (by - ay) / length
            for k in range(int(length // 24.0)):
                d = 12.0 + k * 24.0
                side = 1 if k % 2 else -1
                x_, y_ = ax + ux * d - uy * side * (half + 1.4), ay + uy * d + ux * side * (half + 1.4)
                if name == 'Long Gallery' and plan.GALLERY_SOUTH - 6.0 < x_ < plan.COURT_GATE[0] + 2.0:
                    continue
                if blocked(x_, y_, .5) or not free(x_, y_, .5):
                    continue
                put('SM_TN_Lamp', np.array([x_]), np.array([y_]), 1.0, sink=.05, yaw=np.array([math.degrees(math.atan2(uy, ux)) + 90.0 * side]))
                taken.append((x_, y_, .6))
    # The Antenna Field: dishes in rows south of the Lodge, turned every way since nobody steers them.
    x, y = candidates(16.0, -470.0, -320.0, -150.0, 150.0)
    ok = np.array([not blocked(a, b, 3.0) and free(a, b, 3.5) for a, b in zip(x, y)], bool) & (rng.uniform(0, 1, len(x)) < .4)
    for a, b in zip(x[ok], y[ok]):
        put('SM_TN_Dish', np.array([a]), np.array([b]), float(rng.uniform(.8, 1.25)), sink=.1)
        taken.append((a, b, 3.2))
    # Elsewhere a scatter of dishes, solar arrays and trusses, a few fallen, most toward the roads.
    x, y = candidates(22.0)
    for a, b in zip(x, y):
        if blocked(a, b, 4.0) or not free(a, b, 4.0) or not pick(walk & ~busy, np.array([a]), np.array([b]))[0]:
            continue
        roll = rng.uniform()
        if roll < .11:
            put('SM_TN_Solar', np.array([a]), np.array([b]), 1.0, sink=.1, yaw=np.array([rng.choice((0.0, 90.0)) + rng.uniform(-6, 6)]))
        elif roll < .18:
            put('SM_TN_Truss', np.array([a]), np.array([b]), float(rng.uniform(.8, 1.2)), sink=.1)
        elif roll < .24:
            put('SM_TN_TrussFallen', np.array([a]), np.array([b]), 1.0, sink=.15)
        elif roll < .29:
            put('SM_TN_Dish', np.array([a]), np.array([b]), float(rng.uniform(.7, 1.1)), sink=.1)
        else:
            continue
        taken.append((a, b, 4.0))
    # Boulders and stones (scanned), thicker round the craters' rims and toward the crater's wall.
    x, y = candidates(9.0)
    near_rim = np.zeros(len(x))
    for cx, cy, r, _ in craters():
        near_rim = np.maximum(near_rim, np.exp(-((np.hypot(x - cx, y - cy) - r * 1.2) / (r * .4 + 1.0)) ** 2))
    ok = pick(walk & ~busy, x, y) & (rng.uniform(0, 1, len(x)) < .08 + .35 * near_rim + .3 * np.clip((sample(G['rim'], x, y) - .7) / .2, 0, 1))
    ok &= np.array([free(a, b, .8) for a, b in zip(x, y)], bool)
    x, y = x[ok], y[ok]
    big = rng.uniform(0, 1, len(x)) < .28
    put('SM_GS_Boulder', x[big], y[big], rng.uniform(.7, 1.8, big.sum()), sink=.35, tilt=10.0)
    put('SM_GS_Stone', x[~big], y[~big], rng.uniform(.8, 2.4, (~big).sum()), sink=.1, tilt=14.0)
    return dict(sorted(rows.items()))


def write_height(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    meta = {'half_x': HALF_X, 'half_y': HALF_Y, 'cell': CELL, 'nx': NX, 'ny': NY, 'water': plan.WATER,
            'regions': {k: list(v) for k, v in plan.REGIONS.items()}, 'craters': [list(c) for c in craters()]}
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
    out('land %d x %d, heights %.1f to %.1f m, %d craters' % (NX, NY, H.min(), H.max(), len(craters())))
    for name in ('LANDING', 'LODGE', 'CONCOURSE', 'EARTH_STILL', 'EARTH_PAD', 'EARTH_GANTRY', 'ARCHE_STILL', 'ARCHE_PAD', 'ARCHE_GANTRY', 'ROCK_STILL',
                 'STAIR_FOOT', 'MAST', 'GALLERY_STILL', 'COURT_GATE', 'OBSERVATORY', 'TABLE', 'EAR', 'HALL', 'PARAPET', 'ROOMS', 'SEALED_LIGHT',
                 'SEALED_DISS', 'PYLON_SOUTH', 'PYLON_NORTH', 'CUT_SOUTH', 'CUT_NORTH'):
        x, y = getattr(plan, name)[:2]
        out('  %-14s (%7.1f, %7.1f) z %6.1f' % (name, x, y, float(height_at(x, y))))
    out('  rock top %.1f (plan %.1f), stair foot ground %.1f' % (float(height_at(plan.ROCK[0], plan.ROCK[1])), plan.ROCK_TOP,
                                                             float(height_at(*plan.STAIR_FOOT))))
    out('  cut floor at the pylons z %.1f, ramp foot z %.1f' % (float(height_at(plan.cut_x(plan.CUT_CROSS_Y), plan.CUT_CROSS_Y)),
                                                              float(height_at(plan.cut_x(plan.CUT_RAMP_Y) - 10.0, plan.CUT_RAMP_Y))))
    if rows is not None:
        out('scatter: ' + ', '.join('%s %d' % (k, len(v)) for k, v in rows.items()))


MESHES = [terrain_tile, sky]
VARIANTS = {terrain_tile: plan.TILES_X * plan.TILES_Y}
_TILE = {'size': (2 * HALF_X / plan.TILES_X, 2 * HALF_Y / plan.TILES_Y, 0), 'tol': .01, 'pivot': 'any'}
CONTRACT = {'SM_TT_Terrain_%d_%d' % (i, j): _TILE for i in range(plan.TILES_X) for j in range(plan.TILES_Y)}
CONTRACT['SM_TT_Sky'] = {'pivot': 'any'}
