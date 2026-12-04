"""Eschatia's own structures and props (level 14; Tools/eschatia/README.md is the contract). The houses, halls, columns,
arches, walls, lanterns and crystal clusters are Kathodos's (SM_AN_, SM_AV_); the ward-wall and the lift are Aithra's.

Eschatia's own pieces: the First Ones' footbridge (read in the past at Rise 2 and the Stack, rewoven at the Tarn), the
Closing Stone, the stones hung in the air, the Tarn's islet, the Stack, the Pale's Bounds, their dials and the
Keystone, the Keystone Court's gate, veil and floor, the song bower and its bowl, the Tally House, its door, the Count
and the Warder's Sigil.

Pure numpy through kit and Arche's masonry and crystal helpers (loaded by their paths). Metres, Unreal axes.
"""
import importlib.util as _util
import sys as _sys

from kit import *  # noqa: F401,F403
import physis_eschatia_plan as plan

_spec = _util.spec_from_file_location('physis_arche_structures', ROOT / 'Tools/arche_meshes/structures.py')
_ast = _util.module_from_spec(_spec)
_spec.loader.exec_module(_ast)
for _name in ('arr', 'gquad', 'gbox', 'bar', 'loft', 'ngon', 'gem', 'unit', 'rot'):
    globals()[_name] = getattr(_ast, _name)
_spec = _util.spec_from_file_location('physis_arche_figures', ROOT / 'Tools/arche_meshes/figures.py')
_fig = _util.module_from_spec(_spec)
_spec.loader.exec_module(_fig)
crystal = _fig.crystal
_here = str(HERE)
while _here in _sys.path:
    _sys.path.remove(_here)
_sys.path.insert(0, _here)
X, Y, Z = np.eye(3)
TAU = math.tau
LENS_DARK = col(.035, .022, .085)


def _rng(seed):
    return np.random.default_rng(seed)


def sdone(p, seed=0, pivot='base', centre_xy=True, dust=1.2, amount=.14):
    """Ends a builder: a little grime and darkening toward the ground, then stands it on z 0 with its footprint centred
    ('base'), centres it ('centre'), or leaves it where it is ('any')."""
    grime(p, 0, amount, 1.6, seed)
    if pivot == 'base':
        v = np.asarray(p.v, np.float64)
        p.v = (v - np.array([0.0, 0.0, v[:, 2].min()])).tolist()
        ao(p, 0, dust, .68)
        finish(p, True, centre_xy, False)
    elif pivot == 'centre':
        centre(p)
    return p


def strut(p, a, b, r, colour=SILVER, slot=ALLOY, sides=6):
    tube(p, [a, b], r, colour, slot, sides, True, False)


def voussoirs(p, rng, c, r0, r1, t, n, slot=STONE, plane='yz', a_from=0.0, a_to=TAU, gap=.012, light=DRESSED_LIGHT, dark=DRESSED):
    """A ring (or an arc) of n wedge blocks round c, inner radius r0, outer r1, half thickness t; plane 'yz' (its
    axis x) or 'xy' (its axis z)."""
    c = arr(c)
    for k in range(n):
        a0 = a_from + (a_to - a_from) * k / n + gap
        a1 = a_from + (a_to - a_from) * (k + 1) / n - gap
        pts = []
        for s in (-t, t):
            for r in (r0, r1):
                for a in (a0, a1):
                    pts.append((s, math.sin(a) * r, math.cos(a) * r) if plane == 'yz' else (math.cos(a) * r, math.sin(a) * r, s))
        hexa(p, arr(pts) + c, vary(rng, light if k % 2 else dark, .05), slot)


def rock_body(p, rng, seed, radius, zs, sides=28, rough=.35, slot=ROCK, c0=MOUNTAIN, c1=MOUNTAIN_PALE, exact=(), caps=''):
    """A column or lump of living rock: rings at heights zs with radius(z), each vertex pushed in or out by noise
    (faceted, so it reads as broken stone). Rings whose index is in `exact` stay true circles (a lip something stands
    on). Returns the rings."""
    ang = np.linspace(0, TAU, sides, endpoint=False)
    rings, cols = [], []
    for i, z in enumerate(zs):
        r = radius(z)
        if i in exact:
            rr = np.full(sides, r)
        else:
            n = noise2(np.cos(ang) * 2.2 + z * .21 + seed, np.sin(ang) * 2.2 - z * .17, seed + 1) + .5 * noise2(np.cos(ang) * 5.0 + z * .6, np.sin(ang) * 5.0 + z * .5, seed + 2)
            rr = r * (1 + rough * .5 * n) + rough * .25 * n
        rings.append(np.stack([np.cos(ang) * rr, np.sin(ang) * rr, np.full(sides, z)], 1))
        cols.append(np.asarray(mix(c0, c1, rng.uniform(.1, .9)), np.float64))
    start = len(p.v)
    loft(p, np.array(rings), slot, np.array(cols), caps)
    c = np.asarray(p.c[start:], np.float64)                 # each facet its own tone
    c[:, :3] = np.minimum(c[:, :3] * (.72 + .56 * rng.uniform(0, 1, len(c)))[:, None], .9)
    p.c[start:] = c.tolist()
    return rings


