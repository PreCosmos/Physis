"""Mneme's figures (level 15; Tools/mneme/README.md is the contract): Marshal Adaeze Roth (the stand-in for her
MetaHuman), Kairos as a Lightform, the five Cosmoforms, and the Surety, the Compact's own machine.

Roth is a plain standing figure in the manner of Morrow's Stilled, with more care: a woman in her sixties in a Home
Command greatcoat, bare-headed, her hands at her sides. Kairos is her own figure in light. The Cosmoforms are vast
figures of light, each unlike the others: nothing about them is a face. The Surety is a tool made by two peoples: the
Adjutant's frame carrying the Warder's ring of plates, half grey-green steel, half bone white. Metres, Unreal axes.
"""
from kit import *  # noqa: F401,F403
from structures import _rng, strut, gem, arr, unit, rot, place, crystal, loft, bar, dish, X, Y, Z, TAU  # noqa: F401
from toolkit import ICO


def voussoirs(p, rng, c, r0, r1, t, n, slot, a_from=0.0, a_to=TAU, gap=.012, light=BONE, dark=BONE):
    """A ring (or an arc) of n wedge plates round c in the yz plane (its axis x), inner radius r0, outer r1, half
    thickness t."""
    c = arr(c)
    for k in range(n):
        a0 = a_from + (a_to - a_from) * k / n + gap
        a1 = a_from + (a_to - a_from) * (k + 1) / n - gap
        pts = []
        for s in (-t, t):
            for r in (r0, r1):
                for a in (a0, a1):
                    pts.append((s, math.sin(a) * r, math.cos(a) * r))
        hexa(p, arr(pts) + c, vary(rng, light if k % 2 else dark, .05), slot)


# ---------------------------------------------------------------- people

def _person(p, rng, height, bulk, coat_c, under_c, skin, hair, body=CLOTH, long_coat=.78):
    """A standing figure facing +x: boots, legs, a long coat with a collar and a belt, arms hanging, hands, neck, head,
    hair drawn back. Returns the shoulder height."""
    sh, hip = height * .815, height * .52
    hem = sh - (sh - .05) * long_coat - .03
    for sy in (-1, 1):
        tube(p, [(0, sy * .09, .07), (.0, sy * .095, hem + .12)], [.062 * bulk, .08 * bulk], under_c, body, 10)
        tube(p, [(-.05, sy * .095, .045), (.06, sy * .095, .04), (.15, sy * .095, .03)], [.05, .052, .04], col(.035, .032, .03), body, 8)
    prof = [(.235 * bulk, hem), (.215 * bulk, hem + .2), (.19 * bulk, hip), (.172 * bulk, hip + .14), (.2 * bulk, sh - .2), (.205 * bulk, sh - .06), (.15 * bulk, sh + .01),
            (.07, sh + .05)]
    s = len(p.v)
    lathe(p, prof, coat_c, body, 20)
    v = np.asarray(p.v[s:], np.float64)
    v[:, 0] *= .78                                           # a body is deeper side to side than front to back
    v[:, 0] += .012 * np.sin(v[:, 2] * 9.0) * (v[:, 2] < hip)   # the skirt of the coat hangs in folds
    p.v[s:] = v.tolist()
    torus(p, (0, 0, hip + .13), .176 * bulk, .018, tone(coat_c, .6), body, 20, 5)                                 # the belt
    lathe(p, [(.085, sh + .0), (.1, sh + .05), (.078, sh + .1)], tone(coat_c, .8), body, 14, (-.005, 0, 0))      # the collar, turned up
    for sy in (-1, 1):
        a, b, h_ = (0, sy * .215 * bulk, sh - .05), (-.01, sy * .255 * bulk, hip + .2), (.02, sy * .25 * bulk, hip - .04)
        tube(p, [a, b, h_], [.068 * bulk, .058 * bulk, .046], coat_c, body, 10)
        blob(p, (h_[0] + .01, h_[1], h_[2] - .06), .042, skin, body, 1, .05, 3 + sy, (.9, .6, 1.5))
        tube(p, [(0, sy * .2 * bulk, sh), (0, sy * .12, sh + .03)], [.07 * bulk, .06], coat_c, body, 8, False)
    tube(p, [(0, 0, sh + .02), (.012, 0, sh + .11)], .05, skin, body, 10)
    blob(p, (.028, 0, sh + .215), .105, skin, body, 2, .02, 5, (1.08, .9, 1.16))
    blob(p, (.118, 0, sh + .2), (.022, .02, .03), tone(skin, .95), body, 1, .0, 6)                              # the nose
    blob(p, (-.005, 0, sh + .245), .108, hair, body, 2, .04, 7, (1.06, .95, .95))                                # hair drawn back
    blob(p, (-.1, 0, sh + .2), .05, tone(hair, .9), body, 1, .08, 8)                                             # and knotted
    return sh, hip


