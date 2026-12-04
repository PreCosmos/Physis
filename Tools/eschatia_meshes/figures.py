"""Eschatia's figures (level 14; Tools/eschatia/README.md is the contract): Serith, who leads the Vigil, and the
Warder, the Pale's own AL.

Serith is one of Kathodos's First Ones (Tools/arche_meshes/figures.py first_one(), the Vigil's build), hands open,
wearing a plain grey mantle over the Vigil's violet: nothing in her hands, nothing over her face. The Warder is a tool:
three rings of bone-white plates turning about a dark lens with the Vigil's violet deep in it. Metres, Unreal axes.
"""
from kit import *  # noqa: F401,F403
from structures import _rng, strut, gem, arr, unit, rot, crystal, voussoirs, _fig, X, Y, Z, TAU  # noqa: F401


def serith():
    """SM_ZP_Serith (2.45 m): Serith, who leads the Vigil: taller than the others, hands open at her sides; the Vigil's
    violet under a plain grey mantle, her crown whole. Base pivot; faces +x."""
    p = _fig.first_one('SM_ZP_Serith', 2.45, 14201, 'open', (1, 1, 1, 1, 1, 1, 1), 'vigil')
    used = set(p.m)
    if any(i not in used for i in range(len(p.slots))):          # a slot the open pose leaves without a face
        keep = [i for i in range(len(p.slots)) if i in used]
        remap = {old: new for new, old in enumerate(keep)}
        p.slots = [p.slots[i] for i in keep]
        p.m = [remap[m] for m in p.m]
    # the mantle: the cloth above her waist goes plain grey (the skirt keeps the Vigil's violet)
    if CLOTH in p.slots:
        ci = p.slots.index(CLOTH)
        v = np.asarray(p.v, np.float64)
        c = np.asarray(p.c, np.float64)
        top = v[:, 2].max()
        idx = sorted({i for f, m in zip(p.f, p.m) if m == ci for i in f})
        for i in idx:
            if v[i, 2] > top * .52:
                lum = float(c[i, :3] @ np.array([.3, .5, .2]))
                k = np.clip(lum / .12, .45, 1.5)
                c[i, :3] = np.minimum(np.asarray(GREY_MANTLE)[:3] * k, .9)
        p.c = c.tolist()
    return p


def warder():
    """SM_ZE_Warder: the Warder, the Pale's own AL: about 8 m across, centre pivot (it hovers), its lens toward +x. A
    dark lens with the Vigil's violet deep in it, in an electrum rim; three rings of bone-white plates on alloy hoops,
    each in its own plane, like a thing for measuring the sky; crystal tines on the outer ring; a point of crystal
    hanging under it."""
    rng = _rng(14202)
    p = Part('SM_ZE_Warder', (ENAMEL, ALLOY, GLOW, CRYSTAL, ELECTRUM))
    # the lens: a dark crystal body, the violet deep inside showing at the front and the back
    gem(p, (0, 0, 0), 1.35, .62, CRYSTAL, col(.035, .022, .085), X, 20)
    gem(p, (0, 0, 0), .5, .66, GLOW, GLOW_WATCH, X, 10)
    torus(p, (0, 0, 0), 1.4, .09, GOLD, ELECTRUM, 48, 8, 'x')
    for k in range(12):
        a = TAU * k / 12
        gem(p, (0, math.sin(a) * 1.4, math.cos(a) * 1.4), .07, .16, GLOW if k % 3 == 0 else ELECTRUM, GLOW_PALE if k % 3 == 0 else GOLD, X, 4)

    def ring(radius, plates, width, thick, M, gap, lamp_every):
        start = len(p.v)
        voussoirs(p, rng, (0, 0, 0), radius - width / 2, radius + width / 2, thick, plates, ENAMEL, 'yz', gap=gap, light=BONE, dark=tone(BONE, .86))
        v = np.asarray(p.v[start:], np.float64)
        p.v[start:] = (v @ M.T).tolist()
        for s in (-1, 1):                        # the hoops the plates ride on
            pts = [M @ arr((s * (thick + .03), math.sin(a) * radius, math.cos(a) * radius)) for a in np.linspace(0, TAU, 49)]
            tube(p, pts, .035, SILVER_DARK, ALLOY, 5, False, False)
        for k in range(plates):
            a = TAU * (k + .5) / plates
            c = M @ arr((0, math.sin(a) * (radius + width / 2 + .02), math.cos(a) * (radius + width / 2 + .02)))
            if k % lamp_every == 0:
                gem(p, c, .08, .12, GLOW, GLOW_WATCH, unit(c), 4)
    ring(2.25, 14, .62, .09, np.eye(3), .035, 2)
    ring(3.05, 18, .56, .08, rot('z', 58.0) @ rot('y', 12.0), .03, 3)
    M3 = rot('y', -62.0) @ rot('z', -20.0)
    ring(3.85, 22, .5, .07, M3, .028, 2)
    for k in range(22):                          # tines on the outer ring, pointing out
        if k % 2:
            continue
        a = TAU * (k + .5) / 22
        d = M3 @ arr((0, math.sin(a), math.cos(a)))
        c0 = tone(mix(CRYSTAL_VIOLET, CRYSTAL_ICE, rng.uniform(0, 1)), .7)
        crystal(p, d * 4.08, d, .075, rng.uniform(.5, .9), rng, c0, CRYSTAL_PALE, segs=1)
    # four spokes of alloy from the rim to the inner ring, and the point hanging under it
    for a in (math.radians(45), math.radians(135), math.radians(225), math.radians(315)):
        strut(p, (0, math.sin(a) * 1.45, math.cos(a) * 1.45), (0, math.sin(a) * 1.95, math.cos(a) * 1.95), .05, SILVER, ALLOY, 6)
    crystal(p, (0, 0, -1.5), (0, 0, -1.0), .26, 2.3, rng, tone(CRYSTAL_DEEP, 1.4), CRYSTAL_VIOLET, core=GLOW_WATCH, segs=3)
    crystal(p, (0, 0, 1.5), (0, 0, 1.0), .16, 1.1, rng, tone(CRYSTAL_DEEP, 1.4), CRYSTAL_PALE, segs=2)
    grime(p, 0, .1, .9, 14202)
    centre(p)
    return p


MESHES = [serith, warder]
CONTRACT = {'SM_ZP_Serith': {'size': (0, 0, 2.45), 'tol': .12, 'pivot': 'base'}, 'SM_ZE_Warder': {'pivot': 'centre'}}
