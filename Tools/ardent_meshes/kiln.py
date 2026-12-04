"""The Kiln (level 11; Tools/ardent/README.md is the contract): the tower over the Forge, its decks and landings, the
Crown and its mirror, the drives, the beam, the Works' ring wall and gate, the Forge's floor, the control room and its
console, the goods lift, the heliostats of the Mirror Field, and the lake's old Pump House (where she arrives).

The tower is an open lattice of galvanised steel 24 m square and 70 m tall: four box legs, girts at every deck, X
braces in every face (they cross above head height, so a doorway at a deck's level stays clear). The Mirror Field turns
the sun onto the Crown's mirror, which sends it straight down the tower's middle into the Forge: a column of white light
2.6 m across. Pure numpy through kit and structures' helpers. Metres, Unreal axes (x forward, y right, z up).
"""
from kit import *  # noqa: F401,F403
import physis_ardent_plan as plan
from structures import _rng, sdone, strut, railing, opening, lean_roof, gbox, bar, gem, arr, CORRUGATED, X, Y, Z  # noqa: F401

LEG = plan.LEG
TOP = 70.0
HOLE = 4.0                        # half the beam's hole through every deck
DOOR = (plan.LANDING[0] - plan.KILN[0], plan.LANDING[1] - plan.KILN[0])   # local x of the doorway in the west face
LIFT_GAP = (plan.LIFT[0] - plan.KILN[0] - 2.2, plan.LIFT[0] - plan.KILN[0] + 2.2)   # local x of the gap in the east side


def _box_leg(p, x, y, z0, z1, w=.6, colour=STEEL):
    gbox(p, (x - w, y - w, z0), (x + w, y + w, z1), ALLOY, colour, 2.0, .04)


def tower():
    """SM_DN_Tower: the Kiln's lattice tower: legs at (+-12, +-12) from the Forge's floor to 70 m, girts round it at
    every deck (12, 24, 36, 48, 60) and at the top, X braces in each face between them, the top frame that hangs the
    Crown's mirror, and the lift's two guide rails up the east face. Base pivot at the tower's middle."""
    rng = _rng(11101)
    p = Part('SM_DN_Tower', (ALLOY, ENAMEL, STONE))
    levels = (0.0,) + plan.DECKS + (plan.CROWN, TOP)
    corners = ((-LEG, -LEG), (LEG, -LEG), (LEG, LEG), (-LEG, LEG))
    for x, y in corners:
        gbox(p, (x - 1.2, y - 1.2, 0.0), (x + 1.2, y + 1.2, .8), STONE, CONCRETE, 1.0, .04)
        _box_leg(p, x, y, .8, TOP, .5, vary(rng, STEEL, .03))
    for k, z in enumerate(levels[1:]):
        for j in range(4):
            (ax, ay), (bx, by) = corners[j], corners[(j + 1) % 4]
            bar(p, (ax, ay, z - .25), (bx, by, z - .25), .4, .5, ALLOY, STEEL)
    for k in range(len(levels) - 1):
        z0, z1 = levels[k] + (.8 if k == 0 else 0.0), levels[k + 1] - .5
        for j in range(4):
            (ax, ay), (bx, by) = corners[j], corners[(j + 1) % 4]
            strut(p, (ax, ay, z0), (bx, by, z1), .14, STEEL_DARK, ALLOY, 6)
            strut(p, (bx, by, z0), (ax, ay, z1), .14, STEEL_DARK, ALLOY, 6)
    # the top frame: two pairs of beams across, a ring the Crown's mirror hangs from
    for s in (-1, 1):
        bar(p, (-LEG, s * 4.0, TOP - .4), (LEG, s * 4.0, TOP - .4), .5, .7, ALLOY, STEEL)
        bar(p, (s * 4.0, -LEG, TOP - .9), (s * 4.0, LEG, TOP - .9), .5, .7, ALLOY, STEEL)
    torus(p, (0, 0, TOP - 1.6), 11.0, .22, STEEL_DARK, ALLOY, 48, 6)
    for k in range(8):
        a = math.tau * k / 8
        strut(p, (math.cos(a) * 11.0, math.sin(a) * 11.0, TOP - 1.6), (math.cos(a) * 11.0, math.sin(a) * 11.0, plan.MIRROR_Z + 1.4), .08, STEEL_DARK)
    # the lift's guide rails, outside the east face
    lx = plan.LIFT[0] - plan.KILN[0]
    for dx in (-2.2, 2.2):
        gbox(p, (lx + dx - .12, LEG + .3, .2), (lx + dx + .12, LEG + .55, plan.CROWN + 3.0), ALLOY, STEEL_DARK, 2.0, .01)
        for z in np.arange(4.0, plan.CROWN + 2.0, 8.0):
            bar(p, (lx + dx, LEG + .55, z), (lx + dx, LEG, z), .2, .2, ALLOY, STEEL_DARK)
    bar(p, (lx - 2.4, LEG + .45, plan.CROWN + 3.0), (lx + 2.4, LEG + .45, plan.CROWN + 3.0), .3, .3, ENAMEL, STRIPE_AMBER)
    return sdone(p, 11101, dust=3.0, amount=.12)


