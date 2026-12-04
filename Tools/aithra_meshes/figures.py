"""Aithra's figures (level 12; Tools/aithra/README.md is the contract): Sarel, Sky-warden of the Vigil, and the
Thunderhead, the Mantle's AL command frame.

Sarel is one of Kathodos's First Ones (Tools/arche_meshes/figures.py first_one(), the native form, the Vigil's build),
a lamp in her hand: she has kept a light in the Keeper's Room for eleven years. The Thunderhead is the Vigil's AL: a
tool, white enamel and night-blue plates round a violet eye, under an anvil of plates like the cloud it is named for,
four conductors hanging from it. Pure numpy through kit and structures' helpers. Metres, Unreal axes.
"""
import importlib.util as _util

from kit import *  # noqa: F401,F403
from structures import _rng, strut, gbox, bar, gem, arr, unit, X, Y, Z  # noqa: F401

_spec = _util.spec_from_file_location('physis_arche_figures', ROOT / 'Tools/arche_meshes/figures.py')
_fig = _util.module_from_spec(_spec)
_spec.loader.exec_module(_fig)
# Arche's figures put Arche's mesh folder first on the path: Aithra's goes back in front.
import sys as _sys  # noqa: E402
_here = str(HERE)
while _here in _sys.path:
    _sys.path.remove(_here)
_sys.path.insert(0, _here)

JOINT = col(.050, .050, .055)


def sarel():
    """SM_KP_Sarel (2.3 m): Sarel, Sky-warden of the Vigil, keeper of the Mantle: the Vigil's violet over night-blue
    enamel, an alloy collar, one sliver of her crown missing, a lamp held low in one hand. Base pivot; faces +x."""
    p = _fig.first_one('SM_KP_Sarel', 2.3, 12201, 'lantern', (1, 1, 1, 0, 1, 1, 1), 'vigil')
    if p.slots[-1] == CRYSTAL:        # the Vigil's build declares crystal for its staff; with a lamp no face wears it
        p.slots = type(p.slots)(list(p.slots)[:-1])
    return p


