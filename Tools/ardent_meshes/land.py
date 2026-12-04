"""The land of Ardent (level 11): the height grid, the terrain tiles, the Pan's water and the scatter.

The basin floor runs from the Pump House's rise in the south (about 46 m) down to the town (32 m), lies nearly level
through the middle, and climbs gently north to the Kiln (40 m). All round it the mesas stand beyond the walkable oval:
steep red rock in ledges, flat on top. The White Pan, the dry lake, lies in the west, a flat crust of salt at 27 m
with an old beach round it. The Rent crosses the basin at x -150 from wall to wall, 22 m across and 14 m deep, its bed
gravel, with a ramp up its south wall in the east for whoever falls in. In the Pan the Pan Draw's sinkhole: a bowl
22 m in radius and 12 m deep, a ramp up its south-west side. In the eastern hills the quarry: four benches of 6 m down
to a floor 22 m across, a level band for the conveyor's stair on its south-west side. Roads and pads are levelled; the
Works' ground is a true plane.

Terrain vertices carry the ground shader's layer weights (Content/Python/physis_ardent_tools.py: MI_AD_Ground, the
Grove's M_GRGround with Ardent's scans): colour R desert pavement, G trodden earth, B gravel, A 1 - forced (the
magenta cracks); uv u asphalt, v salt. What is left is sand, which a slow noise turns to hardpan in patches; rock
comes from the slope, in the shader.

Scatter rows are [x, y, z (cm), pitch, yaw, roll, sx, sy, sz], keyed by mesh name, ready for the level build's
instanced actors. The heliostats' mirrors are aimed: each face sends the sun to the Crown's mirror (plan.heliostat_normal).
"""
import functools
import json
import math
from pathlib import Path

from kit import *  # noqa: F401,F403
import physis_ardent_plan as plan

