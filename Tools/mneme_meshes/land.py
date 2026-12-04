"""The land of Mneme (level 15): the height grid, the terrain tiles and the scatter.

An ice plain in a basin of ridges, level in the south and 14 m higher in the north. The designed ground is
plan.floor_z's features (the Rift with its pier and its ramp out, the Tern's Keel and its Clefts, the Headland, the
Hold's bank and ramp, the Mirror) standing on the plain with plan.PADS applied to it first; every feature vertex is
evaluated exactly, so every lip is a grid line. A little unevenness is added only well away from all of these and from
pads and paths; beyond the walkable oval the land climbs into ice ridges.

Terrain vertices carry the ground shader's layer weights: colour R the ground that becomes turf years later (the plain
away from wrecks and roads), G packed road and track, B rubble and scree, A 1 - charged (plan.CHARGED: the Stay's rose
seams); uv u the survey road's packing, v deck plating (the Keel's floor, the Engine Deck, the Heart). Sheer faces take
blue ice by slope, in the shader.

Scatter rows are [x, y, z (cm), pitch, yaw, roll, sx, sy, sz], keyed by mesh name (always there), `<mesh>@before`
(hidden once ,after,) or `<mesh>@after` (shown once ,after,). RULES gives each mesh's (collides, cull distance cm, casts
shadow), written as scatter_rules.json under the same keys.
"""
import functools
import json
import math
from pathlib import Path

from kit import *  # noqa: F401,F403
import physis_mneme_plan as plan

HALF_X, HALF_Y, CELL = plan.HALF_X, plan.HALF_Y, plan.CELL
NX, NY = int(round(2 * HALF_X / CELL)) + 1, int(round(2 * HALF_Y / CELL)) + 1
TILE_X, TILE_Y = (NX - 1) // plan.TILES_X, (NY - 1) // plan.TILES_Y
SEED = 1515
# hull sizes of SM_XN_Wreck0..2: (length, half width)
WRECK_SIZE = ((30.0, 4.5), (55.0, 7.0), (90.0, 10.0))
HEART_PAD = 16.0                 # see _shape
WRECK_SINK = (0.6, 1.6, 2.6)      # how much deeper than the mesh's own 2 m each size lies in the ice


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


def _rect_distance(X, Y, x0, x1, y0, y1):
    return np.hypot(np.maximum(np.maximum(x0 - X, X - x1), 0.0), np.maximum(np.maximum(y0 - Y, Y - y1), 0.0))


def _feature(x, y):
    """True where plan.floor_z is a built feature (not the plain): there the designed height is used exactly."""
    if plan.in_rift(x):
        return True
    if plan.on_keel(x, y) and not plan.in_keel_cleft(x):
        return True
    if x >= plan.HEAD_X and plan.head_z(x, y) > 0.0:
        return True
    if plan.in_bank(x, y) or plan.bank_ramp(x, y) is not None:
        return True
    return plan.in_mirror(x, y)


@functools.lru_cache(maxsize=1)
def wrecks():
    """The ten scatter wrecks: (name, x, y, yaw, size), plan.WRECKS without the Petrel and the Tern. One whose hull would
    lie across a path, a keep-clear disc or a built feature is moved the least distance that frees it (MOVED lists
    them: the plan's place for it stays the region's name)."""
    out, moved = [], []
    segs = plan.path_segments()

    def clash(x, y, yaw, size):
        L, w = WRECK_SIZE[size]
        a = math.radians(yaw)
        ca, sa = math.cos(a), math.sin(a)
        hx, hy = L / 2 + 2.0, w + 2.0
        for u in np.linspace(-hx, hx, 13):
            for v in np.linspace(-hy, hy, 5):
                px, py = x + u * ca - v * sa, y + u * sa + v * ca
                if plan.rim(px, py) > .88 or plan.near_edge(px, py, 6.0) or _feature(px, py):
                    return True
                if any(math.hypot(px - kx, py - ky) < kr for kx, ky, kr in plan.KEEP_CLEAR):
                    return True
                if any(float(_segment_distance(np.array(px), np.array(py), ax, ay, bx, by)) < half + 1.5 for ax, ay, bx, by, half, _k in segs):
                    return True
        return False
    for name, x, y, yaw, size in plan.WRECKS:
        if name in ('Petrel', 'Tern'):
            continue
        if clash(x, y, yaw, size):
            best = None
            for r in np.arange(4.0, 90.0, 4.0):
                for b in np.arange(0.0, 360.0, 15.0):
                    px, py = x + math.cos(math.radians(b)) * r, y + math.sin(math.radians(b)) * r
                    if not clash(px, py, yaw, size):
                        best = (px, py)
                        break
                if best:
                    break
            if best is None:
                raise RuntimeError('no free ground for the wreck of the %s' % name)
            moved.append((name, x, y, round(best[0], 1), round(best[1], 1)))
            x, y = best
        out.append((name, float(x), float(y), float(yaw), int(size)))
    wrecks.moved = moved
    return tuple(out)


