"""Mneme's own structures and props (level 15; Tools/mneme/README.md is the contract).

The wrecks of the research fleet of 2301 (three hull sections, the Petrel's deck, the Tern's stern, ribs and hull wall
for the Tern's Keel, six kinds of wreckage), the humans' gantry, the Stay and the Hold's drum, the Engine Deck's floor,
the flag locker and the Tern's nameplate, the Albatross's strongroom, its door, the Roll and the Surety's Bond, the
survey beacon, the witnesses' shelter and crawler, the memorial's stone, sledge and tools, the Edge's floor and a small
universe. The Vigil's spans, islet, hung stones, Bound, dial, veil and gate are Eschatia's, used as they are.

The ships were unarmed: dishes, instrument booms, lab modules, radiators. Nothing here is a gun.

Pure numpy through kit and Arche's masonry and crystal helpers (loaded by their paths). Metres, Unreal axes.
"""
import importlib.util as _util
import sys as _sys

from kit import *  # noqa: F401,F403
import physis_mneme_plan as plan

_spec = _util.spec_from_file_location('physis_arche_structures', ROOT / 'Tools/arche_meshes/structures.py')
_ast = _util.module_from_spec(_spec)
_spec.loader.exec_module(_ast)
for _name in ('arr', 'gquad', 'gbox', 'bar', 'loft', 'ngon', 'gem', 'unit', 'rot', 'place'):
    globals()[_name] = getattr(_ast, _name)
_spec = _util.spec_from_file_location('physis_arche_figures', ROOT / 'Tools/arche_meshes/figures.py')
_fig = _util.module_from_spec(_spec)
_spec.loader.exec_module(_fig)
crystal = _fig.crystal
_here = str(HERE)
while _here in _sys.path:
    _sys.path.remove(_here)
_sys.path.insert(0, _here)
X, Y, Z = np.eye(3)
TAU = math.tau
_bevel_box = bevel_box


def bevel_box(part, c, h, colour, slot=0, bevel=.04, yaw=0., shade=None):
    """The toolkit's bevel_box; a plain box when the bevel is nothing (a zero bevel leaves degenerate faces)."""
    if bevel <= 1e-6 or min(np.asarray(h, np.float64)) < 2.5 * bevel:
        return box(part, c, h, colour, slot, yaw, shade)
    return _bevel_box(part, c, h, colour, slot, bevel, yaw, shade)


def _rng(seed):
    return np.random.default_rng(seed)


def sdone(p, seed=0, pivot='base', centre_xy=True, dust=1.2, amount=.14):
    """Ends a builder: a little grime and darkening toward the ground, then stands it on z 0 with its footprint centred
    ('base'), centres it ('centre'), or leaves it where it is ('any')."""
    grime(p, 0, amount, 1.6, seed)
    if pivot == 'base':
        v = np.asarray(p.v, np.float64)
        p.v = (v - np.array([0.0, 0.0, v[:, 2].min()])).tolist()
        ao(p, 0, dust, .68)
        finish(p, True, centre_xy, False)
    elif pivot == 'centre':
        centre(p)
    return p


def strut(p, a, b, r, colour=STEEL, slot=ALLOY, sides=6):
    tube(p, [a, b], r, colour, slot, sides, True, False)


def frost_top(p, start=0, amount=.5, keep=(GLOW,)):
    """Rime on what faces the sky: vertices added since start are drawn toward frost white by how high they stand in
    their part and a little noise (the cheap stand-in for a normal test: tops of things are pale)."""
    v = np.asarray(p.v[start:], np.float64)
    if not len(v):
        return
    c = np.asarray(p.c[start:], np.float64)
    lo, hi = v[:, 2].min(), v[:, 2].max()
    t = np.clip((v[:, 2] - lo) / max(hi - lo, 1e-6), 0, 1) ** 2 * amount * (.6 + .4 * noise2(v[:, 0] * .7, v[:, 1] * .7, 77))
    lit = np.zeros(len(v), bool)
    for s in keep:
        if s in p.slots:
            g = p.slots.index(s)
            for f, m in zip(p.f, p.m):
                if m == g:
                    for i in f:
                        if i >= start:
                            lit[i - start] = True
    t = np.where(lit, 0.0, t)
    c[:, :3] = c[:, :3] * (1 - t[:, None]) + np.asarray(FROST)[:3] * t[:, None]
    p.c[start:] = c.tolist()


def truss(p, a, b, w, colour=STEEL, slot=ALLOY, bays=None, r=.03, up=Z):
    """A three-chord lattice boom from a to b, w across: longerons and zig-zag bracing."""
    a, b = arr(a), arr(b)
    d = unit(b - a)
    s = unit(np.cross(d, up if abs(d @ arr(up)) < .95 else X))
    u = np.cross(s, d)
    length = float(np.linalg.norm(b - a))
    bays = bays or max(2, int(length / (w * 1.4)))
    offs = [s * w * .5 - u * w * .29, -s * w * .5 - u * w * .29, u * w * .58]
    for o in offs:
        strut(p, a + o, b + o, r, colour, slot, 4)
    for k in range(bays):
        t0, t1 = k / bays, (k + 1) / bays
        for i in range(3):
            o0, o1 = offs[i], offs[(i + 1) % 3]
            p0, p1 = a + d * length * t0 + (o0 if k % 2 == 0 else o1), a + d * length * t1 + (o1 if k % 2 == 0 else o0)
            strut(p, p0, p1, r * .7, colour, slot, 3)


def panel(p, q, out, colour, slot, thick=.06, shrink=.95, back=None, back_slot=None):
    """One hull plate on the quad q (4 x 3): drawn in toward its centre, stood `thick` proud along `out`, with its four
    edges; `back` adds the dark inner skin on the quad itself (seen through holes), two-sided."""
    q = arr(q)
    ctr = q.mean(0)
    n = np.cross(q[1] - q[0], q[3] - q[0])
    if n @ out < 0:
        q = q[::-1]
    inner = ctr + (q - ctr) * shrink
    outer = inner + unit(out) * thick
    p.add(np.concatenate([outer, inner]), [[0, 1, 2, 3]] + [[k, k + 4, (k + 1) % 4 + 4, (k + 1) % 4] for k in range(4)], colour, slot, False)
    if back is not None:
        p.add(q, [[0, 1, 2, 3], [3, 2, 1, 0]], back, back_slot, False)


def section(x, w, h, zc, n, e=2.6):
    """A hull's cross-section at x: n points of a superellipse w wide (half) and h tall (half) about height zc."""
    a = np.linspace(0, TAU, n, endpoint=False)
    cy, sz = np.cos(a), np.sin(a)
    return np.stack([np.full(n, x), w * np.sign(cy) * np.abs(cy) ** (2 / e), zc + h * np.sign(sz) * np.abs(sz) ** (2 / e)], 1)


def hull_shell(p, rng, xs, wfn, hfn, zc, n, gone, scorch, stripe=None, e=2.6, thick=.07, ribs=True, stringers=(), rib_r=.11, skip_ribs=()):
    """A ship's hull along x as plates on frames: rings at xs, n plates round. gone(i, j) leaves a plate out (the frames
    show); scorch(i, j) in 0..1 burns it; stripe(i, j) paints it survey orange. Returns the rings ((len(xs), n, 3))."""
    R = np.array([section(x, wfn(x), hfn(x), zc, n, e) for x in xs])
    for i in range(len(xs) - 1):
        for j in range(n):
            k = (j + 1) % n
            q = [R[i, j], R[i + 1, j], R[i + 1, k], R[i, k]]
            if gone(i, j):
                continue
            ctr = np.mean(q, 0)
            out = ctr - arr((ctr[0], 0.0, zc))
            s = float(np.clip(scorch(i, j), 0, 1))
            if stripe is not None and stripe(i, j):
                c = mix(vary(rng, SURVEY, .08), SCORCH, s)
                slot = RED
            else:
                c = mix(vary(rng, HULL_PALE if (i + j) % 5 == 0 else HULL, .07), SCORCH, s)
                slot = STONE
            panel(p, q, out, c, slot, thick, .955, vary(rng, CHAR_PALE, .2), ROCK)
    if ribs:
        for i in range(len(xs)):
            if i in skip_ribs:
                continue
            pts = np.concatenate([R[i] * np.array([1, .985, 1]) + np.array([0, 0, zc * .015]), R[i][:1] * np.array([1, .985, 1]) + np.array([0, 0, zc * .015])])
            tube(p, pts, rib_r, vary(rng, STEEL_DARK, .2), ALLOY, 4, False, False)
    for j in stringers:
        tube(p, R[:, j % n] * np.array([1, .975, 1]) + np.array([0, 0, zc * .025]), rib_r * .7, STEEL_DARK, ALLOY, 4, False, False)
    return R


def dish(p, c, r, axis, colour=HULL_PALE, boom=1.2, slot=STONE):
    """A paraboloid dish r in radius looking along axis from c, its feed on three thin legs, on a short pedestal."""
    s = len(p.v)
    prof = [(r * t, r * .38 * t * t) for t in np.linspace(0.02, 1.0, 7)]
    lathe(p, prof, colour, slot, 20)
    lathe(p, [(a, b - .02) for a, b in prof][::-1], tone(colour, .6), slot, 20)
    for k in range(3):
        a = TAU * k / 3
        strut(p, (math.cos(a) * r * .9, math.sin(a) * r * .9, r * .32), (0, 0, r * .8), .02, STEEL, ALLOY, 3)
    blob(p, (0, 0, r * .8), r * .07, STEEL_DARK, ALLOY, 1, .0, 3)
    strut(p, (0, 0, 0), (0, 0, -boom), r * .08, STEEL, ALLOY, 6)
    ax = unit(axis)
    A, B = frame(ax)
    v = np.asarray(p.v[s:], np.float64)
    p.v[s:] = (arr(c) + v[:, :1] * A + v[:, 1:2] * B + v[:, 2:] * ax).tolist()


def module(p, rng, a, b, r, colour=HULL, hatch=True):
    """A lab module: a cylinder from a to b with end cones, hoop bands, portholes and a hatch ring."""
    a, b = arr(a), arr(b)
    d = unit(b - a)
    L = float(np.linalg.norm(b - a))
    pts = [a - d * r * .35, a, a + d * L * .5, b, b + d * r * .35]
    tube(p, pts, [r * .55, r, r, r, r * .55], vary(rng, colour, .06), STONE, 16, True, False)
    for t in (.08, .5, .92):
        c = a + d * L * t
        A, B = frame(d)
        ring = [c + (A * math.cos(q) + B * math.sin(q)) * r * 1.02 for q in np.linspace(0, TAU, 17)]
        tube(p, ring, r * .035, STEEL, ALLOY, 4, False, False)
    A, B = frame(d)
    for t in (.25, .4, .6, .75):
        for q in (.9, 2.2):
            c = a + d * L * t + (A * math.cos(q) + B * math.sin(q)) * r * 1.0
            gem(p, c, r * .12, r * .03, TILE, ICE_NIGHT, A * math.cos(q) + B * math.sin(q), 8)
    if hatch:
        s = len(p.v)
        torus(p, (0, 0, 0), r * .42, r * .05, STEEL_DARK, ALLOY, 16, 4)
        v = np.asarray(p.v[s:], np.float64)
        p.v[s:] = (b + d * r * .36 + v[:, :1] * A + v[:, 1:2] * B + v[:, 2:] * d).tolist()


def radiator(p, rng, root, out, along, length, width, n=5, torn=.3):
    """A radiator wing: a spar from root along `out`, panels hung from it running `along`; some torn away."""
    root, out, along = arr(root), unit(out), unit(along)
    strut(p, root, root + out * length, .05, STEEL, ALLOY, 5)
    nrm = np.cross(out, along)
    for k in range(n):
        if rng.uniform() < torn:
            continue
        o0, o1 = length * (k + .08) / n, length * (k + .92) / n
        w = width * rng.uniform(.5, 1.0)
        q = arr([root + out * o0, root + out * o1, root + out * o1 + along * w, root + out * o0 + along * w])
        c = vary(rng, HULL_DARK, .2)
        p.add(q, [[0, 1, 2, 3], [3, 2, 1, 0]], c, ROCK, False)
        p.add(q + nrm * .015, [[0, 1, 2, 3]], vary(rng, STEEL_PALE, .1), ALLOY, False)