HALF_X, HALF_Y, CELL = plan.HALF_X, plan.HALF_Y, plan.CELL
NX, NY = int(round(2 * HALF_X / CELL)) + 1, int(round(2 * HALF_Y / CELL)) + 1
TILE_X, TILE_Y = (NX - 1) // plan.TILES_X, (NY - 1) // plan.TILES_Y
SEED = 1111
HELIO_PIVOT = 2.6                 # the mirror's middle stands this far over the ground on its post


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
    rail_d = np.full(X.shape, np.inf)
    for ax, ay, bx, by in plan.rail_segments():
        rail_d = np.minimum(rail_d, _segment_distance(X, Y, ax, ay, bx, by))
    pad = np.zeros(X.shape)
    for px, py, radius, _ in plan.PADS:
        pad = np.maximum(pad, 1 - sstep(radius, radius + 8.0, np.hypot(X - px, Y - py)))
    level = np.maximum(np.maximum(1 - sstep(path_half, path_half + 6.0, path_d), pad), (1 - sstep(2.5, 6.0, rail_d)) * .8)
    # Wind: long low swells of sand, and ripples of a metre or two where nothing levels them.
    swell = 1.0 * nz(X, Y, SEED, 4, 1 / 140.0) + .25 * nz(X, Y, SEED + 7, 4, 1 / 24.0)
    H = base + swell * (1 - level)
    # The White Pan: flat salt, the old beach climbing out of it.
    e = np.hypot((X - plan.PAN[0]) / plan.PAN_R[0], (Y - plan.PAN[1]) / plan.PAN_R[1])
    # The beach's width in ellipse units, along the nearest axis (roughly SHORE metres everywhere).
    shore = plan.SHORE / np.minimum(plan.PAN_R[0], plan.PAN_R[1]) * .8
    pan_in = 1 - sstep(1.0, 1.0 + shore, e)
    beach = plan.PAN_Z + (H - plan.PAN_Z) * sstep(1.0, 1.0 + shore, e) + .25 * nz(X, Y, SEED + 9, 3, 1 / 30.0) * sstep(1.0, 1.0 + shore, e)
    H = np.where(e < 1.0 + shore, np.minimum(H, beach), H)
    H = np.where(e < 1.0, plan.PAN_Z, H)
    # The sinkhole: a bowl with steep salt walls round the Pan Draw's caisson, and a ramp up its south-west side.
    sd = np.hypot(X - plan.SINK[0], Y - plan.SINK[1])
    floor_z = plan.PAN_Z - plan.SINK_DEPTH
    bowl = floor_z + plan.SINK_DEPTH * sstep(plan.SINK_R - 5.0, plan.SINK_R, sd)
    H = np.where(sd < plan.SINK_R, np.minimum(H, bowl), H)
    b = math.radians(plan.SINK_RAMP_BEARING)
    ux, uy = math.cos(b), math.sin(b)
    along = (X - plan.SINK[0]) * ux + (Y - plan.SINK[1]) * uy
    side = np.abs(-(X - plan.SINK[0]) * uy + (Y - plan.SINK[1]) * ux)
    ramp = floor_z + .3 + np.clip(along - (plan.SINK_R - 18.0), 0, None) * math.tan(math.radians(24.0))
    band = (1 - sstep(2.5, 4.0, side)) * (along > plan.SINK_R - 19.0) * (along < plan.SINK_R + 2.0)
    H = np.where(band > 0, np.where(sd < plan.SINK_R + 1.0, np.maximum(H, H * (1 - band) + np.minimum(ramp, plan.PAN_Z) * band), H), H)
    sink = 1 - sstep(plan.SINK_R - 1.0, plan.SINK_R + 1.0, sd)
    # The quarry: four benches down to its floor; slots on the south-west side for the conveyor's stair and the steel
    # stair below it, and the haul road spiralling round the benches (its head choked by a rockfall, 4 m under the rim).
    qd = np.hypot(X - plan.QUARRY[0], Y - plan.QUARRY[1])
    rim_z = plan.QUARRY_RIM_Z
    terrace = 1 - sstep(plan.QUARRY_R + 4.0, plan.QUARRY_R + 16.0, qd)          # the hill cut back to the quarry's terrace
    H = H * (1 - terrace) + rim_z * terrace
    step = (plan.QUARRY_R - plan.QUARRY_FLOOR_R) / plan.BENCHES
    depth = np.where(qd <= plan.QUARRY_FLOOR_R, plan.BENCH * plan.BENCHES, 0.0)
    for k in range(plan.BENCHES):
        r_out = plan.QUARRY_R - k * step
        face = sstep(r_out - 1.6, r_out, qd)          # each bench's face: 1.6 m of near-vertical cut
        inside = qd < r_out
        depth = np.where(inside & (qd > plan.QUARRY_FLOOR_R), np.maximum(depth, plan.BENCH * (k + 1) - plan.BENCH * face), depth)
    depth = np.where(qd < plan.QUARRY_FLOOR_R + 1.6, np.maximum(depth, plan.BENCH * plan.BENCHES - plan.BENCH * sstep(plan.QUARRY_FLOOR_R, plan.QUARRY_FLOOR_R + 1.6, qd)), depth)
    angle = np.degrees(np.arctan2(Y - plan.QUARRY[1], X - plan.QUARRY[0])) % 360.0
    # The haul road: from the rim at HAUL_BLOCK_BEARING it runs clockwise down round the benches to the floor.
    haul = np.zeros(X.shape)
    t = ((angle - plan.HAUL_BLOCK_BEARING) % 360.0) / 360.0           # 0 at the head, 1 a full turn later
    road_r = plan.QUARRY_R - 4.0 - t * (plan.QUARRY_R - plan.QUARRY_FLOOR_R - 6.0)
    on_haul = (np.abs(qd - road_r) < 3.2) & (qd < plan.QUARRY_R)
    # Never nearer the rim than HAUL_HEAD_DROP: the rockfall chokes its head, and the road must not climb out round it.
    haul_depth = np.maximum(t * plan.BENCH * plan.BENCHES, plan.HAUL_HEAD_DROP)
    depth = np.where(on_haul, haul_depth, depth)
    haul = on_haul.astype(np.float64)
    # The stairs' slots (plan.QUARRY_STAIR_*): cut through the benches and the haul road along the stairs' bearing.
    b = math.radians(plan.QUARRY_STAIR_BEARING)
    along = (X - plan.QUARRY[0]) * math.cos(b) + (Y - plan.QUARRY[1]) * math.sin(b)
    across = np.abs(-(X - plan.QUARRY[0]) * math.sin(b) + (Y - plan.QUARRY[1]) * math.cos(b))
    slot = across < plan.QUARRY_SLOT
    woven = slot & (along > plan.QUARRY_STEEL_TOP) & (along < plan.QUARRY_R)
    steel = slot & (along > plan.QUARRY_STEEL_FOOT - 2.4) & (along <= plan.QUARRY_STEEL_TOP)
    depth = np.where(woven, np.maximum(depth, 2 * plan.BENCH), depth)
    depth = np.where(steel, np.maximum(depth, plan.BENCHES * plan.BENCH), depth)
    quarry = (qd < plan.QUARRY_R).astype(np.float64)
    H = np.where((qd < plan.QUARRY_R) | woven | steel, np.minimum(H, rim_z - depth + .2 * nz(X, Y, SEED + 13, 3, 1 / 9.0)), H)
    # The Rent: a fissure 22 m across from rim to rim, its bed RENT_DEPTH under the ground beside it.
    rent_x = plan.RENT_X + plan.RENT_WAVE * np.sin(Y / plan.RENT_PERIOD + .4)
    rent_d = np.abs(X - rent_x)
    beside = np.where(np.hypot((rent_x - plan.PAN[0]) / plan.PAN_R[0], (Y - plan.PAN[1]) / plan.PAN_R[1]) < 1.0, plan.PAN_Z, plan.TOWN_Z + plan.HILLS_Z * sstep(plan.HILLS_Y, 380.0, Y))
    bed = beside - plan.RENT_DEPTH + .5 * nz(X, Y, SEED + 3, 3, 1 / 14.0)
    jag = .8 * nz(X, Y, SEED + 17, 3, 1 / 6.0)
    rent = 1 - sstep(plan.RENT_FLOOR, plan.RENT_RIM + jag * .4, rent_d)
    H = H * (1 - rent) + bed * rent
    # The ramp out of the Rent: a cut up its south wall (it leads only south).
    south_wall = rent_x - plan.RENT_FLOOR
    up = south_wall - X
    band_r = 1 - sstep(3.0, 4.8, np.abs(Y - plan.RENT_RAMP_Y))
    ramp_r = bed + .4 + np.clip(up + 1.0, 0, None) * math.tan(math.radians(22.0))
    slip = band_r * (up > -2.0) * (up < 60.0)
    H = np.where(slip > 0, np.minimum(H, H * (1 - band_r) + np.maximum(ramp_r, bed) * band_r), H)
    # The mesas: beyond the walkable oval the land climbs in ledges of red rock to flat tops.
    rim = np.hypot(X / plan.RIM[0], Y / plan.RIM[1])
    climb = sstep(plan.RIM_START, plan.RIM_END, rim)
    ledges = np.floor(climb * 7.0 + .35 * nz(X, Y, SEED + 11, 4, 1 / 70.0)) / 7.0
    ledges = np.clip(ledges + .12 * sstep(.0, 1.0, (climb * 7.0) % 1.0), 0, 1.15)
    H = H + plan.RIM_RISE * np.clip(ledges, 0, None) ** 1.25 * (.85 + .3 * (1 - np.abs(nz(X, Y, SEED + 19, 4, 1 / 90.0)))) + 20.0 * sstep(1.05, 1.5, rim)
    # Pads with a fixed height are true planes (the Works).
    for px, py, radius, height in plan.PADS:
        if height is not None:
            flat = 1 - sstep(radius, radius + 10.0, np.hypot(X - px, Y - py))
            H = H * (1 - flat) + height * flat
    gx, gy = np.gradient(H, CELL)
    forced = np.zeros(X.shape)
    for qx, qy, radius in plan.FORCED:
        forced = np.maximum(forced, np.clip(1 - np.hypot(X - qx, Y - qy) / radius, 0, 1))
    return {'X': X, 'Y': Y, 'H': H.astype(np.float32), 'slope': np.hypot(gx, gy), 'path_d': path_d, 'path_half': path_half, 'road': road,
            'rail_d': rail_d, 'pad': pad, 'rim': rim, 'pan': pan_in, 'pan_e': e, 'sink': sink, 'quarry': quarry, 'haul': haul, 'rent_d': rent_d,
            'forced': forced, 'level': level}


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
    on_path = 1 - sstep(half * .75, half + 1.6, G['path_d'])
    cracks = .5 + .5 * noise2(X / 3.1, Y / 3.1, SEED + 41)
    asphalt = on_path * G['road'] * sstep(.12, .45, cracks + .25 * (1 - sstep(half * .4, half, G['path_d'])))
    track = on_path * (~G['road']) + .55 * on_path * G['road'] * (1 - asphalt)
    worn = sstep(.55, .8, .5 + .5 * nz(X, Y, SEED + 23, 3, 1 / 26.0))
    rails = 1 - sstep(2.0, 4.0, G['rail_d'])
    dirt = np.clip(np.maximum(track, .75 * G['pad'] + .35 * worn), 0, 1)
    dirt = np.clip(np.maximum(dirt, rails * .6), 0, 1)
    gravel = np.maximum(1 - sstep(plan.RENT_FLOOR, plan.RENT_RIM + 1.0, G['rent_d']), G['quarry'] * (1 - G['haul'] * .5))
    gravel = np.clip(np.maximum(gravel, rails * .8), 0, 1)
    plain = sstep(.2, .7, .5 + .5 * nz(X, Y, SEED + 211, 3, 1 / 90.0)) * (1 - G['pan'])
    pavement = np.clip((.25 + .6 * plain) * (1 - gravel) * (1 - np.clip(dirt + asphalt, 0, 1)) * sstep(.0, .15, -G['level'] + .15 + plain * .2), 0, 1)
    salt = np.clip(np.maximum(G['pan'], G['sink'] * .9), 0, 1) * (1 - asphalt)
    salt_edge = .5 + .5 * nz(X, Y, SEED + 27, 3, 1 / 11.0)
    salt = np.clip(salt * (1.0 - .45 * (1 - sstep(.9, 1.0, 1 - G['pan_e'] + .9)) * salt_edge), 0, 1)
    forced = np.clip(G['forced'] * .75 * (.55 + .45 * nz(X, Y, SEED + 31, 3, 1 / 12.0)), 0, 1)
    return {'pavement': pavement, 'dirt': dirt, 'gravel': gravel, 'asphalt': np.clip(asphalt, 0, 1), 'salt': salt, 'forced': forced}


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
    """SM_DT_Terrain_<i>_<j> (k = i * TILES_Y + j): one 320 m tile in world metres; neighbours share their edge rows.
    Colour and uv carry the layer weights (layers()); `normals` are the whole grid's, so seams shade as one."""
    i, j = divmod(k, plan.TILES_Y)
    G, L = grid(), _layers()
    xs, ys = slice(i * TILE_X, (i + 1) * TILE_X + 1), slice(j * TILE_Y, (j + 1) * TILE_Y + 1)
    px, py, ph = G['X'][xs, ys], G['Y'][xs, ys], G['H'][xs, ys].astype(np.float64)
    weights = np.stack([L['pavement'][xs, ys], L['dirt'][xs, ys], L['gravel'][xs, ys], 1 - L['forced'][xs, ys]], -1).reshape(-1, 4)
    uv = np.stack([L['asphalt'][xs, ys], L['salt'][xs, ys]], -1).reshape(-1, 2)
    p = Part('SM_DT_Terrain_%d_%d' % (i, j), (GROUND,))
    p.add(np.stack([px.ravel(), py.ravel(), ph.ravel()], 1), _grid_faces(*px.shape), weights, 0, True, uv=uv)
    p.normals = vertex_normals()[xs, ys].reshape(-1, 3)
    return p


