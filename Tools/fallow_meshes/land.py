"""The land of Fallow (level 13): the height grid, the terrain tiles, the Cut's stream and the scatter.

The basin floor runs from the Verge's rise in the south (about 40 m) down to Orchard Square (30 m), lies nearly level
through the city's middle, and climbs north up Capitol Avenue to the Close (42 m). All round it wooded hills stand
beyond the walkable oval: smooth and green, no crags. The Cut crosses the basin at x -150 from hill to hill: a concrete
canal 22 m across and 9 m deep with near-vertical walls, a stream in its bed, and a ramp of steps up its south wall in
the west for whoever falls in. In Founders' Park in the west the Lido: a round pool 22 m in radius and 8 m deep,
drained, with a ramp up its south-south-west side, its rim a true plane. In the eastern hills the Bowl: four tiers of
5 m down to a stage 20 m in radius, and the stagehands' ramp winding down round the tiers. In the north-east Central
Station's cutting: an ellipse of flat ballast 4 to 5 m under the street with an embankment round it. Roads and pads
are levelled; the Mast's footing and the Close's court are true planes.

Terrain vertices carry the ground shader's layer weights (Content/Python/physis_fallow_tools.py: MI_FA_Ground): colour
R meadow turf, G trodden earth, B gravel and ballast, A 1 - charged (the Order's red seams); uv u asphalt, v paving
(the Lido's tiles, the Bowl's concrete, the Close's flags, the square). What is left is dark leaf-mould earth, which a
slow noise turns to moss in patches; rock comes from the slope, in the shader.

Scatter rows are [x, y, z (cm), pitch, yaw, roll, sx, sy, sz], keyed by mesh name, ready for the level build's
instanced actors; RULES gives each scattered mesh's (collides, cull distance cm, casts shadow), written beside the
scatter as scatter_rules.json.
"""
import functools
import json
import math
from pathlib import Path

from kit import *  # noqa: F401,F403
import kit as _kit
import physis_fallow_plan as plan

HALF_X, HALF_Y, CELL = plan.HALF_X, plan.HALF_Y, plan.CELL
NX, NY = int(round(2 * HALF_X / CELL)) + 1, int(round(2 * HALF_Y / CELL)) + 1
TILE_X, TILE_Y = (NX - 1) // plan.TILES_X, (NY - 1) // plan.TILES_Y
SEED = 1313
LIDO_POOL = .36                   # the lily pool's surface over the Lido's floor (the level lays SM_FT_Disc there)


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


def _shape():
    xs, ys = np.linspace(-HALF_X, HALF_X, NX), np.linspace(-HALF_Y, HALF_Y, NY)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    down = plan.SOUTH_Z + (plan.TOWN_Z - plan.SOUTH_Z) * sstep(plan.SOUTH_X, -330.0, X)
    base = down + (plan.NORTH_Z - plan.TOWN_Z) * sstep(110.0, plan.NORTH_X, X)
    base = base + plan.HILLS_Z * sstep(plan.HILLS_Y, 380.0, Y)
    # Roads and pads: how far each point is from the nearest, and how wide that one is.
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
    # A city's ground: long low swells where nothing levels them, a little rough underfoot off the streets.
    swell = 1.0 * nz(X, Y, SEED, 4, 1 / 140.0) + .3 * nz(X, Y, SEED + 7, 4, 1 / 24.0)
    H = base + swell * (1 - level)
    # Pads with a fixed height are true planes (the Lido's rim, the Mast's footing, the Close, the bridge's head).
    for px, py, radius, height in plan.PADS:
        if height is not None:
            flat = 1 - sstep(radius, radius + 10.0, np.hypot(X - px, Y - py))
            H = H * (1 - flat) + height * flat
    # Central Station's cutting: flat ballast under the street, an embankment round it.
    e = np.hypot((X - plan.CUTTING[0]) / plan.CUTTING_R[0], (Y - plan.CUTTING[1]) / plan.CUTTING_R[1])
    shore = plan.SHORE / np.minimum(plan.CUTTING_R[0], plan.CUTTING_R[1]) * .8
    cut_in = 1 - sstep(1.0, 1.0 + shore, e)
    bank = plan.CUTTING_Z + (H - plan.CUTTING_Z) * sstep(1.0, 1.0 + shore, e)
    H = np.where(e < 1.0 + shore, np.minimum(H, bank), H)
    H = np.where(e < 1.0, plan.CUTTING_Z, H)
    # The Lido: a pool with steep tiled walls round the Rock, and a ramp up its south-south-west side.
    sd = np.hypot(X - plan.LIDO[0], Y - plan.LIDO[1])
    floor_z = plan.LIDO_Z - plan.LIDO_DEPTH
    bowl = floor_z + plan.LIDO_DEPTH * sstep(plan.LIDO_R - 2.5, plan.LIDO_R, sd)
    H = np.where(sd < plan.LIDO_R, np.minimum(H, bowl), H)
    b = math.radians(plan.LIDO_RAMP_BEARING)
    ux, uy = math.cos(b), math.sin(b)
    along = (X - plan.LIDO[0]) * ux + (Y - plan.LIDO[1]) * uy
    side = np.abs(-(X - plan.LIDO[0]) * uy + (Y - plan.LIDO[1]) * ux)
    ramp = floor_z + .3 + np.clip(along - (plan.LIDO_R - 19.0), 0, None) * math.tan(math.radians(22.0))
    band = (1 - sstep(2.5, 4.0, side)) * (along > plan.LIDO_R - 20.0) * (along < plan.LIDO_R + 2.0)
    H = np.where(band > 0, np.where(sd < plan.LIDO_R + 1.0, np.maximum(H, H * (1 - band) + np.minimum(ramp, plan.LIDO_Z) * band), H), H)
    sink = 1 - sstep(plan.LIDO_R - 1.0, plan.LIDO_R + 1.0, sd)
    # The Bowl: four tiers down to its stage; the hill cut back to its terrace; the stagehands' ramp round the tiers.
    qd = np.hypot(X - plan.BOWL[0], Y - plan.BOWL[1])
    rim_z = plan.BOWL_RIM_Z
    terrace = 1 - sstep(plan.BOWL_R + 4.0, plan.BOWL_R + 16.0, qd)
    H = H * (1 - terrace) + rim_z * terrace
    step = (plan.BOWL_R - plan.BOWL_FLOOR_R) / plan.TIERS
    depth = np.where(qd <= plan.BOWL_FLOOR_R, plan.TIER * plan.TIERS, 0.0)
    for k in range(plan.TIERS):
        r_out = plan.BOWL_R - k * step
        face = sstep(r_out - 1.6, r_out, qd)          # each tier's face: 1.6 m of near-vertical wall
        inside = qd < r_out
        depth = np.where(inside & (qd > plan.BOWL_FLOOR_R), np.maximum(depth, plan.TIER * (k + 1) - plan.TIER * face), depth)
    depth = np.where(qd < plan.BOWL_FLOOR_R + 1.6, np.maximum(depth, plan.TIER * plan.TIERS - plan.TIER * sstep(plan.BOWL_FLOOR_R, plan.BOWL_FLOOR_R + 1.6, qd)), depth)
    angle = np.degrees(np.arctan2(Y - plan.BOWL[1], X - plan.BOWL[0])) % 360.0
    t = ((angle - plan.BOWL_RAMP_BEARING) % 360.0) / 360.0           # 0 at the ramp's head, 1 a full turn later
    road_r = plan.BOWL_R - 4.0 - t * (plan.BOWL_R - plan.BOWL_FLOOR_R - 6.0)
    on_haul = (np.abs(qd - road_r) < 3.2) & (qd < plan.BOWL_R)
    depth = np.where(on_haul, t * plan.TIER * plan.TIERS, depth)
    haul = on_haul.astype(np.float64)
    quarry = (qd < plan.BOWL_R).astype(np.float64)
    H = np.where(qd < plan.BOWL_R, np.minimum(H, rim_z - depth), H)
    # The Cut: a concrete canal, its walls near-vertical, its bed CUT_DEPTH under the towpaths, which run level.
    cut_x = plan.CUT_X + plan.CUT_WAVE * np.sin(Y / plan.CUT_PERIOD + .4)
    cut_d = np.abs(X - cut_x)
    beside = plan.rise_z(plan.CUT_X) + plan.HILLS_Z * sstep(plan.HILLS_Y, 380.0, Y)
    tow = 1 - sstep(plan.CUT_RIM + 5.0, plan.CUT_RIM + 12.0, cut_d)
    H = H * (1 - tow) + beside * tow
    bed = beside - plan.CUT_DEPTH + .15 * nz(X, Y, SEED + 3, 3, 1 / 14.0)
    canal = 1 - sstep(plan.CUT_RIM - 2.2, plan.CUT_RIM, cut_d)
    H = H * (1 - canal) + bed * canal
    # The steps out of the Cut: a cut up its south wall (it leads only south).
    south_wall = cut_x - plan.CUT_FLOOR
    up = south_wall - X
    band_r = 1 - sstep(3.0, 4.8, np.abs(Y - plan.CUT_STEPS_Y))
    ramp_r = bed + .4 + np.clip(up + 1.0, 0, None) * math.tan(math.radians(24.0))
    slip = band_r * (up > -2.0) * (up < 40.0)
    H = np.where(slip > 0, np.minimum(H, H * (1 - band_r) + np.maximum(ramp_r, bed) * band_r), H)
    # The hills: beyond the walkable oval the land climbs, smooth and wooded.
    rim = np.hypot(X / plan.RIM[0], Y / plan.RIM[1])
    climb = sstep(plan.RIM_START, plan.RIM_END, rim)
    H = H + plan.RIM_RISE * climb ** 1.4 * (.8 + .4 * (.5 + .5 * nz(X, Y, SEED + 19, 4, 1 / 110.0))) + 3.0 * climb * nz(X, Y, SEED + 11, 4, 1 / 40.0) \
        + 14.0 * sstep(1.05, 1.5, rim)
    gx, gy = np.gradient(H, CELL)
    forced = np.zeros(X.shape)
    for qx, qy, radius in plan.CHARGED:
        forced = np.maximum(forced, np.clip(1 - np.hypot(X - qx, Y - qy) / radius, 0, 1))
    return {'X': X, 'Y': Y, 'H': H.astype(np.float32), 'slope': np.hypot(gx, gy), 'path_d': path_d, 'path_half': path_half, 'road': road,
            'pad': pad, 'rim': rim, 'cutting': cut_in, 'cutting_e': e, 'sink': sink, 'bowl': quarry, 'haul': haul, 'cut_d': cut_d,
            'forced': forced, 'level': level, 'park': np.hypot(X - plan.LIDO[0], Y - plan.LIDO[1])}


