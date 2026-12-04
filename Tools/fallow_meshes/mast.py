"""The Mast, the Close and the Assembly (level 13; Tools/fallow/README.md is the contract): the Cipher's aerial on
Exchange Square with its galleries, landings, Crown and horns and its service lift; the Close's paved court; the
Assembly's hall, its door, and the Redoubt's blast door.

The Mast is a riveted steel lattice tower 24 m square and 70 m tall with an aerial above it to 96 m: four box legs,
girts at every gallery, and in every face between them a pointed brace of two struts that meet over the face's middle
(so a doorway at a gallery's level stays clear), rust and old grey-green paint, red obstruction lamps. Its interfaces
are the Spire's (Aithra) and the Kiln tower's (Ardent): the same landings and flights from the plan. Pure numpy through
kit and structures' helpers. Metres, Unreal axes (x forward, y right, z up).
"""
from kit import *  # noqa: F401,F403
import physis_fallow_plan as plan
from structures import _rng, sdone, strut, railing, gbox, bar, gem, arr, unit, ivy, moss, X, Y, Z  # noqa: F401

LEG = plan.LEG
TOP = 70.0
NEEDLE = 96.0
HOLE = 4.0                        # half the cable well through every gallery
DOOR = (plan.LANDING[0] - plan.MAST[0], plan.LANDING[1] - plan.MAST[0])   # local x of the doorway in the west face
LIFT_GAP = (plan.LIFT[0] - plan.MAST[0] - 2.2, plan.LIFT[0] - plan.MAST[0] + 2.2)   # local x of the gap in the east side


def _box_leg(p, x, y, z0, z1, w=.6, colour=STEEL):
    gbox(p, (x - w, y - w, z0), (x + w, y + w, z1), ENAMEL, colour, 2.0, .04)