def thunderhead():
    """SM_KE_Thunderhead: the Thunderhead, the Mantle's AL command frame: about 8 m across and 6 m tall, centre pivot (it
    hovers), its eye toward +x. An anvil of night-blue plates over a drum of white enamel, a great violet eye, a crown
    of short rods on the anvil, four conductors hanging from the drum's rim with crystal tines, red AL signal lights,
    and under it the charge it rides on."""
    rng = _rng(12202)
    p = Part('SM_KE_Thunderhead', (ENAMEL, ALLOY, GLOW, CRYSTAL, ELECTRUM))
    # the drum: a faceted body of white plates on a dark frame
    lathe(p, [(.5, -1.5), (1.5, -1.3), (1.9, -.5), (1.9, .5), (1.5, 1.0)], SILVER_DARK, ALLOY, 16, smooth=False)
    for k in range(16):
        a0, a1 = math.tau * k / 16 + .03, math.tau * (k + 1) / 16 - .03
        if abs(((math.degrees((a0 + a1) / 2)) + 180) % 360 - 180) < 24:
            continue                                   # the eye's place
        q = np.array([(math.cos(a0) * 1.95, math.sin(a0) * 1.95, -.45), (math.cos(a1) * 1.95, math.sin(a1) * 1.95, -.45),
                      (math.cos(a1) * 1.95, math.sin(a1) * 1.95, .45), (math.cos(a0) * 1.95, math.sin(a0) * 1.95, .45)])
        p.add(q, [[0, 1, 2, 3]], vary(rng, ENAMEL_WHITE, .05), ENAMEL, False)
        if k % 4 == 2:
            blob(p, (math.cos((a0 + a1) / 2) * 1.98, math.sin((a0 + a1) / 2) * 1.98, .0), (.05, .1, .1), GLOW_WARD, GLOW, 1, .0, k)
    # the eye toward +x: a violet lens in an electrum rim, hooded
    s0 = len(p.v)
    gem(p, (0, 0, 0), .62, .22, GLOW, GLOW_CHARGE, Z, 10)
    torus(p, (0, 0, 0), .7, .07, GOLD, ELECTRUM, 24, 6)
    v = np.asarray(p.v[s0:], np.float64)
    p.v[s0:] = (np.stack([v[:, 2], v[:, 1], v[:, 0]], 1) + arr((1.92, 0, 0))).tolist()
    p.add(np.array([(1.5, -.85, .75), (2.45, -.6, .95), (2.45, .6, .95), (1.5, .85, .75)]), [[0, 1, 2, 3], [3, 2, 1, 0]], vary(rng, ENAMEL_NIGHT, .1), ENAMEL, False)
    # the anvil: a wide, flat cap of night-blue plates in two tiers, spreading forward like a storm's anvil
    for z0, z1, r0, r1, off in ((1.0, 1.5, 1.6, 3.0, .3), (1.5, 1.85, 3.0, 4.1, .7)):
        n = 14
        for k in range(n):
            a0, a1 = math.tau * k / n + .02, math.tau * (k + 1) / n - .02
            pts = []
            for z, r in ((z0, r0), (z1, r1)):
                for a in (a0, a1):
                    pts.append((math.cos(a) * r * (1.15 if math.cos(a) > 0 else .9) + off, math.sin(a) * r, z))
            q = np.array([pts[0], pts[1], pts[3], pts[2]])
            p.add(q, [[0, 1, 2, 3], [3, 2, 1, 0]], vary(rng, ENAMEL_NIGHT, .12), ENAMEL, False)
    top = [(math.cos(math.tau * k / 14) * 4.1 * (1.15 if math.cos(math.tau * k / 14) > 0 else .9) + .7, math.sin(math.tau * k / 14) * 4.1, 1.85) for k in range(14)]
    p.add(np.array([(.7, 0, 2.05)] + top), [[0, 1 + k, 1 + (k + 1) % 14] for k in range(14)], tone(ENAMEL_NIGHT, 1.3), ENAMEL, False)
    for k in range(9):
        a = math.tau * k / 9 + .2
        r = 2.4 + .9 * (k % 2)
        base = (math.cos(a) * r + .7, math.sin(a) * r, 1.95)
        strut(p, base, (base[0], base[1], 2.9 + .5 * (k % 3)), .05, SILVER, ALLOY, 6)
        gem(p, (base[0], base[1], 3.0 + .5 * (k % 3)), .07, .22, GLOW, GLOW_CHARGE, Z, 4)
    # four conductors hanging from the drum's rim: jointed arms ending in crystal tines
    for k in range(4):
        a = math.tau * (k + .5) / 4
        c, s = math.cos(a), math.sin(a)
        sh = (c * 1.8, s * 1.8, -.6)
        el = (c * 3.0, s * 3.0, -1.5)
        wr = (c * 3.3, s * 3.3, -3.0)
        tube(p, [sh, el], [.26, .2], vary(rng, ENAMEL_WHITE, .05), ENAMEL, 10, True, True)
        blob(p, el, .24, JOINT, ALLOY, 1, .03, 20 + k)
        tube(p, [el, wr], [.18, .12], vary(rng, ENAMEL_NIGHT, .1), ENAMEL, 10, True, True)
        torus(p, wr, .16, .04, GOLD, ELECTRUM, 12, 4)
        for j in range(3):
            b = a + (j - 1) * .5
            gem(p, (wr[0] + math.cos(b) * .2, wr[1] + math.sin(b) * .2, wr[2] - .55), .07, .15, CRYSTAL, CRYSTAL_ICE, Z, 5, low=.75)
        blob(p, (wr[0], wr[1], wr[2] - .1), (.09, .09, .09), GLOW_CHARGE, GLOW, 1, .0, 30 + k)
    # underneath: the charge it rides on, three emitters and a hanging point
    for k in range(3):
        a = math.tau * k / 3 + .5
        cylinder(p, (math.cos(a) * 1.0, math.sin(a) * 1.0, -1.8), .3, .35, SILVER_DARK, ALLOY, 12, r2=.22)
        cylinder(p, (math.cos(a) * 1.0, math.sin(a) * 1.0, -1.83), .24, .03, GLOW_CHARGE, GLOW, 12)
    gem(p, (0, 0, -2.2), .3, .3, CRYSTAL, CRYSTAL_ICE, Z, 6, low=1.0)
    grime(p, 0, .15, .9, 12202)
    centre(p)
    return p


MESHES = [sarel, thunderhead]
CONTRACT = {'SM_KP_Sarel': {'size': (0, 0, 2.3), 'tol': .12, 'pivot': 'base'}, 'SM_KE_Thunderhead': {'pivot': 'centre'}}