def flags_disc(p, rng, r, z, rings=4, slot=STONE, hole=0.0, light=DRESSED_LIGHT, dark=DRESSED):
    """A paved disc at height z (faces up): rings of flags, each its own tone, out to radius r exactly."""
    edges = np.linspace(hole, r, rings + 1)
    for i in range(rings):
        r0, r1 = edges[i], edges[i + 1]
        n = max(6, int(round(TAU * (r0 + r1) / 2 / 1.5)))
        off = rng.uniform(0, TAU)
        for k in range(n):
            a0, a1 = off + TAU * k / n, off + TAU * (k + 1) / n
            steps = 3
            aa = np.linspace(a0, a1, steps + 1)
            inner = [(math.cos(a) * r0, math.sin(a) * r0, z) for a in aa]
            outer = [(math.cos(a) * r1, math.sin(a) * r1, z) for a in aa]
            col_ = vary(rng, light if (k + i) % 3 else dark, .07)
            if r0 < 1e-6:
                p.add(arr([(0, 0, z)] + outer), [[0, j + 1, j + 2] for j in range(steps)], col_, slot, False)
            else:
                p.add(arr(inner + outer), [[j, steps + 1 + j, steps + 2 + j, j + 1] for j in range(steps)], col_, slot, False)


# ---------------------------------------------------------------- the footbridge

def bridge():
    """SM_ZN_Bridge: the First Ones' footbridge: 16 m along x, 2.4 m wide, a flat deck of pale flags from end to end (its
    top the plane z 0), a low parapet (0.9 m) each side of slim piers and a stone rail with crystal lights in it, and under it a
    keel of crystal on three shallow ribs. Pivot: the deck's top centre."""
    rng = _rng(14001)
    p = Part('SM_ZN_Bridge', (STONE, CRYSTAL, ELECTRUM, GLOW))
    n = 16
    for k in range(n):                       # the deck: sixteen courses, each its own tone, tight joints
        x0, x1 = -8.0 + k, -7.0 + k
        gbox(p, (x0 + .006, -1.2, -.32), (x1 - .006, 1.2, 0.0), STONE, vary(rng, DRESSED_LIGHT if k % 2 else DRESSED, .05), 1.2, .012, skip='')
    for side in (-1, 1):
        y0, y1 = side * 1.02, side * 1.2
        gbox(p, (-8.0, min(y0, y1), 0.0), (8.0, max(y0, y1), .12), STONE, DRESSED_DARK, (2.0, 1.0, 1.0), .02)         # the kerb
        for k in range(9):
            x = -7.8 + k * 1.95
            gbox(p, (x - .1, min(y0, y1), .12), (x + .1, max(y0, y1), .78), STONE, vary(rng, DRESSED, .05), 1.0, .025)
            if k < 8:
                cx = x + .975
                gem(p, (cx, side * 1.11, .46), .075, .2, CRYSTAL, vary(rng, CRYSTAL_ICE, .1), Z, 6)
                blob(p, (cx, side * 1.11, .46), (.028, .028, .05), GLOW_PALE, GLOW, 1, .0, k)
        gbox(p, (-8.0, min(y0, y1) - .02 * 0, .78), (8.0, max(y0, y1), .9), STONE, DRESSED_LIGHT, (2.0, 1.0, 1.0), .03)   # the rail
        strut(p, (-8.0, side * 1.205, .84), (8.0, side * 1.205, .84), .012, GOLD, ELECTRUM, 4)
    # three ribs under the deck, shallow arcs from end to end, and the crystal keel hanging from them
    for y in (-.8, 0.0, .8):
        pts = [(x, y, -.32 - 1.1 * (1 - (x / 8.0) ** 2)) for x in np.linspace(-8.0, 8.0, 17)]
        for a, b in zip(pts, pts[1:]):
            bar(p, a, b, .22, .3, STONE, vary(rng, DRESSED_DARK, .06))
    for x in np.linspace(-6.4, 6.4, 9):
        sag = -.32 - 1.1 * (1 - (x / 8.0) ** 2)
        gbox(p, (x - .11, -.9, sag - .1), (x + .11, .9, sag + .12), STONE, DRESSED_DARK, 1.0, .02)
    for k in range(13):
        x = -6.0 + k
        sag = -.32 - 1.1 * (1 - (x / 8.0) ** 2) - .12
        ln = rng.uniform(.5, 1.25) * (1.25 - abs(x) / 9.0)
        c0 = tone(mix(CRYSTAL_VIOLET, CRYSTAL_ICE, rng.uniform(0, 1)), .7)
        crystal(p, (x + rng.uniform(-.2, .2), rng.uniform(-.25, .25), sag), unit((rng.uniform(-.2, .2), rng.uniform(-.25, .25), -1.0)), ln * .13, ln, rng, c0,
                mix(c0, CRYSTAL_PALE, .6), core=GLOW_PALE if k % 3 == 0 else None)
    grime(p, 0, .12, 1.6, 14001)
    return p


# ---------------------------------------------------------------- the Closing Stone