def _grating(p, rng, x0, x1, y0, y1, z, colour=STEEL):
    gbox(p, (x0, y0, z - .3), (x1, y1, z), ALLOY, vary(rng, colour, .03), 2.0, .02)
    n = int((x1 - x0) / .5)
    for k in range(n):
        x_ = x0 + (k + .5) * (x1 - x0) / n
        bar(p, (x_, y0 + .05, z + .004), (x_, y1 - .05, z + .004), .04, .01, ALLOY, STEEL_DARK)


def deck():
    """SM_DN_Deck: one of the tower's decks: a grating 24.6 m square round the beam's hole (8 m), handrails round its
    edge and round the hole, a doorway gap in the west edge where the stair's landing joins it. Pivot: the deck's top
    centre (the tower's middle)."""
    rng = _rng(11102)
    p = Part('SM_DN_Deck', (ALLOY, ENAMEL))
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
    return sdone(p, 11102, 'any', dust=.0, amount=.1)


def _landing(name, seed, rails):
    """A grating 3 m along x by 6.6 across with handrails on the named sides ('-y', '+y', '-x', '+x'), two brackets under
    it back to the tower. Pivot: its top centre."""
    rng = _rng(seed)
    p = Part(name, (ALLOY,))
    L, W = 3.0, 6.6
    _grating(p, rng, -L / 2, L / 2, -W / 2, W / 2, 0.0)
    ends = {'-y': ((-L / 2, -W / 2), (L / 2, -W / 2)), '+y': ((-L / 2, W / 2), (L / 2, W / 2)),
            '-x': ((-L / 2, -W / 2), (-L / 2, W / 2)), '+x': ((L / 2, -W / 2), (L / 2, W / 2))}
    for side in rails:
        (x0, y0), (x1, y1) = ends[side]
        railing(p, (x0, y0, 0.0), (x1, y1, 0.0), 1.1, STEEL, ALLOY, 1.5, .03)
    for s in (-1, 1):
        strut(p, (s * L / 2 * .8, -W / 2, -.3), (s * L / 2 * .8, W / 2, -2.6), .1, STEEL_DARK, ALLOY, 6)
    return sdone(p, seed, 'any', dust=.0, amount=.1)


def landing():
    """SM_DN_Landing: a deck's landing on the tower stair: handrails on its outer (-y) side and its north end (+x); open
    on +y, where it joins the deck, and on -x, where the flights arrive and leave (walked in Play 2026-11-22: with the
    north end open she walked off it)."""
    return _landing('SM_DN_Landing', 11103, ('-y', '+x'))


def landing_mid():
    """SM_DN_LandingMid: a mid-landing, half a deck up, where the flights turn: handrails on both sides (no deck to join
    on +y at its height) and its south end (-x); open only on +x, where the flights arrive and leave."""
    return _landing('SM_DN_LandingMid', 11113, ('-y', '+y', '-x'))