def mast():
    """SM_FN_Mast: the Cipher's aerial: box legs at (+-12, +-12) from concrete footings to 70 m, girts round it at every
    gallery (12, 24, 36, 48, 60) and at the top, a pointed brace of two struts in each face between them with lattice
    lacing, the top frame that carries the Crown's ring, an aerial above it to 96 m with three rings of rods, red
    obstruction lamps, a bundle of feeder cables down its middle, and the service lift's two guide rails up the east
    face; ivy to the first gallery. Base pivot at the Mast's middle."""
    rng = _rng(13101)
    p = Part('SM_FN_Mast', (ALLOY, ENAMEL, STONE, RED, GLOW, CLOTH))
    levels = (0.0,) + plan.DECKS + (plan.CROWN, TOP)
    corners = ((-LEG, -LEG), (LEG, -LEG), (LEG, LEG), (-LEG, LEG))
    for x, y in corners:
        gbox(p, (x - 1.6, y - 1.6, 0.0), (x + 1.6, y + 1.6, .9), STONE, CONCRETE, 1.0, .05)
        for k in range(len(levels) - 1):
            _box_leg(p, x, y, max(levels[k], .9), levels[k + 1], .5, vary(rng, PAINT_GREEN if k % 2 else PAINT_GREEN_PALE, .05))
        for z in levels[1:-1]:
            gbox(p, (x - .58, y - .58, z - .9), (x + .58, y + .58, z - .6), RED, vary(rng, RUST, .08), 1.0, .02)
        ivy(p, rng, (x * 1.04, y * 1.04, .8), (x * 1.04, y * 1.04, 11.0), 30, .7)
    for k, z in enumerate(levels[1:]):
        for j in range(4):
            (ax, ay), (bx, by) = corners[j], corners[(j + 1) % 4]
            bar(p, (ax, ay, z - .25), (bx, by, z - .25), .4, .5, ENAMEL, vary(rng, PAINT_GREEN, .05))
    for k in range(len(levels) - 1):
        z0, z1 = levels[k] + (.9 if k == 0 else 0.0), levels[k + 1] - .5
        for j in range(4):
            (ax, ay), (bx, by) = corners[j], corners[(j + 1) % 4]
            mx, my = (ax + bx) / 2, (ay + by) / 2
            for cx, cy in ((ax, ay), (bx, by)):
                a_, b_ = arr((cx, cy, z0)), arr((mx, my, z1))
                bar(p, a_, b_, .26, .26, RED if (j + k) % 3 == 0 else ENAMEL, vary(rng, RUST if (j + k) % 3 == 0 else PAINT_GREEN, .06), up=(cx, cy, 0))
                # lacing back to the leg
                for t_ in (.3, .6):
                    q = a_ + (b_ - a_) * t_
                    strut(p, tuple(q), (cx, cy, q[2] + 1.2), .05, STEEL_DARK)
            gbox(p, (mx - .35, my - .35, z1 - .5), (mx + .35, my + .35, z1 + .1), RED, RUST_DARK, 1.0, .02)
    # the top frame: two pairs of beams across, the ring the Crown's horns stand under
    for s in (-1, 1):
        bar(p, (-LEG, s * 4.0, TOP - .4), (LEG, s * 4.0, TOP - .4), .5, .7, ENAMEL, PAINT_GREEN)
        bar(p, (s * 4.0, -LEG, TOP - .9), (s * 4.0, LEG, TOP - .9), .5, .7, ENAMEL, PAINT_GREEN)
    # the aerial: four ribs leaning in from the top frame to a pole, three rings of rods, lamps
    for x, y in corners:
        tube(p, [(x, y, TOP), (x * .45, y * .45, TOP + 9.0), (x * .06, y * .06, TOP + 15.0)], [.34, .26, .16], vary(rng, PAINT_WHITE, .04), ENAMEL, 6, True, False)
    tube(p, [(0, 0, TOP + 13.0), (0, 0, NEEDLE - 4.0), (0, 0, NEEDLE)], [.42, .2, .05], PAINT_TRAM, ENAMEL, 8, True, False)
    for z, r in ((TOP + 15.0, 2.2), (TOP + 19.0, 1.6), (TOP + 22.5, 1.0)):
        for k in range(8):
            a = math.tau * k / 8 + z
            strut(p, (0, 0, z), (math.cos(a) * r, math.sin(a) * r, z + .2), .035, STEEL_PALE)
            strut(p, (math.cos(a) * r, math.sin(a) * r, z - .5), (math.cos(a) * r, math.sin(a) * r, z + .9), .025, STEEL_PALE)
    for c in ((0, 0, NEEDLE - .1),) + tuple((x, y, TOP + .3) for x, y in corners):
        blob(p, c, (.22, .22, .22), GLOW_CIPHER, GLOW, 1, .0, 3)
    # the feeders down the middle
    for k in range(5):
        a = math.tau * k / 5
        tube(p, [(math.cos(a) * .5, math.sin(a) * .5, .3), (math.cos(a + .4) * .5, math.sin(a + .4) * .5, 35.0), (math.cos(a) * .4, math.sin(a) * .4, TOP)], .09,
             RUBBER, ENAMEL, 5, True, False)
    gbox(p, (-1.4, -1.4, 0.0), (1.4, 1.4, .6), STONE, CONCRETE_DARK, 1.0, .04)
    # the lift's guide rails, outside the east face
    lx = plan.LIFT[0] - plan.MAST[0]
    for dx in (-2.2, 2.2):
        gbox(p, (lx + dx - .12, LEG + .3, .2), (lx + dx + .12, LEG + .55, plan.CROWN + 3.0), ALLOY, STEEL_DARK, 2.0, .01)
        for z in np.arange(4.0, plan.CROWN + 2.0, 8.0):
            bar(p, (lx + dx, LEG + .55, z), (lx + dx, LEG, z), .2, .2, ALLOY, STEEL_DARK)
    bar(p, (lx - 2.4, LEG + .45, plan.CROWN + 3.0), (lx + 2.4, LEG + .45, plan.CROWN + 3.0), .3, .3, ENAMEL, STRIPE_AMBER)
    return sdone(p, 13101, dust=3.0, amount=.2)