def closestone():
    """SM_ZN_Closestone: the Closing Stone: a standing ring of pale stone 6 m across in twenty-four voussoirs, held in a
    yoke of two stone horns on a plinth 4 m square; an electrum line round each face, small crystals where the yoke
    takes it; 7 m tall, the ring's opening along x. Base pivot. (Its woven twin SM_AW_Closestone hangs sundered.)"""
    rng = _rng(14002)
    p = Part('SM_ZN_Closestone', (STONE, ELECTRUM, CRYSTAL))
    gbox(p, (-2.0, -2.0, 0.0), (2.0, 2.0, .3), STONE, DRESSED_DARK, 1.0, .03)
    gbox(p, (-1.6, -1.6, .3), (1.6, 1.6, .58), STONE, DRESSED, .8, .03)
    cz, r0, r1, t = 4.0, 2.3, 3.0, .32
    voussoirs(p, rng, (0, 0, cz), r0, r1, t, 24)
    for s in (-1, 1):
        torus(p, (s * (t + .012), 0, cz), 2.65, .022, GOLD, ELECTRUM, 48, 4, 'x')
    for side in (-1, 1):                      # the yoke: a horn each side, rising from the plinth to hold the ring's lower third
        path = [(0, side * .9, .58), (0, side * 1.9, 1.0), (0, side * 2.9, 1.9), (0, side * 3.35, 3.1), (0, side * 3.3, 4.1)]
        for k, (a, b) in enumerate(zip(path, path[1:])):
            w = .78 - .12 * k
            bar(p, a, b, w, w * .8, STONE, vary(rng, DRESSED if k % 2 else DRESSED_LIGHT, .05), up=X)
        gbox(p, (-.36, side * 3.05 - .22, 3.95), (.36, side * 3.05 + .22, 4.3), STONE, DRESSED_LIGHT, .5, .03)
        for dx in (-.25, .25):
            crystal(p, (dx, side * 3.35, 4.25), unit((dx * .6, side * .25, 1.0)), .09, rng.uniform(.6, .9), rng, tone(CRYSTAL_ICE, .7), CRYSTAL_PALE)
    for dx in (-.15, .15):
        crystal(p, (dx, 0, .55), unit((dx, 0, 1.0)), .07, .42, rng, tone(CRYSTAL_VIOLET, .7), CRYSTAL_PALE)
    return sdone(p, 14002, dust=.8, amount=.12)


# ---------------------------------------------------------------- stones in the air, the islet, the Stack

def _hung(name, seed, radius, depth, crystals):
    rng = _rng(seed)
    p = Part(name, (STONE, ROCK, CRYSTAL, GLOW))
    flags_disc(p, rng, radius, 0.0, rings=max(2, int(radius / 1.4)))
    kerb = .22
    ang = np.linspace(0, TAU, 40, endpoint=False)
    top = np.stack([np.cos(ang) * radius, np.sin(ang) * radius, np.zeros(40)], 1)
    low = np.stack([np.cos(ang) * (radius - .05), np.sin(ang) * (radius - .05), np.full(40, -kerb)], 1)
    loft(p, np.array([low, top]), STONE, DRESSED_DARK)

    def r_at(z):
        t = np.clip(-(z + kerb) / (depth - kerb), 0, 1)
        return (radius - .12) * (1 - t) ** .62 + .05
    zs = [-kerb] + list(-kerb - (depth - kerb) * np.linspace(.08, 1.0, 9) ** 1.15)
    rock_body(p, rng, seed, r_at, zs[::-1], 40, .28, exact=(len(zs) - 1,), caps='b')
    for k in range(crystals):                # crystal grown from the underside, pointing down and out
        a = rng.uniform(0, TAU)
        d = radius * rng.uniform(.15, .8)
        t = rng.uniform(.12, .55)
        z = -kerb - (depth - kerb) * t
        rr = min(d, float(r_at(z)) * .85)
        ln = min(depth * rng.uniform(.14, .34), depth + z - .15)
        c0 = tone(mix(CRYSTAL_VIOLET, CRYSTAL_ICE, rng.uniform(0, 1)), .65)
        crystal(p, (math.cos(a) * rr, math.sin(a) * rr, z), unit((math.cos(a) * .25, math.sin(a) * .25, -1.0)), ln * .12, ln, rng, c0, mix(c0, CRYSTAL_PALE, .6),
                core=GLOW_PALE if k % 4 == 0 else None)
    grime(p, 0, .14, 1.6, seed)
    return p


def hanging():
    """SM_ZN_Hanging: the stone the Vigil hung over the Orchard Terrace: a flat paved top 6 m in radius (the plane z 0,
    walkable to its edge, no parapet), 7 m of rock tapering to a point beneath, crystal grown from the underside.
    Pivot: the top's centre."""
    return _hung('SM_ZN_Hanging', 14003, plan.HANG_R, 7.0, 16)


def step_stone():
    """SM_ZN_StepStone: the smaller hung stone: a flat top 3 m in radius, 4 m deep. Pivot: the top's centre."""
    return _hung('SM_ZN_StepStone', 14004, 3.0, 4.0, 8)


