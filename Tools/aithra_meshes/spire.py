"""The Spire (level 12; Tools/aithra/README.md is the contract): the Mantle's mast in the Eye, its galleries and landings,
the Crown and its vanes, the Standing Bolt, the Eye's floor, the Keeper's Room and its door, and the lift-stone.

The Spire is an open frame of the First Ones' silver alloy 24 m square and 70 m tall, with a needle above it to 96 m:
four ribs, girts at every gallery, and in every face between them a pointed arch of two struts that meet over the
face's middle (so a doorway at a gallery's level stays clear). The Crown's ring gathers the storm, and the Standing
Bolt comes down the Spire's middle from it into the hearth in the Eye's floor. Pure numpy through kit and structures'
helpers. Metres, Unreal axes (x forward, y right, z up).
"""
from kit import *  # noqa: F401,F403
import physis_aithra_plan as plan
from structures import _rng, sdone, strut, railing, gbox, bar, gem, arr, unit, X, Y, Z  # noqa: F401

LEG = plan.LEG
TOP = 70.0
NEEDLE = 96.0
HOLE = 4.0                        # half the Bolt's hole through every gallery
DOOR = (plan.LANDING[0] - plan.SPIRE[0], plan.LANDING[1] - plan.SPIRE[0])   # local x of the doorway in the west face
LIFT_GAP = (plan.LIFT[0] - plan.SPIRE[0] - 2.2, plan.LIFT[0] - plan.SPIRE[0] + 2.2)   # local x of the gap in the east side


def _box_leg(p, x, y, z0, z1, w=.6, colour=STEEL):
    gbox(p, (x - w, y - w, z0), (x + w, y + w, z1), ALLOY, colour, 2.0, .04)


def spire():
    """SM_KN_Spire: the Mantle's mast: ribs at (+-12, +-12) from the Eye's floor to 70 m, girts round it at every gallery
    (12, 24, 36, 48, 60) and at the top, a pointed arch of two struts in each face between them, the top frame that
    carries the Crown's ring, a needle above it to 96 m with three collars, and the lift-stone's two guide rails up
    the east face. Base pivot at the Spire's middle."""
    rng = _rng(12101)
    p = Part('SM_KN_Spire', (ALLOY, ENAMEL, STONE, ELECTRUM))
    levels = (0.0,) + plan.DECKS + (plan.CROWN, TOP)
    corners = ((-LEG, -LEG), (LEG, -LEG), (LEG, LEG), (-LEG, LEG))
    for x, y in corners:
        gbox(p, (x - 1.4, y - 1.4, 0.0), (x + 1.4, y + 1.4, .9), STONE, CONCRETE, 1.0, .05)
        _box_leg(p, x, y, .9, TOP, .5, vary(rng, STEEL, .03))
        for z in levels[1:-1]:
            gbox(p, (x - .58, y - .58, z - .9), (x + .58, y + .58, z - .6), ELECTRUM, GOLD, 1.0, .02)
    for k, z in enumerate(levels[1:]):
        for j in range(4):
            (ax, ay), (bx, by) = corners[j], corners[(j + 1) % 4]
            bar(p, (ax, ay, z - .25), (bx, by, z - .25), .4, .5, ALLOY, STEEL)
    for k in range(len(levels) - 1):
        z0, z1 = levels[k] + (.9 if k == 0 else 0.0), levels[k + 1] - .5
        for j in range(4):
            (ax, ay), (bx, by) = corners[j], corners[(j + 1) % 4]
            mx, my = (ax + bx) / 2, (ay + by) / 2
            for cx, cy in ((ax, ay), (bx, by)):
                # each half of the arch bows a little outward of a straight line
                qx, qy = cx + (mx - cx) * .42, cy + (my - cy) * .42
                tube(p, [(cx, cy, z0), (qx, qy, z0 + (z1 - z0) * .62), (mx, my, z1)], [.15, .13, .11], STEEL_DARK, ALLOY, 6, True, True)
            gem(p, (mx, my, z1 - .2), .22, .5, ALLOY, STEEL, Z, 6)
    # the top frame: two pairs of beams across, the ring the Crown's horns stand on
    for s in (-1, 1):
        bar(p, (-LEG, s * 4.0, TOP - .4), (LEG, s * 4.0, TOP - .4), .5, .7, ALLOY, STEEL)
        bar(p, (s * 4.0, -LEG, TOP - .9), (s * 4.0, LEG, TOP - .9), .5, .7, ALLOY, STEEL)
    torus(p, (0, 0, TOP - 1.6), 11.0, .22, STEEL_DARK, ALLOY, 48, 6)
    for k in range(8):
        a = math.tau * k / 8
        strut(p, (math.cos(a) * 11.0, math.sin(a) * 11.0, TOP - 1.6), (math.cos(a) * 11.0, math.sin(a) * 11.0, plan.CROWN_TOP + 1.4), .08, STEEL_DARK)
    # the needle: four ribs leaning in from the top frame to a mast, three collars, a point
    for x, y in corners:
        tube(p, [(x, y, TOP), (x * .45, y * .45, TOP + 9.0), (x * .06, y * .06, TOP + 15.0)], [.34, .26, .16], vary(rng, STEEL, .03), ALLOY, 8, True, True)
    tube(p, [(0, 0, TOP + 13.0), (0, 0, NEEDLE - 4.0), (0, 0, NEEDLE)], [.42, .2, .03], STEEL, ALLOY, 10, True, True)
    for z, r in ((TOP + 15.0, 1.5), (TOP + 19.0, 1.05), (TOP + 22.5, .7)):
        torus(p, (0, 0, z), r, .09, GOLD, ELECTRUM, 28, 6)
        for k in range(4):
            a = math.tau * k / 4 + .4
            strut(p, (0, 0, z + .5), (math.cos(a) * r, math.sin(a) * r, z), .04, STEEL_DARK)
    # the lift-stone's guide rails, outside the east face
    lx = plan.LIFT[0] - plan.SPIRE[0]
    for dx in (-2.2, 2.2):
        gbox(p, (lx + dx - .12, LEG + .3, .2), (lx + dx + .12, LEG + .55, plan.CROWN + 3.0), ALLOY, STEEL_DARK, 2.0, .01)
        for z in np.arange(4.0, plan.CROWN + 2.0, 8.0):
            bar(p, (lx + dx, LEG + .55, z), (lx + dx, LEG, z), .2, .2, ALLOY, STEEL_DARK)
    bar(p, (lx - 2.4, LEG + .45, plan.CROWN + 3.0), (lx + 2.4, LEG + .45, plan.CROWN + 3.0), .3, .3, ENAMEL, STRIPE_AMBER)
    return sdone(p, 12101, dust=3.0, amount=.12)


