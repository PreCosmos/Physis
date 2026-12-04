"""Eschatia's own growth (level 14): great crystal spires, ground crystal (the Pale's ground cover), Arche's twilight
flowers and the small stones adrift in the air. Everything else that grows here is the Grove's and the Conclave's (the
level build gives it the crystallised look inside the Pale) and Kathodos's crystal clusters. No collision except the
spires. Base pivots unless said.
"""
from kit import *  # noqa: F401,F403
from structures import _rng, arr, unit, gem, crystal, _fig, Z, TAU  # noqa: F401


def _spire(name, seed, height, count, foot):
    """A great spire: Kathodos's cluster builder (one tall crystal, lesser ones grown against it and round its foot, a
    rock foot, light in its seams), in Eschatia's colder light."""
    p = _fig._cluster(name, height, seed, count, .55, foot, great=True)
    return p


def spire0():
    """SM_ZV_Spire0: a crystal spire 8 m tall."""
    return _spire('SM_ZV_Spire0', 14101, 8.0, 9, (3.2, 1.0))


def spire1():
    """SM_ZV_Spire1: a crystal spire 14 m tall."""
    return _spire('SM_ZV_Spire1', 14102, 14.0, 11, (5.0, 1.6))


def spire2():
    """SM_ZV_Spire2: a crystal spire 24 m tall."""
    return _spire('SM_ZV_Spire2', 14103, 24.0, 13, (7.5, 2.4))


def _shard(k):
    """SM_ZV_Shard<k>: ground crystal: a low clump of three to five plain prisms, 0.3 to 1 m (very few triangles: it is
    scattered by the ten thousand)."""
    height, n, spread = ((.32, 3, .16), (.6, 4, .24), (1.0, 5, .34))[k]
    rng = _rng(14110 + k)
    p = Part('SM_ZV_Shard%d' % k, (CRYSTAL,))
    for j in range(n):
        a = TAU * j / n + rng.uniform(-.5, .5)
        d = spread * (0.0 if j == 0 else rng.uniform(.5, 1.0))
        ln = height * (1.0 if j == 0 else rng.uniform(.35, .75))
        lean = arr((math.cos(a) * rng.uniform(.1, .6), math.sin(a) * rng.uniform(.1, .6), 1.0)) if j else arr((rng.uniform(-.1, .1), rng.uniform(-.1, .1), 1.0))
        lean = lean / np.linalg.norm(lean)
        base = arr((math.cos(a) * d, math.sin(a) * d, -.04))
        tip = base + lean * (ln + .04)
        hue = rng.uniform(0, 1)
        c0 = tone(mix(CRYSTAL_VIOLET, CRYSTAL_ICE, hue), .6)
        sides = 5 if j == 0 else 4
        start = len(p.v)
        prism(p, base, tip, ln * rng.uniform(.13, .18), c0, CRYSTAL, sides, rng.uniform(.25, .4), False)
        cols = np.asarray(p.c[start:], np.float64)                   # paler toward the point
        cols[sides:2 * sides, :3] = np.asarray(mix(c0, CRYSTAL_PALE, .5))[:3]
        cols[2 * sides, :3] = np.asarray(CRYSTAL_PALE)[:3]
        p.c[start:] = cols.tolist()
        p.f.pop()                                                    # no face underneath: it stands in the ground
        p.m.pop()
        p.s.pop()
    v = np.asarray(p.v, np.float64)
    p.v = (v - np.array([0, 0, v[:, 2].min()])).tolist()
    return p


def shard(k):
    return _shard(k)