def roth():
    """SM_XP_Roth (1.68 m): Marshal Adaeze Roth: a woman in her sixties, bare-headed, grey hair drawn back, a Home
    Command greatcoat to the calf, belted, its collar up, brass buttons in two rows, a marshal's bars at the collar; her
    hands at her sides, nothing in them. Base pivot; faces +x."""
    rng = _rng(15201)
    p = Part('SM_XP_Roth', (CLOTH, ELECTRUM))
    sh, hip = _person(p, rng, 1.68, 1.0, COAT, col(.07, .08, .07), SKIN_R, HAIR_R)
    for sy in (-1, 1):
        for k in range(5):
            z = hip + .2 + k * .1
            gem(p, (.158 - .004 * k, sy * .05, z), .012, .006, ELECTRUM, BRONZE_PALE, X, 8)
        for k in range(2):
            bevel_box(p, (.085, sy * (.06 + .02 * k), sh + .055), (.004, .006, .014), BRONZE_PALE, ELECTRUM, .002)
    bevel_box(p, (.175, 0, hip + .13), (.008, .028, .022), BRONZE_PALE, ELECTRUM, .004)                               # the buckle
    finish(p)
    return p


def kairos_light():
    """SM_XP_KairosLight (1.72 m): Kairos as a Lightform: her own figure in light, the coat's hem dissolving into
    threads that do not reach the ground, a slow halo of three thin rings about her, motes at her hands. Base pivot;
    faces +x; glow slot."""
    rng = _rng(15202)
    p = Part('SM_XP_KairosLight', (GLOW, CRYSTAL))
    q = Part('tmp', (CLOTH,))
    sh, hip = _person(q, rng, 1.72, .96, GLOW_KAIROS, GLOW_KAIROS, GLOW_KAIROS, GLOW_KAIROS, CLOTH, .7)
    v = np.asarray(q.v, np.float64)
    keep_face = [i for i, f in enumerate(q.f) if max(v[j, 2] for j in f) > .42]              # no boots, no shins: she ends in light
    z = v[:, 2]
    k = .55 + .45 * np.clip((z - .4) / 1.1, 0, 1)                                            # brighter toward the head
    cols = np.clip(np.asarray(GLOW_KAIROS)[:3][None, :] * k[:, None] + np.array([.25, .1, 0])[None, :] * (1 - k[:, None]) * .3, 0, 1)
    base = p.add(v, [q.f[i] for i in keep_face], cols, GLOW, True)
    for j in range(26):                           # threads from the hem
        a = TAU * j / 26 + rng.uniform(-.1, .1)
        r = .2 * (1 + .1 * rng.uniform(-1, 1))
        top = arr((math.cos(a) * r * .78, math.sin(a) * r, .5 + rng.uniform(0, .1)))
        low = top * arr((1.25, 1.25, 0)) + arr((0, 0, rng.uniform(.06, .22)))
        tube(p, [top, (top + low) / 2 + arr((0, 0, .03)), low], [.008, .005, .001], tone(GLOW_KAIROS, .8), GLOW, 3, False, True)
    for i, (tilt, r, zc) in enumerate(((rot('x', 18), .46, 1.2), (rot('y', -22) @ rot('x', -10), .54, 1.0), (rot('x', -30) @ rot('y', 12), .4, 1.42))):
        s = len(p.v)
        torus(p, (0, 0, 0), r, .006, tone(CRYSTAL_PALE, .9), CRYSTAL, 48, 4)
        place(p, s, tilt, (0, 0, zc))
    for sy in (-1, 1):
        for _ in range(5):
            c = arr((.04, sy * .25, hip - .1)) + rng.uniform(-.09, .09, 3)
            gem(p, c, rng.uniform(.006, .014), rng.uniform(.01, .02), GLOW, GLOW_FORM, Z, 4)
    v = np.asarray(p.v, np.float64)
    v[:, 2] -= v[:, 2].min()
    v[:, 2] *= 1.72 / v[:, 2].max()
    v[:, :2] -= (v[:, :2].min(0) + v[:, :2].max(0)) / 2
    p.v = v.tolist()
    return p


