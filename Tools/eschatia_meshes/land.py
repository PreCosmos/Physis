"""The land of Eschatia (level 14): the height grid, the terrain tiles and the scatter.

A mountain cut into five terraces (plan.TERRACE_Z), each 16 m over the one below on a cliff nobody can walk. The Long
Stair's ramp climbs each Rise: an embankment up to a level Shelf, then a cutting through the cliff. Two Shelves are
broken by a Cleft; a lift bay is cut back into each cliff; the Tarn is a sink on terrace 2 with a ramp out. East, west
and north, beyond the walkable oval, crystal crags. The designed ground is plan.floor_z, evaluated at every grid vertex,
so every lip is a grid line; a little unevenness is added only well away from ramps, shelves, bays, lips, pads and paths.

Terrain vertices carry the ground shader's layer weights: colour R living turf, G trodden earth, B scree, A 1 - charged
(plan.CHARGED: the Pale's bone-white seams); uv u the Long Stair's flags, v court paving (the Watch, the Keystone Court,
the Tarn's rim, the Landing, the Sill). Cliffs and crags take the rock layer by slope, in the shader.

Scatter rows are [x, y, z (cm), pitch, yaw, roll, sx, sy, sz], keyed by mesh name, or `<mesh>@pale` for plants inside the
Pale (plan.in_pale): the level build gives those the crystallised look. RULES gives each mesh's (collides, cull distance
cm, casts shadow), written as scatter_rules.json under the same keys.
"""
import functools
import json
import math
from pathlib import Path

from kit import *  # noqa: F401,F403
import physis_eschatia_plan as plan

HALF_X, HALF_Y, CELL = plan.HALF_X, plan.HALF_Y, plan.CELL
NX, NY = int(round(2 * HALF_X / CELL)) + 1, int(round(2 * HALF_Y / CELL)) + 1
TILE_X, TILE_Y = (NX - 1) // plan.TILES_X, (NY - 1) // plan.TILES_Y
SEED = 1414
TARN_POOL = .4                    # the pool's surface over the Tarn's floor (the level lays a water disc there)


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def sample(grid, x, y):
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


def _shape():
    xs, ys = np.linspace(-HALF_X, HALF_X, NX), np.linspace(-HALF_Y, HALF_Y, NY)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    # The designed ground, exactly, at every vertex.
    H = np.array([[plan.floor_z(float(x), float(y)) for y in ys] for x in xs], np.float64)
    terrace = np.zeros(X.shape, int)
    edges = [plan.RISE_X[k] + plan.EDGE_WAVE * np.sin((Y - plan.RAMP_Y[k]) / plan.EDGE_PERIOD[k]) for k in range(4)]
    for k in range(4):
        terrace += (X >= edges[k] + plan.RISER).astype(int)
    # how far each vertex is from a cliff (its foot below, its lip above), from a ramp's works, a bay, the Tarn
    cliff_d = np.full(X.shape, np.inf)
    on_cliff = np.zeros(X.shape, bool)
    for k in range(4):
        d = np.where(X < edges[k], edges[k] - X, np.where(X > edges[k] + plan.RISER, X - edges[k] - plan.RISER, 0.0))
        cliff_d = np.minimum(cliff_d, d)
        on_cliff |= (X > edges[k]) & (X < edges[k] + plan.RISER)
    ramp_d = np.full(X.shape, np.inf)
    ramp_floor = np.zeros(X.shape, bool)
    for k in range(4):
        dx = np.maximum(np.maximum(plan.RISE_X[k] - plan.RAMP_FOOT - X, X - plan.RISE_X[k] - plan.RAMP_TOP), 0.0)
        dy = np.maximum(np.abs(Y - plan.RAMP_Y[k]) - plan.RAMP_HALF, 0.0)
        ramp_d = np.minimum(ramp_d, np.hypot(dx, dy))
        ramp_floor |= (dx == 0) & (dy == 0)
    bay_d = np.full(X.shape, np.inf)
    for k in range(4):
        e = plan.edge_x(k, plan.LIFT_Y[k])
        dx = np.maximum(np.maximum(e - 8.0 - X, X - plan.bay_back(k)), 0.0)
        dy = np.maximum(np.abs(Y - plan.LIFT_Y[k]) - plan.BAY_HALF, 0.0)
        bay_d = np.minimum(bay_d, np.hypot(dx, dy))
    tarn_d = np.hypot(X - plan.TARN[0], Y - plan.TARN[1])
    path_d, path_half, road = np.full(X.shape, np.inf), np.zeros(X.shape), np.zeros(X.shape, bool)
    for ax, ay, bx, by, half, kind in plan.path_segments():
        d = _segment_distance(X, Y, ax, ay, bx, by)
        nearer = d - half < path_d - path_half
        path_d, path_half = np.where(nearer, d, path_d), np.where(nearer, half, path_half)
        road = np.where(nearer, kind == 'road', road)
    pad = np.zeros(X.shape)
    for px, py, radius, _ in plan.PADS:
        pad = np.maximum(pad, 1 - sstep(radius, radius + 8.0, np.hypot(X - px, Y - py)))
    level = np.maximum(1 - sstep(path_half, path_half + 6.0, path_d), pad)
    # Unevenness: only where nothing is built on the ground's exact height.
    free = sstep(3.0, 9.0, cliff_d) * sstep(5.0, 11.0, ramp_d) * sstep(4.0, 10.0, bay_d) * sstep(plan.TARN_R + 3.0, plan.TARN_R + 10.0, tarn_d) * (1 - level)
    free = np.where(on_cliff, 0.0, free)
    swell = .55 * nz(X, Y, SEED, 4, 1 / 90.0) + .22 * nz(X, Y, SEED + 7, 4, 1 / 18.0)
    H = H + swell * free
    # cliffs are rock: a little relief on their faces (never on a lip row, a ramp's works or a bay)
    face = on_cliff & (ramp_d > 5.0) & (bay_d > 4.0)
    up = np.zeros(X.shape)
    for e in edges:
        up = np.where((X > e) & (X < e + plan.RISER), (X - e) / plan.RISER, up)
    H = H + np.where(face, .9 * nz(X, Y, SEED + 5, 3, 1 / 9.0) * np.sin(np.pi * up), 0.0)
    # The Tarn's floor: a little rough
    H = H + np.where(tarn_d < plan.TARN_R - 5.0, .12 * nz(X, Y, SEED + 3, 3, 1 / 10.0), 0.0)
    # The crags: beyond the walkable oval the land climbs steeply into broken rock.
    rim = np.hypot(X / plan.RIM[0], Y / plan.RIM[1])
    climb = sstep(plan.RIM_START, plan.RIM_END, rim)
    ridged = 1 - np.abs(nz(X, Y, SEED + 19, 5, 1 / 70.0))
    H = H + plan.RIM_RISE * climb ** 1.25 * (.55 + .75 * ridged) + 9.0 * climb * nz(X, Y, SEED + 11, 4, 1 / 26.0) + 18.0 * sstep(1.05, 1.5, rim)
    gx, gy = np.gradient(H, CELL)
    forced = np.zeros(X.shape)
    for qx, qy, radius in plan.CHARGED:
        forced = np.maximum(forced, np.clip(1 - np.hypot(X - qx, Y - qy) / radius, 0, 1))
    pale = np.hypot(X - plan.PALE_CENTRE[0], Y - plan.PALE_CENTRE[1]) < plan.PALE_R
    return {'X': X, 'Y': Y, 'H': H.astype(np.float32), 'slope': np.hypot(gx, gy), 'path_d': path_d, 'path_half': path_half, 'road': road,
            'pad': pad, 'rim': rim, 'forced': forced, 'level': level, 'terrace': terrace, 'cliff_d': cliff_d, 'on_cliff': on_cliff, 'ramp_d': ramp_d,
            'ramp_floor': ramp_floor, 'bay_d': bay_d, 'tarn_d': tarn_d, 'pale': pale, 'edges': edges}


