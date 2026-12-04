"""The Threshold's station and props (level 10; Tools/threshold/README.md is the contract).

The observatory station was built by human observers in the 2180s and has stood empty since the war's first year:
white painted panels on steel frames, gold insulation foil, dark solar glass, cast concrete footings, everything
dusted with the moon's grey regolith toward the ground. Borrowed from elsewhere: the Conclave's lattices, crates and
pipe racks; Halcyon's past stair and shelf; Kathodos's grand stair; Hesper's Unison meshes (the Vigil's
ward-light); the opening's ships.

Pure numpy through kit and Arche's masonry helpers (Tools/arche_meshes/structures.py, loaded by its path). Metres,
Unreal axes (x forward, y right, z up).
"""
import importlib.util as _util

from kit import *  # noqa: F401,F403

_spec = _util.spec_from_file_location('physis_arche_structures', ROOT / 'Tools/arche_meshes/structures.py')
_ast = _util.module_from_spec(_spec)
_spec.loader.exec_module(_ast)
for _name in ('arr', 'gquad', 'gbox', 'bar', 'loft', 'ngon', 'gem', 'unit'):
    globals()[_name] = getattr(_ast, _name)
X, Y, Z = np.eye(3)
EAR_RADIUS, EAR_FOCUS, EAR_VERTEX = 20.0, 16.0, 3.0      # the Great Ear: aperture radius, focal length, vertex in front of the axle


def _rng(seed):
    return np.random.default_rng(seed)


def sdone(p, seed=0, pivot='base', centre_xy=True, dust=1.2, amount=.16):
    """Ends a builder: the moon's dust toward the ground and a little grime (no lichen in vacuum), then stands it on
    z 0 with its footprint centred (pivot 'base'), centres it ('centre'), or leaves it where it is ('any')."""
    grime(p, 0, amount, 1.6, seed)
    if pivot == 'base':
        v = np.asarray(p.v, np.float64)
        p.v = (v - np.array([0.0, 0.0, v[:, 2].min()])).tolist()
        ao(p, 0, dust, .62)
        finish(p, True, centre_xy, False)
    elif pivot == 'centre':
        centre(p)
    else:
        ao(p, 0, dust, .7)
    return p


def strut(p, a, b, r, colour=STEEL, slot=ALLOY, sides=6):
    tube(p, [a, b], r, colour, slot, sides, True, False)


