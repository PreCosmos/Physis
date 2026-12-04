"""Fallow's own structures and props (level 13; Tools/fallow/README.md is the contract). The Mast, the Close and the
Assembly are mast.py's; plants are flora.py's; the Order's machines are the Grove's.

Here: the ruined city blocks, the tram and its masts, the Cut's pier, the Cipher's Repeaters, breakers, horns and
barricades, the Lido's footbridge and Rock, the Bowl's stair and band shell, the signal bridge, span and cabin, the
train shed, the Close's wall, gate and shutter, the Cipher itself, the Clockhouse's door and clock, the Adjutant's
Seal, the seed tin and kiosk, and the city's furniture (fountain, bench, bandstand, statue, planter, tram shelter,
cars, lamp).

Pure numpy through kit and Arche's masonry helpers (Tools/arche_meshes/structures.py, loaded by its path). Metres,
Unreal axes (x forward, y right, z up).
"""
import importlib.util as _util

from kit import *  # noqa: F401,F403
import physis_fallow_plan as plan

_spec = _util.spec_from_file_location('physis_arche_structures', ROOT / 'Tools/arche_meshes/structures.py')
_ast = _util.module_from_spec(_spec)
_spec.loader.exec_module(_ast)
for _name in ('arr', 'gquad', 'gbox', 'bar', 'loft', 'ngon', 'gem', 'unit'):
    globals()[_name] = getattr(_ast, _name)
X, Y, Z = np.eye(3)


def _rng(seed):
    return np.random.default_rng(seed)


def sdone(p, seed=0, pivot='base', centre_xy=False, dust=1.2, amount=.16):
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


def prune(p):
    """Drops declared slots no face uses (a builder with options declares them all)."""
    used = sorted(set(p.m))
    remap = {old: new for new, old in enumerate(used)}
    p.slots = type(p.slots)(p.slots[k] for k in used)
    p.m = [remap[k] for k in p.m]
    return p


def ivy(p, rng, a, b, n, r=.5, colour=None):
    """Ivy as leaf cushions strewn from a to b (CLOTH): the growth every made thing in Fallow wears."""
    a, b = arr(a), arr(b)
    for k in range(n):
        t = rng.uniform(0, 1)
        c = a + (b - a) * t + rng.normal(0, r * .5, 3)
        rr = r * rng.uniform(.5, 1.2)
        blob(p, tuple(c), (rr, rr, rr * .7), vary(rng, colour or (IVY if rng.uniform() < .6 else IVY_LIGHT), .15), CLOTH, 1, .3, int(rng.integers(0, 999)))


def moss(p, rng, lo, hi, n, r=.35):
    """Moss cushions lying on a ledge between lo and hi (CLOTH)."""
    for k in range(n):
        c = (rng.uniform(lo[0], hi[0]), rng.uniform(lo[1], hi[1]), lo[2])
        rr = r * rng.uniform(.5, 1.3)
        blob(p, c, (rr, rr, rr * .3), vary(rng, MOSS, .2), CLOTH, 1, .25, int(rng.integers(0, 999)))


def rubble(p, rng, c, r, n, colour=None):
    for k in range(n):
        a, d = rng.uniform(0, math.tau), r * math.sqrt(rng.uniform(0, 1))
        s = rng.uniform(.25, .8) * (1.2 - d / r * .6)
        blob(p, (c[0] + math.cos(a) * d, c[1] + math.sin(a) * d, c[2] + s * .45), (s, s * rng.uniform(.6, 1.0), s * .5), vary(rng, colour or CONCRETE, .12), STONE, 1, .35,
             int(rng.integers(0, 999)), smooth=False)


# ---------------------------------------------------------------- the city blocks