def crown():
    """SM_DN_Crown: the tower's Crown at 60 m: a deck like the others with the drive mounts at its four corners, and over
    it the Crown's mirror: a ring of mirror facets from 2.5 to 10.5 m out, 6 m up, each tilted to send the field's light
    straight down the tower's middle. Gaps in its rail on the west (the stair) and the east (the lift). Pivot: the
    deck's top centre."""
    rng = _rng(11104)
    p = Part('SM_DN_Crown', (ALLOY, ENAMEL, MIRROR))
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
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        gbox(p, (sx * 9.0 - 1.1, sy * 9.0 - 1.1, 0.0), (sx * 9.0 + 1.1, sy * 9.0 + 1.1, .3), ENAMEL, STRIPE_AMBER, 1.0, .03)
        strut(p, (sx * 9.0, sy * 9.0, .3), (sx * 6.5, sy * 6.5, plan.MIRROR_Z - plan.CROWN - .3), .12, STEEL_DARK)
    up = plan.MIRROR_Z - plan.CROWN
    rings, sides = 4, 36
    for i in range(rings):
        r0, r1 = 2.5 + i * 2.0, 2.5 + (i + 1) * 2.0 - .08
        for j in range(sides):
            a0, a1 = math.tau * j / sides + .006, math.tau * (j + 1) / sides - .006
            # each facet faces down and in, so the field's light (arriving from below and outside) goes down the middle
            tilt = .18 * (r0 + r1) / 2 / 10.5
            pts = []
            for r, a in ((r0, a0), (r1, a0), (r1, a1), (r0, a1)):
                pts.append((math.cos(a) * r, math.sin(a) * r, up + r * tilt))
            q = np.array(pts)
            p.add(q[::-1], [[0, 1, 2, 3]], MIRROR_GLASS, MIRROR, False)
            back = q + np.array([0, 0, .12])
            p.add(back, [[0, 1, 2, 3]], MIRROR_BACK, ALLOY, False)
    torus(p, (0, 0, up + 2.0), 10.6, .18, STEEL_DARK, ALLOY, 48, 6)
    torus(p, (0, 0, up + .5), 2.4, .15, STEEL_DARK, ALLOY, 24, 6)
    for k in range(12):
        a = math.tau * k / 12
        strut(p, (math.cos(a) * 2.4, math.sin(a) * 2.4, up + .5), (math.cos(a) * 10.6, math.sin(a) * 10.6, up + 2.0), .07, STEEL_DARK)
    return sdone(p, 11104, 'any', dust=.0, amount=.1)


def drive():
    """SM_DN_Drive: one of the four drives that hold the Crown's mirror on the Forge: an ochre housing 1.6 m long with
    its motor, a gear ring and an amber lamp (a static target: the sidearm stops it). Base pivot; front +x."""
    rng = _rng(11105)
    p = Part('SM_DN_Drive', (ENAMEL, ALLOY, GLOW, ELECTRUM))
    bevel_box(p, (0, 0, .55), (.8, .6, .55), vary(rng, PAINT_OCHRE, .04), ENAMEL, .05)
    s0 = len(p.v)
    cylinder(p, (0, 0, 0), .42, .5, STEEL_DARK, ALLOY, 16)
    v = np.asarray(p.v[s0:], np.float64)
    p.v[s0:] = (np.stack([v[:, 2], v[:, 1], v[:, 0]], 1) + arr((.8, 0, .55))).tolist()
    torus(p, (1.3, 0, .55), .45, .07, BRASS, ELECTRUM, 24, 6, 'x')
    for k in range(6):
        bar(p, (-.81, -.45 + k * .18, .2), (-.81, -.45 + k * .18, .9), .03, .03, ENAMEL, tone(PAINT_OCHRE, .7))
    blob(p, (0, 0, 1.18), (.1, .1, .08), GLOW_AMBER, GLOW, 1, .02, 9)
    tube(p, [(0, .6, .9), (0, .9, 1.6), (0, 1.0, 2.6)], .05, RUBBER, ALLOY, 6, True, False)
    return sdone(p, 11105, dust=.4, amount=.15)


def beam():
    """SM_DN_Beam: the Forge's beam: the field's sunlight coming down the tower's middle from the Crown's mirror, a
    column 2.6 m in radius and 66 m tall (open ended; MI_AD_Beam makes it a soft column of light). Tag ArdentBeam.
    Base pivot."""
    p = Part('SM_DN_Beam', (GLOW,))
    sides, rings = 32, 12
    v, faces = [], []
    for i in range(rings + 1):
        z = plan.MIRROR_Z * i / rings
        r = 2.6 * (1.0 + .08 * (i / rings))
        for j in range(sides):
            a = math.tau * j / sides
            v.append((math.cos(a) * r, math.sin(a) * r, z))
    for i in range(rings):
        for j in range(sides):
            a, b, c, d = i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j
            faces.append([a, b, c, d])
    p.add(np.array(v, np.float64), faces, GLOW_WHITE, GLOW, True)
    return sdone(p, 11106, dust=.0, amount=.0)