@functools.lru_cache(maxsize=1)
def grid():
    return _shape()


def height_at(x, y):
    return sample(grid()['H'].astype(np.float64), x, y)


def layers():
    """The ground's layer weights (see the module's docstring)."""
    G = grid()
    X, Y = G['X'], G['Y']
    half = np.where(np.isfinite(G['path_d']), G['path_half'], 1.0)
    on_path = 1 - sstep(half * .8, half + 1.2, G['path_d'])
    cracks = .5 + .5 * noise2(X / 3.1, Y / 3.1, SEED + 41)
    # asphalt: the streets, broken where eleven winters have lifted it, grass along its edges
    asphalt = on_path * G['road'] * sstep(.10, .40, cracks + .35 * (1 - sstep(half * .5, half, G['path_d'])))
    track = on_path * (~G['road']) + .5 * on_path * G['road'] * (1 - asphalt)
    worn = sstep(.6, .85, .5 + .5 * nz(X, Y, SEED + 23, 3, 1 / 26.0))
    dirt = np.clip(np.maximum(track, .3 * worn), 0, 1)
    # paving: the Lido and its rim, the Bowl, the Close, the Mast's square, Orchard Square, the Crossing
    paving = np.maximum(G['sink'], G['bowl'] * (1 - G['haul'] * .4))
    for (px, py), r in ((plan.LIDO, plan.LIDO_R + 10.0), (plan.CLOSE, plan.RING_R + 4.0), (plan.MAST, plan.MAST_PAD - 2.0), (plan.SQUARE, 34.0),
                        (plan.CROSSING, 16.0), (plan.VERGE, 18.0)):
        paving = np.maximum(paving, 1 - sstep(r, r + 5.0, np.hypot(X - px, Y - py)))
    paving = np.clip(paving * (.75 + .25 * sstep(.2, .5, cracks)), 0, 1) * (1 - asphalt)
    gravel = np.maximum(1 - sstep(plan.CUT_FLOOR, plan.CUT_RIM + 1.0, G['cut_d']), G['cutting'] * .95)
    gravel = np.clip(gravel, 0, 1) * (1 - paving)
    hard = np.clip(asphalt + paving + gravel, 0, 1)
    lush = sstep(.15, .6, .5 + .5 * nz(X, Y, SEED + 211, 3, 1 / 90.0))
    in_park = 1 - sstep(plan.PARK_R - 10.0, plan.PARK_R + 10.0, G['park'])
    turf = np.clip((.45 + .5 * np.maximum(lush, in_park)) * (1 - hard) * (1 - dirt * .8), 0, 1)
    forced = np.clip(G['forced'] * .7 * (.55 + .45 * nz(X, Y, SEED + 31, 3, 1 / 12.0)), 0, 1)
    return {'turf': turf, 'dirt': dirt * (1 - hard), 'gravel': gravel, 'asphalt': np.clip(asphalt, 0, 1), 'paving': paving, 'forced': forced}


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
    return np.stack([a, b, c, d], 1).tolist()      # counter-clockwise seen from above


def terrain_tile(k):
    """SM_FT_Terrain_<i>_<j> (k = i * TILES_Y + j): one 320 m tile in world metres; neighbours share their edge rows.
    Colour and uv carry the layer weights (layers()); `normals` are the whole grid's, so seams shade as one."""
    i, j = divmod(k, plan.TILES_Y)
    G, L = grid(), _layers()
    xs, ys = slice(i * TILE_X, (i + 1) * TILE_X + 1), slice(j * TILE_Y, (j + 1) * TILE_Y + 1)
    px, py, ph = G['X'][xs, ys], G['Y'][xs, ys], G['H'][xs, ys].astype(np.float64)
    weights = np.stack([L['turf'][xs, ys], L['dirt'][xs, ys], L['gravel'][xs, ys], 1 - L['forced'][xs, ys]], -1).reshape(-1, 4)
    uv = np.stack([L['asphalt'][xs, ys], L['paving'][xs, ys]], -1).reshape(-1, 2)
    p = Part('SM_FT_Terrain_%d_%d' % (i, j), (GROUND,))
    p.add(np.stack([px.ravel(), py.ravel(), ph.ravel()], 1), _grid_faces(*px.shape), weights, 0, True, uv=uv)
    p.normals = vertex_normals()[xs, ys].reshape(-1, 3)
    return p


def cut_bed(y):
    """The Cut's bed height at y (metres), as _shape() cuts it (without its noise)."""
    return plan.rise_z(plan.CUT_X) + plan.hills(y) - plan.CUT_DEPTH


