"""Aithra's own structures and props (level 12; Tools/aithra/README.md is the contract). The Spire itself (its ribs,
galleries and Crown, the Eye's floor, the Keeper's Room, the lift) is spire.py's; the city's houses, halls, columns,
arches, walls, lanterns and crystals are Kathodos's (SM_AN_, SM_AV_), worn wet.

Aithra's own pieces are what the Mantle added to a First Ones' city: the three Anchors and their tines, the Storm
Ward's ward-walls, the rods of the field; and what the scenario needs of the old city: the Cistern Walk and its island,
the Gnomon House's door, the Gnomon, the Thunderhead's Core, and the Mantle's keystone.

Pure numpy through kit and Arche's masonry helpers (Tools/arche_meshes/structures.py, loaded by its path). Metres,
Unreal axes (x forward, y right, z up).
"""
import importlib.util as _util

from kit import *  # noqa: F401,F403
import physis_aithra_plan as plan

_spec = _util.spec_from_file_location('physis_arche_structures', ROOT / 'Tools/arche_meshes/structures.py')
_ast = _util.module_from_spec(_spec)
_spec.loader.exec_module(_ast)
for _name in ('arr', 'gquad', 'gbox', 'bar', 'loft', 'ngon', 'gem', 'unit'):
    globals()[_name] = getattr(_ast, _name)
X, Y, Z = np.eye(3)


def _rng(seed):
    return np.random.default_rng(seed)


def sdone(p, seed=0, pivot='base', centre_xy=True, dust=1.2, amount=.16):
    """Ends a builder: a little grime and the wet's darkening toward the ground, then stands it on z 0 with its
    footprint centred (pivot 'base'), centres it ('centre'), or leaves it where it is ('any')."""
    grime(p, 0, amount, 1.6, seed)
    if pivot == 'base':
        v = np.asarray(p.v, np.float64)
        p.v = (v - np.array([0.0, 0.0, v[:, 2].min()])).tolist()
        ao(p, 0, dust, .66)
        finish(p, True, centre_xy, False)
    elif pivot == 'centre':
        centre(p)
    else:
        ao(p, 0, dust, .72)
    return p


def strut(p, a, b, r, colour=STEEL, slot=ALLOY, sides=6):
    tube(p, [a, b], r, colour, slot, sides, True, False)


def railing(p, a, b, h=1.05, colour=STEEL, slot=ALLOY, every=1.6, r=.025):
    """A handrail from a to b (points at walking height): posts every `every` m, a top rail and a knee rail."""
    a, b = arr(a), arr(b)
    n = max(1, int(round(np.linalg.norm(b - a) / every)))
    for k in range(n + 1):
        q = a + (b - a) * k / n
        strut(p, q, q + arr((0, 0, h)), r * 1.3, colour, slot)
    strut(p, a + arr((0, 0, h)), b + arr((0, 0, h)), r * 1.2, colour, slot)
    strut(p, a + arr((0, 0, h * .5)), b + arr((0, 0, h * .5)), r, colour, slot)


# ---------------------------------------------------------------- the Cistern Walk

def _walk_part(p, rng, x0, x1, deck_z, pier_depth, w=4.0):
    """A length of the Cistern Walk along x: a stone deck `w` wide, its top at deck_z, slabs across it, a low parapet on
    each side with an electrum line, and a pier every 6 m going pier_depth down."""
    gbox(p, (x0, -w / 2, deck_z - .45), (x1, w / 2, deck_z), STONE, vary(rng, PALE, .04), 1.5, .03)
    n = int(round((x1 - x0) / 1.5))
    for k in range(n):
        a = x0 + k * (x1 - x0) / n
        gbox(p, (a + .02, -w / 2 + .35, deck_z), (a + (x1 - x0) / n - .02, w / 2 - .35, deck_z + .03), STONE, vary(rng, PALE_LIGHT, .07), 1.5, .01)
    for s in (-1, 1):
        y0, y1 = sorted((s * w / 2, s * (w / 2 - .3)))
        gbox(p, (x0, y0, deck_z), (x1, y1, deck_z + .9), STONE, vary(rng, PALE, .04), 1.5, .03)
        bar(p, (x0, s * (w / 2 - .3) - s * .005, deck_z + .7), (x1, s * (w / 2 - .3) - s * .005, deck_z + .7), .01, .06, ELECTRUM, GOLD, up=Y)
    for x_ in np.arange(x0 + 3.0, x1, 6.0):
        gbox(p, (x_ - .7, -w / 2 + .3, deck_z - pier_depth), (x_ + .7, w / 2 - .3, deck_z - .45), STONE, vary(rng, PALE_DARK, .06), 1.5, .04)
        gbox(p, (x_ - 1.0, -w / 2 + .1, deck_z - .8), (x_ + 1.0, w / 2 - .1, deck_z - .45), STONE, vary(rng, PALE, .05), 1.5, .04)