# ---------------------------------------------------------------- the Cosmoforms

def _fit(p, height):
    v = np.asarray(p.v, np.float64)
    v[:, 2] -= v[:, 2].min()
    v *= height / v[:, 2].max()
    v[:, :2] -= (v[:, :2].min(0) + v[:, :2].max(0)) / 2
    p.v = v.tolist()
    return p


def _form_rings(height):
    """Nested rings in a column: twelve great hoops one over another, breathing in and out, each a little off the level,
    a smaller counter-ring inside each, a thread of light up the middle strung with beads."""
    rng = _rng(15210)
    p = Part('SM_XP_Cosmoform0', (GLOW, CRYSTAL))
    n = 12
    for k in range(n):
        t = k / (n - 1)
        r = 9.0 + 7.0 * math.sin(t * math.pi) + 2.5 * math.sin(t * 5.1 + 1.0)
        zc = 6.0 + 62.0 * t
        tilt = rot('x', 9 * math.sin(k * 1.7)) @ rot('y', 9 * math.cos(k * 2.3))
        s = len(p.v)
        torus(p, (0, 0, 0), r, .42 - .18 * t, tone(GLOW_FORM, .95), GLOW, 72, 6)
        torus(p, (0, 0, 0), r * .62, .16, tone(GLOW_FORM_GOLD, .9), GLOW, 56, 4)
        torus(p, (0, 0, 0), r * 1.08, .09, tone(CRYSTAL_PALE, .9), CRYSTAL, 72, 4)
        for a in np.linspace(0, TAU, 5, endpoint=False) + k:
            strut(p, (math.cos(a) * r * .62, math.sin(a) * r * .62, 0), (math.cos(a) * r, math.sin(a) * r, 0), .06, tone(GLOW_FORM, .8), GLOW, 3)
        place(p, s, tilt, (0, 0, zc))
    tube(p, [(0, 0, 0), (0, 0, 35.0), (0, 0, 70.0)], [.5, .22, .05], GLOW_FORM, GLOW, 8, True, True)
    for z in np.linspace(3.0, 66.0, 22):
        gem(p, (0, 0, z), .5, .9, GLOW, GLOW_FORM_GOLD, Z, 6)
    return _fit(p, height)