def works_wall():
    """SM_DN_WorksWall: 12 m of the Works' ring wall (along y), 7 m tall and 0.7 thick, cast concrete in its shuttering's
    bands, buttresses on its outer face (-x), a coping, the company's ochre band and a lamp. Inner face +x. Base pivot."""
    rng = _rng(11107)
    p = Part('SM_DN_WorksWall', (STONE, ENAMEL, GLOW))
    for k in range(5):
        z0, z1 = k * 1.4, (k + 1) * 1.4
        gbox(p, (-.35, -6.0, z0), (.35, 6.0, z1 - .02), STONE, vary(rng, CONCRETE, .04), 1.5, .02)
    gbox(p, (-.45, -6.05, 7.0), (.45, 6.05, 7.3), STONE, CONCRETE_PALE, 2.0, .03)
    for y_ in (-4.0, 0.0, 4.0):
        p_ = len(p.v)
        gbox(p, (-1.6, y_ - .35, 0.0), (-.35, y_ + .35, 2.2), STONE, CONCRETE_DARK, 1.0, .03)
        gbox(p, (-1.1, y_ - .35, 2.2), (-.35, y_ + .35, 5.0), STONE, CONCRETE_DARK, 1.0, .03)
    bar(p, (.36, -6.0, 4.6), (.36, 6.0, 4.6), .5, .03, ENAMEL, PAINT_OCHRE, up=X)
    blob(p, (.5, 0.0, 6.4), (.12, .2, .1), GLOW_LAMP, GLOW, 1, .02, 4)
    return sdone(p, 11107, dust=2.2, amount=.2)


def gate():
    """SM_DN_Gate: the Works' gatehouse: two concrete pylons 4 m square and 9 m tall either side of a 12 m opening, a
    steel lintel with the company's band, rails for the doors in the ground. The opening faces +x and -x (the gate is
    passed along x). Base pivot."""
    rng = _rng(11108)
    p = Part('SM_DN_Gate', (STONE, ENAMEL, ALLOY))
    for s in (-1, 1):
        gbox(p, (-2.0, s * 6.0 + (0.0 if s > 0 else -4.0), 0.0), (2.0, s * 6.0 + (4.0 if s > 0 else 0.0), 9.0), STONE, vary(rng, CONCRETE, .03), 1.4, .04)
        gbox(p, (-2.2, s * 6.0 + (0.0 if s > 0 else -4.0) - .1, 9.0), (2.2, s * 6.0 + (4.0 if s > 0 else 0.0) + .1, 9.4), STONE, CONCRETE_PALE, 2.0, .03)
    gbox(p, (-1.2, -6.0, 7.6), (1.2, 6.0, 8.8), ALLOY, STEEL, 2.0, .03)
    bar(p, (1.21, -6.0, 8.2), (1.21, 6.0, 8.2), .6, .03, ENAMEL, STRIPE_AMBER, up=X)
    for s in (-1, 1):
        gbox(p, (s * .6 - .08, -10.0, 0.0), (s * .6 + .08, 10.0, .06), ALLOY, STEEL_DARK, 2.0, .005)
    return sdone(p, 11108, dust=2.0, amount=.18)