def _grating(p, rng, x0, x1, y0, y1, z, colour=STEEL):
    gbox(p, (x0, y0, z - .3), (x1, y1, z), ALLOY, vary(rng, colour, .03), 2.0, .02)
    n = int((x1 - x0) / .5)
    for k in range(n):
        x_ = x0 + (k + .5) * (x1 - x0) / n
        bar(p, (x_, y0 + .05, z + .004), (x_, y1 - .05, z + .004), .04, .01, ALLOY, STEEL_DARK)


def deck():
    """SM_KN_Deck: one of the Spire's galleries: a grating 24.6 m square round the Bolt's hole (8 m), handrails round its
    edge and round the hole, a doorway gap in the west edge where the stair's landing joins it. Pivot: the deck's top
    centre (the Spire's middle)."""
    rng = _rng(12102)
    p = Part('SM_KN_Deck', (ALLOY, ENAMEL))
    E = LEG + .3
    _grating(p, rng, -E, E, -E, -HOLE, 0.0)
    _grating(p, rng, -E, E, HOLE, E, 0.0)
    _grating(p, rng, -E, -HOLE, -HOLE, HOLE, 0.0)
    _grating(p, rng, HOLE, E, -HOLE, HOLE, 0.0)
    for (ax, ay), (bx, by) in (((-E, -E), (DOOR[0], -E)), ((DOOR[1], -E), (E, -E)), ((E, -E), (E, E)), ((E, E), (-E, E)), ((-E, E), (-E, -E))):
        railing(p, (ax, ay, 0.0), (bx, by, 0.0), 1.1, STEEL, ALLOY, 2.0, .03)
    h = HOLE + .15
    for (ax, ay), (bx, by) in (((-h, -h), (h, -h)), ((h, -h), (h, h)), ((h, h), (-h, h)), ((-h, h), (-h, -h))):
        railing(p, (ax, ay, 0.0), (bx, by, 0.0), 1.1, PAINT_OCHRE, ENAMEL, 2.0, .035)
    return sdone(p, 12102, 'any', dust=.0, amount=.1)


