"""Mesh kit for level 11, Ardent, the Burning Plain (Tools/ardent/README.md is the contract).

Ardent's generators (Tools/ardent_meshes/*.py) build on Arche's kit (which builds on the Grove's, over the Conclave's
toolkit), as the Threshold's do: the same slots and helpers, Ardent's own palette. Import everything from here:

    from kit import *      # Part, the toolkit primitives, fl, np, math, the slots, Arche's palette and Ardent's

Conventions are Arche's: metres; x forward (a mesh with a front faces +x), y right, z up; faces wound counter-clockwise
seen from outside; what stands on the ground has its lowest point at z 0 and its footprint centred on the origin; what
hovers is centred on the origin. Vertex colour is the albedo (linear RGB, at most 0.9; glow slots carry the light's
colour) and the slot decides the surface. Every declared slot must be used by a face.

Slots at Ardent (Content/Python/physis_ardent_tools.py maps each to its look):
  ENAMEL 'CN_Lacquer'  painted steel: the Kiln's sun-bleached white and ochre, the Just's amber, the lorries' cabs
  ALLOY 'CN_Metal'     bare and galvanised steel: frames, trusses, rails, the tower
  ELECTRUM 'CN_Gold'   brass and copper fittings, the valve wheels' bosses
  STONE 'CN_White'     cast concrete: footings, the Works, the caissons, the Forge's floor
  ROCK 'CN_Black'      sandstone and the quarry's cut rock
  TILE 'CN_Blue'       mirror glass (the heliostats, the Crown's mirror): a near-perfect reflector
  CLOTH 'CN_Cloth'     canvas: awnings, the Wise's tents
  WOOD 'CN_Bark'       weathered timber: the pier, the boathouse, sleepers, verandas
  PLASTER 'CN_Plaster' adobe render and dust
  RED 'CN_Red'         rust
  GLOW 'CN_Glow'       light (the GLOW_* colours)      CRYSTAL 'CN_Glass'  window glass, the cells' glass
  GROUND 'CN_Ground'   terrain only (layer weights)    WATER 'CN_Water'    the Pan's water (the end) and the sinkhole's brine

The look (author, 2026-11-20): realistic, harsh noon. A white sun 76 degrees up in the south-south-east, short hard
shadows, a bleached sky, dust haze and heat shimmer over the salt. Lights: the Kiln Guard's amber, the forced Divinity's
magenta (in the salt's cracks, the Draws and the pipes), the Forge's white-hot beam, Trace Reading's silver; at the end
the Pan's water.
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
# Arche's kit put its own folder first on the path: Ardent's goes in front of it so `import land` finds ours.
for _path in (_ARCHE, str(HERE)):
    while _path in sys.path:
        sys.path.remove(_path)
sys.path.insert(0, str(HERE))
# Content/Python holds the plan (physis_ardent_plan).
_PY = str(ROOT / 'Content/Python')
if _PY not in sys.path:
    sys.path.append(_PY)

col = _arche.col
WOOD = 'CN_Bark'
PLASTER = 'CN_Plaster'
MIRROR = TILE

# ---------------------------------------------------------------- Ardent's palette (linear RGB)
SALT = col(.780, .760, .720)            # the Pan's crust (terrain layer reference, not an albedo of a mesh)
SAND = col(.470, .330, .210)            # the basin's ochre sand
SAND_PALE = col(.600, .470, .330)
SANDSTONE = col(.420, .250, .150)       # the reference colour of the ROCK slot: the mesas' and the quarry's rock
SANDSTONE_PALE = col(.560, .380, .240)
SANDSTONE_DARK = col(.200, .110, .060)
CONCRETE = col(.560, .520, .460)        # sun-bleached concrete: the reference colour of the STONE slot
CONCRETE_PALE = col(.680, .640, .580)
CONCRETE_DARK = col(.260, .240, .210)
RENDER = col(.640, .520, .400)          # adobe render: the reference colour of the PLASTER slot
RENDER_PALE = col(.740, .650, .530)
RENDER_PINK = col(.640, .430, .350)
PAINT_WHITE = col(.720, .700, .660)     # the Kiln's white paint, sun-bleached: the reference colour of the ENAMEL slot
PAINT_OCHRE = col(.640, .420, .140)
PAINT_TEAL = col(.120, .300, .280)      # the company town's doors and shutters
PAINT_RED = col(.420, .080, .050)
STRIPE_AMBER = col(.720, .430, .060)    # the Just's markings
HAZARD_BLACK = col(.030, .030, .030)
STEEL = col(.560, .560, .550)           # galvanised steel: the reference colour of the ALLOY slot
STEEL_DARK = col(.150, .150, .150)
RUST = col(.300, .110, .040)            # the reference colour of the RED slot
RUST_PALE = col(.480, .240, .110)
BRASS = col(.800, .560, .240)
TIMBER = col(.380, .300, .220)          # silvered, sun-split timber: the reference colour of the WOOD slot
TIMBER_DARK = col(.160, .120, .085)
CANVAS = col(.620, .560, .440)
CANVAS_STRIPE = col(.520, .180, .100)
MIRROR_GLASS = col(.900, .900, .900)    # the heliostats' face (MI_AD_Mirror reads it as a reflector)
MIRROR_BACK = col(.400, .400, .390)
GLASS = col(.200, .220, .230)
RUBBER = col(.035, .035, .035)
CELL_GLASS = col(.300, .220, .300)
# Lights (GLOW slot).
GLOW_AMBER = col(1.0, .620, .180)
GLOW_FORCED = col(1.0, .100, .380)      # forced Divinity: the Grove's sick magenta
GLOW_WHITE = col(1.0, .960, .900)       # the Forge's beam
GLOW_SILVER = col(.800, .850, .950)
GLOW_EMBER = col(1.0, .430, .330)
GLOW_LAMP = col(1.0, .850, .650)
GLOW_DIVINE = col(1.0, .800, .450)
