"""Ardent's desert plants (level 11): creosote scrub, saltbush and dry tufts. Instanced by the thousand, so they are
light: twigs as thin tubes, leaves as small faceted clusters (no atlas cards), all the dusty olive and straw of a
plant that has not been watered in eleven years. Base pivots; WOOD for the twigs, CLOTH for the foliage (MI_AD_Leaf).
"""
from kit import *  # noqa: F401,F403
from structures import _rng, arr  # noqa: F401

TWIG = col(.200, .150, .100)
OLIVE = col(.250, .260, .150)
SAGE = col(.380, .400, .300)
STRAW = col(.560, .470, .300)


def _shrub(name, seed, height, spread, leaves, leaf_colour, stems):
    rng = _rng(seed)
    p = Part(name, (WOOD, CLOTH))
    for k in range(stems):
        a = rng.uniform(0, math.tau)
        lean = rng.uniform(.25, .7)
        top = arr((math.cos(a) * spread * lean, math.sin(a) * spread * lean, height * rng.uniform(.7, 1.0)))
        mid = top * .5 + arr((rng.uniform(-.1, .1), rng.uniform(-.1, .1), 0))
        tube(p, [(0, 0, 0), tuple(mid), tuple(top)], [.025 * height, .015 * height, .006 * height], vary(rng, TWIG, .1), WOOD, 4, True, False)
        for j in range(leaves):
            t = rng.uniform(.45, 1.0)
            c = mid * (1 - t) * 2 if t < .5 else mid + (top - mid) * (t - .5) * 2
            c = c + arr((rng.uniform(-.12, .12), rng.uniform(-.12, .12), rng.uniform(-.05, .08))) * spread
            blob(p, tuple(c), tuple(arr((.09, .09, .07)) * spread * rng.uniform(.6, 1.2)), vary(rng, leaf_colour, .12), CLOTH, 1, .25, int(rng.integers(0, 99)))
    finish(p, True, True, False)
    return p


def scrub0():
    """SM_DN_Scrub0: a creosote bush, 1.3 m: many thin stems fanning out, small dark olive leaf clusters at their ends."""
    return _shrub('SM_DN_Scrub0', 11301, 1.3, 1.1, 3, OLIVE, 14)


def scrub1():
    """SM_DN_Scrub1: a low saltbush, 0.6 m, dense and grey-green."""
    return _shrub('SM_DN_Scrub1', 11302, .6, .9, 4, SAGE, 10)


def tuft():
    """SM_DN_Tuft: a tuft of dry grass, 0.45 m: straw blades bending out from a tight base."""
    rng = _rng(11303)
    p = Part('SM_DN_Tuft', (CLOTH,))
    for k in range(26):
        a = rng.uniform(0, math.tau)
        lean = rng.uniform(.15, .5)
        h = rng.uniform(.25, .48)
        tip = arr((math.cos(a) * lean * h, math.sin(a) * lean * h, h))
        side = arr((-math.sin(a), math.cos(a), 0.0)) * .008
        base = arr((math.cos(a) * .02, math.sin(a) * .02, 0.0))
        mid = base + (tip - base) * .55 + arr((0, 0, .03))
        pts = np.array([base - side, base + side, mid + side * .7, tip, mid - side * .7])
        p.add(pts, [[0, 1, 2, 4], [4, 2, 3], [4, 2, 1, 0], [3, 2, 4]], vary(rng, STRAW, .15), CLOTH, False)
    finish(p, True, True, False)
    return p


MESHES = [scrub0, scrub1, tuft]
CONTRACT = {}
