"""Mesh kit for level 15, Mneme, the Moon of the Eleven (Tools/mneme/README.md is the contract).

Mneme's generators (Tools/mneme_meshes/*.py) build on Arche's kit (over the Grove's, over the Conclave's toolkit), as
Eschatia's do: the same slots and helpers, and Mneme's own palette below.

    from kit import *      # Part, the toolkit primitives, fl, np, math, the slots, Arche's palette and Mneme's

Conventions are Arche's: metres; x forward, y right, z up; faces counter-clockwise from outside; what stands on the
ground has its lowest point at z 0 and its footprint centred; what hovers is centred. Vertex colour is the albedo
(linear, at most 0.9; glow slots carry the light's colour).

Slots at Mneme: STONE 'CN_White' scorched off-white hull ceramic (and the memorial's cut stone); ROCK 'CN_Black'
charred metal and dark rock; CRYSTAL 'CN_Glass' clear blue ice; TILE 'CN_Blue' deep ice; PLASTER 'CN_Plaster' frost and
packed snow; ALLOY 'CN_Metal' bare steel; ELECTRUM 'CN_Gold' bronze; ENAMEL 'CN_Lacquer' Home Command grey-green;
RED 'CN_Red' survey orange; CLOTH 'CN_Cloth' fabric; WOOD 'CN_Bark' weathered wood; GLOW 'CN_Glow' light; GROUND
'CN_Ground' terrain only.

The look (author, 2026-11-26): the first engagement's site: a wreck field on a small ice moon under the galaxy's arm.
Lights: the Stay's rose, the Order's amber, the Watch's violet, the witnesses' lanterns warm white, Trace Reading's
silver.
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
# Arche's kit put its own folder first on the path: Mneme's goes in front of it so `import land` finds ours.
for _path in (_ARCHE, str(HERE)):
    while _path in sys.path:
        sys.path.remove(_path)
sys.path.insert(0, str(HERE))
# Content/Python holds the plan (physis_mneme_plan).
_PY = str(ROOT / 'Content/Python')
if _PY not in sys.path:
    sys.path.append(_PY)

col = _arche.col
WOOD = 'CN_Bark'
PLASTER = 'CN_Plaster'

# ---------------------------------------------------------------- Mneme's palette (linear RGB; cold, dry, hard light)
HULL = col(.560, .560, .540)            # hull ceramic, off-white: the reference colour of the STONE slot
HULL_PALE = col(.680, .680, .660)
HULL_DARK = col(.300, .300, .295)
SCORCH = col(.050, .046, .044)          # burned plating
CHAR = col(.032, .030, .030)            # the reference colour of the ROCK slot: charred metal
CHAR_PALE = col(.110, .105, .100)
DARKROCK = col(.070, .074, .086)        # the moon's rock under the ice
STEEL = col(.380, .385, .395)           # bare steel: the reference colour of the ALLOY slot
STEEL_DARK = col(.110, .112, .120)
STEEL_PALE = col(.560, .565, .575)
BRONZE_M = col(.420, .270, .120)        # bronze: the reference colour of the ELECTRUM slot
BRONZE_PALE = col(.620, .440, .220)
BRONZE_DARK = col(.200, .120, .060)
HOME_GREEN = col(.200, .260, .200)      # Home Command grey-green: the reference colour of the ENAMEL slot
HOME_GREEN_PALE = col(.330, .390, .320)
BONE = col(.780, .770, .720)            # the Vigil's bone-white plates (ENAMEL slot on the Surety)
SURVEY = col(.780, .250, .040)          # survey orange: the reference colour of the RED slot
SURVEY_PALE = col(.850, .420, .140)
SURVEY_DARK = col(.380, .110, .030)
ICE = col(.560, .740, .860)             # clear blue ice: the reference colour of the CRYSTAL slot
ICE_PALE = col(.780, .860, .900)
ICE_DEEP = col(.120, .300, .520)        # deep ice: the reference colour of the TILE slot
ICE_NIGHT = col(.050, .130, .300)
FROST = col(.800, .830, .860)           # frost and packed snow: the reference colour of the PLASTER slot
FROST_BLUE = col(.640, .720, .800)
FROST_GREY = col(.520, .560, .600)
FABRIC = col(.600, .580, .520)          # pressure-tent fabric: the reference colour of the CLOTH slot
FABRIC_DARK = col(.220, .215, .200)
FABRIC_ORANGE = col(.700, .300, .080)
COAT = col(.130, .160, .130)            # a Home Command greatcoat
PLANK = col(.300, .250, .190)           # weathered wood: the reference colour of the WOOD slot
PLANK_DARK = col(.130, .105, .080)
ROPE_C = col(.420, .350, .240)
CUT_STONE = col(.330, .345, .370)       # the memorial's hand-cut ice-grey rock (STONE slot)
CUT_STONE_PALE = col(.470, .485, .510)
CUT_STONE_DARK = col(.170, .180, .200)
VOID = col(.012, .013, .020)            # the Edge's floor
VOID_PALE = col(.040, .044, .070)
SKIN_R = col(.230, .140, .090)
HAIR_R = col(.420, .410, .400)
CRYSTAL_PALE = col(.780, .840, .900)
CRYSTAL_ROSE = col(.800, .560, .780)
DRESSED = col(.520, .520, .540)         # the Vigil's pale dressed stone
DRESSED_LIGHT = col(.640, .640, .650)
DRESSED_DARK = col(.260, .262, .285)
# Lights (GLOW slot).
GLOW_STAY = col(1.0, .420, .560)        # the Stay: rose (the Cipher's red in the Pale's white)
GLOW_ORDER = col(1.0, .620, .180)       # the Order: amber
GLOW_WATCH = col(.620, .380, 1.0)       # the Watch: violet
GLOW_LAMP = col(1.0, .850, .650)        # the witnesses' lanterns: warm white
GLOW_SILVER = col(.800, .850, .950)
GLOW_BEACON = col(1.0, .500, .160)      # the survey beacons, eleven years on
GLOW_FORM = col(.880, .920, 1.0)        # the Cosmoforms: white, a little blue
GLOW_FORM_GOLD = col(1.0, .860, .600)
GLOW_FORM_ROSE = col(1.0, .700, .800)
GLOW_FORM_GREEN = col(.650, 1.0, .820)
GLOW_FORM_VIOLET = col(.760, .640, 1.0)
GLOW_KAIROS = col(.700, .900, 1.0)      # a Lightform: ice blue
