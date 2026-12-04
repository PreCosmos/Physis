"""Mneme's own growth (level 15): what ice does by itself on an airless moon. Frost flowers (the plain's ground cover,
by the ten thousand: very few triangles), penitents (ice blades in fields, all leaning toward the low sun: their lean
is local +x), seracs for the ridges, the Rift's lips and the Mirror's rim, and ice boulders. Years later the Grove's
grass and flowers take the plain (the level's after-set); these are the before. No collision except the seracs and the
largest blades and boulders. Base pivots.
"""
from kit import *  # noqa: F401,F403
from structures import _rng, arr, unit, gem, loft, crystal, Z, TAU  # noqa: F401


def frost(k):
    """SM_XV_Frost<k>: a frost flower: a clump 0.2 to 0.5 m of thin ice feathers standing out of the ground, two-sided,
    each a bent blade of two triangles. 0: five low feathers (0.22 m); 1: six (0.34 m); 2: eight, taller, a rosette
    (0.5 m)."""
    n, height, spread = ((5, .22, .12), (6, .34, .16), (8, .5, .2))[k]
    rng = _rng(15110 + k)
    p = Part('SM_XV_Frost%d' % k, (PLASTER,))
    for j in range(n):
        a = TAU * j / n + rng.uniform(-.35, .35)
        e, s = arr((math.cos(a), math.sin(a), 0)), arr((-math.sin(a), math.cos(a), 0))
        h = height * (1.0 if j == 0 else rng.uniform(.55, .95))
        lean = rng.uniform(.25, .7) if j else .1
        w = h * rng.uniform(.16, .26)
        foot = e * spread * rng.uniform(.1, .5) - arr((0, 0, .02))
        mid = foot + e * h * lean * .45 + arr((0, 0, h * .55))
        tip = foot + e * h * lean + arr((0, 0, h))
        q = arr([foot - s * w * .5, foot + s * w * .5, mid + s * w, mid - s * w, tip])
        c0, c1 = vary(rng, FROST_BLUE, .08), vary(rng, FROST, .05)
        cols = np.array([c0, c0, c1, c1, np.minimum(np.asarray(c1) * 1.05, .9)])
        p.add(q, [[0, 1, 2, 3], [3, 2, 4], [3, 2, 1, 0], [4, 2, 3]], cols, PLASTER, False)
    v = np.asarray(p.v, np.float64)
    p.v = (v - np.array([0, 0, v[:, 2].min()])).tolist()
    return p


def penitent(k):
    """SM_XV_Penitent<k>: ice blades, 1, 2 and 3 m: a row of thin wedges of clear ice leaning toward +x (the scatter
    turns that to the sun), each with a hollow cut on its sunward face, rime along its crest."""
    height, n = ((1.0, 3), (2.0, 4), (3.0, 5))[k]
    rng = _rng(15120 + k)
    p = Part('SM_XV_Penitent%d' % k, (CRYSTAL, PLASTER))
    for j in range(n):
        h = height * (1.0 if j == 0 else rng.uniform(.5, .9))
        y = (j - (n - 1) / 2) * height * .34 + rng.uniform(-.08, .08) * height
        x = rng.uniform(-.2, .2) * height
        w, t = h * rng.uniform(.2, .3), h * rng.uniform(.1, .15)
        lean = h * rng.uniform(.22, .38)
        foot = arr([(x - t, y - w, -.06), (x + t, y - w, -.06), (x + t, y + w, -.06), (x - t, y + w, -.06)])
        mid = arr([(x - t * .7 + lean * .5, y - w * .7, h * .5), (x + t * .2 + lean * .5, y - w * .55, h * .5), (x + t * .2 + lean * .5, y + w * .55, h * .5),
                   (x - t * .7 + lean * .5, y + w * .7, h * .5)])
        crest = arr([(x + lean, y - w * .25, h), (x + lean * 1.04, y + w * .25, h * .97)])
        c0 = vary(rng, tone(ICE_DEEP, 1.3), .1)
        c1 = vary(rng, ICE, .06)
        pts = np.concatenate([foot, mid, crest])
        faces = [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 8], [5, 6, 9, 8], [6, 7, 9], [7, 4, 8, 9]]
        cols = np.array([c0] * 4 + [c1] * 4 + [np.asarray(ICE_PALE)] * 2)
        p.add(pts, faces, cols, CRYSTAL, False)
        rim = arr([crest[0] + arr((0, 0, .0)), crest[1], crest[1] + arr((.0, 0, h * .05)), crest[0] + arr((0, 0, h * .06))])
        p.add(rim, [[0, 1, 2, 3], [3, 2, 1, 0]], vary(rng, FROST, .04), PLASTER, False)
    v = np.asarray(p.v, np.float64)
    v[:, 2] -= v[:, 2].min()
    v[:, 2] *= height / v[:, 2].max()
    p.v = v.tolist()
    return p