@functools.lru_cache(maxsize=1)
def grid():
    return _shape()


def height_at(x, y):
    return sample(grid()['H'].astype(np.float64), x, y)


def layers():
    G = grid()
    X, Y = G['X'], G['Y']
    half = np.where(np.isfinite(G['path_d']), G['path_half'], 1.0)
    on_path = 1 - sstep(half * .8, half + 1.2, G['path_d'])
    joints = .5 + .5 * noise2(X / 3.1, Y / 3.1, SEED + 41)
    flags = np.maximum(on_path * G['road'], G['ramp_floor'].astype(float)) * (.8 + .2 * sstep(.15, .45, joints))
    track = on_path * (~G['road'])
    worn = sstep(.65, .9, .5 + .5 * nz(X, Y, SEED + 23, 3, 1 / 26.0))
    dirt = np.clip(np.maximum(track, .25 * worn), 0, 1)
    paving = np.zeros(X.shape)
    for (px, py), r in ((plan.WATCH, 34.0), (plan.COURT, plan.RING_R + 4.0), (plan.LANDING, 14.0), (plan.SILL, 20.0), (plan.CLOSESTONE, 7.0)):
        paving = np.maximum(paving, 1 - sstep(r, r + 5.0, np.hypot(X - px, Y - py)))
    paving = np.maximum(paving, sstep(plan.TARN_R - 1.0, plan.TARN_R + 1.0, G['tarn_d']) * (1 - sstep(plan.TARN_R + 7.0, plan.TARN_R + 11.0, G['tarn_d'])))
    for k in range(4):
        bx, by = plan.lift_spot(k)
        paving = np.maximum(paving, ((np.abs(Y - by) <= plan.BAY_HALF) & (np.abs(X - bx) < 7.0)).astype(float))
    paving = np.clip(paving * (.8 + .2 * sstep(.2, .5, joints)), 0, 1) * (1 - flags)
    scree = np.clip(1 - G['cliff_d'] / 7.0, 0, 1) * (~G['on_cliff']) * (.5 + .5 * nz(X, Y, SEED + 29, 3, 1 / 8.0))
    scree = np.maximum(scree, (G['tarn_d'] < plan.TARN_R - 3.0) * .8)
    scree = np.maximum(scree, sstep(.93, 1.02, G['rim']) * .7)
    scree = np.clip(scree, 0, 1) * (1 - paving) * (1 - flags)
    hard = np.clip(flags + paving + scree, 0, 1)
    lush = sstep(.15, .6, .5 + .5 * nz(X, Y, SEED + 211, 3, 1 / 90.0))
    turf = np.clip((.5 + .45 * lush) * (1 - hard) * (1 - dirt * .8), 0, 1)
    forced = np.clip(G['forced'] * .7 * (.55 + .45 * nz(X, Y, SEED + 31, 3, 1 / 12.0)), 0, 1)
    return {'turf': turf, 'dirt': dirt * (1 - hard), 'scree': scree, 'flags': np.clip(flags, 0, 1), 'paving': paving, 'forced': forced}


@functools.lru_cache(maxsize=1)
def _layers():
    return layers()