def _landing(name, seed, end):
    rng = _rng(seed)
    p = Part(name, (ALLOY,))
    L, W = 3.0, 6.6
    _grating(p, rng, -L / 2, L / 2, -W / 2, W / 2, 0.0)
    railing(p, (-L / 2, -W / 2, 0.0), (L / 2, -W / 2, 0.0), 1.1, STEEL, ALLOY, 1.5, .03)
    railing(p, (end * L / 2, -W / 2, 0.0), (end * L / 2, W / 2, 0.0), 1.1, STEEL, ALLOY, 1.65, .03)
    if end < 0:       # a mid-landing has no gallery beside it: its inner (+y) side is railed too
        railing(p, (-L / 2, W / 2, 0.0), (L / 2, W / 2, 0.0), 1.1, STEEL, ALLOY, 1.5, .03)
    for s in (-1, 1):
        strut(p, (s * L / 2 * .8, -W / 2, -.3), (s * L / 2 * .8, W / 2, -2.6), .1, STEEL_DARK, ALLOY, 6)
    return sdone(p, seed, 'any', dust=.0, amount=.1)


def landing():
    """SM_KN_Landing: one of the Spire stair's gallery landings: a grating 3 m along x by 6.6 across, handrails on its
    outer (-y) side and across its +x end (the flights arrive at its -x end; beyond +x is a long fall), open on +y
    (where it joins the gallery), two brackets under it back to the Spire. Pivot: its top centre."""
    return _landing('SM_KN_Landing', 12103, 1)


def landing_mid():
    """SM_KN_LandingMid: a mid-landing, half a section up: the same, its end rail across -x (the flights meet its +x
    end) and its inner (+y) side railed too (no gallery stands beside it: a 6 m drop)."""
    return _landing('SM_KN_LandingMid', 12107, -1)


def crown():
    """SM_KN_Crown: the Spire's Crown at 60 m: a gallery like the others with the vane mounts at its four corners, and
    over it the Crown's ring: a hoop of alloy 21 m across, 6 m up, twelve horns curving up and in from it, and at its
    middle the crystal the storm is gathered in (the Bolt comes down from it). Gaps in its rail on the west (the stair)
    and the east (the lift-stone). Pivot: the gallery's top centre."""
    rng = _rng(12104)
    p = Part('SM_KN_Crown', (ALLOY, ENAMEL, GLOW, ELECTRUM, CRYSTAL))
    E = LEG + .3
    _grating(p, rng, -E, E, -E, -HOLE, 0.0)
    _grating(p, rng, -E, E, HOLE, E, 0.0)
    _grating(p, rng, -E, -HOLE, -HOLE, HOLE, 0.0)
    _grating(p, rng, HOLE, E, -HOLE, HOLE, 0.0)
    for (ax, ay), (bx, by) in (((-E, -E), (DOOR[0], -E)), ((DOOR[1], -E), (E, -E)), ((E, -E), (E, E)), ((E, E), (LIFT_GAP[1], E)), ((LIFT_GAP[0], E), (-E, E)),
                               ((-E, E), (-E, -E))):
        railing(p, (ax, ay, 0.0), (bx, by, 0.0), 1.1, STEEL, ALLOY, 2.0, .03)
    h = HOLE + .15
    for (ax, ay), (bx, by) in (((-h, -h), (h, -h)), ((h, -h), (h, h)), ((h, h), (-h, h)), ((-h, h), (-h, -h))):
        railing(p, (ax, ay, 0.0), (bx, by, 0.0), 1.1, PAINT_OCHRE, ENAMEL, 2.0, .035)
    up = plan.CROWN_TOP - plan.CROWN
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        gbox(p, (sx * 9.0 - 1.1, sy * 9.0 - 1.1, 0.0), (sx * 9.0 + 1.1, sy * 9.0 + 1.1, .3), ENAMEL, STRIPE_AMBER, 1.0, .03)
        strut(p, (sx * 9.0, sy * 9.0, .3), (sx * 7.4, sy * 7.4, up + 1.6), .12, STEEL_DARK)
    torus(p, (0, 0, up + 2.0), 10.6, .2, STEEL_DARK, ALLOY, 48, 8)
    torus(p, (0, 0, up + 2.0), 10.6, .06, GOLD, ELECTRUM, 48, 4)
    for k in range(12):
        a = math.tau * k / 12
        c, s = math.cos(a), math.sin(a)
        tube(p, [(c * 10.6, s * 10.6, up + 2.0), (c * 9.4, s * 9.4, up + 5.5), (c * 6.0, s * 6.0, up + 8.4), (c * 2.6, s * 2.6, up + 7.4)], [.2, .17, .12, .04],
             vary(rng, STEEL, .04), ALLOY, 8, True, True)
        gem(p, (c * 2.5, s * 2.5, up + 7.3), .08, .3, GLOW, GLOW_CHARGE, (-c, -s, -.3), 4)
    torus(p, (0, 0, up + .5), 2.4, .15, STEEL_DARK, ALLOY, 24, 6)
    for k in range(6):
        a = math.tau * k / 6
        strut(p, (math.cos(a) * 2.4, math.sin(a) * 2.4, up + .5), (math.cos(a) * 10.6, math.sin(a) * 10.6, up + 2.0), .07, STEEL_DARK)
        strut(p, (math.cos(a) * 2.4, math.sin(a) * 2.4, up + .5), (math.cos(a) * .6, math.sin(a) * .6, up + 2.4), .06, STEEL_DARK)
    gem(p, (0, 0, up + 3.3), 1.0, 2.6, CRYSTAL, CRYSTAL_ICE, Z, 6, low=1.6)
    gem(p, (0, 0, up + 3.3), .45, 1.9, GLOW, GLOW_BOLT, Z, 6, low=1.2)
    return sdone(p, 12104, 'any', dust=.0, amount=.1)