def islet():
    """SM_ZN_Islet: the Tarn's islet: a drum ISLET_R in radius and TARN_DEPTH tall, living rock below and four dressed
    courses above, a paved top, a 0.9 m parapet with a gap toward +y (the walk lands there). Base pivot."""
    rng = _rng(14005)
    p = Part('SM_ZN_Islet', (STONE, ROCK, ELECTRUM))
    R, hgt = plan.ISLET_R, plan.TARN_DEPTH
    rock_body(p, rng, 14005, lambda z: R + .7 * (1 - z / (hgt - 2.0)) ** 1.5 if z < hgt - 2.0 else R, list(np.linspace(0, hgt - 2.0, 7)), 40, .12, exact=(6,), caps='b')
    for k in range(4):
        z0 = hgt - 2.0 + .5 * k
        cylinder(p, (0, 0, z0), R - .02 * (k % 2), .5, vary(rng, DRESSED_DARK if k < 2 else DRESSED, .05), STONE, 40)
    flags_disc(p, rng, R, hgt + .001, 4)
    sides = 40
    for k in range(sides):
        a0, a1 = TAU * k / sides, TAU * (k + 1) / sides
        mid = math.degrees((a0 + a1) / 2)
        if abs(((mid - 90.0) + 180) % 360 - 180) < 22:
            continue
        r0, r1 = R - .28, R
        pts = [(math.cos(a) * r, math.sin(a) * r, z) for z in (hgt, hgt + .9) for r in (r0, r1) for a in (a0, a1)]
        hexa(p, arr(pts), vary(rng, DRESSED, .05), STONE)
    torus(p, (0, 0, hgt + .82), R + .01, .02, GOLD, ELECTRUM, 40, 4, arc=math.radians(316.0), start=math.radians(112.0))
    return sdone(p, 14005, dust=2.0, amount=.2)


def stack():
    """SM_ZN_Stack: the Stack: a column of the mountain's rock 16 m tall standing off the Watch's cliff; its flat paved top
    STACK_R in radius (the plane z 16), wider and rougher toward the foot, its sides too steep to climb; crystal in its
    cracks. Base pivot."""
    rng = _rng(14006)
    p = Part('SM_ZN_Stack', (STONE, ROCK, CRYSTAL))
    R = plan.STACK_R

    def r_at(z):
        return R + 1.8 * (1 - z / 16.0) ** 1.7
    zs = list(np.linspace(0, 15.6, 14)) + [16.0 - .25]
    rock_body(p, rng, 14006, r_at, zs, 44, .4, exact=(len(zs) - 1,), caps='b')
    cylinder(p, (0, 0, 15.75), R, .246, DRESSED_DARK, STONE, 44)
    flags_disc(p, rng, R, 16.0, 4)
    for k in range(14):
        a, z = rng.uniform(0, TAU), rng.uniform(2.0, 13.5)
        rr = float(r_at(z)) * .96
        ln = rng.uniform(.7, 2.0)
        c0 = tone(mix(CRYSTAL_VIOLET, CRYSTAL_ICE, rng.uniform(0, 1)), .65)
        crystal(p, (math.cos(a) * rr, math.sin(a) * rr, z), unit((math.cos(a), math.sin(a), rng.uniform(.5, 1.6))), ln * .12, ln, rng, c0, mix(c0, CRYSTAL_PALE, .6))
    grime(p, 0, .16, 2.2, 14006)
    ao(p, 0, 3.0, .6)
    return p


# ---------------------------------------------------------------- the Pale's works

def _yoke(p, rng, z0, s):
    """A Bound's working part, 6.5 * s tall over z0: two stone horns, a crystal lens between them with the Pale's
    light at its core, an electrum ring, alloy fingers, a lintel and a crystal finial."""
    for side in (-1, 1):
        path = [(0, side * .75 * s, z0), (0, side * 1.45 * s, z0 + 1.1 * s), (0, side * 1.75 * s, z0 + 2.5 * s), (0, side * 1.6 * s, z0 + 3.8 * s),
                (0, side * 1.05 * s, z0 + 4.75 * s)]
        for k, (a, b) in enumerate(zip(path, path[1:])):
            w = (.62 - .08 * k) * s
            bar(p, a, b, w, w * .85, STONE, vary(rng, DRESSED if k % 2 else DRESSED_LIGHT, .05), up=X)
        strut(p, (0, side * 1.62 * s, z0 + 3.0 * s), (0, side * 1.12 * s, z0 + 3.0 * s), .045 * s, SILVER, ALLOY, 6)
        gem(p, (0, side * 1.72 * s, z0 + 2.55 * s), .12 * s, .3 * s, CRYSTAL, CRYSTAL_ICE, Y, 6)
    cz = z0 + 3.0 * s
    gem(p, (0, 0, cz), 1.05 * s, .3 * s, CRYSTAL, tone(CRYSTAL_PALE, .9), X, 16)
    gem(p, (0, 0, cz), .36 * s, .345 * s, GLOW, GLOW_PALE, X, 8)
    torus(p, (0, 0, cz), 1.09 * s, .05 * s, GOLD, ELECTRUM, 40, 6, 'x')
    for a in (math.radians(55), math.radians(125), math.radians(235), math.radians(305)):
        strut(p, (0, math.sin(a) * 1.1 * s, cz + math.cos(a) * 1.1 * s), (0, math.sin(a) * 1.55 * s, cz + math.cos(a) * 1.55 * s), .035 * s, SILVER, ALLOY, 6)
    gbox(p, (-.3 * s, -1.25 * s, z0 + 4.6 * s), (.3 * s, 1.25 * s, z0 + 4.95 * s), STONE, DRESSED_LIGHT, .7 * s, .03 * s)
    top = z0 + 6.5 * s
    base = (0, 0, z0 + 4.9 * s)
    pre = len(p.v)
    crystal(p, base, Z, .2 * s, 1.6 * s, rng, tone(CRYSTAL_ICE, .7), CRYSTAL_PALE, core=GLOW_PALE, segs=3)
    v = np.asarray(p.v[pre:], np.float64)                    # the finial's apex exactly at the contract's height
    k = (top - base[2]) / (v[:, 2].max() - base[2])
    v[:, 2] = base[2] + (v[:, 2] - base[2]) * k
    p.v[pre:] = v.tolist()
    for side in (-1, 1):
        crystal(p, (0, side * .8 * s, z0 + 4.9 * s), unit((0, side * .3, 1.0)), .1 * s, .8 * s, rng, tone(CRYSTAL_VIOLET, .7), CRYSTAL_PALE)