def _serac(name, seed, height, count, foot):
    """A serac: a leaning stack of broken ice columns, the tallest `height`, each a five- to seven-sided faceted prism
    that widens and cracks toward the ground; deep blue in the cracks, clear above, rime on the caps; rubble at its
    foot."""
    rng = _rng(seed)
    p = Part(name, (CRYSTAL, TILE, PLASTER))
    for j in range(count):
        main = j == 0
        h = height if main else height * rng.uniform(.3, .78)
        a = rng.uniform(0, TAU)
        d = 0.0 if main else foot * rng.uniform(.35, 1.0)
        base = arr((math.cos(a) * d, math.sin(a) * d, 0))
        sides = int(rng.integers(5, 8))
        r0 = (foot * .5 if main else foot * rng.uniform(.2, .36)) * (1.0 if main else h / height + .3)
        lean = arr((rng.uniform(-.12, .12), rng.uniform(-.12, .12), 0)) * h + (arr((math.cos(a), math.sin(a), 0)) * h * .1 if not main else 0)
        ang = np.linspace(0, TAU, sides, endpoint=False) + rng.uniform(0, 1)
        rings, cols = [], []
        levels = (0.0, .28, .62, .9, 1.0)
        for li, t in enumerate(levels):
            rr = r0 * (1 - .45 * t ** 1.3) * (1 + .18 * rng.uniform(-1, 1, sides)) * (.55 if li == len(levels) - 1 else 1.0)
            c = base + lean * t ** 1.4
            off = arr((rng.uniform(-.05, .05), rng.uniform(-.05, .05), 0)) * r0 * (li > 0)
            tilt = rng.uniform(-.04, .04, sides) * h * (0 < li < len(levels) - 1)
            rings.append(np.stack([c[0] + off[0] + np.cos(ang) * rr, c[1] + off[1] + np.sin(ang) * rr, np.full(sides, h * t) + tilt], 1))
            cols.append(np.asarray(mix(tone(ICE_DEEP, 1.1), ICE, min(1.0, t * 1.5)), np.float64))
        if main:
            rings[-1][:, 2] = height
        start = len(p.v)
        loft(p, np.array(rings), CRYSTAL, np.array(cols), '')
        c = np.asarray(p.c[start:], np.float64)
        c[:, :3] = np.minimum(c[:, :3] * (.8 + .4 * rng.uniform(0, 1, len(c)))[:, None], .9)
        p.c[start:] = c.tolist()
        top = rings[-1]
        ctr = top.mean(0) + arr((0, 0, h * .0))
        p.add(np.concatenate([[ctr], top]), [[0, 1 + i, 1 + (i + 1) % sides] for i in range(sides)], vary(rng, FROST, .05), PLASTER, False)
        if main or rng.uniform() < .5:           # a crack: a dark blue sliver let into one face
            i = int(rng.integers(0, sides))
            a0, a1 = rings[0][i], rings[2][i]
            b0, b1 = rings[0][(i + 1) % sides], rings[2][(i + 1) % sides]
            m0, m1 = a0 * .55 + b0 * .45, a1 * .5 + b1 * .5
            out = unit(arr(((m0 - base)[0], (m0 - base)[1], 0.0))) * .03
            q = arr([m0 - (b0 - a0) * .06, m0 + (b0 - a0) * .06, m1 + (b1 - a1) * .02, m1 - (b1 - a1) * .02]) + out
            p.add(q, [[0, 1, 2, 3], [3, 2, 1, 0]], ICE_NIGHT, TILE, False)
    for k in range(int(4 + foot * 2)):          # rubble
        a, d = rng.uniform(0, TAU), foot * rng.uniform(.6, 1.25)
        r = foot * rng.uniform(.06, .16)
        blob(p, (math.cos(a) * d, math.sin(a) * d, r * .4), (r, r * rng.uniform(.6, 1.0), r * .7), vary(rng, ICE, .1), CRYSTAL, 1, .3, seed + k, smooth=False)
    v = np.asarray(p.v, np.float64)
    v[:, 2] -= v[:, 2].min()
    v[:, 2] *= height / v[:, 2].max()
    p.v = v.tolist()
    ao(p, 0, height * .25, .7)
    return p


