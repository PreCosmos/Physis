"""The land of Aithra (level 12): the height grid, the terrain tiles, the standing and running water and the scatter.

The valley floor runs from the Lee's rise in the south (about 46 m) down to Lower Aithra (32 m), lies nearly level
through the middle, and climbs north to the Eye (50 m). All round it the crags stand beyond the walkable oval: steep
black rock in ledges. The Mirror Court, the old forum, lies in the west, a flat ellipse of paving at 27 m with steps
round it and a hand of rain standing on it. The Spate crosses the valley at x -150 from wall to wall, 22 m across and
14 m deep, a torrent in its gravel bed, with steps up its south wall in the east for whoever falls in. In the court the
great Cistern: a bowl 22 m in radius and 12 m deep, a ramp up its south-west side. In the eastern hills the Theatre of
Winds: four tiers of 6 m down to a stage 22 m across, and the players' ramp winding down round the tiers. Roads and
pads are levelled; the Eye's ground is a true plane.

Terrain vertices carry the ground shader's layer weights (Content/Python/physis_aithra_tools.py: MI_AI_Ground, the
Grove's M_GRGround with Aithra's layers): colour R wet turf, G trodden mud, B gravel, A 1 - charged (the violet seams);
uv u the roads' flagstones, v the court's paving. What is left is dark heath earth, which a slow noise turns to moss in
patches; rock comes from the slope, in the shader.

Scatter rows are [x, y, z (cm), pitch, yaw, roll, sx, sy, sz], keyed by mesh name, ready for the level build's
instanced actors.
"""
import functools
import json
import math
from pathlib import Path

from kit import *  # noqa: F401,F403
import physis_aithra_plan as plan