def walk():
    """SM_KN_Walk: a 12 m section of the Cistern Walk (x along it), 4 m wide: a stone deck on two piers, low parapets;
    the deck's top at z 3.0 over the piers' feet. Base pivot."""
    rng = _rng(12013)
    p = Part('SM_KN_Walk', (STONE, ELECTRUM))
    _walk_part(p, rng, -6.0, 6.0, plan.WALK_UP, plan.WALK_UP)
    return sdone(p, 12013, dust=.8, amount=.22)


def walk_span():
    """SM_KN_WalkSpan: the walk's last span over the Cistern, which the Storm Ward unwove (Reweave knits it): 16 m long,
    no piers (it springs from the walk to the island). Pivot: the deck's top centre."""
    rng = _rng(12014)
    p = Part('SM_KN_WalkSpan', (STONE, ELECTRUM))
    _walk_part(p, rng, -8.0, 8.0, 0.0, 0.0)
    for s in (-1, 1):
        gbox(p, (-8.0, s * 1.1 - .3, -1.1), (8.0, s * 1.1 + .3, -.45), STONE, vary(rng, PALE_DARK, .05), 2.0, .04)
    return sdone(p, 12014, 'any', dust=.0, amount=.18)


def island():
    """SM_KN_Island: the island in the Cistern's middle: a stone drum 6 m in radius standing 15 m from the Cistern's
    floor to its top (level with the walk), courses of dressed stone, a band of blue tile at the old water line, a
    low parapet round the top with a gap toward +y (the walk). Base pivot."""
    rng = _rng(12015)
    p = Part('SM_KN_Island', (STONE, TILE, ELECTRUM))
    hgt = plan.CISTERN_DEPTH + plan.WALK_UP
    rings = 10
    for k in range(rings):
        z0, z1 = hgt * k / rings, hgt * (k + 1) / rings
        cylinder(p, (0, 0, z0), plan.ANCHOR_R - .03 * (k % 2), z1 - z0, vary(rng, PALE_DARK if k < 6 else PALE, .05), STONE, 40)
    cylinder(p, (0, 0, hgt * .62), plan.ANCHOR_R + .04, .5, TILE_BLUE, TILE, 40)
    cylinder(p, (0, 0, hgt - .2), plan.ANCHOR_R + .25, .2, PALE_LIGHT, STONE, 40)
    sides = 40
    for k in range(sides):
        a0, a1 = math.tau * k / sides, math.tau * (k + 1) / sides
        mid = math.degrees((a0 + a1) / 2)
        if abs(((mid - 90.0) + 180) % 360 - 180) < 22:
            continue
        r0, r1 = plan.ANCHOR_R - .1, plan.ANCHOR_R + .2
        pts = [(math.cos(a) * r, math.sin(a) * r, z) for z in (hgt, hgt + .9) for r in (r0, r1) for a in (a0, a1)]
        q = np.array(pts)
        hexa(p, [q[0], q[1], q[2], q[3], q[4], q[5], q[6], q[7]], vary(rng, PALE, .04), STONE)
    torus(p, (0, 0, hgt + .75), plan.ANCHOR_R + .21, .025, GOLD, ELECTRUM, 40, 4, arc=math.radians(316.0), start=math.radians(112.0))
    return sdone(p, 12015, dust=2.0, amount=.25)


# ---------------------------------------------------------------- the Mantle's own