def gate_door():
    """SM_DN_GateDoor: the Works' gate shut: two steel leaves meeting in the middle of the 12 m opening, 7.4 m tall,
    ochre with the Just's amber bands, and the forced seal along their meeting edge glowing magenta (tag ArdentGate:
    the director hides it once all three Draws are shut). Base pivot."""
    rng = _rng(11109)
    p = Part('SM_DN_GateDoor', (ENAMEL, ALLOY, GLOW))
    for s in (-1, 1):
        y0, y1 = (0.04, 6.0) if s > 0 else (-6.0, -.04)
        gbox(p, (-.3, y0, 0.05), (.3, y1, 7.5), ENAMEL, vary(rng, PAINT_OCHRE, .04), 1.2, .03)
        for z in (1.2, 3.7, 6.2):
            bar(p, (.31, y0 + .2, z), (.31, y1 - .2, z), .4, .03, ENAMEL, STRIPE_AMBER, up=X)
            bar(p, (-.31, y0 + .2, z), (-.31, y1 - .2, z), .4, .03, ENAMEL, STRIPE_AMBER, up=X)
        for z in np.arange(.4, 7.4, .9):
            bar(p, (.32, y0 + .1, z), (.32, y1 - .1, z), .05, .02, ALLOY, STEEL_DARK, up=X)
    gbox(p, (-.34, -.05, .1), (.34, .05, 7.45), GLOW, GLOW_FORCED, 2.0, .0)
    return sdone(p, 11109, dust=1.5, amount=.18)


def forge():
    """SM_DN_Forge: the Forge's floor: a round casting floor 30 m in radius of steel plate on concrete, radial channels
    running in to the crucible pit (5 m in radius, 1.4 m deep, its bottom white-hot while the beam comes down: the
    GLOW faces), a low parapet round the pit. The floor's top at z 0.15. Base pivot at its middle."""
    rng = _rng(11110)
    p = Part('SM_DN_Forge', (STONE, ALLOY, GLOW, ENAMEL))
    R, PIT = plan.FORGE_R, plan.PIT_R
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
    return sdone(p, 11110, 'any', dust=.0, amount=.15)


def control():
    """SM_DN_Control: the Kiln's control room, built into the Works' north wall: a concrete block 10 m deep (x) and 16 wide,
    8 m tall, with a band of windows 1.8 m up along its front (+x, toward the Forge), a doorway at its front's -y end
    (1.8 m by 2.8; its door is SM_DN_ControlDoor), a room inside with a floor and ceiling, a stair up to its roof on
    its back. Base pivot."""
    rng = _rng(11111)
    p = Part('SM_DN_Control', (STONE, CRYSTAL, ALLOY, ENAMEL))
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
    return sdone(p, 11111, dust=2.0, amount=.15)


def control_door():
    """SM_DN_ControlDoor: the control room's steel door (1.8 m by 2.8), shut until the Crucible falls (tag ArdentControl).
    Base pivot."""
    p = Part('SM_DN_ControlDoor', (ENAMEL, ALLOY))
    gbox(p, (-.06, -.9, 0.0), (.06, .9, 2.8), ENAMEL, PAINT_WHITE, 1.0, .02)
    bar(p, (.07, -.75, 1.4), (.07, -.55, 1.4), .05, .05, ALLOY, STEEL)
    for z in (.6, 2.2):
        bar(p, (.07, -.85, z), (.07, .85, z), .2, .02, ENAMEL, STRIPE_AMBER, up=X)
    return sdone(p, 11112, dust=.5, amount=.15)


def console():
    """SM_DN_Console: the Kiln's master console: a long desk 6 m wide of dials and dark glass, the master lever in its
    middle (its red grip at 1.3 m), a worn chair before it. Front (the operator's side) +x. Base pivot."""
    rng = _rng(11113)
    p = Part('SM_DN_Console', (ENAMEL, ALLOY, CRYSTAL, GLOW, CLOTH))
    gbox(p, (-.6, -3.0, 0.0), (.4, 3.0, .9), ENAMEL, vary(rng, PAINT_WHITE, .03), 1.0, .04)
    q = np.array([(.4, -3.0, .9), (-.6, -3.0, 1.5), (-.6, 3.0, 1.5), (.4, 3.0, .9)])
    p.add(q, [[0, 3, 2, 1]], tone(PAINT_WHITE, .85), ENAMEL, False)
    for k in range(10):
        y_ = -2.7 + k * .6
        p.add(np.array([(.2, y_, 1.03), (-.35, y_, 1.36), (-.35, y_ + .45, 1.36), (.2, y_ + .45, 1.03)]) + np.array([.01, 0, .01]), [[0, 3, 2, 1]], GLASS, CRYSTAL,
              False)
        blob(p, (.0, y_ + .22, 1.2), (.03, .03, .02), GLOW_AMBER if k % 3 else GLOW_FORCED, GLOW, 1, .01, k)
    gbox(p, (-.8, -3.0, 0.0), (-.6, 3.0, 2.4), ENAMEL, PAINT_WHITE, 1.0, .03)
    for k in range(6):
        y_ = -2.5 + k * 1.0
        cylinder(p, (-.58, y_, 1.9), .14, .02, (.04, .04, .04), CRYSTAL, 16)
    strut(p, (.1, 0, .9), (.25, 0, 1.3), .04, STEEL, ALLOY, 8)
    blob(p, (.26, 0, 1.32), (.07, .07, .07), PAINT_RED, ENAMEL, 1, .02, 3)
    gbox(p, (.9, -.35, 0.0), (1.4, .35, .5), CLOTH, (.18, .12, .08), .6, .02)
    gbox(p, (1.35, -.35, .5), (1.45, .35, 1.2), CLOTH, (.18, .12, .08), .6, .02)
    return sdone(p, 11113, dust=.3, amount=.12)