def bound():
    """SM_ZN_Bound: one of the Pale's three Bounds: a crystal lens in a yoke of two stone horns on a stepped footing, the
    Pale's bone-white light at its core (glow slot), 7 m. Its face +x. Base pivot."""
    rng = _rng(14007)
    p = Part('SM_ZN_Bound', (STONE, CRYSTAL, GLOW, ELECTRUM, ALLOY))
    gbox(p, (-1.2, -1.5, 0.0), (1.2, 1.5, .26), STONE, DRESSED_DARK, .8, .03)
    gbox(p, (-.9, -1.15, .26), (.9, 1.15, .5), STONE, DRESSED, .7, .03)
    _yoke(p, rng, .5, 1.0)
    return sdone(p, 14007, dust=.8, amount=.12)


def keystone():
    """SM_ZN_Keystone: the Keystone: a Bound made great, 11 m, on three round steps 7 m across. Its face +x. Base pivot."""
    rng = _rng(14008)
    p = Part('SM_ZN_Keystone', (STONE, CRYSTAL, GLOW, ELECTRUM, ALLOY))
    for k, r in enumerate((3.5, 2.95, 2.4)):
        cylinder(p, (0, 0, .3 * k), r, .3, vary(rng, DRESSED_DARK if k == 0 else DRESSED, .04), STONE, 48)
        flags_disc(p, rng, r, .3 * (k + 1) + .001, 2, hole=r - .58)
    flags_disc(p, rng, 2.4, .901, 2)
    _yoke(p, rng, .9, (11.0 - .9) / 6.5)
    return sdone(p, 14008, dust=1.0, amount=.12)


def dial():
    """SM_ZN_Dial: a Bound's dial (BP_Switch wears it): a stone post 1.5 m tall, a round face toward +x with an electrum
    ring, eleven small marks and a crystal hand, a bead of the Pale's light at its hub. Base pivot."""
    rng = _rng(14009)
    p = Part('SM_ZN_Dial', (STONE, ELECTRUM, CRYSTAL, GLOW))
    gbox(p, (-.3, -.36, 0.0), (.3, .36, .16), STONE, DRESSED_DARK, .5, .02)
    gbox(p, (-.17, -.2, .16), (.17, .2, .95), STONE, DRESSED, .5, .025)
    cz = 1.1
    pre = len(p.v)
    cylinder(p, (0, 0, -.11), .4, .22, DRESSED_LIGHT, STONE, 24)
    v = np.asarray(p.v[pre:], np.float64)
    p.v[pre:] = np.stack([v[:, 2], v[:, 1], v[:, 0] + cz], 1).tolist()         # its axis laid along x
    for f in p.f[-26:]:
        f.reverse()
    torus(p, (.115, 0, cz), .33, .022, GOLD, ELECTRUM, 28, 5, 'x')
    for k in range(11):
        a = TAU * k / 11
        gem(p, (.118, math.sin(a) * .26, cz + math.cos(a) * .26), .02, .02, ELECTRUM, GOLD, X, 4)
    gem(p, (.14, 0, cz + .13), .035, .15, CRYSTAL, CRYSTAL_ICE, Z, 4, low=.13)
    blob(p, (.14, 0, cz), (.035, .045, .045), GLOW_PALE, GLOW, 1, .0, 3)
    return sdone(p, 14009, dust=.5, amount=.1)


# ---------------------------------------------------------------- the Keystone Court