def lattice_column(p, base, top, width, panels, r=.05, colour=STEEL, taper=1.0):
    """A square lattice column from base to top (z only), `width` m across at the base (times `taper` at the top):
    four chords, horizontals and alternating diagonals in each of `panels` bays."""
    bx, by, bz = base
    tz = top
    corners = lambda z, w: [(bx + sx * w / 2, by + sy * w / 2, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    levels = [bz + (tz - bz) * k / panels for k in range(panels + 1)]
    widths = [width * (1 + (taper - 1) * k / panels) for k in range(panels + 1)]
    rings = [corners(z, w) for z, w in zip(levels, widths)]
    for j in range(4):
        tube(p, [ring[j] for ring in rings], r * 1.4, colour, ALLOY, 6, True, False)
    for k, ring in enumerate(rings):
        for j in range(4):
            strut(p, ring[j], ring[(j + 1) % 4], r, colour)
            if k < panels:
                a, b = (ring[j], rings[k + 1][(j + 1) % 4]) if (k + j) % 2 else (ring[(j + 1) % 4], rings[k + 1][j])
                strut(p, a, b, r * .8, colour)


def panel_skin(p, rng, c, h, colour=PANEL, slot=ENAMEL, cells=(1.2, 1.2), seam=.012, axis=2):
    """A box of painted panels: each panel a bevelled plate a hair proud of its neighbours, so the seams read."""
    cx, cy, cz = c
    hx, hy, hz = h
    bevel_box(p, c, (hx - seam, hy - seam, hz - seam), PANEL_DARK, slot, .01)
    for sign in (-1, 1):
        for ax in (0, 1):
            if (ax == 0 and hy < .05) or (ax == 1 and hx < .05):
                continue
            along = 1 - ax
            half_a, half_z = (hy, hz) if ax == 0 else (hx, hz)
            na, nz_ = max(1, int(round(2 * half_a / cells[0]))), max(1, int(round(2 * half_z / cells[1])))
            for i in range(na):
                for j in range(nz_):
                    a0 = -half_a + (i + .5) * 2 * half_a / na
                    z0 = -half_z + (j + .5) * 2 * half_z / nz_
                    off = [0.0, 0.0, 0.0]
                    off[ax] = sign * (h[ax] - .004)
                    off[along] = a0
                    off[2] = z0
                    half = [0.0, 0.0, 0.0]
                    half[ax] = .01
                    half[along] = half_a / na - seam
                    half[2] = half_z / nz_ - seam
                    bevel_box(p, (cx + off[0], cy + off[1], cz + off[2]), tuple(half), vary(rng, colour, .035), slot, .006)


def hatch(p, c, yaw, w=1.1, h=2.0, lit=0.05):
    """A door hatch on a wall facing yaw: a dark recessed leaf in a steel frame, a small lamp over it."""
    a = math.radians(yaw)
    ux, uy = math.cos(a), math.sin(a)
    x, y, z = c
    for k, (dz, hh) in enumerate(((h / 2, h / 2),)):
        box(p, (x + ux * .02, y + uy * .02, z + dz), (abs(uy) * w / 2 + abs(ux) * .03, abs(ux) * w / 2 + abs(uy) * .03, hh), PANEL_DARK, ENAMEL)
    for s in (-1, 1):
        bar(p, (x + ux * .06 - uy * s * (w / 2 + .06), y + uy * .06 + ux * s * (w / 2 + .06), z), (x + ux * .06 - uy * s * (w / 2 + .06),
            y + uy * .06 + ux * s * (w / 2 + .06), z + h + .08), .1, .08, ALLOY, STEEL)
    bar(p, (x + ux * .06 - uy * (w / 2 + .1), y + uy * .06 + ux * (w / 2 + .1), z + h + .08), (x + ux * .06 + uy * (w / 2 + .1),
        y + uy * .06 - ux * (w / 2 + .1), z + h + .08), .1, .08, ALLOY, STEEL)
    blob(p, (x + ux * .14, y + uy * .14, z + h + .32), (.09, .09, .06), tuple(np.array(GLOW_STATION[:3]) * lit), GLOW, 1, .02, 4)


# ---------------------------------------------------------------- habitat modules

def _hab_cylinder(p, rng, c, length, r, sides=20):
    """A habitat cylinder along x centred on c: ribbed shell of panels, domed end caps, foil blankets on its back."""
    x0, y0, z0 = c
    rings = int(round(length / 1.2))
    for k in range(rings):
        xa, xb = x0 - length / 2 + k * length / rings, x0 - length / 2 + (k + 1) * length / rings
        pts = []
        for xx in (xa + .02, xb - .02):
            pts.append(xx)
        col_ = vary(rng, PANEL, .04)
        s = len(p.v)
        lathe(p, [(r, 0.0), (r, xb - xa - .04)], col_, ENAMEL, sides, (0, 0, 0))
        v = np.asarray(p.v[s:], np.float64)
        # lathe turns about z: lay it along x
        v = np.stack([v[:, 2] + xa + .02, v[:, 1], -v[:, 0]], 1)
        p.v[s:] = (v + np.array([0.0, y0, z0])).tolist()
        s = len(p.v)
        torus(p, (0, 0, 0), r + .03, .035, PANEL_GREY, ENAMEL, sides, 6)
        v = np.asarray(p.v[s:], np.float64)
        v = np.stack([v[:, 2] + xb, v[:, 1], -v[:, 0]], 1)
        p.v[s:] = (v + np.array([0.0, y0, z0])).tolist()
    for sign in (-1, 1):
        s = len(p.v)
        prof = [(r * math.cos(t), r * .45 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 7)]
        lathe(p, prof, vary(rng, PANEL, .03), ENAMEL, sides, (0, 0, 0))
        v = np.asarray(p.v[s:], np.float64)
        v = np.stack([sign * v[:, 2] + x0 + sign * length / 2, v[:, 1], -v[:, 0]], 1)
        if sign < 0:
            v[:, 1] *= -1     # keep the winding outward after the mirror
        p.v[s:] = (v + np.array([0.0, y0, z0])).tolist()
    # Foil blankets laid over the top and back.
    for k in range(int(length // 2.2)):
        xm = x0 - length / 2 + 1.1 + k * 2.2
        a0, a1 = rng.uniform(.3, .9), rng.uniform(1.6, 2.4)
        pts = [(xm + dx, y0 + math.sin(a) * (r + .05), z0 + math.cos(a) * (r + .05)) for a in np.linspace(a0, a1, 6) for dx in (-.95, .95)]
        faces = [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(5)]
        p.add(np.array(pts), faces + [f[::-1] for f in faces], vary(rng, FOIL, .08), ELECTRUM, False)    # flat: both sides share the vertices


def module0():
    """SM_TN_Module0: a habitat module 9.2 m long (x) on four legs: a ribbed cylinder of white panels 4.4 m across with
    domed ends, gold foil over its back, three small windows a side, a hatch and its porch on the +x end. Base pivot."""
    rng = _rng(10101)
    p = Part('SM_TN_Module0', (ENAMEL, ALLOY, ELECTRUM, CRYSTAL, GLOW, STONE))
    r, length, lift = 2.2, 7.6, 1.0
    _hab_cylinder(p, rng, (0, 0, lift + r), length, r)
    for sx in (-1, 1):
        for sy in (-1, 1):
            strut(p, (sx * 2.6, sy * 1.6, 0.0), (sx * 2.4, sy * 1.2, lift + .9), .09)
            cylinder(p, (sx * 2.6, sy * 1.6, 0.0), .32, .12, CONCRETE, STONE, 10)
    for sy in (-1, 1):
        for k in (-2.2, 0.0, 2.2):
            quad(p, (k - .32, sy * (r + .02), lift + r + .25), (k + .32, sy * (r + .02), lift + r + .25), (k + .32, sy * (r + .02), lift + r + .75),
                 (k - .32, sy * (r + .02), lift + r + .75), GLASS, CRYSTAL, two_sided=True)
    # The hatch on the +x end cap, and a short porch of grating with a step down.
    end = length / 2 + r * .45
    hatch(p, (end - .05, 0.0, lift + .35), 0.0, 1.0, 1.9)
    bevel_box(p, (end + .7, 0.0, lift + .2), (.7, .9, .05), STEEL_DARK, ALLOY, .01)
    bevel_box(p, (end + 1.5, 0.0, .55), (.12, .9, .55), CONCRETE, STONE, .02)
    for sy in (-1, 1):
        strut(p, (end + .1, sy * .9, lift + .2), (end + 1.35, sy * .9, lift + .2), .03)
        strut(p, (end + 1.35, sy * .9, 0.0), (end + 1.35, sy * .9, lift + 1.1), .03)
    return sdone(p, 10101)


def module1():
    """SM_TN_Module1: a squat drum module 6.4 m across: a vertical cylinder of panels on a concrete plinth, a shallow
    dome with a small mast, a hatch on +x, foil round its back. Base pivot."""
    rng = _rng(10102)
    p = Part('SM_TN_Module1', (ENAMEL, ALLOY, ELECTRUM, CRYSTAL, GLOW, STONE))
    r, h = 2.9, 3.0
    cylinder(p, (0, 0, 0), r + .3, .4, CONCRETE, STONE, 24)
    for k in range(3):
        cylinder(p, (0, 0, .4 + k * h / 3), r, h / 3 - .03, vary(rng, PANEL, .04), ENAMEL, 24)
        torus(p, (0, 0, .4 + (k + 1) * h / 3 - .015), r + .02, .03, PANEL_GREY, ENAMEL, 24, 6)
    lathe(p, [(r, .4 + h), (r * .8, .4 + h + .6), (r * .4, .4 + h + 1.0), (.01, .4 + h + 1.1)], vary(rng, PANEL, .03), ENAMEL, 24)
    strut(p, (0, 0, .4 + h + 1.05), (0, 0, .4 + h + 3.0), .04)
    blob(p, (0, 0, .4 + h + 3.05), .07, tuple(np.array(GLOW_RED[:3]) * .2), GLOW, 1, .0, 3)
    for k in range(5):
        a = math.radians(140 + k * 20)
        pts = [(math.cos(a + da) * (r + .04), math.sin(a + da) * (r + .04), z) for da in (-.17, .17) for z in (.7, 2.9)]
        quad(p, pts[0], pts[2], pts[3], pts[1], vary(rng, FOIL, .08), ELECTRUM, two_sided=True)
    for a in (60.0, -60.0):
        b = math.radians(a)
        quad(p, (math.cos(b - .08) * (r + .02), math.sin(b - .08) * (r + .02), 1.8), (math.cos(b + .08) * (r + .02), math.sin(b + .08) * (r + .02), 1.8),
             (math.cos(b + .08) * (r + .02), math.sin(b + .08) * (r + .02), 2.5), (math.cos(b - .08) * (r + .02), math.sin(b - .08) * (r + .02), 2.5),
             GLASS, CRYSTAL, two_sided=True)
    hatch(p, (r + .02, 0.0, .4), 0.0, 1.0, 1.9)
    return sdone(p, 10102)


def lodge():
    """SM_TN_Lodge: the Observers' Lodge, where the Wise have set up: two habitat modules side by side (along x) joined
    by a node with a cupola, warm light in every window (the Wise brought power), a hatch and a porch on the node's +x
    face. About 22 m by 14 m. Base pivot."""
    rng = _rng(10103)
    p = Part('SM_TN_Lodge', (ENAMEL, ALLOY, ELECTRUM, CRYSTAL, GLOW, STONE))
    r, lift = 2.4, 1.0
    for sy in (-1, 1):
        _hab_cylinder(p, rng, (-3.0, sy * 4.6, lift + r), 13.0, r, 22)
        for k in np.linspace(-8.0, 2.0, 5):
            quad(p, (k - .3, sy * (4.6 + r), lift + r + .2), (k + .3, sy * (4.6 + r), lift + r + .2),
                 (k + .3, sy * (4.6 + r), lift + r + .7), (k - .3, sy * (4.6 + r), lift + r + .7), GLOW_STATION, GLOW, two_sided=True)
        for sx in (-1, 1):
            strut(p, (-3.0 + sx * 5.0, sy * 4.6, 0.0), (-3.0 + sx * 5.0, sy * 4.6, lift + .5), .12)
            cylinder(p, (-3.0 + sx * 5.0, sy * 4.6, 0.0), .4, .14, CONCRETE, STONE, 10)
    # The node: a drum between them, its cupola glazed and lit.
    cylinder(p, (4.5, 0, 0), 3.4, .5, CONCRETE, STONE, 24)
    cylinder(p, (4.5, 0, .5), 3.1, 4.2, vary(rng, PANEL, .03), ENAMEL, 24)
    for k in range(4):
        torus(p, (4.5, 0, .5 + k * 1.05), 3.12, .03, PANEL_GREY, ENAMEL, 24, 6)
    lathe(p, [(3.1, 4.7), (2.2, 5.6), (.01, 5.9)], vary(rng, PANEL, .03), ENAMEL, 24, (4.5, 0, 0))
    lathe(p, [(1.2, 5.75), (1.2, 6.5), (.01, 6.8)], GLASS, CRYSTAL, 16, (4.5, 0, 0))
    blob(p, (4.5, 0, 6.1), (.9, .9, .35), GLOW_STATION, GLOW, 1, .0, 5)
    for sy in (-1, 1):
        tube(p, [(1.8, sy * 1.0, lift + r), (1.8, sy * 3.0, lift + r)], 1.0, PANEL_GREY, ENAMEL, 14)
    for a in (35.0, -35.0, 70.0, -70.0):
        b = math.radians(a)
        cx, cy = 4.5 + math.cos(b) * 3.12, math.sin(b) * 3.12
        quad(p, (cx - math.sin(b) * .35, cy + math.cos(b) * .35, 1.9), (cx + math.sin(b) * .35, cy - math.cos(b) * .35, 1.9),
             (cx + math.sin(b) * .35, cy - math.cos(b) * .35, 2.8), (cx - math.sin(b) * .35, cy + math.cos(b) * .35, 2.8), GLOW_STATION, GLOW,
             two_sided=True)
    hatch(p, (7.62, 0.0, .5), 0.0, 1.2, 2.1, lit=1.0)
    bevel_box(p, (8.6, 0, .25), (1.0, 1.6, .25), CONCRETE, STONE, .03)
    # Antennas and a dish on the roofs.
    strut(p, (-8.0, 4.6, lift + 2 * r), (-8.0, 4.6, lift + 2 * r + 3.5), .04)
    strut(p, (-6.0, -4.6, lift + 2 * r), (-6.0, -4.6, lift + 2 * r + 2.2), .05)
    s = len(p.v)
    lathe(p, [(.02, 0.0), (.5, .08), (.9, .3)], PANEL, ENAMEL, 16)
    v = np.asarray(p.v[s:], np.float64)
    v = v @ np.array([[math.cos(.7), 0, math.sin(.7)], [0, 1, 0], [-math.sin(.7), 0, math.cos(.7)]]).T
    p.v[s:] = (v + np.array([-6.0, -4.6, lift + 2 * r + 2.3])).tolist()
    return sdone(p, 10103)


# ---------------------------------------------------------------- the station's field

def dish():
    """SM_TN_Dish: a small antenna dish 5 m across on a post and fork, tipped 35 degrees up toward +x, its feed on a
    tripod, a cable down the post. Base pivot."""
    rng = _rng(10104)
    p = Part('SM_TN_Dish', (ENAMEL, ALLOY, WOOD, STONE))
    cylinder(p, (0, 0, 0), .9, .35, CONCRETE, STONE, 16)
    cylinder(p, (0, 0, .35), .22, 2.6, STEEL, ALLOY, 12)
    bevel_box(p, (0, 0, 3.0), (.3, .5, .2), STEEL_DARK, ALLOY, .02)
    tilt = math.radians(35.0)
    R = np.array([[math.cos(tilt), 0, -math.sin(tilt)], [0, 1, 0], [math.sin(tilt), 0, math.cos(tilt)]])
    centre_ = np.array([.35, 0.0, 3.3])
    s = len(p.v)
    prof = [(r, r * r / (4 * 2.0)) for r in np.linspace(.02, 2.5, 9)]
    lathe(p, prof, PANEL_GREY, ENAMEL, 28)                              # its back; the concave face up (+z), then turned to face +x
    lathe(p, [(r, z - .06) for r, z in prof][::-1], vary(rng, PANEL, .03), ENAMEL, 28)
    v = np.asarray(p.v[s:], np.float64)
    v = v @ np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]]).T             # +z -> +x
    v = (v @ R.T) + centre_
    p.v[s:] = v.tolist()
    feed = centre_ + R @ np.array([2.0, 0, 0])
    for a in (0.0, 2.1, 4.2):
        rim_pt = centre_ + R @ np.array([.75, math.cos(a) * 2.3, math.sin(a) * 2.3])
        strut(p, tuple(rim_pt), tuple(feed), .025)
    blob(p, tuple(feed), (.16, .16, .16), STEEL_DARK, ALLOY, 1, .02, 2)
    tube(p, [(.2, .1, 3.0), (.25, .2, 1.5), (.5, .4, .3), (1.0, .6, .02)], .03, COMPOSITE, WOOD, 6)
    return sdone(p, 10104)


def solar():
    """SM_TN_Solar: a solar array 10 m by 4 m on two posts, tipped 30 degrees toward +x: dark cells in a steel grid.
    Base pivot."""
    rng = _rng(10105)
    p = Part('SM_TN_Solar', (TILE, ALLOY, STONE))
    tilt = math.radians(30.0)
    for sy in (-3.5, 3.5):
        cylinder(p, (0, sy, 0), .35, .25, CONCRETE, STONE, 10)
        strut(p, (0, sy, .25), (0, sy, 2.0), .08)
    ux, uz = math.cos(tilt), math.sin(tilt)
    for i in range(4):
        for j in range(10):
            a, b = -2.0 + i * 1.0 + .03, -2.0 + (i + 1) * 1.0 - .03
            y0, y1 = -5.0 + j * 1.0 + .03, -5.0 + (j + 1) * 1.0 - .03
            c = vary(rng, SOLAR, .15)
            quad(p, (a * ux, y0, 2.1 + a * uz), (b * ux, y0, 2.1 + b * uz), (b * ux, y1, 2.1 + b * uz), (a * ux, y1, 2.1 + a * uz),
                 c, TILE)
            quad(p, (a * ux, y0, 2.08 + a * uz), (a * ux, y1, 2.08 + a * uz), (b * ux, y1, 2.08 + b * uz), (b * ux, y0, 2.08 + b * uz), STEEL_DARK, ALLOY)
    for i in range(5):
        a = -2.0 + i * 1.0
        bar(p, (a * ux, -5.0, 2.11 + a * uz), (a * ux, 5.0, 2.11 + a * uz), .04, .03, ALLOY, STEEL)
    for j in range(11):
        y = -5.0 + j
        bar(p, (-2.0 * ux, y, 2.11 - 2.0 * uz), (2.0 * ux, y, 2.11 + 2.0 * uz), .04, .03, ALLOY, STEEL)
    return sdone(p, 10105)


def truss():
    """SM_TN_Truss: a lattice tower 12 m tall, 1.6 m square, a lamp and a whip antenna at its head. Base pivot."""
    p = Part('SM_TN_Truss', (ALLOY, GLOW, STONE))
    cylinder(p, (0, 0, 0), 1.3, .3, CONCRETE, STONE, 12)
    lattice_column(p, (0, 0, .3), 12.0, 1.6, 8, .045)
    strut(p, (0, 0, 12.0), (0, 0, 14.5), .025)
    blob(p, (0, 0, 12.15), (.12, .12, .1), tuple(np.array(GLOW_RED[:3]) * .25), GLOW, 1, .0, 3)
    return sdone(p, 10106)


def truss_fallen():
    """SM_TN_TrussFallen: a truss tower shot through and fallen: its stump standing 2.5 m, the rest lying broken on the
    ground in two lengths. Base pivot."""
    p = Part('SM_TN_TrussFallen', (ALLOY, STONE))
    cylinder(p, (0, 0, 0), 1.3, .3, CONCRETE, STONE, 12)
    lattice_column(p, (0, 0, .3), 2.6, 1.6, 2, .045)
    s = len(p.v)
    lattice_column(p, (0, 0, 0), 6.0, 1.5, 4, .045)
    v = np.asarray(p.v[s:], np.float64)
    a = math.radians(84.0)
    v = v @ np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]).T
    p.v[s:] = (v + np.array([2.2, .3, .75])).tolist()
    s = len(p.v)
    lattice_column(p, (0, 0, 0), 4.5, 1.5, 3, .045)
    v = np.asarray(p.v[s:], np.float64)
    a = math.radians(92.0)
    v = v @ np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]).T
    v = yawed(v, 24.0)
    p.v[s:] = (v + np.array([8.6, 1.4, .76])).tolist()
    return sdone(p, 10107, centre_xy=False)


