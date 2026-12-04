"""Asteria's figures: the Veiled (First Ones the Shroud caught where they stood, looking up), Caedra in person, the
Umbra-shapes (Caedra's grief in the Night Within, the Shroud's dark given form) and the Averted (level 9;
Tools/asteria/README.md is the contract).

The Veiled are Kathodos's First Ones (Tools/arche_meshes/figures.py first_one(), the native form) built anew with their
own seeds and poses. In play every slot but the light wears M_AS_Veiled, which lays the Shroud's dark over their own
colours by the component's custom primitive data 0 (1 veiled .. 0 woken), so the same mesh serves before and after.
SM_YP_Caedra is Caedra built the same way but worn in Asteria's ordinary materials, for her in person afterwards.

The Umbra-shapes and the Averted are the Shroud's dark through and through, with violet light in them, and always a
First One's long hands over the seam where a face would be: they will not look. They hover ('centre' pivot), except
the kneeling Averted, which rests on the ground and wears M_AS_Veiled on its body: the spoken stage unveils it, and
what is under the dark is pale stone.
"""
import importlib.util as _util

from kit import *  # noqa: F401,F403

_spec = _util.spec_from_file_location('physis_arche_figures', ROOT / 'Tools/arche_meshes/figures.py')
_fig = _util.module_from_spec(_spec)
_spec.loader.exec_module(_fig)

# The Veiled: (name, height, seed, pose, crown, kind)
VEILED = (
    ('SM_YP_Veiled0', 2.10, 9501, 'tablet', (1,) * 5, 'serene'),          # Ithe, Ysel's student, at the far pool
    ('SM_YP_Veiled1', 2.25, 9502, 'lantern', (1,) * 6, 'serene'),         # Corrah, the lamp-maker, in the Galleries' court
    ('SM_YP_Veiled2', 2.40, 9503, 'folded', (1, 1, 0, 1, 1, 1, 1), 'elder'),   # Hollin, the old star-reader, on the Watch Rock
    ('SM_YP_Veiled3', 2.35, 9504, 'staff', (1,) * 7, 'vigil'),            # Caedra, Star-warden of the Vigil, before the Orrery, her staff in hand
)


def veiled(k):
    """SM_YP_Veiled0..3: one of the Veiled, a First One in the native form, standing still with the head a little
    raised (they were looking up when the Shroud fell). Base pivot."""
    name, height, seed, pose, crown, kind = VEILED[k]
    return _fig.first_one(name, height, seed, pose, crown, kind, head_pitch=-20.0)


def caedra():
    """SM_YP_Caedra: Caedra in person, the same build as SM_YP_Veiled3 (the import gives it the ordinary looks)."""
    name, height, seed, pose, crown, kind = VEILED[3]
    return _fig.first_one('SM_YP_Caedra', height, seed, pose, crown, kind)


# ---------------------------------------------------------------- the Umbra-shapes and the Averted

def dark_body(p, rng, profile, lean, sides=16, colour=UMBRA, slot=LICHEN):
    """A long mantle of the dark from a lathe profile [(radius, z), ...], bent forward by `lean` (metres at the top),
    its hem rippling."""
    s = len(p.v)
    lathe(p, profile, colour, slot, sides, (0, 0, 0))
    v = np.asarray(p.v[s:], np.float64)
    top = max(z for _, z in profile)
    v[:, 0] += lean * (v[:, 2] / top) ** 2
    v[:, :2] *= 1 + .07 * np.sin(v[:, 2] * 4.0 + rng.uniform(0, 6))[:, None] + .05 * np.sin(np.arctan2(v[:, 1], v[:, 0]) * 7.0)[:, None]
    p.v[s:] = v.tolist()


def long_head(p, at, size, colour, slot):
    """A First One's long smooth head swept back, no face (an egg drawn out behind)."""
    blob(p, at, (size * .95, size * .62, size * .8), colour, slot, 2, .02, 1)
    blob(p, (at[0] - size * .55, at[1], at[2] + size * .35), (size * .7, size * .45, size * .55), colour, slot, 2, .02, 2)


