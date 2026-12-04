"""Fallow's own plants (level 13): flowering cherries, ivy, wisteria and meadow flowers; everything else that grows in
Fallow is the Grove's (trees, grass, ferns, scans) and the Conclave's (flowers). Foliage is solid faceted clusters on
the CLOTH slot (two-sided leaves and petals, the vertex colour is the leaf's or the blossom's); wood on WOOD. They
import without collision. Base pivots unless said.
"""
from kit import *  # noqa: F401,F403
from structures import _rng, arr, unit, ivy, gem, Z  # noqa: F401


def _cherry(name, seed, height, spread, colour):
    """A flowering cherry: a short trunk forking low into five or six limbs that spread wide, and on them clouds of
    blossom with a little young leaf showing through."""
    rng = _rng(seed)
    p = Part(name, (WOOD, CLOTH))
    fork = height * .28
    tube(p, [(0, 0, 0), (rng.uniform(-.1, .1), rng.uniform(-.1, .1), fork * .6), (0, 0, fork)], [height * .035, height * .028, height * .024], vary(rng, TWIG, .1),
         WOOD, 8, True, True)
    limbs = 6
    for k in range(limbs):
        a = math.tau * k / limbs + rng.uniform(-.3, .3)
        reach = spread * rng.uniform(.55, 1.0)
        tip = arr((math.cos(a) * reach, math.sin(a) * reach, height * rng.uniform(.62, .9)))
        mid = arr((math.cos(a) * reach * .45, math.sin(a) * reach * .45, fork + (tip[2] - fork) * .6))
        tube(p, [(0, 0, fork), tuple(mid), tuple(tip)], [height * .02, height * .012, height * .004], vary(rng, TWIG, .1), WOOD, 5, True, True)
        for j in range(3):
            t = rng.uniform(.4, .9)
            b0 = mid + (tip - mid) * t
            b1 = b0 + arr((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-.1, .5))) * spread * .3
            tube(p, [tuple(b0), tuple(b1)], [height * .007, height * .003], TWIG, WOOD, 4, False, True)
            for i in range(5):
                c = b0 + (b1 - b0) * rng.uniform(.2, 1.1) + rng.normal(0, spread * .07, 3)
                r = spread * rng.uniform(.1, .2)
                leaf = rng.uniform() < .12
                blob(p, tuple(c), (r, r, r * .7), vary(rng, IVY_LIGHT if leaf else colour, .06), CLOTH, 1, .35, int(rng.integers(0, 999)))
        for i in range(6):
            c = mid + (tip - mid) * rng.uniform(.3, 1.05) + rng.normal(0, spread * .06, 3)
            r = spread * rng.uniform(.12, .22)
            blob(p, tuple(c), (r, r, r * .7), vary(rng, colour, .06), CLOTH, 1, .35, int(rng.integers(0, 999)))
    finish(p, True, False, False)
    return p


def blossom0():
    """SM_FV_Blossom0: a flowering cherry 7 m tall, pink."""
    return _cherry('SM_FV_Blossom0', 13301, 7.0, 4.2, BLOSSOM)


def blossom1():
    """SM_FV_Blossom1: an old flowering cherry 10 m tall, white going pink."""
    return _cherry('SM_FV_Blossom1', 13302, 10.0, 6.0, BLOSSOM_WHITE)


def ivy0():
    """SM_FV_Ivy0: a hanging curtain of ivy 4 m wide (y) and 6 m long: its pivot at the middle of its top edge, it
    hangs down -z against a wall behind it (-x) and faces +x; ragged at the foot, a few stems showing."""
    rng = _rng(13303)
    p = Part('SM_FV_Ivy0', (WOOD, CLOTH))
    for k in range(9):
        y_ = -1.9 + k * 3.8 / 8 + rng.uniform(-.15, .15)
        length = rng.uniform(3.2, 6.0)
        pts = [(.05, y_ + rng.uniform(-.15, .15) * i, -length * i / 4) for i in range(5)]
        tube(p, pts, .02, TWIG, WOOD, 4, False, True)
        for i in range(int(length * 3.2)):
            z = -rng.uniform(0, length)
            r = rng.uniform(.18, .34) * (1.0 - .3 * (-z / 6.0))
            blob(p, (.12 + rng.uniform(0, .12), y_ + rng.uniform(-.3, .3), z), (r * .5, r, r), vary(rng, IVY if rng.uniform() < .65 else IVY_LIGHT, .15), CLOTH, 1, .3,
                 int(rng.integers(0, 999)))
    return p


