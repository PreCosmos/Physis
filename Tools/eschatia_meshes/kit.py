"""Mesh kit for level 14, Eschatia, the Far Terraces (Tools/eschatia/README.md is the contract).

Eschatia's generators (Tools/eschatia_meshes/*.py) build on Arche's kit (over the Grove's, over the Conclave's
toolkit), as Aithra's do: the same slots and helpers, Aithra's palette (cloned, dry) and Eschatia's own below.

    from kit import *      # Part, the toolkit primitives, fl, np, math, the slots, Arche's palette and Eschatia's

Conventions are Arche's: metres; x forward, y right, z up; faces counter-clockwise from outside; what stands on the
ground has its lowest point at z 0 and its footprint centred; what hovers is centred. Vertex colour is the albedo
(linear, at most 0.9; glow slots carry the light's colour).

Slots at Eschatia: STONE 'CN_White' pale dressed stone; ROCK 'CN_Black' the mountain's dark rock; CRYSTAL 'CN_Glass'
crystal; TILE 'CN_Blue' deep crystal (violet); GLOW 'CN_Glow' light; ALLOY 'CN_Metal' silver alloy; ELECTRUM 'CN_Gold';
ENAMEL 'CN_Lacquer' the Vigil's enamel; CLOTH 'CN_Cloth' leaf or woven cloth; WOOD 'CN_Bark'; PLASTER 'CN_Plaster'
lime render; RED 'CN_Red' verdigris bronze; GROUND 'CN_Ground' terrain only.

The look (author, 2026-11-25): under a ringed sky at twilight. Lights: the Pale's bone white, the Watch's (AL) violet,
the Serene's lamps ice blue, Reweave's pearl gold, Trace Reading's silver.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_ARCHE = str(ROOT / 'Tools/arche_meshes')
import importlib.util as _util  # noqa: E402

_spec = _util.spec_from_file_location('physis_arche_kit', ROOT / 'Tools/arche_meshes/kit.py')
_arche = _util.module_from_spec(_spec)
_spec.loader.exec_module(_arche)
globals().update({k: v for k, v in vars(_arche).items() if not k.startswith('_') and k not in ('HERE', 'ROOT')})
# Arche's kit put its own folder first on the path: Eschatia's goes in front of it so `import land` finds ours.
for _path in (_ARCHE, str(HERE)):
    while _path in sys.path:
        sys.path.remove(_path)
sys.path.insert(0, str(HERE))
# Content/Python holds the plan (physis_eschatia_plan).
_PY = str(ROOT / 'Content/Python')
if _PY not in sys.path:
    sys.path.append(_PY)

col = _arche.col
WOOD = 'CN_Bark'
PLASTER = 'CN_Plaster'
MIRROR = TILE

# ---------------------------------------------------------------- Eschatia's palette (linear RGB; wet, so a little dark)
BASALT = col(.085, .088, .100)          # the crags: the reference colour of the ROCK slot
BASALT_PALE = col(.170, .175, .190)
BASALT_DARK = col(.035, .036, .042)
PALE = col(.440, .450, .470)            # dressed pale stone, rain-dark: the reference colour of the STONE slot
PALE_LIGHT = col(.560, .570, .590)
PALE_DARK = col(.200, .205, .220)
RENDER = col(.420, .420, .410)          # lime render: the reference colour of the PLASTER slot
RENDER_PALE = col(.520, .520, .500)
ENAMEL_WHITE = col(.640, .650, .670)    # the Vigil's white enamel: the reference colour of the ENAMEL slot
ENAMEL_NIGHT = col(.035, .050, .130)    # night-blue panels
ENAMEL_VIOLET = col(.230, .090, .420)   # the Vigil's trim
HAZARD_BLACK = col(.030, .030, .030)
SILVER = col(.560, .570, .590)          # the First Ones' alloy: the reference colour of the ALLOY slot
SILVER_DARK = col(.140, .145, .160)
BRONZE = col(.180, .300, .260)          # verdigris bronze: the reference colour of the RED slot
BRONZE_PALE = col(.300, .430, .380)
GOLD = col(.780, .640, .330)            # electrum
TIMBER = col(.200, .160, .120)          # wet timber: the reference colour of the WOOD slot
TIMBER_DARK = col(.090, .070, .055)
TILE_BLUE = col(.060, .180, .360)
GLASS = col(.200, .240, .280)
CRYSTAL_ICE = col(.550, .750, .900)
HEATHER = col(.130, .160, .090)
# Ardent's names, which the Spire's generators (cloned from the Kiln's) still use, as Eschatia's materials.
STEEL, STEEL_DARK = SILVER, SILVER_DARK
CONCRETE, CONCRETE_PALE, CONCRETE_DARK = PALE, PALE_LIGHT, PALE_DARK
PAINT_WHITE, PAINT_OCHRE, PAINT_RED, PAINT_TEAL = ENAMEL_WHITE, ENAMEL_NIGHT, ENAMEL_VIOLET, ENAMEL_NIGHT
STRIPE_AMBER = ENAMEL_VIOLET
BRASS = GOLD
RUST, RUST_PALE = BRONZE, BRONZE_PALE
SANDSTONE, SANDSTONE_PALE, SANDSTONE_DARK = BASALT, BASALT_PALE, BASALT_DARK
RUBBER = col(.035, .035, .035)
MIRROR_GLASS = col(.900, .900, .900)
MIRROR_BACK = col(.400, .400, .390)
# Lights (GLOW slot).
GLOW_CHARGE = col(.720, .620, 1.0)      # the Mantle's charge: violet-white
GLOW_BOLT = col(.850, .900, 1.0)        # the Standing Bolt: blue-white
GLOW_WARD = col(1.0, .160, .120)        # the Storm Ward (AL): red
GLOW_LAMP = col(.550, .850, 1.0)        # the Serene's lamps: ice blue
GLOW_SILVER = col(.800, .850, .950)
GLOW_SUN = col(1.0, .800, .450)
GLOW_AMBER, GLOW_FORCED, GLOW_WHITE, GLOW_EMBER, GLOW_DIVINE = GLOW_WARD, GLOW_CHARGE, GLOW_BOLT, GLOW_CHARGE, GLOW_SUN

# ---------------------------------------------------------------- Eschatia's own (dry stone under a twilight sky)
MOUNTAIN = col(.070, .068, .085)        # the mountain's dark rock, a little violet
MOUNTAIN_PALE = col(.150, .150, .180)
MOUNTAIN_DARK = col(.030, .030, .040)
DRESSED = col(.520, .520, .540)         # pale dressed stone, dry
DRESSED_LIGHT = col(.640, .640, .650)
DRESSED_DARK = col(.260, .262, .285)
BONE = col(.780, .770, .720)            # the Pale's plates
CRYSTAL_VIOLET = col(.420, .300, .820)
CRYSTAL_DEEP = col(.160, .090, .420)
CRYSTAL_PALE = col(.780, .840, .900)
CRYSTAL_ROSE = col(.800, .560, .780)
LEAF_TEAL = col(.035, .130, .120)
LEAF_INDIGO = col(.050, .060, .160)
STALK = col(.060, .110, .100)
GREY_MANTLE = col(.300, .300, .320)
GLOW_PALE = col(1.0, .960, .880)        # the Pale: bone white
GLOW_WATCH = col(.620, .380, 1.0)       # the Watch (AL): the Vigil's violet
GLOW_FLOWER = col(.450, .900, 1.0)      # twilight flowers: cyan
GLOW_FLOWER2 = col(.900, .600, 1.0)     # and violet-rose
GLOW_FLOWER3 = col(1.0, .850, .550)     # and amber
GLOW_WEAVE = col(1.0, .880, .620)
