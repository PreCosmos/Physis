"""Mesh kit for level 10, the Threshold, the Reckoning (Tools/threshold/README.md is the contract).

The Threshold's generators (Tools/threshold_meshes/*.py) build on Arche's kit (which builds on the Grove's, over the
Conclave's toolkit), as Asteria's do: the same slots and helpers, the Threshold's own palette. Import everything from
here:

    from kit import *      # Part, the toolkit primitives, fl, np, math, the slots, Arche's palette and the Threshold's

Conventions are Arche's: metres; x forward (a mesh with a front faces +x), y right, z up; faces wound counter-clockwise
seen from outside; what stands on the ground has its lowest point at z 0 and its footprint centred on the origin; what
hovers is centred on the origin. Vertex colour is the albedo (linear RGB, at most 0.9; glow slots carry the light's
colour) and the slot decides the surface. Every declared slot must be used by a face.

Slots on the Threshold (Content/Python/physis_threshold_tools.py maps each to its look):
  ENAMEL 'CN_Lacquer'  the station's painted panels (white, grey, the odd stripe)
  ALLOY 'CN_Metal'     bare steel: frames, trusses, rails, the dish's ribs
  ELECTRUM 'CN_Gold'   gold foil (insulation blankets) and gilded fittings
  STONE 'CN_White'     cast concrete: footings, the pads, the court's paving
  ROCK 'CN_Black'      dark rock
  TILE 'CN_Blue'       solar cells (dark blue glass)
  CLOTH 'CN_Cloth'     cushions, banners, cord
  WOOD 'CN_Bark'       dark composite: rubber, cable sheaths, seats
  GLOW 'CN_Glow'       light (the GLOW_* colours)      CRYSTAL 'CN_Glass'  glass
  GROUND 'CN_Ground'   terrain only

The look (author, 2026-11-20): realistic, deep space. Vacuum light: a white sun low in the east-south-east, black
shadows, the galaxy. Five lights: the station's warm white (dark until the Reckoning), the Picket's amber, the Cordon's
red with the Vigil's violet works, Sit With's ember rose, Trace Reading's silver.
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
# Arche's kit put its own folder first on the path: the Threshold's goes in front of it so `import land` finds ours.
for _path in (_ARCHE, str(HERE)):
    while _path in sys.path:
        sys.path.remove(_path)
sys.path.insert(0, str(HERE))
# Content/Python holds the plan (physis_threshold_plan).
_PY = str(ROOT / 'Content/Python')
if _PY not in sys.path:
    sys.path.append(_PY)

col = _arche.col
WOOD = 'CN_Bark'

# ---------------------------------------------------------------- the Threshold's palette (linear RGB)
REGOLITH = col(.180, .178, .172)        # the moon's grey dust: the reference colour of the GROUND slot
REGOLITH_PALE = col(.290, .286, .278)   # fresh ejecta round young craters
REGOLITH_DARK = col(.090, .089, .087)
GLASSED = col(.040, .038, .036)         # the Cut's floor, fused by the shot that burned it
ROCK_GREY = col(.130, .128, .125)       # the reference colour of the ROCK slot
PANEL = col(.700, .700, .690)           # the station's white panels: the reference colour of the ENAMEL slot
PANEL_GREY = col(.420, .425, .430)
PANEL_DARK = col(.080, .082, .088)
STRIPE_AMBER = col(.700, .420, .080)    # the Just's markings
STRIPE_VIOLET = col(.200, .080, .300)   # the Vigil's
STEEL = col(.560, .560, .560)           # the reference colour of the ALLOY slot
STEEL_DARK = col(.140, .140, .145)
FOIL = col(.800, .600, .260)            # gold insulation foil
CONCRETE = col(.420, .415, .405)        # the reference colour of the STONE slot
CONCRETE_DARK = col(.220, .218, .214)
SOLAR = col(.020, .030, .080)
COMPOSITE = col(.040, .040, .045)
CUSHION = col(.300, .110, .080)
GLASS = col(.200, .240, .280)
# Lights (GLOW slot).
GLOW_STATION = col(1.0, .860, .660)
GLOW_AMBER = col(1.0, .620, .180)
GLOW_RED = col(1.0, .150, .100)
GLOW_VIOLET = col(.620, .300, 1.0)
GLOW_SILVER = col(.800, .850, .950)
GLOW_EMBER = col(1.0, .430, .330)
GLOW_DIVINE = col(1.0, .800, .450)