HALF_X, HALF_Y, CELL = plan.HALF_X, plan.HALF_Y, plan.CELL
NX, NY = int(round(2 * HALF_X / CELL)) + 1, int(round(2 * HALF_Y / CELL)) + 1
TILE_X, TILE_Y = (NX - 1) // plan.TILES_X, (NY - 1) // plan.TILES_Y
SEED = 1212
ROD_TIP = 9.0                     # a rod's crystal tip stands this far over the ground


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
    rail_d = np.full(X.shape, np.inf)          # no rails at Aithra (the layers below still read it)
    pad = np.zeros(X.shape)
    for px, py, radius, _ in plan.PADS:
        pad = np.maximum(pad, 1 - sstep(radius, radius + 8.0, np.hypot(X - px, Y - py)))
    level = np.maximum(np.maximum(1 - sstep(path_half, path_half + 6.0, path_d), pad), (1 - sstep(2.5, 6.0, rail_d)) * .8)
    # The heath: long low swells, and hummocks of a metre or two where nothing levels them.
    swell = 1.6 * nz(X, Y, SEED, 4, 1 / 140.0) + .45 * nz(X, Y, SEED + 7, 4, 1 / 24.0)
    H = base + swell * (1 - level)
    # The Mirror Court: flat paving, the old steps climbing out of it.
    e = np.hypot((X - plan.COURT[0]) / plan.COURT_R[0], (Y - plan.COURT[1]) / plan.COURT_R[1])
    # The beach's width in ellipse units, along the nearest axis (roughly SHORE metres everywhere).
    shore = plan.SHORE / np.minimum(plan.COURT_R[0], plan.COURT_R[1]) * .8
    pan_in = 1 - sstep(1.0, 1.0 + shore, e)
    beach = plan.COURT_Z + (H - plan.COURT_Z) * sstep(1.0, 1.0 + shore, e) + .25 * nz(X, Y, SEED + 9, 3, 1 / 30.0) * sstep(1.0, 1.0 + shore, e)
    H = np.where(e < 1.0 + shore, np.minimum(H, beach), H)
    H = np.where(e < 1.0, plan.COURT_Z, H)
    # The Cistern: a bowl with steep walls round the Anchor's island, and a ramp up its south-west side.
    sd = np.hypot(X - plan.CISTERN[0], Y - plan.CISTERN[1])
    floor_z = plan.COURT_Z - plan.CISTERN_DEPTH
    bowl = floor_z + plan.CISTERN_DEPTH * sstep(plan.CISTERN_R - 5.0, plan.CISTERN_R, sd)
    H = np.where(sd < plan.CISTERN_R, np.minimum(H, bowl), H)
    b = math.radians(plan.CISTERN_RAMP_BEARING)
    ux, uy = math.cos(b), math.sin(b)
    along = (X - plan.CISTERN[0]) * ux + (Y - plan.CISTERN[1]) * uy
    side = np.abs(-(X - plan.CISTERN[0]) * uy + (Y - plan.CISTERN[1]) * ux)
    ramp = floor_z + .3 + np.clip(along - (plan.CISTERN_R - 18.0), 0, None) * math.tan(math.radians(24.0))
    band = (1 - sstep(2.5, 4.0, side)) * (along > plan.CISTERN_R - 19.0) * (along < plan.CISTERN_R + 2.0)
    H = np.where(band > 0, np.where(sd < plan.CISTERN_R + 1.0, np.maximum(H, H * (1 - band) + np.minimum(ramp, plan.COURT_Z) * band), H), H)
    sink = 1 - sstep(plan.CISTERN_R - 1.0, plan.CISTERN_R + 1.0, sd)
    # The quarry: four benches down to its floor; a level band on the south-west side for the conveyor's stair (which
    # stands on the second bench), and the haul road spiralling round the benches (its head choked by a rockfall).
    qd = np.hypot(X - plan.THEATRE[0], Y - plan.THEATRE[1])
    rim_z = plan.THEATRE_RIM_Z
    terrace = 1 - sstep(plan.THEATRE_R + 4.0, plan.THEATRE_R + 16.0, qd)          # the hill cut back to the quarry's terrace
    H = H * (1 - terrace) + rim_z * terrace
    step = (plan.THEATRE_R - plan.THEATRE_FLOOR_R) / plan.BENCHES
    depth = np.where(qd <= plan.THEATRE_FLOOR_R, plan.BENCH * plan.BENCHES, 0.0)
    for k in range(plan.BENCHES):
        r_out = plan.THEATRE_R - k * step
        face = sstep(r_out - 1.6, r_out, qd)          # each bench's face: 1.6 m of near-vertical cut
        inside = qd < r_out
        depth = np.where(inside & (qd > plan.THEATRE_FLOOR_R), np.maximum(depth, plan.BENCH * (k + 1) - plan.BENCH * face), depth)
    depth = np.where(qd < plan.THEATRE_FLOOR_R + 1.6, np.maximum(depth, plan.BENCH * plan.BENCHES - plan.BENCH * sstep(plan.THEATRE_FLOOR_R, plan.THEATRE_FLOOR_R + 1.6, qd)), depth)
    angle = np.degrees(np.arctan2(Y - plan.THEATRE[1], X - plan.THEATRE[0])) % 360.0
    # The haul road: from the rim at HAUL_BLOCK_BEARING it runs clockwise down round the benches to the floor.
    haul = np.zeros(X.shape)
    t = ((angle - plan.THEATRE_RAMP_BEARING) % 360.0) / 360.0           # 0 at the head, 1 a full turn later
    road_r = plan.THEATRE_R - 4.0 - t * (plan.THEATRE_R - plan.THEATRE_FLOOR_R - 6.0)
    on_haul = (np.abs(qd - road_r) < 3.2) & (qd < plan.THEATRE_R)
    haul_depth = t * plan.BENCH * plan.BENCHES
    depth = np.where(on_haul, haul_depth, depth)
    haul = on_haul.astype(np.float64)
    quarry = (qd < plan.THEATRE_R).astype(np.float64)
    H = np.where(qd < plan.THEATRE_R, np.minimum(H, rim_z - depth + .2 * nz(X, Y, SEED + 13, 3, 1 / 9.0)), H)
    # The Rent: a fissure 22 m across from rim to rim, its bed RENT_DEPTH under the ground beside it.
    rent_x = plan.SPATE_X + plan.SPATE_WAVE * np.sin(Y / plan.SPATE_PERIOD + .4)
    rent_d = np.abs(X - rent_x)
    beside = np.where(np.hypot((rent_x - plan.COURT[0]) / plan.COURT_R[0], (Y - plan.COURT[1]) / plan.COURT_R[1]) < 1.0, plan.COURT_Z, plan.TOWN_Z + plan.HILLS_Z * sstep(plan.HILLS_Y, 380.0, Y))
    bed = beside - plan.SPATE_DEPTH + .5 * nz(X, Y, SEED + 3, 3, 1 / 14.0)
    jag = .8 * nz(X, Y, SEED + 17, 3, 1 / 6.0)
    rent = 1 - sstep(plan.SPATE_FLOOR, plan.SPATE_RIM + jag * .4, rent_d)
    H = H * (1 - rent) + bed * rent
    # The ramp out of the Rent: a cut up its south wall (it leads only south).
    south_wall = rent_x - plan.SPATE_FLOOR
    up = south_wall - X
    band_r = 1 - sstep(3.0, 4.8, np.abs(Y - plan.SPATE_RAMP_Y))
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
    for qx, qy, radius in plan.CHARGED:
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
    gravel = np.maximum(1 - sstep(plan.SPATE_FLOOR, plan.SPATE_RIM + 1.0, G['rent_d']), G['quarry'] * (1 - G['haul'] * .5))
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
    """SM_KT_Terrain_<i>_<j> (k = i * TILES_Y + j): one 320 m tile in world metres; neighbours share their edge rows.
    Colour and uv carry the layer weights (layers()); `normals` are the whole grid's, so seams shade as one."""
    i, j = divmod(k, plan.TILES_Y)
    G, L = grid(), _layers()
    xs, ys = slice(i * TILE_X, (i + 1) * TILE_X + 1), slice(j * TILE_Y, (j + 1) * TILE_Y + 1)
    px, py, ph = G['X'][xs, ys], G['Y'][xs, ys], G['H'][xs, ys].astype(np.float64)
    weights = np.stack([L['pavement'][xs, ys], L['dirt'][xs, ys], L['gravel'][xs, ys], 1 - L['forced'][xs, ys]], -1).reshape(-1, 4)
    uv = np.stack([L['asphalt'][xs, ys], L['salt'][xs, ys]], -1).reshape(-1, 2)
    p = Part('SM_KT_Terrain_%d_%d' % (i, j), (GROUND,))
    p.add(np.stack([px.ravel(), py.ravel(), ph.ravel()], 1), _grid_faces(*px.shape), weights, 0, True, uv=uv)
    p.normals = vertex_normals()[xs, ys].reshape(-1, 3)
    return p