def vane():
    """SM_KN_Vane: one of the four vanes that hold the storm on the Crown: a night-blue housing 1.6 m long, and standing
    from it a crystal fin 2.4 m tall in an alloy frame, a red AL lamp on the housing (a static target: only the sidearm
    stops it). Base pivot; front +x."""
    rng = _rng(12105)
    p = Part('SM_KN_Vane', (ENAMEL, ALLOY, GLOW, ELECTRUM, CRYSTAL))
    bevel_box(p, (0, 0, .45), (.8, .6, .45), vary(rng, ENAMEL_NIGHT, .1), ENAMEL, .05)
    for k in range(6):
        bar(p, (-.81, -.45 + k * .18, .15), (-.81, -.45 + k * .18, .75), .03, .03, ENAMEL, ENAMEL_VIOLET)
    torus(p, (0, 0, .92), .3, .05, GOLD, ELECTRUM, 16, 6)
    q = np.array([(-.5, 0, .95), (.55, 0, .95), (.35, 0, 3.3), (-.2, 0, 2.6)])
    for s in (-1, 1):
        t = q + np.array([0, s * .03, 0])
        p.add(t, [[0, 1, 2, 3] if s < 0 else [3, 2, 1, 0]], CRYSTAL_ICE, CRYSTAL, False)
    for a, b in ((q[0], q[1]), (q[1], q[2]), (q[2], q[3]), (q[3], q[0])):
        strut(p, tuple(a), tuple(b), .035, STEEL, ALLOY, 6)
    blob(p, (.82, 0, .6), (.05, .12, .1), GLOW_WARD, GLOW, 1, .02, 9)
    gem(p, (.1, 0, 2.0), .1, .5, GLOW, GLOW_CHARGE, Z, 4)
    return sdone(p, 12105, dust=.4, amount=.15)


def bolt():
    """SM_KN_Bolt: the Standing Bolt: the storm coming down the Spire's middle from the Crown's crystal into the hearth,
    a column 1.5 m in radius and 66 m tall, many rings along it so the material can make it writhe (MI_AI_Bolt).
    Tag AithraBolt. Base pivot."""
    p = Part('SM_KN_Bolt', (GLOW,))
    sides, rings = 20, 66
    v, faces = [], []
    for i in range(rings + 1):
        z = plan.CROWN_TOP * i / rings
        for j in range(sides):
            a = math.tau * j / sides
            v.append((math.cos(a) * 1.5, math.sin(a) * 1.5, z))
    for i in range(rings):
        for j in range(sides):
            a, b, c, d = i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j
            faces.append([a, b, c, d])
    p.add(np.array(v, np.float64), faces, GLOW_BOLT, GLOW, True)
    return sdone(p, 12106, dust=.0, amount=.0)


