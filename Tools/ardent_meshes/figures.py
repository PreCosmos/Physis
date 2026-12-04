"""Ardent's figures (level 11; Tools/ardent/README.md is the contract): Tally, the Mechanoid loader at the rail station,
and the Crucible, the Kiln's keeper. Everyone else is another level's figure or a MetaHuman: Marr and Petra
(/Game/Conclave/People/<Key>), Calder (his own, physis_earth_people.py).

Both looks are Proposed. Tally is a squat four-armed loader of the company's, its ochre paint gone to chalk, on two
tracks, one round amber lens for an eye under a sun visor it was never built with (someone welded it on), forks folded.
The Crucible is the Forge's keeper frame: a vessel of white-hot metal three metres across borne in a steel cradle,
held up on forced Divinity (it hovers, as every machine of the Just's does in this game), a pouring lip, two heavy arms
(a ladle and a shear), the company's ochre on its plates, the forced magenta in its joints.
"""
from kit import *  # noqa: F401,F403
from structures import _rng, strut, bar, gbox, gem, arr, X, Y, Z  # noqa: F401

CHALK_OCHRE = col(.600, .450, .260)
JOINT = col(.050, .050, .055)


def tally():
    """SM_DP_Tally: Tally, 2.6 m, facing +x. Base pivot."""
    rng = _rng(11201)
    p = Part('SM_DP_Tally', (ENAMEL, ALLOY, GLOW, CLOTH))
    for s in (-1, 1):
        y = s * .55
        gbox(p, (-.8, y - .2, 0.0), (.8, y + .2, .45), ALLOY, STEEL_DARK, .4, .04)
        for k in range(9):
            x_ = -.7 + k * .175
            bar(p, (x_, y - .21, .0), (x_, y + .21, .0), .1, .04, ALLOY, (.06, .06, .06))
        for x_ in (-.55, 0.0, .55):
            s0 = len(p.v)
            cylinder(p, (0, 0, -.22), .18, .44, STEEL, ALLOY, 12)
            v = np.asarray(p.v[s0:], np.float64)
            p.v[s0:] = (np.stack([v[:, 0], v[:, 2], v[:, 1]], 1) + arr((x_, y, .22))).tolist()
    bevel_box(p, (0, 0, .85), (.62, .5, .4), vary(rng, CHALK_OCHRE, .05), ENAMEL, .08)
    bevel_box(p, (-.05, 0, 1.55), (.5, .44, .35), vary(rng, CHALK_OCHRE, .05), ENAMEL, .08)
    for k in range(5):
        bar(p, (-.56, -.35 + k * .17, 1.3), (-.56, -.35 + k * .17, 1.8), .04, .03, ENAMEL, tone(CHALK_OCHRE, .7))
    bar(p, (.47, -.42, 1.62), (.47, .42, 1.62), .08, .02, ENAMEL, STRIPE_AMBER, up=X)
    # the head: a short neck, a box head, one round lens under a welded visor
    cylinder(p, (0, 0, 1.9), .12, .2, JOINT, ALLOY, 12)
    bevel_box(p, (.05, 0, 2.28), (.26, .3, .2), vary(rng, CHALK_OCHRE, .04), ENAMEL, .06)
    s0 = len(p.v)
    cylinder(p, (0, 0, 0), .1, .06, STEEL_DARK, ALLOY, 16)
    v = np.asarray(p.v[s0:], np.float64)
    p.v[s0:] = (np.stack([v[:, 2], v[:, 1], v[:, 0]], 1) + arr((.31, 0, 2.3))).tolist()
    blob(p, (.38, 0, 2.3), (.03, .07, .07), GLOW_AMBER, GLOW, 1, .01, 3)
    gbox(p, (.2, -.34, 2.48), (.55, .34, 2.52), ALLOY, STEEL, .6, .01)
    # four arms: two lifting arms with forks folded at the front, two small hands above them
    for s in (-1, 1):
        y = s * .58
        blob(p, (.2, y, 1.25), .1, JOINT, ALLOY, 1, .02, 4 + s)
        tube(p, [(.2, y, 1.25), (.55, y * 1.05, 1.0), (.75, y * 1.05, .7)], [.08, .07, .06], vary(rng, CHALK_OCHRE, .04), ENAMEL, 8, True, True)
        gbox(p, (.72, y - .06, .1), (.8, y + .06, .75), ALLOY, STEEL, .4, .01)
        gbox(p, (.72, y - .06, .1), (1.3, y + .06, .16), ALLOY, STEEL, .4, .01)
        blob(p, (.3, y * .8, 1.75), .07, JOINT, ALLOY, 1, .02, 7 + s)
        tube(p, [(.3, y * .8, 1.75), (.5, y * .85, 1.55), (.62, y * .8, 1.45)], [.05, .045, .04], vary(rng, CHALK_OCHRE, .04), ENAMEL, 8, True, True)
        for f in range(2):
            tube(p, [(.62, y * .8 + (f - .5) * .05, 1.45), (.72, y * .8 + (f - .5) * .06, 1.38)], .015, JOINT, ALLOY, 5)
    # a rag tied round the neck against the dust
    tube(p, [(-.1, -.2, 1.95), (.12, 0, 1.97), (-.1, .2, 1.95), (-.3, .05, 1.85)], .04, (.30, .12, .08), CLOTH, 6, True, True)
    grime(p, 0, .2, .5, 11201)
    finish(p, True, True, False)
    return p