def gate():
    """SM_ZN_Gate: the Keystone Court's gate: two piers at y +-4 either side of a 6 m opening, a lintel of three stones
    over it 6.6 m up, a crystal on each pier and a ring-mark of electrum on the lintel; the passage along x. Base pivot."""
    rng = _rng(14010)
    p = Part('SM_ZN_Gate', (STONE, ELECTRUM, CRYSTAL))
    for side in (-1, 1):
        y0, y1 = side * 3.0, side * 5.0
        lo, hi = min(y0, y1), max(y0, y1)
        gbox(p, (-1.15, lo - .1, 0.0), (1.15, hi + .1, .5), STONE, DRESSED_DARK, .9, .03)
        for k in range(8):
            z0 = .5 + k * .7625
            inset = .03 * (k % 2)
            gbox(p, (-1.0 + inset, lo + inset, z0), (1.0 - inset, hi - inset, z0 + .7625), STONE, vary(rng, DRESSED if k % 2 else DRESSED_LIGHT, .05), 1.0, .03)
        crystal(p, (0, side * 4.0, 7.35), Z, .2, 1.5, rng, tone(CRYSTAL_ICE, .7), CRYSTAL_PALE, segs=3)
        for dx in (-.5, .5):
            crystal(p, (dx, side * 4.0, 7.35), unit((dx, side * .2, 1.0)), .1, .7, rng, tone(CRYSTAL_VIOLET, .7), CRYSTAL_PALE)
    for (y0, y1) in ((-5.1, -1.7), (-1.7, 1.7), (1.7, 5.1)):
        gbox(p, (-1.05, y0 + .01, 6.6), (1.05, y1 - .01, 7.4), STONE, vary(rng, DRESSED_LIGHT, .05), 1.2, .04)
    for s in (-1, 1):
        torus(p, (s * 1.06, 0, 7.0), .28, .02, GOLD, ELECTRUM, 24, 4, 'x')
    return sdone(p, 14010, dust=1.2, amount=.14)


def veil():
    """SM_ZN_Veil: the gate's veil: a hanging of woven light 6 m wide (y) and 6.4 m tall, sixty strands in two layers
    under an alloy rod, electrum weights at their feet (glow slot; tag EschatiaVeil: it lifts when Serith has asked).
    Base pivot; box collision."""
    rng = _rng(14011)
    p = Part('SM_ZN_Veil', (GLOW, ALLOY, ELECTRUM))
    strut(p, (0, -3.0, 6.32), (0, 3.0, 6.32), .08, SILVER, ALLOY, 8)
    for layer, x in enumerate((-.12, .12)):
        n = 30
        for k in range(n):
            y = -2.95 + 5.9 * (k + .5 * layer) / (n - .5)
            w = .075
            z0 = .12 + rng.uniform(0, .1)
            q = arr([(x, y - w, z0), (x, y + w, z0), (x, y + w, 6.3), (x, y - w, 6.3)])
            c = tone(GLOW_PALE, rng.uniform(.55, 1.0))
            p.add(q, [[0, 1, 2, 3], [3, 2, 1, 0]], c, GLOW, False)
            gem(p, (x, y, z0 - .04), .05, .08, ELECTRUM, GOLD, Z, 4)
    v = np.asarray(p.v, np.float64)
    p.v = (v - np.array([0, 0, v[:, 2].min()])).tolist()
    return p


def court_floor():
    """SM_ZN_CourtFloor: the Keystone Court's paved floor: radius COURT_R, rings of pale flags round a dark middle, a
    kerb; its top at z 0.15, pivot its middle at z 0."""
    rng = _rng(14012)
    p = Part('SM_ZN_CourtFloor', (STONE, ELECTRUM))
    R = plan.COURT_R
    cylinder(p, (0, 0, 0.0), R, .149, DRESSED_DARK, STONE, 96)
    flags_disc(p, rng, R - .6, .15, 14, light=DRESSED_LIGHT, dark=DRESSED)
    flags_disc(p, rng, R, .15, 1, hole=R - .6, light=DRESSED_DARK, dark=DRESSED_DARK)
    for r in (8.0, 16.0, 24.0):
        torus(p, (0, 0, .152), r, .03, GOLD, ELECTRUM, 96, 4)
    return p


# ---------------------------------------------------------------- the bower, the Tally House, the relics