def canal_water():
    """SM_FT_Canal: the stream in the Cut's bed, in world metres: a ribbon along the canal from hill to hill, its
    surface plan.CUT_WATER over the bed. Slow, green, clear (MI_FA_Stream)."""
    p = Part('SM_FT_Canal', (WATER,))
    ys = np.arange(-plan.RIM[1] * 1.04, plan.RIM[1] * 1.04 + .1, 4.0)
    half = plan.CUT_FLOOR + 1.6
    v, faces = [], []
    surface = np.array([cut_bed(float(y)) for y in ys]) + plan.CUT_WATER
    kernel = np.ones(5) / 5.0
    smooth = np.convolve(np.pad(surface, 2, mode='edge'), kernel, mode='valid')
    for k, y in enumerate(ys):
        cx = plan.cut_x(float(y))
        for side in (-1.0, -.33, .33, 1.0):
            v.append((cx + side * half, float(y), float(smooth[k])))
    for k in range(len(ys) - 1):
        for c in range(3):
            a, b = k * 4 + c, (k + 1) * 4 + c
            faces.append([a, a + 1, b + 1, b])
    p.add(np.array(v, np.float64), faces, (.04, .07, .05), 0, True)
    p.normals = [(0.0, 0.0, 1.0)] * len(v)
    return p


def disc():
    """SM_FT_Disc: a disc of water 1 m in radius (the level and the scatter scale it): the Lido's lily pool, fountains and the
    puddles the night's rain left on every road. Centre pivot at its surface."""
    p = Part('SM_FT_Disc', (WATER,))
    sides = 48
    v = [(0.0, 0.0, 0.0)] + [(math.cos(math.tau * j / sides), math.sin(math.tau * j / sides), 0.0) for j in range(sides)]
    faces = [[0, 1 + j, 1 + (j + 1) % sides] for j in range(sides)]
    p.add(np.array(v, np.float64), faces, (.03, .04, .05), 0, True)
    p.normals = [(0.0, 0.0, 1.0)] * len(v)
    return p


PETAL_SHELLS = (3.5, 5.5, 8.5, 13.0, 20.0)    # radii (m) of the blossom's shells round Physis
PETAL_LOW, PETAL_HIGH = -4.0, 14.0            # their height about her


def petals():
    """SM_FT_Petals: the blossom coming down over the city once the Cipher is settled: five upright shells round the
    origin (the director keeps them on Physis), each a cylinder from 4 m under her to 14 m over. uv as Aithra's rain: u
    counts columns round the shell (three to a metre), v runs 0 at the foot to 1 at the top. MI_FA_Petals draws drifting
    petals in each column."""
    p = Part('SM_FT_Petals', (GLOW,))
    sides = 96
    for k, r in enumerate(PETAL_SHELLS):
        columns = round(math.tau * r * 3.0)
        v, uv, faces = [], [], []
        for j in range(sides + 1):
            a = math.tau * j / sides + k * .37
            for z, t in ((PETAL_LOW, 0.0), (PETAL_HIGH, 1.0)):
                v.append((math.cos(a) * r, math.sin(a) * r, z))
                uv.append((columns * j / sides + k * 31.0, t))
        for j in range(sides):
            faces.append([j * 2, j * 2 + 1, j * 2 + 3, j * 2 + 2])
        p.add(np.array(v, np.float64), faces, (.9, .75, .8), 0, True, uv=np.array(uv, np.float64))
    return p


# ---------------------------------------------------------------- scatter

# mesh -> (collides, cull distance cm (0 never), casts shadow): what the level build gives each instanced mesh.
RULES = {}
_SOLID, _PROP, _TREE = (True, 0, True), (True, 30000, True), (True, 0, True)
for _n in ('SM_FN_Block0', 'SM_FN_Block1', 'SM_FN_Block2', 'SM_FN_Block3', 'SM_DN_House0', 'SM_DN_House1', 'SM_DN_House2', 'SM_FN_Tram', 'SM_FN_Bandstand',
           'SM_FN_Fountain', 'SM_FN_Statue', 'SM_DN_Rail', 'SM_DN_Wagon'):
    RULES[_n] = _SOLID
for _n in ('SM_FN_TramMast', 'SM_FN_Lamp', 'SM_FN_Car0', 'SM_FN_Car1', 'SM_FN_Car2', 'SM_FN_Bench', 'SM_FN_BusStop', 'SM_FN_Planter', 'SM_GS_Hydrant',
           'SM_GS_TrashCan', 'SM_GS_BarrierA', 'SM_GS_BarrierB', 'SM_GS_Boulder'):
    RULES[_n] = _PROP
for _n in ('SM_GV_Birch', 'SM_GV_Beech', 'SM_GV_Oak', 'SM_GV_Pine', 'SM_GV_Snag', 'SM_FV_Blossom0', 'SM_FV_Blossom1'):
    RULES[_n] = _TREE
for _n in ('SM_GV_Sapling',):
    RULES[_n] = (False, 22000, True)
for _n in ('SM_GV_Bush', 'SM_GS_ShrubA', 'SM_GS_ShrubB', 'SM_GS_ShrubC', 'SM_GS_ShrubD', 'SM_FV_Ivy0', 'SM_FV_Ivy1', 'SM_FV_Ivy2', 'SM_FV_Wisteria'):
    RULES[_n] = (False, 18000, True)
for _n in ('SM_GS_MossRockA', 'SM_GS_MossRockC', 'SM_GS_MossRockF', 'SM_GS_Stone', 'SM_GS_LogA', 'SM_GS_StumpA'):
    RULES[_n] = (False, 20000, True)
for _n in ('SM_GV_Grass',):
    RULES[_n] = (False, 6500, False)
for _n in ('SM_GS_FernA', 'SM_GS_FernB', 'SM_GS_FernC', 'SM_GS_FernD', 'SM_GV_Flowers', 'SM_CV_FlowersBlue', 'SM_CV_FlowersRed', 'SM_CV_FlowersWhite',
           'SM_GV_Reeds', 'SM_GS_NettleA', 'SM_GS_NettleC'):
    RULES[_n] = (False, 9000, False)
for _n in ('SM_FV_Meadow0', 'SM_FV_Meadow1', 'SM_FV_Meadow2', 'SM_GS_DandelionA', 'SM_GS_DandelionB', 'SM_GS_DandelionC', 'SM_GS_PeriwinkleA',
           'SM_GS_PeriwinkleC', 'SM_GS_SorrelA', 'SM_GS_SorrelC', 'SM_GS_HerbA', 'SM_GS_HerbC', 'SM_GS_WeedA', 'SM_GS_WeedC', 'SM_GS_WeedE', 'SM_GV_Lily'):
    RULES[_n] = (False, 7000, False)
RULES['SM_FT_Disc'] = (False, 14000, False)

# The city's buildings: mesh -> (half depth along x, half width along y). Fronts (+x) face the street.
BLOCKS = {'SM_FN_Block0': (8.0, 12.0), 'SM_FN_Block1': (6.0, 10.0), 'SM_FN_Block2': (9.0, 9.0), 'SM_FN_Block3': (5.0, 14.0),
          'SM_DN_House0': (4.6, 4.0), 'SM_DN_House1': (4.2, 5.4), 'SM_DN_House2': (3.6, 3.6)}