def lamp():
    """SM_TN_Lamp: a station lamp 4.6 m tall: a steel post on a footing, a hooded head reaching over the road (+x),
    its glass dark until the Reckoning lights it. Base pivot."""
    p = Part('SM_TN_Lamp', (ALLOY, ENAMEL, GLOW, STONE))
    cylinder(p, (0, 0, 0), .3, .2, CONCRETE, STONE, 10)
    cylinder(p, (0, 0, .2), .08, 4.2, STEEL, ALLOY, 10, .06)
    tube(p, [(0, 0, 4.3), (.3, 0, 4.55), (.9, 0, 4.6)], .05, STEEL, ALLOY, 8)
    bevel_box(p, (1.05, 0, 4.58), (.3, .16, .07), PANEL, ENAMEL, .015)
    quad(p, (.8, -.12, 4.5), (1.3, -.12, 4.5), (1.3, .12, 4.5), (.8, .12, 4.5), tuple(np.array(GLOW_STATION[:3]) * .06), GLOW)
    return sdone(p, 10108, centre_xy=False)


# ---------------------------------------------------------------- the docks

def pad():
    """SM_TN_Pad: a landing pad 32 m across: a low concrete disc with a chamfered edge, its plates in rings, a painted
    circle and cross, lights let into its rim (dark), blast marks. Pivot: its top's middle (z 0)."""
    rng = _rng(10109)
    p = Part('SM_TN_Pad', (STONE, ENAMEL, GLOW))
    R, h = 16.0, .6
    lathe(p, [(R + .6, -h), (R, -.05), (R - .05, 0.0)], CONCRETE_DARK, STONE, 64)
    rings = (0.0, 3.0, 6.5, 10.0, 13.5, R - .05)
    for k in range(len(rings) - 1):
        n = max(6, int(rings[k + 1] * 1.6))
        for j in range(n):
            a0, a1 = j * math.tau / n + .004, (j + 1) * math.tau / n - .004
            r0, r1 = rings[k] + .02, rings[k + 1] - .02
            c = vary(rng, CONCRETE, .05) * np.array([1, 1, 1, 1]) * (.7 if rng.uniform() < .15 else 1.0)
            pts = [(math.cos(a) * r, math.sin(a) * r, 0.0) for r, a in ((r0, a0), (r1, a0), (r1, a1), (r0, a1))]
            if r0 < .1:
                pts = [(0.0, 0.0, 0.0), (math.cos(a0) * r1, math.sin(a0) * r1, 0.0), (math.cos(a1) * r1, math.sin(a1) * r1, 0.0)]
                p.add(np.array(pts), [[0, 1, 2]], tuple(c[:3]), STONE, False)
                continue
            p.add(np.array(pts), [[0, 1, 2, 3]], tuple(c[:3]), STONE, False)
    for r in (9.0, 9.4):
        torus(p, (0, 0, .01), r, .04, PANEL, ENAMEL, 64, 4)
    for a in (0.0, 90.0):
        b = math.radians(a)
        bar(p, (-math.cos(b) * 6.0, -math.sin(b) * 6.0, .012), (math.cos(b) * 6.0, math.sin(b) * 6.0, .012), .35, .01, ENAMEL, PANEL)
    for k in range(16):
        a = k * math.tau / 16
        blob(p, (math.cos(a) * (R - .5), math.sin(a) * (R - .5), .03), (.15, .15, .04), tuple(np.array(GLOW_STATION[:3]) * .05), GLOW, 1, .0, k)
    return p