def _form_tree(height):
    """A branching tree: a trunk of light dividing five times, each limb thinner and paler, a point of light at every
    tip and a crystal leaf beside it."""
    rng = _rng(15211)
    p = Part('SM_XP_Cosmoform1', (GLOW, CRYSTAL))

    def grow(base, d, length, r, depth):
        d = unit(d)
        side = unit(np.cross(d, arr((rng.uniform(-1, 1), rng.uniform(-1, 1), .3))))
        tip = base + d * length + side * length * rng.uniform(-.12, .12)
        mid = (base + tip) / 2 + side * length * rng.uniform(-.1, .1)
        c = mix(GLOW_FORM_GREEN, GLOW_FORM, depth / 5.0)
        tube(p, [base, mid, tip], [r, r * .82, r * .62], c, GLOW, 7 if depth < 2 else 5, depth == 5, True)
        if depth == 5:
            gem(p, tip, r * 2.2, r * 3.4, GLOW, GLOW_FORM, d, 5)
            leaf = tip + side * r * 5
            gem(p, leaf, r * 2.6, r * .5, CRYSTAL, tone(CRYSTAL_PALE, .9), unit(np.cross(d, side)), 6)
            return
        n = 3 if depth < 2 else 2
        spin = rng.uniform(0, TAU)
        A, B = frame(d)
        for k in range(n):
            a = spin + TAU * k / n
            nd = unit(d * rng.uniform(.9, 1.3) + (A * math.cos(a) + B * math.sin(a)) * rng.uniform(.55, .85) + arr((0, 0, .18)))
            grow(tip, nd, length * rng.uniform(.6, .74), r * .62, depth + 1)
    grow(arr((0, 0, 0)), arr((.02, .03, 1.0)), 30.0, 1.6, 0)
    for k in range(7):                            # roots of light running out over the floor
        a = TAU * k / 7 + rng.uniform(-.2, .2)
        e = arr((math.cos(a), math.sin(a), 0))
        tube(p, [arr((0, 0, 1.2)), e * 4 + arr((0, 0, .3)), e * rng.uniform(9, 16) + arr((0, 0, .06))], [1.2, .5, .08], tone(GLOW_FORM_GREEN, .9), GLOW, 5, False, True)
    return _fit(p, height)


def _form_lattice(height):
    """A lattice sphere: a great geodesic cage of light on three slender threads, a second cage turning inside it, a
    clear globe at its heart."""
    rng = _rng(15212)
    p = Part('SM_XP_Cosmoform2', (GLOW, CRYSTAL))
    c = arr((0, 0, 54.0))

    def cage(level, R, r, colour, M=None):
        v, f = ICO[level]
        v = v @ (M.T if M is not None else np.eye(3))
        edges = set()
        for tri in f:
            for a, b in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])):
                edges.add((min(a, b), max(a, b)))
        for a, b in sorted(edges):
            tube(p, [c + v[a] * R, c + v[b] * R], r, colour, GLOW, 4, False, False)
        for q in v:
            gem(p, c + q * R, r * 2.6, r * 2.6, GLOW, GLOW_FORM, q, 4)
    cage(2, 27.0, .2, tone(GLOW_FORM_VIOLET, .95))
    cage(1, 15.0, .26, tone(GLOW_FORM, .95), rot('x', 31) @ rot('z', 17))
    blob(p, c, 7.0, tone(CRYSTAL_PALE, .9), CRYSTAL, 3, .0, 4)
    blob(p, c, 2.2, GLOW_FORM_GOLD, GLOW, 2, .05, 5)
    for k in range(3):
        a = TAU * k / 3 + .4
        e = arr((math.cos(a), math.sin(a), 0))
        tube(p, [e * 13.0, e * 6.0 + arr((0, 0, 14.0)), c + e * 3.0 - arr((0, 0, 26.5))], [.5, .3, .16], tone(GLOW_FORM_VIOLET, .9), GLOW, 5, False, True)
    return _fit(p, height)