def hands_over(p, head, size, colour, slot, sides=8, top=None):
    """Both long arms brought up, the hands spread over the front of the head where the seam would be; and a neck from
    `top` (the body's top) to the head."""
    hx, hy, hz = head
    if top is not None:
        tube(p, [top, (hx - size * .25, hy, hz - size * .5)], [size * .42, size * .32], colour, slot, sides)
    for sy in (-1, 1):
        shoulder = (hx - size * .9, hy + sy * size * 1.1, hz - size * 1.5)
        elbow = (hx + size * .7, hy + sy * size * 1.35, hz - size * 1.3)
        wrist = (hx + size * .95, hy + sy * size * .38, hz - size * .45)
        tube(p, [shoulder, elbow, wrist], [size * .32, size * .26, size * .17], colour, slot, sides)
        blob(p, (wrist[0] + size * .05, wrist[1], wrist[2] + size * .25), (size * .16, size * .26, size * .3), colour, slot, 1, .05, 3 + sy)
        for f in range(3):
            base = np.array((wrist[0] + size * .1, wrist[1] - sy * size * (.02 + .1 * f), wrist[2] + size * .4))
            tip = base + np.array((size * .04, -sy * size * (.08 + .06 * f), size * (.55 + .12 * (f == 1))))
            tube(p, [tuple(base), tuple(tip)], [size * .075, size * .045], colour, slot, 6)


def crown(p, rng, head, size, count, colour, slot):
    """A crown of thin slivers floating a hand's width off the head."""
    hx, hy, hz = head
    for k in range(count):
        a = math.pi * (k / max(count - 1, 1) - .5) * 1.4
        base = np.array((hx - size * .2 + math.cos(a) * size * .2, hy + math.sin(a) * size * 1.0, hz + size * 1.05))
        up = np.array((-.25, math.sin(a) * .5, 1.0))
        up /= np.linalg.norm(up)
        prism(p, base, base + up * size * rng.uniform(.9, 1.4), size * .07, vary(rng, colour, .1), slot, 4, .5)


def sparks(p, rng, centre, spread, count, size, colour=GLOW_UMBRA):
    for k in range(count):
        c = np.asarray(centre, np.float64) + rng.normal(size=3) * np.asarray(spread)
        blob(p, tuple(c), size * rng.uniform(.6, 1.2), colour, GLOW, 1, .2, int(rng.integers(0, 999)))


def unseeing():
    """SM_YE_Unseeing: an Umbra-shape, about 2.2 m: a slender hooded First One of the dark, its long hands over its
    face, its mantle trailing to nothing, violet sparks caught in it. 'centre' pivot (it hovers)."""
    rng = np.random.default_rng(9510)
    p = Part('SM_YE_Unseeing', (LICHEN, GLOW))
    dark_body(p, rng, [(.04, 0.0), (.3, .15), (.34, .7), (.27, 1.25), (.24, 1.55), (.03, 1.66)], .2)
    head = (.22, 0, 1.95)
    long_head(p, head, .24, UMBRA, LICHEN)
    hands_over(p, head, .24, UMBRA, LICHEN, top=(.18, 0, 1.6))
    sparks(p, rng, (0, 0, .9), (.2, .2, .5), 12, .05)
    centre(p)
    return p