def pan_water():
    """SM_DT_PanWater: the sheet of water that wells up through the salt when the Kiln stops: the Pan's ellipse and a
    little of its beach (but not the sinkhole, which keeps a pool at its floor), at z 0 (the level stands it at PAN_Z + 0.08, the director raises it from under the crust).
    Its edge follows the beach where the ground climbs over it, so it never shows over dry land."""
    p = Part('SM_DT_PanWater', (WATER,))
    rings, sides = 26, 160
    v, faces = [(plan.PAN[0], plan.PAN[1], 0.0)], []
    reach = 1.0 + plan.SHORE / min(plan.PAN_R) * .25
    for i in range(1, rings + 1):
        r = reach * i / rings
        for j in range(sides):
            a = math.tau * j / sides
            v.append((plan.PAN[0] + math.cos(a) * plan.PAN_R[0] * r, plan.PAN[1] + math.sin(a) * plan.PAN_R[1] * r, 0.0))
    ring = lambda i, j: 1 + (i - 1) * sides + j % sides
    for j in range(sides):
        faces.append([0, ring(1, j), ring(1, j + 1)])
    for i in range(1, rings):
        for j in range(sides):
            quad = [ring(i, j), ring(i + 1, j), ring(i + 1, j + 1), ring(i, j + 1)]
            mx, my = sum(v[k][0] for k in quad) / 4, sum(v[k][1] for k in quad) / 4
            if math.hypot(mx - plan.SINK[0], my - plan.SINK[1]) < plan.SINK_R + 1.5:
                continue            # the sinkhole keeps its own pool, at its floor
            faces.append(quad)
    p.add(np.array(v, np.float64), faces, (.02, .05, .06), 0, True)
    p.normals = [(0.0, 0.0, 1.0)] * len(v)
    return p