def court_water():
    """SM_KT_CourtWater: the rain standing on the Mirror Court: the court's ellipse at z 0 (the level stands it
    plan.COURT_WATER over the paving), with holes where the Cistern and the Spate cut through the court."""
    p = Part('SM_KT_CourtWater', (WATER,))
    rings, sides = 26, 160
    v, faces = [(plan.COURT[0], plan.COURT[1], 0.0)], []
    for i in range(1, rings + 1):
        r = i / rings
        for j in range(sides):
            a = math.tau * j / sides
            v.append((plan.COURT[0] + math.cos(a) * plan.COURT_R[0] * r, plan.COURT[1] + math.sin(a) * plan.COURT_R[1] * r, 0.0))
    ring = lambda i, j: 1 + (i - 1) * sides + j % sides

    def wet(mx, my):
        return math.hypot(mx - plan.CISTERN[0], my - plan.CISTERN[1]) > plan.CISTERN_R + 1.5 and not plan.in_spate(mx, my, 2.5)

    for j in range(sides):
        tri = [0, ring(1, j), ring(1, j + 1)]
        if wet(sum(v[k][0] for k in tri) / 3, sum(v[k][1] for k in tri) / 3):
            faces.append(tri)
    for i in range(1, rings):
        for j in range(sides):
            quad = [ring(i, j), ring(i + 1, j), ring(i + 1, j + 1), ring(i, j + 1)]
            if wet(sum(v[k][0] for k in quad) / 4, sum(v[k][1] for k in quad) / 4):
                faces.append(quad)
    p.add(np.array(v, np.float64), faces, (.03, .04, .05), 0, True)
    p.normals = [(0.0, 0.0, 1.0)] * len(v)
    return p


def spate_bed(y):
    """The Spate's bed height at y (metres), as _shape() cuts it (without its gravel's noise)."""
    x = plan.spate_x(y)
    beside = plan.COURT_Z if plan.court(x, y) < 1.0 else plan.TOWN_Z + plan.hills(y)
    return beside - plan.SPATE_DEPTH


def spate_water():
    """SM_KT_Spate: the torrent in the Spate's bed, in world metres: a ribbon along the gorge from wall to wall, its
    surface plan.SPATE_WATER over the bed, falling where the bed steps down into the court's level. Vertex colour
    carries foam (white where it falls)."""
    p = Part('SM_KT_Spate', (WATER,))
    ys = np.arange(-plan.RIM[1] * 1.02, plan.RIM[1] * 1.02 + .1, 2.0)
    half = plan.SPATE_FLOOR + 1.5
    v, colours, faces = [], [], []
    surface = np.array([spate_bed(float(y)) for y in ys]) + plan.SPATE_WATER
    # the fall is spread over a few metres so the sheet has no vertical face
    kernel = np.ones(5) / 5.0
    smooth = np.convolve(np.pad(surface, 2, mode='edge'), kernel, mode='valid')
    drop = np.abs(np.gradient(smooth, 2.0))
    for k, y in enumerate(ys):
        cx = plan.spate_x(float(y))
        foam = float(np.clip(drop[k] * 2.0, 0, 1))
        for side in (-1.0, -.33, .33, 1.0):
            v.append((cx + side * half, float(y), float(smooth[k])))
            colours.append((.05 + .7 * foam, .07 + .7 * foam, .08 + .7 * foam, 1.0))
    for k in range(len(ys) - 1):
        for c in range(3):
            a, b = k * 4 + c, (k + 1) * 4 + c
            faces.append([a, a + 1, b + 1, b])
    p.add(np.array(v, np.float64), faces, np.array(colours), 0, True)
    p.normals = [(0.0, 0.0, 1.0)] * len(v)
    return p