def _grating(p, rng, x0, x1, y0, y1, z, colour=STEEL):
    gbox(p, (x0, y0, z - .3), (x1, y1, z), ALLOY, vary(rng, colour, .03), 2.0, .02)
    n = int((x1 - x0) / .5)
    for k in range(n):
        x_ = x0 + (k + .5) * (x1 - x0) / n
        bar(p, (x_, y0 + .05, z + .004), (x_, y1 - .05, z + .004), .04, .01, ALLOY, STEEL_DARK)


def deck():
    """SM_FN_Deck: one of the Mast's galleries: a grating 24.6 m square round the cable well (8 m), handrails round its
    edge and round the hole, a doorway gap in the west edge where the stair's landing joins it. Pivot: the deck's top
    centre (the Mast's middle)."""
    rng = _rng(13102)
    p = Part('SM_FN_Deck', (ALLOY, ENAMEL))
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
    return sdone(p, 13102, 'any', dust=.0, amount=.1)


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
    """SM_FN_Landing: one of the Mast stair's gallery landings: a grating 3 m along x by 6.6 across, handrails on its
    outer (-y) side and across its +x end (the flights arrive at its -x end; beyond +x is a long fall), open on +y
    (where it joins the gallery), two brackets under it back to the Mast. Pivot: its top centre."""
    return _landing('SM_FN_Landing', 13103, 1)


def landing_mid():
    """SM_FN_LandingMid: a mid-landing, half a section up: the same, its end rail across -x (the flights meet its +x
    end) and its inner (+y) side railed too (no gallery stands beside it: a 6 m drop)."""
    return _landing('SM_FN_LandingMid', 13107, -1)


def crown():
    """SM_FN_Crown: the Mast's Crown at 60 m: a gallery like the others with the horn mounts at its four corners, and
    over it the aerial's ring: a hoop of steel 21 m across, 6 m up, on eight stays, twelve dipole rods standing from it,
    and at its middle the feed drum the Cipher goes out through (red lamps: GLOW). Gaps in its rail on the west (the
    stair) and the east (the lift). Pivot: the gallery's top centre."""
    rng = _rng(13104)
    p = Part('SM_FN_Crown', (ALLOY, ENAMEL, GLOW, RED))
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
    torus(p, (0, 0, up + 2.0), 10.6, .2, vary(rng, PAINT_GREEN, .04), ENAMEL, 48, 6)
    for k in range(12):
        a = math.tau * k / 12
        c, s = math.cos(a), math.sin(a)
        strut(p, (c * 10.6, s * 10.6, up + 2.0), (c * 10.6, s * 10.6, up + 6.5), .07, vary(rng, STEEL_PALE, .04))
        strut(p, (c * 10.6, s * 10.6, up + 4.2), (c * 9.2, s * 9.2, up + 4.2), .04, STEEL_DARK)
        gem(p, (c * 10.6, s * 10.6, up + 6.7), .08, .2, RED, RUST, Z, 4)
    cylinder(p, (0, 0, up + .2), 1.6, 2.4, vary(rng, PAINT_GREEN, .04), ENAMEL, 16)
    cylinder(p, (0, 0, up + 2.6), 1.75, .2, STEEL_DARK, ALLOY, 16)
    for k in range(8):
        a = math.tau * k / 8
        strut(p, (math.cos(a) * 1.6, math.sin(a) * 1.6, up + 2.2), (math.cos(a) * 10.6, math.sin(a) * 10.6, up + 2.0), .06, STEEL_DARK)
        bar(p, (math.cos(a) * 1.62, math.sin(a) * 1.62, up + .5), (math.cos(a) * 1.62, math.sin(a) * 1.62, up + 2.3), .25, .03, ENAMEL, STRIPE_AMBER if k % 2 else HAZARD_BLACK,
            up=(math.cos(a), math.sin(a), 0))
    blob(p, (0, 0, up + 3.05), (.35, .35, .3), GLOW_CIPHER, GLOW, 1, .0, 3)
    return sdone(p, 13104, 'any', dust=.0, amount=.15)