def _form_veil(height):
    """A folded veil: one sheet of light hanging from nothing, folded on itself in seven long pleats that open toward
    the ground, its edges weighted with crystal."""
    rng = _rng(15213)
    p = Part('SM_XP_Cosmoform3', (GLOW, CRYSTAL))
    nu, nv = 40, 56
    G = np.zeros((nu + 1, nv + 1, 3))
    C = np.zeros((nu + 1, nv + 1, 3))
    for i in range(nu + 1):
        u = i / nu                                # 0 at the top
        for j in range(nv + 1):
            w = j / nv * 2 - 1
            spread = 5.0 + 17.0 * u ** 1.3
            fold = math.sin(w * math.pi * 3.5) * (1.2 + 6.0 * u)
            sway = 3.0 * math.sin(u * 3.0 + w * 1.4)
            G[i, j] = (fold + sway * .4, w * spread + 1.5 * math.sin(u * 4.0), 64.0 * (1 - u) + 1.6 * math.sin(w * math.pi * 3.5 + 1.2) * u)
            C[i, j] = np.asarray(mix(GLOW_FORM_ROSE, GLOW_FORM, .5 + .5 * math.sin(w * math.pi * 3.5)))[:3] * (.62 + .38 * (1 - u))
    idx = np.arange((nu + 1) * (nv + 1)).reshape(nu + 1, nv + 1)
    faces = []
    for i in range(nu):
        for j in range(nv):
            a, b, c_, d = idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]
            faces += [[a, b, c_, d], [d, c_, b, a]]
    p.add(G.reshape(-1, 3), faces, C.reshape(-1, 3), GLOW, True)
    for j in range(0, nv + 1, 2):
        gem(p, G[nu, j] - arr((0, 0, .5)), .28, .7, CRYSTAL, tone(CRYSTAL_PALE, .9), Z, 5)
    for j in (0, nv):
        tube(p, G[:, j], .12, tone(CRYSTAL_PALE, .9), CRYSTAL, 4, False, True)
    return _fit(p, height)


def _form_hooded(height):
    """A tall hooded figure of planes: the outline of someone standing in a long mantle, made of flat blades of light
    that do not quite meet: a hood, shoulders, a mantle falling to the floor in eighteen long planes; inside the hood no
    face, only a point of light."""
    rng = _rng(15214)
    p = Part('SM_XP_Cosmoform4', (GLOW, CRYSTAL))
    Hh = 130.0
    sh = Hh * .8
    n = 18
    for k in range(n):                            # the mantle
        a0, a1 = TAU * (k + .08) / n, TAU * (k + .92) / n
        r_top, r_low = 9.0, 22.0 + 4.0 * math.sin(k * 2.1)
        pts = []
        for (a, r, z) in ((a0, r_top, sh), (a1, r_top, sh), (a1, r_low * .62, sh * .45), (a1, r_low, 0.0), (a0, r_low, 0.0), (a0, r_low * .62, sh * .45)):
            pts.append((math.cos(a) * r * .72, math.sin(a) * r, z))
        tint = mix(GLOW_FORM, GLOW_FORM_GOLD, .5 + .5 * math.sin(k * 1.3))
        cols = np.array([np.asarray(tint)[:3] * s for s in (1.0, 1.0, .8, .5, .5, .8)])
        p.add(arr(pts), [[0, 1, 2, 5], [5, 2, 3, 4], [5, 2, 1, 0], [4, 3, 2, 5]], cols, GLOW, False)
    for side in (-1, 1):                          # shoulders: two planes each
        q = arr([(0, side * 3.0, sh + 6.0), (0, side * 15.0, sh - 2.0), (5.0, side * 10.0, sh - 9.0), (5.5, side * 2.0, sh - 2.0)])
        p.add(q, [[0, 1, 2, 3], [3, 2, 1, 0]], tone(GLOW_FORM, .9), GLOW, False)
        q = arr([(0, side * 3.0, sh + 6.0), (0, side * 15.0, sh - 2.0), (-5.0, side * 10.0, sh - 9.0), (-5.5, side * 2.0, sh - 2.0)])
        p.add(q, [[0, 1, 2, 3], [3, 2, 1, 0]], tone(GLOW_FORM, .75), GLOW, False)
    top = arr((-1.0, 0, Hh))
    ring = [arr((math.cos(a) * 6.5 * (1.0 if math.cos(a) < .2 else .75) - 1.0, math.sin(a) * 7.5, sh + 5.0 + 3.0 * math.cos(a))) for a in np.linspace(.5, TAU - .5, 10)]
    brow = [q + (top - q) * .55 + arr((2.2, 0, 0)) for q in ring]
    for a, b, c_, d in zip(ring, ring[1:], brow[1:], brow):                                    # the hood, open toward +x
        t = tone(GLOW_FORM, rng.uniform(.75, 1.0))
        p.add(arr([a, b, c_, d]), [[0, 1, 2, 3], [3, 2, 1, 0]], t, GLOW, False)
        p.add(arr([d, c_, top]), [[0, 1, 2], [2, 1, 0]], t, GLOW, False)
    gem(p, (1.0, 0, sh + 12.0), 1.6, 2.4, GLOW, GLOW_FORM_GOLD, Z, 8)
    blob(p, (.5, 0, sh + 12.0), 5.2, tone(CRYSTAL_PALE, .85), CRYSTAL, 2, .0, 3, (.8, 1, 1.15))
    for k in range(n):                            # crystal at the mantle's hem
        a = TAU * (k + .5) / n
        r = 22.0 + 4.0 * math.sin(k * 2.1)
        gem(p, (math.cos(a) * r * .72, math.sin(a) * r, 1.2), .6, 1.6, CRYSTAL, tone(CRYSTAL_PALE, .9), Z, 5, low=1.2)
    return _fit(p, height)


