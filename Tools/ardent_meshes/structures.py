"""Ardent's town, rail, Draws and props (level 11; Tools/ardent/README.md is the contract). The Kiln itself (the tower,
its decks and Crown, the Works, the Forge, the control room, the lift, the mirrors) is kiln.py's.

Ardent is a company town of the Just, built fifty years ago beside a lake that is now the White Pan: single-storey
houses of adobe render with flat roofs and corrugated lean-tos, verandas of silvered timber, teal shutters, a company
store with a false front, a rail station; everything sun-bleached and dusted with sand toward the ground. The Kiln's
own works are concrete, galvanised steel and the company's ochre and white paint, with the Just's amber markings.

Pure numpy through kit and Arche's masonry helpers (Tools/arche_meshes/structures.py, loaded by its path). Metres,
Unreal axes (x forward, y right, z up).
"""
import importlib.util as _util

from kit import *  # noqa: F401,F403
import physis_ardent_plan as plan

_spec = _util.spec_from_file_location('physis_arche_structures', ROOT / 'Tools/arche_meshes/structures.py')
_ast = _util.module_from_spec(_spec)
_spec.loader.exec_module(_ast)
for _name in ('arr', 'gquad', 'gbox', 'bar', 'loft', 'ngon', 'gem', 'unit'):
    globals()[_name] = getattr(_ast, _name)
X, Y, Z = np.eye(3)
CORRUGATED = RED                  # the RED slot wears worn corrugated iron at Ardent (MI_AD_Corrugated)


def _rng(seed):
    return np.random.default_rng(seed)