def gantry():
    """SM_TN_Gantry: a dock gantry 8 m square: four lattice legs, cross-bracing, a deck of plate at 12 m with railings
    on three sides (the -x side open, where a stair arrives), a beacon's footing on the deck. Base pivot."""
    p = Part('SM_TN_Gantry', (ALLOY, ENAMEL, STONE))
    deck = 12.0
    for sx in (-1, 1):
        for sy in (-1, 1):
            cylinder(p, (sx * 3.4, sy * 3.4, 0), .7, .3, CONCRETE, STONE, 10)
            lattice_column(p, (sx * 3.4, sy * 3.4, .3), deck - .2, .9, 6, .04)
    for z in (4.0, 8.0):
        for (ax, ay), (bx, by) in (((-3.4, -3.4), (3.4, -3.4)), ((3.4, -3.4), (3.4, 3.4)), ((3.4, 3.4), (-3.4, 3.4)), ((-3.4, 3.4), (-3.4, -3.4))):
            strut(p, (ax, ay, z), (bx, by, z), .07)
            strut(p, (ax, ay, z - 3.8), (bx, by, z), .05)
    bevel_box(p, (0, 0, deck - .1), (4.0, 4.0, .12), STEEL_DARK, ALLOY, .02)
    for i in range(8):
        bar(p, (-4.0 + i + .5, -4.0, deck + .02), (-4.0 + i + .5, 4.0, deck + .02), .04, .02, ALLOY, STEEL)
    for (ax, ay), (bx, by) in (((-4.0, -4.0), (4.0, -4.0)), ((4.0, -4.0), (4.0, 4.0)), ((4.0, 4.0), (-4.0, 4.0))):
        strut(p, (ax, ay, deck + 1.05), (bx, by, deck + 1.05), .035)
        strut(p, (ax, ay, deck + .55), (bx, by, deck + .55), .025)
        n = int(math.hypot(bx - ax, by - ay) / 1.0)
        for k in range(n + 1):
            t = k / n
            strut(p, (ax + (bx - ax) * t, ay + (by - ay) * t, deck), (ax + (bx - ax) * t, ay + (by - ay) * t, deck + 1.05), .025)
    for sy in (-1, 1):
        strut(p, (-4.0, sy * 4.0, deck), (-4.0, sy * 4.0, deck + 1.05), .035)
        strut(p, (-4.0, sy * 4.0, deck + 1.05), (-4.0, sy * 2.2, deck + 1.05), .035)
    bevel_box(p, (1.5, 0, deck + .25), (.5, .5, .25), PANEL_GREY, ENAMEL, .03)
    return sdone(p, 10110)


def beacon():
    """SM_TN_Beacon: a dock beacon 1.9 m tall: a post with a ribbed lens dome; its glass is dark until it is lit (the
    scenario's light). Base pivot."""
    p = Part('SM_TN_Beacon', (ALLOY, ENAMEL, CRYSTAL))
    cylinder(p, (0, 0, 0), .35, .15, STEEL_DARK, ALLOY, 12)
    cylinder(p, (0, 0, .15), .12, 1.2, PANEL, ENAMEL, 12)
    cylinder(p, (0, 0, 1.35), .32, .12, STEEL, ALLOY, 16)
    lathe(p, [(.3, 1.47), (.3, 1.65), (.2, 1.82), (.01, 1.9)], GLASS, CRYSTAL, 16)
    for k in range(6):
        a = k * math.tau / 6
        strut(p, (math.cos(a) * .31, math.sin(a) * .31, 1.47), (math.cos(a) * .2, math.sin(a) * .2, 1.83), .015)
    return sdone(p, 10111)


# ---------------------------------------------------------------- the Cut

def pylon():
    """SM_TN_Pylon: the cable car's pylon, 15 m: a tapering lattice tower on a footing, a crossarm at 14 m with two
    sheave wheels, the broken haul cable hanging from one of them. Base pivot."""
    p = Part('SM_TN_Pylon', (ALLOY, ENAMEL, WOOD, STONE))
    cylinder(p, (0, 0, 0), 2.0, .5, CONCRETE, STONE, 12)
    lattice_column(p, (0, 0, .5), 13.6, 3.0, 7, .06, taper=.45)
    bevel_box(p, (0, 0, 13.8), (.5, 2.2, .25), PANEL_GREY, ENAMEL, .03)
    for sy in (-1.6, 1.6):
        s = len(p.v)
        torus(p, (0, 0, 0), .55, .08, STEEL, ALLOY, 24, 6, 'y')
        v = np.asarray(p.v[s:], np.float64)
        p.v[s:] = (v + np.array([0.0, sy, 14.35])).tolist()
        strut(p, (-.2, sy, 14.35), (.2, sy, 14.35), .05)
    tube(p, [(.55, 1.6, 14.35), (.8, 1.6, 12.0), (.7, 1.7, 9.0), (1.1, 1.5, 6.0), (1.6, 1.3, 4.5)], .03, COMPOSITE, WOOD, 6)
    return sdone(p, 10112)


