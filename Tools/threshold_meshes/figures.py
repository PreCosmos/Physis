"""The Threshold's figures (level 10; Tools/threshold/README.md is the contract): Cassian, the Robot who came with
Kairos. Everyone else at the table is another level's figure: Kairos, Petra, Marr and Maren are MetaHumans
(/Game/Conclave/People/<Key>), Aeon and Vaelun Kathodos's First Ones, Caedra Asteria's, Ledger the Conclave's robot.

Cassian's look is Proposed (the book gives him no figure here): an old, tall, slender Robot of ivory panels gone grey
at their edges, dark joints, a long narrow head with one warm slit of light for eyes, a faded blue-grey cloak over his
left shoulder that he has kept a long time, a scribe's satchel. He stands easy, his hands at his sides.
"""
from kit import *  # noqa: F401,F403

IVORY = col(.640, .610, .560)
IVORY_GREY = col(.400, .390, .370)
JOINT = col(.050, .050, .055)
CLOAK = col(.180, .220, .270)
STRAP = col(.150, .100, .070)


def _limb(p, points, radii, colour=IVORY, slot=ENAMEL, sides=10):
    tube(p, points, radii, colour, slot, sides, True, True)


def cassian():
    """SM_TP_Cassian: Cassian, 2.05 m. Base pivot (his feet on z 0), facing +x."""
    rng = np.random.default_rng(10201)
    p = Part('SM_TP_Cassian', (ENAMEL, ALLOY, CLOTH, GLOW, WOOD))
    for sy in (-1, 1):
        y = sy * .13
        bevel_box(p, (.05, y, .045), (.13, .055, .045), IVORY_GREY, ENAMEL, .02)
        blob(p, (0, y, .13), .06, JOINT, ALLOY, 1, .02, 1)
        _limb(p, [(0, y, .14), (.02, y, .35), (.03, y * 1.02, .54)], [.055, .065, .07])
        blob(p, (.035, y * 1.02, .56), .075, JOINT, ALLOY, 1, .02, 2)
        _limb(p, [(.03, y * 1.02, .58), (.01, y * 1.05, .8), (0, y * 1.1, .98)], [.075, .085, .09])
        blob(p, (0, y * 1.1, 1.0), .09, JOINT, ALLOY, 1, .02, 3)
    bevel_box(p, (0, 0, 1.02), (.11, .2, .07), IVORY_GREY, ENAMEL, .03)
    torus(p, (0, 0, 1.12), .13, .03, JOINT, ALLOY, 20, 6)
    blob(p, (0, 0, 1.36), (.2, .24, .27), IVORY, ENAMEL, 2, .03, 4)
    bevel_box(p, (.16, 0, 1.4), (.04, .16, .16), IVORY, ENAMEL, .03)
    bar_y = [(.2, -.12, 1.47), (.2, .12, 1.47)]
    tube(p, bar_y, .008, JOINT, ALLOY, 4)
    for sy in (-1, 1):
        y = sy * .29
        blob(p, (0, y, 1.55), (.1, .09, .09), IVORY, ENAMEL, 2, .02, 5 + sy)
        blob(p, (0, y * 1.02, 1.5), .06, JOINT, ALLOY, 1, .02, 7 + sy)
        _limb(p, [(0, y * 1.02, 1.48), (.02, y * 1.08, 1.3), (.03, y * 1.1, 1.14)], [.05, .055, .05])
        blob(p, (.03, y * 1.1, 1.13), .05, JOINT, ALLOY, 1, .02, 9 + sy)
        _limb(p, [(.03, y * 1.1, 1.12), (.06, y * 1.1, .97), (.08, y * 1.08, .84)], [.045, .045, .038])
        blob(p, (.09, y * 1.07, .8), (.035, .025, .05), JOINT, ALLOY, 1, .02, 11 + sy)
        for f in range(3):
            base = np.array((.1, y * 1.07 + sy * (f - 1) * .014, .77))
            tube(p, [tuple(base), tuple(base + np.array((.015, 0, -.09)))], [.01, .007], JOINT, WOOD, 5)
    tube(p, [(0, 0, 1.6), (.01, 0, 1.74)], .045, JOINT, ALLOY, 10)
    blob(p, (.03, 0, 1.86), (.16, .1, .13), IVORY, ENAMEL, 2, .02, 13)
    blob(p, (-.06, 0, 1.9), (.1, .09, .1), IVORY_GREY, ENAMEL, 2, .02, 14)
    bevel_box(p, (.18, 0, 1.87), (.012, .07, .012), GLOW_STATION, GLOW, .003)
    tube(p, [(-.08, .04, 1.96), (-.12, .05, 2.05)], .006, JOINT, ALLOY, 4)
    # The cloak: a long drape from the left shoulder across the back to the knee, a fold over the shoulder.
    rows = []
    for k, z in enumerate(np.linspace(1.62, .62, 11)):
        sway = .02 * math.sin(k * 1.3)
        rows.append([(-.2 - .04 * (1 - z / 1.6) + sway, -.32 + j * .11 + .05 * (1 - z / 1.6) * (j - 3), z - .03 * (j - 3) ** 2 * .1) for j in range(7)])
    verts = [q for row in rows for q in row]
    faces = []
    for i in range(len(rows) - 1):
        for j in range(6):
            a = i * 7 + j
            faces.append([a, a + 1, a + 8, a + 7])
    p.add(np.array(verts), faces, CLOAK, CLOTH, True)
    p.add(np.array(verts) + np.array((.012, 0.0, 0.0)), [f[::-1] for f in faces], CLOAK, CLOTH, True)     # its inside: its own vertices
    blob(p, (-.02, -.3, 1.62), (.16, .13, .06), CLOAK, CLOTH, 1, .05, 15)
    # The satchel at his right hip, its strap across the chest.
    bevel_box(p, (-.02, .26, .95), (.07, .05, .1), STRAP, CLOTH, .02)
    tube(p, [(-.02, .27, 1.04), (.17, .12, 1.3), (.17, -.1, 1.5), (0, -.25, 1.6)], .012, STRAP, CLOTH, 5)
    grime(p, 0, .12, .6, 10201)
    finish(p, True, True, False)
    return p


MESHES = [cassian]
CONTRACT = {'SM_TP_Cassian': {'size': (0, 0, 2.05), 'tol': .03, 'pivot': 'base'}}