def crown_horn():
    """SM_FN_CrownHorn: one of the Mast's four horns, which send the Cipher over the city: a grey-green driver housing
    1.6 m long, and standing from it a flared horn 2.4 m long tilted up toward +x, a red lamp on the housing (a static
    target: only the sidearm stops it). Base pivot; front +x."""
    rng = _rng(13105)
    p = Part('SM_FN_CrownHorn', (ENAMEL, ALLOY, GLOW))
    bevel_box(p, (0, 0, .45), (.8, .6, .45), vary(rng, PAINT_GREEN, .06), ENAMEL, .05)
    for k in range(6):
        bar(p, (-.81, -.45 + k * .18, .15), (-.81, -.45 + k * .18, .75), .03, .03, ENAMEL, HAZARD_BLACK)
    bar(p, (-.8, 0, .88), (.8, 0, .88), 1.2, .03, ENAMEL, STRIPE_AMBER)
    cylinder(p, (0, 0, .9), .3, .5, STEEL_DARK, ALLOY, 12)
    s0 = len(p.v)
    lathe(p, [(.16, 0.0), (.22, .7), (.5, 1.6), (1.0, 2.3)], vary(rng, PAINT_GREEN_PALE, .05), ENAMEL, 18)
    lathe(p, [(1.0, 2.3), (.5, 1.62), (.22, .72), (.14, .1)], HAZARD_BLACK, ENAMEL, 18)
    v = np.asarray(p.v[s0:], np.float64)
    c_, s_ = math.cos(math.radians(62.0)), math.sin(math.radians(62.0))        # tipped 62 degrees from upright toward +x
    p.v[s0:] = np.stack([v[:, 0] * c_ + v[:, 2] * s_ - .2, v[:, 1], -v[:, 0] * s_ + v[:, 2] * c_ + 1.5], 1).tolist()
    blob(p, (.82, 0, .6), (.05, .12, .1), GLOW_CIPHER, GLOW, 1, .02, 9)
    return sdone(p, 13105, dust=.4, amount=.15)


def close_floor():
    """SM_FN_CloseFloor: the Close's court: a round pavement COURT_R in radius of limestone flags in five rings, darker
    bands along eight radial lines, a bronze compass rose at its middle, grass and moss in the joints. The floor's top
    at z 0.15. Base pivot at its middle."""
    rng = _rng(13110)
    p = Part('SM_FN_CloseFloor', (STONE, ELECTRUM, CLOTH))
    R = plan.COURT_R
    sides = 64
    edges = [1.6, R * .2, R * .4, R * .6, R * .8, R]
    for k, (r0, r1) in enumerate(zip(edges, edges[1:])):
        for j in range(sides):
            a0, a1 = math.tau * j / sides, math.tau * (j + 1) / sides
            z = .15
            q = np.array([(math.cos(a0) * r0, math.sin(a0) * r0, z), (math.cos(a0) * r1, math.sin(a0) * r1, z),
                          (math.cos(a1) * r1, math.sin(a1) * r1, z), (math.cos(a1) * r0, math.sin(a1) * r0, z)])
            dark = j % 8 == 0
            p.add(q, [[0, 1, 2, 3]], vary(rng, CIVIC_DARK if dark else CIVIC, .07), STONE, False)
    lathe(p, [(R + .4, 0.0), (R, .15)], CIVIC_DARK, STONE, sides)
    cylinder(p, (0, 0, .1), 1.6, .06, BRONZE, ELECTRUM, 32)
    for j in range(8):
        a = math.tau * j / 8
        q = np.array([(0, 0, .165), (math.cos(a - .12) * .6, math.sin(a - .12) * .6, .165), (math.cos(a) * (1.5 if j % 2 == 0 else 1.0), math.sin(a) * (1.5 if j % 2 == 0 else 1.0), .165),
                      (math.cos(a + .12) * .6, math.sin(a + .12) * .6, .165)])
        p.add(q, [[0, 1, 2, 3]], BRASS, ELECTRUM, False)
    for k in range(90):
        a, d = rng.uniform(0, math.tau), R * math.sqrt(rng.uniform(.02, 1))
        blob(p, (math.cos(a) * d, math.sin(a) * d, .16), (.3, .3, .05), vary(rng, MOSS, .25), CLOTH, 1, .3, k)
    return sdone(p, 13110, 'any', dust=.0, amount=.2)


