"""Asteria's own structures and props, and the rooms of the Night Within (level 9; Tools/asteria/README.md is the
contract). Everything else Asteria stands on is Kathodos's (SM_AN_, SM_AV_: the houses, columns, lanterns, walls, the
Span and the grand stair the Moonbridge and the Sky Stair are rewoven from) and Hesper's Unison meshes (SM_SN_Unison,
SM_SN_Shell), which Asteria wears as Umbra.

Pure numpy through kit and Arche's masonry helpers (Tools/arche_meshes/structures.py, loaded by its path). Metres,
Unreal axes (x forward, y right, z up).

The Orrery is the First Ones' great observatory, pale stone in long courses under a silver dome frame, its armillary
inside; the Vigil's Shroud is built onto it, eight tall vanes of black enamel folded over the dome like wings. The
Night Within is the Orrery as Caedra remembers it: the reading room, the Stair of Lamps, the roof, each standing in the
dark.
"""
import importlib.util as _util

from kit import *  # noqa: F401,F403

_spec = _util.spec_from_file_location('physis_arche_structures', ROOT / 'Tools/arche_meshes/structures.py')
_ast = _util.module_from_spec(_spec)
_spec.loader.exec_module(_ast)
for _name in ('arr', 'gquad', 'gbox', 'bar', 'loft', 'ngon', 'gem', 'lamp', 'weather', 'done', 'inlay', 'column12'):
    globals()[_name] = getattr(_ast, _name)
X, Y, Z = np.eye(3)


def _rng(seed):
    return np.random.default_rng(seed)


# ---------------------------------------------------------------- the Orrery

def orrery():
    """SM_YN_Orrery: the great observatory, 46 m tall. A round drum 18 m across in long courses of pale stone on a
    plinth, a tall pointed door on its front (+x), slit windows; a gallery ring at 26 m; above it a dome frame of
    twelve silver ribs, open, with the armillary inside (three silver rings round a crystal sphere); and the Shroud:
    eight tall vanes of black enamel rising from the gallery and folding in over the dome to a point at 46 m, violet
    light along their spines. Base pivot."""
    rng = _rng(9401)
    p = Part('SM_YN_Orrery', (STONE, ALLOY, CRYSTAL, GLOW, ELECTRUM))
    lathe(p, [(10.6, 0.0), (10.6, 1.0), (10.0, 1.1), (10.0, 1.6), (9.2, 1.7)], STONE_SHADOW, STONE, 48)
    for k, z0 in enumerate(np.arange(1.7, 26.0, 1.1)):          # long courses, each a slightly different stone
        r = 9.0 - .012 * (z0 - 1.7)
        lathe(p, [(r, z0), (r, z0 + 1.06), (r - .03, z0 + 1.1)], vary(rng, STONE_MOON, .04), STONE, 48)
    for z in (6.0, 14.0, 20.0):
        for a in np.linspace(0, TAU, 8, endpoint=False) + (.2 if z == 14.0 else 0):
            if abs(math.atan2(math.sin(a), math.cos(a))) < .45:
                continue           # the door's face
            c, s = math.cos(a), math.sin(a)
            r = 9.0 - .012 * (z - 1.7) + .02
            pts = [(c * r - s * .3, s * r + c * .3, z), (c * r + s * .3, s * r - c * .3, z), (c * r + s * .3, s * r - c * .3, z + 2.8),
                   (c * r, s * r, z + 3.2), (c * r - s * .3, s * r + c * .3, z + 2.8)]
            p.add(np.array(pts), [[4, 3, 2, 1, 0]], GLASS_N, CRYSTAL, False)
    # The door: a tall pointed opening (a dark recess) in a frame, with an electrum line round it.
    r = 9.0             # the door's leaf is SM_YN_OrreryDoor0 (shut, dark) or 1 (open, lit from inside), placed by the scenario
    for (y0, z0), (y1, z1) in (((1.5, 1.7), (1.5, 6.1)), ((-1.5, 1.7), (-1.5, 6.1)), ((1.5, 6.1), (0.0, 7.9)), ((-1.5, 6.1), (0.0, 7.9))):
        bar(p, (r + .1, y0, z0), (r + .1, y1, z1), .28, .2, STONE, STONE_MOON)
        inlay(p, (r + .21, y0 * .92, z0), (r + .21, y1 * .92, z1), .05, .006, X)
    # The gallery: a ring floor at 26 m with a parapet.
    lathe(p, [(9.0, 25.6), (11.2, 25.8), (11.4, 26.4), (9.0, 26.4)], STONE_SHADOW, STONE, 48)
    lathe(p, [(11.2, 26.4), (11.25, 27.5), (11.0, 27.6), (10.95, 26.4)], STONE_MOON, STONE, 48)
    # The dome frame: twelve silver ribs over the open top.
    for a in np.linspace(0, TAU, 12, endpoint=False):
        pts = [(math.cos(a) * 9.0 * math.cos(t), math.sin(a) * 9.0 * math.cos(t), 26.4 + 9.5 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 10)]
        tube(p, pts, .16, SILVER, ALLOY, 8)
    torus(p, (0, 0, 26.5), 9.0, .22, SILVER, ALLOY, 64, 8)
    # The armillary: three rings round a crystal sphere, each on its own tilt.
    for k, (R, tilt, yaw) in enumerate(((7.0, 23.0, 0.0), (6.1, 70.0, 40.0), (5.2, -35.0, 100.0))):
        s0 = len(p.v)
        torus(p, (0, 0, 0), R, .14, ELECTRUM_N if k == 0 else SILVER, ELECTRUM if k == 0 else ALLOY, 72, 8, 'z')
        v = np.asarray(p.v[s0:], np.float64)
        ct, st, cy, sy = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)), math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        v = v @ np.array([[1, 0, 0], [0, ct, -st], [0, st, ct]]).T
        v = v @ np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]]).T
        v[:, 2] += 32.0
        p.v[s0:] = v.tolist()
    blob(p, (0, 0, 32.0), 1.6, GLASS_N, CRYSTAL, 2, .02, 3)
    blob(p, (0, 0, 32.0), .5, GLOW_LAMP, GLOW, 1, .02, 4)
    tube(p, [(0, 0, 26.4), (0, 0, 30.4)], .25, SILVER_DARK, ALLOY, 10)
    return done(p, 9401, reach=3.0)