def rock_body(p, rng, seed, radius, zs, sides=28, rough=.35, slot=ROCK, c0=DARKROCK, c1=CHAR_PALE, exact=(), caps=''):
    """A column or lump: rings at heights zs with radius(z), each vertex pushed in or out by noise (faceted). Rings whose
    index is in `exact` stay true circles. Returns the rings."""
    ang = np.linspace(0, TAU, sides, endpoint=False)
    rings, cols = [], []
    for i, z in enumerate(zs):
        r = radius(z)
        if i in exact:
            rr = np.full(sides, r)
        else:
            n = noise2(np.cos(ang) * 2.2 + z * .21 + seed, np.sin(ang) * 2.2 - z * .17, seed + 1) + .5 * noise2(np.cos(ang) * 5.0 + z * .6, np.sin(ang) * 5.0 + z * .5, seed + 2)
            rr = r * (1 + rough * .5 * n) + rough * .25 * n
        rings.append(np.stack([np.cos(ang) * rr, np.sin(ang) * rr, np.full(sides, z)], 1))
        cols.append(np.asarray(mix(c0, c1, rng.uniform(.1, .9)), np.float64))
    start = len(p.v)
    loft(p, np.array(rings), slot, np.array(cols), caps)
    c = np.asarray(p.c[start:], np.float64)
    c[:, :3] = np.minimum(c[:, :3] * (.72 + .56 * rng.uniform(0, 1, len(c)))[:, None], .9)
    p.c[start:] = c.tolist()
    return rings


def plates_disc(p, rng, r, z, rings=4, slot=ALLOY, hole=0.0, light=STEEL_PALE, dark=STEEL, size=1.5):
    """A plated disc at height z (faces up): rings of plates, each its own tone, out to radius r exactly."""
    edges = np.linspace(hole, r, rings + 1)
    for i in range(rings):
        r0, r1 = edges[i], edges[i + 1]
        n = max(6, int(round(TAU * (r0 + r1) / 2 / size)))
        off = rng.uniform(0, TAU)
        for k in range(n):
            a0, a1 = off + TAU * k / n, off + TAU * (k + 1) / n
            steps = 3
            aa = np.linspace(a0, a1, steps + 1)
            inner = [(math.cos(a) * r0, math.sin(a) * r0, z) for a in aa]
            outer = [(math.cos(a) * r1, math.sin(a) * r1, z) for a in aa]
            col_ = vary(rng, light if (k + i) % 3 else dark, .07)
            if r0 < 1e-6:
                p.add(arr([(0, 0, z)] + outer), [[0, j + 1, j + 2] for j in range(steps)], col_, slot, False)
            else:
                p.add(arr(inner + outer), [[j, steps + 1 + j, steps + 2 + j, j + 1] for j in range(steps)], col_, slot, False)


def turned(p, start, R=None, t=(0, 0, 0)):
    place(p, start, R, t)


# ---------------------------------------------------------------- the gantry

def gantry():
    """SM_XN_Gantry: the humans' footbridge: 16 m along x, 2.4 m wide, a flat deck of steel plank (its top the plane z 0)
    on two girders and a Warren truss, handrails 1.0 m with a mid rail and toe boards, survey-orange end frames. Pivot:
    the deck's top centre."""
    rng = _rng(15001)
    p = Part('SM_XN_Gantry', (ALLOY, ROCK, RED))
    for k in range(32):                       # the deck: thirty-two planks, each its own tone, dark gaps between
        x0, x1 = -8.0 + k * .5, -7.5 + k * .5
        gbox(p, (x0 + .008, -1.2, -.07), (x1 - .008, 1.2, 0.0), ALLOY, vary(rng, STEEL_PALE if k % 3 else STEEL, .07), 1.2, .008)
    gbox(p, (-8.0, -1.16, -.1), (8.0, 1.16, -.07), ROCK, CHAR, (2.0, 1.2, 1.0), .0)
    for side in (-1, 1):
        y = side * 1.05
        bar(p, (-8.0, y, -.25), (8.0, y, -.25), .16, .34, ALLOY, STEEL)                       # the girder
        bar(p, (-8.0, y, -.09), (8.0, y, -.09), .26, .03, ALLOY, STEEL_DARK)                 # its flanges
        bar(p, (-8.0, y, -.42), (8.0, y, -.42), .26, .03, ALLOY, STEEL_DARK)
        strut(p, (-8.0, y, -1.35), (8.0, y, -1.35), .06, STEEL, ALLOY, 6)                     # the bottom chord
        for k in range(8):                    # the Warren web
            x0, x1 = -8.0 + 2.0 * k, -6.0 + 2.0 * k
            strut(p, (x0, y, -.42), (x0 + 1.0, y, -1.35), .04, STEEL_DARK, ALLOY, 4)
            strut(p, (x0 + 1.0, y, -1.35), (x1, y, -.42), .04, STEEL_DARK, ALLOY, 4)
        yr = side * 1.15
        for k in range(9):                    # the rail: posts, top rail, mid rail, toe board
            x = -7.9 + k * 1.975
            gbox(p, (x - .035, yr - .035, 0.0), (x + .035, yr + .035, 1.0), ALLOY, vary(rng, STEEL, .06), 1.0, .008)
        strut(p, (-8.0, yr, .98), (8.0, yr, .98), .032, STEEL_PALE, ALLOY, 6)
        strut(p, (-8.0, yr, .52), (8.0, yr, .52), .022, STEEL, ALLOY, 5)
        gbox(p, (-8.0, yr - .012, 0.0), (8.0, yr + .012, .12), ALLOY, STEEL_DARK, (2.0, 1.0, 1.0), .0)
        for x in (-7.95, 7.95):               # survey-orange end posts
            gbox(p, (x - .05, yr - .05, 0.0), (x + .05, yr + .05, 1.0), RED, SURVEY, 1.0, .01)
    for k in range(9):                        # cross frames under the deck
        x = -8.0 + 2.0 * k
        strut(p, (x, -1.05, -1.35), (x, 1.05, -1.35), .035, STEEL_DARK, ALLOY, 4)
        strut(p, (x, -1.05, -1.35), (x, 1.05, -.42), .025, STEEL_DARK, ALLOY, 3)
    grime(p, 0, .14, 1.4, 15001)
    return p


# ---------------------------------------------------------------- the wrecks