def cosmoform(k):
    """SM_XP_Cosmoform0..4: the Cosmoforms, vast figures of light as tall as plan.COSMOFORMS says (64 to 130 m), each
    unlike the others: nested rings in a column; a branching tree; a lattice sphere; a folded veil; a tall hooded figure
    of planes. Base pivot; glow slots; no collision."""
    height = plan_heights()[k]
    return (_form_rings, _form_tree, _form_lattice, _form_veil, _form_hooded)[k](height)


def plan_heights():
    import physis_mneme_plan as plan
    return [c[2] for c in plan.COSMOFORMS]


# ---------------------------------------------------------------- the Surety

def surety():
    """SM_XE_Surety: the Surety, the Compact's own machine: about 8 m across its ring and 8 long, centre pivot (it
    hovers), its head toward +x. The Adjutant's long plated hull and four jointed legs, carrying the Warder's ring of
    plates round its middle and a second, tilted, behind it; its left side Home Command grey-green steel, its right the
    Vigil's bone white, and they meet in a welded seam down its back. One lens in its head, dark, with the Stay's rose
    deep in it; rose lamps where the Order's were amber and the Watch's violet; a signal mast with a dish, and crystal
    tines on the ring."""
    rng = _rng(15220)
    p = Part('SM_XE_Surety', (ENAMEL, ALLOY, GLOW, CRYSTAL, ELECTRUM))
    JOINT = STEEL_DARK
    rings = []
    for x_, w, h, z in ((-3.2, .5, .5, .3), (-2.5, 1.2, .95, .2), (-.8, 1.55, 1.2, .1), (1.0, 1.45, 1.15, .1), (2.3, 1.0, .8, .25), (3.0, .5, .45, .3)):
        rings.append([(x_, math.cos(a) * w, z + math.sin(a) * h) for a in np.linspace(0, TAU, 12, endpoint=False) + TAU / 24])
    R = np.array(rings)
    n = 12
    for i in range(len(rings) - 1):
        for j in range(n):
            q = np.array([R[i, j], R[i + 1, j], R[i + 1, (j + 1) % n], R[i, (j + 1) % n]])
            ctr = q.mean(0)
            q2 = ctr + (q - ctr) * .92
            p.add(q, [[3, 2, 1, 0]], JOINT, ALLOY, False)
            out = unit(np.cross(q[1] - q[0], q[3] - q[0])) * -.06
            green = ctr[1] < 0
            c = vary(rng, (HOME_GREEN_PALE if ctr[2] > .6 else HOME_GREEN) if green else (BONE if ctr[2] > .2 else tone(BONE, .86)), .06)
            p.add(np.concatenate([q2 + out, q2]), [[3, 2, 1, 0]] + [[k, (k + 1) % 4, (k + 1) % 4 + 4, k + 4] for k in range(4)], c, ENAMEL, False)
    for end, ring in ((0, R[0]), (1, R[-1])):
        ctr = ring.mean(0)
        p.add(np.concatenate([[ctr], ring]), [[0, 1 + j, 1 + (j + 1) % n] if end else [0, 1 + (j + 1) % n, 1 + j] for j in range(n)], JOINT, ALLOY, False)
    tube(p, [(-3.0, 0, .86), (-.8, 0, 1.36), (1.0, 0, 1.31), (2.9, 0, .8)], .07, BRONZE_PALE, ELECTRUM, 6, True, False)       # the seam down its back, brazed
    # the head: a wedge, half and half, one lens
    for side, c in ((-1, HOME_GREEN), (1, BONE)):
        y0, y1 = (side * .02, side * .72)
        q = np.array([(2.8, min(y0, y1), .0), (2.8, max(y0, y1), .0), (2.8, min(y0, y1) * .9, .9), (2.8, max(y0, y1) * .9, .9),
                      (4.2, min(y0, y1) * .45, .12), (4.2, max(y0, y1) * .45, .12), (4.1, min(y0, y1) * .4, .55), (4.1, max(y0, y1) * .4, .55)])
        hexa(p, [q[0], q[1], q[4], q[5], q[2], q[3], q[6], q[7]], vary(rng, c, .05), ENAMEL)
    s0 = len(p.v)
    gem(p, (0, 0, 0), .3, .12, CRYSTAL, col(.035, .022, .06), Z, 12)
    gem(p, (0, 0, 0), .11, .135, GLOW, GLOW_STAY, Z, 8)
    torus(p, (0, 0, 0), .33, .04, BRONZE_M, ELECTRUM, 18, 5)
    place(p, s0, rot('y', 90), (4.2, 0, .33))
    bevel_box(p, (3.2, 0, -.2), (.35, .4, .15), JOINT, ALLOY, .03)
    for s in (-1, 1):
        blob(p, (3.8, s * .4, .6), (.06, .05, .05), GLOW_STAY, GLOW, 1, .0, 4)
    # four legs: the left pair the Order's jointed steel, the right pair the Watch's plates on a crystal point
    for sx, sy in ((1.5, 1), (1.5, -1), (-1.8, 1), (-1.8, -1)):
        hip = arr((sx, sy * 1.25, .1))
        knee = arr((sx + (.5 if sx > 0 else -.5), sy * 2.7, .95))
        ankle = arr((sx + (.9 if sx > 0 else -.9), sy * 3.0, -2.7))
        blob(p, hip, .44, JOINT, ALLOY, 1, .03, 11)
        blob(p, knee, .33, JOINT, ALLOY, 1, .03, 12)
        blob(p, knee + arr((0, sy * .32, 0)), (.08, .05, .08), GLOW_STAY, GLOW, 1, .0, 5)
        if sy < 0:
            tube(p, [hip, knee], [.31, .25], vary(rng, HOME_GREEN, .05), ENAMEL, 8, True, False)
            tube(p, [knee, ankle], [.23, .15], vary(rng, HOME_GREEN_PALE, .05), ENAMEL, 8, True, False)
            for k in range(3):
                a = math.atan2(sy, 0) + (k - 1) * .8
                strut(p, ankle, ankle + arr((math.cos(a) * .6, math.sin(a) * .6, -.45)), .09, JOINT, ALLOY, 6)
        else:
            tube(p, [hip, knee], [.2, .16], JOINT, ALLOY, 6, True, False)
            tube(p, [knee, ankle], [.15, .1], JOINT, ALLOY, 6, True, False)
            for (a, b, w) in ((hip, knee, .5), (knee, ankle, .42)):
                for t in (.2, .5, .8):
                    c = a + (b - a) * t
                    d = unit(b - a)
                    o = unit(np.cross(d, X)) * (1 if (np.cross(d, X))[2] > 0 else -1)
                    bar(p, c - d * .32, c + d * .32, w, .06, ENAMEL, vary(rng, BONE, .05), up=arr((0, sy, .3)))
            crystal(p, ankle, unit((0, sy * .15, -1.0)), .13, .9, rng, tone(ICE, .7), CRYSTAL_PALE, core=GLOW_STAY, segs=1)
    # the Warder's ring round its middle: half grey-green, half bone white, on steel hoops; a second, tilted, behind
    def ring(radius, plates, width, thick, M, x0, tines):
        start = len(p.v)
        voussoirs(p, rng, (0, 0, 0), radius - width / 2, radius + width / 2, thick, plates // 2, ENAMEL, 0.0, math.pi, .03, BONE, tone(BONE, .88))
        voussoirs(p, rng, (0, 0, 0), radius - width / 2, radius + width / 2, thick, plates // 2, ENAMEL, math.pi, TAU, .03, HOME_GREEN, HOME_GREEN_PALE)
        for s in (-1, 1):
            pts = [arr((s * (thick + .03), math.sin(a) * radius, math.cos(a) * radius)) for a in np.linspace(0, TAU, 49)]
            tube(p, pts, .04, JOINT, ALLOY, 5, False, False)
        for k in range(plates):
            a = TAU * (k + .5) / plates
            c = arr((0, math.sin(a) * (radius + width / 2 + .02), math.cos(a) * (radius + width / 2 + .02)))
            if k % 3 == 0:
                gem(p, c, .09, .13, GLOW, GLOW_STAY, unit(c), 4)
            elif tines and math.sin(a) > 0 and k % 3 == 1:
                crystal(p, c, unit(c), .07, rng.uniform(.5, .85), rng, tone(ICE, .7), CRYSTAL_PALE, segs=1)
        for a in (math.radians(50), math.radians(130), math.radians(230), math.radians(310)):
            strut(p, (0, math.sin(a) * 1.3, math.cos(a) * 1.3 + .1), (0, math.sin(a) * (radius - width / 2), math.cos(a) * (radius - width / 2)), .06, STEEL, ALLOY, 6)
        place(p, start, M, (x0, 0, .15))
    ring(3.6, 20, .62, .09, np.eye(3), .1, True)
    ring(2.7, 16, .5, .08, rot('z', 24.0) @ rot('y', 14.0), -1.9, False)
    # the signal mast on its back, a dish, a rose lamp
    tube(p, [(-1.0, -.25, 1.2), (-1.0, -.25, 4.6)], [.12, .05], STEEL, ALLOY, 8, True, False)
    dish(p, (-1.0, -.25, 3.0), .6, unit((.7, -.5, .5)), BONE, boom=.3, slot=ENAMEL)
    blob(p, (-1.0, -.25, 4.7), .12, GLOW_STAY, GLOW, 1, .0, 3)
    for s in (-1, 1):                             # a band of lamps along each flank
        for x_ in (-1.5, 0.2, 1.4):
            blob(p, (x_, s * 1.56, .4), (.1, .04, .07), GLOW_STAY, GLOW, 1, .0, 3)
    grime(p, 0, .1, .9, 15220)
    centre(p)
    return p


MESHES = [roth, kairos_light, cosmoform, surety]
VARIANTS = {cosmoform: 5}
CONTRACT = {'SM_XP_Roth': {'size': (0, 0, 1.68), 'tol': .06, 'pivot': 'base'}, 'SM_XP_KairosLight': {'size': (0, 0, 1.72), 'tol': .03, 'pivot': 'base'},
            'SM_XE_Surety': {'pivot': 'centre'}}
for _k, _h in enumerate(plan_heights()):
    CONTRACT['SM_XP_Cosmoform%d' % _k] = {'size': (0, 0, _h), 'tol': .02, 'pivot': 'base'}