def bridge():
    """SM_TN_Bridge: the observers' gantry bridge, 34 m long (x), 3 m wide: two lattice girders as its sides, a grated
    deck, a rail along each girder's top. Pivot at the deck's top centre."""
    p = Part('SM_TN_Bridge', (ALLOY, ENAMEL))
    L, W = 34.0, 1.5
    bevel_box(p, (0, 0, -.06), (L / 2, W, .06), STEEL_DARK, ALLOY, .01)
    for k in range(int(L / .5)):
        x = -L / 2 + .25 + k * .5
        bar(p, (x, -W, .005), (x, W, .005), .03, .01, ALLOY, STEEL)
    for sy in (-1, 1):
        y = sy * (W + .05)
        for z in (-.6, 1.1):
            strut(p, (-L / 2, y, z), (L / 2, y, z), .07)
        n = 17
        for k in range(n + 1):
            x = -L / 2 + k * L / n
            strut(p, (x, y, -.6), (x, y, 1.1), .05)
            if k < n:
                strut(p, (x, y, -.6) if k % 2 else (x, y, 1.1), (x + L / n, y, 1.1) if k % 2 else (x + L / n, y, -.6), .04)
        bar(p, (-L / 2, y, .5), (L / 2, y, .5), .06, .04, ENAMEL, STRIPE_AMBER)
    return p


# ---------------------------------------------------------------- the Mast

def mast():
    """SM_TN_Mast: the Threshold's signal mast, 36 m: a triangular lattice mast tapering from 3 m, its lamp on a cage at
    the head (a great lens, dark until lit), a crossarm of aerials; at its foot the lamp room, a hut 5 m square with
    its doorway on -x (the Cordon's lattice closes it). Base pivot."""
    p = Part('SM_TN_Mast', (ALLOY, ENAMEL, ELECTRUM, CRYSTAL, STONE))
    rng = _rng(10113)
    # The lamp room: walls of panel round a doorway 1.6 m wide on -x.
    hx, hy, h = 2.5, 2.5, 3.2
    bevel_box(p, (0, 0, .15), (hx + .3, hy + .3, .15), CONCRETE, STONE, .03)
    for sy in (-1, 1):
        panel_skin(p, rng, (0, sy * hy, .3 + h / 2), (hx, .1, h / 2))
    panel_skin(p, rng, (hx, 0, .3 + h / 2), (.1, hy, h / 2))
    for sy in (-1, 1):
        panel_skin(p, rng, (-hx, sy * (hy + .8) / 2, .3 + h / 2), (.1, (hy - .8) / 2, h / 2))
    panel_skin(p, rng, (-hx, 0, .3 + h - .3), (.1, .8, .3))
    bevel_box(p, (0, 0, .3 + h + .1), (hx + .2, hy + .2, .1), PANEL_GREY, ENAMEL, .02)
    for k in range(3):
        quad(p, (-1.4 + k * 1.2, hy + .11, 1.2), (-.6 + k * 1.2, hy + .11, 1.2), (-.6 + k * 1.2, hy + .11, 2.8), (-1.4 + k * 1.2, hy + .11, 2.8),
             vary(rng, FOIL, .08), ELECTRUM)
    # The mast: three chords rising from the hut's roof, tapering to 1 m at 34 m.
    z0, z1 = .3 + h + .2, 34.0
    tri = lambda z, w: [(math.cos(a) * w, math.sin(a) * w, z) for a in (math.radians(90.0), math.radians(210.0), math.radians(330.0))]
    n = 17
    rings = [tri(z0 + (z1 - z0) * k / n, 1.7 - 1.1 * k / n) for k in range(n + 1)]
    for j in range(3):
        tube(p, [r_[j] for r_ in rings], .07, STEEL, ALLOY, 6, True, False)
    for k, ring in enumerate(rings):
        for j in range(3):
            strut(p, ring[j], ring[(j + 1) % 3], .035)
            if k < n:
                strut(p, ring[j], rings[k + 1][(j + 1) % 3], .03)
    bevel_box(p, (0, 0, z1 + .1), (1.0, 1.0, .1), STEEL_DARK, ALLOY, .02)
    lathe(p, [(.9, z1 + .2), (.9, z1 + 1.2), (.6, z1 + 1.7), (.01, z1 + 1.9)], GLASS, CRYSTAL, 20)
    for k in range(8):
        a = k * math.tau / 8
        strut(p, (math.cos(a) * .92, math.sin(a) * .92, z1 + .2), (math.cos(a) * .6, math.sin(a) * .6, z1 + 1.72), .02)
    bevel_box(p, (0, 0, 26.0), (.08, 2.0, .06), STEEL, ALLOY, .01)
    for sy in (-2.0, -1.0, 1.0, 2.0):
        strut(p, (0, sy, 26.0), (0, sy, 27.6), .02)
    return sdone(p, 10113)


# ---------------------------------------------------------------- the Observatory

def ear_mount():
    """SM_TN_EarMount: the Great Ear's mount: a ring footing 16 m across, a drum pedestal of panels 7 m tall with a
    service door, the azimuth turntable, and the yoke: two great arms rising to the elevation bearings at z 22, 5 m
    either side of the middle. Base pivot."""
    rng = _rng(10114)
    p = Part('SM_TN_EarMount', (ENAMEL, ALLOY, ELECTRUM, STONE, GLOW))
    axle = 22.0
    lathe(p, [(8.0, 0.0), (8.0, .5), (7.4, .7), (6.0, .7)], CONCRETE, STONE, 48)
    for k in range(5):
        cylinder(p, (0, 0, .7 + k * 1.3), 5.6, 1.27, vary(rng, PANEL, .03), ENAMEL, 40)
        torus(p, (0, 0, .7 + (k + 1) * 1.3 - .015), 5.62, .04, PANEL_GREY, ENAMEL, 40, 6)
    hatch(p, (5.6, 0.0, .7), 0.0, 1.2, 2.2)
    cylinder(p, (0, 0, 7.2), 6.2, .6, STEEL_DARK, ALLOY, 40)
    torus(p, (0, 0, 7.5), 6.2, .12, STEEL, ALLOY, 48, 8)
    bevel_box(p, (0, 0, 8.3), (3.2, 6.0, .5), PANEL_GREY, ENAMEL, .05)
    for sy in (-1, 1):
        y = sy * 5.0
        hexa(p, [(-2.6, y - .7, 8.8), (2.6, y - .7, 8.8), (-2.6, y + .7, 8.8), (2.6, y + .7, 8.8),
                 (-1.2, y - .7, axle + .4), (1.2, y - .7, axle + .4), (-1.2, y + .7, axle + .4), (1.2, y + .7, axle + .4)], PANEL, ENAMEL)
        for k in range(4):
            quad(p, (-2.4 + k * .3, y + sy * .71, 10.0 + k * 2.8), (-1.6 + k * .3, y + sy * .71, 10.0 + k * 2.8), (-1.6 + k * .3, y + sy * .71, 12.2 + k * 2.8),
                 (-2.4 + k * .3, y + sy * .71, 12.2 + k * 2.8), vary(rng, FOIL, .08), ELECTRUM, two_sided=True)
        s = len(p.v)
        cylinder(p, (0, 0, -.9), 1.3, 1.8, STEEL, ALLOY, 24)
        v = np.asarray(p.v[s:], np.float64)
        v = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)                 # its axis along y (a turn, not a mirror)
        p.v[s:] = (v + np.array([0.0, y, axle])).tolist()
        blob(p, (1.0, y + sy * .72, axle + 1.8), (.1, .04, .1), tuple(np.array(GLOW_RED[:3]) * .3), GLOW, 1, .0, 7)
    return sdone(p, 10114)