def lift():
    """SM_DN_Lift: the goods lift's platform: 4 m square, a steel cage on three sides, open toward -y (the tower), a lamp
    over it. Base pivot (the platform's underside)."""
    rng = _rng(11114)
    p = Part('SM_DN_Lift', (ALLOY, ENAMEL, GLOW))
    _grating(p, rng, -2.0, 2.0, -2.0, 2.0, .35)
    for (ax, ay), (bx, by) in (((-2.0, 2.0), (2.0, 2.0)), ((-2.0, -2.0), (-2.0, 2.0)), ((2.0, -2.0), (2.0, 2.0))):
        railing(p, (ax, ay, .35), (bx, by, .35), 1.1, PAINT_OCHRE, ENAMEL, 1.0, .03)
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        strut(p, (sx * 2.0, sy * 2.0, .35), (sx * 2.0, sy * 2.0, 3.0), .05, STEEL_DARK)
    for (ax, ay), (bx, by) in (((-2.0, -2.0), (2.0, -2.0)), ((-2.0, 2.0), (2.0, 2.0)), ((-2.0, -2.0), (-2.0, 2.0)), ((2.0, -2.0), (2.0, 2.0))):
        strut(p, (ax, ay, 3.0), (bx, by, 3.0), .06, STEEL)
    blob(p, (0, 0, 2.95), (.15, .15, .06), GLOW_AMBER, GLOW, 1, .02, 5)
    return sdone(p, 11114, dust=.2, amount=.12)


def helio_post():
    """SM_DN_HelioPost: a heliostat's post: a concrete footing, a steel pipe, the drive's gearbox at its head (the
    mirror turns about a point 2.6 m up). Base pivot."""
    rng = _rng(11115)
    p = Part('SM_DN_HelioPost', (STONE, ALLOY, ENAMEL))
    cylinder(p, (0, 0, 0), .45, .3, CONCRETE, STONE, 12)
    cylinder(p, (0, 0, .3), .16, 1.95, STEEL, ALLOY, 12)
    bevel_box(p, (0, 0, 2.35), (.28, .22, .2), PAINT_WHITE, ENAMEL, .03)
    cylinder(p, (0, 0, 2.55), .12, .1, STEEL_DARK, ALLOY, 10)
    return sdone(p, 11115, dust=.8, amount=.12)


def helio_mirror():
    """SM_DN_HelioMirror: a heliostat's mirror: four facets of mirror glass making a face 4.2 m square, its normal +x,
    on a steel frame behind it. Centre pivot (the point it turns about); the level aims each one."""
    p = Part('SM_DN_HelioMirror', (MIRROR, ALLOY))
    s = 2.1
    for i in range(2):
        for j in range(2):
            y0, y1 = -s + i * s + .025, -s + (i + 1) * s - .025
            z0, z1 = -s + j * s + .025, -s + (j + 1) * s - .025
            p.add(np.array([(.06, y0, z0), (.06, y1, z0), (.06, y1, z1), (.06, y0, z1)]), [[0, 1, 2, 3]], MIRROR_GLASS, MIRROR, False)
            p.add(np.array([(.03, y0, z0), (.03, y0, z1), (.03, y1, z1), (.03, y1, z0)]), [[0, 1, 2, 3]], MIRROR_BACK, ALLOY, False)
    for z in (-1.4, 0.0, 1.4):
        bar(p, (0.0, -s, z), (0.0, s, z), .08, .06, ALLOY, STEEL_DARK)
    for y_ in (-1.0, 1.0):
        bar(p, (-.02, y_, -s), (-.02, y_, s), .08, .06, ALLOY, STEEL_DARK)
    bevel_box(p, (-.15, 0, 0), (.12, .12, .12), STEEL_DARK, ALLOY, .02)
    return sdone(p, 11116, 'centre')


