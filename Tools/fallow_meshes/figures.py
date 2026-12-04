"""Fallow's figure (level 13; Tools/fallow/README.md is the contract): the Adjutant, the Standing Order's command frame.

The people of Fallow are MetaHumans (Maren), the Threshold's Cassian and the Conclave's Robot (Tiller); the echoes
wear Halcyon's figures. The Adjutant is the Just's: a machine without will, a tall four-legged command frame in the
Order's grey-green with a signal mast on its back and amber lamps, which has carried the Cipher's word round the
Close for eleven years. Pure numpy through kit and structures' helpers. Metres, Unreal axes.
"""
from kit import *  # noqa: F401,F403
from structures import _rng, strut, gbox, bar, gem, arr, unit, X, Y, Z  # noqa: F401

JOINT = col(.050, .050, .055)


def adjutant():
    """SM_FE_Adjutant: the Adjutant: about 7 m long, 6 across its legs and 7.5 tall with its mast, centre pivot (it
    hovers a little: its feet do not reach the ground), its head toward +x. A long armoured hull of grey-green plates on
    a graphite frame, a wedge head with one great amber lens and two small ones, four jointed legs with amber knee
    lamps, a signal mast on its back with two dishes and the Cipher's red lamp, an amber command band along each flank,
    a gun cradle under the chin."""
    rng = _rng(13202)
    p = Part('SM_FE_Adjutant', (ENAMEL, ALLOY, GLOW, ELECTRUM))
    # the hull: a faceted body, plates over a dark frame
    rings = []
    for x_, w, h, z in ((-3.0, .5, .5, .3), (-2.4, 1.2, .9, .2), (-.8, 1.5, 1.15, .1), (1.0, 1.4, 1.1, .1), (2.2, 1.0, .8, .25), (2.9, .5, .45, .3)):
        rings.append([(x_, math.cos(a) * w, z + math.sin(a) * h) for a in np.linspace(0, math.tau, 10, endpoint=False)])
    R = np.array(rings)
    n = 10
    for i in range(len(rings) - 1):
        for j in range(n):
            q = np.array([R[i, j], R[i + 1, j], R[i + 1, (j + 1) % n], R[i, (j + 1) % n]])
            ctr = q.mean(0)
            q2 = ctr + (q - ctr) * .93
            p.add(q, [[3, 2, 1, 0]], JOINT, ALLOY, False)
            out = unit(np.cross(q[1] - q[0], q[3] - q[0])) * -.05
            top = j in (1, 2, 3)
            p.add(q2 + out, [[3, 2, 1, 0]], vary(rng, PAINT_GREEN_PALE if top else PAINT_GREEN, .06), ENAMEL, False)
    for end, ring in ((0, R[0]), (1, R[-1])):
        ctr = ring.mean(0)
        pts = np.concatenate([[ctr], ring])
        p.add(pts, [[0, 1 + j, 1 + (j + 1) % n] if end else [0, 1 + (j + 1) % n, 1 + j] for j in range(n)], JOINT, ALLOY, False)
    for s in (-1, 1):          # the command band and its lamps
        bar(p, (-2.2, s * 1.42, .35), (1.9, s * 1.36, .35), .22, .04, ENAMEL, STRIPE_AMBER, up=(0, s, 0))
        for x_ in (-1.4, 0.0, 1.2):
            blob(p, (x_, s * 1.5, .35), (.1, .04, .07), GLOW_AMBER, GLOW, 1, .0, 3)
    # the head: a wedge with its lenses
    q = np.array([(2.7, -.7, .0), (2.7, .7, .0), (2.7, .6, .85), (2.7, -.6, .85), (4.1, -.3, .1), (4.1, .3, .1), (4.0, .25, .5), (4.0, -.25, .5)])
    hexa(p, [q[0], q[1], q[4], q[5], q[3], q[2], q[7], q[6]], vary(rng, PAINT_GREEN, .05), ENAMEL)
    s0 = len(p.v)
    gem(p, (0, 0, 0), .2, .08, GLOW, GLOW_AMBER, Z, 10)
    torus(p, (0, 0, 0), .23, .035, BRASS, ELECTRUM, 16, 5)
    v = np.asarray(p.v[s0:], np.float64)
    p.v[s0:] = (np.stack([v[:, 2], v[:, 1], v[:, 0]], 1) + arr((4.1, 0, .3))).tolist()
    for s in (-1, 1):
        blob(p, (3.75, s * .42, .55), (.06, .05, .05), GLOW_AMBER, GLOW, 1, .0, 4)
        tube(p, [(3.2, s * .25, -.15), (4.3, s * .25, -.3)], [.09, .06], JOINT, ALLOY, 8, True, True)       # the chin guns
    bevel_box(p, (3.2, 0, -.2), (.35, .4, .15), JOINT, ALLOY, .03)
    # four legs: hip, thigh out and down, knee, shin to a splayed foot
    for sx, sy in ((1.5, 1), (1.5, -1), (-1.7, 1), (-1.7, -1)):
        hip = (sx, sy * 1.2, .1)
        knee = (sx + (.5 if sx > 0 else -.5), sy * 2.6, .9)
        ankle = (sx + (.9 if sx > 0 else -.9), sy * 2.9, -2.6)
        blob(p, hip, .42, JOINT, ALLOY, 1, .03, 11)
        tube(p, [hip, knee], [.3, .24], vary(rng, PAINT_GREEN, .05), ENAMEL, 8, True, True)
        blob(p, knee, .32, JOINT, ALLOY, 1, .03, 12)
        blob(p, (knee[0], knee[1] + sy * .3, knee[2]), (.08, .05, .08), GLOW_AMBER, GLOW, 1, .0, 5)
        tube(p, [knee, ankle], [.22, .14], vary(rng, PAINT_GREEN_PALE, .05), ENAMEL, 8, True, True)
        bar(p, (knee[0], knee[1] + sy * .12, .3), (ankle[0], ankle[1] + sy * .1, -2.0), .1, .03, ENAMEL, STRIPE_AMBER, up=(0, sy, 0))
        for k in range(3):
            a = math.atan2(sy, 0) + (k - 1) * .8
            strut(p, ankle, (ankle[0] + math.cos(a) * .6, ankle[1] + math.sin(a) * .6, ankle[2] - .45), .09, JOINT, ALLOY, 6)
    # the signal mast on its back
    tube(p, [(-1.0, 0, 1.1), (-1.0, 0, 4.4)], [.12, .05], STEEL, ALLOY, 8, True, True)
    for z, yaw in ((2.6, 40.0), (3.4, 190.0)):
        s0 = len(p.v)
        lathe(p, [(.04, 0.0), (.3, .08), (.5, .25)], vary(rng, PAINT_WHITE, .04), ENAMEL, 14)
        lathe(p, [(.5, .25), (.3, .1), (.04, .03)], JOINT, ALLOY, 14)
        v = np.asarray(p.v[s0:], np.float64)
        p.v[s0:] = np.stack([v[:, 2] + .15, v[:, 1], v[:, 0]], 1).tolist()
        move(p, (-1.0, 0, z), s0, yaw)
    for k in range(4):
        a = math.tau * k / 4 + .3
        strut(p, (-1.0, 0, 4.0), (-1.0 + math.cos(a) * .7, math.sin(a) * .7, 4.5), .02, STEEL_PALE)
    blob(p, (-1.0, 0, 4.5), (.12, .12, .12), GLOW_CIPHER, GLOW, 1, .0, 6)
    grime(p, 0, .2, .9, 13202)
    centre(p)
    return p


MESHES = [adjutant]
CONTRACT = {'SM_FE_Adjutant': {'pivot': 'centre'}}