def _wreck(name, seed, L, W, Hh, roll, pitch):
    """One hull section of a research ship, L long (x), W and Hh its half width and half height: plates on frames, the
    stern end torn off, a wound amidships, decks open to the sky, a lab module and a dish and booms still on it. It lies
    rolled and a little nose-down; its lowest point 2 m under the pivot."""
    rng = _rng(seed)
    p = Part(name, (STONE, ROCK, ALLOY, RED, TILE))
    nseg = int(round(L / 2.5))
    n = 28 if W > 6 else 22
    xs = np.linspace(-L / 2, L / 2, nseg + 1)
    wf = lambda x: W * (1 - .42 * np.clip((x + L * .05) / (L * .55), 0, 1) ** 2.2)            # noqa: E731  (the bow narrows)
    hf = lambda x: Hh * (1 - .38 * np.clip((x + L * .05) / (L * .55), 0, 1) ** 2.0)           # noqa: E731
    wi, wj, wr = nseg * rng.uniform(.38, .55), n * rng.uniform(.1, .32), (nseg * .13, n * .2)
    holes = [(rng.uniform(4, nseg - 3), rng.uniform(0, n), rng.uniform(1.0, 2.2)) for _ in range(int(3 + L / 14))]
    ragged = rng.uniform(1.5, 5.5, n)                                                          # how far the torn stern reaches, per strake
    top = set(range(int(n * .14), int(n * .36)))                                              # strakes open to the sky over the decks

    def wound(i, j):
        dj = min(abs(j + .5 - wj), n - abs(j + .5 - wj))
        return math.hypot((i + .5 - wi) / wr[0], dj / wr[1])

    def gone(i, j):
        if i < ragged[j]:
            return True
        if wound(i, j) < 1.0:
            return True
        if j in top and nseg * .2 < i < nseg * .62 and rng.uniform() < .82:
            return True
        for hi, hj, hr in holes:
            if math.hypot(i + .5 - hi, min(abs(j + .5 - hj), n - abs(j + .5 - hj))) < hr:
                return True
        return rng.uniform() < .035

    def scorch(i, j):
        s = max(0.0, 1.6 - wound(i, j)) * .8 + max(0.0, 1 - (i - ragged[j]) / 4.0) * .8
        for hi, hj, hr in holes:
            s = max(s, 1.3 - math.hypot(i + .5 - hi, min(abs(j + .5 - hj), n - abs(j + .5 - hj))) / (hr + 1.5))
        return s * rng.uniform(.75, 1.0) + rng.uniform(0, .08)

    band = (int(n * .02), int(n * .5) - 1)
    stripe = lambda i, j: j in band and nseg * .66 < i < nseg * .8                              # noqa: E731
    hull_shell(p, rng, xs, wf, hf, 0.0, n, gone, scorch, stripe, stringers=(0, n // 4, n // 2, 3 * n // 4, n // 8, 3 * n // 8))
    # decks: two, in lengths, some gone; bulkheads with a doorway
    for zd in (-.28 * Hh, .22 * Hh):
        for k in range(nseg // 2):
            x0, x1 = xs[2 * k], xs[2 * k + 2]
            if rng.uniform() < .22 or x0 < -L / 2 + 3.0:
                continue
            xm = (x0 + x1) / 2
            half = float(wf(xm)) * (1 - (abs(zd) / float(hf(xm))) ** 2.6) ** (1 / 2.6) - .25
            if half < 1.0:
                continue
            cut = rng.uniform(.55, 1.0) if rng.uniform() < .3 else 1.0
            gbox(p, (x0 + .03, -half, zd - .14), (x1 - .03, half * (2 * cut - 1), zd), STONE, vary(rng, HULL_DARK, .12), (2.5, 2.2, 1.0), .015)
    for i in range(3, nseg - 2, max(3, nseg // 6)):
        x = xs[i]
        ring = section(x, float(wf(x)) * .97, float(hf(x)) * .97, 0.0, n)
        keep = [j for j in range(n) if rng.uniform() > .18]
        c = vary(rng, HULL_DARK, .15)
        for j in keep:
            k = (j + 1) % n
            tri = arr([(x, 0, 0), ring[j], ring[k]])
            door = abs(ring[j][1]) < 1.0 and -.3 * Hh < ring[j][2] < .1 * Hh
            if not door:
                p.add(tri, [[0, 1, 2], [2, 1, 0]], c, STONE, False)
    # what a research ship carries: a lab module along its back, a dish, instrument booms, a radiator wing
    xb = L * rng.uniform(.12, .26)
    zt = float(hf(xb))
    module(p, rng, (xb - L * .1, W * .1, zt + Hh * .16), (xb + L * .08, W * .1, zt * .96 + Hh * .16), Hh * .22)
    for dx in (-L * .06, L * .05):
        strut(p, (xb + dx, W * .1, zt * .8), (xb + dx, W * .1, zt + Hh * .1), .09, STEEL, ALLOY, 5)
    dish(p, (-L * .12, -W * .35, float(hf(-L * .12)) * .9 + Hh * .5), Hh * .42, unit((.3, -.5, .8)), boom=Hh * .5)
    truss(p, (L * .3, float(wf(L * .3)) * .9, 0.0), (L * .34, float(wf(L * .3)) + W * 1.3, Hh * .5), .5, STEEL)
    truss(p, (L * .02, -float(wf(L * .02)) * .95, Hh * .1), (L * .08, -float(wf(L * .02)) - W * .9, -Hh * .25), .45, STEEL_DARK)
    blob(p, (L * .34, float(wf(L * .3)) + W * 1.3, Hh * .5), (.35, .35, .5), HULL_PALE, STONE, 1, .05, seed)
    radiator(p, rng, (-L * .2, float(wf(-L * .2)) * .98, Hh * .15), (.1, 1.0, .25), (1.0, 0, 0), W * 1.5, L * .12, 6, .4)
    for k in range(3):                         # antenna whips
        x = L * (.36 + .04 * k)
        z0 = float(hf(x))
        strut(p, (x, 0, z0 * .95), (x + rng.uniform(-.4, .4), rng.uniform(-.5, .5), z0 + Hh * rng.uniform(.4, .8)), .025, STEEL_PALE, ALLOY, 3)
    # the bow: a sensor ring
    xn = L / 2
    s = len(p.v)
    torus(p, (0, 0, 0), float(wf(xn)) * .7, .12, STEEL, ALLOY, 20, 5, 'x')
    place(p, s, None, (xn + .2, 0, 0))
    gem(p, (xn + .1, 0, 0), float(hf(xn)) * .5, .5, TILE, ICE_NIGHT, X, 10)
    grime(p, 0, .16, 2.4, seed)
    place(p, 0, rot('x', roll) @ rot('y', pitch))
    frost_top(p, 0, .42)
    v = np.asarray(p.v, np.float64)
    lo, hi = v.min(0), v.max(0)
    p.v = (v - np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2] + 2.0])).tolist()
    ao(p, 0, 2.0, .7)
    return p


def wreck(k):
    """SM_XN_Wreck0..2: hull sections of the research ships, 30, 55 and 90 m long: broken ribs, scorched plating, decks
    open to the sky; unarmed (dishes, booms, lab modules). Half sunk: the lowest point 2 m below the pivot."""
    L, W, Hh, roll, pitch = ((30.0, 4.5, 4.0, 14.0, 3.0), (55.0, 7.0, 6.2, -11.0, 2.5), (90.0, 10.0, 8.6, 9.0, 2.0))[k]
    return _wreck('SM_XN_Wreck%d' % k, 15010 + k, L, W, Hh, roll, pitch)


def petrel_deck():
    """SM_XN_PetrelDeck: the Petrel's surviving hull as a deck: 16 m (x) by 40 m (y), its top the plane z 0, flat from end
    to end (plates in a grid, a low kerb down each long side); the hull under it 9 m deep, its sides too steep to climb,
    scorched along the waterline; beyond y +15.5 the stumps of the superstructure and its back wall, a bent mast. Pivot:
    the deck's top centre."""
    rng = _rng(15020)
    p = Part('SM_XN_PetrelDeck', (STONE, ROCK, ALLOY, RED, TILE))
    for i in range(8):                         # the deck plates: 2 m by 2.5 m, tight, each its own tone
        for j in range(16):
            x0, y0 = -8.0 + 2.0 * i, -20.0 + 2.5 * j
            c = vary(rng, HULL_DARK if (i + j) % 4 == 0 else tone(HULL, .8), .07)
            if rng.uniform() < .08:
                c = mix(c, SCORCH, .7)
            gbox(p, (x0 + .006, y0 + .006, -.2), (x0 + 1.994, y0 + 2.494, 0.0), STONE, c, 2.5, .006, skip='z')
    for j in (4, 12):                          # two survey-orange lines across the deck (paint, flush)
        y0 = -20.0 + 2.5 * j
        gbox(p, (-7.9, y0 - .08, -.01), (7.9, y0 + .08, .003), RED, SURVEY_DARK, (2.0, 1.0, 1.0), .0, skip='z')
    for side in (-1, 1):
        gbox(p, (side * 8.0 - .12 if side > 0 else -8.0, -20.0, 0.0), (8.0 if side > 0 else -7.88, 15.5, .12), ALLOY, STEEL_DARK, (1.0, 2.5, 1.0), .02)
    # the hull under the deck: strakes of plate on frames, y along it
    prof = [(8.0, -.2), (7.75, -3.2), (6.9, -5.8), (4.6, -8.0), (1.4, -9.0)]
    ys = np.linspace(-20.0, 20.0, 17)
    for side in (-1, 1):
        for a, b in zip(prof, prof[1:]):
            for y0, y1 in zip(ys, ys[1:]):
                q = [(side * a[0], y0, a[1]), (side * a[0], y1, a[1]), (side * b[0], y1, b[1]), (side * b[0], y0, b[1])]
                s = np.clip(rng.uniform(-.3, .5) + (.5 if a[1] < -5 else 0) + (.6 if abs(y0 - 6) < 6 and side > 0 else 0), 0, 1)
                panel(p, q, arr((side, 0, -.25)), mix(vary(rng, HULL, .07), SCORCH, s), STONE, .07, .96, CHAR_PALE, ROCK)
    p.add(arr([(-1.4, -20, -9), (1.4, -20, -9), (1.4, 20, -9), (-1.4, 20, -9)]), [[3, 2, 1, 0]], CHAR_PALE, ROCK, False)
    for y in ys:                               # frames
        pts = [(-8.0, y, -.2)] + [(-a, y, b) for a, b in prof[1:]] + [(a, y, b) for a, b in prof[::-1]]
        tube(p, arr(pts) * np.array([.99, 1, 1]), .1, STEEL_DARK, ALLOY, 4, False, False)
    for y in (-20.0, 20.0):                    # the ends: bulkheads
        pts = arr([(-a, y, b) for a, b in prof] + [(a, y, b) for a, b in prof[::-1]])
        order = list(range(len(pts)))
        p.add(pts, [order if y < 0 else order[::-1]], vary(rng, HULL_DARK, .1), STONE, False)
    gbox(p, (-8.0, -20.06, -.5), (8.0, -20.0, 0.0), RED, SURVEY_DARK, (2.0, 1.0, 1.0), .0)        # the deck's edge where the gangway lands
    # the superstructure's stumps and back wall
    for side in (-1, 1):
        x0, x1 = (4.6, 8.0) if side > 0 else (-8.0, -4.6)
        for k in range(3):
            y0 = 15.5 + 1.0 * k
            top = rng.uniform(2.5, 6.5) + k * 1.2
            gbox(p, (x0, y0, 0.0), (x1, y0 + 1.0, top), STONE, mix(vary(rng, HULL, .08), SCORCH, rng.uniform(0, .6)), 1.7, .03)
            gem(p, ((x0 + x1) / 2 - side * 1.72, y0 + .5, min(top - .8, 2.0)), .28, .03, TILE, ICE_NIGHT, X * -side, 8)
    for k in range(8):
        x0 = -8.0 + 2.0 * k
        top = 4.0 + 5.5 * math.exp(-((k - 2.6) / 2.2) ** 2) + rng.uniform(-.8, .8)
        gbox(p, (x0, 18.6, 0.0), (x0 + 2.0, 20.0, top), STONE, mix(vary(rng, HULL, .08), SCORCH, rng.uniform(0, .7)), 1.9, .03)
        if top > 5.0:
            for z in (2.2, 4.6):
                gem(p, (x0 + 1.0, 18.58, z), .3, .03, TILE, ICE_NIGHT, -Y, 8)
    tube(p, [(-2.8, 19.3, 9.2), (-2.6, 19.2, 13.0), (-1.2, 18.4, 15.6), (1.5, 17.0, 16.4)], [.16, .13, .1, .07], STEEL, ALLOY, 6, True, False)
    dish(p, (-2.6, 19.2, 12.6), 1.3, unit((-.6, -.3, .7)), boom=.6)
    truss(p, (6.5, 19.3, 4.0), (9.5, 21.5, 10.5), .5, STEEL_DARK)
    grime(p, 0, .15, 2.4, 15020)
    v = np.asarray(p.v, np.float64)
    c = np.asarray(p.c, np.float64)
    low = np.clip((-v[:, 2] - 6.0) / 3.0, 0, 1) * .6                                              # rime at the hull's foot
    c[:, :3] = c[:, :3] * (1 - low[:, None]) + np.asarray(FROST_GREY)[:3] * low[:, None]
    p.c = c.tolist()
    return p


def tern_hull():
    """SM_XN_TernHull: the Tern's stern at the Breach: a hull 70 m across (y) and 26 m tall standing across the Keel's
    foot, its engine bells at the +y end, the -y end torn open; through it along x an opening 10 m wide and 9 m tall: a
    plated floor (the plane z 0), bulkhead walls, a ceiling, and a framed portal standing out of each side. Pivot: the
    opening's floor centre."""
    rng = _rng(15021)
    p = Part('SM_XN_TernHull', (STONE, ROCK, ALLOY, RED, TILE, GLOW))
    L, W, Hh, zc = 70.0, 13.0, 13.0, 11.0
    nseg, n = 28, 32
    xs = np.linspace(-L / 2, L / 2, nseg + 1)
    wf = lambda x: W * (1 - .16 * np.clip(x / (L / 2), 0, 1) ** 2)       # noqa: E731
    hf = lambda x: Hh * (1 - .16 * np.clip(x / (L / 2), 0, 1) ** 2)      # noqa: E731
    ragged = rng.uniform(1.5, 6.5, n)
    holes = [(rng.uniform(6, nseg - 3), rng.uniform(2, n * .5), rng.uniform(1.0, 2.4)) for _ in range(6)]

    def in_opening(i, j):
        xm = (xs[i] + xs[i + 1]) / 2
        a = TAU * (j + .5) / n
        z = zc + float(hf(xm)) * math.copysign(abs(math.sin(a)) ** (2 / 2.6), math.sin(a))
        return abs(xm) < 5.6 and -.4 < z < 9.6

    def hole_d(i, j):
        return min((math.hypot(i + .5 - hi, min(abs(j + .5 - hj), n - abs(j + .5 - hj))) / hr for hi, hj, hr in holes), default=9.0)

    def gone(i, j):
        return i < ragged[j] or in_opening(i, j) or hole_d(i, j) < 1.0 or rng.uniform() < .02

    def scorch(i, j):
        s = max(0.0, 1 - (i - ragged[j]) / 5.0) * .85
        s = max(s, 1.5 - hole_d(i, j) * .8)
        if abs((xs[i] + xs[i + 1]) / 2) < 9.0:
            s = max(s, .35)
        return s * rng.uniform(.75, 1.0) + rng.uniform(0, .1)
    band = (0, n // 2 - 1, n // 2, n - 1)
    stripe = lambda i, j: j in band and 17 <= i <= 22      # noqa: E731
    hull_shell(p, rng, xs, wf, hf, zc, n, gone, scorch, stripe, stringers=(0, 4, 8, 12, 16, 24), rib_r=.16,
               skip_ribs=tuple(i for i in range(len(xs)) if abs(xs[i]) < 6.5))      # no frame or stringer crosses the opening
    # decks inside (seen through the torn end and the holes)
    for zd in (4.0, 9.3, 14.5, 19.0):
        for k in range(nseg // 2):
            x0, x1 = xs[2 * k], xs[2 * k + 2]
            if rng.uniform() < .2 or x0 < -L / 2 + 5.0 or (abs((x0 + x1) / 2) < 7.5 and zd < 9.0):
                continue
            half = float(wf((x0 + x1) / 2)) * (1 - (abs(zd - zc) / Hh) ** 2.6) ** (1 / 2.6) - .3
            gbox(p, (x0 + .03, -half, zd - .18), (x1 - .03, half, zd), STONE, vary(rng, HULL_DARK, .12), (2.5, 3.0, 1.0), .02)
    # the engine bells at the far end
    for (yy, zz, r) in ((0.0, zc, 4.2), (-6.4, zc - 4.6, 2.6), (6.4, zc - 4.6, 2.6), (-6.4, zc + 4.6, 2.6), (6.4, zc + 4.6, 2.6)):
        s = len(p.v)
        lathe(p, [(r * .45, 0.0), (r * .6, r * .5), (r * .85, r * 1.1), (r, r * 1.6)], vary(rng, STEEL_DARK, .15), ALLOY, 20)
        lathe(p, [(r * .97, r * 1.6), (r * .82, r * 1.1), (r * .57, r * .5), (r * .1, r * .05)], CHAR, ROCK, 20)
        place(p, s, rot('y', 90), (L / 2 - r * .5, yy, zz))
    s = len(p.v)
    cylinder(p, (0, 0, 0), W * .8, .4, vary(rng, HULL_DARK, .1), STONE, 32)
    place(p, s, rot('y', 90), (L / 2 - .5, 0, zc))
    # what it carried on its back: two lab modules, a great dish, booms
    module(p, rng, (-14.0, 2.5, zc + Hh + 1.6), (2.0, 2.5, zc + Hh + 1.6), 2.4)
    module(p, rng, (6.0, -3.0, zc + Hh * .97 + 1.3), (18.0, -3.0, zc + Hh * .93 + 1.3), 2.0)
    for x in (-10.0, -2.0, 9.0, 15.0):
        strut(p, (x, 2.5 if x < 4 else -3.0, zc + Hh * .9), (x, 2.5 if x < 4 else -3.0, zc + Hh + .6), .25, STEEL, ALLOY, 6)
    dish(p, (-22.0, -4.0, zc + Hh * .85 + 4.0), 5.0, unit((-.5, -.4, .75)), boom=4.5)
    truss(p, (10.0, 12.6, zc + 3.0), (14.0, 26.0, zc + 9.0), 1.0, STEEL, r=.05)
    truss(p, (-8.0, -12.8, zc + 2.0), (-12.0, -24.0, zc - 3.0), .9, STEEL_DARK, r=.05)
    radiator(p, rng, (22.0, 11.0, zc + 6.0), (0, 1.0, .3), (1.0, 0, 0), 14.0, 8.0, 7, .35)
    place(p, 0, rot('z', 90))                 # the ship lies along y
    # ---- the opening along x, in the mesh's own frame
    reach = 13.3
    for k in range(13):                       # the floor: plates, top exactly z 0
        x0 = -reach + k * (2 * reach / 13)
        for j in range(4):
            y0 = -5.0 + 2.5 * j
            gbox(p, (x0 + .008, y0 + .008, -.3), (x0 + 2 * reach / 13 - .008, y0 + 2.492, 0.0), ALLOY, vary(rng, STEEL if (k + j) % 3 else STEEL_PALE, .08), 2.5, .008,
                 skip='z')
    gbox(p, (-reach, -5.0, -2.0), (reach, 5.0, -.3), ROCK, CHAR_PALE, 4.0, .0, skip='Z')
    for side in (-1, 1):                      # the walls: bulkheads with frames and cable trays, two faces
        y0, y1 = (5.0, 5.3) if side > 0 else (-5.3, -5.0)
        gbox(p, (-reach + .4, y0, 0.0), (reach - .4, y1, 9.0), STONE, mix(HULL, SCORCH, .35), (2.0, 1.0, 2.25), .02)
        for x in np.arange(-reach + 1.4, reach - 1.0, 2.0):
            gbox(p, (x - .09, side * 4.86 - .14, 0.0), (x + .09, side * 4.86 + .14, 9.0), ALLOY, vary(rng, STEEL_DARK, .2), (1.0, 1.0, 3.0), .02)
        strut(p, (-reach + .4, side * 4.8, 7.4), (reach - .4, side * 4.8, 7.4), .09, STEEL_DARK, ALLOY, 5)
        strut(p, (-reach + .4, side * 4.82, 7.0), (reach - .4, side * 4.82, 7.0), .05, CHAR, ROCK, 4)
        for x in np.arange(-reach + 2.4, reach - 2.0, 4.0):      # work lamps the Compact hung: the Stay's rose
            blob(p, (x, side * 4.74, 6.2), (.12, .06, .12), GLOW_STAY, GLOW, 1, .0, 5)
    gbox(p, (-reach + .4, -5.3, 9.0), (reach - .4, 5.3, 9.35), STONE, mix(HULL_DARK, SCORCH, .3), (2.0, 2.65, 1.0), .02)
    for sx in (-1, 1):                        # the portals: frames standing out of the hull's sides
        xo = sx * reach
        for side in (-1, 1):
            gbox(p, (min(xo, xo - sx * .8), side * 5.0 if side > 0 else -5.7, 0.0), (max(xo, xo - sx * .8), 5.7 if side > 0 else -5.0, 9.7), ALLOY, STEEL, (1.0, 1.0, 2.4), .04)
            gbox(p, (min(xo + sx * .02, xo - sx * .82), side * 5.1 if side > 0 else -5.6, 0.0), (max(xo + sx * .02, xo - sx * .82), 5.6 if side > 0 else -5.1, 1.2), RED, SURVEY, 1.0, .0)
        gbox(p, (min(xo, xo - sx * .8), -5.7, 9.0), (max(xo, xo - sx * .8), 5.7, 9.9), ALLOY, STEEL_DARK, (1.0, 2.85, 1.0), .04)
        for z in np.arange(1.0, 9.0, 1.0):    # plating closing the gap between the portal and the hull's curve, above and beside
            pass
    grime(p, 0, .15, 3.0, 15021)
    frost_top(p, 0, .4)
    ao(p, 0, 2.5, .72)
    return p


def rib():
    """SM_XN_Rib: a pair of the Tern's ribs arching over the Keel: clear width 12 m, crown 14 m over the pivot, legs
    reaching 22 m below it; the two frames 2.4 m apart, tied with struts, a few plates still on them. Pivot: the Keel's
    top centre."""
    rng = _rng(15022)
    p = Part('SM_XN_Rib', (ALLOY, STONE, ROCK))
    inner, crown, depth = 6.0, 14.0, .75
    ts = np.linspace(0, math.pi, 25)
    mid = [(np.sign(math.cos(t)) * (inner + depth / 2) * abs(math.cos(t)) ** .55, (crown + depth / 2) * math.sin(t) ** .8) for t in ts]
    line = [(inner + depth / 2 + .9, -22.0), (inner + depth / 2 + .5, -11.0)] + mid + [(-(inner + depth / 2 + .5), -11.0), (-(inner + depth / 2 + .9), -22.0)]
    for x in (-1.2, 1.2):
        for (a, b) in zip(line, line[1:]):
            d = unit(arr((0, b[0] - a[0], b[1] - a[1])))
            up = np.cross(X, d)
            c = vary(rng, STEEL_DARK, .2)
            bar(p, (x, a[0], a[1]), (x, b[0], b[1]), .14, depth, ALLOY, c, up=up)                 # the web
            for o in (-depth / 2, depth / 2):                                                    # the flanges
                bar(p, arr((x, a[0], a[1])) + up * o, arr((x, b[0], b[1])) + up * o, .46, .05, ALLOY, vary(rng, STEEL, .1), up=up)
    for k in range(2, len(line) - 2, 2):       # ties between the two frames, and diagonals
        a = line[k]
        strut(p, (-1.2, a[0], a[1]), (1.2, a[0], a[1]), .06, STEEL, ALLOY, 5)
        if k + 2 < len(line):
            b = line[k + 2]
            strut(p, (-1.2, a[0], a[1]), (1.2, b[0], b[1]), .035, STEEL_DARK, ALLOY, 4)
    for k in range(3, len(line) - 4):          # plates still hanging on the outside
        if rng.uniform() < .62:
            continue
        a, b = line[k], line[k + 1]
        d = unit(arr((0, b[0] - a[0], b[1] - a[1])))
        out = -np.cross(X, d)
        o = out * (depth / 2 + .06)
        w0, w1 = rng.uniform(-1.6, -1.0), rng.uniform(1.0, 1.6)
        q = [arr((w0, a[0], a[1])) + o, arr((w1, a[0], a[1])) + o, arr((w1, b[0], b[1])) + o, arr((w0, b[0], b[1])) + o]
        panel(p, q, out, mix(vary(rng, HULL, .08), SCORCH, rng.uniform(.1, .9)), STONE, .07, .97, CHAR_PALE, ROCK)
    for side in (-1, 1):                       # footings, in the ice
        gbox(p, (-1.8, side * 7.4 - 1.0, -22.0), (1.8, side * 7.4 + 1.0, -20.6), ALLOY, STEEL_DARK, 1.2, .05)
    grime(p, 0, .16, 2.0, 15022)
    frost_top(p, 0, .3)
    return p


def hull_wall():
    """SM_XN_HullWall: a length of the Tern's side: 1.6 m deep (x), 12 m long (y), 9 m tall: frames and stringers with
    scorched plate on both faces over a dark backing, a few plates gone. The interface of SM_AN_Wall. Base pivot."""
    rng = _rng(15023)
    p = Part('SM_XN_HullWall', (STONE, ROCK, ALLOY, RED))
    gbox(p, (-.12, -6.0, 0.0), (.12, 6.0, 9.0), ROCK, CHAR_PALE, (1.0, 3.0, 3.0), .0)
    for y in np.linspace(-6.0, 6.0, 7):
        gbox(p, (-.66, max(y - .11, -6.0), 0.0), (.66, min(y + .11, 6.0), 9.0), ALLOY, vary(rng, STEEL_DARK, .2), (1.0, 1.0, 3.0), .02)
    for z in (0.12, 2.25, 4.5, 6.75, 8.88):
        gbox(p, (-.6, -6.0, z - .1), (.6, 6.0, z + .1), ALLOY, vary(rng, STEEL_DARK, .2), (1.0, 3.0, 1.0), .02)
    for face in (-1, 1):
        for i in range(6):
            for k in range(4):
                if rng.uniform() < .09:
                    continue
                y0, z0 = -6.0 + 2.0 * i, 2.25 * k
                x = face * .72
                q = [(x, y0, z0), (x, y0 + 2.0, z0), (x, y0 + 2.0, z0 + 2.25), (x, y0, z0 + 2.25)]
                orange = k == 1 and face > 0 and i in (1, 2, 3)
                c = mix(vary(rng, SURVEY if orange else (HULL_PALE if (i + k) % 4 == 0 else HULL), .07), SCORCH, np.clip(rng.uniform(-.2, .8), 0, 1))
                panel(p, q, arr((face, 0, 0)), c, RED if orange else STONE, .08, .97)
    return sdone(p, 15023, dust=2.0, amount=.16)


# ---------------------------------------------------------------- the Stay

def _drum(p, rng, c, r, half, axis=X, lamp=True):
    """The Cipher's drum: a grey-green steel drum on its side, banded, a ring of rose lamps round each end, a slot of
    light along it."""
    s = len(p.v)
    prof = [(r * .86, -half), (r, -half * .92), (r, half * .92), (r * .86, half)]
    lathe(p, prof, HOME_GREEN, ENAMEL, 28)
    for z in (-half, half):
        lathe(p, [(r * .04, z), (r * .86, z)] if z > 0 else [(r * .86, z), (r * .04, z)], vary(rng, STEEL_DARK, .1), ALLOY, 28)
        torus(p, (0, 0, z * .96), r * 1.01, r * .04, STEEL, ALLOY, 28, 5)
        if lamp:
            for k in range(8):
                a = TAU * k / 8
                gem(p, (math.cos(a) * r * .62, math.sin(a) * r * .62, z * 1.01), r * .06, r * .05, GLOW, GLOW_STAY, Z if z > 0 else -Z, 6)
    for z in (-half * .45, 0.0, half * .45):
        torus(p, (0, 0, z), r * 1.015, r * .028, vary(rng, HOME_GREEN_PALE, .08), ENAMEL, 28, 4)
    for k in range(12):                        # the code's teeth: raised keys round the drum
        a = TAU * k / 12
        for z in np.linspace(-half * .8, half * .8, 7):
            if rng.uniform() < .5:
                bevel_box(p, (math.cos(a) * r * 1.02, math.sin(a) * r * 1.02, z), (r * .035, r * .05, half * .05), STEEL_PALE, ALLOY, .01, math.degrees(a))
    if lamp:
        for a in (0.0, math.pi):
            bevel_box(p, (math.cos(a) * r * 1.01, math.sin(a) * r * 1.01, 0), (r * .02, r * .03, half * .86), GLOW_STAY, GLOW, .0, math.degrees(a))
    ax = unit(axis)
    A, B = frame(ax)
    v = np.asarray(p.v[s:], np.float64)
    p.v[s:] = (arr(c) + v[:, :1] * A + v[:, 1:2] * B + v[:, 2:] * ax).tolist()


def stay():
    """SM_XN_Stay: the Stay, 16 m tall: on three round stone steps the Vigil's yoke (two stone horns, a crystal lens in an
    electrum ring) clasping the Just's drum (the Cipher's, grey-green steel, its lamps gone from red to rose); steel
    masts and two dishes above it, braced with struts bolted into the stone, cables down to junction boxes at its foot:
    plainly two peoples' work in one thing. Its face +x. Base pivot; glow slot."""
    rng = _rng(15030)
    p = Part('SM_XN_Stay', (STONE, CRYSTAL, GLOW, ELECTRUM, ALLOY, ENAMEL, ROCK))
    for k, r in enumerate((4.6, 3.9, 3.2)):
        cylinder(p, (0, 0, .35 * k), r, .35, vary(rng, DRESSED_DARK if k == 0 else DRESSED, .04), STONE, 48)
        plates_disc(p, rng, r, .35 * (k + 1) + .001, 2, STONE, r - .72, DRESSED_LIGHT, DRESSED)
    plates_disc(p, rng, 3.2 - .72, 1.051, 2, STONE, 0.0, DRESSED_LIGHT, DRESSED)
    z0, s = 1.05, 1.62
    cz = z0 + 3.9 * s
    for side in (-1, 1):                       # the horns
        path = [(0, side * 1.0 * s, z0), (0, side * 1.8 * s, z0 + 1.3 * s), (0, side * 2.25 * s, z0 + 2.9 * s), (0, side * 2.2 * s, z0 + 4.6 * s),
                (0, side * 1.7 * s, z0 + 5.9 * s), (0, side * 1.0 * s, z0 + 6.6 * s)]
        for k, (a, b) in enumerate(zip(path, path[1:])):
            w = (.74 - .08 * k) * s
            bar(p, a, b, w, w * .85, STONE, vary(rng, DRESSED if k % 2 else DRESSED_LIGHT, .05), up=X)
        for dz in (-.9, .9):                   # steel clamps bolted through the horn to hold the drum's cradle
            y = side * 2.2 * s
            gbox(p, (-.75, min(y - side * .75, y + side * .75), cz + dz * s - .16), (.75, max(y - side * .75, y + side * .75), cz + dz * s + .16), ALLOY, STEEL, 1.0, .03)
            strut(p, (0, y - side * .7, cz + dz * s), (0, side * 1.72, cz + dz * .45 * s), .09, STEEL_DARK, ALLOY, 6)
        crystal(p, (0, side * 2.3 * s, z0 + 4.7 * s), unit((0, side * .6, 1.0)), .16, 1.5, rng, tone(ICE, .7), CRYSTAL_PALE)
    # the lens: a crystal disc in front of and behind the drum, an electrum ring, the Stay's light between
    for sx in (-1, 1):
        gem(p, (sx * 1.9, 0, cz), 1.75, .32, CRYSTAL, tone(CRYSTAL_PALE, .9), X * sx, 20, low=.05)
        s0 = len(p.v)
        torus(p, (0, 0, 0), 1.82, .08, BRONZE_PALE, ELECTRUM, 40, 6, 'x')
        place(p, s0, None, (sx * 1.9, 0, cz))
        for a in np.linspace(0, TAU, 6, endpoint=False):
            strut(p, (sx * 1.9, math.sin(a) * 1.82, cz + math.cos(a) * 1.82), (sx * 1.25, math.sin(a) * 1.72, cz + math.cos(a) * 1.72), .05, STEEL, ALLOY, 5)
    _drum(p, rng, (0, 0, cz), 1.62, 1.22, X)
    gem(p, (0, 0, cz), .5, 1.95, GLOW, GLOW_STAY, X, 8)
    # the yoke's lintel, and on it the Just's mast work
    top = z0 + 6.6 * s
    gbox(p, (-.5, -1.9 * s, top - .1), (.5, 1.9 * s, top + .5), STONE, DRESSED_LIGHT, 1.1, .04)
    gbox(p, (-.9, -1.2, top + .5), (.9, 1.2, top + .68), ALLOY, STEEL, .9, .03)
    mast_top = 16.0
    tube(p, [(0, 0, top + .68), (0, 0, mast_top - 1.2), (0, 0, mast_top)], [.2, .1, .03], STEEL, ALLOY, 8, True, False)
    for (yy, zz, r, ax) in ((1.5, top + 1.9, .95, (.5, .6, .6)), (-1.4, top + 2.6, .7, (-.4, -.7, .55))):
        strut(p, (0, 0, zz - .2), (0, yy * .75, zz - .1), .06, STEEL, ALLOY, 5)
        dish(p, (0, yy, zz), r, unit(ax), HULL_PALE, boom=.4)
    for z in (top + 1.2, top + 2.4, top + 3.4):
        for a in (.6, 2.7, 4.6):
            strut(p, (0, 0, z), (math.cos(a) * .9, math.sin(a) * .9, z + .25), .02, STEEL_PALE, ALLOY, 3)
    blob(p, (0, 0, mast_top - .25), .16, GLOW_STAY, GLOW, 1, .0, 3)
    for side in (-1, 1):                       # guys from the mast to the horns' shoulders; a crystal finial each side
        strut(p, (0, 0, mast_top - 1.4), (0, side * 1.9 * s, top + .5), .018, STEEL_DARK, ALLOY, 3)
        crystal(p, (0, side * 1.5 * s, top + .45), unit((0, side * .25, 1.0)), .14, 1.3, rng, tone(CRYSTAL_ROSE, .7), CRYSTAL_PALE, core=GLOW_STAY)
    # cables from the drum down the steps to two junction boxes; a field telephone's worth of human mess at its foot
    for k, (a, d) in enumerate(((.5, 5.4), (-.6, 5.6), (2.5, 5.2), (3.6, 5.5))):
        e = arr((math.cos(a), math.sin(a), 0))
        pts = bezier(arr((0, 0, cz - 1.4)) + e * .8, arr((0, 0, 1.6)) + e * 2.6, arr((0, 0, 1.1)) + e * 3.6, arr((0, 0, .06)) + e * d, 12)
        tube(p, pts, .05, CHAR, ROCK, 5, True, True)
        bevel_box(p, (e[0] * d, e[1] * d, .35), (.4, .3, .35), vary(rng, HOME_GREEN, .08), ENAMEL, .03, math.degrees(a))
        blob(p, (e[0] * (d - .42), e[1] * (d - .42), .5), (.05, .05, .05), GLOW_STAY, GLOW, 1, .0, k)
    return sdone(p, 15030, dust=1.0, amount=.12)


def drum():
    """SM_XN_Drum: the Hold's root: the Cipher's drum's twin, 5 m tall with its mast, on a steel sled lashed to the deck:
    the drum on end in a cradle, a switch cabinet, a whip aerial, rose lamps. Base pivot; glow slot."""
    rng = _rng(15031)
    p = Part('SM_XN_Drum', (ALLOY, ENAMEL, GLOW, ROCK))
    for side in (-1, 1):                       # the sled's runners
        pts = [(-1.6, side * 1.0, .12), (1.3, side * 1.0, .12), (1.75, side * 1.0, .3), (1.95, side * 1.0, .62)]
        tube(p, pts, .1, STEEL, ALLOY, 6, True, False)
    for x in (-1.3, -.2, .9):
        gbox(p, (x - .08, -1.05, .2), (x + .08, 1.05, .34), ALLOY, STEEL_DARK, 1.0, .02)
    gbox(p, (-1.5, -.95, .34), (1.2, .95, .42), ALLOY, vary(rng, STEEL, .06), 1.0, .02)
    _drum(p, rng, (-.2, 0, 1.55), .9, 1.05, Z)
    for a in np.linspace(0, TAU, 4, endpoint=False) + .78:
        strut(p, (-.2 + math.cos(a) * 1.0, math.sin(a) * 1.0, .42), (-.2 + math.cos(a) * .93, math.sin(a) * .93, 2.3), .05, STEEL_DARK, ALLOY, 5)
    gbox(p, (.75, -.4, .42), (1.2, .4, 1.6), ENAMEL, HOME_GREEN_PALE, .6, .03)
    for k in range(3):
        blob(p, (1.21, -.2 + .2 * k, 1.35), (.03, .05, .05), GLOW_STAY, GLOW, 1, .0, k)
    tube(p, [(-.2, 0, 2.6), (-.2, 0, 4.2), (-.15, .05, 5.0)], [.07, .04, .012], STEEL, ALLOY, 6, True, False)
    blob(p, (-.2, 0, 4.25), .09, GLOW_STAY, GLOW, 1, .0, 9)
    for (a, b) in (((-1.5, -.95, .4), (-2.2, -1.5, 0.02)), ((-1.5, .95, .4), (-2.2, 1.5, 0.02)), ((1.2, .95, .4), (1.9, 1.6, .02)), ((1.2, -.95, .4), (1.9, -1.6, .02))):
        strut(p, a, b, .02, CHAR, ROCK, 3)     # lashings
    return sdone(p, 15031, dust=.8, amount=.12)


def court_floor():
    """SM_XN_CourtFloor: the Engine Deck's floor: radius COURT_R, rings of deck plate round a dark middle, a steel kerb,
    bronze rings let into it; its top at z 0.15, pivot its middle at z 0. The interface of SM_ZN_CourtFloor."""
    rng = _rng(15032)
    p = Part('SM_XN_CourtFloor', (ALLOY, ELECTRUM, ROCK))
    R = plan.COURT_R
    cylinder(p, (0, 0, 0.0), R, .149, STEEL_DARK, ALLOY, 96)
    plates_disc(p, rng, 3.0, .15, 2, ROCK, 0.0, CHAR_PALE, CHAR, 1.2)
    plates_disc(p, rng, R - .6, .15, 12, ALLOY, 3.0, STEEL_PALE, STEEL, 2.0)
    plates_disc(p, rng, R, .15, 1, ALLOY, R - .6, STEEL_DARK, STEEL_DARK, 2.0)
    for r in (8.0, 16.0, 24.0):
        torus(p, (0, 0, .152), r, .03, BRONZE_M, ELECTRUM, 96, 4)
    return p


# ---------------------------------------------------------------- the locker, the strongroom, the relics

def locker():
    """SM_XN_Locker: the Curlew's flag locker: a ship's deckhouse set down on the ice, 6 x 6 m, steel walls 3 m tall with
    portholes and frames, a doorway 1.6 m wide in its +x face (the lattice stands in it), a low roof with a flagstaff and
    a signal lamp. The interface of SM_ZN_Bower. Base pivot."""
    rng = _rng(15040)
    p = Part('SM_XN_Locker', (STONE, ALLOY, TILE, RED, GLOW))
    gbox(p, (-3.0, -3.0, 0.0), (3.0, 3.0, .15), ALLOY, STEEL_DARK, 1.0, .02)

    def wall(a, b):
        a, b = arr(a), arr(b)
        d = unit(b - a)
        nrm = arr((-d[1], d[0]))
        length = float(np.linalg.norm(b - a))
        nseg = max(1, int(round(length / 1.5)))
        for k in range(nseg):
            s0, s1 = length * k / nseg, length * (k + 1) / nseg
            c0, c1 = a + d * s0 - nrm * .09, a + d * s1 + nrm * .09
            gbox(p, (min(c0[0], c1[0]), min(c0[1], c1[1]), .15), (max(c0[0], c1[0]), max(c0[1], c1[1]), 3.0), STONE,
                 mix(vary(rng, HULL, .07), SCORCH, np.clip(rng.uniform(-.4, .5), 0, 1)), 1.5, .02)
            m = a + d * (s0 + s1) / 2
            for sgn in (-1, 1):
                gem(p, (m[0] + nrm[0] * sgn * .1, m[1] + nrm[1] * sgn * .1, 2.0), .24, .02, TILE, ICE_NIGHT, arr((nrm[0] * sgn, nrm[1] * sgn, 0)), 10)
                s = len(p.v)
                torus(p, (0, 0, 0), .26, .03, STEEL, ALLOY, 12, 4)
                A = arr((d[0], d[1], 0))
                N3 = arr((nrm[0] * sgn, nrm[1] * sgn, 0))
                v = np.asarray(p.v[s:], np.float64)
                p.v[s:] = (arr((m[0], m[1], 2.0)) + N3 * .1 + v[:, :1] * A + v[:, 1:2] * Z + v[:, 2:] * N3).tolist()
    wall((-2.9, -3.0), (-2.9, 3.0))
    wall((-3.0, -2.9), (3.0, -2.9))
    wall((-3.0, 2.9), (3.0, 2.9))
    wall((2.9, -3.0), (2.9, -.8))
    wall((2.9, .8), (2.9, 3.0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            gbox(p, (sx * 2.86 - .14, sy * 2.86 - .14, .15), (sx * 2.86 + .14, sy * 2.86 + .14, 3.2), ALLOY, vary(rng, STEEL, .06), 1.0, .03)
    gbox(p, (2.74, -.92, .15), (3.0, -.8, 3.0), RED, SURVEY, .8, .01)                              # the doorway's jambs, survey orange
    gbox(p, (2.74, .8, .15), (3.0, .92, 3.0), RED, SURVEY, .8, .01)
    gbox(p, (2.74, -.92, 2.5), (3.0, .92, 3.0), STONE, HULL_DARK, .8, .01)
    gbox(p, (-3.15, -3.15, 3.0), (3.15, 3.15, 3.2), STONE, vary(rng, HULL_DARK, .05), 1.5, .04)       # the roof
    gbox(p, (-2.4, -2.4, 3.2), (2.4, 2.4, 3.4), STONE, HULL, 1.2, .05)
    tube(p, [(-1.8, 1.8, 3.4), (-1.8, 1.8, 5.1), (-1.8, 1.8, 5.2)], [.05, .03, .02], STEEL, ALLOY, 6, True, False)
    strut(p, (-1.8, 1.8, 4.6), (-1.8, 1.1, 4.9), .015, STEEL, ALLOY, 3)
    cylinder(p, (1.6, -1.6, 3.4), .16, .3, STEEL_DARK, ALLOY, 10)
    blob(p, (1.6, -1.6, 3.82), .13, GLOW_LAMP, GLOW, 1, .0, 2)
    return sdone(p, 15040, dust=1.0, amount=.14)


def name_plate():
    """SM_XN_Plate: the Tern's nameplate: a bronze plate 0.6 m long with a raised border, four rivets, three raised bars
    where the letters were (worn smooth), a tern's wing cast at one end. Centre pivot."""
    p = Part('SM_XN_Plate', (ELECTRUM,))
    bevel_box(p, (0, 0, 0), (.02, .3, .11), BRONZE_M, ELECTRUM, .008)
    for (y0, y1, z0, z1) in ((-.3, .3, .095, .11), (-.3, .3, -.11, -.095), (-.3, -.285, -.11, .11), (.285, .3, -.11, .11)):
        bevel_box(p, (.022, (y0 + y1) / 2, (z0 + z1) / 2), (.006, (y1 - y0) / 2, (z1 - z0) / 2), BRONZE_PALE, ELECTRUM, .003)
    for y in (-.265, .265):
        for z in (-.075, .075):
            blob(p, (.024, y, z), .01, BRONZE_PALE, ELECTRUM, 1, .0, 1)
    for k, (y0, y1) in enumerate(((-.15, -.05), (-.03, .06), (.08, .2))):
        bevel_box(p, (.024, (y0 + y1) / 2, 0.0), (.005, (y1 - y0) / 2, .035), tone(BRONZE_PALE, 1.08), ELECTRUM, .004)
    wing = arr([(.026, -.24, -.03), (.026, -.17, -.045), (.026, -.19, .0), (.026, -.215, .045)])
    p.add(wing, [[0, 1, 2], [0, 2, 3]], BRONZE_PALE, ELECTRUM, False)
    centre(p)
    return p


def rollroom():
    """SM_XN_Rollroom: the Albatross's strongroom: a ship's vault module set whole on the ice: 10 x 10 m, 7 m tall, ribbed
    steel faced with hull plate; in its +x face a doorway 1.5 m wide and 3.1 m tall with a niche 3 m deep behind it (x 2
    to 5: the door stands in the plane x 5). The interface of SM_ZN_Tally. Base pivot at the footprint's middle."""
    rng = _rng(15041)
    p = Part('SM_XN_Rollroom', (STONE, ALLOY, ROCK, RED))
    rows = 4
    for k in range(rows):
        z0, z1 = 6.4 * k / rows, 6.4 * (k + 1) / rows
        c = lambda: mix(vary(rng, HULL if k % 2 else HULL_PALE, .06), SCORCH, np.clip(rng.uniform(-.5, .5), 0, 1))   # noqa: E731
        gbox(p, (-5.0, -5.0, z0), (2.0, 5.0, z1), STONE, c(), (2.3, 2.5, 1.6), .03)
        if z1 <= 3.2 + 1e-6:
            gbox(p, (2.0, -5.0, z0), (5.0, -.75, z1), STONE, c(), (1.5, 2.1, 1.6), .03)
            gbox(p, (2.0, .75, z0), (5.0, 5.0, z1), STONE, c(), (1.5, 2.1, 1.6), .03)
        else:
            gbox(p, (2.0, -5.0, z0), (5.0, 5.0, z1), STONE, c(), (1.5, 2.5, 1.6), .03)
    gbox(p, (2.0, -.75, 3.1), (5.0, .75, 3.2), STONE, HULL_DARK, 1.0, .0)
    gbox(p, (2.0, -.75, 0.0), (5.0, .75, .02), ROCK, CHAR_PALE, 1.0, .0)                             # the niche's floor
    for y in (-5.0, -2.5, 0.0, 2.5, 5.0):       # ribs up the sides and over the roof
        for x in (-5.06, 5.06):
            if x > 0 and abs(y) < 1.0:
                gbox(p, (x - .1, y - .12, 3.3), (x + .1, y + .12, 6.4), ALLOY, STEEL, (1.0, 1.0, 2.0), .02)
            else:
                gbox(p, (x - .1, y - .12, 0.0), (x + .1, y + .12, 6.4), ALLOY, vary(rng, STEEL, .06), (1.0, 1.0, 2.0), .02)
    for x in (-5.0, -2.5, 0.0, 2.5, 5.0):
        for y in (-5.06, 5.06):
            gbox(p, (x - .12, y - .1, 0.0), (x + .12, y + .1, 6.4), ALLOY, vary(rng, STEEL, .06), (1.0, 1.0, 2.0), .02)
    gbox(p, (-5.0, -5.0, 6.4), (5.0, 5.0, 6.62), ALLOY, STEEL_DARK, 2.5, .04)
    gbox(p, (-4.2, -4.2, 6.62), (4.2, 4.2, 6.84), STONE, HULL, 2.1, .04)
    cylinder(p, (-1.5, 1.5, 6.84), .9, .16, STEEL, ALLOY, 20)
    gbox(p, (4.98, -1.1, 3.25), (5.06, 1.1, 3.55), RED, SURVEY, (1.0, 1.1, 1.0), .0)                # a survey-orange lintel band
    for sy in (-1, 1):                          # lifting eyes at the roof's corners (it was craned in whole)
        for sx in (-1, 1):
            s = len(p.v)
            torus(p, (0, 0, 0), .22, .05, STEEL_DARK, ALLOY, 12, 5, 'x')
            place(p, s, None, (sx * 3.7, sy * 3.7, 7.0 - .22))
    return sdone(p, 15041, dust=1.6, amount=.16)


def roll_door():
    """SM_XN_RollDoor: the strongroom's door (1.5 m by 3.1): a vault hatch of steel plate, a spoked wheel at its middle,
    four dogs, a survey-orange stripe (tag MnemeRoll). Base pivot; faces +x."""
    rng = _rng(15042)
    p = Part('SM_XN_RollDoor', (ALLOY, RED, ROCK))
    gbox(p, (-.11, -.75, 0.0), (.11, .75, 3.1), ALLOY, STEEL, .8, .03)
    gbox(p, (.11, -.62, .15), (.15, .62, 2.95), ALLOY, vary(rng, STEEL_PALE, .05), .8, .012)
    gbox(p, (.15, -.62, 2.3), (.156, .62, 2.5), RED, SURVEY, 1.0, .0)
    s = len(p.v)
    torus(p, (0, 0, 0), .3, .03, STEEL_DARK, ALLOY, 20, 5, 'x')
    for a in np.linspace(0, math.pi, 3, endpoint=False):
        strut(p, (0, -math.sin(a) * .3, -math.cos(a) * .3), (0, math.sin(a) * .3, math.cos(a) * .3), .018, STEEL_DARK, ALLOY, 4)
    place(p, s, None, (.24, 0, 1.55))
    strut(p, (.15, 0, 1.55), (.25, 0, 1.55), .05, STEEL_DARK, ALLOY, 6)
    for (y, z) in ((-.6, .5), (.6, .5), (-.6, 2.6), (.6, 2.6)):
        bevel_box(p, (.17, y, z), (.03, .09, .05), CHAR_PALE, ROCK, .01)
    grime(p, 0, .1, 1.2, 15042)
    return p


def roll():
    """SM_XN_Roll: the Roll: the fleet's roll of two hundred and twelve names on a spool of stamped steel tape, 0.7 m:
    two flanged cheeks, the tape wound between them, a length of it run out (a Health Augmentation). Centre pivot."""
    rng = _rng(15043)
    p = Part('SM_XN_Roll', (ALLOY, ELECTRUM))
    for y in (-.13, .13):
        s = len(p.v)
        cylinder(p, (0, 0, -.012), .3, .024, STEEL_DARK, ALLOY, 28)
        place(p, s, rot('x', 90), (0, y, 0))
    s = len(p.v)
    cylinder(p, (0, 0, -.12), .22, .24, vary(rng, STEEL_PALE, .05), ALLOY, 28)
    cylinder(p, (0, 0, -.15), .05, .3, BRONZE_M, ELECTRUM, 12)
    place(p, s, rot('x', 90))
    pts = [(.0, 0, -.22), (.18, 0, -.24), (.32, 0, -.2), (.4, 0, -.26)]                              # the run-out end
    for a, b in zip(pts, pts[1:]):
        q = arr([(a[0], -.11, a[2]), (b[0], -.11, b[2]), (b[0], .11, b[2]), (a[0], .11, a[2])])
        p.add(q, [[0, 1, 2, 3], [3, 2, 1, 0]], STEEL_PALE, ALLOY, False)
    for k in range(11):
        blob(p, (.04 + .033 * k, 0, -.228 + (.01 if k % 2 else 0)), (.008, .07, .004), BRONZE_PALE, ELECTRUM, 1, .0, k)
    centre(p)
    return p


def bond():
    """SM_XN_Bond: the Surety's Bond: a disc a hand and a half across, one half grey-green steel, the other bone-white
    plate, bound together by a bronze band with two seals, a rose point of light at the join (a Health Augmentation).
    Centre pivot."""
    rng = _rng(15044)
    p = Part('SM_XN_Bond', (ENAMEL, ELECTRUM, GLOW))
    for side, c in ((-1, HOME_GREEN), (1, BONE)):
        for k in range(5):
            a0 = math.pi * k / 5 + .03
            a1 = math.pi * (k + 1) / 5 - .03
            pts = []
            for sx in (-.025, .025):
                for r in (.07, .22):
                    for a in (a0, a1):
                        pts.append((sx, side * math.sin(a) * r, math.cos(a) * r))
            hexa(p, arr(pts), vary(rng, c, .06), ENAMEL)
    torus(p, (0, 0, 0), .235, .014, BRONZE_M, ELECTRUM, 28, 5, 'x')
    bevel_box(p, (0, 0, 0), (.032, .02, .23), BRONZE_PALE, ELECTRUM, .006)
    for z in (-.15, .15):
        gem(p, (.035, 0, z), .035, .012, ELECTRUM, BRONZE_PALE, X, 8)
    gem(p, (0, 0, 0), .05, .06, GLOW, GLOW_STAY, X, 6)
    centre(p)
    return p


# ---------------------------------------------------------------- wreckage

def debris(k):
    """SM_XN_Debris0..5: wreckage: 0 a hull plate with its frames (4 m), 1 a rib fragment (6 m), 2 a spar of lattice boom
    (6 m), 3 three canisters, 4 a cable coil, 5 a sample crate. Base pivots."""
    rng = _rng(15050 + k)
    if k == 0:
        p = Part('SM_XN_Debris0', (STONE, ROCK, ALLOY))
        n, m = 4, 3
        G = np.array([[(-2.0 + 4.0 * i / n, -1.5 + 3.0 * j / m, .5 * math.cos((i / n - .5) * 1.6) + .12 * (j / m) + .3 * (i == n) * (j == 0)) for j in range(m + 1)]
                      for i in range(n + 1)])
        for i in range(n):
            for j in range(m):
                if (i, j) in ((3, 2), (0, 0)):
                    continue
                q = [G[i, j], G[i + 1, j], G[i + 1, j + 1], G[i, j + 1]]
                panel(p, q, Z, mix(vary(rng, HULL, .08), SCORCH, np.clip(rng.uniform(-.1, 1.0), 0, 1)), STONE, .06, .96, CHAR_PALE, ROCK)
        for i in range(n + 1):
            tube(p, G[i] - np.array([0, 0, .1]), .06, STEEL_DARK, ALLOY, 4, True, False)
        place(p, 0, rot('y', -8) @ rot('x', 6))
    elif k == 1:
        p = Part('SM_XN_Debris1', (ALLOY,))
        ts = np.linspace(.15, 1.2, 9)
        line = [(4.6 * math.cos(t) - 2.6, 0.0, 4.6 * math.sin(t) - 1.6) for t in ts]
        for a, b in zip(line, line[1:]):
            d = unit(arr(b) - arr(a))
            up = np.cross(Y, d)
            bar(p, a, b, .12, .6, ALLOY, vary(rng, STEEL_DARK, .2), up=up)
            for o in (-.3, .3):
                bar(p, arr(a) + up * o, arr(b) + up * o, .4, .045, ALLOY, vary(rng, STEEL, .1), up=up)
        place(p, 0, rot('x', 72))
    elif k == 2:
        p = Part('SM_XN_Debris2', (ALLOY, STONE))
        truss(p, (-3.0, 0, .35), (1.2, .2, .4), .6, STEEL)
        truss(p, (1.2, .2, .4), (3.0, 1.1, .9), .6, STEEL_DARK)
        blob(p, (3.1, 1.15, .95), (.3, .3, .4), HULL_PALE, STONE, 1, .1, 4)
    elif k == 3:
        p = Part('SM_XN_Debris3', (ALLOY, RED))
        for (c, yaw, lying, col_) in (((0, 0, 0), 0, False, SURVEY), ((.42, .1, 0), 30, False, STEEL_PALE), ((-.1, .55, .17), 70, True, SURVEY_PALE)):
            s = len(p.v)
            cylinder(p, (0, 0, 0), .17, .62, vary(rng, col_, .08), RED if col_ is not STEEL_PALE else ALLOY, 12)
            cylinder(p, (0, 0, .62), .09, .07, STEEL_DARK, ALLOY, 8)
            torus(p, (0, 0, .5), .175, .012, STEEL_DARK, ALLOY, 12, 4)
            place(p, s, (rot('z', yaw) @ rot('y', 90)) if lying else None, c)
    elif k == 4:
        p = Part('SM_XN_Debris4', (ROCK, ALLOY))
        for i in range(5):
            torus(p, (rng.uniform(-.03, .03), rng.uniform(-.03, .03), .05 + .085 * i), .5 - .02 * i, .045, vary(rng, CHAR_PALE, .3), ROCK, 20, 5)
        tube(p, [(.5, 0, .4), (.9, .2, .1), (1.4, .1, .04), (1.9, .5, .04)], .04, CHAR_PALE, ROCK, 5, True, True)
        cylinder(p, (1.9, .5, 0.0), .06, .1, STEEL, ALLOY, 8)
    else:
        p = Part('SM_XN_Debris5', (STONE, ALLOY, RED))
        bevel_box(p, (0, 0, .42), (.6, .42, .4), vary(rng, HULL, .06), STONE, .03)
        bevel_box(p, (0, 0, .84), (.62, .44, .04), HULL_DARK, STONE, .02)
        for x in (-.4, .4):
            bevel_box(p, (x, 0, .43), (.04, .435, .415), STEEL_DARK, ALLOY, .008)
        bevel_box(p, (0, -.425, .5), (.2, .006, .12), SURVEY, RED, .0)
        for y in (-.3, .3):
            bevel_box(p, (0, y, .01), (.6, .05, .03), STEEL_DARK, ALLOY, .005)
    return sdone(p, 15050 + k, dust=.6, amount=.16)


# ---------------------------------------------------------------- the survey's own things

def beacon():
    """SM_XN_Beacon: a survey beacon mast, 6 m: a tripod foot weighted with ice anchors, a steel mast in survey-orange
    and white bands, a caged lamp still burning low, a small panel and a whip. Base pivot; glow slot."""
    rng = _rng(15060)
    p = Part('SM_XN_Beacon', (ALLOY, RED, STONE, GLOW, TILE))
    for a in np.linspace(0, TAU, 3, endpoint=False) + .3:
        e = arr((math.cos(a), math.sin(a), 0))
        strut(p, e * .9 + arr((0, 0, .05)), arr((0, 0, 1.3)), .035, STEEL, ALLOY, 5)
        bevel_box(p, (e[0] * .9, e[1] * .9, .05), (.14, .14, .05), STEEL_DARK, ALLOY, .01, math.degrees(a))
    for k in range(8):
        z0 = .2 + k * .62
        cylinder(p, (0, 0, z0), .055, .62, SURVEY if k % 2 == 0 else HULL_PALE, RED if k % 2 == 0 else STONE, 8)
    cylinder(p, (0, 0, 5.16), .11, .08, STEEL_DARK, ALLOY, 10)
    blob(p, (0, 0, 5.42), (.13, .13, .17), GLOW_BEACON, GLOW, 1, .0, 3)
    for a in np.linspace(0, TAU, 5, endpoint=False):
        strut(p, (math.cos(a) * .17, math.sin(a) * .17, 5.24), (math.cos(a) * .17, math.sin(a) * .17, 5.62), .01, STEEL, ALLOY, 3)
    cylinder(p, (0, 0, 5.62), .19, .04, STEEL_DARK, ALLOY, 10)
    strut(p, (0, 0, 5.66), (.04, 0, 6.0), .008, STEEL_PALE, ALLOY, 3)
    q = arr([(.08, -.3, 3.3), (.08, .3, 3.3), (.3, .3, 3.9), (.3, -.3, 3.9)])
    p.add(q, [[0, 1, 2, 3], [3, 2, 1, 0]], ICE_NIGHT, TILE, False)
    strut(p, (0, 0, 3.6), (.19, 0, 3.6), .015, STEEL, ALLOY, 3)
    v = np.asarray(p.v, np.float64)
    p.v = (v - np.array([0, 0, v[:, 2].min()])).tolist()
    k_ = 6.0 / np.asarray(p.v)[:, 2].max()
    p.v = (np.asarray(p.v) * np.array([1, 1, k_])).tolist()
    grime(p, 0, .12, 1.0, 15060)
    return p


def shelter():
    """SM_XN_Shelter: the witnesses' pressure shelter, 8 m long (x), 5 wide, 2.7 tall: a fabric half-barrel on eight
    hoops, quilted, rime on its crown, an airlock porch with a door at the +x end, two lit windows, a skirt weighted
    with ice blocks, guy lines. Base pivot; glow slot."""
    rng = _rng(15061)
    p = Part('SM_XN_Shelter', (CLOTH, ALLOY, STONE, GLOW, PLASTER))
    xs = np.linspace(-4.0, 2.8, 15)
    n = 14
    ang = np.linspace(0, math.pi, n + 1)
    for i in range(len(xs) - 1):
        for j in range(n):
            bulge = .05
            pts = []
            for (x, a) in ((xs[i], ang[j]), (xs[i + 1], ang[j]), (xs[i + 1], ang[j + 1]), (xs[i], ang[j + 1])):
                pts.append((x, math.cos(a) * 2.5, math.sin(a) * 2.5))
            q = arr(pts)
            ctr = q.mean(0)
            mid = ctr + unit(arr((0, ctr[1], ctr[2]))) * bulge
            top = abs(j - n / 2) < 2.2
            c = vary(rng, FABRIC if not top else mix(FABRIC, FROST, .55), .06)
            p.add(np.concatenate([q, [mid]]), [[0, 4, 1], [1, 4, 2], [2, 4, 3], [3, 4, 0]] if q[0][1] > q[3][1] else [[1, 4, 0], [2, 4, 1], [3, 4, 2], [0, 4, 3]],
                  c, PLASTER if top else CLOTH, True)
    for x in xs[::2]:
        tube(p, [(x, math.cos(a) * 2.53, math.sin(a) * 2.53) for a in ang], .035, STEEL, ALLOY, 4, False, False)
    back = [(-4.0, math.cos(a) * 2.5, math.sin(a) * 2.5) for a in ang]
    p.add(arr([(-4.0, 0, 0)] + back), [[0, j + 1, j + 2] for j in range(n)], FABRIC_DARK, CLOTH, False)
    front = [(2.8, math.cos(a) * 2.5, math.sin(a) * 2.5) for a in ang]
    p.add(arr([(2.8, 0, 0)] + front), [[0, j + 2, j + 1] for j in range(n)], vary(rng, FABRIC, .05), CLOTH, False)
    gbox(p, (2.8, -1.0, 0.0), (4.0, 1.0, 2.2), STONE, HULL, 1.0, .04)                                # the airlock porch
    gbox(p, (4.0, -.45, .1), (4.05, .45, 1.95), ALLOY, STEEL, .9, .01)
    gem(p, (4.06, 0, 1.45), .15, .02, GLOW, GLOW_LAMP, X, 8)
    for y in (-2.48, 2.48):
        for x in (-2.0, .6):
            bevel_box(p, (x, y * .93, 1.05), (.3, .03, .22), GLOW_LAMP, GLOW, .0)
    gbox(p, (-4.1, -2.62, 0.0), (2.9, 2.62, .12), CLOTH, FABRIC_ORANGE, (1.4, 1.3, 1.0), .02)
    for k in range(9):
        a = rng.uniform(0, TAU)
        x, y = rng.uniform(-3.8, 2.6), (2.75 if rng.uniform() < .5 else -2.75)
        bevel_box(p, (x, y, .14), (.25, .18, .14), vary(rng, FROST_BLUE, .08), PLASTER, .03, math.degrees(a))
    for x in (-3.2, 0.0, 2.2):
        for s in (-1, 1):
            strut(p, (x, s * 2.2, 1.3), (x, s * 4.0, .02), .012, STEEL_DARK, ALLOY, 3)
    v = np.asarray(p.v, np.float64)
    v[:, 2] *= 2.7 / v[:, 2].max()
    p.v = v.tolist()
    grime(p, 0, .1, 1.4, 15061)
    return p


def crawler():
    """SM_XN_Crawler: a survey crawler, 6 m long, 2.6 wide, 2.8 tall: six wide wheels on rocker arms, a pressure cab
    with a dark windscreen at the +x end, a flatbed with a winch and sample racks, survey-orange flanks, a mast and
    lamp. Base pivot; glow slot."""
    rng = _rng(15062)
    p = Part('SM_XN_Crawler', (STONE, ALLOY, ROCK, RED, TILE, GLOW))
    for x in (-2.1, 0.0, 2.1):
        for s in (-1, 1):
            s0 = len(p.v)
            cylinder(p, (0, 0, -.28), .62, .56, CHAR, ROCK, 16)
            cylinder(p, (0, 0, .28), .3, .05, STEEL, ALLOY, 10)
            for a in np.linspace(0, TAU, 16, endpoint=False):
                bevel_box(p, (math.cos(a) * .63, math.sin(a) * .63, 0), (.03, .05, .27), CHAR_PALE, ROCK, .0, math.degrees(a))
            place(p, s0, rot('x', -90 * s), (x, s * 1.0, .62))
            strut(p, (x, s * .72, .62), (x * .5, s * .6, 1.05), .07, STEEL_DARK, ALLOY, 5)
    bevel_box(p, (-.1, 0, 1.15), (2.8, .85, .18), STEEL_DARK, ALLOY, .04)
    bevel_box(p, (1.6, 0, 1.95), (1.1, .95, .65), vary(rng, HULL_PALE, .04), STONE, .1)                # the cab
    q = arr([(2.72, -.8, 1.75), (2.72, .8, 1.75), (2.55, .75, 2.5), (2.55, -.75, 2.5)])
    p.add(q, [[0, 1, 2, 3]], ICE_NIGHT, TILE, False)
    for s in (-1, 1):
        bevel_box(p, (1.6, s * .96, 2.1), (.55, .012, .3), ICE_NIGHT, TILE, .0)
        bevel_box(p, (-.2, s * .87, 1.15), (2.6, .012, .12), SURVEY, RED, .0)
        blob(p, (2.74, s * .7, 1.5), (.05, .1, .08), GLOW_LAMP, GLOW, 1, .0, 2)
    bevel_box(p, (-1.5, 0, 1.4), (1.65, .9, .08), vary(rng, HULL_DARK, .05), STONE, .02)                # the flatbed
    for y in (-.8, .8):
        for x in (-2.7, -1.4, -.2):
            strut(p, (x, y, 1.48), (x, y, 2.0), .03, STEEL, ALLOY, 4)
        strut(p, (-2.7, y, 2.0), (-.2, y, 2.0), .03, STEEL, ALLOY, 4)
    s0 = len(p.v)
    cylinder(p, (0, 0, -.3), .22, .6, STEEL, ALLOY, 12)
    place(p, s0, rot('x', 90), (-2.3, 0, 1.75))
    for k in range(3):
        bevel_box(p, (-1.2 + .5 * k, .35, 1.72), (.2, .28, .24), vary(rng, HULL, .08), STONE, .02)
    tube(p, [(.7, -.7, 2.6), (.7, -.7, 2.75), (.72, -.7, 2.8)], [.03, .02, .008], STEEL, ALLOY, 5, True, False)
    blob(p, (1.2, 0, 2.66), (.1, .1, .07), GLOW_BEACON, GLOW, 1, .0, 4)
    v = np.asarray(p.v, np.float64)
    v[:, 2] -= v[:, 2].min()
    v[:, 2] *= 2.8 / v[:, 2].max()
    p.v = v.tolist()
    frost_top(p, 0, .3)
    grime(p, 0, .12, 1.2, 15062)
    return p


# ---------------------------------------------------------------- the memorial

def _cut_stone(p, rng, seed, height, w, t):
    """A hand-cut standing stone: w wide (y), t thick (x), `height` tall: faceted faces, no two alike, a rough top."""
    zs = list(np.linspace(0, height * .94, 9)) + [height * .985, height]
    sides = 14
    ang = np.linspace(0, TAU, sides, endpoint=False)
    rings, cols = [], []
    for i, z in enumerate(zs):
        k = 1 - .1 * (z / height) ** 1.5 - (.0 if i < 9 else (.14 if i == 9 else .5))
        ca, sa = np.cos(ang), np.sin(ang)
        rx = t / 2 * np.sign(ca) * np.abs(ca) ** .45
        ry = w / 2 * np.sign(sa) * np.abs(sa) ** .45
        n = noise2(ca * 2.0 + z * .8 + seed, sa * 2.0 - z * .7, seed + 1)
        rings.append(np.stack([rx * k * (1 + .05 * n), ry * k * (1 + .04 * n), np.full(sides, z + (.0 if i < len(zs) - 1 else 0.0))], 1))
        cols.append(np.asarray(mix(CUT_STONE, CUT_STONE_PALE, rng.uniform(.1, .9)), np.float64))
    start = len(p.v)
    loft(p, np.array(rings), STONE, np.array(cols), 'bt')
    c = np.asarray(p.c[start:], np.float64)
    c[:, :3] = np.minimum(c[:, :3] * (.78 + .44 * rng.uniform(0, 1, len(c)))[:, None], .9)       # chisel marks: every facet its own tone
    p.c[start:] = c.tolist()


def stone():
    """SM_XN_Stone: a memorial stone: ice-grey rock cut by hand, 3.2 m tall, 1.4 m wide (y), 0.7 thick, chisel marks on
    every face, a rough crown; a bronze plate on its +x face at reading height, four bronze pins. Base pivot."""
    rng = _rng(15070)
    p = Part('SM_XN_Stone', (STONE, ELECTRUM))
    _cut_stone(p, rng, 15070, 3.2, 1.4, .7)
    for k in range(60):                        # tool marks: short shallow grooves, darker
        z, y = rng.uniform(.2, 3.0), rng.uniform(-.55, .55)
        side = 1 if rng.uniform() < .5 else -1
        a = rng.uniform(-.5, .5)
        x = side * (.335 - .03 * (z / 3.2) ** 1.5)
        d = arr((0, math.cos(a), math.sin(a))) * rng.uniform(.06, .16)
        if side > 0 and 1.25 < z < 1.95 and abs(y) < .4:
            continue
        q = arr([arr((x, y, z)) - d, arr((x, y, z)) + d, arr((x, y, z)) + d + arr((0, 0, .012)), arr((x, y, z)) - d + arr((0, 0, .012))]) + arr((side * .004, 0, 0))
        p.add(q, [[0, 1, 2, 3] if side > 0 else [3, 2, 1, 0]], CUT_STONE_DARK, STONE, False)
    bevel_box(p, (.34, 0, 1.6), (.015, .3, .2), BRONZE_M, ELECTRUM, .006)
    bevel_box(p, (.352, 0, 1.6), (.006, .26, .16), tone(BRONZE_PALE, .9), ELECTRUM, .003)
    for y in (-.26, .26):
        for z in (1.44, 1.76):
            blob(p, (.36, y, z), .012, BRONZE_PALE, ELECTRUM, 1, .0, 1)
    return sdone(p, 15070, dust=.8, amount=.12)


def sledge():
    """SM_XN_Sledge: a hand sledge 2.6 m long, built from the wrecks' timber and steel: two runners turned up at the
    front, six slats, the last stone lying on it roped down, two hauling ropes run out ahead. Base pivot."""
    rng = _rng(15071)
    p = Part('SM_XN_Sledge', (WOOD, ALLOY, CLOTH, STONE))
    for s in (-1, 1):
        pts = [(-1.3, s * .45, .06), (.9, s * .45, .06), (1.2, s * .45, .16), (1.35, s * .45, .36)]
        for a, b in zip(pts, pts[1:]):
            bar(p, a, b, .07, .11, WOOD, vary(rng, PLANK_DARK, .15))
        bar(p, (-1.3, s * .45, .0), (.9, s * .45, .0), .05, .012, ALLOY, STEEL)
        for x in (-1.0, -.1, .7):
            gbox(p, (x - .035, s * .45 - .035, .11), (x + .035, s * .45 + .035, .3), WOOD, PLANK_DARK, 1.0, .006)
    for k in range(6):
        x = -1.15 + k * .4
        gbox(p, (x - .07, -.56, .3), (x + .07, .56, .335), WOOD, vary(rng, PLANK, .15), 1.0, .008)
    s0 = len(p.v)
    _cut_stone(p, rng, 15071, 3.2, 1.4, .7)
    v = np.asarray(p.v[s0:], np.float64)                    # laid on its back along the sledge: its foot to the rear
    p.v[s0:] = np.stack([(v[:, 2] - 1.6) * (2.4 / 3.2) - .05, -v[:, 1] * .8, v[:, 0] + .35 + .335], 1).tolist()
    for f in p.f[-(len(p.f)):]:
        pass
    top = float(np.asarray(p.v[s0:])[:, 2].max())
    for x in (-.8, .5):                         # the lashings
        pts = [(x, -.6, .3), (x, -.5, top * .7), (x, 0, top + .02), (x, .5, top * .7), (x, .6, .3)]
        tube(p, pts, .018, ROPE_C, CLOTH, 5, True, True)
    for s in (-1, 1):                           # the hauling ropes, run out and dropped
        pts = [(1.35, s * .45, .36), (1.9, s * .5, .08), (2.6, s * .3, .03), (3.3, s * .55, .03), (3.7, s * .35, .03)]
        tube(p, pts, .02, ROPE_C, CLOTH, 5, True, True)
    return sdone(p, 15071, dust=.5, amount=.12)


def mason_tools():
    """SM_XN_Tools: a mason's tools on a block of the same rock, 0.8 m: a wooden mallet, three chisels, a steel square,
    a water can; stone chips round its foot. Base pivot."""
    rng = _rng(15072)
    p = Part('SM_XN_Tools', (STONE, WOOD, ALLOY))
    s0 = len(p.v)
    _cut_stone(p, rng, 15072, .5, .8, .6)
    top = .5
    s1 = len(p.v)
    cylinder(p, (0, 0, -.09), .07, .18, vary(rng, PLANK, .1), WOOD, 12)
    place(p, s1, rot('x', 90), (.05, -.12, top + .07))
    tube(p, [(.05, -.12, top + .07), (.05, -.12, top + .14), (.3, -.2, top + .16)], .018, PLANK_DARK, WOOD, 6, True, False)
    for k in range(3):
        y = .08 + .09 * k
        tube(p, [(-.18, y, top + .015), (.04, y + .03, top + .015), (.1, y + .04, top + .012)], [.012, .012, .003], STEEL_PALE, ALLOY, 5, True, False)
    for (a, b) in (((-.22, -.3, top + .008), (.1, -.3, top + .008)), ((-.22, -.3, top + .008), (-.22, -.05, top + .008))):
        bar(p, a, b, .035, .006, ALLOY, STEEL)
    cylinder(p, (.24, .28, 0.0), .09, .22, STEEL_DARK, ALLOY, 10)
    for k in range(16):
        a, d = rng.uniform(0, TAU), rng.uniform(.5, .95)
        gem(p, (math.cos(a) * d, math.sin(a) * d, .02), rng.uniform(.02, .06), .02, STONE, vary(rng, CUT_STONE_PALE, .15), Z, 4)
    return sdone(p, 15072, dust=.3, amount=.1)


# ---------------------------------------------------------------- the Edge

def edge_floor():
    """SM_XN_EdgeFloor: the Edge's floor, from plan.edge_floor: a disc EDGE_R in radius and the way on (10 m wide) from
    it north to x BETWEEN_END; its top the plane z 0, dark as still water, faint concentric rings in it and faint ties
    across the way; half a metre thick. Pivot: the disc's middle."""
    p = Part('SM_XN_EdgeFloor', (ROCK,))
    R, half, end = plan.EDGE_R, plan.BETWEEN_HALF, plan.BETWEEN_END
    rings, sides = 44, 128
    rs = np.linspace(0, R, rings + 1)
    ang = np.linspace(0, TAU, sides, endpoint=False)

    def ring_col(r):
        band = .5 + .5 * math.cos(r / 5.0 * TAU)
        return np.asarray(mix(VOID, VOID_PALE, .15 + .85 * band ** 6), np.float64)
    pts, cols = [(0.0, 0.0, 0.0)], [ring_col(0.0)]
    for r in rs[1:]:
        for a in ang:
            pts.append((math.cos(a) * r, math.sin(a) * r, 0.0))
            cols.append(ring_col(r))
    faces = [[0, 1 + j, 1 + (j + 1) % sides] for j in range(sides)]
    for i in range(rings - 1):
        b0, b1 = 1 + i * sides, 1 + (i + 1) * sides
        faces += [[b0 + j, b1 + j, b1 + (j + 1) % sides, b0 + (j + 1) % sides] for j in range(sides)]
    p.add(arr(pts), faces, np.array(cols), ROCK, False)
    last = 1 + (rings - 1) * sides
    skirt = arr([pts[last + j] for j in range(sides)] + [(pts[last + j][0], pts[last + j][1], -.5) for j in range(sides)])
    p.add(skirt, [[(j + 1) % sides, j, sides + j, sides + (j + 1) % sides] for j in range(sides)], VOID, ROCK, False)
    x0 = math.sqrt(R * R - half * half) - .5
    xs = np.arange(x0, end + 1e-6, 2.0)
    xs[-1] = end
    for a, b in zip(xs, xs[1:]):
        tie = .5 + .5 * math.cos(a / 10.0 * TAU)
        c = mix(VOID, VOID_PALE, .15 + .85 * tie ** 6)
        q = arr([(a, -half, .0), (b, -half, .0), (b, half, .0), (a, half, .0)])
        p.add(q, [[0, 1, 2, 3]], c, ROCK, False)
        for s in (-1, 1):
            w = arr([(a, s * half, 0), (b, s * half, 0), (b, s * half, -.5), (a, s * half, -.5)])
            p.add(w, [[0, 1, 2, 3] if s < 0 else [3, 2, 1, 0]], VOID, ROCK, False)
    p.add(arr([(end, -half, 0), (end, half, 0), (end, half, -.5), (end, -half, -.5)]), [[0, 1, 2, 3]], VOID, ROCK, False)
    return p


def cosmos():
    """SM_XN_Cosmos: a small universe, about 1 m in radius: a bright seed, two tilted discs of spiral arms (beads of
    light along them), a shell of dust and an outer shell of clear dark, so a galaxy material has depth to work in.
    Centre pivot; no collision."""
    rng = _rng(15080)
    p = Part('SM_XN_Cosmos', (GLOW, CRYSTAL, TILE))
    blob(p, (0, 0, 0), .16, GLOW_FORM_GOLD, GLOW, 2, .08, 3)
    for tilt, arms, tint in ((rot('x', 24) @ rot('y', 10), 3, GLOW_FORM), (rot('x', -58) @ rot('z', 40), 2, GLOW_FORM_ROSE)):
        for k in range(arms):
            a0 = TAU * k / arms
            pts, wid = [], []
            for t in np.linspace(0.08, 1.0, 22):
                a = a0 + t * 4.2
                r = .12 + .72 * t
                pts.append(tilt @ arr((math.cos(a) * r, math.sin(a) * r, .03 * math.sin(t * 9))))
                wid.append(.05 * (1 - t) + .012)
            s = len(p.v)
            ribbon(p, pts, wid, tone(tint, .9), GLOW, tilt @ Z)
            for q in pts[::2]:
                jit = tilt @ arr((rng.uniform(-.04, .04), rng.uniform(-.04, .04), rng.uniform(-.02, .02)))
                gem(p, q + jit, rng.uniform(.008, .022), rng.uniform(.008, .022), GLOW, vary(rng, tint, .1), Z, 4)
    blob(p, (0, 0, 0), .78, tone(ICE_DEEP, .8), TILE, 2, .1, 5, (1, 1, .55))
    blob(p, (0, 0, 0), 1.0, tone(CRYSTAL_PALE, .9), CRYSTAL, 3, .02, 7)
    centre(p)
    return p


MESHES = [gantry, wreck, petrel_deck, tern_hull, rib, hull_wall, stay, drum, court_floor, locker, name_plate, rollroom, roll_door, roll, bond, debris, beacon,
          shelter, crawler, stone, sledge, mason_tools, edge_floor, cosmos]
VARIANTS = {wreck: 3, debris: 6}
CONTRACT = {
    'SM_XN_Gantry': {'pivot': 'any', 'size': (16.0, 2.4, 0), 'tol': .03, 'top': 1.0},
    'SM_XN_Wreck0': {'pivot': 'any', 'size': (30.0, 0, 0), 'tol': .25}, 'SM_XN_Wreck1': {'pivot': 'any', 'size': (55.0, 0, 0), 'tol': .25},
    'SM_XN_Wreck2': {'pivot': 'any', 'size': (90.0, 0, 0), 'tol': .25},
    'SM_XN_PetrelDeck': {'pivot': 'any'},
    'SM_XN_TernHull': {'pivot': 'any', 'size': (0, 70.0, 0), 'tol': .25},
    'SM_XN_Rib': {'pivot': 'any'},
    'SM_XN_HullWall': {'size': (1.6, 12.0, 9.0), 'tol': .03},
    'SM_XN_Stay': {'size': (0, 0, 16.0), 'tol': .03},
    'SM_XN_Drum': {'size': (0, 0, 5.0), 'tol': .05},
    'SM_XN_CourtFloor': {'pivot': 'any', 'size': (2 * plan.COURT_R, 2 * plan.COURT_R, 0), 'tol': .01, 'top': .152 + .03},
    'SM_XN_Locker': {'size': (6.3, 6.3, 0), 'tol': .05},
    'SM_XN_Plate': {'pivot': 'centre'},
    'SM_XN_Rollroom': {'size': (10.32, 10.32, 7.0), 'tol': .03},
    'SM_XN_RollDoor': {'size': (0, 1.5, 3.1), 'tol': .03, 'offset': True},
    'SM_XN_Roll': {'pivot': 'centre'}, 'SM_XN_Bond': {'pivot': 'centre'},
    'SM_XN_Debris0': {'offset': True}, 'SM_XN_Debris1': {'offset': True}, 'SM_XN_Debris2': {'offset': True}, 'SM_XN_Debris3': {'offset': True},
    'SM_XN_Debris4': {'offset': True}, 'SM_XN_Debris5': {'offset': True},
    'SM_XN_Beacon': {'pivot': 'any', 'size': (0, 0, 6.0), 'tol': .03},
    'SM_XN_Shelter': {'pivot': 'any', 'size': (0, 0, 2.7), 'tol': .05},
    'SM_XN_Crawler': {'pivot': 'any', 'size': (0, 0, 2.8), 'tol': .05},
    'SM_XN_Stone': {'size': (0, 1.4, 3.2), 'tol': .08},
    'SM_XN_Sledge': {'offset': True}, 'SM_XN_Tools': {'offset': True},
    'SM_XN_EdgeFloor': {'pivot': 'any', 'top': 0.0},
    'SM_XN_Cosmos': {'pivot': 'centre'},
}