def pump_house():
    """SM_DN_PumpHouse: the lake's old pumping station on the south rise, where the current sets her down: a brick hall
    14 m along x and 10 wide, tall round-headed windows, a pitched corrugated roof, a brick chimney 16 m tall, the dead
    intake main leaving its -y side toward where the lake was. Front +x. Base pivot."""
    rng = _rng(11117)
    p = Part('SM_DN_PumpHouse', (STONE, WOOD, CORRUGATED, ALLOY, ENAMEL))
    L, W, H = 14.0, 10.0, 6.5
    brick = (.36, .17, .10)
    gbox(p, (-L / 2 - .3, -W / 2 - .3, -.3), (L / 2 + .3, W / 2 + .3, .4), STONE, CONCRETE_DARK, 1.0, .03)
    for k in range(int(H / .5)):
        z0 = .4 + k * .5
        gbox(p, (-L / 2, -W / 2, z0), (L / 2, W / 2, z0 + .48), STONE, vary(rng, brick, .07), 1.2, .015)
    gable_roof(p, (0, 0, H + .4), L, W, 2.4, vary(rng, RUST_PALE, .06), CORRUGATED, .4, .08, 0.0)
    for x_ in (-4.5, -1.5, 1.5, 4.5):
        for s in (-1, 1):
            opening(p, (x_, s * (W / 2 + .005), 1.4), 90.0 * s, 1.3, 3.2, frame=STEEL_DARK)
    opening(p, (L / 2 + .005, 0.0, .4), 0.0, 2.4, 3.6, frame=STEEL_DARK, sill=False)
    for k in range(int(15.5 / .5)):
        z0 = k * .5
        w_ = 1.5 - .02 * k
        gbox(p, (-L / 2 + 1.0 - w_, W / 2 - 2.0 - w_, z0), (-L / 2 + 1.0 + w_, W / 2 - 2.0 + w_, z0 + .48), STONE, vary(rng, brick, .07), 1.0, .015)
    tube(p, [(-2.0, -W / 2 - .2, 1.2), (-2.0, -W / 2 - 3.0, 1.2), (-2.0, -W / 2 - 14.0, .8)], .6, STEEL_DARK, ALLOY, 16, True, False)
    for y_ in (-W / 2 - 6.0, -W / 2 - 10.0):
        bar(p, (-2.0, y_, 0.0), (-2.0, y_, .7), .8, .3, STONE, CONCRETE)
    bar(p, (L / 2 + .02, -2.5, 5.2), (L / 2 + .02, 2.5, 5.2), .6, .03, ENAMEL, PAINT_TEAL, up=X)
    return sdone(p, 11117, dust=1.8, amount=.22, centre_xy=False)


MESHES = [tower, deck, landing, landing_mid, crown, drive, beam, works_wall, gate, gate_door, forge, control, control_door, console, lift, helio_post, helio_mirror,
          pump_house]
CONTRACT = {
    'SM_DN_Tower': {'size': (25.2, 25.2, TOP), 'tol': .05},
    'SM_DN_Deck': {'pivot': 'any'},
    'SM_DN_Landing': {'pivot': 'any'},
    'SM_DN_LandingMid': {'pivot': 'any'},
    'SM_DN_Crown': {'pivot': 'any'},
    'SM_DN_Beam': {'size': (0, 0, plan.MIRROR_Z), 'tol': .02},
    'SM_DN_WorksWall': {'size': (0, 12.1, 7.3), 'tol': .05},
    'SM_DN_Forge': {'pivot': 'any'},
    'SM_DN_HelioMirror': {'pivot': 'centre', 'size': (0, 4.2, 4.2), 'tol': .05},
    'SM_DN_PumpHouse': {'offset': True},
}