def disc():
    """SM_KT_Disc: a disc of water 1 m in radius (the level and the scatter scale it): the Cistern's pool and the
    puddles on every road. Centre pivot at its surface."""
    p = Part('SM_KT_Disc', (WATER,))
    sides = 48
    v = [(0.0, 0.0, 0.0)] + [(math.cos(math.tau * j / sides), math.sin(math.tau * j / sides), 0.0) for j in range(sides)]
    faces = [[0, 1 + j, 1 + (j + 1) % sides] for j in range(sides)]
    p.add(np.array(v, np.float64), faces, (.03, .04, .05), 0, True)
    p.normals = [(0.0, 0.0, 1.0)] * len(v)
    return p


def sky():
    """SM_KT_Sky: the storm sky's dome, a sphere 1 m in radius seen from inside (faces wound inward). The level scales
    it to 30 km round the valley; its material (M_AI_Storm) draws the overcast, the lightning in it and its opening
    from the view direction alone."""
    p = Part('SM_KT_Sky', (GLOW,))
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
    p.add(np.array(v, np.float64), faces, (.3, .32, .36), 0, True)
    p.normals = (-np.array(v, np.float64)).tolist()
    return p


RAIN_SHELLS = (3.5, 5.5, 8.5, 13.0, 20.0)     # radii (m) of the rain's shells round Physis
RAIN_LOW, RAIN_HIGH = -4.0, 14.0              # their height about her


def rain():
    """SM_KT_Rain: the rain: five upright shells round the origin (the director keeps them on Physis), each a cylinder
    from 4 m under her to 14 m over. uv: u counts columns round the shell (three to a metre, so a streak is as wide on
    every shell), v runs 0 at the foot to 1 at the top. M_AI_Rain draws one falling streak in each column."""
    p = Part('SM_KT_Rain', (GLOW,))
    sides = 96
    for k, r in enumerate(RAIN_SHELLS):
        columns = round(math.tau * r * 3.0)
        v, uv, faces = [], [], []
        for j in range(sides + 1):
            a = math.tau * j / sides + k * .37
            for z, t in ((RAIN_LOW, 0.0), (RAIN_HIGH, 1.0)):
                v.append((math.cos(a) * r, math.sin(a) * r, z))
                uv.append((columns * j / sides + k * 31.0, t))
        for j in range(sides):
            faces.append([j * 2, j * 2 + 1, j * 2 + 3, j * 2 + 2])
        p.add(np.array(v, np.float64), faces, (.5, .54, .6), 0, True, uv=np.array(uv, np.float64))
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


# Lower Aithra's dwellings (Kathodos's Serene houses: mesh, half depth along x, half width along y), doors (+x) to the street.
HOUSES = (('SM_AN_House0', 4.0, 3.5), ('SM_AN_House1', 3.0, 3.0))
TOWN_X = (-352.0, -238.0)         # the street's houses stand between these x


def _path_gap(x, y):
    return min((_segment_distance(np.array(x), np.array(y), ax, ay, bx, by) - half for ax, ay, bx, by, half, _k in plan.path_segments()), default=99.0)


def rod_rows():
    """The Field of Rods: (x, y, ground z) metres of every rod, in rings round the Spire, kept off the roads, the Chime
    Court, the theatre, the rim and the Eye."""
    G = grid()
    H = G['H'].astype(np.float64)
    keep = _clear(G)
    rows = []
    r = plan.RODS_R[0]
    ring = 0
    while r < plan.RODS_R[1]:
        n = int(2 * math.pi * r / 15.0)
        offset = (ring % 2) * .5
        for k in range(n):
            a = math.tau * (k + offset) / n
            x, y = plan.SPIRE[0] + math.cos(a) * r, plan.SPIRE[1] + math.sin(a) * r
            if plan.rim(x, y) > .9 or plan.in_ring(x, y, 6.0) or plan.in_theatre(x, y, 10.0) or plan.in_spate(x, y, 10.0) or plan.in_court(x, y, 8.0):
                continue
            if math.hypot(x - plan.CHIMES[0], y - plan.CHIMES[1]) < 70.0 or math.hypot(x - plan.CHIME_HALL[0], y - plan.CHIME_HALL[1]) < 50.0:
                continue
            i, j = int(round((x + HALF_X) / CELL)), int(round((y + HALF_Y) / CELL))
            if not (0 <= i < NX and 0 <= j < NY) or keep[i, j]:
                continue
            if _path_gap(x, y) < 4.5 or float(G['slope'][i, j]) > .3:
                continue
            rows.append((x, y, float(sample(H, x, y))))
        r += 16.0
        ring += 1
    return rows