def _block(name, seed, depth, width, floors, fh, wall=BRICK, wall_slot=PLASTER, gone=(), crown=0, shops=False, core=True):
    """A city block: a concrete frame `depth` (x) by `width` (y), `floors` storeys of `fh`, front +x. Columns every bay,
    a slab at every floor, a spandrel and a window in every outer bay (most of the glass gone, some bays open to the
    dark inside), a solid back wall and stair core, a flat roof behind a parapet. `gone`: (bay i, bay j, from floor)
    cells whose slabs and walls have fallen (a collapsed corner, rebar and rubble left); `crown`: storeys at the top
    whose outer walls are gone (a broken crown: bare frame). Ivy up one corner, moss on the ledges."""
    rng = _rng(seed)
    p = Part(name, (STONE, PLASTER, CRYSTAL, ALLOY, RED, CLOTH, ROCK))
    nx, ny = max(2, int(round(depth / 4.5))), max(2, int(round(width / 4.5)))
    bx, by = depth / nx, width / ny
    x0, y0 = -depth / 2, -width / 2
    H = floors * fh
    fallen = lambda i, j, f: any(i == gi and j == gj and f >= gf for gi, gj, gf in gone)
    gbox(p, (x0 - .2, y0 - .2, 0.0), (-x0 + .2, -y0 + .2, .25), STONE, CONCRETE_DARK, 4.0, .04)
    # columns: the outer ring, and the inner grid where the building is open to the eye
    for i in range(nx + 1):
        for j in range(ny + 1):
            outer = i in (0, nx) or j in (0, ny)
            if not outer and (i + j) % 2:
                continue
            top = H
            cells_here = [(a, b) for a in (i - 1, i) for b in (j - 1, j) if 0 <= a < nx and 0 <= b < ny]
            for f in range(floors, 0, -1):
                if all(fallen(a, b, f - 1) for a, b in cells_here):
                    top = (f - 1) * fh + rng.uniform(.4, 1.6)
            x, y = x0 + i * bx, y0 + j * by
            w = .32 if outer else .26
            gbox(p, (x - w, y - w, .25), (x + w, y + w, top), STONE, vary(rng, CONCRETE, .06), 4.0, .03)
            if top < H - .1:
                for k in range(3):
                    strut(p, (x + rng.uniform(-.2, .2), y + rng.uniform(-.2, .2), top), (x + rng.uniform(-.5, .5), y + rng.uniform(-.5, .5), top + rng.uniform(.5, 1.3)),
                          .02, RUST_DARK, RED, 4)
    # slabs, cell by cell (a fallen cell leaves a hole, and a broken edge hanging)
    for f in range(1, floors + 1):
        z = f * fh
        for i in range(nx):
            for j in range(ny):
                if fallen(i, j, f - 1):
                    continue
                gbox(p, (x0 + i * bx, y0 + j * by, z - .3), (x0 + (i + 1) * bx, y0 + (j + 1) * by, z), STONE if f < floors else ROCK,
                     vary(rng, CONCRETE_DARK if f < floors else TAR, .08), 6.0, .0)
    # outer walls, bay by bay
    def bay(a, b, z, f, i, j, front):
        if fallen(i, j, f):
            return
        if f >= floors - crown:
            if rng.uniform() < .35:
                gbox(p, (min(a[0], b[0]) - .12, min(a[1], b[1]) - .12, z), (max(a[0], b[0]) + .12, max(a[1], b[1]) + .12, z + rng.uniform(.3, 1.4)), wall_slot,
                     vary(rng, wall, .1), 2.0, .03)
            return
        lo = (min(a[0], b[0]) - .12, min(a[1], b[1]) - .12)
        hi = (max(a[0], b[0]) + .12, max(a[1], b[1]) + .12)
        sill = 1.0 if not (shops and f == 0 and front) else .35
        gbox(p, (lo[0], lo[1], z), (hi[0], hi[1], z + sill), wall_slot, vary(rng, wall, .08), 2.0, .03)
        gbox(p, (lo[0], lo[1], z + fh - .9), (hi[0], hi[1], z + fh - .3), wall_slot, vary(rng, wall, .08), 2.0, .03)
        roll = rng.uniform()
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        along = arr((b[0] - a[0], b[1] - a[1], 0.0))
        n_ = unit(np.cross(along, Z))
        if roll < .3:         # a pane left, dark and dirty
            q = [arr((a[0], a[1], z + sill)) + along * .08, arr((b[0], b[1], z + sill)) - along * .08, arr((b[0], b[1], z + fh - .9)) - along * .08,
                 arr((a[0], a[1], z + fh - .9)) + along * .08]
            p.add(np.array(q), [[0, 1, 2, 3], [3, 2, 1, 0]], vary(rng, GLASS, .2), CRYSTAL, False)
        elif roll < .5:       # bricked or boarded up
            gbox(p, (lo[0] + .04, lo[1] + .04, z + sill), (hi[0] - .04, hi[1] - .04, z + fh - .9), wall_slot, vary(rng, tone(wall, .8), .08), 2.0, .0)
        # a mullion, and the frame's rust
        strut(p, (mid[0], mid[1], z + sill), (mid[0], mid[1], z + fh - .9), .04, RUST_DARK, RED, 4)
        if rng.uniform() < .25:
            moss(p, rng, (lo[0], lo[1], z + sill), (hi[0], hi[1], z + sill), 2, .3)
    for f in range(floors):
        z = f * fh + (.25 if f == 0 else 0.0)
        for j in range(ny):
            bay((-x0, y0 + j * by), (-x0, y0 + (j + 1) * by), z, f, nx - 1, j, True)
        for i in range(nx):
            bay((x0 + i * bx, y0), (x0 + (i + 1) * bx, y0), z, f, i, 0, False)
            bay((x0 + (i + 1) * bx, -y0), (x0 + i * bx, -y0), z, f, i, ny - 1, False)
        # the back wall is solid
        for j in range(ny):
            if not fallen(0, j, f) and f < floors - crown:
                gbox(p, (x0 - .12, y0 + j * by, z), (x0 + .12, y0 + (j + 1) * by, z + fh - .3), wall_slot, vary(rng, wall, .07), 2.4, .0)
    # the stair core, rising through the roof
    if core:
        cx, cy = x0 + bx * .5, y0 + by * (ny // 2) + by * .5
        gbox(p, (cx - 1.6, cy - 2.0, .25), (cx + 1.6, cy + 2.0, H + 2.6), STONE, vary(rng, CONCRETE, .05), 3.0, .04)
        gbox(p, (cx - 1.8, cy - 2.2, H + 2.6), (cx + 1.8, cy + 2.2, H + 2.8), ROCK, TAR, 4.0, .02)
    # the parapet (where the roof still stands)
    if not crown:
        for i in range(nx):
            for j, yy in ((0, y0), (ny - 1, -y0)):
                if not fallen(i, j, floors - 1):
                    gbox(p, (x0 + i * bx, yy - .15, H), (x0 + (i + 1) * bx, yy + .15, H + .7), STONE, vary(rng, CONCRETE, .06), 3.0, .03)
        for j in range(ny):
            for i, xx in ((0, x0), (nx - 1, -x0)):
                if not fallen(i, j, floors - 1):
                    gbox(p, (xx - .15, y0 + j * by, H), (xx + .15, y0 + (j + 1) * by, H + .7), STONE, vary(rng, CONCRETE, .06), 3.0, .03)
    # what fell lies at the foot of the gap
    for gi, gj, gf in gone:
        rubble(p, rng, (x0 + (gi + .5) * bx + (2.0 if gi == nx - 1 else 0.0), y0 + (gj + .5) * by + (-2.0 if gj == 0 else 2.0 if gj == ny - 1 else 0.0), .1), 4.5, 22)
    # ivy up the front's -y corner and along a ledge, moss on the roof's edge
    ivy(p, rng, (-x0 + .3, y0 + .5, .5), (-x0 + .3, y0 + 1.5, min(H, 14.0)), 46, .7)
    ivy(p, rng, (-x0 + .3, y0 + 1.0, fh + .9), (-x0 + .3, y0 + width * .6, fh + 1.1), 22, .5)
    ivy(p, rng, (x0 + depth * .3, -y0 + .3, .4), (x0 + depth * .6, -y0 + .3, min(H, 9.0)), 30, .7)
    return sdone(prune(p), seed, dust=2.5, amount=.3, centre_xy=False)


def block0():
    """SM_FN_Block0: a five-storey concrete frame, 16 m deep (x) by 24 wide (y) by 18 tall: brick spandrels, most glass
    gone, its front -y corner collapsed from the second floor up. Roof at 18 m. Base pivot, front +x."""
    return _block('SM_FN_Block0', 13001, 16.0, 24.0, 5, 3.6, BRICK, PLASTER, gone=((3, 0, 2), (3, 1, 3), (2, 0, 3)))


def block1():
    """SM_FN_Block1: a three-storey terrace, 12 m deep by 20 wide by 11 tall, rendered, shop fronts on the ground
    floor. Roof at 11 m. Base pivot, front +x."""
    return _block('SM_FN_Block1', 13002, 12.0, 20.0, 3, 3.65, RENDER, PLASTER, shops=True)


def block2():
    """SM_FN_Block2: an eight-storey tower, 18 m square and 30 tall: concrete panels, the top two storeys a bare frame
    (a broken crown), one upper corner gone. Slab at 28.8 m. Base pivot, front +x."""
    return _block('SM_FN_Block2', 13003, 18.0, 18.0, 8, 3.6, CONCRETE_PALE, STONE, gone=((3, 3, 5), (0, 3, 7)), crown=2)


def block3():
    """SM_FN_Block3: a low arcade of shops, 10 m deep by 28 wide by 6 tall: one storey of open shop fronts under a deep
    fascia, a flat roof at 6 m thick with moss. Base pivot, front +x."""
    return _block('SM_FN_Block3', 13004, 10.0, 28.0, 1, 5.3, BRICK_PALE, PLASTER, shops=True, core=False)


# ---------------------------------------------------------------- the tramway

def _wheel(p, c, r, w, colour=RUBBER, slot=ROCK, sides=14):
    """A wheel standing in the xz plane (its axle along y)."""
    tube(p, [(c[0], c[1] - w / 2, c[2]), (c[0], c[1] + w / 2, c[2])], r, colour, slot, sides, True, True)


def tram():
    """SM_FN_Tram: one of Fallow's trams, left on its rails eleven years ago: 14 m long (x), 2.6 wide, 3.3 tall: cream
    over red, rounded ends, a row of windows (most broken), a folded pantograph, two bogies; moss on its roof, ivy in
    at one door. Base pivot."""
    rng = _rng(13010)
    p = Part('SM_FN_Tram', (ENAMEL, ALLOY, CRYSTAL, ROCK, RED, CLOTH))
    L, W = 14.0, 2.6
    for x_ in (-4.2, 4.2):
        gbox(p, (x_ - 1.3, -.9, .25), (x_ + 1.3, .9, .6), ALLOY, STEEL_DARK, 2.0, .03)
        for dx in (-.8, .8):
            for s in (-1, 1):
                _wheel(p, (x_ + dx, s * .78, .38), .38, .12, RUST_DARK, RED)
    gbox(p, (-L / 2 + .6, -W / 2, .6), (L / 2 - .6, W / 2, 1.5), ENAMEL, vary(rng, PAINT_TRAM, .05), 3.0, .06)
    gbox(p, (-L / 2 + .6, -W / 2, 2.6), (L / 2 - .6, W / 2, 3.0), ENAMEL, vary(rng, PAINT_CREAM, .05), 3.0, .06)
    for s in (-1, 1):       # the rounded ends
        lathe(p, [(W / 2, .6), (W / 2, 1.5)], vary(rng, PAINT_TRAM, .05), ENAMEL, 12, (s * (L / 2 - .6), 0, 0), True, math.pi, -math.pi / 2 if s > 0 else math.pi / 2)
        lathe(p, [(W / 2, 2.6), (W / 2, 3.0), (.1, 3.12)], vary(rng, PAINT_CREAM, .05), ENAMEL, 12, (s * (L / 2 - .6), 0, 0), True, math.pi,
              -math.pi / 2 if s > 0 else math.pi / 2)
        lathe(p, [(W / 2 - .03, 1.5), (W / 2 - .03, 2.6)], GLASS, CRYSTAL, 12, (s * (L / 2 - .6), 0, 0), True, math.pi, -math.pi / 2 if s > 0 else math.pi / 2)
        cylinder(p, (s * (L / 2 + .55), 0, 1.05), .12, .06, GLASS_PALE, CRYSTAL, 10)
    gbox(p, (-L / 2 + .6, -W / 2 + .1, 3.0), (L / 2 - .6, W / 2 - .1, 3.15), ENAMEL, vary(rng, PAINT_CREAM, .08), 3.0, .05)
    n = 9
    for k in range(n + 1):
        x_ = -L / 2 + .6 + (L - 1.2) * k / n
        for s in (-1, 1):
            gbox(p, (x_ - .07, s * W / 2 - .05, 1.5), (x_ + .07, s * W / 2 + .05, 2.6), ENAMEL, PAINT_CREAM, 2.0, .01)
            if k < n and rng.uniform() < .45 and k not in (2,):
                x1 = x_ + (L - 1.2) / n
                q = np.array([(x_, s * (W / 2 - .02), 1.5), (x1, s * (W / 2 - .02), 1.5), (x1, s * (W / 2 - .02), 2.6), (x_, s * (W / 2 - .02), 2.6)])
                p.add(q, [[0, 1, 2, 3], [3, 2, 1, 0]], vary(rng, GLASS, .2), CRYSTAL, False)
    gbox(p, (-L / 2 + .7, -W / 2 + .08, .62), (L / 2 - .7, W / 2 - .08, .75), ROCK, TAR, 4.0, .0)     # the floor, seen through the windows
    # the pantograph, folded
    for s in (-1, 1):
        strut(p, (-.9, s * .5, 3.15), (.9, s * .5, 3.45), .03, STEEL_DARK)
        strut(p, (.9, s * .5, 3.45), (-.6, s * .5, 3.6), .03, STEEL_DARK)
    strut(p, (-.6, -.8, 3.6), (-.6, .8, 3.6), .03, RUST, RED)
    moss(p, rng, (-L / 2 + 1.0, -W / 2 + .3, 3.15), (L / 2 - 1.0, W / 2 - .3, 3.15), 26, .4)
    ivy(p, rng, (-3.0, W / 2 + .1, .3), (-2.2, W / 2 + .1, 3.0), 18, .4)
    return sdone(p, 13010, dust=.8, amount=.3)


def tram_mast():
    """SM_FN_TramMast: a catenary mast of the tramway, 8 m: a riveted steel pole on a concrete foot, a bracket arm
    3 m out toward +y with the dead wire's hanger, a lamp gone dark; ivy to half its height. Base pivot."""
    rng = _rng(13011)
    p = Part('SM_FN_TramMast', (ALLOY, STONE, RED, CLOTH))
    cylinder(p, (0, 0, 0), .4, .4, CONCRETE_DARK, STONE, 10)
    tube(p, [(0, 0, .4), (0, 0, 4.5), (0, 0, 8.0)], [.16, .13, .09], vary(rng, PAINT_GREEN, .05), ALLOY, 10, True, True)
    for z in (1.2, 4.5, 7.2):
        torus(p, (0, 0, z), .16 - z * .006, .025, RUST, RED, 10, 4)
    tube(p, [(0, 0, 7.2), (0, 1.6, 7.5), (0, 3.0, 7.3)], [.06, .05, .04], STEEL_DARK, ALLOY, 6, True, False)
    strut(p, (0, 0, 6.2), (0, 2.0, 7.4), .03, STEEL_DARK)
    strut(p, (0, 3.0, 7.3), (0, 3.0, 6.7), .02, RUST_DARK, RED, 4)
    gem(p, (0, 3.0, 6.6), .08, .12, RED, RUST, Z, 6)
    ivy(p, rng, (0, 0, .4), (0, 0, 4.2), 16, .32)
    return sdone(p, 13011, dust=.6, amount=.2, centre_xy=False)


def pier():
    """SM_FN_Pier: the tramway bridge's surviving pier in the Cut: a concrete pier 3 m square at its top, a little
    wider at its foot, CUT_DEPTH + 0.3 tall, a cutwater on its upstream and downstream faces, the stubs of the fallen
    girders and their rebar on its top edge, a tide of moss at the water line. Base pivot."""
    rng = _rng(13012)
    p = Part('SM_FN_Pier', (STONE, RED, CLOTH))
    hgt = plan.CUT_DEPTH + .3
    T = plan.PIER_TOP / 2
    rings = [np.array([(-T * s, -T * s, z), (T * s, -T * s, z), (T * s, T * s, z), (-T * s, T * s, z)]) for z, s in ((0.0, 1.3), (hgt * .5, 1.1), (hgt - .5, 1.0))]
    loft(p, rings, STONE, vary(rng, CONCRETE, .05), 'b')
    gbox(p, (-T - .2, -T - .2, hgt - .5), (T + .2, T + .2, hgt), STONE, CONCRETE_PALE, 1.5, .05)
    for s in (-1, 1):
        q = np.array([(-T * 1.3, s * T * 1.3, 0.0), (T * 1.3, s * T * 1.3, 0.0), (0.0, s * (T * 1.3 + 1.4), 0.0), (-T, s * T, hgt * .7), (T, s * T, hgt * .7), (0.0, s * (T + .9), hgt * .7)])
        f = [[0, 2, 5, 3], [2, 1, 4, 5], [3, 5, 4]] if s > 0 else [[3, 5, 2, 0], [5, 4, 1, 2], [4, 5, 3]]
        p.add(q, f, vary(rng, CONCRETE_DARK, .05), STONE, False)
    for k in range(6):
        x_, y_ = rng.uniform(-T, T), (T + .1) * (1 if k % 2 else -1)
        strut(p, (x_, y_, hgt - .2), (x_ + rng.uniform(-.3, .3), y_ * 1.25, hgt + rng.uniform(.1, .5)), .02, RUST_DARK, RED, 4)
    for k in range(18):
        a = rng.uniform(0, math.tau)
        blob(p, (math.cos(a) * T * 1.25, math.sin(a) * T * 1.25, 1.0 + rng.uniform(0, .8)), (.3, .3, .2), vary(rng, MOSS, .2), CLOTH, 1, .3, k)
    return sdone(p, 13012, dust=2.0, amount=.3)


# ---------------------------------------------------------------- the Cipher's works

def repeater():
    """SM_FN_Repeater: one of the Cipher's three Repeaters: a concrete footing 4 m square, a grey-green equipment
    cabinet, a lattice relay mast 9 m tall with two dishes and a ring of rod aerials, a red lamp at its head (the GLOW
    slot), amber markings; cables down to the footing. Base pivot."""
    rng = _rng(13016)
    p = Part('SM_FN_Repeater', (ALLOY, ENAMEL, STONE, GLOW, CRYSTAL))
    gbox(p, (-2.0, -2.0, 0.0), (2.0, 2.0, .35), STONE, CONCRETE, 1.2, .03)
    bevel_box(p, (-.9, .9, 1.15), (.6, .5, .8), vary(rng, PAINT_GREEN, .05), ENAMEL, .04)
    for k in range(5):
        bar(p, (-.9 + .61, .55 + k * .17, .7), (-.9 + .61, .55 + k * .17, 1.6), .03, .02, ENAMEL, HAZARD_BLACK)
    bar(p, (-1.5, .9, 1.98), (-.3, .9, 1.98), 1.0, .06, ENAMEL, STRIPE_AMBER)
    legs = [(math.cos(math.tau * k / 3 + .5) * 1.0, math.sin(math.tau * k / 3 + .5) * 1.0) for k in range(3)]
    for k, (x, y) in enumerate(legs):
        tube(p, [(x, y, .35), (x * .3, y * .3, 8.4)], [.07, .045], vary(rng, STEEL, .05), ALLOY, 6, True, True)
        nx_, ny_ = legs[(k + 1) % 3]
        for i in range(6):
            t0, t1 = i / 6, (i + 1) / 6
            f = lambda t, x_, y_: (x_ * (1 - .7 * t), y_ * (1 - .7 * t), .35 + 8.05 * t)
            strut(p, f(t0, x, y), f(t1, nx_, ny_), .022, STEEL_DARK)
            strut(p, f(t1, x, y), f(t1, nx_, ny_), .022, STEEL_DARK)
    cylinder(p, (0, 0, 8.4), .08, .9, STEEL_DARK, ALLOY, 8)
    for k in range(6):
        a = math.tau * k / 6
        strut(p, (math.cos(a) * .12, math.sin(a) * .12, 8.2), (math.cos(a) * .9, math.sin(a) * .9, 8.9), .015, STEEL_PALE)
    blob(p, (0, 0, 9.42), (.16, .16, .16), GLOW_CIPHER, GLOW, 1, .0, 3)
    for z, yaw, r in ((6.2, 30.0, .7), (4.6, 200.0, .55)):
        s0 = len(p.v)
        lathe(p, [(.05, 0.0), (r * .6, .08), (r, .3)], vary(rng, PAINT_WHITE, .04), ENAMEL, 18)
        lathe(p, [(r, .3), (r * .6, .1), (.05, .03)], STEEL_DARK, ALLOY, 18)
        strut(p, (0, 0, .03), (0, 0, .45), .02, STEEL_DARK)
        v = np.asarray(p.v[s0:], np.float64)
        p.v[s0:] = np.stack([v[:, 2] + .25, v[:, 1], v[:, 0]], 1).tolist()
        move(p, (0, 0, z), s0, yaw)
    tube(p, [(-.6, .6, 1.9), (-.3, .3, 3.0), (0, .1, 6.0)], .03, RUBBER, ALLOY, 5, True, False)
    q = np.array([(-.29, .55, 1.3), (-.29, 1.25, 1.3), (-.29, 1.25, 1.7), (-.29, .55, 1.7)])
    p.add(q, [[0, 1, 2, 3]], GLASS, CRYSTAL, False)
    return sdone(p, 13016, dust=1.0, amount=.2)


def breaker():
    """SM_FN_Breaker: a Repeater's breaker: a grey-green switch box 1.5 m tall on a post, a big knife-switch lever on
    its face (+x), a red lamp over it (BP_Switch wears it: thrown, the Repeater goes silent). Base pivot."""
    p = Part('SM_FN_Breaker', (ENAMEL, ALLOY, GLOW, STONE))
    cylinder(p, (0, 0, 0), .3, .2, CONCRETE_DARK, STONE, 12)
    cylinder(p, (0, 0, .2), .07, .6, STEEL_DARK, ALLOY, 8)
    bevel_box(p, (0, 0, 1.1), (.16, .3, .36), PAINT_GREEN, ENAMEL, .03)
    bar(p, (.17, -.3, 1.38), (.17, .3, 1.38), .1, .01, ENAMEL, STRIPE_AMBER, up=X)
    tube(p, [(.17, 0, .95), (.4, 0, 1.2)], .025, STEEL_PALE, ALLOY, 6, True, False)
    blob(p, (.42, 0, 1.22), (.05, .05, .05), HAZARD_BLACK, ENAMEL, 1, .0, 2)
    blob(p, (.1, 0, 1.52), (.06, .06, .05), GLOW_CIPHER, GLOW, 1, .0, 3)
    return sdone(p, 13017, dust=.4, amount=.15)


def barricade():
    """SM_FN_Barricade: one of the Standing Order's barricades, 8 m along y, 1 m deep, 3.6 m tall: two steel posts on
    footings, grey-green armour panels between three rails, amber hazard chevrons along the top, a dim amber lamp on
    each post (BP_SettleBarrier wears it; Settle dissolves it). Base pivot."""
    rng = _rng(13026)
    p = Part('SM_FN_Barricade', (ENAMEL, ALLOY, GLOW, STONE))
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
                bevel_box(p, (sx * .06, y0 + .6, (z0 + z1) / 2), (.05, .57, (z1 - z0) / 2), vary(rng, PAINT_GREEN, .06), ENAMEL, .015)
    for k in range(12):
        y0 = -3.6 + k * .6
        for sx in (-1, 1):
            pts = [(sx * .125, y0, 3.2), (sx * .125, y0 + .3, 3.2), (sx * .125, y0 + .6, 3.6), (sx * .125, y0 + .3, 3.6)]
            p.add(np.array(pts), [[0, 1, 2, 3] if sx > 0 else [3, 2, 1, 0]], STRIPE_AMBER, ENAMEL, False)
    bevel_box(p, (0, 0, 3.4), (.11, 3.7, .2), HAZARD_BLACK, ENAMEL, .015)
    return sdone(p, 13026, dust=1.0)


def horn():
    """SM_FN_Horn: one of the Assembly's public-address horns: a steel pole 5 m tall on a concrete foot, two flared
    grey-green horns back to back at its head, a small red lamp between them, a junction box at head height (Roth
    speaks through it). Base pivot; one horn faces +x."""
    rng = _rng(13018)
    p = Part('SM_FN_Horn', (ALLOY, ENAMEL, STONE, GLOW))
    cylinder(p, (0, 0, 0), .35, .3, CONCRETE_DARK, STONE, 10)
    tube(p, [(0, 0, .3), (0, 0, 5.0)], [.08, .06], STEEL, ALLOY, 8, True, True)
    bevel_box(p, (.1, 0, 1.6), (.08, .15, .22), PAINT_GREEN, ENAMEL, .02)
    for s in (-1, 1):
        s0 = len(p.v)
        lathe(p, [(.05, 0.0), (.09, .25), (.2, .5), (.36, .62)], vary(rng, PAINT_GREEN_PALE, .05), ENAMEL, 14)
        lathe(p, [(.36, .62), (.2, .52), (.05, .2)], HAZARD_BLACK, ENAMEL, 14)
        v = np.asarray(p.v[s0:], np.float64)
        p.v[s0:] = np.stack([s * (v[:, 2] + .05), s * v[:, 1], v[:, 0] + 4.7], 1).tolist()
    blob(p, (0, 0, 5.08), (.07, .07, .07), GLOW_CIPHER, GLOW, 1, .0, 3)
    return sdone(p, 13018, dust=.4, amount=.15)


# ---------------------------------------------------------------- the Lido

def _bridge_part(p, rng, x0, x1, w, deck_z, colour=None):
    """A length of steel footbridge along x: a plank deck `w` wide with its top at deck_z, two girders under it,
    handrails with mesh panels."""
    gbox(p, (x0, -w / 2, deck_z - .12), (x1, w / 2, deck_z), WOOD, vary(rng, TIMBER, .06), 1.2, .01)
    n = int(round((x1 - x0) / .4))
    for k in range(n):
        a = x0 + k * (x1 - x0) / n
        gbox(p, (a + .01, -w / 2 + .05, deck_z), (a + (x1 - x0) / n - .01, w / 2 - .05, deck_z + .02), WOOD, vary(rng, TIMBER, .12), 2.0, .0)
    for s in (-1, 1):
        gbox(p, (x0, s * (w / 2 - .25) - .08, deck_z - .55), (x1, s * (w / 2 - .25) + .08, deck_z - .12), ALLOY, vary(rng, colour or PAINT_GREEN, .05), 3.0, .02)
        railing(p, (x0, s * (w / 2 - .06), deck_z), (x1, s * (w / 2 - .06), deck_z), 1.1, STEEL, ALLOY, 2.0, .03)


def footbridge():
    """SM_FN_Footbridge: the Lido's footbridge from the pool's rim to the Rock, 16 m along x, 2.4 m wide: a plank deck
    on two green girders, handrails. It stands only in the past (BP_Trace). Pivot: the deck's top centre."""
    rng = _rng(13020)
    p = Part('SM_FN_Footbridge', (WOOD, ALLOY))
    _bridge_part(p, rng, -8.0, 8.0, 2.4, 0.0)
    for x_ in (-4.0, 0.0, 4.0):
        strut(p, (x_, -.95, -.5), (x_, .95, -.5), .05, STEEL_DARK)
    return sdone(p, 13020, 'any', dust=.0, amount=.15)


def rock():
    """SM_FN_Rock: the Rock in the Lido's middle: a drum ROCK_R in radius and LIDO_DEPTH tall, tiled blue below the old
    water line and white above, a coping, a parapet 0.9 m tall round its top with a gap toward +y (the footbridge
    lands there), the old diving steps' stubs, moss down its shaded side. Base pivot."""
    rng = _rng(13021)
    p = Part('SM_FN_Rock', (STONE, TILE, ALLOY, CLOTH))
    hgt, R = plan.LIDO_DEPTH, plan.ROCK_R
    rings = 8
    for k in range(rings):
        z0, z1 = hgt * k / rings, hgt * (k + 1) / rings
        cylinder(p, (0, 0, z0), R - .02 * (k % 2), z1 - z0, vary(rng, TILE_BLUE if k < 6 else TILE_WHITE, .06), TILE, 40)
    cylinder(p, (0, 0, hgt - .15), R + .25, .15, CONCRETE_PALE, STONE, 40)
    sides = 40
    for k in range(sides):
        a0, a1 = math.tau * k / sides, math.tau * (k + 1) / sides
        mid = math.degrees((a0 + a1) / 2)
        if abs(((mid - 90.0) + 180) % 360 - 180) < 16:
            continue
        r0, r1 = R - .15, R + .15
        pts = [(math.cos(a) * r, math.sin(a) * r, z) for z in (hgt, hgt + .9) for r in (r0, r1) for a in (a0, a1)]
        q = np.array(pts)
        hexa(p, [q[0], q[1], q[2], q[3], q[4], q[5], q[6], q[7]], vary(rng, CONCRETE, .05), STONE)
    for a in (200.0, 215.0):
        b = math.radians(a)
        strut(p, (math.cos(b) * (R + .1), math.sin(b) * (R + .1), hgt - 2.5), (math.cos(b) * (R + .1), math.sin(b) * (R + .1), hgt + 1.0), .03, STEEL)
    for k in range(40):
        a = math.radians(rng.uniform(150, 330))
        blob(p, (math.cos(a) * R, math.sin(a) * R, rng.uniform(.3, hgt - .3)), (.4, .4, .5), vary(rng, MOSS, .2), CLOTH, 1, .3, k)
    return sdone(p, 13021, dust=2.0, amount=.25)


# ---------------------------------------------------------------- the Bowl

def bowl_stair():
    """SM_FN_BowlStair: one flight of the Bowl's grand stair: 20 m run (x), 10 m rise, 6 m wide, solid beneath: fifty
    concrete steps of 0.2 m on 0.4 m (walkable), a low cheek wall each side with a rail, grass in the joints. Its foot
    at the -x end, at z 0; its top landing flush with +x. Base pivot (the footprint's middle)."""
    rng = _rng(13030)
    p = Part('SM_FN_BowlStair', (STONE, ALLOY, CLOTH))
    run, rise, W, n = 20.0, 10.0, 6.0, 50
    for k in range(n):
        x0, x1 = -run / 2 + k * run / n, -run / 2 + (k + 1) * run / n
        z1 = (k + 1) * rise / n
        gbox(p, (x0, -W / 2, 0.0), (x1 + (.0 if k == n - 1 else .001), W / 2, z1), STONE, vary(rng, CONCRETE if k % 10 else CONCRETE_PALE, .05), (2.0, 3.0, 20.0), .0,
             skip='z' + ('' if k == 0 else 'x'))
        if rng.uniform() < .3:
            y_ = rng.uniform(-W / 2 + .6, W / 2 - .6)
            blob(p, (x1 - .03, y_, z1 - .2 + .02), (.08, .25, .06), vary(rng, MOSS, .2), CLOTH, 1, .3, k)
    for s in (-1, 1):
        q = np.array([(-run / 2, s * W / 2, 0.0), (run / 2, s * W / 2, 0.0), (run / 2, s * W / 2, rise + .6), (-run / 2, s * W / 2, .6),
                      (-run / 2, s * (W / 2 + .4), 0.0), (run / 2, s * (W / 2 + .4), 0.0), (run / 2, s * (W / 2 + .4), rise + .6), (-run / 2, s * (W / 2 + .4), .6)])
        f = [[4, 5, 6, 7], [3, 2, 1, 0], [7, 6, 2, 3], [0, 4, 7, 3], [1, 2, 6, 5]]
        if s < 0:
            f = [x[::-1] for x in f]
        p.add(q, f, vary(rng, CONCRETE_DARK, .05), STONE, False)
        tube(p, [(-run / 2, s * (W / 2 + .2), 1.5), (run / 2, s * (W / 2 + .2), rise + 1.5)], .04, STEEL, ALLOY, 6, True, False)
        for k in range(6):
            t = k / 5
            x_ = -run / 2 + run * t
            strut(p, (x_, s * (W / 2 + .2), .6 + rise * t), (x_, s * (W / 2 + .2), 1.5 + rise * t), .03, STEEL_DARK)
    return sdone(p, 13030, dust=.0, amount=.25)


def stage_shell():
    """SM_FN_StageShell: the Bowl's band shell: a quarter-dome of ribbed concrete 16 m wide (y) and 8 tall, open toward
    +x, on a low stage plinth; lighting bars under its lip, ivy over its crown. Base pivot (the plinth's back edge
    lies at -x)."""
    rng = _rng(13031)
    p = Part('SM_FN_StageShell', (STONE, ALLOY, CLOTH, WOOD))
    gbox(p, (-6.0, -8.0, 0.0), (3.0, 8.0, .6), STONE, CONCRETE, 2.0, .04)
    gbox(p, (-5.6, -7.6, .6), (2.8, 7.6, .66), WOOD, TIMBER, 1.2, .0)
    R, nu, nv = 8.0, 16, 8
    outer, inner = [], []
    for i in range(nv + 1):
        el = math.radians(90.0 * i / nv)
        ro, ri = [], []
        for j in range(nu + 1):
            az = math.radians(90.0 + 180.0 * j / nu)
            d = arr((math.cos(el) * math.cos(az) * .75, math.cos(el) * math.sin(az), math.sin(el)))
            ro.append(d * R + arr((-.0, 0, .6)))
            ri.append(d * (R - .3) + arr((-.0, 0, .6)))
        outer.append(ro)
        inner.append(ri)
    O, I = np.array(outer).reshape(-1, 3), np.array(inner).reshape(-1, 3)
    m = nu + 1
    fo = [[i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j] for i in range(nv) for j in range(nu)]
    p.add(O, [f[::-1] for f in fo], vary(rng, CONCRETE, .04), STONE, True)
    p.add(I, fo, vary(rng, CONCRETE_PALE, .04), STONE, True)
    # the lip
    for j in range(nu):
        for (a0, a1, b0, b1) in ((O[j], O[j + 1], I[j], I[j + 1]),):
            p.add(np.array([a0, a1, b1, b0]), [[0, 1, 2, 3], [3, 2, 1, 0]], CONCRETE_DARK, STONE, False)
    for i in range(nv):
        a0, a1, b0, b1 = O[i * m], O[(i + 1) * m], I[i * m], I[(i + 1) * m]
        p.add(np.array([a0, a1, b1, b0]), [[0, 1, 2, 3], [3, 2, 1, 0]], CONCRETE_DARK, STONE, False)
        a0, a1, b0, b1 = O[i * m + nu], O[(i + 1) * m + nu], I[i * m + nu], I[(i + 1) * m + nu]
        p.add(np.array([a0, a1, b1, b0]), [[0, 1, 2, 3], [3, 2, 1, 0]], CONCRETE_DARK, STONE, False)
    for j in range(0, nu + 1, 2):
        pts = [tuple(O[i * m + j] * arr((1.01, 1.01, 1.0))) for i in range(nv + 1)]
        tube(p, pts, .12, CONCRETE_DARK, STONE, 5, True, False)
    for y_ in (-5.0, 0.0, 5.0):
        strut(p, (-.4, y_ - 2.0, 7.2 - abs(y_) * .25), (-.4, y_ + 2.0, 7.2 - abs(y_) * .25), .04, STEEL_DARK)
    ivy(p, rng, (-3.0, -5.0, 6.6), (-3.0, 5.0, 6.6), 50, 1.4)
    ivy(p, rng, (-1.0, -8.2, .6), (-4.0, -7.0, 5.0), 26, .8)
    return sdone(p, 13031, dust=1.5, amount=.25, centre_xy=False)


# ---------------------------------------------------------------- Central Station

def walk():
    """SM_FN_Walk: a 12 m section of the signal bridge (x along it), 3 m wide: a plank deck on green girders, handrails,
    two trestle legs going down WALK_UP to the cutting's floor. Base pivot (the deck's top at z WALK_UP)."""
    rng = _rng(13040)
    p = Part('SM_FN_Walk', (WOOD, ALLOY, STONE))
    up = plan.WALK_UP
    _bridge_part(p, rng, -6.0, 6.0, 3.0, up)
    for x_ in (-3.0, 3.0):
        for s in (-1, 1):
            gbox(p, (x_ - .4, s * 1.5 - .4, 0.0), (x_ + .4, s * 1.5 + .4, .3), STONE, CONCRETE_DARK, 1.0, .03)
            tube(p, [(x_, s * 1.5, .3), (x_, s * 1.2, up - .55)], .09, vary(rng, PAINT_GREEN, .05), ALLOY, 6, True, False)
        strut(p, (x_, -1.45, .6), (x_, 1.25, up - .8), .04, STEEL_DARK)
        strut(p, (x_, 1.45, .6), (x_, -1.25, up - .8), .04, STEEL_DARK)
    return sdone(p, 13040, dust=.8, amount=.2)


def signal_span():
    """SM_FN_SignalSpan: the signal bridge's last span, which fell (Reweave knits it): 16 m long, 3 m wide, no legs (it
    springs from the last trestle to the cabin's deck), a truss under it. Pivot: the deck's top centre."""
    rng = _rng(13041)
    p = Part('SM_FN_SignalSpan', (WOOD, ALLOY))
    _bridge_part(p, rng, -8.0, 8.0, 3.0, 0.0)
    for s in (-1, 1):
        bar(p, (-8.0, s * 1.25, -1.3), (8.0, s * 1.25, -1.3), .12, .14, ALLOY, PAINT_GREEN)
        for k in range(8):
            x0, x1 = -8.0 + k * 2.0, -6.0 + k * 2.0
            a, b = ((x0, s * 1.25, -.55), (x1, s * 1.25, -1.3)) if k % 2 == 0 else ((x0, s * 1.25, -1.3), (x1, s * 1.25, -.55))
            strut(p, a, b, .04, STEEL_DARK)
    return sdone(p, 13041, 'any', dust=.0, amount=.18)


def cabin():
    """SM_FN_Cabin: the signal cabin in the cutting's middle: a brick drum CABIN_R in radius with its deck WALK_UP up, a
    parapet with a gap toward -y (the signal bridge lands there), and on the deck's +y half a small glazed cabin (4 m
    by 2.4, its windows broken, a lever frame inside), a signal post beside it; ivy up the drum. Base pivot."""
    rng = _rng(13042)
    p = Part('SM_FN_Cabin', (PLASTER, STONE, ALLOY, CRYSTAL, WOOD, CLOTH, RED))
    R, up = plan.CABIN_R, plan.WALK_UP
    for k in range(6):
        z0, z1 = up * k / 6, up * (k + 1) / 6 - (.3 if k == 5 else 0.0)
        cylinder(p, (0, 0, z0), R - .03 * (k % 2), z1 - z0, vary(rng, BRICK, .07), PLASTER, 32)
    cylinder(p, (0, 0, up - .3), R + .2, .3, CONCRETE, STONE, 32)
    sides = 32
    for k in range(sides):
        a0, a1 = math.tau * k / sides, math.tau * (k + 1) / sides
        mid = math.degrees((a0 + a1) / 2)
        if abs(((mid + 90.0) + 180) % 360 - 180) < 18:
            continue
        pts = [(math.cos(a) * r, math.sin(a) * r, z) for z in (up, up + .9) for r in (R - .12, R + .12) for a in (a0, a1)]
        q = np.array(pts)
        hexa(p, [q[0], q[1], q[2], q[3], q[4], q[5], q[6], q[7]], vary(rng, BRICK_DARK, .06), PLASTER)
    # the cabin on the +y half
    x0, x1, y0, y1 = -2.0, 2.0, 2.2, 4.6
    gbox(p, (x0, y0, up), (x1, y1, up + .9), PLASTER, vary(rng, BRICK, .05), 1.2, .03)
    for x_, y_ in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        gbox(p, (x_ - .08, y_ - .08, up + .9), (x_ + .08, y_ + .08, up + 2.6), WOOD, PAINT_WHITE[:3] + (1.0,), 1.0, .01)
    gbox(p, (x0 - .4, y0 - .4, up + 2.6), (x1 + .4, y1 + .4, up + 2.75), ROCK if False else STONE, CONCRETE_DARK, 2.0, .02)
    for a, b in (((x0, y0), (x1, y0)), ((x0, y1), (x1, y1))):
        if rng.uniform() < .9:
            q = np.array([(a[0], a[1], up + .9), ((a[0] + b[0]) / 2, b[1], up + .9), ((a[0] + b[0]) / 2, b[1], up + 2.6), (a[0], a[1], up + 2.6)])
            p.add(q, [[0, 1, 2, 3], [3, 2, 1, 0]], GLASS, CRYSTAL, False)
    for k in range(6):
        strut(p, (-1.4 + k * .5, 3.4, up), (-1.4 + k * .5, 3.2, up + 1.2), .025, RUST, RED, 5)
    tube(p, [(-3.6, 1.0, up), (-3.6, 1.0, up + 5.0)], .07, STEEL_DARK, ALLOY, 8, True, False)
    gbox(p, (-3.75, .7, up + 4.0), (-3.45, 1.3, up + 5.0), ALLOY, HAZARD_BLACK[:3] + (1.0,), 1.0, .02)
    ivy(p, rng, (R, 0, .3), (R * .7, R * .7, up + .5), 40, .7)
    ivy(p, rng, (-R, 0, .3), (-R * .8, -R * .5, up * .8), 24, .6)
    return sdone(p, 13042, dust=2.0, amount=.25)


def shed():
    """SM_FN_Shed: Central Station's train shed: 60 m along x, 36 wide, 16 tall: eleven riveted iron arches on brick
    piers, purlins along them, the glass gone (a few panes left near the crown), open at both ends and below; wisteria
    and ivy over its south end. Base pivot."""
    rng = _rng(13043)
    p = Part('SM_FN_Shed', (ALLOY, PLASTER, CRYSTAL, CLOTH, RED))
    L, W, Ht = 60.0, 36.0, 16.0
    n_arch = 11
    seg = 14

    def arc(t, r_scale=1.0):
        a = math.pi * t
        return (-math.cos(a) * W / 2 * r_scale, 4.0 + math.sin(a) * (Ht - 4.0) * r_scale)
    for k in range(n_arch):
        x_ = -L / 2 + k * L / (n_arch - 1)
        for s in (-1, 1):
            gbox(p, (x_ - .7, s * W / 2 - .7, 0.0), (x_ + .7, s * W / 2 + .7, 4.2), PLASTER, vary(rng, BRICK, .06), 1.5, .04)
        outer = [(x_, *arc(i / seg)) for i in range(seg + 1)]
        inner = [(x_, arc(i / seg, .93)[0], 4.0 + (arc(i / seg)[1] - 4.0) * .9) for i in range(seg + 1)]
        tube(p, outer, .16, vary(rng, PAINT_GREEN, .05), ALLOY, 6, True, False)
        tube(p, inner, .11, vary(rng, RUST, .08), RED, 5, True, False)
        for i in range(seg + 1):
            other = inner[i + 1] if (i % 2 == 0 and i < seg) else inner[i - 1] if i > 0 else inner[i]
            strut(p, outer[i], other, .04, STEEL_DARK)
    for i in range(1, seg):
        y_, z_ = arc(i / seg)
        tube(p, [(-L / 2, y_, z_ + .1), (L / 2, y_, z_ + .1)], .07, vary(rng, RUST if i % 3 else PAINT_GREEN, .08), RED if i % 3 else ALLOY, 5, True, False)
    for k in range(n_arch - 1):
        x0 = -L / 2 + k * L / (n_arch - 1)
        x1 = x0 + L / (n_arch - 1)
        for i in range(seg):
            if rng.uniform() < (.3 if 4 <= i <= 9 else .06):
                (ya, za), (yb, zb) = arc(i / seg), arc((i + 1) / seg)
                q = np.array([(x0 + .2, ya, za + .15), (x1 - .2, ya, za + .15), (x1 - .2, yb, zb + .15), (x0 + .2, yb, zb + .15)])
                p.add(q, [[0, 1, 2, 3], [3, 2, 1, 0]], vary(rng, GLASS_PALE, .15), CRYSTAL, False)
    for t in np.linspace(.05, .95, 26):
        y_, z_ = arc(float(t))
        ivy(p, rng, (-L / 2 + rng.uniform(0, 8.0), y_, z_), (-L / 2 + rng.uniform(0, 10.0), y_, z_ - 1.5), 4, .9, WISTERIA if rng.uniform() < .35 else None)
    return sdone(p, 13043, dust=2.0, amount=.22)


# ---------------------------------------------------------------- the Close's wall

def wall():
    """SM_FN_Wall: a length of the Close's precinct wall: 12.6 m along y, 6 m tall, 1 m deep: dressed limestone on a
    rusticated base, a coping, a pilaster at each end, iron spikes along the top, ivy pouring over it. Base pivot;
    faces +x."""
    rng = _rng(13050)
    p = Part('SM_FN_Wall', (STONE, RED, CLOTH))
    Lh = 6.3
    gbox(p, (-.6, -Lh, 0.0), (.6, Lh, 1.4), STONE, vary(rng, CIVIC_DARK, .05), 1.4, .06)
    gbox(p, (-.5, -Lh, 1.4), (.5, Lh, 5.6), STONE, vary(rng, CIVIC, .04), 1.8, .03)
    gbox(p, (-.65, -Lh, 5.6), (.65, Lh, 6.0), STONE, CONCRETE_PALE, 2.0, .05)
    for s in (-1, 1):
        gbox(p, (-.62, s * Lh - .5 * (s > 0), 1.4), (.62, s * Lh + .5 * (s < 0), 5.6), STONE, vary(rng, CIVIC, .05), 1.8, .04)
    for k in range(24):
        y_ = -Lh + .3 + k * (2 * Lh - .6) / 23
        gem(p, (0, y_, 6.3), .04, .35, RED, RUST_DARK, Z, 4, low=.3)
    for side in (-1, 1):
        y_c = rng.uniform(-4.0, 4.0)
        ivy(p, rng, (side * .6, y_c - 2.5, 5.9), (side * .6, y_c + 2.5, 5.9), 26, .7)
        ivy(p, rng, (side * .6, y_c - 1.0, 5.6), (side * .6, y_c + .5, 1.0), 34, .6)
    return sdone(p, 13050, dust=2.0, amount=.25)


def gate():
    """SM_FN_Gate: the Close's gate: two limestone piers 2 m square and 7.5 tall either side of a 6 m opening (along y),
    an iron overthrow arching between them with the Assembly's blank shield, the shutter's guide channels on their
    inner faces. The passage runs along x. Base pivot."""
    rng = _rng(13051)
    p = Part('SM_FN_Gate', (STONE, ALLOY, RED, ELECTRUM, CLOTH))
    for s in (-1, 1):
        y_ = s * 4.0
        gbox(p, (-1.0, y_ - 1.0, 0.0), (1.0, y_ + 1.0, 1.4), STONE, CIVIC_DARK, 1.2, .06)
        gbox(p, (-.9, y_ - .9, 1.4), (.9, y_ + .9, 6.8), STONE, vary(rng, CIVIC, .04), 1.5, .04)
        gbox(p, (-1.1, y_ - 1.1, 6.8), (1.1, y_ + 1.1, 7.2), STONE, CONCRETE_PALE, 1.5, .05)
        blob(p, (0, y_, 7.6), (.5, .5, .45), CIVIC, STONE, 2, .05, 4)
        gbox(p, (-.2, s * 3.0, 0.0), (.2, s * 3.12, 6.6), ALLOY, STEEL_DARK, 3.0, .01)
    pts = [(0.0, -3.0 + 6.0 * t, 6.4 + 1.2 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 13)]
    tube(p, pts, .08, RUST, RED, 6, True, False)
    tube(p, [(0.0, -3.0, 6.3), (0.0, 3.0, 6.3)], .07, RUST_DARK, RED, 6, True, False)
    for t in np.linspace(.1, .9, 9):
        strut(p, (0.0, -3.0 + 6.0 * t, 6.3), (0.0, -3.0 + 6.0 * t, 6.4 + 1.2 * math.sin(math.pi * t)), .025, RUST_DARK, RED, 4)
    s0 = len(p.v)
    gem(p, (0, 0, 0), .45, .08, ELECTRUM, BRASS, Z, 6)
    v = np.asarray(p.v[s0:], np.float64)
    p.v[s0:] = (np.stack([v[:, 2], v[:, 1], v[:, 0]], 1) + arr((0, 0, 7.0))).tolist()
    ivy(p, rng, (.9, 4.6, .5), (.9, 4.0, 7.0), 36, .6)
    return sdone(p, 13051, dust=2.0, amount=.2)


def shutter():
    """SM_FN_Shutter: the Close's steel shutter: 6 m wide (y), 6.4 tall, slatted, grey-green with an amber hazard band
    at its foot and two dim amber lamps (tag FallowGate: it lifts when the Mast's horns stop). Base pivot; faces -x
    and +x alike."""
    rng = _rng(13052)
    p = Part('SM_FN_Shutter', (ENAMEL, ALLOY, GLOW))
    n = 20
    for k in range(n):
        z0 = .5 + k * 5.9 / n
        gbox(p, (-.07, -3.0, z0), (.07, 3.0, z0 + 5.9 / n - .02), ENAMEL, vary(rng, PAINT_GREEN, .07), 6.0, .015)
    gbox(p, (-.1, -3.0, 0.0), (.1, 3.0, .5), ENAMEL, STRIPE_AMBER, 6.0, .02)
    for k in range(10):
        for sx in (-1, 1):
            y0 = -3.0 + k * .6
            pts = [(sx * .105, y0, .05), (sx * .105, y0 + .3, .05), (sx * .105, y0 + .6, .45), (sx * .105, y0 + .3, .45)]
            p.add(np.array(pts), [[0, 1, 2, 3] if sx > 0 else [3, 2, 1, 0]], HAZARD_BLACK, ENAMEL, False)
    for s in (-1, 1):
        for sx in (-1, 1):
            blob(p, (sx * .12, s * 2.4, 5.6), (.06, .12, .1), tuple(np.array(GLOW_AMBER[:3]) * .5), GLOW, 1, .0, 3)
    bar(p, (0, -3.0, 6.3), (0, 3.0, 6.3), .3, .2, ALLOY, STEEL_DARK)
    return sdone(p, 13052, dust=.8, amount=.2)


# ---------------------------------------------------------------- the Cipher, and what is found

def cipher():
    """SM_FN_Cipher: the Cipher: the standing order's own machine, brought up from the Redoubt to the Assembly's floor:
    a plinth, and on it a drum of nine brass code wheels 2.2 m tall in a grey-green frame, a paper tape running from it,
    a red lamp over it that has not gone out in eleven years (GLOW). Its face +x. Base pivot (BP_SettleBarrier wears it)."""
    rng = _rng(13060)
    p = Part('SM_FN_Cipher', (ENAMEL, ALLOY, ELECTRUM, GLOW, STONE, CLOTH))
    gbox(p, (-.9, -1.1, 0.0), (.9, 1.1, .4), STONE, CIVIC_DARK, 1.0, .04)
    for s in (-1, 1):
        gbox(p, (-.5, s * .85 - .08, .4), (.5, s * .85 + .08, 2.3), ENAMEL, vary(rng, PAINT_GREEN, .04), 1.0, .03)
    gbox(p, (-.5, -.93, 2.3), (.5, .93, 2.5), ENAMEL, PAINT_GREEN, 1.0, .03)
    gbox(p, (-.5, -.85, .4), (-.38, .85, 2.3), ENAMEL, tone(PAINT_GREEN, .7), 1.0, .0)
    for k in range(9):
        z = .62 + k * .19
        s0 = len(p.v)
        cylinder(p, (0, 0, -.08), .34, .16, vary(rng, BRASS, .1), ELECTRUM, 26)
        for j in range(26):
            a = math.tau * j / 26
            bar(p, (math.cos(a) * .34, math.sin(a) * .34, -.06), (math.cos(a) * .34, math.sin(a) * .34, .06), .03, .012, ALLOY, STEEL_DARK,
                up=(math.cos(a), math.sin(a), 0))
        v = np.asarray(p.v[s0:], np.float64)
        ang = rng.uniform(0, math.tau)
        c, s_ = math.cos(ang), math.sin(ang)
        vx, vy = v[:, 0] * c - v[:, 1] * s_, v[:, 0] * s_ + v[:, 1] * c
        p.v[s0:] = np.stack([vx + .05, vy * 0 + v[:, 2] * 0 + vy, v[:, 2] + z], 1).tolist()
    # the wheels' shaft stands upright through them; a tape spills from the lowest
    cylinder(p, (.05, 0, .45), .05, 1.85, STEEL_DARK, ALLOY, 8)
    pts = [(.4, .2, .7), (.7, .3, .55), (.95, .6, .42), (1.0, 1.0, .41)]
    for a, b in zip(pts, pts[1:]):
        bar(p, a, b, .05, .004, CLOTH, PAINT_WHITE)
    blob(p, (0, 0, 2.62), (.1, .1, .1), GLOW_CIPHER, GLOW, 1, .0, 3)
    torus(p, (0, 0, 2.52), .14, .025, BRASS, ELECTRUM, 14, 4)
    return sdone(p, 13060, dust=.6, amount=.15)


def clock():
    """SM_FN_Clock: the Founders' Clock: a brass carriage clock 0.7 m tall, a white enamel face under glass, a bronze
    bell on top; it stopped at the hour of the Clearance (a Health Augmentation). Centre pivot."""
    p = Part('SM_FN_Clock', (ELECTRUM, ENAMEL, CRYSTAL))
    bevel_box(p, (0, 0, 0), (.14, .2, .28), BRASS, ELECTRUM, .02)
    bevel_box(p, (0, 0, -.3), (.17, .23, .03), BRASS, ELECTRUM, .01)
    s0 = len(p.v)
    cylinder(p, (0, 0, 0), .15, .01, PAINT_WHITE, ENAMEL, 24)
    for k in range(12):
        a = math.tau * k / 12
        bar(p, (math.cos(a) * .11, math.sin(a) * .11, .012), (math.cos(a) * .14, math.sin(a) * .14, .012), .012, .003, ENAMEL, HAZARD_BLACK)
    bar(p, (0, 0, .014), (.0, .09, .014), .012, .003, ENAMEL, HAZARD_BLACK)
    bar(p, (0, 0, .014), (-.06, -.03, .014), .014, .003, ENAMEL, HAZARD_BLACK)
    cylinder(p, (0, 0, .02), .16, .005, GLASS_PALE, CRYSTAL, 24)
    v = np.asarray(p.v[s0:], np.float64)
    p.v[s0:] = (np.stack([v[:, 2] + .14, v[:, 1], v[:, 0] + .04], 1)).tolist()
    lathe(p, [(.1, .3), (.09, .36), (.04, .41), (.0, .42)], BRONZE, ENAMEL, 14)
    return sdone(p, 13061, 'centre', dust=.0, amount=.05)


def clock_door():
    """SM_FN_ClockDoor: the Clockhouse's door (1.5 m by 3.1): oak boards in an iron frame, a brass lock plate that
    answers to the city's record (tag FallowClock). Base pivot; faces +x."""
    rng = _rng(13062)
    p = Part('SM_FN_ClockDoor', (WOOD, RED, ELECTRUM))
    for k in range(5):
        gbox(p, (-.06, -.75 + k * .3, 0.0), (.06, -.45 + k * .3 - .01, 3.1), WOOD, vary(rng, TIMBER, .1), 1.5, .01)
    for z in (.4, 1.55, 2.7):
        bar(p, (.07, -.75, z), (.07, .75, z), .12, .02, RED, RUST_DARK, up=X)
    bevel_box(p, (.08, .5, 1.5), (.02, .1, .16), BRASS, ELECTRUM, .01)
    return sdone(p, 13062, dust=.5, amount=.15)


def seal():
    """SM_FN_Seal: the Adjutant's Seal: the command frame's authority, a disc of amber glass a hand across in a ring of
    steel teeth, still warm (a Health Augmentation). Centre pivot."""
    p = Part('SM_FN_Seal', (GLOW, ALLOY, ELECTRUM))
    s0 = len(p.v)
    gem(p, (0, 0, 0), .16, .05, GLOW, GLOW_AMBER, Z, 12)
    torus(p, (0, 0, 0), .2, .035, STEEL, ALLOY, 24, 6)
    torus(p, (0, 0, 0), .2, .012, BRASS, ELECTRUM, 24, 4)
    for k in range(12):
        a = math.tau * k / 12
        gem(p, (math.cos(a) * .25, math.sin(a) * .25, 0), .03, .05, ALLOY, STEEL_DARK, (math.cos(a), math.sin(a), 0), 4)
    v = np.asarray(p.v[s0:], np.float64)
    p.v[s0:] = np.stack([v[:, 2], v[:, 1], v[:, 0]], 1).tolist()
    return sdone(p, 13063, 'centre', dust=.0, amount=.0)


def seed_tin():
    """SM_FN_SeedTin: the seed kiosk's first-day tin: a round biscuit tin 0.4 m across, cream with a red band, its lid
    a little askew (Tiller's request). Centre pivot."""
    p = Part('SM_FN_SeedTin', (ENAMEL, ALLOY))
    cylinder(p, (0, 0, -.1), .2, .17, PAINT_CREAM, ENAMEL, 24)
    cylinder(p, (0, 0, -.03), .203, .05, PAINT_TRAM, ENAMEL, 24)
    cylinder(p, (.01, 0, .07), .207, .04, STEEL_PALE, ALLOY, 24)
    return sdone(p, 13064, 'centre', dust=.0, amount=.05)


def cache():
    """SM_FN_Cache: one of the Standing Order's caches: a grey-green steel chest 0.9 m long with amber bands and a dim
    amber lamp. Centre pivot."""
    p = Part('SM_FN_Cache', (ENAMEL, ALLOY, GLOW))
    bevel_box(p, (0, 0, 0), (.3, .45, .25), PAINT_GREEN, ENAMEL, .03)
    bevel_box(p, (0, 0, .27), (.31, .46, .04), tone(PAINT_GREEN, .8), ENAMEL, .02)
    for y_ in (-.28, .28):
        bevel_box(p, (0, y_, 0), (.31, .04, .26), STRIPE_AMBER, ENAMEL, .01)
    bevel_box(p, (.31, 0, .1), (.02, .08, .06), STEEL_DARK, ALLOY, .01)
    blob(p, (.33, 0, .1), (.02, .03, .03), GLOW_AMBER, GLOW, 1, .0, 3)
    return sdone(p, 13065, 'centre', dust=.0, amount=.1)


def kiosk():
    """SM_FN_Kiosk: the seed kiosk in Orchard Square: a small glazed pavilion 6 m square and 4.2 tall: a brick plinth
    wall, iron glazing bars with half their panes, a shallow pyramid roof of green copper, a doorway 1.6 m wide in its
    front (+x: the Order's lattice stands in it), seed drawers inside. Base pivot."""
    rng = _rng(13066)
    p = Part('SM_FN_Kiosk', (PLASTER, ALLOY, CRYSTAL, ENAMEL, STONE, WOOD, CLOTH))
    R = 3.0
    gbox(p, (-R - .1, -R - .1, 0.0), (R + .1, R + .1, .2), STONE, CONCRETE_DARK, 2.0, .03)
    for (a, b) in (((-R, -R), (R, -R)), ((R, R), (-R, R)), ((-R, R), (-R, -R))):
        lo, hi = (min(a[0], b[0]) - .12, min(a[1], b[1]) - .12), (max(a[0], b[0]) + .12, max(a[1], b[1]) + .12)
        gbox(p, (lo[0], lo[1], .2), (hi[0], hi[1], 1.0), PLASTER, vary(rng, BRICK, .06), 1.2, .03)
    for y0, y1 in ((-R, -.8), (.8, R)):
        gbox(p, (R - .12, y0, .2), (R + .12, y1, 1.0), PLASTER, vary(rng, BRICK, .06), 1.2, .03)
    gbox(p, (R - .1, -.8, 2.6), (R + .1, .8, 3.0), ALLOY, PAINT_GREEN, 1.0, .02)
    def panes(a, b, skip_door=False):
        n = 6
        for k in range(n + 1):
            t = k / n
            x_, y_ = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            if skip_door and abs(y_) < .7:
                continue
            strut(p, (x_, y_, 1.0), (x_, y_, 3.0), .035, PAINT_GREEN, ALLOY, 4)
            if k < n and rng.uniform() < .5:
                x1, y1 = a[0] + (b[0] - a[0]) * (k + 1) / n, a[1] + (b[1] - a[1]) * (k + 1) / n
                if skip_door and (abs(y1) < .8 or abs(y_) < .8):
                    continue
                q = np.array([(x_, y_, 1.0), (x1, y1, 1.0), (x1, y1, 3.0), (x_, y_, 3.0)])
                p.add(q, [[0, 1, 2, 3], [3, 2, 1, 0]], vary(rng, GLASS_PALE, .1), CRYSTAL, False)
    panes((-R, -R), (R, -R))
    panes((R, R), (-R, R))
    panes((-R, R), (-R, -R))
    panes((R, -R), (R, R), True)
    gbox(p, (-R - .2, -R - .2, 3.0), (R + .2, R + .2, 3.2), ALLOY, PAINT_GREEN, 2.0, .03)
    q = np.array([(-R - .3, -R - .3, 3.2), (R + .3, -R - .3, 3.2), (R + .3, R + .3, 3.2), (-R - .3, R + .3, 3.2), (0, 0, 4.2)])
    p.add(q, [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [3, 2, 1, 0]], BRONZE, ENAMEL, False)
    for k in range(4):
        gbox(p, (-R + .2, -2.4 + k * 1.2, .2), (-R + .8, -1.4 + k * 1.2, 1.9), WOOD, vary(rng, TIMBER, .08), .5, .02)
    ivy(p, rng, (-R, R, .3), (-R * .3, R, 3.4), 30, .5)
    return sdone(p, 13066, dust=1.2, amount=.2)


# ---------------------------------------------------------------- the city's furniture

def fountain():
    """SM_FN_Fountain: a dry civic fountain 6 m across: a low stone basin, a pedestal with two bowls, moss and a little
    soil in the basin (the level may lay a disc of rainwater in it at z 0.35). Base pivot."""
    rng = _rng(13070)
    p = Part('SM_FN_Fountain', (STONE, CLOTH, RED))
    lathe(p, [(3.0, 0.0), (3.0, .6), (2.75, .6), (2.7, .2), (.0, .2)], vary(rng, CIVIC, .04), STONE, 28)
    lathe(p, [(.5, .2), (.35, .9), (.3, 1.5), (1.2, 1.75), (1.25, 1.85), (.25, 1.8), (.2, 2.5), (.6, 2.7), (.62, 2.78), (.0, 2.75)], vary(rng, CIVIC, .05), STONE, 20)
    strut(p, (0, 0, 2.75), (0, 0, 3.1), .03, RUST, RED)
    for k in range(18):
        a, d = rng.uniform(0, math.tau), rng.uniform(.8, 2.6)
        blob(p, (math.cos(a) * d, math.sin(a) * d, .22), (.35, .35, .1), vary(rng, MOSS, .25), CLOTH, 1, .3, k)
    return sdone(p, 13070, dust=1.0, amount=.25)


def bench():
    """SM_FN_Bench: a park bench 1.8 m long (y): cast-iron ends, five timber slats, two gone. Base pivot; faces +x."""
    rng = _rng(13071)
    p = Part('SM_FN_Bench', (WOOD, RED))
    for s in (-1, 1):
        y_ = s * .8
        tube(p, [(.25, y_, 0.0), (.22, y_, .42), (-.2, y_, .45), (-.3, y_, .9)], .025, RUST_DARK, RED, 5, True, False)
        strut(p, (-.22, y_, 0.0), (-.2, y_, .45), .025, RUST_DARK, RED, 5)
    for k, (x_, z_) in enumerate(((.18, .44), (.06, .45), (-.06, .455), (-.25, .62), (-.29, .82))):
        if k == 1:
            continue
        bar(p, (x_, -.9, z_), (x_, .9, z_), .09, .03, WOOD, vary(rng, TIMBER, .12), up=Z if k < 3 else X)
    return sdone(p, 13071, dust=.4, amount=.2)


def bandstand():
    """SM_FN_Bandstand: an octagonal bandstand 8 m across: a brick base 1 m tall with steps toward +x, eight iron
    posts, a railing, a bell-shaped copper roof gone green with a finial; wisteria along one eave. Base pivot."""
    rng = _rng(13072)
    p = Part('SM_FN_Bandstand', (PLASTER, WOOD, ALLOY, RED, CLOTH, STONE, ENAMEL))
    R = 4.0
    lathe(p, [(R, 0.0), (R, 1.0)], vary(rng, BRICK, .05), PLASTER, 8, smooth=False)
    cylinder(p, (0, 0, 1.0), R + .1, .08, TIMBER, WOOD, 8, smooth=False)
    for k in range(4):
        gbox(p, (R * .92 + k * .3, -1.0, 0.0), (R * .92 + (k + 1) * .3, 1.0, 1.0 - k * .25), STONE, CONCRETE, 1.0, .01)
    c8 = [(math.cos(math.tau * k / 8) * (R - .15), math.sin(math.tau * k / 8) * (R - .15)) for k in range(8)]
    for k, (x, y) in enumerate(c8):
        tube(p, [(x, y, 1.08), (x, y, 4.0)], .06, vary(rng, PAINT_GREEN, .05), ALLOY, 6, True, False)
        nx_, ny_ = c8[(k + 1) % 8]
        if k not in (0, 7):
            railing(p, (x, y, 1.08), (nx_, ny_, 1.08), .9, RUST, RED, 3.2, .02)
        strut(p, (x, y, 4.0), (nx_, ny_, 4.0), .05, PAINT_GREEN)
    lathe(p, [(R + .5, 4.0), (R * .75, 4.6), (R * .35, 5.6), (.15, 6.3), (.0, 6.9)], BRONZE, ENAMEL, 8, smooth=False)
    ivy(p, rng, (c8[2][0], c8[2][1], 4.0), (c8[3][0], c8[3][1], 4.0), 20, .6, WISTERIA)
    ivy(p, rng, (c8[5][0], c8[5][1], 1.0), (c8[5][0], c8[5][1], 4.2), 18, .45)
    return sdone(p, 13072, dust=1.2, amount=.2)


def statue():
    """SM_FN_Statue: a founder of Fallow in bronze gone green, 2.6 m, on a limestone plinth 2.4 m tall (5 m in all): a
    standing figure in a long coat, one arm out, a blank plate on the plinth; moss on the shoulders. Base pivot; faces +x."""
    rng = _rng(13073)
    p = Part('SM_FN_Statue', (STONE, ENAMEL, CLOTH, ELECTRUM))
    gbox(p, (-1.1, -1.1, 0.0), (1.1, 1.1, .4), STONE, CIVIC_DARK, 1.2, .05)
    gbox(p, (-.8, -.8, .4), (.8, .8, 2.2), STONE, vary(rng, CIVIC, .04), 1.2, .04)
    gbox(p, (-.95, -.95, 2.2), (.95, .95, 2.4), STONE, CONCRETE_PALE, 1.2, .04)
    gbox(p, (.8, -.45, 1.0), (.83, .45, 1.6), ELECTRUM, BRASS, 1.0, .0)
    z = 2.4
    lathe(p, [(.42, z), (.36, z + .9), (.3, z + 1.45), (.34, z + 1.8), (.2, z + 2.0)], BRONZE, ENAMEL, 12)
    blob(p, (0, 0, z + 2.2), (.17, .16, .2), BRONZE, ENAMEL, 2, .05, 3)
    tube(p, [(0, .32, z + 1.85), (.05, .42, z + 1.4), (.1, .4, z + 1.0)], [.1, .08, .07], BRONZE, ENAMEL, 8, True, True)
    tube(p, [(0, -.32, z + 1.85), (.4, -.5, z + 1.75), (.8, -.55, z + 1.9)], [.1, .08, .06], BRONZE, ENAMEL, 8, True, True)
    for c in ((0, .25, z + 1.98), (0, -.25, z + 1.98), (0, 0, z + 2.38)):
        blob(p, c, (.12, .12, .05), MOSS, CLOTH, 1, .3, 5)
    return sdone(p, 13073, dust=1.0, amount=.25)


def planter():
    """SM_FN_Planter: a street planter 2 m long: a concrete trough, soil, and what has seeded itself in it. Base pivot."""
    rng = _rng(13074)
    p = Part('SM_FN_Planter', (STONE, CLOTH))
    gbox(p, (-.5, -1.0, 0.0), (.5, 1.0, .7), STONE, vary(rng, CONCRETE, .05), 1.0, .06)
    for k in range(10):
        blob(p, (rng.uniform(-.3, .3), rng.uniform(-.8, .8), .75 + rng.uniform(0, .3)), (.3, .3, .3), vary(rng, IVY_LIGHT if k % 3 else POPPY, .15), CLOTH, 1, .3, k)
    return sdone(p, 13074, dust=.5, amount=.2)


def bus_stop():
    """SM_FN_BusStop: a tram shelter 4 m long (y), 1.6 deep, 2.6 tall: steel posts, a cantilever roof, a back of three
    glass panes (one left), a bench rail; open toward +x. Base pivot."""
    rng = _rng(13075)
    p = Part('SM_FN_BusStop', (ALLOY, CRYSTAL, RED))
    for y_ in (-1.9, 0.0, 1.9):
        tube(p, [(-.7, y_, 0.0), (-.7, y_, 2.5)], .05, vary(rng, PAINT_GREEN, .05), ALLOY, 6, True, False)
        strut(p, (-.7, y_, 2.5), (.8, y_, 2.6), .04, PAINT_GREEN)
    gbox(p, (-.85, -2.1, 2.52), (.9, 2.1, 2.6), RED, vary(rng, RUST_PALE, .08), 2.0, .01)
    q = np.array([(-.7, -1.85, .4), (-.7, -.05, .4), (-.7, -.05, 2.3), (-.7, -1.85, 2.3)])
    p.add(q, [[0, 1, 2, 3], [3, 2, 1, 0]], GLASS_PALE, CRYSTAL, False)
    bar(p, (-.45, -1.8, .5), (-.45, 1.8, .5), .25, .04, ALLOY, STEEL_DARK)
    return sdone(p, 13075, dust=.5, amount=.2, centre_xy=False)


def _car(name, seed, L, W, H, colour, kind):
    """A car left where it stopped eleven years ago: body, cabin and glass, four flat tyres, rust along the sills,
    moss on the roof. x along it, front +x. kind 0 sedan, 1 van, 2 hatchback."""
    rng = _rng(seed)
    p = Part(name, (ENAMEL, CRYSTAL, ROCK, RED, CLOTH))
    paint = vary(rng, colour, .06)
    for x_ in (L * .32, -L * .3):
        for s in (-1, 1):
            _wheel(p, (x_, s * (W / 2 - .12), .27), .3, .2)
    belt = .85 if kind != 1 else 1.0
    bevel_box(p, (0, 0, (.25 + belt) / 2), (L / 2, W / 2, (belt - .25) / 2), paint, ENAMEL, .1)
    gbox(p, (-L / 2 + .05, -W / 2 - .01, .22), (L / 2 - .05, W / 2 + .01, .36), RED, vary(rng, RUST, .1), 2.0, .02)
    if kind == 0:
        c0, c1, t0, t1 = -L * .3, L * .16, -L * .2, L * .04
    elif kind == 1:
        c0, c1, t0, t1 = -L * .49, L * .3, -L * .48, L * .2
    else:
        c0, c1, t0, t1 = -L * .46, L * .14, -L * .4, L * .02
    q = np.array([(c0, -W / 2 + .06, belt), (c1, -W / 2 + .06, belt), (c1, W / 2 - .06, belt), (c0, W / 2 - .06, belt),
                  (t0, -W / 2 + .16, H), (t1, -W / 2 + .16, H), (t1, W / 2 - .16, H), (t0, W / 2 - .16, H)])
    p.add(q, [[4, 5, 6, 7]], tone(paint, .9), ENAMEL, False)
    p.add(q, [[0, 1, 5, 4], [2, 3, 7, 6]], vary(rng, GLASS, .15), CRYSTAL, False)
    p.add(q, [[1, 2, 6, 5], [3, 0, 4, 7]], vary(rng, GLASS, .15), CRYSTAL, False)
    for (i, j) in ((0, 4), (1, 5), (2, 6), (3, 7)):
        strut(p, tuple(q[i]), tuple(q[j]), .04, paint, ENAMEL, 4)
    for k in range(7):
        blob(p, (rng.uniform(t0, t1), rng.uniform(-W / 2 + .3, W / 2 - .3), H + .02), (.22, .22, .06), vary(rng, MOSS, .2), CLOTH, 1, .3, k)
    return sdone(p, seed, dust=.6, amount=.35)


def car0():
    """SM_FN_Car0: a sedan, 4.5 by 1.8 by 1.4 m, faded blue."""
    return _car('SM_FN_Car0', 13080, 4.5, 1.8, 1.4, PAINT_BLUE, 0)


def car1():
    """SM_FN_Car1: a delivery van, 5.0 by 1.9 by 2.1 m, white."""
    return _car('SM_FN_Car1', 13081, 5.0, 1.9, 2.1, PAINT_WHITE, 1)


def car2():
    """SM_FN_Car2: a hatchback, 3.9 by 1.7 by 1.45 m, ochre."""
    return _car('SM_FN_Car2', 13082, 3.9, 1.7, 1.45, PAINT_OCHRE, 2)


def lamp():
    """SM_FN_Lamp: a street lamp 7 m tall: a fluted green iron column on a concrete foot, a swan-neck arm toward +x, a
    glass lantern gone dark (nobody has lit Fallow in eleven years). Base pivot."""
    rng = _rng(13083)
    p = Part('SM_FN_Lamp', (ALLOY, CRYSTAL, STONE))
    cylinder(p, (0, 0, 0), .3, .35, CONCRETE_DARK, STONE, 10)
    tube(p, [(0, 0, .35), (0, 0, 1.2), (0, 0, 6.4)], [.14, .09, .06], vary(rng, PAINT_GREEN, .05), ALLOY, 10, True, True)
    tube(p, [(0, 0, 6.4), (.2, 0, 6.9), (.8, 0, 7.0), (1.2, 0, 6.7)], .04, PAINT_GREEN, ALLOY, 6, True, False)
    gem(p, (1.2, 0, 6.45), .18, .12, CRYSTAL, GLASS_PALE, Z, 6, low=.35)
    return sdone(p, 13083, dust=.5, amount=.2, centre_xy=False)


MESHES = [block0, block1, block2, block3, tram, tram_mast, pier, repeater, breaker, barricade, horn, footbridge, rock, bowl_stair, stage_shell, walk,
          signal_span, cabin, shed, wall, gate, shutter, cipher, clock, clock_door, seal, seed_tin, cache, kiosk, fountain, bench, bandstand, statue,
          planter, bus_stop, car0, car1, car2, lamp]
CONTRACT = {
    'SM_FN_Block0': {'pivot': 'any', 'roof': 18.0},
    'SM_FN_Block1': {'pivot': 'any', 'roof': 10.95},
    'SM_FN_Block2': {'pivot': 'any', 'roof': 28.8},
    'SM_FN_Block3': {'pivot': 'any', 'roof': 5.3},
    'SM_FN_Barricade': {'size': (1.0, 8.0, 0), 'tol': .1},
    'SM_FN_Footbridge': {'pivot': 'any', 'size': (16.0, 0, 0), 'tol': .05},
    'SM_FN_SignalSpan': {'pivot': 'any', 'size': (16.0, 0, 0), 'tol': .05},
    'SM_FN_Walk': {'size': (12.0, 0, 0), 'tol': .05},
    'SM_FN_BowlStair': {'size': (20.0, 0, 0), 'tol': .03},
    'SM_FN_Rock': {'size': (0, 0, plan.LIDO_DEPTH + .9), 'tol': .05},
    'SM_FN_Pier': {'size': (0, 0, plan.CUT_DEPTH + .3), 'tol': .1},
    'SM_FN_Shed': {'size': (60.0, 0, 0), 'tol': .06},
    'SM_FN_Wall': {'size': (0, 12.6, 0), 'tol': .03},
    'SM_FN_Clock': {'pivot': 'centre'}, 'SM_FN_Seal': {'pivot': 'centre'}, 'SM_FN_SeedTin': {'pivot': 'centre'}, 'SM_FN_Cache': {'pivot': 'centre'},
    'SM_FN_TramMast': {'pivot': 'any'}, 'SM_FN_Lamp': {'pivot': 'any'}, 'SM_FN_BusStop': {'pivot': 'any'}, 'SM_FN_StageShell': {'pivot': 'any'},
}