def _shape():
    xs, ys = np.linspace(-HALF_X, HALF_X, NX), np.linspace(-HALF_Y, HALF_Y, NY)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    # The plain, then the pads on it.
    t = np.clip((X + 240.0) / 440.0, 0.0, 1.0)
    B = plan.PLAIN_LOW + (plan.PLAIN_HIGH - plan.PLAIN_LOW) * t * t * (3 - 2 * t)
    pad = np.zeros(X.shape)
    for px, py, radius, height in plan.PADS:
        target = plan.base_z(px, py) if height is None else height
        w = 1 - sstep(radius, radius + 10.0, np.hypot(X - px, Y - py))
        B = B * (1 - w) + target * w
        pad = np.maximum(pad, w)
    # The built features, exactly, at every vertex.
    feat = np.zeros(X.shape, bool)
    H = B.copy()
    for i, x in enumerate(xs):
        x = float(x)
        strip = plan.in_rift(x) or (plan.KEEL[0][0] <= x <= plan.KEEL[-1][0]) or x >= plan.HEAD_X or (plan.BANK[0] <= x <= plan.BANK[1]) or \
            abs(x - plan.MIRROR[0]) <= plan.MIRROR_R
        if not strip:
            continue
        for j, y in enumerate(ys):
            y = float(y)
            if _feature(x, y):
                feat[i, j] = True
                H[i, j] = plan.floor_z(x, y)
    # The Heart: plan.HEART and plan.OTHERS lie on the Headland's rim as plan.HEAD is drawn (its north edge is x 476), but
    # the plan means the Heart to be a true plane at HEAD_Z. The land gives it one: HEART_PAD m round plan.HEART at
    # HEAD_Z, falling away steeply beyond. (If the plan's Headland is widened this does nothing.)
    heart_d = np.hypot(X - plan.HEART[0], Y - plan.HEART[1])
    heart = (heart_d <= HEART_PAD) & (X >= plan.HEAD_X)
    skirt = (X >= plan.HEAD_X) * (1 - sstep(HEART_PAD, HEART_PAD + 6.0, heart_d))
    H = np.where(skirt > 0, np.maximum(H, np.where(heart, plan.HEAD_Z, B + (plan.HEAD_Z - B) * skirt)), H)
    feat |= heart_d <= HEART_PAD + 6.0
    # distances to the works
    rift_d = np.maximum(np.maximum(plan.RIFT_S - X, X - plan.RIFT_N), 0.0)
    keel_d = _rect_distance(X, Y, plan.KEEL[0][0], plan.KEEL[-1][0], plan.KEEL_Y - plan.KEEL_HALF, plan.KEEL_Y + plan.KEEL_HALF)
    hd = np.hypot((X - plan.HEAD[0]) / plan.HEAD[2], (Y - plan.HEAD[1]) / plan.HEAD[3])
    head_top = (X >= plan.HEAD_X) & (hd < 1.0 - plan.HEAD_RISER / min(plan.HEAD[2], plan.HEAD[3]))
    head_any = (X >= plan.HEAD_X) & (hd < 1.0)
    head_d = np.where(head_any, 0.0, np.minimum(np.where(X < plan.HEAD_X, np.hypot(plan.HEAD_X - X, np.maximum(np.abs(Y) - plan.HEAD[3], 0.0)), 1e9),
                                                np.maximum(hd - 1.0, 0.0) * min(plan.HEAD[2], plan.HEAD[3])))
    head_d = np.where((X < plan.HEAD_X) & (np.abs(Y) <= plan.HEAD[3]), plan.HEAD_X - X, head_d)
    bank_d = np.minimum(_rect_distance(X, Y, plan.BANK[0], plan.BANK[1], plan.BANK[2], plan.BANK[3]),
                        _rect_distance(X, Y, plan.BANK_RAMP[0], plan.BANK_RAMP[1], plan.BANK_RAMP[2], plan.BANK_RAMP[3]))
    deck_d = _rect_distance(X, Y, plan.DECK[0], plan.DECK[1], plan.DECK[2], plan.DECK[3])
    mirror_d = np.hypot(X - plan.MIRROR[0], Y - plan.MIRROR[1])
    path_d, path_half, road = np.full(X.shape, np.inf), np.zeros(X.shape), np.zeros(X.shape, bool)
    for ax, ay, bx, by, half, kind in plan.path_segments():
        d = _segment_distance(X, Y, ax, ay, bx, by)
        nearer = d - half < path_d - path_half
        path_d, path_half = np.where(nearer, d, path_d), np.where(nearer, half, path_half)
        road = np.where(nearer, kind == 'road', road)
    level = np.maximum(1 - sstep(path_half, path_half + 6.0, path_d), pad)
    works_d = np.minimum.reduce([rift_d, keel_d, head_d, bank_d, np.maximum(mirror_d - plan.MIRROR_R, 0.0)])
    # Unevenness: only where nothing is built on the ground's exact height (sastrugi and old swell in the ice).
    free = sstep(3.0, 9.0, works_d) * (1 - level) * sstep(2.0, 8.0, deck_d)
    free = np.where(feat, 0.0, free)
    swell = .60 * nz(X, Y, SEED, 4, 1 / 90.0) + .24 * nz(X, Y, SEED + 7, 4, 1 / 16.0) + .10 * np.abs(nz(X, Y, SEED + 9, 3, 1 / 6.0))
    H = H + swell * free
    # the Rift's floor away from its ramp and pier, and the Mirror's: a little rough
    in_rift = (X > plan.RIFT_S) & (X < plan.RIFT_N)
    rough = in_rift & (X > plan.RIFT_S + plan.RIFT_OUT_WIDE + CELL) & (X < plan.RIFT_N - CELL) & ~((X >= plan.PIER[0] - CELL) & (X <= plan.PIER[1] + CELL) &
                                                                                                   (np.abs(Y - plan.RIFT_Y) <= plan.PIER_HALF + CELL))
    H = H + np.where(rough, .35 * nz(X, Y, SEED + 3, 3, 1 / 9.0) - .2, 0.0)
    H = H + np.where((mirror_d < plan.MIRROR_R - 6.0) & (mirror_d > plan.ISLET_R + 1.0), .05 * nz(X, Y, SEED + 4, 3, 1 / 10.0), 0.0)
    # The ridges: beyond the walkable oval the land climbs steeply into broken ice.
    rim = np.hypot(X / plan.RIM[0], Y / plan.RIM[1])
    climb = sstep(plan.RIM_START, plan.RIM_END, rim)
    ridged = 1 - np.abs(nz(X, Y, SEED + 19, 5, 1 / 70.0))
    H = H + plan.RIM_RISE * climb ** 1.25 * (.55 + .75 * ridged) + 9.0 * climb * nz(X, Y, SEED + 11, 4, 1 / 26.0) + 18.0 * sstep(1.05, 1.5, rim)
    gx, gy = np.gradient(H, CELL)
    forced = np.zeros(X.shape)
    for qx, qy, radius in plan.CHARGED:
        forced = np.maximum(forced, np.clip(1 - np.hypot(X - qx, Y - qy) / radius, 0, 1))
    wreck_d = np.full(X.shape, np.inf)
    for _name, wx, wy, yaw, size in wrecks() + (('Petrel', plan.PETREL[0], plan.PETREL[1], 90.0, 1), ('Tern', plan.BREACH[0], 0.0, 90.0, 2)):
        L, w = WRECK_SIZE[size]
        a = math.radians(yaw)
        wreck_d = np.minimum(wreck_d, _segment_distance(X, Y, wx - math.cos(a) * L / 2, wy - math.sin(a) * L / 2, wx + math.cos(a) * L / 2, wy + math.sin(a) * L / 2) - w)
    return {'X': X, 'Y': Y, 'H': H.astype(np.float32), 'slope': np.hypot(gx, gy), 'path_d': path_d, 'path_half': path_half, 'road': road, 'pad': pad, 'rim': rim,
            'forced': forced, 'level': level, 'feat': feat, 'works_d': works_d, 'rift_d': rift_d, 'in_rift': in_rift, 'keel_d': keel_d, 'head_top': head_top,
            'head_any': head_any, 'head_d': head_d, 'bank_d': bank_d, 'deck_d': deck_d, 'mirror_d': mirror_d, 'wreck_d': wreck_d}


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
    ruts = .5 + .5 * noise2(X / 3.1, Y / 3.1, SEED + 41)
    packing = np.clip(on_path * G['road'] * (.8 + .2 * sstep(.15, .45, ruts)), 0, 1)
    track = on_path * (~G['road'])
    plating = np.zeros(X.shape)
    plating = np.maximum(plating, 1 - sstep(plan.COURT_R + 4.0, plan.COURT_R + 8.0, np.hypot(X - plan.COURT[0], Y - plan.COURT[1])))
    plating = np.maximum(plating, 1 - sstep(14.0, 18.0, np.hypot(X - plan.HEART[0], Y - plan.HEART[1])))
    keel_floor = (G['keel_d'] == 0) & G['feat']
    plating = np.maximum(plating, keel_floor.astype(float)) * G['head_any'].astype(float).clip(0, 1) + np.where(G['head_any'], 0.0, keel_floor.astype(float))
    road_g = np.clip(np.maximum(packing, track), 0, 1) * (1 - plating)
    scree = np.clip(1 - G['works_d'] / 7.0, 0, 1) * (~G['feat']) * (.5 + .5 * nz(X, Y, SEED + 29, 3, 1 / 8.0))
    scree = np.maximum(scree, (G['in_rift'] & ~((np.abs(Y - plan.RIFT_Y) <= plan.PIER_HALF) & (X >= plan.PIER[0]) & (X <= plan.PIER[1]))) * .85)
    scree = np.maximum(scree, (G['mirror_d'] < plan.MIRROR_R - 3.0) * .25)
    scree = np.maximum(scree, np.clip(1 - G['wreck_d'] / 14.0, 0, 1) * .8)
    scree = np.maximum(scree, sstep(.93, 1.02, G['rim']) * .7)
    scree = np.clip(scree, 0, 1) * (1 - plating) * (1 - road_g)
    lush = sstep(.15, .6, .5 + .5 * nz(X, Y, SEED + 211, 3, 1 / 90.0))
    builtup = G['feat'] | G['head_any']
    turf = np.clip((.55 + .45 * lush) * (1 - np.clip(scree * 1.1, 0, 1)) * (1 - road_g) * (1 - plating), 0, 1) * (~builtup) * (G['rim'] < 1.0)
    forced = np.clip(G['forced'] * .7 * (.55 + .45 * nz(X, Y, SEED + 31, 3, 1 / 12.0)), 0, 1)
    return {'turf': turf, 'road': road_g, 'scree': scree, 'packing': packing * (1 - plating), 'plating': np.clip(plating, 0, 1), 'forced': forced}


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
    """SM_XT_Terrain_<i>_<j> (k = i * TILES_Y + j): one 320 m tile in world metres; neighbours share their edge rows."""
    i, j = divmod(k, plan.TILES_Y)
    G, L = grid(), _layers()
    xs, ys = slice(i * TILE_X, (i + 1) * TILE_X + 1), slice(j * TILE_Y, (j + 1) * TILE_Y + 1)
    px, py, ph = G['X'][xs, ys], G['Y'][xs, ys], G['H'][xs, ys].astype(np.float64)
    weights = np.stack([L['turf'][xs, ys], L['road'][xs, ys], L['scree'][xs, ys], 1 - L['forced'][xs, ys]], -1).reshape(-1, 4)
    uv = np.stack([L['packing'][xs, ys], L['plating'][xs, ys]], -1).reshape(-1, 2)
    p = Part('SM_XT_Terrain_%d_%d' % (i, j), (GROUND,))
    p.add(np.stack([px.ravel(), py.ravel(), ph.ravel()], 1), _grid_faces(*px.shape), weights, 0, True, uv=uv)
    p.normals = vertex_normals()[xs, ys].reshape(-1, 3)
    return p