def anchor():
    """SM_KN_Anchor: one of the Mantle's three Anchors: a stone footing 8 m square, three alloy legs leaning in to a
    collar 6 m up, and through the collar a crystal pylon 11 m tall with the storm's charge alive in its core; electrum
    bands, three ground cables running out along the footing, the Vigil's night-blue housing at its foot. Base pivot."""
    rng = _rng(12016)
    p = Part('SM_KN_Anchor', (ALLOY, ENAMEL, STONE, GLOW, ELECTRUM, CRYSTAL))
    gbox(p, (-4.0, -4.0, 0.0), (4.0, 4.0, .35), STONE, PALE, 1.2, .03)
    cylinder(p, (0, 0, .35), 1.5, .5, PALE_DARK, STONE, 12)
    for k in range(3):
        a = math.tau * k / 3 + .3
        foot = (math.cos(a) * 3.3, math.sin(a) * 3.3, .35)
        tube(p, [foot, (math.cos(a) * 2.2, math.sin(a) * 2.2, 3.4), (math.cos(a) * .75, math.sin(a) * .75, 6.0)], [.2, .16, .11], vary(rng, SILVER, .04), ALLOY, 8, True, True)
        cylinder(p, (foot[0], foot[1], .35), .38, .14, SILVER_DARK, ALLOY, 10)
        b = a + math.pi / 3
        tube(p, [(math.cos(b) * .9, math.sin(b) * .9, .9), (math.cos(b) * 2.4, math.sin(b) * 2.4, .42), (math.cos(b) * 3.9, math.sin(b) * 3.9, .4)], .07, SILVER_DARK, ALLOY, 6,
             True, False)
    torus(p, (0, 0, 6.0), .78, .12, SILVER_DARK, ALLOY, 24, 8)
    bevel_box(p, (0, 0, 1.25), (.75, .75, .4), vary(rng, ENAMEL_NIGHT, .1), ENAMEL, .06)
    for k in range(4):
        a = math.tau * k / 4 + math.pi / 4
        bar(p, (math.cos(a) * 1.07, math.sin(a) * 1.07, .9), (math.cos(a) * 1.07, math.sin(a) * 1.07, 1.6), .16, .02, ENAMEL, ENAMEL_VIOLET)
    # the pylon: a six-sided crystal shaft, a bright core inside it, a point
    for z0, z1, r0, r1 in ((1.65, 6.0, .52, .46), (6.0, 9.6, .46, .34)):
        lathe(p, [(r0, z0), (r1, z1)], CRYSTAL_ICE, CRYSTAL, 6, smooth=False)
    gem(p, (0, 0, 10.2), .34, 1.4, CRYSTAL, CRYSTAL_ICE, Z, 6, low=.6)
    cylinder(p, (0, 0, 1.7), .2, 8.2, GLOW_CHARGE, GLOW, 6)
    for z in (2.4, 4.2, 7.6, 9.0):
        torus(p, (0, 0, z), .5 - (z - 2.4) * .02, .035, GOLD, ELECTRUM, 6, 4)
    for k in range(6):
        a = math.tau * k / 6
        gem(p, (math.cos(a) * .95, math.sin(a) * .95, 6.25), .09, .45, GLOW, GLOW_CHARGE, Z, 4, low=.15)
    return sdone(p, 12016, dust=1.0, amount=.2)


def tine():
    """SM_KN_Tine: an Anchor's tine: a two-pronged fork of alloy 1.5 m tall on a short stone post, a violet bead between
    the prongs (BP_Switch wears it; struck, it rings once and the Anchor lets go). Its flat faces +x. Base pivot."""
    p = Part('SM_KN_Tine', (ALLOY, STONE, GLOW, ELECTRUM))
    cylinder(p, (0, 0, 0), .3, .25, PALE_DARK, STONE, 12)
    cylinder(p, (0, 0, .25), .09, .5, SILVER, ALLOY, 10)
    torus(p, (0, 0, .75), .12, .03, GOLD, ELECTRUM, 12, 4)
    for s in (-1, 1):
        tube(p, [(0, 0, .75), (0, s * .2, .9), (0, s * .2, 1.5)], [.05, .045, .035], SILVER, ALLOY, 8, True, True)
    blob(p, (0, 0, 1.08), (.06, .06, .06), GLOW_CHARGE, GLOW, 1, .0, 3)
    return sdone(p, 12017, dust=.4, amount=.15)