def assembly():
    """SM_FN_Assembly: the Assembly's hall, built into the Close's north wall: a block of limestone 10 m deep (x) and 16
    wide, 8 m tall, one room inside with a floor and a ceiling; its front (+x, toward the court) has a band of tall
    windows (their glass gone dark), a doorway at its -y end (1.8 m by 2.8; its door is SM_FN_AssemblyDoor), a portico
    of six columns 3 m in front of it carrying an entablature, and over the roof the drum and broken shell of its dome;
    ivy over the portico's -y end and into the dome. Base pivot (the room's back wall at x 0)."""
    rng = _rng(13111)
    p = Part('SM_FN_Assembly', (STONE, CRYSTAL, ALLOY, CLOTH, RED, ENAMEL))
    D, W, H, T = 10.0, 16.0, 8.0, .4
    gbox(p, (0.0, -W / 2, 0.0), (D, W / 2, .2), STONE, CIVIC_DARK, 2.0, .02)
    gbox(p, (0.0, -W / 2, H - .4), (D, W / 2, H), STONE, CIVIC, 2.0, .03)
    gbox(p, (0.0, -W / 2, 0.0), (T, W / 2, H), STONE, vary(rng, CIVIC, .03), 1.4, .03, skip='')
    gbox(p, (0.0, -W / 2, 0.0), (D, -W / 2 + T, H), STONE, vary(rng, CIVIC, .03), 1.4, .03)
    gbox(p, (0.0, W / 2 - T, 0.0), (D, W / 2, H), STONE, vary(rng, CIVIC, .03), 1.4, .03)
    door0, door1 = -W / 2 + 1.2, -W / 2 + 3.0
    gbox(p, (D - T, door1, 0.0), (D, W / 2, 1.8), STONE, CIVIC, 1.4, .03)
    gbox(p, (D - T, -W / 2, 2.8), (D, door1, 6.0), STONE, CIVIC, 1.4, .03)
    gbox(p, (D - T, -W / 2, 0.0), (D, door0, 2.8), STONE, CIVIC, 1.4, .03)
    gbox(p, (D - T, door1, 4.6), (D, W / 2, 6.0), STONE, CIVIC, 1.4, .03)
    gbox(p, (D - T, -W / 2, 6.0), (D, W / 2, H), STONE, CIVIC, 1.4, .03)
    for k in range(6):
        y0 = door1 + .1 + k * (W / 2 - door1 - .1) / 6
        y1 = door1 + .1 + (k + 1) * (W / 2 - door1 - .1) / 6 - .12
        gbox(p, (D - .25, y0, 1.85), (D - .15, y1, 4.55), CRYSTAL, GLASS, 2.0, .0)
        gbox(p, (D - .3, y1, 1.8), (D - .1, y1 + .12, 4.6), ALLOY, STEEL_DARK, 2.0, .0)
    gbox(p, (.4, -W / 2 + .4, 0.0), (D - .4, W / 2 - .4, .25), STONE, CONCRETE_PALE, 2.0, .01)
    # the portico: a step, six columns, an entablature (the doorway's bay stays clear)
    gbox(p, (D, -W / 2 - .5, 0.0), (D + 4.0, W / 2 + .5, .2), STONE, CIVIC_DARK, 2.0, .03)
    for k in range(6):
        y_ = -W / 2 + .3 + k * (W - .6) / 5
        column(p, (D + 3.2, y_, .2), .45, 7.0, vary(rng, CIVIC, .04), STONE, 12, sides=16)
    gbox(p, (D, -W / 2 - .3, 7.2), (D + 3.9, W / 2 + .3, 8.3), STONE, vary(rng, CIVIC, .03), 2.0, .05)
    gbox(p, (D - .2, -W / 2 - .5, 8.3), (D + 4.1, W / 2 + .5, 8.6), STONE, CONCRETE_PALE, 2.0, .04)
    # the dome: its drum, and what is left of its shell (the south-east third fell in)
    cx, R = D / 2, 4.6
    lathe(p, [(R, H), (R, H + 2.2), (R + .25, H + 2.2), (R + .25, H + 2.5)], vary(rng, CIVIC, .04), STONE, 24, (cx, 0, 0))
    nu, nv = 24, 6
    pts = []
    for i in range(nv + 1):
        el = math.radians(88.0 * i / nv)
        for j in range(nu + 1):
            az = math.radians(60.0 + 250.0 * j / nu)
            pts.append((cx + math.cos(el) * math.cos(az) * R, math.cos(el) * math.sin(az) * R, H + 2.5 + math.sin(el) * R * .9))
    m = nu + 1
    faces = []
    for i in range(nv):
        for j in range(nu):
            if (j < 3 or j > nu - 4) and i > 2 + (j % 3):
                continue
            faces.append([i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j])
    p.add(np.array(pts), faces + [f[::-1] for f in faces], BRONZE, ENAMEL, True)
    for j in range(0, nu + 1, 4):
        tube(p, [pts[i * m + j] for i in range(nv + 1)], .08, RUST_DARK, RED, 4, True, False)
    ivy(p, rng, (D + 3.6, -W / 2, .5), (D + 3.6, -W / 2 + 1.0, 8.4), 50, .7)
    ivy(p, rng, (D + 3.9, -W / 2, 8.4), (D + 3.9, 2.0, 8.5), 40, .6)
    ivy(p, rng, (cx + 3.0, 3.0, H + 2.4), (cx - 2.0, 4.0, H + 5.0), 40, .9)
    return sdone(p, 13111, dust=2.0, amount=.2)