# ---------------------------------------------------------------- scatter

RULES = {}
_SOLID, _PROP = (True, 0, True), (True, 30000, True)
for _n in ('SM_XN_Wreck0', 'SM_XN_Wreck1', 'SM_XN_Wreck2', 'SM_XV_IceSpire0', 'SM_XV_IceSpire1', 'SM_XV_IceSpire2', 'SM_XN_Shelter', 'SM_XN_Crawler'):
    RULES[_n] = _SOLID
for _n in ('SM_XN_Debris0', 'SM_XN_Debris1', 'SM_XN_Debris2', 'SM_XN_Beacon', 'SM_AN_Lantern', 'SM_AN_Obelisk', 'SM_AN_Bench', 'SM_AN_Urn', 'SM_AV_Crystal0',
           'SM_AV_Crystal1', 'SM_AV_Crystal2', 'SM_XV_IceRock2', 'SM_XV_Penitent2'):
    RULES[_n] = _PROP
for _n in ('SM_XN_Debris3', 'SM_XN_Debris4', 'SM_XN_Debris5', 'SM_XV_IceRock0', 'SM_XV_IceRock1', 'SM_XV_Penitent0', 'SM_XV_Penitent1'):
    RULES[_n] = (False, 20000, True)
for _n in ('SM_XV_Frost0', 'SM_XV_Frost1', 'SM_XV_Frost2'):
    RULES[_n] = (False, 6500, False)
for _n in ('SM_ZV_Shard0', 'SM_ZV_Shard1', 'SM_ZV_Shard2'):
    RULES[_n] = (False, 9000, False)
for _n in ('SM_ZV_Float0', 'SM_ZV_Float1', 'SM_ZV_Float2'):
    RULES[_n] = (False, 0, True)
for _n in ('SM_GV_Birch', 'SM_GV_Beech'):
    RULES[_n] = (True, 0, True)
RULES['SM_GV_Sapling'] = (False, 22000, True)
for _n in ('SM_GV_Bush', 'SM_GS_ShrubA', 'SM_GS_ShrubB', 'SM_GS_ShrubC', 'SM_GS_ShrubD'):
    RULES[_n] = (False, 18000, True)
for _n in ('SM_GS_MossRockA', 'SM_GS_MossRockC', 'SM_GS_MossRockF'):
    RULES[_n] = (False, 20000, True)
RULES['SM_GV_Grass'] = (False, 6500, False)
for _n in ('SM_GS_FernA', 'SM_GS_FernB', 'SM_GS_FernC', 'SM_GS_FernD', 'SM_GV_Flowers', 'SM_CV_FlowersBlue', 'SM_CV_FlowersRed', 'SM_CV_FlowersWhite'):
    RULES[_n] = (False, 9000, False)
for _n in ('SM_GS_DandelionA', 'SM_GS_PeriwinkleA', 'SM_GS_PeriwinkleC', 'SM_GS_SorrelA', 'SM_GS_HerbA', 'SM_GS_HerbC'):
    RULES[_n] = (False, 7000, False)