def ear():
    """SM_TN_Ear: the Great Ear, the dish that first heard Divinity: a paraboloid reflector 40 m across (focal length
    16 m) of white panels in rings, its back braced by radial ribs to a hub, the feed cabin at the focus on four struts.
    Its boresight is +x; the elevation axle (y) is the pivot, 3 m behind the reflector's vertex. 'any' pivot."""
    rng = _rng(10115)
    p = Part('SM_TN_Ear', (ENAMEL, ALLOY, ELECTRUM, GLOW))
    R, f, x0 = EAR_RADIUS, EAR_FOCUS, EAR_VERTEX
    rings = [.0, 2.5, 5.5, 8.5, 11.5, 14.5, 17.5, R]
    for k in range(len(rings) - 1):
        n = 12 if k == 0 else int(10 + rings[k + 1] * 2.2)
        for j in range(n):
            a0, a1 = j * math.tau / n + .003, (j + 1) * math.tau / n - .003
            r0, r1 = rings[k] + .03, rings[k + 1] - .03
            c = vary(rng, PANEL, .03)
            if k == 0:
                pts = [(x0, 0.0, 0.0), (x0 + r1 * r1 / (4 * f), math.cos(a0) * r1, math.sin(a0) * r1), (x0 + r1 * r1 / (4 * f), math.cos(a1) * r1, math.sin(a1) * r1)]
                p.add(np.array(pts), [[0, 2, 1], [0, 1, 2]], c, ENAMEL, False)
                continue
            pts = []
            for r_, a in ((r0, a0), (r1, a0), (r1, a1), (r0, a1)):
                pts.append((x0 + r_ * r_ / (4 * f), math.cos(a) * r_, math.sin(a) * r_))
            p.add(np.array(pts), [[0, 3, 2, 1], [0, 1, 2, 3]], c, ENAMEL, False)    # flat: both sides share the vertices
    # The back: radial ribs from the hub to the rim, a ring girder at half radius, and the hub on the axle.
    for k in range(16):
        a = k * math.tau / 16
        pts = [(x0 + r_ * r_ / (4 * f) - .25 - .6 * (1 - r_ / R), math.cos(a) * r_, math.sin(a) * r_) for r_ in np.linspace(1.8, R, 8)]
        tube(p, pts, .12, STEEL, ALLOY, 6, True, False)
        strut(p, pts[0], (0.6, math.cos(a) * 1.6, math.sin(a) * 1.6), .1)
        strut(p, pts[4], (0.6, math.cos(a) * 1.6, math.sin(a) * 1.6), .08)
    for r_ in (R * .5, R * .85):
        ring = [(x0 + r_ * r_ / (4 * f) - .45, math.cos(a) * r_, math.sin(a) * r_) for a in np.linspace(0, math.tau, 49)]
        tube(p, ring, .09, STEEL, ALLOY, 6, False, False)
    s = len(p.v)
    cylinder(p, (0, 0, -6.2), 1.1, 12.4, STEEL_DARK, ALLOY, 20)
    v = np.asarray(p.v[s:], np.float64)
    p.v[s:] = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1).tolist()     # the axle, along y (a turn, not a mirror)
    s = len(p.v)
    cylinder(p, (0, 0, 0), 1.8, x0 - .2, PANEL_GREY, ENAMEL, 20)
    v = np.asarray(p.v[s:], np.float64)
    p.v[s:] = np.stack([v[:, 2], v[:, 1], -v[:, 0]], 1).tolist()     # the hub, along x
    # The feed cabin at the focus, and its four struts to the reflector.
    fx = x0 + f
    for k in range(4):
        a = k * math.tau / 4 + math.tau / 8
        r_ = R * .72
        strut(p, (x0 + r_ * r_ / (4 * f), math.cos(a) * r_, math.sin(a) * r_), (fx - .8, math.cos(a) * .7, math.sin(a) * .7), .16)
    s = len(p.v)
    lathe(p, [(.01, -1.2), (1.1, -1.0), (1.2, .8), (.7, 1.4), (.01, 1.5)], vary(rng, PANEL, .02), ENAMEL, 20)
    v = np.asarray(p.v[s:], np.float64)
    p.v[s:] = (np.stack([v[:, 2], v[:, 1], -v[:, 0]], 1) + np.array([fx, 0, 0])).tolist()
    blob(p, (fx - 1.25, 0, 0), (.08, .5, .5), tuple(np.array(GLOW_STATION[:3]) * .08), GLOW, 1, .0, 3)
    for k in range(6):
        a = k * math.tau / 6
        quad(p, (fx - .9, math.cos(a) * 1.21, math.sin(a) * 1.21), (fx + .6, math.cos(a) * 1.21, math.sin(a) * 1.21),
             (fx + .6, math.cos(a + .5) * 1.21, math.sin(a + .5) * 1.21), (fx - .9, math.cos(a + .5) * 1.21, math.sin(a + .5) * 1.21),
             vary(rng, FOIL, .08), ELECTRUM, two_sided=True)
    return sdone(p, 10115, pivot='any')


def hall():
    """SM_TN_Hall: the Listening Hall at the Ear's foot, where the observers worked: a long building 30 m by 18 m of
    panels under a curved roof, a row of tall windows down its +x side (dark), a porch and a door in the middle of that
    side, a strip of foil under the eaves. Base pivot."""
    rng = _rng(10116)
    p = Part('SM_TN_Hall', (ENAMEL, ALLOY, ELECTRUM, CRYSTAL, STONE, GLOW))
    hx, hy, h = 9.0, 15.0, 5.2
    bevel_box(p, (0, 0, .3), (hx + .6, hy + .6, .3), CONCRETE, STONE, .04)
    panel_skin(p, rng, (-hx, 0, .6 + h / 2), (.12, hy, h / 2), cells=(1.5, 1.3))
    for sy in (-1, 1):
        panel_skin(p, rng, (0, sy * hy, .6 + h / 2), (hx, .12, h / 2), cells=(1.5, 1.3))
    # The window wall on +x: piers between tall windows, the door in the middle.
    n = 9
    for k in range(n + 1):
        y = -hy + k * 2 * hy / n
        bevel_box(p, (hx, y, .6 + h / 2), (.14, .35, h / 2), vary(rng, PANEL, .03), ENAMEL, .02)
    for k in range(n):
        y0, y1 = -hy + k * 2 * hy / n + .35, -hy + (k + 1) * 2 * hy / n - .35
        if k == n // 2:
            hatch(p, (hx + .02, (y0 + y1) / 2, .6), 0.0, 1.6, 2.4)
            bevel_box(p, (hx, (y0 + y1) / 2, .6 + 3.6), (.13, (y1 - y0) / 2, 1.6), vary(rng, PANEL, .03), ENAMEL, .02)
            continue
        bevel_box(p, (hx, (y0 + y1) / 2, .6 + .45), (.13, (y1 - y0) / 2, .45), vary(rng, PANEL, .03), ENAMEL, .02)
        quad(p, (hx + .1, y0, 1.1), (hx + .1, y1, 1.1), (hx + .1, y1, .6 + h - .4), (hx + .1, y0, .6 + h - .4), GLASS, CRYSTAL, two_sided=True)
    # The roof: a shallow barrel over the walls, with a ridge of aerials.
    ring = [(math.sin(t) * (hx + .4), math.cos(t) * 1.6 + .6 + h - .1) for t in np.linspace(-math.pi / 2, math.pi / 2, 11)]
    for (x0_, z0_), (x1_, z1_) in zip(ring, ring[1:]):
        p.add(np.array([(x0_, -hy - .4, z0_), (x0_, hy + .4, z0_), (x1_, hy + .4, z1_), (x1_, -hy - .4, z1_)]), [[0, 1, 2, 3], [3, 2, 1, 0]],
              vary(rng, PANEL_GREY, .03), ENAMEL, False)
    for sy in (-1, 1):
        p.add(np.array([(x, sy * (hy + .4), z) for x, z in ring] + [(0.0, sy * (hy + .4), .6 + h - .1)]),
              [[k, k + 1, len(ring)] if sy > 0 else [k + 1, k, len(ring)] for k in range(len(ring) - 1)], PANEL_GREY, ENAMEL, False)
    bar(p, (hx + .16, -hy, .6 + h - .25), (hx + .16, hy, .6 + h - .25), .3, .02, ELECTRUM, FOIL, up=X)
    for k in range(4):
        strut(p, (0, -9.0 + k * 6.0, .6 + h + 1.5), (0, -9.0 + k * 6.0, .6 + h + 3.5), .04)
    return sdone(p, 10116)