CENTRE = (60.0, 0.0)              # where the city stood tallest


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
    cut = G['cut_d'] < plan.CUT_RIM + 3.0
    lido = G['park'] < plan.LIDO_R + 3.0
    bowl = np.hypot(X - plan.BOWL[0], Y - plan.BOWL[1]) < plan.BOWL_R + 3.0
    cutting = G['cutting_e'] < 1.0 + plan.SHORE / 44.0 * .8 + .03
    ring = np.hypot(X - plan.CLOSE[0], Y - plan.CLOSE[1]) < plan.RING_R + 4.0
    mast = np.hypot(X - plan.MAST[0], Y - plan.MAST[1]) < plan.MAST_PAD + 2.0
    walk = G['rim'] < .9
    special = cut | lido | bowl | cutting | ring | mast
    on_path = G['path_d'] < G['path_half'] + .5
    open_ground = walk & ~special & ~keep & ~on_path
    rows = {}
    # An occupancy grid at 1 m: what stands where (buildings, trees, cars), so nothing is put through anything.
    OX, OY = int(2 * HALF_X), int(2 * HALF_Y)
    occ = np.zeros((OX, OY), bool)
    built = np.zeros((OX, OY), bool)          # buildings only (plants may stand close to trees, never inside a block)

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

    def put(name, x, y, scale, sink=0.0, yaw=None, tilt=0.0, z=None):
        x, y = np.atleast_1d(np.asarray(x, np.float64)), np.atleast_1d(np.asarray(y, np.float64))
        zz = (sample(H, x, y) - sink) if z is None else np.broadcast_to(np.asarray(z, np.float64), x.shape)
        out = rows.setdefault(name, [])
        for k in range(len(x)):
            out.append(_row(x[k], y[k], zz[k], rng.uniform(0, 360) if yaw is None else (yaw[k] if np.ndim(yaw) else yaw), rng.uniform(-tilt, tilt),
                            rng.uniform(-tilt, tilt), scale[k] if np.ndim(scale) else scale))

    def ok_spot(x, y, r):
        """Open ground for something r metres across: in the basin, off every path, clear of every set piece."""
        for dx, dy in ((0, 0), (r, 0), (-r, 0), (0, r), (0, -r)):
            i, j = int(round((x + dx + HALF_X) / CELL)), int(round((y + dy + HALF_Y) / CELL))
            if not (0 <= i < NX and 0 <= j < NY) or not open_ground[i, j]:
                return False
        return True

    def spread(x, y, hx, hy, yaw):
        a = math.radians(yaw)
        pts = [(x + sx * hx * math.cos(a) - sy * hy * math.sin(a), y + sx * hx * math.sin(a) + sy * hy * math.cos(a)) for sx in (-1, 0, 1) for sy in (-1, 0, 1)]
        return pts

    # ---- the city's blocks: along both sides of every street and lane, fronts to it, a second row behind; tall toward the
    # middle and up Capitol Avenue, terraces and arcades between, the old company houses at the edges.
    blocks = []

    def try_block(mesh, x_, y_, face):
        hx, hy = BLOCKS[mesh]
        pts = spread(x_, y_, hx + 1.0, hy + 1.0, face)
        if not all(ok_spot(px, py, .5) for px, py in pts):
            return False
        if _path_gap(x_, y_) < min(hx, hy) + 1.5 or any(_path_gap(px, py) < 1.0 for px, py in pts):
            return False
        if not all(free(px, py, 1.0) for px, py in pts):
            return False
        zs = [float(sample(H, px, py)) for px, py in spread(x_, y_, hx, hy, face)]
        if max(zs) - min(zs) > 2.6:
            return False
        z = min(zs) - .2
        rows.setdefault(mesh, []).append(_row(x_, y_, z, face))
        mark_rect(x_, y_, hx + .5, hy + .5, face)
        blocks.append((mesh, x_, y_, z, face))
        return True

    def kind_at(x_, y_, lane):
        central = math.exp(-((math.hypot(x_ - CENTRE[0], y_ - CENTRE[1])) / 190.0) ** 2)
        avenue = math.exp(-(abs(y_) / 60.0) ** 2) * (1.0 if x_ > -60.0 else 0.0)
        tall = max(central, avenue * .8)
        roll = rng.uniform()
        if x_ < -385.0 or (lane and roll < .5 and tall < .5):
            return ('SM_DN_House0', 'SM_DN_House1', 'SM_DN_House2')[int(rng.integers(0, 3))]
        if roll < .30 * tall:
            return 'SM_FN_Block2'
        if roll < .30 * tall + .30 * (.4 + tall):
            return 'SM_FN_Block0'
        return 'SM_FN_Block1' if rng.uniform() < .6 else 'SM_FN_Block3'

    for name, kind, half, points in plan.PATHS:
        lane = kind != 'road'
        if name in ('Park Path', 'Orchard Walk'):
            continue
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            length = math.hypot(bx - ax, by - ay)
            ux, uy = (bx - ax) / length, (by - ay) / length
            for side in (-1, 1):
                for row_k in (0, 1, 2):
                    d = 3.0
                    while d < length - 2.0:
                        px, py = ax + ux * d, ay + uy * d
                        mesh = kind_at(px, py, lane)
                        hx, hy = BLOCKS[mesh]
                        d += hy
                        back = 0.0 if row_k == 0 else row_k * (2 * hx + rng.uniform(9.0, 15.0))
                        off = half + (6.0 if not lane else 3.5) + hx + back
                        x_, y_ = ax + ux * d - uy * side * off, ay + uy * d + ux * side * off
                        face = math.degrees(math.atan2(-ux * side, uy * side))
                        if rng.uniform() < (.92, .75, .5)[row_k] and plan.in_park(x_, y_, hx) is False:
                            try_block(mesh, x_, y_, face)
                        d += hy + (rng.uniform(6.0, 14.0) if rng.uniform() < .3 else rng.uniform(1.5, 3.0))
    # Lone buildings in the lots no street reaches, so no quarter of the city is empty.
    x, y = candidates(36.0)
    for a, b in zip(x, y):
        if rng.uniform() < .8 and not plan.in_park(a, b, 16.0) and plan.rim(a, b) < .84:
            try_block(kind_at(a, b, False), float(a), float(b), float(rng.choice((0.0, 90.0, 180.0, 270.0)) + rng.uniform(-8, 8)))

    # ---- what grows on the blocks: shrubs, saplings, ferns, grass and ivy mats on every roof and ledge, ivy curtains
    # down the walls.
    roof_plants = ('SM_GV_Bush', 'SM_GS_ShrubA', 'SM_GS_ShrubB', 'SM_GS_ShrubC', 'SM_GS_ShrubD', 'SM_GV_Sapling', 'SM_GS_FernA', 'SM_GS_FernC', 'SM_FV_Ivy1',
                   'SM_GV_Grass', 'SM_GV_Grass', 'SM_GV_Grass', 'SM_GV_Flowers', 'SM_GS_WeedA')
    for mesh, bx_, by_, bz, face in blocks:
        a = math.radians(face)
        ca, sa = math.cos(a), math.sin(a)
        hx, hy = BLOCKS[mesh]
        for (rz, x0, x1, y0, y1) in _kit.ROOFS.get(mesh, ()):
            n = int((x1 - x0) * (y1 - y0) / 9.0)
            for k in range(n):
                lx, ly = rng.uniform(x0, x1), rng.uniform(y0, y1)
                name = roof_plants[int(rng.integers(0, len(roof_plants)))]
                s = rng.uniform(.7, 1.15) if name != 'SM_GV_Sapling' else rng.uniform(.5, .9)
                put(name, bx_ + lx * ca - ly * sa, by_ + lx * sa + ly * ca, s, z=bz + rz - .05)
        if mesh.startswith('SM_FN_Block'):
            top = {'SM_FN_Block0': 18.0, 'SM_FN_Block1': 10.9, 'SM_FN_Block2': 21.0, 'SM_FN_Block3': 5.3}[mesh]
            for k in range(3 if mesh != 'SM_FN_Block3' else 2):
                sidek = int(rng.integers(0, 3))          # 0 the front, 1 and 2 the ends
                if sidek == 0:
                    lx, ly, yaw_ = hx + .25, rng.uniform(-hy + 2.5, hy - 2.5), face
                else:
                    s_ = 1 if sidek == 1 else -1
                    lx, ly, yaw_ = rng.uniform(-hx + 2.5, hx - 2.5), s_ * (hy + .25), face + 90.0 * s_
                zt = bz + min(top, rng.choice((7.4, 11.0, 14.6, top)))
                put('SM_FV_Ivy0', bx_ + lx * ca - ly * sa, by_ + lx * sa + ly * ca, (1.0, rng.uniform(.8, 1.3), rng.uniform(.8, 1.2)), yaw=yaw_, z=zt)

    # ---- the streets: lamps, the tramway's masts and trams, cars where they stopped, shelters, benches, planters.
    cars = ('SM_FN_Car0', 'SM_FN_Car1', 'SM_FN_Car2')
    for name, kind, half, points in plan.PATHS:
        if kind != 'road':
            continue
        tramway = name in ('Parkway', 'Tram Street', 'Capitol Avenue')
        lamp_d, mast_d, car_d, thing_d, tram_d = 12.0, 6.0, 20.0, 9.0, 34.0
        lamp_side = 1
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            length = math.hypot(bx - ax, by - ay)
            ux, uy = (bx - ax) / length, (by - ay) / length
            head = math.degrees(math.atan2(uy, ux))

            def at(d, off):
                return ax + ux * d + uy * off, ay + uy * d - ux * off

            def clear(x_, y_, r=.6):
                i, j = int(round((x_ + HALF_X) / CELL)), int(round((y_ + HALF_Y) / CELL))
                return 0 <= i < NX and 0 <= j < NY and not keep[i, j] and not special[i, j] and walk[i, j] and free(x_, y_, r)
            while lamp_d < length:
                lamp_side = -lamp_side
                x_, y_ = at(lamp_d, lamp_side * (half + 1.3))
                if clear(x_, y_):
                    put('SM_FN_Lamp', x_, y_, 1.0, sink=.08, yaw=head + (90.0 if lamp_side > 0 else -90.0), tilt=1.5)
                    mark(x_, y_, .6)
                lamp_d += 32.0
            lamp_d -= length
            while tramway and mast_d < length:
                x_, y_ = at(mast_d, -(half + .9))
                if clear(x_, y_):
                    put('SM_FN_TramMast', x_, y_, 1.0, sink=.08, yaw=head + 180.0)
                    mark(x_, y_, .6)
                mast_d += 28.0
            mast_d -= length if tramway else 0.0
            while tramway and tram_d < length:
                x_, y_ = at(tram_d, -(half - 2.4))
                if clear(x_, y_, 3.0) and all(clear(*at(tram_d + q, -(half - 2.4)), 1.5) for q in (-6.5, 6.5)):
                    put('SM_FN_Tram', x_, y_, 1.0, sink=.05, yaw=head + rng.uniform(-1.5, 1.5))
                    for q in (-6.0, -3.0, 0.0, 3.0, 6.0):
                        mark(*at(tram_d + q, -(half - 2.4)), 1.8)
                tram_d += rng.uniform(70.0, 110.0)
            tram_d -= length if tramway else 0.0
            while car_d < length:
                side = 1 if rng.uniform() < .7 else -1
                stray = rng.uniform() < .2
                x_, y_ = at(car_d, side * (half - 1.25) if not stray else rng.uniform(1.6, half - 2.0))
                if clear(x_, y_, 1.9) and rng.uniform() < .8:
                    put(cars[int(rng.integers(0, 3))], x_, y_, 1.0, sink=.04, yaw=head + (0.0 if side > 0 else 180.0) + (rng.uniform(-35, 35) if stray else rng.uniform(-4, 4)))
                    for q in (-1.4, 0.0, 1.4):
                        mark(x_ + ux * q, y_ + uy * q, 1.3)
                car_d += rng.uniform(10.0, 24.0)
            car_d -= length
            while thing_d < length:
                side = 1 if rng.uniform() < .5 else -1
                x_, y_ = at(thing_d, side * (half + 2.0))
                roll = rng.uniform()
                which = 'SM_FN_Bench' if roll < .3 else 'SM_FN_Planter' if roll < .55 else 'SM_GS_TrashCan' if roll < .68 else 'SM_GS_Hydrant' if roll < .8 else \
                    'SM_FN_BusStop' if roll < .9 else 'SM_GS_BarrierA'
                if clear(x_, y_, .9):
                    toward = head + (90.0 if side > 0 else -90.0)        # facing the street
                    put(which, x_, y_, 1.0, sink=.03, yaw=toward + (90.0 if which == 'SM_FN_Planter' else 0.0) + rng.uniform(-6, 6))
                    mark(x_, y_, 1.4 if which in ('SM_FN_BusStop', 'SM_FN_Planter') else .8)
                thing_d += rng.uniform(7.0, 15.0)
            thing_d -= length
    # The park's own: a bandstand, a dry fountain, two founders in bronze; one more on the avenue, one by the Crossing.
    for mesh, (x_, y_), yaw_, r in (('SM_FN_Bandstand', (-84.0, -262.0), 60.0, 6.0), ('SM_FN_Fountain', (16.0, -176.0), 0.0, 4.5), ('SM_FN_Statue', (-74.0, -196.0), 100.0, 2.0),
                                    ('SM_FN_Statue', (-52.0, 46.0), 200.0, 2.0), ('SM_FN_Statue', (152.0, 8.0), 270.0, 2.0), ('SM_FN_Fountain', (-208.0, 46.0), 0.0, 4.5),
                                    ('SM_FN_Statue', (-360.0, 24.0), 20.0, 2.0)):
        if ok_spot(x_, y_, r) and free(x_, y_, r):
            put(mesh, x_, y_, 1.0, sink=.1, yaw=yaw_)
            mark(x_, y_, r)
            built[cell(x_, y_)] = True
    for k in range(10):
        a = math.tau * k / 10 + .3
        x_, y_ = plan.LIDO[0] + math.cos(a) * (plan.LIDO_R + 16.5), plan.LIDO[1] + math.sin(a) * (plan.LIDO_R + 16.5)
        if ok_spot(x_, y_, 1.0) and free(x_, y_, 1.0):
            put('SM_FN_Bench', x_, y_, 1.0, sink=.03, yaw=math.degrees(a) + 180.0)
            mark(x_, y_, 1.0)

    # ---- the station's cutting: four tracks under the shed and out north, wagons left on them, growth between.
    for ty in (-30.0, -18.0, 18.0, 30.0):
        y_ = plan.CUTTING[1] + ty
        reach = plan.CUTTING_R[0] * math.sqrt(max(0.0, 1 - (ty / plan.CUTTING_R[1]) ** 2)) - 8.0
        xs_ = np.arange(plan.CUTTING[0] - reach + 6.0, plan.CUTTING[0] + reach - 5.9, 12.0)
        put('SM_DN_Rail', xs_, np.full(len(xs_), y_), 1.0, yaw=0.0, z=plan.CUTTING_Z - .02)
        for x_ in xs_[2::4]:
            if rng.uniform() < .6:
                put('SM_DN_Wagon', float(x_) + rng.uniform(-3, 3), y_, 1.0, yaw=0.0 if rng.uniform() < .5 else 180.0, z=plan.CUTTING_Z + .25)
                for q in (-5.0, 0.0, 5.0):
                    mark(float(x_) + q, y_, 2.2)
        for x_ in xs_:
            mark(float(x_), y_, 1.8)

    # ---- trees: the Grove's, a wood in every lot no building stands on, thick toward the hills; cherries in flower
    # along the Parkway and Capitol Avenue, in rows in the orchard, loose in the park.
    wood = .5 + .5 * nz(X, Y, SEED + 301, 3, 1 / 110.0)
    for name, kind, half, points in plan.PATHS:
        if name not in ('Parkway', 'Capitol Avenue', 'Tram Street'):
            continue
        carried = 8.0
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            length = math.hypot(bx - ax, by - ay)
            ux, uy = (bx - ax) / length, (by - ay) / length
            d = carried
            while d < length:
                for side in (-1, 1):
                    x_, y_ = ax + ux * d + uy * side * (half + 2.7), ay + uy * d - ux * side * (half + 2.7)
                    if ok_spot(x_, y_, 1.0) and free(x_, y_, 1.0) and rng.uniform() < .85:
                        put('SM_FV_Blossom%d' % (rng.uniform() < .35), x_, y_, float(rng.uniform(.85, 1.2)), sink=.15, tilt=2.0)
                        mark(x_, y_, 1.4)
                d += 15.0
            carried = d - length
    for i in range(-4, 5):
        for j in range(-4, 5):
            x_, y_ = plan.ORCHARD[0] + i * 8.0 + (j % 2) * 2.0, plan.ORCHARD[1] + j * 8.0
            if math.hypot(i, j) * 8.0 < 13.0 or not ok_spot(x_, y_, 1.0) or not free(x_, y_, 1.6):
                continue
            put('SM_FV_Blossom%d' % (rng.uniform() < .5), x_, y_, float(rng.uniform(.8, 1.1)), sink=.15, tilt=2.0)
            mark(x_, y_, 1.4)
    x, y = candidates(13.0, plan.LIDO[0] - plan.PARK_R, plan.LIDO[0] + plan.PARK_R, plan.LIDO[1] - plan.PARK_R, plan.LIDO[1] + plan.PARK_R)
    for a, b in zip(x, y):
        if ok_spot(a, b, 1.0) and free(a, b, 2.0) and plan.in_park(a, b) and rng.uniform() < .55:
            put('SM_FV_Blossom%d' % (rng.uniform() < .5), a, b, float(rng.uniform(.9, 1.3)), sink=.15, tilt=2.0)
            mark(a, b, 1.6)
    x, y = candidates(5.6)
    w_ = sample(wood, x, y)
    rimward = np.clip((sample(G['rim'], x, y) - .3) / .55, 0, 1)
    park = sample(G['park'], x, y) < plan.PARK_R
    want = np.where(park, .1, np.clip(.25 + (w_ - .35) * 1.6, .12, .95) * (.55 + .45 * rimward))
    ok = pick(open_ground, x, y) & (sample(G['path_d'], x, y) - sample(G['path_half'], x, y) > 3.0) & (sample(G['slope'], x, y) < .55) & (rng.uniform(0, 1, len(x)) < want)
    for a, b in zip(x[ok], y[ok]):
        if not free(a, b, 1.6):
            continue
        roll = rng.uniform()
        kind = 'SM_GV_Birch' if roll < .34 else 'SM_GV_Beech' if roll < .60 else 'SM_GV_Oak' if roll < .82 else 'SM_GV_Pine' if roll < .96 else 'SM_GV_Snag'
        put(kind, a, b, float(rng.uniform(.8, 1.45)), sink=.25, tilt=3.0)
        mark(a, b, 1.5)
    # the hills, beyond the walkable oval: a continuous wood (nobody walks there)
    x, y = candidates(8.5)
    r_ = sample(G['rim'], x, y)
    ok = (r_ > .9) & (r_ < 1.16) & (sample(G['slope'], x, y) < 1.0) & (rng.uniform(0, 1, len(x)) < .7) & (np.abs(x - plan.CUT_X) > plan.CUT_RIM + 6.0)
    roll = rng.uniform(0, 1, ok.sum())
    for kind, lo_, hi_ in (('SM_GV_Beech', 0.0, .35), ('SM_GV_Oak', .35, .65), ('SM_GV_Birch', .65, .85), ('SM_GV_Pine', .85, 1.01)):
        sel = (roll >= lo_) & (roll < hi_)
        put(kind, x[ok][sel], y[ok][sel], rng.uniform(1.0, 1.7, sel.sum()), sink=.4, tilt=4.0)
    x, y = candidates(12.0, -HALF_X + 4, HALF_X - 4, -HALF_Y + 4, HALF_Y - 4)
    r_ = sample(G['rim'], x, y)
    ok = (r_ >= 1.16) & (rng.uniform(0, 1, len(x)) < .62) & (np.abs(x - plan.CUT_X) > plan.CUT_RIM + 6.0)
    roll = rng.uniform(0, 1, ok.sum())
    for kind, lo_, hi_ in (('SM_GV_Beech', 0.0, .4), ('SM_GV_Oak', .4, .75), ('SM_GV_Pine', .75, 1.01)):
        sel = (roll >= lo_) & (roll < hi_)
        put(kind, x[ok][sel], y[ok][sel], rng.uniform(1.5, 2.3, sel.sum()), sink=.6, tilt=4.0)

    # ---- under and between: saplings, bushes and shrubs everywhere a gap is, hard against the buildings and through
    # their fallen corners; ferns in the shade; moss-grown rock and fallen wood.
    not_built = lambda x_, y_: free_many(x_, y_, built)
    x, y = candidates(4.4)
    ok = pick(open_ground, x, y) & not_built(x, y) & (rng.uniform(0, 1, len(x)) < .30 + .25 * sample(wood, x, y)) & \
        (sample(G['path_d'], x, y) - sample(G['path_half'], x, y) > 1.2)
    x, y = x[ok], y[ok]
    which = rng.integers(0, 10, len(x))
    for name, sel, s0, s1 in (('SM_GV_Sapling', which < 2, .8, 1.4), ('SM_GV_Bush', (which >= 2) & (which < 5), .8, 1.5), ('SM_GS_ShrubA', which == 5, .9, 1.5),
                              ('SM_GS_ShrubB', which == 6, .9, 1.5), ('SM_GS_ShrubC', which == 7, .9, 1.5), ('SM_GS_ShrubD', which >= 8, .9, 1.5)):
        put(name, x[sel], y[sel], rng.uniform(s0, s1, sel.sum()), sink=.08, tilt=5.0)
    x, y = candidates(3.6)
    ok = pick(open_ground, x, y) & not_built(x, y) & (rng.uniform(0, 1, len(x)) < np.clip((sample(wood, x, y) - .3) * 1.6, .05, .7))
    x, y = x[ok], y[ok]
    which = rng.integers(0, 4, len(x))
    for k, name in enumerate(('SM_GS_FernA', 'SM_GS_FernB', 'SM_GS_FernC', 'SM_GS_FernD')):
        put(name, x[which == k], y[which == k], rng.uniform(1.1, 1.8, (which == k).sum()), sink=.03, tilt=6.0)
    x, y = candidates(15.0)
    ok = pick(open_ground, x, y) & not_built(x, y) & (rng.uniform(0, 1, len(x)) < .5) & (sample(G['path_d'], x, y) - sample(G['path_half'], x, y) > 2.0)
    x, y = x[ok], y[ok]
    which = rng.integers(0, 6, len(x))
    for k, name in enumerate(('SM_GS_MossRockA', 'SM_GS_MossRockC', 'SM_GS_MossRockF', 'SM_GS_Stone', 'SM_GS_LogA', 'SM_GS_StumpA')):
        put(name, x[which == k], y[which == k], rng.uniform(.8, 1.6, (which == k).sum()), sink=.12, tilt=8.0)
    # ivy on what stands in the streets: up every third lamp and mast, mats over cars' bonnets and the kerbs
    for name in ('SM_FN_Lamp', 'SM_FN_TramMast'):
        for r in rows.get(name, [])[::3]:
            put('SM_FV_Ivy2', r[0] / 100, r[1] / 100, (1.0, 1.0, rng.uniform(.5, .85)), z=r[2] / 100 + .1)
    x, y = candidates(9.0)
    edge = sample(G['path_d'], x, y) - sample(G['path_half'], x, y)
    ok = pick(walk & ~special & ~keep, x, y) & not_built(x, y) & (edge > -1.6) & (edge < 3.0) & (rng.uniform(0, 1, len(x)) < .45)
    put('SM_FV_Ivy1', x[ok], y[ok], rng.uniform(.6, 1.2, ok.sum()), sink=.12)
    # wisteria along the park's edge railings and between the avenue's lamps
    lamps = rows.get('SM_FN_Lamp', [])
    for r in lamps[::4]:
        put('SM_FV_Wisteria', r[0] / 100, r[1] / 100, 1.0, yaw=r[4] + 90.0, z=r[2] / 100 + 5.6)

    # ---- the meadow: grass wherever earth shows, thick; flowers through it, thickest in the park, round the square
    # and along every street's edge, and coming up through the streets' cracks.
    L = _layers()
    soft = 1 - np.clip(L['asphalt'] + L['paving'] + L['gravel'], 0, 1)
    grassy = walk & ~keep & ~cut & ~lido & ~bowl & ~ring & ~mast & (G['cutting_e'] > 1.0)
    x, y = candidates(2.05)
    lush = .5 + .5 * sample(nz(X, Y, SEED + 311, 3, 1 / 40.0), x, y)
    ok = pick(grassy, x, y) & not_built(x, y) & (sample(G['slope'], x, y) < .7) & (rng.uniform(0, 1, len(x)) < (.42 + .4 * lush) * sample(soft, x, y))
    put('SM_GV_Grass', x[ok], y[ok], rng.uniform(.65, 1.15, ok.sum()), sink=.05, tilt=8.0)
    # grass on the cutting's ballast between the tracks, on the Bowl's tiers and in the Close's and the Mast's joints
    x, y = candidates(3.0)
    thin = (sample(G['cutting_e'], x, y) < 1.0) | (pick(bowl, x, y) & (sample(G['slope'], x, y) < .3)) | pick(ring | mast, x, y)
    clear_k = ~pick(keep, x, y) | pick(ring | mast, x, y)
    court = (np.hypot(x - plan.CLOSE[0], y - plan.CLOSE[1]) < plan.RING_R - 3.0) | (np.hypot(x - plan.MAST[0], y - plan.MAST[1]) < plan.LEG + 8.0)
    ok = thin & clear_k & ~court & free_many(x, y) & (rng.uniform(0, 1, len(x)) < .4) & (np.hypot(x - plan.BOWL[0], y - plan.BOWL[1]) > plan.BOWL_FLOOR_R + 2.0)
    ok &= np.hypot(x - plan.CABIN[0], y - plan.CABIN[1]) > plan.CABIN_R + 2.0
    put('SM_GV_Grass', x[ok], y[ok], rng.uniform(.6, 1.0, ok.sum()), sink=.05, tilt=8.0)
    # flowers
    x, y = candidates(1.8)
    edge = np.clip(1 - np.abs(sample(G['path_d'], x, y) - sample(G['path_half'], x, y) - 2.0) / 3.5, 0, 1)
    parky = np.clip(1 - sample(G['park'], x, y) / (plan.PARK_R + 10.0), 0, 1) ** .5
    sq = np.clip(1 - np.hypot(x - plan.SQUARE[0], y - plan.SQUARE[1]) / 90.0, 0, 1)
    patch = .5 + .5 * sample(nz(X, Y, SEED + 331, 3, 1 / 28.0), x, y)
    want = np.clip(.12 + .45 * edge + .6 * parky + .4 * sq, 0, .85) * (.35 + .9 * patch)
    ok = pick(grassy, x, y) & not_built(x, y) & (sample(G['slope'], x, y) < .6) & (rng.uniform(0, 1, len(x)) < want * np.clip(sample(soft, x, y) + .15, 0, 1))
    x, y = x[ok], y[ok]
    kinds = (('SM_FV_Meadow0', .12, .8, 1.3), ('SM_FV_Meadow1', .11, .8, 1.3), ('SM_FV_Meadow2', .13, .8, 1.3), ('SM_GV_Flowers', .12, .8, 1.3),
             ('SM_CV_FlowersBlue', .05, .7, 1.1), ('SM_CV_FlowersRed', .05, .7, 1.1), ('SM_CV_FlowersWhite', .06, .7, 1.1), ('SM_GS_DandelionA', .05, 1.0, 1.6),
             ('SM_GS_DandelionB', .05, 1.0, 1.6), ('SM_GS_DandelionC', .04, 1.0, 1.6), ('SM_GS_PeriwinkleA', .04, 1.0, 1.6), ('SM_GS_PeriwinkleC', .04, 1.0, 1.6),
             ('SM_GS_SorrelA', .03, 1.0, 1.6), ('SM_GS_SorrelC', .03, 1.0, 1.6), ('SM_GS_HerbA', .03, 1.0, 1.6), ('SM_GS_HerbC', .03, 1.0, 1.6),
             ('SM_GS_NettleA', .03, 1.0, 1.5), ('SM_GS_NettleC', .03, 1.0, 1.5))
    # each kind grows in drifts: a noise of its own picks where it leads
    score = np.stack([np.log(share) + 1.6 * sample(nz(X, Y, SEED + 400 + 7 * k, 2, 1 / 22.0), x, y) + rng.gumbel(0, 1, len(x)) for k, (_n2, share, _a, _b) in enumerate(kinds)])
    lead = score.argmax(0)
    for k, (name, _share, s0, s1) in enumerate(kinds):
        sel = lead == k
        put(name, x[sel], y[sel], rng.uniform(s0, s1, sel.sum()), sink=.03, tilt=6.0)
    # weeds through the asphalt and the paving, where it has cracked
    x, y = candidates(4.2)
    hard_ = 1 - sample(soft, x, y)
    ok = pick(walk & ~cut & ~lido, x, y) & free_many(x, y) & (hard_ > .2) & (hard_ < .95) & (rng.uniform(0, 1, len(x)) < .5) & ~pick(ring | mast | bowl, x, y) & \
        (sample(G['cutting_e'], x, y) > 1.0)
    x, y = x[ok], y[ok]
    which = rng.integers(0, 5, len(x))
    for k, name in enumerate(('SM_GS_WeedA', 'SM_GS_WeedC', 'SM_GS_WeedE', 'SM_GS_DandelionA', 'SM_GV_Grass')):
        put(name, x[which == k], y[which == k], rng.uniform(.6, 1.0, (which == k).sum()) * (1.4 if 'GS_' in name else 1.0), sink=.03, tilt=6.0)

    # ---- water: reeds along the Cut's bed and lilies on its stream; reeds round the Lido's floor and lilies on its pool;
    # puddles the night's rain left on the streets.
    ys_ = np.arange(-plan.RIM[1] * .92, plan.RIM[1] * .92, 2.2) + rng.uniform(-1, 1, len(np.arange(-plan.RIM[1] * .92, plan.RIM[1] * .92, 2.2)))
    for side in (-1, 1):
        keep_ = (np.abs(ys_ - plan.TRAM_Y) > 5.0) & (np.abs(ys_ - plan.CUT_STEPS_Y) > 7.0) & (rng.uniform(0, 1, len(ys_)) < .7)
        rx = np.array([plan.cut_x(v) for v in ys_]) + side * (plan.CUT_FLOOR - rng.uniform(.4, 2.4, len(ys_)))
        put('SM_GV_Reeds', rx[keep_], ys_[keep_], rng.uniform(.8, 1.3, keep_.sum()), sink=.05, tilt=4.0)
    keep_ = (np.abs(ys_ - plan.TRAM_Y) > 4.0) & (rng.uniform(0, 1, len(ys_)) < .3)
    rx = np.array([plan.cut_x(v) for v in ys_]) + rng.uniform(-plan.CUT_FLOOR + 2.5, plan.CUT_FLOOR - 2.5, len(ys_))
    put('SM_GV_Lily', rx[keep_], ys_[keep_], rng.uniform(.8, 1.3, keep_.sum()), z=np.array([cut_bed(float(v)) for v in ys_[keep_]]) + plan.CUT_WATER + .01)
    x, y = candidates(9.0, plan.CUT_X - 6.0, plan.CUT_X + 6.0, -plan.RIM[1] * .9, plan.RIM[1] * .9)
    ok = (np.abs(y - plan.TRAM_Y) > 8.0) & (rng.uniform(0, 1, len(x)) < .5)
    put('SM_GS_Boulder', x[ok], y[ok], rng.uniform(.5, 1.1, ok.sum()), sink=.3, tilt=12.0)
    floor_z = plan.LIDO_Z - plan.LIDO_DEPTH
    for k in range(70):
        a, d = rng.uniform(0, math.tau), rng.uniform(plan.ROCK_R + 1.0, plan.LIDO_R - 3.0)
        rel = ((math.degrees(a) - plan.LIDO_RAMP_BEARING) + 180) % 360 - 180
        if abs(rel) < 16.0:
            continue
        x_, y_ = plan.LIDO[0] + math.cos(a) * d, plan.LIDO[1] + math.sin(a) * d
        if d > plan.LIDO_R - 7.0 or rng.uniform() < .3:
            put('SM_GV_Reeds', x_, y_, float(rng.uniform(.8, 1.3)), z=floor_z + .02)
        else:
            put('SM_GV_Lily', x_, y_, float(rng.uniform(.8, 1.4)), z=floor_z + LIDO_POOL + .01)
    x, y = candidates(7.0)
    ok = (sample(G['level'], x, y) > .9) & (sample(G['slope'], x, y) < .03) & (sample(G['rim'], x, y) < .88) & (rng.uniform(0, 1, len(x)) < .45) & \
        ~pick(special, x, y) & free_many(x, y)
    x, y = x[ok], y[ok]
    out = rows.setdefault('SM_FT_Disc', [])
    for a, b in zip(x, y):
        sx, sy = rng.uniform(.8, 2.6), rng.uniform(.6, 1.8)
        out.append(_row(a, b, float(sample(H, a, b)) + .025, rng.uniform(0, 360), 0.0, 0.0, (sx, sy, 1.0)))
    missing = sorted(set(rows) - set(RULES))
    if missing:
        raise RuntimeError('scatter meshes without a RULES row: %s' % missing)
    return dict(sorted(rows.items()))