def mourner():
    """SM_YE_Mourner: a larger Umbra-shape, about 3.6 m: a tall veiled First One of the dark bowed under a crown of
    slivers, hands over its face, violet light in the hollow of its mantle. 'centre' pivot (it hovers)."""
    rng = np.random.default_rng(9511)
    p = Part('SM_YE_Mourner', (LICHEN, GLOW))
    dark_body(p, rng, [(.1, 0.0), (.7, .2), (.62, 1.2), (.5, 2.2), (.42, 2.7), (.06, 2.95)], .35, 20)
    head = (.5, 0, 3.25)
    long_head(p, head, .34, UMBRA, LICHEN)
    hands_over(p, head, .34, UMBRA, LICHEN, top=(.35, 0, 2.85))
    crown(p, rng, head, .34, 6, UMBRA, LICHEN)
    blob(p, (.45, 0, 1.6), (.2, .3, .4), GLOW_UMBRA, GLOW, 1, .2, 5)
    sparks(p, rng, (0, 0, 1.5), (.35, .35, .8), 18, .07)
    centre(p)
    return p


def averted():
    """SM_YE_Averted: the Averted as it fights, about 9 m tall: a towering First One of the dark, its long head bowed
    and turned aside, both great hands over its face, a broken crown of slivers over it, its mantle spreading and
    trailing away into nothing; violet light deep in its chest and caught all through it. 'centre' pivot (it
    hovers)."""
    rng = np.random.default_rng(9512)
    p = Part('SM_YE_Averted', (LICHEN, GLOW))
    dark_body(p, rng, [(.2, 0.0), (2.0, .4), (1.8, 2.2), (1.5, 4.0), (1.3, 5.6), (1.0, 6.5), (.1, 6.9)], .7, 28)
    head = (1.3, .2, 7.9)
    long_head(p, head, .9, UMBRA, LICHEN)
    hands_over(p, head, .9, UMBRA, LICHEN, 10, top=(.75, 0, 6.6))
    crown(p, rng, head, .9, 9, UMBRA, LICHEN)
    blob(p, (1.2, 0, 4.6), .6, GLOW_UMBRA, GLOW, 2, .08, 7)
    sparks(p, rng, (.3, 0, 3.5), (1.0, 1.0, 2.0), 40, .14)
    centre(p)
    return p


def averted_kneeling():
    """SM_YP_Averted: the Averted when it has stopped: the same figure kneeling, 6 m tall, bowed, its hands still
    over its face. It rests on the ground (its knees at z 0). Its body is pale stone and pearl under the dark: in play
    it wears M_AS_Veiled (the spoken stage unveils it); its light keeps its glow."""
    rng = np.random.default_rng(9513)
    p = Part('SM_YP_Averted', (CLOTH, GLOW))
    s = len(p.v)
    lathe(p, [(.3, 0.0), (2.0, .2), (2.1, 1.2), (1.7, 2.4), (1.4, 3.6), (1.1, 4.3), (.1, 4.6)], PEARL, CLOTH, 28, (0, 0, 0))
    v = np.asarray(p.v[s:], np.float64)
    v[:, 0] += 1.1 * (np.clip(v[:, 2] - 2.0, 0, None) / 2.8) ** 1.5
    v[:, :2] *= 1 + .05 * np.sin(np.arctan2(v[:, 1], v[:, 0]) * 9.0)[:, None]
    p.v[s:] = v.tolist()
    head = (2.05, 0, 5.15)
    long_head(p, head, .68, STONE_MOON, CLOTH)
    hands_over(p, head, .68, STONE_MOON, CLOTH, 10, top=(1.3, 0, 4.4))
    crown(p, rng, head, .68, 7, SILVER, CLOTH)
    blob(p, (1.7, 0, 3.2), .45, GLOW_LAMP, GLOW, 2, .05, 7)
    finish(p)
    return p


MESHES = [veiled, caedra, unseeing, mourner, averted, averted_kneeling]
VARIANTS = {veiled: len(VEILED)}


def _person(height):
    return {'size': (0, 0, height), 'tol': .02, 'pivot': 'base'}


CONTRACT = {name: _person(height) for name, height, *_ in VEILED}
CONTRACT['SM_YP_Caedra'] = _person(VEILED[3][1])
CONTRACT.update({'SM_YE_Unseeing': {'pivot': 'centre'}, 'SM_YE_Mourner': {'pivot': 'centre'}, 'SM_YE_Averted': {'pivot': 'centre'}})