def table():
    """SM_TN_Table: the table the observers worked at, brought out under the Ear for the Reckoning: a round top 8 m
    across (z 0.76) on a ring of legs, and ten plain chairs at 4.75 m facing its middle, at bearings 0, 36, .. 324
    (Content/Python/physis_threshold_plan.CHAIRS). Base pivot."""
    rng = _rng(10117)
    p = Part('SM_TN_Table', (ENAMEL, ALLOY, CLOTH, WOOD))
    R, top = 4.0, .76
    lathe(p, [(R - .3, top - .06), (R, top - .05), (R + .02, top - .01), (R, top), (.01, top + .005)], vary(rng, PANEL, .02), ENAMEL, 64)
    lathe(p, [(.01, top - .07), (R - .3, top - .07)], PANEL_GREY, ENAMEL, 64)
    lathe(p, [(R - .26, top - .02), (R - .26, top - .005), (R - 1.2, top - .005), (R - 1.2, top - .02)], STEEL_DARK, ALLOY, 64)
    for k in range(10):
        a = k * math.tau / 10 + math.tau / 20
        strut(p, (math.cos(a) * (R - .6), math.sin(a) * (R - .6), 0.0), (math.cos(a) * (R - .6), math.sin(a) * (R - .6), top - .07), .05)
    cylinder(p, (0, 0, 0), .5, top - .07, STEEL, ALLOY, 16)
    for k in range(10):
        a = math.radians(k * 36.0)
        cx, cy = math.cos(a) * 4.75, math.sin(a) * 4.75
        yaw = math.degrees(a) + 180.0                     # facing the table's middle
        s = len(p.v)
        bevel_box(p, (0, 0, .46), (.26, .26, .04), COMPOSITE, WOOD, .01)
        bevel_box(p, (0, 0, .52), (.24, .24, .03), vary(rng, CUSHION, .06), CLOTH, .015)
        bevel_box(p, (-.25, 0, .85), (.03, .25, .35), COMPOSITE, WOOD, .01)
        for sx in (-1, 1):
            for sy in (-1, 1):
                strut(p, (sx * .22, sy * .22, 0.0), (sx * .22, sy * .22, .43), .02)
        v = np.asarray(p.v[s:], np.float64)
        p.v[s:] = (yawed(v, yaw) + np.array([cx, cy, 0.0])).tolist()
    return sdone(p, 10117, dust=.4, amount=.08)


def wall():
    """SM_TN_Wall: a length of the Long Gallery's wall, 12 m (y) by 1 m, 4.5 m tall: steel posts every 3 m, panels
    between them, a band of foil, a conduit along the top, small windows high up. Base pivot."""
    rng = _rng(10118)
    p = Part('SM_TN_Wall', (ENAMEL, ALLOY, ELECTRUM, CRYSTAL, STONE))
    bevel_box(p, (0, 0, .15), (.5, 6.0, .15), CONCRETE, STONE, .03)
    for k in range(4):
        y0, y1 = -6.0 + k * 3.0 + .15, -6.0 + (k + 1) * 3.0 - .15
        panel_skin(p, rng, (0, (y0 + y1) / 2, .3 + 2.0), (.3, (y1 - y0) / 2, 2.0), cells=(1.4, 1.0))
        for sx in (-1, 1):
            quad(p, (sx * .31, y0 + .5, 3.4) if sx > 0 else (sx * .31, y1 - .5, 3.4), (sx * .31, y1 - .5, 3.4) if sx > 0 else (sx * .31, y0 + .5, 3.4),
                 (sx * .31, y1 - .5, 3.9) if sx > 0 else (sx * .31, y0 + .5, 3.9), (sx * .31, y0 + .5, 3.9) if sx > 0 else (sx * .31, y1 - .5, 3.9),
                 GLASS, CRYSTAL)
            bar(p, (sx * .32, y0, 1.2), (sx * .32, y1, 1.2), .35, .01, ELECTRUM, FOIL, up=(sx, 0, 0))
    for k in range(5):
        y = -6.0 + k * 3.0
        bevel_box(p, (0, max(-5.9, min(5.9, y)), 2.3), (.4, .12, 2.15), STEEL_DARK, ALLOY, .02)
    tube(p, [(.2, -6.0, 4.45), (.2, 6.0, 4.45)], .1, STEEL, ALLOY, 8)
    return sdone(p, 10118)


def rooms():
    """SM_TN_Rooms: the First Night Rooms, the observers' first quarters: a two-storey block of panels 20 m by 12 m, its
    windows dark, a deep doorway in the middle of its +x face, a stair-tower on its south end. Base pivot."""
    rng = _rng(10119)
    p = Part('SM_TN_Rooms', (ENAMEL, ALLOY, ELECTRUM, CRYSTAL, STONE))
    hx, hy, h = 6.0, 10.0, 6.2
    bevel_box(p, (0, 0, .25), (hx + .5, hy + .5, .25), CONCRETE, STONE, .04)
    panel_skin(p, rng, (-hx, 0, .5 + h / 2), (.12, hy, h / 2), cells=(1.6, 1.55))
    for sy in (-1, 1):
        panel_skin(p, rng, (0, sy * hy, .5 + h / 2), (hx, .12, h / 2), cells=(1.6, 1.55))
    for sy in (-1, 1):
        panel_skin(p, rng, (hx, sy * (hy + 1.2) / 2, .5 + h / 2), (.12, (hy - 1.2) / 2, h / 2), cells=(1.6, 1.55))
    panel_skin(p, rng, (hx, 0, .5 + 2.6 + (h - 2.6) / 2), (.12, 1.2, (h - 2.6) / 2), cells=(1.2, 1.2))
    box(p, (hx - 1.2, 0, .5 + 1.3), (1.1, 1.18, 1.3), PANEL_DARK, ENAMEL)
    for z in (1.6, 4.6):
        for k in range(6):
            y = -8.5 + k * 3.4
            if abs(y) < 1.6:
                continue
            quad(p, (hx + .13, y - .5, z), (hx + .13, y + .5, z), (hx + .13, y + .5, z + .9), (hx + .13, y - .5, z + .9), GLASS, CRYSTAL)
    bevel_box(p, (0, 0, .5 + h + .1), (hx + .2, hy + .2, .1), PANEL_GREY, ENAMEL, .02)
    for k in range(5):
        quad(p, (-hx - .13, -8.0 + k * 3.5, 1.0), (-hx - .13, -6.6 + k * 3.5, 1.0), (-hx - .13, -6.6 + k * 3.5, 5.5), (-hx - .13, -8.0 + k * 3.5, 5.5),
             vary(rng, FOIL, .08), ELECTRUM, two_sided=True)
    cylinder(p, (2.0, -hy - 1.6, .5), 1.6, h + 1.2, vary(rng, PANEL, .03), ENAMEL, 20)
    for z in (3.4, .5 + h + .2):
        bar(p, (hx + .18, -hy, z), (hx + .18, hy, z), .08, .08, ALLOY, STEEL)
    for k in range(3):
        bevel_box(p, (-2.0 + k * 2.0, 4.0, .5 + h + .5), (.4, .4, .3), STEEL_DARK, ALLOY, .02)
    return sdone(p, 10119)


# ---------------------------------------------------------------- props and items