def layout():
    G = grid()
    H = G['H'].astype(np.float64)
    rng = np.random.default_rng(SEED)
    keep = _clear(G)
    walk = (G['rim'] < .9) & (G['rent_d'] > plan.SPATE_RIM + 4.0)
    busy = keep | (G['path_d'] < G['path_half'] + 2.5) | (G['quarry'] > 0) | (G['pan'] > .02) | (G['sink'] > 0)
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
        return bool(keep[i, j]) or plan.in_spate(x, y, pad + 3.0) or plan.in_court(x, y, pad + 4.0) or plan.in_theatre(x, y, pad + 4.0) or \
            plan.in_ring(x, y, pad + 4.0) or plan.rim(x, y) > .9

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

    # Lower Aithra: houses along both sides of the Rain Road's street and Hall Lane, doors to the street, a second row behind.
    for name, kind, half, points in plan.PATHS:
        if name not in ('Rain Road', 'Hall Lane'):
            continue
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            length = math.hypot(bx - ax, by - ay)
            ux, uy = (bx - ax) / length, (by - ay) / length
            for side in (-1, 1):
                for row_k, back in enumerate((0.0, 15.0)):
                    d = 4.0
                    while d < length - 4.0:
                        mesh, hx, hy = HOUSES[rng.integers(0, len(HOUSES))]
                        d += hy
                        off = half + 5.0 + hx + back
                        x_, y_ = ax + ux * d - uy * side * off, ay + uy * d + ux * side * off
                        face = math.degrees(math.atan2(-ux * side, uy * side))
                        inside = TOWN_X[0] < x_ < TOWN_X[1]
                        if inside and not blocked(x_, y_, hx + 1.5) and free(x_, y_, max(hx, hy)) and rng.uniform() < (.85 if row_k == 0 else .5):
                            rows.setdefault(mesh, []).append(_row(x_, y_, lowest(x_, y_, hx, hy) - .25, face))
                            taken.append((x_, y_, max(hx, hy) * .95))
                        d += hy + (rng.uniform(5.0, 11.0) if rng.uniform() < .35 else 2.0)
    # Outlying dwellings, shuttered since the storm came, along the Rain Road and on the old terraces east of it.
    for x_, y_, yaw_ in ((-430.0, 46.0, 200.0), (-404.0, -38.0, 10.0), (-360.0, 92.0, 250.0), (-236.0, 150.0, 300.0), (-210.0, 220.0, 120.0),
                         (-120.0, 80.0, 220.0), (-30.0, 60.0, 180.0), (40.0, -90.0, 30.0)):
        if not blocked(x_, y_, 6.0) and free(x_, y_, 6.0):
            rows.setdefault('SM_AN_House%d' % rng.integers(0, 2), []).append(_row(x_, y_, lowest(x_, y_, 4.0, 4.0) - .25, yaw_))
            taken.append((x_, y_, 6.0))
    # Lanterns along every road, every 34 m, alternating sides; the First Ones' colonnade along the Spire Road, every
    # 24 m on both sides, some of its columns snapped by eleven years of lightning.
    for name, kind, half, points in plan.PATHS:
        if kind != 'road':
            continue
        side, carried = 1, 15.0          # lanterns every 30 m along the whole road, alternating sides
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            length = math.hypot(bx - ax, by - ay)
            ux, uy = (bx - ax) / length, (by - ay) / length
            d = carried
            while d < length:
                side = -side
                x_, y_ = ax + ux * d + uy * side * (half + 1.6), ay + uy * d - ux * side * (half + 1.6)
                if not blocked(x_, y_, .5) and free(x_, y_, .6):
                    put('SM_AN_Lantern', np.array([x_]), np.array([y_]), 1.0, sink=.1, yaw=np.array([math.degrees(math.atan2(uy, ux))]))
                    taken.append((x_, y_, .7))
                d += 30.0
            carried = d - length
            if name != 'Spire Road':
                continue
            for k in range(int(length // 24.0)):
                d = 12.0 + k * 24.0
                for s2 in (-1, 1):
                    x_, y_ = ax + ux * d + uy * s2 * (half + 5.0), ay + uy * d - ux * s2 * (half + 5.0)
                    if blocked(x_, y_, 1.5) or not free(x_, y_, 1.6):
                        continue
                    broken = rng.uniform() < .3
                    put('SM_AN_ColumnBroken' if broken else 'SM_AN_Column', np.array([x_]), np.array([y_]), 1.0, sink=.2, yaw=np.array([rng.uniform(0, 360)]))
                    taken.append((x_, y_, 1.8))
    # The Field of Rods: each a slender alloy mast with a crystal tip that holds a spark of the storm (the level hides
    # the sparks when the Mantle opens).
    for x_, y_, z_ in rod_rows():
        rows.setdefault('SM_KN_Rod', []).append(_row(x_, y_, z_ - .15, rng.uniform(0, 360), rng.uniform(-1.5, 1.5), rng.uniform(-1.5, 1.5)))
        rows.setdefault('SM_KN_RodSpark', []).append(_row(x_, y_, z_ - .15 + ROD_TIP, rng.uniform(0, 360)))
        taken.append((x_, y_, 1.2))
    # Crystals: clusters toward the crags and along the Spate, a few great ones as landmarks.
    x, y = candidates(11.0)
    rimward = np.clip((sample(G['rim'], x, y) - .62) / .28, 0, 1)
    ok = pick(walk & ~busy, x, y) & (rng.uniform(0, 1, len(x)) < .03 + .22 * rimward)
    ok &= np.array([free(a, b, 1.6) for a, b in zip(x, y)], bool)
    for a, b in zip(x[ok], y[ok]):
        put('SM_AV_Crystal%d' % rng.integers(0, 3), np.array([a]), np.array([b]), float(rng.uniform(.8, 1.5)), sink=.25, tilt=5.0)
        taken.append((a, b, 1.6))
    for x_, y_ in ((-420.0, 180.0), (-200.0, -150.0), (20.0, 100.0), (250.0, -200.0), (240.0, 280.0)):
        if not blocked(x_, y_, 4.0) and free(x_, y_, 4.0):
            put('SM_AV_CrystalGreat', np.array([x_]), np.array([y_]), float(rng.uniform(.8, 1.1)), sink=.6)
            taken.append((x_, y_, 4.5))
    # Heather and fern across the open floor, thicker toward the crags; wet tufts between.
    x, y = candidates(5.0)
    near_rim = np.clip((sample(G['rim'], x, y) - .45) / .45, 0, 1)
    ok = pick(walk & ~busy, x, y) & (rng.uniform(0, 1, len(x)) < .10 + .30 * near_rim)
    ok &= np.array([free(a, b, .8) for a, b in zip(x, y)], bool)
    x, y = x[ok], y[ok]
    big = rng.uniform(0, 1, len(x)) < .45
    put('SM_KN_Scrub0', x[big], y[big], rng.uniform(.7, 1.4, big.sum()), sink=.08, tilt=6.0)
    put('SM_KN_Scrub1', x[~big], y[~big], rng.uniform(.7, 1.5, (~big).sum()), sink=.05, tilt=8.0)
    x, y = candidates(2.6)
    ok = pick(walk & ~busy, x, y) & (rng.uniform(0, 1, len(x)) < .22 + .25 * np.clip((sample(G['rim'], x, y) - .4) / .5, 0, 1))
    put('SM_KN_Tuft', x[ok], y[ok], rng.uniform(.6, 1.4, ok.sum()), sink=.03, tilt=10.0)
    # Boulders and stones (scanned, darkened by the level), toward the crags, round the theatre and in the Spate's bed.
    x, y = candidates(8.0)
    near_q = np.exp(-((np.hypot(x - plan.THEATRE[0], y - plan.THEATRE[1]) - plan.THEATRE_R - 8.0) / 14.0) ** 2)
    rimward = np.clip((sample(G['rim'], x, y) - .72) / .18, 0, 1)
    ok = pick(walk & ~busy, x, y) & (rng.uniform(0, 1, len(x)) < .04 + .3 * rimward + .2 * near_q)
    ok &= np.array([free(a, b, 1.0) for a, b in zip(x, y)], bool)
    x, y = x[ok], y[ok]
    big = rng.uniform(0, 1, len(x)) < .3
    put('SM_GS_Boulder', x[big], y[big], rng.uniform(.8, 2.0, big.sum()), sink=.35, tilt=10.0)
    put('SM_GS_Stone', x[~big], y[~big], rng.uniform(.8, 2.4, (~big).sum()), sink=.1, tilt=14.0)
    ys_all = np.arange(-380.0, 380.0, 7.0)
    ys_ = ys_all + rng.uniform(-2, 2, len(ys_all))
    rx = np.array([plan.spate_x(v) + rng.uniform(-plan.SPATE_FLOOR + 1.5, plan.SPATE_FLOOR - 1.5) for v in ys_])
    ok = (np.abs(ys_ - plan.BRIDGE_Y) > 14.0) & (np.abs(ys_ - plan.SPATE_RAMP_Y) > 8.0) & (rng.uniform(0, 1, len(ys_)) < .5)
    ok &= np.array([plan.rim(a, b) < .92 for a, b in zip(rx, ys_)], bool)
    put('SM_GS_Boulder', rx[ok], ys_[ok], rng.uniform(.6, 1.4, ok.sum()), sink=.3, tilt=12.0)
    # Trees (the Grove's scans; author, 2026-11-22: as many as the level can carry): woods in clumps that a slow noise
    # lays out, thick toward the crags and thin in the valley's middle, kept 12 m off every path (the Storm Ward walks
    # them), out of the Field of Rods' inner rings, and clear of every set piece. Mostly pine, with birch, beech and oak,
    # and lightning-struck snags. Saplings and bushes at the woods' edges, ferns under them.
    spire_d = lambda a, b: math.hypot(a - plan.SPIRE[0], b - plan.SPIRE[1])
    x, y = candidates(6.2)
    wood = sample(.5 + .5 * nz(G['X'], G['Y'], SEED + 301, 3, 1 / 120.0), x, y)
    rimward = np.clip((sample(G['rim'], x, y) - .35) / .5, 0, 1)
    want = np.clip((wood - .42) * 2.4, 0, 1) * (.35 + .65 * rimward) + .25 * np.clip((sample(G['rim'], x, y) - .8) / .1, 0, 1)
    ok = pick(walk & ~busy, x, y) & (sample(G['path_d'], x, y) > 12.0) & (sample(G['slope'], x, y) < .5) & (rng.uniform(0, 1, len(x)) < want)
    ok &= np.array([spire_d(a, b) > 150.0 and not plan.in_spate(a, b, 8.0) and free(a, b, 2.2) for a, b in zip(x, y)], bool)
    trees = 0
    for a, b in zip(x[ok], y[ok]):
        if not free(a, b, 2.2):
            continue
        roll = rng.uniform()
        kind = 'SM_GV_Pine' if roll < .52 else 'SM_GV_Birch' if roll < .72 else 'SM_GV_Beech' if roll < .84 else 'SM_GV_Oak' if roll < .95 else 'SM_GV_Snag'
        put(kind, np.array([a]), np.array([b]), float(rng.uniform(.8, 1.45)), sink=.25, tilt=3.0)
        taken.append((a, b, 2.4))
        trees += 1
    # The crags' feet, beyond the walkable oval: a belt of pines up the first ledges (nobody walks there).
    x, y = candidates(9.0)
    r_ = sample(G['rim'], x, y)
    ok = (r_ > .9) & (r_ < 1.1) & (sample(G['slope'], x, y) < .9) & (rng.uniform(0, 1, len(x)) < .55)
    ok &= np.array([not plan.in_spate(a, b, 10.0) for a, b in zip(x, y)], bool)
    big = rng.uniform(0, 1, ok.sum()) < .8
    put('SM_GV_Pine', x[ok][big], y[ok][big], rng.uniform(.9, 1.6, big.sum()), sink=.4, tilt=4.0)
    put('SM_GV_Birch', x[ok][~big], y[ok][~big], rng.uniform(.9, 1.4, (~big).sum()), sink=.3, tilt=4.0)
    x, y = candidates(5.5)
    wood = sample(.5 + .5 * nz(G['X'], G['Y'], SEED + 301, 3, 1 / 120.0), x, y)
    edge = np.exp(-((wood - .45) / .12) ** 2)
    ok = pick(walk & ~busy, x, y) & (rng.uniform(0, 1, len(x)) < .08 + .5 * edge)
    ok &= np.array([free(a, b, 1.2) for a, b in zip(x, y)], bool)
    x, y = x[ok], y[ok]
    young = rng.uniform(0, 1, len(x)) < .3
    put('SM_GV_Sapling', x[young], y[young], rng.uniform(.8, 1.4, young.sum()), sink=.1, tilt=4.0)
    put('SM_GV_Bush', x[~young], y[~young], rng.uniform(.8, 1.5, (~young).sum()), sink=.08, tilt=5.0)
    x, y = candidates(4.0)
    wood = sample(.5 + .5 * nz(G['X'], G['Y'], SEED + 301, 3, 1 / 120.0), x, y)
    ok = pick(walk & ~busy, x, y) & (rng.uniform(0, 1, len(x)) < np.clip((wood - .38) * 2.2, 0, .8))
    x, y = x[ok], y[ok]
    which = rng.integers(0, 4, len(x))
    for k, name in enumerate(('SM_GS_FernA', 'SM_GS_FernB', 'SM_GS_FernC', 'SM_GS_FernD')):
        put(name, x[which == k], y[which == k], rng.uniform(1.1, 1.8, (which == k).sum()), sink=.03, tilt=6.0)
    # Grass (the Grove's scanned grass): everywhere the ground is open, thick, heavier in the low wet ground and thinner
    # under the woods and on the worn ground round the paths.
    x, y = candidates(2.15)
    wear = np.clip((sample(G['path_d'], x, y) - sample(G['path_half'], x, y)) / 5.0, 0, 1)
    lush = .5 + .5 * sample(nz(G['X'], G['Y'], SEED + 311, 3, 1 / 40.0), x, y)
    grassy = (G['rim'] < .93) & (G['rent_d'] > plan.SPATE_RIM + 2.0) & ~keep & (G['quarry'] <= 0) & (G['pan'] <= .02) & (G['sink'] <= 0)
    ok = pick(grassy, x, y) & (sample(G['slope'], x, y) < .7) & (rng.uniform(0, 1, len(x)) < (.35 + .5 * lush) * wear)
    ok &= np.array([not plan.in_ring(a, b, 3.0) for a, b in zip(x, y)], bool)
    put('SM_GV_Grass', x[ok], y[ok], rng.uniform(.65, 1.15, ok.sum()), sink=.05, tilt=8.0)
    # Puddles: discs of standing rain on the roads, the tracks and the pads, where the ground is level.
    x, y = candidates(7.0)
    level = sample(G['level'], x, y)
    flat = sample(G['slope'], x, y) < .03
    ok = (level > .9) & flat & (sample(G['rim'], x, y) < .88) & (rng.uniform(0, 1, len(x)) < .5)
    ok &= np.array([not plan.in_spate(a, b, 4.0) and not plan.in_court(a, b, 2.0) and not plan.in_theatre(a, b, 2.0) and not plan.in_ring(a, b, 2.0)
                    for a, b in zip(x, y)], bool)
    x, y = x[ok], y[ok]
    out = rows.setdefault('SM_KT_Disc', [])
    for a, b in zip(x, y):
        sx, sy = rng.uniform(.8, 2.6), rng.uniform(.6, 1.8)
        out.append(_row(a, b, float(sample(H, a, b)) + .025, rng.uniform(0, 360), 0.0, 0.0, (sx, sy, 1.0)))
    return dict(sorted(rows.items()))


def write_height(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    meta = {'half_x': HALF_X, 'half_y': HALF_Y, 'cell': CELL, 'nx': NX, 'ny': NY, 'court_z': plan.COURT_Z,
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
    for name in ('LEE', 'LEE_STILL', 'TOWN', 'TOWN_STILL', 'HALL', 'PORCH', 'PARTING', 'COURT_STILL', 'CISTERN', 'WALK_SHORE', 'THEATRE', 'THEATRE_STILL',
                 'CHIMES', 'CHIME_HALL', 'RELAY', 'EARTH', 'CHIME_LINE', 'CHIMES_STILL', 'RODS_STILL', 'GATE', 'SPIRE', 'KEEP', 'LOGGIA', 'LOGGIA_STILL',
                 'SEALED_LINK', 'SEALED_NOTE'):
        x, y = getattr(plan, name)[:2]
        out('  %-16s (%7.1f, %7.1f) z %6.1f' % (name, x, y, float(height_at(x, y))))
    rx = plan.spate_x(plan.BRIDGE_Y)
    out('  spate at the bridge: south rim z %.1f, bed z %.1f (water %.1f), north rim z %.1f' % (
        float(height_at(rx - plan.SPATE_RIM - 1.0, plan.BRIDGE_Y)), float(height_at(rx, plan.BRIDGE_Y)), spate_bed(plan.BRIDGE_Y) + plan.SPATE_WATER,
        float(height_at(rx + plan.SPATE_RIM + 1.0, plan.BRIDGE_Y))))
    out('  spate steps foot z %.1f, head z %.1f' % (float(height_at(plan.spate_x(plan.SPATE_RAMP_Y) - 2.0, plan.SPATE_RAMP_Y)),
                                                   float(height_at(plan.spate_x(plan.SPATE_RAMP_Y) - plan.SPATE_RIM - 14.0, plan.SPATE_RAMP_Y))))
    out('  cistern floor z %.1f; theatre rim z %.1f, stage z %.1f' % (float(height_at(plan.CISTERN[0] + 9.0, plan.CISTERN[1])),
        float(height_at(*plan.polar(plan.THEATRE, plan.THEATRE_STAIR_BEARING, plan.THEATRE_R + 3.0))), float(height_at(plan.THEATRE[0], plan.THEATRE[1]))))
    for k, (r_, depth) in enumerate(plan.THEATRE_STAIRS):
        foot = plan.polar(plan.THEATRE, plan.THEATRE_STAIR_BEARING, r_ - 9.0)
        top = plan.polar(plan.THEATRE, plan.THEATRE_STAIR_BEARING, r_ + 9.5)
        out('  theatre stair %d: foot ground z %.1f (stair foot %.1f), top ground z %.1f (stair top %.1f)' % (
            k, float(height_at(*foot)), plan.THEATRE_RIM_Z - depth, float(height_at(*top)), plan.THEATRE_RIM_Z - depth + 12.0))
    if rows is not None:
        out('scatter: ' + ', '.join('%s %d' % (k, len(v)) for k, v in rows.items()))


MESHES = [terrain_tile, court_water, spate_water, disc, sky, rain]
VARIANTS = {terrain_tile: plan.TILES_X * plan.TILES_Y}
_TILE = {'size': (2 * HALF_X / plan.TILES_X, 2 * HALF_Y / plan.TILES_Y, 0), 'tol': .01, 'pivot': 'any'}
CONTRACT = {'SM_KT_Terrain_%d_%d' % (i, j): _TILE for i in range(plan.TILES_X) for j in range(plan.TILES_Y)}
CONTRACT['SM_KT_CourtWater'] = {'pivot': 'any'}
CONTRACT['SM_KT_Spate'] = {'pivot': 'any'}
CONTRACT['SM_KT_Disc'] = {'pivot': 'any'}
CONTRACT['SM_KT_Sky'] = {'pivot': 'any'}
CONTRACT['SM_KT_Rain'] = {'pivot': 'any'}