def write_height(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    meta = {'half_x': HALF_X, 'half_y': HALF_Y, 'cell': CELL, 'nx': NX, 'ny': NY, 'cutting_z': plan.CUTTING_Z,
            'regions': {k: list(v) for k, v in plan.REGIONS.items()}}
    (out / 'height.json').write_text(json.dumps(meta, indent=1))
    (out / 'height.bin').write_bytes(np.ascontiguousarray(grid()['H'], dtype='<f4').tobytes())
    return meta


def write_scatter(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rows = layout()
    (out / 'scatter.json').write_text(json.dumps(rows, separators=(',', ':')))
    (out / 'scatter_rules.json').write_text(json.dumps({name: [bool(RULES[name][0]), int(RULES[name][1]), bool(RULES[name][2])] for name in rows}, indent=1))
    return rows


def report(rows=None, out=print):
    G = grid()
    H = G['H'].astype(np.float64)
    out('land %d x %d, heights %.1f to %.1f m' % (NX, NY, H.min(), H.max()))
    for name in ('VERGE', 'VERGE_STILL', 'SQUARE', 'SQUARE_STILL', 'DEPOT', 'ORCHARD', 'HORN_SQUARE', 'KIOSK', 'CROSSING', 'HORN_CROSSING', 'LIDO_STILL',
                 'BOWL', 'BOWL_STILL', 'BOWL_RELAY', 'BOWL_EARTH', 'CUTTING', 'CABIN', 'WALK_SHORE', 'SHED', 'STATION_STILL', 'MAST', 'MAST_STILL', 'CLOSE',
                 'GATE', 'ASSEMBLY', 'CLOSE_STILL', 'HORN_GATE', 'CLOCKHOUSE', 'CLOCK_STILL', 'SEALED_LINK', 'SEALED_NOTE'):
        x, y = getattr(plan, name)[:2]
        out('  %-14s (%7.1f, %7.1f) z %6.1f' % (name, x, y, float(height_at(x, y))))
    for k, (x, y, _yaw) in enumerate(plan.ECHO_SPOTS):
        out('  echo %d         (%7.1f, %7.1f) z %6.1f' % (k, x, y, float(height_at(x, y))))
    rx = plan.cut_x(plan.TRAM_Y)
    out('  the Cut at the tramway: south bank z %.1f, bed z %.1f (water %.1f, pier top %.1f), north bank z %.1f' % (
        float(height_at(rx - plan.CUT_RIM - 1.5, plan.TRAM_Y)), float(height_at(rx, plan.TRAM_Y)), cut_bed(plan.TRAM_Y) + plan.CUT_WATER,
        cut_bed(plan.TRAM_Y) + plan.CUT_DEPTH + .3, float(height_at(rx + plan.CUT_RIM + 1.5, plan.TRAM_Y))))
    out('  the Cut\'s steps: foot z %.1f, head z %.1f' % (float(height_at(plan.cut_x(plan.CUT_STEPS_Y) - plan.CUT_FLOOR + 1.0, plan.CUT_STEPS_Y)),
                                                      float(height_at(plan.cut_x(plan.CUT_STEPS_Y) - plan.CUT_RIM - 20.0, plan.CUT_STEPS_Y))))
    bx, by = plan.polar(plan.LIDO, plan.LIDO_BRIDGE_BEARING, plan.LIDO_R + 1.5)
    out('  the Lido: rim at the footbridge z %.2f (plan LIDO_Z %.2f), floor z %.1f, ramp head z %.1f' % (
        float(height_at(bx, by)), plan.LIDO_Z, float(height_at(plan.LIDO[0] + 10.0, plan.LIDO[1])),
        float(height_at(*plan.polar(plan.LIDO, plan.LIDO_RAMP_BEARING, plan.LIDO_R + 2.0)))))
    out('  the Bowl: rim z %.1f, stage z %.1f' % (float(height_at(*plan.polar(plan.BOWL, plan.BOWL_STAIR_BEARING, plan.BOWL_R + 3.0))),
                                                 float(height_at(plan.BOWL[0], plan.BOWL[1]))))
    for k, (r_, depth) in enumerate(plan.BOWL_STAIRS):
        foot = plan.polar(plan.BOWL, plan.BOWL_STAIR_BEARING, r_ - 10.5)
        top = plan.polar(plan.BOWL, plan.BOWL_STAIR_BEARING, r_ + 10.5)
        out('  bowl stair %d: foot ground z %.1f (stair foot %.1f), top ground z %.1f (stair top %.1f)' % (
            k, float(height_at(*foot)), plan.BOWL_RIM_Z - depth, float(height_at(*top)), plan.BOWL_RIM_Z - depth + 10.0))
    wx, wy = plan.WALK_SHORE
    out('  the signal bridge: deck top z %.2f (CABIN_Z); street at its head (y %.0f) z %.2f, 3 m back z %.2f, 8 m back z %.2f; cutting floor under the cabin z %.2f' % (
        plan.CABIN_Z, wy, float(height_at(wx, wy)), float(height_at(wx, wy - 3.0)), float(height_at(wx, wy - 8.0)), float(height_at(*plan.CABIN))))
    out('  the bridge\'s length: head y %.0f, %d sections to y %.0f, span to y %.0f; the cabin\'s deck edge at y %.0f' % (
        wy, plan.WALK_SECTIONS, wy + 12.0 * plan.WALK_SECTIONS, wy + 12.0 * plan.WALK_SECTIONS + 16.0, plan.CABIN[1] - plan.CABIN_R))
    out('  the Mast\'s footing z %.2f (plan MAST_Z %.2f); the Close z %.2f (plan CLOSE_Z %.2f)' % (
        float(height_at(*plan.MAST)), plan.MAST_Z, float(height_at(*plan.CLOSE)), plan.CLOSE_Z))
    if rows is not None:
        out('scatter: %d instances of %d meshes' % (sum(len(v) for v in rows.values()), len(rows)))
        out('  ' + ', '.join('%s %d' % (k, len(v)) for k, v in rows.items()))


MESHES = [terrain_tile, canal_water, disc, petals]
VARIANTS = {terrain_tile: plan.TILES_X * plan.TILES_Y}
_TILE = {'size': (2 * HALF_X / plan.TILES_X, 2 * HALF_Y / plan.TILES_Y, 0), 'tol': .01, 'pivot': 'any'}
CONTRACT = {'SM_FT_Terrain_%d_%d' % (i, j): _TILE for i in range(plan.TILES_X) for j in range(plan.TILES_Y)}
CONTRACT['SM_FT_Canal'] = {'pivot': 'any'}
CONTRACT['SM_FT_Disc'] = {'pivot': 'any'}
CONTRACT['SM_FT_Petals'] = {'pivot': 'any'}