def brine():
    """SM_DT_Brine: the forced brine at the sinkhole's floor (a disc 1 m in radius; the level scales it), magenta while
    the Draw runs (MI_AD_Brine lights its vertex colour); the same disc in MI_AD_Water is the pool there afterwards. Centre
    pivot at its surface."""
    p = Part('SM_DT_Brine', (WATER,))
    sides = 48
    v = [(0.0, 0.0, 0.0)] + [(math.cos(math.tau * j / sides), math.sin(math.tau * j / sides), 0.0) for j in range(sides)]
    faces = [[0, 1 + j, 1 + (j + 1) % sides] for j in range(sides)]
    p.add(np.array(v, np.float64), faces, (.9, .09, .34), 0, True)
    p.normals = [(0.0, 0.0, 1.0)] * len(v)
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


# The company town's buildings (mesh, half depth along x, half width along y), fronts (+x) to the street.
HOUSES = (('SM_DN_House0', 4.6, 3.8), ('SM_DN_House1', 4.0, 5.2), ('SM_DN_House2', 3.4, 3.4))
TOWN_X = (-352.0, -238.0)         # the main street's buildings stand between these x


def helio_rows():
    """The Mirror Field's heliostats: (x, y, ground z) metres of every post, in rings round the tower, kept off the
    roads, the yard, the quarry, the rim and the Works."""
    G = grid()
    H = G['H'].astype(np.float64)
    keep = _clear(G)
    rows = []
    r = plan.FIELD_R[0]
    ring = 0
    while r < plan.FIELD_R[1]:
        n = int(2 * math.pi * r / 9.5)
        offset = (ring % 2) * .5
        for k in range(n):
            a = math.tau * (k + offset) / n
            x, y = plan.KILN[0] + math.cos(a) * r, plan.KILN[1] + math.sin(a) * r
            if plan.rim(x, y) > .9 or plan.in_works(x, y, 6.0) or plan.in_quarry(x, y, 10.0) or plan.in_rent(x, y, 10.0) or plan.in_pan(x, y, 8.0):
                continue
            if math.hypot(x - plan.YARD[0], y - plan.YARD[1]) < 70.0 or math.hypot(x - plan.SHED[0], y - plan.SHED[1]) < 50.0:
                continue
            i, j = int(round((x + HALF_X) / CELL)), int(round((y + HALF_Y) / CELL))
            if not (0 <= i < NX and 0 <= j < NY) or keep[i, j]:
                continue
            near = min((_segment_distance(np.array(x), np.array(y), ax, ay, bx, by) - half for ax, ay, bx, by, half, _k in plan.path_segments()), default=99.0)
            rail = min((_segment_distance(np.array(x), np.array(y), ax, ay, bx, by) for ax, ay, bx, by in plan.rail_segments()), default=99.0)
            if near < 4.5 or rail < 6.0:
                continue
            if float(G['slope'][i, j]) > .25:
                continue
            rows.append((x, y, float(sample(H, x, y))))
        r += 10.5
        ring += 1
    return rows