def ivy1():
    """SM_FV_Ivy1: a creeping mat of ivy about 5 m across, lying on whatever is under it (a roof, a pavement, rubble),
    0.4 m deep, ragged at its edge. Base pivot."""
    rng = _rng(13304)
    p = Part('SM_FV_Ivy1', (CLOTH,))
    for k in range(120):
        a, d = rng.uniform(0, math.tau), 2.5 * math.sqrt(rng.uniform(0, 1)) * rng.uniform(.6, 1.0)
        r = rng.uniform(.2, .42)
        blob(p, (math.cos(a) * d, math.sin(a) * d, r * .4), (r, r, r * .45), vary(rng, IVY if rng.uniform() < .6 else IVY_LIGHT, .15), CLOTH, 1, .3, k)
    finish(p, True, False, False)
    return p


def ivy2():
    """SM_FV_Ivy2: ivy wrapped round a column, a pole or a trunk: a sleeve about 1 m across and 8 m tall, thick at the
    foot and thinning upward, the middle left hollow (0.25 m) for what it climbs. Base pivot."""
    rng = _rng(13305)
    p = Part('SM_FV_Ivy2', (CLOTH,))
    for k in range(130):
        z = 8.0 * rng.uniform(0, 1) ** 1.4
        a = rng.uniform(0, math.tau)
        d = .32 + .12 * (1 - z / 8.0)
        r = rng.uniform(.16, .3) * (1.0 - .35 * z / 8.0)
        blob(p, (math.cos(a) * d, math.sin(a) * d, z + r), (r, r, r), vary(rng, IVY if rng.uniform() < .6 else IVY_LIGHT, .15), CLOTH, 1, .3, k)
    finish(p, True, False, False)
    return p


def _meadow(name, seed, colour, height):
    """A clump of meadow flowers about half a metre across: a dozen thin stems, each with a small bright head, a few
    leaves low down."""
    rng = _rng(seed)
    p = Part(name, (CLOTH,))
    for k in range(13):
        a, d = rng.uniform(0, math.tau), rng.uniform(0, .22)
        h = height * rng.uniform(.6, 1.0)
        base = arr((math.cos(a) * d, math.sin(a) * d, 0.0))
        top = base + arr((math.cos(a) * .08, math.sin(a) * .08, h))
        side = arr((-math.sin(a), math.cos(a), 0.0)) * .006
        p.add(np.array([base - side, base + side, top + side, top - side]), [[0, 1, 2, 3], [3, 2, 1, 0]], vary(rng, STEM, .15), CLOTH, False)
        gem(p, tuple(top), .045, .02, CLOTH, vary(rng, colour, .08), Z, 6)
        if k % 3 == 0:
            lf = base + arr((math.cos(a + 1.0) * .12, math.sin(a + 1.0) * .12, h * .3))
            p.add(np.array([base, lf + side * 6, lf - side * 6]), [[0, 1, 2], [2, 1, 0]], vary(rng, STEM, .2), CLOTH, False)
    finish(p, True, False, False)
    return p


def meadow0():
    """SM_FV_Meadow0: poppies, 0.6 m."""
    return _meadow('SM_FV_Meadow0', 13306, POPPY, .6)


def meadow1():
    """SM_FV_Meadow1: cornflowers, 0.55 m."""
    return _meadow('SM_FV_Meadow1', 13307, CORNFLOWER, .55)


def meadow2():
    """SM_FV_Meadow2: buttercups, 0.4 m."""
    return _meadow('SM_FV_Meadow2', 13308, BUTTERCUP, .4)


def wisteria():
    """SM_FV_Wisteria: a swag of wisteria 6 m long (y): a woody rope sagging between its ends, leaves along it, and
    racemes of violet flower hanging up to 2 m under it. Pivot: the middle of the line between its ends (it hangs -z)."""
    rng = _rng(13309)
    p = Part('SM_FV_Wisteria', (WOOD, CLOTH))
    line = [(0.0, -3.0 + 6.0 * t, -.5 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 9)]
    tube(p, line, .04, TWIG, WOOD, 5, True, True)
    for k in range(40):
        t = rng.uniform(.02, .98)
        y_, z_ = -3.0 + 6.0 * t, -.5 * math.sin(math.pi * t)
        r = rng.uniform(.14, .26)
        blob(p, (rng.uniform(-.2, .2), y_, z_ + rng.uniform(0, .15)), (r, r, r * .6), vary(rng, IVY_LIGHT, .15), CLOTH, 1, .3, k)
    for k in range(26):
        t = rng.uniform(.04, .96)
        y_, z_ = -3.0 + 6.0 * t, -.5 * math.sin(math.pi * t)
        length = rng.uniform(.5, 1.5)
        x_ = rng.uniform(-.2, .2)
        for i in range(4):
            f = i / 3
            r = .11 * (1 - .6 * f)
            blob(p, (x_, y_, z_ - .15 - length * f), (r, r, r * 1.6), vary(rng, WISTERIA, .1), CLOTH, 1, .2, k * 7 + i)
    return p


MESHES = [blossom0, blossom1, ivy0, ivy1, ivy2, meadow0, meadow1, meadow2, wisteria]
CONTRACT = {'SM_FV_Ivy0': {'pivot': 'any'}, 'SM_FV_Wisteria': {'pivot': 'any'}}