def eye_floor():
    """SM_KN_EyeFloor: the Eye's floor: a round court 30 m in radius of pale stone and alloy plates in three rings, studs
    along twelve radial lines running in to the hearth (5 m in radius, 1.4 m deep, its bottom alive while the Bolt comes
    down: the GLOW faces), a low kerb round the hearth with violet marks. The floor's top at z 0.15. Base pivot at its
    middle."""
    rng = _rng(12110)
    p = Part('SM_KN_EyeFloor', (STONE, ALLOY, GLOW, ENAMEL))
    R, PIT = plan.EYE_R, plan.PIT_R
    sides = 64
    rings = [(PIT + .6, R * .35), (R * .35, R * .7), (R * .7, R)]
    for k, (r0, r1) in enumerate(rings):
        for j in range(sides):
            a0, a1 = math.tau * j / sides, math.tau * (j + 1) / sides
            z = .15
            q = np.array([(math.cos(a0) * r0, math.sin(a0) * r0, z), (math.cos(a0) * r1, math.sin(a0) * r1, z),
                          (math.cos(a1) * r1, math.sin(a1) * r1, z), (math.cos(a1) * r0, math.sin(a1) * r0, z)])
            slot = ALLOY if (j + k) % 3 else STONE
            p.add(q, [[0, 1, 2, 3]], vary(rng, STEEL_DARK if slot == ALLOY else CONCRETE_DARK, .08), slot, False)
    lathe(p, [(R + .4, 0.0), (R, .15)], CONCRETE_DARK, STONE, sides)
    for j in range(12):
        a = math.tau * (j + .5) / 12
        for r in np.arange(PIT + 1.2, R - 1.0, 1.0):
            gbox(p, (math.cos(a) * r - .25, math.sin(a) * r - .25, .1), (math.cos(a) * r + .25, math.sin(a) * r + .25, .16), ALLOY, STEEL_DARK, .5, .0)
    # the pit: its wall going down, its glowing bottom, its parapet
    lathe(p, [(PIT, .15), (PIT, -1.4)], CONCRETE_DARK, STONE, 40)
    cylinder(p, (0, 0, -1.45), PIT, .05, GLOW_WHITE, GLOW, 40)
    lathe(p, [(PIT + .6, .15), (PIT + .6, .75), (PIT, .75), (PIT, .15)], CONCRETE, STONE, 40)
    for j in range(8):
        a = math.tau * j / 8
        bar(p, (math.cos(a) * (PIT + .6), math.sin(a) * (PIT + .6), .76), (math.cos(a + .25) * (PIT + .6), math.sin(a + .25) * (PIT + .6), .76), .1, .02, ENAMEL,
            STRIPE_AMBER)
    return sdone(p, 12110, 'any', dust=.0, amount=.15)


def keep():
    """SM_KN_Keep: the Keeper's Room, built into the ward ring's north wall: a block of pale stone 10 m deep (x) and 16
    wide, 8 m tall, with a band of crystal windows 1.8 m up along its front (+x, toward the Spire), a doorway at its
    front's -y end (1.8 m by 2.8; its door is SM_KN_KeepDoor), one room inside with a floor and a ceiling. Base pivot."""
    rng = _rng(12111)
    p = Part('SM_KN_Keep', (STONE, CRYSTAL, ALLOY, ENAMEL))
    D, W, H, T = 10.0, 16.0, 8.0, .4
    gbox(p, (0.0, -W / 2, 0.0), (D, W / 2, .2), STONE, CONCRETE_DARK, 2.0, .02)
    gbox(p, (0.0, -W / 2, H - .4), (D, W / 2, H), STONE, CONCRETE, 2.0, .03)
    gbox(p, (0.0, -W / 2, 0.0), (T, W / 2, H), STONE, vary(rng, CONCRETE, .03), 1.4, .03, skip='')
    gbox(p, (0.0, -W / 2, 0.0), (D, -W / 2 + T, H), STONE, vary(rng, CONCRETE, .03), 1.4, .03)
    gbox(p, (0.0, W / 2 - T, 0.0), (D, W / 2, H), STONE, vary(rng, CONCRETE, .03), 1.4, .03)
    # the front (+x): solid below the windows, the window band, solid above; a doorway at its -y end
    door0, door1 = -W / 2 + 1.2, -W / 2 + 3.0
    gbox(p, (D - T, door1, 0.0), (D, W / 2, 1.8), STONE, CONCRETE, 1.4, .03)
    gbox(p, (D - T, -W / 2, 2.8), (D, door1, 6.0), STONE, CONCRETE, 1.4, .03)
    gbox(p, (D - T, -W / 2, 0.0), (D, door0, 2.8), STONE, CONCRETE, 1.4, .03)
    gbox(p, (D - T, door1, 4.6), (D, W / 2, 6.0), STONE, CONCRETE, 1.4, .03)
    gbox(p, (D - T, -W / 2, 6.0), (D, W / 2, H), STONE, CONCRETE, 1.4, .03)
    for k in range(6):
        y0 = door1 + .1 + k * (W / 2 - door1 - .1) / 6
        y1 = door1 + .1 + (k + 1) * (W / 2 - door1 - .1) / 6 - .12
        gbox(p, (D - .25, y0, 1.85), (D - .15, y1, 4.55), CRYSTAL, GLASS, 2.0, .0)
        gbox(p, (D - .3, y1, 1.8), (D - .1, y1 + .12, 4.6), ALLOY, STEEL_DARK, 2.0, .0)
    bar(p, (D + .02, -W / 2, 6.6), (D + .02, W / 2, 6.6), .5, .03, ENAMEL, PAINT_OCHRE, up=X)
    gbox(p, (.4, -W / 2 + .4, 0.0), (D - .4, W / 2 - .4, .25), STONE, CONCRETE_PALE, 2.0, .01)
    return sdone(p, 12111, dust=2.0, amount=.15)