def assembly_door():
    """SM_FN_AssemblyDoor: the Assembly's door (1.8 m by 2.8): bronze-faced oak, two panels, the Order's amber seal
    across it, shut until the Adjutant falls (tag FallowHall). Base pivot."""
    p = Part('SM_FN_AssemblyDoor', (ELECTRUM, ENAMEL, ALLOY))
    gbox(p, (-.06, -.9, 0.0), (.06, .9, 2.8), ELECTRUM, BRONZE, 1.0, .02)
    for y0, y1 in ((-.8, -.08), (.08, .8)):
        for z0, z1 in ((.2, 1.3), (1.5, 2.6)):
            gbox(p, (.06, y0, z0), (.085, y1, z1), ELECTRUM, tone(BRONZE, .8), 1.0, .01)
    bar(p, (.09, -.9, 1.4), (.09, .9, 1.4), .22, .02, ENAMEL, STRIPE_AMBER, up=X)
    bar(p, (.1, -.2, 1.4), (.1, .2, 1.4), .3, .03, ALLOY, STEEL_DARK, up=X)
    return sdone(p, 13112, dust=.5, amount=.15)


def redoubt_door():
    """SM_FN_RedoubtDoor: the Redoubt's blast door, set in the Assembly's back wall: a steel frame 3.2 m wide and 3 tall
    round a round vault door 2.4 m across with a spoked wheel and eight bolts, an intercom grille with a small red
    lamp beside it at head height (a prop: it never opens). Base pivot; faces +x."""
    rng = _rng(13113)
    p = Part('SM_FN_RedoubtDoor', (ALLOY, ENAMEL, GLOW, STONE))
    gbox(p, (-.25, -1.6, 0.0), (.1, 1.6, 3.0), STONE, CONCRETE_DARK, 1.0, .04)
    s0 = len(p.v)
    cylinder(p, (0, 0, 0), 1.2, .22, vary(rng, PAINT_GREEN, .04), ENAMEL, 28)
    torus(p, (0, 0, .22), 1.12, .06, STEEL_DARK, ALLOY, 28, 6)
    for k in range(8):
        a = math.tau * k / 8
        cylinder(p, (math.cos(a) * .95, math.sin(a) * .95, .22), .07, .05, STEEL, ALLOY, 8)
    torus(p, (0, 0, .36), .4, .035, STEEL_PALE, ALLOY, 20, 6)
    for k in range(5):
        a = math.tau * k / 5
        strut(p, (0, 0, .36), (math.cos(a) * .4, math.sin(a) * .4, .36), .025, STEEL_PALE)
    cylinder(p, (0, 0, .22), .09, .16, STEEL_DARK, ALLOY, 10)
    v = np.asarray(p.v[s0:], np.float64)
    p.v[s0:] = np.stack([v[:, 2] + .1, -v[:, 1], v[:, 0] + 1.45], 1).tolist()
    bevel_box(p, (.14, 1.35, 1.5), (.04, .16, .22), STEEL_DARK, ALLOY, .01)
    for k in range(5):
        bar(p, (.185, 1.25, 1.36 + k * .06), (.185, 1.45, 1.36 + k * .06), .02, .01, ENAMEL, HAZARD_BLACK, up=X)
    blob(p, (.19, 1.35, 1.78), (.02, .03, .03), GLOW_CIPHER, GLOW, 1, .0, 3)
    bar(p, (.11, -1.6, 2.85), (.11, 1.6, 2.85), .25, .02, ENAMEL, STRIPE_AMBER, up=X)
    return sdone(p, 13113, dust=.8, amount=.2)