def layout():
    G = grid()
    H = G['H'].astype(np.float64)
    rng = np.random.default_rng(SEED)
    keep = _clear(G)
    walk = (G['rim'] < .9) & (G['rent_d'] > plan.RENT_RIM + 4.0)
    busy = keep | (G['path_d'] < G['path_half'] + 2.5) | (G['rail_d'] < 4.0) | (G['quarry'] > 0) | (G['pan'] > .02) | (G['sink'] > 0)
    rows = {}
    taken = []

    def pick(mask, x, y):
        return sample(mask.astype(np.float64), x, y) > .5

    def free(x, y, r):
        return all(math.hypot(x - tx, y - ty) > r + tr for tx, ty, tr in taken)

    def blocked(x, y, pad):
        i, j = int(round((x + HALF_X) / CELL)), int(round((y + HALF_Y) / CELL))
        if not (0 <= i < NX and 0 <= j < NY):
            return True
        return bool(keep[i, j]) or plan.in_rent(x, y, pad + 3.0) or plan.in_pan(x, y, pad + 4.0) or plan.in_quarry(x, y, pad + 4.0) or \
            plan.in_works(x, y, pad + 4.0) or plan.rim(x, y) > .9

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

    # The town: houses along both sides of the Salt Road's main street, fronts to the street, and a second row behind.
    for name, kind, half, points in plan.PATHS:
        if name not in ('Salt Road', 'Station Lane'):
            continue
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            length = math.hypot(bx - ax, by - ay)
            ux, uy = (bx - ax) / length, (by - ay) / length
            for side in (-1, 1):
                for row_k, back in enumerate((0.0, 14.0)):
                    d = 4.0
                    while d < length - 4.0:
                        mesh, hx, hy = HOUSES[rng.integers(0, len(HOUSES))]
                        d += hy
                        off = half + 5.0 + hx + back
                        x_, y_ = ax + ux * d - uy * side * off, ay + uy * d + ux * side * off
                        face = math.degrees(math.atan2(-ux * side, uy * side))
                        inside = TOWN_X[0] < x_ < TOWN_X[1]
                        if inside and not blocked(x_, y_, hx + 1.5) and free(x_, y_, max(hx, hy)) and rng.uniform() < (.85 if row_k == 0 else .45):
                            rows.setdefault(mesh, []).append(_row(x_, y_, lowest(x_, y_, hx, hy) - .25, face))
                            taken.append((x_, y_, max(hx, hy) * .95))
                        d += hy + (rng.uniform(5.0, 11.0) if rng.uniform() < .35 else 2.0)
    # A few farmsteads, long empty, along the Salt Road south of the town and on the old fields east of it.
    for x_, y_, yaw_ in ((-430.0, 46.0, 200.0), (-404.0, -38.0, 10.0), (-360.0, 92.0, 250.0), (-236.0, 150.0, 300.0), (-210.0, 220.0, 120.0)):
        if not blocked(x_, y_, 6.0) and free(x_, y_, 6.0):
            rows.setdefault('SM_DN_House%d' % rng.integers(0, 3), []).append(_row(x_, y_, lowest(x_, y_, 4.6, 4.6) - .25, yaw_))
            taken.append((x_, y_, 6.0))
    # Telegraph poles along the Salt Road and the Kiln Road, every 34 m, on the west side.
    for name, kind, half, points in plan.PATHS:
        if name not in ('Salt Road', 'Junction Road', 'Kiln Road'):
            continue
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            length = math.hypot(bx - ax, by - ay)
            ux, uy = (bx - ax) / length, (by - ay) / length
            for k in range(int(length // 34.0)):
                d = 17.0 + k * 34.0
                x_, y_ = ax + ux * d + uy * (half + 2.5), ay + uy * d - ux * (half + 2.5)
                if blocked(x_, y_, .5) or not free(x_, y_, .6):
                    continue
                put('SM_DN_Pole', np.array([x_]), np.array([y_]), 1.0, sink=.3, yaw=np.array([math.degrees(math.atan2(uy, ux))]), tilt=2.5)
                taken.append((x_, y_, .7))
    # The old orchard south-east of the town: its dead trees' stumps and fallen trunks (scans), long since dry.
    x, y = candidates(9.0, -420.0, -300.0, 70.0, 230.0)
    ok = np.array([not blocked(a, b, 2.0) and free(a, b, 2.0) for a, b in zip(x, y)], bool) & (rng.uniform(0, 1, len(x)) < .55)
    for a, b in zip(x[ok], y[ok]):
        roll = rng.uniform()
        put('SM_GS_StumpA' if roll < .4 else 'SM_GS_StumpB' if roll < .8 else 'SM_GS_LogA', np.array([a]), np.array([b]), float(rng.uniform(.9, 1.4)),
            sink=.1, tilt=6.0)
        taken.append((a, b, 1.8))
    # The Mirror Field: each heliostat a post and an aimed mirror; a second set of mirrors, stowed face up to the sky,
    # for after the Kiln stops (the level hides them until then).
    for x_, y_, z_ in helio_rows():
        rows.setdefault('SM_DN_HelioPost', []).append(_row(x_, y_, z_ - .1, rng.uniform(0, 360)))
        n = plan.heliostat_normal(x_, y_, z_ + HELIO_PIVOT)
        pitch = math.degrees(math.asin(max(-1.0, min(1.0, n[2]))))
        yaw = math.degrees(math.atan2(n[1], n[0]))
        rows.setdefault('SM_DN_HelioMirror', []).append(_row(x_, y_, z_ + HELIO_PIVOT, yaw, pitch))
        rows.setdefault('SM_DN_HelioStowed', []).append(_row(x_, y_, z_ + HELIO_PIVOT, yaw, 89.0))
        taken.append((x_, y_, 3.0))
    # Desert scrub across the open floor, thicker toward the mesas and the old fields; dry tufts between.
    x, y = candidates(6.0)
    near_rim = np.clip((sample(G['rim'], x, y) - .55) / .35, 0, 1)
    ok = pick(walk & ~busy, x, y) & (rng.uniform(0, 1, len(x)) < .05 + .22 * near_rim)
    ok &= np.array([free(a, b, .8) for a, b in zip(x, y)], bool)
    x, y = x[ok], y[ok]
    big = rng.uniform(0, 1, len(x)) < .45
    put('SM_DN_Scrub0', x[big], y[big], rng.uniform(.7, 1.4, big.sum()), sink=.08, tilt=6.0)
    put('SM_DN_Scrub1', x[~big], y[~big], rng.uniform(.7, 1.5, (~big).sum()), sink=.05, tilt=8.0)
    x, y = candidates(3.5)
    ok = pick(walk & ~busy, x, y) & (rng.uniform(0, 1, len(x)) < .10 + .2 * np.clip((sample(G['rim'], x, y) - .5) / .4, 0, 1))
    put('SM_DN_Tuft', x[ok], y[ok], rng.uniform(.6, 1.3, ok.sum()), sink=.03, tilt=10.0)
    # Boulders and stones (scanned, reddened by the level), toward the mesas, round the quarry and in the Rent's bed.
    x, y = candidates(8.0)
    near_q = np.exp(-((np.hypot(x - plan.QUARRY[0], y - plan.QUARRY[1]) - plan.QUARRY_R - 8.0) / 14.0) ** 2)
    rimward = np.clip((sample(G['rim'], x, y) - .72) / .18, 0, 1)
    ok = pick(walk & ~busy, x, y) & (rng.uniform(0, 1, len(x)) < .04 + .3 * rimward + .3 * near_q)
    ok &= np.array([free(a, b, 1.0) for a, b in zip(x, y)], bool)
    x, y = x[ok], y[ok]
    big = rng.uniform(0, 1, len(x)) < .3
    put('SM_GS_Boulder', x[big], y[big], rng.uniform(.8, 2.0, big.sum()), sink=.35, tilt=10.0)
    put('SM_GS_Stone', x[~big], y[~big], rng.uniform(.8, 2.4, (~big).sum()), sink=.1, tilt=14.0)
    ys_ = np.arange(-380.0, 380.0, 7.0) + rng.uniform(-2, 2, int(760 / 7) + 1)[:len(np.arange(-380.0, 380.0, 7.0))]
    rx = np.array([plan.rent_x(v) + rng.uniform(-plan.RENT_FLOOR + 1.5, plan.RENT_FLOOR - 1.5) for v in ys_])
    ok = (np.abs(ys_ - plan.ROAD_CROSS_Y) > 14.0) & (np.abs(ys_ - plan.RENT_RAMP_Y) > 8.0) & (rng.uniform(0, 1, len(ys_)) < .5)
    ok &= np.array([plan.rim(a, b) < .92 for a, b in zip(rx, ys_)], bool)
    put('SM_GS_Boulder', rx[ok], ys_[ok], rng.uniform(.6, 1.4, ok.sum()), sink=.3, tilt=12.0)
    return dict(sorted(rows.items()))


def write_height(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    meta = {'half_x': HALF_X, 'half_y': HALF_Y, 'cell': CELL, 'nx': NX, 'ny': NY, 'pan_z': plan.PAN_Z,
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
    for name in ('PUMP_HOUSE', 'PUMP_STILL', 'TOWN', 'TOWN_STILL', 'STATION', 'CAMP', 'JUNCTION', 'PAN_STILL', 'SINK', 'PIER_SHORE', 'QUARRY', 'QUARRY_STILL',
                 'QUARRY_STAIR_TOP', 'YARD', 'SHED', 'YARD_TOWER', 'WELL', 'YARD_STILL', 'FIELD_STILL', 'GATE', 'KILN', 'CONTROL', 'BOATHOUSE', 'BOAT_STILL',
                 'SEALED_TRACE', 'SEALED_WEAVE'):
        x, y = getattr(plan, name)[:2]
        out('  %-16s (%7.1f, %7.1f) z %6.1f' % (name, x, y, float(height_at(x, y))))
    rx = plan.rent_x(plan.ROAD_CROSS_Y)
    out('  rent at the road: south rim z %.1f, bed z %.1f, north rim z %.1f' % (float(height_at(rx - plan.RENT_RIM - 1.0, plan.ROAD_CROSS_Y)),
                                                                           float(height_at(rx, plan.ROAD_CROSS_Y)), float(height_at(rx + plan.RENT_RIM + 1.0, plan.ROAD_CROSS_Y))))
    out('  rent ramp foot z %.1f, head z %.1f' % (float(height_at(plan.rent_x(plan.RENT_RAMP_Y) - 2.0, plan.RENT_RAMP_Y)),
                                                 float(height_at(plan.rent_x(plan.RENT_RAMP_Y) - plan.RENT_RIM - 14.0, plan.RENT_RAMP_Y))))
    out('  sink floor z %.1f; quarry rim z %.1f, floor z %.1f' % (float(height_at(plan.SINK[0] + 3.0, plan.SINK[1])),
                                                                 float(height_at(*plan.QUARRY_STAIR_TOP)), float(height_at(plan.QUARRY[0], plan.QUARRY[1]))))
    if rows is not None:
        out('scatter: ' + ', '.join('%s %d' % (k, len(v)) for k, v in rows.items()))


MESHES = [terrain_tile, pan_water, brine]
VARIANTS = {terrain_tile: plan.TILES_X * plan.TILES_Y}
_TILE = {'size': (2 * HALF_X / plan.TILES_X, 2 * HALF_Y / plan.TILES_Y, 0), 'tol': .01, 'pivot': 'any'}
CONTRACT = {'SM_DT_Terrain_%d_%d' % (i, j): _TILE for i in range(plan.TILES_X) for j in range(plan.TILES_Y)}
CONTRACT['SM_DT_PanWater'] = {'pivot': 'any'}
CONTRACT['SM_DT_Brine'] = {'pivot': 'any'}