def barricade():
    """SM_KN_Barricade: one of the Storm Ward's ward-walls, 8 m along y, 1 m deep, 3.6 m tall: two alloy posts on stone
    feet, white enamel plates between three rails, a violet band along the top, a dim red AL lamp on each post
    (BP_SettleBarrier wears it; Settle dissolves it). Base pivot."""
    rng = _rng(12026)
    p = Part('SM_KN_Barricade', (ENAMEL, ALLOY, GLOW, STONE))
    for sy in (-1, 1):
        y = sy * 3.85
        bevel_box(p, (0, y, .15), (.5, .3, .15), PALE_DARK, STONE, .03)
        bevel_box(p, (0, y, 1.9), (.18, .15, 1.75), SILVER_DARK, ALLOY, .02)
        blob(p, (0, y, 3.75), (.12, .12, .08), tuple(np.array(GLOW_WARD[:3]) * .45), GLOW, 1, .0, 3 + sy)
    for z in (.5, 1.9, 3.3):
        bevel_box(p, (0, 0, z), (.12, 3.7, .07), SILVER, ALLOY, .015)
    for k in range(6):
        y0 = -3.6 + k * 1.2
        for z0, z1 in ((.6, 1.8), (2.0, 3.2)):
            for sx in (-1, 1):
                bevel_box(p, (sx * .06, y0 + .6, (z0 + z1) / 2), (.05, .57, (z1 - z0) / 2), vary(rng, ENAMEL_WHITE if (k + (z0 > 1)) % 2 else ENAMEL_NIGHT, .05), ENAMEL, .015)
    bevel_box(p, (0, 0, 3.4), (.11, 3.7, .2), vary(rng, ENAMEL_VIOLET, .04), ENAMEL, .015)
    return sdone(p, 12026, dust=1.0)


def rod():
    """SM_KN_Rod: one of the field's rods: a slender alloy mast 9 m tall on a small stone foot, two electrum bands, three
    short fins near the top, a dark crystal point (its spark is SM_KN_RodSpark). Base pivot."""
    p = Part('SM_KN_Rod', (ALLOY, STONE, ELECTRUM, CRYSTAL))
    cylinder(p, (0, 0, 0), .3, .3, PALE_DARK, STONE, 8)
    tube(p, [(0, 0, .3), (0, 0, 4.5), (0, 0, 8.4)], [.09, .06, .03], SILVER, ALLOY, 6, True, True)
    for z in (1.4, 6.2):
        torus(p, (0, 0, z), .1 - z * .006, .02, GOLD, ELECTRUM, 6, 4)
    for k in range(3):
        a = math.tau * k / 3
        q = np.array([(0, 0, 7.2), (math.cos(a) * .32, math.sin(a) * .32, 7.6), (0, 0, 8.2)])
        p.add(q, [[0, 1, 2], [2, 1, 0]], SILVER_DARK, ALLOY, False)
    gem(p, (0, 0, 8.7), .07, .32, CRYSTAL, col(.25, .3, .4), Z, 6, low=.3)
    return sdone(p, 12018, dust=.5, amount=.12)


def rod_spark():
    """SM_KN_RodSpark: the spark of the storm a rod holds at its point while the Mantle stands: a small bright bead.
    Centre pivot (it sits ROD_TIP over the rod's foot)."""
    p = Part('SM_KN_RodSpark', (GLOW,))
    gem(p, (0, 0, 0), .1, .28, GLOW, GLOW_CHARGE, Z, 6)
    return sdone(p, 12019, 'centre', dust=.0, amount=.0)


def loggia_door():
    """SM_KN_GnomonDoor: the Gnomon House's door (1.5 m by 3.1): one slab of pale stone with a round crystal lock that has
    not seen the sun in eleven years (tag AithraSky). Base pivot; faces +x."""
    rng = _rng(12020)
    p = Part('SM_KN_GnomonDoor', (STONE, CRYSTAL, ELECTRUM))
    gbox(p, (-.1, -.75, 0.0), (.1, .75, 3.1), STONE, vary(rng, PALE, .03), .8, .03)
    cylinder(p, (0, 0, 0), .26, .04, CRYSTAL_ICE, CRYSTAL, 16)
    v = np.asarray(p.v[-34:], np.float64)
    p.v[-34:] = (np.stack([v[:, 2], v[:, 1], v[:, 0]], 1) + arr((.1, 0, 1.7))).tolist()
    torus(p, (.11, 0, 1.7), .3, .025, GOLD, ELECTRUM, 20, 4, 'x')
    return sdone(p, 12020, dust=.5, amount=.15)