def shroud():
    """SM_YN_Shroud: the Shroud's eight vanes of black enamel, rising from the Orrery's gallery (26.6 m) and folding in
    over its dome to a point at 46 m, violet light along their spines. Its own mesh, so that it goes when the Shroud
    lifts (tag AsteriaScar). Pivot: the Orrery's (its base, the tower's axis); no collision."""
    rng = _rng(9402)
    p = Part('SM_YN_Shroud', (ENAMEL, GLOW))
    # The Shroud: eight vanes of black enamel from the gallery, leaning in over the dome to meet at 46 m.
    for k, a in enumerate(np.linspace(0, TAU, 8, endpoint=False) + TAU / 16):
        c, s = math.cos(a), math.sin(a)
        spine = [(c * 10.6 * (1 - t) ** .7, s * 10.6 * (1 - t) ** .7, 26.6 + 19.4 * t ** .9) for t in np.linspace(0, 1, 12)]
        for j in range(len(spine) - 1):
            (x0, y0, z0), (x1, y1, z1) = spine[j], spine[j + 1]
            w0, w1 = 1.8 * (1 - j / 11) + .1, 1.8 * (1 - (j + 1) / 11) + .1
            pa = [(x0 - s * w0, y0 + c * w0, z0), (x1 - s * w1, y1 + c * w1, z1), (x1 + s * w1, y1 - c * w1, z1), (x0 + s * w0, y0 - c * w0, z0)]
            p.add(np.array(pa), [[0, 1, 2, 3], [3, 2, 1, 0]], vary(rng, UMBRA, .1), ENAMEL, False)
        tube(p, spine, .12, GLOW_UMBRA, GLOW, 6)
    return p


def orrery_door(k):
    """SM_YN_OrreryDoor0, 1: the leaf of the Orrery's tall pointed door, 2.6 m wide, 5.9 m to its point. 0: shut, a dark
    recess (shown under the Shroud). 1: open, the light of the reading room behind it (shown once the Shroud lifts).
    Pivot: the Orrery's."""
    p = Part('SM_YN_OrreryDoor%d' % k, (ROCK,) if k == 0 else (GLOW, STONE))
    r = 9.0
    pts = [(r + .02, 1.3, 1.7), (r + .02, -1.3, 1.7), (r + .02, -1.3, 6.0), (r + .02, 0.0, 7.6), (r + .02, 1.3, 6.0)]
    if k == 0:
        p.add(np.array(pts), [[1, 2, 3, 4, 0][::-1]], col(.012, .012, .02), ROCK, False)
    else:
        p.add(np.array(pts), [[1, 2, 3, 4, 0][::-1]], GLOW_LAMP, GLOW, False)
        for z in (1.7, 1.95, 2.2):                       # three steps seen through the door
            bar(p, (r + .06, -1.1, z), (r + .06, 1.1, z), .1, .05, STONE, STONE_SHADOW)
    return p