def ice_spire0():
    """SM_XV_IceSpire0: a serac 8 m tall."""
    return _serac('SM_XV_IceSpire0', 15101, 8.0, 5, 2.6)


def ice_spire1():
    """SM_XV_IceSpire1: a serac 14 m tall."""
    return _serac('SM_XV_IceSpire1', 15102, 14.0, 6, 4.0)


def ice_spire2():
    """SM_XV_IceSpire2: a serac 24 m tall."""
    return _serac('SM_XV_IceSpire2', 15103, 24.0, 8, 6.0)


def ice_rock(k):
    """SM_XV_IceRock<k>: an ice boulder, 0.6, 1.4 and 3 m across: a broken, faceted lump of clear ice, bluer underneath,
    rimed on top."""
    size = (.6, 1.4, 3.0)[k]
    rng = _rng(15130 + k)
    p = Part('SM_XV_IceRock%d' % k, (CRYSTAL,))
    lo, hi, rime = np.asarray(tone(ICE_DEEP, 1.4))[:3], np.asarray(ICE)[:3], np.asarray(FROST)[:3]

    def colour(v):
        t = np.clip(v[:, 2] / (size * .3) * .5 + .5, 0, 1)
        return 1.0 + 0 * t
    blob(p, (0, 0, size * .2), (size * .5, size * .42, size * .34), ICE, CRYSTAL, 1 if k == 0 else 2, .36, 15130 + k, smooth=False)
    if k:
        blob(p, (size * .28, -size * .2, size * .1), (size * .26, size * .22, size * .2), ICE, CRYSTAL, 1, .3, 15140 + k, smooth=False)
    v = np.asarray(p.v, np.float64)
    v[:, 2] = np.maximum(v[:, 2], -.04)
    t = np.clip(v[:, 2] / (size * .5), 0, 1)
    c = lo * (1 - t[:, None]) + hi * t[:, None]
    top = np.clip((t - .7) / .3, 0, 1) * (.5 + .5 * noise2(v[:, 0] * 3, v[:, 1] * 3, 9 + k))
    c = c * (1 - top[:, None] * .8) + rime * top[:, None] * .8
    c = np.minimum(c * (.85 + .3 * rng.uniform(0, 1, len(c)))[:, None], .9)
    p.c = np.concatenate([c, np.ones((len(c), 1))], 1).tolist()
    v[:, 2] -= v[:, 2].min()
    p.v = v.tolist()
    return p


MESHES = [frost, penitent, ice_spire0, ice_spire1, ice_spire2, ice_rock]
VARIANTS = {frost: 3, penitent: 3, ice_rock: 3}
CONTRACT = {'SM_XV_IceSpire0': {'size': (0, 0, 8.0), 'tol': .03, 'offset': True}, 'SM_XV_IceSpire1': {'size': (0, 0, 14.0), 'tol': .03, 'offset': True},
            'SM_XV_IceSpire2': {'size': (0, 0, 24.0), 'tol': .03, 'offset': True},
            'SM_XV_Frost0': {'offset': True}, 'SM_XV_Frost1': {'offset': True}, 'SM_XV_Frost2': {'offset': True},
            'SM_XV_Penitent0': {'offset': True, 'size': (0, 0, 1.0), 'tol': .03}, 'SM_XV_Penitent1': {'offset': True, 'size': (0, 0, 2.0), 'tol': .03},
            'SM_XV_Penitent2': {'offset': True, 'size': (0, 0, 3.0), 'tol': .03},
            'SM_XV_IceRock0': {'offset': True}, 'SM_XV_IceRock1': {'offset': True}, 'SM_XV_IceRock2': {'offset': True}}