def bower():
    """SM_ZN_Bower: the song bower: a small open pavilion 6 x 6 m on a low floor; pierced stone screens 3 m tall on
    three sides and either side of a doorway 1.6 m wide in the +x face (the lattice stands in it); four corner posts
    carrying eight alloy ribs to a crystal at the crown, 5.2 m. Base pivot."""
    rng = _rng(14013)
    p = Part('SM_ZN_Bower', (STONE, ALLOY, CRYSTAL, ELECTRUM))
    gbox(p, (-3.0, -3.0, 0.0), (3.0, 3.0, .15), STONE, DRESSED_DARK, 1.0, .02)

    def screen(a, b):
        """A pierced screen from a to b (xy), 3 m tall, .26 thick: a plinth course, slim piers, a rail."""
        a, b = arr(a), arr(b)
        d = unit(b - a)
        nrm = arr((-d[1], d[0]))
        length = float(np.linalg.norm(b - a))

        def blk(s0, s1, z0, z1, colour, th=.13):
            c0, c1 = a + d * s0 - nrm * th, a + d * s1 + nrm * th
            gbox(p, (min(c0[0], c1[0]), min(c0[1], c1[1]), z0), (max(c0[0], c1[0]), max(c0[1], c1[1]), z1), STONE, colour, .8, .02)
        blk(0, length, .15, .95, vary(rng, DRESSED, .05))
        blk(0, length, 2.7, 3.0, vary(rng, DRESSED_LIGHT, .05), .16)
        n = max(2, int(round(length / .45)))
        for k in range(n + 1):
            s = length * k / n
            blk(max(s - .07, 0), min(s + .07, length), .95, 2.7, vary(rng, DRESSED_LIGHT, .06), .09)
    screen((-2.87, -3.0), (-2.87, 3.0))
    screen((-3.0, -2.87), (3.0, -2.87))
    screen((-3.0, 2.87), (3.0, 2.87))
    screen((2.87, -3.0), (2.87, -.8))
    screen((2.87, .8), (2.87, 3.0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            gbox(p, (sx * 2.72 - .28, sy * 2.72 - .28, .15), (sx * 2.72 + .28, sy * 2.72 + .28, 3.4), STONE, vary(rng, DRESSED, .04), .8, .03)
            gem(p, (sx * 2.72, sy * 2.72, 3.62), .14, .3, CRYSTAL, CRYSTAL_ICE, Z, 6)
    for k in range(8):
        a = TAU * k / 8 + TAU / 16
        e = arr((math.cos(a), math.sin(a), 0))
        r = 3.6 if k % 2 == 0 else 2.95
        pts = bezier(e * r * 1.0 + arr((0, 0, 3.0)), e * r * .95 + arr((0, 0, 4.2)), e * 1.4 + arr((0, 0, 4.9)), arr((0, 0, 4.9)), 8)
        pts = [q for q in pts if abs(q[0]) <= 3.0 and abs(q[1]) <= 3.0]
        tube(p, pts, .035, SILVER, ALLOY, 5, True, False)
    for side in (-1, 1):                      # the doorway's jambs
        gbox(p, (2.74, side * .8 - .1 if side < 0 else .8, .15), (3.0, side * .8 if side < 0 else .9, 3.0), STONE, DRESSED_LIGHT, .8, .02)
    torus(p, (0, 0, 4.9), .22, .03, GOLD, ELECTRUM, 16, 4)
    crystal(p, (0, 0, 4.75), Z, .09, .5, rng, tone(CRYSTAL_ICE, .7), CRYSTAL_PALE)
    return sdone(p, 14013, dust=1.0, amount=.12)


def bowl():
    """SM_ZN_Bowl: the song bowl: a bronze bowl 0.4 m across with an electrum rim on a small foot. Centre pivot."""
    p = Part('SM_ZN_Bowl', (RED, ELECTRUM))
    prof = [(.05, 0.0), (.07, .012), (.06, .03), (.12, .06), (.175, .11), (.195, .17), (.2, .22)]
    lathe(p, prof, BRONZE, RED, 28)
    lathe(p, [(.19, .22), (.185, .17), (.165, .115), (.11, .07), (.0, .06)], tone(BRONZE_PALE, 1.1), RED, 28)
    torus(p, (0, 0, .22), .195, .009, GOLD, ELECTRUM, 28, 5)
    lathe(p, [(0.0, 0.0), (.05, 0.0)], BRONZE, RED, 28)
    for f in p.f[-28:]:
        f.reverse()
    centre(p)
    return p


def tally():
    """SM_ZN_Tally: the Tally House: a windowless house of pale stone 10 x 10 m, battered courses to a cornice 6 m up and
    a low stepped roof to 7 m; in its +x face a doorway 1.5 m wide and 3.1 m tall, and behind it a niche 3 m deep (x 2
    to 5 in the mesh's frame: the door stands in the plane x 5). Eleven dark beads set in the lintel. Base pivot."""
    rng = _rng(14014)
    p = Part('SM_ZN_Tally', (STONE, ROCK, ELECTRUM))
    courses = 8
    for k in range(courses):
        z0, z1 = 6.0 * k / courses, 6.0 * (k + 1) / courses
        b = .28 * (1 - k / (courses - 1))              # the batter: the base stands 0.28 m proud
        c = lambda: vary(rng, DRESSED if k % 2 else DRESSED_LIGHT, .05)   # noqa: E731
        low = z1 <= 3.1 + 1e-6
        gbox(p, (-5.0 - b, -5.0 - b, z0), (2.0, 5.0 + b, z1), STONE, c(), 1.25, .03)                      # the back block
        if low:
            gbox(p, (2.0, -5.0 - b, z0), (5.0 + b, -.75, z1), STONE, c(), 1.25, .03)
            gbox(p, (2.0, .75, z0), (5.0 + b, 5.0 + b, z1), STONE, c(), 1.25, .03)
        elif z0 < 3.1:                                                                                     # the course the lintel is cut into
            gbox(p, (2.0, -5.0 - b, z0), (5.0 + b, -.75, z1), STONE, c(), 1.25, .03)
            gbox(p, (2.0, .75, z0), (5.0 + b, 5.0 + b, z1), STONE, c(), 1.25, .03)
            gbox(p, (2.0, -.75, 3.1), (5.0 + b, .75, z1), STONE, DRESSED_LIGHT, 1.0, .03)
        else:
            gbox(p, (2.0, -5.0 - b, z0), (5.0 + b, 5.0 + b, z1), STONE, c(), 1.25, .03)
    gbox(p, (2.0, -.75, -.0), (5.0, .75, .02), ROCK, MOUNTAIN_PALE, 1.0, .0)                               # the niche's floor
    gbox(p, (-5.25, -5.25, 6.0), (5.25, 5.25, 6.3), STONE, DRESSED_LIGHT, 1.5, .04)
    gbox(p, (-4.6, -4.6, 6.3), (4.6, 4.6, 6.65), STONE, DRESSED, 1.5, .04)
    gbox(p, (-3.6, -3.6, 6.65), (3.6, 3.6, 7.0), STONE, DRESSED_DARK, 1.5, .04)
    for k in range(11):
        blob(p, (5.02, -.6 + k * .12, 3.42), (.03, .045, .045), MOUNTAIN_DARK, ROCK, 1, .0, k)
    strut(p, (5.02, -.72, 3.42), (5.02, .72, 3.42), .012, GOLD, ELECTRUM, 4)
    return sdone(p, 14014, dust=1.6, amount=.16)


def tally_door():
    """SM_ZN_TallyDoor: the Tally House's door (1.5 m by 3.1): one slab of pale stone, a line of eleven dark beads down
    its middle, an electrum edge (tag EschatiaTally). Base pivot; faces +x."""
    rng = _rng(14015)
    p = Part('SM_ZN_TallyDoor', (STONE, ROCK, ELECTRUM))
    gbox(p, (-.11, -.75, 0.0), (.11, .75, 3.1), STONE, DRESSED, .8, .03)
    gbox(p, (.11, -.6, .2), (.14, .6, 2.9), STONE, DRESSED_LIGHT, .8, .01)
    for k in range(11):
        blob(p, (.15, 0, .55 + k * .2), (.03, .05, .05), MOUNTAIN_DARK, ROCK, 1, .0, k)
    for y in (-.66, .66):
        strut(p, (.125, y, .12), (.125, y, 2.98), .012, GOLD, ELECTRUM, 4)
    grime(p, 0, .1, 1.2, 14015)
    return p


def count():
    """SM_ZN_Count: the Count: a silver rod 0.7 m long strung with eleven dark beads, one for each vessel, an electrum cap
    at each end (a Health Augmentation). Centre pivot."""
    p = Part('SM_ZN_Count', (ALLOY, ROCK, ELECTRUM))
    strut(p, (0, -.35, 0), (0, .35, 0), .012, SILVER, ALLOY, 8)
    for k in range(11):
        blob(p, (0, -.275 + k * .055, 0), (.036, .022, .036), tone(MOUNTAIN_DARK, 1.0 + .05 * (k % 3)), ROCK, 2, .0, k)
    for s in (-1, 1):
        gem(p, (0, s * .345, 0), .026, .03, ELECTRUM, GOLD, Y, 6)
    centre(p)
    return p


def sigil():
    """SM_ZN_Sigil: the Warder's Sigil: a ring of nine bone-white plates the size of two hands round a dark lens with the
    Vigil's violet deep in it (a Health Augmentation). Centre pivot."""
    rng = _rng(14016)
    p = Part('SM_ZN_Sigil', (ENAMEL, CRYSTAL, GLOW, ELECTRUM))
    voussoirs(p, rng, (0, 0, 0), .15, .25, .022, 9, ENAMEL, 'yz', gap=.06, light=BONE, dark=tone(BONE, .9))
    gem(p, (0, 0, 0), .13, .05, CRYSTAL, LENS_DARK, X, 10)
    gem(p, (0, 0, 0), .05, .058, GLOW, GLOW_WATCH, X, 6)
    torus(p, (0, 0, 0), .14, .008, GOLD, ELECTRUM, 24, 4, 'x')
    centre(p)
    return p


MESHES = [bridge, closestone, hanging, step_stone, islet, stack, bound, keystone, dial, gate, veil, court_floor, bower, bowl, tally, tally_door, count, sigil]
CONTRACT = {
    'SM_ZN_Bridge': {'pivot': 'any', 'size': (16.0, 2.4, 0), 'tol': .03, 'top': .9},
    'SM_ZN_Closestone': {'size': (0, 0, 7.0), 'tol': .05},
    'SM_ZN_Hanging': {'pivot': 'any', 'size': (12.0, 12.0, 7.0), 'tol': .05, 'top': 0.0},
    'SM_ZN_StepStone': {'pivot': 'any', 'size': (6.0, 6.0, 4.0), 'tol': .06, 'top': 0.0},
    'SM_ZN_Islet': {'size': (0, 0, plan.TARN_DEPTH + .9), 'tol': .03},
    'SM_ZN_Stack': {'size': (0, 0, 16.0), 'tol': .01, 'top': 16.0},
    'SM_ZN_Bound': {'size': (0, 0, 7.0), 'tol': .03},
    'SM_ZN_Keystone': {'size': (7.0, 7.0, 11.0), 'tol': .03},
    'SM_ZN_Dial': {'size': (0, 0, 1.5), 'tol': .05},
    'SM_ZN_Gate': {'size': (0, 10.2, 0), 'tol': .05},
    'SM_ZN_Veil': {'size': (0, 6.0, 6.4), 'tol': .03},
    'SM_ZN_CourtFloor': {'size': (2 * plan.COURT_R, 2 * plan.COURT_R, 0), 'tol': .01, 'top': .152 + .03},
    'SM_ZN_Bower': {'size': (6.0, 6.0, 0), 'tol': .05},
    'SM_ZN_Bowl': {'pivot': 'centre'},
    'SM_ZN_Tally': {'size': (10.56, 10.56, 7.0), 'tol': .03},
    'SM_ZN_TallyDoor': {'size': (0, 1.5, 3.1), 'tol': .03, 'offset': True},
    'SM_ZN_Count': {'pivot': 'centre'},
    'SM_ZN_Sigil': {'pivot': 'centre'},
}