# ---------------------------------------------------------------- the Night Within

def study():
    """SM_YN_Study: the reading room at the Orrery's foot as Caedra remembers it, 14 m by 12 m, 3.6 m to a ceiling with
    a round opening to the dark: a stone floor, pale walls with tall slit windows on the east (+y), shelves of
    tablets along the west wall, a long reading table (Ysel's chart lies on it as its own mesh), two lamps; a doorway
    2 m wide in the +x wall to the Stair of Lamps. Complex collision. Pivot: the floor's middle (z 0)."""
    p = Part('SM_YN_Study', (STONE, WOOD, ALLOY, CRYSTAL, GLOW, CLOTH))
    rng = _rng(9411)
    hx, hy, h = 7.0, 6.0, 3.6
    for i in range(14):
        for j in range(12):
            bevel_box(p, (-hx + .5 + i, -hy + .5 + j, -.05), (.49, .49, .05), vary(rng, STONE_MOON, .06), STONE, .01)
    bevel_box(p, (0, 0, -.35), (hx + .4, hy + .4, .25), STONE_SHADOW, STONE, .02)
    # The ceiling, in four slabs round a round opening 4 m across.
    for sx, sy, ex, ey in ((-hx - .4, -hy - .4, -2.0, hy + .4), (2.0, -hy - .4, hx + .4, hy + .4), (-2.0, -hy - .4, 2.0, -2.0), (-2.0, 2.0, 2.0, hy + .4)):
        bevel_box(p, ((sx + ex) / 2, (sy + ey) / 2, h + .15), ((ex - sx) / 2, (ey - sy) / 2, .15), STONE_SHADOW, STONE, .02)
    torus(p, (0, 0, h + .3), 2.0, .12, SILVER, ALLOY, 48, 8)
    wall = lambda c, half: bevel_box(p, c, half, STONE_MOON, STONE, .02)
    wall((-hx - .2, 0, h / 2), (.2, hy + .4, h / 2))
    wall((0, -hy - .2, h / 2), (hx, .2, h / 2))
    # The east wall with three slit windows.
    edges = [-hx, -4.6, -4.0, -.3, .3, 4.0, 4.6, hx]
    for k in range(0, len(edges), 2):
        y0, y1 = edges[k], edges[k + 1]
        wall(((y0 + y1) / 2, hy + .2, h / 2), ((y1 - y0) / 2, .2, h / 2))
    for x0, x1 in ((-4.6, -4.0), (-.3, .3), (4.0, 4.6)):
        wall(((x0 + x1) / 2, hy + .2, .45), ((x1 - x0) / 2, .2, .45))
        wall(((x0 + x1) / 2, hy + .2, h - .3), ((x1 - x0) / 2, .2, .3))
        quad(p, (x0, hy + .1, .9), (x1, hy + .1, .9), (x1, hy + .1, h - .6), (x0, hy + .1, h - .6), GLASS_N, CRYSTAL, two_sided=True)
    # The +x wall with the doorway (2 m wide, 2.6 m high).
    for y0, y1 in ((-hy - .4, -1.0), (1.0, hy + .4)):
        wall((hx + .2, (y0 + y1) / 2, h / 2), (.2, (y1 - y0) / 2, h / 2))
    wall((hx + .2, 0, 2.6 + (h - 2.6) / 2), (.2, 1.0, (h - 2.6) / 2))
    # Shelves of tablets along the west wall.
    for k in range(4):
        z = .4 + k * .75
        bevel_box(p, (-hx + .35, 0, z), (.3, 4.5, .03), WOOD_DARK, WOOD, .01)
        for j in range(int(rng.integers(10, 18))):
            y = rng.uniform(-4.3, 4.3)
            bevel_box(p, (-hx + .32, y, z + .2), (.2, rng.uniform(.03, .06), .17), vary(rng, STONE_MOON, .1), STONE, .005)
    # The long table, and a stool at it.
    bevel_box(p, (0, 0, .82), (2.4, .7, .05), WOOD_DARK, WOOD, .01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            bevel_box(p, (sx * 2.2, sy * .55, .4), (.05, .05, .4), WOOD_DARK, WOOD, .005)
    cylinder(p, (0, -1.3, 0), .25, .5, WOOD_DARK, WOOD, 12)
    # Two standing lamps of crystal on silver.
    for x, y in ((-4.5, -4.5), (4.5, 4.5)):
        tube(p, [(x, y, 0), (x, y, 1.7)], .04, SILVER, ALLOY, 8)
        blob(p, (x, y, 1.85), .14, GLOW_LAMP, GLOW, 1, .02, 5)
    quad(p, (-.6, -.4, .875), (.6, -.4, .875), (.6, .4, .875), (-.6, .4, .875), PARCHMENT, CLOTH)
    return p


def gallery(k):
    """SM_YN_Gallery0, SM_YN_Gallery1: a length of the Stair of Lamps, 8 m (x) by 5.4 m, 3.7 m high: a stone floor,
    walls with a lamp niche every 4 m (the lamps dark), a vaulted ceiling. Gallery1 holds Ysel's lamp's niche, lit.
    Open at both ends. Complex collision. Pivot: the floor's middle (z 0)."""
    p = Part('SM_YN_Gallery%d' % k, (STONE, ALLOY, CRYSTAL, GLOW) if k == 1 else (STONE, ALLOY, CRYSTAL))
    rng = _rng(9420 + k)
    hx, hy, h = 4.0, 2.7, 3.1
    for i in range(8):
        for j in range(5):
            bevel_box(p, (-hx + .5 + i, -2.5 + .5 + j * 1.0, -.05), (.49, .49, .05), vary(rng, STONE_MOON, .06), STONE, .01)
    bevel_box(p, (0, 0, -.35), (hx, hy, .25), STONE_SHADOW, STONE, .02)
    for sy in (-1, 1):
        bevel_box(p, (0, sy * (hy - .15), h / 2), (hx, .15, h / 2), STONE_MOON, STONE, .02)
        for x in (-2.0, 2.0):
            bevel_box(p, (x, sy * (hy - .32), 1.6), (.35, .05, .5), STONE_SHADOW, STONE, .01)
            lit = k == 1 and x > 0 and sy > 0
            blob(p, (x, sy * (hy - .42), 1.5), .1, GLOW_LAMP if lit else col(.06, .07, .09), GLOW if lit else CRYSTAL, 1, .02, 6)
    # The vault: a half barrel over the walls.
    s0 = len(p.v)
    ring = [(math.cos(t) * hy, math.sin(t) * .6 + h) for t in np.linspace(0, math.pi, 13)]
    for (y0, z0), (y1, z1) in zip(ring, ring[1:]):
        p.add(np.array([(-hx, y0, z0), (hx, y0, z0), (hx, y1, z1), (-hx, y1, z1)]), [[0, 1, 2, 3], [3, 2, 1, 0]], STONE_SHADOW, STONE, False)
    for x in (-hx + .2, hx - .2):
        pts = [(x, math.cos(t) * (hy - .1), math.sin(t) * .55 + h) for t in np.linspace(0, math.pi, 13)]
        tube(p, pts, .08, SILVER, ALLOY, 6)
    return p


def island():
    """SM_YN_Island: a piece of the Orrery's hill standing in the dark, 10 m in radius (scaled up where a room needs
    more): a flat top of flagstones and dust on a jagged underside of basalt hanging 8 m down. Complex collision.
    Pivot: its top's middle (z 0)."""
    p = Part('SM_YN_Island', (GROUND, ROCK))
    rng = _rng(9430)
    n, rings = 48, 6
    verts, faces = [(0.0, 0.0, 0.0)], []
    for i in range(1, rings + 1):
        r = 10.0 * i / rings
        for j in range(n):
            a = j * math.tau / n
            wob = 1.0 + .04 * math.sin(a * 5 + 1.3) * (i / rings)
            verts.append((math.cos(a) * r * wob, math.sin(a) * r * wob, rng.uniform(-.03, .03) * (i < rings)))
    for j in range(n):
        faces.append([0, 1 + j, 1 + (j + 1) % n])
    for i in range(rings - 1):
        for j in range(n):
            a, b = 1 + i * n + j, 1 + i * n + (j + 1) % n
            faces.append([a, a + n, b + n, b])
    p.add(np.array(verts), faces, DUST_NIGHT, GROUND, True)
    s0 = len(p.v)
    rim_pts = [(math.cos(j * math.tau / n) * 10.0 * (1.0 + .04 * math.sin(j * math.tau / n * 5 + 1.3)),
                math.sin(j * math.tau / n) * 10.0 * (1.0 + .04 * math.sin(j * math.tau / n * 5 + 1.3)), 0.0) for j in range(n)]
    layers = [rim_pts]
    for depth, shrink in ((1.5, .92), (4.0, .7), (6.5, .38)):
        layers.append([(x * shrink * rng.uniform(.9, 1.08), y * shrink * rng.uniform(.9, 1.08), -depth - rng.uniform(0, .8)) for x, y, _ in rim_pts])
    v = [q for layer in layers for q in layer] + [(0.0, 0.0, -8.0)]
    f = []
    for i in range(len(layers) - 1):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n
            f.append([a, b, b + n, a + n])
    tip = len(v) - 1
    for j in range(n):
        f.append([(len(layers) - 1) * n + j, (len(layers) - 1) * n + (j + 1) % n, tip])
    p.add(np.array(v), f, ROCK_NIGHT, ROCK, False)
    return p


def walk():
    """SM_YN_Walk: a walk of pale stone slabs 10 m long (x) and 2.4 m wide over the dark between the rooms, a low kerb
    each side. Pivot at the deck's top centre."""
    p = Part('SM_YN_Walk', (STONE,))
    rng = _rng(9431)
    for k in range(10):
        bevel_box(p, (-5.0 + .5 + k, 0, -.12), (.49, 1.2, .12), vary(rng, STONE_MOON, .07), STONE, .01)
    for sy in (-1, 1):
        bevel_box(p, (0, sy * 1.12, .08), (5.0, .08, .08), STONE_SHADOW, STONE, .01)
    bevel_box(p, (0, 0, -.5), (5.0, 1.0, .25), STONE_SHADOW, STONE, .02)
    return p


def scope():
    """SM_YN_Scope: Ysel's telescope on the roof: a long silver tube on a fork mount, tilted up toward the north-east,
    on a three-legged stand; a small crystal eyepiece. About 3.2 m tall. Base pivot."""
    p = Part('SM_YN_Scope', (ALLOY, CRYSTAL, ELECTRUM))
    for a in np.linspace(0, TAU, 3, endpoint=False):
        tube(p, [(math.cos(a) * .9, math.sin(a) * .9, 0.0), (0, 0, 1.4)], .04, SILVER_DARK, ALLOY, 6)
    cylinder(p, (0, 0, 1.4), .14, .3, SILVER, ALLOY, 12)
    for sy in (-1, 1):
        bevel_box(p, (0, sy * .28, 1.85), (.05, .03, .2), SILVER, ALLOY, .01)
    t = math.radians(38.0)
    a, b = (-1.1 * math.cos(t), 0, 1.95 - 1.1 * math.sin(t)), (1.6 * math.cos(t), 0, 1.95 + 1.6 * math.sin(t))
    tube(p, [a, b], [.17, .22], SILVER, ALLOY, 16)
    torus(p, (0, 0, 1.95), .24, .03, ELECTRUM_N, ELECTRUM, 20, 6, 'y')
    blob(p, b, .2, GLASS_N, CRYSTAL, 1, .01, 2, (.3, 1, 1))
    blob(p, a, .06, GLASS_N, CRYSTAL, 1, .01, 3)
    return done(p, 9432, reach=1.0)


def chart():
    """SM_YN_Chart: Ysel's star chart: a broad sheet of pale vellum on a slab of dark stone, weighted at its corners
    with four small crystals, lines of silver ink and pin-points of electrum. 1.4 m by 1 m, 0.1 m high (it lies on the
    reading table). Base pivot."""
    p = Part('SM_YN_Chart', (STONE, CLOTH, CRYSTAL, ELECTRUM))
    rng = _rng(9433)
    bevel_box(p, (0, 0, .03), (.7, .5, .03), STONE_SHADOW, STONE, .005)
    quad(p, (-.62, -.42, .062), (.62, -.42, .062), (.62, .42, .062), (-.62, .42, .062), PARCHMENT, CLOTH)
    for k in range(40):
        x, y = rng.uniform(-.55, .55), rng.uniform(-.36, .36)
        bevel_box(p, (x, y, .066), (.006, .006, .003), ELECTRUM_N, ELECTRUM, .001)
    for sx in (-1, 1):
        for sy in (-1, 1):
            gem(p, (sx * .58, sy * .38, .1), .03, .04, CRYSTAL, GLASS_N)
    return done(p, 9434, reach=.4)


def umbra_door():
    """SM_YN_UmbraDoor: the Shroud's dark standing in a doorway of the Night Within, 0.8 m deep, 2.2 m wide, 2.6 m
    tall: a slab of wavering sheets (its material, M_AS_Umbra, draws it). Box collision. Base pivot."""
    p = Part('SM_YN_UmbraDoor', (LICHEN,))
    for k, x in enumerate(np.linspace(-.3, .3, 4)):
        ys, zs = np.linspace(-1.1, 1.1, 12), np.linspace(0.0, 2.6, 10)
        gy, gz = np.meshgrid(ys, zs, indexing='ij')
        gx = x + .06 * np.sin(gy * 4.0 + k) * np.cos(gz * 2.2 + k)
        pts = np.stack([gx, gy, gz], -1).reshape(-1, 3)
        n = len(zs)
        faces = [[i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1] for i in range(len(ys) - 1) for j in range(n - 1)]
        p.add(pts, faces, UMBRA, LICHEN, True)
        p.add(pts, [f[::-1] for f in faces], UMBRA, LICHEN, True)
    return p


def lens():
    """SM_YN_Lens: Wend's lens, a disc of ground crystal 0.4 m across in a silver ring with a short handle. Centred
    (it hovers as an item)."""
    p = Part('SM_YN_Lens', (CRYSTAL, ALLOY))
    blob(p, (0, 0, 0), (.19, .19, .03), GLASS_N, CRYSTAL, 2, .0, 1)
    torus(p, (0, 0, 0), .2, .025, SILVER, ALLOY, 32, 6)
    tube(p, [(.22, 0, 0), (.42, 0, 0)], .025, SILVER, ALLOY, 8)
    centre(p)
    return p


def star_stone():
    """SM_YN_StarStone: one of the Hall of Charts' star-stones, a waist-high block of dark basalt with a map of a
    constellation set into its top in electrum and crystal. 0.9 m by 0.9 m, 1.1 m tall. Base pivot."""
    p = Part('SM_YN_StarStone', (ROCK, ELECTRUM, CRYSTAL))
    rng = _rng(9435)
    bevel_box(p, (0, 0, .55), (.45, .45, .55), ROCK_NIGHT, ROCK, .04)
    pts = [(rng.uniform(-.35, .35), rng.uniform(-.35, .35)) for _ in range(7)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        bar(p, (x0, y0, 1.104), (x1, y1, 1.104), .012, .006, ELECTRUM, ELECTRUM_N)
    for x, y in pts:
        gem(p, (x, y, 1.11), .02, .02, CRYSTAL, GLASS_N)
    return done(p, 9436, reach=.6)


MESHES = [orrery, shroud, orrery_door, study, gallery, island, walk, scope, chart, umbra_door, lens, star_stone]
VARIANTS = {gallery: 2, orrery_door: 2}
CONTRACT = {
    'SM_YN_Orrery': {'size': (22.8, 22.8, 0), 'tol': .1},
    'SM_YN_Shroud': {'pivot': 'any'},
    'SM_YN_OrreryDoor0': {'pivot': 'any'},
    'SM_YN_OrreryDoor1': {'pivot': 'any'},
    'SM_YN_Study': {'pivot': 'any'},
    'SM_YN_Gallery0': {'pivot': 'any', 'size': (8.0, 5.4, 0), 'tol': .05},
    'SM_YN_Gallery1': {'pivot': 'any', 'size': (8.0, 5.4, 0), 'tol': .05},
    'SM_YN_Island': {'pivot': 'any'},
    'SM_YN_Walk': {'pivot': 'any', 'size': (10.0, 2.4, 0), 'tol': .05},
    'SM_YN_UmbraDoor': {'size': (0, 2.2, 2.6), 'tol': .1},
    'SM_YN_Lens': {'pivot': 'centre'},
}