def lift():
    """SM_FN_Lift: the Mast's service lift: a platform 4 m square in a steel cage on three sides, open toward -y (the Mast), a
    lamp over it. Base pivot (the platform's underside)."""
    rng = _rng(13114)
    p = Part('SM_FN_Lift', (ALLOY, ENAMEL, GLOW))
    _grating(p, rng, -2.0, 2.0, -2.0, 2.0, .35)
    for (ax, ay), (bx, by) in (((-2.0, 2.0), (2.0, 2.0)), ((-2.0, -2.0), (-2.0, 2.0)), ((2.0, -2.0), (2.0, 2.0))):
        railing(p, (ax, ay, .35), (bx, by, .35), 1.1, PAINT_OCHRE, ENAMEL, 1.0, .03)
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        strut(p, (sx * 2.0, sy * 2.0, .35), (sx * 2.0, sy * 2.0, 3.0), .05, STEEL_DARK)
    for (ax, ay), (bx, by) in (((-2.0, -2.0), (2.0, -2.0)), ((-2.0, 2.0), (2.0, 2.0)), ((-2.0, -2.0), (-2.0, 2.0)), ((2.0, -2.0), (2.0, 2.0))):
        strut(p, (ax, ay, 3.0), (bx, by, 3.0), .06, STEEL)
    blob(p, (0, 0, 2.95), (.15, .15, .06), GLOW_LAMP, GLOW, 1, .02, 5)
    return sdone(p, 13114, dust=.2, amount=.12)


MESHES = [mast, deck, landing, landing_mid, crown, crown_horn, close_floor, assembly, assembly_door, redoubt_door, lift]
CONTRACT = {
    'SM_FN_Mast': {'size': (27.2, 27.2, NEEDLE), 'tol': .12},
    'SM_FN_Deck': {'pivot': 'any'},
    'SM_FN_Landing': {'pivot': 'any'},
    'SM_FN_LandingMid': {'pivot': 'any'},
    'SM_FN_Crown': {'pivot': 'any'},
    'SM_FN_CloseFloor': {'pivot': 'any'},
    'SM_FN_Assembly': {'offset': True},
    'SM_FN_RedoubtDoor': {'offset': True},
}