def _row(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, scale=1.0):
    s = scale if isinstance(scale, (tuple, list)) else (scale, scale, scale)
    return [round(float(x) * 100, 1), round(float(y) * 100, 1), round(float(z) * 100, 1), round(float(pitch), 2), round(float(yaw), 2),
            round(float(roll), 2), round(float(s[0]), 3), round(float(s[1]), 3), round(float(s[2]), 3)]


@functools.lru_cache(maxsize=1)
def _edge_mask():
    """Per grid vertex: within 4 m of a sheer edge (plan.near_edge), or on a built feature."""
    G = grid()
    xs, ys = G['X'][:, 0], G['Y'][0, :]
    out = np.zeros(G['X'].shape, bool)
    for i, x in enumerate(xs):
        x = float(x)
        if not (plan.RIFT_S - 6 < x < plan.RIFT_N + 6 or x > plan.KEEL[0][0] - 6 or plan.BANK[0] - 6 <= x <= plan.BANK[1] + 6 or abs(x - plan.MIRROR[0]) < plan.MIRROR_R + 6):
            continue
        for j, y in enumerate(ys):
            out[i, j] = plan.near_edge(x, float(y), 4.0)
    return out | G['feat']


def layout():
    G = grid()
    H = G['H'].astype(np.float64)
    X, Y = G['X'], G['Y']
    rng = np.random.default_rng(SEED)
    keep = np.zeros(X.shape, bool)
    for x, y, radius in plan.KEEP_CLEAR:
        keep |= np.hypot(X - x, Y - y) < radius
    walk = G['rim'] < .9
    edge = _edge_mask()
    head_ok = G['head_top'] & (np.hypot(X - plan.COURT[0], Y - plan.COURT[1]) > plan.COURT_R + 6.0) & (np.hypot(X - plan.HEART[0], Y - plan.HEART[1]) > 14.0) & \
        ~((X < plan.HEAD_X + 14.0) & (np.abs(Y) < 12.0)) & (np.hypot((X - plan.HEAD[0]) / plan.HEAD[2], (Y - plan.HEAD[1]) / plan.HEAD[3]) < .88)
    deck = G['deck_d'] < 4.0
    special = (edge & ~head_ok) | deck | (G['mirror_d'] < plan.MIRROR_R + 4.0) | (G['rift_d'] < 4.0)
    on_path = G['path_d'] < G['path_half'] + .5
    open_ground = walk & ~special & ~keep & ~on_path
    # the Ward's hold must be seen along its legs: nothing tall within 6 m of them
    sight = np.zeros(X.shape, bool)
    for a, b in ((plan.MIRROR, plan.MIRROR_RELAY), (plan.MIRROR_RELAY, plan.MIRROR_SOCKET)):
        sight |= _segment_distance(X, Y, a[0], a[1], b[0], b[1]) < 7.0
    # and the Hold's gangway and the Rift's bridges want open air round them
    tall_ok = open_ground & ~sight & (G['wreck_d'] > 1.0)
    rows = {}
    OX, OY = int(2 * HALF_X), int(2 * HALF_Y)
    occ = np.zeros((OX, OY), bool)

    def cell(x, y):
        return min(max(int(x + HALF_X), 0), OX - 1), min(max(int(y + HALF_Y), 0), OY - 1)

    def mark(x, y, r):
        i, j = cell(x, y)
        k = int(math.ceil(r))
        i0, i1, j0, j1 = max(i - k, 0), min(i + k + 1, OX), max(j - k, 0), min(j + k + 1, OY)
        ii, jj = np.mgrid[i0:i1, j0:j1]
        occ[i0:i1, j0:j1] |= np.hypot(ii + .5 - (x + HALF_X), jj + .5 - (y + HALF_Y)) <= r

    def free(x, y, r):
        i, j = cell(x, y)
        k = int(math.ceil(r))
        return not occ[max(i - k, 0):i + k + 1, max(j - k, 0):j + k + 1].any()

    def free_many(x, y):
        i = np.clip((x + HALF_X).astype(int), 0, OX - 1)
        j = np.clip((y + HALF_Y).astype(int), 0, OY - 1)
        return ~occ[i, j]

    def pick(mask, x, y):
        return sample(mask.astype(np.float64), x, y) > .5

    def candidates(cell_, x0=-HALF_X + 8, x1=HALF_X - 8, y0=-HALF_Y + 8, y1=HALF_Y - 8):
        xs, ys = np.arange(x0, x1, cell_), np.arange(y0, y1, cell_)
        gx, gy = np.meshgrid(xs, ys, indexing='ij')
        return (gx + rng.uniform(.1, .9, gx.shape) * cell_).ravel(), (gy + rng.uniform(.1, .9, gy.shape) * cell_).ravel()

    def put(name, x, y, scale, sink=0.0, yaw=None, tilt=0.0, z=None, when=''):
        """Rows for `name` (when: '' always, 'before', 'after')."""
        x, y = np.atleast_1d(np.asarray(x, np.float64)), np.atleast_1d(np.asarray(y, np.float64))
        zz = (sample(H, x, y) - sink) if z is None else np.broadcast_to(np.asarray(z, np.float64), x.shape)
        key = name + ('@' + when if when else '')
        for k in range(len(x)):
            rows.setdefault(key, []).append(_row(x[k], y[k], zz[k], rng.uniform(0, 360) if yaw is None else (yaw[k] if np.ndim(yaw) else yaw),
                                                 rng.uniform(-tilt, tilt), rng.uniform(-tilt, tilt), scale[k] if np.ndim(scale) else scale))

    def ok_spot(x, y, r, mask=None):
        m = open_ground if mask is None else mask
        for dx, dy in ((0, 0), (r, 0), (-r, 0), (0, r), (0, -r)):
            i, j = int(round((x + dx + HALF_X) / CELL)), int(round((y + dy + HALF_Y) / CELL))
            if not (0 <= i < NX and 0 <= j < NY) or not m[i, j]:
                return False
        return True

    def clear(x_, y_, r=.6, mask=None):
        return ok_spot(x_, y_, r, mask) and free(x_, y_, r)

    gap = lambda x, y: sample(G['path_d'], x, y) - sample(G['path_half'], x, y)   # noqa: E731

    # ---- the wrecks (always): each hull where the plan puts it, a debris field round it, thick at the hull and thinning.
    fields = []
    for name, wx, wy, yaw, size in wrecks():
        L, w = WRECK_SIZE[size]
        z = float(np.min(sample(H, np.array([wx - 6, wx + 6, wx, wx]), np.array([wy, wy, wy - 6, wy + 6])))) - WRECK_SINK[size]
        rows.setdefault('SM_XN_Wreck%d' % size, []).append(_row(wx, wy, z, yaw, rng.uniform(-2, 2), rng.uniform(-4, 4)))
        a = math.radians(yaw)
        for u in np.linspace(-L / 2, L / 2, int(L / 3) + 2):
            mark(wx + math.cos(a) * u, wy + math.sin(a) * u, w + 1.0)
        fields.append((name, wx, wy, yaw, L, w, (150, 260, 400)[size]))
    # the Petrel's and the Tern's own fields, round the set pieces (never on them)
    fields.append(('Petrel', plan.PETREL[0], plan.PETREL[1], 90.0, 44.0, 9.0, 260))
    fields.append(('Tern', plan.BREACH[0] - 4.0, 0.0, 90.0, 74.0, 15.0, 400))
    fields.append(('TernKeel', 290.0, 0.0, 0.0, 170.0, 8.0, 380))
    debris_made = {}
    for name, wx, wy, yaw, L, w, count in fields:
        a = math.radians(yaw)
        made = tries = 0
        while made < count and tries < count * 30:
            tries += 1
            u = rng.uniform(-L / 2 - 14.0, L / 2 + 14.0)
            v = (w + abs(rng.normal(0, 12.0 + .12 * L)) + 1.0) * (1 if rng.uniform() < .5 else -1)
            x_, y_ = wx + math.cos(a) * u - math.sin(a) * v, wy + math.sin(a) * u + math.cos(a) * v
            kind = int(rng.choice(6, p=(.2, .16, .16, .17, .13, .18)))
            big = kind < 3
            r = 2.2 if big else .7
            if not ok_spot(x_, y_, r, tall_ok if big else open_ground) or not free(x_, y_, r if big else .4):
                continue
            s = float(rng.uniform(.6, 1.5 if big else 1.2))
            put('SM_XN_Debris%d' % kind, x_, y_, s, sink=rng.uniform(.05, .5 if big else .15), tilt=22.0 if big else 10.0)
            mark(x_, y_, r * s if big else .5)
            made += 1
        debris_made[name] = made
    layout.debris = debris_made

    # ---- along the survey road (always): beacons in pairs every 40 m, a lone one at each track's end.
    for name, kind, half, points in plan.PATHS:
        d0 = 14.0
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            length = math.hypot(bx - ax, by - ay)
            ux, uy = (bx - ax) / length, (by - ay) / length
            head = math.degrees(math.atan2(uy, ux))
            while d0 < length:
                for side in ((-1, 1) if kind == 'road' else (1,)):
                    x_, y_ = ax + ux * d0 + uy * side * (half + 2.4), ay + uy * d0 - ux * side * (half + 2.4)
                    if clear(x_, y_, .8, tall_ok):
                        put('SM_XN_Beacon', x_, y_, 1.0, sink=.1, yaw=head, tilt=3.0)
                        mark(x_, y_, .8)
                d0 += 40.0 if kind == 'road' else 56.0
            d0 -= length

    # ---- the witnesses at the Lee (before): three shelters and a crawler in the Plover's lee, crates and canisters.
    lee = plan.LEE
    for (dx, dy, yaw_) in ((-22.0, 26.0, 20.0), (-30.0, 8.0, 80.0), (-20.0, -30.0, 150.0)):
        x_, y_ = lee[0] + dx, lee[1] + dy
        if clear(x_, y_, 5.0):
            put('SM_XN_Shelter', x_, y_, 1.0, sink=.08, yaw=yaw_, when='before')
            mark(x_, y_, 5.5)
    for (x_, y_, yaw_) in ((lee[0] + 30.0, lee[1] + 34.0, 200.0), (plan.CROSSING[0] + 26.0, plan.CROSSING[1] - 26.0, 40.0), (-470.0, 40.0, 10.0)):
        if clear(x_, y_, 4.0):
            put('SM_XN_Crawler', x_, y_, 1.0, sink=.12, yaw=yaw_, when='before' if x_ < plan.RIFT_S else '')
            mark(x_, y_, 4.2)

    def camp(cx, cy, r, n, kinds, when='before'):
        made = tries = 0
        while made < n and tries < n * 30:
            tries += 1
            a, d = rng.uniform(0, math.tau), r * math.sqrt(rng.uniform(.02, 1.0))
            x_, y_ = cx + math.cos(a) * d, cy + math.sin(a) * d
            name, s0, s1, rad, sink_ = kinds[int(rng.integers(0, len(kinds)))]
            if not clear(x_, y_, rad):
                continue
            put(name, x_, y_, float(rng.uniform(s0, s1)), sink=sink_, tilt=2.0, when=when)
            mark(x_, y_, rad)
            made += 1
    camp(lee[0], lee[1] + 44.0, 26.0, 26, (('SM_XN_Debris5', .8, 1.1, 1.0, .02), ('SM_XN_Debris3', .8, 1.1, 1.0, .02)))
    # ---- the Compact's two camps north of the Rift (before): the Just's east of the road, the Vigil's west.
    just = (-232.0, 58.0)
    for (dx, dy, yaw_) in ((0.0, 0.0, 100.0), (14.0, 10.0, 60.0), (-10.0, 16.0, 150.0), (6.0, 28.0, 95.0), (24.0, 30.0, 20.0)):
        x_, y_ = just[0] + dx, just[1] + dy
        if clear(x_, y_, 5.0):
            put('SM_XN_Shelter', x_, y_, 1.0, sink=.08, yaw=yaw_, when='before')
            mark(x_, y_, 5.5)
    camp(just[0] + 6.0, just[1] + 14.0, 34.0, 60, (('SM_XN_Debris5', .8, 1.2, 1.0, .02), ('SM_XN_Debris3', .8, 1.1, 1.0, .02), ('SM_XN_Debris4', .7, 1.0, 1.0, .03)))
    if clear(just[0] + 34.0, just[1] - 6.0, 4.0):
        put('SM_XN_Crawler', just[0] + 34.0, just[1] - 6.0, 1.0, sink=.12, yaw=250.0, when='before')
        mark(just[0] + 34.0, just[1] - 6.0, 4.2)
    vigil = (-226.0, -62.0)
    camp(vigil[0], vigil[1], 32.0, 44, (('SM_AN_Lantern', 1.0, 1.0, .7, .05), ('SM_AN_Bench', 1.0, 1.0, 1.3, .04), ('SM_AN_Urn', 1.0, 1.0, .9, .04),
                                        ('SM_AN_Obelisk', .8, 1.0, 1.4, .05), ('SM_AV_Crystal0', .7, 1.1, 1.2, .1), ('SM_AV_Crystal1', .6, .9, 1.6, .1)))
    floats = 0
    for (cx, cy, n_, r_) in ((vigil[0], vigil[1], 26, 36.0), (plan.MIRROR[0], plan.MIRROR[1], 30, 60.0)):
        for _k in range(n_):
            a, d = rng.uniform(0, math.tau), r_ * math.sqrt(rng.uniform(.05, 1.0))
            x_, y_ = cx + math.cos(a) * d, cy + math.sin(a) * d
            if bool(pick(sight, x_, y_)) or math.hypot(x_ - plan.MIRROR_RELAY[0], y_ - plan.MIRROR_RELAY[1]) < 12.0:
                continue
            v = int(rng.choice(3, p=(.4, .35, .25)))
            rows.setdefault('SM_ZV_Float%d@before' % v, []).append(_row(x_, y_, float(sample(H, x_, y_)) + rng.uniform(22.0, 46.0), rng.uniform(0, 360),
                                                                         rng.uniform(-14, 14), rng.uniform(-14, 14), float(rng.uniform(.7, 1.8))))
            floats += 1

    # ---- seracs (always): thick on the ridges, along the Rift's lips, round the Mirror's rim, a few lone ones on the plain.
    x, y = candidates(11.0, -HALF_X + 4, HALF_X - 4, -HALF_Y + 4, HALF_Y - 4)
    r_ = sample(G['rim'], x, y)
    # look pass 2026-11-26: the first rule stood them as a picket wall round the plain. Now in clusters (a slow
    # mask), few on the near ridge line and more further up, and a wide spread of sizes (most small, a few great).
    mask_ = .5 + .25 * (np.sin(x / 37.0 + 1.3) * np.cos(y / 29.0 + .7) + np.sin((x + y) / 53.0 + 2.1))
    ok = (r_ > .93) & (rng.uniform(0, 1, len(x)) < np.clip(.04 + 1.5 * (r_ - .97), .02, .6) * np.clip((mask_ - .38) * 3.2, 0, 1.3)) \
        & (sample(G['rift_d'], x, y) > 3.0)
    which = rng.choice(3, len(x), p=(.3, .4, .3))
    for v in range(3):
        sel = ok & (which == v)
        put('SM_XV_IceSpire%d' % v, x[sel], y[sel], .55 + 2.3 * rng.uniform(0, 1, sel.sum()) ** 2.2, sink=.8, tilt=14.0)
    for lip, sign in ((plan.RIFT_S, -1.0), (plan.RIFT_N, 1.0)):
        ys_ = np.arange(-plan.RIM[1] * .9, plan.RIM[1] * .9, 8.0)
        for y_ in ys_ + rng.uniform(-3, 3, len(ys_)):
            if abs(y_ - plan.RIFT_Y) < 22.0 or (sign < 0 and plan.RIFT_OUT[0] - 10.0 < y_ < plan.RIFT_OUT[2] + 16.0) or rng.uniform() < .4:
                continue
            x_ = lip + sign * rng.uniform(4.5, 9.0)
            if plan.rim(x_, y_) > .92 or not clear(x_, y_, 1.0, tall_ok):
                continue
            v = int(rng.choice(3, p=(.55, .33, .12)))
            put('SM_XV_IceSpire%d' % v, x_, y_, float(rng.uniform(.6, 1.1)), sink=.4, tilt=7.0)
            mark(x_, y_, 1.2 + .5 * v)
    for b in np.arange(0.0, 360.0, 9.0):
        d = plan.MIRROR_R + rng.uniform(15.0, 24.0)
        x_, y_ = plan.polar(plan.MIRROR, b + rng.uniform(-3, 3), d)
        if rng.uniform() < .45 or not clear(x_, y_, 1.0, tall_ok):
            continue
        v = int(rng.choice(3, p=(.6, .3, .1)))
        put('SM_XV_IceSpire%d' % v, x_, y_, float(rng.uniform(.6, 1.0)), sink=.4, tilt=7.0)
        mark(x_, y_, 1.2 + .5 * v)
    x, y = candidates(46.0)
    ok = pick(tall_ok, x, y) & (gap(x, y) > 8.0) & (rng.uniform(0, 1, len(x)) < .5)
    for a, b in zip(x[ok], y[ok]):
        if not free(a, b, 2.5):
            continue
        v = int(rng.choice(3, p=(.55, .33, .12)))
        put('SM_XV_IceSpire%d' % v, a, b, float(rng.uniform(.7, 1.3)), sink=.5, tilt=6.0)
        mark(a, b, 1.6 + .6 * v)

    # ---- penitent fields (before): ice blades in drifts, all leaning one way (toward the sun), thick in the fields' hearts.
    field = .5 + .5 * nz(X, Y, SEED + 301, 3, 1 / 85.0)
    lean = plan.SUN_BEARING
    x, y = candidates(2.6)
    w_ = sample(field, x, y)
    want = np.clip((w_ - .52) * 3.2, 0.0, .9)
    ok = pick(tall_ok, x, y) & (gap(x, y) > 2.5) & (sample(G['slope'], x, y) < .5) & (rng.uniform(0, 1, len(x)) < want) & free_many(x, y)
    x, y = x[ok], y[ok]
    which = rng.choice(3, len(x), p=(.5, .34, .16))
    for v in range(3):
        sel = which == v
        put('SM_XV_Penitent%d' % v, x[sel], y[sel], rng.uniform(.7, 1.35, sel.sum()), sink=.06, yaw=lean + rng.uniform(-14, 14, sel.sum()), tilt=3.0, when='before')

    # ---- ice rock (always): boulders everywhere, more at the ridges' feet, the Rift's floor and the wrecks.
    x, y = candidates(7.5)
    near = np.clip(1 - sample(np.minimum(G['wreck_d'], 40.0), x, y) / 40.0, 0, 1)
    ok = pick(open_ground, x, y) & (gap(x, y) > 1.5) & (rng.uniform(0, 1, len(x)) < .42 + .4 * near) & free_many(x, y)
    x, y = x[ok], y[ok]
    which = rng.choice(3, len(x), p=(.5, .34, .16))
    for v in range(3):
        sel = which == v
        if v == 2:
            sel = sel & pick(tall_ok, x, y)
        put('SM_XV_IceRock%d' % v, x[sel], y[sel], rng.uniform(.7, 1.6, sel.sum()), sink=.12, tilt=10.0)
    x, y = candidates(8.0, -HALF_X + 4, HALF_X - 4, -HALF_Y + 4, HALF_Y - 4)
    r_ = sample(G['rim'], x, y)
    ok = (r_ > .88) & (r_ < 1.12) & (rng.uniform(0, 1, len(x)) < .6) & (sample(G['rift_d'], x, y) > 3.0)
    which = rng.choice(3, len(x), p=(.3, .35, .35))
    for v in range(3):
        sel = ok & (which == v)
        put('SM_XV_IceRock%d' % v, x[sel], y[sel], rng.uniform(1.0, 2.6, sel.sum()), sink=.2, tilt=14.0)
    x, y = candidates(5.0, plan.RIFT_S + 8.0, plan.RIFT_N - 2.0, -plan.RIM[1] * .9, plan.RIM[1] * .9)
    ok = (np.abs(y - plan.RIFT_Y) > 9.0) & (rng.uniform(0, 1, len(x)) < .5)
    which = rng.choice(3, len(x), p=(.5, .34, .16))
    for v in range(3):
        sel = ok & (which == v)
        put('SM_XV_IceRock%d' % v, x[sel], y[sel], rng.uniform(.7, 1.5, sel.sum()), sink=.15, tilt=12.0)

    # ---- ground cover.
    L = _layers()
    soft = 1 - np.clip(L['road'] + L['plating'] + L['scree'] * .35, 0, 1)
    cover = walk & ~keep & ~special
    # frost flowers (before): the plain's own growth, everywhere the ice lies open, thick in the hollows
    x, y = candidates(1.62)
    lush = .5 + .5 * sample(nz(X, Y, SEED + 311, 3, 1 / 40.0), x, y)
    ok = pick(cover, x, y) & (sample(G['slope'], x, y) < .7) & (rng.uniform(0, 1, len(x)) < (.5 + .42 * lush) * np.clip(sample(soft, x, y), 0, 1)) & free_many(x, y)
    x, y = x[ok], y[ok]
    score = np.stack([np.log(share) + 1.2 * sample(nz(X, Y, SEED + 600 + 7 * k, 2, 1 / 30.0), x, y) + rng.gumbel(0, 1, len(x)) for k, share in enumerate((.5, .32, .18))])
    lead = score.argmax(0)
    for v in range(3):
        put('SM_XV_Frost%d' % v, x[lead == v], y[lead == v], rng.uniform(.7, 1.2, (lead == v).sum()), sink=.02, tilt=6.0, when='before')
    # frost on the Mirror's floor and the Rift's, and thin up the ridges (seen from everywhere)
    x, y = candidates(2.4)
    md = sample(G['mirror_d'], x, y)
    thin = ((md < plan.MIRROR_R - 5.0) & (md > plan.ISLET_R + 1.5)) | (pick(G['in_rift'], x, y) & (x > plan.RIFT_S + plan.RIFT_OUT_WIDE + 3.0) & (x < plan.RIFT_N - 2.0) &
                                                                        (np.abs(y - plan.RIFT_Y) > plan.PIER_HALF + 3.0) & (sample(G['rim'], x, y) < .92))
    ok = thin & (rng.uniform(0, 1, len(x)) < .5)
    put('SM_XV_Frost0', x[ok], y[ok], rng.uniform(.7, 1.2, ok.sum()), sink=.02, tilt=6.0, when='before')
    x, y = candidates(4.6, -HALF_X + 4, HALF_X - 4, -HALF_Y + 4, HALF_Y - 4)
    r_ = sample(G['rim'], x, y)
    ok = (r_ > .9) & (r_ < 1.2) & (rng.uniform(0, 1, len(x)) < .55) & (sample(G['rift_d'], x, y) > 3.0)
    which = rng.choice(3, len(x), p=(.2, .3, .5))
    for v in range(3):
        sel = ok & (which == v)
        put('SM_XV_Frost%d' % v, x[sel], y[sel], rng.uniform(1.6, 3.2, sel.sum()), sink=.05, tilt=12.0, when='before')
    # ice shards (always): Eschatia's ground crystal as broken ice, in drifts, thick near every sheer edge and wreck
    x, y = candidates(3.3)
    patch = .5 + .5 * sample(nz(X, Y, SEED + 341, 3, 1 / 30.0), x, y)
    near = np.clip(1 - sample(np.minimum(G['works_d'], 30.0), x, y) / 30.0, 0, 1)
    ok = pick(cover, x, y) & (rng.uniform(0, 1, len(x)) < np.clip(.10 + .45 * patch ** 2 + .35 * near, 0, .9) * np.clip(sample(soft, x, y) + .2, 0, 1)) & free_many(x, y)
    x, y = x[ok], y[ok]
    which = rng.choice(3, len(x), p=(.45, .35, .2))
    for v in range(3):
        put('SM_ZV_Shard%d' % v, x[which == v], y[which == v], rng.uniform(.7, 1.6, (which == v).sum()), sink=.04, tilt=10.0)

    # ---- years later (after): grass thick on the ground the shader turns to turf, flowers in drifts, young birch in
    # copses, ferns and moss rock in the wrecks' lee. The wrecks stay.
    turf = L['turf']
    x, y = candidates(1.78)
    lush = .5 + .5 * sample(nz(X, Y, SEED + 711, 3, 1 / 40.0), x, y)
    ok = pick(cover, x, y) & (sample(G['slope'], x, y) < .7) & (rng.uniform(0, 1, len(x)) < (.5 + .4 * lush) * np.clip(sample(turf, x, y) * 1.5, 0, 1)) & free_many(x, y)
    put('SM_GV_Grass', x[ok], y[ok], rng.uniform(.65, 1.15, ok.sum()), sink=.05, tilt=8.0, when='after')
    x, y = candidates(2.3)
    edge_ = np.clip(1 - np.abs(gap(x, y) - 2.0) / 3.5, 0, 1)
    patch = .5 + .5 * sample(nz(X, Y, SEED + 731, 3, 1 / 28.0), x, y)
    mem = np.clip(1 - np.hypot(x - plan.MEMORIAL[0], y - plan.MEMORIAL[1]) / 90.0, 0, 1)
    want = np.clip(.14 + .35 * edge_ + .35 * mem, 0, .85) * (.35 + .9 * patch)
    ok = pick(cover, x, y) & (sample(G['slope'], x, y) < .6) & (rng.uniform(0, 1, len(x)) < want * np.clip(sample(turf, x, y) * 1.5, 0, 1)) & free_many(x, y)
    x, y = x[ok], y[ok]
    kinds = (('SM_GV_Flowers', .18, .8, 1.3), ('SM_CV_FlowersBlue', .14, .7, 1.1), ('SM_CV_FlowersWhite', .18, .7, 1.1), ('SM_CV_FlowersRed', .05, .7, 1.1),
             ('SM_GS_PeriwinkleA', .09, 1.0, 1.6), ('SM_GS_PeriwinkleC', .08, 1.0, 1.6), ('SM_GS_DandelionA', .08, 1.0, 1.6), ('SM_GS_SorrelA', .07, 1.0, 1.6),
             ('SM_GS_HerbA', .07, 1.0, 1.6), ('SM_GS_HerbC', .06, 1.0, 1.6))
    score = np.stack([np.log(share) + 1.6 * sample(nz(X, Y, SEED + 800 + 7 * k, 2, 1 / 22.0), x, y) + rng.gumbel(0, 1, len(x)) for k, (_n2, share, _a, _b) in enumerate(kinds)])
    lead = score.argmax(0)
    for k, (name, _share, s0, s1) in enumerate(kinds):
        sel = lead == k
        put(name, x[sel], y[sel], rng.uniform(s0, s1, sel.sum()), sink=.03, tilt=6.0, when='after')
    after_occ = occ.copy()

    def free_after(x_, y_, r):
        i, j = cell(x_, y_)
        k = int(math.ceil(r))
        return not after_occ[max(i - k, 0):i + k + 1, max(j - k, 0):j + k + 1].any()
    copse = .5 + .5 * nz(X, Y, SEED + 751, 3, 1 / 70.0)
    x, y = candidates(5.0)
    want = np.clip((sample(copse, x, y) - .62) * 3.4, 0, .85)
    ok = pick(tall_ok, x, y) & (gap(x, y) > 4.0) & (sample(turf, x, y) > .3) & (rng.uniform(0, 1, len(x)) < want) & \
        (np.hypot(x - plan.MEMORIAL[0], y - plan.MEMORIAL[1]) > plan.MEMORIAL_R + 26.0)
    for a, b in zip(x[ok], y[ok]):
        if not free_after(a, b, 1.5):
            continue
        roll = rng.uniform()
        kind = 'SM_GV_Birch' if roll < .6 else 'SM_GV_Sapling' if roll < .92 else 'SM_GV_Beech'
        put(kind, a, b, float(rng.uniform(.55, .95) if kind != 'SM_GV_Sapling' else rng.uniform(.8, 1.4)), sink=.2, tilt=3.0, when='after')
        i, j = cell(a, b)
        after_occ[max(i - 1, 0):i + 2, max(j - 1, 0):j + 2] = True
    x, y = candidates(4.4)
    ok = pick(cover, x, y) & (gap(x, y) > 1.2) & (sample(turf, x, y) > .25) & (rng.uniform(0, 1, len(x)) < .12 + .3 * sample(copse, x, y)) & free_many(x, y)
    x, y = x[ok], y[ok]
    which = rng.integers(0, 10, len(x))
    for name, sel, s0, s1 in (('SM_GV_Sapling', which < 2, .8, 1.3), ('SM_GV_Bush', (which >= 2) & (which < 5), .7, 1.3), ('SM_GS_ShrubA', which == 5, .9, 1.4),
                              ('SM_GS_ShrubB', which == 6, .9, 1.4), ('SM_GS_ShrubC', which == 7, .9, 1.4), ('SM_GS_ShrubD', which >= 8, .9, 1.4)):
        put(name, x[sel], y[sel], rng.uniform(s0, s1, sel.sum()), sink=.08, tilt=5.0, when='after')
    # the wrecks' lee (north-north-west of each hull, away from the low sun): ferns and moss rock
    lee_b = math.radians(plan.SUN_BEARING + 180.0)
    for name, wx, wy, yaw, size in wrecks() + (('Petrel', plan.PETREL[0], plan.PETREL[1] + 4.0, 90.0, 1),):
        Lh, w = WRECK_SIZE[size]
        a = math.radians(yaw)
        for _k in range(int(60 + 60 * size)):
            u = rng.uniform(-Lh / 2, Lh / 2)
            d = w + abs(rng.normal(0, 7.0)) + 1.0
            x_, y_ = wx + math.cos(a) * u + math.cos(lee_b) * d, wy + math.sin(a) * u + math.sin(lee_b) * d
            if not ok_spot(x_, y_, .5, cover):
                continue
            if rng.uniform() < .7:
                put('SM_GS_Fern' + 'ABCD'[int(rng.integers(0, 4))], x_, y_, float(rng.uniform(1.1, 1.8)), sink=.03, tilt=6.0, when='after')
            else:
                put(('SM_GS_MossRockA', 'SM_GS_MossRockC', 'SM_GS_MossRockF')[int(rng.integers(0, 3))], x_, y_, float(rng.uniform(.8, 1.5)), sink=.12, tilt=8.0, when='after')
    missing = sorted({k.split('@')[0] for k in rows} - set(RULES))
    if missing:
        raise RuntimeError('scatter meshes without a RULES row: %s' % missing)
    return dict(sorted(rows.items()))