def crucible():
    """SM_DE_Crucible: the Crucible, the Kiln's keeper: about 7 m across its arms and 6 m tall, centre pivot (it hovers),
    its front (the pouring lip, its sensor) toward +x."""
    rng = _rng(11202)
    p = Part('SM_DE_Crucible', (ENAMEL, ALLOY, GLOW, STONE))
    # the vessel: a thick-walled bowl of refractory, its rim, the white-hot metal inside
    prof = [(.6, -1.6), (1.3, -1.45), (1.7, -1.0), (1.8, -.2), (1.75, .7), (1.85, .8)]
    lathe(p, prof, (.20, .17, .15), STONE, 32)
    lathe(p, [(1.85, .8), (1.6, .8), (1.55, .1)], (.12, .10, .09), STONE, 32)
    cylinder(p, (0, 0, .55), 1.58, .05, GLOW_WHITE, GLOW, 32)
    blob(p, (0, 0, .62), (1.3, 1.3, .12), GLOW_EMBER, GLOW, 2, .05, 3)
    # the pouring lip toward +x
    p.add(np.array([(1.7, -.35, .7), (2.35, -.2, .85), (2.35, .2, .85), (1.7, .35, .7)]), [[0, 1, 2, 3]], (.15, .12, .10), STONE, False)
    p.add(np.array([(1.72, -.25, .78), (2.3, -.12, .9), (2.3, .12, .9), (1.72, .25, .78)]), [[0, 1, 2, 3]], GLOW_EMBER, GLOW, False)
    # the cradle: a steel ring round the vessel's waist, trunnions on either side, plates in the company's ochre
    torus(p, (0, 0, -.1), 1.95, .16, STEEL_DARK, ALLOY, 40, 8)
    torus(p, (0, 0, -.9), 1.6, .12, STEEL_DARK, ALLOY, 40, 8)
    for k in range(10):
        a = math.tau * k / 10
        ca, sa = math.cos(a), math.sin(a)
        q = np.array([(ca * 1.98 - sa * .45, sa * 1.98 + ca * .45, -.6), (ca * 1.98 + sa * .45, sa * 1.98 - ca * .45, -.6),
                      (ca * 2.02 + sa * .45, sa * 2.02 - ca * .45, .45), (ca * 2.02 - sa * .45, sa * 2.02 + ca * .45, .45)])
        p.add(q, [[0, 1, 2, 3]], vary(rng, PAINT_OCHRE, .08), ENAMEL, False)
        if k % 2 == 0:
            bar(p, tuple(q[0] * 1.002 + np.array([0, 0, .1])), tuple(q[1] * 1.002 + np.array([0, 0, .1])), .06, .02, ENAMEL, STRIPE_AMBER)
    for s in (-1, 1):
        s0 = len(p.v)
        cylinder(p, (0, 0, -.3), .4, .6, STEEL, ALLOY, 16)
        v = np.asarray(p.v[s0:], np.float64)
        p.v[s0:] = (np.stack([v[:, 0], v[:, 2], v[:, 1]], 1) + arr((0, s * 2.25, -.1))).tolist()
        blob(p, (0, s * 2.6, -.1), .32, JOINT, ALLOY, 1, .03, 5 + s)
        blob(p, (0, s * 2.62, -.1), .14, GLOW_FORCED, GLOW, 1, .02, 7 + s)
    # the arms: a ladle on the right (+y), a shear on the left (-y), each from its trunnion
    tube(p, [(0, 2.6, -.1), (.8, 3.2, -.6), (1.9, 3.3, -1.3)], [.28, .24, .2], vary(rng, PAINT_OCHRE, .05), ENAMEL, 10, True, True)
    blob(p, (.8, 3.2, -.6), .26, JOINT, ALLOY, 1, .03, 9)
    lathe(p, [(.05, -.5), (.45, -.45), (.55, -.15), (.55, .0)], STEEL_DARK, ALLOY, 18, (2.2, 3.3, -1.6))
    cylinder(p, (2.2, 3.3, -1.62), .44, .03, GLOW_EMBER, GLOW, 18)
    tube(p, [(0, -2.6, -.1), (.9, -3.1, -.4), (2.0, -3.0, -.9)], [.28, .24, .2], vary(rng, PAINT_OCHRE, .05), ENAMEL, 10, True, True)
    blob(p, (.9, -3.1, -.4), .26, JOINT, ALLOY, 1, .03, 10)
    for s in (-1, 1):
        p.add(np.array([(2.0, -3.0 + s * .08, -1.05), (3.3, -2.9 + s * .25, -1.2), (3.3, -2.9 + s * .25, -.9), (2.0, -3.0 + s * .08, -.75)]),
              [[0, 1, 2, 3], [3, 2, 1, 0]], STEEL, ALLOY, False)
    # the sensor: a hooded head over the lip, one forced-magenta eye
    bevel_box(p, (1.6, 0, 1.55), (.45, .55, .35), vary(rng, PAINT_OCHRE, .04), ENAMEL, .08)
    strut(p, (1.2, 0, .8), (1.5, 0, 1.3), .14, STEEL_DARK)
    blob(p, (2.06, 0, 1.55), (.06, .22, .1), GLOW_FORCED, GLOW, 1, .02, 11)
    # underneath: the forced Divinity it rides on, three emitters in a triangle
    for k in range(3):
        a = math.tau * k / 3 + .5
        cylinder(p, (math.cos(a) * 1.1, math.sin(a) * 1.1, -1.85), .3, .35, STEEL_DARK, ALLOY, 12, r2=.22)
        cylinder(p, (math.cos(a) * 1.1, math.sin(a) * 1.1, -1.88), .24, .03, GLOW_FORCED, GLOW, 12)
    grime(p, 0, .18, .9, 11202)
    centre(p)
    return p


MESHES = [tally, crucible]
CONTRACT = {'SM_DP_Tally': {'size': (0, 0, 2.52), 'tol': .05, 'pivot': 'base'}, 'SM_DE_Crucible': {'pivot': 'centre'}}