def sdone(p, seed=0, pivot='base', centre_xy=True, dust=1.2, amount=.16):
    """Ends a builder: a little grime and the sand's shading toward the ground, then stands it on z 0 with its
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


def wall_box(p, lo, hi, colour=RENDER, slot=PLASTER, cell=1.2):
    gbox(p, lo, hi, slot, colour, cell, .04)


def opening(p, c, yaw, w, h, depth=.25, frame=TIMBER_DARK, inside=(.025, .022, .02), sill=True, shutters=None, rng=None):
    """A door or window in a wall facing `yaw` (its outer face through c, the opening's bottom middle): a dark recess, a
    timber frame, a sill, and optional shutters (a colour) folded back either side."""
    a = math.radians(yaw)
    ux, uy = math.cos(a), math.sin(a)
    sx, sy = -uy, ux
    x, y, z = c
    # the recess (a dark box just inside the wall's face)
    box(p, (x - ux * depth * .5, y - uy * depth * .5, z + h / 2), (abs(ux) * depth * .5 + abs(sx) * w / 2, abs(uy) * depth * .5 + abs(sy) * w / 2, h / 2), inside,
        WOOD)
    for s in (-1, 1):
        bar(p, (x + ux * .03 + sx * s * (w / 2 + .05), y + uy * .03 + sy * s * (w / 2 + .05), z), (x + ux * .03 + sx * s * (w / 2 + .05),
            y + uy * .03 + sy * s * (w / 2 + .05), z + h + .06), .1, .07, WOOD, frame)
    bar(p, (x + ux * .03 - sx * (w / 2 + .1), y + uy * .03 - sy * (w / 2 + .1), z + h + .06), (x + ux * .03 + sx * (w / 2 + .1),
        y + uy * .03 + sy * (w / 2 + .1), z + h + .06), .12, .08, WOOD, frame)
    if sill:
        bar(p, (x + ux * .06 - sx * (w / 2 + .12), y + uy * .06 - sy * (w / 2 + .12), z - .03), (x + ux * .06 + sx * (w / 2 + .12),
            y + uy * .06 + sy * (w / 2 + .12), z - .03), .14, .06, STONE, CONCRETE_PALE)
    if shutters is not None:
        for s in (-1, 1):
            cx_, cy_ = x + ux * .05 + sx * s * (w / 2 + .1 + w / 4), y + uy * .05 + sy * s * (w / 2 + .1 + w / 4)
            box(p, (cx_, cy_, z + h / 2), (abs(ux) * .025 + abs(sx) * w / 4, abs(uy) * .025 + abs(sy) * w / 4, h / 2 - .02),
                vary(rng, shutters, .1) if rng is not None else shutters, ENAMEL)
            for k in range(int(h / .18)):
                zz = z + .1 + k * .18
                bar(p, (cx_ - sx * w / 4 * .9 + ux * .03, cy_ - sy * w / 4 * .9 + uy * .03, zz), (cx_ + sx * w / 4 * .9 + ux * .03,
                    cy_ + sy * w / 4 * .9 + uy * .03, zz), .03, .02, ENAMEL, tone(shutters, .8))


def lean_roof(p, x0, x1, y0, y1, z_low, z_high, colour=RUST_PALE, rng=None, ribs=.3, axis=0):
    """A corrugated lean-to roof over [x0, x1] x [y0, y1], low edge at z_low, high at z_high, falling along `axis` (0: the
    low edge at x1, 1: at y1): a sheet with ribs every `ribs` m and a fascia."""
    if axis == 0:
        a, b, c, d = (x1, y0, z_low), (x1, y1, z_low), (x0, y1, z_high), (x0, y0, z_high)
    else:
        a, b, c, d = (x0, y1, z_low), (x1, y1, z_low), (x1, y0, z_high), (x0, y0, z_high)
    col_ = vary(rng, colour, .08) if rng is not None else colour
    p.add(np.array([a, b, c, d]), [[0, 1, 2, 3], [3, 2, 1, 0]], col_, CORRUGATED, False)
    span = (y1 - y0) if axis == 0 else (x1 - x0)
    n = max(2, int(span / ribs))
    for k in range(n + 1):
        t = k / n
        if axis == 0:
            y_ = y0 + (y1 - y0) * t
            strut(p, (x1, y_, z_low + .015), (x0, y_, z_high + .015), .012, tone(col_, .9), CORRUGATED, 4)
        else:
            x_ = x0 + (x1 - x0) * t
            strut(p, (x_, y1, z_low + .015), (x_, y0, z_high + .015), .012, tone(col_, .9), CORRUGATED, 4)


def parapet(p, lo, hi, z, h=.45, t=.22, colour=RENDER, slot=PLASTER):
    (x0, y0), (x1, y1) = lo, hi
    for a, b in (((x0, y0), (x1, y0 + t)), ((x0, y1 - t), (x1, y1)), ((x0, y0), (x0 + t, y1)), ((x1 - t, y0), (x1, y1))):
        gbox(p, (a[0], a[1], z), (b[0], b[1], z + h), slot, colour, 1.0, .03)


def veranda(p, x0, x1, y0, y1, h, rng, post=TIMBER):
    """Timber posts along the front edge x1, a beam, and a corrugated lean-to falling toward x1; a board floor."""
    gbox(p, (x0, y0, 0.0), (x1, y1, .18), WOOD, vary(rng, TIMBER, .06), .8, .02)
    n = max(2, int((y1 - y0) / 2.4) + 1)
    for k in range(n):
        y_ = y0 + .15 + (y1 - y0 - .3) * k / (n - 1)
        bevel_box(p, (x1 - .12, y_, h / 2 + .09), (.08, .08, h / 2), vary(rng, post, .08), WOOD, .015)
    bevel_box(p, (x1 - .12, (y0 + y1) / 2, h + .12), (.1, (y1 - y0) / 2 + .1, .1), vary(rng, post, .06), WOOD, .015)
    lean_roof(p, x0, x1 + .35, y0 - .2, y1 + .2, h + .2, h + .75, RUST_PALE, rng)


# ---------------------------------------------------------------- the town

def _house(name, seed, w, d, h, kind):
    """A company house: walls w (y) by d (x) by h, its front on +x with a veranda, windows with shutters, a door, a flat
    roof behind a parapet (kind 0), a corrugated gable (kind 1), or a flat roof with a water tank (kind 2)."""
    rng = _rng(seed)
    p = Part(name, (PLASTER, WOOD, ENAMEL, STONE, CORRUGATED, ALLOY))
    render = vary(rng, (RENDER, RENDER_PALE, RENDER_PINK)[seed % 3], .05)
    gbox(p, (-.15, -w / 2 - .15, -.25), (d + .15, w / 2 + .15, .25), STONE, CONCRETE_DARK, 1.0, .03)      # the plinth
    wall_box(p, (0, -w / 2, .2), (d, w / 2, h), render, PLASTER, 1.4)
    shutters = (PAINT_TEAL, PAINT_OCHRE, PAINT_RED)[rng.integers(0, 3)]
    opening(p, (d + .005, 0.0, .22), 0.0, 1.0, 2.1, frame=TIMBER_DARK, sill=False)
    for s in (-1, 1):
        opening(p, (d + .005, s * w / 3.2, 1.05), 0.0, .9, 1.2, shutters=shutters, rng=rng)
        opening(p, (d / 2, s * (w / 2 + .005), 1.05), 90.0 * s, .8, 1.1, shutters=shutters, rng=rng)
    opening(p, (-.005, w / 4, 1.05), 180.0, .8, 1.1, shutters=shutters, rng=rng)
    if kind == 1:
        gable_roof(p, (d / 2, 0.0, h), d + .2, w, 1.4, vary(rng, RUST_PALE, .08), CORRUGATED, .35, .08, 0.0)
        gbox(p, (d / 2 - .4, w / 4 - .4, h), (d / 2 + .4, w / 4 + .4, h + 2.2), PLASTER, tone(render, .9), .8, .03)   # the chimney
    else:
        gbox(p, (0, -w / 2, h), (d, w / 2, h + .12), STONE, CONCRETE, 2.0, .02)
        parapet(p, (0, -w / 2), (d, w / 2), h, .5, .22, render)
        for k in range(3):
            y_ = -w / 2 + w * (k + .5) / 3
            bar(p, (d + .02, y_, h - .2), (d + .45, y_, h - .25), .12, .1, STONE, CONCRETE_PALE)     # the drain spouts
        if kind == 2:
            cylinder(p, (d * .3, -w * .2, h + .12), .9, 1.6, vary(rng, STEEL, .06), ALLOY, 18)
            cylinder(p, (d * .3, -w * .2, h + 1.72), .95, .08, tone(STEEL, .8), ALLOY, 18)
            for s in (-1, 1):
                strut(p, (d * .3 + s * .7, -w * .2 - .7, h + .12), (d * .3 + s * .7, -w * .2 + .7, h + .12), .05, STEEL_DARK)
    veranda(p, d, d + 2.4, -w / 2 + .3, w / 2 - .3, 2.6, rng)
    # an awning's guttering, a pipe down the wall
    tube(p, [(d - .2, w / 2 + .08, h + .1), (d - .2, w / 2 + .08, .3)], .05, STEEL_DARK, ALLOY, 6, True, False)
    return sdone(p, seed, dust=1.6, amount=.2)


def house0():
    """SM_DN_House0: a company house, 6.8 m deep with its veranda 9.2, 7.6 wide, flat roof behind a parapet."""
    return _house('SM_DN_House0', 11001, 7.2, 6.4, 3.4, 0)


def house1():
    """SM_DN_House1: a longer company house under a corrugated gable, 10.4 wide."""
    return _house('SM_DN_House1', 11002, 10.0, 5.6, 3.2, 1)


def house2():
    """SM_DN_House2: a small square house with a water tank on its flat roof."""
    return _house('SM_DN_House2', 11003, 6.4, 4.4, 3.2, 2)


def store():
    """SM_DN_Store: the company store: 12 m deep, 14 wide, a false front 7 m tall over a long veranda; a blank board
    for its name (no text in the game), big windows, a loading door on its side. Front +x. Base pivot."""
    rng = _rng(11004)
    p = Part('SM_DN_Store', (PLASTER, WOOD, STONE, CORRUGATED))
    w, d, h = 14.0, 12.0, 4.6
    gbox(p, (-.2, -w / 2 - .2, -.3), (d + .2, w / 2 + .2, .3), STONE, CONCRETE_DARK, 1.0, .03)
    wall_box(p, (0, -w / 2, .25), (d, w / 2, h), RENDER_PALE, PLASTER, 1.4)
    gable_roof(p, (d / 2, 0, h), d, w, 1.6, vary(rng, RUST_PALE, .06), CORRUGATED, .3, .08, 90.0)
    gbox(p, (d - .3, -w / 2 - .3, .25), (d + .1, w / 2 + .3, 7.0), PLASTER, RENDER_PALE, 1.2, .04)         # the false front
    gbox(p, (d + .1, -w / 2 - .4, 6.7), (d + .35, w / 2 + .4, 7.1), WOOD, TIMBER, 1.0, .02)                 # its cornice
    gbox(p, (d + .1, -4.0, 5.0), (d + .2, 4.0, 6.3), WOOD, TIMBER_DARK, 1.0, .02)                           # the blank board
    for y_ in (-4.4, 4.4):
        opening(p, (d + .105, y_, .9), 0.0, 3.0, 2.2, frame=TIMBER_DARK)
    opening(p, (d + .105, 0.0, .3), 0.0, 1.8, 2.6, frame=TIMBER_DARK, sill=False)
    opening(p, (d / 2, -w / 2 - .005, .3), -90.0, 3.2, 3.0, frame=STEEL_DARK, sill=False)
    veranda(p, d + .1, d + 3.2, -w / 2, w / 2, 3.0, rng)
    return sdone(p, 11004, dust=1.6, amount=.2)


def station():
    """SM_DN_Station: Ardent's rail station: a platform 40 m long (x) and 6 wide at 1 m, a booking hall of render with
    a corrugated roof, a long canopy on steel posts over the platform, a water column and a bench. The track runs along
    the platform's +y side. Base pivot."""
    rng = _rng(11005)
    p = Part('SM_DN_Station', (PLASTER, WOOD, ENAMEL, STONE, CORRUGATED, ALLOY))
    gbox(p, (-20.0, -3.0, 0.0), (20.0, 3.0, 1.0), STONE, CONCRETE, 2.0, .04)
    bar(p, (-20.0, 3.0, 1.0), (20.0, 3.0, 1.0), .5, .08, STONE, CONCRETE_PALE)
    wall_box(p, (-8.0, -3.0, 1.0), (4.0, -.4, 4.6), RENDER_PALE, PLASTER, 1.4)
    gbox(p, (-8.2, -3.2, 4.6), (4.2, -.2, 4.8), STONE, CONCRETE, 2.0, .02)
    for x_ in (-6.0, -2.0):
        opening(p, (x_, -.395, 1.9), 90.0, 1.4, 1.4, shutters=PAINT_TEAL, rng=rng)
    opening(p, (1.6, -.395, 1.0), 90.0, 1.3, 2.4, frame=TIMBER_DARK, sill=False)
    for x_ in np.arange(-18.0, 18.1, 4.0):
        strut(p, (x_, 1.4, 1.0), (x_, 1.4, 4.6), .09, PAINT_OCHRE, ENAMEL, 8)
        strut(p, (x_, 1.4, 4.4), (x_, -1.6, 4.9), .06, PAINT_OCHRE, ENAMEL, 6)
    lean_roof(p, -18.6, 18.6, -2.4, 2.8, 4.75, 5.15, RUST_PALE, rng, axis=1)
    cylinder(p, (14.0, 2.2, 1.0), .18, 3.6, STEEL_DARK, ALLOY, 10)
    tube(p, [(14.0, 2.2, 4.5), (14.0, 3.6, 4.4), (14.0, 4.0, 3.9)], .12, STEEL_DARK, ALLOY, 8, True, False)
    gbox(p, (-1.2, -2.6, 1.0), (1.2, -2.1, 1.45), WOOD, TIMBER, .8, .02)
    return sdone(p, 11005, dust=1.4, amount=.18)


def water_tower():
    """SM_DN_WaterTower: a steel water tank 6 m across on four braced legs, 18 m to its roof's point, a ladder up one
    leg and a gallery round the tank. Base pivot."""
    rng = _rng(11006)
    p = Part('SM_DN_WaterTower', (ALLOY, ENAMEL, STONE))
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        gbox(p, (sx * 2.4 - .5, sy * 2.4 - .5, 0.0), (sx * 2.4 + .5, sy * 2.4 + .5, .6), STONE, CONCRETE, .8, .03)
        strut(p, (sx * 2.4, sy * 2.4, .6), (sx * 2.1, sy * 2.1, 12.0), .14, STEEL, ALLOY, 8)
    for z0, z1 in ((.8, 4.5), (4.5, 8.3), (8.3, 12.0)):
        for (ax, ay), (bx, by) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            k0, k1 = 2.4 - (z0 - .6) / 11.4 * .3, 2.4 - (z1 - .6) / 11.4 * .3
            strut(p, (ax * k0, ay * k0, z0), (bx * k1, by * k1, z1), .05, STEEL_DARK)
            strut(p, (bx * k0, by * k0, z0), (ax * k1, ay * k1, z1), .05, STEEL_DARK)
            strut(p, (ax * k1, ay * k1, z1), (bx * k1, by * k1, z1), .06, STEEL)
    cylinder(p, (0, 0, 12.0), 3.0, 4.2, vary(rng, PAINT_WHITE, .04), ENAMEL, 28)
    for k in range(6):
        torus(p, (0, 0, 12.3 + k * .72), 3.02, .03, tone(PAINT_WHITE, .85), ENAMEL, 28, 4)
    cylinder(p, (0, 0, 16.2), 3.1, 1.6, tone(PAINT_WHITE, .9), ENAMEL, 28, r2=.25)
    cylinder(p, (0, 0, 11.95), 3.6, .1, STEEL_DARK, ALLOY, 28)
    for k in range(24):
        a = math.tau * k / 24
        strut(p, (math.cos(a) * 3.55, math.sin(a) * 3.55, 12.05), (math.cos(a) * 3.55, math.sin(a) * 3.55, 13.0), .02, STEEL)
    torus(p, (0, 0, 13.0), 3.55, .025, STEEL, ALLOY, 28, 4)
    for s in (-1, 1):
        strut(p, (2.65 + .2 * s * 0, 2.65 + .22 * s, .6), (2.3, 2.3 + .22 * s, 12.0), .025, STEEL)
    for k in range(38):
        z = .9 + k * .3
        t = (z - .6) / 11.4
        q = 2.65 - .35 * t
        strut(p, (q, q - .22, z), (q, q + .22, z), .018, STEEL)
    tube(p, [(0, 0, 12.0), (0, 0, 6.0), (.6, .6, .7), (1.4, 1.4, .7)], .2, STEEL_DARK, ALLOY, 10, True, False)
    return sdone(p, 11006, dust=1.2, amount=.2)


def tannoy():
    """SM_DN_Tannoy: one of the Works' loudspeaker posts: a steel pole 6 m tall, two horn speakers on a crossarm turned
    either way, a junction box with a small amber lamp. Superintendent Calder speaks through these. Base pivot."""
    p = Part('SM_DN_Tannoy', (ALLOY, ENAMEL, GLOW, STONE))
    gbox(p, (-.35, -.35, 0.0), (.35, .35, .3), STONE, CONCRETE, .6, .03)
    cylinder(p, (0, 0, .3), .09, 5.9, STEEL, ALLOY, 10, r2=.07)
    bar(p, (0, -.7, 5.7), (0, .7, 5.7), .1, .08, ALLOY, STEEL)
    for s in (-1, 1):
        c0 = arr((.05, s * .6, 5.55))
        lathe(p, [(.06, 0.0), (.09, .25), (.32, .62)], PAINT_WHITE, ENAMEL, 14, (0, 0, 0))
        v = np.asarray(p.v[-14 * 3:], np.float64)
        rot_ = np.stack([v[:, 2], v[:, 1], -v[:, 0]], 1)                      # lay the horn along +x
        if s < 0:
            rot_ = rot_ * arr((1, 1, 1))
        p.v[-14 * 3:] = (yawed(rot_, 35.0 * s) + c0).tolist()
    bevel_box(p, (.0, 0, 2.2), (.18, .14, .25), PAINT_OCHRE, ENAMEL, .02)
    blob(p, (.19, 0, 2.48), (.05, .05, .04), GLOW_AMBER, GLOW, 1, .02, 3)
    tube(p, [(0, 0, 5.6), (0, .1, 4.0), (0, .12, 2.45)], .02, RUBBER, ALLOY, 5, True, False)
    return sdone(p, 11007, dust=.6, amount=.12)


def lorry():
    """SM_DN_Lorry: one of the Kiln's cell lorries, left where it stopped: a snub ochre cab, a flatbed with three
    racked crates of cells under a torn tarpaulin, six wheels gone flat. 9 m long along x, front +x. Base pivot."""
    rng = _rng(11008)
    p = Part('SM_DN_Lorry', (ENAMEL, ALLOY, WOOD, CLOTH, CRYSTAL, GLOW))
    for x_ in (2.8, -1.6, -3.0):
        for s in (-1, 1):
            c = arr((x_, s * 1.05, .5))
            s0 = len(p.v)
            cylinder(p, (0, 0, -.18), .5, .36, RUBBER, ALLOY, 16)
            v = np.asarray(p.v[s0:], np.float64)
            p.v[s0:] = (np.stack([v[:, 0], v[:, 2], v[:, 1]], 1) + c - arr((0, 0, .06))).tolist()   # flattened tyres
    gbox(p, (-4.3, -.5, .55), (4.4, .5, .9), ALLOY, STEEL_DARK, 1.0, .02)
    cab = vary(rng, PAINT_OCHRE, .05)
    gbox(p, (2.2, -1.25, .9), (4.4, 1.25, 2.9), ENAMEL, cab, 1.0, .06)
    gbox(p, (3.6, -1.15, 2.0), (4.42, 1.15, 2.75), CRYSTAL, GLASS, 1.0, .02)
    gbox(p, (2.6, -1.27, 1.9), (3.5, 1.27, 2.7), CRYSTAL, GLASS, 1.0, .02)
    gbox(p, (4.35, -1.2, .7), (4.6, 1.2, 1.2), ALLOY, STEEL, 1.0, .02)
    gbox(p, (-4.4, -1.25, .9), (2.1, 1.25, 1.1), WOOD, TIMBER, 1.0, .02)
    for k, x_ in enumerate((-3.4, -1.3, .8)):
        gbox(p, (x_ - .9, -1.0, 1.1), (x_ + .9, 1.0, 2.5), ALLOY, STEEL_DARK, .6, .02)
        for i in range(3):
            for j in range(2):
                cylinder(p, (x_ - .5 + i * .5, -.5 + j * 1.0, 1.15), .16, 1.25, CELL_GLASS, CRYSTAL, 10)
                cylinder(p, (x_ - .5 + i * .5, -.5 + j * 1.0, 1.4), .07, .8, tone(GLOW_FORCED, .35), GLOW, 6)
    p.add(np.array([(-4.4, -1.3, 2.6), (-.6, -1.3, 2.6), (-.6, 1.3, 2.62), (-4.4, 1.3, 2.62)]), [[0, 1, 2, 3], [3, 2, 1, 0]], CANVAS, CLOTH, False)
    p.add(np.array([(-4.4, -1.3, 2.6), (-.6, -1.3, 2.6), (-.9, -1.32, 1.4), (-4.2, -1.32, 1.6)]), [[0, 1, 2, 3], [3, 2, 1, 0]], CANVAS, CLOTH, False)
    return sdone(p, 11008, dust=.9, amount=.24)


def pole():
    """SM_DN_Pole: a telegraph pole, 9 m, a crossarm with four glass insulators. Base pivot."""
    p = Part('SM_DN_Pole', (WOOD, CRYSTAL))
    cylinder(p, (0, 0, 0), .14, 9.0, TIMBER, WOOD, 10, r2=.11)
    bar(p, (0, -.9, 8.4), (0, .9, 8.4), .12, .1, WOOD, TIMBER_DARK)
    for y_ in (-.75, -.3, .3, .75):
        cylinder(p, (0, y_, 8.46), .05, .14, (.2, .35, .3), CRYSTAL, 8)
    return sdone(p, 11009, dust=.6, amount=.2)


def sign():
    """SM_DN_Sign: a blank board on two posts (the game writes nothing on its world). Base pivot."""
    p = Part('SM_DN_Sign', (WOOD, ENAMEL))
    for s in (-1, 1):
        cylinder(p, (0, s * 1.2, 0), .07, 2.6, TIMBER_DARK, WOOD, 8)
    gbox(p, (-.05, -1.5, 1.4), (.05, 1.5, 2.5), ENAMEL, PAINT_WHITE, 1.0, .02)
    return sdone(p, 11010, dust=.5, amount=.3)


# ---------------------------------------------------------------- the Rent

def road_deck():
    """SM_DN_RoadDeck: the Salt Road's span across the Rent as Reweave knits it: a concrete deck 30 m long (x) and 9 m
    wide, 0.8 m deep, two girders under it, a steel parapet along each side, the road's asphalt on top. Pivot: the
    deck's top centre."""
    rng = _rng(11011)
    p = Part('SM_DN_RoadDeck', (STONE, ALLOY, ROCK))
    gbox(p, (-15.0, -4.5, -.8), (15.0, 4.5, 0.0), STONE, CONCRETE, 2.0, .04)
    gbox(p, (-15.0, -3.4, -.02), (15.0, 3.4, .0), ROCK, (.08, .075, .07), 3.0, .0)
    for s in (-1, 1):
        gbox(p, (-15.0, s * 2.6 - .5, -2.0), (15.0, s * 2.6 + .5, -.8), STONE, CONCRETE_DARK, 2.0, .04)
        gbox(p, (-15.0, s * 4.5 - (.3 if s > 0 else 0.0), 0.0), (15.0, s * 4.5 + (.0 if s > 0 else .3), .3), STONE, CONCRETE_PALE, 2.0, .03)
        railing(p, (-15.0, s * 4.3, .3), (15.0, s * 4.3, .3), .8, vary(rng, STEEL, .05), ALLOY, 2.0, .03)
    return sdone(p, 11011, 'any', dust=.0, amount=.18)


def rail_wreck():
    """SM_DN_RailWreck: the rail bridge's truss where it fell into the Rent: 26 m of steel lattice lying broken across
    the bed, one end up the wall. Base pivot."""
    rng = _rng(11012)
    p = Part('SM_DN_RailWreck', (WOOD, CORRUGATED))
    pitch = math.radians(18.0)
    for k in range(2):
        x0, x1 = (-13.0, 0.0) if k == 0 else (.6, 13.0)
        tilt = pitch if k == 0 else -.05
        for s in (-1, 1):
            a = arr((x0, s * 2.0, 0.0 if k else (x1 - x0) * math.tan(tilt)))
            b = arr((x1, s * 2.0, 0.0))
            top = arr((0, 0, 3.2))
            strut(p, a, b, .12, vary(rng, RUST, .08), CORRUGATED, 6)
            strut(p, a + top, b + top, .12, vary(rng, RUST, .08), CORRUGATED, 6)
            n = 5
            for i in range(n + 1):
                q = a + (b - a) * i / n
                strut(p, q, q + top, .07, RUST_PALE, CORRUGATED, 6)
                if i < n:
                    strut(p, q, a + (b - a) * (i + 1) / n + top, .06, RUST_PALE, CORRUGATED, 6)
        for i in range(8):
            q = arr((x0 + (x1 - x0) * (i + .5) / 8, 0.0, 0.0))
            gbox(p, q - arr((.15, 2.2, -.05)), q + arr((.15, 2.2, .25)), WOOD, TIMBER_DARK, 1.0, .02)
    return sdone(p, 11012, dust=.5, amount=.3)


# ---------------------------------------------------------------- the White Pan and the Pan Draw

def _pier_part(p, rng, x0, x1, deck_z, pile_depth, w=4.0):
    gbox(p, (x0, -w / 2, deck_z - .25), (x1, w / 2, deck_z), WOOD, vary(rng, TIMBER, .05), .3, .01)
    n = int((x1 - x0) / .32)
    for k in range(n):
        x_ = x0 + (k + .5) * (x1 - x0) / n
        bar(p, (x_, -w / 2, deck_z + .005), (x_, w / 2, deck_z + .005), .26, .02, WOOD, vary(rng, TIMBER, .1))
    for x_ in np.arange(x0 + 1.0, x1, 3.0):
        for s in (-1, 1):
            cylinder(p, (x_, s * (w / 2 - .2), deck_z - pile_depth), .16, pile_depth - .1, vary(rng, TIMBER_DARK, .08), WOOD, 8)
        strut(p, (x_, -w / 2 + .2, deck_z - .6), (x_, w / 2 - .2, deck_z - pile_depth * .55), .06, TIMBER_DARK, WOOD, 5)
    for s in (-1, 1):
        railing(p, (x0, s * (w / 2 - .1), deck_z), (x1, s * (w / 2 - .1), deck_z), 1.0, vary(rng, TIMBER, .06), WOOD, 3.0, .045)


def pier():
    """SM_DN_Pier: a 12 m section of the lake's old pier (x along it), 4 m wide: planks on timber piles, railings; the
    deck's top at z 3.0 over the piles' feet. Base pivot."""
    rng = _rng(11013)
    p = Part('SM_DN_Pier', (WOOD,))
    _pier_part(p, rng, -6.0, 6.0, plan.PIER_UP, plan.PIER_UP)
    return sdone(p, 11013, dust=.6, amount=.25)


def pier_span():
    """SM_DN_PierSpan: the pier's span over the sinkhole as it stood when the lake was here (Trace Reading shows it):
    16 m long, its piles reaching 15 m down to the old lake bed. Pivot: the deck's top centre."""
    rng = _rng(11014)
    p = Part('SM_DN_PierSpan', (WOOD,))
    _pier_part(p, rng, -8.0, 8.0, 0.0, plan.SINK_DEPTH + plan.PIER_UP)
    return sdone(p, 11014, 'any', dust=.0, amount=.2)


def caisson():
    """SM_DN_Caisson: the Pan Draw's concrete caisson in the sinkhole: a drum 6 m in radius standing 15 m from the
    sinkhole's floor to its deck (which is level with the pier), a railing round the deck with a gap toward +y (the
    pier), a ladder down its side. Base pivot."""
    rng = _rng(11015)
    p = Part('SM_DN_Caisson', (STONE, ALLOY, ENAMEL))
    hgt = plan.SINK_DEPTH + plan.PIER_UP
    rings = 8
    for k in range(rings):
        z0, z1 = hgt * k / rings, hgt * (k + 1) / rings
        cylinder(p, (0, 0, z0), plan.DRAW_HEAD_R - .02 * (k % 2), z1 - z0, vary(rng, CONCRETE, .05), STONE, 32)
    cylinder(p, (0, 0, hgt - .2), plan.DRAW_HEAD_R + .25, .2, CONCRETE_PALE, STONE, 32)
    for k in range(30):
        a = math.tau * (k + .5) / 30
        if abs(((math.degrees(a) - 90.0) + 180) % 360 - 180) < 14:
            continue
        a2 = math.tau * (k + 1.5) / 30
        q0 = (math.cos(a) * (plan.DRAW_HEAD_R + .05), math.sin(a) * (plan.DRAW_HEAD_R + .05), hgt)
        q1 = (math.cos(a2) * (plan.DRAW_HEAD_R + .05), math.sin(a2) * (plan.DRAW_HEAD_R + .05), hgt)
        if abs(((math.degrees(a2) - 90.0) + 180) % 360 - 180) < 14:
            continue
        railing(p, q0, q1, 1.05, STEEL, ALLOY, 2.0, .025)
    a = math.radians(225.0)
    for k in range(int(hgt / .3)):
        z = .3 + k * .3
        q = arr((math.cos(a) * (plan.DRAW_HEAD_R + .15), math.sin(a) * (plan.DRAW_HEAD_R + .15), z))
        side = arr((-math.sin(a), math.cos(a), 0)) * .25
        strut(p, q - side, q + side, .02, STEEL, ALLOY)
    for s in (-1, 1):
        side = arr((-math.sin(a), math.cos(a), 0)) * .25 * s
        strut(p, arr((math.cos(a) * (plan.DRAW_HEAD_R + .15), math.sin(a) * (plan.DRAW_HEAD_R + .15), 0)) + side,
              arr((math.cos(a) * (plan.DRAW_HEAD_R + .15), math.sin(a) * (plan.DRAW_HEAD_R + .15), hgt + 1.0)) + side, .03, STEEL)
    bar(p, (math.cos(a) * 6.0, math.sin(a) * 6.0, hgt * .5), (math.cos(a) * 6.0, math.sin(a) * 6.0, hgt * .5 + 1.0), .8, .03, ENAMEL, STRIPE_AMBER)
    return sdone(p, 11015, dust=2.0, amount=.25)


def draw_head():
    """SM_DN_DrawHead: one of the Kiln's Draws: the bore's flanged head coming up through a steel deck, a pump motor in
    the company's ochre, an A-frame derrick over it with its sheave, the forced Divinity glowing magenta down the
    bore's throat, and the pipe to the Kiln leaving along -y. About 8 x 8 m, 9 m tall. Base pivot."""
    rng = _rng(11016)
    p = Part('SM_DN_DrawHead', (ALLOY, ENAMEL, STONE, GLOW, ELECTRUM))
    gbox(p, (-4.0, -4.0, 0.0), (4.0, 4.0, .35), STONE, CONCRETE, 1.2, .03)
    cylinder(p, (0, 0, .35), 1.15, 1.4, STEEL_DARK, ALLOY, 24)
    cylinder(p, (0, 0, 1.75), 1.45, .22, STEEL, ALLOY, 24)
    for k in range(16):
        a = math.tau * k / 16
        cylinder(p, (math.cos(a) * 1.32, math.sin(a) * 1.32, 1.97), .05, .1, BRASS, ELECTRUM, 6)
    cylinder(p, (0, 0, 1.97), .7, .02, tone(GLOW_FORCED, .9), GLOW, 20)
    cylinder(p, (0, 0, 1.97), .95, .7, STEEL_DARK, ALLOY, 20, r2=.8)
    bevel_box(p, (2.2, 0, 1.4), (1.1, .9, 1.05), vary(rng, PAINT_OCHRE, .05), ENAMEL, .06)
    for k in range(7):
        bar(p, (3.31, -.7 + k * .23, .7), (3.31, -.7 + k * .23, 2.1), .03, .03, ENAMEL, tone(PAINT_OCHRE, .7))
    cylinder(p, (2.2, 0, 2.45), .35, .4, STEEL_DARK, ALLOY, 12)
    tube(p, [(1.1, 0, 1.4), (.6, 0, 2.3)], .18, STEEL, ALLOY, 10, True, False)
    for sx in (-1, 1):
        strut(p, (sx * 2.8, -2.8, .35), (0, 0, 8.6), .14, STEEL, ALLOY, 8)
        strut(p, (sx * 2.8, 2.8, .35), (0, 0, 8.6), .14, STEEL, ALLOY, 8)
        strut(p, (sx * 2.0, -2.0, 3.0), (sx * 2.0, 2.0, 3.0), .06, STEEL_DARK, ALLOY, 6)
    torus(p, (0, 0, 8.4), .55, .08, STEEL_DARK, ALLOY, 20, 6, 'x')
    tube(p, [(0, 0, 8.0), (0, 0, 2.7)], .03, STEEL_DARK, ALLOY, 4, True, False)
    tube(p, [(0, -1.2, 1.0), (0, -3.2, 1.0), (0, -4.6, .5)], .35, STEEL, ALLOY, 12, True, False)
    cylinder(p, (0, -3.0, .35), .45, .3, CONCRETE_DARK, STONE, 10)
    for k in range(3):
        bar(p, (-.45 + k * .45, -1.6, 1.38), (-.45 + k * .45, -2.9, 1.38), .06, .02, ENAMEL, STRIPE_AMBER)
    blob(p, (2.2, .92, 2.2), (.08, .05, .08), GLOW_AMBER, GLOW, 1, .02, 7)
    return sdone(p, 11016, dust=1.0, amount=.22)


def valve():
    """SM_DN_Valve: a Draw's main valve: a red hand wheel 1.3 m across on a stand with its flange (BP_Switch wears it;
    struck, it closes). Its wheel faces +x. Base pivot."""
    p = Part('SM_DN_Valve', (ALLOY, ENAMEL, ELECTRUM))
    cylinder(p, (0, 0, 0), .32, .18, STEEL_DARK, ALLOY, 14)
    cylinder(p, (0, 0, .18), .14, 1.0, STEEL, ALLOY, 12)
    s0 = len(p.v)
    torus(p, (0, 0, 0), .62, .05, PAINT_RED, ENAMEL, 28, 8)
    for k in range(5):
        a = math.tau * k / 5
        strut(p, (0, 0, 0), (math.cos(a) * .6, math.sin(a) * .6, 0), .03, PAINT_RED, ENAMEL, 5)
    cylinder(p, (0, 0, -.06), .1, .12, BRASS, ELECTRUM, 10)
    v = np.asarray(p.v[s0:], np.float64)
    p.v[s0:] = (np.stack([v[:, 2], v[:, 1], -v[:, 0]], 1) + arr((.2, 0, 1.25))).tolist()
    tube(p, [(0, 0, 1.18), (.2, 0, 1.25)], .07, STEEL, ALLOY, 8, True, False)
    return sdone(p, 11017, dust=.4, amount=.15)


# ---------------------------------------------------------------- the quarry

def quarry_stair():
    """SM_DN_QuarryStair: the conveyor's service stair from the quarry's rim down to its second bench (12 m), as
    Reweave knits it: a steel stair of open treads 1.6 m wide running 17 m along -x at 35 degrees, a landing at each
    end, stringers and handrails, on three trestles. Pivot: its top landing's middle at the rim (it descends along -x)."""
    rng = _rng(11018)
    p = Part('SM_DN_QuarryStair', (ALLOY, ENAMEL))
    drop, run = 2 * plan.BENCH, 17.0
    gbox(p, (0.0, -1.0, -.15), (2.4, 1.0, 0.0), ALLOY, STEEL, .6, .02)
    gbox(p, (-run - 2.4, -1.0, -drop - .15), (-run, 1.0, -drop), ALLOY, STEEL, .6, .02)
    steps = int(drop / .2)
    for k in range(steps):
        x_ = -run * (k + .5) / steps
        z_ = -drop * (k + 1) / steps
        gbox(p, (x_ - run / steps * .55, -.8, z_ - .04), (x_ + run / steps * .55, .8, z_), ALLOY, vary(rng, STEEL, .05), .5, .01)
    for s in (-1, 1):
        bar(p, (0.0, s * .85, -.2), (-run, s * .85, -drop - .2), .12, .3, ENAMEL, PAINT_OCHRE, up=Z)
        railing(p, (0.0, s * .9, 0.0), (-run, s * .9, -drop), 1.0, STEEL, ALLOY, 1.8, .025)
        railing(p, (2.4, s * .95, 0.0), (0.0, s * .95, 0.0), 1.0, STEEL, ALLOY, 1.2, .025)
        railing(p, (-run, s * .95, -drop), (-run - 2.4, s * .95, -drop), 1.0, STEEL, ALLOY, 1.2, .025)
    for t in (.3, .62):
        x_, z_ = -run * t, -drop * t
        for s in (-1, 1):
            strut(p, (x_, s * .8, z_ - .3), (x_ + .3, s * 1.4, -drop - .2), .07, STEEL_DARK, ALLOY, 6)
    return sdone(p, 11018, 'any', dust=.0, amount=.2)


def conveyor():
    """SM_DN_Conveyor: the quarry's inclined conveyor, idle: a box truss 64 m long with its belt, rollers and a walkway,
    falling from the rim (its top at the origin) along -x to the floor 24 m down, on trestles of falling height. Pivot
    at its top end."""
    rng = _rng(11019)
    p = Part('SM_DN_Conveyor', (ALLOY, ENAMEL))
    length, drop = 64.0, plan.BENCH * plan.BENCHES
    a, b = arr((0, 0, 0)), arr((-length * math.cos(math.atan2(drop, length)), 0, -drop))
    d = b - a
    n = 16
    for s in (-1, 1):
        for zz in (0.0, 1.4):
            strut(p, a + arr((0, s * .8, zz)), b + arr((0, s * .8, zz)), .06, vary(rng, PAINT_OCHRE, .04), ENAMEL, 6)
        for i in range(n + 1):
            q = a + d * i / n
            strut(p, q + arr((0, s * .8, 0)), q + arr((0, s * .8, 1.4)), .04, STEEL, ALLOY, 5)
            if i < n:
                strut(p, q + arr((0, s * .8, 0)), a + d * (i + 1) / n + arr((0, s * .8, 1.4)), .035, STEEL, ALLOY, 5)
    for i in range(n * 2):
        q = a + d * (i + .5) / (n * 2)
        tube(p, [q + arr((0, -.55, .65)), q + arr((0, .55, .65))], .06, STEEL_DARK, ALLOY, 6, True, False)
    p.add(np.array([a + arr((0, -.55, .72)), b + arr((0, -.55, .72)), b + arr((0, .55, .72)), a + arr((0, .55, .72))]), [[0, 3, 2, 1], [0, 1, 2, 3]],
          RUBBER, ALLOY, False)
    for t in (.15, .35, .55, .75, .92):
        q = a + d * t
        for s in (-1, 1):
            strut(p, q + arr((0, s * .8, 0)), arr((q[0], s * 1.6, -drop - .1)), .1, STEEL, ALLOY, 6)
        strut(p, arr((q[0], -1.6, -drop * .5 + q[2] * .5)), arr((q[0], 1.6, -drop * .5 + q[2] * .5)), .05, STEEL_DARK, ALLOY, 5)
    return sdone(p, 11019, 'any', dust=.0, amount=.2)


# ---------------------------------------------------------------- the rail yard

def rail():
    """SM_DN_Rail: 12 m of track along x: two rails on timber sleepers over a bed of ballast. Base pivot."""
    rng = _rng(11020)
    p = Part('SM_DN_Rail', (ALLOY, WOOD, ROCK))
    gbox(p, (-6.0, -1.6, 0.0), (6.0, 1.6, .12), ROCK, (.16, .13, .11), 2.0, .04)
    for k in range(20):
        x_ = -5.7 + k * .6
        gbox(p, (x_ - .12, -1.3, .12), (x_ + .12, 1.3, .27), WOOD, vary(rng, TIMBER_DARK, .12), .6, .01)
    for s in (-1, 1):
        gbox(p, (-6.0, s * .72 - .04, .27), (6.0, s * .72 + .04, .43), ALLOY, vary(rng, RUST_PALE, .1), 2.0, .005)
        gbox(p, (-6.0, s * .72 - .03, .43), (6.0, s * .72 + .03, .45), ALLOY, STEEL, 2.0, .003)
    return sdone(p, 11020, dust=.2, amount=.2)


def wagon():
    """SM_DN_Wagon: a cell wagon: a flat wagon 12 m long on two bogies, ochre ends, racks of glass cells under a canvas
    roof, the cells glowing faintly with forced Divinity. Base pivot."""
    rng = _rng(11021)
    p = Part('SM_DN_Wagon', (ALLOY, ENAMEL, CRYSTAL, GLOW, CLOTH))
    for x_ in (-4.4, 4.4):
        gbox(p, (x_ - 1.2, -1.0, .45), (x_ + 1.2, 1.0, .9), ALLOY, STEEL_DARK, .6, .02)
        for dx in (-.8, .8):
            for s in (-1, 1):
                s0 = len(p.v)
                cylinder(p, (0, 0, -.06), .42, .12, STEEL_DARK, ALLOY, 14)
                v = np.asarray(p.v[s0:], np.float64)
                p.v[s0:] = (np.stack([v[:, 0], v[:, 2], v[:, 1]], 1) + arr((x_ + dx, s * .72, .45))).tolist()
    gbox(p, (-6.0, -1.4, .9), (6.0, 1.4, 1.2), ALLOY, vary(rng, STEEL, .04), 1.0, .02)
    for x_ in (-6.0, 5.85):
        gbox(p, (x_, -1.4, 1.2), (x_ + .15, 1.4, 3.2), ENAMEL, vary(rng, PAINT_OCHRE, .05), 1.0, .03)
    for k in range(5):
        x0 = -5.4 + k * 2.2
        gbox(p, (x0, -1.2, 1.2), (x0 + 1.8, 1.2, 1.3), ALLOY, STEEL_DARK, .6, .01)
        for i in range(3):
            for j in range(4):
                cylinder(p, (x0 + .35 + i * .55, -.9 + j * .6, 1.3), .2, 1.4, CELL_GLASS, CRYSTAL, 10)
                cylinder(p, (x0 + .35 + i * .55, -.9 + j * .6, 1.5), .09, 1.0, tone(GLOW_FORCED, .3), GLOW, 6)
    for s in (-1, 1):
        strut(p, (-5.85, s * 1.3, 3.2), (5.85, s * 1.3, 3.2), .05, STEEL, ALLOY, 6)
    p.add(np.array([(-5.9, -1.4, 3.2), (5.9, -1.4, 3.2), (5.9, 1.4, 3.35), (-5.9, 1.4, 3.35)]), [[0, 1, 2, 3], [3, 2, 1, 0]], CANVAS, CLOTH, False)
    return sdone(p, 11021, dust=.9, amount=.2)


def shed():
    """SM_DN_Shed: the yard's cell shed: 40 m long (x) and 14 wide, 9 tall to its ridge: a steel portal frame, corrugated
    walls along both long sides with a row of skylights in the roof, both ends open (the Kiln Guard latticed them;
    BP_AbilitySocket stands there); inside a concrete floor with the Yard Draw's pit in the middle and the siding's
    track along +y. Base pivot."""
    rng = _rng(11022)
    p = Part('SM_DN_Shed', (CORRUGATED, STONE, CRYSTAL, ENAMEL))
    L, W, eave, ridge = 40.0, 14.0, 6.6, 9.0
    gbox(p, (-L / 2, -W / 2, 0.0), (L / 2, W / 2, .2), STONE, CONCRETE, 2.0, .03)
    for k in range(9):
        x_ = -L / 2 + k * L / 8
        for s in (-1, 1):
            bevel_box(p, (x_, s * (W / 2 - .2), eave / 2 + .2), (.18, .18, eave / 2), vary(rng, PAINT_OCHRE, .04), ENAMEL, .02)
            strut(p, (x_, s * (W / 2 - .2), eave + .2), (x_, 0.0, ridge), .16, PAINT_OCHRE, ENAMEL, 6)
    for s in (-1, 1):
        for k in range(8):
            x0, x1 = -L / 2 + k * L / 8 + .2, -L / 2 + (k + 1) * L / 8 - .2
            p.add(np.array([(x0, s * W / 2, .2), (x1, s * W / 2, .2), (x1, s * W / 2, eave + .2), (x0, s * W / 2, eave + .2)]),
                  [[0, 1, 2, 3] if s < 0 else [3, 2, 1, 0], [3, 2, 1, 0] if s < 0 else [0, 1, 2, 3]], vary(rng, RUST_PALE, .1), CORRUGATED, False)
            for j in range(int((x1 - x0) / .25)):
                xx = x0 + j * .25
                strut(p, (xx, s * (W / 2 + .02), .2), (xx, s * (W / 2 + .02), eave + .2), .014, tone(RUST_PALE, .85), CORRUGATED, 4)
        a, b = (-L / 2 - .3, s * (W / 2 + .4), eave), (L / 2 + .3, s * (W / 2 + .4), eave)
        c, d = (L / 2 + .3, 0.0, ridge + .1), (-L / 2 - .3, 0.0, ridge + .1)
        roof = np.array([a, b, c, d]) if s < 0 else np.array([b, a, d, c])
        p.add(roof, [[0, 1, 2, 3], [3, 2, 1, 0]], vary(rng, RUST_PALE, .06), CORRUGATED, False)
        for k in range(8):
            x0 = -L / 2 + k * L / 8 + 1.5
            q = np.array([(x0, s * W * .22, ridge - (ridge - eave) * .44 + .06), (x0 + 2.0, s * W * .22, ridge - (ridge - eave) * .44 + .06),
                          (x0 + 2.0, s * W * .1, ridge - (ridge - eave) * .2 + .06), (x0, s * W * .1, ridge - (ridge - eave) * .2 + .06)])
            p.add(q if s < 0 else q[::-1], [[0, 1, 2, 3]], GLASS, CRYSTAL, False)
    gbox(p, (-3.0, -3.0, .0), (3.0, 3.0, .25), STONE, CONCRETE_DARK, 1.0, .03)
    return sdone(p, 11022, dust=1.5, amount=.2)


def well():
    """SM_DN_Well: the old well, from before the Kiln: a drum of dressed stone 3 m across, an iron grate over it, a
    timber windlass. The Yard Draw's flow goes back down it (BP_LinkNode's socket stands over it). Base pivot."""
    rng = _rng(11023)
    p = Part('SM_DN_Well', (STONE, WOOD, ALLOY))
    for k in range(12):
        a0, a1 = math.tau * k / 12, math.tau * (k + 1) / 12
        for z0 in (0.0, .4, .8):
            off = .5 * (int(z0 / .4) % 2)
            b0, b1 = a0 + off * (a1 - a0), a1 + off * (a1 - a0)
            ring_in = [(math.cos(b0) * 1.2, math.sin(b0) * 1.2), (math.cos(b1) * 1.2, math.sin(b1) * 1.2)]
            ring_out = [(math.cos(b0) * 1.55, math.sin(b0) * 1.55), (math.cos(b1) * 1.55, math.sin(b1) * 1.55)]
            pts = np.array([(*ring_out[0], z0), (*ring_out[1], z0), (*ring_out[1], z0 + .38), (*ring_out[0], z0 + .38),
                            (*ring_in[0], z0), (*ring_in[1], z0), (*ring_in[1], z0 + .38), (*ring_in[0], z0 + .38)])
            p.add(pts, [[0, 1, 2, 3], [5, 4, 7, 6], [3, 2, 6, 7], [1, 5, 6, 2], [4, 0, 3, 7]], vary(rng, SANDSTONE_PALE, .1), STONE, False)
    for k in range(7):
        y_ = -1.1 + k * .37
        strut(p, (-1.2, y_, 1.2), (1.2, y_, 1.2), .03, STEEL_DARK, ALLOY, 5)
    for s in (-1, 1):
        bevel_box(p, (0, s * 1.4, 1.8), (.09, .09, .8), TIMBER, WOOD, .015)
    tube(p, [(0, -1.45, 2.4), (0, 1.45, 2.4)], .12, TIMBER_DARK, WOOD, 10, True, False)
    return sdone(p, 11023, dust=.5, amount=.2)


# ---------------------------------------------------------------- the Boathouse and the shore

def boathouse():
    """SM_DN_Boathouse: the lake's old boathouse on its slip: a timber house 16 m long (x) and 10 wide on piles, its
    paint faded to grey-blue, a slipway falling from its doors (on -y, toward the lake) to the salt, a gallery round it.
    Its doors stand shut until the lake's record is read (the scenario's door, BP_Requirement). Base pivot."""
    rng = _rng(11024)
    p = Part('SM_DN_Boathouse', (WOOD, ENAMEL, CORRUGATED))
    L, W = 16.0, 10.0
    for x_ in np.arange(-L / 2 + .5, L / 2, 3.0):
        for y_ in (-W / 2 + .3, 0.0, W / 2 - .3):
            cylinder(p, (x_, y_, 0.0), .18, 1.2, TIMBER_DARK, WOOD, 8)
    gbox(p, (-L / 2, -W / 2, 1.2), (L / 2, W / 2, 1.4), WOOD, TIMBER, .4, .01)
    paint = (.24, .30, .34)
    for s in (-1, 1):
        for k in range(int(L / .3)):
            x0 = -L / 2 + k * .3
            gbox(p, (x0, s * W / 2 - .06, 1.4), (x0 + .28, s * W / 2 + .06, 5.2), ENAMEL, vary(rng, paint, .12), 1.0, .006)
    for s in (-1, 1):
        for k in range(int(W / .3)):
            y0 = -W / 2 + k * .3
            if s < 0 and -3.0 < y0 < 2.8:
                continue
            gbox(p, (s * L / 2 - .06, y0, 1.4), (s * L / 2 + .06, y0 + .28, 5.2), ENAMEL, vary(rng, paint, .12), 1.0, .006)
    gable_roof(p, (0, 0, 5.2), L, W, 2.2, vary(rng, RUST_PALE, .05), CORRUGATED, .45, .08, 0.0)
    gbox(p, (-L / 2 - .1, -3.1, 4.6), (-L / 2 + .1, 2.9, 4.8), WOOD, TIMBER_DARK, 1.0, .02)     # the doors' lintel (SM_DN_BoatDoor fills the way in)
    for k in range(10):
        x_ = -L / 2 - 1.0 - k * 1.2
        gbox(p, (x_ - .6, -3.0, 1.2 - k * .12), (x_ + .6, 3.0, 1.35 - k * .12), WOOD, vary(rng, TIMBER, .1), .4, .01)
    railing(p, (-L / 2, W / 2 + .5, 1.4), (L / 2, W / 2 + .5, 1.4), 1.0, TIMBER, WOOD, 2.0, .04)
    gbox(p, (-L / 2, W / 2, 1.2), (L / 2, W / 2 + .8, 1.4), WOOD, TIMBER, .4, .01)
    return sdone(p, 11024, dust=1.0, amount=.25)


def boat_door():
    """SM_DN_BoatDoor: the boathouse's doors, shut since the water went: two plank leaves filling its way in (5.8 m wide,
    3.2 tall, on the -x end), their paint gone. Tag ArdentLake: the director takes them away once the lake's record is
    read. Base pivot (placed at the doorway's foot, 1.4 m up on the boathouse's floor)."""
    rng = _rng(11034)
    p = Part('SM_DN_BoatDoor', (WOOD, ALLOY))
    for s_ in (-1, 1):
        y0, y1 = (0.02, 2.9) if s_ > 0 else (-2.9, -.02)
        for k in range(int((y1 - y0) / .3)):
            gbox(p, (-.06, y0 + k * .3, 0.0), (.06, y0 + k * .3 + .28, 3.2), WOOD, vary(rng, (.20, .24, .26), .15), 1.0, .006)
        for z in (.4, 2.8):
            bar(p, (.07, y0 + .1, z), (.07, y1 - .1, z), .16, .04, WOOD, TIMBER_DARK)
    bar(p, (.08, -.25, 1.5), (.08, .25, 1.5), .06, .06, ALLOY, STEEL_DARK)
    return sdone(p, 11034, dust=.4, amount=.2)


def boat():
    """SM_DN_Boat: a rowing boat left on the salt when the lake went, its paint flaking, 4.4 m long. Base pivot."""
    rng = _rng(11025)
    p = Part('SM_DN_Boat', (WOOD, ENAMEL))
    rings = []
    for k in range(13):
        t = k / 12
        x = -2.2 + 4.4 * t
        w = .78 * math.sin(math.pi * min(1.0, .15 + t * .95)) ** .6
        h = .55 + .12 * (abs(t - .5) * 2) ** 2
        ring = [(x, -w * c, -h * (1 - abs(c)) ** .5) for c in np.linspace(-1, 1, 9)]
        rings.append([(r[0], r[1], r[2] + .6) for r in ring])
    rings = arr(rings)
    m, n, _ = rings.shape
    faces = [[i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1] for i in range(m - 1) for j in range(n - 1)]
    p.add(rings.reshape(-1, 3), faces + [f[::-1] for f in faces], vary(rng, (.30, .34, .30), .1), ENAMEL, True)
    for k in range(3):
        x_ = -1.0 + k * 1.0
        bar(p, (x_, -.7, .5), (x_, .7, .5), .22, .04, WOOD, TIMBER)
    return sdone(p, 11025, dust=.4, amount=.3)


# ---------------------------------------------------------------- items and props

def barricade():
    """SM_DN_Barricade: one of the Kiln Guard's barricades, 8 m along y, 1 m deep, 3.6 m tall: two steel posts on
    footings, amber armour panels between three rails, black hazard chevrons along the top, a dim amber lamp on each
    post (BP_SettleBarrier wears it; Settle dissolves it). Base pivot."""
    rng = _rng(11026)
    p = Part('SM_DN_Barricade', (ENAMEL, ALLOY, GLOW, STONE))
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
            for sx in (-1, 1):
                bevel_box(p, (sx * .06, y0 + .6, (z0 + z1) / 2), (.05, .57, (z1 - z0) / 2), vary(rng, STRIPE_AMBER, .06), ENAMEL, .015)
    for k in range(12):
        y0 = -3.6 + k * .6
        for sx in (-1, 1):
            pts = [(sx * .125, y0, 3.2), (sx * .125, y0 + .3, 3.2), (sx * .125, y0 + .6, 3.6), (sx * .125, y0 + .3, 3.6)]
            p.add(np.array(pts), [[0, 1, 2, 3] if sx > 0 else [3, 2, 1, 0]], HAZARD_BLACK, ENAMEL, False)
    bevel_box(p, (0, 0, 3.4), (.11, 3.7, .2), vary(rng, STRIPE_AMBER, .04), ENAMEL, .015)
    return sdone(p, 11026, dust=1.0)


def cell():
    """SM_DN_Cell: one of the Kiln's cells: a glass cylinder 0.7 m tall in a steel cage, a crystal of forced Divinity
    glowing magenta inside. Centre pivot."""
    p = Part('SM_DN_Cell', (ALLOY, CRYSTAL, GLOW))
    cylinder(p, (0, 0, -.35), .17, .7, CELL_GLASS, CRYSTAL, 14)
    gem(p, (0, 0, 0), .07, .22, GLOW, GLOW_FORCED, Z, 6)
    for z in (-.36, .32):
        cylinder(p, (0, 0, z), .2, .05, STEEL, ALLOY, 14)
    for k in range(4):
        a = math.tau * k / 4 + .4
        strut(p, (math.cos(a) * .19, math.sin(a) * .19, -.33), (math.cos(a) * .19, math.sin(a) * .19, .33), .015, STEEL)
    return sdone(p, 11027, 'centre')


def cell_rack():
    """SM_DN_CellRack: a steel rack of cells, three shelves of eight, 3 m long, 2.2 tall. Base pivot."""
    rng = _rng(11028)
    p = Part('SM_DN_CellRack', (ALLOY, CRYSTAL, GLOW))
    for s in (-1, 1):
        for t in (-1, 1):
            strut(p, (s * 1.5, t * .4, 0), (s * 1.5, t * .4, 2.2), .03, STEEL_DARK)
    for z in (.1, .8, 1.5):
        gbox(p, (-1.5, -.42, z), (1.5, .42, z + .05), ALLOY, STEEL, .8, .01)
        for i in range(8):
            for j in range(2):
                if rng.uniform() < .12:
                    continue
                cylinder(p, (-1.3 + i * .37, -.2 + j * .4, z + .05), .13, .55, CELL_GLASS, CRYSTAL, 8)
                cylinder(p, (-1.3 + i * .37, -.2 + j * .4, z + .15), .05, .35, tone(GLOW_FORCED, .3), GLOW, 5)
    return sdone(p, 11028, dust=.5, amount=.15)


def cache():
    """SM_DN_Cache: a company supply locker, 1 m by 0.7 m, 1.1 m tall, ochre with a steel lid. Base pivot."""
    rng = _rng(11029)
    p = Part('SM_DN_Cache', (ENAMEL, ALLOY))
    bevel_box(p, (0, 0, .5), (.5, .35, .5), vary(rng, PAINT_OCHRE, .03), ENAMEL, .03)
    bevel_box(p, (0, 0, 1.03), (.52, .37, .04), STEEL, ALLOY, .015)
    bar(p, (.51, -.25, .7), (.51, .25, .7), .06, .01, ENAMEL, STRIPE_AMBER, up=X)
    return sdone(p, 11029, dust=.5)


def heart():
    """SM_DN_Heart: the Crucible's Heart (a Health Augmentation): a cell grown huge in the Forge's heat, a crystal 0.9 m
    tall, white-gold at its core. Centre pivot."""
    p = Part('SM_DN_Heart', (CRYSTAL, GLOW, ALLOY))
    gem(p, (0, 0, 0), .26, .45, CRYSTAL, CELL_GLASS, Z, 8)
    gem(p, (0, 0, 0), .14, .32, GLOW, GLOW_DIVINE, Z, 6, turn_by=.3)
    torus(p, (0, 0, 0), .34, .03, STEEL, ALLOY, 24, 5)
    return sdone(p, 11030, 'centre')


def bell():
    """SM_DN_Bell: the regatta bell from the lake's old pier (a Health Augmentation in the Boathouse): bronze, 0.6 m, on
    a timber yoke. Centre pivot."""
    p = Part('SM_DN_Bell', (ELECTRUM, WOOD, GLOW))
    lathe(p, [(.30, .0), (.29, .05), (.22, .2), (.17, .42), (.14, .5), (.03, .52)], BRASS, ELECTRUM, 24)
    bar(p, (0, -.4, .55), (0, .4, .55), .1, .08, WOOD, TIMBER)
    blob(p, (0, 0, .08), (.06, .06, .06), GLOW_DIVINE, GLOW, 1, .02, 5)
    return sdone(p, 11031, 'centre')


def waybill():
    """SM_DN_Waybill: Tally's last waybill, in its tin case: a steel tube 0.5 m long with a brass cap. Centre pivot."""
    p = Part('SM_DN_Waybill', (ALLOY, ELECTRUM))
    s0 = len(p.v)
    cylinder(p, (0, 0, -.25), .06, .5, STEEL, ALLOY, 12)
    cylinder(p, (0, 0, .2), .065, .07, BRASS, ELECTRUM, 12)
    v = np.asarray(p.v[s0:], np.float64)
    p.v[s0:] = np.stack([v[:, 2], v[:, 1], v[:, 0]], 1).tolist()
    return sdone(p, 11032, 'centre')


def tent():
    """SM_DN_Tent: one of the Wise's tents: a ridge tent of pale canvas 4 m long on poles, guy lines to pegs, its front
    flap tied back. Front +x. Base pivot."""
    rng = _rng(11033)
    p = Part('SM_DN_Tent', (CLOTH, WOOD))
    L, W, Hh = 4.0, 3.0, 2.4
    canvas = vary(rng, CANVAS, .05)
    for s in (-1, 1):
        pts = np.array([(-L / 2, s * W / 2, 0.0), (L / 2, s * W / 2, 0.0), (L / 2, 0.0, Hh), (-L / 2, 0.0, Hh)])
        p.add(pts if s < 0 else pts[[1, 0, 3, 2]], [[0, 1, 2, 3], [3, 2, 1, 0]], canvas, CLOTH, False)
    p.add(np.array([(-L / 2, -W / 2, 0.0), (-L / 2, 0.0, Hh), (-L / 2, W / 2, 0.0)]), [[0, 1, 2], [2, 1, 0]], tone(canvas, .9), CLOTH, False)
    p.add(np.array([(L / 2, -W / 2, 0.0), (L / 2, -.4, 0.0), (L / 2, 0.0, Hh)]), [[0, 1, 2], [2, 1, 0]], tone(canvas, .9), CLOTH, False)
    for x_ in (-L / 2, L / 2):
        cylinder(p, (x_, 0, 0), .03, Hh + .2, TIMBER, WOOD, 6)
        for s in (-1, 1):
            tube(p, [(x_, 0, Hh), (x_ * 1.6, s * .8, 0.02)], .008, (.5, .45, .35), CLOTH, 4, True, False)
    return sdone(p, 11033, dust=.4, amount=.12)


MESHES = [house0, house1, house2, store, station, water_tower, tannoy, lorry, pole, sign, road_deck, rail_wreck, pier, pier_span, caisson,
          draw_head, valve, quarry_stair, conveyor, rail, wagon, shed, well, boathouse, boat_door, boat, barricade, cell, cell_rack, cache, heart, bell,
          waybill, tent]
CONTRACT = {
    'SM_DN_Barricade': {'size': (1.0, 8.0, 0), 'tol': .1},
    'SM_DN_RoadDeck': {'pivot': 'any', 'size': (30.0, 9.0, 0), 'tol': .05},
    'SM_DN_PierSpan': {'pivot': 'any', 'size': (16.0, 0, 0), 'tol': .05},
    'SM_DN_QuarryStair': {'pivot': 'any'},
    'SM_DN_Conveyor': {'pivot': 'any'},
    'SM_DN_Pier': {'size': (12.0, 0, 0), 'tol': .05},
    'SM_DN_Caisson': {'size': (0, 0, plan.SINK_DEPTH + plan.PIER_UP + 1.05), 'tol': .05},
    'SM_DN_Rail': {'size': (12.0, 0, 0), 'tol': .02},
    'SM_DN_Shed': {'size': (40.6, 14.8, 0), 'tol': .05},
    'SM_DN_Cell': {'pivot': 'centre'},
    'SM_DN_Heart': {'pivot': 'centre'},
    'SM_DN_Bell': {'pivot': 'centre'},
    'SM_DN_Waybill': {'pivot': 'centre'},
}