def console():
    """SM_TN_Console: an observer's console of 2187 (it stands only in the past): a desk with three screens and a
    keyboard shelf, a pair of headphones. Base pivot."""
    p = Part('SM_TN_Console', (ENAMEL, WOOD, GLOW))
    bevel_box(p, (0, 0, .74), (.45, 1.1, .04), PANEL, ENAMEL, .01)
    for sy in (-1, 1):
        bevel_box(p, (0, sy * 1.0, .37), (.4, .06, .37), PANEL_GREY, ENAMEL, .01)
    for k, y in enumerate((-.7, 0.0, .7)):
        bevel_box(p, (-.25, y, 1.12), (.04, .32, .22), COMPOSITE, WOOD, .01)
        quad(p, (-.205, y - .28, .94), (-.205, y + .28, .94), (-.205, y + .28, 1.3), (-.205, y - .28, 1.3), GLOW_SILVER, GLOW)
    bevel_box(p, (.15, 0, .79), (.15, .45, .015), COMPOSITE, WOOD, .005)
    torus(p, (.2, .6, .82), .1, .015, COMPOSITE, WOOD, 16, 6, 'x')
    return sdone(p, 10120, dust=.2, amount=.05)


def log_plate():
    """SM_TN_LogPlate: one of the log-plates of 2187: a plate of engraved steel in a frame, 0.5 m by 0.7 m, lines of
    figures down it. Centred (it hovers as an item)."""
    rng = _rng(10121)
    p = Part('SM_TN_LogPlate', (ALLOY, ELECTRUM))
    bevel_box(p, (0, 0, 0), (.03, .25, .35), STEEL, ALLOY, .008)
    for k in range(12):
        z = .28 - k * .05
        w = rng.uniform(.08, .2)
        bar(p, (.031, -.2, z), (.031, -.2 + w * 2, z), .012, .004, ELECTRUM, FOIL, up=X)
    centre(p)
    return p


def drum():
    """SM_TN_Drum: the Great Ear's first recording drum, 0.6 m long: a steel cylinder wound with a spiral groove, end
    caps of brass. Centred (it hovers as an item)."""
    p = Part('SM_TN_Drum', (ALLOY, ELECTRUM))
    s = len(p.v)
    cylinder(p, (0, 0, -.3), .14, .6, STEEL, ALLOY, 24)
    for z in (-.32, .3):
        cylinder(p, (0, 0, z), .16, .02, FOIL, ELECTRUM, 24)
    pts = [(math.cos(t) * .142, math.sin(t) * .142, -.28 + t / (math.tau * 18) * .56) for t in np.linspace(0, math.tau * 18, 400)]
    tube(p, pts, .004, STEEL_DARK, ALLOY, 4, False, False)
    v = np.asarray(p.v[s:], np.float64)
    p.v[s:] = np.stack([v[:, 2], v[:, 1], -v[:, 0]], 1).tolist()
    centre(p)
    return p


def core():
    """SM_TN_Core: the Commands' Core, what the Two Commands left: two linked crystals of order, one amber, one red, in
    a cage of steel. A Health Augmentation. Centred (it hovers)."""
    p = Part('SM_TN_Core', (ALLOY, CRYSTAL, GLOW))
    for k, (dy, glow) in enumerate(((-.16, GLOW_AMBER), (.16, GLOW_RED))):
        gem(p, (0, dy, 0), .14, .3, CRYSTAL, GLASS)
        blob(p, (0, dy, 0), .07, glow, GLOW, 1, .0, k)
    for a in np.linspace(0, math.tau, 6, endpoint=False):
        strut(p, (math.cos(a) * .36, math.sin(a) * .36, -.36), (math.cos(a) * .36, math.sin(a) * .36, .36), .015)
    for z in (-.36, .36):
        torus(p, (0, 0, z), .36, .015, STEEL, ALLOY, 24, 4)
    centre(p)
    return p


def cache():
    """SM_TN_Cache: an observers' supply locker, 1 m by 0.7 m, 1.1 m tall: a white case with a steel lid and a dark
    seal. Base pivot."""
    rng = _rng(10122)
    p = Part('SM_TN_Cache', (ENAMEL, ALLOY))
    bevel_box(p, (0, 0, .5), (.5, .35, .5), vary(rng, PANEL, .03), ENAMEL, .03)
    bevel_box(p, (0, 0, 1.03), (.52, .37, .04), STEEL, ALLOY, .015)
    bar(p, (.51, -.25, .7), (.51, .25, .7), .06, .01, ENAMEL, STRIPE_AMBER, up=X)
    return sdone(p, 10122, dust=.5)


def barricade():
    """SM_TN_Barricade: one of the Picket's barricades, 8 m along y, 1 m deep, 3.6 m tall: two steel posts on footings,
    amber-painted armour panels between three rails with black hazard chevrons along the top, a dim amber lamp on each
    post. (BP_SettleBarrier wears it; Settle dissolves it.) Base pivot."""
    rng = _rng(10123)
    p = Part('SM_TN_Barricade', (ENAMEL, ALLOY, GLOW, STONE))
    for sy in (-1, 1):
        y = sy * 3.85
        bevel_box(p, (0, y, .15), (.5, .3, .15), CONCRETE_DARK, STONE, .03)
        bevel_box(p, (0, y, 1.9), (.18, .15, 1.75), STEEL_DARK, ALLOY, .02)
        blob(p, (0, y, 3.75), (.12, .12, .08), tuple(np.array(GLOW_AMBER[:3]) * .35), GLOW, 1, .0, 3 + sy)
    for z in (.5, 1.9, 3.3):
        bevel_box(p, (0, 0, z), (.12, 3.7, .07), STEEL, ALLOY, .015)
    for k in range(6):
        y0 = -3.6 + k * 1.2
        for z0, z1 in ((.6, 1.8), (2.0, 3.2)):
            bevel_box(p, (.06, y0 + .6, (z0 + z1) / 2), (.05, .57, (z1 - z0) / 2), vary(rng, STRIPE_AMBER, .06), ENAMEL, .015)
            bevel_box(p, (-.06, y0 + .6, (z0 + z1) / 2), (.05, .57, (z1 - z0) / 2), vary(rng, STRIPE_AMBER, .06), ENAMEL, .015)
    for k in range(12):
        y0 = -3.6 + k * .6
        for sx in (-1, 1):
            pts = [(sx * .125, y0, 3.2), (sx * .125, y0 + .3, 3.2), (sx * .125, y0 + .6, 3.6), (sx * .125, y0 + .3, 3.6)]
            p.add(np.array(pts), [[0, 1, 2, 3] if sx > 0 else [3, 2, 1, 0]], PANEL_DARK, ENAMEL, False)
    bevel_box(p, (0, 0, 3.4), (.11, 3.7, .2), vary(rng, STRIPE_AMBER, .04), ENAMEL, .015)
    return sdone(p, 10123, dust=1.0)


MESHES = [barricade, module0, module1, lodge, dish, solar, truss, truss_fallen, lamp, pad, gantry, beacon, pylon, bridge, mast, ear_mount, ear, hall, table,
          wall, rooms, console, log_plate, drum, core, cache]
CONTRACT = {
    'SM_TN_Module0': {'size': (0, 0, 0)},
    'SM_TN_Barricade': {'size': (1.0, 8.0, 0), 'tol': .1},
    'SM_TN_Pad': {'pivot': 'any', 'size': (33.2, 33.2, 0), 'tol': .02},
    'SM_TN_Gantry': {'size': (8.1, 8.1, 0), 'tol': .1},
    'SM_TN_Pylon': {'size': (0, 0, 15.0), 'tol': .1},
    'SM_TN_Mast': {'size': (0, 0, 36.1), 'tol': .05},
    'SM_TN_EarMount': {'size': (16.0, 16.0, 0), 'tol': .05},
    'SM_TN_Ear': {'pivot': 'any'},
    'SM_TN_Table': {'size': (10.1, 10.1, 0), 'tol': .1},
    'SM_TN_Wall': {'size': (0, 12.0, 4.6), 'tol': .05},
    'SM_TN_Bridge': {'pivot': 'any', 'size': (34.0, 3.4, 0), 'tol': .05},
    'SM_TN_TrussFallen': {'offset': True},
    'SM_TN_Lamp': {'offset': True},
    'SM_TN_LogPlate': {'pivot': 'centre'},
    'SM_TN_Drum': {'pivot': 'centre'},
    'SM_TN_Core': {'pivot': 'centre'},
}