def gnomon():
    """SM_KN_Gnomon: the Gnomon: the sky-readers' sundial, a bronze dial 0.7 m across with its hour lines in electrum and
    a crystal blade that throws the shadow (a Health Augmentation). Centre pivot."""
    p = Part('SM_KN_Gnomon', (RED, ELECTRUM, CRYSTAL))
    cylinder(p, (0, 0, -.03), .35, .05, BRONZE_PALE, RED, 24)
    torus(p, (0, 0, .02), .34, .018, GOLD, ELECTRUM, 24, 4)
    for k in range(12):
        a = math.tau * k / 12
        bar(p, (math.cos(a) * .14, math.sin(a) * .14, .023), (math.cos(a) * .31, math.sin(a) * .31, .023), .012, .004, ELECTRUM, GOLD)
    q = np.array([(-.02, 0, .02), (.28, 0, .02), (-.02, 0, .3)])
    for s in (-1, 1):
        t = q + np.array([0, s * .012, 0])
        p.add(t, [[0, 1, 2] if s > 0 else [2, 1, 0]], CRYSTAL_ICE, CRYSTAL, False)
    return sdone(p, 12021, 'centre', dust=.0, amount=.05)


def core():
    """SM_KN_Core: the Thunderhead's Core: a knot of crystal the size of two fists that eleven years of lightning grew
    in its frame, still warm (a Health Augmentation). Centre pivot."""
    rng = _rng(12022)
    p = Part('SM_KN_Core', (CRYSTAL, GLOW, ELECTRUM))
    blob(p, (0, 0, 0), .09, GLOW_SUN, GLOW, 1, .1, 4)
    for k in range(9):
        d = unit(rng.normal(0, 1, 3))
        gem(p, tuple(d * .1), .05 + rng.uniform(0, .03), .2 + rng.uniform(0, .12), CRYSTAL, vary(rng, CRYSTAL_ICE, .08), d, 6, low=.08)
    torus(p, (0, 0, 0), .2, .012, GOLD, ELECTRUM, 20, 4, 'x')
    return sdone(p, 12022, 'centre', dust=.0, amount=.0)


def keystone():
    """SM_KN_Keystone: the Mantle's keystone, which lets the storm down: an upright ring of pale stone 3.2 m across in
    twelve voussoirs on a stepped foot, an electrum line round its face, a lens of blue glaze in its eye. The one who leads
    the Vigil had it unwoven, so that no keeper could ever be made to open the sky (Reweave knits it). Its face +x.
    Base pivot."""
    rng = _rng(12023)
    p = Part('SM_KN_Keystone', (STONE, ELECTRUM, TILE))
    gbox(p, (-.6, -1.5, 0.0), (.6, 1.5, .3), STONE, PALE_DARK, .8, .03)
    gbox(p, (-.45, -1.1, .3), (.45, 1.1, .55), STONE, PALE, .8, .03)
    cz, r0, r1, t = 2.25, 1.05, 1.6, .28
    n = 12
    for k in range(n):
        a0, a1 = math.tau * k / n + .012, math.tau * (k + 1) / n - .012
        pts = []
        for x in (-t, t):
            for r in (r0, r1):
                for a in (a0, a1):
                    pts.append((x, math.sin(a) * r, cz + math.cos(a) * r))
        q = np.array(pts)
        hexa(p, [q[0], q[1], q[2], q[3], q[4], q[5], q[6], q[7]], vary(rng, PALE_LIGHT if k % 2 else PALE, .05), STONE)
    torus(p, (t + .01, 0, cz), 1.33, .02, GOLD, ELECTRUM, 36, 4, 'x')
    s0 = len(p.v)
    gem(p, (0, 0, 0), 1.0, .14, TILE, TILE_BLUE, Z, 12)
    v = np.asarray(p.v[s0:], np.float64)
    p.v[s0:] = (np.stack([v[:, 2], v[:, 1], v[:, 0]], 1) + arr((0, 0, cz))).tolist()
    return sdone(p, 12023, dust=.6, amount=.15)


MESHES = [walk, walk_span, island, anchor, tine, barricade, rod, rod_spark, loggia_door, gnomon, core, keystone]
CONTRACT = {
    'SM_KN_Barricade': {'size': (1.0, 8.0, 0), 'tol': .1},
    'SM_KN_WalkSpan': {'pivot': 'any', 'size': (16.0, 0, 0), 'tol': .05},
    'SM_KN_Walk': {'size': (12.0, 0, 0), 'tol': .05},
    'SM_KN_Island': {'size': (0, 0, plan.CISTERN_DEPTH + plan.WALK_UP + .9), 'tol': .05},
    'SM_KN_RodSpark': {'pivot': 'centre'},
    'SM_KN_Gnomon': {'pivot': 'centre'},
    'SM_KN_Core': {'pivot': 'centre'},
}