def keep_door():
    """SM_KN_KeepDoor: the Keeper's Room's door (1.8 m by 2.8), white enamel with violet bands, shut until the
    Thunderhead falls (tag AithraKeep).
    Base pivot."""
    p = Part('SM_KN_KeepDoor', (ENAMEL, ALLOY))
    gbox(p, (-.06, -.9, 0.0), (.06, .9, 2.8), ENAMEL, PAINT_WHITE, 1.0, .02)
    bar(p, (.07, -.75, 1.4), (.07, -.55, 1.4), .05, .05, ALLOY, STEEL)
    for z in (.6, 2.2):
        bar(p, (.07, -.85, z), (.07, .85, z), .2, .02, ENAMEL, STRIPE_AMBER, up=X)
    return sdone(p, 12112, dust=.5, amount=.15)


def lift():
    """SM_KN_Lift: the lift-stone: a platform 4 m square in an alloy cage on three sides, open toward -y (the Spire), a
    lamp over it. Base pivot (the platform's underside)."""
    rng = _rng(12114)
    p = Part('SM_KN_Lift', (ALLOY, ENAMEL, GLOW))
    _grating(p, rng, -2.0, 2.0, -2.0, 2.0, .35)
    for (ax, ay), (bx, by) in (((-2.0, 2.0), (2.0, 2.0)), ((-2.0, -2.0), (-2.0, 2.0)), ((2.0, -2.0), (2.0, 2.0))):
        railing(p, (ax, ay, .35), (bx, by, .35), 1.1, PAINT_OCHRE, ENAMEL, 1.0, .03)
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        strut(p, (sx * 2.0, sy * 2.0, .35), (sx * 2.0, sy * 2.0, 3.0), .05, STEEL_DARK)
    for (ax, ay), (bx, by) in (((-2.0, -2.0), (2.0, -2.0)), ((-2.0, 2.0), (2.0, 2.0)), ((-2.0, -2.0), (-2.0, 2.0)), ((2.0, -2.0), (2.0, 2.0))):
        strut(p, (ax, ay, 3.0), (bx, by, 3.0), .06, STEEL)
    blob(p, (0, 0, 2.95), (.15, .15, .06), GLOW_LAMP, GLOW, 1, .02, 5)
    return sdone(p, 12114, dust=.2, amount=.12)


MESHES = [spire, deck, landing, landing_mid, crown, vane, bolt, eye_floor, keep, keep_door, lift]
CONTRACT = {
    'SM_KN_Spire': {'size': (25.6, 25.6, NEEDLE), 'tol': .08},
    'SM_KN_Deck': {'pivot': 'any'},
    'SM_KN_Landing': {'pivot': 'any'},
    'SM_KN_LandingMid': {'pivot': 'any'},
    'SM_KN_Crown': {'pivot': 'any'},
    'SM_KN_Bolt': {'size': (0, 0, plan.CROWN_TOP), 'tol': .02},
    'SM_KN_EyeFloor': {'pivot': 'any'},
}