@functools.lru_cache(maxsize=1)
def vertex_normals():
    gx, gy = np.gradient(grid()['H'].astype(np.float64), CELL)
    n = np.stack([-gx, -gy, np.ones_like(gx)], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def _grid_faces(mx, my):
    idx = np.arange(mx * my).reshape(mx, my)
    a, b, c, d = idx[:-1, :-1].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel(), idx[:-1, 1:].ravel()
    return np.stack([a, b, c, d], 1).tolist()


def terrain_tile(k):
    """SM_ZT_Terrain_<i>_<j> (k = i * TILES_Y + j): one 320 m tile in world metres; neighbours share their edge rows."""
    i, j = divmod(k, plan.TILES_Y)
    G, L = grid(), _layers()
    xs, ys = slice(i * TILE_X, (i + 1) * TILE_X + 1), slice(j * TILE_Y, (j + 1) * TILE_Y + 1)
    px, py, ph = G['X'][xs, ys], G['Y'][xs, ys], G['H'][xs, ys].astype(np.float64)
    weights = np.stack([L['turf'][xs, ys], L['dirt'][xs, ys], L['scree'][xs, ys], 1 - L['forced'][xs, ys]], -1).reshape(-1, 4)
    uv = np.stack([L['flags'][xs, ys], L['paving'][xs, ys]], -1).reshape(-1, 2)
    p = Part('SM_ZT_Terrain_%d_%d' % (i, j), (GROUND,))
    p.add(np.stack([px.ravel(), py.ravel(), ph.ravel()], 1), _grid_faces(*px.shape), weights, 0, True, uv=uv)
    p.normals = vertex_normals()[xs, ys].reshape(-1, 3)
    return p


# ---------------------------------------------------------------- scatter

RULES = {}
_SOLID, _PROP, _TREE = (True, 0, True), (True, 30000, True), (True, 0, True)
for _n in ('SM_AN_House0', 'SM_AN_House1', 'SM_AN_Hall', 'SM_AN_Arch', 'SM_AN_Column', 'SM_AN_ColumnBroken', 'SM_AN_Wall', 'SM_SN_Spire', 'SM_YN_Gallery0',
           'SM_YN_Gallery1', 'SM_AV_CrystalGreat', 'SM_ZV_Spire0', 'SM_ZV_Spire1', 'SM_ZV_Spire2', 'SM_SN_Bell'):
    RULES[_n] = _SOLID
for _n in ('SM_AN_Obelisk', 'SM_AN_Lantern', 'SM_AN_Basin', 'SM_AN_Bench', 'SM_AN_Urn', 'SM_SN_Parapet', 'SM_AV_Crystal0', 'SM_AV_Crystal1', 'SM_AV_Crystal2',
           'SM_GS_Boulder'):
    RULES[_n] = _PROP
for _n in ('SM_GV_Birch', 'SM_GV_Beech', 'SM_GV_Oak', 'SM_GV_Pine', 'SM_GV_Snag', 'SM_CV_FruitTree'):
    RULES[_n] = _TREE
RULES['SM_GV_Sapling'] = (False, 22000, True)
for _n in ('SM_GV_Bush', 'SM_GS_ShrubA', 'SM_GS_ShrubB', 'SM_GS_ShrubC', 'SM_GS_ShrubD'):
    RULES[_n] = (False, 18000, True)
for _n in ('SM_GS_MossRockA', 'SM_GS_MossRockC', 'SM_GS_MossRockF', 'SM_GS_Stone'):
    RULES[_n] = (False, 20000, True)
RULES['SM_GV_Grass'] = (False, 6500, False)
for _n in ('SM_GS_FernA', 'SM_GS_FernB', 'SM_GS_FernC', 'SM_GS_FernD', 'SM_GV_Flowers', 'SM_CV_FlowersBlue', 'SM_CV_FlowersRed', 'SM_CV_FlowersWhite',
           'SM_GV_Reeds', 'SM_GS_NettleA', 'SM_GS_NettleC'):
    RULES[_n] = (False, 9000, False)
for _n in ('SM_GS_DandelionA', 'SM_GS_PeriwinkleA', 'SM_GS_PeriwinkleC', 'SM_GS_SorrelA', 'SM_GS_HerbA', 'SM_GS_HerbC', 'SM_GS_WeedA', 'SM_GS_WeedC', 'SM_GV_Lily'):
    RULES[_n] = (False, 7000, False)
for _n in ('SM_ZV_Shard0', 'SM_ZV_Shard1', 'SM_ZV_Shard2'):
    RULES[_n] = (False, 9000, False)
for _n in ('SM_ZV_Glow0', 'SM_ZV_Glow1', 'SM_ZV_Glow2'):
    RULES[_n] = (False, 9000, False)
for _n in ('SM_ZV_Float0', 'SM_ZV_Float1', 'SM_ZV_Float2', 'SM_YN_Island'):
    RULES[_n] = (False, 0, True)
PLANT = ('SM_GV_', 'SM_CV_', 'SM_GS_Fern', 'SM_GS_Shrub', 'SM_GS_Dandelion', 'SM_GS_Periwinkle', 'SM_GS_Sorrel', 'SM_GS_Herb', 'SM_GS_Nettle', 'SM_GS_Weed')

# buildings: mesh -> (half depth along x, half width along y). Fronts (+x) face the path.
BLOCKS = {'SM_AN_House0': (4.2, 3.8), 'SM_AN_House1': (3.2, 3.2), 'SM_AN_Hall': (11.5, 7.5), 'SM_YN_Gallery0': (4.2, 2.9), 'SM_YN_Gallery1': (4.2, 2.9)}


def _row(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, scale=1.0):
    s = scale if isinstance(scale, (tuple, list)) else (scale, scale, scale)
    return [round(float(x) * 100, 1), round(float(y) * 100, 1), round(float(z) * 100, 1), round(float(pitch), 2), round(float(yaw), 2),
            round(float(roll), 2), round(float(s[0]), 3), round(float(s[1]), 3), round(float(s[2]), 3)]


def _path_gap(x, y):
    return min((float(_segment_distance(np.array(x), np.array(y), ax, ay, bx, by)) - half for ax, ay, bx, by, half, _k in plan.path_segments()), default=99.0)


def layout():
    G = grid()
    H = G['H'].astype(np.float64)
    X, Y = G['X'], G['Y']
    rng = np.random.default_rng(SEED)
    keep = np.zeros(X.shape, bool)
    for x, y, radius in plan.KEEP_CLEAR:
        keep |= np.hypot(X - x, Y - y) < radius
    walk = G['rim'] < .9
    ramp = G['ramp_d'] < 3.0 + CELL          # the ramp's floor, its side walls and 3 m beyond
    bay = G['bay_d'] < 2.0
    tarn = G['tarn_d'] < plan.TARN_R + 3.0
    cliff = G['on_cliff'] | (G['cliff_d'] < 4.0)
    ring = np.hypot(X - plan.COURT[0], Y - plan.COURT[1]) < plan.RING_R + 4.0
    special = ramp | bay | tarn | cliff | ring
    on_path = G['path_d'] < G['path_half'] + .5
    open_ground = walk & ~special & ~keep & ~on_path
    rows = {}
    OX, OY = int(2 * HALF_X), int(2 * HALF_Y)
    occ = np.zeros((OX, OY), bool)
    built = np.zeros((OX, OY), bool)

    def cell(x, y):
        return min(max(int(x + HALF_X), 0), OX - 1), min(max(int(y + HALF_Y), 0), OY - 1)

    def mark(x, y, r, grid_=None):
        g = occ if grid_ is None else grid_
        i, j = cell(x, y)
        k = int(math.ceil(r))
        i0, i1, j0, j1 = max(i - k, 0), min(i + k + 1, OX), max(j - k, 0), min(j + k + 1, OY)
        ii, jj = np.mgrid[i0:i1, j0:j1]
        g[i0:i1, j0:j1] |= np.hypot(ii + .5 - (x + HALF_X), jj + .5 - (y + HALF_Y)) <= r

    def mark_rect(x, y, hx, hy, yaw):
        a = math.radians(yaw)
        r = math.hypot(hx, hy)
        i, j = cell(x, y)
        k = int(math.ceil(r))
        i0, i1, j0, j1 = max(i - k, 0), min(i + k + 1, OX), max(j - k, 0), min(j + k + 1, OY)
        ii, jj = np.mgrid[i0:i1, j0:j1]
        dx, dy = ii + .5 - (x + HALF_X), jj + .5 - (y + HALF_Y)
        lx, ly = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
        inside = (np.abs(lx) <= hx) & (np.abs(ly) <= hy)
        occ[i0:i1, j0:j1] |= inside
        built[i0:i1, j0:j1] |= inside

    def free(x, y, r, grid_=None):
        g = occ if grid_ is None else grid_
        i, j = cell(x, y)
        k = int(math.ceil(r))
        return not g[max(i - k, 0):i + k + 1, max(j - k, 0):j + k + 1].any()

    def free_many(x, y, grid_=None):
        g = occ if grid_ is None else grid_
        i = np.clip((x + HALF_X).astype(int), 0, OX - 1)
        j = np.clip((y + HALF_Y).astype(int), 0, OY - 1)
        return ~g[i, j]

    def pick(mask, x, y):
        return sample(mask.astype(np.float64), x, y) > .5

    def candidates(cell_, x0=-HALF_X + 8, x1=HALF_X - 8, y0=-HALF_Y + 8, y1=HALF_Y - 8):
        xs, ys = np.arange(x0, x1, cell_), np.arange(y0, y1, cell_)
        gx, gy = np.meshgrid(xs, ys, indexing='ij')
        return (gx + rng.uniform(.1, .9, gx.shape) * cell_).ravel(), (gy + rng.uniform(.1, .9, gy.shape) * cell_).ravel()

    def in_pale(x, y):
        return np.hypot(np.asarray(x) - plan.PALE_CENTRE[0], np.asarray(y) - plan.PALE_CENTRE[1]) < plan.PALE_R

    def put(name, x, y, scale, sink=0.0, yaw=None, tilt=0.0, z=None):
        """Rows for `name`; a plant's instances inside the Pale go under `<name>@pale`."""
        x, y = np.atleast_1d(np.asarray(x, np.float64)), np.atleast_1d(np.asarray(y, np.float64))
        zz = (sample(H, x, y) - sink) if z is None else np.broadcast_to(np.asarray(z, np.float64), x.shape)
        plant = name.startswith(PLANT)
        inside = in_pale(x, y) if plant else np.zeros(len(x), bool)
        for k in range(len(x)):
            key = name + '@pale' if inside[k] else name
            rows.setdefault(key, []).append(_row(x[k], y[k], zz[k], rng.uniform(0, 360) if yaw is None else (yaw[k] if np.ndim(yaw) else yaw),
                                                 rng.uniform(-tilt, tilt), rng.uniform(-tilt, tilt), scale[k] if np.ndim(scale) else scale))

    def ok_spot(x, y, r):
        for dx, dy in ((0, 0), (r, 0), (-r, 0), (0, r), (0, -r)):
            i, j = int(round((x + dx + HALF_X) / CELL)), int(round((y + dy + HALF_Y) / CELL))
            if not (0 <= i < NX and 0 <= j < NY) or not open_ground[i, j]:
                return False
        return True

    def spread(x, y, hx, hy, yaw):
        a = math.radians(yaw)
        return [(x + sx * hx * math.cos(a) - sy * hy * math.sin(a), y + sx * hx * math.sin(a) + sy * hy * math.cos(a)) for sx in (-1, -.5, 0, .5, 1) for sy in (-1, -.5, 0, .5, 1)]

    # ---- what was built: dwellings along the Long Stair and the walks, fronts to them; a hall on each terrace; more toward the Watch.
    def try_block(mesh, x_, y_, face):
        hx, hy = BLOCKS[mesh]
        pts = spread(x_, y_, hx + 1.5, hy + 1.5, face)
        if not all(ok_spot(px, py, .5) for px, py in pts):
            return False
        if len({plan.terrace_of(px, py) for px, py in pts}) != 1 or any(plan.near_cliff(px, py, 5.0) for px, py in pts):
            return False
        if _path_gap(x_, y_) < min(hx, hy) + 1.5 or any(_path_gap(px, py) < 1.0 for px, py in pts):
            return False
        if not all(free(px, py, 1.0) for px, py in pts):
            return False
        zs = [float(sample(H, px, py)) for px, py in spread(x_, y_, hx, hy, face)]
        if max(zs) - min(zs) > 1.0:
            return False
        z = min(zs) - .15 + (0.0 if not mesh.startswith('SM_YN_Gallery') else .1)
        rows.setdefault(mesh, []).append(_row(x_, y_, z, face))
        mark_rect(x_, y_, hx + .8, hy + .8, face)
        return True

    for (mesh, (hx_, hy_, face)) in (('SM_AN_Hall', (-474.0, -96.0, 60.0)), ('SM_AN_Hall', (-262.0, 86.0, 200.0)), ('SM_AN_Hall', (-70.0, -92.0, 20.0)),
                                     ('SM_AN_Hall', (128.0, 76.0, 250.0)), ('SM_AN_Hall', (300.0, -70.0, 90.0)), ('SM_AN_Hall', (296.0, 80.0, 270.0))):
        try_block(mesh, hx_, hy_, face)
    for name, kind, half, points in plan.PATHS:
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            length = math.hypot(bx - ax, by - ay)
            ux, uy = (bx - ax) / length, (by - ay) / length
            for side in (-1, 1):
                d = 6.0
                while d < length - 4.0:
                    px, py = ax + ux * d, ay + uy * d
                    summit = np.clip((px + 420.0) / 700.0, 0, 1)
                    mesh = ('SM_AN_House0', 'SM_AN_House1', 'SM_YN_Gallery0', 'SM_YN_Gallery1')[int(rng.choice(4, p=(.42, .42, .08, .08)))]
                    hx, hy = BLOCKS[mesh]
                    off = half + rng.uniform(4.0, 9.0) + hx
                    x_, y_ = px - uy * side * off, py + ux * side * off
                    face = math.degrees(math.atan2(-ux * side, uy * side)) + rng.uniform(-8, 8)
                    if rng.uniform() < .30 + .45 * summit:
                        try_block(mesh, x_, y_, face)
                    d += 2 * hy + rng.uniform(8.0, 26.0)
    x, y = candidates(44.0)
    for a, b in zip(x, y):
        if rng.uniform() < .55 and plan.rim(a, b) < .82:
            try_block(('SM_AN_House0', 'SM_AN_House1')[int(rng.integers(0, 2))], float(a), float(b), float(rng.uniform(0, 360)))

    def clear(x_, y_, r=.6):
        return ok_spot(x_, y_, r) and free(x_, y_, r)

    # ---- along the Long Stair: lanterns in pairs, columns, obelisks, benches and urns; an arch over the road on each terrace.
    for name, kind, half, points in plan.PATHS:
        lamp_d, col_d, thing_d = 8.0, 20.0, 12.0
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            length = math.hypot(bx - ax, by - ay)
            ux, uy = (bx - ax) / length, (by - ay) / length
            head = math.degrees(math.atan2(uy, ux))

            def at(d, off):
                return ax + ux * d + uy * off, ay + uy * d - ux * off
            while lamp_d < length:
                for side in ((-1, 1) if kind == 'road' else (1,)):
                    x_, y_ = at(lamp_d, side * (half + 2.6))
                    if clear(x_, y_):
                        put('SM_AN_Lantern', x_, y_, 1.0, sink=.05, yaw=head)
                        mark(x_, y_, .6)
                lamp_d += 22.0 if kind == 'road' else 34.0
            lamp_d -= length
            while kind == 'road' and col_d < length:
                for side in (-1, 1):
                    x_, y_ = at(col_d, side * (half + 5.0))
                    if clear(x_, y_, 1.4) and plan.terrace_of(x_, y_) >= 1:
                        put('SM_AN_Column', x_, y_, 1.0, sink=.1, yaw=head)       # standing ones only: unwoven stone never lies as rubble
                        mark(x_, y_, 1.6)
                col_d += 44.0
            col_d -= length if kind == 'road' else 0.0
            while thing_d < length:
                side = 1 if rng.uniform() < .5 else -1
                x_, y_ = at(thing_d, side * (half + 3.4))
                roll = rng.uniform()
                which = 'SM_AN_Bench' if roll < .4 else 'SM_AN_Urn' if roll < .75 else 'SM_AN_Obelisk'
                if clear(x_, y_, 1.0):
                    put(which, x_, y_, 1.0, sink=.04, yaw=head + (90.0 if side > 0 else -90.0) + (90.0 if which == 'SM_AN_Bench' else 0.0))
                    mark(x_, y_, 1.3)
                thing_d += rng.uniform(10.0, 22.0)
            thing_d -= length
    for (x_, y_, yaw_) in ((-440.0, 36.0, 0.0), (-292.0, -2.0, -50.0), (-100.0, -10.0, 56.0), (90.0, 26.0, -36.0), (300.0, 0.0, 0.0)):
        z = float(sample(H, x_, y_))
        rows.setdefault('SM_AN_Arch', []).append(_row(x_, y_, z - .1, yaw_))
        for s_ in (-1, 1):
            a = math.radians(yaw_)
            mark(x_ - math.sin(a) * s_ * 5.2, y_ + math.cos(a) * s_ * 5.2, 1.6)
    for (x_, y_) in ((-470.0, -30.0), (-250.0, -40.0), (-116.0, 60.0), (60.0, -30.0), (262.0, 40.0), (284.0, -44.0)):
        if clear(x_, y_, 3.4):
            put('SM_AN_Basin', x_, y_, 1.0, sink=.05, yaw=0.0)
            mark(x_, y_, 3.6)
    for (x_, y_) in ((330.0, 130.0), (150.0, -220.0)):
        if clear(x_, y_, 6.0):
            put('SM_SN_Spire', x_, y_, .6, sink=.3, yaw=0.0)
            mark(x_, y_, 5.0)
    # ---- parapets along every terrace's rim (above each cliff), broken where ramps, bays and the Stack's head are; and
    # wall panels facing the cliff either side of each ramp's cutting.
    for k in range(4):
        ys_ = np.arange(-plan.RIM[1] * .86, plan.RIM[1] * .86, 12.2)
        for y_ in ys_:
            e0, e1 = plan.edge_x(k, y_ - 6.0), plan.edge_x(k, y_ + 6.0)
            x_ = (e0 + e1) / 2 + plan.RISER + 2.2
            if plan.rim(x_, y_) > .88 or abs(y_ - plan.RAMP_Y[k]) < 14.0 or abs(y_ - plan.LIFT_Y[k]) < 10.0 or (k == 3 and abs(y_ - plan.STACK_Y) < 12.0):
                continue
            yaw_ = math.degrees(math.atan2(12.0, e1 - e0)) - 90.0
            put('SM_SN_Parapet', x_, y_, 1.0, yaw=yaw_ + 180.0, z=plan.TERRACE_Z[k + 1] - .05)
        for side in (-1, 1):
            for n_ in (0, 1):
                y_ = plan.RAMP_Y[k] + side * (plan.RAMP_HALF + 4.0 + 6.2 + 12.2 * n_)
                if abs(y_ - plan.LIFT_Y[k]) < 9.0:
                    continue
                x_ = plan.edge_x(k, y_) - .4
                put('SM_AN_Wall', x_, y_, (1.0, 1.0, 1.25), yaw=180.0, z=plan.TERRACE_Z[k] - .3)

    # ---- crystal: spires along the cliff feet and the terrace rims, thick on the crags; clusters everywhere in the Pale.
    for k in range(4):
        ys_ = np.arange(-plan.RIM[1] * .9, plan.RIM[1] * .9, 9.0)
        for y_ in ys_ + rng.uniform(-3, 3, len(ys_)):
            if abs(y_ - plan.RAMP_Y[k]) < 12.0 or abs(y_ - plan.LIFT_Y[k]) < 8.0 or rng.uniform() < .35:
                continue
            x_ = plan.edge_x(k, y_) - rng.uniform(.5, 3.0)
            if plan.rim(x_, y_) > .92 or pick(keep, x_, y_) or (k == 3 and abs(y_ - plan.STACK_Y) < 14.0) or not free(x_, y_, 1.0):
                continue
            v = int(rng.choice(3, p=(.5, .35, .15)))
            put('SM_ZV_Spire%d' % v, x_, y_, float(rng.uniform(.7, 1.25)), sink=.4, tilt=7.0)
            mark(x_, y_, 1.0 + .5 * v)
    x, y = candidates(11.0, -HALF_X + 4, HALF_X - 4, -HALF_Y + 4, HALF_Y - 4)
    r_ = sample(G['rim'], x, y)
    ok = (r_ > .93) & (rng.uniform(0, 1, len(x)) < np.clip(.35 + 1.2 * (r_ - .93), 0, .8))
    which = rng.choice(3, len(x), p=(.3, .4, .3))
    for v in range(3):
        sel = ok & (which == v)
        put('SM_ZV_Spire%d' % v, x[sel], y[sel], rng.uniform(.9, 2.4, sel.sum()), sink=.8, tilt=12.0)
    x, y = candidates(60.0, -HALF_X + 20, HALF_X - 20, -HALF_Y + 20, HALF_Y - 20)
    ok = (sample(G['rim'], x, y) > 1.0) & (rng.uniform(0, 1, len(x)) < .6)
    put('SM_AV_CrystalGreat', x[ok], y[ok], rng.uniform(.9, 1.8, ok.sum()), sink=1.0, tilt=6.0)
    for (x_, y_) in ((-236.0, 150.0), (-160.0, 200.0), (40.0, -200.0), (170.0, 120.0), (-30.0, -300.0), (236.0, -180.0), (330.0, 200.0), (-330.0, -120.0)):
        if clear(x_, y_, 4.0):
            put('SM_AV_CrystalGreat', x_, y_, float(rng.uniform(.7, 1.1)), sink=.5)
            mark(x_, y_, 4.5)
    x, y = candidates(13.0)
    ok = pick(open_ground, x, y) & in_pale(x, y) & (sample(G['path_d'], x, y) - sample(G['path_half'], x, y) > 2.5) & (rng.uniform(0, 1, len(x)) < .55)
    for a, b in zip(x[ok], y[ok]):
        if not free(a, b, 1.6):
            continue
        v = int(rng.choice(3, p=(.5, .33, .17)))
        put('SM_AV_Crystal%d' % v, a, b, float(rng.uniform(.7, 1.3)), sink=.15, tilt=4.0)
        mark(a, b, 1.0 + .5 * v)

    # ---- trees: the old orchards in rows on terrace 1 and round the Garden; a wood on every terrace away from the paths.
    wood = .5 + .5 * nz(X, Y, SEED + 301, 3, 1 / 110.0)
    for (cx, cy, nx_, ny_) in ((-280.0, 150.0, 7, 7), (-250.0, -170.0, 6, 7), (-320.0, -80.0, 4, 5), (plan.GARDEN[0], plan.GARDEN[1] + 6.0, 5, 6), (-490.0, -150.0, 4, 5)):
        for i in range(-nx_, nx_ + 1):
            for j in range(-ny_, ny_ + 1):
                x_, y_ = cx + i * 8.0 + (j % 2) * 2.5, cy + j * 7.5
                if not ok_spot(x_, y_, 1.0) or not free(x_, y_, 2.0) or rng.uniform() < .12:
                    continue
                put('SM_CV_FruitTree', x_, y_, float(rng.uniform(.85, 1.2)), sink=.15, tilt=2.0)
                mark(x_, y_, 1.6)
    x, y = candidates(5.4)
    w_ = sample(wood, x, y)
    want = np.clip(.22 + (w_ - .35) * 1.7, .1, .95)
    ok = pick(open_ground, x, y) & (sample(G['path_d'], x, y) - sample(G['path_half'], x, y) > 3.0) & (sample(G['slope'], x, y) < .5) & (rng.uniform(0, 1, len(x)) < want)
    for a, b in zip(x[ok], y[ok]):
        if not free(a, b, 1.6):
            continue
        roll = rng.uniform()
        kind = 'SM_GV_Birch' if roll < .36 else 'SM_GV_Beech' if roll < .64 else 'SM_GV_Oak' if roll < .84 else 'SM_GV_Pine' if roll < .96 else 'SM_GV_Snag'
        put(kind, a, b, float(rng.uniform(.8, 1.45)), sink=.25, tilt=3.0)
        mark(a, b, 1.5)
    # the crags' feet, beyond the walkable oval: pines among the spires
    x, y = candidates(10.0)
    r_ = sample(G['rim'], x, y)
    ok = (r_ > .9) & (r_ < 1.06) & (sample(G['slope'], x, y) < .9) & (rng.uniform(0, 1, len(x)) < .5) & ~pick(G['on_cliff'], x, y)
    roll = rng.uniform(0, 1, ok.sum())
    for kind, lo_, hi_ in (('SM_GV_Pine', 0.0, .5), ('SM_GV_Birch', .5, .8), ('SM_GV_Beech', .8, 1.01)):
        sel = (roll >= lo_) & (roll < hi_)
        put(kind, x[ok][sel], y[ok][sel], rng.uniform(1.0, 1.7, sel.sum()), sink=.4, tilt=4.0)

    # ---- under and between: saplings, bushes, shrubs; ferns; mossy rock.
    not_built = lambda x_, y_: free_many(x_, y_, built)
    x, y = candidates(4.3)
    ok = pick(open_ground, x, y) & not_built(x, y) & (rng.uniform(0, 1, len(x)) < .30 + .25 * sample(wood, x, y)) & \
        (sample(G['path_d'], x, y) - sample(G['path_half'], x, y) > 1.2)
    x, y = x[ok], y[ok]
    which = rng.integers(0, 10, len(x))
    for name, sel, s0, s1 in (('SM_GV_Sapling', which < 2, .8, 1.4), ('SM_GV_Bush', (which >= 2) & (which < 5), .8, 1.5), ('SM_GS_ShrubA', which == 5, .9, 1.5),
                              ('SM_GS_ShrubB', which == 6, .9, 1.5), ('SM_GS_ShrubC', which == 7, .9, 1.5), ('SM_GS_ShrubD', which >= 8, .9, 1.5)):
        put(name, x[sel], y[sel], rng.uniform(s0, s1, sel.sum()), sink=.08, tilt=5.0)
    x, y = candidates(3.5)
    ok = pick(open_ground, x, y) & not_built(x, y) & (rng.uniform(0, 1, len(x)) < np.clip((sample(wood, x, y) - .3) * 1.6, .06, .7))
    x, y = x[ok], y[ok]
    which = rng.integers(0, 4, len(x))
    for k, name in enumerate(('SM_GS_FernA', 'SM_GS_FernB', 'SM_GS_FernC', 'SM_GS_FernD')):
        put(name, x[which == k], y[which == k], rng.uniform(1.1, 1.8, (which == k).sum()), sink=.03, tilt=6.0)
    x, y = candidates(15.0)
    ok = pick(open_ground, x, y) & not_built(x, y) & (rng.uniform(0, 1, len(x)) < .5) & (sample(G['path_d'], x, y) - sample(G['path_half'], x, y) > 2.0)
    x, y = x[ok], y[ok]
    which = rng.integers(0, 4, len(x))
    for k, name in enumerate(('SM_GS_MossRockA', 'SM_GS_MossRockC', 'SM_GS_MossRockF', 'SM_GS_Stone')):
        put(name, x[which == k], y[which == k], rng.uniform(.8, 1.6, (which == k).sum()), sink=.12, tilt=8.0)
    # scree boulders at the cliffs' feet
    for k in range(4):
        ys_ = np.arange(-plan.RIM[1] * .88, plan.RIM[1] * .88, 7.0)
        ys_ = ys_ + rng.uniform(-3, 3, len(ys_))
        xs_ = np.array([plan.edge_x(k, v) for v in ys_]) - rng.uniform(1.5, 7.0, len(ys_))
        sel = (np.abs(ys_ - plan.RAMP_Y[k]) > 9.0) & (np.abs(ys_ - plan.LIFT_Y[k]) > 7.0) & (rng.uniform(0, 1, len(ys_)) < .6) & (sample(G['rim'], xs_, ys_) < .92) & \
            ~pick(keep, xs_, ys_)
        put('SM_GS_Boulder', xs_[sel], ys_[sel], rng.uniform(.4, 1.0, sel.sum()), sink=.3, tilt=12.0)

    # ---- ground cover. Grass wherever earth shows, thick; in the Pale it stands as crystal (@pale), with shards of
    # ground crystal through it everywhere; outside it the twilight flowers light the Sill's meadow.
    L = _layers()
    soft = 1 - np.clip(L['flags'] + L['paving'] + L['scree'] * .7, 0, 1)
    grassy = walk & ~keep & ~ramp & ~bay & ~tarn & ~G['on_cliff'] & (G['cliff_d'] > 1.5) & ~ring
    x, y = candidates(1.88)
    lush = .5 + .5 * sample(nz(X, Y, SEED + 311, 3, 1 / 40.0), x, y)
    ok = pick(grassy, x, y) & not_built(x, y) & (sample(G['slope'], x, y) < .7) & (rng.uniform(0, 1, len(x)) < (.46 + .4 * lush) * sample(soft, x, y))
    put('SM_GV_Grass', x[ok], y[ok], rng.uniform(.65, 1.15, ok.sum()), sink=.05, tilt=8.0)
    # grass in the joints of the Watch's and the court's paving, on the Tarn's floor
    x, y = candidates(3.2)
    thin = (pick(ring, x, y) & (np.hypot(x - plan.COURT[0], y - plan.COURT[1]) > plan.COURT_R + 2.0) & (np.hypot(x - plan.COURT[0], y - plan.COURT[1]) < plan.RING_R - 3.0)) | \
        ((sample(G['tarn_d'], x, y) < plan.TARN_R - 5.0) & (sample(G['tarn_d'], x, y) > plan.ISLET_R + 1.5))
    ok = thin & (rng.uniform(0, 1, len(x)) < .4)
    put('SM_GV_Grass', x[ok], y[ok], rng.uniform(.6, 1.0, ok.sum()), sink=.05, tilt=8.0)
    # shards
    x, y = candidates(2.75)
    patch = .5 + .5 * sample(nz(X, Y, SEED + 341, 3, 1 / 30.0), x, y)
    near = np.clip(1 - sample(G['cliff_d'], x, y) / 30.0, 0, 1)
    ok = pick(grassy, x, y) & in_pale(x, y) & not_built(x, y) & (rng.uniform(0, 1, len(x)) < np.clip(.28 + .5 * patch + .3 * near, 0, .9) * np.clip(sample(soft, x, y) + .25, 0, 1))
    x, y = x[ok], y[ok]
    which = rng.choice(3, len(x), p=(.45, .35, .2))
    for v in range(3):
        put('SM_ZV_Shard%d' % v, x[which == v], y[which == v], rng.uniform(.7, 1.6, (which == v).sum()), sink=.04, tilt=10.0)
    # shards up the crags too (seen from everywhere), sparse
    x, y = candidates(7.0, -HALF_X + 4, HALF_X - 4, -HALF_Y + 4, HALF_Y - 4)
    r_ = sample(G['rim'], x, y)
    ok = (r_ > .9) & (r_ < 1.15) & (rng.uniform(0, 1, len(x)) < .5)
    which = rng.choice(3, len(x), p=(.2, .3, .5))
    for v in range(3):
        sel = ok & (which == v)
        put('SM_ZV_Shard%d' % v, x[sel], y[sel], rng.uniform(1.5, 3.5, sel.sum()), sink=.1, tilt=14.0)
    # flowers: the Grove's and the Conclave's through the grass everywhere (crystal in the Pale), in drifts
    x, y = candidates(2.1)
    edge = np.clip(1 - np.abs(sample(G['path_d'], x, y) - sample(G['path_half'], x, y) - 2.0) / 3.5, 0, 1)
    patch = .5 + .5 * sample(nz(X, Y, SEED + 331, 3, 1 / 28.0), x, y)
    sill = ~in_pale(x, y)
    want = np.clip(.10 + .35 * edge + .22 * sill, 0, .8) * (.35 + .9 * patch)
    ok = pick(grassy, x, y) & not_built(x, y) & (sample(G['slope'], x, y) < .6) & (rng.uniform(0, 1, len(x)) < want * np.clip(sample(soft, x, y) + .15, 0, 1))
    x, y = x[ok], y[ok]
    kinds = (('SM_GV_Flowers', .16, .8, 1.3), ('SM_CV_FlowersBlue', .14, .7, 1.1), ('SM_CV_FlowersWhite', .14, .7, 1.1), ('SM_CV_FlowersRed', .04, .7, 1.1),
             ('SM_GS_PeriwinkleA', .09, 1.0, 1.6), ('SM_GS_PeriwinkleC', .08, 1.0, 1.6), ('SM_GS_DandelionA', .05, 1.0, 1.6), ('SM_GS_SorrelA', .06, 1.0, 1.6),
             ('SM_GS_HerbA', .06, 1.0, 1.6), ('SM_GS_HerbC', .06, 1.0, 1.6), ('SM_GS_NettleA', .04, 1.0, 1.5), ('SM_GS_NettleC', .04, 1.0, 1.5),
             ('SM_GS_WeedA', .02, 1.0, 1.5), ('SM_GS_WeedC', .02, 1.0, 1.5))
    score = np.stack([np.log(share) + 1.6 * sample(nz(X, Y, SEED + 400 + 7 * k, 2, 1 / 22.0), x, y) + rng.gumbel(0, 1, len(x)) for k, (_n2, share, _a, _b) in enumerate(kinds)])
    lead = score.argmax(0)
    for k, (name, _share, s0, s1) in enumerate(kinds):
        sel = lead == k
        put(name, x[sel], y[sel], rng.uniform(s0, s1, sel.sum()), sink=.03, tilt=6.0)
    # the twilight flowers: thick on the Sill (outside the Pale), and thin along the paths inside it, where the Pale
    # has not put out every light
    x, y = candidates(1.7)
    edge = np.clip(1 - np.abs(sample(G['path_d'], x, y) - sample(G['path_half'], x, y) - 1.5) / 3.0, 0, 1)
    patch = .5 + .5 * sample(nz(X, Y, SEED + 351, 3, 1 / 24.0), x, y)
    want = np.where(in_pale(x, y), .02 + .12 * edge, np.clip(.22 + .55 * patch + .3 * edge, 0, .9))
    ok = pick(grassy, x, y) & not_built(x, y) & (rng.uniform(0, 1, len(x)) < want * np.clip(sample(soft, x, y) + .15, 0, 1))
    x, y = x[ok], y[ok]
    score = np.stack([1.4 * sample(nz(X, Y, SEED + 500 + 9 * k, 2, 1 / 26.0), x, y) + rng.gumbel(0, 1, len(x)) for k in range(3)])
    lead = score.argmax(0)
    for v in range(3):
        put('SM_ZV_Glow%d' % v, x[lead == v], y[lead == v], rng.uniform(.8, 1.4, (lead == v).sum()), sink=.02, tilt=5.0)

    # ---- the Tarn: reeds round its pool, lilies on it.
    floor_z = plan.TARN_Z - plan.TARN_DEPTH
    for k in range(90):
        a, d = rng.uniform(0, math.tau), rng.uniform(plan.ISLET_R + 1.0, plan.TARN_R - 5.0)
        rel = ((math.degrees(a) - plan.TARN_RAMP_BEARING) + 180) % 360 - 180
        if abs(rel) < 30.0:
            continue
        x_, y_ = plan.TARN[0] + math.cos(a) * d, plan.TARN[1] + math.sin(a) * d
        if d > plan.TARN_R - 9.0 or rng.uniform() < .3:
            put('SM_GV_Reeds', x_, y_, float(rng.uniform(.8, 1.3)), z=floor_z + .02)
        else:
            put('SM_GV_Lily', x_, y_, float(rng.uniform(.8, 1.4)), z=floor_z + TARN_POOL + .01)

    # ---- in the air: stones adrift over every terrace, more and higher toward the summit; a few great ones.
    x, y = candidates(30.0, -HALF_X + 30, HALF_X - 30, -HALF_Y + 30, HALF_Y - 30)
    ok = (sample(G['rim'], x, y) < 1.05) & (rng.uniform(0, 1, len(x)) < np.clip(.45 + (x + 500.0) / 1400.0, 0, .95))
    for a, b in zip(x[ok], y[ok]):
        if any(math.hypot(a - c[0], b - c[1]) < 26.0 for c in (plan.HANG, plan.STEP_STONE, plan.STACK, plan.STACK_RELAY, plan.LANDING)):
            continue
        ground = float(sample(H, a, b))
        n = int(rng.integers(1, 4))
        for _k in range(n):
            v = int(rng.choice(3, p=(.4, .35, .25)))
            dx, dy = rng.normal(0, 7.0, 2)
            rows.setdefault('SM_ZV_Float%d' % v, []).append(_row(a + dx, b + dy, ground + rng.uniform(15.0, 34.0 + 26.0 * np.clip((a + 400.0) / 800.0, 0, 1)),
                                                                 rng.uniform(0, 360), rng.uniform(-14, 14), rng.uniform(-14, 14), float(rng.uniform(.7, 1.8))))
    for (x_, y_, up, s_) in ((-200.0, 300.0, 46.0, .8), (-20.0, -330.0, 52.0, 1.0), (150.0, 320.0, 60.0, 1.1), (300.0, -280.0, 58.0, .9), (420.0, 150.0, 70.0, 1.2),
                             (-360.0, -300.0, 44.0, .7), (470.0, -60.0, 78.0, 1.3)):
        rows.setdefault('SM_YN_Island', []).append(_row(x_, y_, float(sample(H, x_, y_)) + up, rng.uniform(0, 360), 0.0, 0.0, s_))
    missing = sorted({k.split('@')[0] for k in rows} - set(RULES))
    if missing:
        raise RuntimeError('scatter meshes without a RULES row: %s' % missing)
    return dict(sorted(rows.items()))


def write_height(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    meta = {'half_x': HALF_X, 'half_y': HALF_Y, 'cell': CELL, 'nx': NX, 'ny': NY, 'tarn_floor_z': plan.TARN_Z - plan.TARN_DEPTH,
            'terrace_z': list(plan.TERRACE_Z), 'regions': {k: list(v) for k, v in plan.REGIONS.items()}}
    (out / 'height.json').write_text(json.dumps(meta, indent=1))
    (out / 'height.bin').write_bytes(np.ascontiguousarray(grid()['H'], dtype='<f4').tobytes())
    return meta


def write_scatter(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rows = layout()
    (out / 'scatter.json').write_text(json.dumps(rows, separators=(',', ':')))
    (out / 'scatter_rules.json').write_text(json.dumps({name: [bool(RULES[name.split('@')[0]][0]), int(RULES[name.split('@')[0]][1]),
                                                               bool(RULES[name.split('@')[0]][2])] for name in rows}, indent=1))
    return rows


def report(rows=None, out=print):
    G = grid()
    H = G['H'].astype(np.float64)
    out('land %d x %d, heights %.1f to %.1f m' % (NX, NY, H.min(), H.max()))
    for name in ('LANDING', 'LANDING_STILL', 'SILL', 'GARDEN', 'T1_STILL', 'BOWER', 'HANG', 'HANG_STAND', 'T2_STILL', 'TARN', 'TALLY', 'T3_STILL', 'STACK',
                 'RINGSTONE', 'STACK_RELAY', 'OLD_STEPS', 'STACK_HEAD', 'WATCH', 'SERITH_SEAT', 'CLOSESTONE', 'COURT', 'KEYSTONE', 'SEALED_LINK', 'SEALED_NOTE'):
        x, y = getattr(plan, name)[:2]
        out('  %-14s (%7.1f, %7.1f) z %6.2f (plan %.2f)' % (name, x, y, float(height_at(x, y)), plan.floor_z(x, y)))
    if rows is not None:
        out('scatter: %d instances of %d keys' % (sum(len(v) for v in rows.values()), len(rows)))
        out('  ' + ', '.join('%s %d' % (k, len(v)) for k, v in rows.items()))


MESHES = [terrain_tile]
VARIANTS = {terrain_tile: plan.TILES_X * plan.TILES_Y}
_TILE = {'size': (2 * HALF_X / plan.TILES_X, 2 * HALF_Y / plan.TILES_Y, 0), 'tol': .01, 'pivot': 'any'}
CONTRACT = {'SM_ZT_Terrain_%d_%d' % (i, j): _TILE for i in range(plan.TILES_X) for j in range(plan.TILES_Y)}