def write_height(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    meta = {'half_x': HALF_X, 'half_y': HALF_Y, 'cell': CELL, 'nx': NX, 'ny': NY, 'mirror_floor_z': plan.MIRROR_GROUND - plan.MIRROR_DEPTH,
            'rift_floor_z': plan.PLAIN_LOW - plan.RIFT_DEPTH, 'head_z': plan.HEAD_Z, 'wrecks': [list(w) for w in wrecks()],
            'wrecks_moved': [list(m) for m in wrecks.moved], 'regions': {k: list(v) for k, v in plan.REGIONS.items()}}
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
    for name in ('LANDING', 'LANDING_STILL', 'LEE', 'LOCKER', 'RIFT_STILL', 'CROSSING', 'MEMORIAL', 'HOLD_STILL', 'PETREL', 'MIRROR_STILL', 'MIRROR', 'MIRROR_SOCKET',
                 'ROLLROOM', 'SIEGE', 'HARROW', 'BREACH', 'DECK_STILL', 'COURT', 'HEART', 'SEAT', 'SEALED_LINK', 'SEALED_NOTE'):
        x, y = getattr(plan, name)[:2]
        out('  %-14s (%7.1f, %7.1f) z %6.2f (plan %.2f)' % (name, x, y, float(height_at(x, y)), plan.floor_z(x, y)))
    for m in wrecks.moved if hasattr(wrecks, 'moved') else ():
        out('  wreck moved: %s from (%.0f, %.0f) to (%.1f, %.1f)' % m)
    if rows is not None:
        sets = {'always': 0, 'before': 0, 'after': 0}
        for k, v in rows.items():
            sets[k.split('@')[1] if '@' in k else 'always'] += len(v)
        out('scatter: %d instances of %d keys: always %d, before %d, after %d (before + always %d)' % (
            sum(len(v) for v in rows.values()), len(rows), sets['always'], sets['before'], sets['after'], sets['always'] + sets['before']))
        out('  ' + ', '.join('%s %d' % (k, len(v)) for k, v in rows.items()))
        if hasattr(layout, 'debris'):
            out('  debris fields: ' + ', '.join('%s %d' % kv for kv in layout.debris.items()))


MESHES = [terrain_tile]
VARIANTS = {terrain_tile: plan.TILES_X * plan.TILES_Y}
_TILE = {'size': (2 * HALF_X / plan.TILES_X, 2 * HALF_Y / plan.TILES_Y, 0), 'tol': .01, 'pivot': 'any'}
CONTRACT = {'SM_XT_Terrain_%d_%d' % (i, j): _TILE for i in range(plan.TILES_X) for j in range(plan.TILES_Y)}