def _glow(k):
    """SM_ZV_Glow<k>: Arche's twilight flowers: a clump about 0.4 m of thin stalks, each with a small lit bell (glow slot),
    a few narrow leaves at the foot. 0 cyan bells, 1 violet-rose lanterns (taller), 2 amber buds (low, many)."""
    light, n, height, r = ((GLOW_FLOWER, 5, .42, .11), (GLOW_FLOWER2, 4, .55, .09), (GLOW_FLOWER3, 7, .28, .14))[k]
    rng = _rng(14120 + k)
    p = Part('SM_ZV_Glow%d' % k, (CLOTH, GLOW))
    for j in range(n):
        a = TAU * j / n + rng.uniform(-.4, .4)
        d = r * rng.uniform(.2, 1.0)
        h = height * rng.uniform(.6, 1.0)
        foot = arr((math.cos(a) * d * .4, math.sin(a) * d * .4, 0))
        top = arr((math.cos(a) * d * 1.6, math.sin(a) * d * 1.6, h))
        mid = (foot + top) / 2 + arr((0, 0, h * .12))
        tube(p, [foot, mid, top], [.007, .005, .004], vary(rng, STALK, .15), CLOTH, 3, False, True)
        nod = top + arr((math.cos(a) * .03, math.sin(a) * .03, -.03))
        gem(p, nod, .028 if k != 1 else .034, .03 if k != 1 else .06, GLOW, tone(light, rng.uniform(.75, 1.0)), Z, 4, low=.045 if k != 1 else .05)
    for j in range(4):                        # leaves: narrow blades, two-sided
        a = TAU * j / 4 + rng.uniform(-.5, .5)
        e, s = arr((math.cos(a), math.sin(a), 0)), arr((-math.sin(a), math.cos(a), 0))
        ln, w = rng.uniform(.12, .2), .022
        q = arr([s * -w, s * w, e * ln * .6 + s * w * .8 + arr((0, 0, ln * .7)), e * ln + arr((0, 0, ln * .75)), e * ln * .6 - s * w * .8 + arr((0, 0, ln * .7))])
        c = vary(rng, mix(LEAF_TEAL, LEAF_INDIGO, rng.uniform(0, .6)), .15)
        p.add(q, [[0, 1, 2, 3, 4], [4, 3, 2, 1, 0]], c, CLOTH, False)
    return p


def glow_flower(k):
    return _glow(k)


def _float(k):
    """SM_ZV_Float<k>: a stone adrift in the air, 1 to 3 m: broken rock, flat-ish on top, crystal grown from its
    underside. Centre pivot."""
    size, n = ((1.0, 3), (1.8, 4), (3.0, 6))[k]
    rng = _rng(14130 + k)
    p = Part('SM_ZV_Float%d' % k, (ROCK, CRYSTAL))
    blob(p, (0, 0, 0), (size * .5, size * .42, size * .3), mix(MOUNTAIN, MOUNTAIN_PALE, .45), ROCK, 2 if k else 1, .34, 14130 + k, smooth=False,
         shade=lambda v: .7 + .5 * np.clip(v[:, 2] / (size * .3), -1, 1) * .5 + .25 * noise2(v[:, 0] * 3, v[:, 1] * 3, 5 + k))
    v = np.asarray(p.v, np.float64)
    v[:, 2] = np.where(v[:, 2] > size * .14, size * .14 + (v[:, 2] - size * .14) * .25, v[:, 2])      # the top worn flat
    p.v = v.tolist()
    for j in range(n):
        a = rng.uniform(0, TAU)
        d = size * rng.uniform(.05, .3)
        ln = size * rng.uniform(.25, .6)
        c0 = tone(mix(CRYSTAL_VIOLET, CRYSTAL_ICE, rng.uniform(0, 1)), .65)
        crystal(p, (math.cos(a) * d, math.sin(a) * d, -size * .16), unit((math.cos(a) * .3, math.sin(a) * .3, -1.0)), ln * .13, ln, rng, c0, mix(c0, CRYSTAL_PALE, .6),
                segs=1)
    centre(p)
    return p


def float_stone(k):
    return _float(k)


MESHES = [spire0, spire1, spire2, shard, glow_flower, float_stone]
VARIANTS = {shard: 3, glow_flower: 3, float_stone: 3}
CONTRACT = {'SM_ZV_Spire0': {'size': (0, 0, 8.0), 'tol': .03}, 'SM_ZV_Spire1': {'size': (0, 0, 14.0), 'tol': .03}, 'SM_ZV_Spire2': {'size': (0, 0, 24.0), 'tol': .03},
            'SM_ZV_Float0': {'pivot': 'centre'}, 'SM_ZV_Float1': {'pivot': 'centre'}, 'SM_ZV_Float2': {'pivot': 'centre'},
            'SM_ZV_Shard0': {'offset': True}, 'SM_ZV_Shard1': {'offset': True}, 'SM_ZV_Shard2': {'offset': True},
            'SM_ZV_Glow0': {'offset': True}, 'SM_ZV_Glow1': {'offset': True}, 'SM_ZV_Glow2': {'offset': True}}
